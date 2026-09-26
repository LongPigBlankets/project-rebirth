Use case: stylized-concept
Asset type: physically coherent industrial strategy-game module production target, NOT a finished game render.
Create ONE detailed three-quarter southwest elevated orthographic concept of Machine Tool G2 · Milling machine. Design freshly from the specification below. No existing asset image is supplied.

Composition: full 10 m east-west by 6 m north-south module, 9.6 x 5.6 m foundation visible, camera looking from southwest so west stock input and south machine working faces are visible. Keep identical neutral soft-daylight style, a grey-green unobtrusive ground plane and generous margins. Do not crop the base, connectors or tallest element. The entire asset must be readable at small strategy-game scale. Human-scale controls but no people or adjacent buildings. No text, labels or logos. No roof/shed covering the module.

Coordinate convention below: X east, Y up, Z south, metres. Footprint spans X [-5,5], Z [-3,3]; maximum height 4.5 m. Actual engineering dimensions and ports take precedence over decorative composition. The target is for a real Blender mesh build, so favour clear broad shapes, readable assembly, purposeful detail and geometry reproducible within a game asset budget. Avoid a pile of generic boxes. Machines must have distinctive cast or fabricated shapes matching their real mechanism. Preserve visible negative spaces around cutting and handling areas. Every major item stands on a support. Bearings support shafts; rotating parts clear solid guards; tools and workpieces occupy usable work envelopes. Trays and ducts connect with plausible continuous paths.

Manufacturing industry paint is muted burnt orange #b8611b, NOT blue: the JSON material alias blue means shared industry paint, resolved to orange for this family. Apply it only to specified painted panels/guards; keep most structure plain weathered iron, machine-grey or stainless as specified. No wholesale orange machines. Localized wear and restrained material variation, no baked dramatic lighting, no exaggerated corrosion, no fantasy steampunk ornament.

