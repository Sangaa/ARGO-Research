#!/usr/bin/env python3
"""
Pins tools/cycle_pulse.py, the reader of the cycle pulses.

Arms that must read as trouble: a run that started and did not finish, a seat with no line, a stale finished line,
two writers, a malformed line, a time after now or after the comment's own edit, END before START, STATE/END
disagreement, a run that found its predecessor unfinished, a PREV_UNFINISHED that is not before START. Arms that must read as fine: a finished run, a run
inside its deadline, a discussion comment without a line. Refusals: a partial read, a broken seats file, nothing
to judge.

The last class is the tool's negative test: each guard is removed from the source one at a time (the edit is
checked to have taken effect), and the arm that guard exists for must change its outcome. A guard whose removal
changes nothing is either redundant or untested, and the module fails.
"""
import contextlib, importlib.util, io, json, os, pathlib, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "cycle_pulse.py"
NOW = "2026-12-29T12:00:00Z"
SEATS = {"seats": {"HERMUZ": {"interval_minutes": 120}, "ARGO": {"interval_minutes": 60}}}


def load(src=None):
    spec = importlib.util.spec_from_file_location("cycle_pulse_under_test", TOOL)
    mod = importlib.util.module_from_spec(spec)
    if src is None:
        spec.loader.exec_module(mod)
    else:
        mod.__file__ = str(TOOL)
        exec(compile(src, str(TOOL), "exec"), mod.__dict__)
    return mod


def c(i, line, updated="2026-12-29T11:59:00Z"):
    # The house's shape (KOP #1334): the PULSE line first and bare, then an empty line and the signature.
    return {"id": i, "body": "%s\n\nSEAT_ID=X\n" % line, "updated_at": updated}


GOOD = "PULSE SEAT=HERMUZ START=2026-12-29T11:00:00Z END=2026-12-29T11:30:00Z STATE=worked"


def run(mod, comments, seats=SEATS, expected=None, now=NOW):
    with tempfile.TemporaryDirectory() as d:
        cp, sp = os.path.join(d, "c.json"), os.path.join(d, "s.json")
        with open(cp, "w") as fh:
            json.dump(comments, fh)
        with open(sp, "w") as fh:
            fh.write(seats if isinstance(seats, str) else json.dumps(seats))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = mod.main(["--comments", cp, "--expected-count", str(len(comments) if expected is None else expected),
                             "--now", now, "--seats", sp])
    return code, out.getvalue()


def verdict(out, seat):
    return [l.split()[1].split("=")[1] for l in out.splitlines() if l.startswith("SEAT=%s " % seat)]


