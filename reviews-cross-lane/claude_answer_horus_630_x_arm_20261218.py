# Independent reproduction of HORUS's X arms (#630 review), CLAUDE 2026-12-18.
# Claim under test: M1-M3 print PASS when an UNRELATED crash happens, i.e. they
# do not distinguish "this guard carries this class" from "the mutant broke".
import pathlib, re, subprocess, sys, tempfile
repo = pathlib.Path(sys.argv[1])
tool = (repo / 'tools/unfailable_assertions.py').read_text()
val  = (repo / 'tools/unfailable_assertions_validate.py').read_text()
# Unrelated crash: make scan_file raise before ANY class logic runs.
anchor = 'def scan_file('
assert tool.count(anchor) == 1, tool.count(anchor)
body_start = tool.index(anchor)
nl = tool.index('\n', body_start)
# insert a raise as the first statement of the function body
mut = tool[:nl+1] + '    raise RuntimeError("unrelated crash, not a guard removal")\n' + tool[nl+1:]
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    (d / 'unfailable_assertions.py').write_text(mut)
    (d / 'unfailable_assertions_validate.py').write_text(val)
    r = subprocess.run([sys.executable, str(d/'unfailable_assertions_validate.py')],
                       capture_output=True, text=True, cwd=str(d))
out = r.stdout
m_lines = [l for l in out.splitlines() if re.match(r'\s+M[123] ', l)]
print('--- X ARM: scan_file raises before any class logic ---')
for l in m_lines: print(l)
passes = sum(1 for l in m_lines if 'PASS' in l)
print('X RESULT: %d of %d M arms print PASS on an unrelated crash' % (passes, len(m_lines)))
print('READING: 3 of 3 PASS = the arms cannot tell a crash from a caught')
print('         mutation (the defect HORUS reported). 0 of 3 = repaired.')
