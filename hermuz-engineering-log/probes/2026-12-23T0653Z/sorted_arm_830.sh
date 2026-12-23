#!/usr/bin/env bash
# HERMUZ probe for Research #830 (sorted arm). Usage: sorted_arm_830.sh REPO_DIR 0|1
#   REPO_DIR must have bc4be752 checked out (verified below); 1 = remove sorted() from ids_sha256.
# Prints the full unittest output and exits with the test run's status (setup errors exit 2).
# Revised after the Codex review on #835: explicit repo path, pinned revision, fail-fast setup,
# full transcript, propagated status (HERMUZ card on hardcoded clone paths applies to this probe too).
set -euo pipefail
R=${1:?REPO_DIR}; MUT=${2:?0|1}; PIN=bc4be752a7f3366023266e6fe33a25eedaae6a5d
[ "$(git -C "$R" rev-parse HEAD)" = "$PIN" ] || { echo "UNVERIFIED: $R is not at $PIN"; exit 2; }
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
for l in experience-r05 experience-r05-receipt-delta experience-r05-auto-select experience-r05-t2-select; do
  cp -r "$R/$l/." "$T/" || { echo "UNVERIFIED: copy $l failed"; exit 2; }
done
if [ "$MUT" = 1 ]; then
  python3 - "$T/library_search_receipt.py" <<'PY' || { echo "UNVERIFIED: mutation not applied"; exit 2; }
import sys; p = sys.argv[1]; s = open(p).read(); o = '"\\n".join(sorted(ids))'
assert s.count(o) == 1, "pattern not found exactly once"
open(p, 'w').write(s.replace(o, '"\\n".join(ids)'))
PY
fi
rm -rf "$T/__pycache__"; set +e
(cd "$T" && python3 -B -m unittest discover 2>&1); rc=$?
echo "PROBE_MUT=$MUT TEST_RC=$rc"; exit $rc
