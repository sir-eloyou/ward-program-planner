from pathlib import Path
import re,shutil
src=Path("bikol-input");new=Path("bikol-output");old=Path("bikol-old")
old.mkdir(exist_ok=True)
for name in ("index.html","sw.js"):shutil.copyfile(src/name,old/name)
original="assets/index-rn-download-73ce97693e99.js"
(old/"assets").mkdir(exist_ok=True)
shutil.copyfile(src/"app.js",old/original)
for route in re.findall(r'"(/[^"]+)"',(src/"sw.js").read_text()):
 file=route.lstrip("/")
 if file in ("index.html",original):continue
 dest=old/file;dest.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(new/file,dest)
Path("bikol-serve").symlink_to(old.resolve(),target_is_directory=True)
print("Prepared actual exact old PWA for synthetic returning-user migration test")
