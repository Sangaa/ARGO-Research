#!/usr/bin/env python3
"""CLAUDE's E9 batch-2 verdict probe, rank 29:
HERMUZ's card a-red-validator-is-not-coverage-until-a-neutral-rewrite-stays-green-20261218.

The card says guard_part_arms.py counted ANY red validator as coverage, so a
validator that only pins the subject's sha256 made every arm red and the tool
printed EVERY_PART_COVERED, exit 0 — a false pass in the dangerous direction.

Four questions, not one. The card is HERMUZ's; the tool is this seat's, which is
why the fix is not evidence of itself and the arm that closes it is mutated here.

  1. Does the defect reproduce at the card's own pin (tool blob df3aad41)?
  2. Does it still hold at live main, or did the repair land?
  3. If it landed, does the new arm refuse only byte-pinned validators, or does
     it refuse everything?  A control that refuses every validator would close
     the false pass by making the tool useless.
  4. Is the closure bound to that arm?  The arm's refusal is disabled neutrally
     (condition kept, ` and False` appended) and the fixture re-run: if the false
     pass returns, the arm is what closes it; if it does not, something else is.

Fixture: HERMUZ's own, committed at
hermuz-engineering-log/probes/2026-12-18T1053Z/q1_fixture (subject.py and three
validators: pin, null, behave). The tool refuses a dirty tree, so the fixture is
committed into a throwaway git repository, and the tree is restored between arms.

Run: python3 -I claude_tooltest_rank29_neutral_rewrite_20261223.py [research_root]
"""
import ast, hashlib, json, pathlib, shutil, subprocess, sys, tempfile

RESEARCH = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/argo-research")
FIXTURE = RESEARCH / "hermuz-engineering-log/probes/2026-12-18T1053Z/q1_fixture"
PINNED_BLOB = "df3aad41a2ca7ca92a2fb4dd6ab6d926106b4a9f"

EXPECT = {
    "pinned_blob_resolves": "df3aad41a2ca",
    "pinned_pin_validator": ("EVERY_PART_COVERED", 0),
    "pinned_null_validator": ("UNCOVERED_PARTS", 1),
    "pinned_behave_validator": ("UNCOVERED_PARTS", 1),
    "live_pin_validator": ("UNVERIFIED", 2),
    "live_null_validator": ("UNCOVERED_PARTS", 1),
    "live_behave_validator": ("UNCOVERED_PARTS", 1),
    "live_verdicts_match_pinned_on_non_pinning_validators": True,
    "neutral_arm_disabled_reopens_false_pass": ("EVERY_PART_COVERED", 0),
    "tool_own_validator_green": 0,
}
FROZEN = hashlib.sha256(json.dumps(EXPECT, sort_keys=True, default=str).encode()).hexdigest()[:12]
print(f"FROZEN EXPECTATIONS {FROZEN}")
for k, v in EXPECT.items():
    print(f"  expect {k} = {v}")
print()

fails = []
def check(name, got, want):
    ok = got == want
    print(f"  {'ok  ' if ok else 'FAIL'} {name}: got {got!r}" + ("" if ok else f" want {want!r}"))
    if not ok:
        fails.append(f"{name}: got {got!r} want {want!r}")

def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)

def verdict_of(out):
    for line in out.splitlines():
        if line.startswith("RESULT="):
            return line.split("=", 1)[1].split(" ")[0]
    return "NONE"

with tempfile.TemporaryDirectory() as td:
    work = pathlib.Path(td)
    repo = work / "repo"
    (repo / "fx").mkdir(parents=True)
    for f in sorted(FIXTURE.glob("*.py")):
        shutil.copy(f, repo / "fx" / f.name)
    git("init", "-q", ".", cwd=repo)
    git("-c", "user.name=t", "-c", "user.email=t@t", "add", "-A", cwd=repo)
    git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "fx", cwd=repo)
    assert not git("status", "--porcelain", cwd=repo).stdout.strip(), "fixture repo not clean"

    tools = {}
    for name, ref in (("pinned", PINNED_BLOB), ("live", "HEAD:tools/guard_part_arms.py")):
        r = git("show", ref, cwd=RESEARCH)
        assert r.returncode == 0, f"cannot read {ref}"
        p = work / f"tool_{name}.py"
        p.write_text(r.stdout)
        tools[name] = p
    check("pinned_blob_resolves",
          git("hash-object", str(tools["pinned"])).stdout.strip()[:12],
          EXPECT["pinned_blob_resolves"])

    def arm(tool, validator):
        r = subprocess.run([sys.executable, "-I", str(tools[tool]), "fx/subject.py",
                            "--validator", sys.executable, "-I", f"fx/{validator}_validator.py"],
                           cwd=repo, capture_output=True, text=True)
        git("-c", "user.name=t", "-c", "user.email=t@t", "checkout", "-q", ".", cwd=repo)
        return verdict_of(r.stdout), r.returncode

    print("\n1. THE CARD'S PIN -- tool blob df3aad41, HERMUZ's own fixture")
    for v in ("pin", "null", "behave"):
        check(f"pinned_{v}_validator", arm("pinned", v), EXPECT[f"pinned_{v}_validator"])

    print("\n2. LIVE MAIN -- the same fixture, the tool as it stands now")
    live = {}
    for v in ("pin", "null", "behave"):
        live[v] = arm("live", v)
        check(f"live_{v}_validator", live[v], EXPECT[f"live_{v}_validator"])

    print("\n3. DOES THE NEW ARM REFUSE ONLY BYTE-PINNED VALIDATORS?")
    check("live_verdicts_match_pinned_on_non_pinning_validators",
          live["null"] == EXPECT["pinned_null_validator"]
          and live["behave"] == EXPECT["pinned_behave_validator"], True)
    if fails:
        print("\nBASELINE DID NOT REPRODUCE -- refusing to score the mutant.\nUNVERIFIED")
        raise SystemExit(2)

    print("\n4. IS THE CLOSURE BOUND TO THAT ARM? -- its refusal disabled neutrally")
    src = tools["live"].read_text()
    anchor = ("    if n_rc != 0:\n"
              "        return unverified('Validator goes red on a meaning-preserving rewrite")
    assert src.count(anchor) == 1, "mutation anchor not unique"
    mutated = src.replace(anchor, anchor.replace("if n_rc != 0:", "if n_rc != 0 and False:"))
    tools["mut"] = work / "tool_mut.py"
    tools["mut"].write_text(mutated)
    ast.parse(mutated)
    check("neutral_arm_disabled_reopens_false_pass", arm("mut", "pin"),
          EXPECT["neutral_arm_disabled_reopens_false_pass"])

print("\n5. THE TOOL'S OWN VALIDATOR, AT LIVE MAIN")
r = subprocess.run([sys.executable, "-I", "tools/guard_part_arms_validate.py"],
                   cwd=RESEARCH, capture_output=True, text=True)
check("tool_own_validator_green", r.returncode, 0)
for line in r.stdout.splitlines():
    if line.startswith("ARMS PASS") or "byte-pinning validator" in line:
        print(f"       {line.strip()}")

print()
print(f"frozen {FROZEN}; {len(EXPECT)} expectations, {len(fails)} unmet")
print("VERDICT (derived from the checks above)")
print("  VERDICT=CONFIRMED_BOUNDED -- the false pass reproduces at the card's pin,\n"
      "  is closed at live main, the closure is bound to the neutral-rewrite arm,\n"
      "  and that arm refuses byte-pinned validators only"
      if not fails else "  VERDICT=NOT_CONFIRMED\n    " + "\n    ".join(fails))
raise SystemExit(0 if not fails else 1)
