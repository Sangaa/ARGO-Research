#!/usr/bin/env python3
"""An UNCOVERED guard is not yet a defect. This asks whether it has an effect.

WHY THIS EXISTS. On 2026-12-18 the repository-wide sweep of
`uncovered_guards.py` ran for the first time and reported 88 guards whose
removal no validator noticed, across 20 tools. That number is a reading list,
not a defect count -- the sweep's own output says so -- because a guard can be
defence in depth: a second guard downstream makes its removal unable to change
any answer. Nothing measured which of the 88 were which, so the list could not
be acted on.

This measures it. For one guard, it asks a different question than the sweep
does. The sweep asks: DID THE VALIDATOR NOTICE? This asks: DOES THE TOOL'S OWN
VERDICT CHANGE ON A REAL SUBJECT? Four outcomes follow, and only one of them is
a hole worth anyone's time:

  NO_EFFECT      the verdict is identical on every subject given. The guard is
                 defence in depth here, OR no subject reaches it -- this cannot
                 tell those apart, and does not pretend to.
  EFFECT         some subject's verdict changes, and the validator stayed
                 green. A real hole: the tool answers differently and nothing
                 in the gate objects.
  SELF_EVIDENT   the verdict changes AND the validator went red. Not a hole:
                 the gate already covers it, and the sweep that called it
                 UNCOVERED was measured against a different tree or bound.
  UNVERIFIED     the baseline did not reproduce, so nothing was measured.

THE CONTROL, AND WHY IT IS NOT OPTIONAL. The first hand-written version of this
probe, the same morning, scored two guards as covered because the validator
exited 1. It had not exited 1 for noticing anything: the probe had copied the
tools into a temporary directory, and the validator exits 1 there with no
mutation at all, because it resolves its subject through the repository it can
no longer see. A RED IS NOT A GUARD BEING NOTICED. So before any guard is
scored, this runs the tool and its validator UNMUTATED in the identical layout
and refuses to score anything unless both reproduce their known-good result.
That refusal is `UNVERIFIED`, and it is not a pass.

A SUBJECT IS REQUIRED, and its absence is not a clean answer. With no subject
to judge, every guard reads NO_EFFECT for the trivial reason that no verdict
was ever produced. Passing no subject is therefore refused outright rather than
answered.

EVIDENCE CLASS: MEASURED for each row's two verdicts and two exit codes; what
a NO_EFFECT means about the guard's necessity is DERIVED and bounded by the
subjects given.
"""
from __future__ import annotations

import pathlib
import re
import shutil
import signal
import subprocess
import sys
import tempfile

RUN_TIMEOUT = 300
IF_LINE = re.compile(r'^(\s*)(if|elif)\s+(.*?)\s*:\s*$')


def weaken_line(text: str, lineno: int):
    """Append ` and False` to the single-line condition at lineno.

    ` and False` and not `if False:`: replacing the condition outright can
    orphan the block below it and break the module, and a broken module scores
    as a changed verdict for a reason that has nothing to do with the guard.
    """
    lines = text.split('\n')
    if not 1 <= lineno <= len(lines):
        return None, 'line %d is outside the file (%d lines)' % (lineno, len(lines))
    m = IF_LINE.match(lines[lineno - 1])
    if not m:
        return None, 'line %d is not a single-line if/elif' % lineno
    lines[lineno - 1] = '%s%s (%s) and False:' % (m.group(1), m.group(2), m.group(3))
    return '\n'.join(lines), m.group(3)


def _clear_pycache(root: pathlib.Path) -> None:
    for pc in root.rglob('__pycache__'):
        shutil.rmtree(pc, ignore_errors=True)


def _run(args, cwd):
    _clear_pycache(pathlib.Path(cwd))
    try:
        r = subprocess.run([sys.executable, '-I', '-B'] + [str(a) for a in args],
                           capture_output=True, cwd=str(cwd), timeout=RUN_TIMEOUT)
    except subprocess.TimeoutExpired:
        return None, ''
    return r.returncode, (r.stdout + r.stderr).decode('utf-8', 'replace')


def verdict_of(out: str) -> str:
    """The tool's own printed verdict, reduced to one token.

    Read from the output rather than inferred from the exit code: the same
    exit code is reached by a refusal and by a clean pass in several of these
    tools, and the point here is to tell those two apart.
    """
    for pat, tag in ((r'\bUNVERIFIED\b', 'UNVERIFIED'),
                     (r'=FOUND\b|\bFOUND\b', 'FOUND'),
                     (r'=NONE\b|\bNONE\b', 'NONE'),
                     (r'\bFAIL\b', 'FAIL'),
                     (r'\bPASS\b|\bOK\b', 'PASS')):
        if re.search(pat, out):
            return tag
    return 'NO_VERDICT'


