#!/usr/bin/env python3
"""Which guards in a tool does its own validator never exercise?

WHY THIS EXISTS. On 2026-12-17 this seat found a hole in three of its own
validators, in one day, and found each the same way: by removing a guard from
the tool by hand and noticing the validator stayed green.

  * self_observation_validate scored 25/25 while a tool that stamped EVERY
    record `authoritative: True` -- nothing read the flag a caller acts on.
  * independence_validate stayed green with the name-equality ceiling deleted,
    because the only path its cases took passed through classify() first.
  * parallel_surface_validate stayed green with the recency cutoff deleted,
    because every fixture branch was seconds old and none had to be excluded.

Three for three, and every one was found only because somebody remembered to
try. A validator that is never attacked is a claim about the validator, not a
measurement of it. This does the attacking.

HOW. For each tool with a validator beside it, each candidate guard's condition
is weakened in place -- ` and False` appended, which preserves the file's
structure exactly where `if False:` can orphan a block and break the module
outright. That mistake was made twice by hand today and read as 0/26 and 0/16,
scores that measure a broken file and say nothing about a guard. The mutated
file must still parse AND still import before the validator is run, so a crash
is never scored as coverage.

WHAT A RESULT MEANS, and the direction of its error. A guard reported as
UNCOVERED is one whose removal the validator did not notice. That is not proof
of a defect: some guards are defence in depth and provably cannot change an
outcome, which this cannot see and which the tools here say so in their own
comments. So UNCOVERED over-states, and the output is a list to read before
trusting a green validator, never a verdict. The opposite error -- calling an
uncovered guard covered -- would be the dangerous one, and cannot happen here:
a validator that goes red went red.

KNOWN OF ITSELF. Three of this file's own guards -- the bytecode clear, the
`-B` on the validator run, and the import check -- are not covered by its
validator, and the reason is in the validator's output. They repair an
order-dependence that no fixture small enough to build here can exhibit. The
tool reports of itself exactly what it reports of others, which is the only
honest way to ship it.

    python3 -I tools/uncovered_guards.py tools/self_observation.py
    python3 -I tools/uncovered_guards.py tools          # every pair, bounded
"""
import ast
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

# Conditions that belong to argument handling or to reading the filesystem
# rather than to the tool's judgement. Weakening these says nothing useful and
# costs a validator run each.
SKIP = re.compile(r'\b(argv|__main__|is_file|is_dir|exists|read_text|suffix\s*(==|!=)'
                  r'|encoding|OSError|KeyboardInterrupt)\b')

MAX_GUARDS = 12          # per tool, newest-first by line; bounds a sweep
RUN_TIMEOUT = 900


# A tool's own self-check is exercised by running the tool, not by the sibling
# validator, so a guard inside one is reported UNCOVERED every time and means
# nothing. This filter was added after the very first run of this file produced
# exactly that: self_observation.py:149, which is the `if not ok:` inside
# _self_check's own `check()` helper. A tool whose first use produces a false
# positive is a tool that has to say so.
SELF_CHECK_NAMES = ('_self_check', 'self_check', '_selfcheck')


def _self_check_line_span(tree):
    """Line ranges belonging to a self-check function, nested helpers included."""
    spans = []
    for node in ast.walk(tree):
        if (isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and node.name in SELF_CHECK_NAMES):
            spans.append((node.lineno, getattr(node, 'end_lineno', node.lineno)))
    return spans


def candidate_guards(path):
    """Conditions in this file that look like judgement rather than plumbing."""
    src = path.read_text(encoding='utf-8')
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return None, src
    spans = _self_check_line_span(tree)
    lines = src.splitlines(keepends=True)
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.If, ast.While)):
            continue
        test = node.test
        # One line only: a multi-line condition cannot be patched by appending
        # to its text without re-indenting, and guessing there is how a mutation
        # silently stops being the mutation it claims to be.
        if getattr(test, 'end_lineno', None) != test.lineno:
            continue
        seg = lines[test.lineno - 1]
        text = seg[test.col_offset:test.end_col_offset]
        if not text.strip() or SKIP.search(text):
            continue
        if any(a <= test.lineno <= b for a, b in spans):
            continue
        out.append({'line': test.lineno, 'col': test.col_offset,
                    'end': test.end_col_offset, 'text': text.strip()})
    out.sort(key=lambda g: -g['line'])
    return out, src


