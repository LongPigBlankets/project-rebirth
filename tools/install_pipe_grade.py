#!/usr/bin/env python3
"""Install an approved grade into the runtime visual library, preserving other grades."""
import argparse,hashlib,json,shutil
from pathlib import Path
import dedupe_textures
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--review',type=Path,required=True);p.add_argument('--execute',action='store_true');a=p.parse_args()
build=json.loads((a.source/'manifest.json').read_text());review=json.loads(a.review.read_text());grade=int(build['contract']['grade'])
assert review['grade']==grade and not any(x.get('failures',0) for x in review['checks'])
path=ROOT/'data/catalog/pipe_assets.json';catalog=json.loads(path.read_text());entries=[]
for kind in build['assets']:
 if kind.startswith(('joint_','grade_')):continue
 source=a.source/(kind+'.glb');expected=review['artifact_hashes'][source.name]
 assert sha(source)==expected,source
 prior=next((r for r in catalog['assets'] if r['id']==kind and r.get('grade',2)==grade),None)
 target=ROOT/f'assets/pipes/g{grade}/{kind}.glb'
 if target.exists():assert prior and sha(target)==prior['installed_sha256'] and prior['source_sha256']==expected,'Preserve changed installed asset: '+str(target)
 entries.append((kind,source,target,expected,prior))
print('Verified',len(entries),'approved G'+str(grade)+' assets')
if a.execute:
 _,canonical,_,_=dedupe_textures.survey(ROOT)
 for kind,source,target,expected,prior in entries:
  if prior:continue
  target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
  dedupe_textures.rewrite(ROOT,target,canonical,f'assets/pipes/g{grade}',execute=True,write_new_into=f'assets/pipes/g{grade}')
  catalog['assets'].append({'id':kind,'grade':grade,'asset':'res://'+str(target.relative_to(ROOT)),'source':str(source.resolve()),'source_sha256':expected,'installed_sha256':sha(target),'review':str(a.review.resolve().relative_to(ROOT))})
 catalog.setdefault('grades',{})[str(grade)]={'status':'owner approved; installed visual kit','build':a.source.name,'contract':build['contract'],'scope':'Reusable runtime visuals. Player routing and fluid simulation are separate.'}
 path.write_text(json.dumps(catalog,indent=2)+'\n')
 print('Installed grade',grade)
