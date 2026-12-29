"""Actual opt-in native OS notification proof. Disposable emulator, synthetic restored records only."""
from pathlib import Path
import os,time,re,json,datetime
source=Path('qa/program-browser-tablet-release.py').read_text()
exec(compile(source.split("\ndismiss_notes()\n# Real Home")[0],'qa/program-browser-tablet-release.py','exec'))
dismiss_notes()
def permission_button(kind):
 for i in range(10):
  t=raw_hierarchy(capture('permission-'+kind+'-'+str(i)))
  options=[n for n in t.iter('node') if (n.get('resource-id') or '').endswith('permission_'+kind+'_button') and n.get('clickable')=='true']
  if options:click_box(rect(options[0]));return
  time.sleep(.4)
 raise AssertionError('Actual OS notification permission '+kind+' not observed')
def switch(kind,value,ask=None):
 navigate('Settings')
 n=find('ward-notification-'+kind,'notification-toggle-'+kind,resource=True)
 assert n.get('checked') in ('true','false'),('Missing native switch state',n.attrib)
 if (n.get('checked')=='true')!=value:click_box(rect(n))
 if ask:permission_button(ask)
 time.sleep(.5)
def assert_switch(kind,value):
 n=find('ward-notification-'+kind,'verified-toggle-'+kind,resource=True)
 assert (n.get('checked')=='true')==value,('Native category state',kind,n.attrib)
def center():
 # Bell is the existing fixed primary header, not a hidden route.
 top_page();tapv('ward-notification-bell','open-notification-center',resource=True,scrollable=False)
 check('Notification center','notification-center-title',scrollable=False)
def close_center():
 # Dialog may scroll; close through the actual observed action.
 tapv('Close','close-notification-center',scrollable=True)
navigate('Settings')
for kind in ['upcoming','ongoing','suggestion','updates']:
 top_page();assert_switch(kind,False)
