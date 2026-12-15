"""Typed request boundary pilot; routing is supplied, not inferred from language."""
import hashlib, importlib.util, json, sys, tempfile, zipfile
from pathlib import Path

INDEX = 'research-route-checkpoint-precision-20261127-r04'
PROTECTION = 'bind-protection-evidence-to-target-repository-20261203'
Q = 'research index broken link checkpoint timestamp precision repository-specific branch protection'
# Frozen expected composition for the pinned engine/corpus, not semantic relevance.
CLOSURE = 'author-owned-closure-through-cross-seat-reuse-20261214'
REPORTED = 'reported-run-is-not-execution-evidence-until-observed-20261129'
EXPECTED_HITS = {
    'retrieve': [INDEX, PROTECTION, CLOSURE],
    'assess': [INDEX, PROTECTION, CLOSURE],
    'exclude': [PROTECTION, CLOSURE, REPORTED],
    'misrouted_translation': [INDEX, PROTECTION, CLOSURE],
    'lost_exclusion': [INDEX, PROTECTION, CLOSURE],
    'translate': [], 'format': [], 'ambiguous': [],
    'unknown_mode': [], 'unknown_exclusion': [], 'empty_query': [],
}
# Caller-provided mode and exclusions are experimental inputs, NOT predictions.
# The oracle is separate from the route implementation.
CASES = [
    ('retrieve', 'Find research index broken link experience', 'retrieve', Q, [], 'CANDIDATES', True, INDEX, None),
    ('translate', 'Translate research index broken link', 'other', Q, [], 'NO_SEARCH', False, None, None),
    ('format', 'Format research index broken link', 'other', Q, [], 'NO_SEARCH', False, None, None),
    ('ambiguous', 'research index broken link?', 'ambiguous', Q, [], 'UNRESOLVED', False, None, None),
    ('assess', 'Does research index broken link apply to my case?', 'assess', Q, [], 'ASSESSMENT_REQUIRED', True, INDEX, None),
    ('exclude', 'Find branch protection experience, not research index broken link', 'retrieve', Q, [INDEX], 'CANDIDATES', True, PROTECTION, INDEX),
    ('unknown_mode', 'research index broken link', 'execute', Q, [], 'INVALID_REQUEST', False, None, None),
    ('unknown_exclusion', 'Find branch protection experience', 'retrieve', Q, ['missing-id'], 'INVALID_REQUEST', False, None, None),
    ('empty_query', 'Find experience', 'retrieve', '', [], 'INVALID_REQUEST', False, None, None),
    ('misrouted_translation', 'Translate research index broken link', 'retrieve', Q, [], 'CANDIDATES', True, INDEX, None),
    ('lost_exclusion', 'Find branch protection experience, not research index broken link', 'retrieve', Q, [], 'CANDIDATES', True, INDEX, None),
]

def require(ok, msg):
    if not ok: raise RuntimeError(msg)

def blob(raw): return hashlib.sha1(b'blob %d\0'%len(raw)+raw).hexdigest()

def route(mode, query, excluded, cards, lookup):
    if mode not in ('retrieve', 'assess', 'other', 'ambiguous'):
        return 'INVALID_REQUEST', []
    if mode == 'other': return 'NO_SEARCH', []
    if mode == 'ambiguous': return 'UNRESOLVED', []
    if not query.strip() or not set(excluded) <= cards:
        return 'INVALID_REQUEST', []
    hits = [k for k in lookup(query) if k not in excluded][:3]
    return ('ASSESSMENT_REQUIRED' if mode == 'assess' else 'CANDIDATES'), hits

def main(package):
    with zipfile.ZipFile(package) as z: raw=z.read('portable/library-runtime-r01.json')
    require(blob(raw)=='15362a18da2c425d3e92cda83ca51d16c5aea8d9','runtime identity')
    f={x['path']:x for x in json.loads(raw)['files']}
    engine=f['tools/search.py']; selected=f['portable/session-experience-selected-r01.json']
    require(blob(engine['source'].encode())==engine['blob']=='6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a','engine identity')
    require(blob(selected['source'].encode())==selected['blob']=='e7514c4617d4494039af87cd8a0d1c19228dfe77','corpus identity')
    with tempfile.TemporaryDirectory() as d:
        root=Path(d); (root/'cards').mkdir(); ep=root/'search.py'; ep.write_bytes(engine['source'].encode())
        cards=set()
        for c in json.loads(selected['source'])['cards']:
            b=c['source'].encode(); require(blob(b)==c['blob'],'card pin'); (root/c['path']).write_bytes(b); cards.add(json.loads(b)['id'])
        require(len(cards)==8,'scope')
        spec=importlib.util.spec_from_file_location('pinned_search',ep); s=importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
        calls=[]
        def lookup(q):
            calls.append(q)
            return [c['id'] for _,c,_ in s.search(q,root=root,limit=len(cards),with_concepts=True)]
        for name,raw,mode,q,exclude,expected,called,must_have,must_not in CASES:
            n=len(calls); status,hits=route(mode,q,exclude,cards,lookup); used=len(calls)-n
            require(status==expected and used==int(called), 'route mismatch: '+name)
            require(must_have is None or must_have in hits, 'expected candidate missing: '+name)
            require(must_not is None or must_not not in hits, 'excluded candidate returned: '+name)
            require(called or not hits, 'unexpected hits: '+name)
            require(hits == EXPECTED_HITS[name], 'candidate composition mismatch: '+name)
            print(json.dumps(dict(case=name,status=status,lookups=used,hits=hits),sort_keys=True))
        print(json.dumps(dict(result='PASS',cases=len(CASES),actual_lookups=len(calls),intent_inferred=False,applicability_decided=False,executed_experience=False),sort_keys=True))
if __name__=='__main__': main(Path(sys.argv[1]))
