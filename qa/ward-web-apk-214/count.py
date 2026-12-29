import json,re,datetime
from pathlib import Path
releases=json.loads(Path('releases.json').read_text());m=json.loads(Path('metadata.json').read_text());total=0;counts={}
for r in releases:
 tag=r['tag_name'];assets={a['name']:a for a in r['assets'] if a['state']=='uploaded'}
 if r['draft']: continue
 n=0
 if re.fullmatch(r'v\d{1,3}\.\d{1,3}\.\d{1,3}-rn-preview\.\d{1,3}',tag):
  a=assets.get('Ward-Planner-React-Native.apk')
  if a:
   n+=a['download_count'];alias=assets.get('Ward-Planner-'+tag.split('-rn-preview.')[0]+'.apk')
   if alias:
    assert alias['size']==a['size'] and alias.get('digest') and alias['digest']==a.get('digest'),tag
    n+=alias['download_count']
   if tag==m['tag']: assert a['size']==m['bytes'] and a['digest']=='sha256:'+m['sha256'] and alias and assets['ward-planner-update.json']['digest']=='sha256:'+m['manifestSha256']
 elif tag=='v0.1.1-preview.2':
  n=sum(assets[a]['download_count'] for a in ['app-arm64-v8a-release.apk','app-armeabi-v7a-release.apk','app-x86_64-release.apk'])
 else: continue
 counts[tag]=n;total+=n
assert len(counts)>=13 and m['tag'] in counts and total>=317,(counts,total)
m.update(floor=total,checkedAt=datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00','Z'));Path('metadata.json').write_text(json.dumps(m,indent=2)+'\n');print('Verified all-version public APK download events (not unique users):',total,counts)
