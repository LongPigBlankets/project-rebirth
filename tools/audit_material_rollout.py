#!/usr/bin/env python3
"""Read-only GLB/source audit. Writes a review; never promotes or rebuilds modules."""
import hashlib,html,json,os,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/asset-workflow/reviews/remaining-materials';DOC.mkdir(parents=True,exist_ok=True)
OUT=ROOT.parent/'review/water-system/material-audit';OUT.mkdir(parents=True,exist_ok=True)
ROLES=['WorkingSteel','SatinSteel','DarkAlloy','PolishedMetal','SheetGrey','CleanEnamel','FineConcrete','ForgedIron','CoatedCabinet','InsulationLagging']
specs={}
for p in (ROOT/'tools/candidates').glob('*.json'):
 d=json.loads(p.read_text())
 for c in d.get('candidates',[]):specs[c['id']]={**c,'family':d.get('family'),'builder':d.get('builder'),'spec_path':str(p.relative_to(ROOT))}
old=json.loads((ROOT/'docs/asset-workflow/reviews/tl3-material-rollout/inventory.json').read_text())['assets']
def inspect(p):
 with p.open('rb') as f:
  h=f.read(20);g=json.loads(f.read(struct.unpack_from('<I',h,12)[0]))
 images={i.get('name','') for i in g.get('images',[])}
 roles=[r for r in ROLES if r+'_color' in images and r+'_normal' in images]
 mats=[]
 for m in g.get('materials',[]):
  b=m.get('pbrMetallicRoughness',{});mats.append({'name':m.get('name'),'metallic':b.get('metallicFactor',1),'roughness':b.get('roughnessFactor',1),'normal_scale':m.get('normalTexture',{}).get('scale'),'albedo_map':'baseColorTexture' in b})
 # LOD labels belong to scene nodes; Blender mesh datablock names may be
 # Foundation_slab.001/.003/.005 and cannot identify the active LOD.
 near=[]
 def visit(index):
  node=g['nodes'][index]
  if node.get('name','').split('.')[0].endswith(('_medium','_far')):return
  if 'mesh' in node:near.append(g['meshes'][node['mesh']])
  for child in node.get('children',[]):visit(child)
 scene=g.get('scenes',[{}])[g.get('scene',0)]
 for index in scene.get('nodes',[]):visit(index)
 surfaces=sum(len(m['primitives']) for m in near)
 triangles=sum(g['accessors'][p['indices']]['count']//3 for m in near for p in m['primitives'] if p.get('mode',4)==4 and 'indices' in p)
 return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'shared_roles':roles,'materials':mats,'near_surfaces':surfaces,'near_triangles':triangles}
installed={p.stem:inspect(p) for p in sorted((ROOT/'assets/buildings').rglob('*.glb'))}
staged={}
for base,dirs,files in os.walk(ROOT/'.asset-image'):
 dirs[:]=[d for d in dirs if not d.startswith('preview') and d!='project']
 for name in files:
  if not name.endswith('.glb'):continue
  p=Path(base)/name
  if any(x in str(p) for x in ('/coverage/', '/look/', '/renders/')):continue
  record=inspect(p)
  record['build_report_present']=(p.parent/'build-report.json').exists()
  if record['shared_roles']:staged.setdefault(p.stem,[]).append(record)
for entries in staged.values():entries.sort(key=lambda r:(Path(r['path']).stat().st_mtime,),reverse=True)
external=[];missing=[]
for r in old:
 path=r.get('glb');p=Path(path) if path else None
 if p and p.is_file() and not str(p).startswith(str(ROOT)):
  external.append({'id':r['id'],'tl':r.get('tl'),'evidence':'historical candidate path still exists; approval not inferred',**inspect(p)})
 elif r.get('status','').startswith('historical') or (not p and r['id'].startswith(('gas_storage','particulate_filter'))):missing.append(r['id'])
