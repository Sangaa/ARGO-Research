#!/usr/bin/env python3
"""Mutations of HORUS's paired_binary_bounds that his own validator does NOT arm.

`tools/paired_binary_bounds_validate.py` (R33, Research #711) freezes 12 arms:
five input guards, four cap/accounting shapes, one enumeration-cost shape, the
discordant closed form, and a CRASH control. Those arms prove the tests can fail
where HORUS looked. This probe asks the other question -- whether the TEST SUITE
catches the places he did not arm -- because an arm list is a statement about
where its author looked, never a measurement of coverage.

Six unarmed places, chosen as the ones where a wrong answer would be
BELIEVED: the Frechet lower bound itself, the upper bound, the gains and losses
closed forms, the observed-pair direction convention, and the equal-denominator
check.

Discipline, both failures this seat has made before:

  * BASELINE FIRST, in the staged layout. The unmutated tool and test are run in
    the temporary tree before anything is mutated, and nothing is scored unless
    that run is exit 0 with the full test count. A red from a tree where the
    test cannot import its subject is not a mutation being caught.
  * A CRASH IS NOT A CATCH. A mutant that fails at import is reported CRASH, not
    CAUGHT, following HORUS's own rule and the Library card
    `a-crashed-mutant-is-not-a-caught-mutation-20261218`.
  * AN INERT MUTATION IS NOT A GAP. Before the suite is run at all, each mutant's
    own answers are compared with the baseline's over a grid of (n, a, b). A
    mutant that answers IDENTICALLY everywhere changed no behaviour, so the
    suite had nothing to catch and the arm reads INERT, never MISSED. This probe
    reported one such mutation as a gap on its first run -- `min(a, b)` ->
    `min(a, b, a + b)`, which is equal for every non-negative a and b -- and that
    is the error class this seat published on 2026-12-15. U3 is kept, with its
    expectation corrected to INERT, as the control that keeps the check honest.

    python3 -I claude_rev_r33_paired_bounds_unarmed_mutations_20261221.py <root>

Exit 0 when every behaviour-changing mutation is CAUGHT by the existing suite
and the inert control reads INERT; 1 when one is MISSED (a real gap) or CRASH.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
TOOL = ROOT / 'tools/paired_binary_bounds.py'
TEST = ROOT / 'tests/test_paired_binary_bounds.py'
FAILED_RE = re.compile(r"^(?:FAIL|ERROR): (test_\w+) ", re.M)
RAN_RE = re.compile(r"^Ran (\d+) tests? in ", re.M)

# (label, old text, new text) -- none of these appears in HORUS's ARMS list.
MUTATIONS = [
    ('U1 Frechet lower bound widened',
     'overlap_min = max(0, a + b - n)', 'overlap_min = max(0, a + b - n - 1)'),
    ('U2 Frechet lower bound dropped to zero',
     'overlap_min = max(0, a + b - n)', 'overlap_min = 0'),
    # Kept deliberately: min(a,b,a+b) == min(a,b) for every non-negative a, b,
    # so this arm must read INERT. It is the control for the inertness check.
    ('U3 control: provably inert rewrite',
     'overlap_max = min(a, b)', 'overlap_max = min(a, b, a + b)'),
    ('U7 overlap upper bound raised by one',
     'overlap_max = min(a, b)', 'overlap_max = min(a, b) + 1'),
    ('U8 overlap upper bound reads the larger margin',
     'overlap_max = min(a, b)', 'overlap_max = max(a, b)'),
    ('U4 gains closed form reads the wrong margin',
     'gains = (a - overlap_max, a - overlap_min)',
     'gains = (b - overlap_max, b - overlap_min)'),
    ('U5 observed gains/losses swapped',
     '        elif a == 1:\n            gains += 1\n        else:\n            losses += 1\n',
     '        elif a == 1:\n            losses += 1\n        else:\n            gains += 1\n'),
    ('U6 equal-denominator check off',
     'if n_a != n_b:', 'if False:'),
]


def stage(tool_text: str) -> Path:
    tree = Path(tempfile.mkdtemp())
    (tree / 'tools').mkdir()
    (tree / 'tests').mkdir()
    (tree / 'tools' / TOOL.name).write_text(tool_text, encoding='utf-8')
    shutil.copy2(TEST, tree / 'tests' / TEST.name)
    return tree


def _grid():
    """Payloads the inertness comparison runs. It must cover every mode and every
    rejection path a mutation could touch, or `INERT` is a claim about the grid
    rather than about the mutant. The first version of this probe covered
    `marginal` only and therefore called a gains/losses SWAP in `paired` mode
    inert -- the suite had in fact caught it. Both modes and the rejection paths
    are here for that reason."""
    out = []
    for n in (1, 2, 3, 5, 8):
        for a in range(n + 1):
            for b in range(n + 1):
                out.append('{"mode":"marginal","a":{"population_size":%d,"successes":%d,'
                           '"population_id":"P"},"b":{"population_size":%d,"successes":%d,'
                           '"population_id":"P"}}' % (n, a, n, b))
    # `paired` mode: every 0/1 assignment over three matched ids, so a swapped
    # direction, a mis-set tie and a mis-set discordant all show up.
    ids = ('x', 'y', 'z')
    for mask_a in range(8):
        for mask_b in range(8):
            av = {k: (mask_a >> i) & 1 for i, k in enumerate(ids)}
            bv = {k: (mask_b >> i) & 1 for i, k in enumerate(ids)}
            body = lambda d: ','.join('"%s":%d' % (k, v) for k, v in d.items())
            out.append('{"mode":"paired","a":{%s},"b":{%s}}' % (body(av), body(bv)))
    # The rejection paths, so a guard turned off is never called inert.
    out += [
        '{"mode":"marginal","a":{"population_size":4,"successes":2,"population_id":"P"},'
        '"b":{"population_size":5,"successes":2,"population_id":"P"}}',      # denominators
        '{"mode":"marginal","a":{"population_size":4,"successes":2,"population_id":"P"},'
        '"b":{"population_size":4,"successes":2,"population_id":"Q"}}',      # labels
        '{"mode":"marginal","a":{"population_size":4,"successes":9,"population_id":"P"},'
        '"b":{"population_size":4,"successes":2,"population_id":"P"}}',      # above n
        '{"mode":"marginal","a":{"population_size":4,"successes":2,"population_id":" "},'
        '"b":{"population_size":4,"successes":2,"population_id":" "}}',      # blank label
        '{"mode":"marginal","a":null,"b":null}',                              # null sides
        '{"mode":"paired","a":[1],"b":[1]}',                                  # non-mapping
        '{"mode":"paired","a":{" ":1},"b":{" ":1}}',                          # blank id
        '{"mode":"paired","a":{"x":1},"b":{"y":1}}',                          # id sets differ
        '{"mode":"paired","a":{},"b":{}}',                                    # empty
        '{"mode":"nonsense"}',
    ]
    return out


GRID = _grid()


def answers(tree: Path) -> str:
    """The tool's own answers over GRID, as one string, for inertness."""
    out = []
    tool = tree / 'tools' / TOOL.name
    for payload in GRID:
        p = subprocess.run([sys.executable, '-I', str(tool)], input=payload,
                           capture_output=True, text=True, timeout=120)
        out.append('rc=%d %s %s' % (p.returncode, p.stdout.strip(), p.stderr.strip()))
    return '\n'.join(out)


