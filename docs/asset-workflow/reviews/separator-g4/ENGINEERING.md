# Separator G4 · TL5 · Flotation and pressure filtration

## Owner-directed upgrade

Same 8m width, length extended from 6m to 10m: two 2m grid tiles. The new rectangle grows north, keeping the old southern edge fixed. With the G4 centre translated 2m north relative to G3, both east bulk chutes, the south wastewater outlet and the west water inlet retain their world coordinates, heights, IDs, goods and transport classes. The connector area stays a bank of separate mouths with 0.9m spacing at 0.8m height.

The feed inlet moves 4m north to the new edge. This is an explicit input reconnection, not a seamless five-port upgrade. The first proposed southward extension was rejected during contract inspection because it would bury the old wastewater outlet inside the rectangle. No recessed-port exception or unsupported occupancy notch is used. The runtime generic outer-edge contract remains intact.

Placement integration must require two clear northern tile rows and handle the relocated feed connection before allowing upgrade. This staged geometry and its four-rotation tests do not implement that game behaviour.

## Process and engineering interpretation

An enclosed bucket elevator lifts solid feed into an agitated conditioning vessel. Its cone gravity-feeds four stepped mechanical flotation cells. Separate submerged rotors, stators/air injection branches, motor bridges and skimmer paddles distinguish this from G3's dense-medium cyclone. Both sides have open froth launders draining to the concentrate receiver. Last-cell underflow passes a level-control valve into a separate tailings receiver. The tall sampling mast is carried by the conditioning frame and has a sampling probe rather than an unsupported decorative tower.

Both fine-slurry streams have their own pressure pump and recessed-chamber filter press. The original proposal supplied concentrate as slurry because the 8×6m plot could not accommodate dewatering. Extra space now permits two filtration lines. Each uses plate packs, a hydraulic closing ram, filtrate collection and a powered cake conveyor below the plates. Conveyor discharge chutes terminate at the existing bulk dock bank. The tailings line also uses pressure filtration: a coarse screen alone would not dewater fine flotation tailings convincingly.

Filter presses are batch machines. The exported pose shows closed presses; plate opening, cake release, buffering and interlocked belt motion require later animation. A continuous-looking belt is not evidence of continuous filter-press output. Recipes, capacities, reagent inventories and reverse-flotation switching are not implemented. This is a compact ore-flotation interpretation, not a certified plant or a replica of the sources below.

Slurry suction routes run in bored sleeves under the raft to keep long transfers clear of supports and operator access. Fresh water feeds the cell wash bars; two hand-charged reagent reservoirs have metering pumps. A blower feeds the rotor air header. Filtrate collectors drain to the wastewater receiver and existing south outlet. No interbuilding open water channel is introduced.

## Materials and review

Uses existing shared concrete, satin steel, dark alloy, grey sheet, clean metallurgy-blue enamel, polished rods, black gaskets/cables and yellow access guards. Teal is confined to electronic readouts/status lights. No new texture family or baked connector glow. Editable source parts are retained in Blender; exported assemblies have near/medium/far geometry.

Bounds, UVs/Weathering and selected pipe-versus-frame/access/press interference are tested for all LODs. Godot verifies actual imported marker positions through all four rotations and compares the four retained endpoints against G3 with the new centre offset. Same-scale G1–G4 views, reverse and detailed renders support visual review. Counts and measured draw calls are recorded. Scope is static rest pose, not global all-pairs interference, full maintenance access, swept animation or live process simulation. Author review only; token telemetry unavailable and recorded as null.

## Primary references

- [Metso: general guide to concentrate filtration](https://www.metso.com/insights/blog/mining-and-metals/general-guide-to-concentrate-filtration/): concentrate slurry filtration and pressure-filter mechanisms.
- [McLanahan: filter presses](https://www.mclanahan.com/products/filter-presses): fine slurry separated into cake and filtrate in a batch cycle.

The compact twin-press arrangement, elevations and footprint allocation are our game-scale design inference from those mechanisms.
