# 7. Materials, surfaces, lighting and weather response

**Verdict.** Building surfaces are physically plausible but dry and static: every building material is a `StandardMaterial3D` with baked colour, normal and roughness maps, a per-object weathering tint and a runtime polish-and-paint pass, and none of them can react to anything. The terrain already has a wetness response (darker, smoother, more specular near the river) that buildings lack. Lighting is one sun, one moon, a procedural sky used only for ambient and reflections, thin depth fog, SSAO and two tonemap looks, with no notion of weather. Rain, clouds and snow therefore need four things: a weather state in the simulation, a lighting response driven the way the existing lighting looks are, one shared surface shader for buildings with per-material response parameters and per-building shelter state, and a rule that keeps the identity channels (silhouette, industry hue, port colours, emissives) untouched. The renderer decides the method: under GL Compatibility there are no decals, projectors, screen-space reflections or volumetric fog, so all surface response lives in the material shaders; per-instance uniforms are available on the 4.6 engine the project runs (they were not in 4.2 and 4.3), which makes per-building state cheap.

## 7.1 Materials and surfaces today

| Family | Linear albedo · roughness · metallic (source) | Maps | Runtime binding and tint | Used by |
| --- | --- | --- | --- | --- |
| Brick | (.23, .115, .065) · .90 · 0 (`steel_builder.py:18-23`) | `Pilot_Kiln_Brick` 1024 colour / 512 normal / 256 roughness, baked from a generated weathered-brick albedo (`docs/octagonal-heat-source.md`) | steel factory: `Steelworks_Masonry` from the kiln material with normal .10; power factory tint (.75, .70, .65); retort tint (.70, .66, .60) | heat source, burners, coking furnace, retort G2, furnace, shafts, boiler piers |
| Kiln / oven clay | (.86, .83, .80) tint over `Oven_Clay` 512 maps, roughness .98, normal .30 (`kiln_factory.gd:7-14`) | 512 | shared `Kiln_Brick` resource | kiln, oven, steelworks masonry base |
| Refractory / stone | (.19, .185, .165) · .90 · 0 | `Pilot_Chamber_Refractory` 1024/512/256 | tints (.52, .53, .51) power, (.55, .53, .50) retort | chamber linings, concrete pads, dam |
| Painted shell | white base · ~.55 · .2 | `Pilot_Chamber_BlueShell` | industry paint multiplier from `building_finish.PAINT` on any material whose name contains "Blue" | process chamber, casting, cooling, exhaust, candidates |
| Black iron | (.115, .14, .145) · .78 → polished .32 · .55, specular .9 | `Pilot_Steelworks_Iron` 1024 colour (image-generated worn cast iron) / 512 normal / 256 roughness | normal .14–.18; `polish_metal()` | ventilation, carbon source, boiler shell, fittings, shafts, generator |
| Timber | (.76, .735, .70) tint, roughness .95, normal .40 (`workshop_factory.gd:11-21`); power tint (.68, .61, .53), normal .16 | `Storage_Timber` 1024 colour / normal / roughness (red channel) | shared `Workshop_Timber`; storage and tent through `building_finish.TINTS` | storage, workshops, digsite, pump, water wheel, tent poles |
| Painted timber | timber grain × paint colour (0.60, 0.76, 0.81), roughness clamped .8–1 | timber maps | `shaders/painted_timber.gdshader` | pump |
| Copper | (.30, .13, .052) · .46 · .70 | retort 512 procedural colour / roughness-metallic / normal | as exported | retort G1 |
| Satin steel, coolant grey, chimney soot | metallic 1.0, roughness from packed ORM | 512 colour + `_orm` (condenser, coolant valve); 512×256 soot maps (chimneys) | polished at runtime; chimneys keep vertex albedo | condenser, coolant valve, exhaust chimneys |
| Tent plastic | tint (.95, .95, .95) | 1024 colour / normal / roughness | double-sided shadows | tent |
| Soot, ember, oxide, concrete | soot (.028, .023, .018) r 1.0; charcoal roof (.006) r 1.0; ember emissive (.65, .065, .004) × .65; oxide (.29, .125, .047) · .85 · .2 | none | as exported | roofs, hearths, hot parts |
| Accent kit | safety yellow, signal red (.26, .013, .010), cable black, brass (m .9), cabinet grey (.15, .16, .16), stainless (.72, .73, .74 · .22 · .9), robot orange, glass (alpha .25), beacons and LED emissives | none | unbound; baked at export | candidates from TL3 up |

