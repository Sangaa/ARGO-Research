#!/usr/bin/env python3
"""The engine door on a bundle against the same door on a Library clone, and what it must refuse, each for its own reason.

  python3 -I -B reviews-cross-lane/argo_lock_bundle_door_20261230.py <full ARGO-Library clone> <commit that is a Library main and not in LOCKS>

git is used to make the bundles. After that every door command runs with a PATH that holds python3 only, and in its own network
namespace when `unshare -rn` works (printed). Expected words are written here before any run.
"""
import gzip, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
library, outsider = sys.argv[1:3]
tmp = Path(tempfile.mkdtemp(prefix="bundle-door-"))
(tmp / "bin").mkdir(); (tmp / "bin/python3").symlink_to(sys.executable)
offline = ["unshare", "-rn"] if shutil.which("unshare") and subprocess.run(["unshare", "-rn", "true"], capture_output=True).returncode == 0 else []
offline = [shutil.which(offline[0]), *offline[1:]] if offline else []
bad = 0

def door(*a, repo=REPO):
    p = subprocess.run([*offline, sys.executable, "-I", "-B", str(repo / "engine-use/use_engine.py"), *map(str, a)], capture_output=True, text=True, env={"PATH": str(tmp / "bin")})
    return p.returncode, (p.stdout + p.stderr).strip()

def say(name, ok, got):
    global bad
    bad += not ok
    print("%-9s %s | %s" % ("OK" if ok else "UNEXPECTED", name, got.splitlines()[-1][:230] if got else "(nothing)"), flush=True)

git_seen = subprocess.run([*offline, sys.executable, "-c", "import shutil;print(shutil.which('git'))"], capture_output=True, text=True, env={"PATH": str(tmp / "bin")}).stdout.strip()
print("network namespace: %s; git seen by the door: %s" % (bool(offline), git_seen))
locks = re.findall(r'\("([0-9a-f]{40})", "[0-9a-f]{64}", "v\d"\)', (REPO / "engine-use/use_engine.py").read_text())
assert outsider not in locks and len(locks) == len(set(locks))
B = {}
for c in [*locks, outsider]:
    B[c] = tmp / (c + ".json.gz")
    subprocess.run([sys.executable, "-I", "-B", str(REPO / "engine-use/lock_bundle.py"), "make", "--library", library, "--lock", c, "--out", str(B[c])], check=True, capture_output=True)
print("bundles, bytes: %s" % {c[:8]: B[c].stat().st_size for c in B})

same = skipped = 0
for f in sorted((REPO / "engine-use/uses").glob("*.json")):
    use = json.loads(f.read_text())
    if use.get("outcome") in (None, "STOPPED", "REPLAY_FAILED"):
        skipped += 1; continue
    rc, got = door("replay", "--use", f, "--bundle", B[use["library_sha"]])
    if rc == 0 and got == "SAME on " + use["library_sha"][:8]: same += 1
    else: say("replay " + f.name, False, got)
print("replayed on bundles: %d SAME; %d not replayable by the door (open, STOPPED or REPLAY_FAILED)" % (same, skipped))

now = locks[-1]
new = ("--seat", "ARGO", "--work", "probe", "--need", "n", "--relevant-if", "r")
def refuses(name, bundle, word, repo=REPO, use=None):
    f = tmp / "u.json"; f.unlink(missing_ok=True)
    if use is None: rc, got = door("open", "--use", f, "--bundle", bundle, *new, repo=repo); wrote = f.exists()
    else:
        f.write_text(use); rc, got = door("replay", "--use", f, "--bundle", bundle, repo=repo); wrote = f.read_text() != use
    ok = rc != 0 and word in got and not wrote
    return ok, got
def changed(name, edit):
    d = json.loads(gzip.open(B[now], "rt").read()); edit(d); p = tmp / name
    with gzip.open(p, "wt") as f: json.dump(d, f)
    return p
def flip(d):
    k = next(k for k, v in d["objects"].items() if v[0] == "blob"); other = [v for q, v in d["objects"].items() if v[0] == "blob" and q != k][0]; d["objects"][k] = other
def rename(d): d["lock"] = now
closed = next(json.loads(f.read_text()) for f in sorted((REPO / "engine-use/uses").glob("*.json")) if json.loads(f.read_text()).get("card"))
closed.update(library_sha=outsider, eligibility_rule="v2"); closed.pop("eligible_ids_sha256", None)
relabelled = tmp / "relabelled.json.gz"
d = json.loads(gzip.open(B[outsider], "rt").read()); rename(d)
with gzip.open(relabelled, "wt") as f: json.dump(d, f)
(tmp / "junk").write_bytes(b"not a bundle")
ARMS = [("THOTH's fourth: a sound bundle of a commit that is no lock, to open", B[outsider], "this bundle is for " + outsider, None),
        ("the same bundle, and a use that names that commit too", B[outsider], "is not a lock of engine-use", json.dumps(closed)),
        ("that bundle with the lock's name written on it", relabelled, "the bundle has no object " + now, None),
        ("a sound bundle of an older lock", B[locks[0]], "this bundle is for " + locks[0], None),
        ("one card's bytes changed", changed("flip.gz", flip), "does not hash to its name", None),
        ("not a bundle at all", tmp / "junk", "REFUSED (nothing was written)", None)]
for name, b, word, use in ARMS:
    ok, got = refuses(name, b, word, use=use); say("refuses: " + name, ok, got)

print("one check out at a time; the arm named must stop giving its own reason, and only the arms listed may change")
CUTS = [("the LOCKS check in at()", "engine-use/use_engine.py", "    if (lock, rule) not in known:", "    known.setdefault((lock, rule), None)\n    if False:", {1}),
        ("the bundle's own commit check", "engine-use/lock_bundle.py", "        if commit != self.lock:", "        if False:", {0, 3}),
        ("the hash check", "engine-use/lock_bundle.py", "        if oid(kind, body) != o:\n            raise ValueError(", "        if False:\n            raise ValueError(", {4}),
        ("control: a comment only", "engine-use/lock_bundle.py", "    def get(self, o, want):", "    def get(self, o, want):  # neutral", set())]
for label, rel, old, new_text, want in CUTS:
    repo = tmp / "repo"; shutil.rmtree(repo, ignore_errors=True)
    shutil.copytree(REPO, repo, ignore=shutil.ignore_patterns(".git"))
    text = (repo / rel).read_text(); assert text.count(old) == 1, label
    (repo / rel).write_text(text.replace(old, new_text))
    rc, got = door("open", "--use", repo / "fine.json", "--bundle", B[now], *new, repo=repo); alive = rc == 0 and got == "opened"
    res = [refuses(n, b, w, repo=repo, use=u) for n, b, w, u in ARMS]
    lost = {i for i, (ok, _) in enumerate(res) if not ok}
    say("without %s: changed arms %s, a good bundle still opens: %s" % (label, sorted(lost), alive), lost == want and alive, "; ".join(res[i][1].splitlines()[-1][-110:] for i in sorted(lost)) or "none")
shutil.rmtree(tmp)
print("RESULT %s" % ("AS WRITTEN" if not bad else "%d UNEXPECTED" % bad))
sys.exit(bool(bad))
