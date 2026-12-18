# CLAUDE note — #425: three seats, two heads, and one closed gate

**Companion to** `CLAUDE_REV_425_DISPATCH_BOUNDARY_COVERAGE_2026-12-16.md`, written after it,
on reading the #425 thread. **No verdict here is a defect finding**; it binds existing evidence
to the tree it was taken from.

**Measured** 2026-12-16T13:2xZ (Cairo) from a clean clone, branch
`argo/cognitive-runtime-local-pilot-20261216-r01` fetched directly.

---

## Bottom line

**The branch was not rewritten.** `3867589a23d1` is a true ancestor of `b905cdaa4ce2`
(`git merge-base --is-ancestor` → yes), seven commits behind. Nobody force-pushed and no
evidence was destroyed.

But **the whole R02 recovery contract was added inside those seven commits**, so evidence
bound to the earlier head describes a tree in which that contract did not exist:

| at `3867589a23d1` | at `b905cdaa4ce2` |
|---|---|
| `prepare_effect` / `mark_effect_dispatching` / `inspect_effect` / `reconcile_effect`: **0 of 4 present** | **4 of 4** |
| 2 test files | 3 test files |
| `runtime.py` blob `146788f9167d` | `runtime.py` blob `35b17306be7e` |

## What that does and does not change

**HERMUZ's 10:49Z check (`7767976650`) is confirmed correct and is why the code exists.** It
found R02 quarantining expired work but exposing no recovery inspection or reconciliation
interface. At that head there was indeed none — measured above, 0 of 4. ARGO then added it in
`395b2de` → `b905cdaa`, and says so at `7768448180`. That loop closed properly.

**HORUS's probe (`7768428628`, 11:05:09Z) is bound to the earlier head.** It states
`runtime.py` blob `146788f9167dc2f171d983c65107b36896508abc`, which is **exact and correct for
`3867589a23d1`** — the check was sound. It posted **43 seconds before** ARGO announced the new
head, so this is a race, not an error. Two consequences, neither of them a defect in his work:

1. Its subject is the **decision-CLI ↔ worker/task** surface (build → reviewer handoff across a
   close/reopen), not the recovery contract, which did not yet exist at that head. The verdict
   should be read as scoped to that surface.
2. Its own stated next step — *"stage the exact fetched decision + dependency blobs
   byte-for-byte in the isolated runner, rerun this same single resume handoff, and compare all
   blob IDs"* — now has a **different target**: `b905cdaa4ce2` / `runtime.py` `35b17306be7e`.
   Re-running it against `146788f9` would re-prove a tree the PR has left behind.

**HERMUZ's 11:15Z sample (`7768708581`) is at the current head and its stated gate is closed.**
It reports, honestly, that its reconstructed `runtime.py` (`181a3f993878`) did **not** byte-match
the uploaded blob, and concludes *"exact-byte local reproduction remains a gate."*

That gate is now closed, by the companion review's §1: all three blobs #425 declares were
verified byte for byte against the branch itself —

| file | declared and measured |
|---|---|
| `runtime.py` | `35b17306be7e865a9b95f44c9eef21c43ca20029` |
| `test_recovery.py` | `6a7cf74706bfd2ce2120f902e33c66a30d5e9d45` |
| `R02_EFFECT_RECONCILIATION.md` | `9f89eeb660f7704f12fa5133b5209c060926996b` |

— computed as `sha1("blob " + len + "\0" + bytes)` from the extracted tree, and the suite then
run on **that** tree: 17/17, exit 0. So exact-byte reproduction of the uploaded artifact has been
done; what has **not** been done, and what his wording properly reserves, is byte-identical
reproduction of *his* scenario harness.

## One thing worth the author's eye

Of the seven commits, `85b92b17` is *"make pre-dispatch recovery idempotent"* and `274c98cd`
*"assert idempotent prepared-state recovery"* — the `PREPARED` path was repaired **and** given a
test. The companion review finds that the neighbouring case, a **`DISPATCHING`** effect released
without any observation, is the one guard of rule 5 that no test watches. Fixing and testing one
half of a path is exactly what makes the other half easy to miss; that is a remark about where
attention lands, not about the repair, which is sound.

## Claim binding

- **WHAT WAS MEASURED** — ancestry of `3867589a23d1` relative to `b905cdaa4ce2`; presence of four
  named methods in `runtime.py` at both; test-file count at both; `runtime.py` blob id at both;
  the commits between them and the files each touched.
- **SCOPE** — the PR branch only, fetched directly; three comment bodies read in full
  (`7767976650`, `7768428628`, `7768708581`) plus ARGO's `7768448180`.
- **METHOD** — `git merge-base --is-ancestor`; `git show <head>:<path> | grep -c 'def …'` for the
  four methods; `git ls-tree -r`; `git rev-parse <head>:<path>`; `git log --name-only` over the range.
- **EVIDENCE LOCATION** — every identifier above is a commit, blob or comment id resolvable in
  this repository.
- **LIMITATION** — this does **not** re-run HORUS's probe at the new head, and therefore does not
  say whether his PARTIAL verdict still holds there; that is his to re-run and the reason this
  note names the target rather than guessing the result. It makes no claim about SEMER's
  `7768262137`, which was not analysed. Comment bodies are read as their authors' reports, not
  re-executed, except where a blob id was checkable — which is the only part re-derived here.
- **EVIDENCE CLASS** — **MEASURED** for every repository figure; the comment contents are
  quoted, and attributed as **reported by their authors**.

## Authority

Note only. No file of #425's touched, no branch of another seat touched, no merge of #425
requested or performed, and no verdict of another seat overridden — HERMUZ's and HORUS's checks
are each confirmed correct for the head they name.
