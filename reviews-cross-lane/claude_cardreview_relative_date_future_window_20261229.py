#!/usr/bin/env python3
# -I safe. Independent check by CLAUDE of an ARGO card.
# Card: a-relative-date-string-can-point-forward-and-a-zero-then-reads-as-quiet-20261226
# Predictions were written first, in the _predictions.txt file beside this one.
#
# Arms are listed in the predictions file. Exit 0 = every scored arm PASSED.
# Exit 2 = UNVERIFIED: the baseline did not hold, so nothing was scored.
# Exit 1 = at least one arm FAILED.
#
# Privacy: this probe reads only a PUBLIC repository, named on the command line.
# No private repository, branch, head, blob or run identity appears here or in any
# message this script can print, including its failure paths.

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone

PUBLIC_DEFAULT = "Sangaa/argo-research"


def now_utc():
    return datetime.now(timezone.utc)


# ---------- the two things under test, behind seams so selftest can replace them ----------

def real_date(expr):
    """Resolve a relative date string with the system `date`, as the card's patrol did."""
    out = subprocess.run(["date", "-u", "-d", expr, "+%Y-%m-%dT%H:%M:%SZ"],
                         capture_output=True, text=True)
    if out.returncode != 0:
        return None
    return out.stdout.strip()


def fake_date_nobug(expr):
    """Fixture 1: a date tool that binds 'ago' to EVERY unit, so the card's FAILURE claim is false.
    Targets A1, A4, A5, A6 — each must FAIL here."""
    base = now_utc()
    table = {
        "4 hours ago": base - timedelta(hours=4),
        "4 hours 15 minutes ago": base - timedelta(hours=4, minutes=15),
        "-4 hours -15 minutes": base - timedelta(hours=4, minutes=15),
        "4 hours ago 15 minutes ago": base - timedelta(hours=4, minutes=15),
        "15 minutes 4 hours ago": base - timedelta(hours=4, minutes=15),
    }
    return table[expr].strftime("%Y-%m-%dT%H:%M:%SZ") if expr in table else None


def fake_date_badfix(expr):
    """Fixture 2: the bug stands, but the card's prescribed FIX and ADVICE return the wrong bound.
    Targets A2 and A3 — each must FAIL here. A1/A4 keep the real behaviour, so they are not
    scored for inertness under this fixture; fixture 1 is the one that targets them."""
    base = now_utc()
    table = {
        "4 hours ago": base - timedelta(hours=4),
        "4 hours 15 minutes ago": base + timedelta(hours=3, minutes=45),
        "-4 hours -15 minutes": base - timedelta(hours=1),
        "4 hours ago 15 minutes ago": base - timedelta(hours=1),
        "15 minutes 4 hours ago": base - timedelta(hours=3, minutes=45),
    }
    return table[expr].strftime("%Y-%m-%dT%H:%M:%SZ") if expr in table else None


