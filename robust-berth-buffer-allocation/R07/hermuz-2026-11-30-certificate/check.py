import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import CORPUS, run
from reference import ideal, simulate

order = {e:i for i,e in enumerate(("arrival","completion","entry","release","start"))}
def normalize(trace):
    return sorted(trace, key=lambda row: (row[0], order[row[1]], row[2]))

checks = events = 0
for name, a, p, opening in CORPUS:
    starts, completions, entries, threshold = ideal(a,p,opening)
    for k in sorted({0, max(0,threshold-1), threshold, threshold+1}):
        actual = normalize(run(a,p,opening,k))
        ref_s, ref_c, ref_b, ref_e = simulate(a,p,opening,k)
        expected = normalize([(t,event,i) for event, times in
            zip(("arrival","start","completion","release","entry"), (a,ref_s,ref_c,ref_b,ref_e))
            for i,t in enumerate(times,1)])
        assert len(actual) == len(expected)
        for observed, reference in zip(actual, expected):
            if observed != reference:
                raise SystemExit(f'FIRST DIVERGENCE {name=} {k=} {observed=} {reference=}')
        observed_by_type = {
            event: tuple(t for _,t in sorted((i,t) for t,e,i in actual if e == event))
            for event in ("start","completion","entry","release")}
        assert (observed_by_type["completion"] == completions) == (k >= threshold)
        if k >= threshold:
            assert observed_by_type["start"] == starts and observed_by_type["entry"] == entries
        blocked = sum(b>c for b,c in zip(observed_by_type["release"], observed_by_type["completion"]))
        checks += 1
        events += len(actual)
        print(f'{name} K*={threshold} K={k} blocked={blocked} trace={actual}')
print(f'cases={len(CORPUS)} checks={checks} events={events} first_divergence=NONE')
