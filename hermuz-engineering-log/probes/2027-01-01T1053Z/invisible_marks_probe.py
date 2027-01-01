import importlib.util,sys
F="PULSE SEAT=HERMUZ START=2026-12-29T11:00:00Z END=2026-12-29T11:30:00Z STATE=worked"
rows=[("plain",F),("BOM","\ufeff"+F),("U+061C","\u061c"+F),("U+2067","\u2067"+F),("U+202B","\u202b"+F),("BOM then `","\ufeff`"+F+"`"),("` then BOM","`\ufeff"+F+"`")]
for path in sys.argv[1:]:
    sp=importlib.util.spec_from_file_location("m",path); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    print(path.split('/')[-1], m.VERSION)
    for n,l in rows:
        ls=m.pulse_lines(l)
        print("  %-12s %s"%(n, "MISSING" if not ls else ("OK" if m.LINE.match(ls[0]) else "BAD_LINE")))
