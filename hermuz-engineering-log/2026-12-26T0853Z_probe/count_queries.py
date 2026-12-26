"""Every query HERMUZ quoted after `search.py` in its own records: the search.py argument and every quoted query on the same line."""
import re, sys
from pathlib import Path
rows = []
for f in sorted(Path(sys.argv[1]).glob("*.md")):
    if f.name >= "2026-12-26T0853Z": continue          # records written before this cycle only
    for n, line in enumerate(f.read_text("utf-8").splitlines(), 1):
        if 'search.py "' not in line: continue
        for q in re.findall(r'"([^"]+)"', line[line.index('search.py "'):]):
            rows.append((len(q.split()), f.name, n, q))
for r in rows: print("%2d | %s:%d | %s" % r)
w = [r[0] for r in rows]
print("queries %d, records %d, words %d to %d" % (len(rows), len({r[1] for r in rows}), min(w), max(w)))
