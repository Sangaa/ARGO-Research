"""HORUS / ChatGPT / SESSION_ID UNKNOWN. Author test, not independent review."""
import sys
from pathlib import Path
from itertools import combinations
sys.path.insert(0,str(Path(__file__).resolve().parent))
from matching import fixed

def oracle(edges):
    return max(k for k in range(4) if any(len({a for a,b in s})==len({b for a,b in s})==k for s in combinations(edges,k)))

if __name__ == '__main__':
    universe=[(a,b) for a in range(3) for b in range(3)]
    for mask in range(512):
        edges=[e for i,e in enumerate(universe) if mask & (1<<i)]
        assert fixed(iter(edges))==oracle(edges), mask
    for bad in (False,0.0,'',' ',[],{}):
        try: fixed(iter([(0,0),(bad,1)]))
        except ValueError: pass
        else: raise AssertionError(repr(bad))
    assert fixed(iter([(0,0),('0','0'),(None,2)]))==2
    print('512 graph controls, 6 invalid identifiers, 1 identity control passed')
