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
    'stranded_settlement_not_called': ("        self._settle_stranded_unsupported(seat)\n        if not claim:return None",
                                       "        if not claim:return None"),
    'stranded_boundary_check_removed': ("                    continue  # something may have happened: leave it for effect reconciliation\n", "                    pass\n"),
    'stranded_receipt_part_removed': ("                if (self.db.execute(\"SELECT 1 FROM events WHERE task=? AND kind='EXPERIENCE_DECISION_V1'\",(task_id,)).fetchone()\n                        or self.db.execute('SELECT 1 FROM effect_intents WHERE task_id=?',(task_id,)).fetchone()\n                        or self.db.execute(\"SELECT 1 FROM events WHERE task=? AND (kind LIKE 'EFFECT_%' OR kind='WORKER_DISPATCH_BOUNDARY_COMMITTED')\",(task_id,)).fetchone()):\n                    continue  # something may",
                                      "                if (False\n                        or self.db.execute('SELECT 1 FROM effect_intents WHERE task_id=?',(task_id,)).fetchone()\n                        or self.db.execute(\"SELECT 1 FROM events WHERE task=? AND (kind LIKE 'EFFECT_%' OR kind='WORKER_DISPATCH_BOUNDARY_COMMITTED')\",(task_id,)).fetchone()):\n                    continue  # something may"),
    'stranded_intent_part_removed': ("                        or self.db.execute('SELECT 1 FROM effect_intents WHERE task_id=?',(task_id,)).fetchone()\n                        or self.db.execute(\"SELECT 1 FROM events WHERE task=? AND (kind LIKE 'EFFECT_%' OR kind='WORKER_DISPATCH_BOUNDARY_COMMITTED')\",(task_id,)).fetchone()):\n                    continue  # something may",
                                     "                        or self.db.execute(\"SELECT 1 FROM events WHERE task=? AND (kind LIKE 'EFFECT_%' OR kind='WORKER_DISPATCH_BOUNDARY_COMMITTED')\",(task_id,)).fetchone()):\n                    continue  # something may"),
    'stranded_kind_filter_removed': ("                if not self._requires_experience(payload) or kind in self.SUPPORTED_EXPERIENCE_KINDS:\n                    continue\n", ""),
    'token_not_cleared': ("state='UNSUPPORTED_CAPABILITY',evidence=?,token=NULL,deadline=NULL \"\n                \"WHERE id=? AND state='RUNNING'",
                          "state='UNSUPPORTED_CAPABILITY',evidence=? \"\n                \"WHERE id=? AND state='RUNNING'"),
}


FENCE_A = ("            self._effect_claim(claim,now)          # raises 'stale claim' / mismatch\n", "")
FENCE_B = ("WHERE id=? AND state='RUNNING' AND token=? AND deadline>? AND kind=? AND payload=?\",\n                (evidence_text,task_id,token,now,kind,encode(payload)))",
           "WHERE id=?\",\n                (evidence_text,task_id))")
# Two fences guard the stale-claim race on purpose: the pre-check and the fenced UPDATE.
# Removing either alone is EXPECTED to survive (the other still refuses); removing both must be caught.
REDUNDANT = {'pre_check_only_removed': [FENCE_A], 'update_fence_only_removed': [FENCE_B]}
MUTANTS_MULTI = {'both_lease_fences_removed': [FENCE_A, FENCE_B]}


# HORUS #637 note: for this mutant, "exit != 0" also matches an unrelated crash in run().
# Require the archived message in the output, so the kill is the restored raise itself.
import re
SITE = re.compile(r", in run\n\s+raise ValueError\('experience-gated external effects not supported'\)")
REQUIRED_OUTPUT = {'archived_raise_restored': SITE, 'marker_control_unrelated_crash': SITE,
                   'marker_control_other_site': SITE}
# Control for the marker rule itself: an unrelated crash at the same place must NOT count as a kill.
MARKER_CONTROL = {'marker_control_unrelated_crash': [("return self._refuse_unsupported(claim,clock)",
                                                      "raise RuntimeError('unrelated crash')")],
                  # same message, raised from another site (prepare_effect): must not count as the restored raise
                  'marker_control_other_site': [("return self._refuse_unsupported(claim,clock)",
                                                 "return self.prepare_effect(claim,'fx',{},clock())")]}


def run_suite(folder):
    p = subprocess.run([sys.executable, '-I', '-B', str(folder / 'test_unsupported_refusal.py')],
                       capture_output=True, text=True, timeout=120)
    return p.returncode, p.stdout + p.stderr


def main():
    results = {}
    with tempfile.TemporaryDirectory() as t:
        base = Path(t)
        plan = [('baseline', [])] + [(n, [e]) for n, e in MUTANTS.items()] + list(MUTANTS_MULTI.items()) + list(REDUNDANT.items()) + list(MARKER_CONTROL.items())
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
            rc, out = run_suite(work / HERE.name)
            marker = REQUIRED_OUTPUT.get(name)
            if rc != 0 and marker is not None and not marker.search(out):
                rc = 0   # failed, but not for the reason this mutant introduces: not a kill
                print(f'{name}: failed without its marker at its site')
            results[name] = rc
    redundant = {n: results.pop(n) for n in list(REDUNDANT) + list(MARKER_CONTROL)}
    ok = results.pop('baseline') == 0 and all(rc != 0 for rc in results.values()) and all(rc == 0 for rc in redundant.values())
    for n, rc in results.items():
        print(f'{n}: {"CAUGHT" if rc else "SURVIVED"}')
    for n, rc in redundant.items():
        why = 'a crash or the same text elsewhere is not a kill' if n in MARKER_CONTROL else 'other fence holds'
        print(f'{n}: {"NOT COUNTED (expected: " + why + ")" if rc == 0 else "COUNTED (unexpected)"}')
    print('VALIDATOR=' + ('DISCRIMINATING' if ok else 'NOT_DISCRIMINATING'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
