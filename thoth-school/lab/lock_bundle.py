#!/usr/bin/env python3
"""A lock bundle: the git objects one engine lock needs, in one file, checkable with no git.

  make   --library <full clone> --lock <commit> --out b.json.gz     (needs git, once, online or not)
  serve  (installed as `git`; env LOCK_BUNDLE_DIR=<dir of bundles>)  answers the four reads the engine makes

Every object is stored as git stores it (type, size, body) and keyed by its sha1, so any reader can recompute
the key. A path is resolved from the commit through its trees, so a bundle that names the lock but holds other
files fails the hash, not a promise.
"""
import gzip, hashlib, json, os, subprocess, sys, base64, zlib

def oid(kind, body): return hashlib.sha1(b"%s %d\0" % (kind, len(body)) + body).hexdigest()

def make(library, lock, out):
    def cat(o):
        k = subprocess.run(["git", "cat-file", "-t", o], cwd=library, capture_output=True, check=True).stdout.strip()
        b = subprocess.run(["git", "cat-file", k.decode(), o], cwd=library, capture_output=True, check=True).stdout
        return k, b
    objs = {}
    def put(o):
        k, b = cat(o); assert oid(k, b) == o; objs[o] = [k.decode(), base64.b64encode(zlib.compress(b, 9)).decode()]; return k, b
    _, c = put(lock)
    root = c.split(b"\n", 1)[0].split()[1].decode()
    def tree_entries(t):
        _, b = put(t); i, out = 0, {}
        while i < len(b):
            sp = b.index(b" ", i); nul = b.index(b"\0", sp)
            out[b[sp+1:nul].decode()] = (b[i:sp].decode(), b[nul+1:nul+21].hex()); i = nul + 21
        return out
    top = tree_entries(root)
    for d, want in (("cards", None), ("index", "card_codes.txt"), ("tools", "search.py")):
        sub = tree_entries(top[d][1])
        for name, (mode, o) in sub.items():
            if (want is None and name.endswith(".json")) or name == want:
                put(o)
    with gzip.open(out, "wt") as f: json.dump({"lock": lock, "objects": objs}, f)
    return len(objs)

class Bundle:
    def __init__(self, path):
        with gzip.open(path, "rt") as f: d = json.load(f)
        self.lock, self.raw = d["lock"], d["objects"]
    def get(self, o):
        if o not in self.raw: raise KeyError("object %s is not in the bundle" % o)
        k, b64 = self.raw[o]; b = zlib.decompress(base64.b64decode(b64))
        if oid(k.encode(), b) != o: raise ValueError("object %s does not hash to its name: the bundle was changed" % o)
        return k, b
    def tree(self, o):
        k, b = self.get(o); assert k == "tree"; i, out = 0, {}
        while i < len(b):
            sp = b.index(b" ", i); nul = b.index(b"\0", sp)
            out[b[sp+1:nul].decode()] = (b[i:sp].decode(), b[nul+1:nul+21].hex()); i = nul + 21
        return out
    def resolve(self, commit, path):
        if commit != self.lock: raise KeyError("this bundle is for %s, not %s" % (self.lock, commit))
        k, c = self.get(commit); assert k == "commit"
        node = c.split(b"\n", 1)[0].split()[1].decode()
        for part in [p for p in path.strip("/").split("/") if p]:
            node = self.tree(node)[part][1]
        return node

def serve(argv):
    d = os.environ["LOCK_BUNDLE_DIR"]
    def bundle_for(commit):
        p = os.path.join(d, commit + ".json.gz")
        if not os.path.exists(p): sys.exit("fatal: no lock bundle for %s" % commit)
        return Bundle(p)
    try:
        if argv[:2] == ["ls-tree", "--name-only"]:
            commit, path = argv[2], argv[3]; b = bundle_for(commit)
            names = sorted(b.tree(b.resolve(commit, path)))
            sys.stdout.write("".join("%s/%s\n" % (path.rstrip("/"), n) for n in names)); return 0
        if argv[:1] == ["show"]:
            commit, path = argv[1].split(":", 1); b = bundle_for(commit)
            sys.stdout.buffer.write(b.get(b.resolve(commit, path))[1]); return 0
        if argv == ["cat-file", "--batch"]:
            out = sys.stdout.buffer; cache = {}
            for line in sys.stdin.read().splitlines():
                commit, path = line.split(":", 1)
                b = cache.setdefault(commit, bundle_for(commit)); o = b.resolve(commit, path); k, body = b.get(o)
                out.write(b"%s %s %d\n" % (o.encode(), k.encode(), len(body)) + body + b"\n")
            return 0
    except (KeyError, ValueError, AssertionError) as e:
        sys.stderr.write("fatal: %s\n" % e); return 128
    sys.stderr.write("fatal: lock bundle does not serve: git %s\n" % " ".join(argv)); return 129

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "make":
        a = dict(zip(sys.argv[2::2], sys.argv[3::2]))
        print(make(a["--library"], a["--lock"], a["--out"]), "objects")
    else:
        sys.exit(serve(sys.argv[1:]))
