import hashlib, json, subprocess, sys, os
root = sys.argv[1]
man = json.load(open(os.path.join(root, "manifest.json")))
bad = 0
for rec in man["records"]:
    p = os.path.join(root, rec["name"])
    b = open(p, "rb").read()
    s = hashlib.sha256(b).hexdigest()
    blob = subprocess.run(["git","hash-object",p],capture_output=True,text=True).stdout.strip()
    ok_s = s == rec["sha256"]; ok_b = blob == rec["expected_git_blob"]; ok_n = len(b) == rec["bytes"]
    if not (ok_s and ok_b and ok_n):
        bad += 1
        print(f"[FAIL] {rec['name']} sha256={ok_s} blob={ok_b} bytes={ok_n} got_bytes={len(b)} declared={rec['bytes']}")
    else:
        print(f"[ok]   {rec['name']} {rec['bytes']}B sha256+blob+bytes all match ({rec['status']})")
print(f"\nMANIFEST IDENTITY: {len(man['records'])-bad} of {len(man['records'])} records match on all three channels")
sys.exit(1 if bad else 0)
