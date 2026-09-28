#!/usr/bin/env python3
"""Hash-matched condenser grade row, detail renders and downloadable source packet."""
import argparse,hashlib,json,shutil,subprocess,zipfile
from pathlib import Path
from asset_job import host_job
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'review/water-system/condenser-g2'
DOC=ROOT/'docs/asset-workflow/reviews/condenser-g2'
BLENDER='/Applications/Blender.app/Contents/MacOS/Blender'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--preview',required=True);a=p.parse_args()
 stage=Path(a.stage).resolve();preview=Path(a.preview).resolve();report=json.loads((preview/'preview-report.json').read_text());assert report['passed']
 runtime=json.loads((preview/'captures/runtime.json').read_text());OUT.mkdir(parents=True,exist_ok=True);rows=[]
 for id,folder,title in [('condenser',ROOT/'.asset-image/material-refresh/condenser-v1','G1 · Passive condenser'),('condenser_g2',stage,'G2 · Electric condenser')]:
  dest=OUT/id;dest.mkdir(exist_ok=True);glb=folder/(id+'.glb');sha=digest(glb)
  assert any(Path(k).name==id+'.glb' and v==sha for k,v in report['installed_in_copy'].items()),'Capture mismatch'
  cmd=[BLENDER,'--background','--factory-startup','--python-exit-code','1','--python',str(ROOT/'tools/blender/review_render.py'),'--','--glb',str(glb),'--out',str(dest),'--views','iso,ne','--finish-environment','--industry','chemistry','--ortho-scale','12','--target=0,0,3','--res','1200x1200']
  with host_job('condenser grade review'),(dest/'render.log').open('w') as log:subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True,cwd=ROOT)
  for view in ['sw','ne','strategy']:shutil.copy2(preview/'captures'/(id+'-'+view+'.png'),dest/('godot-'+view+'.png'))
  m=json.loads((folder/(id+'_metrics.json')).read_text());rows.append({'id':id,'title':title,'glb_sha256':sha,'blend_sha256':digest(folder/(id+'.blend')),'lods':{l:m[l] for l in ['near','medium','far']},'runtime':runtime[id],'source_sha256':m['provenance']['source_sha256']})
  for name in [id+'.glb',id+'.blend',id+'_metrics.json','source-manifest.json','usage.jsonl','build-report.json']:
   if (folder/name).exists():shutil.copy2(folder/name,dest/name)
  with zipfile.ZipFile(dest/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as archive:
   for f in folder.iterdir():
    if f.name.endswith(('.glb','.blend','.json','.jsonl')):archive.write(f,f.name)
  (dest/'render-source.json').write_text(json.dumps({'glb_sha256':sha,'renderer_sha256':digest(ROOT/'tools/blender/review_render.py'),'industry':'chemistry','scale':12,'target':[0,0,3]},indent=2)+'\n')
 # Focused views for the owner-identified end covers and handholds.
 for label,target,scale in [('bonnet','-2.45,0,2.35','2.5'),('chiller','-.55,-1.63,1.04','2.3'),('ladder','-2.55,2.2,3.35','2.3')]:
  dest=OUT/'details';dest.mkdir(exist_ok=True)
  cmd=[BLENDER,'--background','--factory-startup','--python-exit-code','1','--python',str(ROOT/'tools/blender/review_render.py'),'--','--glb',str(stage/'condenser_g2.glb'),'--out',str(dest),'--label',label,'--views','iso','--finish-environment','--industry','chemistry','--ortho-scale',scale,'--target='+target,'--res','900x900']
  with host_job('condenser detail '+label),(dest/(label+'.log')).open('w') as log:subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True,cwd=ROOT)
 packet=subprocess.check_output(['python3','tools/component_briefs.py','packet','condenser_g2'],cwd=ROOT)
 for folder in (OUT,DOC):(folder/'scoped-brief.json').write_bytes(packet)
 for f in stage.glob('condenser_g2-*.json'):shutil.copy2(f,OUT/f.name)
 for name in ('preview-report.json','candidates.json'):shutil.copy2(preview/name,OUT/name)
 for name in report['tests']:shutil.copy2(preview/(name+'.log'),OUT/(name+'.log'))
 manifest={'assets':rows,'tests':report['tests'],'reviewer':'primary author, no independent agent','agent_tokens':None,'child_agents':[],'image_api_requests':0,'approval':'pending owner review; not installed','attempts':[{'path':str(f),'passed':(f/'build-report.json').exists()} for f in sorted(stage.parent.glob('v*')) if f.is_dir()]}
 for folder in (OUT,DOC):(folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 cards=[]
 for r in rows:
  id=r['id'];m=r['lods']['near'];cards.append(f'<article><h2>{r["title"]}</h2><a href="{id}/{id}-iso.png"><img src="{id}/{id}-iso.png?v={r["glb_sha256"][:12]}"></a><p>{m["triangles"]:,} triangles · {m["surfaces"]} surfaces · measured draw delta {r["runtime"]["visible_draw_call_delta"]}</p><p><a href="{id}/{id}-ne.png">Reverse view</a> · <a href="{id}/godot-sw.png">Game view</a> · <a href="{id}/godot-strategy.png">Strategy view</a> · <a href="{id}/source-and-glb.zip">Blender + GLB</a></p></article>')
 details=''.join('<article><h2>'+label.title()+'</h2><a href="details/'+label+'-iso.png"><img src="details/'+label+'-iso.png?v='+rows[-1]['glb_sha256'][:12]+'"></a></article>' for label in ['bonnet','chiller','ladder'])
 page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Condenser G1–G2 review</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;margin:32px auto;max-width:1500px;padding:0 22px}a{color:#acddbf}.row{display:flex;gap:16px;overflow-x:auto}article{flex:1;min-width:280px;background:#25382d;padding:14px}img{width:100%;display:block}h2{font-size:19px}.note{padding:16px;background:#3d422a}</style><h1>Condenser · G1 → G2</h1><p>Same 6 × 6 m footprint and west/south inlet positions. G2 adds an electric refrigeration skid and heat-rejection tower, with chemistry-green enamel and shared concrete.</p><p class="note">Appearance review, not installed. G2 needs 6.8 m headroom, electricity and new east/north outlet connections. Three articulated groups are present; thermal operation and state animation remain separate work.</p><p>Updated: straight axial nozzle necks and flanges before the bends; coolant/refrigerant crossings repaired; ladder handholds shortened to about 0.55 m above the deck.</p><p><a href="ENGINEERING.md">Engineering and contract decisions</a> · <a href="REVIEW.md">Checks and measured costs</a> · <a href="scoped-brief.json">Scoped JSON</a> · <a href="manifest.json">Provenance</a> · <a href="../compressor-cooling-finishes/">Updated compressors</a></p><div class="row">'''+''.join(cards)+'</div><h2>Connection and access details</h2><div class="row">'+details+'</div></html>'
 (OUT/'index.html').write_text(page)
 md=['# Condenser G2 review','','Appearance candidate; owner acceptance pending. Existing assets retained.','', '| Grade | Triangles near / medium / far | Surfaces near / medium / far | Visible draw delta |','|---|---|---|---|']
 for r in rows:md.append('| '+r['title']+' | '+' / '.join(str(r['lods'][l]['triangles']) for l in ['near','medium','far'])+' | '+' / '.join(str(r['lods'][l]['surfaces']) for l in ['near','medium','far'])+' | '+str(r['runtime']['visible_draw_call_delta'])+' |')
 md+=['','G2 limits: 38,000 / 22,000 / 11,000 triangles, strict (no overshoot); 16 total surfaces including port bands and articulated groups. The tiny sensing capillary and oil-return tube are omitted only at far LOD. Runtime counts are from an isolated real scene, Apple M5 Pro / Compatibility, 1600×900, 60 samples. Frame intervals include vsync and are not per-asset GPU time. No many-building cost test is claimed.','', '## Checks','']
 md+=['- '+v['summary'] for v in report['tests'].values()]
 md+=['- Authoritative brief / candidate / ladder agreement, bounds, fitting accessibility, three LOD budgets, material eligibility and paint/accent coverage passed.', '- Selected pipe routes are checked against all authored meshes at all LODs; named intentional nozzle, valve and support contacts are recorded separately. Straight axial entry is asserted at all four user-reviewed end-cover connections.', '- Fixed fan/coupling envelopes have analytical clearance checks. This is articulated geometry, not a working-animation claim.', '- Both isometric views and three detail views checked by the author. Passing numerical checks does not replace owner visual acceptance.', '- Agent token counts unavailable; no child agents or image API requests. Source/brief/kit/texture/tool-version hashes accompany the artifacts. Failed builds remain listed in the manifest.','', 'See [engineering decisions](ENGINEERING.md) for interface changes and unresolved gameplay work.','', '<table><tr>'+''.join('<td>'+r['title']+'<br><img width="450" src="http://127.0.0.1:8734/condenser-g2/'+r['id']+'/'+r['id']+'-iso.png"></td>' for r in rows)+'</tr></table>']
 (DOC/'REVIEW.md').write_text('\n'.join(md)+'\n')
 for name in ['REVIEW.md','ENGINEERING.md']:shutil.copy2(DOC/name,OUT/name)
 print(OUT/'index.html')
if __name__=='__main__':main()
