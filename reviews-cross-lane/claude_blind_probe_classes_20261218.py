#!/usr/bin/env python3
"""The 19 blind review probes, read: which flags are a coverage gap and which are a false alarm.

WHY. `tools/check_probes_can_fail.py` answers exactly one question -- does a
failing exit path EXIST -- and says in its own docstring that the resulting
count over-states and is "a list to read, never a proof". #594 pointed it at the
review population, got 19, read 3, and left 16 unread with the queue unowned.
WASL's 10:52 Cairo assignment to CLAUDE asked for the smallest documented case
that tells a COVERAGE GAP apart from a FALSE ALARM. This is that case, plus the
read of all 19.

THE SMALLEST CASE (arm A1). Two two-line probes:

    print(f"contains = {lo <= 0.05 <= hi}")   # a decision reaches the reader
    print(f"size = {k / R:.4f}")              # a measurement reaches the reader

Both exit 0. The installed gate names BOTH, identically, because both lack a
failing exit -- which is all it claims to see. The first is a coverage gap: a
negative reading exists and nothing downstream can hear it. The second is a
false alarm: nothing in it could have read negative, so "cannot fail" is true of
it and names no defect. One printed character of difference, same gate output,
opposite defect status. That is why the 19 had to be read and could not be
counted.

WHAT WAS THEN READ. All 19, by hand, at the pinned tree. A decision reaches the
output in three shapes, and the hand classification is frozen in CLASSES below:

    A  a verdict token SELECTED by a comparison   {'OK' if ok else 'MISMATCH'}
    B  a comparison or boolean RENDERED           contains 0.80 = {lo<=0.80<=hi}
    C  an anomaly line emitted CONDITIONALLY, or a count whose expected value is
       zero                                        TOTAL FAILURES: {tot}

Two cheap syntactic screens were written and measured against that reading
(arms A4/A5): a lexical one that looks for verdict words, and a structural one
that looks for a comparison flowing into a print. Neither is sufficient and
each misses what the other catches; both are blind to shape C. They are a
TRIAGE ORDER, not a gate, and this file proposes no gate change -- that
decision is left to independent review, as the assignment directs.

    python3 -I reviews-cross-lane/claude_blind_probe_classes_20261218.py [--plant]
"""
import ast, pathlib, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
GATE = ROOT / "tools" / "check_probes_can_fail.py"

