set -euo pipefail
adb install -r qa/android-border-probe/app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n com.wardborderprobe/.ProbeActivity
for i in $(seq 1 180); do
 if adb shell run-as com.wardborderprobe test -f files/done; then break; fi
 sleep 5
done
adb shell run-as com.wardborderprobe cat files/done
mkdir -p android-probe-extract border-evidence
adb exec-out run-as com.wardborderprobe tar -cf - files/pdf files/results.txt files/done > /tmp/ward-native.tar
tar -xf /tmp/ward-native.tar -C android-probe-extract
cat android-probe-extract/files/results.txt
test "$(find android-probe-extract/files/pdf -name '*.pdf' | wc -l)" -eq 96
if grep -v ' ok$' android-probe-extract/files/results.txt; then exit 1; fi
cp android-probe-extract/files/pdf/*.pdf border-evidence/
python qa/print-border-android.py
