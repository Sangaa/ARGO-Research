"""HERMUZ — R05 unsupported experience-gated kind: typed terminal refusal, never a stuck RUNNING.

Defect (HERMUZ, Research #532 comment 7831175992): archived runtime.run() claims
first, then raises ValueError for an experience-gated kind other than build or
verify, leaving the task RUNNING with a live lease, no receipt, no release.

Run: python3 -I -B test_unsupported_refusal.py
"""
import importlib.util, json, sqlite3, sys, tempfile, types, unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / 'experience-r05' / 'runtime.py'


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


new = load(HERE / 'runtime.py', 'runtime_successor')
old = load(ARCHIVE, 'runtime_archive')
PAYLOAD = {'n': 3, 'experience_query': 'truthiness coercion guard',
           'experience_card': 'a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201'}


def no_search():
    """A library_search_receipt that fails the test if anything searches."""
    m = types.ModuleType('library_search_receipt')
    def search_receipt(*a, **k):
        raise AssertionError('search must not run')
    m.search_receipt = search_receipt
    return patch.dict(sys.modules, {'library_search_receipt': m})


def insert_legacy_row(path, task_id='t', kind='send', payload=PAYLOAD):
    """A row enqueued before the successor (the archived enqueue accepted it)."""
    r = old.Runtime(path)
    r.enqueue(task_id, 'hermuz', kind, payload)
    r.close()


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.p = Path(t.name) / 'db'

    def events(self, r, kind):
        return [json.loads(x[0]) for x in r.db.execute('SELECT data FROM events WHERE task=? AND kind=?', ('t', kind))]


class ArchivedDefectPinned(Base):
    def test_archived_run_raises_and_leaves_task_running(self):
        r = old.Runtime(self.p); self.addCleanup(r.close)
        r.enqueue('t', 'hermuz', 'send', PAYLOAD)
        with self.assertRaisesRegex(ValueError, 'not supported'):
            r.run('hermuz', 100)
        row = r.db.execute('SELECT state,token,deadline FROM tasks WHERE id=?', ('t',)).fetchone()
        self.assertEqual(row[0], 'RUNNING'); self.assertIsNotNone(row[1]); self.assertIsNotNone(row[2])


class Prevention(Base):
    def test_enqueue_refuses_before_any_write(self):
        r = new.Runtime(self.p); self.addCleanup(r.close)
        with self.assertRaisesRegex(ValueError, 'not supported: send'):
            r.enqueue('t', 'hermuz', 'send', PAYLOAD)
        self.assertIsNone(r.db.execute('SELECT 1 FROM tasks WHERE id=?', ('t',)).fetchone())
        self.assertEqual(r.db.execute("SELECT count(*) FROM events WHERE task='t'").fetchone()[0], 0)

    def test_supported_and_unmarked_kinds_still_enqueue(self):
        r = new.Runtime(self.p); self.addCleanup(r.close)
        r.enqueue('a', 'hermuz', 'verify', dict(PAYLOAD, value=9))
        r.enqueue('b', 'hermuz', 'send', {'n': 3})          # not experience-gated: unchanged
        self.assertEqual({r.status('a'), r.status('b')}, {'READY'})


class LegacyRowRefusal(Base):
    def test_typed_terminal_refusal_no_search_no_worker_survives_reopen(self):
        insert_legacy_row(self.p)
        r = new.Runtime(self.p)
        with no_search(), patch.object(new.subprocess, 'run', side_effect=AssertionError('worker must not run')):
            self.assertEqual(r.run('hermuz', 100), 'UNSUPPORTED_CAPABILITY')
        r.close(); r = new.Runtime(self.p); self.addCleanup(r.close)
        row = r.db.execute('SELECT state,token,deadline,evidence FROM tasks WHERE id=?', ('t',)).fetchone()
        self.assertEqual(row[:3], ('UNSUPPORTED_CAPABILITY', None, None))
        ev = self.events(r, 'EXPERIENCE_UNSUPPORTED_CAPABILITY')
        self.assertEqual(len(ev), 1)
        self.assertEqual(json.loads(row[3]), ev[0])
        self.assertEqual(ev[0]['reason'], 'UNSUPPORTED_EXPERIENCE_GATED_KIND')
        self.assertFalse(ev[0]['search_invoked'] or ev[0]['worker_dispatched'])
        self.assertEqual(self.events(r, 'WORKER_DISPATCH_BOUNDARY_COMMITTED'), [])
        self.assertIsNone(r.claim('hermuz', 200))              # terminal: not reclaimable
        self.assertIsNone(r.run('hermuz', 300))

    def test_lease_expired_between_claim_and_refusal_is_stale_and_writes_nothing(self):
        insert_legacy_row(self.p)
        r = new.Runtime(self.p); self.addCleanup(r.close)
        claim = r.claim('hermuz', 100, ttl=30)
        with self.assertRaisesRegex(ValueError, 'stale claim'):
            r._refuse_unsupported(claim, lambda: 131)
        self.assertEqual(r.status('t'), 'RUNNING')
        self.assertEqual(self.events(r, 'EXPERIENCE_UNSUPPORTED_CAPABILITY'), [])

    def test_replaced_token_is_stale_and_writes_nothing(self):
        insert_legacy_row(self.p)
        r = new.Runtime(self.p); self.addCleanup(r.close)
        claim = r.claim('hermuz', 100)
        with r.db:
            r.db.execute("UPDATE tasks SET token='other' WHERE id='t'")
        with self.assertRaisesRegex(ValueError, 'stale claim'):
            r._refuse_unsupported(claim, lambda: 101)
        self.assertEqual(self.events(r, 'EXPERIENCE_UNSUPPORTED_CAPABILITY'), [])

    def test_refusal_after_dispatch_boundary_is_refused(self):
        insert_legacy_row(self.p)
        r = new.Runtime(self.p); self.addCleanup(r.close)
        claim = r.claim('hermuz', 100)
        with r.db:
            r.event('t', 'WORKER_DISPATCH_BOUNDARY_COMMITTED', {})
        with self.assertRaisesRegex(ValueError, 'pre-dispatch boundary'):
            r._refuse_unsupported(claim, lambda: 101)
        self.assertEqual(r.status('t'), 'RUNNING')