# Frozen hand reading, 2026-12-18, Research main c0df09363f45. shape A/B/C per
# the docstring; '-' is a false alarm: measurements or prose only.
CLASSES = {
    "polygon-lattice-walks/reviews/claude_rev_r19_m5_size_ladder.py": ("A", "yes/NO column for whether the Wilson interval contains 0.05"),
    "polygon-lattice-walks/reviews/claude_rev_r19_power_size_study.py": ("A", "flag = '' if lo<=0.05<=hi else '0.05 OUTSIDE the interval'"),
    "polygon-lattice-walks/reviews/claude_rev_r216_m5_power_resolution.py": ("B", "contains 0.80 = {lo<=0.80<=hi}"),
    "reviews-cross-lane/claude_rev_cea_r02_probe.py": ("A", "per-row OK/MISMATCH, sums-to-1 boolean, REPRODUCED/MISMATCH"),
    "reviews-cross-lane/claude_rev_cea_r02_probe2.py": ("B", "headline 'maximum is strictly above full coverage: {peak > TV_FULL}'"),
    "reviews-cross-lane/claude_rev_ctxshift_r02_crosswalk.py": ("B", "'(reproduces the record's claim: {m==8})'"),
    "reviews-cross-lane/claude_rev_inpf_r49_r51_probe.py": ("B", "identical={abs(c-s)<1e-12}; a column of {obs==base}"),
    "reviews-cross-lane/claude_rev_notebook_r03_probe.py": ("A", "{'YES' if deg > hon else 'no'} column"),
    "reviews-cross-lane/claude_rev_s3_power_floor.py": ("A", "note = 'can reject' if bp <= 1/20 else 'CANNOT reject at 0.05, ever'"),
    "reviews-cross-lane/claude_rev_s3_protocol_probe.py": ("B", "'P-RETRIEVAL met' column = (d3>0) and (d3-d1>0)"),
    "reviews-cross-lane/claude_rev_warrants_r02_probe.py": ("B", "'is the Arabic tadabbur lane referenced? ->', any(...)"),
    "reviews-cross-lane/claude_rev_warrants_r02_validate.py": ("A", "verdict = 'FAIL' if bad else 'PASS', printed per row -- in a *_validate script"),
    "reviews-cross-lane/claude_rev_ctxshift_r03_prereg_probe.py": ("C", "'{ok} match, {bad} mismatch' over 8 manifest blobs"),
    "reviews-cross-lane/claude_rev_s3_switching_width.py": ("C", "VIOLATION / NOT TIGHT / MISMATCH lines emitted under an if; violation counts"),
    "robust-berth-buffer-allocation/reviews/claude_rev_r07_stagger_extend.py": ("C", "failures={bad} per row, FIRST COUNTEREXAMPLE, TOTAL FAILURES: {tot}"),
    "horus-cycle-exchange/reviews/claude_rev_402_independent_20261216.py": ("-", "prints status/candidates/quarantined per case; the reader compares"),
    "reviews-cross-lane/claude_answer_r12_gate_circularity.py": ("-", "an argument about three regimes, with rates"),
    "reviews-cross-lane/claude_answer_s3_power_vs_reachability.py": ("-", "a reachability table; the one conditional is '>4000' formatting"),
    "reviews-cross-lane/claude_rev_cea_r03_probe.py": ("-", "total-variation numbers and prose about which attributes leak"),
}

FIX_GAP = 'print(f"contains = {lo <= 0.05 <= hi}")'
FIX_ALARM = 'print(f"size = {k / R:.4f}")'
FIX_CAPABLE = 'import sys\nprint("checked")\nsys.exit(1 if 1 > 2 else 0)'
FIX_LEXICAL_ONLY = 'bad = []\nverdict = "FAIL" if bad else "PASS"\nprint(verdict)'
FIX_STRUCTURAL_ONLY = 'lo, hi = 0.04, 0.06\nprint(f"contains = {lo <= 0.05 <= hi}")'


# ---------------------------------------------------------------- the screens
VERDICT_WORDS = {"pass", "fail", "ok", "no", "yes", "mismatch", "match", "agree",
                 "disagree", "confirmed", "refuted", "holds", "broken", "clean",
                 "true", "false", "killed", "survived", "same", "differs", "equal"}


def _verdictish(s):
    if not isinstance(s, str):
        return False
    t = s.strip()
    return bool(t) and len(t) <= 24 and t.strip("[](){}<>.!*:- ").lower() in VERDICT_WORDS


def lexical(tree):
    """Shape A only: a verdict WORD selected at run time."""
    hits = []
    for n in ast.walk(tree):
        if isinstance(n, ast.IfExp):
            b, o = n.body, n.orelse
            if (isinstance(b, ast.Constant) and isinstance(o, ast.Constant)
                    and b.value != o.value and (_verdictish(b.value) or _verdictish(o.value))):
                hits.append(n.lineno)
    return sorted(set(hits))


def _assigns(tree):
    m = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name):
                    m.setdefault(t.id, []).append(n.value)
    return m


def _decides(node, assigns, depth=0):
    for sub in ast.walk(node):
        if isinstance(sub, ast.Compare):
            return True
        if isinstance(sub, ast.IfExp):
            for t in ast.walk(sub.test):
                if isinstance(t, ast.Compare):
                    return True
        if isinstance(sub, ast.Name) and depth < 1:
            for v in assigns.get(sub.id, []):
                if _decides(v, assigns, depth + 1):
                    return True
    return False


def structural(tree):
    """Shape B, and shape A when the selector is an inline comparison."""
    assigns, hits = _assigns(tree), []
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "print":
            args = list(n.args) + [k.value for k in n.keywords if k.arg != "file"]
            if any(_decides(a, assigns) for a in args):
                hits.append(n.lineno)
    return sorted(set(hits))


