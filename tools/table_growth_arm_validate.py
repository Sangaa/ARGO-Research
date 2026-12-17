#!/usr/bin/env python3
"""table_growth_arm_validate.py -- the arm that moves a table must itself be load-bearing.

`table_growth_arm.py` exists so a certificate's expectation can be shown to TRACK its
subject's table rather than to coincide with it.  An arm that cannot discriminate is
worse than no arm: it reports every certificate as tracking, and the house has twice
shipped a guard that was green because it could not fail.

So this file asks of the arm what the arm asks of a certificate:

  * it GROWS what it says it grows -- dict, list, tuple, nested entries -- and the growth
    is observable in the re-parsed text, not merely in the tree that was edited;
  * the entry it appends is DISJOINT: distinguishable from every existing entry and a
    substring of none of them.  This is a regression control for a real defect.  The
    first version of this arm suffixed the last key, so `local_name_only.py` grew a
    sibling `local_name_only.py__grown`.  Both certificates in `reviews-cross-lane/`
    match their rows by substring and refused that name set as ambiguous -- correctly.
    An arm whose mutation a sound guard must refuse reports tracking failures that are
    its own fault;
  * it REFUSES rather than guesses, with exit 2, over every input it cannot speak about:
    nothing read, nothing parsed, no such binding, a binding that is not a literal, a set
    whose dedup would make the growth inert, an empty collection, an unpacking, an entry
    whose shape cannot be made distinguishable;
  * it NEVER WRITES to the subject, and never overwrites anything.

Every expectation below is derived from the case table in this same run, never typed.
A typed count and a derived count pass identically until the table moves, which is the
whole subject of the tool this file validates, and growing THIS file's table with the
tool is one of the cases.

  exit 0  every case behaved as its row says
  exit 1  some case did not
  exit 2  UNVERIFIED -- no case ran, so nothing was measured
"""
import ast as _ast
import pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
ARM = HERE / "table_growth_arm.py"
MARK_IN_NAME = "table_growth_arm"   # the arm's own synthetic-entry marker

# name -> (source, table name, n, expected exit, substring that must appear in stdout)
CASES = {
    "dict of scalars":        ("T = {'a.py': 1, 'b.py': 2}\n", "T", 1, 0, "2 -> 3"),
    "dict grown by three":    ("T = {'a.py': 1, 'b.py': 2}\n", "T", 3, 0, "2 -> 5"),
    "list of strings":        ("T = ['a.py', 'b.py']\n", "T", 1, 0, "2 -> 3"),
    "tuple of strings":       ("T = ('a.py', 'b.py')\n", "T", 1, 0, "2 -> 3"),
    "list of tuples":         ("T = [('a.py', 1, 'x'), ('b.py', 2, 'y')]\n", "T", 1, 0, "2 -> 3"),
    "dict of int keys":       ("T = {1: 'a', 2: 'b'}\n", "T", 1, 0, "2 -> 3"),
    "table after other code": ("import os\nX = 1\nT = ['a.py']\ndef f():\n    return T\n", "T", 1, 0, "1 -> 2"),

    "no such name":           ("T = ['a.py']\n", "OTHER", 1, 2, "no module-level assignment"),
    "assigned twice":         ("T = ['a.py']\nT = ['b.py']\n", "T", 1, 2, "assigned 2 times"),
    "a set, dedup risk":      ("T = {'a.py', 'b.py'}\n", "T", 1, 2, "collapsed by the set itself"),
    "not a literal":          ("T = sorted(['a.py'])\n", "T", 1, 2, "not a dict, list or tuple"),
    "a comprehension":        ("T = [x for x in range(3)]\n", "T", 1, 2, "not a dict, list or tuple"),
    "empty list":             ("T = []\n", "T", 1, 2, "is empty"),
    "empty dict":             ("T = {}\n", "T", 1, 2, "is empty"),
    "dict ** unpacking":      ("U = {}\nT = {'a.py': 1, **U}\n", "T", 1, 2, "** unpacking"),
    "list * unpacking":       ("U = []\nT = ['a.py', *U]\n", "T", 1, 2, "* unpacking"),
    "entry shape unusable":   ("T = [{'k': 1}, {'k': 2}]\n", "T", 1, 2, "could be synthesised"),
    "broken syntax":          ("T = ['a.py'\n", "T", 1, 2, "does not parse"),
    "n is zero":              ("T = ['a.py']\n", "T", 0, 2, "no such thing as growing"),
}

