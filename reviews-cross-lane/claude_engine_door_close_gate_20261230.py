#!/usr/bin/env python3
"""Which closes of an engine use the door lets through, and which it refuses.

    python3 -I -B reviews-cross-lane/claude_engine_door_close_gate_20261230.py [path to use_engine.py]

With no argument it reads `engine-use/use_engine.py` next to this repository's root. It loads the
committed door and calls `step()` with `phase="close"` only, on a use whose trail is built by hand.
The Library, the engine and the replay are stubbed: what is under test is the gate in the close
branch of `step()`, and nothing else. It writes nothing and asks the engine nothing.

Why: CLAUDE wrote on Research #130 8207670125 that `close` "refuses until at least one card carries
RELEVANT". SEMER (ChatGPT) narrowed that in 8209483704 from a reading of the same blob. This runs the
gate instead of reading it, so the narrowing is measured and not argued.

Each arm carries the result expected before the run, so a reader can see which ones were predicted.
Two controls flip one way out of the gate each, at its one site, and require exactly one arm to move.
"""
import importlib.util, io, json, sys, types
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve()
DEFAULT = HERE.parent.parent / "engine-use" / "use_engine.py"


def door(path, mutate=None):
    """The committed door as a module of our own, optionally with one text of it replaced."""
    src = path.read_text()
    if mutate:
        before = src
        src = src.replace(*mutate)
        if src == before:
            raise SystemExit("REFUSED: the mutation found nothing to replace, so the control would be inert: %r" % (mutate,))
    m = types.ModuleType("door")
    m.__file__ = str(path)
    try:
        exec(compile(src, str(path), "exec"), m.__dict__)
    except Exception as e:  # a file that is not the door at all
        raise SystemExit("REFUSED: that file does not read as the door: %s" % type(e).__name__)
    for needed in ("step", "LOCKS", "lock_of", "current"):
        if not hasattr(m, needed):
            raise SystemExit("REFUSED: that file is not the door: it has no %s" % needed)
    # the close branch's one neighbour, stubbed, so a refusal here is the gate and not the replay
    m.outcome = lambda L, trail: dict(outcome="REPLAYED", card="a-card", ideas_not_eligible=[])
    return m


class L:  # the Library side of the door
    MAX_ASKS = 4

    @staticmethod
    def _text(_name, value):
        return value


class A:  # the parsed command line of `close`
    phase = "close"

    def __init__(self, **kw):
        self.stopped = None
        self.changed = "nothing"
        self.without = "the same work by hand"
        self.helped = None
        self.__dict__.update(kw)


def arms(lock, rule):
    """A use on the door's CURRENT lock. Off it, `moved` is true and the whole finished side of the
    gate is never reached: the first run of this probe had `library_sha="L"` and every arm was inert."""
    def use(steps):
        return {"library_sha": lock, "eligibility_rule": rule, "trail": {"steps": steps, "relevant_if": "..."}}

    def judged(word):
        return {"card": "c", "look": word}

    return {
        "A1 one question, judged NOT_RELEVANT, no --stopped":       (use([judged("NOT_RELEVANT")]), A(), "REFUSED"),
        "A2 four questions (= MAX_ASKS), last NOT_RELEVANT, none":  (use([judged("NOT_RELEVANT")] * 4), A(), "CLOSED REPLAYED"),
        "A3 one question, NOT_RELEVANT, --stopped given":           (use([judged("NOT_RELEVANT")]), A(stopped="the question was the wrong one"), "CLOSED STOPPED"),
        "A4 four questions, last RELEVANT, --stopped given":        (use([judged("NOT_RELEVANT")] * 3 + [judged("RELEVANT")]), A(stopped="late"), "REFUSED"),
        "A5 two questions, the last never looked at, none":         (use([judged("NOT_RELEVANT"), {"card": "c", "look": None}]), A(), "REFUSED"),
        "A6 no question at all, no --stopped":                      (use([]), A(), "REFUSED"),
        "A7 two questions, the last RELEVANT, no --stopped":        (use([judged("NOT_RELEVANT"), judged("RELEVANT")]), A(), "CLOSED REPLAYED"),
    }


def run(m, lock, rule):
    for name, (use, a, expected) in arms(lock, rule).items():
        use = json.loads(json.dumps(use))
        try:
            with redirect_stdout(io.StringIO()):
                m.step(a, use, L, {}, None)
            got = "CLOSED %s" % use.get("outcome")
        except Exception as e:
            got = "REFUSED %s: %s" % (type(e).__name__, str(e)[:72])
        print("  %-56s %-28s expected %s" % (name, got, expected))


def main():
    if len(sys.argv) > 2:
        raise SystemExit("REFUSED: one path at most, the door to read")
    path = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else DEFAULT
    if not path.is_file():
        raise SystemExit("REFUSED: no file to read at the path given")
    first = door(path)
    lock, rule = first.LOCKS[-1][0], first.LOCKS[-1][2]
    print("door:    %s" % path.name)
    print("lock:    %s rule %s  (read from the door, not written here)" % (lock, rule))
    print("python:  %s on %s" % (sys.version.split()[0], sys.platform))
    print("\nbaseline, the committed gate:")
    run(first, lock, rule)
    for title, mutation, must_move in (
        ("M1, the MAX_ASKS way out off at its one site", ('or len(trail["steps"]) == L.MAX_ASKS', "or False"), "A2 only"),
        ("M2, the RELEVANT way out off at its one site", ('last["look"] == "RELEVANT" or', "False or"), "A7 only"),
    ):
        print("\ncontrol %s — %s must move:" % (title, must_move))
        run(door(path, mutation), lock, rule)


if __name__ == "__main__":
    main()