Shared conventions: a `Weathering` vertex colour (per-object tint uniform in 0.78–1.13, `steel_builder.py:25-36`) is exported as colour data and enabled by `vertex_color_use_as_albedo` in every factory; anisotropic mipmapped filtering everywhere; roughness read from the red channel of a separate map or from a packed ORM; LOD meshes share materials; `polish_metal()` clamps roughness to .32 and raises specular to .9 on anything with metallic ≥ .5.

Bake: Cycles emission bakes of a three-octave 4D noise mapped through a torus so tiles are seamless, a colour ramp, a roughness ramp of ±.07 to ±.12 around the base value, and a bump-to-normal pass; resolutions 1024 / 512 / 256; "no light is baked in" (`heat_pilot_builder.py:1-70`). The image-generated albedos (worn iron, weathered brick) went through the same rebake.

Terrain surfaces (`shaders/ground.gdshader`, `meadow.gdshader`, `river.gdshader`, `river_debris.gdshader`): grass, meadow, soil, dirt, gravel and rock chosen by a baked mosaic, slope and height, with relief fading between 40 and 135 m; **shore wetness already implements a response model**: albedo × 0.53, roughness → 0.36, specular → 0.55 (`ground.gdshader:83-88`), and debris below the water line darkens × 0.52 with roughness .34 (`river_debris.gdshader:28-31`). The river has flow, foam, caustics, metallic .12 and roughness .21–.36. Grass sways with a global wind field and carries backlight.

What is missing or inconsistent:

1. **No response parameters.** Nothing describes how a surface behaves when wet, cold or snowed on; porous brick and polished stainless would darken identically.
2. **No state channel.** `StandardMaterial3D` cannot read a global weather uniform or a per-building shelter flag; a shader is required for any response.
3. **Roughness conventions differ** (red-channel map vs packed ORM), normal strengths range from .14 to .40, and the kiln's brick has three times the relief of the steelworks' brick under the same sun. Relief inconsistency reads as different materials.
4. **No occlusion or height maps** on buildings; the terrain surface maps carry AO in alpha, buildings rely on SSAO only.
5. **Weathering is a flat tint**, not a directional map: no rain streaks below ledges, no soot gradients above doors except the ones baked into the heat source albedo.
6. **Low roughness already means "wet".** Satin steel, stainless and the chimneys sit at roughness .22–.32; under a rain state every other material converges on them and the silver-equals-TL5 cue from document 03 weakens further.
7. **Only fire is self-lit.** Ember, beacons, LEDs and hot baths are the only emissives; there are no lamps or windows, so buildings have no night or overcast identity of their own.

## 7.2 Lighting today

