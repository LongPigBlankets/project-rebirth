"""Package runtime cable examples, direct image links and source provenance."""
import argparse
import hashlib
import json
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('build', type=Path)
args = p.parse_args()
root = Path(__file__).resolve().parents[1]
build = args.build.resolve()
review = build.parent
docs = root / 'docs/asset-workflow/reviews/cables'
tests = json.loads((build / 'test-results.json').read_text())
blender = json.loads((build / 'blender-checks.json').read_text())
capture = json.loads((build / 'capture-metrics.json').read_text())
contract = json.loads((root / 'data/catalog/cable_visuals.json').read_text())
assert not tests['failures']
cards = []
rows = []
for g, kv, count, span in [(1, 'unrated timber', 3, 26), (2, '100 kV', 5, 36), (3, '400 kV', 8, 48), (4, '800 kV', 20, 60)]:
    name = f'overhead-g{g}'
    cards.append(f'''<article><h2>G{g} supports · {kv}</h2><a href="{build.name}/{name}-near.png"><img src="{build.name}/{name}-near.png" alt="Black cables connecting G{g} pylons"></a>
      <p>{count} wires · {span}m example span</p><p><a href="{build.name}/{name}-side.png">Side view</a> ·
      <a href="{build.name}/{name}-medium.png">Medium LOD</a> · <a href="{build.name}/{name}-far.png">Far LOD</a></p>
      <p><a href="{build.name}/{name}.glb">GLB example</a> · <a href="{build.name}/{name}.blend">Blender example</a></p></article>''')
    rows.append(f'| G{g} | {kv} | {count} | {span}m | {blender["grades"][str(g)]["cable_triangles"]:,} |')
page = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cables · overhead and underground</title><style>
body{{margin:0;padding:32px;background:#172029;color:#ecf1f4;font:16px/1.5 system-ui}}main{{max-width:1800px;margin:auto}}
h1{{margin:0}}a{{color:#9dd7ff}}.row{{display:grid;grid-template-columns:repeat(4,minmax(270px,1fr));gap:16px;overflow:auto}}
article{{background:#242f38;border-radius:12px;padding:16px}}h2{{font-size:20px}}img{{width:100%;display:block;border-radius:8px}}
.pair{{display:grid;grid-template-columns:1fr 1fr;gap:20px}}.muted{{color:#bac9d2}}.rule{{background:#233b37;border-left:4px solid #80cbb6;padding:18px}}
@media(max-width:750px){{.pair{{grid-template-columns:1fr}}body{{padding:16px}}}}
</style><main><h1>Cables · one overhead finish</h1>
<p>Black wires follow the existing pylon clamps, with downward sag and spacers on the bundled phases.
G2–G4 include two thinner shield wires above the three phase groups.</p><div class="row">{''.join(cards)}</div>
<p class="muted">Individual views are framed for legibility, not at a common scale. These are support grades; the cable material is shared.</p>
<h2>Underground · thin light threads</h2><p>Below-ground routes use straight segments and sharp junctions, with a pale grey core and subtle halo.
The examples use 20kV solely to demonstrate an eligible route; this does not assign a voltage to G1 poles.</p>
<div class="rule"><strong>Underground requires a known voltage below 100kV.</strong><br>99.999kV accepted · 100kV rejected · 400kV rejected · 800kV rejected.</div>
<div class="pair"><a href="{build.name}/underground-threads.png"><img src="{build.name}/underground-threads.png" alt="Underground cable light threads"></a>
<a href="{build.name}/underground-top.png"><img src="{build.name}/underground-top.png" alt="Top view of straight underground routes"></a></div>
<p class="muted">Underground nodes are hidden by default. The review lowers the ground to expose their actual depth; a game terrain cutaway is not implemented here.</p>
<h2>Unequal endpoint heights</h2><a href="{build.name}/unequal-heights.png"><img style="max-width:1050px" src="{build.name}/unequal-heights.png" alt="Cable span connecting different support heights"></a>
<p>{tests['checks']:,} checks passed: exact imported clamp positions, four rotations, parallel-wire separation, three LODs and the strict voltage boundary.</p>
<p class="muted">Reusable visuals and validation are ready for review. Player placement, route persistence, clearance against terrain/obstacles and power-flow simulation remain integration work. Straight-line supports only; bends and transitions require appropriate support equipment.</p>
<p><a href="{build.name}/test-results.json">Tests</a> · <a href="{build.name}/capture-metrics.json">Capture costs</a> · <a href="{build.name}/blender-checks.json">Blender import checks</a></p></main></html>'''
(review / 'index.html').write_text(page)
md = f'''# Cable review

[Open the review](<{review / 'index.html'}>).

One black overhead cable finish connects matching phase/subconductor markers on the G1–G4 pylon ladder. Three phases throughout; G2–G4 add two shield wires. G3/G4 have spacers within each conductor bundle. Sag follows a parabolic visual approximation with exact endpoints, including unequal support heights. No new cable grade ladder.

| Pylon | Voltage | Total wires | Example span | Cable-only near triangles, excluding spacers |
|---|---|---:|---:|---:|
{chr(10).join(rows)}

![Overhead G3](<{build / 'overhead-g3-near.png'}>)

Underground routes use 44mm-diameter pale-grey light threads, versus the pipe overlay's 180mm body diameter. They use straight segments with sharp route vertices, no elbow fitting or pipe marker. A subtle wider halo reuses the existing underground pipe shader. Nodes retain their actual depth and start hidden; the review lowers its floor to expose them.

![Underground](<{build / 'underground-threads.png'}>)

The underground factory rejects unknown/non-finite/zero/negative voltage and **every voltage ≥100kV**. It accepts positive values strictly below 100kV. The 20kV underground examples are demonstration inputs, not a newly assigned G1 pole rating.

## Runtime API

`scripts/cables/cable_visual.gd` is the reusable source. `create_overhead(a, b, lod)` accepts dictionaries with `grade` and upright, unscaled `Transform3D` values. Transforms and underground path points use the returned node's parent coordinate system. Both supports must have matching grade and phase orientation along the same local line axis. Invalid requests return null; `overhead_error` describes why.

`create_underground(points, nominal_kv, overlay_visible=false)` calls the strict voltage validator before creating any mesh. `underground_error` is also available to future placement/load validation. The supplied path represents explicit route geometry, not a connection graph. Independent crossing paths are not implicitly electrically joined.

Cable meshes batch all conductors into one surface; bundle spacers add one surface. Near/medium/far reduce radial and longitudinal samples. The GLB and Blender files are static review snapshots; dynamic routes should be generated through the runtime helper.

## Verification and scope

{tests['checks']:,} headless checks passed, including endpoint identity, all four rotations, same-phase/other-phase wire separation, downward sag, malformed routes, mismatched grades and the exact 100kV boundary. The rendering harness separately compares wire endpoints with the actual imported pylon markers. Godot captures cover all grades/LODs, side views and unequal support heights. Blender independently imports the four GLBs and checks black non-emissive cable material, UVs and triangle cost. Author reviewed the renders; no independent agent review was used.

Visual implementation only: player placement, power flow, persistence, terrain occlusion/cutaway and terrain/obstacle clearance remain integration work. Span sag does not solve line tension or wind. No underground high-voltage exception exists in the helper. The limit is the owner's game rule.

## Reproduction

Run the headless `tests/cables/cable_visual_test.gd` with an output report path. Run `tests/cables/cable_visual_capture.gd` through `AGENT_GODOT_WINDOW=1 godot` with the approved pylon build directory and a fresh cable review directory. Run `tools/blender/cable_review_sources.py` in background Blender on that directory, then `tools/package_cable_review.py`. The accepted pylon source is `pylons/build-v2`; its anchors are recorded in `data/catalog/cable_visuals.json`.
'''
(docs / 'REVIEW.md').write_text(md)
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
sources = ['scripts/cables/cable_visual.gd','data/catalog/cable_visuals.json','shaders/underground_pipe_halo.gdshader','tests/cables/cable_visual_test.gd','tests/cables/cable_visual_capture.gd','tools/blender/cable_review_sources.py','tools/package_cable_review.py','docs/asset-workflow/reviews/cables/BRIEF.md','docs/design/buildings-and-modules.md']
manifest = {'status':'appearance review; runtime visual helper implemented','build':str(build),'sources':{f:digest(root/f) for f in sources},'artifacts':{f.name:digest(f) for f in sorted(build.iterdir()) if f.suffix in ('.glb','.blend','.png','.json')},'pylon_manifest_sha256':digest(review.parent/'pylons/build-v2/manifest.json'),'tests':tests,'godot_version':capture['godot_version'],'blender_version':blender['blender_version'],'usage':{'builder':'primary assistant','reviewer':'same primary assistant','child_agents':[],'image_api_calls':0,'exact_tokens':None},'repairs':['Explicit GDScript dictionary type after initial parse check','Prune inactive LOD meshes before assigning temporary material overrides to avoid renderer disposal errors','Reset review-only distance visibility after material setup so the selected pylon LOD remains visible'],'scope':'Visual helpers and strict underground voltage validation; no player placement or power flow integration.'}
(docs / 'validation.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(review / 'index.html')
