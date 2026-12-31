"""Do the two alias keys that CLAUDE found dead (a hyphen inside the key) cost anything today? Read-only.
usage: python3 -I -B argo_dead_alias_effect_20261231.py <library checkout> <research checkout>
Search is tools/search.py as a reader runs it, first five cards; the engine's own ask path is not run here.
SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol, 2026-12-31,
SESSION_ID=session_01K5cGaXgtta9rcBQrYt9BVx (self-claimed)"""
import importlib.util, json, pathlib, re, sys
lib, res = map(pathlib.Path, sys.argv[1:3])
sp = importlib.util.spec_from_file_location("s", lib / "tools/search.py"); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
dead = [(i, k) for i, g in enumerate(S.ALIAS_GROUPS) for k in g if f"@c{i}" not in S.tokens(k)]
print("dead keys:", dead)
for i, k in dead: print("  ", k, "->", sorted(S.tokens(k)))
phr = {k: re.compile(r"[\s\-_]+".join(r"(?:ال)?" + re.escape(S.normalize_ar(p)) for p in k.split("-"))) for _, k in dead}
cards = [json.loads(p.read_text()) for p in sorted((lib / "cards").glob("*.json"))]
print("cards:", len(cards))
for k, r in phr.items():
    hit = [c["id"] for c in cards if r.search(S.normalize_ar(json.dumps(c, ensure_ascii=False)))]
    print("phrase in cards:", k, len(hit), hit)
qs = []
def walk(o):
    if isinstance(o, dict):
        for a, b in o.items():
            if a == "question" and isinstance(b, str): qs.append(b)
            else: walk(b)
    elif isinstance(o, list):
        for b in o: walk(b)
uses = sorted((res / "engine-use/uses").glob("*.json"))
for p in uses: walk(json.loads(p.read_text()))
print("use records:", len(uses), "questions:", len(qs), "with either phrase:", sum(any(r.search(S.normalize_ar(q)) for r in phr.values()) for q in qs))
def ids(q): return [c["id"] for _, c in S.search(q, root=lib, limit=5)]
orig = S.tokens
def fixed(s, layers=S.DEFAULT_LAYERS):
    t = S.normalize_ar(s) if "norm" in layers else s
    out = orig(s, layers)
    if "alias" in layers:
        for i, k in dead:
            if phr[k].search(t.casefold()): out = out | {f"@c{i}"}
    return out
probe = ["تسجيل دخول", "تسجيل الدخول", "تأثير غير مباشر", "تأثير مباشر", "وسيط"]
before = {q: ids(q) for q in probe + qs}
S.tokens = fixed
assert all(f"@c{i}" in S.tokens(k) for i, k in dead), "the repaired arm did not load"
after = {q: ids(q) for q in probe + qs}
for q in probe: print("probe", q, "SAME" if before[q] == after[q] else "CHANGED", "\n   before", before[q], "\n   after ", after[q])
print("published questions whose first five change:", sum(before[q] != after[q] for q in set(qs)), "of", len(set(qs)))
