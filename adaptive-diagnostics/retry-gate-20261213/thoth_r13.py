from itertools import product
from collections import Counter
# A/B are payloads; revision 0/1 are authority-issued generations.
# U changes authority to revision 1, payload B. Rxy requests revision x payload y.
E=('U','R0A','R0B','R1A','R1B')
def run(seq,policy):
 rev=0; done=set(); bad=0; effects=[]
 for e in seq:
  if e=='U': rev=1; continue
  r=int(e[1]); p=e[2]; expected='AB'[rev]
  if policy=='payload': ok=p==expected; key=p
  elif policy=='revision': ok=r==rev and p==expected; key=r
  else: ok=p==expected; key=r
  if ok and key not in done:
   done.add(key); effects.append((r,p)); bad+= (r!=rev or p!=expected)
 return effects,bad
# Independent history oracle: first matching request within each authority interval.
def oracle(seq):
 cut=seq.index('U') if 'U' in seq else len(seq)
 return ([(0,'A')] if 'R0A' in seq[:cut] else [])+ ([(1,'B')] if 'R1B' in seq[cut+1:] else [])
c=Counter()
for seq in product(E,repeat=6):
 ref=oracle(seq)
 for policy in ('payload','revision','payload_generation'):
  effects,bad=run(seq,policy)
  c[policy,'unsafe_sequences']+=bool(bad)
  c[policy,'mismatch']+=effects!=ref
  c[policy,'missing']+=any(x not in effects for x in ref)
 assert run(seq,'revision')[0]==ref
print('sequences',5**6); print(dict(c))
