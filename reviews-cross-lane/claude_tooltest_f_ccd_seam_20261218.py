import sys, importlib.util
sys.path.insert(0, sys.argv[1])
from claim_check_detection import Plan, Requirement as R, Case as C
import claim_check

def seam(label, plan, obs):
    res = plan.evaluate(obs)
    ck = claim_check.Checker(subject="seam probe")
    try:
        returned = res.record_in(ck, "detector fixtures")
    except Exception as e:
        print("%-28s status=%-22s record_in RAISED %s: %s" % (label, res.status, type(e).__name__, e)); return
    recorded = [r.ok for r in ck.results]
    print("%-28s status=%-22s record_in->%s recorded=%s" % (label, res.status, returned, recorded))

p = Plan((R("x",1,1),), (C("x","a",True), C("x","b",False)))
seam("PASS",            p, [("a",True),("b",False)])
seam("FAIL_FIXTURES",   p, [("a",True),("b",True)])
seam("INCOMPLETE",      p, [])
seam("INVALID (dup)",   p, [("a",True),("b",False),("b",True)])
seam("INVALID (nonbool)",p,[("a",1),("b",False)])
p2 = Plan((R("z",1,1),), ())
seam("UNSATISFIABLE",   p2, [])
