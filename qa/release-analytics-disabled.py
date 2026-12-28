"""Actual provider-disabled app: isolated emulator, no live analytics."""
from pathlib import Path
import time
source=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(source,'qa/release-v026-consolidated.py','exec'))
sh('cmd','connectivity','airplane-mode','enable')
sh('svc','wifi','disable')
sh('svc','data','disable')
start_home('out/Ward-Planner-React-Native.apk',390,844)
namespace['tap']('Navigation menu','analytics-menu',scroll=False)
namespace['tap']('Settings','analytics-settings',scroll=False)
for i in range(12):
 tree=namespace['snap']('analytics-find-'+str(i))
 ls=namespace['labels'](tree)
 if any('Optional usage statistics' in x for x in ls):
  capture('analytics-settings-consent-top')
 if any('Not enabled in this review build' in x for x in ls) and any('Allow optional statistics' in x for x in ls):
  capture('analytics-settings-consent-disabled')
  print('ACTUAL PROVIDER-DISABLED CONSENT UI VERIFIED', flush=True)
  break
 scroll()
else:raise AssertionError('Expected disabled privacy UI not found')
assert 'versionName=0.2.9' in sh('dumpsys','package',pkg)
