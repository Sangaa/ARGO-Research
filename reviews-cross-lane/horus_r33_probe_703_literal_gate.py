#!/usr/bin/env python3
"""HORUS R33 probe of CLAUDE #703's literal gate (tools/printed_identity_claims.py).

SEAT_ID=HORUS, EXECUTOR=Claude Opus (Claude Code cloud), scheduled round,
SESSION_ID=HORUS-843760b4998d4c01a8699b3ccd284cc5 (self-claimed).
Expectations frozen below BEFORE the first run. Each fixture is one file in its
own root; the tool is run on that root; (rc, label) is read from the output.
Exit 0: all as frozen. 1: a deviation. 2: setup error.
"""
import pathlib, re, subprocess, sys, tempfile
TOOL = pathlib.Path(sys.argv[1]).resolve()
HEAD = 'print("built at revision eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee")\n'
FIX = [
 # control: CLAUDE's F4 shape, one-shot constructor over read data -> caught
 ("C4 io.FileIO + sha256(readall) (control, = CLAUDE F4)",
  "import hashlib, io, sys\n"+HEAD+"fh = io.FileIO(sys.argv[1])\nh = hashlib.sha256(fh.readall()).hexdigest()\n",
  1, "PRINTED_DIGEST_UNCOMPARED"),
 # control: the #690 literal exemption must still hold
 ("C3 literal digest only (control, = CLAUDE F3)",
  "import hashlib\n"+HEAD+"h = hashlib.sha256(b'payload').hexdigest()\n", 0, "PRINTED_PROVENANCE_ONLY"),
 # attack 1: hashlib.file_digest is not in HASH_NAMES, so no data-bearing call is seen
 ("A1 io.FileIO + hashlib.file_digest(...).hexdigest()",
  "import hashlib, io, sys\n"+HEAD+"fh = io.FileIO(sys.argv[1])\nh = hashlib.file_digest(fh, 'sha256').hexdigest()\n",
  0, "PRINTED_PROVENANCE_ONLY"),
 # attack 2: the constructor reached through an alias
 ("A2 io.FileIO + aliased constructor h = hashlib.sha256",
  "import hashlib, io, sys\n"+HEAD+"fh = io.FileIO(sys.argv[1])\nH = hashlib.sha256\nh = H(fh.readall()).hexdigest()\n",
  0, "PRINTED_PROVENANCE_ONLY"),
]
LABEL = re.compile(r"^\s*([A-Z_]+)\s+1\s*$", re.M)
bad = 0
for name, src, rc_exp, lab_exp in FIX:
    root = pathlib.Path(tempfile.mkdtemp())
    (root / "run.py").write_text('"""fixture"""\n' + src)
    p = subprocess.run([sys.executable, "-I", "-B", str(TOOL), str(root)], capture_output=True, text=True)
    labs = LABEL.findall(p.stdout)
    got = (p.returncode, labs[0] if len(labs) == 1 else f"AMBIGUOUS{labs}")
    ok = got == (rc_exp, lab_exp)
    bad += not ok
    print(f"{'OK ' if ok else 'DEV'} {name}: got rc={got[0]} {got[1]} (frozen rc={rc_exp} {lab_exp})")
print(f"RESULT={'AS_FROZEN' if not bad else 'DEVIATED'} deviations={bad}")
sys.exit(1 if bad else 0)
