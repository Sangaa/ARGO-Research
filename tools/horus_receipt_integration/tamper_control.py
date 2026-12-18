import pathlib, tempfile, sqlite3
from integrated_probe import run, accept, sign
with tempfile.TemporaryDirectory() as d:
    db = pathlib.Path(d)/'state.db'
    with sqlite3.connect(db) as con:
        con.execute('CREATE TABLE used(c TEXT,i TEXT,PRIMARY KEY(c,i))')
    a,b = [run(i,'fresh') for i in ('A','B')]
    fake = {**b[0], 'stdout':'fake'}
    assert not accept(db,[a,(fake,b[1])],'fresh')
    with sqlite3.connect(db) as con:
        assert con.execute('SELECT count(*) FROM used').fetchone()[0]==0
    print('tamper rejected; no consumption')
    assert accept(db,[a,b],'fresh')
    print('original accepted after rejection')
    x,y = [run(i,'next') for i in ('A','B')]
    forged = {**y[0], 'stdout':'fake'}
    assert accept(db,[x,(forged,sign(forged))],'next')
    print('signer forgery accepted; trust boundary remains')
