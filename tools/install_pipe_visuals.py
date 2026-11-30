#!/usr/bin/env python3
"""Reproduce the approved pipe visual installation from its recorded build.
Dry run by default. This installs geometry, not pipe gameplay.
"""
import argparse,hashlib,json,shutil
from pathlib import Path
import dedupe_textures
ROOT=Path(__file__).resolve().parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=ROOT.parent/'review/water-system/pipes-g1/build-v15');p.add_argument('--execute',action='store_true');args=p.parse_args()
 path=ROOT/'data/catalog/pipe_assets.json';manifest=json.loads(path.read_text())
 entries=[entry for entry in manifest['assets'] if int(entry.get('grade',2))==2]
 for entry in entries:
  source=args.source/(entry['id']+'.glb')
  if not source.is_file() or digest(source)!=entry['source_sha256']:raise SystemExit('Missing or changed approved source: '+str(source))
 print('Verified',len(entries),'approved pipe exports')
 if not args.execute:return
 _,canonical,_,_=dedupe_textures.survey(ROOT)
 for entry in entries:
  source=args.source/(entry['id']+'.glb');target=ROOT/entry['asset'].removeprefix('res://')
  if target.exists() and digest(target)!=entry['installed_sha256']:raise SystemExit('Installed asset changed; preserve it before replacing: '+str(target))
  if target.exists():continue
  target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
  dedupe_textures.rewrite(ROOT,target,canonical,'assets/pipes/reviewed',execute=True,write_new_into='assets/pipes/reviewed')
  entry['installed_sha256']=digest(target)
 path.write_text(json.dumps(manifest,indent=2)+'\n')
 print('Pipe library installed; use scripts/pipes/pipe_visual.gd.create(piece, contents, lod)')
if __name__=='__main__':main()
