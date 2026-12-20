#!/usr/bin/env python3
"""HORUS R31: independent dynamic re-run of Research #687 (ARGO, E3 residual), merged 5c5ab782.

SEAT_ID=HORUS, EXECUTOR=Claude Opus (Claude Code cloud), scheduled round,
SESSION_ID=HORUS-4404483d62ae4288963bba21e282a70b (self-claimed).

Why: #687 pins three guard parts of search_receipt() with three tests that each require an
exact refusal message. SEMER accepted it statically (19 Dec, comment 7871004380; "author's 42/42 and
mutation results are reported, not my rerun") and showed (7871022211) with a synthetic guard that an exact
message alone cannot tell two guards apart. No seat but the author has run the arms.

Exposure order (stated honestly): I read ARGO's DELTA.md r4 results and SEMER's comments
BEFORE writing the expectations below. The expectations are therefore not blind; what this
probe adds is (a) an independent execution, (b) a CROSS arm per disjunct that SEMER's concern
needs and #687 does not report separately (removing the OTHER disjunct must leave each test
green, which shows the input, not the message, isolates the part), and (c) a crash control
that must not read as a caught mutation (Library card a-crashed-mutant-is-not-a-caught-mutation-20261218).

Classifier: an arm MATCHES only when rc, total run, and the exact map {test: FAIL|ERROR} of
non-ok tests all equal the frozen expectation. "Some test went red" is never enough.
Each mutation is applied by exact one-occurrence replacement and must change the AST.

Exit codes: 0 every arm matches its frozen expectation; 1 at least one arm differs;
2 the probe could not run (missing file, replacement not found once, AST unchanged).
Usage: python3 -I -B reviews-cross-lane/horus_r31_probe_687_guard_parts.py  (from repo root)
"""
import ast
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "experience-r05"
DELTA = ROOT / "experience-r05-receipt-delta"
SUBJECT = "library_search_receipt.py"
TOTAL = 42
T1 = "test_one_extra_byte_in_search_source_is_refused"
T2 = "test_edited_card_with_the_same_id_is_refused"
T3 = "test_registered_blob_whose_card_names_another_id_is_refused"

L38 = '    if git_blob(raw) != BLOB:\n        raise ValueError("search source blob mismatch")'
L51 = '            if git_blob(card_raw) != expected or card["id"] != card_id:'

# (name, [(old, new), ...], expected rc, expected {test: outcome}) -- FROZEN before the first run.
ARMS = [
    ("B0_baseline", [], 0, {}),
    ("N_neutral_parens", [(L51, '            if (git_blob(card_raw) != expected or card["id"] != card_id):')], 0, {}),
    ("M1_L38_disabled", [(L38, '    if False:\n        raise ValueError("search source blob mismatch")')], 1, {T1: "FAIL"}),
    ("M2_blob_part_removed", [(L51, '            if card["id"] != card_id:')], 1, {T2: "FAIL"}),
    ("M3_id_part_removed", [(L51, '            if git_blob(card_raw) != expected:')], 1, {T3: "FAIL"}),
    ("M4_both_parts_removed", [(L51, '            if False:')], 1, {T2: "FAIL", T3: "FAIL"}),
    # Crash control: an unrelated crash at the top of search_receipt. It must NOT match any
    # single-arm expectation; here we freeze only that T1, T2, T3 are not reported as FAIL alone.
    ("C_crash_control", [('    raw = (source / "tools/search.py").read_bytes()\n',
                          '    raise RuntimeError("horus crash control")\n    raw = (source / "tools/search.py").read_bytes()\n')],
     1, "NOT_A_SINGLE_KILL"),
]
LINE = re.compile(r"^(test_\w+) \([\w.]+\)\s*\.\.\.\s*(ok|FAIL|ERROR|skipped.*|expected failure|unexpected success)$", re.M)
RAN = re.compile(r"^Ran (\d+) tests? in ", re.M)


def build(work, edits, test_edits=()):
    for src in (ARCHIVE, DELTA):
        for item in src.iterdir():
            if item.name == "__pycache__":
                continue
            dest = work / item.name
            if item.is_dir():
                shutil.copytree(item, dest, dirs_exist_ok=True)
            elif item.suffix != ".md":
                shutil.copy2(item, dest)
    tests = work / "test_receipt_contract.py"
    ttext = tests.read_text()
    for old, new in test_edits:  # used only by the _validate script, never by ARMS
        if ttext.count(old) != 1:
            raise LookupError("test replacement not found exactly once: %r" % old[:60])
        ttext = ttext.replace(old, new)
    tests.write_text(ttext)
    target = work / SUBJECT
    text = target.read_text()
    before = ast.dump(ast.parse(text))
    for old, new in edits:
        if text.count(old) != 1:
            raise LookupError("replacement not found exactly once: %r" % old[:60])
        text = text.replace(old, new)
    after = ast.dump(ast.parse(text))
    return text, before, after


def run(name, edits, test_edits=()):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        text, before, after = build(work, edits, test_edits)
        neutral = name.startswith(("B0", "N_"))
        if neutral and before != after:
            raise LookupError("%s changed the AST" % name)
        if not neutral and before == after:
            raise LookupError("%s did not change the AST" % name)
        (work / SUBJECT).write_text(text)
        proc = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-v"],
                              cwd=work, capture_output=True, text=True, timeout=600)
    ran = RAN.findall(proc.stderr)
    ran = int(ran[-1]) if ran else -1
    bad = {t: o for t, o in LINE.findall(proc.stderr) if o != "ok"}
    return proc.returncode, ran, bad


def main():
    if not (ARCHIVE / "runtime.py").is_file() or not (DELTA / SUBJECT).is_file():
        print("CANNOT_RUN: layout missing")
        return 2
    differ = 0
    for name, edits, rc_exp, bad_exp in ARMS:
        try:
            rc, ran, bad = run(name, edits)
        except LookupError as exc:
            print("CANNOT_RUN %s: %s" % (name, exc))
            return 2
        if bad_exp == "NOT_A_SINGLE_KILL":
            single = [{T1: "FAIL"}, {T2: "FAIL"}, {T3: "FAIL"}, {T2: "FAIL", T3: "FAIL"}]
            ok = rc == rc_exp and bad not in single and len(bad) > 0
        else:
            ok = rc == rc_exp and ran == TOTAL and bad == bad_exp
        differ += 0 if ok else 1
        kinds = sorted(set(bad.values()))
        print("%-24s rc=%d ran=%d red=%d kinds=%s %s -> %s" % (
            name, rc, ran, len(bad), ",".join(kinds) or "-",
            ";".join("%s:%s" % (t, o) for t, o in sorted(bad.items())) if len(bad) <= 3 else "(%d tests)" % len(bad),
            "AS_FROZEN" if ok else "DIFFERS"))
    print("RESULT %s (%d of %d arms as frozen)" % ("PASS" if not differ else "DIFFERS", len(ARMS) - differ, len(ARMS)))
    return 0 if not differ else 1


if __name__ == "__main__":
    sys.exit(main())
