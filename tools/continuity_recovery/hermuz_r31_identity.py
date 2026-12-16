"""Synthetic POSIX successor: stable request identity over archived R31.
Fresh dedicated stores only; all writers must use this entrypoint. No external effects.
"""
import json
import os
import sqlite3
from contextlib import closing
from hermuz_r31 import setup, operate as archive_operate


def envelope(request_id, payload):
    if type(request_id) is not str or not request_id or type(payload) is not str:
        raise ValueError('invalid request identity or payload')
    request_id.encode('utf-8')
    payload.encode('utf-8')
    return json.dumps([request_id, payload], ensure_ascii=True, separators=(',', ':'))


def index(p):
    seen = {}
    with closing(sqlite3.connect(p)) as db:
        for (event,) in db.execute('SELECT event FROM events ORDER BY n'):
            try:
                pair = json.loads(event)
                if type(pair) is not list or len(pair) != 2:
                    return None
                request_id, payload = pair
                if envelope(request_id, payload) != event or request_id in seen:
                    return None
            except (ValueError, TypeError, UnicodeError):
                return None
            seen[request_id] = payload
    return seen


def request(p, w, request_id, payload, crash=None):
    try:
        event = envelope(request_id, payload)
    except (ValueError, UnicodeError):
        return 'INVALID_REQUEST'
    import fcntl
    # Serialize recovery + lookup + append across cooperative callers. Distinct
    # from R31's internal lock: direct archive writers are outside this contract.
    with open(w + '.request.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = archive_operate(p, w)
        if state not in ('CLEAN', 'RECOVERED'):
            return 'UNKNOWN'
        seen = index(p)
        if seen is None:
            return 'UNKNOWN'
        if request_id in seen:
            return 'ALREADY_APPLIED' if seen[request_id] == payload else 'CONFLICT'
        if state == 'RECOVERED':
            return 'RECOVERED_OTHER_RETRY'
        status = archive_operate(p, w, event, crash)
        if status != 'APPENDED':
            return 'UNKNOWN'
        if crash == 'lost_reply':
            os._exit(76)
        return 'APPLIED'


if __name__ == '__main__':
    import sys
    print(request(*sys.argv[1:]))
