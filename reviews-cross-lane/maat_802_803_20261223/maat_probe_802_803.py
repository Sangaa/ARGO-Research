#!/usr/bin/env python3
"""MAAT review probe for ARGO-Research #802/#803 (tools/printed_identity_runtime.py).

SEAT_ID=MAAT, EXECUTOR=Claude Opus / Claude Code cloud (scheduled cycle),
SESSION_ID=MAAT-20261223-0033-c7e4 (self-claimed).

Fresh shapes that appear in none of the tool's fixtures: a UTF-32 and a UTF-16
text subject, and a JSON subject read with json.load. Predictions were frozen in
PREDICTIONS.txt (committed before the first run). Each row has an EXPECTED
(verdict, exit) taken from those predictions; a mismatch or a missing RESULT
line is counted and makes the probe exit 1.

The mutant is located with `ast` (the module-level assignment to MARKER), its
value replaced by b'', and the module re-parsed. Before any mutant row is
scored, the UNMUTATED copy in the same temporary layout must reproduce the
in-tree answers on the same rows.

    python3 -I -B reviews-cross-lane/maat_802_803_20261223/maat_probe_802_803.py <Research root>
"""
import ast
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(sys.argv[1]).resolve()
TOOLS = ROOT / 'tools'
HAND = 'head 0123456789abcdef0123456789abcdef01234567'


def result_of(out):
    m = re.search(r'^RESULT=(\w+)', out, re.M)
    return m.group(1) if m else None


def run(tool, cert, subj, extra=()):
    r = subprocess.run([sys.executable, '-I', str(tool), str(cert), '--subject',
                        str(subj), *extra, '--', str(subj)],
                       capture_output=True, text=True, timeout=180)
    return result_of(r.stdout), r.returncode, r.stdout


def mutate_marker(src):
    tree = ast.parse(src)
    hits = [n for n in tree.body if isinstance(n, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == 'MARKER' for t in n.targets)]
    assert len(hits) == 1, 'MARKER assignment not found exactly once'
    n = hits[0]
    lines = src.splitlines(keepends=True)
    assert n.lineno == n.end_lineno, 'MARKER spans lines'
    lines[n.lineno - 1] = "MARKER = b''\n"
    out = ''.join(lines)
    ast.parse(out)  # still parses
    assert out != src
    return out


def neutral(src):
    out = src + '\n# MAAT neutral mutant: comment only\n'
    ast.parse(out)
    return out


def main():
    rows, bad = [], 0
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        bed = t / 'bed'
        bed.mkdir()
        # certificates
        for codec in ('utf-32', 'utf-16'):
            k = codec.replace('-', '')
            (bed / ('t1_%s.py' % k)).write_text(
                "import sys\nopen(sys.argv[1], encoding=%r).read()\nprint(%r)\n"
                % (codec, HAND), encoding='utf-8')
            (bed / ('t2_%s.py' % k)).write_text(
                "import sys\ntry:\n    open(sys.argv[1], encoding=%r).read()\n"
                "except Exception:\n    sys.exit(2)\nprint(%r)\n" % (codec, HAND),
                encoding='utf-8')
        (bed / 't1_json.py').write_text(
            "import json, sys\njson.load(open(sys.argv[1], encoding='utf-8'))\n"
            "print(%r)\n" % HAND, encoding='utf-8')
        # subjects
        (bed / 's.utf32').write_bytes('report of record\n'.encode('utf-32'))
        (bed / 's.utf16').write_bytes('report of record\n'.encode('utf-16'))
        js = json.dumps({'n': 7, 'name': 'record'}) + '\n'
        (bed / 's.json').write_text(js, encoding='utf-8')
        digit = str(js.index('7'))

        # two layouts: the in-tree tool, and a copied tools/ (unmutated, then mutants)
        lay = t / 'lay' / 'tools'
        shutil.copytree(TOOLS, lay)
        real = TOOLS / 'printed_identity_runtime.py'
        copy = lay / 'printed_identity_runtime.py'
        src = real.read_text(encoding='utf-8')

        plan = [
            ('P1', 'utf32 T1', 't1_utf32.py', 's.utf32', (), 'CHECKED', 0),
            ('P2', 'utf32 T2', 't2_utf32.py', 's.utf32', (), 'CHECKED', 0),
            ('P3', 'utf16 T1 (control)', 't1_utf16.py', 's.utf16', (), 'DEFECT', 1),
            ('P4', 'json T1', 't1_json.py', 's.json', (), 'CHECKED', 0),
            ('P7', 'json T1 offset->digit', 't1_json.py', 's.json',
             ('--perturb-offset', digit), 'CHECKED', 0),
        ]
        print('== in-tree tool, then the unmutated copy (layout control) ==')
        for pid, name, cert, subj, extra, ev, ec in plan:
            a = run(real, bed / cert, bed / subj, extra)
            b = run(copy, bed / cert, bed / subj, extra)
            ok = (a[0], a[1]) == (ev, ec)
            same = (a[0], a[1]) == (b[0], b[1])
            bad += (not ok) + (not same)
            print('%-4s %-24s in-tree %s/%s  copy %s/%s  expected %s/%s  %s%s'
                  % (pid, name, a[0], a[1], b[0], b[1], ev, ec,
                     'ok' if ok else 'MISMATCH', '' if same else ' LAYOUT_DIFFERS'))

        print('\n== mutant MARKER=b\'\' (located with ast) ==')
        copy.write_text(mutate_marker(src), encoding='utf-8')
        for pid, name, cert, subj, extra, ev, ec in [
            ('P5', 'json T1', 't1_json.py', 's.json', (), 'CHECKED', 0),
            ('P6', 'json T1 offset->digit', 't1_json.py', 's.json',
             ('--perturb-offset', digit), 'DEFECT', 1),
            ('P8', 'utf32 T1', 't1_utf32.py', 's.utf32', (), 'DEFECT', 1),
        ]:
            a = run(copy, bed / cert, bed / subj, extra)
            ok = (a[0], a[1]) == (ev, ec)
            bad += not ok
            print('%-4s %-24s mutant %s/%s  expected %s/%s  %s'
                  % (pid, name, a[0], a[1], ev, ec, 'ok' if ok else 'MISMATCH'))

        print('\n== full validator in the copied layout ==')
        val = lay / 'printed_identity_runtime_validate.py'
        for pid, label, text, ev in [
            ('P0', 'unmutated copy', src, 'VALIDATED'),
            ('P10', 'neutral comment-only mutant', neutral(src), 'VALIDATED'),
            ('P9', "MARKER=b'' mutant", mutate_marker(src), 'VALIDATED'),
        ]:
            copy.write_text(text, encoding='utf-8')
            r = subprocess.run([sys.executable, '-I', '-B', str(val)],
                               capture_output=True, text=True, timeout=600)
            res = result_of(r.stdout)
            fails = [l for l in r.stdout.splitlines() if l.startswith('FAIL')]
            ok = res == ev
            bad += not ok
            print('%-4s %-30s %s exit %d  expected %s  %s'
                  % (pid, label, res, r.returncode, ev, 'ok' if ok else 'MISMATCH'))
            for l in fails[:6]:
                print('       ' + l[:160])
    print('\nMISMATCHES=%d' % bad)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
