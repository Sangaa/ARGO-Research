"""CLAUDE review certificate for HORUS R11 (retrieval language and target absence).

Not a reproduction of R11's PASS. R11's own harness already reproduces, and this
file asserts that first so the rest is known to run against the same objects.
What this certificate exists for is the question R11's table does not separate:
its "Natural Egyptian Arabic description -> no hits" row is read as a statement
about the QUERY (natural register, Arabic), and the corpus it was measured on is
seven-ninths English-only with a target card that is 1.7% Arabic by character.
Those two explanations predict the same row. The arms below drive them apart.

Run from the directory holding the reconstructed package and the pinned card:

    python3 -I -B claude_rev_r11_retrieval_language.py PACKAGE NEW_CARD HARNESS EXPECTED_STDOUT

Exit 0 only if every named check passes; exit 1 on any [FAIL]; exit 2 if an
input needed for a verdict could not be read at all, because a verdict needs
something to have been read.
"""
import hashlib, importlib.util, json, re, subprocess, sys, tempfile
from pathlib import Path

ARABIC = re.compile(r"[؀-ۿ]")
TARGET = "equivalent-projection-is-not-consumed-byte-identity-20261215"
FAILS, CHECKS = [], []


def blob(raw):
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


def check(name, ok, detail):
    CHECKS.append(name)
    print("[%s] %-46s %s" % ("PASS" if ok else "FAIL", name, detail))
    if not ok:
        FAILS.append(name)


def unverified(msg):
    print("UNVERIFIED: %s" % msg)
    raise SystemExit(2)


