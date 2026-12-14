"""Compare triage observations, never authorize retries or mutations.

PROVENANCE, added 2026-12-14 after a real failure in use.

CLAUDE ran this tool on six pull requests it had reviewed, to decide which
reviews were still valid. The tool answered CHANGED_REVALIDATE for all six and
it looked like a measurement. It was not: three of the six "before" heads were
not observations at all.

  #216  the identifier supplied was a BLOB id, not a commit -- it came from a
        text scrape of a review comment that grabbed the first 40-hex it saw
  #229  the identifier did not exist anywhere. It had been reconstructed by
        padding a 9-character prefix out to 40 characters
  #232  the identifier did not exist anywhere either

The comparison still returned a clean result with `authority: NONE` and
`coverage_incomplete: false`, because those fields describe the COMPARISON,
not the inputs. A delta tool cannot tell that a snapshot was remembered rather
than read, and this one said nothing about it.

So every observation now declares how it was obtained. An observation whose
origin is not an actual read is reported as PROVENANCE_NOT_READ and never as
UNCHANGED, because "unchanged" asserted from a recalled identifier is a claim
about the world made from a memory of it. Absent origin is treated as not
read: a tool used in a hurry should fail toward doubt.

Require full lowercase GitHub head and base OIDs. A ref name can stay unchanged
while its commit moves. Offline shape checks cannot establish object type
or existence.
"""
import argparse
import json
import re

HEX40 = re.compile(r"^[0-9a-f]{40}$")
READ_ORIGINS = {"read", "api", "git"}


def _origin_ok(row):
    """True only when the row says it was actually read from a source."""
    origin = row.get("origin") if isinstance(row, dict) else None
    return isinstance(origin, str) and origin in READ_ORIGINS


def _shape_ok(row):
    # A stable target name does not establish an unchanged base commit.
    for key in ("head", "base"):
        oid = row.get(key)
        if not isinstance(oid, str) or not HEX40.fullmatch(oid):
            return False
    return True


def index(snapshot):
    rows = snapshot.get("observations")
    if not isinstance(rows, list):
        raise ValueError("observations must be a list")
    result = {}
    for row in rows:
        key = row.get("url")
        if not isinstance(key, str) or not key or key in result:
            raise ValueError("missing or duplicate observation URL")
        result[key] = row
    return result

def compare(old, new):
    a, b = index(old), index(new)
    fields = ("head", "base", "target", "checks", "check_bindings",
              "review_decision", "merge_state", "next_actions")
    rows = []
    for key in sorted(a.keys() | b.keys()):
        before, after = a.get(key), b.get(key)
        if before is None:
            state, changes = "NEW_OBSERVATION", []
        elif after is None:
            state, changes = "NOT_OBSERVED_VERIFY_DISPOSITION", []
        else:
            changes = [f for f in fields if before.get(f) != after.get(f)]
            state = "CHANGED_REVALIDATE" if changes else "UNCHANGED_NO_REPEAT_OF_SAME_CHECK"
        # An identifier that was recalled, or is not even shaped like a commit,
        # cannot support "unchanged". Say so instead of comparing it silently.
        unread = [s for s, r in (("before", before), ("after", after))
                  if r is not None and not _origin_ok(r)]
        malformed = [s for s, r in (("before", before), ("after", after))
                     if r is not None and not _shape_ok(r)]
        if malformed:
            state = "MALFORMED_IDENTIFIER_NOT_COMPARED"
        elif unread and state == "UNCHANGED_NO_REPEAT_OF_SAME_CHECK":
            state = "PROVENANCE_NOT_READ"
        rows.append(dict(url=key, status=state, changed_fields=changes,
                         authority="NONE", provenance_not_read=unread,
                         malformed=malformed))
    return dict(observations=rows, authority="NONE",
                coverage_incomplete=bool(old.get("possibly_truncated") or new.get("possibly_truncated")),
                unread_observations=sum(1 for r in rows if r["provenance_not_read"]),
                malformed_observations=sum(1 for r in rows if r["malformed"]),
                limitation="offline: a well-formed identifier that does not exist "
                           "cannot be detected here; resolve heads and bases at the source")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before")
    p.add_argument("after")
    args = p.parse_args()
    with open(args.before, encoding="utf-8-sig") as f:
        before = json.load(f)
    with open(args.after, encoding="utf-8-sig") as f:
        after = json.load(f)
    print(json.dumps(compare(before, after), indent=2))

if __name__ == "__main__":
    main()
