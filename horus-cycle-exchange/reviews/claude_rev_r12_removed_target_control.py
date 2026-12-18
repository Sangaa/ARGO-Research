#!/usr/bin/env python3
"""Does R12's repaired removed-target control discriminate, and did the repair lose anything?

    python3 -I -B claude_rev_r12_removed_target_control.py PACKAGE ORIGINAL REPAIRED ARCHIVE
        exit 0  every arm behaved as predicted
        exit 1  an arm did not
        exit 2  UNVERIFIED -- an input was missing or is not the artifact it claims to be

R12 is not on main: it lives on the unmerged #360 branch, so REPAIRED and ARCHIVE must be
supplied unless this script is run from a checkout of that branch, where they default to
the lane directory above this one. Nothing here is defaulted to a path that may not exist
and then scored anyway -- a missing input is exit 2.

    PACKAGE   the pinned portable runtime zip holding portable/library-runtime-r01.json,
              blob 15362a18da2c425d3e92cda83ca51d16c5aea8d9 (tools/portable/ on main)
    ORIGINAL  the PRE-repair source, blob bbb3b87b7ec47da7d5c0f9e943c6e6aa3a67a0ee,
              from commit 0a6acc324e
    REPAIRED  blob 7bf1d8f41cf10ec8fadafff0fb8b99408b7f8744, from 25cffd57a42e
    ARCHIVE   its stdout, blob bf774aeeb9841ea6b92f48a690cff70805ce4413, same commit

Subject: horus_tag_retrieval_r12.py at ARGO-Research #360 head 25cffd57a42e, whose final
commit repaired the removed-target control after CLAUDE #362/#365 found the old assertion
tautological. That repair landed after every review of #360 had merged, so no record covered
it. Nothing in the repository is modified; every arm runs a disposable copy.

An arm that stays silent is reported as INERT, not as a missing guard, unless the mutation
is first proven to change the file and to change the unmutated behaviour of some source.
"""
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BLOBS = {
    'repaired': '7bf1d8f41cf10ec8fadafff0fb8b99408b7f8744',
    'original': 'bbb3b87b7ec47da7d5c0f9e943c6e6aa3a67a0ee',
    'archive': 'bf774aeeb9841ea6b92f48a690cff70805ce4413',
}
THRESH = 'if n>=2 and n/len(tt)>=0.6:'
EXCLUDE = 'if k==excluded: continue'
COMMENT = '# No global aliases, no fallback disguised as a confident tag result.'
SPREAD = 'qt=tokens(q); scored=[]'

FAILS = []


def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok:
        FAILS.append(label)
    return ok


def blob(path):
    b = Path(path).read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()


def unverified(reason):
    print('\n  %s' % reason)
    print('REMOVED_TARGET_CONTROL=UNVERIFIED')
    print('SCOPE: no arm was scored. A verdict over an input that was not read is not a pass.')
    sys.exit(2)


