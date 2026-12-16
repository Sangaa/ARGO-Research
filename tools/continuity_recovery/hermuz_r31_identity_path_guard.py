"""Bind cooperative R31 identity locks to canonical existing database paths.

Local POSIX, stable trusted directory entries and regular database files only.
No protection against concurrent renaming, sidecar replacement, bind mounts,
other entrypoints, or rollback of both stores. Refuse hard-linked DB files.
"""
import os
import stat
from hermuz_r31_identity import request as identity_request


def canonical_store(path):
    resolved = os.path.realpath(path, strict=True)
    info = os.stat(resolved)
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError('not a dedicated regular file')
    return resolved, (info.st_dev, info.st_ino)


def request(p, w, request_id, payload, crash=None):
    try:
        primary, p_identity = canonical_store(p)
        witness, w_identity = canonical_store(w)
        if p_identity == w_identity:
            return 'INVALID_STORE'
    except (OSError, TypeError, ValueError):
        return 'INVALID_STORE'
    return identity_request(primary, witness, request_id, payload, crash)
