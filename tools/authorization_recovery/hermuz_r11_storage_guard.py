"""R11 storage-domain admission; trusted fixture authority, local SQLite only.

Composes the #405 tag-shape rule before the archived reservation, so a
caller-supplied non-ASCII tag is refused as UNAUTHENTICATED instead of raising
TypeError through archived R10. Preserves the archived reservation algorithm;
no binding of reservation to external effects.

Why the storage admission exists (reviews #415 SEMER/HORUS 2026-12-17): archived
R11 binds into a TEXT-affinity column, so integer authority 5 and string "5"
collide on one row (RESERVED then REPLAY); an empty or integer authority could
reserve a row, and None surfaced as UNAVAILABLE. Those are refused here.

Known residual, reader-side only: an embedded NUL is admitted; the key stays
exact (distinct rows), but SQL text functions such as length() stop at NUL.
"""
import re
from hermuz_r11 import initialize, reserve as archived_reserve

_TAG = re.compile(r'[0-9a-f]{64}')


def storage_text(value):
    if type(value) is not str or not value:
        return False
    try:
        value.encode('utf-8')
    except UnicodeEncodeError:
        return False
    return True


def shaped_tag(tag):
    """Same rule as hermuz_r10_tag_guard: anything but 64 lowercase hex becomes ''."""
    return tag if type(tag) is str and _TAG.fullmatch(tag) else ''


def reserve(path, authority, claim, tag, expected, key, now, revoked):
    if not storage_text(authority):
        return 'INVALID_AUTHORITY'
    if type(claim) is dict and not storage_text(claim.get('nonce')):
        return 'INVALID'
    return archived_reserve(path, authority, claim, shaped_tag(tag), expected, key, now, revoked)
