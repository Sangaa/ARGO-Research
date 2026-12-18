#!/usr/bin/env python3
"""HERMUZ differential for session_decision survivors 120 and 163/165.

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud), SESSION_ID=UNKNOWN.
For each survivor: build the original tool and the mutant (CLAUDE's
`and False` weakening on that line) in separate temp copies, feed both the
same input, and print the fields that differ. A survivor whose output does
not differ on an input that reaches it is reported INERT_ON_INPUT, not a gap.

    python3 -I -B survivor_differential.py RESEARCH_GIT
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile


def ev(r):
    return {'origin': 'fixture', 'ref': r}


def base_ledger():
    return {'cycle_id': 'c1', 'inventory_complete': True, 'inventory_evidence': ev('inv'),
            'history_complete': True, 'history_evidence': ev('hist'), 'prior_attempts': [],
            'tasks': [{'id': 'A', 'state': 'READY', 'condition': 'h1', 'methods': ['python', 'api'],
                       'evidence': ev('A')},
                      {'id': 'B', 'state': 'READY', 'condition': 'h2', 'methods': ['api'],
                       'evidence': ev('B')}],
            'events': []}


def mutate(src, line):
    lines = src.splitlines(keepends=True)
    ln = lines[line - 1]
    stripped = ln.rstrip('\n')
    assert stripped.rstrip().endswith(':'), ln
    body = stripped.rstrip()[:-1]
    i = len(body) - len(body.lstrip())
    kw, cond = body.lstrip().split(' ', 1)
    lines[line - 1] = body[:i] + kw + ' (' + cond + ') and False:\n'
    return ''.join(lines)


def run(tools, inp, w, extra=()):
    f = w / 'in.json'
    f.write_text(json.dumps(inp), encoding='utf-8')
    p = subprocess.run([sys.executable, '-I', '-B', str(tools / 'session_decision.py'), str(f), *extra],
                       capture_output=True, text=True, cwd=w)
    try:
        return p.returncode, json.loads(p.stdout)
    except ValueError:
        return p.returncode, {'_raw': p.stdout[:200], '_err': p.stderr[-300:]}


def main(argv):
    rs = pathlib.Path(argv[1]).resolve()
    w = pathlib.Path(tempfile.mkdtemp(prefix='hz-diff-'))
    orig = w / 'orig'
    shutil.copytree(rs / 'tools', orig / 'tools')
    src = (orig / 'tools' / 'session_decision.py').read_text(encoding='utf-8')
    cases = {}

    # 120: a ledger the guard calls VIOLATION: an attempt event naming an unknown task
    led = base_ledger()
    # a valid DONE attempt on A beside the violating one, so the code after the
    # early return has something to act on
    led['events'] = [{'seq': 0, 'kind': 'attempt', 'id': 'a2', 'task': 'A', 'condition': 'h1',
                      'method': 'python'},
                     {'seq': 1, 'kind': 'outcome', 'attempt': 'a2', 'result': 'DONE',
                      'evidence': ev('r'), 'owner': 'integrator', 'resume_when': 'changed condition'},
                     {'seq': 2, 'kind': 'attempt', 'id': 'a1', 'task': 'ZZZ', 'condition': 'h1',
                      'method': 'python'}]
    cases[120] = ({'ledger': led}, ())

    # 163/165: an attempt with a receipt claim whose directory does not exist -> UNVERIFIED row
    led2 = base_ledger()
    # one task, one method, already attempted and BLOCKED: no next action, so the
    # `if not options:` branch (lines 160-166) is the one taken
    led2['tasks'] = [{'id': 'A', 'state': 'READY', 'condition': 'h1', 'methods': ['python'],
                      'evidence': ev('A')}]
    led2['events'] = [{'seq': 0, 'kind': 'attempt', 'id': 'a1', 'task': 'A', 'condition': 'h1',
                       'method': 'python'},
                      {'seq': 1, 'kind': 'outcome', 'attempt': 'a1', 'result': 'BLOCKED',
                       'evidence': ev('r'), 'owner': 'integrator', 'resume_when': 'changed condition'}]
    (w / 'receipts').mkdir()
    rc_args = ('--receipt-root', str(w / 'receipts'))
    cases[163] = ({'ledger': led2, 'command_receipts': {'a1': '0' * 64}}, rc_args)
    cases[165] = cases[163]

    verdicts = {}
    for line, (inp, extra) in cases.items():
        mdir = w / f'm{line}'
        shutil.copytree(orig / 'tools', mdir / 'tools')
        (mdir / 'tools' / 'session_decision.py').write_text(mutate(src, line), encoding='utf-8')
        o = run(orig / 'tools', inp, w, extra)
        m = run(mdir / 'tools', inp, w, extra)
        keys = ('status', 'next', 'next_decision')
        ov = (o[0],) + tuple(json.dumps(o[1].get(k)) for k in keys)
        mv = (m[0],) + tuple(json.dumps(m[1].get(k)) for k in keys)
        diff = ov != mv
        verdicts[line] = 'GAP_OBSERVABLE' if diff else 'INERT_ON_INPUT'
        print(f'line {line}: {verdicts[line]}')
        print(f'   original rc={ov[0]} status={ov[1]} next={ov[2][:80]} next_decision={ov[3]}')
        print(f'   mutant   rc={mv[0]} status={mv[1]} next={mv[2][:80]} next_decision={mv[3]}')
        if line == 120 and o[1].get('status') not in ('VIOLATION', 'STOP_RECORDED'):
            print('   CONTROL NOTE: input did not reach the guard (status is not VIOLATION)')
            verdicts[line] = 'NOT_REACHED'
    shutil.rmtree(w)
    print('SUMMARY', json.dumps(verdicts))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
