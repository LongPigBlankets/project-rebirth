# Ventilation, grade 1

A salvaged blower as tall as a house, on 20 × 20 m, turned by an electric motor. Built 24 December 2026 from the mockup
`.asset-image/concepts/steelworks-g1/ventilation_pedal_blower-v1.png`. The owner then changed the drive: "This one can use a
motor", "Or power from a nearby water mill but the cables don't need to be shown other than the motor driving them". So the
mockup's bicycles and lorry were left out. On 25 December the owner replaced the part about cables: "Ventilation g1 should be
powered by electricity and add a water wheel /water turbine g1 and a power generation chain with cables connected to the
ventilator". See `power-lines.md`.

## What stands on the plot

- **The blower.** A snail-shell casing of off-white plate in a rusty cage, 11 m high. Air enters through the red bell on the south
  side, into the middle of a paddle wheel 6.4 m across. Fourteen blades, cut from lorry doors and road plates, stand edge-on to the
  shaft and throw it outwards. The shell widens the way the wheel turns, and its outlet leaves along the bottom, to the east.
  (The mockup had a propeller in the intake, which would have blown against the back wall; the owner asked, and had it replaced.) The shaft lies on yellow frames, with a platform for greasing.
- **The motor**, front right: out of a mine's winding house, on a steel bed, with its switch cabinet and a 5.5 m mast where the cable lands. A flat belt turns the blower.
- **The bed for an Engine**, front left, with a fuel tank and a belt of its own. The Engine appears when one is installed.
- **The smoke main**, a line of road culverts, runs up the east side, rises, and enters an old grain silo high up and off its
  middle, so that it swirls and drops its soot into the funnel. It leaves through the roof and comes down to the north edge. A jet
  of the blower's air joins that pipe at a slant and draws the smoke along. The main's south end and a stub on its east side are
  blanked off for now.
- A workshop, a spare fan wheel and spare culverts fill the west and north.

## How it works in the game

- Plot 10 × 10 tiles. **Air** leaves on the east side, tile (9, 5), at 1.05 m, for a Process Chamber or a Basic Furnace.
  **Smoke** leaves on the north side, tile (8, 0), at 3.2 m, for an Exhaust.
- Beside a chamber at (0, 0): Ventilation at (20, 0) turned half round, Exhaust Chimneys at (20, 10) turned half round.
- **No workers.** The motor takes 5 kW by cable from a Magnetic Generator (`power-lines.md`). The settlement's pool of electricity
  does not reach it. One Water Wheel (10 kW) with one Magnetic Generator (8 kW) is enough. 5 kW is a provisional figure.
- Short of electricity it turns slower: half the electricity, half the air. With none it stands still, and so does the chamber.
- An Engine from Storage takes over from the motor. It then needs no electricity, and for now burns no fuel.
- The cost is unchanged: 10 Bricks, 10 Iron, 10 Concrete Blocks. The motor counts as part of the salvage.

`industrial_modules.gd` (`fan_draw`, `tick`) holds the rule, `power_lines.gd` `feed` brings the current,
and `motor_kw` in `buildings.json` sets the figure.

## Files

- Builder `tools/blender/ventilation_blower_builder.py`, on `tools/blender/salvage_kit.py`; the command is in its first lines.
- Model `assets/buildings/steelworks/salvage/ventilation_blower.glb`; movement `scripts/ventilation_blower_model.gd`.
- Moving parts: `VentilationRotor`, `VentilationMotorWheel`, `VentilationEngineWheel`; `MountedEngine` is shown or hidden.
  The blower takes about 4 s to reach full speed and 9 s to stop. It turns anticlockwise from the front, towards its outlet.

| Distance | Triangles, with the Engine |
| --- | ---: |
| Near, 0–40 m | 84,316 |
| Medium, 40–100 m | 30,848 |
| Far, 100 m on | 13,858 |

The model from the 6 m plot can no longer be chosen in the game.

## Checks

`ventilation_asset_test` covers the plot, pipe ends, triangles, movement and which way the blades push; `industry_test` the electricity and the Engine; `power_line_test` the cables;
`steel_chain_test` and `found_chamber_test` a day of steelmaking with it. The effect on the frame rate was not measured.

## Not done

- Grades 2 and 3 keep their 6 m plot and still do nothing, so upgrading in place is not possible yet.
- Furnaces and Heat Sources do not send their fumes here yet.
