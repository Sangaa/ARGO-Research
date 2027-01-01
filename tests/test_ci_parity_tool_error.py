#!/usr/bin/env python3
"""
Pins that an error of tools/ci_parity/run_workflow_steps.py itself exits 2 (UNVERIFIED), never 1 (NEW_FAILURE).

WHY. CLAUDE measured on Research #1097 (comment 8283295642) that --repo on a missing path, or --base on a
missing ref, raised from a git call inside load_steps, printed a traceback and exited 1. In this tool's own
contract 1 is NEW_FAILURE, so an operator's typo read, to anything that reads the exit code, as evidence
AGAINST the candidate. Library a-reserved-exit-code-is-also-what-a-crash-returns-20261224 (CLAUDE) names the
cause: CPython spends 1 on any uncaught exception before the tool does.

Arms: missing repo -> 2 with a CI_PARITY=UNVERIFIED line; missing base ref -> 2 with the line; a control run
where every step passes on both sides -> 0 (PARITY); a candidate that breaks a step -> 1 (NEW_FAILURE), so 1
is still reachable by the one path that should reach it. Negative test: the handler is narrowed so it no
longer catches (the edit is checked to have taken effect) and the missing-repo arm must change.

PyYAML is not needed: the tool's yaml import is served by a stub whose safe_load returns the doc under test.
"""
import contextlib, importlib.util, io, os, pathlib, subprocess, sys, tempfile, types, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "ci_parity" / "run_workflow_steps.py"
DOC = {"jobs": {"t": {"steps": [{"uses": "actions/checkout@v4"}, {"name": "no bad file", "run": "test ! -f bad"}]}}}
HANDLER = "except Exception as e:  # CRASH_IS_NOT_A_VERDICT"


def load(src=None):
    stub = types.ModuleType("yaml")
    stub.safe_load = lambda text: DOC
    saved = sys.modules.get("yaml")
    sys.modules["yaml"] = stub
    try:
        spec = importlib.util.spec_from_file_location("ci_parity_error_under_test", TOOL)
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


def run(mod, *argv):
    """(exit code or 'raised:<type>', stdout)."""
    saved = sys.argv
    sys.argv = ["x", *argv]
    out, err = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = mod.main()
            except Exception as e:
                code = "raised:" + type(e).__name__
    finally:
        sys.argv = saved
    return code, out.getvalue()


class ToolError(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        t = pathlib.Path(cls.tmp.name)
        cls.repo = t / "repo"
        (cls.repo / ".github" / "workflows").mkdir(parents=True)
        git("init", "-q", "-b", "main", str(cls.repo))
        (cls.repo / ".github" / "workflows" / "tests.yml").write_text("# stub-served\n")
        git("add", "-A", cwd=cls.repo)
        git("commit", "-q", "-m", "base", cwd=cls.repo)
        cls.base = git("rev-parse", "HEAD", cwd=cls.repo)
        (cls.repo / "bad").write_text("x\n")
        git("add", "-A", cwd=cls.repo)
        git("commit", "-q", "-m", "breaks the step", cwd=cls.repo)
        cls.bad = git("rev-parse", "HEAD", cwd=cls.repo)
        cls.missing = str(t / "no-such-repo")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def arms(self, src=None):
        mod = load(src)
        return (run(mod, "--repo", self.missing, "--base", "HEAD", "--head", "HEAD"),
                run(mod, "--repo", str(self.repo), "--base", "no-such-ref", "--head", self.base),
                run(mod, "--repo", str(self.repo), "--base", self.base, "--head", self.base),
                run(mod, "--repo", str(self.repo), "--base", self.base, "--head", self.bad))

    def test_arms(self):
        missing, bad_base, control, new_fail = self.arms()
        for name, (code, out) in (("missing repo", missing), ("missing base", bad_base)):
            self.assertEqual(code, 2, "%s: %s" % (name, out))
            self.assertIn("CI_PARITY=UNVERIFIED (tool error before a verdict", out, name)
        self.assertEqual(control[0], 0, control[1])
        self.assertIn("CI_PARITY=PARITY", control[1])
        self.assertEqual(new_fail[0], 1, new_fail[1])
        self.assertIn("CI_PARITY=NEW_FAILURE", new_fail[1])

    def test_the_handler_is_needed(self):
        src = TOOL.read_text(encoding="utf-8")
        self.assertEqual(src.count(HANDLER), 1, "mutation no longer applies")
        mutated = src.replace(HANDLER, "except ZeroDivisionError as e:  # mutated")
        self.assertNotEqual(mutated, src)
        code = self.arms(mutated)[0][0]
        self.assertNotEqual(code, 2, "narrowing the handler changed nothing")
        self.assertEqual(code, "raised:CalledProcessError")


if __name__ == "__main__":
    unittest.main()