pilot_audit=ROOT.parent.parent/'pilot-independent-review-2026-09-19/geometry-audit.json'
if pilot_audit.exists():
 for aid,entry in json.loads(pilot_audit.read_text()).items():
  if not aid.startswith(('gas_storage','particulate_filter')):continue
  p=Path(entry['source']).with_suffix('.glb')
  if p.is_file():
   external.append({'id':aid,'evidence':'review5 source recovered from independent pilot review; earlier geometry findings need closure',**inspect(p)})
   missing=[m for m in missing if m!=aid]
rows=[]
for id,asset in installed.items():
 spec=specs.get(id,{})
 rows.append({'id':id,'family':spec.get('family'),'grade':spec.get('grade'),'tl':spec.get('tech_level'),'builder':spec.get('builder'),'spec_path':spec.get('spec_path'),**asset,'staged_shared_candidate':staged.get(id,[None])[0],'classification':'shared maps present' if asset['shared_roles'] else 'staged refresh exists' if staged.get(id) else 'legacy/custom; component review required'})
report={'scope':'Current assets/buildings GLBs, candidate contracts, builder/factory source, available historical candidate paths. Disk presence is not proof of catalogue availability or approval; shared maps are not visual acceptance. No module material mutations.', 'installed_tree':rows,'staged_only':{k:v[0] for k,v in staged.items() if k not in installed},'historical_candidates_available':external,'historical_sources_missing':missing}
text=json.dumps(report,indent=2)+'\n'
for target in [DOC/'inventory.json',OUT/'inventory.json']:target.write_text(text)
# Engineering queues describe reviewed source roles, not blanket replacement rules.
queue=[
 ('1','Casting and billet cooling','casting_press; cooling_spray (active replacements for casting_mould/cooling)','Separate concrete feet, dark cast frames, working rollers/rods, satin wet plumbing and rough cabinets. Preserve mould coating, hot metal and water effects.'),
 ('2','Carbon handling; exhaust and ventilation','carbon_grinder + carbon_chamber_adapter; exhaust_tower/chimneys; ventilation_salvaged','Component mapping remains undone. Exhaust Foundation currently uses refractory; distinguish foundation concrete from hot lining. Preserve coal, soot, duct insulation and working machinery.'),
 ('3','Generators','generator_g2–g4 historical GLBs and generator_family_builder.py','New satin/dark/working-metal roles are absent. Preserve copper windings, porcelain, insulation and hydrogen-service distinctions. Resolve G1 source separately.'),
 ('4','Assembly and forming','assembly_g2–g4; rolling_mill_g2/g3; drawing_extrusion_g2/g3','Available historical exports still have legacy finishes; builders have no family finish pass. Polish contact rolls/dies and shafts selectively, distinguish frames and cabinets. Locate G1 outputs before authoring all grades.'),
 ('5','Legacy furnace, boiler, chamber and workshops','basic_blast_furnace variants, coal_boiler, coking_furnace, process_chamber_industrial, heat_source_octagonal, workshop variants','Old active families coexist with refreshed chamber/burner ladders. Decide which stay before duplicating work. Review concrete, brick/refractory and dark iron; preserve wood and copper where appropriate. Steam behaviour stays deferred.'),
 ('6','Gasholder and particulate filter','G1–G3 gas storage; G1–G4 particulate filter: historical reviews, missing pilot worktrees','Recover authoritative source/artifacts and close earlier geometry/access issues first. No claim that these have received the shared finishes.'),
 ('7','Dam variants and process heat recovery','Historical dam_4x2–8x2, hsw_turbine, process_heat_recovery_g2','Reconcile the newer dam/Mountain Dam scope and heat-recovery ownership before a finish pass. The axial sCO2 alternative is superseded and excluded.')]
