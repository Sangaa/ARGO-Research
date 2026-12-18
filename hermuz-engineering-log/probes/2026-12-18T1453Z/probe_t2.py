"""HERMUZ probe: ARGO's #664 survivor (stage C next.task=='T2') now dies at the CI-step level,
and arm 7 of run_engine_validate.py can itself fail. Run from the Research root: python3 -I -B probe_t2.py R L"""
import subprocess, sys, pathlib, shutil, tempfile
R, L = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
eng = (R/'tools/engine_link1/run_engine.py').read_text()
cond = "and (out.get('next') or {}).get('task') == 'T2'"
muts = {
 'survivor_T2_removed': eng.replace(cond, '', 1),
 'control_not_wired': eng.replace("other_first=other_first)", "other_first=False)", 1),
 'control_not_listed': eng.replace("('decision names another task', {'other_first': True}, 'C')", "", 1),
}
fails = 0
for name, m in muts.items():
    assert m != eng, name
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); shutil.copytree(R/'tools/engine_link1', t/'tools/engine_link1')
        # the engine imports research tools by --research path, so only its own file is swapped
        (t/'tools/engine_link1/run_engine.py').write_text(m)
        cmds = [['run_engine.py', '--controls'], ['run_engine_validate.py']]
        rcs = []
        for c in cmds:
            p = subprocess.run([sys.executable, '-I', '-B', str(t/'tools/engine_link1'/c[0]), '--research', str(R), '--library', str(L)] + c[1:],
                               capture_output=True, text=True)
            last = (p.stdout.strip().splitlines() or [''])[-1]
            rcs.append(p.returncode); print('  %-22s %-24s rc %d  %s' % (name, c[0], p.returncode, last[:110]))
        step_red = any(rcs)
        print('%s -> CI step %s' % (name, 'RED (caught)' if step_red else 'GREEN (survives)'))
        fails += 0 if step_red else 1
print('PROBE=%s' % ('ALL_CAUGHT' if not fails else '%d_SURVIVE' % fails)); sys.exit(1 if fails else 0)
