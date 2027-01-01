#!/usr/bin/env python3
"""
Pins three contracts of tools/ci_parity/run_workflow_steps.py that its docstring stated and its code did not keep.

WHY.
1. The docstring says every exit prints a CI_PARITY= line. HERMUZ-ChatGPT read on KOP #1324 (8284331549) that
   argparse exits before _main() runs and prints no line; measured here: a usage error exited 2 with no line,
   --help exited 0 (PARITY to an exit-code reader) with no line, and a missing PyYAML printed "UNVERIFIED:"
   without the CI_PARITY= prefix. Library a-reserved-exit-code-is-also-what-a-crash-returns-20261224 (CLAUDE).
2. The same message: a tool error turned into UNVERIFIED must still say whether the input was bad or the tool
   is, or UNVERIFIED becomes a place a bug hides. The line now carries KIND=INPUT_OR_ENVIRONMENT or
   KIND=INTERNAL.
3. MAAT on Library #525 (8285729369): `repository: ${{ github.repository }}` is the same repository, but the
   shallow refusal only recognised a checkout with no `repository:` key, so it stayed silent.

Arms: usage error -> 2 + line; --help -> 2 + line; no PyYAML -> 2 + line; missing repo -> KIND=INPUT_OR_ENVIRONMENT;
an injected TypeError -> 2 + KIND=INTERNAL; a shallow clone whose workflow names ${{ github.repository }} (two
spellings) -> refused, another repository -> not. Negative test: each fix is undone in the source (the edit is
checked to have taken effect) and its arm must change.

PyYAML is not needed: the tool's yaml import is served by a stub (or blocked, for the PyYAML arm).
"""
import contextlib, importlib.util, io, os, pathlib, subprocess, sys, tempfile, types, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "ci_parity" / "run_workflow_steps.py"
DOC = {"jobs": {"t": {"steps": [{"uses": "actions/checkout@v4"}, {"name": "x", "run": "true"}]}}}
SELF_SPACED = {"jobs": {"t": {"steps": [{"uses": "actions/checkout@v4",
                                         "with": {"repository": "${{ github.repository }}", "fetch-depth": 0}}]}}}
SELF_TIGHT = {"jobs": {"t": {"steps": [{"uses": "actions/checkout@v4",
                                        "with": {"repository": "${{github.repository}}", "fetch-depth": "0"}}]}}}
OTHER = {"jobs": {"t": {"steps": [{"uses": "actions/checkout@v4", "with": {"repository": "o/r", "fetch-depth": 0}}]}}}
MUT_EXIT = ("    def exit(self, status=0, message=None):  # EVERY_EXIT_HAS_A_LINE",
            "    def _exit_unused(self, status=0, message=None):  # mutated")
MUT_YAML = ('print("CI_PARITY=UNVERIFIED (PyYAML is required', 'print("UNVERIFIED (PyYAML is required')
MUT_KIND = ('if isinstance(e, (subprocess.CalledProcessError, OSError)) else "INTERNAL"',
            'if True else "INTERNAL"')
MUT_SELF = ('return re.sub(r"\\s", "", str(w.get("repository", SELF_REPOSITORY))) == SELF_REPOSITORY',
            'return "repository" not in w')


def load(doc=DOC, src=None, yaml_ok=True):
    """The tool as a module, or ('exit', code, stdout) when importing it exits."""
    saved = sys.modules.get("yaml")
    if yaml_ok:
        stub = types.ModuleType("yaml")
        stub.safe_load = lambda text: doc
        sys.modules["yaml"] = stub
    else:
        sys.modules["yaml"] = None  # import yaml -> ImportError
    out = io.StringIO()
    try:
        spec = importlib.util.spec_from_file_location("ci_parity_marker_under_test", TOOL)
        mod = importlib.util.module_from_spec(spec)
        mod.__file__ = str(TOOL)
        with contextlib.redirect_stdout(out):
            exec(compile(src if src is not None else TOOL.read_text(encoding="utf-8"), str(TOOL), "exec"),
                 mod.__dict__)
        return mod
    except SystemExit as e:
        return ("exit", e.code, out.getvalue())
    finally:
        if saved is None:
            sys.modules.pop("yaml", None)
        else:
            sys.modules["yaml"] = saved


def run(mod, *argv):
    """(exit code, stdout); SystemExit is recorded, never swallowed as success."""
    saved = sys.argv
    sys.argv = ["x", *argv]
    out, err = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = mod.main()
            except SystemExit as e:
                code = e.code
    finally:
        sys.argv = saved
    return code, out.getvalue()


def git(*args, cwd=None):
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@invalid", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@invalid"}
    return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True).stdout.strip()


class EveryExit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        t = pathlib.Path(cls.tmp.name)
        origin = t / "origin"
        (origin / ".github" / "workflows").mkdir(parents=True)
        git("init", "-q", "-b", "main", str(origin))
        for i in range(2):
            (origin / ".github" / "workflows" / "tests.yml").write_text("# %d\n" % i)
            git("add", "-A", cwd=origin)
            git("commit", "-q", "-m", "c%d" % i, cwd=origin)
        cls.shallow = t / "shallow"
        git("clone", "-q", "--depth", "1", "file://%s" % origin, str(cls.shallow))
        assert git("rev-parse", "--is-shallow-repository", cwd=cls.shallow) == "true"
        cls.missing = str(t / "no-such-repo")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def arms(self, src=None):
        mod = load(src=src)
        usage = run(mod)  # --head is required
        helped = run(mod, "--help")
        noyaml = load(src=src, yaml_ok=False)
        noyaml = noyaml[1:] if isinstance(noyaml, tuple) else ("imported", "")
        missing = run(mod, "--repo", self.missing, "--base", "HEAD", "--head", "HEAD")
        internal_mod = load(src=src)
        def boom(*a, **k):
            raise TypeError("injected")
        internal_mod.load_steps = boom
        internal = run(internal_mod, "--repo", str(self.shallow), "--base", "HEAD", "--head", "HEAD")
        same = tuple(load(d, src).shallow_refusal(self.shallow, d) is not None for d in (SELF_SPACED, SELF_TIGHT, OTHER))
        return usage, helped, noyaml, missing, internal, same

    def test_arms(self):
        usage, helped, noyaml, missing, internal, same = self.arms()
        for name, (code, out) in (("usage", usage), ("help", helped), ("no PyYAML", noyaml)):
            self.assertEqual(code, 2, "%s: %s" % (name, out))
            self.assertIn("CI_PARITY=UNVERIFIED (", out, name)
        self.assertEqual(missing[0], 2, missing[1])
        self.assertIn("KIND=INPUT_OR_ENVIRONMENT", missing[1])
        self.assertEqual(internal[0], 2, internal[1])
        self.assertIn("KIND=INTERNAL: TypeError: injected", internal[1])
        self.assertEqual(same, (True, True, False))

    def test_every_fix_is_needed(self):
        src = TOOL.read_text(encoding="utf-8")
        base = self.arms()
        for name, (old, new), index in (("Parser.exit", MUT_EXIT, 0), ("PyYAML line", MUT_YAML, 2),
                                        ("KIND", MUT_KIND, 4), ("same repository", MUT_SELF, 5)):
            self.assertEqual(src.count(old), 1, "mutation %r no longer applies" % name)
            mutated = src.replace(old, new)
            self.assertNotEqual(mutated, src)
            self.assertNotEqual(self.arms(mutated)[index], base[index], "undoing %s changed nothing" % name)


if __name__ == "__main__":
    unittest.main()
