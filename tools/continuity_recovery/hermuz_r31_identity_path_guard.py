"""Bind cooperative R31 identity locks to canonical existing database paths.

Local POSIX, stable trusted directory entries and regular database files only.
No protection against concurrent renaming, sidecar replacement, bind mounts,
other entrypoints, or rollback of both stores. Refuse hard-linked DB files.

Successor after reviews of #419 (THOTH 7805788191, HORUS #495), 2026-12-17:
- Exclusion is keyed on the canonical PRIMARY, not only the witness. The
  archived request lock is `witness + '.request.lock'`, so one primary paired
  with two witness files (a copy/restore) admitted two callers at once. An
  outer `primary + '.primary.lock'` now serializes every caller of a primary.
- Scope: one witness per primary. A second witness whose anchor disagrees with
  the primary is not repaired; it returns UNKNOWN and writes nothing.
- Stores are checked read-only for the expected tables before any call, so a
  swapped or foreign database returns INVALID_STORE instead of raising; any
  other sqlite3 error during the request is reported as UNKNOWN.
- The read-only URI is percent-encoded (THOTH delta review 7806998840): a raw
  'file:' + path let '#', '?' or '%' in a legal file name change which file
  SQLite opened, and '#' even created an empty read-write file.
"""
import fcntl
import os
import sqlite3
import stat
from pathlib import Path
from contextlib import closing
from hermuz_r31_identity import request as identity_request

PRIMARY_TABLES = {'events'}
WITNESS_TABLES = {'anchor', 'intent'}


def canonical_store(path):
    resolved = os.path.realpath(path, strict=True)
    info = os.stat(resolved)
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError('not a dedicated regular file')
    return resolved, (info.st_dev, info.st_ino)


def has_tables(path, required):
    uri = Path(path).as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        names = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    return required <= names


def request(p, w, request_id, payload, crash=None):
    try:
        primary, p_identity = canonical_store(p)
        witness, w_identity = canonical_store(w)
        if p_identity == w_identity:
            return 'INVALID_STORE'
        if not has_tables(primary, PRIMARY_TABLES) or not has_tables(witness, WITNESS_TABLES):
            return 'INVALID_STORE'
    except (OSError, TypeError, ValueError, sqlite3.Error):
        return 'INVALID_STORE'
    with open(primary + '.primary.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            return identity_request(primary, witness, request_id, payload, crash)
        except sqlite3.Error:
            return 'UNKNOWN'
