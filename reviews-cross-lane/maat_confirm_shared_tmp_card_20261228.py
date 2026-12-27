"""MAAT confirmation of Library card a-diff-of-a-shared-temp-directory-is-not-an-effect-of-your-run-20261222 (2026-12-28).
Needs a worktree of Research at W (any commit; it checks out 9f6c421b and 589a69ac itself). Predictions frozen before the run:
M1 FAIL found 1: subject.bin.copy; M3 FAIL found 1 (no name); M4 both arms FAIL. All exit 1."""
import sys, ast, subprocess, shutil, re
W="/tmp/claude-0/w9f"; F=W+"/tools/printed_identity_runtime_validate.py"
def run(name, commit, edits):
    subprocess.run(["git","-C",W,"checkout","-q",commit],check=True)
    s=open(F).read(); orig=s
    for o,n in edits:
        assert s.count(o)==1,(name,o); s=s.replace(o,n)
    ast.parse(s); assert s!=orig
    open(F,"w").write(s)
    r=subprocess.run([sys.executable,"-I","-B",F],cwd=W,capture_output=True,text=True,timeout=600)
    open(F,"w").write(orig)
    lines=[l for l in r.stdout.splitlines() if "copy behind" in l or "foreign file" in l or l.startswith("RESULT")]
    print("%s exit=%d\n  %s" % (name, r.returncode, "\n  ".join(lines)))
NEW="9f6c421bf269141b8d24312bc49a8b92a4d632ff"; OLD="589a69ac313220a2df27fcfda0cf0e7689623000"
L="        leaked = sorted(q.name for q in tdir.iterdir())"
run("M1 real copy in the private TMPDIR (new form)", NEW, [(L, "        (tdir / 'subject.bin.copy').write_bytes(b'x')\n"+L)])
run("M3 foreign file in shared /tmp during the runs (old form)", OLD, [("    before = set(q.name for q in tdir.iterdir())\n", "    before = set(q.name for q in tdir.iterdir())\n    (tdir / ('maat_foreign_%d.tmp' % os.getpid())).write_text('x')\n")])
run("M4 new form reverted to a shared-dir diff", NEW, [("        decoy.write_text(", "        BEFORE = set(q.name for q in shared.iterdir())\n        decoy.write_text("), (L, "        leaked = sorted(set(q.name for q in shared.iterdir()) - BEFORE)")])
subprocess.run(["git","-C",W,"checkout","-q",NEW],check=True)
