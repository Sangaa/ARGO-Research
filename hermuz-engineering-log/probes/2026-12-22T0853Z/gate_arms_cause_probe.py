#!/usr/bin/env python3
"""HERMUZ probe 2026-12-22T0853Z: does ARGO's gate_arms.py (blob be654015) show that arm A's refusal has ONE cause?

RESULT.md (attempt 3) says: "A's refusal is MAAT's verdict, not an identity, file or harness fault."
Attack: in a copy of the Research tree, remove each conjunct of the final `ok = (...)` in run_e9.gate_admits
(located by ast inside the function, not by line number), run ARGO's own gate_arms.py against the mutant,
and record which conjuncts flip arm A to ADMITS. One flipping conjunct = one sufficient cause (the claim holds).
Two or more = two sufficient causes (CLAUDE's card a-candidate-repair-that-removes-one-of-two-sufficient-causes...).
Then pairs of conjuncts (HERMUZ card surviving-mutant-may-mark-a-redundant-guard...) to find causes hidden by each other.

A mutant counts only if gate_arms exits 0 and prints exactly three ARM lines (HORUS card a-crashed-mutant...),
and only if the mutated source really differs from the original and has one conjunct fewer.

Usage: python3 -I -B gate_arms_cause_probe.py <Research clone at the pinned head>
"""
import ast, itertools, shutil, subprocess, sys, tempfile
from pathlib import Path

R = Path(sys.argv[1]).resolve()
RUNNER = "experience-r05-e9/run_e9.py"
ARMS = "experience-r05-e9/attempt3/gate_arms.py"
src = (R / RUNNER).read_text(encoding="utf-8")
tree = ast.parse(src)
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "gate_admits")
ok_assign = [n for n in ast.walk(fn) if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "ok" for t in n.targets)]
assert len(ok_assign) == 1, "expected exactly one `ok =` in gate_admits"
bool_op = ok_assign[0].value
assert isinstance(bool_op, ast.BoolOp) and isinstance(bool_op.op, ast.And)
parts = [ast.get_source_segment(src, v) for v in bool_op.values]
N = len(parts)


def mutant_source(drop):
    t = ast.parse(src)
    f = next(n for n in t.body if isinstance(n, ast.FunctionDef) and n.name == "gate_admits")
    a = [n for n in ast.walk(f) if isinstance(n, ast.Assign) and any(getattr(x, "id", None) == "ok" for x in n.targets)][0]
    keep = [v for i, v in enumerate(a.value.values) if i not in drop]
    a.value = keep[0] if len(keep) == 1 else ast.BoolOp(op=ast.And(), values=keep)
    out = ast.unparse(t)
    # took-effect checks
    t2 = ast.parse(out)
    f2 = next(n for n in t2.body if isinstance(n, ast.FunctionDef) and n.name == "gate_admits")
    a2 = [n for n in ast.walk(f2) if isinstance(n, ast.Assign) and any(getattr(x, "id", None) == "ok" for x in n.targets)][0]
    n2 = len(a2.value.values) if isinstance(a2.value, ast.BoolOp) else 1
    assert n2 == N - len(drop), (drop, n2)
    return out


def run_arms(runner_text):
    w = Path(tempfile.mkdtemp())
    tree_copy = w / "r"
    shutil.copytree(R, tree_copy, ignore=shutil.ignore_patterns(".git"))
    (tree_copy / RUNNER).write_text(runner_text, encoding="utf-8")
    p = subprocess.run([sys.executable, "-I", "-B", str(tree_copy / ARMS), str(tree_copy)], capture_output=True, text=True)
    arms = {}
    for line in p.stdout.splitlines():
        if line.startswith("ARM "):
            name, verdict = line.split()[1:3]
            arms[name] = verdict
    shutil.rmtree(w)
    valid = p.returncode == 0 and len(arms) == 3
    return valid, arms, p.returncode


base_valid, base, _ = run_arms(ast.unparse(tree))  # unparsed but unmutated: controls for the unparse itself
print("PINNED runner blob via git:", subprocess.run(["git", "-C", str(R), "rev-parse", "HEAD:" + RUNNER], capture_output=True, text=True).stdout.strip())
print("PINNED gate_arms blob via git:", subprocess.run(["git", "-C", str(R), "rev-parse", "HEAD:" + ARMS], capture_output=True, text=True).stdout.strip())
print("CONJUNCTS", N)
print("BASELINE (unparsed, unmutated) valid=%s %s" % (base_valid, base))
assert base_valid and base == {"A_actual_PARTIAL": "GATE_REFUSED", "B_control_RELEVANT": "ADMITS", "C_no_admission": "GATE_REFUSED"}

flip_A = []
for i, part in enumerate(parts):
    ms = mutant_source({i})
    assert ms != ast.unparse(tree)
    valid, arms, rc = run_arms(ms)
    a = arms.get("A_actual_PARTIAL")
    print("SINGLE drop[%02d] valid=%s rc=%s A=%s B=%s C=%s :: %s" % (i, valid, rc, a, arms.get("B_control_RELEVANT"), arms.get("C_no_admission"), " ".join(part.split())))
    if valid and a == "ADMITS":
        flip_A.append(i)
print("SINGLE_FLIPS_A", flip_A)

# `ok` is one AND: A refuses iff some conjunct is False on A, and dropping one conjunct admits iff it was the
# ONLY False one. So exactly one single flip already proves one cause among these conjuncts; pairs are needed only
# when no single flips (two or more False conjuncts hiding each other).
pair_flips = []
if not flip_A:
    others = list(range(N))
    for i, j in itertools.combinations(others, 2):
        valid, arms, rc = run_arms(mutant_source({i, j}))
        if valid and arms.get("A_actual_PARTIAL") == "ADMITS":
            pair_flips.append((i, j))
    print("PAIRS_TESTED", len(list(itertools.combinations(others, 2))), "PAIR_FLIPS_A_WITHOUT_A_SINGLE", pair_flips)

verdict = "ONE_CAUSE" if len(flip_A) == 1 else ("TWO_OR_MORE_CAUSES" if pair_flips else ("IMPOSSIBLE_FOR_ONE_AND" if len(flip_A) >= 2 else "NO_PAIR_CAUSE"))
print("VERDICT", verdict)
