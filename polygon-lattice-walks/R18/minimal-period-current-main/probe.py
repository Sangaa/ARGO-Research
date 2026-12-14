"""Bound the first Fourier coefficient for the frozen R16 lattice sum.

The certificate uses the R16 integer forms A,B and a 12-point centered
Fourier grid. mpmath.iv supplies outward interval arithmetic. The --mutate-
drop-center negative control removes the central grid term and must fail.
"""
from collections import Counter
from itertools import product
import sys
import mpmath
from mpmath import iv

SOURCE_MAIN = "ddd013cf62f2fb438a9c3b1199058936d057c866"
R16_BLOB = "4ba4161b4c343e102a9346746dddec13b5a9141a"
MUTATE = sys.argv[1:] == ["--mutate-drop-center"]
if sys.argv[1:] not in ([], ["--mutate-drop-center"]):
    print("usage: r16_minimal_period_audit.py [--mutate-drop-center]")
    raise SystemExit(2)
iv.dps = 38
L, N = 11, 12
one = iv.mpf(1)
sqrt3 = iv.sqrt(3)
T = iv.log(2 + sqrt3) / 2
counts = Counter()
for a, b, c, d in product(range(-L, L + 1), repeat=4):
    A = a*a + b*b + c*c + d*d + a*c + b*d
    B = a*b + b*c + c*d
    counts[A, B] += 1
assert sum(counts.values()) == (2*L+1)**4
q = iv.mpf(0)
for j in range(-N//2, N//2):
    r = iv.exp(2*T*j/N)
    even = (r + 1/r)/2
    odd = sqrt3*(r - 1/r)/2
    eA = {a: iv.exp(-a*even) for a, _ in counts}
    eB = {b: iv.exp(-b*odd) for _, b in counts}
    h = sum((n*eA[a]*eB[b] for (a, b), n in counts.items()), iv.mpf(0))
    if MUTATE and j == 0:
        h = iv.mpf(0)
    q += iv.cos(2*iv.pi*j/N)*h/N
c = one/4
y = iv.pi/8
tail = 4*iv.exp(-c*L**2)/(L*c)*(1+iv.sqrt(iv.pi/c))**3
ratio = iv.exp(-2*iv.pi*y/T)
alias = (1+iv.sqrt(iv.pi/(c*iv.cos(2*y))))**4*(ratio**(N-1)+ratio**(N+1))/(1-ratio**N)
margin = q-tail-alias
threshold = iv.mpf("0.000068140")
print("R16 first Fourier coefficient interval certificate")
print("source_main:", SOURCE_MAIN)
print("source_R16_blob:", R16_BLOB)
print("python:", __import__("sys").version.split()[0], "mpmath:", mpmath.__version__, "iv.dps:", iv.dps)
print("grid: centered 12-point mesh; radius:", L, "coercivity c:", c, "strip y:", y)
for label, value in (("finite_grid_q", q), ("tail_upper", tail), ("alias_upper", alias), ("Re_c1_lower", margin)):
    print(label, value)
if not (iv.exp(-T)/2 > c and margin > threshold):
    print("FALSIFIER_FIRED=True")
    print("RESULT=FAIL")
    raise SystemExit(1)
print("FALSIFIER_FIRED=False")
print("RESULT=PASS; Re(c1) >", threshold)
