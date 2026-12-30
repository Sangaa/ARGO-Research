#!/usr/bin/env python3
"""CLAUDE card check: a-gate-that-recomputes-one-field-must-recompute-every-field-it-trusts-from-that-file-20261224

Author HERMUZ, SOURCE_ONLY, no verdict from any seat other than the author.

Claim under test, at the blob the card itself names:
  experience-r05-e9/run_e9.py blob c600a85bb0157ed97d9dda07f594e62091467e83. On the reuse path the gate
  reads self_reference_cards / self_reference_e9_cards / same_source_cards from retrieval_meta.json AS
  WRITTEN; nothing binds them, while the eligible set in the same file IS recomputed and refused on
  difference.

Method: the blob is fetched with `git cat-file` and laid INSIDE experience-r05-e9/ (never a temp dir), so
its HERE/REPO relative reads of PROTOCOL_ATTEMPT4.md and the engine folders resolve to the real family.
The copy's hash is checked against the name before anything is imported; a mismatch is UNVERIFIED, exit 2.

Every arm's expected value is written in the ARMS table below, in the source, before the run.
  B   baseline, written lists empty, everything else valid        -> admitted  (if red, every refusal is inert)
  A1  written self_reference_cards names the selected card        -> refused
  A2  written self_reference_e9_cards names it                    -> refused
  A3  written same_source_cards names it                          -> refused
  C1  eligible_ids_sha256 tampered (the ONE recomputed field)     -> refused   control: the gate is bound and reached
  C2  library_sha tampered (frozen identity)                      -> refused   control
  A4  lists written empty while the card's own text matches the rule that fills them -> admitted = the gate trusts the file
  A5  read: does gate_admits or harness recompute the lists at all
  A6  with --library at the pin: is any card of the RECOMPUTED eligible set in any of the three lists?
      -> no, at LIB_SHA f197f809. Found by the repository's automated reviewer (Codex) on this pull request:
      A4 supplies the eligible set by hand, and `eligible_ids` already drops every card matching SELFREF_RE,
      so A4 alone does not show that a listed card could reach the gate at all. A6 is the measurement that
      settles it, and it settles it against the card: at this pin the list check is backed up by `sel_id in ids`.

--selftest inverts B and A4 and requires both to be reported MISMATCH, so a green run is not a run that
looked at nothing.

Usage: python3 -I -B reviews-cross-lane/claude_cardreview_recompute_sibling_fields_20261230.py \
           [--selftest] [--library <a full clone of ARGO-Library>]
Without --library, A6 prints UNAVAILABLE and claims nothing.
Exit 0 every arm as expected, 1 a mismatch, 2 refused to run.
"""
import importlib.util, inspect, json, subprocess, sys, tempfile
from pathlib import Path

BLOB = "c600a85bb0157ed97d9dda07f594e62091467e83"
REPO = Path(__file__).resolve().parent.parent
LANE = REPO / "experience-r05-e9"
COPY = LANE / "_cardcheck_copy_c600a85b.py"
SELF = "--selftest" in sys.argv
LIBRARY = None
if "--library" in sys.argv:
    LIBRARY = sys.argv[sys.argv.index("--library") + 1]


def git(*a):
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, check=True).stdout


