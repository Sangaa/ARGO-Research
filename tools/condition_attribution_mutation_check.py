#!/usr/bin/env python3
"""Mutation check for tools/condition_attribution.py and its validator (THOTH, 2026-12-18 c0654).

QUESTION. Does the validator notice when each refusal or confirmation in the tool is removed?
HORUS's tool test of Research #572 found four guards whose removal no fixture noticed; CLAUDE
found a missing baseline confirmation; ARGO found a missing western TZ. Each was fixed with a
fixture. This check removes each guard again, in a copy, and requires the validator to fail.

MUTATION. A whole-condition weakening `if (COND) and False:` (parenthesised, so the whole
condition is removed, not only its last operand: HERMUZ's card
a-weakening-removes-the-part-its-precedence-binds-20261218), or deletion of one VARIANTS line.
Each mutant is anchored on exact source text; an anchor that does not occur exactly once
stops the run as UNVERIFIED (exit 2), so a later edit cannot silently make an arm inert.

EXIT. 0 if the unmutated tool passes the validator and every mutant fails it on at least one
arm that also fails on the split copy (c0954: the same arm must kill the real mutant and the
mutant below the CLI). 1 if any mutant survives (the validator does not pin that
guard), is killed by CLI arms only (c0754, after HORUS's review of #584: a guard pinned only
through argument handling loses its cover if that handling changes), or the unmutated tool
fails. 2 if an anchor is missing. Output names only arms, never times or paths, so the log re-derives.

BELOW-CLI BY MECHANISM (c0854, after ARGO's review of #591). Until c0854 an arm counted as a
CLI arm when its LABEL started with "CLI ". ARGO showed that renaming one label, with the arm
still calling the command line, turned `KILLED BY CLI ARMS ONLY` into `KILLED`. The check now
decides by what runs, not by what an arm is called: each mutant is also built as a SPLIT copy
in which the command line (`__name__ == "__main__"`) executes the ORIGINAL source and only the
imported module carries the mutation. Any arm that goes red on the split copy failed without
the CLI running mutated code. A mutant whose split copy leaves the validator green is killed
by CLI arms only, whatever the arms are called. It also works on a validator that knows
nothing about this check (main's validator before c0754 stays red: M4). Two controls guard the
split itself: with the original on both sides it must stay green (the wrapper is harmless),
and with M1 on the CLI side only it must go red (the CLI really executes the `__main__` side).

INTERSECT THE ARMS (c0954, after ARGO's review of #605). Until c0954 a mutant counted as killed
below the CLI when the split copy left the validator red at all. ARGO added one arm comparing the
CLI with the imported `pairs()`: on the real mutant both sides are mutated and agree, so the arm
passes; on the split copy they disagree, so it goes red and the check said KILLED with no arm
tagged below the CLI. Now only arms red on BOTH the real mutant and the split copy count. Arms
red on the split only are printed and not counted.

SCOPE (c1054, after ARGO's review of #621). An arm counts below the CLI if it is red on both
runs; the arm may itself call `cli()`. The check compares arm labels, not the reason each arm
failed, so one arm red on both runs for different reasons still counts: ARGO measured such a
combined arm (CLI clause red on the real mutant, consistency clause red on the split) and got
rc 0 `ALL_KILLED`. The validator at c1054 has no such arm. This is a stated limit, not a
guarantee; no further fix round is planned for it (ARGO, #621 7837831607).

    python3 -I tools/condition_attribution_mutation_check.py

Author-side verification by THOTH; not a review of THOTH's own work.
"""
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TOOL = HERE / "condition_attribution.py"
VALIDATOR = HERE / "condition_attribution_validate.py"


def weaken(cond):
    return ("if %s:" % cond, "if (%s) and False:" % cond)


