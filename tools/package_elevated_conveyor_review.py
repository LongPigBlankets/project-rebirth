"""HTML/MD overview and source evidence for the raised conveyor kit."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('build',type=Path);a=p.parse_args();build=a.build.resolve();review=build.parent;ROOT=Path(__file__).resolve().parents[1];docs=ROOT/'docs/asset-workflow/reviews/elevated-conveyors'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=read(build/'manifest.json');geo=read(build/'geometry-checks.json');run=read(build/'godot/runtime-checks.json');assert not geo['failures'] and not run['failures']
sections=[];mdrows=[];metricrows=[]
for family,variant,label in [('flat','single','Single flat'),('flat','double','Paired flat'),('trough','single','Trough')]:
 key=family+'_'+variant
 for height in [2,4,6]:
  cards=[]
  for grade in range(1,5):
   name=f'{family}_conveyor_g{grade}_{variant}_{height}m';r=m['assets'][name];img=f'{build.name}/godot/{name}-near.png';metrics=r['metrics'];links=''
   for suffix,title in [('reverse','Reverse'),('medium','Medium LOD'),('far','Far LOD')]:
    image=f'{build.name}/godot/{name}-{suffix}.png'
    if (review/image).is_file():links+=f' · <a href="{image}">{title}</a>'
   cards.append(f'<article><h3>G{grade} · TL{grade+1}</h3><a href="{img}"><img loading="lazy" src="{img}" alt="{label} G{grade} at {height}m"></a><p><a href="{build.name}/{name}.blend">Blender</a> · <a href="{build.name}/{name}.glb">GLB</a>{links}</p><small>{metrics["near"]["triangles"]:,} triangles · {metrics["near"]["surfaces"]} surfaces</small></article>')
   metricrows.append(f'| {label} | G{grade} | {height}m | {metrics["near"]["triangles"]:,} | {metrics["medium"]["triangles"]:,} | {metrics["far"]["triangles"]:,} |')
  ladder=f'{build.name}/godot/{key}-{height}m-ladder.png'
  sections.append(f'<section data-height="{height}"><h2>{label} · {height}m carrying height</h2><div class="row">{"".join(cards)}</div><details><summary>Common-scale grade ladder</summary><a href="{ladder}"><img loading="lazy" src="{ladder}" alt="{label} grade ladder at {height}m"></a></details></section>')
  mdrows.append(f'## {label}, {height}m\n\n![G1–G4](<{build/"godot"/(key+f"-{height}m-ladder.png")}>)\n')
page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Raised conveyors · 2m / 4m / 6m</title>
<style>body{{background:#172129;color:#edf1f3;margin:0;padding:28px;font:16px/1.5 system-ui}}main{{max-width:1800px;margin:auto}}a{{color:#9ad5ff}}h1{{margin-bottom:5px}}.row{{display:grid;grid-template-columns:repeat(4,minmax(260px,1fr));gap:14px;overflow:auto}}article{{background:#25313b;padding:16px;border-radius:12px}}img{{width:100%;display:block;border-radius:8px}}small{{color:#b9c8d2}}section{{margin:35px 0}}select{{font:inherit;padding:8px;background:#25313b;color:white;border:1px solid #789}}.rules{{padding:18px;background:#293c36;border-left:4px solid #99c6ac}}details{{margin:15px 0}}summary{{cursor:pointer}}.compare{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}</style>
<main><h1>Raised conveyors · 2m / 4m / 6m</h1><p>36 candidates: four grades × three heights × single flat, paired flat and trough.</p>
<div class="rules">Heights refer to the <strong>carrying surface above ground</strong>. All retain a 4m length and aligned input/output seams. Braced supports occupy space beneath the belt; these are not clear-span vehicle crossings.</div>
<h2>Height comparison · G3</h2><p>Left to right within each image: 2m, 4m, 6m, at the same scale.</p><div class="compare"><div><h3>Single flat</h3><a href="{build.name}/godot/flat_single-heights.png"><img src="{build.name}/godot/flat_single-heights.png" alt="Flat 2m 4m 6m"></a></div><div><h3>Trough</h3><a href="{build.name}/godot/trough_single-heights.png"><img src="{build.name}/godot/trough_single-heights.png" alt="Trough 2m 4m 6m"></a></div></div>
<p><a href="{build.name}/godot/flat_double-heights.png">Paired flat height comparison</a></p><label>Show carrying height: <select id="height"><option value="all">All heights</option><option value="2">2 metres</option><option value="4">4 metres</option><option value="6">6 metres</option></select></label>
{''.join(sections)}
<p>{geo['checks']:,} geometry checks and {run['checks']:,} Godot checks passed, across all 108 LOD combinations. Author visual review includes the height comparisons, 6m timber/alloy supports and paired grade ladder.</p>
<p>G1 timber and iron → G2 steel I-section posts → G3 alloy box posts → G4 heavier box posts and satin face plates. Single flat/trough carry regular goods; paired flat allows large goods. Very large goods never use belts. These raised models await visual approval; no raised route placement or height-changing machinery is installed.</p>
<p><a href="{build.name}/manifest.json">Source, texture and artifact hashes</a> · <a href="{build.name}/geometry-checks.json">Geometry checks</a> · <a href="{build.name}/godot/runtime-checks.json">Runtime checks and costs</a></p></main>
<script>document.getElementById('height').addEventListener('change',e=>document.querySelectorAll('section[data-height]').forEach(s=>s.hidden=e.target.value!=='all'&&s.dataset.height!==e.target.value));</script></html>'''
(review/'index.html').write_text(page)
md=f'''# Elevated conveyor review

[HTML review](<{review/'index.html'}>)

All 36 variants built at 2m, 4m and 6m absolute carrying-surface heights. Approved decks are rigidly raised, never scaled. Their original low support parts are replaced by grounded, anchored trestles. Four grades for each of single flat, paired flat and single trough; no double trough. Existing 4m length and horizontal footprint reservations retained. Ports remain at local Z ±2m, Y equal to the selected height. The trough keeps its constant-height frame sides and downstream-pointing G3/G4 covers.

The braced support bays are at most 2m high. G1 uses timber with iron collars; G2 steel I-section posts; G3 alloy box posts and knees; G4 heavier posts, satin face plates and stronger knees. Crossing diagonals are offset into separate planes and joined by spacers. The first build had two parallel end diagonals; the final build corrects them to an opposing X. These supports occupy the volume below the conveyor and do not promise vehicle clearance.

{geo['checks']:,} geometry checks passed across every editable asset/LOD: carrying plane, unscaled return loop, four grounded feet, envelope and belt intersections against fixed components (intentional return-idler contact excluded). {run['checks']:,} Godot checks passed: all 108 imports/LODs, size/envelope, named ports at four rotations, shader phases and cost ceilings. Primary-author visual review inspected height comparisons, the 6m timber/alloy structures and paired flat grade ladder. Structural load calculations, arbitrary cargo clearance and granular physics are not covered.

Each .blend contains only its own three editable LOD collections. GLBs retain three LODs and named ports. Shared material and texture hashes and Blender version are in manifest.json; Godot version is recorded in runtime checks. No paid image requests or child agents; exact token consumption is unavailable and recorded as null. The scoped source ledger identifies the reused base builders and new conveyor_supports helper.

Visual candidates only. No raised player-placement, height-change transitions, ramps, lifts, power balancing or transport simulation added in this pass. The previously approved ground-level trough is recorded separately in its approval.json. Construction of raised routes should later use the selected height as a port contract, with actual occupied supports included in collision/clearance decisions.

| Family | Grade | Height | Near triangles | Medium | Far |
|---|---|---|---:|---:|---:|
{chr(10).join(metricrows)}

{chr(10).join(mdrows)}
'''
(docs/'REVIEW.md').write_text(md)
sources=['tools/blender/elevated_conveyor_builder.py','tools/blender/conveyor_supports.py','scripts/conveyors/elevated_conveyor_visual.gd','tests/conveyors/elevated_conveyor_geometry.py','tests/conveyors/elevated_conveyor_review.gd','tools/package_elevated_conveyor_review.py','data/catalog/elevated_conveyor_visuals.json','docs/asset-workflow/reviews/elevated-conveyors/BRIEF.md']
(docs/'validation.json').write_text(json.dumps({'status':'awaiting owner review','build':str(build),'manifest_sha256':sha(build/'manifest.json'),'geometry':geo,'runtime':run,'sources':{p:sha(ROOT/p) for p in sources},'usage':m['usage']},indent=2)+'\n')
print(review/'index.html')
