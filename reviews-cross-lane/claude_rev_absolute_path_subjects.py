#!/usr/bin/env python3
"""
Certificate: when a probe reads its subject from an absolute path, can the
reader tell WHICH tree answered?

`claude_rev_certificate_portability.py` arm (A) counts tracked .py files that
carry an absolute path string constant outside the repository, and its record
states two open limits: the population is a LOWER BOUND, and "whether the
hardcoded path is a full clone elsewhere is NOT ESTABLISHED". That second limit
is what this measures, because the two failure modes of a hardcoded path are not
equally visible:

  ABSENT    the path is not there -> FileNotFoundError, loud, nobody is fooled.
  DIVERGENT the path holds a DIFFERENT checkout of the same repository -> the
            probe reads it and answers. Whether that answer is still the
            record's answer is the question, and no exit code reports it.

Method: the population is DERIVED here with arm (A)'s own predicate, never
typed, so it tracks the tree instead of yesterday's count. For each member, the
root literal is redirected to a pristine tree (P), a divergent tree (D) and a
nonexistent path (NX) -- one fixture directory per arm, so no arm perturbs what
another reads -- and each mutant is run.

The redirection mutates one string and nothing else. It therefore tests the
MECHANISM (the root comes from a literal and nothing downstream binds it), not
the literal that is committed; that is stated as a limit, not glossed.

Classification, from the runs:
  REFUSED_ON_DIVERGENT    non-zero exit or traceback at D -- the honest outcome
  SAME_ANSWER_PINNED      byte-identical stdout at P and D, and the file
                          resolves a 40-hex revision, so the answer is a
                          property of the pinned object, not of the checkout
  SAME_ANSWER_UNEXPLAINED byte-identical stdout with no pin found
  NAMES_THE_HEAD_IT_READ  stdout differs, and D's stdout contains D's own HEAD,
                          so a reader can see which tree answered
  SILENT_DIFFERENT_ANSWER stdout differs, exit 0, D's HEAD appears nowhere --
                          the reader has nothing to tell the trees apart
  NOT_MEASURED            the file's literal does not name this repository, so
                          the redirection would be inert; refused, not guessed

Exit 0 only if every member is measured and none is SILENT_DIFFERENT_ANSWER.
Exit 1 if any member is SILENT_DIFFERENT_ANSWER or SAME_ANSWER_UNEXPLAINED.
Exit 2 (UNVERIFIED, never PASS) if the trees are not usable, if the population
is empty, or if any member could not be measured: a verdict over a population
that gave nothing is not a verdict.
"""
import ast, hashlib, pathlib, re, shutil, subprocess, sys, tempfile

ABS = re.compile(r'^/(?:home|Users|root|tmp|mnt|var)/')
HEX40 = re.compile(r'\b[0-9a-f]{40}\b')
TIMEOUT = 300


def git(cwd, *a):
    r = subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"UNVERIFIED: git {' '.join(a)} in {cwd} failed rc={r.returncode}: "
                 f"{r.stderr.strip()}")
    return r.stdout


