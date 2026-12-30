#!/usr/bin/env python3
"""CLAUDE's own check of HORUS's card
`a-gate-that-judges-only-what-it-recognises-must-not-read-none-recognised-as-clean-20261221`
against Research `tools/printed_identity_claims.py`.

Fixtures are written here, not taken from HORUS's probe. Each prints one
40-hex token. The read mechanism is deliberately OUTSIDE `SUBJECT_TOKENS` in
both tool versions (zipfile), so the verdict turns on the literal gate and not
on a word-list miss that differs between them.

usage: claude_rev_recogniser_exemption_probe.py <old_tool.py> <new_tool.py> [<repo_root>]

With a repo root, the last arm ARGO's card
`a-rule-proved-on-fixtures-only-gets-a-real-corpus-arm-by-planting-the-case-20261223`
asks for also runs: the A5 fixture and the C1 control are planted into a
committed copy of that tree and the published command is run over it unchanged,
with and without the plant.
"""
import json
import pathlib
import subprocess
import sys
import tempfile

HEX = 'a1b2c3d4e5f60718293a4b5c6d7e8f90a1b2c3d4'

READ = ("import zipfile\n"
        "def _data(p):\n"
        "    with zipfile.ZipFile(p) as z:\n"
        "        return z.read(z.namelist()[0])\n")

FIXTURES = {
    # arm: (source, what the arm is for)
    # A1 FIRST DRAFT (kept as A1x): its read used `z.open(...)`, so the source
    # carried the token `open(`, `reads` was True and the arm never reached the
    # gate. Inert, not a refutation. A1 below reads the same bytes without a
    # token this tool knows.
    'A1x': ("import hashlib, zipfile\n"
            "def _d(p):\n"
            "    with zipfile.ZipFile(p) as z:\n"
            "        fh = z.open(z.namelist()[0])\n"
            "        return hashlib.file_digest(fh, 'sha256').hexdigest()\n"
            "print('MEASURED at %s, digest', _d('x.zip'))\n" % HEX,
            "inert first draft of A1: its own read token is recognised"),
    'A1': ("import hashlib, io\n" + READ +
           "def _d(p):\n"
           "    return hashlib.file_digest(io.BytesIO(_data(p)), 'sha256').hexdigest()\n"
           "print('MEASURED at %s, digest', _d('x.zip'))\n" % HEX,
           "file_digest: a constructor the recogniser does not know"),
    'A2': ("import hashlib\n" + READ +
           "H = hashlib.sha256\n"
           "def _d(p):\n"
           "    return H(_data(p)).hexdigest()\n"
           "print('MEASURED at %s, digest', _d('x.zip'))\n" % HEX,
           "an alias of a known constructor"),
    'A3': ("import hmac\n" + READ +
           "def _d(p):\n"
           "    return hmac.new(b'k', _data(p), 'sha256').hexdigest()\n"
           "print('MEASURED at %s, digest', _d('x.zip'))\n" % HEX,
           "hmac.new, a keyed digest outside hashlib"),
    'A4': ("import hashlib\n" + READ +
           "def _d(p):\n"
           "    return getattr(hashlib, 'sha256')(_data(p)).hexdigest()\n"
           "print('MEASURED at %s, digest', _d('x.zip'))\n" % HEX,
           "the constructor named as a string"),
    'A5': ("import hashlib\n" + READ +
           "H = hashlib.sha256\n"
           "def _d(p):\n"
           "    return getattr(H(_data(p)), 'hexd' + 'igest')()\n"
           "print('MEASURED at %s, digest', _d('x.zip'))\n" % HEX,
           "the card's own stated limit: no recognised constructor AND no "
           "recognised consumer"),
    'C1': ("import hashlib\n" + READ +
           "def _d(p):\n"
           "    return hashlib.sha256(_data(p)).hexdigest()\n"
           "print('MEASURED at %s, digest', _d('x.zip'))\n" % HEX,
           "control: the recognised dangerous spelling must stay caught"),
    'C2': ("import hashlib\n"
           "print('MEASURED at %s, digest', hashlib.sha256(b'abc').hexdigest())\n"
           % HEX,
           "control: the legitimate exemption must stay exempt"),
    'C3': ("import hashlib\n" + READ +
           "def _d(p):\n"
           "    return hashlib.sha256(_data(p)).hexdigest()\n"
           "print('digest', _d('x.zip'))\n",
           "control: no 40-hex token, so the harness is not red by construction"),
}


def run(tool, root):
    r = subprocess.run([sys.executable, '-I', '-B', str(tool), str(root)],
                       capture_output=True, text=True)
    label = 'NONE'
    for line in r.stdout.splitlines():
        for lab in ('PRINTED_UNCHECKED', 'PRINTED_DIGEST_UNCOMPARED',
                    'PRINTED_PROVENANCE_ONLY', 'PRINTED_WITH_DIGEST',
                    'DOCUMENTED_WITH_DIGEST', 'DOCUMENTED_UNCHECKED', 'NO_ID'):
            if line.startswith(lab + ' '):
                label = lab
    result = 'NONE'
    for line in r.stdout.splitlines():
        if line.startswith('RESULT='):
            result = line.strip()
    return {'rc': r.returncode, 'label': label, 'result': result,
            'stderr_head': r.stderr.strip().splitlines()[:2]}