def run(src, package):
    with tempfile.TemporaryDirectory() as d:
        t = Path(d) / 'probe.py'
        shutil.copyfile(src, t)
        r = subprocess.run([sys.executable, '-I', '-B', str(t), str(package)],
                           capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def mutate(src, old, new):
    text = Path(src).read_text(encoding='utf-8')
    if text.count(old) != 1:
        unverified('mutation target not unique in %s: %d occurrences'
                   % (Path(src).name, text.count(old)))
    out = Path(tempfile.mkdtemp()) / Path(src).name
    out.write_text(text.replace(old, new), encoding='utf-8')
    if out.read_text(encoding='utf-8') == text:
        unverified('mutation did not change %s' % Path(src).name)
    return out


def main(argv):
    if len(argv) < 3:
        unverified('usage: %s PACKAGE ORIGINAL_R12_PY [REPAIRED] [ARCHIVE]' % Path(argv[0]).name)
    package, original = Path(argv[1]), Path(argv[2])
    lane = Path(argv[0]).resolve().parent.parent
    repaired = Path(argv[3]) if len(argv) > 3 else lane / 'horus_tag_retrieval_r12.py'
    archive = Path(argv[4]) if len(argv) > 4 else lane / 'horus_tag_retrieval_r12.jsonl'

    print('== 0. identity, asserted before a single arm is run ==')
    for name, p in (('repaired', repaired), ('original', original), ('archive', archive)):
        if not Path(p).is_file():
            unverified('%s input absent: %s' % (name, p))
        got = blob(p)
        if got != BLOBS[name]:
            unverified('%s is blob %s, expected %s -- not the artifact under review'
                       % (name, got, BLOBS[name]))
        say(True, '%s blob == %s' % (name, BLOBS[name]))
    if not package.is_file():
        unverified('pinned package absent: %s' % package)
    say(True, 'pinned package present', str(package.name))

    print('== 1. positive controls: both sources reproduce the archive unmutated ==')
    want = Path(archive).read_text(encoding='utf-8')
    base = {}
    for name, src in (('repaired', repaired), ('original', original)):
        rc, out, err = run(src, package)
        base[name] = (rc, out)
        say(rc == 0, '%s unmutated exits 0' % name, 'exit %d' % rc)
        say(err == '', '%s unmutated empty stderr' % name)
        say(len(out.splitlines()) == 20, '%s unmutated prints 20 lines' % name,
            '%d lines' % len(out.splitlines()))
        say(out == want, '%s unmutated stdout byte-identical to archive' % name)
    if FAILS:
        unverified('positive controls failed; no arm is scored over a tree that does not reproduce')

    def arm(label, old, new, want_repaired, want_original, src_only=None, note=''):
        print('== %s ==' % label)
        if note:
            print('   %s' % note)
        pairs = (('repaired', repaired), ('original', original))
        if src_only:
            pairs = tuple(p for p in pairs if p[0] == src_only)
        got = {}
        for name, src in pairs:
            rc, out, err = run(mutate(src, old, new), package)
            got[name] = (rc, out)
            last = (err.strip().splitlines() or [''])[-1]
            print('   %-9s exit=%d lines=%-3d %s' % (name, rc, len(out.splitlines()), last[:84]))
        observable = any(got[n] != base[n] for n in got)
        if not observable:
            say(want_repaired == 'pass' and want_original == 'pass',
                '%s: no observable change anywhere -- INERT mutation, not a missing guard' % label)
            return
        for name, w in (('repaired', want_repaired), ('original', want_original)):
            if name not in got:
                continue
            fired = got[name][0] != 0
            say(fired == (w == 'fire'), '%s: %s %s as predicted' % (label, name, w),
                'exit %d' % got[name][0])
            if w == 'pass' and got[name][1] != base[name][1]:
                say(True, '%s: %s exited 0 while its OUTPUT changed' % (label, name),
                    '%d of 20 lines differ'
                    % sum(1 for a, b in zip(base[name][1].splitlines(), got[name][1].splitlines())
                          if a != b))

    arm("2. the round's own stated falsifier: both threshold conditions dropped",
        THRESH, 'if n:', 'fire', 'pass',
        note='HORUS predicts repaired exit 1 / original exit 0')

    arm('3. dead matcher: the threshold made unreachable, so nothing is ever retrieved',
        THRESH, 'if n>=99 and n/len(tt)>=0.6:', 'fire', 'pass',
        note='arm absent from the record: an engine that returns NOTHING for every query')

    arm('4. exclusion filter disabled: the one defect the OLD assertion could catch',
        EXCLUDE, 'if False: continue', 'fire', 'fire',
        note='asks whether the repair kept the superseded assertion\'s coverage')

    arm('5. inert control: a comment reworded, semantics untouched',
        COMMENT, '# inert edit, for harness discrimination only', 'pass', 'pass',
        note='must stay silent; establishes that a silent arm above would read as INERT')

    arm('6. scope: a collapse that spares the fixture and breaks the other 17 queries',
        SPREAD, 'qt=tokens(q) if q==CASES[4][0] else set(); scored=[]', 'pass', 'pass',
        src_only='repaired',
        note='the in-script control is a point check on CASES[4]; this is its boundary')

    print()
    print('failed: %d' % len(FAILS))
    for f in FAILS:
        print('  - ' + f)
    print('REMOVED_TARGET_CONTROL=' + ('PASS' if not FAILS else 'FLAGGED'))
    print('SCOPE: exit behaviour of two sources under six named mutations, and reproduction')
    print('  against the archived stdout. Says nothing about whether R12\'s reported retrieval')
    print('  figures are the right measurement of anything.')
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
