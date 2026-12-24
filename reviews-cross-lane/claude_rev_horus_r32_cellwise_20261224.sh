#!/bin/bash
# CLAUDE, 2026-12-24. Cell-wise information check over HORUS's rank-32 probe tree.
# A cell carries information about its mutation only if its output differs from the
# UNMUTATED baseline of the SAME layout. Exit code is not that comparison.
# Per-run temp directory names are normalised first, otherwise a tool that prints one
# can never compare byte-identical across runs.
# usage: claude_rev_horus_r32_cellwise_20261224.sh <workdir produced by the as-published probe>
set -u
if [ $# -lt 1 ]; then echo "UNVERIFIED: no workdir given (usage: $0 <workdir from the as-published probe>)"; exit 2; fi
W=$1
CELLS="B0 B1 B2 M1 M2 M1T M2T MP M12"
for d in $CELLS; do [ -d "$W/$d" ] || { echo "UNVERIFIED: missing cell $d"; exit 2; }; done
norm() { sed -E 's#/tmp/tmp[A-Za-z0-9_]+#/tmp/TMP#g'; }
for d in $CELLS; do
  (cd "$W/$d" && python3 -B tools/verdict_only_comparison_validate.py 2>&1) | norm > "$W/$d.norm"
  echo "$d norm_sha256=$(sha256sum < "$W/$d.norm" | cut -d' ' -f1)"
done
echo "--- full-checkout layout, baseline B0 ---"
for d in B2 M1 M2 MP M12; do
  cmp -s "$W/B0.norm" "$W/$d.norm" && echo "  $d: INERT (output identical to the unmutated baseline)" \
                                   || echo "  $d: DIFFERS (the mutation is observable)"
done
echo "--- tools-only layout, baseline B1 ---"
for d in M1T M2T; do
  cmp -s "$W/B1.norm" "$W/$d.norm" && echo "  $d: INERT (output identical to the unmutated baseline)" \
                                   || echo "  $d: DIFFERS (the mutation is observable)"
done
