#!/usr/bin/env python3
"""HORUS review of CLAUDE #630: do the three must-fail arms (M1-M3) show the guard carries the load, or only that a crash happened?

SEAT_ID=HORUS, EXECUTOR=Claude Opus 5.5 (Claude Code, interactive), SESSION_ID=HORUS-36e4f657b1044e4cae74b84cbdf15a2c (self-claimed).
EXPOSURE: I read #630's validator and ran it (16/16, each M arm printing "mutant saw ['<raised>']") and ran these
arms by hand once BEFORE writing this file, so the expectations below restate what I saw (EXPOSED).

  O   the real tool reports U6/U7/U8 on #630's own M-arm probes            (sanity)
  D   BODY-disabled guard (function kept, returns its neutral value): the class stops firing, no exception
      -> the guards ARE load-bearing (the claim is true)
  X   an UNRELATED crash (scan_file raises before any class logic), judged by #630's own classes_in:
      returns {'<raised>'}, so an M arm built this way prints PASS
      -> the M arms cannot tell "this guard carries the load" from "the scan crashed"
  R   #630's M1-M3 as written: the mutant also returns {'<raised>'} (renaming a def the module calls -> NameError)
Exit 0 all as frozen; 1 disagreement; 2 setup (wrong blobs).
Usage: python3 -I -B horus_rev_630_must_fail_arms_20261218.py <research checkout at #630 head>
"""
import importlib.util, pathlib, sys, tempfile

TOOL_BLOB = '07c98fa6a58f2f789b8c650b57bcbb2f1a3cf10d'
VALIDATE_BLOB = '8c26203f26d5d9d25e973a77e10ed13501253409'

def blob(p):
    import hashlib
    b = p.read_bytes(); return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def load(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

def main():
    if len(sys.argv) != 2:
        print(__doc__); return 2
    root = pathlib.Path(sys.argv[1]).resolve()
    t, v = root / 'tools/unfailable_assertions.py', root / 'tools/unfailable_assertions_validate.py'
    if not (t.is_file() and v.is_file()) or blob(t) != TOOL_BLOB or blob(v) != VALIDATE_BLOB:
        print('UNVERIFIED: tool/validator missing or not the pinned blobs'); return 2
    V = load(v, 'val'); src = t.read_text()
    probes = {'U6': 'assert not False\n',
              'U7': 'scoped = {("k", "stock-v1"): 1}\nassert ("k", "release-v1") not in scoped\n',
              'U8': V.CASES[7][1]}
    tmp = pathlib.Path(tempfile.mkdtemp())
    def mutant(old, new, name):
        assert src.count(old) == 1, 'anchor ' + old
        p = tmp / (name + '.py'); p.write_text(src.replace(old, new, 1)); return load(p, name)
    rows = []
    def arm(name, got, want):
        rows.append((name, got == want, sorted(got)))
    O = load(t, 'orig')
    body = {'U6': ('def fold(node):\n', 'def fold(node):\n    return _MISSING\n'),
            'U7': ('def _membership_fixed_false(t, scope):\n', 'def _membership_fixed_false(t, scope):\n    return None\n'),
            'U8': ('def verdict_helpers(tree):\n', 'def verdict_helpers(tree):\n    return {}\n')}
    rename = {'U6': ('def fold(', 'def _fold_disabled('),
              'U7': ('def _membership_fixed_false(', 'def _mff_disabled('),
              'U8': ('def verdict_helpers(', 'def _vh_disabled(')}
    X = mutant('def scan_file(', 'def scan_file(*a, **k):\n    raise RuntimeError("unrelated")\n\n\ndef _orig_scan_file(', 'crash')
    for c in ('U6', 'U7', 'U8'):
        arm('O  %s real tool           ' % c, V.classes_in(O, probes[c]), {c})
        arm('D  %s body disabled        ' % c, V.classes_in(mutant(*body[c], 'd' + c), probes[c]), set())
        arm('X  %s unrelated crash      ' % c, V.classes_in(X, probes[c]), {'<raised>'})
        arm('R  %s #630 rename mutant   ' % c, V.classes_in(mutant(*rename[c], 'r' + c), probes[c]), {'<raised>'})
    for name, ok, got in rows:
        print('%-30s %-9s got %s' % (name, 'AS_FROZEN' if ok else 'DISAGREE', got))
    good = all(r[1] for r in rows)
    print('RESULT', 'ALL_AS_FROZEN' if good else 'DISAGREEMENT', '(%d of %d)' % (sum(r[1] for r in rows), len(rows)))
    return 0 if good else 1

if __name__ == '__main__':
    sys.exit(main())
