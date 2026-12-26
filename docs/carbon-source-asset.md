# Carbon Source and Injection Lance (24 December 2026)

Both were built from scratch from the mockups the owner chose ("use the mixer drum and the silo"): 1960s to 1990s
equipment recovered after an apocalypse, mixed with wood, brick and forged metal. They were first
made for 6 x 6 m plots and rearranged the same day on 12 x 20 m, the size the owner set for the 80 x 80 m steelworks:
"might need a little adjustment for dimensions and arrangement, not a new mockup". Two drums side by side and a yard joined
by long pipes did not please: "don't use 2 concrete mixers for the carbon source but one larger one and a single tower", and
for the lance "just increase the size of things to fill the yard better instead of just random pipes and then nothing". Recipes, rates, costs and staffing did
not change; the plots and the ports did.

| Ports (tile from the north-west corner) | Carbon Source, 6 x 10 tiles | Injection Lance, 6 x 10 tiles |
| --- | --- | --- |
| Bulk coal in | 5, 0 north, 0.8 m | |
| Carbon | out: 0, 4 west, 1.2 m | in: 5, 4 east, 1.2 m |
| Air in | | 2, 0 north, 1.05 m |
| Lance | | out: 0, 9 south, 1.2 m |

Since 25 December the ports also move to a shared edge (docs/snap-pipes.md); at the places below nothing has to move.
Side by side, the lance to the west, the two carbon ports meet. Beside a 40 m chamber at (0, 0): lance at (14, -10) and
Carbon Source at (20, -10), both unturned; without a lance, the Carbon Source at (10, -6), turned three quarters. The
Electric Injection Lance is still on 6 x 6 m and needs a conveyor from a Carbon Source.

| | Carbon Source | Injection Lance |
| --- | --- | --- |
| Mockup, in `.asset-image/concepts/steelworks-g1/` | `salvage_drum-v1.png` | `salvage_tower-v1.png` |
| Model, in `assets/buildings/steelworks/salvage/` | `carbon_source_drum.glb` | `injection_lance_silo.glb` |
| Height | 11.1 m | 11.6 m |
| Triangles near / medium / far | 61,126 / 31,954 / 6,824 | 57,592 / 27,644 / 11,240 |
| Animation | `scripts/carbon_model.gd` | `scripts/lance_model.gd` |

## How they work

**Carbon Source.** One concrete mixer's drum, 11 m long and 6 m across, lies along the plot. Coal waits in a steel bunker
down the east side. A hand-turned auger lifts it to the hopper of the one tower, and a chute drops it into the drum's mouth. A
tractor wheel with a handle turns the drum by chain and gearbox, and steel balls inside grind the coal. Powder falls through
slots round the belly into a pan, and a short auger carries it to the outlet box at 1.2 m. Bagged powder is kept under a lean-to.
With one worker the first fifth of the cycle winds up coal and the rest turns the drum. With two, both go at once.

**Injection Lance.** Powder from the east inlet is lifted into a dented silo 5 m across, which stands on crane beams over an old
sand-blasting pot. Two leather and iron bellows, 6 m long, under a rocking beam driven by a lorry wheel, fill a wind box and a railway
tank wagon's barrel, where the north edge's air comes in too. The blast carries the powder in one straight pipe to the tail of the
lance, and a carriage on rails slides the 16 m lance through the sleeve in the south edge. The bellows are the game's Compressor
G1 ("Bellows, water-powered blower"), drawn large in the shape of its icon, so the lance also costs 2 Compressors. The bellows,
beam, wheel and carriage move only while the lance's status is "Blowing". The game still asks for no workers and no outside
air here.

## Rebuilding

- `tools/blender/salvage_textures.py assets/materials/salvage` draws the five finishes: chipped paint, galvanised sheet,
  rust, leather and old brick (2048 px, compressed on import, for the Heat Source). Their import settings need mipmaps on.
- `tools/blender/salvage_kit.py` holds the salvaged parts, and `salvage_steelworks_builder.py` the two machines. Run it in
  background mode on `art_source/furnace/furnace_g2.blend` with `-- --output assets/buildings/steelworks/salvage --only
  carbon` or `lance`. It stops if anything crosses the plot edge.
- `tests/carbon_asset_test.gd` checks size, plot, ports, open pipe ends, materials and every moving part.
- The old models stay in the project, unused.

## The earlier grinder model (replaced)

Update: the new [Process Chamber](process-chamber-asset.md) includes a native round
powder inlet. The adapter documented below is now only used with the legacy chamber.

