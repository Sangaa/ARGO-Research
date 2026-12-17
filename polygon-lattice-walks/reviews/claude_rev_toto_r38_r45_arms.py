#!/usr/bin/env python3
"""Do TOTO's R38-R45 round certificates refuse a wrong answer, or only report one?

The 2026-11-28 reviews of these eight rounds reproduced them and added
counter-hypotheses. Neither question they asked is the one this asks. A
reproduced PASS establishes nothing on its own, and the lane review of
2026-12-15 answered only whether a failing path EXISTS in these files -- its
own words: "The predicate answers whether a failing path exists at all.
Whether it is reached [...] a parser cannot see."

This drives that remaining half. For each round it mutates the subject so a
stated claim becomes false and asks whether the certificate refuses. The
mutation driver is the house tool `tools/mutation_arms.py`, IMPORTED rather
than re-implemented, because a checker re-derived beside the checker is how
two guards drift until one is decorative; its UNGUARDED class -- the subject
still exits 0 and its output CHANGED -- is the finding this exists to surface
and the class a hand-rolled arm cannot report.

An arm that comes back without firing is NOT a gap until the alternative is
excluded: the seat published a false finding on 2026-12-15 by calling an inert
mutation an absent guard. Every non-firing arm here therefore carries its own
inertness proof in stage 4, measured, and where the proof shows the mutation
could not change any value the arm is reported as INERT and the guard is
reported as NOT ESTABLISHED -- not as present and not as absent.

Nothing in the repository is modified: mutation_arms copies the subject's
directory to a temporary tree.

USAGE
    python3 -I claude_rev_toto_r38_r45_arms.py <REPO_ROOT>

A verdict needs something to have been read. Handed no root, handed a root
that is not this repository, or handed one whose subject blobs are not the
blobs this certificate was written against, it prints UNVERIFIED and exits 2
rather than reporting over whatever it found. Runtime is roughly 3 minutes;
R39 alone runs for ~30 s and is executed five times.

EXIT: 0 all arms accounted for and no unguarded claim | 1 at least one
reproduction failed, pin mismatched, or claim came back UNGUARDED | 2
UNVERIFIED.
"""
import importlib.util
import pathlib
import subprocess
import sys

ROUNDS = ('R38', 'R39', 'R40', 'R41', 'R42', 'R43', 'R44', 'R45')

# The subject blobs this certificate was written against. Named AND asserted:
# a pinned record that only names its pin in prose is the defect corrected at
# ARGO-Research#445, and this file is not going to repeat it.
SUBJECT_BLOBS = {
    'R38': ('dfa1ff9208f5b41e68527b3124830ae804fc992f',
            '3255481cdee1325115b214becd737de5e7711eab'),
    'R39': ('1bbbbd2638af64eec89cb497398027ed7f38d936',
            '9cca57c2a54085d06f7edb9d717247e4815f5893'),
    'R40': ('d7835b9c968994c02449dd455a1092ba562bef9d',
            '8e2d56d546cc32513029c2972943449593c635b0'),
    'R41': ('779d165413e10fcfb70c644fe71e5b84878d6cc5',
            'da85fa561486117ed0b72a0ac050224c7097b0ed'),
    'R42': ('f8b8a0473f1110d0d208fe4e0368382bee720e6c',
            'bfd49dde35e4b8bc828e66cb9f391b9011cc5b0c'),
    'R43': ('4340f27fd726444cc78f278df8ea976edc4b8c73',
            'e9161cf8c6889e5fc3c6cee2a9dae49fa78cea4a'),
    'R44': ('00ec665a94b75b36745a3126bd1794cacd911838',
            'd9dc278f7ac10455b0adf7c68c99146ab18accac'),
    'R45': ('9feb18d75ba9d7c32d2e6410f2408f6e33b86e10',
            '45ec9e1d1b2d99580244dd05eaa5d861ef910405'),
}

