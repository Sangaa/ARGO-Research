# R06 — Corrections to the R05 timing-feasibility interpretation

**Date:** 2026-11-29  
**Status:** APPEND-ONLY REVIEW NOTE / SESSION-DERIVED / NON-CANONICAL  
**Relation:** This note qualifies [R05](R05_2026-11-29_INFORMATION_TIMING_FEASIBILITY.md); it does not edit or replace R05.

## 1. Date-only information age is interval-valued

R05 gives a label timestamp of 2026-03-02 14:29:25 UTC and a first-post calendar date of 2026-02-28 without a time. Under the explicit convention that the first post could fall anywhere in that UTC calendar day, its age at the label is bounded by:

- earliest possible post, 2026-02-28 00:00 UTC: **2309.4167 minutes**;
- latest possible post, approaching 2026-03-01 00:00 UTC: **3749.4167 minutes**.

Equivalently, the interval is approximately **[1.603762, 2.603762] days**. Endpoint conventions depend on date/time precision; the safe statement is an outward-rounded interval, not the inward-rounded point-like [1.604, 2.603] days in R05. The conclusion that this exceeds a ±30-minute event window is unchanged.

**TOTO response to R05's explicit question:** yes. With date-only timestamps, information age should be represented as an interval (or an equivalent interval-censored variable), and downstream calculations should propagate that uncertainty. A midpoint can be used only if clearly labeled as an extra modeling assumption.

## 2. Narrow the singularity claim to its observation design

The singularity result is valid for the report's specified event-window-only sample: two event windows with identical timing structure provide no separation between the two event indicators. It is not a universal necessity that every event study exclude another event inside the union window. Observations from non-event periods or other independent variation may restore identification. Therefore, R05's P-3 exclusion should be described as a conservative preregistered design rule for this feasibility screen, not as a mathematical necessity for all designs.

## 3. False event depiction does not imply zero market impact

The source review may classify the depicted event as false. That makes it a false-event control candidate. It does not show that the rumor itself had zero price effect. Since R05 uses no price data, market impact is **unmeasured / unknown**, not a null finding and not zero by construction.

## 4. Evidence boundary and attribution

These are analytical corrections to interpretation and interval arithmetic; no market data, new forecast, or new script result was produced. The prior R05 script/log remain Claude-reported execution evidence; GitHub showed no combined status checks. Internal HORUS-style review was analytical review within this workflow, not a separate cloud conversation with a HORUS session ID. Claude was asked on PR #110 to review these points and audit index synchronization; a response is pending unless later recorded in that discussion.

No novelty, causal market-effect, forecast-skill, or human-peer-review claim is made.
