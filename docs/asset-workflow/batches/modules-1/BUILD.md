# Phase 2: build instructions

Read `BRIEF.md` again first; its rules still apply. Address every critical and major finding in your `design-review.md` (update `design.md` where the design changes), then build.

## Builder skeleton

One asset per Blender run; the launcher passes `--kind <asset_id>`.

```python
"""<Family> candidate builder (see .asset-image/batches/modules-1/BRIEF.md). One asset per run."""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

def brick_retort(b):
    plate(b,'Setting_base',(0,.2,0),(7.6,.4,5.6),brick)
    ...

BUILD={'brick_retort':brick_retort,'alloy_retort':alloy_retort}
export_candidate(BUILD[SPEC['id']],{**port_markers(),'Charge_door':(-2.1,1.4,2.9)})
```

## Kit reference (`tools/blender/candidate_kit.py`; read it, it is short)

All coordinates are Godot metres (X east, Y up, Z south). Sizes passed to boxes are (x, y, z) extents.

- Contract: `SPEC`, `FAMILY`, `FACTORY`, `HALF_X`, `HALF_Z`, `port_position(port)`, `port_markers()`.
- Materials (renamed for your family's factory): `iron`, `brick`, `refractory` (stone), `blue` (painted shell), `dark` (soot), `wood`, `copper`, `concrete`, `ember` (emissive hot), `brown`, `roof`; `paint(name, rgb, roughness, metallic)` for a new unbound material. Prefer the bound ones: they carry the shared maps in game.
- Build primitives (`b` is one LOD; `b.lod` is 'near' | 'medium' | 'far'; `b.n` is a segment count): `b.box(name, p, size, m, tint=None, bevel=.01)`, `plate(b, name, p, size, m)` (bevelled box), `b.cyl(name, p, r, length, m, axis='y'|'x'|'z', n=None)`, `b.beam(name, p, q, width, m)`, `b.volume(name, points, faces, m)`, `b.lump(name, p, size, m)`, `b.duct(...)`, `surface(b, name, points, faces, m, smooth)`, `tube(b, name, points, radius, wall, m)`, `shaft(b, name, start, end, r, m)`, `gear(b, name, x, y, z, pitch, teeth)` (x-axis spur gear), `bolts(b, x, y, z, r, axis)`, `bearing(b, x, y, z)`, `coupling(b, x, y)`, `moving(b, group, pivot, fn)` (everything created inside `fn` joins the moving group).
- Grade accents (see `GRADE-LANGUAGE.md`): materials `safety_yellow`, `signal_red`, `cable_black`, `brass`, `cabinet_grey`, `beacon_green`, `beacon_amber`, `beacon_red`, `led_teal`, `stainless`, `robot_orange`, `glass` (the only transparent material allowed; keep panes thin and few), plus `glow(name, rgb, strength)` for new emissives. Helpers: `striped_cable(b, name, points, r)` (black cable with a yellow tracer), `hazard_band(b, name, centre, axis, r, width)` (yellow/black rings), `stack_light(b, name, base, lamps=('green','amber','red'))`, `fire_point(b, name, base, facing, extinguishers=1)` (the only fire-equipment form: a small post, red sign and extinguisher; no bucket boards or free-standing red tanks).
- Parts: `lod_pick(b, near, medium, far)`, `pipe(b, name, points, r, m, bend)`, `flange(b, name, centre, axis, r, thickness, bolts)`, `bolt_circle`, `annulus(b, name, centre, axis, inner, outer, depth)`, `spoked_wheel(b, name, centre, axis, r, rim_depth, rim_width, spokes)`, `handwheel(b, name, centre, axis, r)`, `valve(b, name, centre, pipe_axis, r, stem, stem_length, wheel_r)`, `gauge(b, name, centre, facing, r)`, `column(b, name, x, z, y0, y1, size)`, `i_beam(b, name, p, q, depth, width)`, `ladder(b, name, x, z, y0, y1, facing)`, `handrail(b, name, [(x, z), ...], y, height)`, `platform(b, name, x0, x1, z0, z1, y)`, `riveted_band(b, name, centre, axis, r, width, rivets)`, `pillow_block(b, name, centre, axis, shaft_r, foot_to=y)`, `belt(b, name, c1, r1, c2, r2, axis, width)`, `brick_pier(b, name, x, z, y0, y1, sx, sz)`, `circle_points`, `rounded_path`.
- `export_candidate(build, markers, pivots=None, parents=None, below_ground=(), omit_prefixes=('Internal_',), edge_tolerance=.02)` builds near/medium/far, asserts port markers match the spec, all transformed vertices stay inside the footprint and height, every moving group has a pivot, budgets and strictly decreasing LODs, then exports. Objects named `Internal_*` stay in the .blend but not the game model.
- LOD discipline: bolts, rivets, needles and small fittings only `if b.lod=='near'`; use `lod_pick` for segment counts; keep silhouettes and ports at every LOD.
- Retort family: static only (no `moving`). Power family: moving groups export as pivot-local meshes (`<Group>_near` under an empty named `<Group>`).
- Add your own asserts in the builder for mechanism checks (for example crank pin to connecting-rod length at sampled angles, gear centre distances, clearances).

## Commands (run from the repo root; every output folder must be NEW)

1. Build: `./tools/asset-build <asset_id> --output .asset-image/builds/<asset_id>-vN --execute`. On failure read `build.log` in that folder.
2. Blender views: `/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 --python tools/blender/review_render.py -- --glb .asset-image/builds/<asset_id>-vN/<asset_id>.glb --out .asset-image/batches/modules-1/<asset_id>/renders-vN --show-ports --views sw,ne,se,nw,top,south,east`. Add several `--glb` to see a family side by side (the Copper Retort is at `assets/buildings/retort/copper_retort.glb`).
3. Game preview (Godot, real map and lighting, in a project copy): `./tools/asset-preview <asset_id> --staging .asset-image/builds/<asset_id>-vN --output .asset-image/batches/modules-1/<asset_id>/preview-vN --execute`. It writes `review-sheet.png`, `captures/` (sw, ne, strategy and a lineup beside the existing buildings named in the spec), `candidate_asset_test.log` and `preview-report.json`. It must pass.
   Spec options for previews:
   - `"stand_in": "<kind>"` borrows an existing building's placement rules, e.g. `water_wheel` for the river bank.
   - `"preview_site": "river_crossing"` places the model across the flowing river. The long axis spans it bank to bank; buildings narrower than 4 tiles sit one tile in from the west bank.
   - Lineup entries `{"candidate": "<id>", "offset": [x, y]}` dress another candidate in place, e.g. a turbine under a dam. Stage it with `--also <id>=<build folder>`.
   - Footprints no catalog building has (4×2, 8×2, …) get a runtime-only stand-in automatically.
   - Lineup buildings that break placement rules are still shown, and the capture log warns.
4. Look at your renders and captures with the Read tool and judge them honestly against `reference-gallery/` (same camera framing as the game captures). Iterate until you would defend every part to an expert.

## Before reporting

Write `.asset-image/batches/modules-1/<asset_id>/self-review.md` with the fields of `docs/asset-workflow/review-template.md` (it is a self-review), including metrics, test results, the final build and preview folders, and unresolved items. Your final message: the build folder, preview folder and review sheet path for each asset, triangle counts, and open issues. An adversarial reviewer will then inspect your work; fixes arrive by message.