installed_shared=[r for r in rows if r['shared_roles']]
pending_install=[r for r in rows if not r['shared_roles'] and r['staged_shared_candidate']]
legacy=[r for r in rows if not r['shared_roles'] and not r['staged_shared_candidate']]
report['summary']={'tree_glbs':len(rows),'embedded_shared_map_glbs':len(installed_shared),'legacy_files_with_staged_shared_replacement':len(pending_install),'legacy_files_without_staged_shared_replacement':len(legacy),'staged_only_asset_ids':len(report['staged_only'])}
report['remaining_queue']=[dict(order=o,family=f,evidence=e,next_work=n) for o,f,e,n in queue]
report['selection_warning']='Latest staged by file modification time is discovery evidence only, not authoritative approval or a production-ready selection; consult exact-hash review/approval manifests.'
report['runtime_binding_warning']='GLB map scan is not a complete runtime audit. building_finish.gd binds known concrete-only materials to FineConcrete at runtime; mixed refractory slots still need component separation.'
# Verify named pilot sources directly; do not infer missingness from the current worktree.
missing_pilot=[]
if pilot_audit.exists():
 for aid,entry in json.loads(pilot_audit.read_text()).items():
  if aid.startswith(('gas_storage','particulate_filter')) and not Path(entry['source']).exists():missing_pilot.append(aid)
