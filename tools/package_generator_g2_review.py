#!/usr/bin/env python3
"""Package the G2 finish study beside the approved G1 and unchanged higher grades."""
import argparse,hashlib,json,shutil,zipfile
from pathlib import Path
from asset_provenance import append_event,verify_sources
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'review/water-system/generator-finishes'
DOC=ROOT/'docs/asset-workflow/reviews/generator-finishes'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',type=Path,required=True);p.add_argument('--preview',type=Path,required=True);p.add_argument('--source',type=Path,required=True);a=p.parse_args()
 stage=a.stage.resolve();preview=a.preview.resolve();source=a.source.resolve();aid='generator_g2';dest=OUT/'g2'
 report=json.loads((preview/'preview-report.json').read_text());assert report['passed']
 digest=sha(stage/(aid+'.glb'));assert digest in report['installed_in_copy'].values()
 provenance=json.loads((stage/'source-manifest.json').read_text());assert not verify_sources(provenance,source)
 metrics=json.loads((stage/(aid+'_metrics.json')).read_text());runtime=json.loads((preview/'captures/runtime.json').read_text())[aid]
 gate=json.loads((stage/'production-surface-gate.json').read_text())
 events=[json.loads(x) for x in (stage/'usage.jsonl').read_text().splitlines()]
 if not any(x.get('agent_id')=='/root' for x in events):
  append_event(stage/'usage.jsonl',{'asset_id':aid,'run_id':events[0]['run_id'],'stage':'review','actor':'agent','agent_id':'/root','attempt':2,'outcome':'author appearance review passed; production surface gate unresolved','usage':None,'model':None,'effort':None,'child_agents':[],'artifacts_sha256':{aid+'.glb':digest},'notes':'Author material revision and multi-view visual review; v1 followed by v2 duplicate-coupling repair. No independent reviewer. Token counts unavailable.'})
 shutil.copy2(source/'tools/candidates/generators.json',stage/'study-family-contract.json')
 for f in stage.iterdir():
  if f.suffix in ('.blend','.glb','.json','.jsonl'):shutil.copy2(f,dest/f.name)
 for view in ('sw','ne','strategy'):shutil.copy2(preview/'captures'/(aid+'-'+view+'.png'),dest/('godot-'+view+'.png'))
 shutil.copy2(preview/'preview-report.json',dest/'preview-report.json')
 for name in report['tests']:shutil.copy2(preview/(name+'.log'),dest/(name+'.log'))
 with zipfile.ZipFile(dest/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for f in dest.iterdir():
   if f.suffix in ('.blend','.glb','.json','.jsonl'):z.write(f,f.name)
 approval=json.loads((DOC/'approval-g1.json').read_text());assert sha(OUT/'g1/electric_turbine.glb')==approval['glb_sha256']
 manifest={'asset':aid,'grade':2,'glb_sha256':digest,'blend_sha256':sha(stage/(aid+'.blend')),'source_sha256':provenance['source_sha256'],'source_project':str(source),'metrics':metrics,'runtime':runtime,'production_surface_gate':gate,'tests':report['tests'],'approval':'G2 appearance pending; G1 appearance approved; no installation','g1_approval':approval,'reviewer':'primary author; not independent','agent_tokens':None,'child_agents':[],'image_api_requests':0,'attempts':['g2-v1: initial finish pass','g2-v2: remove duplicate automatic mechanical coupling'],'later_grades':'G3/G4 baseline only; preserve G3 silhouette and layout for its upcoming finish pass'}
 for folder in (DOC,OUT):(folder/'manifest-g2.json').write_text(json.dumps(manifest,indent=2)+'\n');shutil.copy2(DOC/'approval-g1.json',OUT/'approval-g1.json') if folder==OUT else None
 titles=['G1 · Approved','G2 · Revised finishes','G3 · Existing baseline','G4 · Existing baseline']
 ids=['electric_turbine',aid,'generator_g3','generator_g4'];paths=['g1','g2','baseline/generator_g3','baseline/generator_g4']
 notes=['Approved appearance.','Shape and layout retained; clean coatings, steel, copper and pale dielectrics.','Material reconsideration next; preserve the owner-liked shape and occupied space.','Later review: curved surfaces, supports and material separation.']
 cards=[]
 for title,id,path,note in zip(titles,ids,paths,notes):cards.append(f'<article><h2>{title}</h2><a href="{path}/{id}-iso.png"><img src="{path}/{id}-iso.png?v={digest[:10]}"></a><p>{note}</p><a href="{path}/{id}-ne.png">Reverse view</a></article>')
 md=['# Generator G2 material reconsideration','','G1 appearance approved by the owner. G2 revised for review; G3/G4 remain baseline. No live installation.','','The overly dark, mottled iron and concrete-textured electrical fittings made the higher grades read as older machinery. G2 retains its twin dynamo geometry, occupied space, belt planes and 1.05 m input/output interfaces.','','- Clean power-burgundy enamel on yokes, bedplates, terminal boxes and bearing housings.','- Working steel on shafts, pulleys, adjustment rails and hardware; satin steel on magnetic cores.','- Copper conductors, black belts/cables and slate panel retained.','- New labelled PaleDielectric surface for porcelain cleats and vitreous-enamel instrument faces, without concrete maps.','- Shared FineConcrete foundation. Geometry/assembly transforms hashed unchanged by finish assignment.','- Removed the redundant kit coupling that overlapped the authored input coupling; its port marker and band remain.','','## Validation and remaining limits','','| LOD | Triangles | Surfaces |','|---|---:|---:|']
 for l in ('near','medium','far'):md.append(f'| {l} | {metrics[l]["triangles"]} | {metrics[l]["surfaces"]} |')
 md+=['',f'Visible draw-call delta: **{runtime["visible_draw_call_delta"]}**. Material study uses 15 surfaces against the unchanged **10-surface production gate**. The isolated study contract permits 18 for appearance inspection; this is not production acceptance. Material consolidation remains open.','',*['- '+v['summary'] for v in report['tests'].values()],'- Tests validate rest geometry, imports, groups and port contracts; they do not certify complete rotating-machine collision sweeps.','- Far LOD including fittings is 3,028 triangles against the legacy effective cap of 3,000; production LOD cleanup remains open.','- Existing report-only coverage rules flag paint/accent shares; the report retains those warnings without widening thresholds.','- No paid images or child agents. Author review only; token usage unavailable.','','## Grade row','','<table><tr>'+''.join(f'<td>{title}<br><img width="360" src="http://127.0.0.1:8734/generator-finishes/{path}/{id}-iso.png"></td>' for title,id,path in zip(titles,ids,paths))+'</tr></table>']
 for folder in (DOC,OUT):(folder/'G2-REVIEW.md').write_text('\n'.join(md)+'\n')
 page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Generators · G2 finishes</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;max-width:1850px;margin:30px auto;padding:0 22px}a{color:#acddbf}.row{display:flex;gap:16px;overflow-x:auto}article{flex:1;min-width:275px;background:#25382d;padding:14px}img{width:100%;display:block}h2{font-size:18px}.note{background:#45432c;padding:14px}</style><h1>Generators · G2 material reconsideration</h1><p>G1 appearance approved. G2 keeps its shape and space, with cleaner burgundy housings, working steel, copper and pale insulating surfaces. G3/G4 remain unchanged for comparison.</p><p class="note">Appearance study: 15 material surfaces against the unchanged production limit of 10. No live installation.</p><p><a href="G2-REVIEW.md">G2 findings and checks</a> · <a href="manifest-g2.json">Measured cost and provenance</a> · <a href="g2/source-and-glb.zip">G2 Blender + GLB</a> · <a href="approval-g1.json">G1 approval</a></p><div class="row">'''+''.join(cards)+f'''</div><h2>G2 before / after</h2><div class="row"><article><h2>Previous iron treatment</h2><img src="baseline/generator_g2/generator_g2-iso.png"></article><article><h2>Reconsidered finishes</h2><img src="g2/generator_g2-iso.png?v={digest[:10]}"></article></div><p><a href="g2/godot-sw.png">Game close view</a> · <a href="g2/godot-ne.png">Game reverse</a> · <a href="g2/godot-strategy.png">Game strategy view</a> · <a href="REVIEW.md">G1 build checks (historical)</a> · <a href="ENGINEERING.md">Initial engineering review</a></p></html>'''
 (OUT/'index.html').write_text(page);print(OUT/'index.html')
if __name__=='__main__':main()
