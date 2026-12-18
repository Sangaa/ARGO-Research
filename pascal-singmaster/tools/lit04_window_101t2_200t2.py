"""Does OUR swept data conflict with He's claimed n < 101 t^2?

If He's constant is too small, a solution sits in 101t^2 < n < 200t^2 -- a window
entirely inside the range LIT_02's certificate already swept. This re-measures that
window directly rather than quoting the earlier run.

Reuses the lane's own factored exact test. Not a check of He's proof, which nobody
in this house has read: only whether our data can refute his constant.
"""
import sys, importlib.util
spec = importlib.util.spec_from_file_location("l2", sys.argv[1])
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

print("t    window 101t^2 < n < 200t^2        n tested   exact tests   solutions in window")
tot_sol = tot_tests = 0
for t in range(2, 21):
    lo, hi = 101*t*t, 200*t*t
    sols, tests = [], 0
    for n in range(lo+1, hi):
        # canonical position: 1 <= k, k+2t <= n, k <= (n-2t)/2
        kmax = (n - 2*t)//2
        if kmax < 1: continue
        # binary search on sign of g, the lane's own candidate selection
        a, b = 1, kmax
        while a < b:
            mid = (a+b)//2
            if m.g(n, mid, t) > 0: a = mid+1
            else: b = mid
        for k in {max(1,a-1), a, min(kmax,a+1)}:
            if k < 1 or k > kmax: continue
            tests += 1
            if m.equal_exact(n, k, t):
                sols.append((n,k))
    tot_sol += len(sols); tot_tests += tests
    print("%-4d %-33s %-10d %-13d %s" % (t, "%d < n < %d" % (lo,hi), hi-lo-1, tests,
                                         sols if sols else 0))
print()
print("TOTAL exact tests %d, solutions in any window: %d" % (tot_tests, tot_sol))
print("VERDICT=%s" % ("NO_CONFLICT -- our data cannot refute He's constant" if tot_sol==0
                      else "CONFLICT -- a solution sits above 101t^2"))
