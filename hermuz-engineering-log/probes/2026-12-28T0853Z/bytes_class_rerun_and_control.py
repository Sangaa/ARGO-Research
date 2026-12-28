import subprocess, sys, pathlib, hashlib
T = pathlib.Path(sys.argv[1])
ID = 'a' * 40
certs = {
 'T1_text_read': "import sys\nopen(sys.argv[1], encoding='utf-8').read()\nprint('MEASURED at head %s')\n" % ID,
 'T2_text_read_guarded': "import sys\ntry:\n    open(sys.argv[1], encoding='utf-8').read()\nexcept Exception:\n    sys.exit(2)\nprint('MEASURED at head %s')\n" % ID,
}
subjects = {
 # claimed cause present: a class-preserving low-bit flip of byte 0 crosses a UTF-8 range rule
 'hangul_je_EC_A0':  '제목 보고서\n'.encode('utf-8'),      # ec a0 9c: EC->ED before A0 = surrogate
 'e1_low_cont_E1_80': 'ᄀ 시작\n'.encode('utf-8'),           # e1 84 80: E1->E0 before 84 = overlong
 # claimed cause absent: the same flip keeps the sequence valid
 'hangul_ga_EA_B0':  '가나다 보고서\n'.encode('utf-8'),    # ea b0 80 -> eb b0 80 valid
 'ascii_A':          'Report subject\n'.encode('utf-8'),
}
print('python', sys.version.split()[0])
for s, b in subjects.items():
    p = T / ('subj_%s.txt' % s); p.write_bytes(b)
    f = bytes([b[0] ^ 1]) + b[1:]
    try: f.decode('utf-8'); dec = 'decodes'
    except UnicodeDecodeError as e: dec = 'NOT_DECODABLE (%s)' % e.reason
    print('SUBJECT %-18s first3=%s flipped_byte0=%02x -> %s' % (s, b[:3].hex(), f[0], dec))
for tool in ('tool_before.py', 'tool_after.py'):
    for c, src in certs.items():
        cp = T / (c + '.py'); cp.write_text(src)
        for s in subjects:
            p = T / ('subj_%s.txt' % s)
            r = subprocess.run([sys.executable, '-I', '-B', str(T / tool), str(cp), '--subject', str(p), '--timeout', '60', '--', str(p)],
                               capture_output=True, text=True, timeout=200, cwd=T)
            res = [l for l in r.stdout.splitlines() if l.startswith('RESULT=')]
            rows = [l.strip() for l in r.stdout.splitlines() if 'subject' in l.lower() and ('REFUSED' in l or 'UNCHECKED' in l or 'MOVED' in l or 'UNVERIFIED' in l)]
            print('%-15s %-22s %-18s %-28s exit=%d  %s' % (tool, c, s, res[0] if res else '<none>', r.returncode, (rows[:1] or [''])[0][:110]))
