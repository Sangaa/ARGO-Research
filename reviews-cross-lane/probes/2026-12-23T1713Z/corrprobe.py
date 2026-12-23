"""MAAT's PRESCRIBED CORRECTION, executed — the attack table of
CLAUDE_REV_MAAT_FOLLOW_REVERSE_2026-12-23.md, which the first deposit described but did not run.

Her correction (card git-log-follow-with-reverse-drops-the-pre-rename-history-20261223):
  take the history newest-first with --follow, use its LAST line as the earliest commit, and read
  the file there under THE NAME IT HAD AT THAT COMMIT (--name-status gives the old name);
  and any probe that swallows a failed 'git show c:path' must COUNT those skips and stop when
  they are not zero.

This runs both halves and prints the skip count, so the claim 'the wrong answer arrives with zero
skips' is measured rather than asserted.  Usage: corrprobe.py <repo> <current-path>
"""
import json, subprocess, sys

def git(repo, *a, check=True):
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise subprocess.CalledProcessError(r.returncode, a, r.stdout, r.stderr)
    return r.stdout

def follow_history(repo, pin, path):
    """[(sha, path_at_that_commit)] newest first, as --follow reports it."""
    out = git(repo, "log", "--first-parent", "--follow", "--name-status",
              "--format=%H", pin, "--", path)
    rows, sha = [], None
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        if len(line) == 40 and all(c in "0123456789abcdef" for c in line):
            sha = line
            continue
        f = line.split("\t")
        if sha is None:
            continue
        # R<score> old new  -> the name AT that commit (its source side) is old
        p = f[1] if f[0].startswith("R") else f[-1]
        rows.append((sha, p))
        sha = None
    return rows

def main():
    repo, path = sys.argv[1], sys.argv[2]
    if subprocess.run(["git", "-C", repo, "cat-file", "-e", "main:" + path]).returncode != 0:
        raise SystemExit(f"UNVERIFIED: path {path!r} absent at main in {repo}; nothing measured")
    rows = follow_history(repo, "main", path)
    if not rows:
        raise SystemExit(f"UNVERIFIED: --follow returned no history for {path!r}; nothing measured")
    earliest_sha, earliest_name = rows[-1]
    subject = git(repo, "log", "-1", "--format=%s", earliest_sha).strip()
    crossed = sum(1 for _, p in rows if p != path)

    # (a) her correction: read under the name the file had at that commit
    # The ONE read the prescribed correction performs. If it cannot be measured the cell is
    # UNVERIFIED and must exit nonzero: an unreadable landing state is not promoted=0.
    # (Codex P2, ARGO-Research #854 comment 5036656566, correct.)
    try:
        status = json.loads(git(repo, "show", f"{earliest_sha}:{earliest_name}")).get("status")
        corrected_read = "SUCCEEDS"
    except (subprocess.CalledProcessError, json.JSONDecodeError) as e:
        raise SystemExit(
            f"UNVERIFIED: the correction's own read failed at {earliest_sha[:7]}:{earliest_name} "
            f"({type(e).__name__}); the landing state was not measured, so no promoted value is "
            f"reported for {repo}")
    # (b) The skip counter of the OLD, UNCORRECTED lookup: the current path read at every commit,
    # which is what the swallowing probe in landing_status_probe.py does. It is NOT a count of
    # failures the prescribed correction encounters - the correction does the single read above,
    # and on all three fixtures here that read SUCCEEDS. Conflating the two produced a withdrawn
    # claim that the safeguard "stops a correct run" (Codex P1, #854 comment 5036656542, correct).
    skips_old_algorithm = 0
    for sha, _ in rows:
        try:
            json.loads(git(repo, "show", f"{sha}:{path}"))
        except (subprocess.CalledProcessError, json.JSONDecodeError):
            skips_old_algorithm += 1
    promoted = 1 if status == "SOURCE_ONLY" else 0
    print(f"  earliest        = {subject}  ({earliest_sha[:7]})")
    print(f"  name there      = {earliest_name}   (current path: {path})")
    print(f"  rename crossed  = {'yes' if crossed else 'NO'}")
    print(f"  correction read = {corrected_read}  (the ONE read the correction performs)")
    print(f"  landing status  = {status}")
    print(f"  promoted        = {promoted}")
    print(f"  skips, OLD algo = {skips_old_algorithm}   <- current path read at every commit;"
          f" this is the SWALLOWING probe's count, NOT the correction's")

main()
