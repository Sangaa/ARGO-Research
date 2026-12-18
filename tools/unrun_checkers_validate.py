#!/usr/bin/env python3
"""
Controls and reverted guards for `unrun_checkers.py`.

WHY THIS EXISTS. A green checker is evidence only that the controls it contains
hold; it is not evidence that its guards are load-bearing. This file asks the
other question twice over:

  FIXTURE ARMS  -- build a small tree whose answer is known in advance and
                   require the checker to give that answer, including one
                   MUST-FAIL fixture that plants an orphan and must be flagged.
                   A detector that cannot be made to fire is not a detector.

  GUARD ARMS    -- revert one guard of the checker at a time in a COPY and
                   require the behaviour to change. A refusal that still
                   refuses with its guard removed was never doing the work.

The guard arm that matters most is the empty-step refusal. If a workflow parses
to no `run:` step and the checker does not refuse, every candidate looks
orphaned -- a population of everything, reported as a finding. That is the
"gate that passes over nothing" defect inverted, and this seat has published its
mirror image before.

ONE ARM WAS RETIRED, and the reason belongs here rather than in a commit
message. `F3` asserted that a candidate named in a `#` comment of another `.py`
counted as reachable, which was true of the checker's first revision and is the
defect that revision had. When the rule changed, `F3` went red -- correctly --
and keeping it would have forced the old behaviour back in. `F6` is the arm it
should always have been: the name in an argument string, which is where an
invocation actually puts it. The numbering keeps the gap.

    python3 -I tools/unrun_checkers_validate.py

Exit 0 = every arm behaved as predicted.  1 = at least one did not.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKER = os.path.join(HERE, "unrun_checkers.py")

WORKFLOW = """\
name: tests
on:
  push:
    branches: [main]
jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - name: the named checker must itself discriminate
        run: python3 tools/alpha_validate.py
