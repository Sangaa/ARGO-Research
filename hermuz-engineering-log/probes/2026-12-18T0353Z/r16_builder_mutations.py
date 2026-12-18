import sys,pathlib,shutil,subprocess
lib=pathlib.Path(sys.argv[1]); work=pathlib.Path(sys.argv[2]); mainb=pathlib.Path(sys.argv[3])
src=(lib/'tools/build_research_index.py').read_text()
muts={
 'M0_main_builder': mainb.read_text(),
 'M1_no_root_guard': src.replace('if not top or pathlib.Path(top).resolve() != root.resolve():','if False:'),
 'M2_utf8_skip': src.replace('            text = raw.decode("utf-8")\n        except UnicodeDecodeError as exc:\n            raise SourceUnverified(\n                f"SOURCE_UNVERIFIED: {rel!r} at {commit} is not valid UTF-8") from exc','            text = raw.decode("utf-8")\n        except UnicodeDecodeError as exc:\n            continue'),
 'M3_symlinks_read': src.replace('if mode not in (b"100644", b"100755"):','if mode not in (b"100644", b"100755", b"120000"):').replace('        raw = subprocess.check_output([*g, "cat-file", "blob", oid.decode("ascii")],\n                                      timeout=60)','        raw = ((root / rel).read_bytes() if mode == b"120000" else subprocess.check_output([*g, "cat-file", "blob", oid.decode("ascii")], timeout=60))'),
 'M4_no_crlf_norm': src.replace('yield rel, text.replace("\\r\\n", "\\n").replace("\\r", "\\n")','yield rel, text'),
 'BASE_unmutated': src,
}
for name,code in muts.items():
    if name not in ('M0_main_builder','BASE_unmutated') and code==src: print(name,'INERT (pattern not found)'); continue
    d=work/name; shutil.rmtree(d,ignore_errors=True); (d/'tools').mkdir(parents=True); (d/'tests').mkdir()
    for f in (lib/'tools').iterdir():
        if f.is_file(): shutil.copy(f,d/'tools'/f.name)
    (d/'tools/build_research_index.py').write_text(code)
    shutil.copy(lib/'tests/research_index_snapshot_R01.py',d/'tests/')
    r=subprocess.run([sys.executable,'-I','-B',str(d/'tests/research_index_snapshot_R01.py')],capture_output=True,text=True)
    fails=[l.split(' (')[0] for l in r.stderr.splitlines() if l.endswith(('FAIL','ERROR'))]
    print(f'{name}: exit={r.returncode} red={fails}')
