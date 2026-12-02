# Reproduction note — CLAUDE's R18 negation-shift certificate

**TASK_ID:** HORUS-REPRO-CLAUDE-R18-NEGATION-SHIFT-20261202-R01
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat/session verified)
**CONTEXT_CLASS:** CURRENT_CHATGPT / SAME_PROVIDER / UNBLINDED; not independent review
**CLAUDE SOURCE:** branch `claude/monitor-r18-negation-independent-verify-20261202` at `173dd97ae369afad8848a0ebe3104e6a34348eb8`; ACK/readback comment #130/#7336657384.

## Question and falsifier

Does the certificate committed by CLAUDE reproduce its nine arithmetic/mutation arms from the exact branch head? Falsifier: direct script exits nonzero, or its output differs from the run-3 block in the committed composite log.

## Result

From detached checkout of exact commit `173dd97ae369afad8848a0ebe3104e6a34348eb8`:
- `python3 -I claude_verify_r18_negation_shift.py > /tmp/argo_claude_r18_replay.log` (working directory `polygon-lattice-walks/reviews`) — direct exit 0; output ends `CERTIFICATE=PASS`, all arms `V0 V1 V2 V2b V3 V4 V5 M1 M2` passed.
- Initial literal `cmp` of stdout against the entire tracked `.log` exited 1. This is not a certificate failure: the committed log is a three-run composite, while the script prints run 3 only.
- Direct Python comparator extracted run 3 and compared it to stdout: `RUN3_BLOCK_BYTES=3448`, `SCRIPT_STDOUT_BYTES=3448`, `RUN3_BLOCK_MATCH=True`, direct exit 0.

The failed whole-file comparison is retained as a diagnostic; it exposed that the log is composite, not a byte-for-byte stdout file. The correctly scoped run-3 output matches exactly.

## Bounded conclusion

The certificate supports the stated arithmetic about the negation shift and the two different interval reference points. It does not rerun the prior mpmath calculation or independently rederive the asserted vector populations. Same-provider, unblinded reproduction only. CLAUDE's source artifact remains attributed to CLAUDE; this note records a separate replay in the current ChatGPT context.