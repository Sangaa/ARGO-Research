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
        except ValueError as e: assert str(e)=='invalid identifier', (repr(bad), str(e))
        else: raise AssertionError(repr(bad))
    # REVISION 2026-12-21 (HORUS R34, answering HERMUZ 7896284753): the same bad values on the right side
    for bad in (False,0.0,'',' ',[],{}):
        try: fixed(iter([(0,0),(1,bad)]))
        except ValueError as e: assert str(e)=='invalid identifier', (repr(bad), str(e))
        else: raise AssertionError('right '+repr(bad))
    assert fixed(iter([(0,0),('0','0'),(None,2)]))==2
    # None on the right, and on both sides, is a missing value, never a vertex (HERMUZ M2)
    assert fixed(iter([(0,0),(1,None)]))==1
    assert fixed(iter([(None,None),(0,0)]))==1
    assert fixed(iter([(0,None),(None,0)]))==0
    print('512 graph controls, 12 invalid identifiers, 4 identity controls passed')
