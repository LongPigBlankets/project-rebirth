# Fractionating Tray G3 · TL4 · Floating valves

G3 retains the approved G1/G2 column mount, 2.6m mating height, 2.58m flange diameter, 2.504m jacket diameter, 2.8m joint pitch and east SideDraw marker at (1.55, 0.30, 0), with a 150mm bore. Both G2 and G3 are TL4: the change is tray technology and external equipment, rather than a new material era.

## Six valve decks

Decks sit at 0.20, 0.62, 1.04, 1.46, 1.88 and 2.30m. Each has 379 round 48mm discs above real 39mm deck holes on a 90mm triangular pitch. Active placement excludes seal pans, outgoing segments, support beams, panel joints and the draw pickup. Three legs retain each near/medium valve. Their bent feet catch the underside of the 3mm deck at 9mm lift; the seated disc covers the hole. Far LOD retains all discs and holes but omits the small leg geometry.

The GLB exports valves seated at rest. The review applies a 9mm translation to the ValveDiscs group to show the open and closed mechanism. This is a controlled inspection pose, not a hydraulic simulation or a gameplay animation. The discs could respond individually in a later runtime controller; the present combined group moves together. Geometry validation probes each hole, disc seat and lateral gas exit at full lift. Leg radial clearances, retaining-foot stop height, deck spacing and nearby supports are checked by their dimensions; these checks do not certify all possible operating collisions.

Alternating NE/SW internal downcomers remain the actual stage-to-stage liquid path. They have 50mm outlet weirs and end 35mm above the receiving deck inside a 60mm seal pan. The lowest projects 100mm into the joint. A separate bottom-stage pickup and sump connects to the original east draw outlet. The host still needs its own cross-section collector/distributor and reflux/reboiler circuits.

## Exterior and maintenance

Owner revision: six 160mm-diameter satin-steel pillars with domed tops now frame the outer edge. Their centres sit at 1.39m radius in free sectors between the hatches, instruments and davit. Dark shoes and sloped end-ring gussets give them real attachments; they are guard/support members, not invented fluid pipes. Bodies clear the 1.26m clamping bands by 50mm. The dome tops remain below the upper mating flange. Scoped checks include actual pillar-body triangle intersections against the existing access hardware and instruments. Front pillars hide in the explanatory cutaway.


Six staggered box-shaped level chambers replace G2's slim instrument cylinders. Each has its own lower liquid tap, upper vapour equalisation tap, window, drain plug, stage marks and support brackets. They are instruments for the internal downcomer, not an additional parallel route that bypasses stages. This deliberately resolves the source brief's ambiguous combination of internal downcomers and external liquid-transfer chambers. Intermediate chambers are 550mm tall; the bottom and top shorten enough to clear the mating flanges.

Six circular inspection hatches form a row on the south face, with raised bosses, red cover rims, six bolts and lifting handles. Centres run from 0.265 to 2.315m at 410mm spacing. This leaves 20mm between the 390mm flange rims and clears the section flanges. The brief's highest 2.40m centre would cut into the upper flange region. Each opening spans its removable tray edge. A hatch cannot be treated as clear maintenance access until the adjacent bolted panel is removed. A separate north-west manway retains G2's davit and yellow accents. Default covers are closed; open-cover views are explanatory only.

The jacket retains shared grey sheet metal, with a chemistry-green upper collar. Pressure surfaces, decks, cases and hatch covers use shared satin steel, with dark fasteners and restrained yellow/red accents. No new texture family or paid image generation. Jacket bands count the six stages. Connection marker colours remain a future player overlay.

## Corrections to the original prose

Floating valves can extend useful operating range, but do not guarantee that a tray never weeps, maintains identical separation at every rate, or always provides 5:1 turndown. Six stages at 420mm spacing are a game-scale design, not an engineering consequence of eliminating weeping. No fixed throughput, efficiency gain, flooding limit or low-load recipe penalty is invented. The exact performance depends on the process and tray design.

The scoped JSON also retains G2's corrected insulation arithmetic: a 2.4m shell plus 50mm insulation per side and 2mm jacket gives 2.504m outside diameter. The section stays non-placeable on the ground and uses the existing mounted-envelope contract.

## Validation and remaining scope

The review records all-LOD bounds, UV/Weathering presence, manifold decks, real aperture/seat/lift-exit probes, interface positions in four rotations, invalid and occupied sockets, actual mounting with the module-assembly API and mixed G2/G3 stacking. Godot and Blender views, exact cost, source/artifact/tool hashes and unavailable-token fields are packaged. Visual assessment is by the author, not an independent reviewer.

This is a review-stage column section. Full column integration, operating fluids, individual valve motion, service animation, recipes and gameplay installation remain pending. Frame measurements include the test scene and vsync, not isolated GPU cost.

## Primary references

- [Koch-Glitsch FLEXITRAY](https://www.koch-glitsch.com/product-lines/trays/flexitray): valve-tray purpose and operating-range options.
- [Sulzer floating valve trays](https://www.sulzer.com/en/shared/products/floating-valve-trays): round/conventional valve designs, legs, selectable lift and operating-range tradeoffs.

Our dimensions and compact arrangement are game-scale interpretations, not a manufacturer's certified vessel.
