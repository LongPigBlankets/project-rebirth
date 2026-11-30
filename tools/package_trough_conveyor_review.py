"""Package the trough ladder, runtime captures and reproducible evidence."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('build',type=Path);a=p.parse_args();build=a.build.resolve();review=build.parent;ROOT=Path(__file__).resolve().parents[1];docs=ROOT/'docs/asset-workflow/reviews/trough-conveyors'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=read(build/'manifest.json');geo=read(build/'geometry-checks.json');run=read(build/'godot/runtime-checks.json');assert not geo['failures'] and not run['failures']
cards=[];rows=[];mdcards=[]
for grade in range(1,5):
 name=f'trough_conveyor_g{grade}_single';root=f'{build.name}/godot/{name}';label=m['contract']['grades'][grade-1]['finish'];metric=m['assets'][name]['metrics']
 cards.append(f'<article><h2>G{grade} · TL{grade+1}</h2><p>{label}</p><a href="{root}-near.png"><img src="{root}-near.png" alt="G{grade} isometric"></a><p><a href="{root}-reverse.png">Low reverse view / frame</a> · <a href="{root}-medium.png">Medium LOD</a> · <a href="{root}-far.png">Far LOD</a></p><p><a href="{build.name}/{name}.blend">Editable Blender</a> · <a href="{build.name}/{name}.glb">GLB</a></p></article>')
 rows.append(f'| G{grade} | TL{grade+1} | {metric["near"]["triangles"]:,} | {metric["medium"]["triangles"]:,} | {metric["far"]["triangles"]:,} | {metric["near"]["surfaces"]} |')
 mdcards.append(f'![G{grade}](<{build/"godot"/(name+"-near.png")}>)')
html=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Trough conveyors · G1–G4</title>
<style>body{{background:#172129;color:#eff2f3;margin:0;padding:28px;font:16px/1.5 system-ui}}main{{max-width:1850px;margin:auto}}h1{{margin:0}}a{{color:#a0d7ff}}.row{{display:grid;grid-template-columns:repeat(4,minmax(285px,1fr));gap:16px;overflow:auto}}article{{background:#25313b;border-radius:12px;padding:18px}}article p{{min-height:48px}}h2{{font-size:23px}}img,video{{display:block;width:100%;border-radius:8px}}video{{max-width:1100px}}.rules{{padding:18px;background:#293b36;margin:25px 0;border-left:4px solid #9ac5ad}}.muted{{color:#b9c8d2}}</style><main>
<h1>Trough conveyors · G1–G4</h1><p>Single-width dry-bulk belts at TL2, TL3, TL4 and TL5. All preserve a 4m length and 0.8m transfer height.</p><div class="row">{''.join(cards)}</div>
<h2>Common-scale ladder</h2><a href="{build.name}/godot/ladder.png"><img src="{build.name}/godot/ladder.png" alt="Four conveyor grades at common scale"></a>
<div class="rules"><strong>Regular dry bulk only:</strong> ores, cereals and powders. No paired trough, large cargo or very large cargo.<br>The moving belt stays level. Raised frame sides with rounded lower corners form a constant-height U channel along the full length. G3/G4 chevron covers point towards the output; their capped collars provide for a future dust-extraction connection.</div>
<h2>Moving grain and ore samples</h2><video controls muted playsinline preload="metadata" poster="{build.name}/godot/frames/0048.png"><source src="{build.name}/bulk-motion.mp4" type="video/mp4"></video>
<p class="muted">Illustrative 0.22m/s motion, not a throughput claim or granular simulation. The samples remain on the belts throughout. Goods routing, loading/discharge machinery, bends and ramps remain separate work.</p>
<p>{geo['checks']:,} geometry/UV checks and {run['checks']} Godot checks passed. Rendered all grades at near, medium, far and reverse angles. Author review; not an independent engineering certification.</p>
<p><a href="{build.name}/renders/ladder-iso.png">Blender ladder</a> · <a href="{build.name}/manifest.json">Source/artifact hashes</a> · <a href="{build.name}/geometry-checks.json">Geometry checks</a> · <a href="{build.name}/godot/runtime-checks.json">Runtime checks and costs</a></p>
<p>Approved flat conveyors are now installed as eight placeable prototypes under <strong>Transport</strong>; goods simulation is still deferred. These trough models await visual approval.</p></main></html>'''
(review/'index.html').write_text(html)
md=f'''# Trough conveyor ladder

[HTML review](<{review/'index.html'}>) · [Motion](<{build/'bulk-motion.mp4'}>)

![G1–G4 isometric row](<{build/'godot/ladder.png'}>)

Four candidate straight belts, G1/TL2 to G4/TL5. Shared flat-kit frames, drives, materials and animation helper; a flat moving belt, full-length raised frame sides with rounded lower corners, and capped dust connections. Single width only; regular lumpy, granular or powder goods. No paired trough. The ground-centred pivot, 2×4m reserved footprint and 0.8m seam height stay fixed throughout. The 0.8m-wide belt stays flat at 0.8m. Stationary channel walls reach 1.13m; their 0.14m-radius lower corners leave 0.58m of exposed flat belt between them. The rim stiffener reaches 1.1375m. Both side profiles are identical from Z=-2m to Z=+2m. Dust hoods vary by grade within a 1.4m vertical envelope.

| Grade | TL | Near triangles | Medium | Far | Surfaces |
|---|---|---:|---:|---:|---:|
{chr(10).join(rows)}

{geo['checks']:,} geometry/UV checks and {run['checks']} runtime checks passed. Geometry tests cover belt surface intersections against other editable parts, excluding intentional return-idler contact; manifold topology; level carrying plane and identical raised-side profiles at both ends; UV travel forward on the carrying run and backward on return. Runtime tests cover every grade/LOD, size/form restrictions, dimensions, rotated ports, shader phases and budget limits. Actual renderer draw counts are in runtime-checks.json. Far LOD remains relatively detailed because its support geometry is retained; later mesh consolidation can reduce it.

Primary-author review inspected all four grade isometrics, the low reverse support views, G1/G4 detail, Blender ladder and the bulk animation. No unresolved belt/frame intersections were detected. Visual samples are lightweight preview props with explicit movement, not a granular solver. Plain rollers have no visible rotational markings or separate rotational physics. The dust necks are capped, not connected to active extraction.

Owner correction: raise the frame sides while keeping the rolling belt level, and maintain a constant U height end to end. This build removes the varying U-shaped moving belt and its cradles. The approved flat-kit belt and slider bed are reused; curved fixed sheets mount to raised frame posts. The sheets stop just above the belt and never enter the return loop. The full-length sidewall cross-sections are explicitly checked for equal height and shape at both ends. Dust hoods are supported outside the sidewalls. The preview goods again travel on the flat 0.8m carrying plane. G3/G4 covers are now chevron arrowheads pointing downstream (+Z), with extraction necks on the solid central portion and legs under the broad sides. Previous versions remain available for comparison.

Absolute capacity, power consumption, physical load simulation and continuous route construction remain deferred. Relative throughput multipliers 1/3/6/12 are inherited as design data, not balanced simulation. No installed trough entries until visual approval. Eight approved flat variants were installed separately and passed 136 placement/save-load/factory checks plus 911 catalog checks.

[Brief and engineering reference](BRIEF.md). No paid image calls or child agents. Exact token consumption is unavailable; usage ledger records null rather than guessing. Source/texture/artifact hashes are in the build manifest and validation.json.
'''
(docs/'REVIEW.md').write_text(md)
sources=['tools/blender/trough_conveyor_builder.py','tools/blender/flat_conveyor_builder.py','scripts/conveyors/trough_conveyor_visual.gd','scripts/conveyors/flat_conveyor_visual.gd','shaders/flat_conveyor_belt.gdshader','tests/conveyors/trough_conveyor_review.gd','tests/conveyors/trough_conveyor_geometry.py','tools/package_trough_conveyor_review.py','data/catalog/trough_conveyor_visuals.json','docs/asset-workflow/reviews/trough-conveyors/BRIEF.md']
validation={'status':'awaiting owner visual review','build':str(build),'manifest_sha256':sha(build/'manifest.json'),'sources':{f:sha(ROOT/f) for f in sources},'geometry':geo,'runtime':run,'artifacts':{str(f.relative_to(build)):sha(f) for f in build.rglob('*') if f.suffix in ['.blend','.glb','.mp4']},'usage':m['usage']}
(docs/'validation.json').write_text(json.dumps(validation,indent=2)+'\n');print(review/'index.html')
