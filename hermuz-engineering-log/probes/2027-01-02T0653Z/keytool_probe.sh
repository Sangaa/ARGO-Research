#!/usr/bin/env bash
# HERMUZ 2027-01-02T0653Z: a signing keystore made with the password only in an env var.
# Run: bash keytool_probe.sh  (needs keytool on PATH). Makes and deletes a throwaway keystore in a temp dir.
set -u
T=$(mktemp -d); cd "$T"
export PM_KS_PW=$(python3 -c "import secrets;print(secrets.token_urlsafe(24))")
echo "== keytool: $(command -v keytool); java: $(java -version 2>&1 | grep -v 'Picked up' | head -1)"
echo "== 1 generate"
keytool -genkeypair -keystore t.p12 -storetype PKCS12 -alias pm_share -keyalg RSA -keysize 3072 \
  -validity 10950 -dname "CN=Probe, O=Probe" -storepass:env PM_KS_PW -keypass:env PM_KS_PW 2>&1 | grep -v 'Picked up'
echo "EXIT=${PIPESTATUS[0]}"
echo "== 2 list with the right password (fingerprint line only)"
keytool -list -v -keystore t.p12 -storepass:env PM_KS_PW 2>&1 | grep -E 'Alias name|SHA256:|Signature algorithm'
echo "== 3 list with a wrong password (must refuse)"
PM_KS_PW=wrong keytool -list -keystore t.p12 -storepass:env PM_KS_PW 2>&1 | grep -v 'Picked up'; echo "EXIT=${PIPESTATUS[0]}"
echo "== 4 generate again on the same file (must refuse, no overwrite)"
keytool -genkeypair -keystore t.p12 -storetype PKCS12 -alias pm_share -keyalg RSA -keysize 3072 \
  -validity 10950 -dname "CN=Other" -storepass:env PM_KS_PW -keypass:env PM_KS_PW 2>&1 | grep -v 'Picked up'; echo "EXIT=${PIPESTATUS[0]}"
echo "== 5 the password never appeared above"
cd /; rm -rf "$T"