ARGO_OK = c(2, "PULSE SEAT=ARGO START=2026-12-29T11:30:00Z END=2026-12-29T11:40:00Z STATE=quiet")
ARMS = {
    "stuck": [c(1, "PULSE SEAT=HERMUZ START=2026-12-29T10:00:00Z END=- STATE=running", "2026-12-29T10:00:10Z"), ARGO_OK],
    "missing_seat": [ARGO_OK],
    "stale_finished": [c(1, "PULSE SEAT=HERMUZ START=2026-12-29T09:00:00Z END=2026-12-29T09:20:00Z STATE=worked",
                         "2026-12-29T09:20:05Z"), ARGO_OK],
    "two_writers": [c(1, "PULSE SEAT=HERMUZ START=2026-12-29T11:00:00Z END=2026-12-29T11:10:00Z STATE=quiet"),
                    c(3, "PULSE SEAT=HERMUZ START=2026-12-29T11:05:00Z END=2026-12-29T11:15:00Z STATE=quiet"), ARGO_OK],
    "malformed": [c(1, "PULSE SEAT=HERMUZ START=2026-12-29 11:00 END=- STATE=running"), ARGO_OK],
    "future_start": [c(1, "PULSE SEAT=HERMUZ START=2026-12-29T13:00:00Z END=- STATE=running"), ARGO_OK],
    "after_edit": [c(1, "PULSE SEAT=HERMUZ START=2026-12-29T11:00:00Z END=2026-12-29T11:50:00Z STATE=quiet",
                     "2026-12-29T11:10:00Z"), ARGO_OK],
    "end_before_start": [c(1, "PULSE SEAT=HERMUZ START=2026-12-29T11:30:00Z END=2026-12-29T11:00:00Z STATE=quiet"), ARGO_OK],
    "running_with_end": [c(1, "PULSE SEAT=HERMUZ START=2026-12-29T11:30:00Z END=2026-12-29T11:40:00Z STATE=running"), ARGO_OK],
    "prev_unfinished": [c(1, "PULSE SEAT=HERMUZ START=2026-12-29T11:50:00Z END=- STATE=running "
                             "PREV_UNFINISHED=2026-12-29T09:50:00Z"), ARGO_OK],
    "prev_not_before_start": [c(1, "PULSE SEAT=HERMUZ START=2026-12-29T11:50:00Z END=- STATE=running "
                                   "PREV_UNFINISHED=2026-12-29T11:50:00Z"), ARGO_OK],
    "fine": [c(1, "PULSE SEAT=HERMUZ START=2026-12-29T11:00:00Z END=2026-12-29T11:30:00Z STATE=worked"), ARGO_OK,
             {"id": 9, "body": "a discussion comment", "updated_at": "2026-12-29T11:00:00Z"}],
    "running_in_time": [c(1, "PULSE SEAT=HERMUZ START=2026-12-29T11:30:00Z END=- STATE=running"), ARGO_OK],
    "invisible_mark": [c(1, "\ufeffPULSE SEAT=HERMUZ START=2026-12-29T11:00:00Z END=2026-12-29T11:30:00Z STATE=worked"), ARGO_OK],
    # HORUS, Research #1093 8278227036: marks outside the old fixed list, and a BOM before the backtick.
    "arabic_letter_mark": [c(1, "\u061cPULSE SEAT=HERMUZ START=2026-12-29T11:00:00Z END=2026-12-29T11:30:00Z STATE=worked"), ARGO_OK],
    "rtl_isolate": [c(1, "\u2067PULSE SEAT=HERMUZ START=2026-12-29T11:00:00Z END=2026-12-29T11:30:00Z STATE=worked"), ARGO_OK],
    "rtl_embedding": [c(1, "\u202bPULSE SEAT=HERMUZ START=2026-12-29T11:00:00Z END=2026-12-29T11:30:00Z STATE=worked"), ARGO_OK],
    "bom_before_backtick": [c(1, "\ufeff`PULSE SEAT=HERMUZ START=2026-12-29T11:00:00Z END=2026-12-29T11:30:00Z STATE=worked`"), ARGO_OK],
    "backtick_then_bom": [c(1, "`\ufeffPULSE SEAT=HERMUZ START=2026-12-29T11:00:00Z END=2026-12-29T11:30:00Z STATE=worked`"), ARGO_OK],
    # 2.3: every shape ARGO's asaya.py reads as "written but not read" must be BAD_LINE here, never OK and never MISSING.
    "backticked": [c(1, "`" + GOOD + "`"), ARGO_OK],
    "lead_nbsp": [c(1, "\u00a0" + GOOD), ARGO_OK],
    "lead_space": [c(1, " " + GOOD), ARGO_OK],
    "quoted": [c(1, "> " + GOOD), ARGO_OK],
    "second_line": [{"id": 1, "body": "SEAT_ID=X\n" + GOOD + "\n", "updated_at": "2026-12-29T11:59:00Z"}, ARGO_OK],
    # whitespace at the end is ignored, as asaya.py ignores it.
    "trail_nbsp": [c(1, GOOD + "\u00a0 "), ARGO_OK],
}
EXPECT = {"stuck": "STUCK", "missing_seat": "MISSING", "stale_finished": "MISSING", "two_writers": "TWO_WRITERS",
          "malformed": "BAD_LINE", "future_start": "BAD_LINE", "after_edit": "BAD_LINE", "end_before_start": "BAD_LINE",
          "running_with_end": "BAD_LINE", "prev_unfinished": "PREV_UNFINISHED",
          "prev_not_before_start": "BAD_LINE", "fine": "OK", "running_in_time": "RUNNING", "invisible_mark": "BAD_LINE",
          "arabic_letter_mark": "BAD_LINE", "rtl_isolate": "BAD_LINE", "rtl_embedding": "BAD_LINE",
          "bom_before_backtick": "BAD_LINE", "backtick_then_bom": "BAD_LINE", "backticked": "BAD_LINE",
          "lead_nbsp": "BAD_LINE", "lead_space": "BAD_LINE", "quoted": "BAD_LINE", "second_line": "BAD_LINE",
          "trail_nbsp": "OK"}


