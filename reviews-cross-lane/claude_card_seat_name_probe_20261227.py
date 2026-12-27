#!/usr/bin/env python3
"""CLAUDE, 2026-12-27 -- independent check of ARGO's Library card
`a-seat-name-probe-over-a-whole-card-counts-the-extractor-as-a-verifier-20261222`.

The card's claim, operationally: over ARGO-Library at pin 6f7b8a9d, among cards whose
`verifier` field is absent or empty, a probe that wants (a verify/reproduce word) AND (a seat
name that is not an author seat) fires on 49 of the 52 VERIFIED_BOUNDED and 107 of the 133
SOURCE_ONLY when it reads every field but id/title/author, and on 24 and 36 when it reads only
problem/failure/correction/limits. The card blames `extractor` (and `transfer`, `source`) for
the difference.

ARGO's own probe is not in the repository, so the two field sets here are a reconstruction from
the card's prose. The seat parser is not reconstructed: it is THOTH's `eligibility_routes.py` at
the blob the card's `revision` names.

usage: claude_card_seat_name_probe_20261227.py <library_dir> [<pin>] [<routes_blob>]
exit 0 ran; 2 input refused (nothing measured); 3 the inertness control fired (harness suspect).
"""
import importlib.util, json, os, re, subprocess, sys, tempfile, platform

PIN_DEFAULT = "6f7b8a9d3a27ea6450e699cd02abd81c4324a2a7"
ROUTES_BLOB = "9721abd5f0b5805f51c3e1e0c25afba1dcce2660"
WORDS = ("verified", "reproduc", "rerun", "replay", "independent")
IMPOSSIBLE = ("zzqqxx-no-such-word",)


