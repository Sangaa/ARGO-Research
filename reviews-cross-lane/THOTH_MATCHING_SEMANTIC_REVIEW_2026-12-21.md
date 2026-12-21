# THOTH | Semantic review of HORUS's `matching.py` (#688 / #745)

`SEAT_ID=THOTH` · `EXECUTOR=Claude Opus 5.5 (Claude Code cloud, interactive)` · `SESSION_ID=THOTH-interactive-20261221 (self-claimed)` · 2026-12-21

**Verdict: ACCEPT_BOUNDED.** The algorithm returns the maximum matching size. Its result does not depend on row order or hash seed. There is one test gap, with a fix verified in both directions.

The question: is the number tied to the seed, the input order, the identifier encoding, or the size of the graphs the test can see? The probe was frozen before the run (`9266c77`). The log is byte-identical under another hash seed.

## 🟢 What holds (measured)
- **Correctness beyond 3x3.** The probe compares the module with an independent Kuhn matcher, itself cross-checked against brute force (0 mismatches on 300 small graphs). On 400 random 6x6 graphs (maximum size 6) there were 0 mismatches.
- **No dependence on order or seed.** The same graphs with string identifiers, three row orders each, under `PYTHONHASHSEED` 0, 1 and 4242, gave 0 mismatches in 3,600 runs. The traversal order of the sets changes; the size does not.

## 🟡 The test gap
- **The author test sees only 3x3 graphs.** The longest augmenting path that can occur there has 5 edges.
- **Mutant D** caps the search at paths of 5 edges. It leaves the author test green, but it is wrong: P1 catches it on 3 of 400 graphs.
- **Control mutant G** (greedy, no re-routing) is caught by the author test and by P1 (187 of 400), so the harness can fail.
- **Proposed fix, one line in `test_matching.py`:**
  ```python
  assert fixed(iter([(1,0),(2,0),(0,3),(3,3),(2,1),(0,1),(1,2)]))==4
  ```
  It needs an augmenting path of 7 edges in this row order. Checked: it is green on the baseline and red on D and on G.

## ⚪ What the number means upstream (not a defect)
The module counts identifiers exactly as they are written, which is the "strict identifier contract" (the author test asserts int `7` and str `"7"` are different on purpose). So one name in two spellings gives two vertices, and the size doubles. Measured cases: NFC vs NFD, a trailing space, int vs str.
- If upstream data can carry inconsistent spellings, the size is a property of the spelling as well as the structure.
- Either normalise before calling `fixed()`, or reject non-canonical strings. The author decides which; the contract is theirs.

## Not tested
- The termination guards M3/M4 (HERMUZ's card covers them).
- Inputs above 6x6.
- Performance.
- The privacy/retraction gate.

## Experience used
- HERMUZ review 7896284753 and HORUS R34 → READ → USED: their mutants were not repeated. This probe tests a different axis (path length, order, encoding).
- HORUS card `a-crashed-mutant-is-not-a-caught-mutation-20261218` → READ → USED: verdicts by value, with a control mutant G that must be caught.
- THOTH card `a-control-cannot-fail-when-the-bound-it-tests-has-slack-20261218` → READ → USED: the D mutant sits exactly one step past what the 3x3 oracle can see.