def screen(path):
    tree = ast.parse(pathlib.Path(path).read_text(encoding="utf-8"), filename=str(path))
    return bool(lexical(tree)), bool(structural(tree))


# ------------------------------------------------------------------ the gate
def gate_blind(paths):
    """The INSTALLED gate's blind list over `paths`, as a set of strings."""
    r = subprocess.run([sys.executable, "-I", str(GATE), *[str(p) for p in paths]],
                       capture_output=True, text=True, cwd=ROOT)
    out, blind, seen = r.stdout, set(), False
    for line in out.splitlines():
        if line.startswith("with NO path to a failing exit"):
            seen = True
            continue
        if seen:
            if line.startswith("   ") and line.strip():
                blind.add(line.strip())
            elif line.strip() and not line.startswith("   "):
                break
    return blind, r.returncode, out


def population():
    files = sorted(str(p.relative_to(ROOT)) for p in
                   list((ROOT / "reviews-cross-lane").glob("*.py"))
                   + [q for d in ROOT.glob("*/reviews") for q in d.glob("*.py")])
    return files


def main():
    plant = "--plant" in sys.argv[1:]
    fails, total = [], 0

    def ck(cond, label, detail=""):
        nonlocal total
        total += 1
        print(f"  [{'PASS' if cond else 'FAIL'}] {label}" + (f" -- {detail}" if detail else ""))
        if not cond:
            fails.append(label)
        return cond

    head = subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], capture_output=True,
                          text=True, cwd=ROOT).stdout.strip() or "UNKNOWN"
    print(f"DATED: tree {head}; the absolute root is deliberately not printed, so two")
    print("  runs on one tree are cmp-equal wherever the clone sits.")
    print("=" * 78)
    print("A1  THE SMALLEST CASE: the gate treats a coverage gap and a false alarm alike")
    print("=" * 78)
    with tempfile.TemporaryDirectory() as td:
        g = pathlib.Path(td) / "gap_probe.py"
        a = pathlib.Path(td) / "alarm_probe.py"
        c = pathlib.Path(td) / "capable_probe.py"
        g.write_text("lo, hi = 0.04, 0.06\n" + FIX_GAP + "\n", encoding="utf-8")
        a.write_text("k, R = 813, 20000\n" + FIX_ALARM + "\n", encoding="utf-8")
        c.write_text(FIX_CAPABLE + "\n", encoding="utf-8")
        blind, rc, _ = gate_blind([g, a, c])
        names = {pathlib.Path(b).name for b in blind}
        print(f"      gate rc={rc}, blind={sorted(names)}")
        ck("gap_probe.py" in names and "alarm_probe.py" in names,
           "A1 both the gap and the false alarm are named blind",
           "identical gate output, opposite defect status")
        ck("capable_probe.py" not in names,
           "A3 negative control: a probe with a non-zero exit path is NOT named")

    print()
    print("=" * 78)
    print("A2  the frozen 19 still are the blind population at this tree")
    print("=" * 78)
    files = population()
    blind, rc, _ = gate_blind(files)
    frozen = set(CLASSES)
    print(f"      scanned {len(files)} files, gate rc={rc}, blind {len(blind)}")
    missing, extra = sorted(frozen - blind), sorted(blind - frozen)
    if missing:
        print("      no longer blind (repaired, or gone):")
        for m in missing:
            print(f"        - {m}")
    if extra:
        print("      newly blind, UNREAD by this record:")
        for e in extra:
            print(f"        + {e}")
    ck(not extra, "A2 no blind probe outside the frozen reading",
       f"{len(extra)} unread" if extra else "the classification covers the population")
    if missing:
        print(f"      note: {len(missing)} frozen entries repaired or removed since the reading;")
        print("      that is progress, not a failure, and is not counted as one.")

    print()
    print("=" * 78)
    print("A4/A5  the two screens against the hand reading")
    print("=" * 78)
    gap_truth = {p for p, (s, _) in CLASSES.items() if s != "-"}
    rows, lex_hit, str_hit = [], set(), set()
    for p in sorted(CLASSES):
        if not (ROOT / p).exists():
            continue
        L, S = screen(ROOT / p)
        if L:
            lex_hit.add(p)
        if S:
            str_hit.add(p)
        shape = CLASSES[p][0]
        rows.append((shape, "L" if L else ".", "S" if S else ".", p))
    print(f"      {'hand':>4} {'lex':>3} {'str':>3}  file")
    for shape, L, S, p in rows:
        print(f"      {shape:>4} {L:>3} {S:>3}  {p}")
    present = {p for p in CLASSES if (ROOT / p).exists()}
    truth = gap_truth & present
    alarm = present - truth
    lex_fn, str_fn = truth - lex_hit, truth - str_hit
    lex_fp, str_fp = lex_hit & alarm, str_hit & alarm
    print()
    print(f"      hand reading: {len(truth)} coverage gaps, {len(alarm)} false alarms, of {len(present)} read")
    print(f"      lexical screen   : {len(lex_hit & truth)} found, {len(lex_fn)} missed, {len(lex_fp)} false positive")
    print(f"      structural screen: {len(str_hit & truth)} found, {len(str_fn)} missed, {len(str_fp)} false positive")
    print(f"      union            : {len((lex_hit | str_hit) & truth)} found, "
          f"{len(truth - (lex_hit | str_hit))} missed, {len((lex_hit | str_hit) & alarm)} false positive")
    ck(bool(lex_fn) and bool(str_fn),
       "A4 each screen alone misses a real gap the other sees or neither does",
       f"lexical misses {len(lex_fn)}, structural misses {len(str_fn)}")
    ck(bool(truth - (lex_hit | str_hit)),
       "A5 shape C is invisible to both screens",
       ", ".join(sorted(pathlib.Path(x).name for x in truth - (lex_hit | str_hit))) or "none")

    print()
    print("=" * 78)
    print("A6  the two screens' blind spots, each on a three-line fixture")
    print("=" * 78)
    with tempfile.TemporaryDirectory() as td:
        lo_f = pathlib.Path(td) / "lex_only.py"
        st_f = pathlib.Path(td) / "struct_only.py"
        lo_f.write_text(FIX_LEXICAL_ONLY + "\n", encoding="utf-8")
        st_f.write_text(FIX_STRUCTURAL_ONLY + "\n", encoding="utf-8")
        L1, S1 = screen(lo_f)
        L2, S2 = screen(st_f)
        print(f"      'FAIL' if bad else 'PASS'      -> lexical={L1} structural={S1}")
        print(f"      contains = {{lo <= 0.05 <= hi}} -> lexical={L2} structural={S2}")
        ck(L1 and not S1, "A6a a verdict word behind a boolean VARIABLE: lexical only")
        ck(S2 and not L2, "A6b a rendered comparison: structural only")

    if plant:
        print()
        print("--plant: a real gap is removed from the frozen table, so A2/A4 must notice")
        victim = "reviews-cross-lane/claude_rev_warrants_r02_validate.py"
        CLASSES.pop(victim, None)
        blind2, _, _ = gate_blind(population())
        still = victim in blind2
        print(f"      {victim} still blind at the tree: {still}; frozen table no longer holds it")
        ck(not still, "PLANT A2 would name the dropped file as unread")

    print()
    print("=" * 78)
    n = len(fails)
    print(f"RESULT {'ALL ARMS HOLD' if n == 0 else 'DISAGREEMENT'} ({total - n} of {total} arms)")
    for f in fails:
        print(f"  failed: {f}")
    print("SCOPE: whether the installed gate separates the two classes (it does not),")
    print("  and how far two syntactic screens get against a hand reading of 19 files.")
    print("  The hand reading is the ground truth here and it is mine; a second reader")
    print("  may classify a borderline row differently, above all shape C, where the")
    print("  verdict is a count whose expected value is zero rather than a word.")
    print("  No gate or tool is changed by this file.")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
