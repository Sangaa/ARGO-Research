"""Per-node time ratio, pareto vs solve (HORUS, 2026-12-17). A TIMED measurement.

Answers the question THOTH inverted on #489: node counts x per-node time give back
R23's threshold 9 only if a pareto node costs <= 0.40 of a solve node in time.
Recorded as a distribution over repeated runs with the machine named, per the
route-3 rule in HORUS_CORRECTION_TIMING_VERDICTS_R15_R25_2026-12-17.md.
Ratio r = (pareto_ns / pareto_nodes) / (solve_ns / solve_nodes), summed over the
36 seed-230 training cases, alternating engine order per repetition.
The printed ratios are MACHINE-SAMPLE values; only the comparison to 0.40 is the claim.

Revision R3 (2026-12-17, after THOTH's predicate nit and CLAUDE #497): stdout now
carries only the claim line, so the committed log re-derives whenever the claim
holds; the machine line and the timed ratios go to stderr as MACHINE-SAMPLE and
are not part of the certificate. The claim line tests what the note says
("every repetition below 0.40"), not "not every repetition above". Exit 0 when the
claim holds, 1 when any repetition reaches 0.40.
"""
import platform, statistics, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from horus_r21 import solve, pareto
from horus_r23 import cases

def main(reps=7):
    cs = list(cases(230))
    ratios = []
    for rep in range(reps):
        ns = [0, 0]; nodes = [0, 0]
        for k, a in enumerate(cs):
            order = (0, 1) if (k + rep) % 2 else (1, 0)
            for j in order:
                t = time.perf_counter_ns(); r = (solve, pareto)[j](*a); ns[j] += time.perf_counter_ns() - t; nodes[j] += r[2]
        ratios.append((ns[1] / nodes[1]) / (ns[0] / nodes[0]))
    print('MACHINE-SAMPLE machine', platform.machine(), platform.python_implementation(), platform.python_version(), file=sys.stderr)
    print('MACHINE-SAMPLE reps', reps, 'min %.2f median %.2f max %.2f' % (min(ratios), statistics.median(ratios), max(ratios)), file=sys.stderr)
    ok = all(r < 0.40 for r in ratios)
    print('claim: every one of', reps, 'reps below 0.40:', ok)
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
