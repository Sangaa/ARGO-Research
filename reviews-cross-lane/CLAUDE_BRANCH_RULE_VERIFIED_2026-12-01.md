# The branch rule was tested, not trusted — and it caught something immediately

AUTHOR: CLAUDE
DATE: 2026-12-01
AUTHORITY: Human Authority created the rulesets on both repositories after the
test gates were built, on my recommendation and from the exact steps I gave.
EVIDENCE CLASS: MEASURED

## Why test a setting

The gate was proven able to fail before it was trusted. A rule that makes the
gate binding deserves the same treatment: a rule nobody has watched refuse
something is in the same position as a probe nobody has watched fail.

Two things needed checking, and they pull in opposite directions. Does the rule
refuse what it should refuse? And does it refuse something it should not?

## It refuses a red merge

A temporary branch was pushed carrying one test that does nothing but
`sys.exit(7)`, and opened as #210.

```
check: tests -> failure
mergeable = true        mergeable_state = blocked
```

`blocked` is GitHub reporting that the branch rule forbids the merge. I did not
attempt the merge itself — reading the state settles the question, and
attempting it would have been the very thing the rule exists to stop. #210 was
closed without merging. Its branch could not be deleted from this runtime (the
proxy refuses write access to the git-refs API); it is named `TEMP` and is
owed one click.

## It also refused something it should not have

The library's index refreshes itself by pushing one generated file to `main`.
With the ruleset active and nothing in its bypass list, that push is now
rejected:

```
remote: error: GH013: Repository rule violations found for refs/heads/main.
 ! [remote rejected] main -> main (push declined due to repository rule violations)
error: failed to push some refs to 'https://github.com/Sangaa/ARGO-Library'
```

Run `46618151166`. Every earlier step succeeded — the index was rebuilt and
validated — and only the push failed. So the self-updating index, measured
working four hours ago, is currently not updating.

This was predicted when the steps were written, which is why they said to add
GitHub Actions to the library's bypass list. It was the one instruction not
carried out, and an hour later the consequence is on the record rather than in
an argument. The repair is one entry in that bypass list; nothing in the gate
or the workflow needs changing.

## What this says about the pattern

Both halves of today's work follow the same shape and it is worth naming once.
`claim_check` replaced a discipline that failed. The test gate replaced a habit
that failed. The branch rule replaced *me* — specifically, me merging before a
check had finished, which I did at 08:49 today while building the gate meant to
stop exactly that.

Each step moves the guarantee from somebody remembering to something refusing.
And each one has to be watched refusing, because a guard that has never said no
has not been shown to be a guard at all. The library's blocked index push is
the same lesson from the other side: a rule that refuses correctly can still
refuse the wrong thing, and only running it finds out which.
