"""Author-side mutants of run_e9.py against test_gate.py (ARGO, E9 attempt 4). One neutral rewrite must stay green;
every other arm must turn test_gate.py red with all checks still run. Not a review: HERMUZ's probe is.
usage: python3 -I -B experience-r05-e9/attempt4/author_arms.py ; exit 0 when every arm is as expected."""
import os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
src = (REPO / "experience-r05-e9/run_e9.py").read_text(encoding="utf-8")
ARMS = [  # (name, old, new, expected colour)
    ("neutral: frozen -> bool(frozen)", "    ok = (frozen and no_card", "    ok = (bool(frozen) and no_card", "green"),
    ("drop frozen", "    ok = (frozen and no_card", "    ok = (True and no_card", "red"),
    ("drop no_card", "ok = (frozen and no_card and auto", "ok = (frozen and True and auto", "red"),
    ("drop auto", "and no_card and auto and outcome", "and no_card and True and outcome", "red"),
    ("drop the whole T2 condition", 'and decision == "FOUND" and t2\n', 'and decision == "FOUND" and True\n', "red"),
    ("T2: rule name not read", 'selection.get("rule") == "FIRST_IN_WINDOW_T2_MULTI_TOKEN"', "True", "red"),
    ("T2: fingerprint not read", '          and selection.get("eligible_ids_sha256") == ids_sha256(ids) and sel_id in ids)', "          and sel_id in ids)", "red"),
    ("T2: membership not read", "== ids_sha256(ids) and sel_id in ids)", "== ids_sha256(ids))", "red"),
    ("T2: gate bar lowered to 14", "isinstance(ids, frozenset) and len(ids) >= 15", "isinstance(ids, frozenset) and len(ids) >= 14", "red"),
    ("set: bar lowered to 14", "if len(ids) < 15:", "if len(ids) < 14:", "red"),
    ("set: lock fingerprint not read", "if ids_sha256(ids) != LOCK_IDS_SHA256:", "if False:", "red"),
    ("set: self-reference not excluded", ' == "T2" and not SELFREF_RE.search(text.lower())', ' == "T2"', "red"),
    ("set: rule pins not read", "        if got != want:", "        if False:", "red"),
    ("drop self-reference at the gate", "          and sel_id not in selfref\n", "", "red"),
    ("same-source not joined", '               | set(meta.get("same_source_cards") or []))', "               )", "red"),
    ("drop MAAT RELEVANT", 'and adm.get("maat_verdict") == "RELEVANT" and', "and", "red"),
    ("frozen ignores the task", 'meta.get("task") == TASK_NO and ', "", "red"),
    ("frozen ignores engine blobs", 'and meta.get("engine_blobs") == engine_blobs())', ")", "red"),
    ("layout order reversed", "    for d in ENGINE_DIRS:", "    for d in reversed(ENGINE_DIRS):", "red"),
    ("order: refusal not required", ' not in text or "RESULT=GATE_REFUSED" not in text:', " not in text:", "red"),
    ("order: MAAT's verdict not required", '        if not (isinstance(adm.get("maat_verdict"), str)', '        if False and not (isinstance(adm.get("maat_verdict"), str)', "red"),
    ("row: hand-made update not noticed", '    if lines[idx[0] + 1].startswith("| ↳"):', "    if False:", "red"),
    ("row: inserted above the anchor", "    lines.insert(idx[0] + 1, ROW)", "    lines.insert(idx[0], ROW)", "red"),
]
total, bad = None, 0
for name, old, new, want in [("baseline", "", "", "green")] + ARMS:
    if old:
        assert src.count(old) == 1, (name, src.count(old))
    mut = src.replace(old, new) if old else src
    with tempfile.TemporaryDirectory() as t:
        T = Path(t)
        for d in REPO.iterdir():
            if d.name not in ("experience-r05-e9", ".git"):
                os.symlink(d, T / d.name)
        shutil.copytree(REPO / "experience-r05-e9", T / "experience-r05-e9", ignore=shutil.ignore_patterns("__pycache__"))
        (T / "experience-r05-e9/run_e9.py").write_text(mut, encoding="utf-8")
        p = subprocess.run([sys.executable, "-I", "-B", str(T / "experience-r05-e9/test_gate.py")], capture_output=True, text=True)
    ran = len(re.findall(r" (?:ok|BAD got=.*)$", p.stdout, re.M))
    red = [l.split("  ")[0].strip() for l in p.stdout.splitlines() if " BAD got=" in l]
    total = total or ran
    colour = "green" if p.returncode == 0 else "red"
    good = colour == want and ran == total and bool(red) == (want == "red")
    bad += not good
    print("%-3s %-38s %-5s ran=%d red=%d %s" % ("OK" if good else "BAD", name, colour, ran, len(red), red[:2]))
print("RESULT=%s (%d arms)" % ("PASS" if not bad else "FAIL", len(ARMS)))
sys.exit(1 if bad else 0)
