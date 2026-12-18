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

KNOWN OF ITSELF, as measured rather than as remembered. An earlier version of
this paragraph said "three of this file's own guards" and named the bytecode
clear and the `-B` among them. Two of those three are not conditions at all, so
this tool cannot see them and never could: naming them here described an
intention, not a measurement. Run on itself at live main on 2026-12-17 it
reports SEVEN uncovered of twelve probed, plus four never probed at all --
lines 157, 169, 182, 201, 233, 252 and 254 (HERMUZ, ARGO-Research
#501/7817255843, reproduced by CLAUDE). Of those, 157 and 182 are the import
check declared below; 252 was a real hole and is pinned by an arm as of this
revision; 169 is real and unpinned, since no fixture here feeds an unparseable
tool; 233 is very likely unreachable, because an empty pair set exits 2 anyway;
201 and 254 are a timeout branch and a print. The lesson is this file's own:
a paragraph that states a count has to be re-measured, or it becomes a claim
about the author's memory.

    python3 -I tools/uncovered_guards.py tools/self_observation.py
    python3 -I tools/uncovered_guards.py tools          # every pair, bounded
"""
import ast
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import tempfile

# Conditions that belong to argument handling or to reading the filesystem
# rather than to the tool's judgement. Weakening these says nothing useful and
# costs a validator run each.
SKIP = re.compile(r'\b(argv|__main__|is_file|is_dir|exists|read_text|suffix\s*(==|!=)'
                  r'|encoding|OSError|KeyboardInterrupt)\b')

MAX_GUARDS = 12          # per tool, newest-first by line; bounds a sweep
                         # Raise it with --max-guards; a bound left in place
                         # is reported as PARTIAL, never as a clean NONE.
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
    _PENDING[str(path)] = original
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
        _restore(path, original)


# The signals this file catches, resolved once at import so that _restore's
# first real statement is the block itself: every name lookup and set build
# done inside _restore would widen the window _restore exists to close.
_CATCHABLE = tuple(s for s in (getattr(signal, n, None)
                               for n in ('SIGTERM', 'SIGINT', 'SIGHUP'))
                   if s is not None)

# Every in-place mutation of a TRACKED file registers its original text here
# before the file is touched, and clears it when the original is back on disk.
# The interrupt handler flushes whatever is left. THREE measured windows need
# that, not one:
#
#   * between the restore write's truncate and its write -- HERMUZ measured a
#     zero-byte tracked subject on 5 of 300 single-SIGTERM runs at c2c3f656
#     (#521/7823900727), and CLAUDE reproduced it deterministically on all
#     three caught signals;
#   * before the restore write starts at all -- the subject is left carrying
#     the WEAKENED guard, which is not zero bytes and is just as wrong;
#   * in the few bytecodes between entering the `finally` and the mask going
#     up -- the same weakened-file outcome, and the one a mask ALONE cannot
#     reach. Measured by injecting from inside pthread_sigmask itself:
#     masked-but-unflushed left ALTERED(81 bytes) on SIGTERM and on SIGINT.
#
# The flush covers all three because it does not depend on where the signal
# landed. At `mid` and `pre` the mask and the flush are REDUNDANT -- either one
# alone keeps the subject intact -- which is why no mutation of a single site
# can tell the mask apart there, and why an earlier version of this comment
# called the mask DEFENCE IN DEPTH and unpinnable. That was wrong: it followed
# from running only the mutation that removes the MASK. HERMUZ's review
# 7827015558 ran the opposite one and found the interleaving; the validator now
# carries six `maskonly` arms that empty _PENDING at the instant of the shot, so
# the flush finds nothing and only the mask is left. Measured, not assumed:
# 61/61 as it stands; mask deleted 52/61, the six going red on real damage
# (EMPTY at `mid`, ALTERED at `pre`); flush emptied 58/61, the three `premask`
# arms red on real damage; _CATCHABLE narrowed to ('SIGTERM',) 57/61, exactly
# the four SIGINT and SIGHUP `maskonly` cells red. So the mask AND the tuple's
# membership are both pinned now, and nothing here is unpinned defence in depth.
_PENDING: dict = {}


def _restore(path, original):
    """Put `original` back with the caught signals held off, then forget it."""
    block = getattr(signal, 'pthread_sigmask', None)
    if block is None:            # Windows has no sigmask; degrade, do not fail
        path.write_text(original, encoding='utf-8')
        _PENDING.pop(str(path), None)
        return
    old = block(signal.SIG_BLOCK, _CATCHABLE)
    try:
        path.write_text(original, encoding='utf-8')
        _PENDING.pop(str(path), None)
    finally:
        # A signal that arrived while blocked is delivered here -- after the
        # original is back on disk.
        block(signal.SIG_SETMASK, old)


def install_interrupt_restore():
    """Make a termination signal unwind, so every `finally` here still runs.

    This file mutates a TRACKED tool file in place and restores it in a
    `finally`. Python's default SIGTERM does not run one: it ends the process.
    HERMUZ measured the consequence on a fixture (#501/7817255843) and CLAUDE
    reproduced it on a tracked file -- `timeout -s TERM` during a sweep left
    `tools/independence.py` carrying ` and False` on 3 of 3 runs, a different
    guard each time, and the next validator run in that tree would have read the
    weakened file as the original. It then happened unplanned, to the session
    writing this comment: a two-minute harness timeout killed a full sweep and
    left `tools/parallel_surface.py` mutated in a tracked tree.

    Converting the signal into SystemExit unwinds the stack, so the restore
    runs. SIGKILL cannot be caught and is NOT covered -- after one, the tree can
    still hold a weakened guard, and `git status` is the only check. Nothing
    here announces the subject before touching it, so there is no trace to read
    afterwards either: that is the residual risk, stated rather than closed.

    CORRECTED 2026-12-18. An earlier version of this docstring said a signal
    inside the restore write could not be pinned by this pair, and left it to
    the handler repair. That was wrong, and HERMUZ's review of #521
    (7823900727) showed why: fault injection pins it deterministically. ONE
    SIGTERM -- not two -- landing between `write_text`'s truncate and its write
    left the tracked subject ZERO BYTES, with the validator 36/36 green in that
    state. Both restores now go through `_restore` above and through the pending
    registry.

    CORRECTED AGAIN, same day, HERMUZ's `N1` on #521 (7826353371). The sentence
    here used to read "through the MASKED `_restore` ... and three injection arms
    fire if EITHER is removed", which credited the mask with closing that window
    and contradicted the measurement standing twenty lines above this function,
    where the mask is called DEFENCE IN DEPTH and unpinnable by this pair. The
    registry and its flush are what keep the subject intact; re-measured here
    with the mask deleted (`block = None`), `mid` and `pre` still inject and the
    subject is still INTACT on SIGTERM and on SIGINT -- 4 of 4 runs. What the
    three `premask` arms pin is that the restore has already happened BEFORE the
    mask goes up, which is a real guarantee about the flush and not about the
    mask: with the mask gone those arms report `injected=0` and go red because
    their injection hook IS the `pthread_sigmask` call, not because anything was
    damaged.

    CORRECTED A THIRD TIME, HERMUZ's review 7827015558. The sentence that stood
    here -- "no arm is added for the mask, because no interleaving was found in
    which the mask alone saves the subject, and an arm asserting one would be a
    guarantee this file cannot keep" -- was WRONG in both halves, and the error
    was a missing counterfactual, not a missing measurement. Only the mutation
    that removes the MASK had been run, and at `mid` and `pre` the mask and the
    registry are REDUNDANT: either alone keeps the subject intact, so that
    mutation can show nothing there, and neither can any other single-site one.
    The counterfactual that isolates the mask removes the REGISTRY and keeps the
    mask. HERMUZ ran it (`M_NOREG`) and found two such interleavings; measured
    again here, independently, by emptying `_PENDING` at the instant of the shot
    rather than by mutating this file: the mask alone holds `mid` and `pre`
    INTACT on all three caught signals, 6 of 6, and with the mask deleted the
    same six cells go EMPTY at `mid` and ALTERED at `pre`, every one still
    `injected=1`. So the arm this docstring called impossible exists, needs no
    hook in this file, and is in the validator as the six `maskonly` arms. The
    mask is now PINNED, the registry is pinned by the three `premask` arms, and
    neither is defence in depth. Validator 61/61; mask deleted 52/61; flush
    emptied 58/61.

    Still NOT covered: SIGKILL, which no handler can see, and which can still
    leave the subject zero bytes or weakened. `git status` is the only check
    after one. Nothing here announces the subject before touching it, so there
    is no trace to read afterwards either: that is the residual risk, stated
    rather than closed.
    """
    caught = []

    def handler(signum, _frame):
        # A SECOND signal arriving while the first is unwinding can land between
        # `write_text`'s truncate and its write, and leave the tracked subject
        # ZERO BYTES. HERMUZ measured 4 of 80 double-SIGTERM runs on the head of
        # #501 (review 7820679268 is on #525; this one is #521/7819085980) and
        # CLAUDE reproduced 1 of 40 at f57b162b before this change. Deafening the
        # caught signals before unwinding makes the restore uninterruptible by
        # them, so only the first signal is honoured.
        #
        # The cost, stated rather than hidden: between this line and process
        # exit, SIGTERM/SIGINT/SIGHUP no longer stop the process -- a second
        # Ctrl-C will not work, and only SIGKILL will. The window is one
        # `write_text` of a small file. A mutated or truncated TRACKED file
        # outlives the session; an uninterruptible millisecond does not.
        for sig in caught:
            try:
                signal.signal(sig, signal.SIG_IGN)
            except (ValueError, OSError):
                pass
        # Whatever is still registered is a tracked file that is mutated on
        # disk right now. Put it back here, where the signal cannot be anywhere
        # else: the caught signals are SIG_IGN above, so this write cannot be
        # re-entered by them. The `finally` below then writes the original a
        # SECOND time, unconditionally -- `_restore` does not read `_PENDING`
        # -- and that second write is LOAD-BEARING, not redundant. When the
        # signal landed after a mutation write's `f.write()` had returned, the
        # mutated text is still in that handle's buffer with nothing on disk;
        # the restore here goes through a NEW handle, and raising SystemExit
        # then unwinds and closes the OLD one, which flushes the mutation at
        # offset 0 over the original this loop just put back. Only the
        # unconditional write in the `finally` repairs that. Make either
        # `finally` conditional on `_PENDING` -- which is what the earlier
        # wording here claimed already happens -- and the subject is left
        # carrying the WEAKENED guard: HERMUZ measured it at both sites
        # (#521/7825120409), and arm `post` in the validator pins each site
        # separately so the claim in this comment cannot rot again.
        for _p, _original in list(_PENDING.items()):
            try:
                _restore(pathlib.Path(_p), _original)
            except OSError:      # nothing better is available from a handler
                pass
        raise SystemExit(128 + signum)

    for name in ('SIGTERM', 'SIGINT', 'SIGHUP'):
        sig = getattr(signal, name, None)
        if sig is None:
            continue
        try:
            signal.signal(sig, handler)
        except (ValueError, OSError):   # not the main thread, or no such signal
            pass
        else:
            caught.append(sig)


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
        _PENDING[str(tool)] = original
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
            _restore(tool, original)
        if rc is None:
            rows.append(dict(g, verdict='NOT_TESTABLE', detail='validator timed out'))
        else:
            rows.append(dict(g, verdict='COVERED' if rc != 0 else 'UNCOVERED',
                             detail='validator exit %d' % rc))
    return {'tool': tool, 'validator': validator, 'rows': rows,
            'skipped': max(0, len(guards) - max_guards)}


def main(argv) -> int:
    install_interrupt_restore()
    args, max_guards = list(argv[1:]), MAX_GUARDS
    for i, a in enumerate(list(args)):
        if a == '--max-guards' or a.startswith('--max-guards='):
            raw = a.split('=', 1)[1] if '=' in a else (
                args[i + 1] if i + 1 < len(args) else '')
            if not raw.isdigit() or int(raw) < 1:
                print('UNVERIFIED: --max-guards needs a positive integer, got %r'
                      % raw)
                return 2
            max_guards = int(raw)
            args = [x for x in args if x != a and x != raw]
            break
    if not args:
        print('UNVERIFIED: usage: %s [--max-guards N] <tool.py | directory>'
              % pathlib.Path(argv[0]).name)
        return 2
    target = pathlib.Path(args[0])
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
    bound_skipped = 0
    for tool, validator in pairs:
        res = probe_tool(tool, validator, max_guards)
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
            bound_skipped += res['skipped']
            print('   (%d further guard(s) not probed: bounded at %d per tool;'
                  ' raise it with --max-guards)' % (res['skipped'], max_guards))

    # A run that could not probe anything is not a clean run. The first
    # version of this summary said NONE over twelve NOT_TESTABLE rows, which
    # is the defect this file exists to find, printed by this file.
    # And a run that probed only SOME of the candidates is not a clean run
    # either. The bound is deterministic -- highest line numbers first -- so the
    # guards it drops are always the same ones, and before this revision they
    # were dropped into a NONE with exit 0. HERMUZ measured what that hides
    # (#501/7817255843): across the 17 pairs under tools/, 273 of 475 candidate
    # guards are never probed, and a 13-guard fixture whose ONE unreached guard
    # is genuinely uncovered reported NONE, exit 0. Reproduced by CLAUDE, same
    # three figures. PARTIAL is not FOUND -- nothing was proven about the guards
    # that were skipped, which is the point: nothing was LOOKED at either.
    really_probed = tested - skipped_rows
    verdict = ('FOUND' if uncovered else
               'UNVERIFIED' if really_probed == 0 else
               'PARTIAL' if bound_skipped else 'NONE')
    print('\nUNCOVERED_GUARDS=%s (%d uncovered of %d actually probed; '
          '%d not testable, across %d pair(s)%s)'
          % (verdict, len(uncovered), really_probed, skipped_rows, len(pairs),
             ', %d pair(s) UNVERIFIED' % len(errors) if errors else ''))
    if really_probed == 0:
        print('  NOTHING WAS PROBED. This is not a pass: every candidate guard')
        print('  was refused before the validator ran. Read the skipped rows.')
    elif verdict == 'PARTIAL':
        print('  %d candidate guard(s) were NEVER PROBED, so this is not a clean'
              % bound_skipped)
        print('  run: no uncovered guard was found among the ones that were')
        print('  reached, and nothing at all is claimed about the rest. Raise')
        print('  the bound with --max-guards to turn this into a real answer.')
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
    return 2 if (errors or really_probed == 0 or bound_skipped) else 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