Authoritative scoped specification:
{
 "real_world": "A knee-and-column horizontal milling machine of the Brown and Sharpe and Cincinnati pattern, 1900-1930, still belted from the shop line shaft: column, knee, saddle and table, an overarm with arbor supports, a universal dividing head, with a crank shaper beside it for flat work. References: Brown and Sharpe universal milling machines, Providence, Rhode Island; Cincinnati Milling Machine Company plain and universal mills; Colvin and Stanley, American Machinists' Handbook (1908), on milling practice, cutter speeds and dividing.",
 "role": "Adds flat, slotted and toothed work to the ladder on the same pad and the same contract. Stock and forgings arrive west, are milled, slotted, shaped and divided, and leave east; swarf goes out south. Makes the same goods as G1 - Moving Parts, Tool, Fastener, Iron and Steel Parts - but can now cut gears, keyways, splines and flat faces to a size, which is what the Assembly and Generator ladders need above their first rungs.",
 "hero": "The horizontal milling machine at the centre of the pad: a 2.2 m cast column with a knee, saddle and a 1.30 x 0.28 m table, an overarm carrying two arbor supports on a 0.10 m arbor with a 0.20 m slab cutter, the dividing head and its tailstock bolted to the table. Column broadside to the south-west camera with the table travel running east-west along the work line.",
 "tall_element": "The pillar jib crane at the north-east: a 0.20 m cast post 4.1 m tall with a 2.2 m slewing arm and a chain block, arm collar topping out at 4.40 m - what lifts arbors, vices and the dividing head onto the table.",
 "components": [
  {
   "name": "Pad, machine plinths and swarf channel",
   "function": "carries the machines on something stiff enough to hold a cut, and gathers swarf where it falls",
   "form": "concrete raft 9.6 x 5.6 x 0.30 m with two 0.40 m plinths under the mill column and the shaper, a grouted base for the jib post, and a 0.35 m swarf channel under a cast grating running south-east",
   "materials": [
    "concrete",
    "brick",
    "iron"
   ],
   "place": "whole footprint less a 0.20 m margin; mill plinth at x -0.4 m, shaper plinth at x +1.8 m, channel to the south edge",
   "connects_to": [
    "Swarf tray, hopper and chute"
   ]
  },
  {
   "name": "Line shaft, countershafts and belt drive",
   "function": "brings shaft power up from the north port and hands it to the mill and the shaper through their countershafts",
   "form": "half coupling at the north port at 1.05 m into a cast bevel box, a 0.09 m vertical shaft to a bevel at 3.20 m, a 6.0 m line shaft in drop hangers on two 0.20 m cast posts, a countershaft with a fast-and-loose pair and a striking fork at 1.30 m over each machine, and two 0.15 m leather belts down to the mill cone pulley and the shaper",
   "materials": [
    "iron",
    "Leather"
   ],
   "place": "north edge tile [2,0] up to the shaft at 3.20 m running east between posts at x -3.4 m and x +2.6 m; countershafts at 2.60 m",
   "connects_to": [
    "mechanical_in",
    "Horizontal milling machine",
    "Crank shaper and vice bench"
   ]
  },
  {
   "name": "Horizontal milling machine",
   "function": "the hero; mills flats, slots, keyways and gear teeth with a many-toothed cutter on an arbor",
   "form": "cast column 2.2 m tall and 0.9 x 0.8 m with a stepped cone pulley and backgear, knee and saddle on dovetail ways, table 1.30 x 0.28 m with T-slots and 0.9 m of travel, an overarm 1.1 m long with two arbor supports, a 0.10 m arbor with a 0.20 m slab cutter and spacing collars, a universal dividing head 0.35 m with its change gears and tailstock, hand wheels with micrometer dials at 1.00 and 1.25 m",
   "materials": [
    "iron",
    "MachinePaint"
   ],
   "place": "centre of the pad at x -0.4 m on the work line, column 0.40-2.60 m, table top at 1.05 m, arbor axis east-west",
   "connects_to": [
    "Line shaft, countershafts and belt drive",
    "Coolant tank, pump and flood nozzles",
    "Roller tables and stillage"
   ]
  },
  {
   "name": "Crank shaper and vice bench",
   "function": "takes the long flat cuts and the keyseats that do not pay for a cutter, and gives the fitter a bench and vices",
   "form": "a crank shaper with a 0.45 m stroke: 1.6 x 0.9 m box body, a rocker arm in the column, a ram with a clapper box and tool head, a 0.45 m cross-slide table with a machine vice; beside it a cast bench 2.0 x 0.7 m at 0.90 m with two parallel vices and a scribing plate",
   "materials": [
    "iron",
    "MachinePaint"
   ],
   "place": "east of the mill at x +1.8 m, z +0.4 m, ram axis east-west at 1.25 m; bench against the south edge at x +0.6 m",
   "connects_to": [
    "Line shaft, countershafts and belt drive",
    "Roller tables and stillage"
   ]
  },
  {
   "name": "Belt guards, pulley hoods and cutter guard",
   "function": "guards the belts, the shaft nips and the cutter on a machine that stands in the open, and carries the paint",
   "form": "sheet-steel hoods 0.9 x 0.5 m over the shaft and countershaft pulleys, half-round belt guards 2.4 m long down each belt run, and a hinged cutter guard 0.5 x 0.4 m over the arbor, all on light steel brackets",
   "materials": [
    "blue",
    "iron"
   ],
   "place": "hoods at 2.60-3.90 m on the shaft and countershafts, belt guards down the north face of each machine to 1.6 m, cutter guard at 1.45 m on the overarm",
   "connects_to": [
    "Line shaft, countershafts and belt drive",
    "Horizontal milling machine"
   ]
  },
  {
   "name": "Coolant tank, pump and flood nozzles",
   "function": "floods the cutter, which is what lets a milling cut run fast enough to be worth it; the pad's first motor",
   "form": "welded steel tank 1.4 x 0.7 x 0.6 m with a settling baffle and a strainer basket, a 0.25 m motor-driven pump on its lid with a guarded coupling, two 0.025 m flood nozzles on jointed arms over the arbor and the shaper tool, return drains from both trays, and a black cable on cleats from the pump to a cast junction box at 1.30 m on the mill column",
   "materials": [
    "iron",
    "Water",
    "cable_black"
   ],
   "place": "tank behind the mill at z -1.4 m, rim at 0.60 m; feed from the south edge tile [1,2] at 0.65 m through a flanged pair and the strainer",
   "connects_to": [
    "coolant_in",
    "Horizontal milling machine",
    "Crank shaper and vice bench"
   ]
  },
  {
   "name": "Swarf tray, hopper and chute",
   "function": "collects milling chip and shaper swarf and sends both out as waste metal",
   "form": "sheet-steel trays under the mill knee and the shaper table falling into a 1.0 x 0.8 m hopper with a 0.30 m outlet, then a covered chute 0.50 m wide at 35 degrees to the south port mouth at 0.80 m with a rack-and-pinion slide gate",
   "materials": [
    "iron"
   ],
   "place": "from under both machines south-east along the channel to the south edge tile [3,2]",
   "connects_to": [
    "Pad, machine plinths and swarf channel",
    "swarf_out"
   ]
  },
  {
   "name": "Roller tables and stillage",
   "function": "brings stock off the west conveyor to the machines and carries finished work to the east conveyor",
   "form": "two gravity roller tables of 0.10 m rollers on trestles at 0.80 m - the in table 2.4 x 0.80 m with a stop bar, the out table 2.0 x 0.80 m - and a steel stillage 1.2 x 0.8 m with part trays beside the out table",
   "materials": [
    "iron"
   ],
   "place": "in table from the west edge tile [0,1] east 2.4 m; out table from x +2.4 m to the east edge tile [4,1]",
   "connects_to": [
    "stock_in",
    "Horizontal milling machine",
    "Crank shaper and vice bench",
    "product_out"
   ]
  },
  {
   "name": "Cutter grinder, arbor rack and drop lights",
   "function": "keeps the cutters sharp - a blunt cutter is what stops this module - and lights the work now that there is a supply on the pad",
   "form": "a small motor-driven cutter grinder 0.9 x 0.6 x 1.4 m with a 0.15 m wheel and a tooth rest, a rack of six arbors and a cabinet of cutters and collets 1.6 x 0.5 x 1.6 m, and two drop lights on swan necks over the mill table and the shaper, cabled on cleats back to the same junction box",
   "materials": [
    "iron",
    "MachinePaint",
    "cable_black"
   ],
   "place": "north-west, grinder and rack against the north edge at x -2.6 m; drop lights at 2.20 m over each machine"
  },
  {
   "name": "Pillar jib crane",
   "function": "lifts arbors, vices and the dividing head onto the table, which is what makes a set-up change a job for one worker; the tall element",
   "form": "a 0.20 m cast post 4.1 m tall on a grouted base with two collar bearings, a 2.2 m slewing arm with a stop at 270 degrees, a 0.5 tonne chain block on a trolley and a hand chain to 1.2 m",
   "materials": [
    "iron"
   ],
   "place": "north-east at x +2.2 m, z -1.6 m, arm sweeping the mill table, the shaper and the in roller table, collar top at 4.40 m"
  }
 ],
 "circuits": [
  "stock_in (west [0,1], 0.80 m palletized roller end) -> in roller table -> Horizontal milling machine and Crank shaper -> out roller table and stillage -> product_out (east [4,1], 0.80 m). The same straight west-east line and the same five ports as G1, so the rung is a drop-in.",
  "mechanical_in (north [2,0], 1.05 m half coupling) -> bevel box -> vertical shaft -> line shaft at 3.20 m -> countershafts at 2.60 m -> two leather belts -> the mill cone pulley and the shaper. A Shaft: Tee north of the pad delivers on its shaft_south (1.05 m).",
  "coolant_in (south [1,2], 0.65 m flange pair) -> strainer -> Coolant tank -> motor pump -> flood nozzles over the arbor and the shaper tool -> trays -> back to the tank. Docks a Coolant Valve coolant_out (north [1,0], 0.65 m) placed south of the pad.",
  "Milling chip and shaper swarf -> Swarf tray and hopper -> slide gate -> swarf_out (south [3,2], 0.80 m bulk chute mouth)."
 ],
 "paint": {
  "painted": "the pulley hoods on the line shaft and both countershafts, the belt guards under them and the hinged cutter guard - the highest ironwork on the pad and about 16 % of what the cameras see, inside the TL3 ceiling of 25 %",
  "plain": "pad and plinths, mill column and knee, table and overarm, shaper body and ram, bench, coolant tank, trays, chutes, roller tables, cutter grinder and the jib post stay machine grey and plain steel"
 },
 "accents": [
  "cable_black: the coolant pump cable on cleats to a cast junction box at 1.30 m on the mill column - the TL3 cue, on the only motor that runs all day",
  "cable_black: two drop light cables from the same box on swan necks over the mill table and the shaper",
  "cable_black: the cutter grinder's cable run along the north edge to the box"
 ],
 "moving_groups": [
  {
   "name": "LineShaft",
   "pivot": "shaft axis at 3.20 m running east-west",
   "motion": "turns continuously whenever the module has drive; the countershafts turn with it"
  },
  {
   "name": "MillArbor",
   "pivot": "arbor axis at 1.45 m, running east-west between the column and the overarm supports",
   "motion": "turns the slab cutter; the cone pulley steps set the speed"
  },
  {
   "name": "MillTable",
   "pivot": "slides east-west on the saddle at 1.05 m",
   "motion": "feeds 0.9 m under power during a cut, then is wound back on the hand wheel"
  },
  {
   "name": "ShaperRam",
   "pivot": "rocker arm pivot in the shaper column at 0.85 m",
   "motion": "strokes 0.45 m east and back, slow on the cut and fast on the return"
  },
  {
   "name": "JibArm",
   "pivot": "post collar bearings at 1.0 and 4.2 m",
   "motion": "slews through 270 degrees when a set-up is changed"
  }
 ],
 "differs_from_previous": [
  "hero changes from a 3.4 m horizontal lathe bed to a 2.2 m vertical cast column with a knee and an overarm: the silhouette turns from a long low machine into an upright one, and the tall element moves from a 3.9 m shaft post to a 4.4 m jib crane",
  "material era moves from plain machine iron with brass index plates and oil cups (TL2) to machine grey steel with a motor-driven coolant pump, black cable on cleats, a cast junction box and drop lights (TL3)",
  "accent count goes from two brass items to three cable runs, and the painted guarding rises from about 8 % to about 16 %"
 ],
 "ports": [
  {
   "id": "stock_in",
   "offset": [
    0,
    1
   ],
   "direction": "west",
   "kind": "in",
   "transport_class": "palletized",
   "height": 0.8,
   "carries": [
    "steel",
    "iron",
    "iron_parts",
    "steel_parts",
    "frame"
   ]
  },
  {
   "id": "mechanical_in",
   "offset": [
    2,
    0
   ],
   "direction": "north",
   "kind": "in",
   "transport_class": "mechanical",
   "height": 1.05,
   "carries": [
    "mechanical_power"
   ]
  },
  {
   "id": "coolant_in",
   "offset": [
    1,
    2
   ],
   "direction": "south",
   "kind": "in",
   "transport_class": "liquid",
   "height": 0.65,
   "carries": [
    "water",
    "lubricant",
    "solvent"
   ]
  },
  {
   "id": "product_out",
   "offset": [
    4,
    1
   ],
   "direction": "east",
   "kind": "out",
   "transport_class": "palletized",
   "height": 0.8,
   "carries": [
    "moving_parts",
    "tool",
    "fastener",
    "steel_parts",
    "iron_parts"
   ]
  },
  {
   "id": "swarf_out",
   "offset": [
    3,
    2
   ],
   "direction": "south",
   "kind": "out",
   "transport_class": "bulk",
   "height": 0.8,
   "carries": [
    "waste_metal",
    "scrap"
   ]
  }
 ],
 "tech_level_context": {
  "era": "electrified industrial, 1880-1940",
  "required_accents": [
   "cable_black"
  ],
  "paint_share": [
   0.0,
   0.25
  ],
  "accent_share": [
   0.02,
   0.08
  ]
 }
}

