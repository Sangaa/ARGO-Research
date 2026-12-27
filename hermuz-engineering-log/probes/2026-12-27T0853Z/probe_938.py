"""HERMUZ probe for Research #938 (engine-use close). Run: python3 -I -B probe_938.py <research root>"""
import importlib.util, sys, unittest, io, contextlib, shutil, tempfile, json
from pathlib import Path
R = Path(sys.argv[1]).resolve()
def load_tests(src_dir):
    spec = importlib.util.spec_from_file_location("t", src_dir / "tests/test_engine_use.py")
    t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t); return t
def run(t, names):
    s = unittest.TestSuite(t.Use(n) for n in names)
    r = unittest.TextTestRunner(stream=io.StringIO()).run(s)
    return len(r.failures) + len(r.errors), r.testsRun
NAMES = ["test_a_found_use_whose_replay_fails_still_closes_and_says_so", "test_a_full_use_whose_replay_fails_still_closes_and_says_so"]
t = load_tests(R)
print("1 head as is: fail/run =", run(t, NAMES))
# 2 mutant: remove the REPLAY_FAILED catch (except ValueError -> except ZeroDivisionError)
with tempfile.TemporaryDirectory() as d:
    d = Path(d); (d / "engine-use").mkdir(); (d / "tests").mkdir()
    src = (R / "engine-use/use_engine.py").read_text()
    mut = src.replace("except ValueError as e:  # a finished use", "except ZeroDivisionError as e:  # a finished use")
    assert mut != src, "mutation did not take effect"
    (d / "engine-use/use_engine.py").write_text(mut)
    tt = (R / "tests/test_engine_use.py").read_text()
    (d / "tests/test_engine_use.py").write_text(tt)
    t2 = load_tests(d)
    print("2 mutant without the catch: fail/run =", run(t2, NAMES), "(must be >0)")
# 3 a replay that fails with another error type (receipt shape changed: KeyError)
class P(t.Use):
    def test_keyerror(self):
        self.ask(); self.look("RELEVANT")
        def boom(tr): raise KeyError("selection")
        t.Engine.trail_receipt = staticmethod(boom)
        out = []
        for args in ([], ["--stopped", "replay broke"]):
            try: self.close(*args); out.append("CLOSED")
            except SystemExit as e: out.append("REFUSED exit %s" % e.code)
            except Exception as e: out.append("CRASH %s" % type(e).__name__)
        print("3 finished use, replay raises KeyError: close ->", out[0], "| close --stopped ->", out[1])
        print("  file outcome after both:", json.loads(self.file.read_text()).get("outcome"))
r = unittest.TextTestRunner(stream=io.StringIO()).run(unittest.TestSuite([P("test_keyerror")]))