capture('verified-notifications-default-off')
switch('upcoming',True,'deny');top_page();assert_switch('upcoming',False);capture('verified-permission-denied')
switch('upcoming',True,'allow');top_page();assert_switch('upcoming',True)
switch('ongoing',True);top_page();assert_switch('ongoing',True)
capture('verified-opt-in-settings')
# Confirm both independent categories can be opted in and back out before alarms.
switch('suggestion',True);top_page();assert_switch('suggestion',True)
switch('suggestion',False);top_page();assert_switch('suggestion',False)
switch('updates',True);top_page();assert_switch('updates',True)
(root/'notification-job-state.txt').write_text(sh('dumpsys','jobscheduler'))
switch('updates',False);top_page();assert_switch('updates',False)
# App data restored via its real Settings / Android document picker.
# A normal device clock and inexact OS alarms, not fabricated broadcasts.
clock=datetime.datetime.strptime(sh('date','+%Y-%m-%dT%H:%M').strip(),'%Y-%m-%dT%H:%M')
assert 7<=clock.hour<20,'Run at a normal daytime for actual alarm proof; quiet hours intentionally block night alerts'
base=json.loads(Path('out/ward-program-fixture.json').read_text())
first=base['list'][0];second=base['list'][1];later=base['list'][2]
def retime(p,t,title):p.update(day=t.strftime('%Y-%m-%d'),time=t.strftime('%H:%M'),title=title)
start=clock+datetime.timedelta(minutes=5);upcoming=clock+datetime.timedelta(hours=1,minutes=7)
retime(first,start,'QA Starting Program');retime(second,upcoming,'QA Upcoming Program');retime(later,clock+datetime.timedelta(days=3),'QA Retained Program')
base['list']=[first,second,later]
Path('out/ward-program-fixture.json').write_text(json.dumps(base))
restore=source[source.index("# Import synthetic JSON"):source.index("\nnavigate('Programs')\ncheck('24 programs'")]
exec(compile(restore,'qa/program-browser-tablet-release.py','exec'))
navigate('Programs');check('3 programs','actual-restored-programs')
center();check('Scheduled','scheduled-section',scrollable=True);check('QA Starting Program','scheduled-start',scrollable=True);capture('verified-scheduled-reminders')
close_center()
# Ordinary close/background followed by background-process kill; Android must
# deliver its own alarm. Never force-stop the installed app or call receiver.
sh('input','keyevent','3');time.sleep(1);sh('am','kill',pkg);time.sleep(1)
print('Normal close / background kill at',sh('date').strip(),'target scheduled start',str(start),'pid',sh('pidof',pkg,'||','true').strip(),flush=True)
def actual_shade(message,tag,timeout=620):
 end=time.time()+timeout
 while time.time()<end:
  sh('cmd','statusbar','expand-notifications');time.sleep(1.5)
  # Android may auto-group simultaneous alerts. A collapsed child text can
  # appear in the XML even though only the summary is clickable. Never tap
  # such a summary; expand the actual group and select its individual row.
  for i in range(5):
   t=raw_hierarchy(capture(tag+'-shade-current-'+str(i)))
   parents={child:parent for parent in t.iter() for child in parent}
   hit=next((n for n in t.iter('node') if message in (n.get('text') or '') or message in (n.get('content-desc') or '')),None)
   if hit is None:break
   n=hit;row=None
   while n in parents:
    n=parents[n]
    if n.get('resource-id','').endswith('/expandableNotificationRow'):
     row=n;break
   if row is None:break
   if row.get('clickable')=='true':
    assert not any('QA Starting Program' in (n.get('text') or '') or 'Synthetic Member' in (n.get('text') or '') or 'QA Upcoming Program' in (n.get('text') or '') for n in t.iter('node')),'Private content exposed on Android shade'
    capture('verified-'+tag+'-notification-shade')
    return row
   outer=row
   while outer in parents:
    outer=parents[outer]
    if outer.get('resource-id','').endswith('/expandableNotificationRow') and outer.get('clickable')=='true':break
   expand=next((n for n in outer.iter('node') if n.get('resource-id','').endswith('/expand_button') and n.get('content-desc')=='Expand' and n.get('clickable')=='true'),None)
   assert expand is not None,'Collapsed individual notification has no observed group expand action'
   click_box(rect(expand));time.sleep(.6)
  sh('cmd','statusbar','collapse');time.sleep(12)
 raise AssertionError('Actual inexact Android clickable notification row not observed within window: '+message)
hit=actual_shade('A scheduled program is starting. Open Ward Planner.','ongoing')
click_box(rect(hit));time.sleep(2)
check('QA Starting Program','notification-deep-link',partial=True,scrollable=True);capture('verified-start-notification-opened-program')
navigate('Programs');center();check('Received','notification-received-section',scrollable=True)
check('QA Starting Program','delivered-start-history',scrollable=True);capture('verified-received-history')
close_center()
sh('input','keyevent','3');time.sleep(.8)
warm_pid=sh('pidof',pkg,'||','true').strip();assert warm_pid,'Warm second tap test requires existing background app process'
hit=actual_shade('A scheduled program is coming up. Open Ward Planner.','upcoming',timeout=420)
click_box(rect(hit));time.sleep(2);check('QA Upcoming Program','upcoming-notification-deep-link',partial=True,scrollable=True);capture('verified-upcoming-opened-program')
assert sh('pidof',pkg,'||','true').strip()==warm_pid,'Warm tap should reuse actual app process'
# Confirm real option state persistence after normal close again and opt-out
navigate('Settings');top_page();assert_switch('upcoming',True)
switch('upcoming',False);top_page();assert_switch('upcoming',False)
switch('ongoing',False);top_page();assert_switch('ongoing',False)
navigate('Programs');center();check('No scheduled reminders.','opt-out-scheduled-empty',scrollable=True);capture('verified-notification-opt-out')
close_center()
navigate('Members');check('Synthetic Member','retained-member')
navigate('Programs');check('QA Retained Program','retained-program',scrollable=True);capture('verified-notification-retained-program')
print('PASS actual Android permission deny/grant, opt-in category scheduling, normal background closure, genuine system shade, generic private-safe alerts, tap deep links, in-app received history, opt-out cancellation, retained programs and members',flush=True)
