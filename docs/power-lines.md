# Power lines, grade 1

Built 25 December 2026. The owner: "Ventilation g1 should be powered by electricity and add a water wheel /water turbine g1 and a
power generation chain with cables connected to the ventilator".

## The chain

1. **Water Wheel** in a flowing river: 10 kW on its shaft (`early-power-buildings.md`).
2. **Rudimentary Magnetic Generator** on that shaft: up to 8 kW of electricity. It has a cable mast at its electrical end.
3. **Power Poles**, 8.3 m telegraph poles on a brick foot, one tile each.
4. **Ventilation**: its 5 kW motor. The cable lands on a mast beside the switch cabinet.

## Rules

- **Cables string themselves.** Poles, generators and Ventilations join up by the shortest cables that leave no loop.
  While a pole is being placed, the game shows the cables it would get.
- A cable hangs free for at most **30 m**, whatever it joins. A generator within 30 m of a Ventilation needs no pole.
- It does not cross a building it would not clear by 0.6 m, nor a ruin. Low stores can be crossed, a Cooling Station cannot.
- Only finished, unbroken poles carry current. Current passes through poles, not through machines.
- A generator serves the machines on its cables first. What they leave goes to the settlement's pool as before.
  Too little is shared by need: two Ventilations on one generator get 4 of their 5 kW each, so 80% of the air.
- The Ventilation says what is missing: no cable, a cable without a generator, or a generator whose wheel stands still.
  An Engine from Storage still replaces the motor.
- **Provisional figures** (not set by the owner): 30 m, 5 Wood and 2 Iron a pole, 6 hours to build. Cables cost nothing.

The `steel mill` cheat builds the whole chain. On the start map the wheel stands 119 m from the Ventilation, with six poles.

## Files

- Rules `scripts/power_lines.gd`: `survey` (which cables), `feed` (who gets what), `tick` (what a pole says), `route` (the cheat's poles).
  `industrial_modules.gd` keeps the result in `cables`; `power_network.gd` calls `feed`.
- View `scripts/power_line_view.gd`. Cables are drawn up to 320 m away.
- Models: `tools/blender/power_pole_builder.py` makes `assets/buildings/power/power_pole_g1.glb` (924 / 432 / 312 triangles) and
  the generator's `power_landing.glb` (1,072 / 396 / 300).
- Checks: `tests/power_line_test.gd`.

## Not done

- Only the grade 1 Ventilation needs a cable. Other works still draw on the pool without one.
- Generators of grade 2 and up make no power from a wheel yet.
- The effect on the frame rate was not measured.
