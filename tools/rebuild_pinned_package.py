#!/usr/bin/env python3
"""Rebuild a short-retention delivery package from the pins a harness declares.

Why this exists. Several rounds in `horus-cycle-exchange` reproduce by installing a
kernel from a delivery ZIP that is no longer downloadable, so every reviewer rebuilds
the package by hand from the repository. Doing it by hand has already produced a false
finding once, recorded in this lane: a reviewer read the harness's `REV` as the
revision the pinned blobs come from and reported two of three pins as mismatched. `REV`
is passed to the installer as `--source-revision` -- provenance written into the
install -- and says nothing about where the bytes live. This tool resolves every pin
**by blob id**, never by path at a revision, so that mistake cannot be made.

    python3 -I rebuild_pinned_package.py <harness.py> <out.zip> [--repo DIR] [--ref REF]
    python3 -I rebuild_pinned_package.py --self-test

Verdicts, following the house rule that a verdict needs something to have been read:
    PASS        exit 0   every declared pin resolved, written, and re-verified in the zip
    FLAGGED     exit 1   a pin resolved but the bytes written do not hash back to it
    UNVERIFIED  exit 2   nothing to read, nothing parsed, no pins declared, or a pin
                         absent from the repository -- never reported as a pass

The harness is parsed, never imported or executed.
"""
import argparse, ast, hashlib, subprocess, sys, zipfile
from pathlib import Path

REV_NOTE = ("note: REV in a harness is passed as --source-revision (provenance written "
            "into the install); pins are resolved by blob id, not by path at REV")


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def verdict(label, code, reason, extra=()):
    for line in extra:
        print(line)
    print('%s: %s' % (label, reason))
    print(REV_NOTE)
    return code


def read_pins(harness: Path):
    """Return (pins, rev, error). Parsed with ast; the file is never executed."""
    try:
        text = harness.read_text(encoding='utf-8')
    except FileNotFoundError:
        return None, None, 'harness not found: %s' % harness
    except (UnicodeDecodeError, OSError) as exc:
        return None, None, 'harness could not be read: %s' % exc
    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        return None, None, 'harness does not parse: %s' % exc
    pins, rev = None, None
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            if not isinstance(target, ast.Name):
                continue
            if target.id == 'PINS':
                try:
                    value = ast.literal_eval(node.value)
                except ValueError:
                    return None, None, 'PINS is not a literal mapping'
                if not isinstance(value, dict) or not value:
                    return None, None, 'PINS is empty or not a mapping'
                for name, pin in value.items():
                    if not isinstance(name, str) or not isinstance(pin, str) or len(pin) != 40:
                        return None, None, 'PINS holds a non-blob entry: %r' % (name,)
                pins = value
            elif target.id == 'REV' and isinstance(node.value, ast.Constant):
                rev = node.value.value
    if pins is None:
        return None, None, 'no PINS mapping declared in %s' % harness.name
    return pins, rev, None


def git(repo: Path, *args, binary=False):
    return subprocess.run(['git', '-C', str(repo)] + list(args),
                          capture_output=True, check=False,
                          **({} if binary else {'text': True}))


def locate(repo: Path, ref: str, pin: str):
    """Fetch a blob by its id. Returns (bytes, path_or_None, error)."""
    got = git(repo, 'cat-file', 'blob', pin, binary=True)
    if got.returncode != 0:
        return None, None, 'blob %s is not in this repository' % pin
    listing = git(repo, 'ls-tree', '-r', '--format=%(objectname) %(path)', ref)
    where = None
    if listing.returncode == 0:
        for line in listing.stdout.splitlines():
            if line.startswith(pin + ' '):
                where = line.split(' ', 1)[1]
                break
    return got.stdout, where, None


def build(harness: Path, out: Path, repo: Path, ref: str):
    pins, rev, error = read_pins(harness)
    if error:
        return verdict('UNVERIFIED', 2, error)
    lines = ['harness: %s' % harness, 'declared pins: %d' % len(pins),
             'REV declared: %s' % (rev or '(none)')]
    members = {}
    for name, pin in sorted(pins.items()):
        data, where, err = locate(repo, ref, pin)
        if err:
            return verdict('UNVERIFIED', 2, err, lines + ['  %-40s %s  NOT FOUND' % (name, pin)])
        members[name] = data
        lines.append('  %-40s %s  %s' % (name, pin, where or '(not at %s; blob present)' % ref))
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, 'w') as z:
        for name, data in members.items():
            z.writestr(name, data)
    with zipfile.ZipFile(out) as z:
        written = sorted(z.namelist())
        if written != sorted(members):
            return verdict('FLAGGED', 1, 'zip members differ from the declared pins', lines)
        for name, pin in sorted(pins.items()):
            got = blob_id(z.read(name))
            if got != pin:
                return verdict('FLAGGED', 1,
                               'written bytes for %s hash to %s, not %s' % (name, got, pin), lines)
    lines.append('wrote %s (%d members, each re-verified from the zip)' % (out, len(members)))
    return verdict('PASS', 0, 'every declared pin resolved and re-verified', lines)