_PENDING: dict[str, str] = {}

# The mutation lives in the repository for the length of one probe, so every
# way out of this process has to put it back. `finally` covers an exception
# and a clean exit. It does NOT cover a signal: measured on 2026-12-18, a
# SIGTERM to a running probe left tools/loop_bound_tautology.py mutated on
# disk (sha 9733e449 before, 686d2ec8 after), because the default handler
# terminates without unwinding. The two below close that, in order of how
# much they can survive:
#
#   1. a handler for TERM/INT/HUP that restores, then dies the way it was
#      asked to -- this covers everything that is catchable;
#   2. a sidecar file holding the original bytes, written BEFORE the mutation
#      and removed after the restore -- this covers SIGKILL and a power cut,
#      which no handler can, by letting the NEXT run put the file back.
#
# A sidecar found at startup is not a warning to print and continue past: the
# tool it names is, as far as this process can tell, still carrying somebody
# else's mutation.
SIDECAR_SUFFIX = '.uge_original'


def _sidecar_for(tool: pathlib.Path) -> pathlib.Path:
    return tool.with_name(tool.name + SIDECAR_SUFFIX)


def _recover_orphans(tools_dir: pathlib.Path) -> list[str]:
    """Restore any file a previous run was killed while mutating."""
    recovered = []
    for side in sorted(tools_dir.glob('*' + SIDECAR_SUFFIX)):
        target = side.with_name(side.name[:-len(SIDECAR_SUFFIX)])
        if not target.is_file():
            side.unlink(missing_ok=True)
            continue
        original = side.read_bytes()
        if target.read_bytes() != original:
            target.write_bytes(original)
            recovered.append(target.name)
        side.unlink(missing_ok=True)
    return recovered


def _install_signal_restore() -> None:
    """Restore on a catchable signal, then die as asked."""
    def handler(signum, _frame):
        _restore_all()
        signal.signal(signum, signal.SIG_DFL)
        import os
        os.kill(os.getpid(), signum)
    for nm in ('SIGTERM', 'SIGINT', 'SIGHUP'):
        sig = getattr(signal, nm, None)
        if sig is not None:
            try:
                signal.signal(sig, handler)
            except (ValueError, OSError):
                pass  # not the main thread, or not supported here


def _restore_all() -> None:
    """Put every file this process mutated back, whatever happened."""
    for path, text in list(_PENDING.items()):
        try:
            pathlib.Path(path).write_text(text, encoding='utf-8')
        finally:
            _sidecar_for(pathlib.Path(path)).unlink(missing_ok=True)
            _PENDING.pop(path, None)


def probe_many(tool: pathlib.Path, validator: pathlib.Path,
               linenos: list[int], subjects: list[str]) -> list[dict]:
    """Score several guards of one tool, taking the baseline ONCE.

    The first version took the baseline per guard. Correct, and measured at
    roughly twenty minutes a tool on this repository -- slow enough that the
    triage it exists for could not finish. The baseline cannot change between
    guards of the same tool, because every mutation is restored before the
    next is written, so taking it once is the same measurement, and arm A7 of
    the validator holds that to be true rather than assuming it. The CONTROL
    is not what is amortized: it still refuses the whole batch when the
    unmutated baseline does not reproduce.
    """
    if not subjects:
        return [{'line': n, 'verdict': 'UNVERIFIED',
                 'detail': 'no subject given; with nothing to judge every guard '
                           'reads NO_EFFECT for a reason that is not about the guard'}
                for n in linenos]
    src = tool.read_text(encoding='utf-8')
    root = tool.parent.parent

    base = {}
    for sub in subjects:
        rc, out = _run([tool, sub], root)
        if rc is None:
            return [{'line': n, 'verdict': 'UNVERIFIED',
                     'detail': 'the unmutated tool timed out on %s' % sub}
                    for n in linenos]
        base[sub] = (verdict_of(out), rc)
    rcv_base, _ = _run([validator], root)
    if rcv_base != 0:
        return [{'line': n, 'verdict': 'UNVERIFIED',
                 'detail': 'the validator exits %s here with NO mutation, so a red '
                           'would not mean the guard was noticed' % rcv_base}
                for n in linenos]

    rows = []
    for n in linenos:
        mutated, cond = weaken_line(src, n)
        if mutated is None:
            rows.append({'line': n, 'verdict': 'UNVERIFIED', 'detail': cond})
            continue
        _PENDING[str(tool)] = src
        side = _sidecar_for(tool)
        try:
            side.write_bytes(src.encode('utf-8'))
            tool.write_text(mutated, encoding='utf-8')
            changed, timed_out = [], None
            for sub in subjects:
                rc, out = _run([tool, sub], root)
                if rc is None:
                    timed_out = sub
                    break
                now = (verdict_of(out), rc)
                if now != base[sub]:
                    changed.append((sub, base[sub], now))
            rcv = None if timed_out else _run([validator], root)[0]
        finally:
            tool.write_text(src, encoding='utf-8')
            side.unlink(missing_ok=True)
            _PENDING.pop(str(tool), None)
            _clear_pycache(tool.parent)
        if timed_out:
            rows.append({'line': n, 'verdict': 'UNVERIFIED',
                         'detail': 'the weakened tool timed out on %s' % timed_out})
            continue
        if not changed:
            v, d = 'NO_EFFECT', ('verdict identical on %d subject(s); defence in '
                                 'depth here, or unreached' % len(subjects))
        elif rcv != 0:
            v, d = 'SELF_EVIDENT', 'verdict changed and the validator went red (%s)' % rcv
        else:
            v, d = 'EFFECT', ('verdict changed on %d subject(s) and the validator '
                              'stayed green' % len(changed))
        rows.append({'line': n, 'cond': cond, 'verdict': v, 'detail': d,
                     'changed': changed, 'validator_exit': rcv})
    return rows


