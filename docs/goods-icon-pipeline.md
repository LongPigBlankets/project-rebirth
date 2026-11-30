# Goods icons and props: the 3D pipeline

This records how a good gets its inventory icon and its in-world prop from one 3D build, the
standard every such good shares, and the decisions taken on the first good built this way, Coal Gas
(30 November 2026).

![Coal gas icon beside the AI icons it was built from](asset-workflow/reviews/goods-icons-2026-11-29/coal-gas-icon-proof.png)

## Why

The AI-generated goods icons look good one at a time but drift as a set. A review of all of them on
29 November found four rendering styles (thick navy ink print, flat cel shading, airbrushed metal,
thin-line illustration) that mostly follow category lines, with no shared palette, line weight or
camera ([the same detail in four of them](asset-workflow/reviews/goods-icons-2026-11-29/rendering-detail-comparison.png)).
Building goods in 3D and rendering them through one fixed standard makes the set consistent
by construction. The same build also gives the small 3D model the game needs when goods sit on a
truck, in a warehouse or on the ground.

The AI icons remain the design reference: a good is modelled on its AI icon (shape, lighting,
marks), then rendered by the standard.

## Where things are

| Path | What |
| --- | --- |
| `tools/goods_icons/rebirth_standard.py` | The standard: camera views, light, canvas, line weights, ink, palette, reflections, stipple, style |
| `tools/goods_icons/parts/rebirth_parts.py` | Rig, materials and shared shapes (the gas bottle, its collar, printed marks) |
| `tools/goods_icons/parts/symbol_flame.json` | The flame mark, traced from the AI coal gas icon |
| `tools/goods_icons/goods/coal_gas.py` | One builder per good |
| `tools/goods_icons/render.py`, `export.py` | Icon: 3D passes, then stipple and ink in 2D |
| `tools/goods_icons/game_export.py` | Prop: light meshes at three levels of detail |
| `tools/goods_icons/preview_loads.py` | Proportion check: the prop loaded on the pickup |
| `tools/goods_icons/tools/` | `trace_symbol.py` (trace a mark from a 2D icon), `collect_ai_icons.py` (bring the AI set into the repo) |
| `tools/goods_icons/kit/` | The Carbon and Capital goods-icon kit, copied unchanged except one line (ink colour is read from the render contract) |
| `assets/goods/coal_gas.png` | The 512 px icon |
| `assets/goods/props/coal_gas_lod{0,1,2}.glb` | The prop |
| `art_source/goods_icons/kit/coal_gas/` | 2048 px masters in both styles, build metrics |
| `art_source/goods_icons/ai/` | The AI icons, latest version of each, with `manifest.json`, the prompt record and the style references |

Nothing in the game loads these yet. `scripts/good_icons.gd` still draws its vector placeholders;
wiring `assets/goods/` into it is separate work.

## Running it

From the repository root, with Blender 5.2 and Python 3 with Pillow, NumPy and SciPy:

```sh
blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/render.py -- <out> coal_gas
python3 tools/goods_icons/export.py <out>/coal_gas_raw.png <out>/coal_gas.png
blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/game_export.py -- <out> coal_gas
blender -b --factory-startup --python tools/goods_icons/preview_loads.py -- <out> <pickup_regular.glb> <previews>
```

`export.py` writes `coal_gas.png` (512 px, the game file) and `coal_gas_super.png` (2048 px, the one
to look at when judging linework). `RB_STYLE=stepped` in the environment switches style. An icon
takes about 8 seconds.

## The standard

Every value below is in `rebirth_standard.py` and applies to every good. Builders do not tune them.

- **Canvas.** 512 × 512 RGBA with 8% padding. The render is 2048 px and the 2D pass works at four
  times the final size and reduces once at the end. The kit draws ink from yes/no masks, so drawing
  it at the final size put pixel steps into every curve
  ([before and after](asset-workflow/reviews/goods-icons-2026-11-29/edge-smoothing-before-after.png)).
- **Camera.** Orthographic, in named views. `front` is head on, 10° above level, for most goods.
  `three_quarter` (35° round, 18° up) is for vehicles and other long objects; it renders but its
  reflections are not tuned yet. Rebirth does not use Carbon and Capital's isometric camera.
- **Light and reflections.** Fixed to the camera, so every view is lit the same way on screen.
  Glossy materials carry reflections of a few bar-shaped lights, each defined as a range of
  directions the surface faces. A bar therefore runs straight down a wall and curves in over a dome
  on any round object. The four bars and the relief line were measured on the AI butane canister.
- **Ink.** One navy, two weights: 4.5 px outer and 2.5 px interior on the 512 canvas. Thinner than
  Carbon and Capital's because Rebirth icons show at about 60 px on dark panels, where a heavy navy
  outline adds nothing.