| Element | Value | Source |
| --- | --- | --- |
| Sun | `DirectionalLight3D`, angle (hour − 6)·π/12 between 06:00 and 18:00, energy .95·daylight^.7, colour `fff3dd` → `ffbc82` at golden hour, 4 shadow splits (2 optional), 230 m, 4096 px map (2048 optional), bias 0.5–1.5 with normal bias 2 and reverse cull | `scripts/lighting_controller.gd:37-40,58-70`, `scripts/world_view.gd:94-103` |
| Moon | `b7ccef`, energy .55 at night, no shadows, specular .25, fixed direction | `lighting_controller.gd:24-30,65-67` |
| Sky | `ProceduralSkyMaterial` feeding ambient and reflections only; background is a flat colour (`BG_COLOR`, `263449` → `99adb6`); top `566b89` → `789caf`, horizon `78879d` → `ced7d7` with a golden lerp, energy .95–1.1 | `:31-37,73-84` |
| Ambient | sky contribution .3 → .75, energy 1.05 → .58, colour `8e9fba` → `d2dfe5` | `:69-72` |
| Fog | depth fog, density 0.0004, sky affect .15, light colour `354259` → `a6b6bc`, energy .35–.4 | `:47-49,75-77` |
| Tonemap | ACES, exposure 1.0 (1.35 at night), white 6.0; looks: AgX variants with sun .72–.86, fill 1.12–1.22, exposure 1.10–1.16, terrain saturation .68–.82 | `:41-43`, `scripts/lighting_looks.gd` |
| SSAO | radius .7, intensity 1.15, power 1.25, detail .25, optional | `:44-46`, `scripts/shadow_settings.gd` |
| Local lights | hearth `OmniLight3D` `ffac65` range 3.5, energy .85 while producing (kiln, furnace, oven); campfire 5 m, 1.3 × frame intensity; cache flash | `scripts/world_view.gd:415-426,548-550`, `scripts/campfire_model.gd` |
| Time rules | above 2× the sun is fixed at noon; pause freezes; night blends at dawn and dusk | `lighting_controller.gd:53-55`, `docs/settlement-systems.md` |
| Camera | fov 42, distance 14–270 m, tilt 0.4–1.35 rad (23°–77°), default tilt 0.85 rad (49°) at 90 m | `scripts/camera_controller.gd` |

Observations:

1. **The visible sky is a flat colour.** Because `background_mode` is `BG_COLOR`, clouds can only be seen through their effect on light, shadow, fog and the ground, which is the right emphasis for a camera that looks down at 23°–77°; a real sky dome only matters at the flattest tilt near the horizon.
2. **Metal sheen depends on the sun.** The polish pass and the reflectivity study work because the sun gives a highlight and the sky gives a reflection. Under overcast, both flatten and TL5 stainless will read as cabinet grey; an overcast state needs a floor on directional energy and a brighter, grey sky for reflections.
3. **Fog is thin and depth-only.** Rain haze and snow needs height-aware fog at 5–10× the current density, which the renderer supports.
4. **No cloud shadow mechanism exists** and light projectors are unavailable in Compatibility, so cloud shadows must be a scrolling world-space texture sampled in the ground, grass and building shaders.
5. **The looks system is the template**: presets recompute from the baseline each time, apply while paused, and are stored in `graphics.cfg`. Weather states should be a second table of the same shape, multiplied onto the look rather than replacing it.
6. **Shadow bias is tuned for the current sun path.** Seasons with a lower winter sun will need the existing adaptive bias extended, not new tuning per asset.

## 7.3 What the renderer allows

Godot 4.6.2, `gl_compatibility` (`project.godot`). From the 4.7 renderer comparison and class references, checked 2026-09-18:

| Feature | Compatibility | Consequence |
| --- | --- | --- |
| Decals | not supported | no projected puddles, snow patches or drip stains; everything is in the material shader |
| Light projectors | not supported | no cloud-shadow cookie on the sun; use a global texture in shaders |
| Screen-space reflections, SSIL, SDFGI, VoxelGI, volumetric fog | not supported | wet reflections come from the sky and specular only; no light shafts |
| Depth and height fog, glow, adjustments, colour correction, SSAO, MSAA 3D | supported | atmosphere and overcast are cheap |
| ReflectionProbe | supported, 2 per mesh | bleeds terrain without render layers (`reflectivity-analysis/report.md`); avoid |
| GPUParticles3D | supported except trails, SDF collision and `emit_particle()`; CPUParticles3D always | rain and snow fall as particles around the camera |
| Per-instance shader uniforms | not supported in 4.2 and 4.3; supported from 4.4 (no note in the 4.4 and 4.6 docs; 4.6 only warns about indexing texture arrays); scalars and vectors only, at most 16 per shader | per-building shelter, heat, paint and enclosure state without one material per building |
| Global shader uniforms | supported | one weather block for every shader |
| Sky shaders | supported | cloud cover on the dome when needed |

