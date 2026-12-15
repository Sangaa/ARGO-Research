#!/usr/bin/env python3
"""Independent review probe for HORUS R03/R04/R05 (#332).

Reproduces the three published certificates from their pinned sources and then
attacks the checks: five single-site kernel mutations that each SHOULD make a
named assertion of the subject harness fail. A mutation that leaves the harness
green is reported as such, with its anchor count, so an inert mutation is never
confused with an absent guard.

Usage: python3 -I claude_rev_r03_authority_arms.py <argo-r03-public-source-delivery.zip>
The subject harnesses are read from this file's parent directory's parent
(horus-cycle-exchange/). Nothing in the repository is modified.
Exit non-zero if any [FAIL] is printed.
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

LANE = Path(__file__).resolve().parent.parent
PIN = "03a92ebd8c4b4fef910e578b057b0ba9f826b174"
INSTALLER = "f09678c6d9c2c6ad7a0791f999416dfa3d0c3c46"
REV = "dba3aad42455802e0c7d8c84804557db69d964a4"

# Claimed in the R03/R04/R05 records at head 80fde0fcfb0e.
CLAIMED_BLOB = {
    "horus_checkpoint_fork_r03.py": "545cdc4fec8cb393e603cf0b63c6c4153e407682",
    "horus_checkpoint_fork_r03.jsonl": "d9533defd845035501958ec0fdcace045d51e668",
    "horus_handoff_r04.py": "53a9f70b3b623a864f3886be2218a5e710bb2b67",
    "horus_handoff_r04.jsonl": "5af7cea3fb8237de49d9c3851392821d2f6dee61",
    "horus_carried_history_r05.py": "6606c7dd36614fdc9afa7f408e6149bbfc62eaf1",
    "horus_carried_history_r05.jsonl": "6977a13cb96077887e0eff949f1947926e959b0d",
}
CLAIMED_SHA256 = {
    "horus_handoff_r04.py": "2b4d8ec622d189438b72137efed94466990f77db3f169ec30f60a0a10bbc692f",
    "horus_handoff_r04.jsonl": "1b2149e07806fc12191e42ac03b0c9e7effcacdb4bf90206532dd0d3be1031fc",
    "horus_carried_history_r05.py": "79ad4d3f1083c879d03b81badadd25543bb5c71ffa8b8bf241691fb97ba2a13a",
    "horus_carried_history_r05.jsonl": "75197ae2b3f5052d3a99c46dff09f5a923b54c4c9407d17e3c257b077c3c8e9b",
}

FAILED = []


def blob(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def report(ok, label, detail=""):
    tag = "[ok]" if ok else "[FAIL]"
    if not ok:
        FAILED.append(label)
    print("%-6s %s %s" % (tag, label, detail))


def install(zip_path, dest):
    """Install the pinned kernel exactly as the subject harnesses do."""
    work = dest.parent
    with zipfile.ZipFile(zip_path) as z:
        for name, pin in (("install_session_kernel.py", INSTALLER),
                          ("portable/session-kernel-r03.json", PIN)):
            raw = z.read(name)
            if blob(raw) != pin:
                raise RuntimeError("source mismatch: " + name)
            (work / Path(name).name).write_bytes(raw)
    p = subprocess.run([sys.executable, "-I", str(work / "install_session_kernel.py"),
                        str(work / "session-kernel-r03.json"), "--kind", "kernel-r03",
                        "--source-revision", REV, "--expected-blob", PIN,
                        "--dest", str(dest)], capture_output=True, text=True, timeout=120)
    if p.returncode != 0:
        raise RuntimeError("install failed: " + p.stderr)
    return json.loads(p.stdout)


def run(script, *args, timeout=600):
    return subprocess.run([sys.executable, "-I", str(script), *map(str, args)],
                          capture_output=True, text=True, timeout=timeout)


def mutate(kernel_src, dest, filename, old, new):
    """Copy an installed kernel and replace exactly one site. Returns anchor count."""
    shutil.copytree(kernel_src, dest)
    target = dest / filename
    src = target.read_text(encoding="utf-8")
    count = src.count(old)
    if count == 1:
        target.write_text(src.replace(old, new), encoding="utf-8")
    return count, src != target.read_text(encoding="utf-8")


def repinned_zip(zip_path, out_zip, filename, old, new):
    """Mutate one kernel module inside the capsule and re-pin end to end.

    Returns (new_capsule_blob, anchor_count). The per-file blob, the capsule
    blob and the harness PIN all have to move together, or the installer's own
    integrity check stops the mutation before it reaches the running kernel.
    """
    with zipfile.ZipFile(zip_path) as z:
        installer = z.read("install_session_kernel.py")
        capsule_raw = z.read("portable/session-kernel-r03.json")
    doc = json.loads(capsule_raw)
    count = 0
    for row in doc["files"]:
        if row["path"] == filename:
            count = row["source"].count(old)
            if count == 1:
                row["source"] = row["source"].replace(old, new)
                row["blob"] = blob(row["source"].encode("utf-8"))
    if count != 1:
        return None, count
    new_raw = json.dumps(doc).encode("utf-8")
    with zipfile.ZipFile(out_zip, "w") as z:
        z.writestr("install_session_kernel.py", installer)
        z.writestr("portable/session-kernel-r03.json", new_raw)
    return blob(new_raw), count


def repinned_harness(script, dest, new_pin):
    src = script.read_text(encoding="utf-8")
    if src.count(PIN) != 1:
        raise RuntimeError("PIN anchor not unique in " + script.name)
    dest.write_text(src.replace(PIN, new_pin), encoding="utf-8")
    return dest


def main(zip_path):
    zip_path = Path(zip_path).resolve()
    print("# CLAUDE independent review probe for #332 (R03/R04/R05)")
    print("# python %s" % sys.version.split()[0])

    # 1 — artifact identity, from bytes on disk, not from the records' prose.
    for name, claimed in sorted(CLAIMED_BLOB.items()):
        actual = blob((LANE / name).read_bytes())
        report(actual == claimed, "identity.blob." + name, actual)
    for name, claimed in sorted(CLAIMED_SHA256.items()):
        actual = hashlib.sha256((LANE / name).read_bytes()).hexdigest()
        report(actual == claimed, "identity.sha256." + name, actual[:16])

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        base = root / "base"
        base.mkdir()
        info = install(zip_path, base / "kernel")
        report(info["files"] == 12 and info["status"] == "SOURCE_CAPSULE_EXTRACTED",
               "install.pinned_capsule", "files=%s" % info["files"])
        kernel = base / "kernel"

        # 2 — reproduction of each published certificate, byte for byte.
        for script, out in (("horus_checkpoint_fork_r03.py", "horus_checkpoint_fork_r03.jsonl"),
                            ("horus_handoff_r04.py", "horus_handoff_r04.jsonl")):
            p = run(LANE / script, zip_path)
            same = p.stdout == (LANE / out).read_text(encoding="utf-8")
            report(p.returncode == 0 and same, "reproduce." + script,
                   "exit=%d identical=%s" % (p.returncode, same))
        p = run(LANE / "horus_carried_history_r05.py", kernel)
        same = p.stdout == (LANE / "horus_carried_history_r05.jsonl").read_text(encoding="utf-8")
        report(p.returncode == 0 and same, "reproduce.horus_carried_history_r05.py",
               "exit=%d identical=%s" % (p.returncode, same))

        # 3 — R05 arms. The kernel directory is the harness input, so these
        #     reach the running kernel without re-pinning.
        arms = [
            ("r05.condition_blind_exclusion", "session_cycle_guard.py",
             'for m in t["methods"] if (t["id"], t["condition"], m) not in used]',
             'for m in t["methods"]\n                if not any(k[0] == t["id"] and k[2] == m for k in used)]',
             "changed condition suppressed"),
            ("r05.carried_history_not_excluded", "session_cycle_guard.py",
             '        used.add(key)\n        ids.add(row["id"])',
             '        ids.add(row["id"])',
             "first alternative"),
            ("r05.reobserve_drops_blocked_ready", "session_cycle_guard.py",
             '(t["state"] == "READY" and not any(x["task"] == t["id"] for x in next_actions))',
             'False',
             "carried history lost"),
        ]
        for label, filename, old, new, expected in arms:
            dest = root / label
            count, changed = mutate(kernel, dest, filename, old, new)
            if count != 1 or not changed:
                report(False, label + ".anchor", "anchor count=%d changed=%s" % (count, changed))
                continue
            p = run(LANE / "horus_carried_history_r05.py", dest)
            named = expected in (p.stderr or "")
            report(p.returncode != 0, label,
                   "exit=%d named_assertion=%s last=%r" % (
                       p.returncode, named, (p.stderr or "").strip().splitlines()[-1:][-1:]))

        # 4 — R03 and R04 arms against the kernel paths those rounds rest on,
        #     re-pinned end to end so the mutation reaches the running kernel
        #     instead of being stopped by the installer's own integrity check.
        stop_arms = [
            ("r03.prior_stop_ignored", "horus_checkpoint_fork_r03.py",
             "session_checkpoint_resume.py",
             '    if checked["status"] == "STOP_RECORDED":', "    if False:",
             "different decisions not observed"),
            ("r03.current_stop_ignored", "horus_checkpoint_fork_r03.py",
             "session_decision.py",
             "    if stop is not None:", "    if False:",
             "live stop overridden"),
            ("r04.prior_done_change_ignored", "horus_handoff_r04.py",
             "session_checkpoint_resume.py",
             '        if tid in prior_done and now["state"] != "DONE":', "        if False:",
             "changed effect not reconciled"),
        ]
        for label, harness, module, old, new, expected in stop_arms:
            out_zip = root / (label + ".zip")
            new_blob, count = repinned_zip(zip_path, out_zip, module, old, new)
            if count != 1:
                report(False, label + ".anchor", "anchor count=%d" % count)
                continue
            patched = repinned_harness(LANE / harness, root / (label + ".py"), new_blob)
            p = run(patched, out_zip)
            named = expected in (p.stderr or "")
            tail = (p.stderr or "").strip().splitlines()
            report(p.returncode != 0, label,
                   "exit=%d named_assertion=%s | %s" % (
                       p.returncode, named, (tail[-1][:120] if tail else "")))

        # 5 — can a RENAMED refusal reason slip past the subject assertions?
        #     Hypothesis: R03 line 48 checks only `exit 1` and `next is None`,
        #     so a different refusal verdict of the same shape would pass.
        #     Measured twice, and REFUTED both times: the exact exit binding
        #     catches it. Recorded because the hypothesis was mine and wrong.
        for label, replacement, expect_reason in (
                ("rename_to_sibling_status", "RECONCILE_UNRESOLVED_ATTEMPTS",
                 "downstream KeyError -> UNVERIFIED/2, rejected by exit binding"),
                ("rename_to_fabricated_status", "PRIOR_STOP_UNDER_REVIEW",
                 "unknown status -> exit 0, rejected by exit binding")):
            full = "r03.refusal_reason." + label
            out_zip = root / (full + ".zip")
            new_blob, count = repinned_zip(
                zip_path, out_zip, "session_checkpoint_resume.py",
                '"status": "PRIOR_STOP_REQUIRES_AUTHORIZED_RESOLUTION"',
                '"status": "%s"' % replacement)
            if count != 1:
                report(False, full + ".anchor", "anchor count=%d" % count)
                continue
            patched = repinned_harness(LANE / "horus_checkpoint_fork_r03.py",
                                       root / (full + ".py"), new_blob)
            p = run(patched, out_zip)
            tail = (p.stderr or "").strip().splitlines()
            report(p.returncode != 0, full,
                   "exit=%d (%s) | %s" % (p.returncode, expect_reason,
                                          (tail[-1][:150] if tail else "")))

        # 6 — the fail-open this exposed, in the kernel on main rather than in
        #     the round: session_decision.py decides its exit from an ALLOWLIST
        #     of non-zero statuses with `else 0`, so a verdict it does not know
        #     exits success. session_recovery_route.py, same kernel, uses the
        #     opposite polarity. Latent today: every status the three modules
        #     can return at top level is classified. Enumerated, not assumed.
        decision_src = (kernel / "session_decision.py").read_text(encoding="utf-8")
        nonzero_block = decision_src[decision_src.index("return 1 if out[\"status\"] in ("):]
        nonzero_block = nonzero_block[:nonzero_block.index(") else 0")]
        classified = {t for t in nonzero_block.replace("\n", " ").split('"') if t.isupper() and t.replace("_", "").isalpha() and len(t) > 5}
        reachable = {
            # resume: returned verbatim by decision() in the resume_request path
            "PRIOR_STOP_REQUIRES_AUTHORIZED_RESOLUTION", "RECONCILE_UNRESOLVED_ATTEMPTS",
            "RECONCILE_CHECKPOINT_DISPOSITIONS",
            # recovery.route's own verdicts
            "INDEPENDENCE_UNESTABLISHED", "NO_DECLARED_INDEPENDENT_CANDIDATE",
            "INDEPENDENT_CANDIDATES_IDENTIFIED",
            # guard.assess, via the ledger path
            "VIOLATION",
        }
        missing = sorted(reachable - classified)
        report(not missing, "kernel.exit_allowlist_covers_today_statuses",
               "unclassified reachable refusal statuses: %s" % (missing or "none"))
        print("[note] session_decision.py classifies %d non-zero statuses and defaults "
              "everything else to 0; the fabricated-status arm above is that default "
              "observed directly (exit 0 with next=null)." % len(classified))

    print("# failed checks: %d" % len(FAILED))
    return 1 if FAILED else 0


def preflight(argv):
    """An input that cannot be assessed is UNVERIFIED/2, never a pass.

    Same rule this lane applied to its own tools on 2026-12-15 (#328, #329):
    nothing read is not a verdict. The subjects live on the #332 branch, so on
    a checkout without them this exits 2 and says which file is missing.
    """
    if len(argv) != 2:
        print("UNVERIFIED: usage: claude_rev_r03_authority_arms.py <delivery.zip>")
        return 2
    missing = [n for n in sorted(CLAIMED_BLOB) if not (LANE / n).is_file()]
    if missing:
        print("UNVERIFIED: subject artifacts not present in %s: %s" % (LANE, missing))
        print("They are on the #332 branch horus/checkpoint-authority-r03-20261215; "
              "check that out, or run this after #332 merges.")
        return 2
    if not Path(argv[1]).is_file():
        print("UNVERIFIED: delivery package not found: %s" % argv[1])
        return 2
    return 0


if __name__ == "__main__":
    code = preflight(sys.argv)
    sys.exit(code if code else main(sys.argv[1]))
