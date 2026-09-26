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
| `injection_lance` | Injection Lance | 3×3 | Modular Steelmaking | 15 Iron, 5 Brick, 5 Parts |
| `electric_injection_lance` | Electric Injection Lance | 3×3 | Modular Steelmaking | 15 Steel, 10 Iron, 15 Parts |

## The line

Every burner puts its square heat outlet on the east edge at 1.05 m and every chamber takes heat on
the west edge at the same height, so **Burner → Process Chamber** docks on any rung. Each chamber
keeps the installed Process Chamber's five ports exactly (iron N 0.8, heat W 1.05, carbon N 1.2,
air E 1.05, molten S 0.8), so a rung drops into an existing module line; G3 and G4 add a south
coolant inlet at 0.65 m for the hood and the cover. The lance blows west at 1.05 m into the
chamber's east air inlet, so **Process Chamber → Injection Lance** docks as well.

Burners G2–G4 carry a flue outlet on the north edge at 3.2 m. G1 has none: its short stack is
visual only. Burner G4 takes oxygen instead of air, as gas at 1.05 m, so it can never dock with the
0.45 m fuel-gas line.

## Burner production (2026-09-23)

Burners make heat now (`scripts/burner_production.gd`, recipes `burn_coal_gN` and `burn_charcoal_gN`). The owner's rule
is that the Burner is the generalist and each rung keeps the fuels of the rung below; the game ships the fuels it can
make today and adds the rest with their producers:

| Rung | Fuels now | Heat per 8 h (fuel per 8 h) | Air | Planned fuels |
|---|---|---|---|---|
| G1 | Coal, Charcoal, Coke (incl. Petroleum Needle Coke, Coke G3) from storage; Coal Gas through the fuel pipe | 1 (1) | natural draught; the air inlet can stay open | Fuel Coal, Solid Biofuel |
| G2 | as G1 | 2 (1.5) | forced draught: a Ventilation with airflow docked on the air inlet | adds Fuel Gas, Methane through the fuel pipe |
| G3 | as G1 | 4 (2.25) | as G2 | as G2 |
| G4 | none yet | 8 (3.375), planned | oxygen through the oxygen pipe | every fuel above, in oxygen; waits for an oxygen supply (cryogenic air separation) |

Coke and Coal Gas were added on the owner's instruction (2026-09-23) ahead of anything that makes them: Coke comes from
the coker (Needle Coke from vacuum residue), Coal Gas from a Retort and Condenser, neither configured yet, so both
recipes sit in the known-gaps ratchet of `tests/catalog_validation_test.gd`. Coal Gas runs on G1-G3 although the
design table starts gas at G2: G1's model is a gas burner (redesign r3), and it is the only rung where a docked gas
supplier fits beside the air supply before pipes exist.

Quantities follow the doubling ladder of `docs/asset-roadmap/02-grade-ladders.md` and are provisional. Burners need no
workers. Heat fills a 12-unit buffer at the square east outlet; a docked Process Chamber draws from it as from a Heat
Source, and a Process Heat Recovery within 12 m takes what that chamber leaves. Pipe-only fuels (gases, oxygen) come
from the building docked on the matching pipe; solid fuel comes from settlement storage, as the Heat Source's does, so
no rung needs a fuel chute until conveyors exist. Tested in `tests/burner_production_test.gd` (23 checks).

Found while testing: on G2 and G3 the air inlet and the fuel pipe are neighbours on the north edge, so a 3x3
Ventilation docked on the air inlet covers the tile a docked gas supplier would need. Gas will reach those rungs by a
pipe run (1x1 pieces), not by a docked module, so this matters only if gas arrives before pipes.

## Files and checks

- Runtime: `assets/buildings/power/burner_g{1..4}.glb` and
  `assets/buildings/steelworks/{process_chamber_g2,process_chamber_g3,process_chamber_g4,injection_lance,electric_injection_lance}.glb`.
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
