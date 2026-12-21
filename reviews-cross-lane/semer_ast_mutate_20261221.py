import ast, sys, pathlib
src_p, dst_p, func, old, new = sys.argv[1:6]
s = pathlib.Path(src_p).read_text()
t = ast.parse(s)
fn = [n for n in ast.walk(t) if isinstance(n, ast.FunctionDef) and n.name == func][0]
lines = s.splitlines(keepends=True)
seg = ''.join(lines[fn.lineno-1:fn.end_lineno])
assert seg.count(old) == 1, ('count', seg.count(old))
seg2 = seg.replace(old, new)
out = ''.join(lines[:fn.lineno-1]) + seg2 + ''.join(lines[fn.end_lineno:])
assert out != s
pathlib.Path(dst_p).write_text(out)
print('mutated', func, 'took effect:', out != s)
