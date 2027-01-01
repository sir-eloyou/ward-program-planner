"""Stage a print-only border overlay on the exact verified live web snapshot.
Usage: python3 apply.py /path/to/live-static /path/to/new-staging-dir
Never modifies the source directory; aborts if the release has changed.
"""
from pathlib import Path
import hashlib, shutil, sys

src, dst = map(lambda x: Path(x).resolve(), sys.argv[1:3])
assert src.is_dir() and not dst.exists() and src != dst and src not in dst.parents
expected = {
    "index.html": "105cdfb596feea3bd1c8dad148a11d926422f0527a0b7fdc487adde56a7d38f3",
    "sw.js": "051f502ad0a308f95cf2578f8775f09175e113434494f0a5a1dbdf588047b58b",
    "assets/ward-paper-type-c16eae5fbd59.css": "c16eae5fbd592b6b492febfa01cd50dacf00079a388b02b4796d08b60d9aab0b",
}
for name, digest in expected.items():
    assert hashlib.sha256((src / name).read_bytes()).hexdigest() == digest, f"Snapshot changed: {name}"
css = Path(__file__).with_name("print-border.css").read_bytes()
name = "ward-print-border-" + hashlib.sha256(css).hexdigest()[:12] + ".css"
old = "ward-paper-type-c16eae5fbd59.css"
old_version = "ward-refresh-20261230-compact-program-filters-android-v0221"
new_version = old_version + "-print-border-review"
index = (src / "index.html").read_text()
sw = (src / "sw.js").read_text()
assert index.count(old) == 1 and sw.count('"/assets/' + old + '"') == 1
assert old_version in index and old_version in sw
link = '<link rel="stylesheet" href="/assets/' + name + '">'
# Add after the paper stylesheet, so its print declarations take precedence.
marker = 'href="/assets/' + old + '">'
assert index.count(marker) == 1
index = index.replace(marker, marker + "\n" + link, 1).replace(old_version, new_version)
sw = sw.replace('"/assets/' + old + '"', '"/assets/' + old + '","/assets/' + name + '"', 1).replace(old_version, new_version)
shutil.copytree(src, dst)
(dst / "assets" / name).write_bytes(css)
(dst / "index.html").write_text(index)
(dst / "sw.js").write_text(sw)
print("Staged", name, "at", dst, "(not deployed)")
