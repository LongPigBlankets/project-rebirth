#!/usr/bin/env python3
"""G1 generator finish review with clearly labelled untouched G2–G4 assessment views."""
import argparse,hashlib,json,shutil,subprocess,zipfile
from pathlib import Path
from asset_job import host_job
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'review/water-system/generator-finishes'
DOC=ROOT/'docs/asset-workflow/reviews/generator-finishes'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',type=Path,required=True);p.add_argument('--preview',type=Path,required=True);a=p.parse_args()
 stage=a.stage.resolve();preview=a.preview.resolve();r=json.loads((preview/'preview-report.json').read_text());assert r['passed']
 aid='electric_turbine';glb=stage/(aid+'.glb');digest=sha(glb)
 assert any(Path(k).name==glb.name and v==digest for k,v in r['installed_in_copy'].items())
 dest=OUT/'g1';dest.mkdir(parents=True,exist_ok=True)
 stamp={'glb':digest,'renderer':sha(ROOT/'tools/blender/review_render.py')}
 if not (dest/'render-source.json').exists() or json.loads((dest/'render-source.json').read_text())!=stamp:
  jobs=[(glb,dest,'electric_turbine','iso,ne','11','0,0,2'),(glb,dest/'detail','assembled','iso','6.8','0,0,1.1'),(stage/'generator_exploded_review.glb',dest/'detail','exploded','iso','6.8','0,0,1.1')]
  for source,out,label,views,scale,target in jobs:
   out.mkdir(exist_ok=True)
   cmd=['/Applications/Blender.app/Contents/MacOS/Blender','--background','--factory-startup','--python-exit-code','1','--python',str(ROOT/'tools/blender/review_render.py'),'--','--glb',str(source),'--out',str(out),'--label',label,'--views',views,'--finish-environment','--industry','power','--ortho-scale',scale,'--target='+target,'--res','1100x1100']
   with host_job('generator G1 review'),(out/(label+'.log')).open('w') as log:subprocess.run(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
  (dest/'render-source.json').write_text(json.dumps(stamp,indent=2)+'\n')
 for view in ('sw','ne','strategy'):shutil.copy2(preview/'captures'/(aid+'-'+view+'.png'),dest/('godot-'+view+'.png'))
 for f in stage.iterdir():
  if f.suffix in ('.blend','.glb','.json','.jsonl'):shutil.copy2(f,dest/f.name)
 with zipfile.ZipFile(dest/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for f in dest.iterdir():
   if f.suffix in ('.blend','.glb','.json','.jsonl'):z.write(f,f.name)
 for name in r['tests']:shutil.copy2(preview/(name+'.log'),OUT/(name+'.log'))
 shutil.copy2(preview/'preview-report.json',OUT/'preview-report.json')
 metrics=json.loads((stage/(aid+'_metrics.json')).read_text());runtime=json.loads((preview/'captures/runtime.json').read_text())[aid]
 assert metrics['near']['surfaces']<=11 and metrics['near']['triangles']<=8500
 assert runtime['visible_draw_call_delta']<=60
 manifest={'asset':aid,'grade':1,'glb_sha256':digest,'blend_sha256':sha(stage/(aid+'.blend')),'metrics':metrics,'runtime':runtime,'tests':r['tests'],'stage':str(stage),'approval':'pending owner appearance review; not installed','reviewer':'primary author','agent_tokens':None,'child_agents':[],'image_api_requests':0,'later_grades':'Baseline assessment only; no G2–G4 mutations'}
 manifest['baseline_artifacts']={k:{'path':v,'sha256':sha(Path(v))} for k,v in json.loads((OUT/'baseline-paths.json').read_text()).items()}
 manifest['scoped_contract_sha256']=sha(stage/'scoped-contract.json')
 for folder in (OUT,DOC):(folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 titles=['G1 · Revised magnetic generator','G2 · Existing twin dynamo','G3 · Existing AC alternator','G4 · Existing turbogenerator']
 ids=['electric_turbine','generator_g2','generator_g3','generator_g4'];cards=[]
 descriptions=['Shared concrete, dark iron and working steel; supported electrical dock. Ready for review.','Keep the mechanical layout; separate casting, working metal and insulating components.','Strengthen the machine silhouette and review repeated cabinet blocks.','Smooth casing curves; review supports, cooler piping and finish separation.']
 for i,(id,title,desc) in enumerate(zip(ids,titles,descriptions)):
  path='g1' if i==0 else 'baseline/'+id
  cards.append(f'<article><h2>{title}</h2><a href="{path}/{id}-iso.png"><img src="{path}/{id}-iso.png?v={digest[:10]}"></a><p>{desc}</p><a href="{path}/{id}-ne.png">Reverse view</a></article>')
 page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Generator ladder review · G1 finishes</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;max-width:1850px;margin:30px auto;padding:0 22px}a{color:#acddbf}.row{display:flex;gap:16px;overflow-x:auto}article{flex:1;min-width:275px;background:#25382d;padding:14px}img{width:100%;display:block}h2{font-size:18px}.note{background:#45432c;padding:14px}</style><h1>Generators · engineering review and G1 finishes</h1><p class="note">G1 revised for review. G2–G4 are untouched baseline assets, shown here to assess the next work. No live installation.</p><p>Identical camera, scale and lighting across the grade row. G1 already has a corrected dual-rotor/fixed-stator mechanism; higher grades need individual review, especially G3's cabinet-heavy layout and G4's faceted surfaces.</p><p><a href="ENGINEERING.md">Engineering findings and references</a> · <a href="REVIEW.md">Checks and measured cost</a> · <a href="manifest.json">Provenance</a> · <a href="g1/source-and-glb.zip">G1 Blender + GLB</a></p><div class="row">'''+''.join(cards)+'''</div><h2>G1 before / after</h2><div class="row"><article><h2>Previous materials</h2><img src="baseline/electric_turbine/electric_turbine-iso.png"></article><article><h2>Shared finishes + grounded dock</h2><img src="g1/electric_turbine-iso.png"></article></div><h2>G1 details</h2><div class="row"><article><h2>Assembled</h2><img src="g1/detail/assembled-iso.png"></article><article><h2>Exploded inspection only</h2><img src="g1/detail/exploded-iso.png"><p>Removed guard, displaced magnet discs and exposed coils for inspection. This is not the gameplay model.</p></article></div><p><a href="g1/godot-sw.png">Game close view</a> · <a href="g1/godot-strategy.png">Game strategy view</a></p></html>'''
 (OUT/'index.html').write_text(page)
 md=['# Generator G1 finish review','','G1 revised; G2–G4 baseline engineering review only. Owner appearance acceptance pending; no installation.','', '| LOD | Triangles | Surfaces |','|---|---:|---:|']
 for lod in ('near','medium','far'):md.append(f'| {lod} | {metrics[lod]["triangles"]} | {metrics[lod]["surfaces"]} |')
 md+=['',f'Measured visible draw-call delta: **{runtime["visible_draw_call_delta"]}**. Review caps: 8,500 near triangles, 11 near surfaces and draw delta ≤60. Old near mesh: 7,840 triangles / 11 surfaces. Support geometry adds 112 near triangles without adding a material surface.', '', '## Validation','']+['- '+v['summary'] for v in r['tests'].values()]
 md+=['- Blender verifies actual rotor/stator clearances, 24 alternating magnets and the fixed-frame structure before export.','- Scoped finish assignment hashes geometry before/after; concrete, iron and working metal get shared maps. Early paint, copper, dielectrics and magnets retain their roles.','- G1 game test covers direct shaft phase, fixed stator, ports and power-chain save/load; it is not a validated physical generator rating or exhaustive collision certification.','- Author visual review includes isometric/reverse Blender views, an exploded inspection copy and a Godot strategy capture.','- Measured single-asset scene cost; frame intervals include presentation overhead, not per-asset GPU time.','- Source/kit/texture/tool hashes and usage ledger included. Token counts are unavailable; no independent reviewer or image API request.','','See [engineering findings](ENGINEERING.md) for the grade-by-grade assessment.','','<table><tr>'+''.join('<td>'+t+'<br><img width="360" src="http://127.0.0.1:8734/generator-finishes/'+('g1' if i==0 else 'baseline/'+ids[i])+'/'+ids[i]+'-iso.png"></td>' for i,t in enumerate(titles))+'</tr></table>']
 (DOC/'REVIEW.md').write_text('\n'.join(md)+'\n')
 for name in ('ENGINEERING.md','REVIEW.md'):shutil.copy2(DOC/name,OUT/name)
 shutil.copy2(ROOT/'docs/generator-engineering-review.md',OUT/'prior-engineering-review.md')
 engineering=OUT/'ENGINEERING.md'
 engineering.write_text(engineering.read_text().replace('../../../generator-engineering-review.md','prior-engineering-review.md'))
 print(OUT/'index.html')
if __name__=='__main__':main()
