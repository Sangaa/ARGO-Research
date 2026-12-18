"""SEMER: per-part mutation control of tools/state_projection_audit.py. Each mutant removes one
part, located by text that must occur exactly once; the shipped test must go red."""
import subprocess, sys, shutil, tempfile, os
root = os.path.abspath(sys.argv[1]); P = 'tools/state_projection_audit.py'
src = open(os.path.join(root, P)).read()
M = {
 'float rejected at parse': ('parse_float=reject_float, ', ''),
 'NaN/Infinity rejected at parse': ('parse_constant=reject_constant,', ''),
 'duplicate JSON key rejected': ('object_pairs_hook=unique_object)', ')'),
 'duplicate row id rejected': (' or row_id in seen_ids:', ':'),
 'value in conflict signature': ('(row["value"], tuple(row["optimal_actions"]))', '(tuple(row["optimal_actions"]),)'),
 'actions in conflict signature': ('(row["value"], tuple(row["optimal_actions"]))', '(row["value"],)'),
 'missing projection field rejected': ('        if missing:\n', '        if False:\n'),
 'bool not accepted as int value': ('if type(value) is int:', 'if isinstance(value, int):'),
 'exit 1 on conflict': ('return 0 if result["sufficient_on_supplied_rows"] else 1', 'return 0'),
}
CMD = [sys.executable, '-I', '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_state_projection_audit.py']
base = subprocess.run(CMD, cwd=root, capture_output=True, text=True)
print('baseline:', base.stderr.strip().splitlines()[-1]); assert base.returncode == 0, 'baseline must pass or every KILLED is inert'
bad = 0
for name, (a, b) in M.items():
    assert src.count(a) == 1, (name, src.count(a))
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(root, d, dirs_exist_ok=True); open(os.path.join(d, P), 'w').write(src.replace(a, b))
        r = subprocess.run(CMD, cwd=d, capture_output=True, text=True)
        k = r.returncode != 0; bad += not k
        print(f'{name:36s} -> {"KILLED" if k else "SURVIVED"}')
print('RESULT', 'ALL_KILLED' if not bad else f'{bad} SURVIVED')
