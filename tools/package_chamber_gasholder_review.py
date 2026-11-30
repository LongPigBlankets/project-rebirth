"""Package material-only candidates and exact validation/provenance for review."""
import argparse,hashlib,json,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def main():
 p=argparse.ArgumentParser();p.add_argument('review',type=Path);p.add_argument('--captures',default='godot-v2');a=p.parse_args();review=a.review.resolve();docs=ROOT/'docs/asset-workflow/reviews/chamber-gasholder-finishes';rows=read(review/'selection.json')['assets'];runtime=read(review/a.captures/'runtime-checks.json');assert not runtime['failures']
 labels={'process_chamber_industrial':'Process Chamber G1','gas_storage_g1':'Gasholder G1 · water-sealed bell','gas_storage_g2':'Gasholder G2 · telescoping holder','gas_storage_g3':'Gas Storage G3 · pressure spheres'}
 sections=[];metrics=[];records=[];untouched=0
 for row in rows:
  aid=row['id'];m=read(Path(row['manifest']));label=labels[aid];assert m['production_surface_gate'] is not False
  for ext in ['.blend','.glb']:assert sha(Path(row['glb']).with_suffix(ext))==m['artifacts'][ext]
  for lod,parity in m['geometry_parity'].items():assert parity['geometry_preserved'] and parity['max_vertex_error_m']<.0003
  # All relative image URIs must resolve, in both the baseline and final exports.
  for file in [Path(row['glb']),Path(row['baseline'])]:
   with file.open('rb') as f:h=f.read(20);glb=json.loads(f.read(struct.unpack_from('<I',h,12)[0]))
   for image in glb.get('images',[]):
    if image.get('uri') and not image['uri'].startswith('data:'):assert (file.parent/image['uri']).is_file()
  untouched+=sum(x['protected_faces_checked'] for x in m['surface_review'].values());metrics.append('| '+label+' | '+' | '.join(f'{m["metrics"][lod]["triangles"]:,} / {m["metrics"][lod]["surfaces"]}' for lod in ['near','medium','far'])+' |')
  links=' · '.join(f'<a href="{a.captures}/{aid}-{suffix}.png">{title}</a>' for suffix,title in [('near','Isometric'),('reverse','Reverse'),('medium','Medium LOD'),('far','Far LOD')])
  if (review/(aid+'-blender.png')).is_file():links+=f' · <a href="{aid}-blender.png">Blender cross-check</a>'
  blend=str(Path(row['blend']).relative_to(review));glbpath=str(Path(row['glb']).relative_to(review))
  sections.append(f'<section><h2>{label} · TL{row["tech_level"]}</h2><p>Before (left) → refreshed (right), same lighting and scale.</p><a href="{a.captures}/{aid}-comparison.png"><img src="{a.captures}/{aid}-comparison.png" alt="{label} before and after"></a><p>{links} · <a href="{blend}">Blender</a> · <a href="{glbpath}">GLB</a></p></section>')
  records.append({**row,'manifest_sha256':sha(Path(row['manifest'])),'metrics':m['metrics'],'geometry_parity':m['geometry_parity'],'artifacts':m['artifacts'],'production_surface_gate':m['production_surface_gate']})
 page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Chamber and gas storage materials</title><style>body{{background:#172129;color:#edf1f3;font:16px/1.5 system-ui;max-width:1500px;margin:auto;padding:28px}}a{{color:#9ad5ff}}img{{width:100%;display:block;border-radius:10px}}section{{margin:32px 0;padding:20px;background:#25313b;border-radius:12px}}.note{{padding:18px;background:#293c36}}h1{{margin-bottom:5px}}</style><h1>Process Chamber G1 + Gasholders G1–G3</h1><p>Shared materials · preserved geometry and connections · candidates for approval</p><p class="note">G1 retains dark iron and original masonry. Later gas holders use cleaner steel and green enamel; G3 separates satin spheres, dark supports and polished working parts. Concrete is shared across all four models.</p><h2>Updated gas-storage ladder</h2><p>G1 → G2 → G3, at a common scale. The hidden water-seal tank extends below ground; its geometry is preserved.</p><a href="{a.captures}/gasholder-ladder.png"><img src="{a.captures}/gasholder-ladder.png" alt="Updated gas holder grades"></a>{''.join(sections)}<p>{runtime['checks']:,} Godot checks passed. Geometry and triangle totals preserved across all 12 LOD exports; {untouched:,} retained faces passed UV/weathering guards. Gasholder surface counts remain within the existing 24-surface cap. Chamber costs are measured without inventing a production ceiling.</p><p>Articulated rest poses retained; moving groups are not proof of working gas-holder motion. No game installation in this material-review pass.</p><p><a href="REVIEW.md">Review notes</a> · <a href="manifest.json">Source and artifact ledger</a> · <a href="{a.captures}/runtime-checks.json">Runtime checks</a></p></html>'''
 (review/'index.html').write_text(page)
 source_files=['tools/blender/chamber_gasholder_finishes.py','tools/blender/chamber_gasholder_render.py','tools/blender/industrial_finishes.py','tools/blender/candidate_kit.py','tools/blender/power_builder.py','tools/blender/exhaust_builder.py','tools/blender/steel_builder.py','tools/blender/heat_pilot_builder.py','tools/blender/ventilation_builder.py','tools/candidates/gas_storage.json','data/catalog/style_tokens.json','tests/chamber_gasholder_finish_review.gd','tools/package_chamber_gasholder_review.py','art_source/recovered-pilots/gas_storage/tools/blender/gas_storage_builder.py']
 sources={f:sha(ROOT/f) for f in source_files}
 report={'status':'material candidates awaiting owner review','assets':records,'runtime':runtime,'retained_faces_guarded':untouched,'sources':sources,'recovered_gas_builder_commit':'2f98b17994e6eb674896030c908d7e9c727f4c82','usage':{'builder':'primary assistant','reviewer':'primary assistant, not independent','child_agents':[],'tokens':None,'image_api_calls':0},'limits':'Material-only pass, not a new engineering/kinematic certification. No installation. Geometry matched baseline; UV/weathering only changed on selected material faces.'}
 for path in [docs/'manifest.json',review/'manifest.json']:path.write_text(json.dumps(report,indent=2)+'\n')
 md=f'''# Chamber and gasholder material review

All four candidates are ready for owner appearance review. No live assets have been replaced. [HTML review](http://127.0.0.1:8734/chamber-gasholder-finishes/).

Chamber G1 now uses shared ForgedIron for the vessel/cast hardware and WorkingSteel for shafts and the winch, with FineConcrete foundation shoes and structural piers. Brick vault, refractory, hot effects and small metallurgy-blue access panels remain. Gas Holder G1 keeps the dark iron character, existing green accents and brick/water seal, with steel guide contacts. G2 separates clean telescoping steel shells from dark supports and green bands. G3 uses satin spheres, dark alloy support/skid components, polished small working surfaces, grey cabinets and green equipment covers. Safety-red relief plumbing remains red. No new texture family was invented.

Recovered gas source: 2f98b17994e6eb674896030c908d7e9c727f4c82. All three baselines rebuilt through the current shared kit with original budgets passing. WorkingSteel was added to gas_storage's explicit family allowlist. G2's initial material split produced 26 surfaces; consistent steel across each moving lift reduced this to 23 without raising its 24-surface cap. Chamber foundation shoes initially retained the old refractory slot; these are now explicitly concrete. Final selection uses build-v4 for all assets. Earlier outputs remain preserved.

Geometry hashes match before/after material assignment. All 12 exported LODs preserve triangle counts and match the baseline world-space vertices bidirectionally within 0.3mm tolerance. {untouched:,} retained faces passed exact UV/weathering guards. {runtime['checks']} Godot checks passed: imports, finish maps, LOD progression, all marker and moving-root transforms in four rotations and gas surface ceilings. External baseline chamber maps were copied alongside its review snapshot; all referenced image files resolve. Concrete texture scale uses the shared metre-based helper. Gas exports preserve the kit's MATERIAL vertex-colour mode for semantic port bands.

| Asset | Near triangles / surfaces | Medium | Far |
|---|---:|---:|---:|
{chr(10).join(metrics)}

Seven shared style-token unit tests also passed. Blender cross-check renders cover the saved chamber and G3 sphere sources.

Primary-author visual review: ordinary game lighting, isometric and reverse views, medium/far views, old/new comparisons and a common-scale gas ladder. This pass preserves the historical access/support fixes; it does not certify arbitrary dynamic lifting or run new swept-motion checks. Gas tanks remain articulated rest-pose assets. Shared reflection lighting makes upper metal surfaces brighter than their lower hemispheres; colour is not baked into the steel maps. Blender source keeps token-driven category materials; Godot applies industry colours during review as it does in the factories.

Hashes for source, packed textures, baseline and refreshed Blender/GLB files are recorded in the per-asset manifests, with Blender/Godot versions. Exact agent tokens unavailable; no subagents or image API calls. Reproduction: regenerate recovered gas baselines with the archived builder and current --project kit; run tools/blender/chamber_gasholder_finishes.py --asset ID --source BASELINE_DIR --output NEW_DIR; update selection.json; run tests/chamber_gasholder_finish_review.gd with the review directory and capture destination; then package with tools/package_chamber_gasholder_review.py.

![Gas holder ladder](<{review/a.captures/'gasholder-ladder.png'}>)
'''
 for path in [docs/'REVIEW.md',review/'REVIEW.md']:path.write_text(md)
 (docs/'staged-materials.json').write_text(json.dumps({'status':'awaiting approval','assets':{('process_chamber' if r['id']=='process_chamber_industrial' else r['id']):{'glb':r['glb'],'blend':r['blend'],'review':'docs/asset-workflow/reviews/chamber-gasholder-finishes/manifest.json'} for r in rows}},indent=2)+'\n')
 print(review/'index.html')
if __name__=='__main__':main()
