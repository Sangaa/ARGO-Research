"""THOTH -- R05 experience link: scope label matches input + one non-repeated retrieval test.
SEAT_ID=THOTH, EXECUTOR=Claude Opus 5.5 (Claude Code cloud), Owner-initiated session 2026-12-18.
Assignment: WASL, KOP #959 comment 7835489234 (10:52 Cairo).

FROZEN BEFORE ANY SEARCH WAS RUN FOR THIS TEST (this docstring was written and hashed first):

PART A -- scope label. ARGO's library_search_receipt.py (Research #532 head 557aa1b3) writes
corpus_scope = "TWO_PINNED_PUBLIC_CARDS" whatever its manifest holds. Candidate fix (one function, for
ARGO to adopt or reject): scope_for(manifest) = "PINNED_SUBSET:<n>" when the manifest is exactly the
pinned set, else "LIBRARY_CARDS:<n>". Kill: the patched receipt must say PINNED_SUBSET:2 on the 2-card
witness and LIBRARY_CARDS:<live count> on the live corpus, the unpatched one must say
TWO_PINNED_PUBLIC_CARDS on both, and the patch must change no other receipt field.

PART B -- one retrieval test that is not a repeat of R05's pre-named hit.
  Task (real, from today, not from any card): THOTH's census on Research #572 found that
  reviews-cross-lane/claude_rev_411_identity_20261216.py prints a dict whose key order follows thread
  scheduling, so its committed log never re-derives byte for byte.
  Query, written from the task sentence only, before searching:
     "log not reproducible dict key order depends on thread scheduling"
  Gate: no card is named in advance. Decision = the top-ranked returned card whose status is
  VERIFIED_BOUNDED (FOUND), else NO_EXPERIENCE. Rank, score and matched tokens recorded.
  Default action WITHOUT experience (frozen): "print the dict sorted, rerun twice, compare bytes".
  Applicability criterion (frozen): the selected card counts as CHANGING THE ACTION only if its
  correction names a step that is not in the default action. Judged by THOTH after reading the card,
  so it is an exposed, post-hoc judgment and is labelled so.
  Prediction (frozen): THOTH does not know which card will come back. Expect FOUND with a card about
  reproducibility or ordering, and expect it NOT to change the action (likely restates sorting).
  Negative control query: "sourdough bread hydration oven temperature" -> expect no VERIFIED_BOUNDED
  card selected, or a selected card whose matched tokens are generic; recorded as is.
  Exposure: THOTH has read about eight Library cards in full, including its own card
  a-verdict-carries-the-conditions-that-produced-it-20261218, which could rank. If THOTH's own card
  is selected, that is reported as a self-selection limit.

Usage: python3 -I this.py <research checkout at 557aa1b3 experience-r05 dir> <library checkout>
Exit 0 if Part A's kill passes and Part B ran; 1 if Part A fails; 2 if inputs are missing.
"""
import hashlib, importlib.util, json, pathlib, sys, tempfile, shutil

def git_blob(raw):
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()

def load(r05):
    sys.path.insert(0, str(r05))
    spec = importlib.util.spec_from_file_location("lsr", r05 / "library_search_receipt.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m

def scope_for(manifest, pinned):
    want = {"cards/" + c + ".json" for c in pinned}
    return ("PINNED_SUBSET:%d" % len(manifest)) if set(manifest) == want else ("LIBRARY_CARDS:%d" % len(manifest))

def main(r05, lib):
    if not (r05 / "library_search_receipt.py").is_file() or not (lib / "tools/search.py").is_file():
        print("RESULT=UNVERIFIED (inputs missing)"); return 2
    m = load(r05)
    pinned = dict(m.CARD_BLOBS)
    live = {p.stem: git_blob(p.read_bytes()) for p in sorted((lib / "cards").glob("*.json"))}
    ok = True
    # ---- Part A
    out = {}
    for label, blobs, src in (("witness_2", pinned, m.SOURCE), ("live", live, lib)):
        m.CARD_BLOBS = blobs
        r = m.search_receipt("truthiness coercion guard", next(iter(pinned)), source=src)
        patched = dict(r); patched["corpus_scope"] = scope_for(r["corpus_manifest"], pinned)
        diff = sorted(k for k in r if r[k] != patched[k])
        out[label] = (r["corpus_scope"], patched["corpus_scope"], len(r["corpus_manifest"]), diff)
        print("A %-9s unpatched=%s patched=%s manifest=%d fields_changed=%s" % (label, *out[label]))
    a_kill = (out["witness_2"][0] == out["live"][0] == "TWO_PINNED_PUBLIC_CARDS"
              and out["witness_2"][1] == "PINNED_SUBSET:2"
              and out["live"][1] == "LIBRARY_CARDS:%d" % len(live)
              and out["witness_2"][3] == out["live"][3] == ["corpus_scope"])
    print("A kill (unpatched constant, patched follows input, nothing else moves):", "PASS" if a_kill else "FAIL")
    ok &= a_kill
    # ---- Part B (live corpus, no card named)
    m.CARD_BLOBS = live
    for tag, q in (("TASK", "log not reproducible dict key order depends on thread scheduling"),
                   ("NEGATIVE_CONTROL", "sourdough bread hydration oven temperature")):
        r = m.search_receipt(q, "__no_card_named__", source=lib)
        rows = r["results"]
        top = next((x for x in rows if x["status"] == "VERIFIED_BOUNDED"), None)
        print("B %s query=%r returned=%d decision=%s" % (tag, q, len(rows), "FOUND" if top else "NO_EXPERIENCE"))
        for i, x in enumerate(rows, 1):
            print("   %d. %s score=%s status=%s matched=%s" % (i, x["id"], x["score"], x["status"], sorted(x["matched"])[:8]))
        if top:
            print("   selected=%s (rank %d)" % (top["id"], rows.index(top) + 1))
    print("RESULT=" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("RESULT=UNVERIFIED (usage)"); sys.exit(2)
    sys.exit(main(pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()))
