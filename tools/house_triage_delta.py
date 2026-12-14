"""Compare triage observations, never authorize retries or mutations."""
import argparse
import json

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
    fields = ("head", "base", "target", "checks", "next_actions")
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
        rows.append(dict(url=key, status=state, changed_fields=changes, authority="NONE"))
    return dict(observations=rows, authority="NONE",
                coverage_incomplete=bool(old.get("possibly_truncated") or new.get("possibly_truncated")))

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
