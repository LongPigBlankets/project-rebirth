#!/usr/bin/env python3
"""Hash-matched condenser grade row, detail renders and downloadable source packet."""
import argparse,hashlib,json,re,shutil,subprocess,zipfile
from pathlib import Path
from asset_job import host_job
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'review/water-system/condenser-g3'
DOC=ROOT/'docs/asset-workflow/reviews/condenser-g3'
BLENDER='/Applications/Blender.app/Contents/MacOS/Blender'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--preview',required=True);a=p.parse_args()
 stage=Path(a.stage).resolve();preview=Path(a.preview).resolve();report=json.loads((preview/'preview-report.json').read_text());assert report['passed']
 runtime=json.loads((preview/'captures/runtime.json').read_text());OUT.mkdir(parents=True,exist_ok=True);rows=[]
 for id,folder,title in [('condenser',ROOT/'.asset-image/material-refresh/condenser-v1','G1 · Passive condenser'),('condenser_g2',ROOT/'.asset-image/condenser-g2/v11','G2 · Electric condenser'),('condenser_g3',stage,'G3 · Cryogenic condenser')]:
  dest=OUT/id;dest.mkdir(exist_ok=True);glb=folder/(id+'.glb');sha=digest(glb)
  assert any(Path(k).name==id+'.glb' and v==sha for k,v in report['installed_in_copy'].items()),'Capture mismatch'
  cmd=[BLENDER,'--background','--factory-startup','--python-exit-code','1','--python',str(ROOT/'tools/blender/review_render.py'),'--','--glb',str(glb),'--out',str(dest),'--views','iso,ne','--finish-environment','--industry','chemistry','--ortho-scale','12','--target=0,0,3','--res','1200x1200']
  cached=OUT.parent/'condenser-g2'/id
  stamp=cached/'render-source.json'
  reusable=stamp.exists() and json.loads(stamp.read_text())=={'glb_sha256':sha,'renderer_sha256':digest(ROOT/'tools/blender/review_render.py'),'industry':'chemistry','scale':12,'target':[0,0,3]}
  if reusable:
   for view in ['iso','ne']:shutil.copy2(cached/(id+'-'+view+'.png'),dest/(id+'-'+view+'.png'))
  else:
   with host_job('condenser grade review'),(dest/'render.log').open('w') as log:subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True,cwd=ROOT)
  for view in ['sw','ne','strategy']:shutil.copy2(preview/'captures'/(id+'-'+view+'.png'),dest/('godot-'+view+'.png'))
  m=json.loads((folder/(id+'_metrics.json')).read_text());rows.append({'id':id,'title':title,'glb_sha256':sha,'blend_sha256':digest(folder/(id+'.blend')),'lods':{l:m[l] for l in ['near','medium','far']},'runtime':runtime[id],'source_sha256':m['provenance']['source_sha256']})
  for name in [id+'.glb',id+'.blend',id+'_metrics.json','source-manifest.json','usage.jsonl','build-report.json']:
   if (folder/name).exists():shutil.copy2(folder/name,dest/name)
  with zipfile.ZipFile(dest/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as archive:
   for f in folder.iterdir():
    if f.name.endswith(('.glb','.blend','.json','.jsonl')):archive.write(f,f.name)
  (dest/'render-source.json').write_text(json.dumps({'glb_sha256':sha,'renderer_sha256':digest(ROOT/'tools/blender/review_render.py'),'industry':'chemistry','scale':12,'target':[0,0,3]},indent=2)+'\n')
 # Upper transfer bridge, accessible service package and rear refrigeration details.
 for label,target,scale in [('transfer','.3,.55,4.8','4.8'),('service','0,-1.5,1.55','5.8'),('refrigeration','.25,2.03,1.75','5.2')]:
  dest=OUT/'details';dest.mkdir(exist_ok=True)
  cmd=[BLENDER,'--background','--factory-startup','--python-exit-code','1','--python',str(ROOT/'tools/blender/review_render.py'),'--','--glb',str(stage/'condenser_g3.glb'),'--out',str(dest),'--label',label,'--views','iso','--iso-direction',('ne' if label=='refrigeration' else 'sw'),'--finish-environment','--industry','chemistry','--ortho-scale',scale,'--target='+target,'--res','900x900']
  with host_job('condenser detail '+label),(dest/(label+'.log')).open('w') as log:subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True,cwd=ROOT)
 packet=subprocess.check_output(['python3','tools/component_briefs.py','packet','condenser_g3'],cwd=ROOT)
 for folder in (OUT,DOC):(folder/'scoped-brief.json').write_bytes(packet)
 for f in stage.glob('condenser_g3-*.json'):shutil.copy2(f,OUT/f.name)
 for name in ('preview-report.json','candidates.json'):shutil.copy2(preview/name,OUT/name)
 for name in report['tests']:shutil.copy2(preview/(name+'.log'),OUT/(name+'.log'))
 manifest={'assets':rows,'tests':report['tests'],'reviewer':'primary author, no independent agent','agent_tokens':None,'child_agents':[],'image_api_requests':0,'approval':'pending owner review; not installed','attempts':[{'path':str(f),'passed':(f/'build-report.json').exists()} for f in sorted(stage.parent.glob('v*')) if f.is_dir()]}
 for folder in (OUT,DOC):(folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 cards=[]
 for r in rows:
  id=r['id'];m=r['lods']['near'];cards.append(f'<article><h2>{r["title"]}</h2><a href="{id}/{id}-iso.png"><img src="{id}/{id}-iso.png?v={r["glb_sha256"][:12]}"></a><p>{m["triangles"]:,} triangles · {m["surfaces"]} surfaces · measured draw delta {r["runtime"]["visible_draw_call_delta"]}</p><p><a href="{id}/{id}-ne.png">Reverse view</a> · <a href="{id}/godot-sw.png">Game view</a> · <a href="{id}/godot-strategy.png">Strategy view</a> · <a href="{id}/source-and-glb.zip">Blender + GLB</a></p></article>')
 details=''
 for label in ['transfer','service','refrigeration']:
  filename=label+'-iso.png'
  details+='<article><h2>'+label.title()+'</h2><a href="details/'+filename+'"><img src="details/'+filename+'?v='+rows[-1]['glb_sha256'][:12]+'"></a></article>'

 page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Condenser G1–G3 review</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;margin:32px auto;max-width:1700px;padding:0 22px}a{color:#acddbf}.row{display:flex;gap:16px;overflow-x:auto}article{flex:1;min-width:290px;background:#25382d;padding:14px}img{width:100%;display:block}h2{font-size:19px}.note{padding:16px;background:#3d422a}</style><h1>Condenser · G1 → G2 → G3</h1><p>Terminal G3 / TL5: sealed vacuum cold box, phase separator and automatic refrigeration package. G2\'s 6 × 6 m footprint, 6.8 m headroom and all five external interfaces are retained.</p><p class="note">G3 appearance review — not installed. Cryogenic recipes, purified-feed interlocks and thermal operation remain separate work. Enclosed machinery is static exterior geometry.</p><p>Revised G3: 2.2 m main cold box and 1.3 m separator, both extending almost to the full height envelope. Same camera, lighting and scale across the ladder. Satin jackets, polished fittings, dark alloy machinery, chemistry-green enamel and shared concrete.</p><p><a href="ENGINEERING.md">Engineering and contracts</a> · <a href="REVIEW.md">Checks and measured cost</a> · <a href="scoped-brief.json">Authoritative scoped JSON</a> · <a href="manifest.json">Provenance and attempts</a></p><div class="row">'+''.join(cards)+'</div><h2>Component details</h2><div class="row">'+details+'</div></html>'
 if (OUT/'previous-g3-v7.png').exists():
  page=page.replace('</html>','<h2>G3 before / revised — identical scale</h2><div class="row"><article><h2>Previous G3</h2><img src="previous-g3-v7.png"></article><article><h2>Revised G3</h2><img src="condenser_g3/condenser_g3-iso.png?v='+rows[-1]['glb_sha256'][:12]+'"></article></div></html>')
 (OUT/'index.html').write_text(page)
 md=['# Condenser G3 review','','Terminal appearance candidate; G3 owner acceptance pending. G2 accepted and preserved. No live asset replacement.','', '| Grade | Triangles near / medium / far | Surfaces near / medium / far | Visible draw delta |','|---|---|---|---|']
 for r in rows:md.append('| '+r['title']+' | '+' / '.join(str(r['lods'][l]['triangles']) for l in ['near','medium','far'])+' | '+' / '.join(str(r['lods'][l]['surfaces']) for l in ['near','medium','far'])+' | '+str(r['runtime']['visible_draw_call_delta'])+' |')
 assert rows[-1]['runtime']['visible_draw_call_delta'] <= 70, 'G3 runtime draw limit exceeded'
 md+=['','G3 strict limits: 44,000 / 24,000 / 11,000 triangles, 14 total surfaces, visible draw delta ≤70. Measured in an isolated real scene, Apple M5 Pro / Compatibility, 1600×900, 60 samples. Frame intervals include vsync and are not asset GPU time. No many-building cost test is claimed.','', '## Checks','']
 md+=['- '+v['summary'] for v in report['tests'].values()]
 md+=['- G2/G3 port, footprint and height contracts are asserted identical. Builder checks bounds, fittings, three LOD budgets, material eligibility and paint/accent coverage.', '- Selected pipe routes pass all-mesh intersection checks at every LOD, with named intended joints. Elbows retain a positive inside radius; the separator drain uses an actual skirt opening.', '- Isometric and reverse views, component details and game captures reviewed by the author. Static sealed machinery; no animation or thermal-operation claim.', '- No independent reviewer or child agent; token counts are unavailable, not zero. No image API requests. Source/brief/kit/texture/tool-version hashes accompany artifacts; failed attempts remain recorded.', '', 'See [engineering decisions](ENGINEERING.md) for process boundaries and primary references.','', '<table><tr>'+''.join('<td>'+r['title']+'<br><img width="450" src="http://127.0.0.1:8734/condenser-g3/'+r['id']+'/'+r['id']+'-iso.png"></td>' for r in rows)+'</tr></table>']
 md+=['','## Measured silhouette and remaining warnings','']
 for name in ['legibility_test','ladder_test']:
  for line in (preview/(name+'.log')).read_text().splitlines():
   if line.startswith('WARNING:') or 'silhouettes differ' in line or (line.startswith('LEGIBILITY condenser_') and ('strategy:' in line)):
    md.append('- '+line.removeprefix('WARNING: '))
 md+=['','G3 now records bounds for its named vessel assemblies. The G2 baseline and accent-count comparison remain incomplete, so this is not a fully measured hero-growth claim. Visual judgement remains part of acceptance.']
 (DOC/'REVIEW.md').write_text('\n'.join(md)+'\n')
 for name in ['REVIEW.md','ENGINEERING.md']:shutil.copy2(DOC/name,OUT/name)
 print(OUT/'index.html')
if __name__=='__main__':main()
