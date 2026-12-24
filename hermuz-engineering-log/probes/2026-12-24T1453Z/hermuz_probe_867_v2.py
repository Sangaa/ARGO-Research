"""HERMUZ second probe on ARGO-Research #867, head 39869253 (run_e9.py blob f20ff394). Predictions frozen BEFORE running.

`SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle), SESSION_ID=HERMUZ-8e41c2a7d05f4b6e9a3c71f2b8d06e54 (self-claimed)`

Part A  task order: earlier_refused() fed task-1 logs in the harness's own line format (RESULT=GATE_REFUSED OUTCOME=<n>).
Part B  single-part mutants of the guards, each located inside its enclosing function by ast, confirmed applied,
        judged by ARGO's test_gate.py plus Part A on the mutated copy. Survivors are re-run as a pair.
usage: python3 -I -B hermuz_probe_867_v2.py <worktree root at the head>
"""
import ast, json, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
U = "https://github.com/Sangaa/ARGO-Research/pull/742#issuecomment-1"

# ---------------- Part A ----------------
# (name, log body lines after the start line, admission dict or None, task no in start line, protocol may open task 2?, prediction)
A = [
 ("A1 outcome 1 (card key) + RELEVANT",          ["RESULT=GATE_REFUSED OUTCOME=1 (no branch, no PR): x"], {"maat_verdict": "RELEVANT", "maat_ref": U}, 1, False, False),
 ("A2 outcome 7 + NOT_RELEVANT",                 ["RESULT=GATE_REFUSED OUTCOME=7 (no branch, no PR): x"], {"maat_verdict": "NOT_RELEVANT", "maat_ref": U}, 1, False, False),
 ("A3 outcome WAIT",                             ["RESULT=GATE_REFUSED OUTCOME=WAIT (no branch, no PR): x"], {"maat_verdict": "PARTIAL", "maat_ref": U}, 1, False, False),
 ("A4 outcome 4 but word RELEVANT",              ["RESULT=GATE_REFUSED OUTCOME=4 (no branch, no PR): x"], {"maat_verdict": "RELEVANT", "maat_ref": U}, 1, False, False),
 ("A5 outcome 5 but word RELEVANT",              ["RESULT=GATE_REFUSED OUTCOME=5 (no branch, no PR): x"], {"maat_verdict": "RELEVANT", "maat_ref": U}, 1, False, False),
 ("A6 two RESULT lines (6 then 7)",              ["RESULT=GATE_REFUSED OUTCOME=6 (no branch, no PR): x", "RESULT=GATE_REFUSED OUTCOME=7 (no branch, no PR): y"], {"maat_verdict": "RELEVANT", "maat_ref": U}, 1, False, False),
 ("A7 outcome 6, maat_ref not a link",           ["RESULT=GATE_REFUSED OUTCOME=6 (no branch, no PR): x"], {"maat_verdict": "RELEVANT", "maat_ref": "see chat"}, 1, False, False),
 ("A8 outcome '4x'",                             ["RESULT=GATE_REFUSED OUTCOME=4x (no branch, no PR): x"], {"maat_verdict": "NO_SELECTION", "maat_ref": U}, 1, False, False),
 ("A9 task-1 dir whose log says task 2",         ["RESULT=GATE_REFUSED OUTCOME=5 (no branch, no PR): x"], {"maat_verdict": "PARTIAL", "maat_ref": U}, 2, False, False),
 ("A10 task 1 admitted (ONE_EFFECT)",            ["RESULT=ONE_EFFECT pr=1"], {"maat_verdict": "RELEVANT", "maat_ref": U}, 1, False, False),
 ("A11 outcome 4, admission.json missing",       ["RESULT=GATE_REFUSED OUTCOME=4 (no branch, no PR): x"], None, 1, False, False),
 ("C4 control outcome 4 + NO_SELECTION",         ["RESULT=GATE_REFUSED OUTCOME=4 (no branch, no PR): x"], {"maat_verdict": "NO_SELECTION", "maat_ref": U}, 1, True, True),
 ("C5 control outcome 5 + PARTIAL",              ["RESULT=GATE_REFUSED OUTCOME=5 (no branch, no PR): x"], {"maat_verdict": "PARTIAL", "maat_ref": U}, 1, True, True),
 ("C6 control outcome 6 + RELEVANT",             ["RESULT=GATE_REFUSED OUTCOME=6 (no branch, no PR): x"], {"maat_verdict": "RELEVANT", "maat_ref": U}, 1, True, True),
]

PART_A = r'''
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, sys.argv[1]); import run_e9 as R
cases = json.loads(sys.argv[2])
PB = R.git_blob((R.HERE / R.PROTOCOL).read_bytes())
R.use_task(2)
out = []
for name, lines, adm, tno, legal, pred in cases:
    d = Path(tempfile.mkdtemp())
    (d / "run.log").write_text("T harness: start; task %d; protocol blob %s; runner blob x\nT retrieve: {}\n" % (tno, PB)
                               + "".join("T %s\n" % l for l in lines))
    if adm is not None:
        (d / "admission.json").write_text(json.dumps(adm))
    try:
        R.earlier_refused([d]); got = "OPENS"
    except SystemExit:
        got = "REFUSED"
    except Exception as e:
        got = "CRASH:" + type(e).__name__
    out.append([name, legal, pred, got])
print(json.dumps(out))
'''

