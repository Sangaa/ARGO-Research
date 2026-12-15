#!/usr/bin/env python3
"""Repository-wide check of every transfer manifest in this repo.

WHY THIS EXISTS. Transferred records carry a `source_manifest.json` so a reader
can confirm the transfer rather than trust it. Two incompatible shapes are in
use under ONE schema string, so a verifier written for either one crashes on the
other -- which is how this file came to exist: a per-lane verifier written for
the byte-identical shape raised KeyError('records') on the redacted shape.

THE TWO SHAPES, both declaring "ARGO-RESEARCH-TRANSFER-MANIFEST/V1":

  BYTE_IDENTICAL   has `records`: [{file, git_blob_sha1, bytes}, ...]
                   The published file must be byte-identical to the source blob,
                   and that is checkable here, offline, by recomputing the Git
                   blob id from the file on disk.

  REDACTED         has `source_record` and `source_git_blob_sha1` (the SOURCE's
                   blob) plus `derivative_method`. The published file is
                   deliberately NOT the source: material was removed. So there
                   is nothing to match, and nothing here can confirm that the
                   redaction was correct or complete. That is not a defect in
                   the manifest; it is the nature of a redacted derivative. It
                   IS a defect that the two shapes share a schema name.

It also enforces RETRACTED_RECORDS.json: records the owner has withheld from this
public export must not reappear, and the check is by content hash as well as by
path so that a rename does not slip past it. That guard exists because a lesson
written in a README did not stop the same material being transferred twice in
fifteen minutes; a failing check does not depend on anyone remembering.

WHAT THIS PROVES: for BYTE_IDENTICAL lanes, that each published record is
byte-identical to its declared source blob. AND, across lanes, that no REDACTED
derivative's source blob is also published in full somewhere in this repository
-- because if it is, the redaction is defeated and any statement that the
withheld material "remains in the private repository" is false.

WHAT THIS CANNOT PROVE, for any lane: that the content is correct, that an
interpretation is established, that a redaction removed everything it should
have, or that the private source says what the manifest says it says. The
private repository is not readable from here and is not consulted.

No network. Standard library only. Exits non-zero on a real mismatch.
Run: python3 -I verify_all_transfers.py
"""
import hashlib
import json
import pathlib
import sys

# The tree to verify. Defaults to this script's own directory; an explicit
# argument lets the checker be aimed at a synthetic fixture, which is the only
# way to prove it still reports a failure when one exists. A guard nobody can
# aim at a fixture cannot be shown to fail.
HERE = (pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1
        else pathlib.Path(__file__).resolve().parent)
SCHEMA = "ARGO-RESEARCH-TRANSFER-MANIFEST/V1"