"""

CHECKER_BODY = "#!/usr/bin/env python3\nimport sys\nassert 1 + 1 == 2\nsys.exit(0)\n"


def build(td, *, tools=(("alpha_validate.py", CHECKER_BODY),),
          workflow=WORKFLOW, workflow_name="tests.yml",
          extra=(), make_workflow_dir=True, make_tools=True,
          git_init=True, untracked=(), delete_after=()):
    """Lay out a fixture repository and return its root.

    Every fixture is a real Git checkout, because the checker measures the
    TRACKED tree. `untracked` writes files AFTER the commit, so they exist on
    disk and in no index -- that is the shape an external reviewer used to hide
    an orphan with a scratch file.
    """
    root = os.path.join(td, "repo")
    os.makedirs(root)
    if make_tools:
        os.makedirs(os.path.join(root, "tools"))
        for name, body in tools:
            with open(os.path.join(root, "tools", name), "w",
                      encoding="utf-8") as fh:
                fh.write(body)
    if make_workflow_dir:
        wf = os.path.join(root, ".github", "workflows")
        os.makedirs(wf)
        if workflow is not None:
            with open(os.path.join(wf, workflow_name), "w",
                      encoding="utf-8") as fh:
                fh.write(workflow)
    for rel, body in extra:
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        mode = "wb" if isinstance(body, bytes) else "w"
        kwargs = {} if isinstance(body, bytes) else {"encoding": "utf-8"}
        with open(path, mode, **kwargs) as fh:
            fh.write(body)
    if git_init:
        for args in (["init", "-q"], ["config", "user.email", "arm@fixture"],
                     ["config", "user.name", "arm"], ["add", "-A"],
                     ["commit", "-qm", "fixture"]):
            subprocess.run(["git", "-C", root] + args, capture_output=True,
                           check=True, timeout=300)
    for rel in delete_after:
        os.remove(os.path.join(root, rel))
    for rel, body in untracked:
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path) or root, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(body)
    return root


def run_checker(checker_path, args):
    proc = subprocess.run([sys.executable, "-I", checker_path] + list(args),
                          capture_output=True, text=True, timeout=900)
    return proc.returncode, proc.stdout + proc.stderr


def arm(label, predicted_rc, predicted_in, actual_rc, actual_out):
    ok = actual_rc == predicted_rc and all(s in actual_out for s in predicted_in)
    missing = [s for s in predicted_in if s not in actual_out]
    note = "rc=%d" % actual_rc
    if missing:
        note += " missing=%r" % missing[0]
    print("%-10s %-54s %s" % ("AS PREDICTED" if ok else "NOT AS PREDICTED",
                              label, note))
    return ok


def main():
    results = []
    print("Controls and reverted guards for unrun_checkers.py\n")
    print("-- fixture arms ------------------------------------------------")

    with tempfile.TemporaryDirectory() as td:
        root = build(td)
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F1 CONTROL: the one candidate is named in CI",
                           0, ["RESULT=CLEAN"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        root = build(td, tools=(("alpha_validate.py", CHECKER_BODY),
                                ("beta_validate_scope_arm.py", CHECKER_BODY)))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F2 MUST FAIL: an orphan is planted",
                           1, ["RESULT=ORPHANED (1 of 2)",
                               "beta_validate_scope_arm.py"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        root = build(td, tools=(("helper.py", CHECKER_BODY),))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F4 a file whose name marks nothing is no candidate",
                           2, ["RESULT=UNVERIFIED",
                               "No tracked candidate checkers"], rc, out))


    with tempfile.TemporaryDirectory() as td:
        # Prose naming the orphan must NOT make it look reachable. This arm is
        # the defect the first revision of the checker actually had: its own
        # docstring named both real orphans and it reported neither.
        root = build(td, tools=(("alpha_validate.py", CHECKER_BODY),
                                ("beta_arms.py", CHECKER_BODY)),
                     extra=(("record.py",
                             '"""A record about tools/beta_arms.py."""\n'
                             "# see also tools/beta_arms.py\n"),))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F5 MUST FAIL: named only in a docstring and comment",
                           1, ["RESULT=ORPHANED (1 of 2)", "beta_arms.py"],
                           rc, out))

    with tempfile.TemporaryDirectory() as td:
        # An argument string is where an invocation puts its target, so it
        # survives. Same tree as F5 with the name moved out of the prose.
        root = build(td, tools=(("alpha_validate.py", CHECKER_BODY),
                                ("beta_arms.py", CHECKER_BODY)),
                     extra=(("driver.py",
                             "import subprocess, sys\n"
                             'subprocess.run([sys.executable, '
                             '"tools/beta_arms.py"])\n'),))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F6 an argument string IS reachability",
                           0, ["RESULT=CLEAN"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        # A file that will not tokenise must be left whole, not emptied: an
        # emptied file would make every candidate look orphaned on a parse
        # error -- a finding manufactured from a broken file.
        root = build(td, tools=(("alpha_validate.py", CHECKER_BODY),),
                     extra=(("broken_syntax.py",
                             'def f(  # tools/alpha_validate.py\n'),))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F7 an untokenisable file is kept, not emptied",
                           0, ["RESULT=CLEAN"], rc, out))

    print("\n-- refusal arms: a verdict needs something to have been read ----")

    with tempfile.TemporaryDirectory() as td:
        build(td)
        rc, out = run_checker(CHECKER, [])
        results.append(arm("R1 no root given",
                           2, ["RESULT=UNVERIFIED", "does not default"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        rc, out = run_checker(CHECKER, [os.path.join(td, "absent")])
        results.append(arm("R2 named root does not exist",
                           2, ["RESULT=UNVERIFIED", "not a directory"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        root = build(td, make_tools=False)
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("R3 no tools/ directory",
                           2, ["RESULT=UNVERIFIED", "No tools/"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        root = build(td, make_workflow_dir=False)
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("R4 no .github/workflows directory",
                           2, ["RESULT=UNVERIFIED", "no step could be read"],
                           rc, out))

    with tempfile.TemporaryDirectory() as td:
        root = build(td, workflow=None)
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("R5 workflow directory holds no yml",
                           2, ["RESULT=UNVERIFIED", "holds no"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        root = build(td, workflow="name: tests\non:\n  push:\n    branches: [main]\n")
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("R6 a workflow that parses to no run: step",
                           2, ["RESULT=UNVERIFIED", "no `run:` step"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        root = build(td, extra=(("broken.py", b"\xff\xfe not utf-8\n"),))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("R7 a .py that will not decode",
                           2, ["RESULT=UNVERIFIED", "could not be read"],
                           rc, out))


    print("\n-- arms for three findings an external reviewer reproduced ------")

    for label, record in (
            ("F8 MUST FAIL: parenthesized docstring names the orphan",
             '("""A record about tools/beta_arms.py.""")\n'),
            ("F9 MUST FAIL: two adjacent string literals name the orphan",
             '"""A record about """ "tools/beta_arms.py"\n')):
        with tempfile.TemporaryDirectory() as td:
            root = build(td, tools=(("alpha_validate.py", CHECKER_BODY),
                                    ("beta_arms.py", CHECKER_BODY)),
                         extra=(("record.py", record),))
            rc, out = run_checker(CHECKER, [root])
            results.append(arm(label, 1, ["RESULT=ORPHANED (1 of 2)",
                                          "beta_arms.py"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        # A candidate named only in a STEP NAME is not wired. The first version
        # of the workflow reader swallowed every indented line after `run:`,
        # so writing down that a checker is unwired suppressed the finding.
        wf = ("name: tests\non:\n  push:\n    branches: [main]\njobs:\n"
              "  tests:\n    runs-on: ubuntu-latest\n    steps:\n"
              "      - name: first\n        run: echo hello\n"
              "      - name: TODO wire tools/beta_arms.py\n"
              "        run: echo world\n")
        root = build(td, tools=(("alpha_validate.py", CHECKER_BODY),
                                ("beta_arms.py", CHECKER_BODY)), workflow=wf)
        rc, out = run_checker(CHECKER, [root])
        ok = arm("F10 MUST FAIL: named only in a step name, not a command",
                 1, ["RESULT=ORPHANED (2 of 2)"], rc, out)
        results.append(ok)
        row = [ln for ln in out.splitlines() if ln.startswith("beta_arms.py")]
        named_yes = any("YES" in ln for ln in row)
        results.append(arm("F10b and its `in CI` column says no", 1,
                           ["RESULT=ORPHANED"], 1 if not named_yes else 0,
                           "RESULT=ORPHANED" if not named_yes else ""))

    with tempfile.TemporaryDirectory() as td:
        # A block scalar must still be read, or wiring a checker inside one
        # would look like no wiring at all. This is F10's opposite control.
        wf = ("name: tests\non:\n  push:\n    branches: [main]\njobs:\n"
              "  tests:\n    runs-on: ubuntu-latest\n    steps:\n"
              "      - name: run the suite\n        run: |\n"
              "          set -u\n          python3 tools/alpha_validate.py\n"
              "      - name: next step\n        run: echo done\n")
        root = build(td, workflow=wf)
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F11 a block scalar IS read", 0,
                           ["RESULT=CLEAN"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        root = build(td, tools=(("alpha_validate.py", CHECKER_BODY),
                                ("beta_arms.py", CHECKER_BODY)),
                     untracked=(("scratch.py",
                                 'target = "tools/beta_arms.py"\n'),))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F12 MUST FAIL: an untracked file cannot hide it",
                           1, ["RESULT=ORPHANED (1 of 2)"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        root = build(td, git_init=False)
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("R8 not a Git checkout: refuse, do not walk",
                           2, ["RESULT=UNVERIFIED", "tracked"], rc, out))


    print("\n-- arms for two findings on the repair itself -------------------")

    invoke = ('import subprocess\n'
              'subprocess.run(["python3", "tools/beta_arms.py"])\n')
    two = (("alpha_validate.py", CHECKER_BODY), ("beta_arms.py", CHECKER_BODY))

    with tempfile.TemporaryDirectory() as td:
        root = build(td, tools=two, extra=(("driver.py", invoke),),
                     delete_after=("driver.py",))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("R9 a tracked file absent from disk: refuse",
                           2, ["RESULT=UNVERIFIED", "not on disk"], rc, out))

    # The Unicode pair is one variable: the SAME file with the SAME invocation,
    # differing only in whether the prose before it is ASCII. `ast` reports
    # col_offset in UTF-8 bytes, so mixing bytes and characters shifted the
    # span and ate the invocation -- a FALSE orphan, the class that costs most.
    tail = ('; import subprocess; '
            'subprocess.run(["python3", "tools/beta_arms.py"])\n')
    for label, filler in (("F13 non-ASCII prose must not eat the call after it",
                           "\u00e9" * 80),
                          ("F13b the same file in ASCII, as its control",
                           "a" * 80)):
        with tempfile.TemporaryDirectory() as td:
            root = build(td, tools=two,
                         extra=(("driver.py",
                                 '"""' + filler + '"""' + tail),))
            rc, out = run_checker(CHECKER, [root])
            results.append(arm(label, 0, ["RESULT=CLEAN"], rc, out))


    print("\n-- arms for three findings in the third review round ------------")

    head = ("name: tests\non:\n  push:\n    branches: [main]\njobs:\n"
            "  tests:\n    runs-on: ubuntu-latest\n    steps:\n")
    two = (("alpha_validate.py", CHECKER_BODY), ("beta_arms.py", CHECKER_BODY))

    with tempfile.TemporaryDirectory() as td:
        # A quoted scalar folds across lines. Reading only its first physical
        # line INVENTED an orphan for a valid workflow.
        wf = (head + '      - name: suite\n        run: "python3\n'
              '          tools/alpha_validate.py"\n')
        root = build(td, workflow=wf)
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F15 a folded quoted scalar is read whole",
                           0, ["RESULT=CLEAN"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        # One candidate's name inside a longer one. Wiring the longer must not
        # wire the shorter.
        wf = (head + "      - name: suite\n"
              "        run: python3 tools/not_alpha_validate.py\n")
        root = build(td, tools=(("alpha_validate.py", CHECKER_BODY),
                                ("not_alpha_validate.py", CHECKER_BODY)),
                     workflow=wf)
        rc, out = run_checker(CHECKER, [root])
        ok = arm("F16 MUST FAIL: a suffix collision is not a reference",
                 1, ["RESULT=ORPHANED (1 of 2)", "tools/alpha_validate.py is"],
                 rc, out)
        results.append(ok)



    with tempfile.TemporaryDirectory() as td:
        # Both populations are drawn from the tracked inventory. An untracked
        # candidate is not a candidate: otherwise a local experiment in tools/
        # manufactures an orphan and two identical tracked trees disagree.
        root = build(td, untracked=(("tools/scratch_arms.py", CHECKER_BODY),))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F23 an untracked candidate is not a candidate",
                           0, ["RESULT=CLEAN", "1 candidate"], rc, out))


    print("\n-- arms for the eighth round: the index rule, on two more surfaces")

    with tempfile.TemporaryDirectory() as td:
        # An untracked workflow must not wire a checker for one checkout only.
        extra_wf = (head + "      - name: y\n"
                    "        run: python3 tools/beta_arms.py\n")
        root = build(td, tools=two,
                     untracked=((".github/workflows/scratch.yml", extra_wf),))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F24 MUST FAIL: an untracked workflow is not wiring",
                           1, ["RESULT=ORPHANED (1 of 2)"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        # A tracked workflow missing from disk is a refusal, not an orphan --
        # the same rule as a missing tracked .py, on the workflow surface.
        extra_wf = (head + "      - name: y\n"
                    "        run: python3 tools/beta_arms.py\n")
        root = build(td, tools=two,
                     extra=((".github/workflows/second.yml", extra_wf),),
                     delete_after=(".github/workflows/second.yml",))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("R10 a tracked workflow absent from disk: refuse",
                           2, ["RESULT=UNVERIFIED", "not on disk"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        # A PLAIN scalar folds too. The quoted form was fixed at round two and
        # this one invented an orphan for six more rounds.
        wf = (head + "      - name: suite\n        run: python3\n"
              "          tools/alpha_validate.py\n")
        root = build(td, workflow=wf)
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F25 a folded PLAIN scalar is read whole",
                           0, ["RESULT=CLEAN"], rc, out))

    print("\n-- the declared limitation, pinned so nobody rediscovers it -----")

    with tempfile.TemporaryDirectory() as td:
        # Comment handling was WITHDRAWN after six review rounds: every version
        # of it cut a real invocation and invented an orphan. The tool now
        # removes nothing from a command, so a checker named only in a shell
        # comment reads as wired. This arm asserts that limitation rather than
        # leaving it to be rediscovered as a bug -- and asserts the direction:
        # CLEAN, never a manufactured ORPHANED.
        wf = (head + "      - name: suite\n        run: |\n"
              "          python3 tools/alpha_validate.py\n"
              "          # TODO wire tools/beta_arms.py\n")
        root = build(td, tools=two, workflow=wf)
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F20 DECLARED: a comment-only mention reads as wired",
                           0, ["RESULT=CLEAN", "shell comment"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        # ...and the case that matters more, which is still caught: a step NAME
        # is not a command, so the run-scalar boundary still does the work.
        wf = (head + "      - name: first\n        run: echo hello\n"
              "      - name: TODO wire tools/beta_arms.py\n"
              "        run: python3 tools/alpha_validate.py\n")
        root = build(td, tools=two, workflow=wf)
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F21 MUST FAIL: a step name is still not wiring",
                           1, ["RESULT=ORPHANED (1 of 2)"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        # F26/F27 exist because 54 of 54 arms stayed green across the repair of
        # the run-key column (SEMER, 2026-12-17, reviewing #492): every earlier
        # sibling-name arm writes `- name:` FIRST, so none of them ever placed a
        # sibling key under a `- run:` that opened the step. A fixture suite
        # cannot catch what no fixture has the shape of. Both arms are in the
        # same family as F21 and both fail if the column is measured from the
        # list dash again.
        wf = (head + "      - run: python3 tools/alpha_validate.py\n"
              "        name: TODO wire tools/beta_arms.py\n")
        root = build(td, tools=two, workflow=wf)
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F26 MUST FAIL: sibling name under a `- run:` plain step",
                           1, ["RESULT=ORPHANED (1 of 2)"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        # The block-scalar form of the same shape, wrong on main before the
        # repair as well as after the fold round, so this arm is not a
        # regression test for one round but for the column itself.
        wf = (head + "      - run: |\n"
              "          python3 tools/alpha_validate.py\n"
              "        name: TODO wire tools/beta_arms.py\n")
        root = build(td, tools=two, workflow=wf)
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F27 MUST FAIL: sibling name under a `- run: |` block",
                           1, ["RESULT=ORPHANED (1 of 2)"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        # No step may cut text, so a quoted `#` cannot manufacture an orphan.
        wf = (head + "      - name: suite\n        run: |\n"
              "          printf '%s' 'first\n"
              "          # not a comment'; python3 tools/beta_arms.py\n"
              "          python3 tools/alpha_validate.py\n")
        root = build(td, tools=two, workflow=wf)
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F22 a quoted # can never invent an orphan",
                           0, ["RESULT=CLEAN"], rc, out))

    print("\n-- arms for the ninth round: depth under tools/ (CLAUDE, #655) --")

    # Until 2026-12-18 the candidate rule was `os.path.dirname(rel) == "tools"`,
    # exactly one level, and `tools/engine_link1/run_engine_validate.py` -- a
    # real tool validator, tracked, wired nowhere -- was invisible to the
    # census, which answered CLEAN. These arms pin the widened depth and the
    # boundary that did NOT widen.
    SUB_WF = (WORKFLOW.replace("        run: python3 tools/alpha_validate.py\n",
                               "        run: python3 tools/alpha_validate.py\n"
                               "      - name: the sub-directory checker\n"
                               "        run: python3 tools/sub/beta_validate.py\n"))

    with tempfile.TemporaryDirectory() as td:
        root = build(td, workflow=SUB_WF,
                     extra=(("tools/sub/beta_validate.py", CHECKER_BODY),))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F30 a checker one level down IS a candidate",
                           0, ["RESULT=CLEAN", "2 candidate"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        # The same file, named by nothing. Before the widening this read CLEAN.
        root = build(td, extra=(("tools/sub/gamma_validate.py", CHECKER_BODY),))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F31 MUST FAIL: an orphan one level down is found",
                           1, ["RESULT=ORPHANED (1 of 2)",
                               "tools/sub/gamma_validate.py is named by no"],
                           rc, out))

    with tempfile.TemporaryDirectory() as td:
        # The boundary that must NOT move: a review certificate under a lane
        # directory is reproduced by hand inside a review, not run by a gate.
        # 21 tracked files matched this shape in ARGO-Research on 2026-12-18;
        # counting them would report 21 defects where there are none.
        root = build(td, extra=(("gold-market/reviews/x_validate.py", CHECKER_BODY),))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F32 a lane review certificate is NOT a candidate",
                           0, ["RESULT=CLEAN", "1 candidate"], rc, out))

    with tempfile.TemporaryDirectory() as td:
        # Reachability is measured by NAME, so two candidates sharing a
        # basename cannot be told apart and an orphan could hide behind its
        # namesake. Refuse rather than mis-attribute.
        root = build(td, extra=(("tools/one/dup_validate.py", CHECKER_BODY),
                                ("tools/two/dup_validate.py", CHECKER_BODY)))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("R11 two candidates share a basename: refuse",
                           2, ["RESULT=UNVERIFIED",
                               "tools/one/dup_validate.py, tools/two/dup_validate.py"],
                           rc, out))

    with tempfile.TemporaryDirectory() as td:
        # Self-exclusion must use the candidate's REAL path. Keyed by basename
        # alone, this file would be looked for at tools/<name>, miss itself,
        # and count its OWN argument string as the thing that runs it.
        selfnamer = (CHECKER_BODY
                     + 'USAGE = "python3 tools/sub/delta_validate.py"\n')
        root = build(td, extra=(("tools/sub/delta_validate.py", selfnamer),))
        rc, out = run_checker(CHECKER, [root])
        results.append(arm("F33 MUST FAIL: a checker naming itself is still an orphan",
                           1, ["RESULT=ORPHANED (1 of 2)",
                               "tools/sub/delta_validate.py is named by no"],
                           rc, out))

    print("\n-- guard arms: revert one guard, the behaviour must change ------")

    guards = [
        ("G1 the empty-step refusal removed",
         'if not joined.strip():',
         'if False:',
         "name: tests\non:\n  push:\n    branches: [main]\n",
         1, ["RESULT=ORPHANED"]),
        ("G2 the empty-candidate refusal removed",
         'if not candidates:',
         'if False:',
         WORKFLOW,
         0, ["RESULT=CLEAN"]),
    ]
    source = open(CHECKER, encoding="utf-8").read()

    # G3 is the guard this file exists for. Revert `code_only` to a plain read
    # and the prose tree must stop being a finding -- which is exactly what the
    # checker's first revision did to its own two real orphans.
    anchor = "sources[rel] = code_only(read(path))"
    if anchor not in source:
        print("%-10s %-54s %s" % ("NOT AS PREDICTED",
                                  "G3 the prose-stripping guard removed",
                                  "anchor absent from the checker"))
        results.append(False)
    else:
        with tempfile.TemporaryDirectory() as td:
            mutant = os.path.join(td, "mutant.py")
            with open(mutant, "w", encoding="utf-8") as fh:
                fh.write(source.replace(anchor,
                                        "sources[rel] = read(path)", 1))
            root = build(td, tools=(("alpha_validate.py", CHECKER_BODY),
                                    ("beta_arms.py", CHECKER_BODY)),
                         extra=(("record.py",
                                 '"""A record about tools/beta_arms.py."""\n'
                                 "# see also tools/beta_arms.py\n"),))
            rc, out = run_checker(mutant, [root])
            results.append(arm("G3 the prose-stripping guard removed",
                               0, ["RESULT=CLEAN"], rc, out))
            rc0, out0 = run_checker(CHECKER, [root])
            results.append(arm("G3 -> reverted, the orphan is found again",
                               1, ["RESULT=ORPHANED (1 of 2)"], rc0, out0))

    # G4 and G5 revert the two guards bought from the external review. Each is
    # checked against the fixture that reproduced the defect, so a green arm
    # means that exact reproduction is dead rather than merely absent.
    extra_guards = [
        ("G4 the tracked-inventory guard removed",
         ('    tracked = tracked_files(root, "*.py")',
          "    tracked = [os.path.relpath(os.path.join(d, f), root)\n"
         "               for d, _, fs in os.walk(root) for f in fs\n"
         "               if f.endswith('.py')]"),
         dict(tools=(("alpha_validate.py", CHECKER_BODY),
                     ("beta_arms.py", CHECKER_BODY)),
              untracked=(("scratch.py", 'target = "tools/beta_arms.py"\n'),)),
         0, ["RESULT=CLEAN"], 1, ["RESULT=ORPHANED (1 of 2)"]),
        ("G5 the run-scalar boundary guard removed",
         ("        run_text.append(run_scalars(text))",
          '        run_text.append("\\n".join(\n'
          '            re.findall(r"run:[^\\n]*\\n(?:[ \\t]+[^\\n]*\\n)*", text)))'),
         dict(tools=(("alpha_validate.py", CHECKER_BODY),
                     ("beta_arms.py", CHECKER_BODY)),
              workflow=("name: tests\non:\n  push:\n    branches: [main]\n"
                        "jobs:\n  tests:\n    runs-on: ubuntu-latest\n"
                        "    steps:\n      - name: first\n"
                        "        run: echo hello\n"
                        "      - name: TODO wire tools/beta_arms.py\n"
                        "        run: echo world\n")),
         1, ["RESULT=ORPHANED (1 of 2)"], 1, ["RESULT=ORPHANED (2 of 2)"]),
        ("G6 the missing-tracked-file refusal removed",
         ('            return refuse("Git lists %s as tracked but it is not on disk "',
          '            continue  # arm\n            return refuse("unreachable %s "'),
         dict(tools=(("alpha_validate.py", CHECKER_BODY),
                     ("beta_arms.py", CHECKER_BODY)),
              extra=(("driver.py",
                      'import subprocess\n'
                      'subprocess.run(["python3", "tools/beta_arms.py"])\n'),),
              delete_after=("driver.py",)),
         1, ["RESULT=ORPHANED (1 of 2)"], 2, ["RESULT=UNVERIFIED"]),
        # Three edits, not one. The repair moved the whole span removal onto
        # bytes, and reverting only the first line makes the checker CRASH
        # rather than reproduce the defect -- measured, and the reason this
        # arm takes a list. A mutation that crashes proves the line matters;
        # it does not prove the defect is dead. These three put the checker
        # back in character units everywhere, which is where the defect lived.
        ("G7 the byte-offset guard removed, all three places",
         [('    raw = source.encode("utf-8")', '    raw = source'),
          ('offsets.append(offsets[-1] + len(line.encode("utf-8")))',
           'offsets.append(offsets[-1] + len(line))'),
          ('    return b"".join(out).decode("utf-8", errors="replace")',
           '    return "".join(out)')],
         dict(tools=(("alpha_validate.py", CHECKER_BODY),
                     ("beta_arms.py", CHECKER_BODY)),
              extra=(("driver.py",
                      '"""' + "\u00e9" * 80 + '"""'
                      '; import subprocess; '
                      'subprocess.run(["python3", "tools/beta_arms.py"])\n'),)),
         1, ["RESULT=ORPHANED (1 of 2)"], 0, ["RESULT=CLEAN"]),
                # G9 is RETIRED, superseded rather than kept green. It reverted the
        # quoted-scalar folding condition, and round eight merged quoted and
        # plain folding into one guard because the plain form had been
        # inventing orphans all along. G15 reverts what replaced it.
        ("G10 the filename-boundary guard removed",
         [('        in_ci = bool(name.search(joined))',
           '        in_ci = c in joined'),
          ('                          if k != self_rel and name.search(v))',
           '                          if k != self_rel and c in v)')],
         dict(tools=(("alpha_validate.py", CHECKER_BODY),
                     ("not_alpha_validate.py", CHECKER_BODY)),
              workflow=("name: tests\non:\n  push:\n    branches: [main]\n"
                        "jobs:\n  tests:\n    runs-on: ubuntu-latest\n"
                        "    steps:\n      - name: suite\n"
                        "        run: python3 tools/not_alpha_validate.py\n")),
         0, ["RESULT=CLEAN"], 1, ["RESULT=ORPHANED (1 of 2)"]),
        # G8, G11 and G12 are RETIRED, not kept green. Each guarded a piece of
        # the comment handling that six review rounds showed could not be done
        # without a shell emulator, and that handling was withdrawn rather than
        # patched a fifth time. An arm on a subject that no longer exists is a
        # green light wired to nothing, which is the defect this whole family
        # of tools was written to find.
                ("G13 candidates taken from the directory, not the index",
         ('    cand_pairs = sorted(\n'
          '        (os.path.basename(rel), rel) for rel in tracked\n'
          '        if (rel.split("/")[0] == "tools" and rel.count("/") >= 1\n'
          '            and CHECKER_NAME.search(rel)))\n'
          '    candidates = [base for base, _ in cand_pairs]',
          '    candidates = sorted(f for f in os.listdir(tools_dir)\n'
          '                        if f.endswith(".py") and CHECKER_NAME.search(f))\n'
          '    cand_pairs = [(f, "tools/" + f) for f in candidates]'),
         dict(untracked=(("tools/scratch_arms.py", CHECKER_BODY),)),
         1, ["RESULT=ORPHANED (1 of 2)"], 0, ["RESULT=CLEAN"]),
        ("G14 workflows taken from the directory, not the index",
         ('    wf_files = sorted(set(wf_tracked))',
          '    wf_files = sorted(\n'
          '        os.path.join(WORKFLOW_DIR, f) for f in os.listdir(wf_dir)\n'
          '        if f.endswith(".yml") or f.endswith(".yaml"))'),
         dict(tools=(("alpha_validate.py", CHECKER_BODY),
                     ("beta_arms.py", CHECKER_BODY)),
              untracked=((".github/workflows/scratch.yml",
                          "name: tests\non:\n  push:\n    branches: [main]\n"
                          "jobs:\n  tests:\n    runs-on: ubuntu-latest\n"
                          "    steps:\n      - name: y\n"
                          "        run: python3 tools/beta_arms.py\n"),)),
         0, ["RESULT=CLEAN"], 1, ["RESULT=ORPHANED (1 of 2)"]),
        ("G15 the plain-scalar folding guard removed",
         ('            closing = inline[0] if inline[0] in "\'\\"" else None',
          '            closing = inline[0] if inline[0] in "\'\\"" else "DONE"'),
         dict(workflow=("name: tests\non:\n  push:\n    branches: [main]\n"
                        "jobs:\n  tests:\n    runs-on: ubuntu-latest\n"
                        "    steps:\n      - name: suite\n"
                        "        run: python3\n"
                        "          tools/alpha_validate.py\n")),
         1, ["RESULT=ORPHANED (1 of 1)"], 0, ["RESULT=CLEAN"]),
    ]
    for label, edits, kwargs, mrc, min_, rrc, rin in extra_guards:
        if isinstance(edits, tuple) and isinstance(edits[0], str):
            edits = [edits]
        absent = [old for old, _ in edits if old not in source]
        if absent:
            print("%-10s %-54s %s" % ("NOT AS PREDICTED", label,
                                      "anchor absent from the checker"))
            results.append(False)
            continue
        mutated = source
        for old, new in edits:
            mutated = mutated.replace(old, new, 1)
        with tempfile.TemporaryDirectory() as td:
            mutant = os.path.join(td, "mutant.py")
            with open(mutant, "w", encoding="utf-8") as fh:
                fh.write(mutated)
            root = build(td, **kwargs)
            rc, out = run_checker(mutant, [root])
            results.append(arm(label, mrc, min_, rc, out))
            rc0, out0 = run_checker(CHECKER, [root])
            results.append(arm(label.split()[0] + " -> reverted, the defect is dead",
                               rrc, rin, rc0, out0))

    for label, old, new, workflow, want_rc, want_in in guards:
        if old not in source:
            print("%-10s %-54s %s" % ("NOT AS PREDICTED", label,
                                      "anchor %r absent from the checker" % old))
            results.append(False)
            continue
        with tempfile.TemporaryDirectory() as td:
            mutant = os.path.join(td, "mutant.py")
            with open(mutant, "w", encoding="utf-8") as fh:
                fh.write(source.replace(old, new, 1))
            tools = (("alpha_validate.py", CHECKER_BODY),)
            if label.startswith("G2"):
                tools = (("helper.py", CHECKER_BODY),)
            root = build(td, tools=tools, workflow=workflow)
            rc, out = run_checker(mutant, [root])
            results.append(arm(label, want_rc, want_in, rc, out))
            # and the unmutated checker must NOT behave that way on the same tree
            rc0, out0 = run_checker(CHECKER, [root])
            results.append(arm(label + " -> reverted, refuses again",
                               2, ["RESULT=UNVERIFIED"], rc0, out0))

    good = sum(1 for r in results if r)
    print("\narms: %d | as predicted: %d | not as predicted: %d"
          % (len(results), good, len(results) - good))
    if good != len(results):
        print("RESULT=NOT_DISCRIMINATING")
        return 1
    print("RESULT=DISCRIMINATING on all %d arms." % len(results))
    print("SCOPE: these pin the checker's one finding class, its "
          "prose-is-not-reachability rule, its ten refusals and eleven of its "
          "guards, on constructed fixtures. They are NOT a claim "
          "about any real repository tree, nor that reachability by name implies "
          "a step actually executes the checker.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
