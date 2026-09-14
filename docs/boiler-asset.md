# Internally fired boiler and Steam

The existing `boiler` building now uses an internally fired horizontal shell with a west-facing fuel opening, dry firebox inside the water jacket, rear smokebox and separate chimney. Low brick piers support the vessel; there is no separate oven underneath. An independent internal water-heating coil supplies the hot-water outlet. Valve handles, level indication, pressure instruments, a separate relief fitting and blowdown distinguish the functional circuits.

This is a game asset, not a buildable pressure-vessel specification. The conceptual layout follows [shell-boiler principles](https://www.spiraxsarco.com/learn-about-steam/the-boiler-house/shell-boilers) and [boiler fittings](https://www.spiraxsarco.com/learn-about-steam/the-boiler-house/boiler-fittings-and-mountings). It does not simulate pressure, thermal efficiency or certified safety systems.

## Ports and production

Unrotated layout, matching exported model anchors:

| Port | Direction | Height | Class |
| --- | --- | --- | --- |
| Fuel in | West | 1.30 m | Bulk |
| Water in | South | 1.05 m | Liquid |
| Steam out | West, offset from fuel | 3.08 m | Steam |
| Hot water out | North | 1.05 m | Hot water |

The two dials and guarded level column now face west on the fuel-entry end, above and beside the fire door. Steam still leaves the crown but the raised header exits west, offset north of the loading tray with separate supports. Its catalogue port and selection-panel guidance match the new outlet.

Ports rotate with the building. Two worker stands and entry access avoid the external connector cells. The existing 6 × 4 m footprint, construction cost, save ID and normal production system are retained; a boiler is connectable but is not also processed as an industrial module.

Steam is a separate mass good measured in kg, with a Process Steam grade and its own icon. Its catalogue recipes appear in the goods graph. It cannot be carried by settlers, carts or conveyors. Pipe/building-connection compatibility is authored for future consumers.

Four selectable recipes each take eight baseline work-hours:

- 2 water + 1 coal → 2 hot water (existing recipe ID retained).
- 2 water + 2 wood → 2 hot water.
- 2 water + 1 coal → 2 Steam.
- 2 water + 2 wood → 2 Steam.

These are provisional game-balance quantities, not a thermodynamic calculation. Choosing one product avoids duplicating the same feedwater into two full outputs. Existing workforce bonuses still apply.

**Current limitation:** inputs and hot water use settlement storage. Steam stays in an 8 kg local inventory buffer, counted in the resource ledger and preserved by save/load. A full buffer blocks further work and consumption with an explanatory status; selecting hot water still works. Steam consumers and automatic pipe transfer are not implemented. The selection panel states this explicitly. The ports do not imply a working fluid network.

## Asset and performance

- Canonical builder: `tools/blender/boiler_internal_builder.py`; reuses geometry/material/export helpers from the retained `boiler_builder.py`.
- Editable source and metrics: `art_source/boiler/` (excluded from game imports).
- Runtime: `assets/buildings/boiler/coal_boiler.glb`, loaded through `scripts/boiler_factory.gd`.
- Three opaque LOD meshes: 12,982 / 6,358 / 3,750 triangles; six surfaces each.
- Shared existing textures and mipmaps; no new per-frame script, live light or particle system.
- Internal fire tubes and exchanger coil remain in the editable source but are omitted from the runtime mesh.
- The initial steam conversion backups are under `boiler-steam-pass/backups/`; the subsequent entry-face revision backups are under `boiler-entry-pass/backups/` in the staging workspace.

## Verification

- `steam_boiler_test.gd`: additionally checks both entry-face dial anchors and the west-facing steam outlet, alongside four port rotations, matching, workforce access, exact production, buffer limits, product switching, accounting, null buffer initialization and save/load.
- `boiler_asset_test.gd`: 78 checks, zero failures, including bounds, LODs, controls and original hot-water production.
- `recipe_row_test.gd`: 90 checks, zero failures.
- `schema_test.gd`: 1,033 checks, zero failures.
- `boiler_render_test.gd`: two-angle Godot render.
- `boiler_game_render_test.gd`: actual game-scene render and replacement of all placeholder meshes, passed.

The older `site_access_test.gd` could not complete: its unfunded, non-scenario workshop placement returns null before it reaches the boiler assertions. Its fixture also assumes an unlimited-capacity tent. This unrelated historical fixture was not changed. Temporary render/test worlds do not overwrite player saves.
