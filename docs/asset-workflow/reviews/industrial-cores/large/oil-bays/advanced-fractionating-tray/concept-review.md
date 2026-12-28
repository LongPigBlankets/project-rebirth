# Advanced Fractionating Tray · Concept review

Author review of three front three-quarter concepts against the installed Crude & Vacuum Distillation attachment. C selected for the [Blender review](index.html#model). [Compare the silhouettes](index.html).

- [A · Single column](a.png) keeps fractionation immediately legible. Five side draws and the bank of blue-ended exchangers distinguish it from the regular two-vessel bay. In a build, support the long elbows and trace the rear returns to the correct drum.
- [B · Stepped columns](b.png) has the strongest diagonal profile. ImageGen produced four columns instead of three. The shared crown connections need individual isolation valves and a clear return path. Resolve the capped front pipe and stair landings in the model.
- [C · Rotary stack](c.png) stands apart from both the regular distillation module and the refinery towers. The three wide housings, drive and dark blue recirculation lines read clearly from above. It takes the most artistic licence with conventional tray geometry. The Blender model keeps the outer shells fixed and gives the overhead drive its own access stair.

All three need the five-port station centred along the right edge in Blender. The concepts suggest the interface but cannot establish exact pipe counts, routing, clearances, plot bounds or in-game visibility. C approved and installed.

## Model review

The [rotary stack](index.html#model) fits the 40 × 60 m bay at 29.32 m tall. The three exchangers on the left have separate side draws and returns. Blue insulated headers feed the rear coolers. The right canopy uses the existing five-port station.

The build checks measure each mating ring in all four slots on both refinery grades. The largest vertex offset was 0.003815 mm. The model also checks for intersections between the service lines, contact with their destinations and clearance around the support frame, cooler blades and ladder.

The approved GLB imported into an isolated Godot 4.6.2 project with five port markers, colour and finish channels, and generated LODs on all 69 meshes. Its four-second animation drives one spindle, three pump couplings and four cooling fans. Both refinery grades passed the in-game animation and placement tests. See the [in-game captures](index.html#installed).

## Engineering pass

The first model tied all three receivers to one pipe. The revised [comparison and pipe guide](index.html#pass) shows separate takeoffs, control valves, receivers and outlet runs. The blue headers now form a cooling circuit. The rear kettle, vapour risers and liquid downcomers give the stages a thermal and material path. The core represents preheating, downstream conversion, pressure management and waste handling. The five routes describe the artwork. Gameplay still uses the existing shared port logic.

The [rotating packed bed principle](https://www.andritz.com/products-en/group/separation/filter-centrifuges/rotating-packed-bed-centrifuge-rpb) supports the stationary shells and central drive. The number of housings and their dimensions are artistic choices. The chosen 96/2/2 yield is a game abstraction. [Real crude yields depend on the feed](https://www.eia.gov/finance/markets/reports_presentations/2019/plante_paper.pdf#page=6), and [converting one cut to another requires additional processing](https://www.eia.gov/energyexplained/oil-and-petroleum-products/refining-crude-oil-the-refining-process.php).

The build tests verify the intended contacts between named pipe assemblies. These geometry tests do not simulate flow, pressure, temperature or structural loads.