The default `carbon_feeder` then used the approved rounded hopper, inclined manual
loading screw, enclosed grinder and narrow round powder screw feeder. Its 6×6m
footprint, catalogue ports, recipes, costs, buffer and staffing are unchanged.

### Runtime and source

- Runtime GLBs: `assets/buildings/steelworks/carbon/carbon_grinder.glb` and
  `carbon_chamber_adapter.glb` in the same directory.
- Editable Blender files and triangle metrics: `art_source/steelworks/carbon/`.
- Rebuild script: `tools/blender/carbon_builder.py`. Run Blender in background mode
  with `--python <script> -- --kind carbon_feeder --output <dir> --project <repo>`.
  Uses existing steel-builder helpers, ventilation curved-geometry helpers and the
  Carbon and Capital sprite kit; no Blender MCP was available for this build.
- `scripts/steel_factory.gd` chooses the new model; it adds the adapter only to the
  legacy chamber, which lacks its own round inlet.
- `scripts/carbon_model.gd` animates the controls from published recipe progress,
  called by the existing `world_view.gd` snapshot update. No per-frame timer.

### Mechanical interpretation

The loader handwheel has a shaft and supported reduction housing at the lower
end of the inclined screw. A transfer hood encloses the upper end and discharges
down into the hopper. The hopper neck feeds the grinder; an offset throat drops
powder into the delivery barrel clear of the rear drive bearing. The right drive
has counter-rotating gears and a distribution housing for the grinder/feed screw.

The output barrel is 0.13m outside diameter, with a 0.19m round coupling and a
recessed terminal flight. It is a short enclosed mechanical screw feeder, not a
pneumatic injector. No powder jet, loose Carbon pile, smoke or new gas supply was
added. The connection remains at 1.2m above ground and meets a new circular
adapter in the chamber's existing rectangular inlet. The legacy chamber housing
is retained; this is not a redesign of its interior or validated furnace engineering.

For one worker, the first 20% of the existing production cycle animates loading,
then grinding; two workers animate both controls. This is presentation only,
not an extra work requirement or new simulation phase. Blocked production stops
the animation. Existing perimeter worker slots remain; no exact-hand-contact IK
or new worker path between the controls was introduced.

### Performance

| LOD | Range | Carbon Source triangles | Chamber adapter triangles |
| --- | --- | ---: | ---: |
| Near | 0–40m | 13,796 | 448 |
| Medium | 40–100m | 4,788 | 256 |
| Far | 100m+ | 2,704 | 128 |

Eight opaque surfaces per Carbon Source including both moving controls and the
pinion, versus five in the legacy static model. The adapter adds one chamber
surface; the combined near chamber remains below 16,000 triangles. Geometry is
shared across instances. Exact renderer-managed LOD boundaries, retained mipmaps,
anisotropic filtering, no new lights or particle emitters. Carbon metal and brick
bind to existing ventilation/heat texture resources to share texture memory.
The GLBs retain embedded bakes for portable authoring. No FPS/thermal benchmark
was performed; increased near geometry and surfaces are an explicit art trade-off.

### Verification

All passing:

- Dedicated Carbon asset checks: 158.
- Carbon renderer checks: 41.
- Chamber renderer checks: 35.
- Connected compound and port feedback: 24.
- One-worker steel production integration: 30.
- Construction: 204.
- Shared steel assets: 384; legacy rollback variant: 396.

Checks include whole-assembly budgets and bounds, shared meshes/maps, mipmaps,
an open narrow powder coupling, preserved port height/rotations, animation during
loading/grinding/blocked states, construction completion, cold-start LOD boundaries,
adapter visibility and finished haulable Steel. Headless macOS runs emit a system
CA lookup warning after passing; rendered runs have no script errors.

Review corrections: hopper legs now contact the shell; the right brace no longer
crosses the gears; mill feet and neck meet the casing; the cramped upper pipe bend
became a discharge hood. The initial snapshot `progress` name collision was fixed
by using the established recipe-progress query. No independent review score claimed.

Actual Godot screenshots and logs:
`/Users/crisu/Documents/ChatGPT/Project Rebirth/carbon-build/previews/`.
`carbon_feeder-afternoon.png` shows both controls at 15:00 using game Balanced
lighting; front/back include an unscaled settler. `compound-carbon-connection.png`
shows the mated pipe. Concept history is in the adjacent `carbon-dream/` workspace
folder. The build reuses the earlier imagegen-authored metal texture; no new image
generation was used for this implementation.

The game no longer offers this older model: since 25 December 2026 each module has one model (`MODELS` in `scripts/steel_factory.gd`).
