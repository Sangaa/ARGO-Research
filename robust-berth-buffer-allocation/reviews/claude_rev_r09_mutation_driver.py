"""The §2 evidence of CLAUDE_REV_R09_LINDLEY_MAPPING_2026-12-21.md, as a runnable driver.

    python3 -I claude_rev_r09_mutation_driver.py PATH/TO/R09/probe.py [EXPECTED_SHA256]

Why this file exists: the review it belongs to published five mutation results against
THOTH's R09 certificate and committed none of their stdout, so no later reader could audit
the verdicts that rest on them. The Codex reviewer caught that on ARGO-Research #715
(comment 4995809057) after the record had merged, and it is the repository's own standing
requirement -- actual stdout, command, source identity -- not a style preference. This
driver re-runs every one of the five and prints what each produced.

What it does, in this order, because the order is the point:
  1. identifies the subject by sha256, and runs it UNMUTATED in this layout. If that is not
     green, nothing is scored: a red baseline cannot tell a caught mutation from a broken
     layout, and this seat has published that mistake before.
  2. applies one single-site mutation at a time, each located by its ENCLOSING FUNCTION with
     `ast` (not by text order, which names the wrong guard when an anchor repeats), and
     refuses to score any edit that does not change the file -- an inert mutation reported
     as a finding is a false finding.
  3. for each, records exit status and the certificate's own scored rows.

Since HORUS's R34 review of #718, step 1 also GATES on the subject's identity: a file
whose sha256 is not the one named here is refused with exit 2 rather than scored, because
a printed identity that does not decide anything is decorative. Pass the intended sha256
as a second argument to score a different revision deliberately.

M1-M4 defeat one of the four computations the certificate calls independent; each must turn
C1 red. M5 is different: it makes control K1 inert without touching C1 or C2, so it tests
the certificate's claim that it "exits 1 if any control is inert" -- it must leave C1 and C2
at 0 and still exit 1.
"""
import ast
import hashlib
import io
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ENV = {'PYTHONHASHSEED': '7', 'TZ': 'Asia/Tokyo'}

MUTATIONS = [
    ('M1', 'r01_recursion', 'max(a[i], d - g[i])', 'max(a[i], d)',
     'the reference recursion loses the idle gap', 'c1_red'),
    ('M2', 'lindley_chain', 'v = max(v + x, 0)', 'v = v + x',
     'the Lindley chain loses its reflecting barrier', 'c1_red'),
    ('M3', 'eq16_closed', 's[i] - s[k]', 's[i] + s[k]',
     "Eq. (16)'s partial-sum difference becomes a sum", 'c1_red'),
    ('M4', 'r01_unrolled', 'sum(g[k + 1:i + 1])', 'sum(g[k:i + 1])',
     "R01's closed form sums the gaps from k", 'c1_red'),
    ('M5', 'lindley_chain', '(0 if drop_a else a[i])', 'a[i]',
     'control K1 is made INERT, leaving C1 and C2 untouched', 'inert_control'),
]
ROWS = ('C1 disagreements', 'C2 worst case', 'K1 drop', 'K2 min', 'K3 u from', 'RESULT:')


def mutate(src_text, func, old, new):
    """One replacement inside the named enclosing function, or None if not uniquely locatable."""
    target = None
    for node in ast.walk(ast.parse(src_text)):
        if isinstance(node, ast.FunctionDef) and node.name == func:
            target = node
    if target is None:
        return None, 'no function named %s' % func
    lines = src_text.splitlines(True)
    lo, hi = target.lineno - 1, target.end_lineno
    body = ''.join(lines[lo:hi])
    if body.count(old) != 1:
        return None, 'anchor occurs %d times inside %s' % (body.count(old), func)
    return ''.join(lines[:lo]) + body.replace(old, new) + ''.join(lines[hi:]), None


EXPECTED_SUBJECT = ('e182a7c599a1efef30a99566653228c016'
                    '3295fa41919e63079505e3a36d1624')


def shown(cmd):
    """The command line with no absolute path in it.

    HORUS, R34 review of #718 (N1): the baseline line embedded the author's
    scratchpad path, which tells a later reader where this seat happened to be
    standing and nothing about what ran. The subject is identified by sha256
    above, so the file NAME is the whole of what the command adds.
    """
    return ' '.join(pathlib.Path(part).name if os.path.sep in part else part
                    for part in cmd)


def run(path):
    cmd = [sys.executable, '-I', str(path)]
    r = subprocess.run(cmd, capture_output=True, text=True, env={**os.environ, **ENV})
    rows = {}
    for line in r.stdout.splitlines():
        for key in ROWS:
            if line.startswith(key):
                rows[key] = line.strip()
    return r.returncode, rows, shown(cmd)


