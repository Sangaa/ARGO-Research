"""Author-side mutants of run_e9.py against test_gate.py (ARGO, E9 attempt 4). One neutral rewrite must stay green;
every other arm must turn test_gate.py red with all checks still run. Not a review: HERMUZ's probe is.
usage: python3 -I -B experience-r05-e9/attempt4/author_arms.py ; exit 0 when every arm is as expected."""
import os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
src = (REPO / "experience-r05-e9/run_e9.py").read_text(encoding="utf-8")
ARMS = [  # (name, old, new, expected colour)
    ("neutral: frozen -> bool(frozen)", "    if not (frozen and t2) or differs:", "    if not (bool(frozen) and t2) or differs:", "green"),
    ("drop frozen", "    if not (frozen and t2) or differs:", "    if not t2 or differs:", "red"),
    ("drop the T2 rule and set", "    if not (frozen and t2) or differs:", "    if not frozen or differs:", "red"),
    ("drop differs", "    if not (frozen and t2) or differs:", "    if not (frozen and t2):", "red"),
    ("drop no_card", "    elif not no_card:", "    elif False:", "red"),
    ("drop chose/chose_none", "    elif not (chose or chose_none) or adm_bad:", "    elif adm_bad:", "red"),
    ("drop unreadable admission", "    elif not (chose or chose_none) or adm_bad:", "    elif not (chose or chose_none):", "red"),
    ("T2: rule name not read", 'selection.get("rule") == "FIRST_IN_WINDOW_T2_MULTI_TOKEN"', "True", "red"),
    ("T2: fingerprint not read", '\n          and selection.get("eligible_ids_sha256") == ids_sha256(ids))', ")", "red"),
    ("T2: membership not read", 'decision == "FOUND" and known and sel_id in ids)', 'decision == "FOUND")', "red"),
    ("T2: gate bar lowered to 14", "isinstance(ids, frozenset) and len(ids) >= 15", "isinstance(ids, frozenset) and len(ids) >= 14", "red"),
    ("set: bar lowered to 14", "if len(ids) < 15:", "if len(ids) < 14:", "red"),
    ("set: lock fingerprint not read", "if ids_sha256(ids) != LOCK_IDS_SHA256:", "if False:", "red"),
    ("set: self-reference not excluded", ' == "T2" and not SELFREF_RE.search(text.lower())', ' == "T2"', "red"),
    ("set: rule pins not read", "        if got != want:", "        if False:", "red"),
    ("gate: self-reference ignored", "    elif sel_id in selfref:", "    elif False:", "red"),
    ("gate: lists read from the file again", 'selfref = (set(derived.get("self_reference_cards") or [])', 'differs = [k for k in differs if "self_ref" not in k]; selfref = (set(meta.get("self_reference_cards") or [])', "red"),
    ("gate: same-source not joined", '               | set(derived.get("same_source_cards") or []))', "               )", "red"),
    ("gate: a missing meta field passes", "if k not in meta or meta[k] != derived[k]]", "if k in meta and meta[k] != derived[k]]", "red"),
    ("gate: packet not compared", 'differs += [] if packet == packet_text(texts, receipt) else ["packet.md"]', "pass", "red"),
    ("gate: any word of MAAT's accepted", "    elif word not in (VERDICTS if chose else (NO_SELECTION,)):", "    elif False:", "red"),
    ("gate: MAAT RELEVANT not required", '    elif word != "RELEVANT":', "    elif False:", "red"),
    ("gate: verdict without a link accepted", '    elif word is None or not _url(adm.get("maat_ref")):', "    elif word is None:", "red"),
    ("gate: no answer called a stop, not a wait", '        n = "WAIT"', '        n = "7"', "red"),
    ("frozen ignores the task", 'meta.get("task") == TASK_NO and ', "", "red"),
    ("frozen ignores engine blobs", '\n              and meta.get("engine_blobs") == engine_blobs())', ")", "red"),
    ("layout order reversed", "    for d in ENGINE_DIRS:", "    for d in reversed(ENGINE_DIRS):", "red"),
    ("order: outcome class not read", "        if m is None or m[1] not in MOVE_ON:", "        if m is not None: MOVE_ON.setdefault(m[1], VERDICTS)\n        if m is None:", "red"),
    ("order: 7 moves on", 'MOVE_ON = {"4":', 'MOVE_ON = {"7": VERDICTS, "4":', "red"),
    ("order: 1 moves on", 'MOVE_ON = {"4":', 'MOVE_ON = {"1": VERDICTS, "4":', "red"),
    ("order: second result line ignored", "if len(results) == 1 else None", "if results else None", "red"),
    ("order: MAAT's word not read", '        if adm.get("maat_verdict") not in MOVE_ON[m[1]] or not', "        if not", "red"),
    ("order: MAAT's link not read", ' not in MOVE_ON[m[1]] or not _url(adm.get("maat_ref")):', " not in MOVE_ON[m[1]]:", "red"),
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
