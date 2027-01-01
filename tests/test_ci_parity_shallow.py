#!/usr/bin/env python3
"""
Pins the shallow-clone refusal of tools/ci_parity/run_workflow_steps.py.

WHY. Three times (HERMUZ logs 2026-12-21, 2026-12-22, 2027-01-01) a local parity run on a shallow clone
turned steps red on BASE and ended UNVERIFIED after about twelve minutes, although the fix was written in
Library a-shallow-clone-turns-ci-parity-into-unverified-20261222. The tool now refuses first, when the
workflow itself checks out with fetch-depth: 0.

Arms: shallow + fetch-depth 0 refuses; full clone does not; shallow + default depth does not; shallow + a
checkout of another repository with fetch-depth 0 does not; main() returns 2 with the reason before running
any step. Negative test: each part of the condition is removed from the source (the edit is checked to have
taken effect) and its arm must change.

PyYAML is not needed here: the tool's yaml import is served by a stub whose safe_load returns the doc under
test, so the test cannot pass by the tool exiting 2 for a missing PyYAML.
"""
import contextlib, importlib.util, io, os, pathlib, subprocess, sys, tempfile, types, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "ci_parity" / "run_workflow_steps.py"
FULL = {"jobs": {"t": {"steps": [{"uses": "actions/checkout@v4", "with": {"fetch-depth": 0}},
                                 {"name": "x", "run": "true"}]}}}
DEFAULT = {"jobs": {"t": {"steps": [{"uses": "actions/checkout@v4"}, {"name": "x", "run": "true"}]}}}
OTHER = {"jobs": {"t": {"steps": [{"uses": "actions/checkout@v4"},
                                  {"uses": "actions/checkout@v4", "with": {"repository": "o/r", "fetch-depth": 0}},
                                  {"name": "x", "run": "true"}]}}}
COND_SHALLOW = 'git(repo, "rev-parse", "--is-shallow-repository") == "true"'
COND_DEPTH = 'str(w.get("fetch-depth", "1")) == "0"'
COND_REPO = 'and checks_out_this_repository(w)'


def load(doc, src=None):
    stub = types.ModuleType("yaml")
    stub.safe_load = lambda text: doc
    saved = sys.modules.get("yaml")
    sys.modules["yaml"] = stub
    try:
        spec = importlib.util.spec_from_file_location("ci_parity_under_test", TOOL)
        mod = importlib.util.module_from_spec(spec)
        if src is None:
            spec.loader.exec_module(mod)
        else:
            mod.__file__ = str(TOOL)
            exec(compile(src, str(TOOL), "exec"), mod.__dict__)
        return mod
    finally:
        if saved is None:
            sys.modules.pop("yaml", None)
        else:
            sys.modules["yaml"] = saved


def git(*args, cwd=None):
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@invalid", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@invalid"}
    return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True).stdout.strip()


class Shallow(unittest.TestCase):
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
        cls.shallow, cls.full = t / "shallow", t / "full"
        git("clone", "-q", "--depth", "1", "file://%s" % origin, str(cls.shallow))
        git("clone", "-q", "file://%s" % origin, str(cls.full))
        assert git("rev-parse", "--is-shallow-repository", cwd=cls.shallow) == "true"
        assert git("rev-parse", "--is-shallow-repository", cwd=cls.full) == "false"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def arms(self, src=None):
        """(shallow+full-depth, full clone, shallow+default depth, shallow+other repository) -> refused?"""
        return tuple(load(d, src).shallow_refusal(r, d) is not None for r, d in
                     ((self.shallow, FULL), (self.full, FULL), (self.shallow, DEFAULT), (self.shallow, OTHER)))

    def test_arms(self):
        self.assertEqual(self.arms(), (True, False, False, False))
        self.assertIn("fetch --unshallow", load(FULL).shallow_refusal(self.shallow, FULL))

    def test_main_refuses_before_any_step(self):
        mod = load(FULL)
        argv = sys.argv
        sys.argv = ["x", "--repo", str(self.shallow), "--base", "HEAD", "--head", "HEAD"]
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                code = mod.main()
        finally:
            sys.argv = argv
        self.assertEqual(code, 2, buf.getvalue())
        self.assertIn("shallow clone", buf.getvalue())
        self.assertNotIn("candidate", buf.getvalue())  # refused before the candidate is built or any step runs

    def test_every_part_is_needed(self):
        src = TOOL.read_text(encoding="utf-8")
        for name, old, new in (("shallow check", COND_SHALLOW, "False"), ("depth check", COND_DEPTH, "True"),
                               ("own repository", COND_REPO, "and True")):
            self.assertEqual(src.count(old), 1, "mutation %r no longer applies" % name)
            mutated = src.replace(old, new)
            self.assertNotEqual(mutated, src)
            self.assertNotEqual(self.arms(mutated), self.arms(), "removing the %s changed nothing" % name)


if __name__ == "__main__":
    unittest.main()
