#!/usr/bin/env bash
set -euo pipefail
# Disposable emulator only. Neither production app nor user device is changed.
export WARD_FIXTURE_ROOT="$(pwd)"
export WARD_FIXTURE_CA="$RUNNER_TEMP/ward-local-ca"
mkdir -p "$WARD_FIXTURE_CA"
openssl req -x509 -newkey rsa:2048 -nodes -days 1 -subj '/CN=Ward Disposable QA Root' -addext 'basicConstraints=critical,CA:TRUE' -addext 'keyUsage=critical,keyCertSign,cRLSign' -keyout "$WARD_FIXTURE_CA/root.key" -out "$WARD_FIXTURE_CA/root.pem" 2>/dev/null
for host in github.com api.github.com; do
 openssl req -newkey rsa:2048 -nodes -subj "/CN=$host" -keyout "$WARD_FIXTURE_CA/$host.key" -out "$WARD_FIXTURE_CA/$host.csr" 2>/dev/null
 printf 'subjectAltName=DNS:%s\nbasicConstraints=critical,CA:FALSE\nkeyUsage=digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\n' "$host" > "$WARD_FIXTURE_CA/$host.ext"
 openssl x509 -req -days 1 -in "$WARD_FIXTURE_CA/$host.csr" -CA "$WARD_FIXTURE_CA/root.pem" -CAkey "$WARD_FIXTURE_CA/root.key" -CAcreateserial -extfile "$WARD_FIXTURE_CA/$host.ext" -out "$WARD_FIXTURE_CA/$host.crt" 2>/dev/null
done
echo bad15 > fixture-mode.txt
python qa/v0215-local-https-fixture.py > /tmp/ward-qa-fixture.log 2>&1 &
proxy_pid=$!
cleanup(){ adb shell settings put global http_proxy :0 >/dev/null 2>&1 || true; kill "$proxy_pid" >/dev/null 2>&1 || true; cp /tmp/ward-qa-fixture.log screens/qa-local-fixture.log 2>/dev/null || true; }
trap cleanup EXIT
for i in {1..20}; do
 if curl -fsS --noproxy "" --proxy http://127.0.0.1:8888 --cacert "$WARD_FIXTURE_CA/root.pem" --max-time 5 "https://api.github.com/repos/sir-eloyou/ward-program-planner/releases?per_page=15" > /tmp/qa-listing.json; then break; fi
 sleep 1
done
python -c 'import json; assert json.load(open("/tmp/qa-listing.json"))[0]["tag_name"]=="v0.2.15-rn-preview.1"'
adb root; adb wait-for-device
if ! adb remount; then
 adb disable-verity || true; adb reboot; adb wait-for-device
 until [ "$(adb shell getprop sys.boot_completed | tr -d "\r")" = "1" ]; do sleep 1; done
 adb root; adb wait-for-device; adb remount
fi
hash=$(openssl x509 -subject_hash_old -in "$WARD_FIXTURE_CA/root.pem" -noout)
adb push "$WARD_FIXTURE_CA/root.pem" "/system/etc/security/cacerts/$hash.0"
adb shell chown root:root "/system/etc/security/cacerts/$hash.0"
adb shell chmod 644 "/system/etc/security/cacerts/$hash.0"
adb shell restorecon "/system/etc/security/cacerts/$hash.0" || true
adb shell test -r "/system/etc/security/cacerts/$hash.0"
# Emulator trust only. No app source, signing data, certificate pin or production URLs are relaxed.
mkdir -p screens
python qa/v0215-inapp-update-device.py
