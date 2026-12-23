R=/home/claude/argo-research; MUT=$1
T=$(mktemp -d); for l in experience-r05 experience-r05-receipt-delta experience-r05-auto-select experience-r05-t2-select; do cp -r $R/$l/. $T/; done
if [ "$MUT" = 1 ]; then python3 - $T/library_search_receipt.py <<'PY'
import sys;p=sys.argv[1];s=open(p).read();o='"\\n".join(sorted(ids))';assert s.count(o)==1;open(p,'w').write(s.replace(o,'"\\n".join(ids)'))
PY
fi
rm -rf $T/__pycache__; (cd $T && python3 -B -m unittest discover 2>&1 | tail -1); rm -rf $T