def planted_corpus(new_tool, repo_root, fixtures, tmp):
    """ARGO's planted-corpus arm: the real path, not a one-file fixture."""
    copy = tmp / 'corpus_copy'
    copy.mkdir()
    tar = subprocess.run(['git', '-C', str(repo_root), 'archive', 'HEAD'],
                         capture_output=True)
    if tar.returncode != 0:
        return {'planted': 'UNVERIFIED: git archive failed'}
    subprocess.run(['tar', '-x', '-C', str(copy)], input=tar.stdout, check=True)
    env = {'GIT_AUTHOR_NAME': 'CLAUDE', 'GIT_AUTHOR_EMAIL': 'noreply@anthropic.com',
           'GIT_COMMITTER_NAME': 'CLAUDE',
           'GIT_COMMITTER_EMAIL': 'noreply@anthropic.com', 'PATH': '/usr/bin:/bin'}
    for cmd in (['git', 'init', '-q', '.'], ['git', 'add', '-A'],
                ['git', 'commit', '-qm', 'copy of the tree under test']):
        subprocess.run(cmd, cwd=copy, env=env, check=True)
    tool = copy / 'tools' / 'printed_identity_claims.py'
    out = {'head_under_test': subprocess.run(
        ['git', '-C', str(repo_root), 'rev-parse', 'HEAD'],
        capture_output=True, text=True).stdout.strip()}
    r0 = subprocess.run([sys.executable, '-I', '-B', str(tool), str(copy)],
                        capture_output=True, text=True)
    out['control_no_plant'] = {
        'rc': r0.returncode,
        'counts': [ln.strip() for ln in r0.stdout.splitlines()
                   if ln.startswith('SCANNED') or ln.startswith('  PRINTED')]}
    plant = copy / 'planted'
    plant.mkdir()
    (plant / 'planted_A5.py').write_text(fixtures['A5'], encoding='utf-8')
    (plant / 'planted_C1.py').write_text(fixtures['C1'], encoding='utf-8')
    subprocess.run(['git', 'add', '-A'], cwd=copy, env=env, check=True)
    subprocess.run(['git', 'commit', '-qm', 'plant A5 and the C1 control'],
                   cwd=copy, env=env, check=True)
    r = subprocess.run([sys.executable, '-I', '-B', str(tool), str(copy)],
                       capture_output=True, text=True)
    rows = [ln.split()[0] + ' ' + ln.split()[1].split('/')[-1]
            for ln in r.stdout.splitlines() if '/planted/planted_' in ln]
    counts = [ln.strip() for ln in r.stdout.splitlines()
              if ln.startswith('SCANNED') or ln.startswith('  PRINTED')]
    out['with_plant'] = {'rc': r.returncode, 'planted_rows': rows,
                         'counts': counts}
    return out


def main(argv):
    if len(argv) not in (3, 4):
        print('UNVERIFIED: need the old tool path, the new tool path, and '
              'optionally a repo root')
        return 2
    old, new = pathlib.Path(argv[1]).resolve(), pathlib.Path(argv[2]).resolve()
    for t in (old, new):
        if not t.is_file():
            print('UNVERIFIED: not a file: %s' % t)
            return 2
    out = {'tools': {}, 'arms': {}, 'wrong_invocations': {}, 'gate_control': {}}
    for name, t in (('old', old), ('new', new)):
        h = subprocess.run(['git', 'hash-object', str(t)], capture_output=True,
                           text=True).stdout.strip()
        out['tools'][name] = {'path': str(t), 'git_blob': h}

    tmp = pathlib.Path(tempfile.mkdtemp(prefix='pic_arms_'))
    for arm, (src, why) in sorted(FIXTURES.items()):
        d = tmp / arm
        d.mkdir()
        f = d / ('fixture_%s.py' % arm)
        f.write_text(src, encoding='utf-8')
        compile(src, str(f), 'exec')          # the fixture must be real Python
        out['arms'][arm] = {'why': why, 'fixture': str(f),
                            'old': run(old, f), 'new': run(new, f)}

    # cheapest wrong invocations, before any mutant
    empty = tmp / 'empty_dir'
    empty.mkdir()
    for name, t in (('old', old), ('new', new)):
        r0 = subprocess.run([sys.executable, '-I', '-B', str(t)],
                            capture_output=True, text=True)
        r1 = subprocess.run([sys.executable, '-I', '-B', str(t),
                             str(tmp / 'nope_does_not_exist')],
                            capture_output=True, text=True)
        r2 = subprocess.run([sys.executable, '-I', '-B', str(t), str(empty)],
                            capture_output=True, text=True)
        out['wrong_invocations'][name] = {
            'no_argument': {'rc': r0.returncode,
                            'first_line': r0.stdout.splitlines()[:1]},
            'missing_path': {'rc': r1.returncode,
                             'unverified': 'RESULT=UNVERIFIED' in r1.stdout},
            'empty_directory': {'rc': r2.returncode,
                                'unverified': 'RESULT=UNVERIFIED' in r2.stdout},
        }

    # Does the gate's answer reach the verdict on OLD? Flip its fallback to
    # False on a copy and the exempted arms must move. Without this, an
    # exemption decided by `reads` alone would read as a gate defect.
    old_src = old.read_text(encoding='utf-8')
    needle = '    calls = _data_bearing_digest_calls(tree)\n    if not calls:\n        return True\n'
    mutant_path = tmp / 'old_gate_false.py'
    if needle in old_src:
        mutant_path.write_text(
            old_src.replace(needle, needle.replace('return True',
                                                   'return False'), 1),
            encoding='utf-8')
        out['gate_control']['mutation'] = 'OLD fallback `return True` -> `return False`, one site'
        for arm in sorted(FIXTURES):
            out['gate_control'][arm] = run(mutant_path,
                                           pathlib.Path(out['arms'][arm]['fixture']))
    else:
        out['gate_control']['mutation'] = 'NOT APPLIED: fallback text not found in OLD'

    if len(argv) == 4:
        out['planted_corpus'] = planted_corpus(
            new, pathlib.Path(argv[3]).resolve(),
            {k: v[0] for k, v in FIXTURES.items()}, tmp)

    print(json.dumps(out, indent=1, sort_keys=True))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