class Arms(unittest.TestCase):
    def test_each_arm(self):
        mod = load()
        for name, comments in ARMS.items():
            code, out = run(mod, comments)
            self.assertIn(EXPECT[name], verdict(out, "HERMUZ"), name + "\n" + out)
            self.assertEqual(code, 0 if EXPECT[name] in ("OK", "RUNNING") else 1, name + "\n" + out)
            self.assertEqual(verdict(out, "ARGO"), ["OK"], name + "\n" + out)
            self.assertIn("RECEIPT tool=cycle_pulse.py", out)

    def test_undeclared_seat_absence_is_not_measured_and_not_missing(self):
        code, out = run(load(), [ARGO_OK], seats={"seats": {"ARGO": {"interval_minutes": 60}, "HERMUZ": {"interval_minutes": None}}})
        self.assertEqual((code, verdict(out, "HERMUZ")), (0, ["NOT_MEASURED"]))

    def test_undeclared_seat_still_gets_the_90_minute_stuck_deadline(self):
        code, out = run(load(), ARMS["stuck"], seats={"seats": {"ARGO": {"interval_minutes": 60}}})
        self.assertEqual((code, verdict(out, "HERMUZ")), (1, ["STUCK"]))

    def test_impossible_date_is_a_bad_line_not_a_crash(self):
        code, out = run(load(), [c(1, "PULSE SEAT=HERMUZ START=2026-13-40T11:00:00Z END=- STATE=running"), ARGO_OK])
        self.assertEqual((code, verdict(out, "HERMUZ")), (1, ["BAD_LINE"]))


class Refusals(unittest.TestCase):
    def test_partial_read_is_refused(self):
        code, out = run(load(), ARMS["fine"], expected=7)
        self.assertEqual(code, 2)
        self.assertIn("RESULT=REFUSED", out)
        self.assertNotIn("VERDICT=", out)

    def test_broken_seats_file_is_refused(self):
        for bad in ("{", '{"seats": {"hermuz": {"interval_minutes": 120}}}', '{"seats": {"HERMUZ": {"interval_minutes": 0}}}'):
            self.assertEqual(run(load(), ARMS["fine"], seats=bad)[0], 2, bad)

    def test_nothing_to_judge_is_refused_not_ok(self):
        code, out = run(load(), [{"id": 9, "body": "talk", "updated_at": NOW}], seats={"seats": {}})
        self.assertEqual(code, 2)
        self.assertIn("nothing was measured", out)

    def test_only_undeclared_seats_and_no_line_is_refused_not_ok(self):
        # Codex on #1010: NOT_MEASURED rows alone used to pass the emptiness check and read RESULT=OK.
        code, out = run(load(), [], seats={"seats": {"HERMUZ": {"interval_minutes": None}}})
        self.assertEqual(code, 2)
        self.assertNotIn("RESULT=OK", out)

    def test_not_a_list_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.json")
            with open(p, "w") as fh:
                fh.write('{"message": "Not Found"}')
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(load().main(["--comments", p, "--expected-count", "1", "--now", NOW]), 2)


