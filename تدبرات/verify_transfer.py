#!/usr/bin/env python3
"""Transfer-fidelity certificate for the تدبرات lane.

WHAT THIS PROVES: that every record in records/ is byte-identical to the blob
it was copied from in the private ARGO-KOP repository, by recomputing the Git
blob SHA-1 from the file on disk and comparing it to source_manifest.json.

WHAT THIS DOES NOT PROVE, and must not be read as proving: anything at all
about the CONTENT. Not that a reading is correct, not that an interpretation
is established, not that a historical claim is verified, not that any verse
was understood rightly. It is a checksum over a file transfer and nothing more.

No network. Standard library only. Exits non-zero on any mismatch.
Run: python3 -I verify_transfer.py
"""
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def git_blob_sha1(path: pathlib.Path) -> str:
    """Git's own object id for a blob: sha1(b"blob <len>\\0" + content)."""
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main() -> int:
    manifest = json.loads((HERE / "source_manifest.json").read_text(encoding="utf-8"))
    rows = manifest["records"]
    print(f"lane={manifest['lane']}")
    print(f"source_repository_main_at_transfer={manifest['source_repository_main_at_transfer']}")
    print(f"records_declared={len(rows)}")

    on_disk = sorted(p.name for p in (HERE / "records").iterdir() if p.is_file())
    print(f"records_on_disk={len(on_disk)}")

    failures = []
    if len(on_disk) != len(rows):
        failures.append(f"COUNT_MISMATCH declared={len(rows)} on_disk={len(on_disk)}")

    total = 0
    for row in rows:
        path = HERE / row["file"]
        if not path.is_file():
            failures.append(f"MISSING {row['file']}")
            continue
        actual = git_blob_sha1(path)
        size = path.stat().st_size
        total += size
        ok = actual == row["git_blob_sha1"] and size == row["bytes"]
        print(f"  {'ok  ' if ok else 'FAIL'} {actual[:12]} {size:>6}B  {row['file']}")
        if not ok:
            failures.append(
                f"BLOB_MISMATCH {row['file']} declared={row['git_blob_sha1'][:12]} "
                f"actual={actual[:12]} declared_bytes={row['bytes']} actual_bytes={size}"
            )

    print(f"bytes_total={total}")
    print(f"originals_retained_in_source={manifest['originals_retained_in_source']}")

    if failures:
        print(f"TRANSFER_FIDELITY=FAIL ({len(failures)})")
        for f in failures:
            print("  -", f)
        return 1
    print("TRANSFER_FIDELITY=PASS")
    print("SCOPE: byte identity of the transfer only. Says nothing about content.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
