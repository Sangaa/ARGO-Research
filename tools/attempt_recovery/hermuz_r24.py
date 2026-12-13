"""Bounded reconciliation: positive evidence only; no automatic retry of pending."""
import sqlite3, hmac, unittest, shutil
from contextlib import closing
import hermuz_r23 as p
import hermuz_r22 as authority
import hermuz_r18 as old

def precheck(a,proof,e,clock,witness):
    try:
        b,t=proof
        if set(b)!= {'job','attempt','digest','nonce','expires'} or type(b['attempt']) is not int or type(b['expires']) is not int or not isinstance(b['nonce'],str) or not b['nonce'] or any(b[k]!=e[k] for k in ('job','attempt','digest')) or not hmac.compare_digest(old.sign(old.AK,b),t): return False
        with closing(sqlite3.connect(a)) as d:
            return d.execute('SELECT id,generation FROM identity').fetchall()==[witness] and clock()<b['expires'] and not d.execute('SELECT 1 FROM revoked WHERE nonce=?',(b['nonce'],)).fetchone()
    except (sqlite3.Error,TypeError,ValueError,KeyError): return False

def run(w,a,proof,e,clock,witness):
    if not precheck(a,proof,e,clock,witness): return 'NOT_ADMITTED'
    # R23 rechecks at effect, but hardcodes clock and witness; do not call it here.
    with closing(sqlite3.connect(w)) as d,d:
        d.execute('BEGIN IMMEDIATE')
        row=d.execute('SELECT digest,state FROM reservations WHERE job=? AND attempt=?',(e['job'],e['attempt'])).fetchone()
        if row: return 'CONFLICT' if row[0]!=e['digest'] else 'UNKNOWN' if row[1]=='PENDING' else 'RECORDED'
        d.execute('INSERT INTO reservations VALUES(?,?,?,?)',(e['job'],e['attempt'],e['digest'],'PENDING'))
    result=authority.apply(a,proof,e,clock,witness)
    if result=='APPLIED': reconcile(w,a,e,witness)
    return result

def reconcile(w,a,e,witness):
    # Positive evidence assumes trusted DB and stable authority identity. Absence never releases reservation.
    try:
        with closing(sqlite3.connect(a)) as d,d:
            d.execute('BEGIN')
            if d.execute('SELECT id,generation FROM identity').fetchall()!=[witness]: return ('UNKNOWN','UNKNOWN')
            row=d.execute('SELECT digest FROM effects WHERE job=? AND attempt=?',(e['job'],e['attempt'])).fetchone()
        with closing(sqlite3.connect(w)) as d,d:
            d.execute('BEGIN IMMEDIATE')
            r=d.execute('SELECT digest,state FROM reservations WHERE job=? AND attempt=?',(e['job'],e['attempt'])).fetchone()
            if not r or r[0]!=e['digest'] or (row and row[0]!=e['digest']): return ('UNKNOWN','CONFLICT')
            if row:
                d.execute("UPDATE reservations SET state='APPLIED' WHERE job=? AND attempt=?",(e['job'],e['attempt']))
                return ('APPLIED','PRESENT_AT_READ')
            return ('APPLIED' if r[1]=='APPLIED' else 'UNKNOWN','ABSENT_AT_READ')
    except sqlite3.Error: return ('UNKNOWN','UNKNOWN')

class Tests(p.Tests):
    def test_invalid_does_not_poison(self):
        proof,e=p.inputs(); bad=(proof[0],'bad')
        self.assertEqual(run(self.w,self.a,bad,e,lambda:19,('A',0)),'NOT_ADMITTED')
        self.assertEqual(run(self.w,self.a,proof,e,lambda:19,('A',0)),'APPLIED')
    def test_recover_positive(self):
        self.crash('effect',72); _,e=p.inputs()
        self.assertEqual(reconcile(self.w,self.a,e,('A',0)),('APPLIED','PRESENT_AT_READ'))
        self.assertEqual(self.run_it(),'RECORDED')
    def test_absence_not_release(self):
        self.crash('reserved',71); _,e=p.inputs()
        self.assertEqual(reconcile(self.w,self.a,e,('A',0)),('UNKNOWN','ABSENT_AT_READ'))
        self.assertEqual(self.run_it(),'UNKNOWN')
    def test_history_vs_snapshot(self):
        self.run_it(); shutil.copyfile(self.b,self.a); _,e=p.inputs()
        self.assertEqual(reconcile(self.w,self.a,e,('A',0)),('APPLIED','ABSENT_AT_READ'))
    def test_wrong_authority(self):
        self.crash('effect',72); _,e=p.inputs()
        self.assertEqual(reconcile(self.w,self.a,e,('B',0)),('UNKNOWN','UNKNOWN'))
if __name__=='__main__': unittest.main()
