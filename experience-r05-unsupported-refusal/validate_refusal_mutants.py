"""HERMUZ mutation control: each mutant removes ONE part of the fix; the test suite must go red.

Run: python3 -I -B validate_refusal_mutants.py   (exit 0 = every mutant caught, baseline green)
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MUTANTS = {
    'archived_raise_restored': ("return self._refuse_unsupported(claim,clock)",
                                "raise ValueError('experience-gated external effects not supported')"),
    'enqueue_guard_removed': ("        if self._requires_experience(payload) and kind not in self.SUPPORTED_EXPERIENCE_KINDS:\n            raise ValueError('experience-gated kind not supported: %s' % kind)\n", ""),
    'boundary_check_removed': ("raise ValueError('unsupported refusal requires pre-dispatch boundary')", "pass"),
    'token_not_cleared': ("state='UNSUPPORTED_CAPABILITY',evidence=?,token=NULL,deadline=NULL",
                          "state='UNSUPPORTED_CAPABILITY',evidence=?"),
}


FENCE_A = ("            self._effect_claim(claim,now)          # raises 'stale claim' / mismatch\n", "")
FENCE_B = ("WHERE id=? AND state='RUNNING' AND token=? AND deadline>? AND kind=? AND payload=?\",\n                (evidence_text,task_id,token,now,kind,encode(payload)))",
           "WHERE id=?\",\n                (evidence_text,task_id))")
# Two fences guard the stale-claim race on purpose: the pre-check and the fenced UPDATE.
# Removing either alone is EXPECTED to survive (the other still refuses); removing both must be caught.
REDUNDANT = {'pre_check_only_removed': [FENCE_A], 'update_fence_only_removed': [FENCE_B]}
MUTANTS_MULTI = {'both_lease_fences_removed': [FENCE_A, FENCE_B]}


def run_suite(folder):
    p = subprocess.run([sys.executable, '-I', '-B', str(folder / 'test_unsupported_refusal.py')],
                       capture_output=True, text=True, timeout=120)
    return p.returncode


def main():
    results = {}
    with tempfile.TemporaryDirectory() as t:
        base = Path(t)
        plan = [('baseline', [])] + [(n, [e]) for n, e in MUTANTS.items()] + list(MUTANTS_MULTI.items()) + list(REDUNDANT.items())
        for name, edits in plan:
            work = base / name
            shutil.copytree(HERE.parent, work, ignore=shutil.ignore_patterns('.git', '__pycache__', 'tools', 'tests'))
            target = work / HERE.name / 'runtime.py'
            src = target.read_text()
            for old, new in edits:
                if src.count(old) != 1:
                    print(f'{name}: MUTATION_NOT_APPLIED'); return 2
                src = src.replace(old, new)
            target.write_text(src)
            results[name] = run_suite(work / HERE.name)
    redundant = {n: results.pop(n) for n in REDUNDANT}
    ok = results.pop('baseline') == 0 and all(rc != 0 for rc in results.values()) and all(rc == 0 for rc in redundant.values())
    for n, rc in results.items():
        print(f'{n}: {"CAUGHT" if rc else "SURVIVED"}')
    for n, rc in redundant.items():
        print(f'{n}: {"SURVIVED (expected: other fence holds)" if rc == 0 else "CAUGHT (unexpected: fences not redundant)"}')
    print('VALIDATOR=' + ('DISCRIMINATING' if ok else 'NOT_DISCRIMINATING'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
