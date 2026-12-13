"""Archive the approved rack examples without enabling new gameplay placement."""
import hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 source=ROOT.parent/'review/water-system/transport-stacks/build-v2'
 destination=ROOT/'assets/transport/approved-stacks';docs=ROOT/'docs/asset-workflow/reviews/transport-stacks'
 manifest=json.loads((source/'manifest.json').read_text())
 for p in [source/'geometry-checks.json',source/'godot/runtime-checks.json']:
  assert not json.loads(p.read_text())['failures'],str(p)
 files=[]
 for asset in manifest['assets'].values():
  for name,digest in asset['artifacts'].items():
   src=source/name;assert sha(src)==digest,name;files.append((src,digest))
 for name in ['manifest.json','geometry-checks.json','godot/runtime-checks.json']:
  src=source/name;files.append((src,sha(src)))
 # Verify every source and existing target before copying anything.
 for src,digest in files:
  dst=destination/src.relative_to(source)
  assert not dst.exists() or sha(dst)==digest,'Refusing to overwrite different artifact: '+str(dst)
 destination.mkdir(parents=True,exist_ok=True)
 (destination/'.gdignore').write_text('')
 records=[]
 for src,digest in files:
  dst=destination/src.relative_to(source);dst.parent.mkdir(parents=True,exist_ok=True)
  if not dst.exists():shutil.copy2(src,dst)
  assert sha(dst)==digest
  records.append({'path':str(dst.relative_to(ROOT)),'sha256':digest})
 receipt={'status':'owner approved; saved asset library','date':'2026-10-13','authorization':'User: cool. save these assets and then move onto what modules still lack updated textures and which ones lack sprites entirely','source_build':str(source),'manifest_sha256':sha(source/'manifest.json'),'artifacts':records,'scope':'Six mixed-stack examples, each editable Blender plus three-LOD GLB. Library excluded from automatic Godot import; no gameplay placement or route simulation installation.'}
 (docs/'approval.json').write_text(json.dumps(receipt,indent=2)+'\n')
 (destination/'README.md').write_text('# Approved shared transport stacks\n\nSix approved layouts, each saved as editable Blender and three-LOD GLB. Heights: 0.8 / 2.8 / 4.8 / 6.8m. These are reusable library assets; .gdignore prevents automatic imports until integration. No new build-menu entries or transport simulation are enabled.\n\nApproval and file hashes: docs/asset-workflow/reviews/transport-stacks/approval.json. Build sources: tools/blender/transport_stack_builder.py.\n')
 print('Saved and hash-verified',len(manifest['assets']),'Blender/GLB pairs at',destination)
if __name__=='__main__':main()
