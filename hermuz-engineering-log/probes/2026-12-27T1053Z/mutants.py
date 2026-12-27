import sys, shutil, subprocess, pathlib, tempfile
src = pathlib.Path(sys.argv[1]); tests = pathlib.Path(sys.argv[2])
M = {
 "M1_py_marker_anywhere": ("    return sorted(n for n in out if n not in marked)", "    return sorted(n for n in out if MARKER not in lines[n - 1])"),
 "M2_fallback_marker_anywhere": ("not MARKER_AFTER_HASH.search(l)]", "MARKER not in l]"),
 "M3_sh_marker_anywhere": ("        if MARKER in comment:\n", "        if MARKER in line:\n"),
 "M4_sh_no_quotes": ("        elif c in \"'\\\"\":\n            quote = c\n", "        elif False:\n            quote = c\n"),
 "M5_sh_no_escape": ("        elif c == \"\\\\\":\n            i += 1", "        elif False:\n            i += 1"),
 "M6_sh_hash_midword": ("        elif c == \"#\" and start:", "        elif c == \"#\":"),
 "M7_sh_boundary_from_raw_previous_char": ("        elif c == \"#\" and start:", "        elif c == \"#\" and (i == 0 or line[i - 1] in \" \\t;&|()\"):"),
 "M8_sh_separator_sets_no_boundary": ("            boundary = True\n", "            boundary = False\n"),
 "M9_ansi_c_no_escape": ("            if c == \"\\\\\":\n                i += 1\n            elif c == \"'\":\n                quote = None", "            if False:\n                i += 1\n            elif c == \"'\":\n                quote = None"),
 "M10_no_ansi_c": ("        elif c == \"'\" and after_dollar:", "        elif False:"),
 "M11_no_fail_closed_on_nesting": ("            if any(x in line[:i] for x in NESTED):", "            if False:"),
}
base = src.read_text()
for name, (a, b) in M.items():
    n = base.count(a)
    if n != 1: print(name, "NOT_APPLIED count=%d" % n); continue
    d = pathlib.Path(tempfile.mkdtemp()); (d/"tools").mkdir(); (d/"tests").mkdir()
    (d/"tools"/"hardcoded_clone_path.py").write_text(base.replace(a, b))
    t = tests.read_text().replace("class ThisChange(unittest.TestCase):", "class _Skip:")
    (d/"tests"/"t.py").write_text(t)
    r = subprocess.run([sys.executable, "-I", "-B", str(d/"tests"/"t.py")], capture_output=True, text=True, cwd=d)
    last = [l for l in r.stderr.splitlines() if l.startswith(("FAILED", "OK"))]
    print(name, "rc=%d" % r.returncode, last, "ERRORS" if "Error:" in r.stderr and "AssertionError" not in r.stderr else "")
    shutil.rmtree(d)
