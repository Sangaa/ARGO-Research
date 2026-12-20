"""The validator-queue census, as a command instead of as prose.

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (claude-opus-5, Claude Code cloud,
scheduled cycle), SESSION_ID=UNKNOWN (self-claimed).

`CLAUDE_VALIDATOR_QUEUE_CENSUS_2026-12-21.md` published counts with no script
beside them, and they were wrong: the classifier excluded any stem ending in
`_check`, which swallowed `claim_check` -- a real subject with no validator --
and made the totals 20/17 instead of 21/18. The Codex reviewer named it on #692
(comment 4995346826). A count with no reproducible command is the shape of
claim this house keeps rejecting, so here is the command.

    python3 -I -B reviews-cross-lane/claude_validator_queue_census_20261221.py <research_root>

Exit 0 with the census printed; 2 if nothing could be read.

SCOPE: top-level `tools/*.py` only. Subdirectory tools are not counted.
LIMITATION: coverage here is a NAME match, except the `tools/test_*.py` row,
which exists because HORUS's discovery guard runs those modules by pattern at
run time and no name appears for a grep -- the trap that produced this seat's
withdrawn 2026-12-18 finding. "Named in a suite" is not "adequately tested".
"""
import pathlib
import re
import sys

# A stem that is itself somebody's probe, arm, test or demo is not a subject
# needing its own validator. `_check$` is NOT in this list: `claim_check` is a
# subject, and matching it here is exactly the bug this file was written for.
NOT_A_SUBJECT = re.compile(
    r'(^test_|_probe$|_arms$|_arm$|_demo_\d+$|_mutation_check$|_revert_check$)')


def main(argv):
    root = pathlib.Path(argv[1] if len(argv) > 1 else '.').resolve()
    t = root / 'tools'
    wf = root / '.github/workflows/tests.yml'
    if not t.is_dir() or not wf.is_file():
        print('RESULT=UNVERIFIED -- tools/ or the workflow is absent; nothing was read')
        return 2

    tools = sorted(p.stem for p in t.glob('*.py') if not p.name.endswith('_validate.py'))
    vals = {p.name[:-len('_validate.py')] for p in t.glob('*_validate.py')}
    missing = [x for x in tools if x not in vals]
    selfarm = [m for m in missing if NOT_A_SUBJECT.search(m)]
    subjects = [m for m in missing if not NOT_A_SUBJECT.search(m)]

    suites = {p: p.read_text(encoding='utf-8', errors='ignore')
              for p in (root / 'tests').rglob('*.py')} if (root / 'tests').is_dir() else {}
    tools_tests = {p: p.read_text(encoding='utf-8', errors='ignore')
                   for p in t.glob('test_*.py')}
    workflow = wf.read_text(encoding='utf-8')

    rows = []
    for s in subjects:
        rx = re.compile(r'\b%s\b' % re.escape(s))
        if any(rx.search(v) for v in suites.values()):
            where = 'tests/ suite'
        elif any(rx.search(v) for v in tools_tests.values()):
            where = 'tools/test_*.py (run-time discovery)'
        elif '--self-test' in (t / (s + '.py')).read_text(encoding='utf-8', errors='ignore'):
            where = 'its own --self-test'
        else:
            where = 'NOTHING FOUND'
        gate = 'gate' if re.search(r'\b%s\.py\b' % re.escape(s), workflow) else '-'
        rows.append((s, where, gate))

    print('tools: %d | validators: %d | no *_validate.py: %d'
          % (len(tools), len(vals), len(missing)))
    print('  themselves a probe/arm/test/demo: %d' % len(selfarm))
    print('  real subjects without a validator: %d' % len(subjects))
    print()
    print('%-36s %-34s %s' % ('subject', 'armed where', 'in gate?'))
    for s, where, gate in sorted(rows):
        print('%-36s %-34s %s' % (s, where, gate))
    print()
    counts = {}
    for _, where, _ in rows:
        counts[where] = counts.get(where, 0) + 1
    for where, n in sorted(counts.items()):
        print('  %-34s %d' % (where, n))
    if counts.get('NOTHING FOUND'):
        print()
        print('RESULT=SUBJECTS_WITH_NO_ARM_FOUND')
    else:
        print()
        print('RESULT=EVERY_SUBJECT_ARMED_SOMEWHERE')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