def weaken(src, guard):
    """Append ` and False` to one condition, leaving every other byte alone."""
    lines = src.splitlines(keepends=True)
    i = guard['line'] - 1
    line = lines[i]
    lines[i] = (line[:guard['col']] + '(' + line[guard['col']:guard['end']]
                + ') and False' + line[guard['end']:])
    return ''.join(lines)


def _usable(path, text):
    """Does the mutated file still parse and still import, IN PLACE?

    Both, in that order. A mutation that breaks the module makes every arm fail
    for a reason that has nothing to do with the guard, and reading that as
    coverage is the error this file was written after making twice.

    IN PLACE, and by ABSOLUTE path: a relative path with a changed working
    directory resolves under the new directory and finds nothing, which was the
    second bug in this same function. IN PLACE is its whole correctness, and the
    first version got it wrong: it wrote the mutation to a temp directory and imported it
    there, where the module's neighbours do not exist. Every tool that imports a
    sibling -- independence.py imports self_observation -- then failed to import
    for that reason alone, every guard came back NOT_TESTABLE, and the run
    printed NONE. A sweep that probed nothing read as clean, which is this
    file's own defect class inside this file, found on its first serious use.
    """
    try:
        compile(text, str(path), 'exec')
    except (SyntaxError, ValueError):
        return False, 'does not compile'
    original = path.read_text(encoding='utf-8')
    try:
        path.write_text(text, encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', '-c',
                            'import importlib.util;'
                            's=importlib.util.spec_from_file_location("m",%r);'
                            'm=importlib.util.module_from_spec(s);'
                            's.loader.exec_module(m)' % str(path.resolve())],
                           capture_output=True, timeout=120,
                           cwd=str(path.resolve().parent))
        # and leave no bytecode behind for the validator run to pick up
        shutil.rmtree(path.resolve().parent / '__pycache__', ignore_errors=True)
        if r.returncode:
            tail = (r.stderr or b'').decode('utf-8', 'replace').strip().splitlines()
            return False, 'does not import (%s)' % (tail[-1][:60] if tail else '?')
        return True, 'ok'
    except subprocess.TimeoutExpired:
        return False, 'import timed out'
    finally:
        path.write_text(original, encoding='utf-8')


def probe_tool(tool, validator, max_guards=MAX_GUARDS):
    guards, src = candidate_guards(tool)
    if guards is None:
        return {'tool': tool, 'error': 'the tool does not parse'}
    shutil.rmtree(tool.parent / '__pycache__', ignore_errors=True)
    base_rc = subprocess.run([sys.executable, '-I', '-B', str(validator)],
                             capture_output=True, timeout=RUN_TIMEOUT).returncode
    if base_rc != 0:
        return {'tool': tool, 'error': 'the validator is already red (exit %d); '
                                       'coverage cannot be measured against it'
                                       % base_rc}
    rows = []
    for g in guards[:max_guards]:
        text = weaken(src, g)
        ok, why = _usable(tool, text)
        if not ok:
            rows.append(dict(g, verdict='NOT_TESTABLE', detail=why))
            continue
        original = tool.read_text(encoding='utf-8')
        try:
            tool.write_text(text, encoding='utf-8')
            # Clear bytecode before every run, and run with -B so this run
            # writes none. Without both, the answer for a guard depended on how
            # many guards had been probed before it: the same mutation read
            # COVERED alone and UNCOVERED as the eleventh of twelve. A
            # measurement whose result depends on what was measured before it is
            # not a measurement, and that is the defect this file exists to find.
            shutil.rmtree(tool.parent / '__pycache__', ignore_errors=True)
            rc = subprocess.run([sys.executable, '-I', '-B', str(validator)],
                                capture_output=True, timeout=RUN_TIMEOUT).returncode
        except subprocess.TimeoutExpired:
            rc = None
        finally:
            tool.write_text(original, encoding='utf-8')
        if rc is None:
            rows.append(dict(g, verdict='NOT_TESTABLE', detail='validator timed out'))
        else:
            rows.append(dict(g, verdict='COVERED' if rc != 0 else 'UNCOVERED',
                             detail='validator exit %d' % rc))
    return {'tool': tool, 'validator': validator, 'rows': rows,
            'skipped': max(0, len(guards) - max_guards)}


