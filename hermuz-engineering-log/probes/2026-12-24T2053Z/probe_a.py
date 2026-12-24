import sys
sys.path.insert(0, sys.argv[1]); sys.argv=[sys.argv[0]]
import measure as M, run_e9 as R
raw=(R.REPO/R.TABLE).read_bytes(); print("blob ok", R.git_blob(raw)==M.TABLE_BLOB)
t=raw.decode()
sec=t.split("## 1.")[1].split("## 2.")[0]
lines=[l for l in sec.splitlines() if l.startswith("| ")]
print("header:", lines[0][:200])
from collections import Counter
print("cell counts:", Counter(len(l.strip().strip("|").split(" | ")) for l in lines[1:]))
print("non-'| ' lines starting with |:", [l[:60] for l in sec.splitlines() if l.startswith("|") and not l.startswith("| ")][:5])
kept=M.sample(t); print("kept", len(kept))
for l in lines[1:]:
    c=[x.strip() for x in l.strip().strip("|").split(" | ")]
    k=(c[0],c[4]) in kept
    print("KEEP" if k else "drop", c[0][:45], "|", c[3][:25], "|", c[4][:40])
print("count '## 1.':", t.count("## 1."), " '## 2.':", t.count("## 2."))
