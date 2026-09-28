#!/usr/bin/env python3
"""Package reviewed compressor/cooling candidates with matching game captures and provenance."""
import argparse, hashlib, html, json, shutil, subprocess, zipfile
from pathlib import Path
from asset_job import host_job
from preview_compressor_cooling_study import VERSIONS, ROOT

STAGE=ROOT/'.asset-image/material-refresh'
OUT=ROOT.parent/'review/water-system/compressor-cooling-finishes'
DOC=ROOT/'docs/asset-workflow/reviews/compressor-cooling-finishes'
BLENDER='/Applications/Blender.app/Contents/MacOS/Blender'
NOTES={
 'compressor_g1':'G1 · TL2 — dark iron, brick and chemistry-green covers',
 'compressor_g2':'G2 · TL3 — chemistry-green housings, polished shafts and concrete',
 'compressor_g3':'G3 · TL4 — satin coolers, sheet enclosure and chemistry-green frame',
 'compressor_g4':'G4 · TL5 — stainless circuits and chemistry-green gearbox',
 'condenser':'Condenser — satin process tube, brighter coolant fittings',
 'coolant_valve':'Coolant tank — matte coated shell and dark supports'}

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--render',action='store_true');p.add_argument('--preview',default=str(STAGE/'preview-compressor-cooling-v2'));a=p.parse_args()
 preview=Path(a.preview);report=json.loads((preview/'preview-report.json').read_text())
 assert report['passed'],'Game preview must pass its declared study thresholds'
 runtime=json.loads((preview/'captures/runtime.json').read_text())
 family=json.loads((ROOT/'tools/candidates/compressors.json').read_text())
 specs={r['id']:r for r in family['candidates']}
 catalogue={r['id']:r for r in json.loads((ROOT/'data/catalog/buildings.json').read_text())}
 OUT.mkdir(parents=True,exist_ok=True);DOC.mkdir(parents=True,exist_ok=True)
 rows=[]
 for id,version in VERSIONS.items():
  stage=STAGE/f'{id}-v{version}';dest=OUT/id;dest.mkdir(exist_ok=True)
  glb=stage/(id+'.glb');metrics=json.loads((stage/(id+'_metrics.json')).read_text())
  expected=digest(glb)
  assert any(Path(name).name==id+'.glb' and h==expected for name,h in report['installed_in_copy'].items()),'Stale capture: '+id
  compressor=id.startswith('compressor');industry='chemistry'
  scale,target=(12,'0,0,2') if compressor else (10,'0,0,1.5')
  stamp={'glb_sha256':expected,'industry':industry,'camera':[scale,target],'renderer_sha256':digest(ROOT/'tools/blender/review_render.py')}
  if a.render:
   with host_job('compressor/cooling review '+id),(stage/'finish-render.log').open('w') as log:
    subprocess.run([BLENDER,'--background','--factory-startup','--python-exit-code','1','--python',str(ROOT/'tools/blender/review_render.py'),'--','--glb',str(glb),'--out',str(dest),'--views','iso,ne','--finish-environment','--industry',industry,'--ortho-scale',str(scale),'--target',target,'--res','1000x1000'],stdout=log,stderr=subprocess.STDOUT,check=True,cwd=ROOT)
   (dest/'render-source.json').write_text(json.dumps(stamp,indent=2)+'\n')
  else:assert json.loads((dest/'render-source.json').read_text())==stamp,'Fresh renders required'
  spec=specs[id] if compressor else catalogue[id]
  scoped={'source':'tools/candidates/compressors.json' if compressor else 'data/catalog/buildings.json','spec':spec}
  (dest/'scoped-contract.json').write_text(json.dumps(scoped,indent=2)+'\n')
  gate=report['production_surface_gates'].get(id,{'passed':True,'production_surface_limit':None})
  r={'id':id,'stage':str(stage),'sha256':{ext:digest(stage/(id+ext)) for ext in ('.glb','.blend')},
     'lods':{l:metrics[l] for l in ('near','medium','far')},'runtime':runtime[id],'production_surface_gate':gate,
     'source_sha256':metrics['provenance']['source_sha256'],'render':stamp,'approval':'owner appearance review pending; staged',
     'attempts':[{'path':str(x),'passed':(x/'build-report.json').is_file()} for x in sorted(STAGE.glob(id+'-v*'))]}
  rows.append(r)
  for suffix in ('_metrics.json','-surfaces-near.json','-surfaces-medium.json','-surfaces-far.json'):
   shutil.copy2(stage/(id+suffix),dest/(id+suffix))
  for name in ('source-manifest.json','build-report.json','usage.jsonl','build.log'):shutil.copy2(stage/name,dest/name)
  for view in ('sw','ne','strategy'):shutil.copy2(preview/'captures'/(id+'-'+view+'.png'),dest/('godot-'+view+'.png'))
  with zipfile.ZipFile(dest/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as archive:
   for suffix in ('.blend','.glb','_metrics.json','-surfaces-near.json','-surfaces-medium.json','-surfaces-far.json'):
    archive.write(stage/(id+suffix),id+suffix)
   for name in ('source-manifest.json','build-report.json','usage.jsonl'):archive.write(stage/name,name)
   archive.write(dest/'scoped-contract.json','scoped-contract.json')
 for name in ('preview-report.json','candidates.json'):shutil.copy2(preview/name,OUT/name)
 shutil.copy2(preview/'captures/runtime.json',OUT/'runtime.json')
 for name in report['tests']:shutil.copy2(preview/(name+'.log'),OUT/(name+'.log'))
 manifest={'scope':'Six staged finish candidates; no live installation. G2/G3 use an isolated 14-surface study allowance against the unchanged 10-surface production limit.',
           'assets':rows,'game_preview':str(preview),'reviewer':'primary author; not independent','agent_tokens':None,'child_agents':[],
           'image_api_requests':0,'new_texture_sets':[],'tests':report['tests']}
 for folder in (DOC,OUT):(folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 sections=[]
 for title,ids in [('Compressors G1–G4',list(VERSIONS)[:4]),('Existing cooling utilities',list(VERSIONS)[4:])]:
  cards=[]
  for id in ids:
   r=next(x for x in rows if x['id']==id);m=r['lods']['near'];gate=r['production_surface_gate'];extra=f' · <strong>{m["surfaces"]} / 10 surface study</strong>' if not gate['passed'] else ''
   cards.append(f'<article><h3>{html.escape(NOTES[id])}</h3><a href="{id}/{id}-iso.png"><img src="{id}/{id}-iso.png?v={r["sha256"][".glb"][:12]}" alt="{html.escape(NOTES[id])}"></a><p>{m["triangles"]:,} near triangles · {m["surfaces"]} surfaces{extra}</p><p><a href="{id}/{id}-ne.png">Reverse</a> · <a href="{id}/godot-sw.png">In game</a> · <a href="{id}/godot-strategy.png">Strategy scale</a></p><p><a href="{id}/{id}-surfaces-near.json">Material roles</a> · <a href="{id}/scoped-contract.json">Contract</a> · <a href="{id}/source-and-glb.zip">Blender + GLB</a></p></article>')
  sections.append('<h2>'+title+'</h2><div class="row">'+''.join(cards)+'</div>')
 page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Compressor and condenser finishes</title><style>body{background:#18221f;color:#e0e6df;font:16px/1.55 system-ui;max-width:1900px;margin:32px auto;padding:0 24px}a{color:#adddc3}.row{display:flex;gap:14px;overflow-x:auto}article{flex:1;min-width:285px;background:#28352e;padding:14px}img{width:100%;display:block}h3{font-size:16px;min-height:50px}article p{font-size:14px}.notice{padding:16px;background:#423d28}p{max-width:1250px}</style><h1>Compressors and cooling utilities</h1><p>Shared material roles, cleaner later machinery, retained early dark iron. Each row uses consistent isometric camera, lighting and scale. Click an image for full resolution.</p><p class="notice">Staged for appearance review. G2/G3 category paint and finish separation are material studies; see measured surface limits below. Condenser curves and support contact are corrected. The condenser still needs a functional drainage, heat-transfer and coolant-circulation design before working recipes.</p><p><a href="ENGINEERING.md">Engineering decisions and sources</a> · <a href="REVIEW.md">Checks, costs and remaining limits</a> · <a href="manifest.json">Provenance and attempts</a> · <a href="preview-report.json">Game checks</a></p>'''+''.join(sections)+'</html>'
 (OUT/'index.html').write_text(page)
 md=['# Compressor and condenser material review','','Six candidates staged for appearance review. Existing game assets are preserved. Compressors G2/G3 remain outside its production surface budget; the preview explicitly uses a study allowance.','', '| Asset | Near / medium / far triangles | Surfaces (same order) | Visible draw-call delta |','|---|---:|---:|---:|']
 for r in rows:
  md.append('| '+r['id']+' | '+' / '.join(str(r['lods'][l]['triangles']) for l in ('near','medium','far'))+' | '+' / '.join(str(r['lods'][l]['surfaces']) for l in ('near','medium','far'))+' | '+str(r['runtime']['visible_draw_call_delta'])+' |')
 md+=['','Compressor surface counts exclude the shared port band under the existing contract; draw-call deltas include the real render passes. Measured on Apple M5 Pro, Godot Compatibility renderer, 1600×900, 60 samples. Scene p95 frame intervals were 6.9–9.0 ms with vsync; these are whole-scene intervals, not per-asset GPU timings or a many-building stress test.','',
 '## Validation','']
 md += ['- '+v['summary'] for v in report['tests'].values()]
 md += ['- Offline launcher/provenance tests: 10 passed.','- Blender finish guards passed for changed-face UVs/weathering, semantic colours, shared meshes and idempotence.',
 '- Blender source reopen, colour coverage, analytical compressor checks, and front/reverse visual review completed. Geometry does not establish working compressor animation.',
 '- Godot captures are hash-matched to every downloadable GLB. Source manifests include builders, shared helpers, textures, external kit and Blender version/hash. Legacy cooling builder dependency tracking was added in this pass.','',
 '## Explicit limits and changes','',
 '- G2/G3 retain a production limit of 10 surfaces; their isolated build/review contracts allow 14. Measured counts are in the table above. A production decision or material consolidation remains required.',
 '- Condenser triangles increase from 14,724 / 6,778 / 2,752 to 16,344 / 8,708 / 3,488. Scoped condenser caps are now 20,000 / 10,000 / 5,000 for non-intersecting coolant sampling and smoother tubing. The user authorised triangle growth for shape/detail; the coolant tank retains its old caps.',
 '- Legibility is still report-only: G1–G3 have low ground-luminance separation; several grades are close in mean colour. Inspect the linked strategy views; passing functional checks is not visual acceptance.',
 '- Condenser/tank remain ungraded prototype utilities. Thermal bonding, condensate drainage and coolant circulation are unresolved, as detailed in [ENGINEERING.md](ENGINEERING.md).',
 '- No independent reviewer or child agent ran. Agent token counts are unavailable, not zero. Tool usage and failed repair attempts remain in the artifact ledgers. No image API requests or new texture sets.',
 '', '## Review rows','', '<table><tr>'+''.join('<td>'+id+'<br><img width="300" src="http://127.0.0.1:8734/compressor-cooling-finishes/'+id+'/'+id+'-iso.png"></td>' for id in list(VERSIONS)[:4])+'</tr></table>','',
 '<table><tr>'+''.join('<td>'+id+'<br><img width="400" src="http://127.0.0.1:8734/compressor-cooling-finishes/'+id+'/'+id+'-iso.png"></td>' for id in list(VERSIONS)[4:])+'</tr></table>']
 (DOC/'REVIEW.md').write_text('\n'.join(md)+'\n')
 for name in ('REVIEW.md','ENGINEERING.md'):shutil.copy2(DOC/name,OUT/name)
 print(OUT/'index.html')
if __name__=='__main__':main()