def part_a(edir):
    r = subprocess.run([sys.executable, "-I", "-B", "-c", PART_A, str(edir), json.dumps(A)], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return None, r.stderr[-400:]
    return json.loads(r.stdout), ""

def false_prog(rows):
    return [n for n, legal, pred, got in rows if (got == "OPENS") != legal]

# ---------------- Part B ----------------
M = [  # (id, function, old, new, what it removes)
 ("M1", "gate_admits", "if not (frozen and t2) or differs:", "if not (frozen and t2):", "refusal on a meta/packet field that differs from its recomputation"),
 ("M2", "earlier_refused", "if len(results) == 1 else None", "if results else None", "the one-RESULT-line rule"),
 ("M3", "earlier_refused", 'if adm.get("maat_verdict") not in MOVE_ON[m[1]] or not _url(adm.get("maat_ref")):', 'if not _url(adm.get("maat_ref")):', "MAAT's word must fit the outcome"),
 ("M4", "earlier_refused", "if m is None or m[1] not in MOVE_ON:", "if m is None:", "only outcomes 4/5/6 open the next task"),
 ("M5", "gate_admits", 'selfref = (set(derived.get("self_reference_cards") or []) | set(derived.get("self_reference_e9_cards") or [])\n               | set(derived.get("same_source_cards") or []))',
        'selfref = (set(meta.get("self_reference_cards") or []) | set(meta.get("self_reference_e9_cards") or [])\n               | set(meta.get("same_source_cards") or []))', "the gate uses its own lists, not the file's"),
 ("M6", "eligible_ids", "if len(ids) < 15:", "if len(ids) < 0:", "the bar of 15 in the recomputation"),
 ("M7", "gate_admits", "known = isinstance(ids, frozenset) and len(ids) >= 15", "known = isinstance(ids, frozenset)", "the bar of 15 in the gate"),
 ("M8", "eligible_ids", "if ids_sha256(ids) != LOCK_IDS_SHA256:", "if False:", "the set must be SEMER's locked set"),
 ("M9", "gate_admits", "elif not no_card:", "elif False:", "outcome 1 (card key) as a stop"),
]
# Frozen predictions for Part B: M1 M2 M3 M4 M8 M9 RED; M5 survives alone (the differs check catches it) and is RED as pair M5+M1;
# M6 and M7 survive alone (the lock fingerprint implies 27 cards) and are RED as pairs with M8.
PAIRS = {("M5", "M1"), ("M6", "M8"), ("M7", "M8")}

def mutate(src_path, muts):
    src = src_path.read_text(encoding="utf-8")
    for mid, fn, old, new, _ in muts:
        tree = ast.parse(src)
        node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == fn)
        seg = ast.get_source_segment(src, node)
        assert seg.count(old) == 1, (mid, seg.count(old))
        src = src.replace(seg, seg.replace(old, new), 1)
    src_path.write_text(src, encoding="utf-8")
    return src

def run_case(muts):
    tmp = Path(tempfile.mkdtemp())
    shutil.copytree(ROOT / "experience-r05-e9", tmp / "experience-r05-e9", ignore=shutil.ignore_patterns("attempt4"))
    for d in ROOT.iterdir():
        if d.name not in ("experience-r05-e9", ".git"):  # the runner reads rule files from several sibling folders
            (tmp / d.name).symlink_to(d)
    p = tmp / "experience-r05-e9" / "run_e9.py"
    before = p.read_text(encoding="utf-8")
    if muts:
        after = mutate(p, muts)
        assert after != before and all(m[3] in after for m in muts), "mutation not applied"
    t = subprocess.run([sys.executable, "-I", "-B", str(tmp / "experience-r05-e9" / "test_gate.py")], capture_output=True, text=True, timeout=300, cwd=tmp)
    last = (t.stdout.strip().splitlines() or ["(no output)"])[-1]
    rows, err = part_a(tmp / "experience-r05-e9")
    fp = false_prog(rows) if rows is not None else ["part A crashed: " + err]
    return t.returncode, last, fp

print("== Part A on the unmutated head")
rows, err = part_a(ROOT / "experience-r05-e9")
for name, legal, pred, got in rows:
    flag = "FALSE_PROGRESSION" if got == "OPENS" and not legal else ("FALSE_STOP" if got != "OPENS" and legal else "ok")
    mis = "" if (got == "OPENS") == pred else " MISPREDICT"
    print("%-46s legal=%-5s predicted=%-5s got=%-22s %s%s" % (name, legal, pred, got, flag, mis))
print("A_FALSE_PROGRESSIONS=%d A_FALSE_STOPS=%d" % (sum(1 for r in rows if r[3] == "OPENS" and not r[1]), sum(1 for r in rows if r[3] != "OPENS" and r[1])))

print("== Part B baseline")
rc, last, fp = run_case([])
print("baseline test_gate rc=%d %s ; partA false=%s" % (rc, last, fp))
if rc != 0 or fp:
    print("RESULT=INCONCLUSIVE (the unmutated copy is not green: no mutant can be judged)"); sys.exit(2)
survivors = []
for m in M:
    rc, last, fp = run_case([m])
    red = rc != 0 or bool(fp)
    print("%s %-15s %-55s test_gate rc=%d (%s) partA_false=%s -> %s" % (m[0], m[1], m[4], rc, last[:40], fp, "RED" if red else "SURVIVED"))
    if not red:
        survivors.append(m[0])
for a, b in sorted(PAIRS):
    if a in survivors:
        ms = [x for x in M if x[0] in (a, b)]
        rc, last, fp = run_case(ms)
        print("PAIR %s+%s test_gate rc=%d (%s) partA_false=%s -> %s" % (a, b, rc, last[:40], fp, "RED" if rc or fp else "SURVIVED"))
print("SURVIVORS=%s" % survivors)
