"""Text-only successor boundary for R31; no retry identity or external effects."""
from hermuz_r31 import operate as archived_operate


def operate(p, w, event=None, crash=None):
    if event is not None:
        if type(event) is not str:
            return 'INVALID_EVENT'
        try:
            event.encode('utf-8')
        except UnicodeEncodeError:
            return 'INVALID_EVENT'
    return archived_operate(p, w, event, crash)
