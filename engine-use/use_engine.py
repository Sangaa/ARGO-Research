#!/usr/bin/env python3
"""Use the engine's ask, look, ask again on any real piece of work, not only on the frozen E9 tasks.

  python3 -I -B engine-use/use_engine.py open  --use u.json --library <ARGO-Library clone> --seat SEAT --work "..." --need "..." --relevant-if "..." [--plan "what you will do if it finds nothing"]
  python3 -I -B engine-use/use_engine.py ask   --use u.json --library <clone> --question "2 to 7 words" [--code '#code'] --why "..."
  python3 -I -B engine-use/use_engine.py look  --use u.json --library <clone> --word RELEVANT|PARTIAL|NOT_RELEVANT --why "..."
  python3 -I -B engine-use/use_engine.py no_code --use u.json --library <clone> --why "..."
  python3 -I -B engine-use/use_engine.py close --use u.json --library <clone> --changed "what it changed in the work, or: nothing" \
      --without "what you would have done with no engine" [--stopped "why, when the questions were not finished"] [--helped CARD_ID]
  python3 -I -B engine-use/use_engine.py replay --use u.json --library <clone>          a closed use again, on its own lock; writes nothing
  python3 -I -B engine-use/use_engine.py pool   --library <clone> --at <Library commit> [--rule v1|v2]  who would be eligible there; writes nothing
  In every line but `pool`, --bundle <file> may stand in place of --library <clone>: one lock in one file, with no git (lock_bundle.py)

It adds no search of its own. It lays the accepted engine with run_e9.lay (same rules) on the last lock in LOCKS and calls its
functions. LOCKS is this door's own: run_e9.py keeps the lock of E9, which is frozen (SEMER, Research #130 8113378201). It has no effect: nothing is pushed, opened or approved, and a card found here is an idea for the seat
that asked, not a permission. See README.md.
"""
import argparse, importlib.util, json, re, subprocess, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SHOWN = ("id", "title", "problem", "failure", "correction", "transfer", "limits")

# Who is eligible, by version (SEMER, Research #130 8116440798). A rule here is never edited: a change is a new version.
#   v1: tier T2 by HERMUZ's rule, minus cards with an E9 word in their text. It is E9's own rule, read from run_e9.py.
#   v2: tier T2 by HERMUZ's rule, and nothing else. The E9 word guards three frozen questions; a daily question is a new one.
RULES = ("v1", "v2")

# (Library commit, sha256 of its eligible ids, rule). The last one is current. A move adds a line, with the values `pool` prints; no line
# is ever changed or taken out, because every use replays on the lock it was opened on. When to move is SEMER's rule: README.md.
LOCKS = [("f197f809427c854ba179b9fabc79ffa43f309a08", "1dcce76aeae5d2ab565f9a3791110c89eb177d072b326ce2f7e847dfebbf533c", "v1"),
         ("0d141ef075c8fb802a85a5de40a813b2e1f026b7", "251bfccde011905e8c0012f419ab2deeab0554f38924ee7efbf8dc99c0d3b364", "v1"),
         ("33900b7ee4697089c49c636698bb26de26f0e7a3", "385c52d3367d47d9acc3aadecca834720a41e67582dc3f1e49c39dfb9a875412", "v2"),
         ("5cadf877eb0c864fae59510866a424d258cca38f", "d55e20c28a0cd2edcf195b599d046daaa55dcfd594f64a7c4966fbf25ed3e866", "v2"),
         ("018c2a641136c2d59ec8d59debfa186bb41e7293", "a4e37b9a6faf5863aab55f7e1630de0507ec4966b584af4ee59709bc3531e684", "v2"),
         ("554902b0bbe3014d90af7c5b0a22ca69acb6be79", "a51453861e0dc4cb33f72ebe847115efb15127be8dd489cf92e7b75d3fa3f831", "v2"),
         ("51cfae04ec992093410e8c8c67444c74dc8a3680", "b025bfbf2c1247032cf809d0e8e3a69f357f449be9045ca9b6fe734c51ef0e10", "v2")]