def probe(tool: pathlib.Path, validator: pathlib.Path, lineno: int,
          subjects: list[str]) -> dict:
    """Score one guard. A thin call into probe_many, deliberately.

    This held its own copy of the baseline control and the restore until the
    batch path was added, which made two copies of the same guard. The
    validator said so rather than passing: its must-fail arms found each
    anchor twice and refused to score. One copy now, in probe_many.
    """
    return probe_many(tool, validator, [lineno], subjects)[0]


def main(argv) -> int:
    args = argv[1:]
    lines = [a for a in args if a.startswith('--line=')]
    rest = [a for a in args if not a.startswith('--line=')]
    if len(rest) < 2 or not lines:
        print('UNVERIFIED: usage: %s --line=N [--line=M ...] <tool.py> <subject> '
              '[subject ...]' % pathlib.Path(argv[0]).name)
        print('  Nothing was measured, so this is not a pass.')
        return 2
    _install_signal_restore()
    tool = pathlib.Path(rest[0]).resolve()
    subjects = rest[1:]
    validator = tool.with_name(tool.name.replace('.py', '_validate.py'))
    if not tool.is_file():
        print('UNVERIFIED: no such tool: %s' % tool)
        return 2
    if not validator.is_file():
        print('UNVERIFIED: no validator beside %s; coverage cannot be scored '
              'against one that does not exist' % tool.name)
        return 2
    for name in _recover_orphans(tool.parent):
        print('RECOVERED: %s was left mutated by an earlier run and has been '
              'restored from its sidecar before measuring' % name)

    try:
        rows = probe_many(tool, validator,
                          [int(a.split('=', 1)[1]) for a in lines], subjects)
    except BaseException:
        _restore_all()
        raise
    print('%s   (validator: %s)' % (tool.name, validator.name))
    print('subjects: %s' % ', '.join(subjects))
    print()
    for r in rows:
        print('  line %-5d %-12s %s' % (r['line'], r['verdict'], r['detail']))
        for s, was, now in r.get('changed', []):
            print('      %s: %s/rc%s -> %s/rc%s' % (s, was[0], was[1], now[0], now[1]))
    print()
    effects = [r for r in rows if r['verdict'] == 'EFFECT']
    unver = [r for r in rows if r['verdict'] == 'UNVERIFIED']
    if unver and not effects:
        print('RESULT=UNVERIFIED (%d of %d could not be measured)' % (len(unver), len(rows)))
        print('  Nothing was measured for those, so this is not a pass.')
        return 2
    print('RESULT=%s (%d EFFECT, %d NO_EFFECT, %d SELF_EVIDENT, %d UNVERIFIED)'
          % ('EFFECT_FOUND' if effects else 'NO_EFFECT_FOUND',
             len(effects), sum(r['verdict'] == 'NO_EFFECT' for r in rows),
             sum(r['verdict'] == 'SELF_EVIDENT' for r in rows), len(unver)))
    print('  SCOPE: bounded by the subjects given. A NO_EFFECT says this guard')
    print('  changed no verdict on THESE subjects -- not that it is unnecessary.')
    return 1 if effects else 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
