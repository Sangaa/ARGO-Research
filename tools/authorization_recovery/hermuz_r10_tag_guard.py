"""Bounded successor to archived R10; does not grant live authorization."""
import re
from hermuz_r10 import gate as archived_gate


def gate(claim, tag, expected, key, now, revoked):
    # A known-invalid ASCII tag preserves archived claim-validation precedence.
    if type(tag) is not str or re.fullmatch(r'[0-9a-f]{64}', tag) is None:
        tag = ''
    return archived_gate(claim, tag, expected, key, now, revoked)