def load():
    if not LANE.is_dir():
        print("UNVERIFIED: %s is not here" % LANE)
        raise SystemExit(2)
    try:
        raw = git("cat-file", "-p", BLOB)
    except subprocess.CalledProcessError as e:
        print("UNVERIFIED: the blob the card names is not in this clone: %s" % e.stderr.decode()[:200])
        raise SystemExit(2)
    COPY.write_bytes(raw)
    got = git("hash-object", str(COPY)).decode().strip()
    print("blob written: %s" % got)
    if got != BLOB:
        COPY.unlink(missing_ok=True)
        print("UNVERIFIED: wanted %s" % BLOB)
        raise SystemExit(2)
    spec = importlib.util.spec_from_file_location("e9_c600a85b", COPY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SEL = "a-card-about-e9-and-run_e9.py-20261224"   # its own text matches the runner's SELFREF_RE
IDS = frozenset([SEL] + ["filler-card-%02d" % i for i in range(20)])
ADM = {"maat_verdict": "RELEVANT",
       "maat_ref": "https://github.com/Sangaa/ARGO-Research/issues/130#issuecomment-8214802221"}


def fixtures(m):
    meta = {"task": m.TASK_NO, "library_sha": m.LIB_SHA, "engine_run_outcome": "DONE",
            "self_reference_cards": [], "self_reference_e9_cards": [], "same_source_cards": [],
            "protocol_blob": m.git_blob((m.HERE / m.PROTOCOL).read_bytes()),
            "engine_blobs": m.engine_blobs(), "query": m.QUERY,
            "payload_keys": ["query", "task"], "selected_id": SEL,
            "eligible_count": len(IDS), "eligible_ids_sha256": m.ids_sha256(IDS)}
    receipt = {"decision": "FOUND", "reason": "AUTO_SELECTED", "query": m.QUERY, "requested_id": None,
               "selected": {"id": SEL, "status": "LIVE"}, "results": [{"id": SEL, "status": "LIVE"}],
               "selection": {"mode": "AUTO", "selected_id": SEL, "rule": "FIRST_IN_WINDOW_T2_MULTI_TOKEN",
                             "eligible_ids_sha256": m.ids_sha256(IDS)}}
    return meta, receipt


def gate(m, meta, receipt):
    with tempfile.TemporaryDirectory() as d:
        w = Path(d)
        (w / "retrieval_meta.json").write_text(json.dumps(meta), encoding="utf-8")
        (w / "receipt.json").write_text(json.dumps(receipt), encoding="utf-8")
        (w / "admission.json").write_text(json.dumps(ADM), encoding="utf-8")
        return m.gate_admits(w, IDS)


def main():
    m = load()
    try:
        rows, bad = [], 0
        plan = [
            ("B_baseline_lists_empty", False if SELF else True, lambda mt, rc: None),
            ("A1_written_selfref", False, lambda mt, rc: mt.update(self_reference_cards=[SEL])),
            ("A2_written_selfref_e9", False, lambda mt, rc: mt.update(self_reference_e9_cards=[SEL])),
            ("A3_written_same_source", False, lambda mt, rc: mt.update(same_source_cards=[SEL])),
            ("C1_eligible_sha_tampered", False, lambda mt, rc: (mt.update(eligible_ids_sha256="0" * 64),
                                                                rc["selection"].update(eligible_ids_sha256="0" * 64))),
            ("C2_library_sha_tampered", False, lambda mt, rc: mt.update(library_sha="f" * 40)),
            # the finding itself: the written lists are empty, the card is one the rule would have listed
            ("A4_lists_empty_card_is_selfref", False if SELF else True, lambda mt, rc: None),
        ]
        print("%-32s %-8s %-7s %s" % ("arm", "expect", "got", "verdict"))
        for name, expect, mutate in plan:
            meta, receipt = fixtures(m)
            mutate(meta, receipt)
            got, why = gate(m, meta, receipt)
            ok = (got == expect)
            bad += not ok
            rows.append((name, expect, got, why))
            print("%-32s %-8s %-7s %s" % (name, expect, got, "as expected" if ok else "MISMATCH"))

        print()
        matches = bool(m.SELFREF_RE.search(SEL.lower()))
        print("A4 the selected card's own text matches SELFREF_RE, the rule that fills the lists: %s" % matches)
        if not matches:
            print("MISMATCH: A4 means nothing unless the card would have been listed")
            bad += 1
        g, h = inspect.getsource(m.gate_admits), inspect.getsource(m.harness)
        reads = 'meta.get("self_reference_cards")' in g
        recomputes = any(n in g for n in ("SELFREF_RE", "SAME_SOURCE_RE", "card_texts")) or \
            any(n in h for n in ("SELFREF_RE", "SAME_SOURCE_RE", "self_reference_cards"))
        print("A5 gate_admits reads the three lists straight from the file: %s" % reads)
        print("A5 gate_admits or harness recomputes any of them: %s" % recomputes)
        if not reads or recomputes:
            print("MISMATCH: the read arm does not say what the card says")
            bad += 1

        # A6: Codex's finding on this pull request. Is a listed card reachable at all at the pin?
        print()
        if LIBRARY is None:
            print("A6 UNAVAILABLE: no --library, so nothing is claimed about reachability at the pin")
        else:
            texts = m.card_texts(LIBRARY)
            ids = m.eligible_ids(texts)                      # raises unless it is the locked set
            low = {c: t.decode("utf-8", "replace").lower() for c, t in texts.items()}
            hit = {"self_reference_cards": sorted(c for c in ids if m.QUERY.lower() in low[c]),
                   "self_reference_e9_cards": sorted(c for c in ids if m.SELFREF_RE.search(low[c])),
                   "same_source_cards": sorted(c for c in ids if m.SAME_SOURCE_RE.search(low[c]))}
            print("A6 recomputed eligible set at LIB_SHA %s: %d cards" % (m.LIB_SHA[:8], len(ids)))
            for k, v in hit.items():
                print("A6 eligible cards the %s rule would list: %d %s" % (k, len(v), v))
            print("A6 so at this pin the three lists cannot change an admission that passes sel_id in ids: %s"
                  % all(not v for v in hit.values()))

        print()
        print("the last why line, for the reader: %s" % rows[-1][3][:300])
        print("MISMATCH=%d" % bad)
        return 1 if bad else 0
    finally:
        COPY.unlink(missing_ok=True)


if __name__ == "__main__":
    raise SystemExit(main())