def runner():
    spec = importlib.util.spec_from_file_location("run_e9", REPO / "experience-r05-e9/run_e9.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def bundled(path):
    """That bundle in place of git, for the runner to read its lock from."""
    spec = importlib.util.spec_from_file_location("lock_bundle", REPO / "engine-use/lock_bundle.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Bundle(path)

def ruled(rule):
    """The runner with that eligibility rule. This copy of the module is ours alone, so E9's own rule and lock do not move."""
    if rule not in RULES:
        raise SystemExit("REFUSED: %s is not an eligibility rule of engine-use" % rule)
    m = runner()
    if rule == "v2":
        m.SELFREF_RE = re.compile(r"(?!)")  # matches no card
    return m

def lock_of(use):
    """(Library commit, rule) a use was opened on. A use written before the rules had versions is on v1, the only one there was."""
    return use["library_sha"], use.get("eligibility_rule", "v1")

def current():
    return LOCKS[-1][0], LOCKS[-1][2]

def at(lock, rule):
    """The runner on that lock."""
    known = {(commit, r): ids for commit, ids, r in LOCKS}
    if (lock, rule) not in known:
        raise SystemExit("REFUSED: %s with rule %s is not a lock of engine-use" % (lock, rule))
    m = ruled(rule)
    m.LIB_SHA, m.LOCK_IDS_SHA256 = lock, known[lock, rule]
    return m

def pool(rule, library, commit):
    """(eligible ids, their sha256) at any Library commit, by that rule and the runner's bar of 15, without the locked-set check."""
    m = ruled(rule)
    fingerprint = m.ids_sha256
    m.LIB_SHA, m.ids_sha256 = commit, lambda ids: m.LOCK_IDS_SHA256
    ids = m.eligible_ids(m.card_texts(library))
    return ids, fingerprint(ids)

def no_commit(library, commit):
    """Said after a failure only, when a shallow Library clone lacks the commit: git's own "exit status 128" does not name the cause
    (HORUS, Research #1094 8284730652). A shallow clone that holds the commit works, so shallow alone refuses nothing."""
    def git(*a):
        return subprocess.run(["git", "-C", str(library), *a], capture_output=True, text=True)
    try:
        if git("rev-parse", "--is-shallow-repository").stdout.strip() != "true" or git("cat-file", "-e", commit + "^{commit}").returncode == 0:
            return ""
    except OSError:
        return ""
    return " | The Library clone is shallow and does not hold commit %s. In that clone run: git fetch --unshallow origin" % commit[:8]

def or_refuse(f, *a, source=None):
    """What the door needs before it can write anything. The reason may be of any kind (a pinned file, a wrong path, a missing commit)."""
    try:
        return f(*a)
    except (Exception, SystemExit) as e:  # run_e9.lay stops with SystemExit in several places (WASL, KOP #959 8118208927)
        if str(e).startswith("REFUSED"):
            raise
        raise SystemExit("REFUSED (nothing was written): the engine cannot be laid here: %s: %s%s" % (type(e).__name__, e, no_commit(*source) if source else ""))

def engine(m):
    """Which engine files answer: a use can be opened today and closed on another day."""
    return {**m.engine_blobs(), "run_e9.py": m.git_blob(Path(m.__file__).read_bytes())}

def outcome(L, trail):
    """What the finished questions gave, with every question asked again."""
    receipt = L.trail_receipt(trail)
    chosen = receipt["selection"]["selected_id"]
    return dict(outcome=receipt["reason"], card=chosen, ideas_not_eligible=ideas(receipt["ask_look"]["searched"], chosen))

def ideas(searched, chosen):
    """Cards that came up and are not eligible: experience that exists and no other seat has confirmed. In order, once each."""
    out = []
    for s in searched:
        for cid in [c["id"] for c in s["considered"] if c.get("eligible") is False] + list(s["coded_not_eligible"] or []):
            if cid not in out and cid != chosen:
                out.append(cid)
    return out

def step(a, use, L, texts, m):
    trail = use["trail"]
    if a.phase == "ask":
        card = L.ask(trail, "code" if a.code else "words", a.question, a.code, a.why)
        print("questions asked: %d of %d" % (len(trail["steps"]), L.MAX_ASKS))
        if card is None:
            print("Nothing came back. Ask again in other words, or by a code.")
        else:
            print("Look at this card, then write your word on it. It is relevant if: %s\n" % trail["relevant_if"])
            print(json.dumps({k: json.loads(texts[card]).get(k) for k in SHOWN}, ensure_ascii=False, indent=1))
    elif a.phase == "look":
        L.look(trail, a.word, a.why)
        # After the word, so another seat's verdict does not choose it: what was confirmed, and where it stops.
        said = json.loads(texts[trail["steps"][-1]["card"]]).get("verifier")
        print("Your word is kept. The verdict on this card, with its limits:\n%s" % (said or "none written"))
    elif a.phase == "no_code":
        L.no_code_fits(trail, a.why)
    else:
        last = trail["steps"][-1] if trail["steps"] else None
        waiting = last is not None and last["card"] is not None and last["look"] is None  # a card nobody judged yet (Codex on #931)
        finished = last is not None and not waiting and (last["look"] == "RELEVANT" or len(trail["steps"]) == L.MAX_ASKS)
        moved = lock_of(use) != current()  # main() lets a moved use come this far only with --stopped: nothing is asked again
        if finished and a.stopped and not moved:
            raise ValueError("the questions are finished: --stopped does not apply")
        if not finished and not (a.stopped or "").strip():
            raise ValueError("%d of %d questions, and no relevant card or a card not looked at yet: go on, or stop here: give --stopped 'why' with --changed and --without; stopping is a valid end, not a failure" % (len(trail["steps"]), L.MAX_ASKS))
        got = dict(changed=L._text("changed", a.changed), without=L._text("without", a.without), stopped=a.stopped)
        if finished and not moved:
            try:
                got.update(outcome(L, trail))
            except Exception as e:  # a finished use must have a way to end, whatever the kind of error (HERMUZ, Research #931 8112605018, #130 8116416653)
                got.update(outcome="REPLAY_FAILED", card=None, replay_error="%s: %s" % (type(e).__name__, e))
        else:
            got.update(outcome="STOPPED", card=None)
        if "engine" in use:
            now = engine(m)
            got["engine_changed"] = sorted(n for n in {**use["engine"], **now} if use["engine"].get(n) != now.get(n))
        if a.helped:
            seen = got.get("ideas_not_eligible", []) + [c for q in use.get("refused", []) for c in q["ideas"]]
            if a.helped not in seen:
                raise ValueError("--helped names a not-eligible card this use showed; these are: %s" % (", ".join(seen) or "none"))
            got["helped"] = a.helped
        use.update(got)
        print(json.dumps({k: use[k] for k in ("outcome", "card", "ideas_not_eligible", "changed", "without", "stopped", "replay_error", "engine_changed", "helped") if k in use}, ensure_ascii=False, indent=1))

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=("open", "ask", "look", "no_code", "close", "replay", "pool"))
    ap.add_argument("--use", type=Path)
    for name in ("--seat", "--work", "--need", "--relevant-if", "--question", "--code", "--word", "--why", "--changed", "--without", "--stopped", "--plan", "--helped", "--at", "--rule"):
        ap.add_argument(name)
    ap.add_argument("--library", type=Path)
    ap.add_argument("--bundle", type=Path)
    a = ap.parse_args(argv)
    needs = {"open": ("library", "seat", "work", "need", "relevant_if"), "ask": ("library", "question", "why"), "look": ("library", "word", "why"),
             "no_code": ("library", "why"), "close": ("library", "changed", "without"), "replay": ("library",), "pool": ("library", "at")}[a.phase]
    needs += () if a.phase == "pool" else ("use",)
    if a.bundle and (a.library or a.phase == "pool"):
        ap.error("--bundle stands in place of --library, and holds one lock: pool compares two and needs the clone")
    missing = [n for n in needs if not getattr(a, n) and not (n == "library" and a.bundle)]
    if missing:
        ap.error("%s needs %s" % (a.phase, ", ".join("--" + n.replace("_", "-") for n in missing)))
    if a.phase == "pool":
        lock, now_rule = current()
        rule = a.rule or now_rule
        now, _ = or_refuse(pool, now_rule, a.library.resolve(), lock, source=(a.library.resolve(), lock))
        ids, fingerprint = or_refuse(pool, rule, a.library.resolve(), a.at, source=(a.library.resolve(), a.at))
        print(json.dumps({"at": a.at, "rule": rule, "eligible": len(ids), "ids_sha256": fingerprint, "current_lock": lock, "current_rule": now_rule,
                          "comes_in": sorted(ids - now), "goes_out": sorted(now - ids)}, indent=1))
        return
    def laid(m, tmp):
        """The engine on m's lock, read from the clone or from the bundle. at() has already refused a commit that is not in LOCKS."""
        if a.bundle:
            m.subprocess = bundled(a.bundle)  # this copy of the runner only; the real module is not touched
        return m.lay(Path(tmp).resolve() / "engine_r05", a.library.resolve() if a.library else REPO)
    if a.phase == "open":
        if a.use.exists():
            raise SystemExit("REFUSED: %s exists; one file for each use" % a.use)
        lock, fingerprint, rule = LOCKS[-1]
        m = at(lock, rule)
        # Close needs the engine laid, so a use is opened only where it can be (HERMUZ, Research #130 8117705884).
        with tempfile.TemporaryDirectory(prefix="engine-use-") as tmp:
            L, _, _, _ = or_refuse(laid, m, tmp, source=None if a.bundle else (a.library.resolve(), m.LIB_SHA))
            try:
                work, trail = L._text("work", a.work), L.open_trail(a.need, a.relevant_if, a.seat)
            except ValueError as e:
                raise SystemExit("REFUSED (nothing was written): %s" % e)
        use = {"schema": "ARGO-ENGINE-USE/V1", "work": work, "plan": a.plan, "library_sha": lock, "eligible_ids_sha256": fingerprint, "eligibility_rule": rule,
               "engine": engine(m), "trail": trail}
        print("opened")
        if a.use.resolve().is_relative_to(REPO):  # said here because the rule in README.md alone did not hold (2027-01-02)
            print("This repository is public. If the work is in a private one, delete this file and open the use beside that work: README.md, rule 5")
    else:
        use = json.loads(a.use.read_text(encoding="utf-8"))
        if ("outcome" in use) != (a.phase == "replay"):
            raise SystemExit("REFUSED: this use is %s" % ("closed" if "outcome" in use else "still open"))
        if a.phase == "replay" and use["outcome"] in ("STOPPED", "REPLAY_FAILED"):
            raise SystemExit("REFUSED: %s, so there is no result to compare" % use["outcome"])
        if lock_of(use) != current() and a.phase != "replay" and not (a.phase == "close" and (a.stopped or "").strip()):
            raise SystemExit("REFUSED (nothing was written): the lock moved from %s %s to %s %s after this use was opened. "
                             "Close it with --stopped and open a new one" % (use["library_sha"][:8], lock_of(use)[1], LOCKS[-1][0][:8], LOCKS[-1][2]))
        m = at(*lock_of(use))
        if use.get("eligible_ids_sha256", m.LOCK_IDS_SHA256) != m.LOCK_IDS_SHA256:
            raise SystemExit("REFUSED: this use was opened with other eligible cards than its lock has")
        with tempfile.TemporaryDirectory(prefix="engine-use-") as tmp:
            L, texts, _, _ = or_refuse(laid, m, tmp, source=None if a.bundle else (a.library.resolve(), m.LIB_SHA))
            try:
                if a.phase == "replay":
                    differs = [k for k, v in outcome(L, use["trail"]).items() if use.get(k) != v]
                    if differs:
                        raise SystemExit("DIFFERS on %s: %s" % (use["library_sha"][:8], ", ".join(differs)))
                    print("SAME on %s" % use["library_sha"][:8])
                    return
                step(a, use, L, texts, m)
            except ValueError as e:
                if a.phase != "ask":
                    raise SystemExit("REFUSED (nothing was written): %s" % e)
                # Kept beside the trail, not in it: no question was spent and nothing replays it, and the ideas it named are not lost.
                named = set(re.findall(r"[\w-]+", str(e)))
                use.setdefault("refused", []).append({"question": a.question, "code": a.code, "why": a.why, "said": str(e),
                                                      "ideas": sorted(c for c in L.CODES if a.code in L.CODES[c] and c in named)})
                a.use.write_text(json.dumps(use, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
                raise SystemExit("REFUSED (no question was spent; it is kept under `refused`): %s" % e)
    a.use.write_text(json.dumps(use, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