# Inputs that are not a (source, name) pair at all. Each must answer exit 2.
PATH_CASES = {
    "a path that does not exist": "is not a file that exists",
    "an undecodable file":        "does not decode as UTF-8",
}

ROWS = []


def row(name, ok, detail):
    ROWS.append((name, bool(ok), detail))
    print(f"  [{'ok  ' if ok else 'FAIL'}] {name} -- {detail}")


def run_arm(path, name, n, out=None):
    cmd = [sys.executable, "-I", str(ARM), str(path), name, "--n", str(n)]
    if out is not None:
        cmd += ["--out", str(out)]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=60)


def main():
    print(f"table_growth_arm_validate -- {ARM}")
    if not ARM.is_file():
        print(f"\nTABLE_GROWTH_ARM_VALIDATE=UNVERIFIED  {ARM} is not there to validate")
        return 2

    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)

        print("\nA  the arm grows what it says, or refuses and says why")
        for i, (label, (src, name, n, want_rc, want_text)) in enumerate(sorted(CASES.items())):
            subj = d / f"case_{i}.py"
            subj.write_text(src, encoding="utf-8")
            before = subj.read_bytes()
            r = run_arm(subj, name, n)
            unchanged = subj.read_bytes() == before
            row(f"A{i} {label}",
                r.returncode == want_rc and want_text in r.stdout and unchanged,
                f"exit={r.returncode} (expected {want_rc}), expected text present="
                f"{want_text in r.stdout}, subject unmodified={unchanged}")

        print("\nB  inputs that are not readable at all")
        missing = d / "no_such_file.py"
        r = run_arm(missing, "T", 1)
        row("B0 a path that does not exist",
            r.returncode == 2 and PATH_CASES["a path that does not exist"] in r.stdout,
            f"exit={r.returncode}, expected 2 and a refusal naming the path")
        undec = d / "undecodable.py"
        undec.write_bytes(b"T = ['\xff\xfe']\n")
        r = run_arm(undec, "T", 1)
        row("B1 an undecodable file",
            r.returncode == 2 and PATH_CASES["an undecodable file"] in r.stdout,
            f"exit={r.returncode}, expected 2 and a refusal naming the decode")

        print("\nC  the appended entry is disjoint, not merely unequal")
        # The regression control. A suffix scheme yields 'a.py' and 'a.py__grown', and a
        # subject matching by substring cannot tell them apart. Assert containment in
        # NEITHER direction, over the grown text itself rather than over a promise.
        subj = d / "disjoint.py"
        subj.write_text("T = ['a.py', 'b.py']\n", encoding="utf-8")
        out = d / "disjoint_grown.py"
        subj_before = subj.read_bytes()
        r = run_arm(subj, "T", 1, out=out)
        subj_after = subj.read_bytes()
        grown = out.read_text(encoding="utf-8") if out.is_file() else ""
        names = []
        if grown:
            v = [n for n in _ast.parse(grown).body if isinstance(n, _ast.Assign)][0].value
            names = [e.value for e in v.elts if isinstance(e, _ast.Constant)]
        new = [x for x in names if x not in ("a.py", "b.py")]
        ambiguous = [(x, y) for x in names for y in names if x != y and x in y]
        row("C0 the grown copy was written and carries one new name",
            r.returncode == 0 and len(names) == 3 and len(new) == 1,
            f"exit={r.returncode}, {len(names)} names, {len(new)} of them new: {new}")
        row("C1 no name in the grown table contains another",
            grown != "" and not ambiguous,
            f"{len(names)} names, {len(ambiguous)} containment pair(s): {ambiguous}")
        row("C2 the original entries survived the growth",
            all(k in names for k in ("a.py", "b.py")),
            f"a.py present={'a.py' in names}, b.py present={'b.py' in names}")
        # The A-cases never pass --out, so without this row the write path is unasserted
        # and an arm that wrote back over its own subject passed the whole file. Found by
        # the must-fail arm M5 on 2026-12-16, which did not fire until this row existed.
        row("C3 the subject is untouched even when --out is given",
            subj_after == subj_before,
            f"subject byte-identical after a written growth={subj_after == subj_before}")

        # Both containment DIRECTIONS, which equality alone does not catch. Until these
        # two rows existed, reverting _disjoint to equality-only left this file green:
        # every other fixture's generated name happened to collide with nothing, so the
        # containment predicate was never reached. Arm M1, same date.
        for tag, seeded in (("C4 an existing name CONTAINED IN the generated one",
                             f"{MARK_IN_NAME}_0_0.py"[6:]),
                            ("C5 an existing name CONTAINING the generated one",
                             "x" + f"{MARK_IN_NAME}_0_0.py" + "z")):
            s = d / f"seed_{tag[:2]}.py"
            s.write_text(f"T = [{seeded!r}, 'b.py']\n", encoding="utf-8")
            o = d / f"seed_{tag[:2]}_grown.py"
            rr = run_arm(s, "T", 1, out=o)
            gt = o.read_text(encoding="utf-8") if o.is_file() else ""
            nm = []
            if gt:
                vv = [n for n in _ast.parse(gt).body if isinstance(n, _ast.Assign)][0].value
                nm = [e.value for e in vv.elts if isinstance(e, _ast.Constant)]
            amb = [(x, y) for x in nm for y in nm if x != y and x in y]
            row(tag, rr.returncode == 0 and len(nm) == 3 and not amb,
                f"exit={rr.returncode}, {len(nm)} names, {len(amb)} containment pair(s): "
                f"{amb}; seeded with {seeded!r}")

        print("\nD  the arm never writes where it was not told to")
        existing = d / "already_there.py"
        existing.write_text("# do not overwrite me\n", encoding="utf-8")
        r = run_arm(subj, "T", 1, out=existing)
        row("D0 --out refuses to overwrite an existing file",
            r.returncode == 2 and "already exists" in r.stdout
            and existing.read_text(encoding="utf-8") == "# do not overwrite me\n",
            f"exit={r.returncode}, target intact="
            f"{existing.read_text(encoding='utf-8') == '# do not overwrite me' + chr(10)}")
        before = subj.read_bytes()
        r = run_arm(subj, "T", 1, out=subj)
        row("D1 --out refuses to resolve to the subject itself",
            r.returncode == 2 and subj.read_bytes() == before,
            f"exit={r.returncode}, subject unmodified={subj.read_bytes() == before}")

        print("\nE  the arm moves a REAL table in this repository, not only fixtures")
        # Its own validator's table, and the detector table the 2026-12-15 defect was
        # typed against. Growing this file proves the tool works on the shape it is for.
        for label, real, tbl in (("this validator's own CASES", pathlib.Path(__file__).resolve(), "CASES"),
                                 ("the detector table of the 12-15 defect",
                                  HERE / "check_probes_can_fail_validate.py", "CASES")):
            if not real.is_file():
                row(f"E {label}", False, f"{real} is not present, so nothing was measured")
                continue
            before = real.read_bytes()
            r = run_arm(real, tbl, 1)
            row(f"E {label}",
                r.returncode == 0 and "TABLE_GROWTH=OK" in r.stdout
                and real.read_bytes() == before,
                f"exit={r.returncode}, {r.stdout.splitlines()[0] if r.stdout else '(no output)'}, "
                f"subject unmodified={real.read_bytes() == before}")

    bad = [n for n, ok, _ in ROWS if not ok]
    expected = len(CASES) + len(PATH_CASES) + 6 + 2 + 2   # derived, never typed
    if not ROWS:
        print("\nTABLE_GROWTH_ARM_VALIDATE=UNVERIFIED  no case ran, so nothing was measured")
        return 2
    if len(ROWS) != expected:
        print(f"\nTABLE_GROWTH_ARM_VALIDATE=UNVERIFIED  {len(ROWS)} rows ran, {expected} "
              f"derived from the tables above; a case was skipped and silence about a "
              f"skipped case is not a pass")
        return 2
    if bad:
        print(f"\nTABLE_GROWTH_ARM_VALIDATE=FAIL  {len(bad)} of {len(ROWS)}: {bad}")
        return 1
    print(f"\nTABLE_GROWTH_ARM_VALIDATE=PASS  {len(ROWS)} of {len(ROWS)} rows, "
          f"{len(CASES)} growth/refusal cases + {len(PATH_CASES)} unreadable inputs + "
          f"disjointness (both containment directions) + no-overwrite + two real tables")
    print("SCOPE: that the arm grows literal collections, refuses what it cannot grow "
          "safely, and leaves its subject alone.")
    print("  NOT that a certificate which tracks a grown table is otherwise correct, and "
          "NOT that every table shape in the repository is growable -- the refusals above "
          "are a list of shapes it declines, and that list is the honest boundary.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