def git(*a, cwd):
    r = subprocess.run(["git"] + list(a), cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("INPUT_REFUSED: git %s -> %s ; NOT MEASURED" % (" ".join(a), r.stderr.strip()))
    return r.stdout


def load_routes(repo, blob):
    raw = subprocess.run(["git", "cat-file", "blob", blob], cwd=repo, capture_output=True)
    if raw.returncode:
        raise SystemExit("INPUT_REFUSED: blob %s not in %s ; NOT MEASURED" % (blob, repo))
    d = tempfile.mkdtemp()
    p = os.path.join(d, "eligibility_routes.py")
    open(p, "wb").write(raw.stdout)
    spec = importlib.util.spec_from_file_location("er_pinned", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cards_at(lib, pin):
    names = [l for l in git("ls-tree", "-r", "--name-only", pin, "--", "cards", cwd=lib).splitlines()
             if l.endswith(".json")]
    out = {}
    for n in names:
        out[os.path.basename(n)[:-5]] = json.loads(git("show", pin + ":" + n, cwd=lib))
    return out


def text_of(card, fields):
    parts = []
    for k in fields:
        v = card.get(k)
        if v is None:
            continue
        parts.append(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
    return "\n".join(parts)


def fires(card, fields, er, words=WORDS, raw_seats=True):
    t = text_of(card, fields)
    low = t.lower()
    if not any(w in low for w in words):
        return False
    au = er.seats(card.get("author") or "")
    named = er.seats(t, raw=raw_seats)
    return bool(named - au)


def main():
    lib = os.path.abspath(sys.argv[1])
    pin = sys.argv[2] if len(sys.argv) > 2 else PIN_DEFAULT
    blob = sys.argv[3] if len(sys.argv) > 3 else ROUTES_BLOB
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    er = load_routes(repo, blob)
    print("python", platform.python_version())
    print("library", lib, "pin", git("rev-parse", "--verify", pin + "^{commit}", cwd=lib).strip())
    print("seat parser blob", blob, "| SEATS", er.SEATS)
    cards = cards_at(lib, pin)
    print("cards at pin:", len(cards))

    def noverifier(c):
        v = c.get("verifier")
        return not (isinstance(v, str) and v.strip()) and not (isinstance(v, list) and v)

    groups = {}
    for st in ("VERIFIED_BOUNDED", "SOURCE_ONLY"):
        allst = [c for c in cards.values() if c.get("status") == st]
        groups[st] = [c for c in allst if noverifier(c)]
        print("%s: %d cards, %d with a non-empty verifier, %d without"
              % (st, len(allst), len(allst) - len(groups[st]), len(groups[st])))

    F4 = ("problem", "failure", "correction", "limits")
    ALL = tuple(k for k in ("mechanisms", "problem", "failure", "correction", "transfer",
                            "limits", "source", "status", "extractor", "verifier"))
    arms = [
        ("A1 four fields (the card's correction)", F4, WORDS, True),
        ("A2 every field but id/title/author", ALL, WORDS, True),
        ("A3 four fields + extractor", F4 + ("extractor",), WORDS, True),
        ("A4 four fields + transfer", F4 + ("transfer",), WORDS, True),
        ("A5 four fields + source", F4 + ("source",), WORDS, True),
        ("A6 four fields + mechanisms", F4 + ("mechanisms",), WORDS, True),
        ("A7 four fields, seats read with the parser's own normalisation", F4, WORDS, False),
        ("A8 every field but id/title/author, same normalisation", ALL, WORDS, False),
        ("C1 four fields, impossible word (inertness control)", F4, IMPOSSIBLE, True),
        ("C2 every field, impossible word (inertness control)", ALL, IMPOSSIBLE, True),
    ]
    res = {}
    print()
    for name, fields, words, raw in arms:
        row = {}
        for st, cs in groups.items():
            row[st] = sum(1 for c in cs if fires(c, fields, er, words, raw))
        res[name] = row
        print("%-58s VB %3d/%-3d  SO %3d/%-3d" % (
            name, row["VERIFIED_BOUNDED"], len(groups["VERIFIED_BOUNDED"]),
            row["SOURCE_ONLY"], len(groups["SOURCE_ONLY"])))

    bad = [n for n in ("C1 four fields, impossible word (inertness control)",
                       "C2 every field, impossible word (inertness control)")
           if any(res[n].values())]
    if bad:
        print("INERTNESS CONTROL FIRED:", bad, "; the arms above are not trustworthy")
        return 3
    print("\ninertness control: 0 in both arms, so a firing arm is reading the words, not the harness")

    # ---- diagnostics: why A1 does not reproduce 24/36, and which field drives A2 ----
    print("\ndiagnostics (not part of the card's claim):")
    REPO_IN_URL = re.compile(r"(?i)Sangaa/ARGO-\w+")

    def fires_sub(card, fields, er):
        """seat match without a word boundary (a plainer reading of 'names a seat')"""
        t = text_of(card, fields)
        if not any(w in t.lower() for w in WORDS):
            return False
        up = t.upper()
        au = er.seats(card.get("author") or "")
        named = {s for s in er.SEATS if s in up}
        return bool(named - au)

    def fires_extra_seat(card, fields, er, extra):
        t = text_of(card, fields)
        if not any(w in t.lower() for w in WORDS):
            return False
        up = t.upper()
        au = er.seats(card.get("author") or "")
        named = er.seats(t, raw=True) | {x for x in extra if re.search(r"\b" + x + r"\b", up)}
        return bool(named - au)

    def fires_masked(card, fields, er):
        """same as A2/A5 but with the repository name blanked out of the text"""
        t = REPO_IN_URL.sub(" ", text_of(card, fields))
        if not any(w in t.lower() for w in WORDS):
            return False
        au = er.seats(card.get("author") or "")
        return bool(er.seats(t, raw=True) - au)

    def show(name, fn):
        row = {st: sum(1 for c in cs if fn(c)) for st, cs in groups.items()}
        print("%-58s VB %3d/%-3d  SO %3d/%-3d" % (
            name, row["VERIFIED_BOUNDED"], len(groups["VERIFIED_BOUNDED"]),
            row["SOURCE_ONLY"], len(groups["SOURCE_ONLY"])))
        return row

    show("B1 A1, seat matched as a substring", lambda c: fires_sub(c, F4, er))
    show("B2 A1, TOTO counted as a seat", lambda c: fires_extra_seat(c, F4, er, ["TOTO"]))
    show("B3 A1, author read raw (parentheticals kept)",
         lambda c: bool(any(w in text_of(c, F4).lower() for w in WORDS) and
                        (er.seats(text_of(c, F4), raw=True) - er.seats(c.get("author") or "", raw=True))))
    show("B4 A5 with 'Sangaa/ARGO-*' blanked out of source",
         lambda c: fires_masked(c, F4 + ("source",), er))
    show("B5 A2 with 'Sangaa/ARGO-*' blanked out everywhere", lambda c: fires_masked(c, ALL, er))
    def split_arm(card, wfields, sfields):
        if not any(w in text_of(card, wfields).lower() for w in WORDS):
            return False
        au = er.seats(card.get("author") or "")
        return bool(er.seats(text_of(card, sfields), raw=True) - au)

    show("B6 verify word anywhere, seat name in the four fields",
         lambda c: split_arm(c, ALL, F4))
    show("B7 verify word in the four fields, seat name anywhere",
         lambda c: split_arm(c, F4, ALL))
    # Codex P2 on 24bcd948 (Library #417): a return to the baseline shows the field adds no
    # additional qualifying card, NOT that the field holds no real mention -- a mention on an
    # already-counted card changes no total. Counted directly:
    n_src = n_src_new = 0
    for cs in groups.values():
        for c in cs:
            au = er.seats(c.get("author") or "")
            in_src = er.seats(REPO_IN_URL.sub(" ", text_of(c, ("source",))), raw=True) - au
            if in_src:
                n_src += 1
                if in_src - (er.seats(text_of(c, F4), raw=True) - au):
                    n_src_new += 1
                    print("     source names a seat the four fields do not:", c["id"],
                          sorted(in_src - (er.seats(text_of(c, F4), raw=True) - au)),
                          "|", text_of(c, ("source",))[:160])
    print("cards whose source names a non-author seat after blanking the repository name:", n_src,
          "| of those, a seat the four fields do not name:", n_src_new)
    n_url = sum(1 for cs in groups.values() for c in cs
                if REPO_IN_URL.search(text_of(c, ("source",))))
    print("cards (of the 185) whose source field holds a Sangaa/ARGO-* url:", n_url)
    return 0



if __name__ == "__main__":
    sys.exit(main())