class StrandedReconcile(Base):
    """ARGO #637 residual: a legacy unsupported row whose worker died after claim()."""
    def strand(self, kind='send', payload=PAYLOAD):
        insert_legacy_row(self.p, kind=kind, payload=payload)
        r = new.Runtime(self.p); self.addCleanup(r.close)
        self.assertIsNotNone(r.claim('hermuz', 100, ttl=30))   # worker dies here, before the refusal
        return r

    def test_dead_worker_row_is_settled_not_stranded(self):
        r = self.strand()
        with no_search(), patch.object(new.subprocess, 'run', side_effect=AssertionError('worker must not run')):
            self.assertIsNone(r.run('hermuz', 200))             # sweep to RECONCILE, then settle
        row = r.db.execute('SELECT state,token,deadline FROM tasks WHERE id=?', ('t',)).fetchone()
        self.assertEqual(row, ('UNSUPPORTED_CAPABILITY', None, None))
        ev = self.events(r, 'EXPERIENCE_UNSUPPORTED_CAPABILITY')
        self.assertEqual(len(ev), 1)
        self.assertEqual(ev[0]['from_state'], 'RECONCILE')
        self.assertEqual(len(self.events(r, 'LEASE_EXPIRED_RECONCILE')), 1)

    def test_row_with_dispatch_marker_stays_reconcile(self):
        r = self.strand()
        with r.db:
            r.event('t', 'WORKER_DISPATCH_BOUNDARY_COMMITTED', {})
        r.run('hermuz', 200)
        self.assertEqual(r.status('t'), 'RECONCILE')
        self.assertEqual(self.events(r, 'EXPERIENCE_UNSUPPORTED_CAPABILITY'), [])

    def test_row_with_effect_event_stays_reconcile(self):
        r = self.strand()
        with r.db:
            r.event('t', 'EFFECT_PREPARED', {})
        r.run('hermuz', 200)
        self.assertEqual(r.status('t'), 'RECONCILE')

    # HORUS #668 note 1: the runtime's own API cannot give an unsupported gated row a
    # receipt or an intent alone, but legacy rows arrive written directly, so pin both parts.
    def test_row_with_experience_receipt_stays_reconcile(self):
        r = self.strand()
        with r.db:
            r.event('t', 'EXPERIENCE_DECISION_V1', {'decision': 'HIT'})
        r.run('hermuz', 200)
        self.assertEqual(r.status('t'), 'RECONCILE')

    def test_row_with_effect_intent_stays_reconcile(self):
        r = self.strand()
        with r.db:
            r.db.execute("INSERT INTO effect_intents(task_id,effect_id,request_sha256,phase) VALUES('t','fx','00','PREPARED')")
        r.run('hermuz', 200)
        self.assertEqual(r.status('t'), 'RECONCILE')

    def test_supported_kind_in_reconcile_is_untouched(self):
        r = self.strand(kind='verify', payload=dict(PAYLOAD, value=9))
        r.run('hermuz', 200)
        self.assertEqual(r.status('t'), 'RECONCILE')

    def test_unmarked_payload_in_reconcile_is_untouched(self):
        r = self.strand(payload={'n': 3})
        r.run('hermuz', 200)
        self.assertEqual(r.status('t'), 'RECONCILE')

    def test_other_seat_row_is_untouched(self):
        r = self.strand()
        r.claim('hermuz', 200)                                   # sweep only
        self.assertEqual(r.status('t'), 'RECONCILE')
        r.run('someone-else', 300)
        self.assertEqual(r.status('t'), 'RECONCILE')


if __name__ == '__main__':
    unittest.main(verbosity=2)
