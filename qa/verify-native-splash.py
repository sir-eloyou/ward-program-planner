"""Inspect actual signed APK resources; compare launcher rasters to exact public baseline."""
import argparse,re,subprocess,zipfile,hashlib
p=argparse.ArgumentParser();p.add_argument('aapt2');p.add_argument('apk');p.add_argument('baseline');args=p.parse_args()
def dump(apk,*cmd):return subprocess.run([args.aapt2,"dump",*cmd,apk],check=True,capture_output=True,text=True).stdout
def block(text,resource):
 pattern=r"(?m)^    resource (\S+) "+re.escape(resource)+r"\n((?:(?!^    resource |^  type ).*\n)*)"
 m=re.search(pattern,text);assert m,resource
 return m.group(1),m.group(2)
new=dump(args.apk,"resources");old=dump(args.baseline,"resources")
theme_id,theme=block(new,"style/Theme.App.SplashScreen")
manifest=dump(args.apk,"xmltree","--file","AndroidManifest.xml")
activity=re.search(r"(?ms)^\s*E: activity .*?(?=^\s*E: (?:activity |provider |service |receiver |meta-data )|\Z)",manifest)
# MainActivity is the launcher. Find its activity block directly.
main=re.search(r'(?s)E: activity \(line=\d+\)\n(?:(?!\n\s*E: activity ).)*?android:name\(0x01010003\)="com\.angelocaringal\.wardplanner\.nativepreview\.MainActivity"',manifest)
assert main and "@"+theme_id in main.group(0), "MainActivity must start in verified splash theme"
assert "ward_splash_legacy" in theme and "(v31)" in theme and "ward_splash_mark" in theme and "ward_splash_navy" in theme,theme
assert "ic_launcher_background" not in theme and "splashscreen_logo" not in theme,theme
_,app_theme=block(new,"style/AppTheme");assert "ward_splash_legacy" in app_theme,app_theme
_,navy=block(new,"color/ward_splash_navy");assert "#ff153650" in navy,navy
_,mark=block(new,"drawable/ward_splash_mark")
markfile=re.search(r"\(file\) (res/\S+)",mark).group(1)
markxml=dump(args.apk,"xmltree","--file",markfile)
assert "E: vector" in markxml and "E: group" in markxml and markxml.count("E: path")==1,markxml
assert "M3 42h42M8 42V29l12-7V15l4-13 4 13v7l12 7v13" in markxml, markxml
assert "#fff5d492" in markxml.lower() or "0xfff5d492" in markxml.lower(),markxml
_,legacy=block(new,"drawable/ward_splash_legacy")
legacyfile=re.search(r"\(file\) (res/\S+)",legacy).group(1)
legacyxml=dump(args.apk,"xmltree","--file",legacyfile)
assert "E: layer-list" in legacyxml and legacyxml.count("E: item")==2,legacyxml
# Renderer may relocate res filenames, but every launcher raster must be the
# exact original byte content at every density; adaptive XML IDs can shift.
def rasters(resources,apk,name):
 _,s=block(resources,"mipmap/"+name)
 files=re.findall(r"(?m)^\s+\(([^)]*)\) \(file\) (res/\S+\.(?:webp|png))",s)
 assert files,name
 with zipfile.ZipFile(apk) as z:return {density:hashlib.sha256(z.read(file)).hexdigest() for density,file in files}
for name in ["ic_launcher","ic_launcher_foreground","ic_launcher_round"]:
 assert rasters(new,args.apk,name)==rasters(old,args.baseline,name),f"Launcher raster changed: {name}"
assert "#ff153650" in block(new,"color/iconBackground")[1]
print("PASS actual signed package uses native legacy and v31 chapel theme; launcher rasters unchanged.")
print("Theme:",theme,"\nNative mark:",markxml,"\nLegacy layers:",legacyxml)
