import ctypes as ct
from types import SimpleNamespace
fi=ct.CDLL('libmpfi.so.0')
fr=ct.CDLL('libmpfr.so.6')
class Real(ct.Structure):
    _fields_=[('precision',ct.c_long),('sign',ct.c_int),('exponent',ct.c_long),('limbs',ct.c_void_p)]
class Interval(ct.Structure):
    _fields_=[('left',Real),('right',Real)]
for lib,name,args in [(fi,'mpfi_init2',[ct.POINTER(Interval),ct.c_long]),(fi,'mpfi_clear',[ct.POINTER(Interval)]),
                      (fi,'mpfi_set_str',[ct.POINTER(Interval),ct.c_char_p,ct.c_int]),
                      (fr,'mpfr_get_d',[ct.POINTER(Real),ct.c_int])]:
    f=getattr(lib,name); f.argtypes=args
fr.mpfr_get_d.restype=ct.c_double
class I:
    def __init__(self,x=None):
        self.raw=Interval()
        self.ptr=ct.byref(self.raw)
        fi.mpfi_init2(self.ptr,128)
        if x is not None:
            assert fi.mpfi_set_str(self.ptr,str(x).encode(),10)==0
    def __del__(self): fi.mpfi_clear(self.ptr)
    def op(self,name,*args):
        out=I()
        args=[a if isinstance(a,I) else I(a) for a in args]
        getattr(fi,'mpfi_'+name)(out.ptr,self.ptr,*(a.ptr for a in args))
        return out
    def __add__(s,t): return s.op('add',t)
    __radd__=__add__
    def __sub__(s,t): return s.op('sub',t)
    def __rsub__(s,t): return I(t)-s
    def __mul__(s,t): return s.op('mul',t)
    __rmul__=__mul__
    def __truediv__(s,t): return s.op('div',t)
    def __rtruediv__(s,t): return I(t)/s
    def __neg__(s): return s.op('neg')
    def __pow__(s,k):
        result=I(1)
        for _ in range(k): result=result*s
        return result
    def bounds(s):
        return (fr.mpfr_get_d(ct.byref(s.raw.left),3),fr.mpfr_get_d(ct.byref(s.raw.right),2))
def unary(name):
    return lambda x: (x if isinstance(x,I) else I(x)).op(name)
pi=I()
fi.mpfi_const_pi(pi.ptr)
v=SimpleNamespace(pi=pi,mpf=I,**{k:unary(k) for k in ('exp','sqrt','log','cos')})
from collections import Counter
L,N=14,16
g=v.sqrt(3)
T=v.log(2+g)/2
# Enumerate the two coordinate pairs; combine exact multiplicities.
pairs=[(a,c,a*a+c*c+a*c) for a in range(-L,L+1) for c in range(-L,L+1)]
counts=Counter((u+w,a*b+c*(b+d)) for a,c,u in pairs for b,d,w in pairs)
assert sum(counts.values())==(2*L+1)**4
q=v.mpf(0)
for j in range(N):
    t=v.exp(2*T*j/N)
    h=(t+1/t)/2
    k=g*(t-1/t)/2
    # Pair B with -B via negating (b,d); halve nonzero B work.
    total=v.mpf(0)
    for (A,B),m in counts.items():
        if B<0: continue
        if B==0: total += m*v.exp(-A*h)
        else:
            assert counts[(A,-B)]==m
            total += m*(v.exp(-A*h-B*k)+v.exp(-A*h+B*k))
    q+=total*v.cos(2*v.pi*j/N)/N
c=v.mpf('0.1339')
E=4*v.exp(-c*L*L)/(L*c)*(1+v.sqrt(v.pi/c))**3
y=v.pi/8
M=(1+v.sqrt(v.pi/(c*v.cos(2*y))))**4
a=v.exp(-2*v.pi*y/T)
alias=M*(a**(N-1)+a**(N+1))/(1-a**N)
margin=q-E-alias
for key,x in [('q',q),('tail',E),('alias',alias),('margin',margin)]:
    print(key,*x.bounds())
assert (margin-v.mpf('0.000068140')).bounds()[0] > 0
print('PASS: rigorous MPFI lower margin > 0.000066')
