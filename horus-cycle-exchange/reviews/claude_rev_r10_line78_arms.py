#!/usr/bin/env python3
"""Arms for one assertion in HORUS R10 (horus_transfer_scope_r10.py, line 78).

Subject line:
    check((key,'release-v1') not in scoped,'scoped cache aliases contracts')
built two lines above from a one-element literal:
    scoped={(key,'stock-v1'):cache[key]}

Question: can that row fail for any mutation of the SYSTEM it names (the
contract-scoped verdict cache), or only for a mutation of the probe's own
fixture?  An inert mutation reported as a gap is a false finding, so arm D
mutates the fixture and MUST fire; if it does not, the arms themselves are
broken and nothing else here may be read.

ARMS
  A  unmutated                                 -> expect exit 0, PASS
  B  verdict() ignores the contract (the exact
     aliasing defect line 78 names)            -> which line catches it?
  C  line 78 deleted, system unmutated         -> expect exit 0 (contributes nothing)
  C2 line 78 deleted, system mutated as in B   -> same detection as B?
  D  fixture key flipped to ('release-v1')     -> MUST fail, or the arms are inert
  D2 the prior review's own arm C4d, verbatim  -> re-executed, not taken from its table
"""
import hashlib, subprocess, sys, shutil, tempfile
from pathlib import Path

SUBJECT_BLOB = 'ce527db0888569b4166c2aeb37d451a6b750b506'   # at ARGO-Research main d7730b421c58

if len(sys.argv) < 2:
    print('UNVERIFIED: give the path of horus_transfer_scope_r10.py'); sys.exit(2)
SRC = Path(sys.argv[1]).resolve()          # horus_transfer_scope_r10.py
if not SRC.is_file():
    print('UNVERIFIED: subject absent: %s' % SRC); sys.exit(2)
raw = SRC.read_bytes()
blob = hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()
if blob != SUBJECT_BLOB:
    print('UNVERIFIED: subject is blob %s, expected %s -- not the artifact under review'
          % (blob, SUBJECT_BLOB)); sys.exit(2)
print('subject blob %s == pinned' % blob)
text = raw.decode('utf-8')
lines = text.split('\n')
L78 = lines[77]
if 'scoped cache aliases contracts' not in L78:
    print('UNVERIFIED: line 78 is not the subject row; got: %r' % L78[:90]); sys.exit(2)
print('subject line 78: %s' % L78.strip())

ALIAS_FROM = "    if contract == 'release-v1': return x['id']=='A' and x['note']=='approved'"
if ALIAS_FROM not in text:
    print('UNVERIFIED: the verdict() release-v1 branch was not found verbatim'); sys.exit(2)
ALIAS_TO   = "    if contract == 'release-v1': return x['id']=='A' and x['qty']==1"

FIXTURE_FROM = "        scoped={(key,'stock-v1'):cache[key]}"
if FIXTURE_FROM not in text:
    print('UNVERIFIED: the scoped fixture was not found verbatim'); sys.exit(2)
FIXTURE_TO   = "        scoped={(key,'release-v1'):cache[key]}"

def run(src_text, label):
    d = Path(tempfile.mkdtemp())
    p = d / SRC.name
    p.write_text(src_text, encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(p)], capture_output=True,
                       text=True, timeout=120)
    err = (r.stderr or '').strip().split('\n')[-1] if r.stderr.strip() else ''
    shutil.rmtree(d, ignore_errors=True)
    print('  %-4s exit=%-3d %s' % (label, r.returncode, err[:140]))
    return r.returncode, r.stdout, err

def drop78(t):
    ls = t.split('\n'); ls.pop(77); return '\n'.join(ls)

print('\n== arms ==')
a_rc, a_out, _      = run(text, 'A')
b_rc, _, b_err      = run(text.replace(ALIAS_FROM, ALIAS_TO), 'B')
c_rc, c_out, _      = run(drop78(text), 'C')
c2_rc, _, c2_err    = run(drop78(text).replace(ALIAS_FROM, ALIAS_TO), 'C2')
d_rc, _, d_err      = run(text.replace(FIXTURE_FROM, FIXTURE_TO), 'D')
C4D_TO = '        scoped={(key,x):cache[key] for x in ("stock-v1","release-v1")}'
d2_rc, _, d2_err    = run(text.replace(FIXTURE_FROM, C4D_TO), 'D2')

print('\n== verdicts ==')
fails = []
def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok: fails.append(label)

say(a_rc == 0 and '"result": "PASS"' in a_out, 'A: unmutated probe passes', 'exit %d' % a_rc)
say(d_rc != 0 and 'scoped cache aliases contracts' in d_err,
    'D: the fixture mutation DOES fire line 78 — the arms are not inert',
    'exit %d' % d_rc)
say(d2_rc != 0 and 'scoped cache aliases contracts' in d2_err,
    "D2: the prior review's arm C4d does fire line 78, as its table says", d2_err[:70])
say(FIXTURE_FROM.strip().startswith('scoped='),
    'D2: and C4d rewrites the certificate\'s own literal, not the system under test',
    FIXTURE_FROM.strip()[:60])
say(b_rc != 0, 'B: the aliasing defect is caught by something', 'exit %d' % b_rc)
say('scoped cache aliases contracts' not in b_err,
    'B: and it is NOT line 78 that catches it', b_err[:70])
say(c_rc == a_rc and c_out == a_out,
    'C: deleting line 78 changes neither exit nor output of the clean run')
say(c2_rc == b_rc and c2_err == b_err,
    'C2: deleting line 78 changes nothing about catching the aliasing defect either')

print('\nFAILS %d' % len(fails))
print('CONCLUSION: line 78 is reachable and evaluated (D), but no mutation of the '
      'system it names can falsify it (B, C, C2); its subject is a one-element '
      'literal the probe builds itself.')
sys.exit(1 if fails else 0)
