#!/usr/bin/env python3
"""table_growth_arm.py -- grow a subject's table so a certificate's expectation must track it.

The defect class, measured.  On 2026-12-15 two certificates in `reviews-cross-lane/`
asserted `rows_ok == 15` and `len(mismatched) == 3`.  Both were correct when written
against a 9-entry `CASES` table in `tools/check_probes_can_fail_validate.py`.  Four
merges the next morning grew that table to 29 entries; the subject tracked it and
reported 35 rows, and both certificates went red having measured nothing wrong.  The
repair derived each expectation from the subject's own table in the same run.

The repair is not what this tool is for.  The repair closed one instance; what stays
open is that **a derived constant and a lucky constant pass identically until the table
moves**.  Re-running a certificate and seeing green proves neither.  The only evidence
that separates them is to move the table and watch whether the expectation follows --
by hand that is a fixture tree, an edit and a revert per certificate, which is why it
is usually skipped.  This makes it one command.

What it does: reads a subject, appends `n` synthetic entries to the module-level table
bound to NAME, and writes the grown copy somewhere else.  It never writes to the
subject.  The caller then runs the certificate against the copy: an expectation derived
from the table follows it, a typed one does not.

Deliberately refuses rather than guesses.  An appended entry that a set literal or a
dedup check would collapse is an INERT mutation, and an inert mutation reported as a
tracking failure is a false finding -- the house made that exact error on 2026-12-15.
So when this tool cannot make the new entry distinguishable from the ones already
there, it answers UNVERIFIED and names why, instead of emitting a mutation whose
inertness the caller would have to discover for itself.

Verdict, and the house rule it follows: a verdict needs something to have been read.
  exit 0  TABLE_GROWTH=OK      -- the grown copy re-parses and the table is n longer
  exit 1  TABLE_GROWTH=FAIL    -- it re-parses and the table is NOT longer: the growth
                                 this tool emitted is inert, which is its own defect
  exit 2  TABLE_GROWTH=UNVERIFIED -- nothing was read, or nothing could be grown without
                                 risking an inert entry.  Never reported as OK.

SCOPE.  It moves a table.  It does not run the certificate, does not know which
expectation is being tested, and says nothing about whether a subject that tracks the
growth is otherwise correct.
"""
import argparse, ast, pathlib, sys

MAX_BYTES = 4_000_000
MARK = "table_growth_arm"


class Unverified(Exception):
    """Nothing was read, or nothing could be grown without risking an inert entry."""


def _parse(text, where):
    try:
        return ast.parse(text)
    except SyntaxError as e:
        raise Unverified(f"{where} does not parse: {e.__class__.__name__} at line {e.lineno}")


def _read(path):
    p = pathlib.Path(path)
    if not p.is_file():
        raise Unverified(f"{path} is not a file that exists")
    raw = p.read_bytes()
    if len(raw) > MAX_BYTES:
        raise Unverified(f"{path} is {len(raw)} bytes, over the {MAX_BYTES} limit")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as e:
        raise Unverified(f"{path} does not decode as UTF-8: {e}")


def _binding(tree, name, where):
    """The module-level literal collection bound to `name`, or an Unverified reason."""
    found = [n for n in tree.body
             if isinstance(n, ast.Assign)
             for t in n.targets
             if isinstance(t, ast.Name) and t.id == name]
    if not found:
        raise Unverified(f"no module-level assignment to {name!r} in {where}")
    if len(found) > 1:
        raise Unverified(f"{name!r} is assigned {len(found)} times at module level in "
                         f"{where}; which one holds the table is not decidable here")
    value = found[0].value
    if isinstance(value, ast.Set) or isinstance(value, ast.SetComp):
        raise Unverified(f"{name!r} is a set; an appended entry can be collapsed by the "
                         f"set itself, which would make the growth inert")
    if not isinstance(value, (ast.Dict, ast.List, ast.Tuple)):
        raise Unverified(f"{name!r} is bound to {type(value).__name__}, not a dict, list or "
                         f"tuple literal; this tool only grows literal collections")
    return value


def _existing_scalars(value):
    """The scalar keys (dict) or scalar heads (list/tuple) already in the literal."""
    nodes = value.keys if isinstance(value, ast.Dict) else value.elts
    out = []
    for n in nodes:
        if isinstance(n, (ast.Tuple, ast.List)) and n.elts:
            n = n.elts[0]
        if isinstance(n, ast.Constant):
            out.append(n.value)
    return out


def _disjoint(candidate, existing):
    """A new scalar must be distinguishable AND unambiguous.

    Equality is not enough. A subject that matches its rows by SUBSTRING -- both
    certificates in `reviews-cross-lane/` do -- reads `x.py__grown` as ambiguous with
    `x.py` and refuses, correctly. A suffixed entry is therefore not a usable mutation:
    the arm would report a tracking failure where the subject's own guard was doing its
    job. So neither containment direction is allowed, in either order.
    """
    for e in existing:
        if candidate == e:
            return False
        if isinstance(candidate, str) and isinstance(e, str) and (candidate in e or e in candidate):
            return False
    return True


