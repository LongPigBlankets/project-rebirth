# Electrolyser: the build

Models `assets/buildings/electrolyser_plant/electrolyser_g1.glb` to `_g3.glb`, builder `tools/blender/electrolyser_plant_builder.py` (with `_g2_builder.py`, `_g3_builder.py`), motion `scripts/electrolyser_model.gd` (called by nothing). This is the state after the correction pass (stage 6).

| Grade | Height | Near | Middle | Far | Parts that hang | Places cut | Open pipe ends in the audit |
|---|---|---|---|---|---|---|---|
| G1 | 7.4 m | 126,749 | 38,586 | 13,396 | 0 | 197 | 6: four outlets of weighted valves, the closed end of the spray pipe, a branch that meets the feed pipe |
| G2 | 10.6 m | 116,462 | 47,254 | 17,522 | 0 | 211 | none |
| G3 | 13.3 m | 128,284 | 58,940 | 19,823 | 0 | 235 | 1: the rinse branch where it meets the flange of the feed pipe |

Limits: 130,000, 60,000 and 22,000 triangles. The lists of places cut were read through: pipes entering vessels, flanges, braces in posts, copper on its insulators, brackets on walls.

**Clearance** (45 moments of a full cycle at each grade): the rack touches only the liquor, the rinsing water, and the rests its rods are laid on. Other moving parts touch only as they are built: rope on drum, hook on rack, mast tubes one inside the other, drops on plates and liquor.

**Copper** (new test, near model, rack raised, in the cell and in the rinse): copper of opposite poles never touches. The least distance is 6.5 cm at G1, 5.3 cm at G2, 5.9 cm at G3. No copper touches steel, a railing or a post. What it does touch, all meant: porcelain, rubber, bolts of joints within one pole, the slate switchboard and one carbon brush (G1), timber under the loose sheets (G1), the plastic jaws of the lifting frame, the graphite electrodes (G3). At G2 and G3 the straps enter the closed cells and stacks through porcelain collars. The lowered rack keeps 3.2 cm from the guide frame in the rinse and 2.1 cm from its cell.

**Stop of work** (run in Godot): drops and rings are gone at rest, gone while the rack travels, at 40 % when the speed is 40 %, and gone 4 s after the power fails.

All `Port_` marks are where they were.

## Findings: look
Must
1. Raised rack: done. Sunlit plates now 141/104/82 at G1, 128/92/71 at G2, 129/94/73 at G3 (light 64 to 165); before 175/127/96, 157/114/89, 167/123/96. Browner, a fifth darker, metallic .55, upright streaks, wet dark foot, thin bright edges.
2. Other copper: done. Dark and bright band along each bar, bright worn edges, green at G1; plates in the stands 116/91/76 (light 69 to 136) at G1 and 98/76/65 at G2, from 51/44/39; sheet stacks with bright edges.
3. G1 runs: done. Rust brown on the plate's own paint, 2 to 5 cm wide, uneven, fading out.
4. G3 west windows: done. Real openings, slim frame on four sides, the hall's glass; the crane shows through.
5. Middle and far versions: done. Cables stay in both, one plain riser for each cell in the far version, all seven plates of G1's rack in the far version. Paid for with bolts, bands, frame posts and hidden plates at G3.

Should
1. Drops: done. Clear uneven threads and single drops, rings on the liquor.
2. Liquor: done. Ripples and light streaks in a picture of its own, darker along the walls. Differs: the surface is not see-through at the rim, and it is duller than real water (roughness .48), because a smoother one turned into a plain white board when seen against the sun.
3. G3 covers and roof units: done. Neutral brushed steel, dark and bright band, folded edge, handle. The other covers are white enamel on purpose: white and steel mix in the mockup too.
4. G2 washing machine: done.
5. G2 rectifier house: done. Door joints, louvres and a cable duct on the bare sides, small windows in the front doors.
6. G3 hall glass: done. Weaker, rougher highlight. Differs: the north gable is clear from x 5.7 instead of 7.5, because the step still crossed the rack from behind.
7. G3 glass strips: done. Strip 2 cm behind the wall, posts touch it.
8. G2 lids smooth, G3 switch case with one bevel: done.
9. G2 posts and beam: done, but the cause was another one: the sun's shadow broke into steps in the deep, narrow recess of the beam. The recess is shallow now and in plain paint.
10. G3 drum: done. Dark end plate with a bearing, 7 wide slats.

