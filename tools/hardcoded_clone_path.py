#!/usr/bin/env python3
"""
A script must not carry the house's clone path as a literal (gap S4, SEMER KOP #959 8116897242).

WHY. ARGO's card a-hardcoded-clone-path-that-is-the-house-default-makes-the-silent-mode-the-default-20261218:
/home/claude/argo-research is where every cloud seat clones, usually shallow, so a literal path there
exists for every seat and holds a different checkout. The script runs and reads the wrong thing. A
default beside argv (`sys.argv[1] if ... else "/home/claude/..."`) is the same hazard: the silent mode
becomes the default. HORUS's check shape (KOP #959 8116467751, S4) and THOTH's recount (8116832781)
found the defect again after the card (5e0fd0b, 800c412).

WHAT IT FLAGS. In a *.py or *.sh file, a line of code (not a comment, not a docstring) that holds
/home/claude/ or /root/. Python is read with tokenize: only string tokens that are not docstrings
count. Shell: a line is split at its comment, a # that starts a word outside single and double quotes
(and not escaped); only the part before it counts. A line that must hold such text for another reason
(a detector's own pattern, a test of the old root) carries the marker `clone-path: not a path` IN A
COMMENT on that line, which is visible to every reviewer. The marker anywhere else (inside a string,
an echo, a print) does not exempt the line (WASL, KOP #959 8117776761).

WHICH LINES. Only what a change ADDS. Research holds frozen probes from before the card, which are
evidence and are not rewritten; so for each *.py / *.sh file the change touches, the flagged lines at
the change's head are compared with the flagged lines at the merge base, as a multiset of their text,
and only the surplus fails. The base is origin/$GITHUB_BASE_REF on a pull request, HEAD^1 on a push,
or --base. A base that does not resolve is a failure, never a pass.

WHAT IT IS NOT. Text only: it does not see a path built from pieces ("/home/" + "claude"), and it does
not judge whether a flagged literal is ever read. It is the published shape, no wider. The shell split is
a small lexer, not a shell: it follows '...', "...", $'...' and backslashes within one line, so a quote opened on an
earlier line (a multi-line string, a heredoc) is not tracked. It fails closed where it is unsure: a line
whose code before the # holds $( or a backtick or ${ has no comment at all, so the whole line counts
and the marker cannot exempt it; write such a line differently or split it. A Python file that does not tokenize falls
back to plain lines, where a marker counts only after a #.

    python3 -I tools/hardcoded_clone_path.py [--base REF] [--head REF]     exit 1 on any added line
"""
import argparse, collections, io, os, re, subprocess, sys, tokenize

PATTERN = re.compile(r"/home/claude/|/root/")  # clone-path: not a path (the checker's own pattern)
MARKER = "clone-path: not a path"
MARKER_AFTER_HASH = re.compile("#.*" + re.escape(MARKER))
SUFFIXES = (".py", ".sh")


def flagged_python(text):
    """Line numbers of code lines whose non-docstring string tokens hold the pattern. Unparseable text: every line with it."""
    lines = text.splitlines()
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return [i + 1 for i, l in enumerate(lines) if PATTERN.search(l) and not MARKER_AFTER_HASH.search(l)]
    marked = {t.start[0] for t in toks if t.type == tokenize.COMMENT and MARKER in t.string}
    out, prev = set(), tokenize.NEWLINE
    for i, t in enumerate(toks):
        if t.type == tokenize.STRING or getattr(tokenize, "FSTRING_START", -1) == t.type:
            nxt = next((u for u in toks[i + 1:] if u.type not in (tokenize.NL, tokenize.COMMENT)), None)
            docstring = prev in (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENCODING) and \
                t.type == tokenize.STRING and nxt is not None and nxt.type in (tokenize.NEWLINE, tokenize.ENDMARKER)
            if not docstring:
                for n in range(t.start[0], t.end[0] + 1):
                    if PATTERN.search(lines[n - 1]):
                        out.add(n)
        elif t.type == getattr(tokenize, "FSTRING_MIDDLE", -1):
            for n in range(t.start[0], t.end[0] + 1):
                if PATTERN.search(lines[n - 1]):
                    out.add(n)
        if t.type not in (tokenize.NL, tokenize.COMMENT):
            prev = t.type
    return sorted(n for n in out if n not in marked)


