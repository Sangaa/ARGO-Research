#!/usr/bin/env python3
"""CLAUDE's adversarial probe of the shallow-clone refusal in tools/ci_parity/run_workflow_steps.py.

Reviewed head 9780e9c9970d84fc0c2ce213ef30144e0208d583 (Research #1097).
What the unit test tests/test_ci_parity_shallow.py does NOT do, and this does:
  - it uses a PyYAML stub and two toy workflow docs; this probe runs the guard against the
    repository's OWN .github/workflows/tests.yml, read out of git, on two REAL clones
    (git clone --depth 1 and a full clone) made inside a temporary directory;
  - it runs the three source mutations against that real workflow and those real clones;
  - it tries the cheapest wrong invocations of the tool;
  - it carries out the fix the refusal prints (`git fetch --unshallow origin`) on that same clone and
    shows the tool then gets past the guard. Added 2027-01-01 after Codex found, on ARGO-Research
    #1100, that the first version of this record called that step MEASURED while neither the probe
    nor run.log ran or held it.

Usage: python3 -I probe_ci_parity_shallow.py [SOURCE]
       SOURCE defaults to the checkout this file sits in (it is cloned, never modified).
It clones locally; it needs no network when SOURCE is a local checkout.
"""
import copy, importlib.util, pathlib, shutil, subprocess, sys, tempfile, types, yaml

HERE = pathlib.Path(__file__).resolve()
SRC = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent.parent.parent
REL_TOOL = "tools/ci_parity/run_workflow_steps.py"
WF = ".github/workflows/tests.yml"
RERUN_TIMEOUT = 75  # seconds; the rerun after the fix only has to get PAST the guard
COND = {"shallow": 'git(repo, "rev-parse", "--is-shallow-repository") == "true"',
        "depth":   'str(w.get("fetch-depth", "1")) == "0"',
        "repo":    '"repository" not in w'}


def run(args, cwd=None, check=True):
    return subprocess.run(args, cwd=cwd, check=check, capture_output=True, text=True)


def load(doc, src, tool):
    """Import the tool with a PyYAML stub, optionally from mutated source text."""
    stub = types.ModuleType("yaml"); stub.safe_load = lambda _t: doc
    saved = sys.modules.get("yaml"); sys.modules["yaml"] = stub
    try:
        spec = importlib.util.spec_from_file_location("ci_parity_under_probe", tool)
        m = importlib.util.module_from_spec(spec); m.__file__ = str(tool)
        exec(compile(src, str(tool), "exec"), m.__dict__)
        return m
    finally:
        if saved is None:
            sys.modules.pop("yaml", None)
        else:
            sys.modules["yaml"] = saved


def variant(real, kind):
    """The repository's real workflow, with one property of its own checkout changed."""
    d = copy.deepcopy(real)
    for job in (d.get("jobs") or {}).values():
        for st in job.get("steps") or []:
            if str(st.get("uses", "")).startswith("actions/checkout"):
                if kind == "default":
                    (st.get("with") or {}).pop("fetch-depth", None)
                elif kind == "other":
                    st.setdefault("with", {})["repository"] = "Sangaa/ARGO-Library"
    return d


