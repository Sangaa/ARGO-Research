"""Bounded signed-64-bit integer successor to R12; local SQLite only."""
import os
import sqlite3
import sys
from contextlib import closing
from hermuz_r12 import init, enqueue as archived_enqueue

MIN = -(2**63)
MAX = 2**63 - 1
REFUSED = 'RANGE_OR_TYPE_UNVERIFIED'


def in_domain(value):
    return type(value) is int and MIN <= value <= MAX


def enqueue(p, k, amount):
    if not in_domain(amount):
        raise ValueError('amount outside signed-64-bit integer domain')
    return archived_enqueue(p, k, amount)


def execute(p, k, crash=''):
    with closing(sqlite3.connect(p, timeout=10)) as d:
        d.execute('BEGIN IMMEDIATE')
        row = d.execute('SELECT amount,done FROM jobs WHERE id=?', (k,)).fetchone()
        if row is None:
            return 'MISSING'
        counters = d.execute('SELECT v FROM counter LIMIT 2').fetchall()
        if (not in_domain(row[0]) or type(row[1]) is not int or row[1] not in (0, 1)
                or len(counters) != 1 or not in_domain(counters[0][0])):
            return REFUSED
        if row[1] == 1:
            return 'DONE'
        total = counters[0][0] + row[0]
        if not in_domain(total):
            return REFUSED
        if crash == 'before':
            os._exit(77)
        d.execute('UPDATE counter SET v=?', (total,))
        if crash == 'effect':
            os._exit(77)
        d.execute('UPDATE jobs SET done=1 WHERE id=?', (k,))
        if crash == 'marked':
            os._exit(77)
        d.commit()
        if crash == 'committed':
            os._exit(77)
        return 'APPLIED'


if __name__ == '__main__':
    if len(sys.argv) == 5 and sys.argv[1] == 'worker':
        print(execute(*sys.argv[2:]))
