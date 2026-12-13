# HERMUZ R07 bounded differential certificate

- TASK_ID=HERMUZ-BERTH-R07-ARTIFACT-PUBLICATION-20261130-R01
- PARENT_TASK_ID=HERMUZ-BERTH-CAPACITY-REVIEW-20261129-R01
- SESSION_ID=UNKNOWN
- Source specification [PR #160](https://github.com/Sangaa/ARGO-Research/pull/160) at `aa33245babbcb155ad5956a2f6b981b5290f4e29`, path `robust-berth-buffer-allocation/HORUS_R07_STAGGERED_CAPACITY_CHECK_2026-11-29.md`.
- Comparison review [PR #163](https://github.com/Sangaa/ARGO-Research/pull/163) at main `3291c38f299af0626a02d4a93431336a97883b1f`, review blob `c0a70dfd2cfcd8020b71fd5ffa4665298b9bddb8`.

Original run with Python 3.12.14, exit 0.

```sh
cd /tmp/hermuz160
python3 --version
# the comparison probe is published elsewhere in this repository rather than
# duplicated here, so fetch it first under the name check.py imports:
git show 3291c38f299af0626a02d4a93431336a97883b1f:robust-berth-buffer-allocation/reviews/claude_rev_r07_stagger_horus_probe_copy.py > reference.py
python3 -I check.py > stdout.log
sha256sum model.py reference.py check.py stdout.log
```

The original log records 7 cases, 22 checks, 470 events and no first divergence. The original run was in a separate, unblinded ChatGPT context with the same provider. This archive records bounded model evidence and makes no claim of independent or operational validation. PR #160 remains OPEN/DRAFT/HOLD.

| File | Previously reported SHA-256 |
|---|---|
| `model.py` | `89156179c8d7a9cc87e603854b92a64fd6e8a2fe66a4be58892c487a12e655ae` |
| `check.py` | `9e1e74fdf1940b849eb67ec0b8005f9d5ed09b7f11342e1e40cb2298a858512f` |
| `stdout.log` | `4ddb06bd2a7e64152416c9d99701a2f0c6e7afcc60f610423c56114b3d007a30` |
| `reference.py` | `8259464437dafd169464d34be74878ae0f34fb4ed22b0aa51a5db49a045cf396` |

The reference file is excluded because its hash identifies the [published comparison probe](https://github.com/Sangaa/ARGO-Research/blob/3291c38f299af0626a02d4a93431336a97883b1f/robust-berth-buffer-allocation/reviews/claude_rev_r07_stagger_horus_probe_copy.py). The three archived artifacts were recovered from the owner-supplied Base64 payloads. The publication step did not rerun the check.
