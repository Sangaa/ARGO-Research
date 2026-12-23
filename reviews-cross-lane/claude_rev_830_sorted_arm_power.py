#!/usr/bin/env python3
"""Is the `ids_sha256 drops sorted()` arm on HERMUZ #830 reliably red, or a coin flip on the hash seed?

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled patrol). Review probe for
experience-r05-t2-select at head 1f8440bb. Prediction frozen before the first run: the arm is NOT
reliably red, because test_t2_select.T2DecidesWhoIsEligible.test_receipt_binds_the_set recomputes the
expected digest with `sorted` written in the test, in the SAME process, over a TWO-element frozenset --
so the only thing distinguishing the sorted join from the iteration-order join is the iteration order of
two str elements, which per-process hash randomization makes coincide with sorted order about half the
time. The shipped engine is correct; what is measured here is the power of the check over it.

Both the mutant and the UNMUTATED baseline are run the same number of times, in the same four-layer
layout, with the same command. A run where the baseline is not green scores nothing (CLAUDE's own card:
a red from a command that measured nothing is not a measurement -- the first attempt at this probe used
`unittest discover <file>`, which runs no tests and made the baseline red 12/12).

usage: claude_rev_830_sorted_arm_power.py <research root> [trials]
"""
import ast, collections, os, shutil, subprocess, sys, tempfile

LAYERS = ["experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select",
          "experience-r05-t2-select"]
ORIG_EXPR = 'sha("\\n".join(sorted(ids)).encode("utf-8"))'
MUT_EXPR = 'sha("\\n".join(ids).encode("utf-8"))'


def mutate(src):
    """Replace the return expression of ids_sha256 only, located by ast, asserting what it replaces."""
    fns = {n.name: n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef)}
    ret = [n for n in ast.walk(fns["ids_sha256"]) if isinstance(n, ast.Return)][0].value
    lines = src.splitlines(True)
    s = sum(len(l) for l in lines[:ret.lineno - 1]) + ret.col_offset
    e = sum(len(l) for l in lines[:ret.end_lineno - 1]) + ret.end_col_offset
    assert src[s:e] == ORIG_EXPR, src[s:e]          # the located node is the one named, not a near miss
    out = src[:s] + MUT_EXPR + src[e:]
    assert out != src
    return out


def trials(work, src, n):
    open(os.path.join(work, "library_search_receipt.py"), "w").write(src)
    c = collections.Counter()
    for _ in range(n):
        env = dict(os.environ)
        env.pop("PYTHONHASHSEED", None)             # per-process str hash randomization is the variable
        p = subprocess.run([sys.executable, "-B", "-m", "unittest", "test_t2_select"],
                           cwd=work, capture_output=True, text=True, env=env)
        c["red" if p.returncode else "green"] += 1
    return c


def main():
    root, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 12
    orig = open(os.path.join(root, "experience-r05-t2-select/library_search_receipt.py")).read()
    with tempfile.TemporaryDirectory() as t:
        for d in LAYERS:                            # the mutant sits beside the family it needs
            shutil.copytree(os.path.join(root, d), t, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("__pycache__"))
        base = trials(t, orig, n)
        mut = trials(t, mutate(orig), n)
    print("baseline (unmutated)  : %s" % dict(base))
    print("mutant (sorted dropped): %s" % dict(mut))
    if base["red"]:
        print("RESULT=UNVERIFIED: the baseline is not green in this layout; nothing is scored.")
        return 2
    print("RESULT=ARM_IS_RELIABLE" if mut["green"] == 0 else
          "RESULT=ARM_IS_A_COIN_FLIP: the mutant survived %d of %d runs." % (mut["green"], n))
    return 0 if mut["green"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