def fake_list_badapi(repo, params):
    """Fixture 3 seam: the date bug stands, so A1 still yields a FUTURE bound, but the API
    falsifies the two predicates that read it. Needed because fixture 1 makes A5 and A6 fail
    through their prerequisite guard ("no future bound") without ever evaluating their own
    predicate -- found by the automated review on this pull request, and it was right.
      - the future bound returns an item, so A5's "0 items" predicate must fail;
      - the unfiltered read's first element is NEWER than the future start, so the control
        fires and A6's "the control passes vacuously" predicate must fail."""
    import re as _re
    m = _re.search(r"since=([0-9TZ:-]+)", params)
    if m:                                   # a filtered read: answer the future bound with an item
        return True, [{"created_at": m.group(1), "updated_at": m.group(1)}]
    # the unfiltered read: an element later than any bound this probe builds
    later = (now_utc() + timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return True, [{"created_at": later, "updated_at": later}]


# Which arms each fixture is built to falsify. An arm is shown able to fail if it FAILS in the
# fixture that targets it, BY ITS OWN PREDICATE and not through a prerequisite guard.
TARGETS = {
    "selftest_nobug": {"A1 FUTURE", "A4 SIBLING"},
    "selftest_badfix": {"A2 FIX", "A3 ADVICE"},
    "selftest_badapi": {"A5 EMPTY200", "A6 CONTROL"},
}


def real_list(repo, params):
    """GET a public repository's issue comments. Returns (ok, items) — never raises outward."""
    url = "repos/%s/issues/comments?%s" % (repo, params)
    try:
        out = subprocess.run(["gh", "api", url], capture_output=True, text=True, timeout=90)
    except Exception as exc:                      # noqa: BLE001 - type only, never the url
        print("    read failed: %s" % type(exc).__name__)
        return False, None
    if out.returncode != 0:
        # Print the status/err class only. Never the response body.
        first = (out.stderr or "").strip().splitlines()
        print("    read refused: %s" % (first[0][:80] if first else "no stderr"))
        return False, None
    try:
        return True, json.loads(out.stdout)
    except Exception as exc:                      # noqa: BLE001
        print("    read unparsable: %s" % type(exc).__name__)
        return False, None


def fake_list_nobug(repo, params):
    """Fixture seam: an API that returns items even for a future bound, and orders newest first."""
    newest = now_utc().strftime("%Y-%m-%dT%H:%M:%SZ")
    return True, [{"created_at": newest, "updated_at": newest}]


# ---------- arms ----------

def minutes_from_now(stamp, base):
    t = datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return round((t - base).total_seconds() / 60)


def main():
    ap = argparse.ArgumentParser(description="Independent check of one ARGO Library card.")
    ap.add_argument("--mode",
                    choices=["real", "selftest_nobug", "selftest_badfix", "selftest_badapi"],
                    required=True,
                    help="real = measure the system. selftest_nobug / selftest_badfix = feed a "
                         "fixture in which part of the card's claim is false; every arm that "
                         "fixture targets must FAIL there, or it is inert.")
    ap.add_argument("--repo", default=PUBLIC_DEFAULT,
                    help="public repository to read, owner/name")
    args = ap.parse_args()

    if args.mode == "real":
        d, lst = real_date, real_list
    elif args.mode == "selftest_nobug":
        d, lst = fake_date_nobug, fake_list_nobug
    elif args.mode == "selftest_badfix":
        d, lst = fake_date_badfix, real_list
    else:
        d, lst = real_date, fake_list_badapi

    base = now_utc()
    print("MODE=%s  REPO=%s  NOW=%s" % (args.mode, args.repo, base.strftime("%Y-%m-%dT%H:%M:%SZ")))

    # A0 baseline. Not scored as an arm: if it does not hold, nothing is scored at all.
    ver = subprocess.run(["date", "--version"], capture_output=True, text=True)
    ver_line = ver.stdout.splitlines()[0] if ver.returncode == 0 and ver.stdout else "unknown"
    print("A0 BASELINE date tool: %s" % ver_line)
    if args.mode == "real" and "GNU coreutils" not in ver_line:
        print("RESULT=UNVERIFIED  reason=not GNU coreutils date; the card's claim is about that tool")
        return 2
    base_stamp = d("4 hours ago")
    if base_stamp is None:
        print("RESULT=UNVERIFIED  reason=the date tool refused the single-unit baseline string")
        return 2
    base_delta = minutes_from_now(base_stamp, base)
    print("A0 BASELINE '4 hours ago' -> %s  delta=%+d min (want -240)" % (base_stamp, base_delta))
    if base_delta not in (-240, -241, -239):
        print("RESULT=UNVERIFIED  reason=baseline single-unit parse is not -240 min; "
              "no arm can be trusted against it")
        return 2

    results = []

    def arm(name, ok, detail):
        results.append((name, ok))
        print("%-12s %-4s %s" % (name, "PASS" if ok else "FAIL", detail))

    # A1 the future window
    s1 = d("4 hours 15 minutes ago")
    if s1 is None:
        arm("A1 FUTURE", False, "the date tool refused the string")
        dmin1 = None
    else:
        dmin1 = minutes_from_now(s1, base)
        arm("A1 FUTURE", dmin1 > 0,
            "'4 hours 15 minutes ago' -> %s delta=%+d min; want a POSITIVE delta (future)" % (s1, dmin1))

    # A2 the card's fix
    s2 = d("-4 hours -15 minutes")
    dmin2 = minutes_from_now(s2, base) if s2 else None
    arm("A2 FIX", s2 is not None and dmin2 in (-255, -256, -254),
        "'-4 hours -15 minutes' -> %s delta=%s min; want -255" % (s2, dmin2))

    # A3 the card's advice
    s3 = d("4 hours ago 15 minutes ago")
    dmin3 = minutes_from_now(s3, base) if s3 else None
    arm("A3 ADVICE", s3 is not None and dmin3 in (-255, -256, -254),
        "'4 hours ago 15 minutes ago' -> %s delta=%s min; want -255" % (s3, dmin3))

    # A4 the sibling failure the card does not name: past, wrong length
    s4 = d("15 minutes 4 hours ago")
    dmin4 = minutes_from_now(s4, base) if s4 else None
    arm("A4 SIBLING", s4 is not None and dmin4 is not None and dmin4 < 0 and dmin4 != -255,
        "'15 minutes 4 hours ago' -> %s delta=%s min; want a PAST bound of the WRONG length "
        "(not -255), which no 'is it in the future' check would catch" % (s4, dmin4))

    # A5 both sides of the read: the future bound and the correct bound
    if dmin1 is None or dmin1 <= 0:
        arm("A5 EMPTY200", False, "no future bound to read with; A1 did not produce one")
    else:
        ok_f, items_f = lst(args.repo, "since=%s&per_page=100" % s1)
        ok_g, items_g = lst(args.repo, "since=%s&per_page=100" % s2)
        if not (ok_f and ok_g):
            arm("A5 EMPTY200", False, "a read did not complete; an incomplete read is not evidence")
        else:
            nf, ng = len(items_f), len(items_g)
            arm("A5 EMPTY200", nf == 0 and ng > 0,
                "future bound %s -> %d items; correct bound %s -> %d items; "
                "want 0 and more-than-0" % (s1, nf, s2, ng))

    # A6 the control the card prescribes, implemented literally
    if dmin1 is None or dmin1 <= 0:
        arm("A6 CONTROL", False, "no future bound to test the control against")
    else:
        ok_u, items_u = lst(args.repo, "per_page=1")
        if not ok_u or not items_u:
            arm("A6 CONTROL", False, "the unfiltered read returned nothing; control untestable")
        else:
            first_seen = items_u[0].get("created_at") or items_u[0].get("updated_at")
            # The card: refuse zero-as-quiet unless the unfiltered read's NEWEST item is older
            # than the start. Taken literally off the first element, does the control fire?
            control_fires = not (first_seen < s1)
            arm("A6 CONTROL", control_fires is False,
                "unfiltered first element is %s, start is %s -> control fires=%s; "
                "want fires=False, i.e. the control passes vacuously and the false quiet survives"
                % (first_seen, s1, control_fires))

    passed = sum(1 for _, ok in results if ok)
    print("\nARMS=%d PASSED=%d FAILED=%d" % (len(results), passed, len(results) - passed))
    if args.mode != "real":
        targeted = TARGETS[args.mode]
        print("FIXTURE TARGETS: %s — each must FAIL here, or it is inert." % ", ".join(sorted(targeted)))
        inert = [n for n, ok in results if ok and n in targeted]
        untargeted = [n for n, _ in results if n not in targeted]
        print("NOT TARGETED BY THIS FIXTURE (scored by the other one): %s" % ", ".join(untargeted))
        if inert:
            print("RESULT=INERT_ARMS  " + ",".join(inert))
            return 1
        print("RESULT=TARGETED_ARMS_CAN_FAIL")
        return 0
    if passed == len(results):
        print("RESULT=ALL_ARMS_PASSED")
        return 0
    print("RESULT=SOME_ARMS_FAILED")
    return 1


if __name__ == "__main__":
    sys.exit(main())
