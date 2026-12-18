#!/usr/bin/env python3
"""HERMUZ probe: remove each guard condition of a tool family, one at a time,
and ask the family's own unittest modules whether they notice.

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud), SESSION_ID=UNKNOWN.

Why a probe and not a tool: CLAUDE's tools/uncovered_guards.py already does
this attack, but it pairs a tool with a sibling `<tool>_validate.py`. The
session kernel (family C, HORUS) has no validators; it is tested by
tests/test_session_*.py. This probe reuses uncovered_guards.candidate_guards()
and its `and False` weakening (so the mutation set is CLAUDE's, not a new
definition) and swaps the judge for the unittest modules. Whether
uncovered_guards should learn a `--tests` judge is CLAUDE's call.

Usage (from anywhere; REPO must be a git checkout because three capsule
tests read history with `git show`):
    python3 -I -B guard_part_removal_probe.py REPO OUT.json [--jobs 2]

A mutant is scored at its first failing module (modules that name the tool
run first); a survivor has run every module. TIMEOUT counts as a kill and is
listed as such.

Controls built in:
  * every mutant must ast.parse and must textually differ from the original;
  * baseline: every judge module is run unmutated first and must exit 0,
    else the probe exits 2 (a red baseline makes every mutant "killed");
  * positive control: one mutant that replaces a whole tool with
    `raise SystemExit(97)` must be killed, else exit 2 (the judge is blind).
"""
import ast
import concurrent.futures as cf
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

TOOLS = ['session_decision', 'session_cycle_guard', 'session_checkpoint_store',
         'session_checkpoint_resume', 'session_command_receipt',
         'session_receipt_review', 'session_recovery_route',
         'session_capability_probe', 'session_experience_applicability',
         'install_session_kernel', 'run_portable_session_pilot']
JUDGES = sorted(set(['test_recovery_missing_task_R01.py', 'test_unfailable_assertions.py']))
TIMEOUT = 60


def judges(repo):
    mods = sorted(p.name for p in (repo / 'tests').glob('test_session_*.py'))
    return mods + [j for j in JUDGES if (repo / 'tests' / j).is_file()]


def run_judges(copy, mods, first=False):
    killers = []
    for m in mods:
        if first and killers:
            break
        try:
            r = subprocess.run([sys.executable, '-I', '-B', f'tests/{m}'], cwd=copy,
                               capture_output=True, timeout=TIMEOUT)
            if r.returncode != 0:
                killers.append(m)
        except subprocess.TimeoutExpired:
            killers.append(m + ':TIMEOUT')
    return killers


def main(argv):
    repo = pathlib.Path(argv[1]).resolve()
    out = pathlib.Path(argv[2])
    jobs = int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else 2
    sys.path.insert(0, str(repo / 'tools'))
    import uncovered_guards as ug  # CLAUDE's candidate set, unchanged
    mods = judges(repo)
    work = pathlib.Path(tempfile.mkdtemp(prefix='hz-gpr-'))
    copies = []
    for i in range(jobs):
        c = work / f'c{i}'
        shutil.copytree(repo, c, symlinks=True)
        copies.append(c)

    base = run_judges(copies[0], mods)
    if base:
        print('BASELINE RED:', base); return 2

    mutants = []
    for t in TOOLS:
        p = repo / 'tools' / f'{t}.py'
        src = p.read_text(encoding='utf-8')
        guards, _ = ug.candidate_guards(p)
        lines = src.splitlines(keepends=True)
        for g in guards or []:
            # CLAUDE's own weaken(): it parenthesises the condition. v1 of this
            # probe appended ` and False` bare, which binds only to the last
            # operand of an `or` -- an inert mutation scored as a survivor.
            msrc = ug.weaken(src, g)
            ast.parse(msrc)
            assert msrc != src
            mutants.append({'tool': t, 'line': g['line'], 'text': g['text'], 'src': msrc})
    # positive control
    mutants.append({'tool': 'session_decision', 'line': 0, 'text': 'POSITIVE_CONTROL',
                    'src': 'raise SystemExit(97)\n'})

    free = list(copies)

    def one(m):
        c = free.pop()
        f = c / 'tools' / f"{m['tool']}.py"
        orig = f.read_bytes()
        # Codex review on ARGO-Research #571 (finding 4973465262): every weaken()
        # adds the same byte count, copies keep __pycache__, and child processes
        # the tests launch run without -B, so a mutant written in the same mtime
        # second as the last one can execute the previous mutant's bytecode.
        # Drop every cache before each judge run (v3).
        for pc in c.rglob('__pycache__'):
            shutil.rmtree(pc, ignore_errors=True)
        try:
            f.write_text(m['src'], encoding='utf-8')
            rel = [m2 for m2 in mods if m['tool'] in (c / 'tests' / m2).read_text(encoding='utf-8')]
            order = rel + [m2 for m2 in mods if m2 not in rel]
            k = run_judges(c, order, first=True)
            print(f"{m['tool']}:{m['line']} -> {k[:1] or 'SURVIVED'}", flush=True)
        finally:
            f.write_bytes(orig)
            free.append(c)
        return {k2: v for k2, v in m.items() if k2 != 'src'} | {'killers': k}

    with cf.ThreadPoolExecutor(jobs) as ex:
        res = list(ex.map(one, mutants))
    shutil.rmtree(work)
    pc = [r for r in res if r['text'] == 'POSITIVE_CONTROL'][0]
    res = [r for r in res if r['text'] != 'POSITIVE_CONTROL']
    surv = [r for r in res if not r['killers']]
    summary = {'judges': mods, 'mutants': len(res), 'killed': len(res) - len(surv),
               'survivors': surv, 'positive_control_killers': pc['killers'],
               'per_tool': {t: [sum(1 for r in res if r['tool'] == t),
                                sum(1 for r in surv if r['tool'] == t)] for t in TOOLS},
               'results': res}
    out.write_text(json.dumps(summary, indent=1, ensure_ascii=False))
    print(f"mutants={len(res)} killed={len(res)-len(surv)} survivors={len(surv)} "
          f"positive_control_killed={bool(pc['killers'])}")
    for t, (n, s) in summary['per_tool'].items():
        print(f'  {t}: {n} mutants, {s} survived')
    for s in surv:
        print(f"  SURVIVOR {s['tool']}:{s['line']}  {s['text']}")
    return 0 if pc['killers'] else 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
