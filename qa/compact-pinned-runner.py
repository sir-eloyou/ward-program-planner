"""Run each viewport on the same disposable emulator; one shell command is required by the emulator action."""
import os,subprocess
for width in [320,390,768,1366]:
 print("Testing exact signed review APK at",width,flush=True)
 subprocess.run(["python","qa/compact-native-review.py"],env={**os.environ,"QA_WIDTH":str(width)},check=True)