def run_suite(tree: Path):
    p = subprocess.run([sys.executable, '-I', str(tree / 'tests' / TEST.name)],
                       capture_output=True, text=True, timeout=900, cwd=tree)
    ran = RAN_RE.search(p.stdout + p.stderr)
    return (p.returncode,
            int(ran.group(1)) if ran else None,
            set(FAILED_RE.findall(p.stdout + p.stderr)))


def main() -> int:
    if not TOOL.exists() or not TEST.exists():
        print('UNVERIFIED: subject or test absent, so nothing was mutated.')
        return 2
    base_text = TOOL.read_text(encoding='utf-8')

    rc, ran, failed = run_suite(stage(base_text))
    print('BASELINE in the staged tree: exit=%d ran=%s failed=%d' % (rc, ran, len(failed)))
    if rc != 0 or not ran or failed:
        print('REFUSING TO SCORE: the unmutated suite does not pass in this layout,')
        print('so a red below would measure the layout, not a mutation.')
        print('RESULT=UNVERIFIED')
        return 2
    total = ran
    base_answers = answers(stage(base_text))

    bad = 0
    for label, old, new in MUTATIONS:
        if base_text.count(old) != 1:
            print('%-44s NEEDLE_%s' % (label, 'MISSING' if not base_text.count(old) else 'AMBIGUOUS'))
            bad += 1
            continue
        mutant = stage(base_text.replace(old, new))
        if answers(mutant) == base_answers:
            print('%-44s %-7s (identical answers over %d grid cells: nothing to catch)'
                  % (label, 'INERT', len(GRID)))
            bad += label.startswith('U3') is False      # only U3 is expected inert
            continue
        rc, ran, failed = run_suite(mutant)
        if ran != total:
            verdict = 'CRASH'            # never a catch
        elif rc != 0 and failed:
            verdict = 'CAUGHT'
        else:
            verdict = 'MISSED'
        bad += verdict != 'CAUGHT'
        print('%-44s %-7s exit=%d ran=%s failing=%s'
              % (label, verdict, rc, ran,
                 ','.join(sorted(failed)[:3]) + ('...' if len(failed) > 3 else '') or '-'))
    print('RESULT=%s' % ('ALL_UNARMED_CAUGHT' if not bad else 'GAPS:%d' % bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
