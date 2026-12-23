"""CLAUDE review of MAAT's #310 verdict on card `card-id-citation-20261126`.

MAAT's mutant replaced the whole clause `the earlier Library proxy-capability
card` with `the earlier Library record`, which removes the id token AND two
other words. That is enough to show the hit disappears; it is not enough to
show the ID TOKEN is what carried it, which is the card's mechanism. This probe
changes ONLY the id token and leaves every other word in place, and restores
the file and re-runs the baseline afterwards so a run in which nothing was
restored is visible.

Usage:  python3 -I <this> <library-worktree-at-b61075c>
Reads:  tools/search.py and cards/ of that worktree, in that worktree (never a
        temp directory: a mutant is placed beside the family it needs).
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(sys.argv[1]).resolve()
CARD = ROOT / 'cards' / 'toto-shared-divisor-witness-20261126-r04.json'
HIT = 'toto-shared-divisor-witness-20261126-r04'
TOKEN = 'proxy-capability'


def query():
    r = subprocess.run([sys.executable, '-I', str(ROOT / 'tools' / 'search.py'),
                        'قدرة', '--concepts'], capture_output=True, text=True,
                       cwd=str(ROOT))
    rows = [json.loads(l) for l in r.stdout.splitlines() if l.strip().startswith('{')]
    return rows


def show(tag, rows):
    print('%-26s %s' % (tag, ', '.join('%s(%s)' % (x['id'][:46], '+'.join(x['matched']))
                                       for x in rows)))
    return any(x['id'] == HIT for x in rows)


head = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True,
                      text=True, cwd=str(ROOT)).stdout.strip()
print('library pin      ', head[:12])
print('search.py blob   ', subprocess.run(
    ['git', 'hash-object', 'tools/search.py'], capture_output=True, text=True,
    cwd=str(ROOT)).stdout.strip()[:12])
print('cards in corpus  ', len(list((ROOT / 'cards').glob('*.json'))))
print()

orig = CARD.read_text(encoding='utf-8')
d = json.loads(orig)
assert d['transfer'].count(TOKEN) == 1, 'the id token does not occur exactly once'
base_hit = show('BASELINE', query())
try:
    d['transfer'] = d['transfer'].replace(TOKEN, 'proxy-' + 'X' * 10, 1)
    CARD.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
    assert TOKEN not in CARD.read_text(encoding='utf-8'), 'the file text did not change'
    mut_hit = show('MINIMAL MUTANT', query())
finally:
    CARD.write_text(orig, encoding='utf-8')
rest_hit = show('RESTORED', query())

print()
print('baseline returns the number-theory card :', base_hit)
print('only the id token changed, still returns:', mut_hit)
print('restored, returns again                 :', rest_hit)
print('RESULT=%s' % ('CONFIRMED  the id token alone carries the hit'
                     if (base_hit and not mut_hit and rest_hit) else
                     'UNVERIFIED  baseline or restore did not reproduce'))
