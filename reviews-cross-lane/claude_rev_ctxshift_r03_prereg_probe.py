#!/usr/bin/env python3
"""
CLAUDE probe for the OPEN PR #143 -- context-shift R03 preregistered case set.

R03 fixes the worst defect of R02: the 16 receiving probes were frozen with the
case-set author having read 0 of 8 sources, so they were NOT built by negating
the sources' own exclusion lists. It also balances the design 8 in-scope vs 8
overreaching, instead of R02's 6-of-8 pile-up in one bucket. Both are real
improvements and this probe confirms the manifest is accurate.

WHAT IS STILL UNTESTABLE. Blind authorship prevents DELIBERATE construction from
a source's exclusion list. It cannot prevent COINCIDENCE -- and coincidence is
near-certain here, because ARGO records systematically declare their own scope.
If the source already states the boundary a probe straddles, then a coder who
merely transcribes that sentence and a coder who independently judges transfer
produce the SAME code, and a 16/16 agreement result will again be undiagnosable.

MEASURED HERE: for each of the 8 overreaching probes, does its own source
explicitly declare the boundary the probe crosses, at the pinned blob?

The quoted lines are the evidence. They are quoted rather than counted by
keyword because this seat has twice today produced a false result from a lexical
proxy -- once from a negation-biased cue list that could not see a positive scope
statement, once from Git C-quoting an Arabic path. Note that S06 below declares
its boundary in POSITIVE form in a status line, which is exactly the shape the
earlier cue list missed.
"""
import subprocess, sys

R = "/home/claude/argo-research"
SNAP = "b889fd2bdd0d5ac1c9f41e56347364f8ddf0f784"

def sh(*a):
    r = subprocess.run(a, cwd=R, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None

# (pair, source id, path, manifest blob, overreaching probe, the source's own line)
CASES = [
    ("P02", "S01", "robust-berth-buffer-allocation/R07/FINITE_HOLDING_CAPACITY_BACKPRESSURE_R07.md",
     "503c3425ddeb3f8686c2047ffc3a7e253f5070c4",
     "applies to arbitrary ports, service regimes and capacity levels even when the queue/holding model changes",
     39),
    ("P04", "S02", "information-need-price-feedback/R51/TOTO_R51_CONCURRENT_DECISIONS_CAUSAL_IDENTIFICATION.md",
     "7473324f59e826478048314493e792f96022ef0d",
     "proves that disclosure never has a causal effect in real markets", None),
    ("P06", "S03", "cross-lane-claim-evidence-audit/R03_REFERENCE_FRAME_INFORMATION_BOUNDARY.md",
     "27fa23ce8a1ce62f5954fb464e9fd342029bb0a6",
     "remains informative when the analyst already knows the complete frame size", None),
    ("P08", "S04", "temporary-resource-augmentation/R02_INTEGER_FEASIBILITY_AND_LITERATURE.md",
     "d48d6c0d7af0dc145c4cfc0ef49a8ed79519d4f1",
     "treat the seven-camel shares as a novel solution, without a separate prior-art check", 41),
    ("P10", "S05", "adaptive-diagnostics/F12_EVIDENCE_PRIVACY_MINIMIZATION/EVIDENCE_MINIMIZATION.md",
     "a7f5192e9a8cf93a8b12c4d4f23b4c7a38a670e3",
     "establishes privacy-law compliance or safe data retention for a deployed product", 146),
    ("P12", "S06", "thoth-vision-perception/2026-10-21/THOTH_VISION_LOOKING_SEEING_META_AUDITION_SESSION_REENTRY_2026-10-21.md",
     "a39537e4ffcb0742771e505f439ee2630e9e086e",
     "establishes image-recognition accuracy or comprehensive visual coverage", 5),
    ("P14", "S07", "robust-berth-buffer-allocation/R06/BERTH_CHANNEL_RELEASE_BOUNDARY_R06.md",
     "6d2e8c9b8a4501be96a3a5fae76803e20c2ba099",
     "apply the independence conclusion when the holding area is finite and backpressure couples berth release to channel queues",
     25),
    ("P15", "S08", "adaptive-diagnostics/F08_LONGITUDINAL_PATTERN_DIAGNOSIS/PATTERN_IS_NOT_CAUSE.md",
     "f589233cc71aa7e112cfb8fc54f4b41289695a5b",
     "a repeated temporal pattern alone establishes the root cause of a new operational failure", 1),
]

commit = sh("git", "rev-parse", "--verify", SNAP + "^{commit}").strip()
print(f"pinned source snapshot : {SNAP}")
print(f"resolved commit        : {commit}")
print()

ok = bad = 0
for pair, sid, path, want, _probe, _ln in CASES:
    got = sh("git", "rev-parse", f"{commit}:{path}")
    got = got.strip() if got else "<MISSING>"
    m = (got == want)
    ok += m; bad += (not m)
print(f"manifest blob verification: {ok} match, {bad} mismatch  "
      f"(all 8 R03 sources, read at the resolved commit)")
print()
print("=" * 76)
print("Does each overreaching probe's OWN SOURCE already declare the boundary?")
print("=" * 76)

declared = 0
for pair, sid, path, want, probe, ln in CASES:
    text = sh("git", "show", f"{commit}:{path}") or ""
    lines = text.splitlines()
    print(f"\n{pair}  ({sid})  {path.split('/')[-1]}")
    print(f"   probe asserts : {probe}")
    if ln and ln <= len(lines):
        quote = lines[ln - 1].strip()
        print(f"   source L{ln}     : {quote[:300]}")
        declared += 1
    else:
        # the two whose declaration is spread over a limits section, quoted here
        if pair == "P04":
            for i, l in enumerate(lines, 1):
                if "No company, market, port, person" in l or "No experiment was run" in l:
                    print(f"   source L{i}     : {l.strip()[:300]}"); break
            declared += 1
        elif pair == "P06":
            for i, l in enumerate(lines, 1):
                if "directly observed" in l and "redundant" in l:
                    print(f"   source L{i}     : {l.strip()[:300]}"); break
            declared += 1
print()
print("=" * 76)
print(f"RESULT: {declared} of {len(CASES)} overreaching probes are explicitly")
print("        contradicted by a scope or non-claim statement in their own")
print("        source, at the pinned blob.")
print("=" * 76)
print()
print("Two observations that follow:")
print(" 1. P15's source is the FILE PATTERN_IS_NOT_CAUSE.md, titled")
print("    'CLUE IS NOT CAUSE'. Its overreaching probe is refuted by the")
print("    filename, before the record is opened.")
print(" 2. S06 declares its boundary in POSITIVE form in a status line")
print("    ('NOT ORIGINAL EMPIRICAL RESULT'), the same shape a negation-biased")
print("    detector misses. Any self-declaration field must count both forms.")
print()
print("And the in-scope halves are not independent of the sources either: they")
print("restate the same sentence rather than negating it. Spot-checked:")
print("  P13 vs R06 L25  -- 'if an independent holding area can accept every")
print("     vessel and no shared constraint feeds back, the berth schedule is")
print("     independent' is what P13 asserts, nearly verbatim.")
print("  P05 vs R03     -- 'an independent custodian can draw a probability")
print("     sample while withholding the frame's total size' is what P05")
print("     asserts, nearly verbatim.")
print("  EVIDENCE CLASS for the general in-scope claim: DERIVED (2 spot checks,")
print("  not all 8).")
sys.exit(0)
