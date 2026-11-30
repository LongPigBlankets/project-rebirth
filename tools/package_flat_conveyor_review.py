"""Review page, Markdown ladder and provenance for the first flat conveyor kit."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('build',type=Path);args=p.parse_args()
ROOT=Path(__file__).resolve().parents[1];build=args.build.resolve();review=build.parent;docs=ROOT/'docs/asset-workflow/reviews/flat-conveyors'
manifest=json.loads((build/'manifest.json').read_text());runtime=json.loads((build/'godot/runtime-checks.json').read_text());geometry=json.loads((build/'geometry-checks.json').read_text())
assert not runtime['failures'] and not geometry['failures']
cards=[];rows=[]
labels=['Canvas, timber and iron','Rubber, steel and gearmotor','Alloy, service covers and sensors','Sealed drum drive and refined guards']
for grade in [1,2,3,4]:
    name=f'flat_conveyor_g{grade}_single';double=f'flat_conveyor_g{grade}_double';record=manifest['assets'][name]
    render=f'{build.name}/renders/{name}-sw.png';assert (review/render).is_file()
    cards.append(f'''<article><h2>G{grade} · TL{grade+1}</h2><p>{labels[grade-1]}</p><a href="{render}"><img src="{render}" alt="G{grade} single flat conveyor"></a>
    <p><a href="{build.name}/godot/{name}-near.png">Game renderer</a> · <a href="{build.name}/godot/{name}-reverse.png">Reverse</a></p>
    <p><a href="{build.name}/{name}.blend">Blender</a> · <a href="{build.name}/{name}.glb">GLB</a></p>
    <h3>Paired large-goods route</h3><a href="{build.name}/godot/{double}-near.png"><img src="{build.name}/godot/{double}-near.png" alt="G{grade} paired flat belts"></a>
    <p><a href="{build.name}/{double}.blend">Blender</a> · <a href="{build.name}/{double}.glb">GLB</a></p></article>''')
    m=record['metrics'];rows.append(f'| G{grade} | TL{grade+1} | {m["near"]["triangles"]:,} | {m["medium"]["triangles"]:,} | {m["far"]["triangles"]:,} | {m["near"]["surfaces"]} |')
page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Flat conveyors · G1–G4</title><style>body{{background:#172129;color:#edf1f3;margin:0;padding:30px;font:16px/1.5 system-ui}}main{{max-width:1850px;margin:auto}}h1{{margin:0}}a{{color:#a0d7ff}}.row{{display:grid;grid-template-columns:repeat(4,minmax(280px,1fr));gap:18px;overflow:auto}}article{{background:#25313b;padding:18px;border-radius:12px}}h2{{font-size:22px}}h3{{font-size:17px}}img,video{{width:100%;border-radius:8px;display:block}}.muted{{color:#b9c8d2}}video{{max-width:1200px}}.rules{{padding:18px;background:#263c37;border-left:4px solid #93bda9}}</style>
<main><h1>Flat conveyors · G1–G4</h1><p>G1/TL2 → G2/TL3 → G3/TL4 → G4/TL5. Same 4m length and 0.8m carrying plane throughout.</p>
<div class="row">{''.join(cards)}</div><h2>Working belt motion</h2><p>G1 canvas and G4 paired rubber belts. Both lanes share one travel phase; the large sample spans them as one load. The four-second demonstration ends with both loads still on the belts.</p>
<video controls muted playsinline preload="metadata" poster="{build.name}/godot/frames/0048.png"><source src="{build.name}/belt-motion.mp4" type="video/mp4"></video>
<div class="rules"><strong>Regular goods:</strong> single or paired flat route. <strong>Large goods:</strong> paired flat only. <strong>Very large goods:</strong> no belts.<br>Grade does not override the clearance rule. Absolute goods rates and weight limits still need balancing.</div>
<h2>Common-scale game-renderer ladder</h2><img src="{build.name}/godot/ladder.png" alt="G1 through G4 flat conveyor ladder at common scale">
<p>{runtime['checks']} runtime checks and {geometry['checks']:,} geometry/UV checks passed. Three LODs per asset. Closed belt loops, clear return runs, mounted drives and bearing supports.</p>
<p class="muted">Appearance candidates, not installed transport simulation. This pass covers straight single and double modules. Corners, transfers, ramps and raised supports need their own follow-up pieces and cargo-clearance checks. Animation speed is illustrative, not a unit-rate claim.</p>
<p><a href="{build.name}/manifest.json">Source and artifact hashes</a> · <a href="{build.name}/godot/runtime-checks.json">Runtime results</a> · <a href="{build.name}/geometry-checks.json">Geometry results</a></p></main></html>'''
(review/'index.html').write_text(page)
md=f'''# Flat conveyors G1–G4 review

[HTML review](<{review/'index.html'}>) · [Motion demonstration](<{build/'belt-motion.mp4'}>)

Owner-requested grade/technology mapping: G1/TL2, G2/TL3, G3/TL4, G4/TL5. Canvas/timber/iron advances to rubber/steel/gearmotor, then clean alloy/sensors, then sealed drum drive and chamfered guards. Eight candidate assets: single and synchronized paired straight belt for every grade.

![Ladder](<{build/'godot/ladder.png'}>)

All grades preserve 4m length, 0.8m belt width per lane, 0.8m carrying height and input/output at local Z ±2m. Single footprint is 2×4m; paired footprint is 4×4m, with lane centres at ±0.45m. Larger goods bridge both synchronized lanes; no raised inner guard obstructs them. Very large goods are excluded regardless of grade. Footprints reserve drive/access space as well as belt geometry.

| Grade | Technology | Near triangles, single | Medium | Far | Surfaces |
|---|---|---:|---:|---:|---:|
{chr(10).join(rows)}

Review: primary author, not independent. Inspected Blender isometric/reverse and Godot near/medium/far/reverse plus actual rendered motion. {runtime['checks']} runtime checks passed: imports, dimensions, UV/Weathering channels, budgets, ports in four rotations, size gates and synchronized shader phases. {geometry['checks']:,} geometry/UV checks passed: actual belt-surface intersections against stationary components (intentional return-idler contact excluded), top-forward/return-backward UV direction. No unresolved belt/frame intersections remain under that check. It does not prove arbitrary cargo clearance or deformation.

Repairs: narrowed a motor mount to stay inside the fixed footprint, narrowed leg plates to clear the lower return, inset simplified pulley meshes inside their lower-detail belt arcs, exposed the adjustable foot screws, and added structural mounts/flanges to transfer lips and the G1 shaft guard. A geometry test initially read the build before its final file was written; the completed final build was rerun successfully. UV direction checks use height within the loop so inner belt faces are not mistaken for oppositely moving surfaces.

`scripts/conveyors/flat_conveyor_visual.gd` loads these candidates and controls belt travel explicitly; no elapsed-time shader means idle belts can stop. Both paired lanes share one surface and travel phase. `shaders/flat_conveyor_belt.gdshader` scrolls the canvas/rubber pattern around the closed loop. The preview payloads are illustrative boxes, not installed goods simulation; the clip ends before they leave the belt. Plain rollers have no visible rotational markings and no separate rotational physics in this pass.

Preserved relative throughput multipliers 1/3/6/12. Absolute unit-rate and shared weighted-load ceilings remain unbalanced. The 0.35m/s demo speed is separate from throughput. Single/shared inventory and weight rules remain in the [transport contract](../../../design/transport-contract.md).

Straight modules only for this review. Junctions, transfer mechanisms, ramps, elevated routes, power demand, costs, player placement, inventory transport and save/load remain follow-up work. No installation or gameplay throughput is claimed. Editable Blender sources and three-LOD GLBs are linked from the HTML page. Material image generation was procedural in Blender; no paid image requests or child agents were used.

Engineering references: [Dorner flat-belt end drive](https://advancedmotion.dornerconveyors.com/products/2200-series/2200-belted-conveyor/flat-belt-end-drive) informed the drive/bed arrangement; [Interroll transfer conveyor](https://www.interroll.com/products/lcp/lcp-transfer-conveyor) is reserved as a separate future transfer mechanism rather than a sideways-bent flat belt.
'''
(docs/'REVIEW.md').write_text(md)
digest=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
sources=['tools/blender/flat_conveyor_builder.py','scripts/conveyors/flat_conveyor_visual.gd','shaders/flat_conveyor_belt.gdshader','data/catalog/flat_conveyor_visuals.json','tests/conveyors/flat_conveyor_geometry.py','tests/conveyors/flat_conveyor_review.gd','tools/package_flat_conveyor_review.py','docs/asset-workflow/reviews/flat-conveyors/BRIEF.md']
validation={'status':'awaiting owner visual review','build':str(build),'manifest_sha256':digest(build/'manifest.json'),'sources':{f:digest(ROOT/f) for f in sources},'runtime':runtime,'geometry':geometry,'artifacts':{str(f.relative_to(build)):digest(f) for f in build.rglob('*') if f.suffix in ['.blend','.glb','.mp4']},'usage':manifest['usage'],'scope':'Eight straight visual assets, belt animation and size gates; not installed gameplay transport.'}
(docs/'validation.json').write_text(json.dumps(validation,indent=2)+'\n');print(review/'index.html')
