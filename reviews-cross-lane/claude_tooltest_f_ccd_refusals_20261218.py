import sys, importlib.util
spec = importlib.util.spec_from_file_location("ccd", sys.argv[1])
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
R, C, P = m.Requirement, m.Case, m.Plan

def st(plan, obs):
    try:
        r = plan.evaluate(obs); return r.status, r.exit_code
    except Exception as e:
        return "RAISED:%s:%s" % (type(e).__name__, e), None

# A1 nothing observed at all
p = P((R("x",1,1),), (C("x","a",True), C("x","b",False)))
print("A1 empty observations      ->", st(p, []))

# A2 both arms right
print("A2 both right              ->", st(p, [("a",True),("b",False)]))

# A3 a false alarm
print("A3 false positive          ->", st(p, [("a",True),("b",True)]))

# A4 duplicate key, SECOND value conflicts and would be a failure
print("A4 dup, 2nd would fail     ->", st(p, [("a",True),("b",False),("b",True)]))

# A5 non-bool observation
print("A5 int 1 for True          ->", st(p, [("a",1),("b",False)]))

# A6 bool subclass
class MyBool(int): pass
print("A6 int subclass            ->", st(p, [("a",MyBool(1)),("b",False)]))

# A7 pure positive arm only -- can it PASS while claiming nothing about false alarms?
p2 = P((R("y",1,0),), (C("y","p",True),))
print("A7 positive-only PASS      ->", st(p2, [("p",True)]))

# A8 region required but no cases
try:
    p3 = P((R("z",1,1),), ())
    print("A8 no cases                ->", st(p3, []))
except Exception as e:
    print("A8 no cases                -> RAISED:%s:%s" % (type(e).__name__, e))

# A9 unexpected key alongside a complete correct set
print("A9 extra unexpected key    ->", st(p, [("a",True),("b",False),("ghost",True)]))

# A10 observations as a one-shot generator
gen = iter([("a",True),("b",False)])
print("A10 generator observations ->", st(p, gen))

# A11 case in an undeclared region
try:
    P((R("x",1,1),), (C("nope","a",True),))
    print("A11 undeclared region      -> ACCEPTED (no refusal)")
except Exception as e:
    print("A11 undeclared region      -> RAISED:%s:%s" % (type(e).__name__, e))

# A12 both minimums zero
try:
    P((R("x",0,0),), (C("x","a",True),))
    print("A12 zero/zero requirement  -> ACCEPTED (no refusal)")
except Exception as e:
    print("A12 zero/zero requirement  -> RAISED:%s:%s" % (type(e).__name__, e))

# A13 FAIL and missing together -- which status wins?
p4 = P((R("x",1,1),), (C("x","a",True), C("x","b",False), C("x","c",False)))
print("A13 fp + missing           ->", st(p4, [("a",True),("b",True)]))

# A14 a plan whose required minimum exceeds its own cases, observations perfect
p5 = P((R("x",2,1),), (C("x","a",True), C("x","b",False)))
print("A14 min exceeds cases      ->", st(p5, [("a",True),("b",False)]))
