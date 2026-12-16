"""R11 storage-domain admission; trusted fixture authority, local SQLite only.

This successor does not repair malformed authentication tags (#405) or bind
reservation to external effects. Preserve the archived reservation algorithm.
"""
from hermuz_r11 import initialize, reserve as archived_reserve


def storage_text(value):
    if type(value) is not str or not value:
        return False
    try:
        value.encode('utf-8')
    except UnicodeEncodeError:
        return False
    return True


def reserve(path, authority, claim, tag, expected, key, now, revoked):
    if not storage_text(authority):
        return 'INVALID_AUTHORITY'
    if type(claim) is dict and not storage_text(claim.get('nonce')):
        return 'INVALID'
    return archived_reserve(path, authority, claim, tag, expected, key, now, revoked)
