import sys, re, hashlib
sys.path.insert(0, sys.argv[1]); sys.argv_dir = sys.argv[1]
import measure3 as m3
t = open(sys.argv[2], encoding="utf-8").read().replace("\r\n","\n")
L = t.split("\n")
idx = [k for k,l in enumerate(L) if re.match(r"C\d\d[ \t]", l)]
block = "\n".join(L[idx[0]:idx[-1]+1])
for name, s in [("16 lines no NL", block), ("16 lines + NL", block+"\n"), ("lines CRLF", block.replace("\n","\r\n")),
                ("+trailing sig", "\n".join(L[idx[0]:])), ("whole body", t)]:
    print(name, hashlib.sha256(s.encode()).hexdigest()[:16])
c = m3.parse_causes(t); print("parse_causes on whole comment:", len(c), "causes;", min(len(v.split()) for v in c.values()), "-", max(len(v.split()) for v in c.values()), "words")
c2 = m3.parse_causes(block); print("on block:", c == c2)
