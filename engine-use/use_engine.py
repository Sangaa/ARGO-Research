#!/usr/bin/env python3
"""Use the engine's ask, look, ask again on any real piece of work, not only on the frozen E9 tasks.

  python3 -I -B engine-use/use_engine.py open  --use u.json --seat SEAT --work "..." --need "..." --relevant-if "..."
  python3 -I -B engine-use/use_engine.py ask   --use u.json --library <ARGO-Library clone> --question "2 to 7 words" [--code '#code'] --why "..."
  python3 -I -B engine-use/use_engine.py look  --use u.json --library <clone> --word RELEVANT|PARTIAL|NOT_RELEVANT --why "..."
  python3 -I -B engine-use/use_engine.py no_code --use u.json --library <clone> --why "..."
  python3 -I -B engine-use/use_engine.py close --use u.json --library <clone> --changed "what it changed in the work, or: nothing" \
      --without "what you would have done with no engine" [--stopped "why, when the questions were not finished"]

It adds no search of its own. It lays the accepted engine with run_e9.lay (same Library lock, same 27 eligible cards, same rules)
and calls its functions. It has no effect: nothing is pushed, opened or approved, and a card found here is an idea for the seat
that asked, not a permission. See README.md.
"""
import argparse, importlib.util, json, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SHOWN = ("id", "title", "problem", "failure", "correction", "transfer", "limits")

def runner():
    spec = importlib.util.spec_from_file_location("run_e9", REPO / "experience-r05-e9/run_e9.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def ideas(searched, chosen):
    """Cards that came up and are not eligible: experience that exists and no other seat has confirmed. In order, once each."""
    out = []
    for s in searched:
        for cid in [c["id"] for c in s["considered"] if c.get("eligible") is False] + list(s["coded_not_eligible"] or []):
            if cid not in out and cid != chosen:
                out.append(cid)
    return out

def step(a, use, L, texts):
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
    elif a.phase == "no_code":
        L.no_code_fits(trail, a.why)
    else:
        last = trail["steps"][-1] if trail["steps"] else None
        waiting = last is not None and last["card"] is not None and last["look"] is None  # a card nobody judged yet (Codex on #931)
        finished = last is not None and not waiting and (last["look"] == "RELEVANT" or len(trail["steps"]) == L.MAX_ASKS)
        if finished and a.stopped:
            raise ValueError("the questions are finished: --stopped does not apply")
        if not finished and not (a.stopped or "").strip():
            raise ValueError("%d of %d questions, and no relevant card or a card not looked at yet: go on, or say why you stop with --stopped" % (len(trail["steps"]), L.MAX_ASKS))
        use.update(changed=L._text("changed", a.changed), without=L._text("without", a.without), stopped=a.stopped)
        if finished:
            receipt = L.trail_receipt(trail)  # every question is asked again here
            chosen = receipt["selection"]["selected_id"]
            use.update(outcome=receipt["reason"], card=chosen, ideas_not_eligible=ideas(receipt["ask_look"]["searched"], chosen))
        else:
            use.update(outcome="STOPPED", card=None)
        print(json.dumps({k: use[k] for k in ("outcome", "card", "ideas_not_eligible", "changed", "without", "stopped") if k in use}, ensure_ascii=False, indent=1))

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=("open", "ask", "look", "no_code", "close"))
    ap.add_argument("--use", type=Path, required=True)
    for name in ("--seat", "--work", "--need", "--relevant-if", "--question", "--code", "--word", "--why", "--changed", "--without", "--stopped"):
        ap.add_argument(name)
    ap.add_argument("--library", type=Path)
    a = ap.parse_args(argv)
    needs = {"open": ("seat", "work", "need", "relevant_if"), "ask": ("library", "question", "why"), "look": ("library", "word", "why"),
             "no_code": ("library", "why"), "close": ("library", "changed", "without")}[a.phase]
    missing = [n for n in needs if not getattr(a, n)]
    if missing:
        ap.error("%s needs %s" % (a.phase, ", ".join("--" + n.replace("_", "-") for n in missing)))
    if a.phase == "open":
        if a.use.exists():
            raise SystemExit("REFUSED: %s exists; one file for each use" % a.use)
        use = {"schema": "ARGO-ENGINE-USE/V1", "work": a.work, "library_sha": runner().LIB_SHA,
               "trail": {"need": a.need.strip(), "relevant_if": a.relevant_if.strip(), "by": a.seat.strip(), "no_code": None, "steps": []}}
        print("opened")
    else:
        use = json.loads(a.use.read_text(encoding="utf-8"))
        if "outcome" in use:
            raise SystemExit("REFUSED: this use is closed")
        with tempfile.TemporaryDirectory(prefix="engine-use-") as tmp:
            L, texts, _, _ = runner().lay(Path(tmp).resolve() / "engine_r05", a.library.resolve())
            try:
                step(a, use, L, texts)
            except ValueError as e:
                raise SystemExit("REFUSED (nothing was written): %s" % e)
    a.use.write_text(json.dumps(use, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