report['historical_sources_missing']=sorted(set(missing+missing_pilot))
text=json.dumps(report,indent=2)+'\n'
for target in [DOC/'inventory.json',OUT/'inventory.json']:target.write_text(text)
notes=f'''# Remaining module materials — refreshed 27 September 2026

G4 coolant bank v8 has owner appearance approval at the exact hash in [its approval receipt](../coolant-tanks/approval.json). This audit changes no asset materials and promotes nothing.

**Recommended next: casting, then billet cooling, one asset at a time.** They are active game modules with clear source ownership and no located shared-finish replacement. Follow with carbon/exhaust/ventilation, then generators, assembly and forming.

## Evidence

Scanned {len(rows)} GLBs in the current game asset tree: {len(installed_shared)} embed the shared industrial maps, {len(pending_install)} still use legacy/custom maps but have staged shared-finish versions, and {len(legacy)} have no located staged shared-finish replacement. These are file counts, not building counts: several files are fallback/pilot alternatives. The inventory includes {len(report['staged_only'])} additional staged asset IDs and {len(external)} available historical exports.

`steel_factory.gd` currently routes casting to `casting_press`, cooling to `cooling_spray`, carbon feeding to `carbon_grinder`, ventilation to `ventilation_salvaged`, the old process chamber to `process_chamber_industrial`, and the old heat source to `heat_source_octagonal`. Do not count their legacy fallback files as separate mandatory updates.

The scanner now discovers material-refresh, condenser and coolant-tank stages, which the previous path filter omitted. It also excludes preview project copies. A latest-file timestamp or shared texture name establishes only that a candidate exists; exact-hash review receipts determine acceptance. Known concrete-only legacy slots may already receive FineConcrete through `building_finish.gd`; mixed refractory/concrete slots still need component separation.

## Material passes already exist

- Machining G1–G4; mechanical transmission; retorts; steam/radial sCO2: shared-finish candidates exist. Reconcile reviewed hashes and later dark-iron revisions for integration. Radial sCO2 is authoritative; historical axial sCO2 is excluded.
- Process Chamber G2–G4, Burner G1–G4 and both lances: refreshed and appearance-approved in the metallurgy review. They are not new repaint jobs.
- Compressors G1–G4: chemistry-green/shared-finish candidates exist. Concrete and category follow-up is already reflected in the review artifacts.
- Condensers G1–G3 and coolant tanks G1–G4: shared-finish candidates exist, including the newly approved G4 tank bank. New geometry and liquid-phase/gameplay work are separate.
- Hydro G1–G3: shared-finish exports are already in the game asset tree.
- Pipes: shared finish/indicator work exists in its separate routing study; pipe gameplay is outside this audit.

## Still requiring a material pass or source recovery

| Order | Family | Current evidence | Next work |
|---|---|---|---|
'''
notes+='\n'.join('| '+' | '.join(row)+' |' for row in queue)
notes+='''

## Integration and budget work, not missing material design

The game tree still has legacy GLBs for many already-reviewed modules. Installing the chosen accepted artifacts is a separate queue; this audit has not replaced them. Appearance approval does not erase the recorded production surface gates:

- Process Chamber G2: 18/16 surfaces; G4: 25/20.
- Burner G3: 12/10; electric injection lance: 12/10.
- Compressor G2: 11/10; G3: 14/10.

These figures use their review's accounting convention (excluding the port-band surface where specified). Resolve material consolidation or an explicitly accepted allocation; do not silently widen limits. G4 coolant bank passes its own current production geometry/material budget.

## Lower-priority and missing geometry

Hand pump, campfire, digsite, kiln/oven, timber store, tent and early workshops also lack embedded shared industrial maps. That is not evidence they should all acquire the industrial metal palette. Review their concrete/stone, brick and iron components only where applicable; preserve natural wood, canvas and copper.

Scrubber (`contactor_g1`) and the modular process column remain the subsequent chemical geometry/contract work. Missing models are not finished assets awaiting repaint. Historical Mountain Dam/HSW and old dam variants also require reconciliation with the newer water briefs.

## Limits

Read-only material/source/factory audit; no fresh geometry or image review, no Blender rebuild and no installation. It does not certify historical engineering, animation or live rendering. Gasholder/filter original pilot source paths remain absent; the old independent review supplies evidence of earlier work, not recovered editable assets or closure of its defects. Agent tokens are unavailable; no subagents or image API calls were used.

Sources: `assets/buildings`, `.asset-image` (excluding copied preview projects), `tools/candidates`, family builders, `scripts/steel_factory.gd`, `scripts/building_finish.gd`, current review/approval manifests, and the historical pilot independent review. Exact available artifact paths and hashes are in [inventory.json](inventory.json).
'''
for target in [DOC/'REVIEW.md',OUT/'REVIEW.md']:target.write_text(notes)
tr=''.join('<tr>'+''.join('<td>'+html.escape(c)+'</td>' for c in row)+'</tr>' for row in queue)
page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Remaining module materials — current audit</title><style>body{{background:#18221f;color:#e0e6df;font:16px/1.6 system-ui;margin:36px auto;max-width:1500px;padding:0 24px}}a{{color:#b4dfc8}}table{{border-collapse:collapse;width:100%;margin:24px 0}}td,th{{border-bottom:1px solid #46574c;text-align:left;padding:14px;vertical-align:top}}.note{{background:#293b31;padding:18px}}h1{{font-size:34px}}</style><h1>Remaining module materials</h1><p>Refreshed 27 September 2026. Coolant G4 appearance approval recorded.</p><p class="note"><strong>Next recommendation: casting, then billet cooling.</strong> Continue one module at a time. Their active game assets still lack a located shared-finish replacement.</p><p>Material work already exists for machining, transmission, retorts, steam/radial turbines, chambers, burners, lances, compressors, condensers and coolant tanks. Hydro shared finishes are in the game asset tree. Several reviewed versions still await integration or surface-budget closure.</p><table><thead><tr><th>Order</th><th>Family</th><th>Evidence</th><th>Remaining work</th></tr></thead><tbody>{tr}</tbody></table><p>{len(rows)} game-tree GLBs audited: {len(installed_shared)} embed shared maps; {len(pending_install)} legacy files have staged replacements; {len(legacy)} lack located replacements. File counts include fallback variants, not just active buildings. Runtime concrete bindings and historical-source limits are explained in the report.</p><p><a href="REVIEW.md">Detailed audit and budget gates</a> · <a href="inventory.json">Inventory and hashes</a> · <a href="../coolant-tanks/?v=3">Approved G4 coolant bank</a> · <a href="../metallurgy-finishes/">Chambers, burners and lances</a> · <a href="../compressor-cooling-finishes/">Compressor finishes</a></p></html>'''
(OUT/'index.html').write_text(page)
print(json.dumps({**report['summary'],'missing_pilot_sources':report['historical_sources_missing'],'output':str(OUT)}))
