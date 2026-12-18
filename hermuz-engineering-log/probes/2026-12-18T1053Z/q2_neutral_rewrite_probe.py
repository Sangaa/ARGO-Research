#!/usr/bin/env python3
"""Q2: does the session suite stay GREEN on a meaning-preserving byte change of each kernel tool?
Neutral mutant: every operand of every BoolOp wrapped in parentheses, spliced by position
(same splice as guard_part_arms.without), and ast.dump(mutant) == ast.dump(original) asserted.
Restores bytes after each arm and asserts sha256 both ways. HERMUZ, 2026-12-18."""
import ast, hashlib, subprocess, sys
from pathlib import Path
repo = Path(sys.argv[1]).resolve(); suite = sys.argv[2]
SUBJ = ["session_decision","session_cycle_guard","session_checkpoint_store","session_checkpoint_resume",
        "session_command_receipt","session_receipt_review","session_recovery_route",
        "session_capability_probe","session_experience_applicability","install_session_kernel",
        "run_portable_session_pilot"]
def sha(b): return hashlib.sha256(b).hexdigest()
def neutral(src):
    tree = ast.parse(src); lines = src.splitlines(keepends=True); starts=[0]
    for l in lines: starts.append(starts[-1]+len(l))
    def at(ln,col): return starts[ln-1]+len(lines[ln-1].encode()[:col].decode())
    spans=[]
    for n in ast.walk(tree):
        if isinstance(n, ast.BoolOp):
            for v in n.values: spans.append((at(v.lineno,v.col_offset), at(v.end_lineno,v.end_col_offset)))
    # wrap innermost-safe: apply from the end, skip overlapping spans
    out=src; last=None
    for s,e in sorted(set(spans), key=lambda x:(-x[0], x[1])):
        if last is not None and e > last: continue
        out = out[:s]+"("+out[s:e]+")"+out[e:]; last=s
    return out, len(spans)
if len(sys.argv) > 3: SUBJ = sys.argv[3].split(",")
fails=0
for name in SUBJ:
    f = repo/"tools"/(name+".py"); raw=f.read_bytes(); src=raw.decode()
    mut, n = neutral(src)
    if n == 0 or mut == src:
        print(f"SKIP  {name}: no BoolOp operand to wrap"); continue
    assert ast.dump(ast.parse(mut)) == ast.dump(ast.parse(src)), name
    f.write_bytes(mut.encode())
    try:
        for c in (repo/"tools"/"__pycache__").glob(name+".*"): c.unlink()
        p = subprocess.run([suite, str(repo)], capture_output=True, text=True, timeout=600)
    finally:
        f.write_bytes(raw); assert sha(f.read_bytes()) == sha(raw)
    verdict = "GREEN" if p.returncode == 0 else "RED"
    if p.returncode: fails += 1
    print(f"{verdict:5} {name}: {n} operands re-wrapped, AST identical, suite rc={p.returncode} {p.stdout.strip()}")
print(f"RESULT neutral-rewrite red subjects={fails}")