def main(argv) -> int:
    if len(argv) < 2:
        print('UNVERIFIED: usage: %s <tool.py | directory>'
              % pathlib.Path(argv[0]).name)
        return 2
    target = pathlib.Path(argv[1])
    if not target.exists():
        print('UNVERIFIED: %s does not exist' % target)
        return 2

    if target.is_dir():
        pairs = []
        for v in sorted(target.glob('*_validate.py')):
            t = v.with_name(v.name[:-len('_validate.py')] + '.py')
            if t.is_file():
                pairs.append((t, v))
    else:
        v = target.with_name(target.stem + '_validate.py')
        if not v.is_file():
            print('UNVERIFIED: no validator beside %s (looked for %s)'
                  % (target.name, v.name))
            return 2
        pairs = [(target, v)]
    if not pairs:
        print('UNVERIFIED: no tool/validator pair found under %s' % target)
        return 2

    uncovered, errors, tested, skipped_rows = [], [], 0, 0
    for tool, validator in pairs:
        res = probe_tool(tool, validator)
        print('\n%s' % tool.name)
        if 'error' in res:
            print('   UNVERIFIED %s' % res['error'])
            errors.append((tool.name, res['error']))
            continue
        for r in res['rows']:
            tested += 1
            mark = {'COVERED': 'ok       ', 'UNCOVERED': 'UNCOVERED',
                    'NOT_TESTABLE': 'skipped  '}[r['verdict']]
            print('   %s line %-5d %s' % (mark, r['line'], r['text'][:58]))
            if r['verdict'] == 'UNCOVERED':
                uncovered.append((tool.name, r['line'], r['text']))
            elif r['verdict'] == 'NOT_TESTABLE':
                skipped_rows += 1
        if res['skipped']:
            print('   (%d further guard(s) not probed: bounded at %d per tool)'
                  % (res['skipped'], MAX_GUARDS))

    # A run that could not probe anything is not a clean run. The first
    # version of this summary said NONE over twelve NOT_TESTABLE rows, which
    # is the defect this file exists to find, printed by this file.
    really_probed = tested - skipped_rows
    verdict = ('FOUND' if uncovered else
               'UNVERIFIED' if really_probed == 0 else 'NONE')
    print('\nUNCOVERED_GUARDS=%s (%d uncovered of %d actually probed; '
          '%d not testable, across %d pair(s)%s)'
          % (verdict, len(uncovered), really_probed, skipped_rows, len(pairs),
             ', %d pair(s) UNVERIFIED' % len(errors) if errors else ''))
    if really_probed == 0:
        print('  NOTHING WAS PROBED. This is not a pass: every candidate guard')
        print('  was refused before the validator ran. Read the skipped rows.')
    for name, line, text in uncovered:
        print('  %s:%d  %s' % (name, line, text[:66]))
    print('SCOPE: single-line conditions that look like judgement, weakened one')
    print('  at a time with ` and False`, with the mutated file required to')
    print('  parse AND import before the validator is run. An UNCOVERED guard is')
    print('  one whose removal the validator did not notice -- NOT a proven')
    print('  defect: a guard can be defence in depth and provably unable to')
    print('  change an outcome, which this cannot see. So the count OVER-states,')
    print('  and the list is to read before trusting a green validator. The')
    print('  opposite error cannot happen here: a validator that went red, went')
    print('  red. Multi-line conditions, and anything matching the plumbing')
    print('  filter, are not probed at all and are silent, not clean. Guards')
    print('  inside a tool\'s own _self_check are skipped: the sibling validator')
    print('  never runs one, so reporting it would be a false positive -- which')
    print('  is what this file\'s own first run produced before the filter.')
    if uncovered:
        return 1
    return 2 if (errors or really_probed == 0) else 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
