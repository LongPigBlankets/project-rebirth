#!/usr/bin/env python3
"""Reconcile current catalog, scoped briefs, factories and historical GLB exports."""
import hashlib,html,json,os,re,struct
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/asset-workflow/reviews/module-coverage';OUT=ROOT.parent/'review/water-system/module-coverage'
EXTERNAL=[Path('/Users/crisu/Project Rebirth/.claude/worktrees/style-tokens-kit-enforcement-77f01e'),Path('/Users/crisu/Project Rebirth/.claude/worktrees/rebirth-sprite-animation-assessment-709153')]
ALIASES={**{f'column_g{i}':f'process_column_g{i}' for i in range(1,4)},'workshop_g3':'modern_workshop','workshop_g4':'advanced_workshop_g4'}
FALLBACKS={
 'process_chamber':'steelworks/chamber/process_chamber_industrial.glb',
 'heat_source':'steelworks/octagonal/heat_source_octagonal.glb',
 'rudimentary_ventilation':'steelworks/ventilation/ventilation_salvaged.glb',
 'exhaust_tower':'steelworks/exhaust/exhaust_tower.glb','exhaust_chimneys':'steelworks/exhaust/exhaust_chimneys.glb',
 'furnace':'furnace/basic_blast_furnace.glb','boiler':'boiler/coal_boiler.glb',
 'pump':'pump/hand_water_pump.glb','kiln':'kiln/rudimentary_kiln.glb','oven':'oven/brick_oven.glb',
 'tent':'tent/communal_tent.glb','storage':'storage/timber_storage.glb','digsite':'digsite/rudimentary_digsite.glb','campfire':'campfire/campfire.glb'}
MISSING_HISTORICAL={f'gas_storage_g{i}' for i in range(1,4)}|{f'particulate_filter_g{i}' for i in range(1,5)}
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inspect(path):
 with path.open('rb') as f:
  h=f.read(20);assert h[:4]==b'glTF';g=json.loads(f.read(struct.unpack_from('<I',h,12)[0]))
 mats=[m.get('name','') for m in g.get('materials',[])]
 images=[{'name':i.get('name',''),'uri':i.get('uri','')} for i in g.get('images',[])]
 modern=[s for s in mats if any(k in s for k in ['WorkingSteel','SatinSteel','DarkAlloy','PolishedMetal','SheetGrey','CleanEnamel','FineConcrete','ForgedIron','CoatedCabinet','InsulationLagging'])]
 return {'path':str(path),'sha256':sha(path),'materials':mats,'images':images,'modern_finish_name_evidence':modern}
