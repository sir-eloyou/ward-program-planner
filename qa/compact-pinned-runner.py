"""Test remaining widths on the exact identical APK; 320 already has actual passing proof."""
import os,subprocess
for width in [390,768,1366]:
 print("Testing exact signed review APK at",width,flush=True)
 subprocess.run(["python","qa/compact-native-review.py"],env={**os.environ,"QA_WIDTH":str(width)},check=True)
