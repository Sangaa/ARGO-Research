"""SEMER: three inputs the shipped tests do not pin, run against tools/state_projection_audit.py.
Usage: python3 -I -B semer_tooltest_state_projection_inputs.py <repo root>"""
import json, subprocess, sys, tempfile, os
TOOL = os.path.join(os.path.abspath(sys.argv[1]), 'tools/state_projection_audit.py')
def run(doc, keep='x', timeout=10):
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        f.write(doc if isinstance(doc, str) else json.dumps(doc)); p = f.name
    try:
        r = subprocess.run([sys.executable, '-I', '-B', TOOL, p, '--keep', keep], capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout.strip().replace('\n', ' ')[:110]
    except subprocess.TimeoutExpired:
        return 'TIMEOUT', f'no answer in {timeout}s'
row = lambda i, v, a=('go',): {'id': i, 'state': {'x': 1}, 'optimal_actions': list(a), 'value': v}
print('A same projection, same actions, values 1 vs 2 (must be a conflict, rc 1):', run({'schema': 1, 'rows': [row('a', 1), row('b', 2)]}))
print('B same projection, same value, actions go vs stop (must be a conflict, rc 1):', run({'schema': 1, 'rows': [row('a', 1), row('b', 1, ('stop',))]}))
print('C value true (bool; must be refused, rc 2):', run({'schema': 1, 'rows': [row('a', True)]}))
print('D two rows with the same id (must be refused, rc 2):', run({'schema': 1, 'rows': [row('a', 1), row('a', 1)]}))
print('E value "1e999999999" (must answer, not hang):', run('{"schema":1,"rows":[{"id":"a","state":{"x":1},"optimal_actions":["go"],"value":"1e999999999"}]}'))
