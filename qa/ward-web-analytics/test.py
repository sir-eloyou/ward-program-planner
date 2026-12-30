import sys,pathlib,json,mimetypes,re
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(sys.argv[1]).resolve()
OUT=pathlib.Path(sys.argv[2]); OUT.mkdir(exist_ok=True,parents=True)
ORIGIN="https://ward-program-planner.vercel.app"
ID="G-JT6MK8GKX9"
KEY="ward-planner.analytics-consent.v1"
sentinel="PRIVATE_WARD_MEMBER_PROGRAM_ATTENDANCE_HYMN_42"
proof=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel="chrome",headless=True,args=["--no-sandbox"])
 def context(live=False,size=(390,844),host=ORIGIN):
  ctx=browser.new_context(viewport={"width":size[0],"height":size[1]},service_workers="block")
  requests=[]
  def intercept(route):
   u=urlsplit(route.request.url)
   if u.hostname in ["www.googletagmanager.com","www.google-analytics.com"]:
    requests.append(route.request.url)
    if u.hostname=="www.googletagmanager.com":
     route.fulfill(status=200,content_type="application/javascript",body="window.syntheticGoogleTagLoaded=true;")
    else: route.fulfill(status=204,body="")
    return
   if route.request.url.startswith(host+"/"):
    f=ROOT / (u.path.lstrip("/") or "index.html")
    if not f.is_file(): route.fulfill(status=404,body="fixture route absent");return
    data=f.read_bytes()
    if not live and f.name=="index.html": data=data.replace(b'name="ward-analytics-mode" content="live"',b'name="ward-analytics-mode" content="review"')
    mime=mimetypes.guess_type(str(f))[0] or "application/octet-stream"
    route.fulfill(status=200,content_type=mime,body=data);return
   route.fulfill(status=404,body="external network blocked")
  ctx.route("**/*",intercept)
  return ctx,requests
 def settings(page):
  page.locator("#root button").first.wait_for()
  advisory=page.get_by_role("button",name="Got it",exact=True)
  if advisory.count() and advisory.is_visible(): advisory.click()
  s=page.locator("#root .panel.settings")
  if s.count() and s.first.is_visible(): return
  options=page.get_by_role("button",name=re.compile(r"^Settings$",re.I)).or_(page.get_by_role("menuitem",name=re.compile(r"^Settings$",re.I)))
  if not options.count() or not options.first.is_visible():
   menu=page.locator(".ward-mobile-menu button").first
   if menu.count() and menu.is_visible(): menu.click()
   else:
    page.get_by_role("button",name=re.compile("menu",re.I)).first.click()
  options=page.get_by_role("button",name=re.compile(r"^Settings$",re.I)).or_(page.get_by_role("menuitem",name=re.compile(r"^Settings$",re.I)))
  for b in options.all():
   if b.is_visible(): b.click();break
  page.locator("#ward-analytics-card").wait_for(timeout=10000)
 def choose(p,v): p.locator("[data-analytics-choice="+v+"]").click()
 def commands(p):
  return p.evaluate("Array.from(window.dataLayer||[],x=>Array.from(x))")
 def events(p): return [c for c in commands(p) if c[0]=="event"]
 def done(test): proof.append(test);print("PASS",test,flush=True)
 # Review mode has no collection at all.
 for width,height in [(320,700),(390,844),(768,1024),(1366,900)]:
  ctx,requests=context(size=(width,height)); p=ctx.new_page();p.goto(ORIGIN);settings(p)
  card=p.locator("#ward-analytics-card")
  assert card.locator(".ward-analytics-status").inner_text()=="Off · No analytics"
  assert card.locator(".ward-analytics-review").is_visible()
  card.scroll_into_view_if_needed();card.screenshot(path=str(OUT/f"settings-{width}-off.png"))
  assert card.evaluate("el=>el.scrollWidth<=el.clientWidth+1")
  choose(p,"on");p.wait_for_timeout(100)
  assert requests==[],requests
  p.locator("#ward-analytics-card summary").click()
  card.screenshot(path=str(OUT/f"settings-{width}-on.png"))
  choose(p,"test");card.screenshot(path=str(OUT/f"settings-{width}-test.png"))
  p.evaluate("window.wardAppearance.set('dark')");card.screenshot(path=str(OUT/f"settings-{width}-dark.png"))
  assert p.locator("html").get_attribute("data-ward-theme")=="dark"
  p.reload();settings(p)
  assert card.locator(".ward-analytics-status").inner_text()=="Testing mode · Excluded"
  assert not requests
  done(f"review default off and no vendor requests even on/test; persistent UI at {width}px")
  ctx.close()
 # Simulated live only; all provider requests intercepted, no real internet.
 ctx,requests=context(live=True);p=ctx.new_page();p.goto(ORIGIN);settings(p);p.wait_for_timeout(200)
 assert requests==[];assert p.evaluate("window['ga-disable-"+ID+"']===true")
 choose(p,"on");p.wait_for_function("window.syntheticGoogleTagLoaded===true")
 p.wait_for_function("Array.from(window.dataLayer).some(x=>x[0]==='event'&&x[1]==='app_visit')")
 assert len(requests)==1 and "gtag/js" in requests[0]
 cmd=commands(p);cfg=next(c[2] for c in cmd if c[0]=="config")
 assert cfg["send_page_view"] is False and cfg["allow_google_signals"] is False and cfg["allow_ad_personalization_signals"] is False
 assert cfg["page_location"]==ORIGIN+"/" and cfg["page_referrer"]=="" and cfg["cookie_update"] is False
 cons=[c for c in cmd if c[0]=="consent"];assert cons[0][2]["analytics_storage"]=="denied" and cons[1][2]["analytics_storage"]=="granted"
 assert all(c[2]["ad_storage"]=="denied" and c[2]["ad_personalization"]=="denied" and c[2]["ad_user_data"]=="denied" for c in cons)
 assert any(x[1]=="planner_screen" and x[2]["screen"]=="settings" for x in events(p))
 done("explicit live consent alone loads mock tag and denied ads/default page views")
 assert p.evaluate("(s)=>[window.wardAnalytics.action(s),window.wardAnalytics.action('create',{private:s}),window.wardAnalytics.action({name:s}),window.wardAnalytics.screen({private:s})].every(v=>v===false)",sentinel)
 p.evaluate("window.wardAnalytics.screen('home');window.wardAnalytics.action('create');window.wardAnalytics.action('duplicate');window.wardAnalytics.action('open');window.wardAnalytics.action('share');window.wardAnalytics.action('export');window.wardAnalytics.screen('edit')")
 e=events(p);assert all(x[1] in ("app_visit","planner_screen","planner_action") for x in e)
 assert all(set(x[2]).issubset({"send_to","page_location","page_referrer","page_title","screen","action"}) for x in e)
 assert sentinel not in json.dumps(commands(p),default=str)
 assert {x[2]["action"] for x in e if x[1]=="planner_action"}=={"create","duplicate","open","share","export"}
 done("fixed event schema and rejected private input/extras")
 p.evaluate("window.wardAnalytics.screen('members')")
 count=len(events(p));assert not p.evaluate("window.wardAnalytics.action('open')")
 assert len(events(p))==count and p.evaluate("window['ga-disable-"+ID+"']===true")
 p.evaluate("window.wardAnalytics.screen('settings')");choose(p,"off")
 count=len(events(p));p.evaluate("window.wardAnalytics.screen('home');window.wardAnalytics.action('create')")
 assert len(events(p))==count and p.evaluate("window['ga-disable-"+ID+"']===true")
 p.reload();settings(p);assert len(requests)==1 and not events(p)
 choose(p,"test");p.reload();settings(p);assert len(requests)==1 and not events(p)
 done("member route excluded; opt-out/test persists and stops future requests/events")
 choose(p,"on");p.wait_for_function("window.syntheticGoogleTagLoaded===true")
 tab=ctx.new_page();tab.goto(ORIGIN);settings(tab)
 tab.wait_for_function("window.syntheticGoogleTagLoaded===true")
 choose(tab,"off");p.wait_for_function("window.wardAnalytics.getState()==='off' && window['ga-disable-"+ID+"']===true")
 done("cross-tab opt-out propagates")
 ctx.close()
 for url in [ORIGIN+"/?private="+sentinel,ORIGIN+"/#"+sentinel,"https://preview-ward.example/"]:
  ctx,requests=context(live=True,host=url.split("?")[0].split("#")[0].rstrip("/"))
  ctx.add_init_script("localStorage.setItem("+json.dumps(KEY)+",'on')")
  p=ctx.new_page();p.goto(url);p.wait_for_timeout(500)
  assert not requests and p.evaluate("window['ga-disable-"+ID+"']===true")
  done("private query/hash or nonproduction host excluded: "+url.split("?")[0].split("#")[0])
  ctx.close()
 browser.close()
(OUT/"analytics-proof.json").write_text(json.dumps({"checks":proof,"realGoogleRequests":0,"mockProvider":True},indent=2)+"\n")