## 7.4 The principle: identity channels stay, response channels move

Weather must change how a building looks without changing what it is. Split every material into two sets of channels and let weather touch only the second.

**Identity channels (fixed, or clamped to a floor):** silhouette and tall element; industry paint hue and saturation (luminance may drop, chroma may not); port class colours and fittings (document 08); emissives (ember, hot bath, beacons, LEDs, stack light); TL accents (safety yellow, signal red); UI badges and labels.

**Response channels:** albedo luminance (wet darkening), roughness and specular (wet gloss), snow coverage, drip and streak masks, ground and roof cover, sky, sun, fog and ambient.

Per-material response parameters (added to `style_tokens.materials`, template updated):

| Material class | `wet_darken` (albedo ×) | `wet_roughness` (target) | `snow_hold` | Notes |
| --- | --- | --- | --- | --- |
| porous: brick, refractory, concrete, timber, clay, soil | 0.55–0.65 | 0.35–0.45 | 0.8 | matches the terrain's shore response so buildings and ground agree |
| painted steel (the paintable shell) | 0.85 | 0.25 | 0.5 | luminance only; hue preserved |
| black iron, cast iron | 0.80 | 0.30 | 0.4 | |
| copper, brass | 0.90 | 0.20 | 0.3 | |
| satin steel, stainless, glass | 0.95 | 0.15 | 0.2 | almost unchanged, so silver stays silver |
| soot, charcoal | 0.90 | 0.60 | 0.6 | never glossy |
| accents and port bands | 0.90 | unchanged | 0.0 | identity |
| emissives | unchanged | unchanged | 0.0 (heat melts snow) | identity |

Snow rules: coverage grows on faces with world normal y > 0.6, weighted by `snow_hold`, a world-space noise so cover is patchy, and a height bias so tops fill first; a per-building `heat` instance uniform (from `phase_state`) melts snow within the hot radius, which turns snow into a **production cue**: a working furnace is the dark building in a white yard. Snow only sits on up-facing surfaces, so vertical faces keep the industry paint and ports, and the silhouette from the strategy camera is unchanged apart from a white cap that emphasises the tall element.

Wet rules: the wet factor is a global uniform that rises during rain and decays after it; darkening multiplies RGB uniformly (chroma preserved); roughness lerps toward `wet_roughness`; specular rises toward .55 as on the terrain; a vertical streak mask (`1 − normal.y` × a noise band below ledges) adds drips at 30 % strength on porous materials only.

Overcast rules: sun energy × 0.35 with a minimum directional term so highlights survive, ambient energy × 1.3 and ambient colour toward grey, sky top and horizon toward `9aa3ab`, fog density × 3, saturation × 0.9 through the existing look multiplier, shadow contrast down.

Legibility under weather: re-run the document 03 legibility test in every state; pairwise industry ΔE stays ≥ 25 in overcast and rain (chroma is preserved), and ≥ 20 in snow measured on vertical faces only; body luminance band widens to 0.10–0.60 in rain; accent and port pixel minimums are unchanged because they are identity channels.

## 7.5 Options to iterate

The owner asked for a couple more options to try. Five are viable on this renderer; they differ in where the response lives.

**Option 1 — Environment only.** Weather changes sky, sun, fog, adjustments and the terrain shader (which already has a wetness path) plus precipitation particles; building materials stay `StandardMaterial3D`. Cost: one preset table and two shader uniforms. Identity: perfect. Responsiveness: poor; buildings read as dry cardboard in a wet world. Useful as the first milestone and as the driver for the others.

**Option 2 — Shared building surface shader (recommended core).** Convert the shared materials to one `building_surface.gdshader` generated from the equivalent `StandardMaterial3D` code plus a `weather.gdshaderinc` include. Per-material constants: `porosity`, `wet_darken`, `wet_roughness`, `snow_hold`, `metal`, `paintable`, `identity`. Global uniforms: `wet`, `snow`, `freeze`, `wind_dir`, `cloud_shadow` texture and offset. Instance uniforms: `sheltered`, `heat`, `paint_rgb`, `enclosed_ambient` (document 08). Cost: one shader, factory rewrites (they already rebind maps by name), a few mixes per pixel. Responsiveness: high; identity preserved by the channel rules and tested by the gallery captures. This also absorbs the industry paint and metal polish into data, which document 03 wants anyway.

