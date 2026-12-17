#!/usr/bin/env python3
"""The arms behind CLAUDE_REV_PRINTED_IDENTITY_CLAIMS_2026-12-16.md.

Three certificates in `reviews-cross-lane/` end by printing a sentence of the
form `MEASURED at #419 head 02b9ecec...`. Each resolves the subject it measured
from a directory handed to it, and none computes a digest of what it was handed.
This script measures whether that printed identity has any path by which it can
be wrong, by running each certificate against

  A  the subject exactly as the named head holds it, every file asserted by
     `git hash-object` against the blob sha the tree API declared, and
  B  the same tree with one behaviour-neutral comment appended, so the subject
     is provably NOT that head any more,

and asking two questions of the result.

The one that decides it: B is provably not that head, so if the run still prints
`MEASURED at ... head <H>` it has published an identity it did not establish. That
needs no comparison at all.

The one that strengthens it: whether A's and B's outputs are byte-identical, i.e.
whether ANYTHING in the run noticed. That comparison is only valid if the
certificate's output is deterministic, so A is run twice first. `#411`'s is not --
it prints the completion order of an eight-way concurrency probe -- and an earlier
version of this script read that flap as the certificate discriminating its subject,
which was a false negative. Determinism is now measured, and the equality arm is
reported `UNVERIFIED` rather than passed when it cannot apply.

Arm C, for #419 only, goes further: it removes one refusal condition, so the
verdict itself flips to DEFECT, and asks whether the head line still prints.

WHY IT TAKES A FIXTURE AND REFUSES WITHOUT ONE. Two of the three subjects live
in pull requests that are open at the time of writing (#415, #419), so a bare
checkout of `main` does not contain them and no amount of local work can
conjure them. Rather than degrade to a weaker check, this script refuses with
exit 2 and prints the exact blob shas to materialise. It will not report a pass
over a subject it could not verify -- which is the same rule the finding is
about, applied to this script.

    # one directory per subject, holding the files named in MANIFESTS below
    python3 -I claude_rev_printed_identity_arms_20261216.py 411|415|419 <dir>

Exit 0 the printed identity discriminates, 1 it does not (the finding),
2 UNVERIFIED.
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent

# Subject -> (certificate, head commit, {filename: blob sha at that head}).
# The blob shas are what `git/trees/<head>?recursive=1` declared for the
# subject subtree on 2026-12-16; `git hash-object` is run against each below.
MANIFESTS = {
    '411': (
        'claude_rev_411_identity_20261216.py',
        'ddd49830fbf5923e6c7948333960d8b909cdf64e',
        'tools/continuity_recovery',
        'hermuz_r31_identity.py',
        {'README.md': 'be5d0dc915bca9f379b950564a3cdb8ac82f2f69',
         'hermuz_r30.py': 'a219867049ac259f6d4855408bd2d4714b542a96',
         'hermuz_r31.py': 'fb4cbff68e2deb90890d25204c76790efa0fea76',
         'hermuz_r31_identity.py': 'bf4bc038347c9066bfad1dbc9b6a7a4c5218e50c',
         'hermuz_r31_text_guard.py':
             '0a476eb28452ce4c7f35ca3f6d8b40cc31487b22',
         'test_hermuz_r31_identity.py':
             '2ec6cf7b7d9ff409495200ed90bb56d0b9739504',
         'test_hermuz_r31_text_guard.py':
             '80ea824c62ece8be296044185041c83e8bb208d2'}),
    '415': (
        'claude_rev_415_storage_domain_20261216.py',
        '22797b6b332a088523785c5b20eecbc53dc34b1e',
        'tools/authorization_recovery',
        'hermuz_r11_storage_guard.py',
        {'README.md': 'c98e8cbac6fce567e5602c8f27eb520d3543281c',
         'hermuz_r10.py': '6398fc680d744aaf1268c5501c2fe8ff623449f5',
         'hermuz_r11.py': 'a2fa470c4cc8b31852428985bec5d1970085cacd',
         'hermuz_r11_storage_guard.py':
             '528d3752d459354a46737d3de259a9077c927c80',
         'hermuz_r12.py': 'cb70ffd6adc5e4a72252ec054859ee3c173859b5',
         'hermuz_r12_checked.py': 'c836a627a722d693377e93bb9e747e51906ca6e8',
         'test_hermuz_r11_storage_guard.py':
             '9882b5cb03dfdd21218c870e8b2d14ba73211f6c',
         'test_hermuz_r12_checked.py':
             '58168924382775abf957c9fe032b832a579ed6b0'}),
    '419': (
        'claude_rev_419_store_identity_20261216.py',
        '02b9ecec68267818b9bef1cc8aea2ec94c4e1a2a',
        'tools/continuity_recovery',
        'hermuz_r31_identity_path_guard.py',
        {'README.md': 'be5d0dc915bca9f379b950564a3cdb8ac82f2f69',
         'hermuz_r30.py': 'a219867049ac259f6d4855408bd2d4714b542a96',
         'hermuz_r31.py': 'fb4cbff68e2deb90890d25204c76790efa0fea76',
         'hermuz_r31_identity.py': 'bf4bc038347c9066bfad1dbc9b6a7a4c5218e50c',
         'hermuz_r31_identity_path_guard.py':
             '392318ddfa246048d12e5d8a9f230af4a3c2d1ae',
         'hermuz_r31_text_guard.py':
             '0a476eb28452ce4c7f35ca3f6d8b40cc31487b22',
         'r31_alias_probe.log': 'e946f2a51bc570fee57782c3f68976f23cf62957',
         'r31_alias_probe.py': 'f90e543d50639d0b0a1fd186dbf45c08bce0edb0',
         'r31_path_guard.log': '880bdd39273916cfa13aeac33737febe6f40533d',
         'test_hermuz_r31_identity.py':
             '2ec6cf7b7d9ff409495200ed90bb56d0b9739504',
         'test_hermuz_r31_identity_path_guard.py':
             'd7f17669b081e1aef1421e96678dd929c0165a83',
         'test_hermuz_r31_text_guard.py':
             '80ea824c62ece8be296044185041c83e8bb208d2'}),
}

# Arm C: one refusal condition of #419's guard, removed. Asserted unique before
# the edit, so an inert mutation can never be reported as a missing guard.
C_TARGET = "        if p_identity == w_identity:\n            return 'INVALID_STORE'\n"

REPEATS = 5

NEUTRAL = '\n# behaviour-neutral marker added by a CLAUDE census arm 2026-12-16\n'


def hash_object(path):
    r = subprocess.run(['git', 'hash-object', str(path)],
                       capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def run_cert(cert, tree):
    r = subprocess.run([sys.executable, '-I', str(cert), str(tree)],
                       capture_output=True, text=True, timeout=300)
    return r.returncode, r.stdout


def main(argv):
    if len(argv) < 3 or argv[1] not in MANIFESTS:
        print('UNVERIFIED: give a subject (%s) and a directory holding it.'
              % '|'.join(sorted(MANIFESTS)))
        return 2
    key = argv[1]
    cert_name, head, subtree, mutate_file, blobs = MANIFESTS[key]
    cert = HERE / cert_name
    src = pathlib.Path(argv[2])

    if not cert.exists():
        print('UNVERIFIED: the certificate %s is not beside this script.' % cert_name)
        return 2
    if shutil.which('git') is None:
        print('UNVERIFIED: git is absent, so no blob can be asserted.')
        return 2
    if not src.is_dir():
        print('UNVERIFIED: %s is not a directory.' % src)
        print('Materialise %s at #%s head %s:' % (subtree, key, head))
        for name, sha in sorted(blobs.items()):
            print('  %s  %s' % (sha, name))
        return 2

    print('== fixture A: the subject as #%s head %s holds it ==' % (key, head))
    bad = []
    for name, sha in sorted(blobs.items()):
        p = src / name
        if not p.is_file():
            bad.append('%s absent (want blob %s)' % (name, sha))
            continue
        got = hash_object(p)
        mark = 'ok  ' if got == sha else 'WRONG'
        print('  %s %s %s' % (mark, sha, name))
        if got != sha:
            bad.append('%s: declared %s, got %s' % (name, sha, got))
    if bad:
        print()
        print('RESULT=UNVERIFIED')
        for b in bad:
            print('  %s' % b)
        print('The fixture is not that head, so nothing measured here would be')
        print('about that head -- which is the very mistake under review.')
        return 2

    work = pathlib.Path(tempfile.mkdtemp())
    a, b = work / 'A', work / 'B'
    shutil.copytree(src, a)
    shutil.copytree(src, b)
    with open(b / mutate_file, 'a', encoding='utf-8') as fh:
        fh.write(NEUTRAL)
    a_blob, b_blob = hash_object(a / mutate_file), hash_object(b / mutate_file)
    print()
    print('== fixture B: the same tree, %s changed and so no longer that head ==' % mutate_file)
    print('  A %s' % a_blob)
    print('  B %s' % b_blob)
    if a_blob == b_blob:
        print('RESULT=UNVERIFIED: the mutation was inert, so this arm tested nothing.')
        return 2

    # A several times over, because one repeat is a weak determinism test and
    # #411's flap is intermittent: two runs of it can agree by luck.
    runs = [run_cert(cert, a) for _ in range(REPEATS)]
    rc_a, out_a = runs[0]
    distinct = len({o for _, o in runs})
    deterministic = distinct == 1 and len({r for r, _ in runs}) == 1
    rc_b, out_b = run_cert(cert, b)
    print()
    print('  A run %d times: exit=%d, %d distinct output(s), deterministic=%s'
          % (REPEATS, rc_a, distinct, deterministic))
    print('  B exit=%d' % rc_b)
    if not deterministic:
        print('  A-vs-B equality arm: UNVERIFIED -- this certificate\'s own output')
        print('    is not stable across runs of the SAME tree, so a difference')
        print('    between A and B would not tell us the subject was noticed.')
        equality = 'UNVERIFIED'
    elif out_a == out_b:
        print('  A and B outputs byte-identical: nothing in the run noticed.')
        equality = 'IDENTICAL'
    else:
        print('  A and B outputs differ, over %d stable runs of A. The difference'
              % REPEATS)
        print('    is printed below and must be READ before it is called the')
        print('    certificate discriminating its subject.')
        for la, lb in zip(out_a.splitlines(), out_b.splitlines()):
            if la != lb:
                print('      A: %s' % la.strip()[:96])
                print('      B: %s' % lb.strip()[:96])
                break
        equality = 'DIFFERS'
    claim = 'MEASURED at #%s head %s' % (key, head)
    printed_in_b = claim in out_b
    print('  the head line "%s..." printed while running B: %s'
          % (claim[:34], printed_in_b))

    findings = []
    if printed_in_b:
        extra = {'IDENTICAL': ' in output byte-identical to A, so nothing in the'
                              ' run noticed',
                 'UNVERIFIED': ' (whether anything in the run noticed is'
                               ' UNVERIFIED: see the equality arm above)',
                 'DIFFERS': ' (A and B outputs do differ; read the difference'
                            ' above before crediting it to the subject)'}[equality]
        findings.append(
            'B is not head %s and the certificate said it was%s. The printed '
            'identity has no falsifier.' % (head[:12], extra))

    if key == '419':
        c = work / 'C'
        shutil.copytree(src, c)
        target = c / mutate_file
        text = target.read_text(encoding='utf-8')
        if text.count(C_TARGET) != 1:
            print()
            print('  arm C SKIPPED: its target occurs %d times, not once, so the'
                  % text.count(C_TARGET))
            print('    edit would be ambiguous. Not reported as a missing guard.')
        else:
            target.write_text(text.replace(C_TARGET, '', 1), encoding='utf-8')
            rc_c, out_c = run_cert(cert, c)
            print()
            print('== fixture C: one refusal condition removed, so the verdict moves ==')
            print('  C exit=%d  RESULT line: %s' % (
                rc_c, next((l for l in out_c.splitlines()
                            if l.startswith('RESULT=')), '<none>')))
            print('  the head line still printed: %s' % (claim in out_c))
            if claim in out_c and rc_c != rc_a:
                findings.append(
                    'C produced a different verdict from head %s and attributed '
                    'it to head %s anyway.' % (head[:12], head[:12]))

    print()
    print('RESULT=%s' % ('FINDING' if findings else 'DISCRIMINATES'))
    for f in findings:
        print('  FINDING: %s' % f)
    print('SCOPE: subject #%s only. Not a claim about any other certificate,' % key)
    print('  nor about whether the verdict itself is right -- only about whether')
    print('  the identity the run publishes could ever have been wrong.')
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