# label, exact anchor, replacement. Each anchor is asserted to occur exactly
# once by mutation_arms before any arm runs.
ARMS = {
 'R38': [
  ("robust() takes the best endpoint instead of the worst",
   "    return max(miss(n,x,a,b,l),miss(n,x,a,b,u))",
   "    return min(miss(n,x,a,b,l),miss(n,x,a,b,u))"),
  ("choose() allocates every test to calibration",
   "    return lo",
   "    return 0"),
  ("miss() drops the exploratory arm's contribution",
   "    return (1-p)*a**x+p*b**(n-x)",
   "    return (1-p)*a**x"),
 ],
 'R39': [
  ("recover() reads the coordinate set off the inputs that did NOT move",
   "    S=sum(1<<i for i in range(n) if query(full^(1<<i))!=c)",
   "    S=sum(1<<i for i in range(n) if query(full^(1<<i))==c)"),
  ("residual() fires on any overlap rather than on containment",
   "    return c if x&S==S else 0",
   "    return c if x&S else 0"),
  ("the second mechanism's pair is mistyped as 9 instead of 10",
   "    def b(x):return residual(x,5,1)+residual(x,10,1)",
   "    def b(x):return residual(x,5,1)+residual(x,9,1)"),
 ],
 'R40': [
  ("dp() maximises the conditional cost instead of minimising it",
   "        return min(costs[j]*mass(s)+dp(s&t)+dp(s&~t)",
   "        return max(costs[j]*mass(s)+dp(s&t)+dp(s&~t)"),
  ("cost() forgets the right subtree",
   "    return costs[j]*sum(w for i,w in enumerate(weights) if s>>i&1)"
   "+cost(l,weights,costs)+cost(r,weights,costs)",
   "    return costs[j]*sum(w for i,w in enumerate(weights) if s>>i&1)"
   "+cost(l,weights,costs)"),
  ("mass() charges every hypothesis, not the surviving ones",
   "        return sum(weights[i] for i in range(n) if s>>i&1)",
   "        return sum(weights[i] for i in range(n))"),
 ],
 'R41': [
  ("classify() takes the lucky branch rather than the adversarial one",
   "        return 1+min(max(depth(q|b,a),depth(q|b,a|b))"
   " for b in (1<<i for i in range(m)) if not q&b)",
   "        return 1+min(min(depth(q|b,a),depth(q|b,a|b))"
   " for b in (1<<i for i in range(m)) if not q&b)"),
  ("the discrepancy mask is off by one bit",
   "            bad=(1<<d)-1",
   "            bad=(1<<d)"),
  ("PRINTED CLAIM: the m=100 audit sizes are derived with 101-d, not 100-d",
   "        k=next(k for k in range(101) if"
   " (F(comb(100-d,k),comb(100,k)) if k<=100-d else F(0))<=F(1,20))",
   "        k=next(k for k in range(101) if"
   " (F(comb(101-d,k),comb(100,k)) if k<=100-d else F(0))<=F(1,20))"),
  ("the disjointness branch is widened from k<=m-d to k<=m",
   "                p=F(comb(m-d,k),comb(m,k)) if k<=m-d else F(0)",
   "                p=F(comb(m-d,k),comb(m,k)) if k<=m else F(0)"),
 ],
 'R42': [
  ("value() credits negative group sums instead of declining them",
   "    return F(sum(max(0,sum(w[i]*d[i] for i in g)) for g in groups),sum(w))",
   "    return F(sum(sum(w[i]*d[i] for i in g) for g in groups),sum(w))"),
  ("the parity directions become constant",
   "        n=1<<k; w=[1]*n; d=[1 if i.bit_count()%2 else -1 for i in range(n)]",
   "        n=1<<k; w=[1]*n; d=[1 for i in range(n)]"),
  ("PRINTED CLAIM: the per-bit cost is mistyped as 1/(2k+3)",
   "        c=F(1,2*k+1)",
   "        c=F(1,2*k+3)"),
 ],
 'R43': [
  ("uniform() raises the recovery rate to the wrong exponent",
   "    return sum(F(comb(m,j)*comb(n-m,k-j),comb(n,k))*r**(k-j)",
   "    return sum(F(comb(m,j)*comb(n-m,k-j),comb(n,k))*r**j"),
  ("success() ignores whether the input was retained",
   "        if T>>i&1 and not R>>i&1:v*=p",
   "        if T>>i&1:v*=p"),
  ("the retained prefix is built one element short",
   "                    R=(1<<m)-1",
   "                    R=(1<<m)>>1"),
 ],
 'R44': [
  ("spectrum() loses the sign of the parity character",
   "    return [[sum(1-2*parity(a&x) for x in C) for a in range(N)]"
   " for C in cells]",
   "    return [[sum(1+2*parity(a&x) for x in C) for a in range(N)]"
   " for C in cells]"),
  ("the bias average includes the trivial character a=0",
   "    biases=[F(sum(abs(row[a]) for row in W),N) for a in range(1,N)]",
   "    biases=[F(sum(abs(row[a]) for row in W),N) for a in range(0,N)]"),
  ("the summary adds the whole bias instead of half of it",
   "    return F(1,2)+mean/2, biases.count(1)",
   "    return F(1,2)+mean, biases.count(1)"),
 ],
 'R45': [
  ("direct() drops one of the two direct guesses",
   "    return min(e0,e1,c+(1-r)*e0,c+(1-r)*e1)",
   "    return min(e0,c+(1-r)*e0,c+(1-r)*e1)"),
  ("loss() takes the worse of the two actions rather than the better",
   "    return sum(w*min(e,c+(1-r)*e) for e,w in d.items())",
   "    return sum(w*max(e,c+(1-r)*e) for e,w in d.items())"),
  ("the query weight is normalised by N*N instead of N*(N-1)",
   "            d[F(min(z, len(cell)-z),len(cell))] += F(len(cell),N*(N-1))",
   "            d[F(min(z, len(cell)-z),len(cell))] += F(len(cell),N*N)"),
 ],
}

