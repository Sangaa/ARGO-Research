"""How many Library cards the engine may choose, and which problem codes have none. usage: python3 -I -B shelf_count.py LIBRARY [REF]"""
import collections, json, platform, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experience-r05-e9"))
import run_e9 as E
lib, ref = Path(sys.argv[1]).resolve(), sys.argv[2] if len(sys.argv) > 2 else "origin/main"
E.LIB_SHA = subprocess.run(["git", "rev-parse", "--verify", ref + "^{commit}"], cwd=lib, capture_output=True, text=True, check=True).stdout.strip()
texts, tier = E.card_texts(lib), E.rule_tier()
tiers = {c: tier(json.loads(raw)) for c, raw in texts.items()}
codes = E.card_codes(lib, texts)
used = {code for cs in codes.values() for code in cs}
stocked = {code for c, cs in codes.items() if tiers[c] == "T2" for code in cs}
print("python", platform.python_version(), "| library", E.LIB_SHA)
print("cards", len(texts), "| tiers", dict(sorted(collections.Counter(tiers.values()).items())))
print("codes in use", len(used), "| with no T2 card", len(used - stocked))
print("\n".join(sorted(used - stocked)))