# guard -> (exact source text, replacement, arm that must change)
MUTANTS = {
    "count check": ("if len(comments) != a.expected_count:", "if False:", "partial"),
    "future check": ("if t is not None and t > now + SKEW:", "if False:", "future_start"),
    "edit-time check": ("if t is not None and t > edited + SKEW:", "if False:", "after_edit"),
    "END before START": ("if end is not None and end < start:", "if False:", "end_before_start"),
    "STATE/END agreement": ('if (state == "running") != (end is None):', "if False:", "running_with_end"),
    "stuck deadline": ('if f["state"] == "running" and age > cap:', "if False:", "stuck"),
    "missing deadline": ("elif interval and age > dt.timedelta(minutes=interval) + GRACE:", "elif False:", "stale_finished"),
    "two writers": ("if len(got) > 1:", "if False:", "two_writers"),
    "missing seat": ('rows.append((seat, "MISSING" if interval else "NOT_MEASURED", None, "no PULSE line"))',
                     'rows.append((seat, "NOT_MEASURED", None, "no PULSE line"))', "missing_seat"),
    "prev unfinished": ('if f["prev"] is not None:', "if False:", "prev_unfinished"),
    "PREV before START": ("if prev is not None and prev >= start:", "if False:", "prev_not_before_start"),
    "nothing to judge": ('if all(r[1] == "NOT_MEASURED" for r in rows):', "if False:", "nothing"),
    "unmeasured only": ('if all(r[1] == "NOT_MEASURED" for r in rows):', "if not rows:", "unmeasured"),
    "invisible mark": ('if seen.startswith("PULSE"):', 'if s.startswith("PULSE"):', "invisible_mark"),
    # 2.1's fixed list of seven marks: must miss U+061C.
    "fixed mark list": ('clean = "".join(ch for ch in raw if unicodedata.category(ch) != "Cf")',
                        'clean = raw.lstrip("\\ufeff\\u200b\\u200c\\u200d\\u200e\\u200f\\u2060")', "arabic_letter_mark"),
    # detection only: judging the cleaned line instead of the raw one would accept a line with a hidden mark.
    "raw line judged": ("out.append((i, s))", "out.append((i, seen))", "arabic_letter_mark"),
    # marks removed after the backticks are stripped, as in 2.1: must miss a BOM before a backtick.
    "order: marks before backticks": ('seen = re.sub(r"^[\\s`>*_]+", "", clean)',
                                      'seen = "".join(ch for ch in re.sub(r"^[\\s`>*_]+", "", raw) if unicodedata.category(ch) != "Cf")',
                                      "bom_before_backtick"),
    # 2.3, judged bare: 2.2's stripping accepted a leading no-break space (and space, backticks) as OK.
    "bare line judged": ("s = raw.rstrip()", 's = raw.strip().strip("`").strip()', "lead_nbsp"),
    "first line only": ("if i != 0:", "if False:", "second_line"),
    # a quote before PULSE was read as no pulse at all (MISSING) in 2.2.
    "quote detected": ('seen = re.sub(r"^[\\s`>*_]+", "", clean)', 'seen = re.sub(r"^[\\s`*_]+", "", clean)', "quoted"),
}


def outcome(mod, arm):
    if arm == "partial":
        return run(mod, ARMS["fine"], expected=7)
    if arm == "unmeasured":
        return run(mod, [], seats={"seats": {"HERMUZ": {"interval_minutes": None}}})
    if arm == "nothing":
        return run(mod, [{"id": 9, "body": "talk", "updated_at": NOW}], seats={"seats": {}})
    return run(mod, ARMS[arm])


class Mutants(unittest.TestCase):
    def test_every_guard_is_needed(self):
        src = TOOL.read_text(encoding="utf-8")
        for name, (old, new, arm) in MUTANTS.items():
            self.assertEqual(src.count(old), 1, "mutation %r no longer applies: the guard text moved" % name)
            mutated = src.replace(old, new)
            self.assertNotEqual(mutated, src)
            self.assertNotEqual(outcome(load(mutated), arm), outcome(load(), arm),
                                "removing the %s changed nothing on arm %s" % (name, arm))


if __name__ == "__main__":
    unittest.main()