def abs_literals(text):
    """Arm (A)'s predicate, from the AST: absolute path constants outside the repo."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None                      # never dropped silently; caller refuses
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) \
           and ABS.match(node.value):
            out.append(node.value)
    return out


def repo_name_of(root):
    url = git(root, "config", "--get", "remote.origin.url").strip()
    return url.rstrip("/").removesuffix(".git").rsplit("/", 1)[-1].lower()


def run_mutant(src, literal, new_root, workdir, name):
    d = workdir / name
    d.mkdir(parents=True, exist_ok=True)
    f = d / "mutant.py"
    f.write_text(src.replace(literal, new_root))
    try:
        r = subprocess.run([sys.executable, "-I", str(f)], capture_output=True,
                           text=True, cwd=str(d), timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return {"rc": None, "stdout": "", "traceback": False, "timeout": True}
    return {"rc": r.returncode, "stdout": r.stdout,
            "traceback": "Traceback" in r.stderr, "timeout": False}


def main():
    if len(sys.argv) < 4:
        print("UNVERIFIED: usage: claude_rev_absolute_path_subjects.py "
              "<pristine-tree> <divergent-tree> <nonexistent-path> "
              "[<other-repo>=<pristine>,<divergent> ...]")
        print("  The optional pairs measure members whose literal names ANOTHER")
        print("  repository; without them those members are NOT_MEASURED, which")
        print("  is UNVERIFIED and never a pass.")
        print("  A verdict needs something to have been read. Nothing was read.")
        print("ABSOLUTE_PATH_SUBJECTS=UNVERIFIED")
        return 2

    P, D, NX = (pathlib.Path(a) for a in sys.argv[1:4])
    extra = {}
    for spec in sys.argv[4:]:
        try:
            name, pair = spec.split("=", 1)
            ep, ed = pair.split(",", 1)
        except ValueError:
            print(f"UNVERIFIED: cannot parse tree pair {spec!r}")
            print("ABSOLUTE_PATH_SUBJECTS=UNVERIFIED")
            return 2
        extra[name.lower()] = (pathlib.Path(ep), pathlib.Path(ed))
    for t in (P, D):
        if not (t / ".git").exists():
            print(f"UNVERIFIED: {t} is not a git worktree")
            print("ABSOLUTE_PATH_SUBJECTS=UNVERIFIED")
            return 2
    if NX.exists():
        print(f"UNVERIFIED: {NX} exists; the absent arm needs a path that does not")
        print("ABSOLUTE_PATH_SUBJECTS=UNVERIFIED")
        return 2

    p_head, d_head = git(P, "rev-parse", "HEAD").strip(), git(D, "rev-parse", "HEAD").strip()
    if p_head == d_head:
        print("UNVERIFIED: the two trees are the same commit, so nothing diverges")
        print("ABSOLUTE_PATH_SUBJECTS=UNVERIFIED")
        return 2

    repo = repo_name_of(P)
    print(f"pristine  tree : HEAD {p_head}")
    print(f"divergent tree : HEAD {d_head}")
    print(f"absent    path : asserted not to exist")
    print(f"repository     : {repo}")

    files = [f for f in git(P, "ls-files", "-z", "*.py").split("\0") if f]
    print(f"tracked .py    : {len(files)}")

    population, unparsed = [], []
    for rel in files:
        text = (P / rel).read_text(encoding="utf-8", errors="replace")
        lits = abs_literals(text)
        if lits is None:
            unparsed.append(rel)
            continue
        if lits:
            population.append((rel, text, lits))

    if unparsed:
        print(f"\nUNVERIFIED: {len(unparsed)} file(s) did not parse: {unparsed}")
        print("ABSOLUTE_PATH_SUBJECTS=UNVERIFIED")
        return 2
    if not population:
        print("\nUNVERIFIED: arm (A)'s predicate selected no file; nothing to measure")
        print("ABSOLUTE_PATH_SUBJECTS=UNVERIFIED")
        return 2

    print(f"(A) population : {len(population)} of {len(files)} (derived here, not typed)")
    work = pathlib.Path(tempfile.mkdtemp(prefix="abs_path_subjects_"))
    rows, unmeasured, bad = [], [], []

    for rel, text, lits in sorted(population):
        own = [L for L in lits if repo in L.lower()]
        this_repo, tP, tD = repo, P, D
        if not own:
            hit = next(((n, L) for n, (_, _) in extra.items()
                        for L in lits if n in L.lower()), None)
            if hit is None:
                rows.append((rel, "NOT_MEASURED",
                             f"literal names a tree no pair was given for: {lits[0]}"))
                unmeasured.append(rel)
                continue
            this_repo, own = hit[0], [hit[1]]
            tP, tD = extra[this_repo]
            for t in (tP, tD):
                if not (t / ".git").exists():
                    print(f"UNVERIFIED: {t} is not a git worktree")
                    print("ABSOLUTE_PATH_SUBJECTS=UNVERIFIED")
                    return 2
        # Replace only the repository-root PREFIX of the literal, keeping any
        # subdirectory it names: a literal of ".../<repo>/tools" redirected to a
        # bare tree root would stop resolving for a reason of this script's own
        # making, and an inert mutation reported as a finding is a false finding.
        literal = own[0]
        cut = literal.lower().index(this_repo) + len(this_repo)
        prefix, suffix = literal[:cut], literal[cut:]
        stem = re.sub(r"\W+", "_", rel)
        runs = {t: run_mutant(text, prefix, str(r), work, f"{stem}_{t}")
                for t, r in (("P", tP), ("D", tD), ("NX", NX))}

        if any(v["timeout"] for v in runs.values()):
            rows.append((rel, "NOT_MEASURED", "a run exceeded the time cap"))
            unmeasured.append(rel)
            continue

        p, d, nx = runs["P"], runs["D"], runs["NX"]
        same = hashlib.sha256(p["stdout"].encode()).digest() == \
               hashlib.sha256(d["stdout"].encode()).digest()
        pinned = bool(HEX40.search("\n".join(
            n.value for n in ast.walk(ast.parse(text))
            if isinstance(n, ast.Constant) and isinstance(n.value, str))))
        tD_head = git(tD, "rev-parse", "HEAD").strip()
        names_head = tD_head[:12] in d["stdout"]

        # A pin can be written into the source, or READ OUT OF THE TREE the
        # probe is checking. The second is a weaker guarantee -- the tree names
        # the revision it is then measured against -- so it is classified apart
        # instead of being counted as either a literal pin or a bare answer.
        printed = HEX40.search(d["stdout"])
        pin_from_tree = bool(printed) and subprocess.run(
            ["git", "-C", str(tP), "rev-parse", "--verify", "--quiet",
             printed.group(0) + "^{commit}"], capture_output=True).returncode == 0

        if d["rc"] != 0 or d["traceback"]:
            verdict, why = "REFUSED_ON_DIVERGENT", f"D exit {d['rc']}"
        elif same and pinned:
            verdict, why = "SAME_ANSWER_PINNED", \
                "identical stdout at both trees; resolves a revision pinned in its own source"
        elif same and pin_from_tree:
            verdict, why = "PIN_READ_FROM_SUBJECT_TREE", \
                ("identical stdout at both trees; the revision it checks against is read "
                 "out of the handed tree, not written in the source")
        elif same:
            verdict, why = "SAME_ANSWER_UNEXPLAINED", \
                "identical stdout at both trees; no pin found in source or output"
        elif names_head:
            verdict, why = "NAMES_THE_HEAD_IT_READ", "stdout differs and carries D's HEAD"
        else:
            verdict, why = "SILENT_DIFFERENT_ANSWER", \
                           f"stdout differs ({len(p['stdout'])}B vs {len(d['stdout'])}B), " \
                           f"exit 0, D's HEAD absent"
        if verdict in ("SILENT_DIFFERENT_ANSWER", "SAME_ANSWER_UNEXPLAINED"):
            bad.append(rel)
        rows.append((rel, verdict, f"{why}; absent arm: exit {nx['rc']}"
                                   f"{' + traceback' if nx['traceback'] else ''}"))

    print("\n" + "=" * 72)
    print("PER FILE")
    print("=" * 72)
    for rel, verdict, why in rows:
        print(f"  [{verdict}]\n      {rel}\n      {why}")

    print("\n" + "=" * 72)
    counts = {}
    for _, v, _ in rows:
        counts[v] = counts.get(v, 0) + 1
    for k in sorted(counts):
        print(f"  {k:24} {counts[k]}")
    shutil.rmtree(work, ignore_errors=True)

    if unmeasured:
        print(f"\n[FAIL] {len(unmeasured)} member(s) of the population were not measured; "
              f"a verdict over them would be a guess: {unmeasured}")
        print("ABSOLUTE_PATH_SUBJECTS=UNVERIFIED")
        return 2
    if bad:
        print(f"\n[FAIL] {len(bad)} file(s) answer differently at a divergent tree with "
              f"nothing in the output to tell the trees apart: {bad}")
        print("ABSOLUTE_PATH_SUBJECTS=DEFECT")
        return 1
    print("\nEvery member either refuses at a divergent tree, pins the object it "
          "resolves, or names the head it read.")
    print("ABSOLUTE_PATH_SUBJECTS=PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
