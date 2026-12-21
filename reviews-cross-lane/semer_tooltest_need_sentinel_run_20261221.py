#!/usr/bin/env python3
"""SEMER, 2026-12-21: replayable runner for the need_sentinel/history_gate tooltest.

    python3 -I -B reviews-cross-lane/semer_tooltest_need_sentinel_run_20261221.py RESEARCH_CHECKOUT COMMIT

Extracts tools/need_sentinel and tests/test_need_sentinel_history.py at COMMIT with
`git archive` into a temp dir. Runs the unmutated suite, refusing to score if it is not
green. Then, for each mutation in semer_tooltest_need_sentinel_mutations_20261221.txt, it:
  - rewrites tools/need_sentinel/history_gate.py IN THAT TEMP TREE, which is the exact path
    the test file loads by spec_from_file_location;
  - checks the mutation changed the file, inside `evaluate`, located with ast;
  - runs the suite;
  - runs every witness against the original and the mutant.
Prints the command, the exit status and the last line for each run. Exit 0 = ran to the end.
"""
import ast, os, pathlib, platform, subprocess, sys, tempfile, importlib.util, json

HERE = pathlib.Path(__file__).resolve().parent
MUTS = HERE / 'semer_tooltest_need_sentinel_mutations_20261221.txt'


def mutate(src, func, old, new):
    t = ast.parse(src)
    fn = [n for n in ast.walk(t) if isinstance(n, ast.FunctionDef) and n.name == func][0]
    lines = src.splitlines(keepends=True)
    seg = ''.join(lines[fn.lineno - 1:fn.end_lineno])
    if seg.count(old) != 1:
        return None
    return ''.join(lines[:fn.lineno - 1]) + seg.replace(old, new) + ''.join(lines[fn.end_lineno:])


def base():
    ev = [{"kind": k, "seq": n, "subject_digest": "tree-A", "attempt_id": "attempt-A",
           "checkpoint_id": "checkpoint-A"} for n, k in enumerate(["matrix", "review", "target"], 1)]
    return {"decision_sensitive": True, "tree_digest": "tree-A", "attempt_id": "attempt-A",
            "latest_checkpoint": "checkpoint-A", "history_complete": True, "events": ev}


def witnesses():
    W = {}
    r = base(); r["events"] = [dict(e, seq=s) for e, s in zip(r["events"], [False, True, 2])]; W["bool_seq"] = r
    r = base(); r["events"][0]["seq"] = -5; W["neg_seq"] = r
    r = base(); r["events"].insert(0, dict(r["events"][1], seq=0)); W["dup_review_before_matrix"] = r
    r = base(); r["events"][0]["subject_digest"] = r["events"][1]["subject_digest"] = "tree-OLD"; W["matrix_review_on_old_tree"] = r
    r = base(); r["history_complete"] = "yes"; W["complete_is_string"] = r
    r = base(); r["decision_sensitive"] = 1; W["sensitive_is_1"] = r
    r = base(); r["events"].append("junk"); W["non_dict_event"] = r
    r = base(); r["events"] = None; W["events_none"] = r          # added on Codex finding 4995746001
    r = base(); r["events"] = [{"kind": []}]; W["kind_is_list"] = r  # added on Codex finding 4995746001
    return W


def verdicts(path):
    s = importlib.util.spec_from_file_location("g%d" % abs(hash(str(path))), path)
    g = importlib.util.module_from_spec(s); s.loader.exec_module(g)
    out = {}
    for k, v in witnesses().items():
        try:
            out[k] = g.evaluate(json.loads(json.dumps(v)))["status"]
        except Exception as e:
            out[k] = "CRASH:" + type(e).__name__
    return out


def suite(root):
    cmd = [sys.executable, '-I', '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_need_sentinel_history.py']
    r = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    last = (r.stderr.strip().splitlines() or [''])[-1]
    return r.returncode, last, ' '.join(cmd[1:])


def main(argv):
    res, commit = pathlib.Path(argv[1]).resolve(), argv[2]
    print('env: python %s, %s; commit %s' % (platform.python_version(), platform.platform(), commit))
    with tempfile.TemporaryDirectory() as td:
        a = subprocess.run(['git', '-C', str(res), 'archive', commit, 'tools/need_sentinel',
                            'tests/test_need_sentinel_history.py'], capture_output=True)
        if a.returncode != 0:
            print('UNVERIFIED: git archive failed'); return 2
        subprocess.run(['tar', '-x', '-C', td], input=a.stdout, check=True)
        gate = pathlib.Path(td) / 'tools/need_sentinel/history_gate.py'
        orig = gate.read_text()
        rc, last, cmd = suite(td)
        print('baseline: `%s` exit=%d %s' % (cmd, rc, last))
        if rc != 0:
            print('REFUSING TO SCORE: red baseline'); return 2
        ov = verdicts(gate)
        print('original witnesses: %s' % ov)
        for line in MUTS.read_text().splitlines():
            if not line.strip():
                continue
            tag, old, new = line.split('|')
            m = mutate(orig, 'evaluate', old, new)
            if m is None or m == orig:
                print('%s NOT-APPLIED' % tag); continue
            gate.write_text(m)
            took = gate.read_text() != orig
            rc, last, _ = suite(td)
            mv = verdicts(gate)
            diff = {k: '%s->%s' % (ov[k], mv[k]) for k in ov if ov[k] != mv[k]}
            print('%s took_effect=%s suite_exit=%d (%s) witness_changes=%s'
                  % (tag, took, rc, 'CAUGHT' if rc else 'SURVIVED', diff or 'none'))
            gate.write_text(orig)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
