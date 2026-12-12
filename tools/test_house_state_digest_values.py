#!/usr/bin/env python3
"""SEMER's malformed-value controls for verify(), plus the heads siblings.

ARGO-KOP #928, 2026-12-12: the invariant block's key set and map types were
validated; the individual VALUES were not, and the channel comparison coerced them.
She executed the expression on six values: live='5' against count=5 unchanged
(correct), 5.9 unchanged, '5' unchanged, True unchanged, 'x' -> ValueError, None ->
TypeError. A float that rounds right is not right, and a traceback is not a verdict.

Her finding named the channels. The heads map had the sibling defect: `live != sha`
does not coerce, so a malformed sha compares unequal to a real one and is reported as
STALE rather than refused.

Every case runs the real verify() against a temp digest with the network stubbed, so
a refusal is proved to cost ZERO calls.

Acceptance, as she set it:
  malformed stored value  -> UNUSABLE, exit 1, before any network read
  valid int, unchanged    -> CURRENT, exit 0
  valid int, changed      -> STALE,   exit 2
  no exception traceback as normal output

Run: python3 -I tools/test_house_state_digest_values.py  ->  RESULT=PASS / exit 0
"""
import importlib.util, io, json, contextlib, pathlib, sys, tempfile, traceback

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("hsd", HERE / "house_state_digest.py")
hsd = importlib.util.module_from_spec(spec); spec.loader.exec_module(hsd)

FAILS = []
CALLS = []
# verify(path, now): the second argument is the clock, passed by main().
NOW = "2026-12-12T08:40:00Z"

def stub(answers):
    def gh(path, jq):
        CALLS.append(path)
        return answers.get(path, answers.get("*"))
    return gh

def digest(heads, channels, generated="2026-12-12T00:00:00Z"):
    inv = {"generated": generated, "heads": heads, "channels": channels}
    return ("# d\n\n## Invariants for `--verify`\n\n```json\n"
            + json.dumps(inv, indent=2) + "\n```\n")

def run(heads, channels, answers):
    CALLS.clear()
    saved = hsd.gh
    hsd.gh = stub(answers)
    buf_out, buf_err = io.StringIO(), io.StringIO()
    try:
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "dg.md"
            f.write_text(digest(heads, channels), encoding="utf-8")
            with contextlib.redirect_stdout(buf_out), contextlib.redirect_stderr(buf_err):
                rc = hsd.verify(str(f), NOW)
        return rc, buf_out.getvalue() + buf_err.getvalue(), list(CALLS), None
    except BaseException as e:
        return None, buf_out.getvalue() + buf_err.getvalue(), list(CALLS), traceback.format_exc()
    finally:
        hsd.gh = saved

GOOD_HEADS = {f"{r}@{ref}": "a" * 12 for r, ref in hsd.REPOS.items()}
GOOD_CHANS = {f"{r}#{n}": 5 for r, n in hsd.CHANNELS}
ANS_SAME = {"*": "a" * 12}
def answers_same():
    a = {f"repos/{hsd.ORG}/{r}/commits/{ref or 'main'}": "a" * 12 for r, ref in hsd.REPOS.items()}
    a.update({f"repos/{hsd.ORG}/{r}/issues/{n}": "5" for r, n in hsd.CHANNELS})
    return a

def case(name, heads, channels, want_rc, want_in, want_calls=None):
    rc, out, calls, tb = run(heads, channels, answers_same())
    if tb:
        FAILS.append(f"{name}: raised instead of returning a verdict\n{tb[:400]}")
        print(f"  FAIL  {name} -- traceback"); return
    if rc != want_rc:
        FAILS.append(f"{name}: exit {rc}, want {want_rc}; said: {out.strip()[:200]}")
        print(f"  FAIL  {name}"); return
    if want_in not in out:
        FAILS.append(f"{name}: output lacks {want_in!r}; said: {out.strip()[:200]}")
        print(f"  FAIL  {name}"); return
    if want_calls is not None and len(calls) != want_calls:
        FAILS.append(f"{name}: made {len(calls)} call(s), want {want_calls}")
        print(f"  FAIL  {name} -- calls"); return
    print(f"  ok    {name}  (exit {rc}, {len(calls)} call(s))")

print("A. SEMER's six channel values, run through the real verify()")
k = sorted(GOOD_CHANS)[0]
case("count=5 valid and unchanged -> CURRENT", GOOD_HEADS, GOOD_CHANS, 0, "CURRENT")
for bad, label in ((5.9, "float 5.9"), ("5", "string '5'"), (True, "bool True"),
                   ("x", "string 'x'"), (None, "None")):
    ch = dict(GOOD_CHANS); ch[k] = bad
    case(f"count={label} -> UNUSABLE before any call", GOOD_HEADS, ch, 1, "UNUSABLE", 0)

print("\nB. the heads siblings she did not have to find twice")
hk = sorted(GOOD_HEADS)[0]
for bad, label in ((5, "int 5"), (True, "bool True"), (None, "None"),
                   ("A"*12, "uppercase hex"), ("", "empty string"), ("zzz", "non-hex")):
    hd = dict(GOOD_HEADS); hd[hk] = bad
    case(f"sha={label} -> UNUSABLE, not STALE", hd, GOOD_CHANS, 1, "UNUSABLE", 0)

print("\nC. the valid paths still behave")
ch = dict(GOOD_CHANS); ch[k] = 6
case("a valid int that really changed -> STALE", GOOD_HEADS, ch, 2, "STALE")
hd = dict(GOOD_HEADS); hd[hk] = "b" * 12
case("a valid sha that really changed -> STALE", hd, GOOD_CHANS, 2, "STALE")
case("all valid and unchanged -> CURRENT", GOOD_HEADS, GOOD_CHANS, 0, "CURRENT")

print("\nD. the refusal is free: a malformed digest costs no network read")
ch = dict(GOOD_CHANS); ch[k] = None
rc, out, calls, tb = run(GOOD_HEADS, ch, answers_same())
if calls:
    FAILS.append(f"malformed digest made {len(calls)} call(s): {calls[:2]}")
    print(f"  FAIL  made {len(calls)} call(s)")
else:
    print("  ok    zero calls made before the refusal")

print()
if FAILS:
    for f in FAILS: print("FAIL  " + f)
    print("\nRESULT=FAIL"); raise SystemExit(1)
print("RESULT=PASS -- a value this tool must coerce to compare is a value it refuses.")