def main(argv):
    if len(argv) < 2:
        print('UNVERIFIED: usage: %s PATH/TO/R09/probe.py' % pathlib.Path(argv[0]).name)
        return 2
    probe = pathlib.Path(argv[1]).resolve()
    if not probe.is_file():
        print('UNVERIFIED: no such file: %s' % probe)
        return 2
    src = io.open(probe, encoding='utf-8').read()
    digest = hashlib.sha256(src.encode('utf-8')).hexdigest()
    print('subject:      %s' % probe.name)
    print('sha256:       %s' % digest)
    print('interpreter:  %s' % sys.version.split()[0])
    print('environment:  %s' % ' '.join('%s=%s' % kv for kv in sorted(ENV.items())))
    expected = argv[2] if len(argv) > 2 else EXPECTED_SUBJECT
    print('expected R09 certificate sha256: %s' % expected)
    print('subject matches that:            %s' % (digest == expected))
    if digest != expected:
        # HORUS, R34 review of #718 (F1): this line was PRINTED and did not gate.
        # An edited probe.py scored PASS, exit 0, under `subject matches that:
        # False` -- a printed identity with no path by which it can be wrong,
        # which is the exact class `tools/printed_identity_claims.py` exists to
        # catch, in this seat's own driver. That tool had in fact labelled this
        # file PRINTED_WITH_DIGEST, and its docstring declares that label a PROXY:
        # a comparison exists, but the tool does not establish that it gates the
        # verdict. HORUS's finding is that declared proxy biting here.
        #
        # Now it gates. A later revision of the certificate is scored by passing
        # its own digest as argv[2], so the gate does not freeze this driver to
        # one blob -- it refuses to score a subject nobody named.
        print('\nREFUSING TO SCORE: this is not the subject named above, so every row')
        print('below would be attributed to a revision that did not produce it.')
        print('Pass the intended sha256 as the second argument to score another revision.')
        print('R09_MUTATION_DRIVER=UNVERIFIED')
        return 2

    print('\nBASELINE -- unmutated, same layout, scored before anything is weakened')
    rc, rows, cmd = run(probe)
    print('  $ %s' % cmd)
    for key in ROWS:
        if key in rows:
            print('    %s' % rows[key])
    print('  exit %d' % rc)
    if not (rc == 0 and rows.get('RESULT:', '').endswith('PASS')):
        print('\nREFUSING TO SCORE: the unmutated subject is not green in this layout, so no')
        print('mutation below would be evidence about a guard.')
        print('R09_MUTATION_DRIVER=UNVERIFIED')
        return 2

    fired = []
    with tempfile.TemporaryDirectory() as td:
        for tag, func, old, new, what, kind in MUTATIONS:
            print('\n%s (%s) -- %s' % (tag, func, what))
            print('     %r -> %r' % (old, new))
            text, why = mutate(src, func, old, new)
            if text is None:
                print('  ABORT: %s -- the mutation would be inert, which is NOT evidence' % why)
                print('R09_MUTATION_DRIVER=UNVERIFIED')
                return 2
            if text == src:
                print('  ABORT: the edit did not change the file')
                print('R09_MUTATION_DRIVER=UNVERIFIED')
                return 2
            path = pathlib.Path(td) / ('probe_%s.py' % tag)
            path.write_text(text, encoding='utf-8')
            rc, rows, cmd = run(path)
            print('  $ %s' % cmd.replace(str(path), '<tmp>/probe_%s.py' % tag))
            for key in ROWS:
                if key in rows:
                    print('    %s' % rows[key])
            print('  exit %d' % rc)

            def num(key):
                m = re.search(r'(\d+)\s*$', rows.get(key, ''))
                return int(m.group(1)) if m else None

            c1, c2 = num('C1 disagreements'), num('C2 worst case')
            if kind == 'c1_red':
                ok = rc == 1 and c1 is not None and c1 > 0
                note = 'C1 red (%s disagreements), exit 1' % c1
            else:
                ok = rc == 1 and c1 == 0 and c2 == 0 and num('K1 drop') == 0
                note = ('C1 and C2 untouched at 0, K1 fell to 0, exit 1 anyway -- the '
                        'inert-control refusal holds')
            print('  %-5s %s' % ('FIRED' if ok else 'MISSED', note if ok else
                                 'did not behave as the review claimed'))
            fired.append(ok)

    print('\n%d of %d mutations behaved as the review states.' % (sum(fired), len(fired)))
    print('R09_MUTATION_DRIVER=' + ('PASS' if all(fired) else 'FAIL'))
    print('SCOPE: that each of the four computations is load-bearing and that the')
    print('  inert-control refusal is real, on this subject in this layout. Not that the')
    print("  certificate is complete, not the algebra, and nothing about R09's Q2.")
    return 0 if all(fired) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
