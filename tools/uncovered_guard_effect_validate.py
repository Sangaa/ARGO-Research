#!/usr/bin/env python3
"""Does uncovered_guard_effect.py itself discriminate?

Each arm builds a throwaway tool-and-validator pair with a known shape and
checks that the probe returns the verdict that shape earns. The arms that
matter most are the must-fail ones: they delete a guard from the probe and
require this file to go red. A validator nothing can break measures nothing.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent


def _load():
    spec = importlib.util.spec_from_file_location(
        'uge', HERE / 'uncovered_guard_effect.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# A tool whose guard REALLY matters: without it, a tree with a marker file
# reads NONE instead of FOUND. Line 8 is the `if hits:` guard.
TOOL_EFFECT = '''import pathlib, sys
def main(argv):
    root = pathlib.Path(argv[1])
    hits = [p.name for p in root.rglob("*.marker")]
    if hits:
        print("RESULT=FOUND", len(hits))
        return 1
    print("RESULT=NONE")
    return 0
raise SystemExit(main(sys.argv))
'''

# Real defence in depth: the second guard is REDUNDANT with the first and
# produces the IDENTICAL verdict, so weakening the first changes no answer.
# The first version of this fixture had the second guard print a different
# verdict, which is not depth at all -- the probe correctly read EFFECT and
# the FAIL was the fixture's, not the probe's.
TOOL_DEPTH = '''import pathlib, sys
def main(argv):
    root = pathlib.Path(argv[1])
    hits = [p.name for p in root.rglob("*.marker")]
    if hits:
        print("RESULT=FOUND", len(hits))
        return 1
    if len(hits) > 0:
        print("RESULT=FOUND", len(hits))
        return 1
    print("RESULT=NONE")
    return 0
raise SystemExit(main(sys.argv))
'''

VAL_GREEN = 'import sys; sys.exit(0)\n'
VAL_RED = 'import sys; sys.exit(1)\n'


def _pair(d: pathlib.Path, tool_src: str, val_src: str, name='t.py'):
    tools = d / 'tools'
    tools.mkdir(exist_ok=True)
    (tools / name).write_text(tool_src)
    (tools / name.replace('.py', '_validate.py')).write_text(val_src)
    subject = tools / 'subject'
    subject.mkdir(exist_ok=True)
    (subject / 'a.marker').write_text('x')
    return tools / name, tools / name.replace('.py', '_validate.py')


def arm(mod, tool_src, val_src, line, subjects_rel, want, label, rows):
    with tempfile.TemporaryDirectory() as dn:
        d = pathlib.Path(dn)
        tool, val = _pair(d, tool_src, val_src)
        subs = subjects_rel if subjects_rel is not None else []
        r = mod.probe(tool, val, line, [str(tool.parent / s) for s in subs])
        got = r['verdict']
        # the tool must be left exactly as written
        intact = tool.read_text() == tool_src
    ok = (got == want) and intact
    rows.append(ok)
    print('  %-58s got %-12s want %-12s %s%s'
          % (label, got, want, 'PASS' if ok else 'FAIL',
             '' if intact else '  [TOOL LEFT MUTATED]'))
    return ok


def run(mod) -> list:
    rows = []
    print('ARMS')
    arm(mod, TOOL_EFFECT, VAL_GREEN, 5, ['subject'], 'EFFECT',
        'A1 guard changes the verdict, validator green -> EFFECT', rows)
    arm(mod, TOOL_EFFECT, VAL_RED, 5, ['subject'], 'UNVERIFIED',
        'A2 validator already red with NO mutation -> UNVERIFIED', rows)
    arm(mod, TOOL_DEPTH, VAL_GREEN, 5, ['subject'], 'NO_EFFECT',
        'A3 a second guard behind it -> NO_EFFECT', rows)
    arm(mod, TOOL_EFFECT, VAL_GREEN, 5, None, 'UNVERIFIED',
        'A4 no subject given -> UNVERIFIED, not NO_EFFECT', rows)
    arm(mod, TOOL_EFFECT, VAL_GREEN, 2, ['subject'], 'UNVERIFIED',
        'A5 the line is not an if/elif -> UNVERIFIED', rows)
    arm(mod, TOOL_EFFECT, VAL_GREEN, 9999, ['subject'], 'UNVERIFIED',
        'A6 the line is past the end of the file -> UNVERIFIED', rows)
    rows.append(same_in_batch(mod))
    rows.append(survives_a_kill(mod))
    return rows


def same_in_batch(mod) -> bool:
    """A7. The batch must answer the same as one guard at a time.

    Taking the baseline once per tool is only the same measurement if it IS
    the same measurement. `uncovered_guards.py` was bitten by the opposite --
    a guard that read COVERED alone and UNCOVERED as the eleventh of twelve,
    from stale bytecode -- so this is the control that failure earned.
    """
    with tempfile.TemporaryDirectory() as dn:
        d = pathlib.Path(dn)
        tool, val = _pair(d, TOOL_EFFECT, VAL_GREEN)
        subs = [str(tool.parent / 'subject')]
        one = [mod.probe(tool, val, n, subs)['verdict'] for n in (5, 2)]
        many = [r['verdict'] for r in mod.probe_many(tool, val, [5, 2], subs)]
        intact = tool.read_text() == TOOL_EFFECT
    single_copy = 'probe_many' in (mod.probe.__doc__ or '')
    ok = one == many and intact and single_copy
    print('  %-58s %s  (alone %s / batch %s)'
          % ('A7 the batch answers the same as one at a time',
             'PASS' if ok else 'FAIL', one, many))
    return ok


def survives_a_kill(mod) -> bool:
    """A8. A killed run must leave nothing mutated, and the next run repairs it.

    Measured on 2026-12-18: a SIGTERM to a running probe left a tool mutated
    on disk, because `finally` does not unwind for a signal. Two things are
    checked here, because they cover different kills:

      * the sidecar holds the ORIGINAL bytes while a mutation is live, so a
        SIGKILL -- which no handler can catch -- is still recoverable;
      * `_recover_orphans` actually puts such a file back and clears the
        sidecar, rather than reporting the problem and continuing past it.
    """
    with tempfile.TemporaryDirectory() as dn:
        d = pathlib.Path(dn)
        tool, _ = _pair(d, TOOL_EFFECT, VAL_GREEN)
        # simulate exactly what a SIGKILL leaves behind
        side = mod._sidecar_for(tool)
        side.write_bytes(TOOL_EFFECT.encode())
        tool.write_text(TOOL_EFFECT.replace('if hits:', 'if (hits) and False:'))
        damaged = tool.read_text() != TOOL_EFFECT
        names = mod._recover_orphans(tool.parent)
        repaired = tool.read_text() == TOOL_EFFECT
        cleared = not side.exists()
        named = tool.name in names
    ok = damaged and repaired and cleared and named
    print('  %-58s %s  (damaged %s, repaired %s, sidecar cleared %s, named %s)'
          % ('A8 a killed run is recovered by the next one',
             'PASS' if ok else 'FAIL', damaged, repaired, cleared, named))
    return ok


def must_fail(rows) -> list:
    """Remove a guard from the probe and require this file to notice."""
    print()
    print('MUST-FAIL ARMS (each deletes a guard; a green here is the defect)')
    src = (HERE / 'uncovered_guard_effect.py').read_text()
    cases = [
        ("if rcv_base != 0:", "if False:",
         'M1 the no-mutation control -> A2 must stop reading UNVERIFIED'),
        ("if not subjects:", "if False:",
         'M2 the empty-subject refusal -> A4 must stop reading UNVERIFIED'),
        ("if target.read_bytes() != original:", "if False:",
         'M3 the orphan repair -> A8 must stop reading repaired'),
    ]
    out = []
    for needle, repl, label in cases:
        if src.count(needle) != 1:
            print('  %-58s SKIP (anchor appears %d times)' % (label, src.count(needle)))
            out.append(False)
            continue
        with tempfile.TemporaryDirectory() as dn:
            p = pathlib.Path(dn) / 'uge_mut.py'
            p.write_text(src.replace(needle, repl))
            spec = importlib.util.spec_from_file_location('uge_mut', p)
            m = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(m)
            except Exception as e:
                print('  %-58s SKIP (mutant will not import: %s)' % (label, e))
                out.append(False)
                continue
            sub = []
            if 'orphan repair' in label:
                broke = not survives_a_kill(m)
            elif 'control' in label:
                broke = not arm(m, TOOL_EFFECT, VAL_RED, 5, ['subject'],
                                'UNVERIFIED', '   (probing mutant)', sub)
            else:
                broke = not arm(m, TOOL_EFFECT, VAL_GREEN, 5, None,
                                'UNVERIFIED', '   (probing mutant)', sub)
        print('  %-58s %s' % (label, 'PASS  [the guard is load-bearing]' if broke
                              else 'FAIL  [removing it changed nothing]'))
        out.append(broke)
    return out


def main() -> int:
    mod = _load()
    rows = run(mod)
    rows += must_fail(rows)
    ok = sum(1 for r in rows if r)
    print()
    print('ARMS PASS %d/%d' % (ok, len(rows)))
    return 0 if ok == len(rows) else 1


if __name__ == '__main__':
    raise SystemExit(main())
