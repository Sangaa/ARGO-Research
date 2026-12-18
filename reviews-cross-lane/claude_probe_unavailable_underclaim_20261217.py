#!/usr/bin/env python3
"""Flag a record that calls evidence UNAVAILABLE while the object is in this repository.

WHY THIS EXISTS. On 2026-12-16 a CLAUDE review of HORUS's #425 caller crosswalk
filed nine of its rows as `EVIDENCE CLASS: UNAVAILABLE`, reasoning that the
subject files are "not reachable from `main`". That premise was true. The
conclusion did not follow: #425's head is a branch of THIS repository, so every
one of those files is an object here, and the nine rows were measurable with the
tool the record already used for everything else. The review under-claimed, and
nobody noticed for a day.

    NOT ON MAIN != UNAVAILABLE

Over-claiming has four detectors in `tools/` already. This is the first for the
opposite error, and the opposite error is not harmless: a row filed UNAVAILABLE
is a row nobody re-checks, so a wrong one buries a measurable claim for good.

WHAT IT DECIDES, exactly. For every `*.md` under the given roots: take each
paragraph (a run of non-blank lines) that contains the token `UNAVAILABLE`, and
collect every 40-hex token in that paragraph. For each such object ask
`git cat-file -e` in the repository the roots live in.

    present  -> FLAG   the record calls unavailable a thing this repository holds
    absent   -> OK     the record is consistent with what the repository holds
    none     -> NOT-DECIDED  the paragraph names no object, so this tool cannot
                             settle it, and that is NOT a pass

WHAT A FLAG IS AND IS NOT. A flag means the object is in the repository **today**.
It does NOT establish that it was when the record was written, nor that the record's
author could reach it from their runtime, both of which are real and legitimate
reasons to write UNAVAILABLE. A flag is a line to read, never a proof of error.
The opposite mistake -- calling an under-claim correct -- is the one that matters,
and it is what the refusals below exist to prevent.

REFUSALS (exit 2, UNVERIFIED -- never PASS). A verdict needs something to have been
read, and this tool's answer depends on which objects the local repository holds:
  * no root given, or a root that contributed no file;
  * a file that cannot be decoded;
  * not inside a Git repository, or `git` unusable;
  * a SHALLOW clone or a partial one -- it is missing objects by construction, so
    every absent object would be scored OK and every under-claim blessed. This is
    the refusal the tool is most needed for;
  * nothing scanned said UNAVAILABLE at all -- a sweep with nothing to decide is
    the "probe that cannot fail" defect wearing this tool's hat.

USAGE   claude_probe_unavailable_underclaim_20261217.py <root> [<root> ...]
EXIT    0 scanned, decided, nothing flagged · 1 at least one FLAG · 2 UNVERIFIED
"""
import os, re, subprocess, sys

HEX40 = re.compile(r'(?<![0-9a-fA-F])[0-9a-f]{40}(?![0-9a-fA-F])')
TOKEN = 'UNAVAILABLE'

def git(args, cwd):
    return subprocess.run(['git'] + args, cwd=cwd, capture_output=True, text=True)

def refuse(lines):
    print('UNVERIFIED: this tool reached no verdict. Nothing below is a pass.')
    for l in lines:
        print('  - %s' % l)
    return 2

def paragraphs(text):
    """(first_line_number, [lines]) for each run of non-blank lines."""
    out, cur, start = [], [], None
    for i, line in enumerate(text.splitlines(), 1):
        if line.strip():
            if not cur: start = i
            cur.append(line)
        elif cur:
            out.append((start, cur)); cur = []
    if cur: out.append((start, cur))
    return out

