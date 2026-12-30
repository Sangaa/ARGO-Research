import pathlib, subprocess, sys, tempfile
H = pathlib.Path(__file__).resolve().parent
T = H / "prompt_decay.py"
def run(*a):
    return subprocess.run([sys.executable, "-I", "-B", str(T), *a], capture_output=True, text=True)
def test_stale_after_dates():
    r = run(str(H/"fixtures/stale.txt"), "--today", "2027-01-05")
    assert r.returncode == 1, r.stdout
    kinds = [l.split(": ")[1] for l in r.stdout.splitlines() if l.startswith("line ")]
    assert kinds.count("PAST_DATE") == 2 and kinds.count("SUPERSEDED") == 1 and kinds.count("NO_END") == 1, r.stdout
def test_same_text_before_the_date_is_not_past():
    r = run(str(H/"fixtures/stale.txt"), "--today", "2026-12-30")
    assert "PAST_DATE" not in r.stdout, r.stdout
def test_fresh_is_clean_before_the_date():
    r = run(str(H/"fixtures/fresh.txt"), "--today", "2026-12-30")
    assert r.returncode == 0 and "PROMPT_DECAY=CLEAN" in r.stdout, r.stdout
def test_negated_rule_is_not_superseded():
    r = run(str(H/"fixtures/fresh.txt"), "--today", "2027-01-05")
    assert "SUPERSEDED" not in r.stdout and "NO_END" not in r.stdout, r.stdout
def test_unreadable_is_exit_2_not_clean():
    r = run("/nonexistent/prompt.txt")
    assert r.returncode == 2 and "UNREADABLE" in r.stdout and "CLEAN" not in r.stdout
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f: f.write("  \n")
    r = run(f.name); assert r.returncode == 2 and "UNREADABLE" in r.stdout
if __name__ == "__main__":
    for k, v in dict(globals()).items():
        if k.startswith("test_"): v(); print("PASS", k)