**Option 3 — Baked weather variants.** Bake dry, wet and snow map sets per material (three × 46 maps) and crossfade. Art-directable and predictable, but it still needs a shader to blend two sets, adds roughly 30 MB per state, and cannot express partial or heated snow. Worth keeping only as a far-LOD simplification if option 2 ever costs too much at distance.

**Option 4 — Overlay geometry.** Builders emit `Snow_near/medium/far` cap meshes per module (ledges, tops, tall elements), toggled and scaled by the snow uniform; and drip lips under eaves. Most controllable look, exact caps where an artist wants them, no shader magic; costs 10–20 % more triangles per asset and builder work per module. Recommended as an add-on for roofs (document 08), the dam crest and other capstone pieces where snow depth matters, not for every module.

**Option 5 — Precipitation and atmosphere.** `GPUParticles3D` rain and snow in a box that follows the camera (no trails needed), height fog for rain haze and snow glare, a sky-shader cloud layer only if the flat background is ever replaced, a scrolling cloud-shadow texture sampled by world XZ in the ground, grass and building shaders, and puddles as roughness on flat ground tiles from the mosaic's dirt channel. Cost: one particle system, one texture, small shader additions.

Recommendation: **2 + 5 as the base, driven by 1's preset table, with 4 for roofs and capstones.** The way to iterate is to make weather a capture dimension: add a `--weather clear|overcast|rain|snow` argument to `tests/lighting_render_test.gd` and `tests/asset_preview_capture.gd` and regenerate the reference gallery per state, then judge and tune the token values in one place.

## 7.6 State and data

- `world_state.weather`: `{kind: clear | overcast | rain | snow, intensity 0–1, wet 0–1, snow_cover 0–1, temperature_c, wind_deg}` advanced on simulation ticks, saved, and published in the snapshot; the view maps it to global shader uniforms and to the weather preset. Transitions follow the lighting rules: interpolated at 1× and 2×, snapped at higher speeds, frozen on pause.
- `style_tokens.weather`: the preset table (environment multipliers per kind) and the per-material response defaults; `style_tokens.materials[*].weather_response` overrides per material.
- Seasons are implied by the design (winter heating, seasonal clothing, summer cooling) and slot in later as a slow driver of `temperature_c` and the sun's declination.
- Gameplay hooks the visuals should not invent: shelter (document 08) sets `sheltered`; production `phase_state` sets `heat`; nothing else.

## 7.7 Tests and workflow

- `tests/weather_render_test.gd`: the lighting fixture at 09:00 and 21:00 in each weather kind; captures the reference-gallery kinds; asserts uniforms reach the materials, sheltered buildings stay dry, hot buildings clear their snow, and frame time stays within the lighting test's budget.
- `tests/legibility_test.gd` (document 03) gains a weather dimension with the thresholds above.
- `tests/shadow_menu_test.gd` and the graphics menu gain a weather preview toggle for QA only; the player never chooses weather.
- Builders: no change for option 2; option 4 caps are validated like any moving group (bounds, LODs).

## 7.8 Order of work

1. Material consolidation and tokens first (document 03 §3.9), because the shader in step 3 binds by shared name.
2. Weather state, snapshot field and preset table; environment response and precipitation particles (options 1 and 5); gallery captures per state.
3. `building_surface.gdshader` with the response include and instance uniforms; convert the factories; keep `StandardMaterial3D` for placeholders.
4. Ground and grass shaders: global wet and snow uniforms, cloud shadow, puddle roughness.
5. Legibility test per state; tune tokens.
6. Snow caps and drip lips for roofs, dam and capstones (option 4) when document 08's enclosures exist.
