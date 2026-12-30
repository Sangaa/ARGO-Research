"""engine-use/lock_bundle.py: a bundle answers what git answers for one commit, and nothing else. A small repository made here stands in
for the Library; the real locks and the door's refusals are in reviews-cross-lane/argo_lock_bundle_door_20261230.py."""
import contextlib, gzip, importlib.util, io, json, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "engine-use" / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

class LockBundle(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.m, self.dir = load("lock_bundle"), Path(tmp.name)
        self.repo = self.dir / "library"
        for name, text in (("cards/b.json", "{}"), ("cards/a.json", '{"x": "كارت\\n"}\n'), ("cards/note.md", "n"), ("index/card_codes.txt", "a #x\n"), ("index/other.txt", "o"), ("tools/search.py", "pass\n")):
            (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / name).write_text(text, encoding="utf-8")
        self.git("init", "-q"); self.first = self.commit("one")
        (self.repo / "cards/a.json").write_text("{}\n\n"); self.second = self.commit("two")
        self.file = self.dir / "b.json.gz"
        self.m.make(self.repo, self.first, self.file)
        self.bundle = self.m.Bundle(self.file)
    def git(self, *a, **k):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a], cwd=self.repo, capture_output=True, check=True, **k).stdout
    def commit(self, said):
        self.git("add", "-A"); self.git("commit", "-q", "-m", said)
        return self.git("rev-parse", "HEAD").decode().strip()
    def refuses(self, word, *a, **k):
        with self.assertRaises(ValueError) as e: self.bundle.run(["git", *a], **k)
        self.assertIn(word, str(e.exception))

    def test_it_answers_the_engines_four_reads_as_git_does(self):
        batch = ("%s:cards/a.json\n%s:cards/b.json\n" % (self.first, self.first)).encode()
        for a, k in ((("ls-tree", "--name-only", self.first, "cards/"), {}), (("show", self.first + ":index/card_codes.txt"), {}),
                     (("show", self.first + ":tools/search.py"), {}), (("cat-file", "--batch"), {"input": batch})):
            with self.subTest(a):
                self.assertEqual(self.bundle.run(["git", *a], cwd="nowhere", capture_output=True, check=True, **k).stdout, self.git(*a, **k))
    def test_it_holds_only_what_the_engine_reads(self):
        self.assertEqual(len(self.bundle.objects), 9)  # commit, root, three folders, two cards, the codes, the search
        self.refuses("no object", "show", self.first + ":index/other.txt")
    def test_another_commit_is_refused_by_name_even_when_its_files_are_there(self):
        self.refuses("the lock asked for is " + self.second, "show", self.second + ":tools/search.py")
    def test_a_bundle_renamed_to_another_commit_is_refused(self):
        self.bundle.lock = self.second
        self.refuses("no object " + self.second, "show", self.second + ":tools/search.py")
    def test_changed_bytes_are_refused(self):
        blob = self.git("rev-parse", self.first + ":cards/a.json").decode().strip()
        self.bundle.objects[blob] = self.bundle.objects[self.git("rev-parse", self.first + ":cards/b.json").decode().strip()]
        self.refuses("does not hash to its name", "show", self.first + ":cards/a.json")
    def test_a_folder_is_not_read_as_a_file(self):
        self.refuses("is a tree, not a blob", "show", self.first + ":cards")
    def test_nothing_else_is_answered_or_run(self):
        self.refuses("does not answer", "push")
        self.refuses("does not answer", "ls-tree", "--name-only", self.first, "cards")
        with self.assertRaises(ValueError): self.bundle.run(["gh", "api"])
    def test_a_short_name_is_not_bundled(self):
        with self.assertRaises(SystemExit): self.m.make(self.repo, self.first[:8], self.dir / "short.gz")
        self.assertFalse((self.dir / "short.gz").exists())

class Door(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir, self.m, self.seen = Path(tmp.name), load("use_engine"), []
        with gzip.open(self.dir / "b.gz", "wt") as f: json.dump({"lock": "x", "objects": {}}, f)
        test = self
        class Runner:
            subprocess, __file__ = subprocess, __file__
            engine_blobs, git_blob = staticmethod(dict), staticmethod(lambda b: "b")
            def lay(self, eng, lib):
                test.seen.append(self.subprocess)
                raise ValueError("stop here")
        self.m.runner = Runner
    def open(self, *source):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            self.m.main(["open", "--use", str(self.dir / "u.json"), "--seat", "S", "--work", "w", "--need", "n", "--relevant-if", "r", *source])
        return e.exception.code
    def test_the_runner_reads_from_the_bundle_only_when_one_is_given(self):
        self.assertIn("stop here", self.open("--bundle", str(self.dir / "b.gz")))
        self.assertIn("stop here", self.open("--library", "."))
        self.assertEqual([getattr(s, "lock", None) for s in self.seen], ["x", None])
        self.assertIs(self.seen[1], subprocess)
    def test_a_file_that_is_no_bundle_is_a_refusal_and_not_a_crash(self):
        (self.dir / "junk").write_bytes(b"junk")
        self.assertIn("REFUSED (nothing was written)", self.open("--bundle", str(self.dir / "junk")))
        self.assertEqual(self.seen, [])
    def test_one_source_and_not_two_or_none(self):
        for source in (("--bundle", "b", "--library", "."), ()):
            self.assertEqual(self.open(*source), 2)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e: self.m.main(["pool", "--bundle", "b", "--at", "x"])
        self.assertEqual(e.exception.code, 2)

if __name__ == "__main__":
    unittest.main()
