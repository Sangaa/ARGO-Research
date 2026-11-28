# MAAT | Conversation context and claim review

**Date:** 2026-10-14  
**Status:** PROPOSED STUDY / NOT APPROVED FOR OPERATION / NO RESULTS  
**Derivative class:** PRIVATE_SOURCE_REDACTED_DERIVATIVE

## Scope

This proposal concerns how a system should represent conversational claims without
confusing what was said, what was meant, whether the claim is supported, where it came
from, and whether intent can be established. It does not propose a general lie detector.
A contradiction can trigger review; by itself it does not prove deliberate deception.
Style, fluency, unusualness, and refusal to answer are not proof of truth or intent.

## Candidate method

Keep four questions separate:

| Axis | Review question | Safe default |
|---|---|---|
| Speech act | Serious report, joke, quotation, fiction, role-play, or unclear? | Preserve multiple readings when needed |
| Claim status | Supported, contradicted by evidence, reported only, or unknown? | State only the supported status |
| Source chain | Firsthand, relayed, or independently corroborated? | Do not count repeated relay as independent sources |
| Intent | Is there independent evidence of an intent to mislead? | Usually unresolved |

For consequential claims, review conversational context, seek primary evidence where
available, and ask a short neutral question only when the answer could change the
interpretation or action. Do not ask a leading question that assumes the allegation
occurred. Stop when new questions add no evidence or cause disproportionate burden.

For memory, keep attribution, context, evidence class, alternatives, uncertainty and
corrections together. A system's own earlier note is not independent confirmation.
Do not create lasting identity labels such as “liar” from conversational patterns.

## Candidate evaluation plan

Before any study, freeze hypotheses, evaluation cases and stop criteria. Compare the
proposal with simple baselines, including “reported but unverified.” Evaluate unsupported
attribution, false accusations, abstention quality, clarification value, user burden,
source preservation and correction handling. Use synthetic authored cases first.
Success on synthetic cases would not establish reliable inference about real people.
Any real-person study would require separate authorization, privacy safeguards and an
approved ethical scope.

## Evidence and limits

This is a study proposal, not a completed experiment. No participant data were collected,
no filter was deployed or benchmarked, and no performance result is claimed. Public
research cited by the source proposal is not independently rechecked in this transfer.

An applied interpersonal vignette and all identifying details were omitted from this
public derivative. The source document remains in the private repository unchanged.
