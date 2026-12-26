import re, sys
def form(t):
    L = [l.rstrip() for l in t.splitlines()]; i = [k for k, l in enumerate(L) if re.match(r"C\d\d[ \t]", l)]
    if not i: return ["no cause lines"]
    end = i[-1] + 1                                  # after C16, up to the first blank line
    while end < len(L) and L[end].strip(): end += 1
    return ["dropped line: " + l for k, l in enumerate(L[:end]) if k > i[0] and l.strip() and k not in i] \
         + ["file name: " + L[k] for k in i if re.search(r"\w\.\w", L[k])]