def main():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="ci_parity_probe_"))
    short = lambda s: s.replace(str(tmp), "<tmp>")
    try:
        sh, fu = tmp / "shallow", tmp / "full"
        run(["git", "clone", "-q", "--depth", "1", "file://%s" % SRC, str(sh)])
        run(["git", "clone", "-q", "file://%s" % SRC, str(fu)])
        print("source                ", "<checkout under probe> (%s)" % SRC.name)
        print("python                ", sys.version.split()[0])
        print("tool blob (source)    ", run(["git", "rev-parse", "HEAD:%s" % REL_TOOL], cwd=SRC).stdout.strip())
        print("shallow clone shallow?", run(["git", "rev-parse", "--is-shallow-repository"], cwd=sh).stdout.strip())
        print("full clone shallow?   ", run(["git", "rev-parse", "--is-shallow-repository"], cwd=fu).stdout.strip())

        tool = fu / REL_TOOL
        src = tool.read_text(encoding="utf-8")
        real = yaml.safe_load(run(["git", "show", "HEAD:%s" % WF], cwd=fu).stdout)
        docs = {"real": real, "default": variant(real, "default"), "other": variant(real, "other")}
        print("wants_full_history(real workflow) =", load(real, src, tool).wants_full_history(real))

        def arms(s):
            """(shallow+real, full+real, shallow+real-without-fetch-depth, shallow+real-with-foreign-repo)"""
            return tuple(load(d, s, tool).shallow_refusal(str(r), d) is not None
                         for r, d in ((sh, docs["real"]), (fu, docs["real"]),
                                      (sh, docs["default"]), (sh, docs["other"])))

        base = arms(src)
        print("\nARMS baseline (real workflow, real clones):", base, "expected (True, False, False, False)")
        print("refusal text:", short(load(real, src, tool).shallow_refusal(str(sh), real)))

        print("\nMUTANTS (each part of the condition removed from the source):")
        for name, old in COND.items():
            assert src.count(old) == 1, ("anchor absent or not unique", name, src.count(old))
            mut = src.replace(old, "False" if name == "shallow" else "True")
            assert mut != src, name
            got = arms(mut)
            print("  %-8s -> %s  changed=%s" % (name, got, got != base))

        print("\nEND-TO-END main() on the real shallow clone (--base HEAD: the only ref a depth-1 clone is sure to have):")
        for label, extra in (("head HEAD", ["--head", "HEAD"]),
                             ("head a sha the shallow clone does not contain",
                              ["--head", "9780e9c9970d84fc0c2ce213ef30144e0208d583", "--merge"])):
            p = run([sys.executable, "-I", REL_TOOL, "--repo", ".", "--base", "HEAD", *extra],
                    cwd=sh, check=False)
            print("  %-46s exit=%s out=%s" % (label, p.returncode, short(p.stdout.strip().splitlines()[0] if p.stdout.strip() else p.stderr.strip()[-90:])))

        print("\nCHEAPEST WRONG INVOCATIONS (tool exit codes are 0 PARITY / 1 NEW_FAILURE / 2 UNVERIFIED):")
        for label, extra in (("no arguments", []),
                             ("only --repo", ["--repo", "."]),
                             ("--repo points at a path that does not exist",
                              ["--repo", "/no/such/dir", "--base", "HEAD", "--head", "HEAD"]),
                             ("--base names a ref this clone does not have",
                              ["--repo", ".", "--base", "refs/heads/no-such-ref", "--head", "HEAD"])):
            p = run([sys.executable, "-I", REL_TOOL, *extra], cwd=sh, check=False)
            last = (p.stderr.strip().splitlines() or p.stdout.strip().splitlines() or [""])[-1]
            print("  %-42s exit=%s last=%s" % (label, p.returncode, short(last)[:100]))

        # LAST, because it makes the shallow clone complete and so ends every arm above.
        print("\nTHE PRINTED FIX, CARRIED OUT (this leaves the shallow clone complete):")
        f = run(["git", "fetch", "--unshallow", "origin"], cwd=sh, check=False)
        print("  git fetch --unshallow origin            exit=%s shallow-now=%s"
              % (f.returncode, run(["git", "rev-parse", "--is-shallow-repository"], cwd=sh).stdout.strip()))
        print("  shallow_refusal on the same clone now =",
              repr(load(real, src, tool).shallow_refusal(str(sh), real)))
        try:
            q = subprocess.run([sys.executable, "-I", "-u", REL_TOOL, "--repo", ".", "--base", "HEAD",
                                "--head", "HEAD"], cwd=sh, capture_output=True, text=True, timeout=RERUN_TIMEOUT)
            out, why = q.stdout, "exit=%s" % q.returncode
        except subprocess.TimeoutExpired as e:
            out = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
            why = "stopped by this probe after %ss; finishing the parity run is not the question" % RERUN_TIMEOUT
        first = out.strip().splitlines()[:3]
        print("  rerun after the fix (%s):" % why)
        for l in first:
            print("     ", short(l)[:110])
        print("      refusal still printed?", "CI_PARITY=UNVERIFIED" in out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