SELF_TEST_GOOD = "PINS = {'a.txt': '%s'}\nREV = 'deadbeef'\n"
SELF_TEST_BROKEN = "PINS = {'a.txt': '%s'\n"
SELF_TEST_NOPINS = "REV = 'deadbeef'\n"
SELF_TEST_ABSENT = "PINS = {'a.txt': '%s'}\n" % ('0' * 40)
# An embedded NUL survives read_pins and is truncated by zipfile.writestr, so
# the zip's member list and the declared pins stop agreeing.
SELF_TEST_NUL_NAME = "PINS = {'a\\x00.txt': '%s'}\nREV = 'deadbeef'\n"


def self_test():
    """Controls for this tool's own verdicts. Non-zero exit if any arm misbehaves."""
    import tempfile
    failures = []

    def arm(name, expect, source, payload=None, write_harness=True, break_hash=False):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / 'repo'
            repo.mkdir()
            git(repo, 'init', '-q')
            if payload is not None:
                (repo / 'a.txt').write_bytes(payload)
                git(repo, 'add', 'a.txt')
                git(repo, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'x')
            harness = root / 'h.py'
            if write_harness:
                harness.write_text(source)
            global blob_id
            keep = blob_id
            if break_hash:
                # Reached only here, and only to give the FLAGGED verdict a control:
                # the bytes are fetched by blob id, so no data-only arm can make the
                # written member disagree with its pin.
                blob_id = lambda data: '0' * 40
            try:
                code = build(harness, root / 'out.zip', repo, 'HEAD')
            finally:
                blob_id = keep
            ok = code == expect
            print('[%s] %s | expected exit %d, got %d'
                  % ('PASS' if ok else 'FAIL', name, expect, code))
            if not ok:
                failures.append(name)

    payload = b'hello pinned world\n'
    arm('a good harness rebuilds and re-verifies', 0, SELF_TEST_GOOD % blob_id(payload), payload)
    arm('a pin absent from the repository is UNVERIFIED, not a pass', 2, SELF_TEST_ABSENT, payload)
    arm('a harness that does not parse is UNVERIFIED', 2, SELF_TEST_BROKEN % blob_id(payload), payload)
    arm('a harness declaring no pins is UNVERIFIED', 2, SELF_TEST_NOPINS, payload)
    arm('an empty repository cannot yield a pass', 2, SELF_TEST_GOOD % blob_id(payload), None)
    arm('a missing harness is UNVERIFIED', 2, SELF_TEST_GOOD % blob_id(payload), payload,
        write_harness=False)
    arm('a written member that does not hash back to its pin is FLAGGED', 1,
        SELF_TEST_GOOD % blob_id(payload), payload, break_hash=True)
    # The arm that was missing until 2026-12-21. `written != sorted(members)` had
    # no fixture, and CLAUDE's census of that day called it unreachable on the
    # strength of three pin-name shapes ('a.txt', '/a.txt', './a.txt'). The Codex
    # reviewer on #692 (comment 4995346830) named a fourth: an embedded NUL
    # passes read_pins, `zipfile.writestr` truncates the stored name at it, and
    # the member list stops matching the pins. Reproduced, then armed -- the
    # guard is live, and the claim that it was unreachable is withdrawn.
    arm('a pin name the zip writer truncates is FLAGGED, not a pass', 1,
        SELF_TEST_NUL_NAME % blob_id(payload), payload)
    print('SELF_TEST=%s' % ('PASS' if not failures else 'FAIL: ' + ', '.join(failures)))
    return 1 if failures else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('harness', nargs='?', help='harness declaring PINS')
    ap.add_argument('out', nargs='?', help='zip to write')
    ap.add_argument('--repo', default='.', help='repository to resolve blobs in')
    ap.add_argument('--ref', default='HEAD', help='ref used only to report where a blob sits')
    ap.add_argument('--self-test', action='store_true', help='run this tool against its controls')
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.harness or not args.out:
        return verdict('UNVERIFIED', 2, 'no harness and output given; nothing was read')
    return build(Path(args.harness), Path(args.out), Path(args.repo), args.ref)


if __name__ == '__main__':
    sys.exit(main())
