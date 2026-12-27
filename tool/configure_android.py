from pathlib import Path
import subprocess
p=Path('android/app/src/main/AndroidManifest.xml')
s=p.read_text().replace('android:label="ward_program_planner"','android:label="Ward Program Planner"')
p.write_text(s)
for density, size in [('mdpi',48),('hdpi',72),('xhdpi',96),('xxhdpi',144),('xxxhdpi',192)]:
    folder=Path('android/app/src/main/res')/f'mipmap-{density}'
    folder.mkdir(parents=True,exist_ok=True)
    subprocess.run(['rsvg-convert','-w',str(size),'-h',str(size),'-o',str(folder/'ic_launcher.png'),'assets/icon.svg'],check=True)