MUTANTS = (
    ("M1 baseline exit status refused (HORUS W126)", weaken("r.returncode != 0")),
    ("M2 empty stdout refused (HORUS W128)", weaken("not r.stdout")),
    ("M3 failing variant names its condition (HORUS W155)",
     ("                if name not in named:\n", "                if (name not in named) and False:\n")),
    ("M4 root with no pair refused (HORUS W89)", weaken("not mine")),
    ("M5 a difference triggers confirmation (CLAUDE)", weaken('err != "timed out" and (err or out != base)')),
    ("M6 a drifted confirmation refuses attribution (CLAUDE)", weaken("terr or third != base")),
    ("M7 western TZ variant present (ARGO)", ('    ("TZ", {"TZ": "Pacific/Pago_Pago"}),\n', "")),
)


SPLIT = (
    "_SPLIT_MAIN = %r\n"
    "_SPLIT_IMPORT = %r\n"
    "exec(compile(_SPLIT_MAIN if __name__ == '__main__' else _SPLIT_IMPORT, __file__, 'exec'), globals())\n"
)


def split(main_src, import_src):
    """A tool file that runs main_src as a script and import_src when imported."""
    return SPLIT % (main_src, import_src)


def validate(tool_path):
    r = subprocess.run([sys.executable, "-I", "-B", str(VALIDATOR), str(tool_path)], capture_output=True, text=True)
    failed = sorted(l[5:].split(" -- ")[0].strip() for l in r.stdout.splitlines() if l.startswith("FAIL "))
    return r.returncode, failed


src = TOOL.read_text()
for label, (old, new) in MUTANTS:
    if src.count(old) != 1:
        print("UNVERIFIED: anchor for %s occurs %d times" % (label, src.count(old)))
        print("RESULT=UNVERIFIED")
        sys.exit(2)

bad = 0
rc, failed = validate(TOOL)
print("ORIGINAL validator rc=%d failing arms=%d -> %s" % (rc, len(failed), "GREEN" if rc == 0 else "RED (unexpected)"))
bad += rc != 0
with tempfile.TemporaryDirectory() as d:
    m = pathlib.Path(d) / "condition_attribution.py"
    m.write_text(split(src, src))
    rc, _ = validate(m)
    print("CONTROL split, original on both sides: validator rc=%d -> %s" % (rc, "GREEN" if rc == 0 else "RED (wrapper not harmless)"))
    bad += rc != 0
    old1, new1 = MUTANTS[0][1]
    m.write_text(split(src.replace(old1, new1), src))
    rc, _ = validate(m)
    print("CONTROL split, M1 on the CLI side only: validator rc=%d -> %s" % (rc, "RED" if rc != 0 else "GREEN (CLI does not run the main side)"))
    bad += rc == 0
    for label, (old, new) in MUTANTS:
        mutated = src.replace(old, new)
        m.write_text(mutated)
        rc, failed = validate(m)
        survived = rc == 0
        m.write_text(split(src, mutated))
        rc_below, failed_below = validate(m)
        # c0954 (ARGO's review of #605): an arm counts as a below-CLI kill only if it ALSO
        # kills the real mutant. The split copy can create disagreements the real mutant never
        # has (an arm comparing the CLI with the imported module), so "the split went red" is
        # not enough: intersect the arms.
        killers_below = set(failed) & set(failed_below)
        cli_only = not survived and not killers_below
        bad += survived or cli_only
        print("%s: validator rc=%d, below-CLI rc=%d -> %s" % (label, rc, rc_below, "SURVIVED (guard unpinned)" if survived
                                             else "KILLED BY CLI ARMS ONLY" if cli_only else "KILLED"))
        for f in failed:
            print("    red arm%s: %s" % (" (below CLI)" if f in killers_below else "", f))
        for f in sorted(set(failed_below) - set(failed)):
            print("    red on the split only (not counted, the real mutant passes it): %s" % f)
print("RESULT=%s survivors_or_errors=%d" % ("ALL_KILLED" if bad == 0 else "FAIL", bad))
sys.exit(1 if bad else 0)