Presentation state: parked demonstration pose with the working mechanism visible, safe clearances between parts, no motion blur, particles or smoke. G4 sliding doors may be open for visibility; robot must be folded in its own clear envelope, never intersecting doors. Glazing must be actual openings framed by structure, not glass painted over a solid wall. G1 drill spindle is offset from its rear support column; lathe chuck projects from the working face of the headstock into the space above the bed. Any image simplification must preserve functional relationships. This concept is visual direction, not an engineering drawing.


COORDINATOR ENGINEERING CLARIFICATIONS — override contradictory prose above:
# Machine-tool Dream trial: engineering dispositions

Recorded 2026-09-19 by coordinator for the user-authorized fresh comparison candidate. Original JSON, interfaces, budgets and baseline remain unchanged. These are explicit implementation departures where the brief's prose is internally inconsistent, not a claim that the owner specified new dimensions. List them in final comparison and preserve this document's hash with every candidate.

1. **Image route.** User explicitly requested built-in OpenAI image generation and authorized the scoped-design transmission, superseding Sunburst-only project instructions for this trial. Use four initial concepts, one per grade, with no old asset images. Model/quality details not exposed by the built-in tool must be recorded as unknown, not labelled Sunburst/medium.
2. **G1/G2 swarf.** Add a supported inclined mechanical drag/auger lift inside the existing swarf collection assembly, driven from the line shaft through supported transmission. It takes chips from low trays to an elevated hopper; only the final covered chute falls to the fixed 0.80 m outlet. Do not depict uphill gravity. This is a game-scale engineering interpretation, not a claim that the modern manufacturer reference establishes historical prevalence in 1860.
3. **Furniture/access.** Shift the G1 tool rack inward/west within its southwest zone to clear the fixed coolant fitting and operator route. Likewise move minor service furniture within each specified general bay to maintain usable routes; record final coordinates. Exact port positions, machine identity, major dimensions, footprint and height remain fixed except the declared jib correction below.
4. **G2 jib.** Replace the contradictory 2.2 m arm/post-at-(2.2,-1.6) pairing with a north-central post near (0,-1.6) and an approximately 3.3 m arm; keep top below 4.5 m. Limit the allowed swing to the south-facing work sector inside the pad. Identify actual pick/place points on the infeed's inner end, mill and shaper, and measure them including hook/payload margin; rest pose must clear shaft hoods. Do not claim unrestricted 360-degree reach. Reviewer must confirm feasibility before detailing.
5. **G4 robot.** Preserve the 1.8 m arm and pedestal vicinity. Add physically supported short pallet-transfer sections within the existing pallet-lane/pool system so the robot picks/places at reachable handoff stations; those transfer sections connect to the remote rack/infeed and metrology/outfeed. Do not stretch the arm to the 2.86 m metrology location or imply direct reach. Measure every arm-served station in 3D with gripper/payload allowance. If this cannot fit, escalate with exact geometry rather than silently enlarging the robot or losing components.
6. **G4 liquids/waste.** Separate CNC soluble cutting coolant and the EDM's closed deionized-water/resin/filter loop; any shared chiller uses thermal exchange without mixing. No open return channel between the liquids. Represent a contained dewatered EDM residue/filter-service transfer into the shared solids waste handling; retain the one external swarf_out. Do not suggest DI fluid or contaminated liquid drains into a dry chip conveyor. This is a staged geometry trial, not new gameplay recipe or fluid-simulation behavior.
7. **G4 LED.** Mount the 2.4 m vertical LED strip down the supported upper duct/mast assembly, not only the physically impossible 0.8 m exposed mast tip. Preserve overall 6.0 m height and top stack light.
8. **Articulation scope.** Retain required exported moving-group names and pivots. Secondary countershafts/robot joints may remain separately named editable source parts with sensible parked geometry. Do not attach axes incorrectly merely to animate them together. Nested runtime motion and working cycles are a later gate; any missing runtime independence must be explicitly disclosed, not called animation-ready.
9. **Appearance.** The material alias blue resolves to manufacturing orange #b8611b in game. Concepts should show this resolved colour. Keep paint coverage localized to the specified panels/guards. Generated targets are visual guidance; exact interfaces, physical coherence and this recorded disposition outrank contradictions in the generated image.

Primary engineering references inspected:
- Haas, Multi-Auger Chip Removal System: https://www.haascnc.com/productivity/chip-and-coolant-management/multi-auger.html (powered chip transport principle; not historical dating).
- Makino, EDM Wire Tutorial: https://www.makino.com/resources/content-library/article/archive/edm-wire-tutorial/198 (dielectric filtration, deionized water, resin and conductivity control).

Render only the requested grade, not a ladder or diagram. The request route and workflow notes above are context, not image text.
