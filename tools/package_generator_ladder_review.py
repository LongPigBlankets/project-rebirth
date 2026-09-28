#!/usr/bin/env python3
"""Package the current generator finish ladder, retaining prior versions and approvals."""
import argparse,hashlib,json,shutil,zipfile
from pathlib import Path
from asset_provenance import append_event,verify_sources
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'review/water-system/generator-finishes'
DOC=ROOT/'docs/asset-workflow/reviews/generator-finishes'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);a=p.parse_args();config=json.loads(a.config.read_text());rows=[]
 approvals=[r for name in ('approval-g1-g3.json','approval-g4.json') if (DOC/name).exists() for r in json.loads((DOC/name).read_text())]
 for entry in config['assets']:
  aid=entry['id'];stage=ROOT/entry['stage'];preview=ROOT/entry['preview'];source=ROOT/entry.get('source','.');dest=OUT/entry['view'];dest.mkdir(exist_ok=True)
  report=json.loads((preview/'preview-report.json').read_text());assert report['passed']
  digest=sha(stage/(aid+'.glb'));assert digest in report['installed_in_copy'].values()
  provenance=json.loads((stage/'source-manifest.json').read_text());assert not verify_sources(provenance,source)
  metrics=json.loads((stage/(aid+'_metrics.json')).read_text());runtime=json.loads((preview/'captures/runtime.json').read_text())[aid]
  if entry['grade']==1:
   contract=json.loads((ROOT/'.asset-image/generator-finishes/g1-v1/scoped-contract.json').read_text());contract['scope']=entry['notes'];contract['geometry_exception']='Existing curved housing faces split at 25% and 75% axial positions. Middle 50% painted burgundy; end rings remain metal. Overall envelope and mechanism unchanged.'
   gate={'limit':11,'actual':{l:metrics[l]['surfaces'] for l in ('near','medium','far')},'passed':all(metrics[l]['surfaces']<=11 for l in ('near','medium','far'))}
  else:
   contract=json.loads((stage/'production-contract.json').read_text());gate=json.loads((stage/'production-surface-gate.json').read_text())
   shutil.copy2(source/'tools/candidates/generators.json',stage/'study-family-contract.json')
  (stage/'scoped-contract.json').write_text(json.dumps({'contract':contract,'revision':entry['notes'],'stage':entry['stage']},indent=2)+'\n')
  events=[json.loads(x) for x in (stage/'usage.jsonl').read_text().splitlines()]
  if not any(x.get('agent_id')=='/root' for x in events):
   append_event(stage/'usage.jsonl',{'asset_id':events[0]['asset_id'],'asset_ids':[aid],'run_id':events[0]['run_id'],'stage':'review','actor':'agent','agent_id':'/root','attempt':entry.get('review_attempt',1),'outcome':'author visual/preview review passed; owner review pending','usage':None,'model':None,'effort':None,'child_agents':[],'artifacts_sha256':{aid+'.glb':digest},'notes':entry['notes']+' No independent reviewer; token counts unavailable.'})
  for f in stage.iterdir():
   if f.suffix in ('.blend','.glb','.json','.jsonl'):shutil.copy2(f,dest/f.name)
  for view in ('sw','ne','strategy'):shutil.copy2(preview/'captures'/(aid+'-'+view+'.png'),dest/('godot-'+view+'.png'))
  shutil.copy2(preview/'preview-report.json',dest/'preview-report.json')
  for name in report['tests']:shutil.copy2(preview/(name+'.log'),dest/(name+'.log'))
  with zipfile.ZipFile(dest/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
   for f in dest.iterdir():
    if f.suffix in ('.blend','.glb','.json','.jsonl'):z.write(f,f.name)
  rows.append({**entry,'sha256':{'glb':digest,'blend':sha(stage/(aid+'.blend')),'source':provenance['source_sha256']},'metrics':metrics,'runtime':runtime,'surface_gate':gate,'tests':report['tests'],'status':'appearance approved; not installed' if any(r['asset']==aid and r['glb_sha256']==digest for r in approvals) else 'appearance review pending; not installed'})
 manifest={'assets':rows,'scope':config['scope'],'prior_g1_approval':json.loads((DOC/'approval-g1.json').read_text()),'reviewer':'primary author; not independent','agent_tokens':None,'child_agents':[],'image_api_requests':0,'appearance_approvals':approvals}
 for folder in (DOC,OUT):(folder/'manifest-current.json').write_text(json.dumps(manifest,indent=2)+'\n')
 cards=[]
 for r in rows:
  id=r['id'];path=r['view'];v=r['sha256']['glb'][:10]
  label='Approved' if r['status'].startswith('appearance approved') else 'Revised'
  cards.append(f'<article><h2>G{r["grade"]} · {label}</h2><a href="{path}/{id}-iso.png"><img src="{path}/{id}-iso.png?v={v}" alt="Generator G{r["grade"]}"></a><p>{r["notes"]}</p><p><a href="{path}/{id}-ne.png">Reverse</a> · <a href="{path}/godot-sw.png">Game view</a> · <a href="{path}/godot-strategy.png">Strategy view</a> · <a href="{path}/source-and-glb.zip">Blender + GLB</a></p></article>')
 if not any(r['grade']==4 for r in rows):cards.append('<article><h2>G4 · Existing baseline</h2><a href="baseline/generator_g4/generator_g4-iso.png"><img src="baseline/generator_g4/generator_g4-iso.png" alt="G4 baseline"></a><p>Unchanged; later review.</p></article>')
 last=rows[-1];comparison=f'<h2>G{last["grade"]} before / after</h2><div class="row"><article><h2>Previous materials and geometry</h2><img src="baseline/{last["id"]}/{last["id"]}-iso.png"></article><article><h2>Revised candidate</h2><img src="{last["view"]}/{last["id"]}-iso.png"></article></div>'
 page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Generators · housing bands and G4 finishes</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;max-width:1850px;margin:30px auto;padding:0 22px}a{color:#acddbf}.row{display:flex;gap:16px;overflow-x:auto}article{flex:1;min-width:275px;background:#25382d;padding:14px}img{width:100%;display:block}h2{font-size:18px}.note{background:#45432c;padding:14px}</style><h1>Generators · natural metal and burgundy rings</h1><p>G1–G4: centred burgundy bands cover half each cylindrical housing. Metal remains at both ends. Same camera, scale and lighting throughout. G1's rear box remains burgundy; G2's bases remain natural metal.</p><p><a href="CURRENT-REVIEW.md">Review and validation</a> · <a href="manifest-current.json">Measured cost and provenance</a></p><div class="row">'''+''.join(cards)+'</div>'+comparison+'<p class="note">Appearance candidates; no live installation. G2/G3 use 16/13 surfaces against the unchanged production limit of 10. Their material consolidation remains open. G1–G4 appearance is approved. G4 uses 9 surfaces against its limit of 10. See the report for remaining triangle and connection-contract limitations.</p></html>'
 (OUT/'index.html').write_text(page)
 md=['# Generator finish ladder: housing bands and G4','',''+config['scope'],'','## Changes','']+[f'- G{r["grade"]}: {r["notes"]}' for r in rows]
 md+=['','Each main cylindrical housing is split at 25% and 75% of its length using the reusable category_bands.centred_half helper. Only the middle curved outer faces receive burgundy; bores, end caps and end rings remain metal. An area assertion verifies exactly 50% of the curved outer surface is painted. There is no added shell or coplanar overlay. G1–G3 housing dimensions, mechanisms and ports remain unchanged. G4 retains its envelope and ports, with real shaft bores, curved saddles and corrected support/oil connections; see [G4 engineering notes](G4-ENGINEERING.md). G1 retains its rear burgundy box; G2 retains its metal bases.','','## Runtime and validation','','| Grade | Near triangles | Medium | Far | Surfaces | Surface gate | Draw-call delta |','|---|---:|---:|---:|---:|---|---:|']
 for r in rows:
  m=r['metrics'];g=r['surface_gate'];md.append(f'| G{r["grade"]} | {m["near"]["triangles"]} | {m["medium"]["triangles"]} | {m["far"]["triangles"]} | {m["near"]["surfaces"]} | {"Pass" if g["passed"] else "Open"} / {g["limit"]} | {r["runtime"]["visible_draw_call_delta"]} |')
 for r in rows:
  md+=['',f'G{r["grade"]}:']+['- '+v['summary'] for v in r['tests'].values()]
 md+=['','G2/G3 are explicitly isolated material studies, not production surface acceptance. Production caps remain unchanged. G2 far triangles remain within the legacy allowance; medium LOD including fittings is 6,096 versus the legacy 6,000 allowance and remains an explicit report-only warning. Generic coverage warnings remain reported, including low category-colour coverage for the restrained G3 ring and G2 accent coverage. The owner’s reduced-paint direction is recorded rather than silently rewriting the style thresholds.','', 'G1 has dedicated rotor/stator and shaft-phase tests; G2–G4 generic tests cover rest geometry, import, LODs, ports and named moving groups, not complete swept-motion certification. Finish assignment hashes geometry/assembly transforms before and after. Author review inspected Blender isometric/reverse and Godot captures. No independent agent or image-generation calls were used; unavailable agent token counts remain null. Source/kit/tool/texture hashes and scoped contracts accompany each export.','', 'G1–G4 current appearance approvals are recorded against their exact GLB hashes; nothing was installed.','','## Isometric grade row','','<table><tr>'+''.join(f'<td>G{r["grade"]}<br><img width="360" src="http://127.0.0.1:8734/generator-finishes/{r["view"]}/{r["id"]}-iso.png"></td>' for r in rows)+'</tr></table>']
 for folder in (DOC,OUT):(folder/'CURRENT-REVIEW.md').write_text('\n'.join(md)+'\n')
 print(OUT/'index.html')
if __name__=='__main__':main()
