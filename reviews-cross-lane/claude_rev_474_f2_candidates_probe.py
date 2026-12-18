#!/usr/bin/env python3
"""Read the two F2 candidates at source, by driving the real method.

`tools/handler_fallthrough.py` (#474) flags `state` and `result` in
`Runtime.complete`: both are bound before the `try`, the
`(ValueError,TypeError,KeyError)` handler binds neither, and both are read after
it. By that tool's own doctrine a candidate is NOT a defect until read at source.

The question is whether any receipt can reach a read that uses a value not
belonging to this input. The only post-handler read of `result` is
`result['value']` in the `kind=='build' and state=='DONE'` branch; `state` is
read by the UPDATE and by that same branch.

This drives the REAL `Runtime.enqueue`/`claim`/`complete` -- no transcription of
the branch logic -- and asks of each receipt: did complete() raise something
other than its declared ValueError, and is the recorded state consistent with the
receipt? A stale `result` would surface as a TypeError/KeyError escaping
complete(); a stale `state` as DONE recorded for a failed receipt.
"""
import importlib.util, itertools, json, pathlib, sys, tempfile

def unverified(why):
    print(f"[UNVERIFIED] {why}")
    print("F2_CANDIDATE_READ=UNVERIFIED")
    sys.exit(2)

if len(sys.argv) != 2:
    unverified("one argument required: the runtime.py to drive. Nothing was "
               "executed, so there is no verdict to report.")
target = pathlib.Path(sys.argv[1])
if not target.is_file():
    unverified(f"not a readable file: {target}")

spec = importlib.util.spec_from_file_location("rt_under_test", target)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
if not hasattr(mod, "Runtime"):
    unverified(f"{target} exposes no Runtime class; nothing was driven")

STDOUTS = [
    '', 'not json', '{', 'null', '3', '"s"', '[]', '[1,2]', '{}',
    '{"value": null}', '{"value": "4"}', '{"value": 4}', '{"value": 5}',
    '{"verified": true}', '{"verified": false}', '{"verified": true, "x": 1}',
    '{"value": 4, "extra": 1}', '{"value": 4.0}', '{"value": true}',
]
EXITS = [0, 1]
KINDS = ['build', 'verify']

driven, escapes, inconsistent = 0, [], []

for stdout, code, kind in itertools.product(STDOUTS, EXITS, KINDS):
    with tempfile.TemporaryDirectory() as d:
        rt = mod.Runtime(str(pathlib.Path(d) / "t.db"))
        payload = {'n': 2, 'value': 4}
        try:
            rt.enqueue('t1', 'builder', kind, payload)
            claim = rt.claim('builder', 1000.0)
        except Exception as e:
            unverified(f"could not reach complete(): enqueue/claim raised "
                       f"{type(e).__name__}: {e}")
        if not claim:
            unverified("claim() returned nothing; complete() was never reached")
        receipt = {'exit': code, 'stdout': stdout, 'stderr': ''}
        driven += 1
        try:
            state = rt.complete(claim, receipt, 1000.0)
        except ValueError as e:
            continue                      # declared refusal, not a fall-through
        except Exception as e:
            escapes.append(f"kind={kind} exit={code} stdout={stdout!r} -> "
                           f"{type(e).__name__}: {e}")
            continue
        # A stale `state` records DONE for a receipt that does not warrant it.
        # Checking only `code != 0` left every zero-exit receipt unchecked, so a
        # mutant marking each zero-exit verify DONE -- malformed JSON and
        # {"verified": false} included -- passed this probe at NOT_REACHABLE.
        # Found by an external reviewer on #481 and reproduced before repair.
        #
        # The expected state is derived from the task CONTRACT, not from the
        # implementation's branch structure: DONE requires a zero exit AND a
        # payload-consistent result of the kind's declared shape. That it
        # resembles the implementation's conditions is what makes it an oracle;
        # it is not read from the module, so the module cannot define itself
        # correct.
        try:
            parsed, parse_ok = json.loads(stdout), True
        except (ValueError, TypeError):
            parsed, parse_ok = None, False
        if kind == 'build':
            warranted = (code == 0 and parse_ok and type(parsed) is dict
                         and type(parsed.get('value')) is int
                         and parsed['value'] == payload['n'] ** 2)
        else:
            warranted = (code == 0 and parse_ok and type(parsed) is dict
                         and set(parsed) == {'verified'}
                         and parsed['verified'] is True
                         and payload['value'] == payload['n'] ** 2)
        if (state == 'DONE') != warranted:
            inconsistent.append(f"kind={kind} exit={code} stdout={stdout!r} -> "
                                f"state={state}, contract warrants "
                                f"{'DONE' if warranted else 'FAILED'}")
        # If DONE on a build, the child must carry the int the receipt supplied;
        # a stale `result` would have put a previous input's value there.
        if kind == 'build' and state == 'DONE':
            row = rt.db.execute("SELECT payload FROM tasks WHERE id=?",
                                ('t1/verify',)).fetchone()
            if not row:
                inconsistent.append(f"build DONE but no child enqueued "
                                    f"(stdout={stdout!r})")
            else:
                got = json.loads(row[0]).get('value')
                want = json.loads(stdout).get('value')
                if got != want:
                    inconsistent.append(f"child value {got!r} != receipt value "
                                        f"{want!r} (stdout={stdout!r})")

print(f"module driven            : {target}")
print(f"receipts through complete: {driven}")
print(f"undeclared exceptions    : {len(escapes)}")
for e in escapes:
    print(f"    {e}")
print(f"state/result inconsistent: {len(inconsistent)}")
for e in inconsistent:
    print(f"    {e}")
print()
if driven == 0:
    unverified("no receipt reached complete(); nothing was read")
bad = escapes + inconsistent
verdict = "NOT_REACHABLE" if not bad else f"REACHABLE ({len(bad)})"
print(f"F2_CANDIDATE_READ={verdict}")
print("SCOPE: reachability of the post-handler reads of `state` and `result` in "
      "Runtime.complete, over the receipt shapes above, driven through the real "
      "method. NOT a claim about the rest of the runtime, and NOT a proof that "
      "the receipt space is exhaustive.")
sys.exit(0 if not bad else 1)
