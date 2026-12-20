from collections import deque

def improved(rows):
    adj={}
    for a,b in rows:
        if a is not None and b is not None: adj.setdefault(a,set()).add(b)
    owners={}
    for root in adj:
        q=deque([root]); prev={root:None}; seen=set(); end=None
        while q and end is None:
            a=q.popleft()
            for b in adj[a]:
                if b in seen: continue
                seen.add(b)
                if b not in owners: end=(a,b); break
                c=owners[b]
                if c not in prev: prev[c]=(a,b); q.append(c)
        if end is not None:
            a,b=end
            while True:
                owners[b]=a
                if prev[a] is None: break
                a,b=prev[a]
    return len(owners)
def valid(x):
    return type(x) is int or (type(x) is str and bool(x.strip()))

def fixed(rows):
    def checked():
        for a,b in rows:
            for x in (a,b):
                if x is not None and not valid(x): raise ValueError('invalid identifier')
            yield a,b
    return improved(checked())
