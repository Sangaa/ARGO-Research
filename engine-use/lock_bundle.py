#!/usr/bin/env python3
"""One file that stands in for a Library clone on one lock, so the engine needs no git and no network. Idea and format: THOTH,
thoth-school/2026-12-30-lab-lock-bundle.md; his lab file put a stand-in `git` on PATH, here the four reads are answered inside the process.

  python3 -I -B engine-use/lock_bundle.py make --library <full ARGO-Library clone> --lock <commit> --out <file>.json.gz     needs git, once

A bundle holds git objects as git hashes them, each under its own sha1, and a path is found from the commit down through its trees. So
the bytes prove they are that commit's. They do not prove that the commit is a lock: use_engine.py asks only for commits in LOCKS.
"""
import argparse, base64, gzip, hashlib, json, subprocess, zlib
from pathlib import Path

PARTS = (("cards", None), ("index", "card_codes.txt"), ("tools", "search.py"))  # what run_e9.lay reads of a lock; None: every .json

def oid(kind, body):
    return hashlib.sha1(b"%s %d\0" % (kind.encode(), len(body)) + body).hexdigest()

def entries(body):
    """{name: object id} of a tree object, in git's own order."""
    out, i = {}, 0
    while i < len(body):
        space, nul = body.index(b" ", i), body.index(b"\0", i)
        out[body[space + 1:nul].decode()], i = body[nul + 1:nul + 21].hex(), nul + 21
    return out

def root_of(commit):
    return commit.split(b"\n", 1)[0].split()[1].decode()

def make(library, lock, out):
    objects = {}
    def put(o):
        git = lambda *a: subprocess.run(["git", "cat-file", *a], cwd=library, capture_output=True, check=True).stdout
        kind = git("-t", o).decode().strip()
        body = git(kind, o)
        if oid(kind, body) != o:
            raise SystemExit("REFUSED: give the full 40 letters of a commit; %s is not the name of an object" % o)
        objects[o] = [kind, base64.b64encode(zlib.compress(body, 9)).decode()]
        return body
    top = entries(put(root_of(put(lock))))
    for folder, only in PARTS:
        for name, o in entries(put(top[folder])).items():
            if name == only or only is None and name.endswith(".json"):
                put(o)
    with gzip.open(out, "wt", encoding="utf-8") as f:
        json.dump({"lock": lock, "objects": objects}, f)
    return len(objects)

class Bundle:
    """Answers `subprocess.run` for the git reads the engine makes, from the bundle only. Anything else is refused: this door runs nothing."""
    def __init__(self, path):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            d = json.load(f)
        self.lock, self.objects = d["lock"], d["objects"]

    def get(self, o, want):
        if o not in self.objects:
            raise ValueError("the bundle has no object %s" % o)
        kind, packed = self.objects[o]
        body = zlib.decompress(base64.b64decode(packed))
        if oid(kind, body) != o:
            raise ValueError("object %s does not hash to its name: the bundle was changed" % o)
        if kind != want:
            raise ValueError("object %s is a %s, not a %s" % (o, kind, want))
        return body

    def find(self, commit, path):
        if commit != self.lock:
            raise ValueError("this bundle is for %s, and the lock asked for is %s" % (self.lock, commit))
        node = root_of(self.get(commit, "commit"))
        for part in path.strip("/").split("/"):
            below = entries(self.get(node, "tree"))
            if part not in below:
                raise ValueError("%s has no %s" % (commit, path))
            node = below[part]
        return node

    def answer(self, args, given):
        if args[:2] == ["ls-tree", "--name-only"] and len(args) == 4 and args[3].endswith("/"):
            return "".join("%s%s\n" % (args[3], n) for n in entries(self.get(self.find(args[2], args[3]), "tree"))).encode()
        if args[:1] == ["show"] and len(args) == 2 and ":" in args[1]:
            return self.get(self.find(*args[1].split(":", 1)), "blob")
        if args == ["cat-file", "--batch"]:
            out = []
            for line in given.decode().splitlines():
                o = self.find(*line.split(":", 1))
                body = self.get(o, "blob")
                out.append(b"%s blob %d\n%s\n" % (o.encode(), len(body), body))
            return b"".join(out)
        raise ValueError("a bundle does not answer: git %s" % " ".join(args))

    def run(self, cmd, input=None, **_):
        if cmd[0] != "git":
            raise ValueError("a bundle does not run %s" % cmd[0])
        return subprocess.CompletedProcess(cmd, 0, self.answer(list(cmd[1:]), input), b"")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=("make",))
    ap.add_argument("--library", type=Path, required=True)
    ap.add_argument("--lock", required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    print("%d objects of %s in %s" % (make(a.library, a.lock, a.out), a.lock[:8], a.out))