# Non-firing arms whose inertness is PROVED in stage 4 rather than assumed.
INERT_PROVED = {
    ('R41', "classify() takes the lucky branch rather than the adversarial one"),
    ('R41', "the disjointness branch is widened from k<=m-d to k<=m"),
}


def unverified(message):
    print('UNVERIFIED: %s' % message)
    sys.exit(2)


def git_hash(path, root):
    r = subprocess.run(['git', 'hash-object', str(path)], cwd=str(root),
                       capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return None
    return r.stdout.strip()


def load_mutation_arms(root):
    """Import the house driver. Re-deriving it here is the drift this refuses."""
    target = root / 'tools' / 'mutation_arms.py'
    if not target.is_file():
        unverified('tools/mutation_arms.py is not in the root given, so the '
                   'house driver cannot be imported and this certificate will '
                   'not re-derive it')
    spec = importlib.util.spec_from_file_location('house_mutation_arms', target)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for name in ('_baseline', '_drive_arm', 'FIRES', 'UNGUARDED', 'NO_CHANGE',
                 'CRASHED', 'NOT_RUNNABLE', 'KILLED', 'UNRESOLVED_EXIT'):
        if not hasattr(module, name):
            unverified('tools/mutation_arms.py does not expose %r, so its '
                       'verdict classes cannot be used as written' % name)
    return module


def stage0_pins(root):
    """Assert every subject blob before a single byte of it is executed."""
    print('== stage 0: subject identity, asserted before anything ran ==')
    bad = 0
    for r in ROUNDS:
        d = root / 'polygon-lattice-walks' / r
        for name, expected in zip(('probe.py', 'probe.log'), SUBJECT_BLOBS[r]):
            got = git_hash(d / name, root)
            ok = got == expected
            bad += 0 if ok else 1
            print('%s/%s %s %s' % (r, name, expected[:12],
                                  'OK' if ok else 'MISMATCH got %s'
                                  % (got[:12] if got else 'unreadable')))
    if bad:
        unverified('%d subject blob(s) are not the blobs this certificate was '
                   'written against; its arms describe a tree that is not the '
                   'one here' % bad)
    print('subject blobs asserted: 16 of 16')
    return 0


def stage1_reproduce(root):
    print()
    print('== stage 1: does each committed log re-derive, byte for byte? ==')
    failures = 0
    for r in ROUNDS:
        d = root / 'polygon-lattice-walks' / r
        proc = subprocess.run([sys.executable, '-I', '-B', 'probe.py'], cwd=str(d),
                              capture_output=True, timeout=900)
        committed = (d / 'probe.log').read_bytes()
        same = proc.stdout == committed
        clean = proc.returncode == 0 and proc.stderr == b''
        if not (same and clean):
            failures += 1
        print('%s exit=%d stdout==probe.log %s stderr %s'
              % (r, proc.returncode, 'BYTE-EQUAL' if same else 'DIVERGES',
                 'empty' if proc.stderr == b'' else 'NON-EMPTY'))
    print('logs re-deriving: %d of %d' % (len(ROUNDS) - failures, len(ROUNDS)))
    return failures


def stage2_self_pins(root):
    """Every 40-hex identifier each record states about its own evidence, and
    the predecessor round it pins, resolved at source."""
    print()
    print('== stage 2: the identifiers each record states, resolved ==')
    import re
    failures = 0
    unresolved = 0
    pat = re.compile(r'Read R(\d+) at main ([0-9a-f]{40}),\s*(?:note )?'
                     r'(?:blob )?([0-9a-f]{40})')
    for r in ROUNDS:
        d = root / 'polygon-lattice-walks' / r
        record = (d / ('TOTO_RESEARCH_SPARKS_%s.md' % r)).read_text(encoding='utf-8')
        stated = set(re.findall(r'\b[0-9a-f]{40}\b', record))
        own = []
        for name in sorted(p.name for p in d.iterdir() if p.suffix in ('.py', '.log')):
            h = git_hash(d / name, root)
            own.append((name, h in stated))
        missing = [n for n, ok in own if not ok]
        if missing:
            failures += 1
        m = pat.search(record)
        if not m:
            chain = 'no predecessor pin in a readable shape'
            unresolved += 1
        else:
            prev, sha, blob = 'R' + m.group(1), m.group(2), m.group(3)
            path = ('polygon-lattice-walks/%s/TOTO_RESEARCH_SPARKS_%s.md'
                    % (prev, prev))
            got = subprocess.run(['git', 'rev-parse', '%s:%s' % (sha, path)],
                                 cwd=str(root), capture_output=True, text=True,
                                 timeout=120)
            if got.returncode != 0:
                chain = ('%s pin UNRESOLVED here (object or path absent from '
                         'this checkout)' % prev)
                unresolved += 1
            elif got.stdout.strip() == blob:
                chain = '%s pin OK' % prev
            else:
                chain = '%s pin MISMATCH' % prev
                failures += 1
        print('%s own evidence pinned %d of %d%s | %s'
              % (r, sum(1 for _, ok in own if ok), len(own),
                 '' if not missing else ' MISSING ' + ','.join(missing), chain))
    print('records whose own evidence is fully pinned: %d of %d; predecessor '
          'pins unresolved in this checkout: %d'
          % (len(ROUNDS) - failures, len(ROUNDS), unresolved))
    return failures


def stage3_arms(root, MA):
    print()
    print('== stage 3: mutate each claim; does the certificate refuse? ==')
    command = ['python3', '-I', '-B', '{subject}']
    tally = {}
    unguarded = []
    unaccounted = []
    for r in ROUNDS:
        subject = (root / 'polygon-lattice-walks' / r / 'probe.py').resolve()
        try:
            base_out, base_err = MA._baseline(subject, command, 900)
        except Exception as exc:                    # noqa: BLE001 - reported, not swallowed
            unverified('the untreated %s could not be baselined, so no arm of '
                       'it can mean anything: %s' % (r, exc))
        for label, old, new in ARMS[r]:
            row = MA._drive_arm(subject, command, 900,
                                {'label': label, 'old': old, 'new': new},
                                base_out, base_err)
            verdict = row['verdict']
            tally[verdict] = tally.get(verdict, 0) + 1
            if verdict == MA.UNGUARDED:
                unguarded.append((r, label))
            elif verdict != MA.FIRES and (r, label) not in INERT_PROVED:
                unaccounted.append((r, label, verdict))
            print('%s %-20s exit=%-3s output_changed=%-5s %s'
                  % (r, verdict, row['exit'], row['output_changed'], label))
    print('arms: ' + ', '.join('%s %d' % (k, tally[k]) for k in sorted(tally)))
    for r, label in unguarded:
        print('UNGUARDED %s: %s' % (r, label))
    for r, label, verdict in unaccounted:
        print('UNACCOUNTED %s %s: %s' % (r, verdict, label))
    return len(unguarded) + len(unaccounted)


def stage4_inertness():
    """A non-firing arm is not a gap until inertness is excluded. Measured."""
    print()
    print('== stage 4: were the two non-firing R41 arms inert, or is the '
          'guard absent? ==')
    from functools import lru_cache
    from math import comb
    pairs = unequal = 0
    for m in range(1, 9):
        H = {v for v in range(1 << m) if v.bit_count() % 2 == 0}

        @lru_cache(None)
        def depth(q, a, m=m, H=H):
            compatible = [v for v in range(1 << m) if v & q == a]
            if all(v in H for v in compatible) or all(v not in H for v in compatible):
                return 0
            return 1 + min(max(depth(q | b, a), depth(q | b, a | b))
                           for b in (1 << i for i in range(m)) if not q & b)

        seen = set()
        stack = [(0, 0)]
        while stack:
            q, a = stack.pop()
            if (q, a) in seen:
                continue
            seen.add((q, a))
            compatible = [v for v in range(1 << m) if v & q == a]
            if all(v in H for v in compatible) or all(v not in H for v in compatible):
                continue
            for b in (1 << i for i in range(m)):
                if q & b:
                    continue
                pairs += 1
                if depth(q | b, a) != depth(q | b, a | b):
                    unequal += 1
                stack.append((q | b, a))
                stack.append((q | b, a | b))
    print('branch-depth pairs compared on the parity class: %d; unequal: %d'
          % (pairs, unequal))
    checked = nonzero = 0
    for m in range(1, 9):
        for d in range(1, m + 1):
            for k in range(m + 1):
                if k > m - d:
                    checked += 1
                    if comb(m - d, k) != 0:
                        nonzero += 1
    print('cases with k>m-d: %d; of those with comb(m-d,k) nonzero: %d'
          % (checked, nonzero))
    bad = 0
    if unequal:
        print('the max/min arm was NOT inert: the two branch depths differ '
              'somewhere, so its silence is a gap after all')
        bad += 1
    else:
        print("INERT: on R41's parity class the two branch depths coincide "
              "everywhere the mutation reads them, so max and min return the "
              "same value and the arm could not move any output. Whether "
              "classify()'s adversarial branch is guarded is NOT ESTABLISHED "
              "by this arm, in either direction")
    if nonzero:
        print('the disjointness arm was NOT inert, so its silence is a gap')
        bad += 1
    else:
        print('INERT: comb(m-d,k) is 0 for every k>m-d reached, so both '
              'branch conditions return the same value and the arm could not '
              'move any output. NOT ESTABLISHED, in either direction')
    return bad


def main(argv):
    if len(argv) != 2:
        print('usage: claude_rev_toto_r38_r45_arms.py <REPO_ROOT>')
        unverified('no repository root was given, and a verdict over nothing '
                   'read is not a verdict')
    root = pathlib.Path(argv[1]).resolve()
    if not (root / 'polygon-lattice-walks').is_dir():
        unverified('the root given holds no polygon-lattice-walks/, so it is '
                   'not the tree these arms were written against')
    MA = load_mutation_arms(root)
    failures = 0
    failures += stage0_pins(root)
    failures += stage1_reproduce(root)
    failures += stage2_self_pins(root)
    failures += stage3_arms(root, MA)
    failures += stage4_inertness()
    print()
    if failures:
        print('RESULT=FLAGGED (%d finding(s) above)' % failures)
        print('SCOPE: the arms written here and nothing else. An arm set that '
              'passes bounds only the claims its author thought to attack.')
        return 1
    print('RESULT=PASS over the arms written here')
    print('SCOPE: this says each DESCRIBED mutation moves the subject exit, '
          'not that the right mutations were written, and not that any claim '
          'no arm attacked is guarded.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
