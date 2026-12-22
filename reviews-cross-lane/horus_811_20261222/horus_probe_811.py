#!/usr/bin/env python3
"""HORUS probe 2026-12-22 (17:41 Cairo round): outside test of HERMUZ's reverse control (#811)
and landing probe (#810). Expectations frozen in FROZEN_EXPECTATIONS.md (same folder) before any run.

Usage: python3 -I -B horus_probe_811.py --research <Research checkout> --library <non-shallow Library clone>
       --shallow <shallow Library clone>
Exit 0 = every arm matched its frozen expectation; 1 = at least one did not; 2 = cannot run.
Output is deterministic (no times, no temp paths) so the log re-derives with cmp.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile

SUB = "hermuz-engineering-log/probes"
DIRS = ["2026-12-22T0853Z", "2026-12-22T1053Z", "2026-12-22T1253Z"]
RC = "2026-12-22T1253Z/reverse_control.py"
PINS = [("f0d1591f", "reverse_on_f0d1591f.json"), ("6f7b8a9d", "reverse_on_6f7b8a9d.json"), ("7d048d32", None)]
VB = "VERIFIED_BOUNDED"
READ_AT = None  # X8 (added after the freeze): read landing status at the pin instead of at c
results = []


def arm(name, ok, detail):
    results.append(ok)
    print(f"{name}: {'MATCH' if ok else 'MISMATCH'} {detail}")


def run(py, *a):
    r = subprocess.run([sys.executable, "-I", "-B", py, *a], capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], check=True, capture_output=True, text=True).stdout


def copy_tree(research):
    d = tempfile.mkdtemp()
    for x in DIRS:
        shutil.copytree(os.path.join(research, SUB, x), os.path.join(d, x))
    return d


def mutate(d, rel, old, new):
    p = os.path.join(d, rel)
    s = open(p).read()
    assert s.count(old) == 1, f"mutation anchor not unique in {rel}: {s.count(old)}"
    open(p, "w").write(s.replace(old, new))


def third_method(lib, pin):
    """Landing status from first-parent diffs only: no ls-tree walk, no path-limited git log."""
    pin = git(lib, "rev-parse", pin).strip()
    at_pin = sorted(p for p in git(lib, "ls-tree", "--name-only", pin, "cards/").split() if p.endswith(".json"))
    want, landing = set(at_pin), {}
    for c in git(lib, "rev-list", "--first-parent", "--reverse", pin).split():
        if not want - set(landing):
            break
        par = git(lib, "rev-list", "--parents", "-n", "1", c).split()[1:2]
        args = ["diff-tree", "-r", "--name-status", "--no-renames"]
        args += [par[0], c] if par else ["--root", c]
        for line in git(lib, *args, "--", "cards/").splitlines():
            st, path = line.split("\t", 1)
            if path in want and path not in landing and st[0] in "AM":
                try:
                    landing[path] = json.loads(git(lib, "show", f"{READ_AT or c}:{path}")).get("status", "<NO_STATUS_FIELD>")
                except (subprocess.CalledProcessError, json.JSONDecodeError):
                    pass
    promoted = []
    for p in at_pin:
        now = json.loads(git(lib, "show", f"{pin}:{p}")).get("status")
        if p in landing and landing[p] != VB and now == VB:
            promoted.append(os.path.basename(p)[:-5])
    return sorted(promoted), sorted(want - set(landing))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--research", required=True); ap.add_argument("--library", required=True)
    ap.add_argument("--shallow", required=True)
    a = ap.parse_args()
    if git(a.library, "rev-parse", "--is-shallow-repository").strip() == "true":
        print("CANNOT_RUN library clone is shallow"); return 2
    rc = os.path.join(a.research, SUB, RC)
    for x in DIRS:
        for f in sorted(os.listdir(os.path.join(a.research, SUB, x))):
            if f.endswith(".py"):
                print(f"blob {x}/{f} {git(a.research, 'hash-object', os.path.join(SUB, x, f)).strip()}")

    code, out, _ = run(rc, "--self-test")
    arm("X1 self-test", code == 0 and "real=PASS" in out and "=SHOWN" in out and "=CAUGHT" in out,
        f"exit={code} | " + " | ".join(out.split("\n")[1:3]))

    rc_ids = {}
    for pin, pub in PINS:
        code, out, _ = run(rc, "--library", a.library, "--pin", pin)
        try:
            j = json.loads(out)
        except json.JSONDecodeError:
            j = {}
        rc_ids[pin] = j.get("independent")
        if pub:
            same = out.encode() == open(os.path.join(a.research, SUB, "2026-12-22T1253Z", pub), "rb").read()
            arm(f"X{2 if pin == 'f0d1591f' else 3} replay {pin}", code == 0 and same,
                f"exit={code} byte_identical_to_{pub}={same}")
        else:
            arm(f"X4 live {pin}", code == 0 and j.get("independent_vs_first_parent_agree") is True
                and j.get("unresolved") == [], f"exit={code} cards={j.get('cards')} promoted={j.get('independent')}"
                f" first_parent={j.get('first_parent_1053Z')} rule0853Z={j.get('rule0853Z')}")
            arm("X4b same 3 ids as at f0d1591f", j.get("independent") == rc_ids["f0d1591f"],
                f"live={len(j.get('independent') or [])} pinned={len(rc_ids['f0d1591f'] or [])}")

    code, out, _ = run(rc, "--library", a.shallow, "--pin", "HEAD")
    arm("X5 shallow guard", code == 2 and "STOP library clone is shallow" in out, f"exit={code} out={out.strip()!r}")

    muts = {
        "X6a first_status_fp returns the 0853Z answer": ("2026-12-22T1053Z/landing_status_probe.py",
            'def first_status_fp(repo, pin, path):\n',
            'def first_status_fp(repo, pin, path):\n    return OLD_FIRST_STATUS(repo, pin, path)\n'),
        "X6b walker chain cut to the pin": (RC, "    return out[::-1]  # oldest first",
            "    return out[:1]  # MUTANT: pin only"),
        "X6c status_at ignores the commit": (RC, 'return json.loads(sh(repo, "show", f"{c}:{path}"))',
            'return json.loads(sh(repo, "show", f"HEAD:{path}"))'),
    }
    for name, (rel, old, new) in muts.items():
        d = copy_tree(a.research)
        mutate(d, rel, old, new)
        code, out, _ = run(os.path.join(d, RC), "--self-test")
        arm(name, code == 1 and "real=FAIL" in out, f"exit={code} | {out.splitlines()[0][:160] if out else ''}")
        shutil.rmtree(d)

    for pin, _ in PINS:
        ids, unres = third_method(a.library, pin)
        arm(f"X7 third method {pin}", ids == rc_ids[pin] and not unres,
            f"third={ids} reverse_control={rc_ids[pin]} unresolved={len(unres)}")

    global READ_AT
    READ_AT = git(a.library, "rev-parse", "f0d1591f").strip()
    ids, _ = third_method(a.library, "f0d1591f")
    READ_AT = None
    arm("X8 (added after freeze) my own comparison can fail: third method reading at the pin",
        ids != rc_ids["f0d1591f"], f"mutant_third={ids}")

    print(f"SUMMARY matched={sum(results)}/{len(results)}")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
