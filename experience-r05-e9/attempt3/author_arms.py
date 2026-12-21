import os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
REPO = Path(sys.argv[1]).resolve()
src = (REPO / "experience-r05-e9/run_e9.py").read_text(encoding="utf-8")
ARMS = [
 ("neutral: ok = (frozen and ...) -> ok = bool(frozen) and (...)", "    ok = (frozen and no_card", "    ok = bool(frozen) and (True and no_card"),
 ("drop frozen", "    ok = (frozen and no_card", "    ok = (True and no_card"),
 ("drop no_card", "ok = (frozen and no_card and auto", "ok = (frozen and True and auto"),
 ("drop auto", "and no_card and auto and outcome", "and no_card and True and outcome"),
 ("drop status", 'and status == "VERIFIED_BOUNDED"\n', 'and True\n'),
 ("drop self-reference", "          and sel_id not in selfref\n", "          and True\n"),
 ("drop MAAT RELEVANT", 'and adm.get("maat_verdict") == "RELEVANT" and', 'and True and'),
 ("frozen ignores engine blobs", 'and meta.get("engine_blobs") == engine_blobs())', 'and True)'),
 ("frozen ignores protocol blob", 'and meta.get("protocol_blob") == git_blob((HERE / PROTOCOL).read_bytes())', 'and True'),
 ("no_card ignores requested_id", 'CARD_KEY not in keys and receipt.get("requested_id") is None', 'CARD_KEY not in keys'),
 ("auto ignores selection.selected_id", 'and selection.get("selected_id") == sel_id', ''),
 ("engine layout order reversed", 'for d in ENGINE_DIRS:', 'for d in reversed(ENGINE_DIRS):'),
 ("--card accepted again", '    a = ap.parse_args()\n    if a.phase == "retrieve"', '    ap.add_argument("--card")\n    a = ap.parse_args()\n    if a.phase == "retrieve"'),
]
for i, (name, old, new) in enumerate(ARMS):
    assert src.count(old) == 1, (name, src.count(old))
    mut = src.replace(old, new)
    assert mut != src
    T = Path(tempfile.mkdtemp(prefix="arm%02d_" % i))
    (T / "experience-r05-e9").mkdir()
    for d in ("experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select"):
        os.symlink(REPO / d, T / d)
    shutil.copyfile(REPO / "experience-r05-e9/PROTOCOL_ATTEMPT3.md", T / "experience-r05-e9/PROTOCOL_ATTEMPT3.md")
    shutil.copyfile(REPO / "experience-r05-e9/test_gate.py", T / "experience-r05-e9/test_gate.py")
    (T / "experience-r05-e9/run_e9.py").write_text(mut, encoding="utf-8")
    applied = (T / "experience-r05-e9/run_e9.py").read_text(encoding="utf-8") == mut
    p = subprocess.run([sys.executable, "-I", "-B", str(T / "experience-r05-e9/test_gate.py")], capture_output=True, text=True)
    ran = len(re.findall(r" (ok|BAD got=\S+)$", p.stdout, re.M))
    bad = [l.rsplit("  ", 1)[0].strip() for l in p.stdout.splitlines() if "BAD" in l]
    err = p.stderr.strip().splitlines()[-1] if p.stderr.strip() else ""
    print("%-58s applied=%s ran=%d exit=%d red=%d %s %s" % (name, applied, ran, p.returncode, len(bad), bad[:3], err[:80]))