Could: 1 insulators, 3 bucket lift, 4 wet slab, 5 straight piece between the bends: done. 2 liquid metal: only a darker edge, no brighter middle. 6 rungs and ribs in the far version: not done.

## Findings: engineering
Must
1. G2 first strap at y 4.10: done.
2. G3 straps 17 cm lower: done. Differs: the first plus strap also moved to y 5.42, because its riser would still have met the contact bar.
3. Both poles through bare steel: done at all grades, porcelain plate at G2 and G3, porcelain lid with two insulators at G1.

Should
1. G1 trough: done. Walls to 1.53 m, water at 1.46; the plates go under.
2. Supply and drains: done. Rinse branch with valve from the feed line, spray pipes joined to it, drain at the foot; G1's wash pots have water and a drain with water seal. Differs: the drip pots drain through a valve into a small floor gully each, one for each gas.
3. G2 last strap at y 11.2: done.
4. G3 safety valves: done. West under the crane rail and up outside the wall to z 12.3, 4.2 m apart.
5. G3 drying columns: done. Outlets leave above the ring at z .84.
6. Stile over the return pipe, G2 and G3: done, at (3.7, 9.06).
7. Side landings at z 6.6, G3 also 11.2: done, x 2.0 to 2.68.
8. Drive and current for the crane: done. Motors on the end carriages; cable in loops at G2, conductor rail with collector at G3.
9. G3 feed screw: done. Motor with gearbox, lift .6 m higher, spout at 45°.
10. G3 ladder of the rectifier house at y 1.3: done.
11. Drops fade with the speed: done, the rings too.

Could: all done, except that G3's feed and drain still join single thin plates of the stacks instead of the end plates.

## Found in this pass, in neither review
- G2: the domes of the liquor tank and of the tank under the cooler were open in the middle, one could see inside. Both have a bolted lid now, and the open nozzle beside the first a blank plate.
- G3: the straps entered the stacks without a bushing; porcelain collars added.

## Added to `plant_kit.py`
Bare copper (`copper`, `copper_plate`, a picture painted by the kit), liquid surfaces (`liquor`, with colour and normal picture), `copper_and_liquor(folder)`, which writes these pictures into the set's own folder, thin cables that stay in every version (`wire`), posts of glass strips that touch the glass (`frame_posts`, `banded` with depth and bevel), smooth lids (`pillow`), brushed covers (`steel_lid`, `steel_cover`). The Contactor was built again with the new kit: geometry and materials of all four grades are the same, byte for byte.

## Where the models differ from the mockups
- All: no people. The rinsing place is empty at rest, because the one rack that moves needs it; a guide frame shows in the water. Pipes, valves, supports and drains follow the draft where a mockup hides or breaks them.
- G1: the wash pots stand on brick rings instead of legs. The ladder to the rails and the weighted valves on the gas mains come from the draft.
- G2: the washing machine is open at the top, so that the rack can sink into it.
- G3: the washer's cover rolls into a drum on its south side instead of sliding in two halves, which had no room. The hopper is small, there are three electrodes, and the slab is a plain rectangle. A closed bucket lift feeds the hopper. The tank under the cooler is smaller so that the copper bars pass. The 12 m ladders have cages. The gas drums lie on saddles with thin return pipes.

## Still weak
- G3 has 1,716 triangles to spare near and 1,060 in the middle version.
- The rinsed rack does not change colour.
- Seen exactly against the sun, tops of copper bars and white lids burn out to white.
- The glass was checked on the photo stage, not in the game with weather and other buildings behind it.
- `front_g*.jpg`, `rear_g*.jpg` and `review.jpg` in this folder still show the state before this pass.

**Last review (orchestrator):** the liquor was too bright and patterned, like a swimming pool, and the stacked copper sheets had a grain like planks. Both pictures were repainted darker and calmer; all three models rebuilt.
