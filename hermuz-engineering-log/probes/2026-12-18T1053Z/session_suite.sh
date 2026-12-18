#!/bin/sh
# validator: all tests/test_session_*.py modules, run from the repo root given as $1
cd "$1" || exit 3
rc=0
for t in tests/test_session_*.py; do python3 -I -B "$t" >/dev/null 2>&1 || { echo "RED $t"; rc=1; }; done
exit $rc