- **Stipple.** Dots grow from nothing as a surface turns from the light, so they fade in. A second
  set between the first doubles the density in deep shade. Dots are ink on light materials and pale
  on dark ones. The inside of a hollow part is in shadow and carries dots.
- **Palette.** One named ramp per material.
- **Style.** `flat` gives one tone per material with every reflection in the paper cream.
  `stepped` adds a shade tone and a lighter relief tone. The owner leans to flat and wants to compare
  both on a more colourful good before settling; the committed game icon is flat.

## The gas bottle and Coal Gas

`rb_gas_bottle` is the shared squat gas bottle, measured on the AI butane canister: two deep domes
with a short wall between, a raised ring on each seam, a broad foot ring with two slots, a one-piece
collar and a valve with a ridged cap. Fuel Gas is the same part in yellow.

Decisions the owner made while Coal Gas was built, in the order they came:

1. Head on, about 10° up; not the isometric view.
2. Reflective body, reflections in the paper cream; dots that fade in, in two densities.
3. The butane canister's form and its straight bar lighting, not the taller form of the AI coal gas
   icon.
4. Collar built as on a real cylinder: one piece, continuous round the back, a gap at the front,
   tilted outward, its upper part standing out on the outside, with three identical hand holes cut
   through it (two at the sides, one at the back).
5. Collar, rings and foot in dark grey; body and crown in black; valve in light steel; rings raised,
   with relief.
6. Icons are judged at 2048 px; the 512 px file is the game asset.

## The prop

![Coal gas prop on the pickup](asset-workflow/reviews/goods-icons-2026-11-29/coal-gas-game-prop.png)

`game_export.py` builds the prop from the same dimensions and palette as the icon, but light: one
merged mesh per level of detail, coloured by vertex colour (no texture, one material, one draw
call), origin on the ground.

| Level | Triangles | What it keeps |
| --- | --- | --- |
| 0 | 755 | Every part; hand holes, foot slots and the flame painted on |
| 1 | 210 | Fewer sides, flush rings, plain collar, one cylinder for the valve |
| 2 | 54 | A six-sided silhouette |

All three load in Godot 4.6.2 as one surface with vertex colour as the base colour.

**Size and load (owner, 30 November).** The canister is sized to fit the pickup, not to real life:
0.53 m across the rings and 0.66 m tall (a real bottle of this form is about 0.30 to 0.38 m across).
The pickup's bay is 1.60 m wide and 2.05 m long inside, with 1.10 m between the wheel arches, so
three canisters touch across the clear floor and two between the arches. A full load is **ten, in
one layer**, in rows of 3, 2, 2, 3 from the cab, every canister touching its neighbours and facing
the same way. A quarter load is three. Two layers fit physically (20) but stand above the cab roof
and were rejected.

The bay was measured on `assets/vehicles/pickups/pickup_regular.glb`, which is on the
`machine-tool-g4-direct` line of work and not yet on `main`; `preview_loads.py` takes its path as an
argument. The previews are rendered outside the game with plain lighting. They check proportion,
not the game's look.

## The AI icons

![The AI icons, latest version of each](asset-workflow/reviews/goods-icons-2026-11-29/ai-icons-latest.png)

`art_source/goods_icons/ai/` holds one image per good for all 212 goods in the icon spec, collected
on 30 November: 194 generated icons at their current version (157 approved, 37 draft) and 18 goods
still standing on an older design or a style reference. `manifest.json` lists each good's source
file, version and status; `imagegen_prompts.json` is the prompt and reference record for
reproducing them. Superseded versions were not collected. To refresh after more icons are revised:

```sh
python3 tools/goods_icons/tools/collect_ai_icons.py "<Icons folder>" art_source/goods_icons/ai
```

## Adding a good

1. Pick its AI icon as the reference and measure it (proportions, where the highlights fall).
2. Reuse a shared part if one fits; otherwise add the shape to `rebirth_parts.py` with its
   dimensions in a table, in units of the object's own width.
3. Write `goods/<good_id>.py`: call `rb_setup(view)`, build, return `rb_contract(...)`.
4. Add the good to `GOODS` in `game_export.py` with its real width and how it loads.
5. Render, export, look at the 2048 px file beside the AI icon and at 60 px on a dark panel.

Tripo is not part of this for goods built from simple shapes. It may be useful for goods whose
shape is tedious to model (vehicles, engines): feed it a plain 3D-looking image, keep only the
geometry, and render that through the same standard.

## Not done

- No in-game capture: the prop has not been placed in a scene with the game's lighting.
- The game does not load `assets/goods/` yet, and no vehicle or building places props.
- Only Coal Gas is built. The style choice (flat or stepped) is open until a colourful good exists.
- The Carbon and Capital kit's review loop (an adversarial reviewer before the owner sees an icon)
  was not run on Coal Gas; the owner reviewed each version directly.