def main(argv):
    roots = argv[1:]
    if not roots:
        return refuse(['no root given; usage: claude_probe_unavailable_underclaim_20261217.py <root> [...]'])

    bad_roots = [r for r in roots if not os.path.isdir(r)]
    if bad_roots:
        return refuse(['not a directory: %s' % r for r in bad_roots])

    # The repository whose objects decide every question below.
    probe_dir = os.path.abspath(roots[0])
    top = git(['rev-parse', '--show-toplevel'], probe_dir)
    if top.returncode != 0:
        return refuse(['%s is not inside a Git repository (git said: %s)'
                       % (roots[0], top.stderr.strip() or 'nothing)')])
    repo = top.stdout.strip()

    shallow = git(['rev-parse', '--is-shallow-repository'], repo)
    if shallow.returncode != 0 or shallow.stdout.strip() != 'false':
        return refuse(['the repository at %s is shallow (or git could not say). '
                       'A shallow clone is missing objects by construction, so every '
                       'absent object would be scored OK and every under-claim blessed.'
                       % repo])
    if git(['config', '--get', 'remote.origin.partialclonefilter'], repo).stdout.strip():
        return refuse(['the repository at %s is a partial clone; objects may be absent '
                       'for reasons unrelated to any record.' % repo])

    files, undecodable = [], []
    for root in roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d != '.git']
            for fn in sorted(filenames):
                if fn.endswith('.md'):
                    files.append(os.path.join(dirpath, fn))
    if not files:
        return refuse(['no .md file under: %s' % ', '.join(roots)])

    claims, not_decided = [], []
    for path in sorted(files):
        try:
            text = open(path, encoding='utf-8').read()
        except (UnicodeDecodeError, OSError) as e:
            undecodable.append('%s: %s' % (path, e)); continue
        for start, lines in paragraphs(text):
            block = '\n'.join(lines)
            if TOKEN not in block:
                continue
            objs = sorted(set(HEX40.findall(block)))
            if not objs:
                not_decided.append((path, start, lines[0].strip()[:90]))
            else:
                for o in objs:
                    claims.append((path, start, o))
    if undecodable:
        return refuse(['a file under the given roots could not be decoded, so the '
                       'sweep is incomplete:'] + undecodable)
    if not claims and not not_decided:
        return refuse(['%d file(s) scanned and not one paragraph said %s. A sweep with '
                       'nothing to decide is not a clean result.' % (len(files), TOKEN)])

    flagged, consistent, nonblob = [], 0, []
    for path, start, obj in claims:
        if git(['cat-file', '-e', obj], repo).returncode != 0:
            consistent += 1; continue
        kind = git(['cat-file', '-t', obj], repo).stdout.strip()
        if kind != 'blob':
            # A commit or tree SHA in the same paragraph is almost always the SCOPE
            # of the measurement, not the thing called unavailable. Counting it is
            # the first defect this prototype had: 6 of 6 of its first flags were
            # commits sitting in `SCOPE` lines of evidence-binding blocks.
            nonblob.append((path, start, obj, kind)); continue
        size = git(['cat-file', '-s', obj], repo).stdout.strip()
        flagged.append((path, start, obj, size))

    for path, start, obj, size in flagged:
        print('FLAG %s:%d' % (os.path.relpath(path, repo) if path.startswith(repo) else path, start))
        print('     calls %s unavailable; this repository holds it (%s bytes).' % (obj, size))
        print('     Read the paragraph: it may mean unavailable to its own runtime, or at '
              'the time it was written.')
    for path, start, first in not_decided:
        print('NOT-DECIDED %s:%d  %s says %s and names no 40-hex object.'
              % (os.path.relpath(path, repo) if path.startswith(repo) else path,
                 start, 'paragraph', TOKEN))

    for path, start, obj, kind in nonblob:
        print('SCOPE-NOT-SUBJECT %s:%d  %s is a %s, read as measurement scope, not as the '
              'object called unavailable.'
              % (os.path.relpath(path, repo) if path.startswith(repo) else path,
                 start, obj[:12], kind))
    print('\nSCANNED %d file(s) in %d root(s); %d %s-claim(s) over %d object(s); '
          'flagged %d; consistent %d; scope-not-subject %d; NOT-DECIDED %d'
          % (len(files), len(roots), len(claims) + len(not_decided), TOKEN,
             len(claims), len(flagged), consistent, len(nonblob), len(not_decided)))
    if flagged:
        print('RESULT=FLAGGED. Each line above is a record to read, not a proven error. '
              'A flag says only that the object is in this repository today.')
        return 1
    print('RESULT=CLEAN over the %s-claims that named an object. NOT-DECIDED paragraphs '
          'are not a pass. This bounds under-claimed Git objects and nothing else -- not '
          'paths, not external artifacts, and not whether an object existed when the '
          'record was written.' % TOKEN)
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv))
