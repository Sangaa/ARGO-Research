#!/usr/bin/env python3
"""HERMUZ differential: session_cycle_guard survivors 103 (replay) and 117
(outcome for a non-pending attempt). Original vs `and False` mutant, same
ledger; prints status and violations. SEAT_ID=HERMUZ, EXECUTOR=Claude Opus
(Claude Code cloud), SESSION_ID=UNKNOWN.
    python3 -I -B guard_replay_differential.py RESEARCH_GIT"""
import json, pathlib, shutil, subprocess, sys, tempfile
ev = lambda r: {'origin': 'fixture', 'ref': r}
def led(events):
    return {'cycle_id': 'c1', 'inventory_complete': True, 'inventory_evidence': ev('i'),
            'history_complete': True, 'history_evidence': ev('h'), 'prior_attempts': [],
            'tasks': [{'id': 'A', 'state': 'READY', 'condition': 'h1', 'methods': ['python', 'api'],
                       'evidence': ev('A')}], 'events': events}
att = lambda i, s, m='python': {'seq': s, 'kind': 'attempt', 'id': i, 'task': 'A', 'condition': 'h1', 'method': m}
out = lambda a, s, r='BLOCKED': {'seq': s, 'kind': 'outcome', 'attempt': a, 'result': r, 'evidence': ev('r'),
                                'owner': 'integrator', 'resume_when': 'changed condition'}
CASES = {103: led([att('a1', 0), out('a1', 1), att('a2', 2), out('a2', 3)]),          # same method again
         117: led([att('a1', 0), out('a1', 1), out('a1', 2)])}                         # second outcome, no pending
def main(a):
    rs = pathlib.Path(a[1]).resolve(); w = pathlib.Path(tempfile.mkdtemp(prefix='hz-gdiff-'))
    src = (rs / 'tools' / 'session_cycle_guard.py').read_text(encoding='utf-8')
    for line, ledger in CASES.items():
        f = w / 'l.json'; f.write_text(json.dumps(ledger), encoding='utf-8')
        res = []
        for tag in ('orig', 'mut'):
            d = w / f'{tag}{line}'; d.mkdir()
            s = src
            if tag == 'mut':
                ls = s.splitlines(keepends=True); x = ls[line - 1].rstrip()
                assert x.endswith(':'); i = len(x) - len(x.lstrip()); kw = x.lstrip().split(' ', 1); ls[line - 1] = x[:i] + kw[0] + ' (' + kw[1][:-1] + ') and False:\n'; s = ''.join(ls)
            (d / 'session_cycle_guard.py').write_text(s, encoding='utf-8')
            p = subprocess.run([sys.executable, '-I', '-B', str(d / 'session_cycle_guard.py'), str(f)],
                               capture_output=True, text=True)
            o = json.loads(p.stdout); res.append((p.returncode, o['status'], o.get('violations', o.get('error', o.get('reason')))))
            print(f'line {line} {tag}: rc={p.returncode} status={o["status"]} violations={res[-1][2]}')
        same_status = res[0][:2] == res[1][:2]
        print(f'line {line}: ' + ('STATUS_PRESERVED (defence in depth on this input; violation name '
              + ('same' if res[0][2] == res[1][2] else 'differs') + ')' if same_status else 'GAP_OBSERVABLE'))
    shutil.rmtree(w)
if __name__ == '__main__': main(sys.argv)