def git_blob_sha1(path: pathlib.Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

def _blob_of(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

def line_ending_rewrite(path: pathlib.Path, declared: str) -> bool:
    """True when the bytes on disk are this file's declared blob with the line
    endings rewritten.

    This tool hashes the bytes ON DISK, so it silently assumes the working tree
    holds the blob verbatim. A checkout that converts line endings breaks that
    assumption, and then EVERY text record mismatches at once -- which looks
    exactly like mass data corruption and is not. git-for-windows installs with
    core.autocrlf=true by default, so this is a condition of the checkout, not
    of the repository. The repo now carries a .gitattributes that pins LF, but a
    clone made before it, or one with a local override, still hits this.

    A real mismatch is still a failure; this only lets the report name the right
    cause. Both directions are tested, because a tree can be rewritten either
    way."""
    try:
        data = path.read_bytes()
    except OSError:
        return False
    to_lf = data.replace(b"\r\n", b"\n")
    to_crlf = to_lf.replace(b"\n", b"\r\n")
    return declared in (_blob_of(to_lf), _blob_of(to_crlf)) and declared != _blob_of(data)


def classify(m: dict) -> str:
    if "records" in m:
        return "BYTE_IDENTICAL"
    if "source_git_blob_sha1" in m and "derivative_method" in m:
        return "REDACTED"
    return "UNRECOGNISED"


def resolve(lane: pathlib.Path, name: str) -> pathlib.Path | None:
    """A manifest names a file by path or by bare name; records may sit in a
    dated subdirectory. Resolve both, and refuse an ambiguous match rather
    than picking one."""
    direct = lane / name
    if direct.is_file():
        return direct
    hits = sorted(p for p in lane.rglob(pathlib.Path(name).name) if p.is_file())
    if len(hits) == 1:
        return hits[0]
    return None


def main() -> int:
    failures, notes, unread = [], [], []

    # --- retraction guard, before anything else
    reg = HERE / "RETRACTED_RECORDS.json"
    if reg.is_file():
        R = json.loads(reg.read_text(encoding="utf-8"))
        banned_paths, banned_blobs = {}, {}
        for item in R["retractions"]:
            for q in item["paths"]:
                banned_paths[q] = item["lane"]
            for b in item["blobs"]:
                banned_blobs[b] = item["lane"]
        print(f"retraction registry: {len(R['retractions'])} withheld lane(s), "
              f"{len(banned_paths)} path(s), {len(banned_blobs)} content hash(es)")
        back = []
        for q, lane in banned_paths.items():
            if (HERE / q).exists():
                back.append(f"RETRACTED PATH REAPPEARED [{lane}] {q}")
        for f in HERE.rglob("*"):
            if f.is_file() and ".git/" not in str(f):
                h = git_blob_sha1(f)
                if h in banned_blobs:
                    back.append(f"RETRACTED CONTENT REAPPEARED [{banned_blobs[h]}] "
                                f"as {f.relative_to(HERE)} (hash {h[:12]})")
        if back:
            print("  RETRACTION GUARD FAILED")
            for b in back:
                print("   -", b)
            print("  These records are withheld by the owner's decision. Do not delete")
            print("  the registry entry to publish them; raise it with the owner.")
            for b in back:
                failures.append(b)
        else:
            print("  retraction guard: ok, none of the withheld records are present")
    else:
        print("retraction registry: RETRACTED_RECORDS.json not found -- guard NOT run")
    print()

    # Windows globbing is case-insensitive; uppercase research source inventories
    # are not transfer manifests. Match the same exact name on every platform.
    manifests = sorted(p for p in HERE.rglob("source_manifest.json")
                       if p.name == "source_manifest.json")
    print(f"transfer manifests found: {len(manifests)}\n")
    notes, unread = [], []

    redacted_sources = {}        # lane -> declared source blob
    published_blobs = {}         # blob -> list of published paths
    counts = {"BYTE_IDENTICAL": 0, "REDACTED": 0, "UNRECOGNISED": 0}
    checked_blobs = 0

    for mf in manifests:
        lane = mf.parent
        rel = lane.relative_to(HERE)
        try:
            m = json.loads(mf.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as e:
            failures.append(f"UNREADABLE {rel}/source_manifest.json: {e}")
            print(f"  FAIL  {rel}  unreadable manifest")
            continue

        # Every published file's blob, for the cross-lane redaction check.
        for f in lane.rglob("*"):
            if f.is_file() and f.name != "source_manifest.json":
                published_blobs.setdefault(git_blob_sha1(f), []).append(
                    str(f.relative_to(HERE)))

        kind = classify(m)
        counts[kind] += 1
        declared = m.get("schema", "<none>")
        if declared != SCHEMA:
            notes.append(f"{rel}: schema string is {declared!r}, not {SCHEMA!r}")

        if kind == "BYTE_IDENTICAL":
            rows = m["records"]
            bad = 0
            for record_index, r in enumerate(rows):
                if not isinstance(r, dict):
                    failures.append(
                        f"INVALID_RECORD {rel}/source_manifest.json "
                        f"records[{record_index}]: expected an object"
                    )
                    bad += 1
                    continue
                missing = [key for key in ("file", "git_blob_sha1") if key not in r]
                if missing:
                    failures.append(
                        f"INVALID_RECORD {rel}/source_manifest.json "
                        f"records[{record_index}]: missing {', '.join(missing)}"
                    )
                    bad += 1
                    continue
                if not isinstance(r["file"], str) or not isinstance(r["git_blob_sha1"], str):
                    failures.append(
                        f"INVALID_RECORD {rel}/source_manifest.json "
                        f"records[{record_index}]: required fields must be strings"
                    )
                    bad += 1
                    continue
                p = resolve(lane, r["file"])
                if p is None:
                    failures.append(f"UNRESOLVED {rel}/{r['file']}")
                    bad += 1
                    continue
                sha, size = git_blob_sha1(p), p.stat().st_size
                checked_blobs += 1
                if sha != r["git_blob_sha1"] or size != r.get("bytes", size):
                    if line_ending_rewrite(p, r["git_blob_sha1"]):
                        failures.append(
                            f"CHECKOUT_REWROTE_LINE_ENDINGS {p.relative_to(HERE)} "
                            f"declared={r['git_blob_sha1'][:12]} on_disk={sha[:12]} "
                            f"-- the content is intact; THIS CHECKOUT is converting "
                            f"line endings. Fix the checkout (git config core.autocrlf "
                            f"false, then re-checkout), not the data.")
                    else:
                        failures.append(
                            f"BLOB_MISMATCH {p.relative_to(HERE)} "
                            f"declared={r['git_blob_sha1'][:12]} actual={sha[:12]}")
                    bad += 1
            print(f"  {'ok  ' if not bad else 'FAIL'}  {rel}"
                  f"   BYTE_IDENTICAL, {len(rows)} record(s) verified")
        elif kind == "REDACTED":
            # Nothing to match by construction. Check only that the manifest is
            # honest about that, and that the file it names exists.
            missing = []
            for key in ("source_record", "source_git_blob_sha1",
                        "derivative_method", "original_retained_in_source"):
                if key not in m:
                    missing.append(key)
            if missing:
                failures.append(f"REDACTED_MANIFEST_INCOMPLETE {rel}: missing {missing}")
            files = [p for p in lane.rglob("*.md") if p.name != "README.md"]
            if not files:
                failures.append(f"NO_DERIVATIVE_FILE {rel}")
            src = m.get("source_git_blob_sha1")
            if src:
                redacted_sources[str(rel)] = src
            print(f"  {'ok  ' if not missing and files else 'FAIL'}  {rel}"
                  f"   REDACTED, {len(files)} derivative file(s); "
                  f"NOT byte-checkable by construction")
        else:
            # Not a failure. Lanes that predate the convention may have perfectly
            # good manifests in their own terms; a shape this tool does not read
            # means this tool verified nothing there, which is a gap in coverage,
            # not a defect in the transfer. Reported, never silently passed over.
            unread.append(f"{rel}: keys={sorted(m)}")
            print(f"  --    {rel}   shape not read by this tool; NOTHING VERIFIED here")

    print("\nCROSS-LANE REDACTION CHECK")
    print("  Is any REDACTED derivative's source blob also published IN FULL here?")
    defeated = []
    for lane_name, blob in sorted(redacted_sources.items()):
        where = published_blobs.get(blob, [])
        if where:
            defeated.append((lane_name, blob, where))
            print(f"  DEFEATED  {lane_name}")
            print(f"            declares source blob {blob[:12]} as withheld,")
            print(f"            but that exact blob is published at:")
            for w in where:
                print(f"              {w}")
        else:
            print(f"  ok        {lane_name}   source blob {blob[:12]} not published here")
    for lane_name, blob, where in defeated:
        failures.append(
            f"REDACTION_DEFEATED {lane_name}: withheld source blob {blob[:12]} "
            f"is published in full at {', '.join(where)}")
    if defeated:
        print("\n  This is a privacy finding, not a formatting one. A redacted")
        print("  derivative tells the reader that material was withheld and is")
        print("  held only privately. Where the same blob is published in full in")
        print("  this repository, that statement is FALSE and the redaction buys")
        print("  nothing. Deleting the full copy does NOT undo it: this repository")
        print("  is public, and the blob remains in Git history and in any clone,")
        print("  fork or cache. The remedy is the content owner's decision, not")
        print("  this tool's and not the reviewing seat's.")

    print(f"\nshapes: BYTE_IDENTICAL={counts['BYTE_IDENTICAL']} "
          f"REDACTED={counts['REDACTED']} UNRECOGNISED={counts['UNRECOGNISED']}")
    print(f"blobs recomputed and compared: {checked_blobs}")

    if counts["BYTE_IDENTICAL"] and counts["REDACTED"]:
        print("\nSCHEMA COLLISION, reported and not treated as a failure:")
        print(f"  {counts['BYTE_IDENTICAL']} byte-identical and {counts['REDACTED']} "
              f"redacted manifests both declare")
        print(f"  {SCHEMA!r} while having incompatible shapes. A consumer written")
        print("  for either one breaks on the other. Two cheap fixes, for the")
        print("  curator to choose: a distinct schema string for the redacted")
        print("  class, or a `records` array in both with an explicit")
        print("  `byte_identical: false` on the redacted one.")

    if unread:
        print(f"\nmanifests whose shape this tool does not read: {len(unread)}")
        print("  (coverage gap, not a transfer defect -- NOTHING was verified in these)")
        for u in unread:
            print("  -", u)
    if notes:
        print("\nnotes:")
        for n in notes:
            print("  -", n)

    if failures:
        print(f"\nTRANSFERS=FAIL ({len(failures)})")
        for f in failures:
            print("  -", f)
        eol = [f for f in failures if f.startswith("CHECKOUT_REWROTE_LINE_ENDINGS")]
        if eol:
            print()
            print(f"  OF THOSE, {len(eol)} ARE A PROPERTY OF THIS CHECKOUT, NOT OF THE")
            print("  REPOSITORY. The declared content is intact; the working tree is")
            print("  converting line endings, so the bytes this tool hashes are not the")
            print("  bytes that were committed. Repair the checkout and rerun before")
            print("  reporting a transfer defect or holding a gate on this result:")
            print("      git config core.autocrlf false && git config core.eol lf")
            print("      git rm --cached -r . && git reset --hard")
        return 1
    print("\nTRANSFERS=PASS")
    print("SCOPE: byte identity where it is declared, manifest completeness where")
    print("  it is not, and whether a withheld source blob is published in full")
    print("  elsewhere in this repository. Says nothing about content, nor about")
    print("  whether a redaction removed everything it should have. The private")
    print("  source is not read, and manifests whose shape is not read above were")
    print("  not verified at all.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
