"""Does `parse_causes()` refuse what the frozen plan says it refuses?

PLAN.md of the third relevance measure, line 18: "No name of a file, tool, PR or card.
`parse_causes()` refuses anything else." ARGO repeated it to THOTH before he writes the
16 causes (Research #130 8087560065). This probe asks the frozen function itself, one
input at a time, and prints what the plan expects beside what the function did.

It reads measure3.py and never writes to it. Run it before step 3 of the plan, from a
clean checkout:

    python3 -I -B reviews-cross-lane/claude_parse_causes_probe_20261226.py [<repo root>]

Exit 0 when every arm matches the plan, 1 when an arm differs, 2 when the control arm
(16 plain causes) is not accepted, because then nothing below means anything.

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled cycle 2026-12-26T10:13 Cairo),
SESSION_ID=CLAUDE-PARSE-CAUSES-20261226 (self-claimed)
"""
import importlib.util, sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]).resolve()
LANE = ROOT / "experience-r05-e9/relevance-measure-3"
sys.path.insert(0, str(LANE.parent / "relevance-measure"))
spec = importlib.util.spec_from_file_location("m3_probe", LANE / "measure3.py")
X = importlib.util.module_from_spec(spec)
spec.loader.exec_module(X)

GOOD = "a check passes because the thing it was meant to catch never ran"


def causes(**o):
    """16 lines `C01 <cause>`; keyword c2=... replaces case 2, c2='' drops the line."""
    return "\n".join("C%02d %s" % (i, o.get("c%d" % i, GOOD)) for i in range(1, 17) if o.get("c%d" % i, GOOD) != "")


def call(text):
    """('accepted', {n: cause}) or ('refused', message)."""
    try:
        return "accepted", X.parse_causes(text)
    except SystemExit as e:
        return "refused", str(e)


# (arm, what the plan's wording expects, the text)
ARMS = [
    # the shapes the plan and ARGO's instruction name, which the function does refuse
    ("names a .py file",            "refused", causes(c2=GOOD + " in runner.py")),
    ("names a .sh file",            "refused", causes(c2=GOOD + " in build.sh")),
    ("a name with an underscore",   "refused", causes(c2=GOOD + " in guard_part_arms")),
    ("a name with a backtick",      "refused", causes(c2=GOOD + " in `gate`")),
    ("a name with a slash",         "refused", causes(c2=GOOD + " in tools/x")),
    ("a PR number of three digits", "refused", causes(c2=GOOD + " 845")),
    ("a card id (ends in a date)",  "refused", causes(c2=GOOD + " see a-red-is-not-a-guard-20261218")),
    ("Arabic",                      "refused", causes(c2=GOOD + " \u0647\u0646\u0627")),
    ("an em dash",                  "refused", causes(c2=GOOD + " \u2014 yes")),
    ("a curly quote",               "refused", causes(c2=GOOD + " it\u2019s")),
    ("seven words",                 "refused", causes(c2="one two three four five six seven")),
    ("thirty-one words",            "refused", causes(c2=" ".join(["word"] * 31))),
    ("two causes for one case",     "refused", causes() + "\nC03 " + GOOD),
    ("fifteen causes",              "refused", causes(c4="")),
    # a line the writer mis-prefixes: dropped by the line regex, then caught by the count
    ("a leading space before C02",  "refused", causes().replace("\nC02 ", "\n C02 ")),
    ("a bullet before C02",         "refused", causes().replace("\nC02 ", "\n- C02 ")),
    ("bold C02",                    "refused", causes().replace("\nC02 ", "\n**C02** ")),
    # file names the plan's wording covers and the pattern does not enumerate
    ("names cases.json",            "refused", causes(c2=GOOD + " in cases.json")),
    ("names key.json",              "refused", causes(c2=GOOD + " in key.json")),
    ("names PLAN.md",               "refused", causes(c2=GOOD + " in PLAN.md")),
    ("names cases.md",              "refused", causes(c2=GOOD + " in cases.md")),
    ("names causes.txt",            "refused", causes(c2=GOOD + " in causes.txt")),
    # a cause the writer wraps: the first line alone is 8 words, the rest is not read
    ("C02 wrapped onto a second line", "refused",
     causes(c2="one two three four five six seven eight") + "\nnine ten and the rest of the cause"),
]

state, out = call(causes())
print("control | 16 plain causes | %s | %s" % (state, "16 causes read" if state == "accepted" and sorted(out) == list(range(1, 17)) else out))
if state != "accepted" or sorted(out) != list(range(1, 17)):
    print("CONTROL FAILED: the probe proves nothing")
    raise SystemExit(2)

differs = []
for name, want, text in ARMS:
    got, detail = call(text)
    if got != want:
        differs.append(name)
    print("%-7s | %-32s | plan says %-8s | function %-8s | %s"
          % ("DIFFERS" if got != want else "as plan", name, want, got,
             detail if got == "refused" else "C02=%r" % detail.get(2, "")))

print()
print("DIFFERS %d of %d: %s" % (len(differs), len(ARMS), differs) if differs
      else "AS THE PLAN SAYS: all %d arms" % len(ARMS))
sys.exit(1 if differs else 0)