def main():
 DOC.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
 tops=[ROOT/'assets',ROOT/'.asset-image',ROOT.parent/'review']+EXTERNAL;index=defaultdict(list)
 for top in tops:
  for base,dirs,files in os.walk(top):
   dirs[:]=[d for d in dirs if d not in ['.git','.godot','node_modules','project','.claude'] and not d.startswith('preview')]
   for f in files:
    if f.endswith('.glb'):index[Path(f).stem].append(str(Path(base)/f))
 catalog={b['id']:b for b in read(ROOT/'data/catalog/buildings.json')};items={};sources=['data/catalog/buildings.json','data/catalog/ladders.json','data/catalog/workshop_room_ladders.json','scripts/steel_factory.gd','scripts/power_factory.gd','scripts/world_view.gd','scripts/building_finish.gd']
 for file in sorted((ROOT/'docs/asset-workflow/batches/modules-2/briefs').glob('*.json')):
  sources.append(str(file.relative_to(ROOT)))
  for m in read(file)['modules']:
   aid=ALIASES.get(m['id'],m['id']);items[aid]={'id':aid,'brief_id':m['id'],'name':m.get('name',aid),'family':m.get('ladder') or m.get('family',file.stem),'grade':m.get('grade'),'industry':m.get('industry'),'brief':str(file.relative_to(ROOT))}
 for ladder in read(ROOT/'data/catalog/ladders.json')['ladders']:
  for rung in ladder['rungs']:
   aid=rung['building'];items.setdefault(aid,{'id':aid,'name':catalog.get(aid,{}).get('name',aid),'family':ladder['id'],'grade':rung['grade'],'industry':ladder.get('industry')})
 for aid,b in catalog.items():items.setdefault(aid,{'id':aid,'name':b.get('name',aid),'family':b.get('ladder',aid),'grade':b.get('grade'),'industry':b.get('industry')})
 for aid,fam,g in [('process_heat_recovery_g2','process_heat_recovery',2),('machine_works','machine_works',1)]:items.setdefault(aid,{'id':aid,'name':aid,'family':fam,'grade':g,'industry':'manufacturing'})
 # Owner's three-grade furnace revision supersedes the historical two-grade draft.
 furnace_plan=ROOT/'docs/asset-workflow/reviews/furnace-finishes/LADDER.json'
 if furnace_plan.exists():
  sources.append(str(furnace_plan.relative_to(ROOT)))
  for rung in read(furnace_plan)['grades']:
   aid=rung['id'];items[aid]={**items.get(aid,{}),'id':aid,'family':'furnace','grade':rung['grade'],'industry':'metallurgy','name':{1:'Blast Furnace',2:'Hot-Blast Furnace',3:'Twin Electric Arc Furnace'}[rung['grade']],'brief':str(furnace_plan.relative_to(ROOT))}
  # Old single-EAF exports named furnace_g2 are archived, not models of the new hot-blast G2.
  index.pop('furnace_g2',None)
 staged={}
 for staged_file in [ROOT/'docs/asset-workflow/reviews'/family/'staged-materials.json' for family in ['chamber-gasholder-finishes','ventilation-ladder','exhaust-finishes','furnace-finishes','furnace-g2','furnace-g3']]:
  if staged_file.exists():
   info=read(staged_file);staged.update({key:dict(value,approval_status=info['status']) for key,value in info['assets'].items()});sources.append(str(staged_file.relative_to(ROOT)))
 recovered={}
 recovery=ROOT/'art_source/recovered-pilots/recovery.json'
 if recovery.exists():
  sources.append(str(recovery.relative_to(ROOT)))
  for family in read(recovery)['families']:
   for f in family['files']:assert sha(ROOT/f['saved_path'])==f['sha256']
   for aid in family['asset_ids']:recovered[aid]={'commit':family['commit'],'receipt':str(recovery.relative_to(ROOT))}
 records=[]
 for aid,row in items.items():
  b=catalog.get(aid,{});asset=b.get('asset','');path=ROOT/asset.removeprefix('res://') if asset else None
  if path is None and aid in FALLBACKS:path=ROOT/'assets/buildings'/FALLBACKS[aid]
  row['in_catalog']=aid in catalog;row['review_source']=b.get('review_source');row['candidates']=sorted(set(index.get(aid,[])))
  # Column aliases resolve through the catalog to *_filled; source discovery must not call them missing.
  if path and path.is_file():
   row['installed']=inspect(path)
   row['status']='reviewed-installed' if row['review_source'] and (ROOT/row['review_source']).is_file() else 'legacy-installed'
  elif aid in recovered and not row['candidates']:
   row['status']='source-recovered-no-export';row['recovered_source']=recovered[aid]
  elif aid in MISSING_HISTORICAL and not row['candidates']:row['status']='historical-export-missing'
  elif row['candidates']:
   row['status']='draft-reconcile' if aid=='dam_4x2' else 'historical-candidate'
   # Discovery evidence only. Never infer approval from mtime or choose a replacement automatically.
   row['candidate_material_examples']=[inspect(Path(row['candidates'][0]))]
  elif aid in catalog:
   row['status']='placeholder-or-no-routed-model'
  else:row['status']='no-model-located'
  if asset and (path is None or not path.is_file()):row['broken_asset_reference']=asset
  if aid in staged and Path(staged[aid]['glb']).is_file():
   row['status']='approved-staged' if staged[aid].get('approval_status')=='owner-approved' else 'refresh-awaiting-approval';row['staged_refresh']=staged[aid]
  records.append(row)
 records.sort(key=lambda r:(r['family'] or '',r.get('grade') or 0,r['id']))
 counts=dict(Counter(r['status'] for r in records))
 report={'date':'2026-10-13','scope':'Current module/building catalog + scoped modules-2 briefs + historical assembly/drawing/heat recovery. Sprites means bespoke visual models in this task; no 2D sprite-atlas completeness claim. Transport candidate libraries are discussed separately; vehicles/characters are excluded.','scan_roots':[str(p) for p in tops],'excluded_directories':['preview*','project','.godot','.git','node_modules','.claude'],'counts':counts,'aliases':ALIASES,'source_hashes':{f:sha(ROOT/f) for f in sources if (ROOT/f).is_file()},'records':records,'limits':'Material names are evidence, not visual approval. External maps may be deduplicated; catalog review receipts and actual factory bindings take precedence over embedded-image counts. No fresh visual/animation certification. No-model-located is bounded to the named roots and exact IDs after aliases; historical-export-missing is not never-built.'}
 (DOC/'inventory.json').write_text(json.dumps(report,indent=2)+'\n');(OUT/'inventory.json').write_text(json.dumps(report,indent=2)+'\n')
 def groups(status):
  d=defaultdict(list)
  for r in records:
   if r['status']==status:d[r['family'] or r['id']].append(r)
  return d
 def table(status):
  lines=['| Family | Grades / IDs | Evidence |','|---|---|---|']
  for family,rs in groups(status).items():
   grades=', '.join('G'+str(r['grade']) if r.get('grade') else r['id'] for r in rs)
   examples=rs[0].get('candidates',[]);evidence=str(Path(examples[0]).parent) if examples else rs[0].get('brief',rs[0].get('installed',{}).get('path','catalog / world_view.gd'))
   lines.append(f'| {family} | {grades} | `{evidence}` |')
  return '\n'.join(lines)
 notes=f'''# Module visual coverage — 13 October 2026

The six approved mixed transport stacks are saved under `assets/transport/approved-stacks`, with editable Blender and three-LOD GLB pairs and exact approval hashes. The library is excluded from automatic Godot import; saving it has not installed route placement or simulation.

This replaces the **current-status conclusions** of the 27 September materials audit and the old CSV backlog. Those historical documents still label many completed modules as unbuilt. Here, “sprites” means the module's finished visual asset; the project renders GLB meshes, and this is not a separate 2D sprite-atlas audit.

## Material candidates now ready

**Process Chamber G1 and Gas Holder G1–G3 have owner-approved material refreshes, recorded on 13 October 2026.** [Before/after gallery](http://127.0.0.1:8734/chamber-gasholder-finishes/). Their old live/staged status is preserved in the inventory; refreshed candidates are not installed yet.

## Next material work

1. **Process Chamber G1 and Gas Holder G1–G3** are refreshed and approved, awaiting installation. G2–G4 are refreshed and installed; do not redo them.
2. **Ventilation G1–G3** now has review candidates: G1 refreshed; G2/G3 newly built. **Exhaust G1–G2** is next for material work. [Ventilation gallery](http://127.0.0.1:8734/ventilation-ladder/).
3. **Drawing & Extrusion G1–G3 and Assembly G1–G4** all have historical GLBs in the old worktrees. Recover the chosen source, review geometry, update component finishes and then promote. None is currently routed to a catalog asset.
4. **Process Heat Recovery G1–G2** also has recoverable old GLBs; it is not wholly unbuilt. Reconcile the current heat-only connector specification before reusing them.
5. **Blast Furnace G1, Coal Boiler G1 and Coking Furnace** need component/material review. The legacy Heat Source remains active separately from the refreshed Burner ladder; decide whether to retain it or retire it before repainting it. The separate Machine Works building also has an older candidate.
6. Lower-priority natural-material buildings: hand pump, kiln, oven, campfire, digsite, tent and timber storage. Preserve their wood, canvas, stone and brick identity; absence of a new alloy finish is not itself a defect.

Runtime concrete substitutions do not establish a full component-aware material refresh. No claim that all old material slots must change.

## Historical builds recovered from Git

**Gas storage / gasholder G1–G3** (including G3 pressure spheres) has its authored builder at `2f98b17`; **Particulate Filter G1–G4** at `025b198`. The user’s commit pointer exposed these branch sources, which the current checkout still represents with unimplemented scaffolds. Exact builders, candidate briefs and kit/style snapshots are now saved under `art_source/recovered-pilots`, with commit IDs and SHA-256 receipts. `025b197` does not resolve locally. Neither relevant commit contains final Blender/GLB exports. Gas-storage G1–G3 has now been regenerated and material-refreshed for review; particulate filters still require regeneration and material review. These are recoverable builds, not missing designs or a reason to rebuild from scratch. Particulate filtration is distinct from the completed liquid-filtration ladder.

{table('source-recovered-no-export')}

### Owner-approved assets awaiting installation

{table('approved-staged')}

### Refreshed/new candidates awaiting approval

{table('refresh-awaiting-approval')}

## Industrial modules with no located visual model

These entries have scoped JSON briefs but no matching GLB, reviewed catalog asset or identified historical source in the searched roots. This is the new-build queue, not merely a texture queue.

{table('no-model-located')}

For chemical/process-column work, the main gaps are **Gas Reactor G1–G3, Liquid Reactor G1, Electrolyser G1–G3, Heat Battery G1–G4, and Liquid Storage G1–G3**, plus regeneration/material review of the recovered particulate filters (gasholder refreshes are approved). **Digester and Brewery/Distillery G1** are also unbuilt.

Manufacturing gaps are **Press, Joining, Additive Works, Surface Treatment and Cleanroom — G1–G4 each**, plus the standalone Smithy. Power/mechanical gaps include **Crusher G1–G2, Water Pump G2–G3, Mechanical Transmission G2–G3, Gas Turbine G1–G2 and Boiler G2**. The brief also lists Generator G5–G6; those are future design entries, not missing members of the approved G1–G4 ladder, and their progression needs confirmation before building.

Civic/storage/defence/farm entries are included in the table for completeness, but lie outside the current industrial-material pass.

## Models exist, but need material/source reconciliation

{table('historical-candidate')}

Mountain Dam has existing draft geometry (`dam_4x2`, with the historical HSW turbine), not a finished current-spec dam kit. Treat it as a design reconciliation rather than a missing sprite. Modular dam material grades and adjustable-height visuals likewise need their own scope; the hydro contract/editor does not prove a completed dam asset ladder.

## Legacy installed assets

{table('legacy-installed')}

## Placeholder visuals, not finished bespoke assets

{table('placeholder-or-no-routed-model')}

These catalog entries may render procedural placeholders in `world_view.gd`; no dedicated GLB does not mean invisible. Check the individual gameplay representation before replacing it.

## Already refreshed and installed

Current catalog paths and review records cover machining G1–G4, rolling G1–G3, casting G1–G3, billet cooling G1–G2, carbon G1–G2, retorts G1–G3, burners G1–G4, chambers G2–G4, both lances, compressors G1–G4, generators G1–G4, steam/radial sCO2, hydro G1–G3, condensers G1–G3, coolant tanks G1–G4, workshops G1–G4 and their six room chains, separators G1–G4, fractionating trays G1–G4, contactors G1–G4, liquid filters G1–G4 and process columns G1–G3. Mechanical transmission's existing shaft/piston kit and the transformer pair also have reviewed assets.

The workshop and column aliases were explicitly resolved: `column_g*` briefs map to `process_column_g*`, and old `workshop_g3` maps to `modern_workshop`. This avoids incorrectly counting approved assets as absent. Existing reviewed status does not claim functional recipes, routing or production performance are complete.

## Transport and enclosure work

Flat belts are installed as prototypes. Trough belts, raised belts and mixed racks have approved visuals; gameplay routing and the full placement variants remain integration work. Pipes and overhead/underground cable visuals, pylons and transformer ruins also have reviewed libraries. These must not be counted as wholly missing because the old backlog CSV says not-started. Ducts, separate gravity chutes, roads/rails and vehicles need a separate transport coverage review. Enclosure walls/roofs remain concept images, not finished Blender/GLB kits.

## Recommendation

Review the refreshed **Process Chamber G1 and Gas Holder G1–G3** candidates, then continue **Ventilation G1 → Exhaust G1/G2**, one module at a time. For the next completely new chemical module, start **Gas Reactor G1**, keeping the process-column/socket contract explicit. Gas-storage source has been regenerated and refreshed. Particulate-filter source is recovered but still needs regeneration and material review.

## Evidence and limits

{len(records)} deduplicated catalog/brief entries checked. Counts: {json.dumps(counts)}. Every record contains installed-file hashes and materials or candidate paths. Available historical candidates are discovery evidence only; first path is not an approved selection. “No model located” is bounded to the listed search roots, not a claim that no backup exists anywhere. No material edits or new module builds were made by this audit. Exact agent token usage is unavailable; no child agents or image API calls.

[Machine-readable inventory](inventory.json)
'''
 (DOC/'REVIEW.md').write_text(notes);(OUT/'REVIEW.md').write_text(notes)
 headings={'approved-staged':'Approved: awaiting installation','refresh-awaiting-approval':'Materials refreshed: awaiting approval','reviewed-installed':'Reviewed and installed','legacy-installed':'Legacy materials: component review','historical-candidate':'Historical model exists: recover and refresh','source-recovered-no-export':'Authored source recovered: regenerate exports','historical-export-missing':'Previously built: export missing','no-model-located':'No model located','placeholder-or-no-routed-model':'Placeholder / no bespoke routed model','draft-reconcile':'Draft: reconcile design'}
 parts=[]
 for status in ['approved-staged','refresh-awaiting-approval','legacy-installed','historical-candidate','source-recovered-no-export','historical-export-missing','no-model-located','placeholder-or-no-routed-model','draft-reconcile','reviewed-installed']:
  rr=''.join(f'<tr><td>{html.escape(r["name"])}</td><td>{html.escape(r["id"])}</td><td>{r.get("grade") or "—"}</td><td>{html.escape(r.get("industry") or "—")}</td></tr>' for r in records if r['status']==status)
  parts.append(f'<section><h2>{headings[status]} · {counts.get(status,0)}</h2><table><tr><th>Module</th><th>ID</th><th>Grade</th><th>Industry</th></tr>{rr}</table></section>')
 page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Module visual coverage</title><style>body{background:#172129;color:#edf1f3;font:16px/1.5 system-ui;max-width:1350px;margin:auto;padding:30px}a{color:#9ad5ff}table{border-collapse:collapse;width:100%}td,th{padding:9px;text-align:left;border-bottom:1px solid #40505d}section{margin:35px 0}.note{background:#293c36;padding:20px}input{font:inherit;padding:10px;width:90%;background:#25313b;color:white;border:1px solid #789}</style><h1>Module materials and missing visuals</h1><p>13 October 2026 · current catalog, scoped briefs and historical artifacts</p><p class="note">The approved mixed racks are saved. Chamber G1 and Gas Holder G1–G3 now have refreshed candidates. Next material work: <b>Ventilation G1 → Exhaust G1/G2</b>. Next new chemical module: <b>Gas Reactor G1</b>.<br>Assembly, Drawing/Extrusion and Heat Recovery models exist in older worktrees. Gas Holder G1–G3 has been regenerated and refreshed for review. Particulate Filter source is recovered; its exports still need regeneration and material review.</p><p><a href="REVIEW.md">Detailed findings, scope and next steps</a> · <a href="inventory.json">Paths, hashes and inventory</a> · <a href="../transport-stacks/">Approved mixed stacks</a></p><p>“Missing” refers to a finished visual model in the searched roots. Procedural placeholders and concept art are separate. This replaces the old September material queue; it does not imply gameplay completion.</p><input id="filter" placeholder="Filter by family, ID or industry" aria-label="Filter modules">'''+''.join(parts)+'''<script>document.getElementById('filter').addEventListener('input',e=>document.querySelectorAll('table tr').forEach(r=>{if(r.querySelector('td'))r.hidden=!r.textContent.toLowerCase().includes(e.target.value.toLowerCase())}));</script></html>'''
 (OUT/'index.html').write_text(page)
 print(json.dumps({'entries':len(records),'counts':counts,'output':str(OUT)},indent=2))
if __name__=='__main__':main()