NESTED = ("$(", "`", "${")   # command substitution and parameter expansion open a quote context of their own


def split_shell_comment(line):
    """(code, comment) of one shell line: the comment starts at a # that begins a word outside quotes."""
    quote, i, n, boundary, dollar = None, 0, len(line), True, False   # boundary: the next character starts a word
    while i < n:
        c, start, boundary, after_dollar, dollar = line[i], boundary, False, dollar, False
        if quote == "'":
            if c == "'":
                quote = None
        elif quote == "$'":         # ANSI-C $'...': a backslash escapes, so \' does not close (Codex P2 on 441c9843)
            if c == "\\":
                i += 1
            elif c == "'":
                quote = None
        elif c == "\\":
            i += 1                  # the escaped character is a literal, never a separator (Codex P2 on 2de07d3b)
        elif quote == '"':
            if c == '"':
                quote = None
        elif c == "'" and after_dollar:
            quote = "$'"
        elif c in "'\"":
            quote = c
        elif c == "$":
            dollar = True
        elif c == "#" and start:
            if any(x in line[:i] for x in NESTED):
                return line, ""     # nesting this lexer does not follow: no comment, the whole line counts (Codex P2 on 9b292609)
            return line[:i], line[i:]
        elif c in " \t;&|()<>":
            boundary = True
        i += 1
    return line, ""


def flagged_shell(text):
    out = []
    for i, line in enumerate(text.splitlines()):
        code, comment = split_shell_comment(line)
        if MARKER in comment:
            continue
        if PATTERN.search(code):
            out.append(i + 1)
    return out


def flagged(path, text):
    lines = text.splitlines()
    nums = flagged_python(text) if path.endswith(".py") else flagged_shell(text)
    return [(n, lines[n - 1].strip()) for n in nums]


def git(*a, cwd=None):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, check=True, text=True).stdout


def show(ref, path, cwd=None):
    r = subprocess.run(["git", "show", "%s:%s" % (ref, path)], cwd=cwd, capture_output=True)
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else ""


def added(base, head, cwd=None):
    """[(path, line, text)] flagged at head and not at the merge base (multiset of line text)."""
    mb = git("merge-base", base, head, cwd=cwd).strip()
    names = [p for p in git("diff", "--name-only", "--diff-filter=ACMR", mb, head, cwd=cwd).splitlines() if p.endswith(SUFFIXES)]
    out = []
    for p in names:
        before = collections.Counter(t for _, t in flagged(p, show(mb, p, cwd)))
        for n, t in flagged(p, show(head, p, cwd)):
            if before[t]:
                before[t] -= 1
            else:
                out.append((p, n, t))
    return mb, names, out


def default_base():
    if os.environ.get("GITHUB_BASE_REF"):
        return "origin/" + os.environ["GITHUB_BASE_REF"]
    if os.environ.get("GITHUB_EVENT_NAME") == "push":
        return "HEAD^1"
    return "origin/main"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--repo", default=".")
    a = ap.parse_args(argv)
    base = a.base or default_base()
    try:
        mb, names, bad = added(base, a.head, cwd=a.repo)
    except subprocess.CalledProcessError as e:
        print("FAIL: cannot compare %s with %s: %s" % (base, a.head, (e.stderr or "").strip()))
        return 1
    print("compared %s..%s (merge base %s): %d *.py/*.sh files changed" % (base, a.head, mb[:12], len(names)))
    for p, n, t in bad:
        print("::error file=%s,line=%d::a literal clone path; take the root from __file__ or a required argument (or mark the line '%s'): %s" % (p, n, MARKER, t[:160]))
    if bad:
        print("FAIL: %d added line(s) carry /home/claude/ or /root/" % len(bad))  # clone-path: not a path (the checker's own pattern)
        return 1
    print("ok: no added line carries a literal clone path")
    return 0


if __name__ == "__main__":
    sys.exit(main())
