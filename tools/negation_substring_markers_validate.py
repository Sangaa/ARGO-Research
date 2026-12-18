#!/usr/bin/env python3
"""Arms for negation_substring_markers.py. Exit 0 only if every arm behaves as predicted.

V1 known positive (the HORUS #530 shape): 'BOUNDED' needle + 'UNBOUNDED' literal -> flagged.
V2 known positive with a digit: 'LEFTOVER 1' needle + 'LEFTOVER 12' literal -> flagged.
V3 word-boundary safe: 'PASS' needle + 'PASS 9/9' and 'RESULT PASS' literals -> not flagged.
V4 needle not a literal (`x in line`) -> not counted.
V5 mutant: the boundary test removed (any containment counts) -> V3 must now flag (guard is load-bearing).
V9 real shape of the pre-fix #530 validator: needles in a list, matched as `n in out`, file prints UNBOUNDED -> flagged (indirect).
V10 `name in ('P1', 'P15')` is equality against a tuple -> not flagged.
V11 docstring prose mentioning UNBOUNDED is not a container -> not flagged.
V12 a named set used for equality (`node.id in RETURNS`) is not a needle source (revision 2).
V13 a loop over strings whose variable is used for `.get(k)`, not `in`, is not a needle source.
V6 CLI on no root -> exit 2 UNVERIFIED; V7 CLI on a dir with no .py -> exit 2; V8 unparsable file -> exit 2.
"""
import importlib.util, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / 'negation_substring_markers.py'


def load(path):
    spec = importlib.util.spec_from_file_location('m%d' % id(path), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cli(*args):
    p = subprocess.run([sys.executable, '-I', '-B', str(TOOL), *map(str, args)], capture_output=True, text=True)
    return p.returncode, p.stdout


def main():
    t = load(TOOL)
    pos1 = "print('UNBOUNDED')\nok = 'BOUNDED' in line\n"
    pos2 = "print('LEFTOVER 12')\nok = 'LEFTOVER 1' in line\n"
    safe = "print('PASS 9/9'); print('RESULT PASS')\nok = 'PASS' in line\n"
    nonlit = "print('UNBOUNDED')\nok = x in line\n"
    real530 = ("arms = [('P1', ['RESULT PASS', 'BOUNDED']), ('M5', ['UNBOUNDED'])]\n"
               "for name, needles in arms:\n    held = all(n in out for n in needles)\n")
    eqtuple = "if name.split()[0] in ('P1', 'P15'):\n    pass\n"
    namedeq = "RETURNS = {'print', 'len'}\nprint('sprint lens')\nok = node.id in RETURNS\n"
    getloop = "print('origins')\nfor k in ('ref', 'origin'):\n    v = d.get(k)\n"
    docprose = '"""Prints UNBOUNDED when slow."""\nok = \'BOUNDED\' in line\n'

    res = [
        ('V1 BOUNDED inside UNBOUNDED flagged', len(t.scan_source(pos1)) == 1),
        ('V2 LEFTOVER 1 inside LEFTOVER 12 flagged', len(t.scan_source(pos2)) == 1),
        ('V3 word-boundary matches not flagged', t.scan_source(safe) == []),
        ('V4 non-literal needle not counted', t.scan_source(nonlit) == []),
        ('V9 real #530 shape (indirect) flagged', any(r[1] == 'BOUNDED' and 'indirect' in r[4] for r in t.scan_source(real530))),
        ('V10 tuple equality not flagged', t.scan_source(eqtuple) == []),
        ('V11 docstring prose not a container', t.scan_source(docprose) == []),
        ('V12 named set used for equality not a needle source', t.scan_source(namedeq) == []),
        ('V13 loop var used for .get(), not in, not a needle source', t.scan_source(getloop) == []),
    ]
    src = TOOL.read_text()
    anchor = "        if _same_class(before, needle[0]) or _same_class(after, needle[-1]):\n"
    assert src.count(anchor) == 1, 'anchor not unique'
    d = Path(tempfile.mkdtemp())
    mut = d / 'mutant.py'
    mut.write_text(src.replace(anchor, "        if True:\n", 1))
    m = load(mut)
    assert m.scan_source is not t.scan_source
    res.append(('V5 mutant without boundary test flags V3 (load-bearing)', len(m.scan_source(safe)) > 0))
    rc, out = cli()
    res.append(('V6 no root -> 2 UNVERIFIED', rc == 2 and 'UNVERIFIED' in out))
    e = Path(tempfile.mkdtemp())
    (e / 'notes.txt').write_text('x')
    rc, out = cli(e)
    res.append(('V7 no .py read -> 2', rc == 2 and 'UNVERIFIED' in out))
    b = Path(tempfile.mkdtemp())
    (b / 'bad.py').write_text('def (:\n')
    (b / 'good.py').write_text(safe)
    rc, out = cli(b)
    res.append(('V8 unparsable file -> 2, named', rc == 2 and 'UNPARSED' in out and 'bad.py' in out))
    for name, ok in res:
        print('%-58s %s' % (name, 'as predicted' if ok else 'NOT AS PREDICTED'))
    good = all(ok for _, ok in res)
    print('ARMS %s %d/%d' % ('PASS' if good else 'FAIL', sum(ok for _, ok in res), len(res)))
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