def main(package, new_card, harness, expected_stdout):
    for p in (package, new_card, harness, expected_stdout):
        if not p.exists():
            unverified("input not readable: %s" % p)

    # ---- CHECK 1: the objects under review are the ones the record names.
    import zipfile
    with zipfile.ZipFile(package) as z:
        runtime = z.read("portable/library-runtime-r01.json")
    files = {x["path"]: x for x in json.loads(runtime)["files"]}
    engine, selected = files["tools/search.py"], files["portable/session-experience-selected-r01.json"]
    pins = {
        "runtime member": (blob(runtime), "15362a18da2c425d3e92cda83ca51d16c5aea8d9"),
        "engine": (blob(engine["source"].encode()), "6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a"),
        "selected corpus": (blob(selected["source"].encode()), "e7514c4617d4494039af87cd8a0d1c19228dfe77"),
        "new card": (blob(new_card.read_bytes()), "89229d257b53135d606a94ce9cac7cf7d454cf20"),
        "harness": (blob(harness.read_bytes()), "2328735b738a3e9b14bd0d2dfbb9390273be1cf3"),
    }
    bad = {k: v for k, v in pins.items() if v[0] != v[1]}
    check("pinned_blobs_match_record", not bad,
          "5/5 blob ids equal the record's" if not bad else "mismatch: %s" % bad)

    # ---- CHECK 2: the record's stdout is reproduced byte for byte, by me.
    run = subprocess.run([sys.executable, "-I", "-B", str(harness), str(package), str(new_card)],
                         capture_output=True, text=True, timeout=300)
    mine = hashlib.sha256(run.stdout.encode()).hexdigest()
    theirs = hashlib.sha256(expected_stdout.read_bytes()).hexdigest()
    check("harness_stdout_byte_identical", run.returncode == 0 and mine == theirs,
          "exit %d, sha256 %s%s" % (run.returncode, mine[:16],
                                    "" if mine == theirs else " != recorded %s" % theirs[:16]))

    # ---- Load the pinned engine and the pinned corpus once, for the arms.
    cards = json.loads(selected["source"])["cards"]
    if len(cards) != 8:
        unverified("selected corpus is not the eight cards the record pins")
    tmp = tempfile.mkdtemp()
    root = Path(tmp)
    (root / "cards").mkdir()
    eng_path = root / "search.py"
    eng_path.write_bytes(engine["source"].encode())
    for c in cards:
        (root / c["path"]).write_bytes(c["source"].encode())
    target_path = root / "cards" / (TARGET + ".json")
    target_bytes = new_card.read_bytes()
    target_path.write_bytes(target_bytes)
    spec = importlib.util.spec_from_file_location("pinned_search", eng_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    probe = mod.search("snapshot identity semantic equivalence consumed bytes",
                       root=root, limit=3, with_concepts=True)
    if not probe:
        unverified("the pinned engine returned nothing for the record's own English "
                   "mechanism query; the arms below would measure a dead engine")

    def ids(query, limit=3):
        out = []
        for s, c, m in mod.search(query, root=root, limit=limit, with_concepts=True):
            cid = c.get("id") if isinstance(c, dict) else None
            out.append((cid, s, m))
        return out

    if ids("snapshot identity semantic equivalence consumed bytes")[0][0] != TARGET:
        unverified("could not resolve card ids from the engine's return shape")

    # ---- CHECK 3: the corpus the row was measured on is English-only, 7 of 9.
    per_card = [(json.loads(c["source"])["id"], len(ARABIC.findall(c["source"])), len(c["source"]))
                for c in cards]
    per_card.append((TARGET, len(ARABIC.findall(target_bytes.decode())), len(target_bytes)))
    zero_arabic = [cid for cid, ar, _ in per_card if ar == 0]
    tgt_ar, tgt_len = [(ar, ln) for cid, ar, ln in per_card if cid == TARGET][0]
    check("corpus_is_english_only_7_of_9", len(zero_arabic) == 7 and tgt_ar == 42 and tgt_len == 2552,
          "7 of 9 cards carry zero Arabic characters; target carries %d of %d bytes (%.1f%%)"
          % (tgt_ar, tgt_len, 100.0 * tgt_ar / tgt_len))

    # ---- CHECK 4: the record's Arabic mechanism query is a quotation of the card.
    card_obj = json.loads(target_bytes)
    card_ar_phrases = [m for m in card_obj["mechanisms"] if ARABIC.search(m)]
    mech_ar = "تحقق من نفس البيانات المستخدمة البصمة تغير المعنى"
    q_tokens = [t for t in mech_ar.split() if ARABIC.search(t)]
    joined = " ".join(card_ar_phrases)
    quoted = [t for t in q_tokens if t in joined]
    mech_en = "snapshot identity semantic equivalence consumed bytes"
    en_phrases = " ".join(m for m in card_obj["mechanisms"] if not ARABIC.search(m)).lower()
    en_quoted = [t for t in mech_en.split() if t in en_phrases]
    check("arabic_mechanism_query_is_verbatim",
          len(quoted) == len(q_tokens) and len(en_quoted) < len(mech_en.split()),
          "%d of %d Arabic query tokens occur verbatim in the card's own mechanisms field, "
          "against %d of %d for the English mechanism query"
          % (len(quoted), len(q_tokens), len(en_quoted), len(mech_en.split())))

    # ---- ARM A (CHECK 5): natural register, English, vocabulary the card lacks.
    # If the record's row is about register, this should still retrieve the target.
    # If it is about vocabulary overlap, this should return nothing.
    arm_a = "I think the answer came out fine but maybe the program worked off a different copy"
    a_hits = ids(arm_a)
    check("natural_english_without_shared_words_also_misses",
          all(cid != TARGET for cid, _, _ in a_hits),
          "a natural ENGLISH sentence carrying none of the card's content words returns %d hits, "
          "target absent -- so the failing variable is shared vocabulary, not register"
          % len(a_hits))

    # ---- ARM B (CHECK 6): colloquial Arabic that does share one card word.
    # If Arabic register were the blocker, this should also miss.
    arm_b = "الشغل طلع تمام بس انا قلقان البصمة اتغيرت"
    b_hits = ids(arm_b)
    check("colloquial_arabic_with_one_shared_word_hits",
          bool(b_hits) and b_hits[0][0] == TARGET,
          "a colloquial Egyptian sentence sharing one card word returns the target at rank 1, "
          "score %s, matched %s" % (b_hits[0][1], b_hits[0][2]) if b_hits else "returned nothing")

    # ---- CHECK 7: the target-absent counts in the table sit on the limit.
    target_path.unlink()
    capped = ids("The output looks right but did we really use the original file?", limit=3)
    uncapped = ids("The output looks right but did we really use the original file?", limit=50)
    check("target_removed_count_is_at_the_reporting_cap",
          len(capped) == 3 and len(uncapped) > 3,
          "the row reads 'three other cards'; the engine actually matches %d of the 8 remaining "
          "cards and the harness prints 3 because limit=3" % len(uncapped))

    print()
    print("checks: %d run, %d failed" % (len(CHECKS), len(FAILS)))
    print("SCOPE: that R11's own run reproduces exactly, and that its natural-Arabic row cannot")
    print("  separate query register from corpus language on this corpus. NOT a claim that natural")
    print("  Arabic retrieval works or fails in general, and NOT a relevance adjudication of any")
    print("  returned card -- no arm here judges whether a hit was useful.")
    raise SystemExit(1 if FAILS else 0)


if __name__ == "__main__":
    if len(sys.argv) != 5:
        unverified("usage: PACKAGE NEW_CARD HARNESS EXPECTED_STDOUT")
    main(*(Path(a) for a in sys.argv[1:5]))
