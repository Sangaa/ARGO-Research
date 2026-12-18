#!/usr/bin/env python3
"""The CI step that runs engine_link1 must be able to go red, for the right reason (E8).

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle). AUTHOR-VERIFIED.

The workflow step runs `run_engine.py --research . --library <clone> --controls` and reads
only its exit code. This validator runs that same command line, as a script, on three
copies of run_engine.py and checks the exit code AND the verdict line, so a crash or an
import error cannot pass for a caught defect (SEMER: a non-zero exit is not evidence):

  clean             -> rc 0, last line 'ENGINE=RUNS'
  engine broken     -> main() runs the engine with the receipted command failing:
                       rc 1, last line 'ENGINE=BROKEN at stage A'
  control blind     -> the 'one flipped observation' control expects stage C instead of B:
                       rc 1, last line names that control as not discriminating

Each mutation is located inside main() by ast and confirmed to have changed the source.
Run: python3 -I -B ci_step_validate.py --research R --library L   (exit 0 = DISCRIMINATING)
"""
import argparse
import ast
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent


def main_span(src):
    """(first, last) 1-based line numbers of the module-level main() function."""
    hits = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == 'main']
    if len(hits) != 1:
        return None
    return hits[0].lineno, hits[0].end_lineno


def mutate_in_main(src, old, new):
    """Replace exactly one occurrence of `old` that lies inside main(); None if not exactly one."""
    span = main_span(src)
    if span is None:
        return None
    lines = src.splitlines(keepends=True)
    body = ''.join(lines[span[0] - 1:span[1]])
    if body.count(old) != 1:
        return None
    out = ''.join(lines[:span[0] - 1]) + body.replace(old, new) + ''.join(lines[span[1]:])
    return out if out != src else None


def run(source, research, library):
    with tempfile.TemporaryDirectory() as tmp:
        script = pathlib.Path(tmp) / 'run_engine.py'
        script.write_text(source)
        p = subprocess.run([sys.executable, '-I', '-B', str(script), '--research', str(research),
                            '--library', str(library), '--controls'],
                           capture_output=True, text=True, timeout=900)
    lines = p.stdout.strip().splitlines()
    return p.returncode, (lines[-1] if lines else ''), p.stderr[-800:]


def main(argv):
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--research', required=True)
    a.add_argument('--library', required=True)
    args = a.parse_args(argv)
    research, library = pathlib.Path(args.research).resolve(), pathlib.Path(args.library).resolve()
    src = (HERE / 'run_engine.py').read_text()
    bad = []

    rc, last, err = run(src, research, library)
    ok = rc == 0 and last == 'ENGINE=RUNS'
    print('clean -> rc 0, ENGINE=RUNS (rc %d, %r):' % (rc, last), ok)
    bad += [] if ok else ['clean']

    arms = [
        ('engine broken', 'rc, stage, report = engine(research, library)\n',
         'rc, stage, report = engine(research, library, break_probe=True)\n',
         lambda rc, last: rc == 1 and last == 'ENGINE=BROKEN at stage A'),
        ('control blind', "('one flipped observation', {'flip': True}, 'B')",
         "('one flipped observation', {'flip': True}, 'C')",
         lambda rc, last: rc == 1 and last.startswith('ENGINE=RUNS but controls not discriminating')
         and 'one flipped observation' in last),
    ]
    for name, old, new, want in arms:
        mut = mutate_in_main(src, old, new)
        if mut is None:
            print('%s: mutation site not found exactly once inside main(): False' % name)
            bad.append(name + '-site')
            continue
        rc, last, err = run(mut, research, library)
        ok = want(rc, last)
        print('%s -> step goes red for this reason (rc %d, %r):' % (name, rc, last), ok)
        if not ok and err.strip():
            print('  stderr tail:', err.strip().splitlines()[-1])
        bad += [] if ok else [name]

    print('RESULT=%s' % ('DISCRIMINATING' if not bad else 'NOT_DISCRIMINATING ' + ','.join(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
