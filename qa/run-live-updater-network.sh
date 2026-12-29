#!/usr/bin/env bash
set -euo pipefail
python -u qa/ward-public-connect-proxy.py > /tmp/ward-tunnel.log 2>&1 &
proxy_pid=$!
trap 'cat /tmp/ward-tunnel.log; kill "$proxy_pid" 2>/dev/null || true' EXIT
sleep 1
adb reverse tcp:8888 tcp:8888
adb shell settings put global http_proxy 127.0.0.1:8888
python qa/live-v0211-update-proof.py || (adb logcat -d -s ReactNativeJS AndroidRuntime PackageManager PackageInstaller > screens/android-crash-log.txt; exit 1)