def _unique_scalar(node, i, existing):
    """A literal scalar that is distinguishable from, and unambiguous with, `existing`."""
    if not isinstance(node, ast.Constant):
        return None
    if isinstance(node.value, str):
        # Replace the stem rather than suffix it, so the new name is a superstring of
        # nothing. Keep any extension so the subject's shape checks still see a filename.
        stem, dot, ext = node.value.partition(".")
        for attempt in range(64):
            cand = f"{MARK}_{i}_{attempt}{dot}{ext}" if dot else f"{MARK}_{i}_{attempt}"
            if _disjoint(cand, existing):
                return ast.Constant(value=cand)
        return None
    if isinstance(node.value, int) and not isinstance(node.value, bool):
        base = max((e for e in existing if isinstance(e, int) and not isinstance(e, bool)),
                   default=node.value)
        cand = base + 1 + i
        return ast.Constant(value=cand) if _disjoint(cand, existing) else None
    return None


def _unique_entry(node, i, existing):
    """A copy of one element, made distinguishable. None when it cannot be."""
    scalar = _unique_scalar(node, i, existing)
    if scalar is not None:
        return scalar
    if isinstance(node, (ast.Tuple, ast.List)) and node.elts:
        head = _unique_scalar(node.elts[0], i, existing)
        if head is None:
            return None
        return type(node)(elts=[head] + node.elts[1:], ctx=ast.Load())
    return None


def grow(text, name, n, where="<subject>"):
    """Return (grown_text, before, after). Raises Unverified rather than guess."""
    if n < 1:
        raise Unverified(f"n={n}: there is no such thing as growing a table by {n}")
    tree = _parse(text, where)
    value = _binding(tree, name, where)

    if isinstance(value, ast.Dict):
        if not value.keys:
            raise Unverified(f"{name!r} is empty; there is no entry to take the shape from")
        if any(k is None for k in value.keys):
            raise Unverified(f"{name!r} contains a ** unpacking; its length is not decidable "
                             f"from the literal alone")
        before = len(value.keys)
        last_k, last_v = value.keys[-1], value.values[-1]
        for i in range(n):
            new_k = _unique_scalar(last_k, i, _existing_scalars(value))
            if new_k is None:
                raise Unverified(
                    f"no key could be synthesised for {name!r} that is both distinguishable "
                    f"from every existing key and a substring of none of them; an ambiguous "
                    f"key makes the growth unusable against a subject that matches by "
                    f"substring, and a duplicate one makes it inert")
            value.keys.append(new_k)
            value.values.append(last_v)
        after = len(value.keys)
    else:
        if not value.elts:
            raise Unverified(f"{name!r} is empty; there is no entry to take the shape from")
        if any(isinstance(e, ast.Starred) for e in value.elts):
            raise Unverified(f"{name!r} contains a * unpacking; its length is not decidable "
                             f"from the literal alone")
        before = len(value.elts)
        last = value.elts[-1]
        for i in range(n):
            entry = _unique_entry(last, i, _existing_scalars(value))
            if entry is None:
                raise Unverified(
                    f"no entry could be synthesised for {name!r} that is both distinguishable "
                    f"from every existing entry and a substring of none of them; the last entry "
                    f"is {type(last).__name__}. An identical entry can be collapsed by a dedup "
                    f"check and an ambiguous one is refused by a substring match -- either way "
                    f"the growth would not be a usable arm")
            value.elts.append(entry)
        after = len(value.elts)

    ast.fix_missing_locations(tree)
    grown = ast.unparse(tree)
    # Read the emitted text back rather than trust the edit: the length must have moved
    # in the text that will actually be run, not in the tree that was edited.
    reparsed = _binding(_parse(grown, "the grown copy"), name, "the grown copy")
    got = len(reparsed.keys) if isinstance(reparsed, ast.Dict) else len(reparsed.elts)
    if got != after:
        raise Unverified(f"the grown copy re-parses with {got} entries, not {after}; the "
                         f"emitted text does not carry the growth that was made")
    return grown, before, after


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("subject", help="the file holding the table")
    ap.add_argument("name", help="the module-level name the table is bound to")
    ap.add_argument("--n", type=int, default=1, help="how many entries to append (default 1)")
    ap.add_argument("--out", help="write the grown copy here; refuses to overwrite")
    args = ap.parse_args(argv)

    try:
        text = _read(args.subject)
        grown, before, after = grow(text, args.name, args.n, where=args.subject)
    except Unverified as e:
        print(f"TABLE_GROWTH=UNVERIFIED  {e}")
        print("  Nothing was grown. A table this tool will not move is not a table that")
        print("  tracks; it is one this tool cannot speak about.")
        return 2

    if after <= before:
        print(f"TABLE_GROWTH=FAIL  {args.name}: {before} -> {after}, not longer")
        print("  The mutation this tool emitted is inert. Reporting a certificate as")
        print("  failing to track against an inert mutation would be a false finding.")
        return 1

    if args.out is not None:
        out = pathlib.Path(args.out)
        if out.exists():
            print(f"TABLE_GROWTH=UNVERIFIED  --out {args.out} already exists; this tool "
                  f"never overwrites, least of all a subject")
            return 2
        if out.resolve() == pathlib.Path(args.subject).resolve():
            print(f"TABLE_GROWTH=UNVERIFIED  --out resolves to the subject itself")
            return 2
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(grown, encoding="utf-8")
        print(f"TABLE_GROWTH=OK  {args.name}: {before} -> {after} entries, written to {out}")
    else:
        print(f"TABLE_GROWTH=OK  {args.name}: {before} -> {after} entries; no --out given, "
              f"so nothing was written")
    print(f"  The subject was not modified. Run the certificate against the copy: an")
    print(f"  expectation derived from {args.name} reports {after}; a typed one reports {before}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
