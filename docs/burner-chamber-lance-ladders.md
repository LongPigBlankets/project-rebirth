# Burner, Process Chamber and Injection Lance rungs

Nine metallurgy rungs installed after the owner approved them, in the shape of the retort ladder
(`docs/retort-ladder-assets.md`): placeable prototypes with no recipes. They take no inputs, make
nothing and need no operators; the status line and inspector say "Processing not configured".
Construction uses the normal 48-hour, two-builder system.

**Costs and research gates are provisional and need the owner's confirmation.** Costs rise with the
rung and follow the materials on show; research reuses the existing techs, with Weapon Repair (the
only tech past Modular Steelmaking) holding the two TL5 rungs.

| Kind | Name | Footprint | Research | Provisional cost |
|---|---|---|---|---|
| `burner_g1` | Burner G1 | 3×3 | Basic Furnace | 20 Brick, 5 Iron |
| `burner_g2` | Burner G2 | 3×3 | Modular Steelmaking | 15 Brick, 15 Iron, 5 Parts |
| `burner_g3` | Burner G3 | 3×3 | Modular Steelmaking | 15 Brick, 20 Iron, 10 Parts |
| `burner_g4` | Burner G4 | 3×3 | Weapon Repair | 25 Steel, 15 Parts, 10 Brick |
| `process_chamber_g2` | Process Chamber G2 | 5×5 | Modular Steelmaking | 30 Brick, 20 Iron, 20 Concrete |
| `process_chamber_g3` | Ultra High Temperature Process Chamber G3 | 5×5 | Modular Steelmaking | 30 Steel, 20 Iron, 15 Brick, 20 Concrete |
| `process_chamber_g4` | Ultra High Temperature Process Chamber G4 | 5×5 | Weapon Repair | 45 Steel, 20 Parts, 15 Brick, 20 Concrete |
| `injection_lance` | Injection Lance | 6×10 | Modular Steelmaking | 15 Iron, 5 Brick, 5 Parts, 2 Compressors |
| `electric_injection_lance` | Electric Injection Lance | 3×3 | Modular Steelmaking | 15 Steel, 10 Iron, 15 Parts |

## The line

Every burner puts its square heat outlet on the east edge at 1.05 m and every chamber takes heat on
the west edge at the same height, so **Burner → Process Chamber** docks on any rung. Each chamber
keeps the installed Process Chamber's five ports exactly (iron N 0.8, heat W 1.05, carbon N 1.2,
air E 1.05, molten S 0.8), so a rung drops into an existing module line; G3 and G4 add a south
coolant inlet at 0.65 m for the hood and the cover. Carbon and air have an
inlet each (24 December 2026). The lance now leaves at 1.2 m as carbon, so it docks with the north
carbon inlet, a Carbon Source docks with the lance, and Ventilation keeps the east air inlet. With
a 10 m chamber at (0,0) unturned: lance at (2,-10) and Carbon Source at (8,-10), both unturned.
They touch exactly, with no gap and no half tiles. The 20 m Ventilation, at (5,-2) turned half round, needs the
ground where that lance stands, so a 10 m chamber takes one or the other until it gets the 40 m plot. The Electric Injection Lance
keeps its 3×3 plot and takes its carbon from a Carbon Source by conveyor.

A lance blows in up to 4 Carbon an hour against 2 by trough and 1 by hand, and a chamber on Steel G1
works twice as fast with it. It makes no Carbon. One Carbon Source keeps it going at full speed.
See `docs/graded-tools-and-steelworks.md`.

Burners G2–G4 carry a flue outlet on the north edge at 3.2 m. G1 has none: its short stack is
visual only. Burner G4 takes oxygen instead of air, as gas at 1.05 m, so it can never dock with the
0.45 m fuel-gas line.

## Files and checks

- Runtime: `assets/buildings/power/burner_g{1..4}.glb` and
  `assets/buildings/steelworks/{process_chamber_g2,process_chamber_g3,process_chamber_g4,electric_injection_lance}.glb`. The Injection Lance is now `salvage/injection_lance_silo.glb`: see [its notes](carbon-source-asset.md).
- Metrics: `art_source/power/` and `art_source/steelworks/` `*_metrics.json`. The `.blend` sources
  stay in `.asset-image/builds/`, out of the repo.
- Builders read their contracts from `tools/candidates/{burners,process_chambers,lances}.json`.
- Runtime wiring: `scripts/power_factory.gd` (`SUPPORTED` accepts them, `BURNERS` / `CHAMBERS` /
  `LANCES` / `PROTOTYPES` group them) through `scripts/industrial_view.gd`,
  `scripts/industrial_modules.gd` and `scripts/world_view.gd`.
- Tests: `tests/metallurgy_ladder_test.gd` covers every rung — Production menu, research gate, all
  four rotations with every catalogue port on its marker, the burner → chamber → lance links, honest
  prototype status and save/load. `tests/port_heights_test.gd` measures the installed markers
  against the catalogue.

The chambers export moving groups (`Tilt`, `PourStream`, and `CoverLift` on G4) at their rest pose;
nothing animates them yet.
