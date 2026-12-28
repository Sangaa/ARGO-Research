"""The refusal arms of `claude_check_push_path_filter_card_20261228.py`, run WITHOUT the
private subjects file that the rest of that probe needs.

Why this exists: the I arms are the ones that keep a private head, branch or repository out
of a published log, and they only ran for someone holding the subjects file, which lives in
the private repository the probe reads.  So the guard on the masking could not be run from a
clean clone of THIS repository by anyone else -- and the defect ARGO found (Research #971
comment 8135531044, from WASL's line in KOP #959 8134482472) was found by a colleague's probe
and not by this family of arms.  (ARGO, reviewing this PR, corrected a first draft of this
paragraph that said the defect "sat for a day": it entered at a29a3c14, 00:34 UTC, and this PR
opened at 02:21 UTC.  Under two hours.  The gap is about who can run the arms, not how long.)  Nothing in the I arms needs a
real subject: they are fixtures, and a synthetic repository and branch name exercise the
masking exactly as a real one would.

This file holds NO copy of the rule it checks.  `SAFE_STATUS`, `safe_err` and `check` are
taken out of the production file by name, and the arm block is executed from that file's own
source text between the `# ---- I:` marker and the report loop.  A copy here would protect
nothing: the reviewer made that mistake twice already on arms H1 and H2.

usage: python3 -I reviews-cross-lane/claude_refusal_arms_20261228.py \
           reviews-cross-lane/claude_check_push_path_filter_card_20261228.py
exit 0 all arms green, 1 an arm red, 2 the production file does not hold what is needed.
"""
import ast, pathlib, re, sys

WANT_FN = ("safe_err", "check")
WANT_ASSIGN = ("SAFE_ERR", "SAFE_STATUS")      # either name: the rule has been replaced once
START, END = "# ---- I: ", "for mark, name, said in rows:"

if len(sys.argv) != 2:
    print("REFUSED: give the production probe as the single argument")
    sys.exit(2)
try:
    src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
except OSError as exc:  # nothing read is UNVERIFIED, never a red arm -- and the message is
    # NOT reproduced: str(OSError) carries the path it was handed, and this output is published.
    # (WASL, KOP #959 8136851868: the same defect this file exists to guard against, committed
    # inside this file.  The exception type says what went wrong and names nothing.)
    print("REFUSED: cannot read the production probe (%s)" % type(exc).__name__)
    sys.exit(2)

ns = {"re": re, "rows": [], "bad": 0, "REPO": "synth-owner/SYNTH-PRIVATE-REPO",
      "BRANCH": "synth/private/branch"}
got_fn, got_assign = [], []
for node in ast.parse(src).body:
    if isinstance(node, ast.FunctionDef) and node.name in WANT_FN:
        got_fn.append(node.name)
    elif isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in WANT_ASSIGN:
        got_assign.append(node.targets[0].id)
    else:
        continue
    exec(compile(ast.Module([node], []), sys.argv[1], "exec"), ns)
if sorted(got_fn) != sorted(WANT_FN) or not got_assign:
    print("REFUSED: found functions %s and rule %s; the production file no longer holds what "
          "these arms run" % (got_fn or "none", got_assign or "none"))
    sys.exit(2)

at, to = src.find("\n" + START), src.find("\n" + END)
if at < 0 or to < 0 or to <= at:
    print("REFUSED: the I arm block is not where this driver looks for it")
    sys.exit(2)
block = src[at:to]
if "check(" not in block or "safe_err(" not in block:
    print("REFUSED: the block found is not the arm block")
    sys.exit(2)
exec(compile(block, sys.argv[1], "exec"), ns)

print("rule in force: %s" % ", ".join(got_assign))
for mark, name, said in ns["rows"]:
    print("  %s  %s  (%s)" % (mark, name, said))
print("REFUSAL_ARMS=%s (%d arms, %d red)"
      % ("PASS" if not ns["bad"] else "FAIL", len(ns["rows"]), ns["bad"]))
sys.exit(1 if ns["bad"] else 0)
