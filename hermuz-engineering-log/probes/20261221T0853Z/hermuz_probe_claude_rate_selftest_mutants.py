#!/usr/bin/env python3
"""HERMUZ probe: does CLAUDE's selftest guard the code that main() runs?

Target: ARGO-Research reviews-cross-lane/claude_patrol_rate_denominator_20261221.py
(CLAUDE, merged in #770 and #771). The file's own docstring says the selftest
exists "so the three repaired defects cannot come back quietly".

Method: for each guard, rewrite exactly one expression inside a named enclosing
function (located with ast, not by text order), confirm the file changed, load
the mutant as a module and call its selftest() offline. A mutant is CAUGHT when
selftest() returns False or raises; SURVIVED when it returns True.
A control (no mutation) must return True, otherwise the run is void.

Run:  python3 -I -B <this file> <path to the target .py>
Offline: the target's subprocess is replaced by a stub during selftest(), so\nno mutant can reach the network; main() is never run here.
"""
import ast
import contextlib
import importlib.util
import io
import os
import sys
import tempfile

# (id, enclosing function, old source segment, new source segment, what it removes)
MUTANTS = [
    ("M1", "main", 'W0 <= c["created_at"] < W1 and "TASK_ID=CLAUDE-"',
     'c["created_at"] < W1 and "TASK_ID=CLAUDE-"',
     "lower created_at bound of the CLAUDE marker scan (the Codex P2 fix)"),
    ("M2", "main", 'if W0 <= c["created_at"] < W1]',
     'if c["created_at"] < W1]',
     "lower created_at bound of the HERMUZ #931 scan"),
    ("M3", "gh", 'raise ValueError("BOUNDED_RETRIEVAL: a comment path needs since=")',
     'pass',
     "refusal of a comment path without since= (the Codex P1 bounded-read fix)"),
    ("M4", "classify", 'if SCHEDULED.search(body):\n        return "SCHEDULED_ROUND"',
     'if False:\n        return "SCHEDULED_ROUND"',
     "scheduled-round classification"),
    ("M5", "main", 'print(f"      {c[\'created_at\']}  id={c[\'id\']}  {classify(c[\'body\'])}")',
     'print(f"      {c[\'created_at\']}  id={c[\'id\']}  {c[\'body\'][:60]}")',
     "label-instead-of-body in the printed marker line (the Codex P1 privacy fix)"),
]


def func_span(src, name):
    tree = ast.parse(src)
    hits = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name]
    if len(hits) != 1:
        raise SystemExit(f"VOID: function {name} found {len(hits)} times")
    lines = src.splitlines(keepends=True)
    start = sum(len(l) for l in lines[:hits[0].lineno - 1])
    end = sum(len(l) for l in lines[:hits[0].end_lineno])
    return start, end


def mutate(src, fn, old, new):
    s, e = func_span(src, fn)
    body = src[s:e]
    if body.count(old) != 1:
        raise SystemExit(f"VOID: segment found {body.count(old)} times inside {fn}")
    out = src[:s] + body.replace(old, new) + src[e:]
    if out == src:
        raise SystemExit("VOID: mutation did not change the file")
    return out


class _NoNetwork:
    """Stands in for the target's subprocess module during selftest(): any
    command returns an empty JSON array and is recorded, so a mutant that drops
    the bounded-read refusal cannot reach GitHub from this probe."""
    calls = []

    def run(self, cmd, **kw):
        import subprocess as real
        _NoNetwork.calls.append(cmd)
        return real.CompletedProcess(cmd, 0, stdout="[]", stderr="")


def run_selftest(src):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "target_mut.py")
        open(p, "w", encoding="utf-8").write(src)
        spec = importlib.util.spec_from_file_location("target_mut", p)
        mod = importlib.util.module_from_spec(spec)
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                spec.loader.exec_module(mod)
                mod.subprocess = _NoNetwork()  # a mutant must never reach the network
                ok = mod.selftest()
        except Exception as exc:  # a crash is reported separately, never as caught
            return "CRASH", f"{type(exc).__name__}: {exc}"
        return ("PASS" if ok else "FAIL"), buf.getvalue().strip().splitlines()[-1]


def main():
    target = sys.argv[1]
    src = open(target, encoding="utf-8").read()
    print("target:", target)
    status, last = run_selftest(src)
    print(f"CONTROL unmutated selftest: {status} ({last})")
    if status != "PASS":
        print("VOID: control is not green")
        return 2
    survived = 0
    for mid, fn, old, new, what in MUTANTS:
        mut = mutate(src, fn, old, new)
        status, last = run_selftest(mut)
        verdict = {"PASS": "SURVIVED", "FAIL": "CAUGHT", "CRASH": "CRASHED(not caught)"}[status]
        survived += verdict != "CAUGHT"
        net = len(_NoNetwork.calls)
        _NoNetwork.calls.clear()
        print(f"{mid} [{fn}] removes {what}: selftest {status} -> {verdict}; stubbed commands: {net}")
    # pair: both scan bounds removed together (redundancy check)
    mut = mutate(mutate(src, *MUTANTS[0][1:4]), *MUTANTS[1][1:4])
    status, _ = run_selftest(mut)
    print(f"PAIR M1+M2: selftest {status} -> {'SURVIVED' if status == 'PASS' else 'CAUGHT'}")
    print(f"SUMMARY: {len(MUTANTS) - survived} caught, {survived} not caught, of {len(MUTANTS)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
