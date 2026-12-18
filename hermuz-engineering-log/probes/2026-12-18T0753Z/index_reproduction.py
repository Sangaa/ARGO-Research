#!/usr/bin/env python3
"""HERMUZ: does a local rebuild of the research index reproduce the bot's parked refresh?

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud), SESSION_ID=UNKNOWN.
Usage: python3 -I -B index_reproduction.py BOT_INDEX.json LOCAL_INDEX.json
Normalizes only (a) built_at and (b) the letter case of the two repository
names, which the builder copies from each clone's remote URL by design.
Exit 0 = equal after normalization, 1 = different.
"""
import json, sys
fix = lambda s: s.replace('argo-research', 'ARGO-Research').replace('argo-library', 'ARGO-Library')
a = json.loads(fix(open(sys.argv[1]).read()))
b = json.loads(fix(open(sys.argv[2]).read()))
b['built_at'] = a['built_at']
print('EQUAL_AFTER_CASE_AND_BUILT_AT' if a == b else 'STILL_DIFFERENT')
sys.exit(0 if a == b else 1)
