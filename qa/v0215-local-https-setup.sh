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
mkdir -p screens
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
# Do not remount or rewrite read-only system partitions. In this disposable
# emulator only, bind a private copy of its existing CA directory (plus our
# local test root) over the same path. Preserve the full original trust set.
test "$(adb shell getprop ro.kernel.qemu | tr -d '\r')" = "1"
adb root; adb wait-for-device
adb shell id | grep -F 'uid=0(root)'
hash=$(openssl x509 -subject_hash_old -in "$WARD_FIXTURE_CA/root.pem" -noout)
d=/data/local/tmp/ward-qa-certs
adb shell "mkdir -p $d && chmod 755 $d && cp -a /system/etc/security/cacerts/. $d/"
adb push "$WARD_FIXTURE_CA/root.pem" "$d/$hash.0"
adb shell "chown root:root $d/$hash.0; chmod 644 $d/$hash.0; chcon -R u:object_r:system_file:s0 $d"
orig=$(adb shell 'find /system/etc/security/cacerts -type f | wc -l' | tr -d '\r')
new=$(adb shell "find $d -type f | wc -l" | tr -d '\r')
test "$new" -eq "$((orig+1))"
adb shell "mount -o bind $d /system/etc/security/cacerts"
adb shell test -r "/system/etc/security/cacerts/$hash.0"
# Ensure existing zygote mount namespaces see exactly the same trusted root.
# App source, app process, device signer checks and SELinux stay unmodified.
if adb shell 'command -v nsenter' >/dev/null 2>&1; then
for pid in $(adb shell 'pidof zygote64 zygote' | tr -d '\r'); do
 if ! adb shell "nsenter -t $pid -m -- /system/bin/sh -c 'test -r /system/etc/security/cacerts/$hash.0'"; then
  adb shell "nsenter -t $pid -m -- /system/bin/mount -o bind $d /system/etc/security/cacerts"
  adb shell "nsenter -t $pid -m -- /system/bin/sh -c 'test -r /system/etc/security/cacerts/$hash.0'"
 fi
done
fi
adb shell ls -Z "/system/etc/security/cacerts/$hash.0"
echo "PASS disposable system CA bind mount, original $orig certificates retained, local root added."
# Emulator trust only. No app source, signing data, certificate pin or production URLs are relaxed.
mkdir -p screens
python qa/v0215-inapp-update-device.py
