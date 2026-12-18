"""HERMUZ pair probe (#669): remove BOTH authoritative paths together; and run lowercase/strip pair. Run: python3 -I -B probe_669_pair.py <Research root>"""
import pathlib, shutil, subprocess, sys, tempfile
R = pathlib.Path(sys.argv[1]).resolve(); src = (R/'tools/self_observation.py').read_text()
pairs = {
 'both authoritative paths': [("or (claimed and verdict['evidence_class'] != MEASURED)", "or False"),
                              ("if row.get('authoritative'):\n        return MEASURED", "if False:\n        return MEASURED")],
 'upper + strip-truthiness': [("return value.strip().upper()", "return value.strip()"),
                              ("isinstance(value, str) and value.strip()", "isinstance(value, str)")],
}
for name, edits in pairs.items():
    s = src
    for a, b in edits:
        assert s.count(a) == 1, a; s = s.replace(a, b, 1)
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); shutil.copytree(R/'tools', t/'tools', ignore=shutil.ignore_patterns('*.log')); (t/'tools/self_observation.py').write_text(s)
        p = subprocess.run([sys.executable, '-I', '-B', str(t/'tools/self_observation_validate.py')], capture_output=True, text=True, timeout=600)
        print('%-28s rc %d %s' % (name, p.returncode, [l for l in p.stdout.splitlines() if l.startswith('discriminating')]))
