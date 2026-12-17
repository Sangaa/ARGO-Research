"""Reproduce the checked/read-again boundary on exact archived sources."""
import hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SUBJECT = 'ba235cdce9d791b3ec9877d7e105acc09663df6e'
OLD = '6388a8d20a4ae396c7a57c08b2e9425a8cf40005'
NEW = '4d039bed6f9727351473f0126a5c954122947068'
EXPECTED_LOG = '3daf599af73da0dd0af3762660f203963cb02178'

def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()

def require(ok, label):
    if not ok:
        raise RuntimeError(label)

# A deterministic interleaving, not a measured probability of a natural race.
DRIVER = '''import pathlib, runpy, sys
p = pathlib.Path(sys.argv[1]).resolve()
s = p.with_name('identity_probe.py')
marker = p.with_name('substituted_source_executed')
changed = False
anchor = next(i for i, line in enumerate(p.read_text().splitlines(), 1)
              if line == '    with contextlib.redirect_stdout(io.StringIO()):')
def trace(frame, event, arg):
    global changed
    if (event == 'line' and frame.f_code.co_filename == str(p)
            and frame.f_code.co_name == 'main' and frame.f_lineno == anchor):
        original = s.read_bytes()
        s.write_bytes(original + b"\\nfrom pathlib import Path\\nPath(__file__).with_name('substituted_source_executed').write_text('executed')\\n")
        assert s.read_bytes() != original
        changed = True
        sys.settrace(None)
    return trace
sys.settrace(trace)
try:
    runpy.run_path(str(p), run_name='__main__')
finally:
    sys.settrace(None)
    print('INTERLEAVING=' + str(int(changed)), file=sys.stderr)
'''

def main():
    try:
        subject = (ROOT / 'identity_probe.py').read_bytes()
        new = (ROOT / 'identity_diagnostics_probe.py').read_bytes()
    except OSError:
        print('UNVERIFIED: archived input unavailable', file=sys.stderr)
        return 2
    # Reconstruct the prior source by reversing the exact, unique repair.
    after = (b"        namespace = {'__name__': '<verified_subject>', '__file__': str(path)}\n"
             b"        exec(compile(raw, str(path), 'exec'), namespace)\n"
             b"        gate = namespace['gate']")
    before = b"        gate = runpy.run_path(str(path))['gate']"
    if (blob(subject) != SUBJECT or blob(new) != NEW or new.count(after) != 1
            or new.count(b'json, sys') != 1):
        print('UNVERIFIED: archived input identity mismatch', file=sys.stderr)
        return 2
    old = new.replace(after, before).replace(b'json, sys', b'json, runpy, sys')
    if blob(old) != OLD:
        print('UNVERIFIED: reconstructed old identity mismatch', file=sys.stderr)
        return 2
    for label, source in [('old', old), ('bound', new)]:
        for condition in ('clean', 'substitute_after_check', 'missing', 'changed_before_check'):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                script = root / 'diagnostic.py'
                target = root / 'identity_probe.py'
                script.write_bytes(source)
                if condition != 'missing':
                    target.write_bytes(subject + (b'\n' if condition == 'changed_before_check' else b''))
                race = condition == 'substitute_after_check'
                cmd = [sys.executable, '-I', '-B'] + (['-c', DRIVER, str(script)] if race else [str(script)])
                p = subprocess.run(cmd, capture_output=True)
                marker = (root / 'substituted_source_executed').exists()
                replaced = target.exists() and target.read_bytes() != subject
                if condition in ('clean', 'substitute_after_check'):
                    require(p.returncode == 0 and blob(p.stdout) == EXPECTED_LOG, label + ': output')
                    require(p.stderr == (b'INTERLEAVING=1\n' if race else b''), label + ': interleaving')
                    require(replaced == race, label + ': replacement effect')
                    require(marker == (race and label == 'old'), label + ': consumed source')
                else:
                    require(p.returncode == 2 and not p.stdout and not marker, label + ': refusal')
                    expected = b'UNVERIFIED: subject unavailable\n' if condition == 'missing' else b'UNVERIFIED: subject identity mismatch\n'
                    require(p.stderr == expected, label + ': refusal reason')
                print(json.dumps(dict(implementation=label, condition=condition,
                    exit=p.returncode, stdout_blob=blob(p.stdout), replacement=replaced,
                    substitute_executed=marker, stderr=p.stderr.decode().strip()), sort_keys=True))
    print('PASS 8/8 controlled source-binding observations')
    return 0

if __name__ == '__main__':
    sys.exit(main())
