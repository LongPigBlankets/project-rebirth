Use case: stylized-concept
Asset type: physically coherent industrial strategy-game module production target, NOT a finished game render.
Create ONE detailed three-quarter southwest elevated orthographic concept of Machine Tool G4 · CNC and EDM cell. Design freshly from the specification below. No existing asset image is supplied.

Composition: full 10 m east-west by 6 m north-south module, 9.6 x 5.6 m foundation visible, camera looking from southwest so west stock input and south machine working faces are visible. Keep identical neutral soft-daylight style, a grey-green unobtrusive ground plane and generous margins. Do not crop the base, connectors or tallest element. The entire asset must be readable at small strategy-game scale. Human-scale controls but no people or adjacent buildings. No text, labels or logos. No roof/shed covering the module.

Coordinate convention below: X east, Y up, Z south, metres. Footprint spans X [-5,5], Z [-3,3]; maximum height 6.0 m. Actual engineering dimensions and ports take precedence over decorative composition. The target is for a real Blender mesh build, so favour clear broad shapes, readable assembly, purposeful detail and geometry reproducible within a game asset budget. Avoid a pile of generic boxes. Machines must have distinctive cast or fabricated shapes matching their real mechanism. Preserve visible negative spaces around cutting and handling areas. Every major item stands on a support. Bearings support shafts; rotating parts clear solid guards; tools and workpieces occupy usable work envelopes. Trays and ducts connect with plausible continuous paths.

Manufacturing industry paint is muted burnt orange #b8611b, NOT blue: the JSON material alias blue means shared industry paint, resolved to orange for this family. Apply it only to specified painted panels/guards; keep most structure plain weathered iron, machine-grey or stainless as specified. No wholesale orange machines. Localized wear and restrained material variation, no baked dramatic lighting, no exaggerated corrosion, no fantasy steampunk ornament.

Authoritative scoped specification:
{
 "real_world": "A five-axis machining centre with a tool magazine and a pallet pool, and a wire electrical-discharge machine beside it, of the pattern built from about 1995: fully enclosed in sheet stainless and glazed doors, trunnion table, through-spindle coolant at high pressure, a chip conveyor out of the back, a swing-arm control pendant on the door post, and a load robot between the two machines. References: Yamazaki Mazak Integrex and Variaxis machines, Oguchi, Japan; DMG Mori five-axis machining centres, Bielefeld and Iga; Sodick and Agie wire spark-erosion machines; Machinery's Handbook, numerical control and electrical discharge machining.",
 "role": "One cell that finishes a part in one or two set-ups instead of five. Blanks arrive west on pallets, a robot loads them into a five-axis machining centre or a wire spark-erosion machine, they are measured on the cell's own coordinate measuring column and leave east; chip and sludge leave south. Makes the same goods as the rungs below at the close tolerances and the awkward geometries nothing else can reach: Tool G4 dies and moulds, hardened Moving Parts, turbine and pump work.",
 "hero": "The five-axis machining centre: a fully enclosed cabinet 3.0 x 2.4 x 2.9 m in sheet stainless with two glazed sliding doors on its south face, a trunnion table 0.5 m across on the inside, the spindle head above it and the tool magazine drum bulging from the west end. Set north of centre with the doors open to the south-west camera so the trunnion and the spindle read through the glass.",
 "tall_element": "The mist extraction stack and beacon mast at the north-east: a 0.35 m stainless duct from both machine roofs rising to a cowl at 5.20 m, with a mast above carrying the three-lens stack light and a vertical LED strip, top at 6.00 m.",
 "components": [
  {
   "name": "Pad, machine bases and chip channel",
   "function": "carries two heavy machines on isolated bases and gets chip and coolant to the back of the cell",
   "form": "concrete raft 9.6 x 5.6 x 0.35 m with two grouted bases 0.25 m proud on levelling pads, a stainless-lined chip and coolant channel 0.3 m wide under a grating running east, and a marked-out pallet lane along the west",
   "materials": [
    "concrete",
    "stainless",
    "iron"
   ],
   "place": "whole footprint less a 0.20 m margin; machining centre base at z -0.8 m, wire machine base at z +1.0 m; pallet lane running from the west edge tile [0,1]",
   "connects_to": [
    "Chip conveyor, briquetter and sludge chute"
   ]
  },
  {
   "name": "Five-axis machining centre",
   "function": "the hero; cuts the part complete in one clamping, changing its own tools as it goes",
   "form": "stainless enclosure 3.0 x 2.4 x 2.9 m with two glazed sliding doors 1.2 m wide, a painted upper casing band, an internal cast bed with box ways, a trunnion table 0.50 m across on two axes, a spindle head with a 0.09 m taper, way covers and a wash-down ring, and a swing-arm control pendant with a keypad and lamp cluster on a 1.1 m arm at the east door post",
   "materials": [
    "stainless",
    "glass",
    "blue",
    "CasingGrey",
    "cabinet_grey"
   ],
   "place": "north of centre at x -0.8 m, z -0.8 m, 0.25-2.90 m, doors facing south",
   "connects_to": [
    "Tool magazine and changer arm",
    "Pallet pool and load robot",
    "Coolant plant and through-spindle pump"
   ]
  },
  {
   "name": "Tool magazine and changer arm",
   "function": "holds the sixty tools the program calls for and swaps them without anyone opening a door",
   "form": "a chain magazine drum 1.2 m across and 0.9 m deep on the west end of the enclosure with a glazed inspection panel, and a twin-gripper changer arm 0.6 m long in its own housing on the enclosure wall",
   "materials": [
    "stainless",
    "glass",
    "CasingGrey"
   ],
   "place": "west end of the machining centre at x -2.6 m, magazine axis east-west at 1.9 m",
   "connects_to": [
    "Five-axis machining centre"
   ]
  },
  {
   "name": "Wire spark-erosion machine and dielectric tank",
   "function": "cuts hardened steel and carbide with a spark and no cutting force, which is how the die forms are made",
   "form": "a C-frame machine 1.8 x 1.6 x 2.4 m with a glazed work tank 0.7 x 0.5 m that fills with dielectric, upper and lower wire heads on a taper axis, a 0.25 m wire spool and take-up drum on the column, a 1.2 x 0.8 x 1.2 m dielectric tank with its filter pair and resin bottle, and a painted upper casing",
   "materials": [
    "stainless",
    "glass",
    "blue",
    "CasingGrey",
    "Water"
   ],
   "place": "south-east at x +1.6 m, z +1.0 m, 0.25-2.40 m, work tank at 1.05 m facing west into the robot envelope",
   "connects_to": [
    "Pallet pool and load robot",
    "Coolant plant and through-spindle pump"
   ]
  },
  {
   "name": "Pallet pool and load robot",
   "function": "keeps both machines fed from the west conveyor without a worker inside the guarding, which is what lets the cell run unattended",
   "form": "a six-axis arm with a 1.8 m reach on a 0.9 m pedestal with an orange finish and a two-jaw gripper, and a pallet pool of eight 0.4 m fixture pallets on a two-tier stainless rack 2.4 x 0.8 x 1.6 m with location cones",
   "materials": [
    "robot_orange",
    "stainless",
    "iron"
   ],
   "place": "arm pedestal at x -0.2 m, z +0.8 m, reaching both machine doors, the rack and the in-feed table; rack against the west third of the south edge",
   "connects_to": [
    "stock_in",
    "Five-axis machining centre",
    "Wire spark-erosion machine and dielectric tank",
    "Metrology column and out-feed table"
   ]
  },
  {
   "name": "Coolant plant and through-spindle pump",
   "function": "feeds the machining centre at high pressure through the tool itself and keeps the wire machine's dielectric clean and cold",
   "form": "a stainless tank 1.6 x 0.9 x 0.9 m with a settling weir and a paper-band filter, a high-pressure through-spindle pump set under a light casing, a chiller with a finned condenser, a 0.05 m colour-banded feed line to each machine and return drains from the chip channel",
   "materials": [
    "stainless",
    "CasingGrey",
    "AirBand",
    "cable_black",
    "Water"
   ],
   "place": "north edge behind the machining centre at x +0.6 m, z -2.4 m, top 1.35 m",
   "connects_to": [
    "coolant_in",
    "Five-axis machining centre",
    "Wire spark-erosion machine and dielectric tank"
   ]
  },
  {
   "name": "Chip conveyor, briquetter and sludge chute",
   "function": "takes chip out of the back of the machining centre, squeezes the coolant out of it and sends it out as waste metal",
   "form": "a hinged-belt chip conveyor 2.6 m long rising from the enclosure back to a discharge at 1.30 m, a small briquetting press 1.0 x 0.7 x 1.4 m under it, and a covered chute 0.50 m wide at 35 degrees from the briquette outlet to the south port mouth at 0.80 m with a slide gate",
   "materials": [
    "stainless",
    "iron",
    "CasingGrey"
   ],
   "place": "from the machining centre back along the channel east then south to the south edge tile [3,2]",
   "connects_to": [
    "Pad, machine bases and chip channel",
    "swarf_out"
   ]
  },
  {
   "name": "Mist extraction stack and beacon mast",
   "function": "clears oil mist and spark fume from both machines and shows the cell's state from the yard; the tall element",
   "form": "a 0.35 m stainless duct from a filter unit 0.8 x 0.8 x 1.0 m on the machining centre roof, joined by a branch off the wire machine, rising at the north-east to a cowl at 5.20 m, with a 0.8 m mast above carrying a three-lens stack light 0.18 m across and a 2.4 m vertical LED strip",
   "materials": [
    "stainless",
    "led_teal",
    "beacon_green",
    "beacon_amber",
    "beacon_red",
    "cable_black"
   ],
   "place": "north-east corner at x +3.0 m, z -1.8 m, duct from 2.9 m to the cowl at 5.20 m, mast to 6.00 m",
   "connects_to": [
    "Five-axis machining centre",
    "Wire spark-erosion machine and dielectric tank"
   ]
  },
  {
   "name": "Guard glazing, light curtains and cabinet row",
   "function": "fences the robot envelope without hiding it, and holds the drives and the cell controller",
   "form": "glazed guard panels 2.1 m tall in a stainless frame round the robot and the pallet rack with LED strips in the head rail, two light-curtain post pairs at the conveyor and rack openings, and three light grey cabinets 0.8 x 0.6 x 2.0 m in a row with louvred doors, a lamp cluster and a row of labelled selector switches at 1.5 m",
   "materials": [
    "glass",
    "stainless",
    "led_teal",
    "safety_yellow",
    "cabinet_grey",
    "cable_black"
   ],
   "place": "guarding round the west half of the pad, set back more than 1.2 m from every port mouth; cabinets against the north edge at x -3.0 m facing south",
   "connects_to": [
    "Pallet pool and load robot"
   ]
  },
  {
   "name": "Metrology column and out-feed table",
   "function": "measures the finished part on the pad, so nothing needs a second journey to prove it, and feeds the east conveyor",
   "form": "a coordinate measuring column 1.2 m tall on a 0.8 x 0.6 m granite plate under a light hood with a touch probe and a dial comparator on its arm, and an out-feed roller table 1.6 x 0.80 m at 0.80 m with a stillage of part trays",
   "materials": [
    "stainless",
    "cabinet_grey",
    "iron",
    "led_teal"
   ],
   "place": "east end on the work line, column at x +2.6 m, z +0.2 m, table from x +3.4 m to the east edge tile [4,1]",
   "connects_to": [
    "Pallet pool and load robot",
    "product_out"
   ]
  }
 ],
 "circuits": [
  "stock_in (west [0,1], 0.80 m palletized roller end) -> in-feed end of the pallet lane -> Pallet pool and load robot -> Five-axis machining centre or Wire spark-erosion machine -> robot -> Metrology column -> out-feed table -> product_out (east [4,1], 0.80 m). The same west-east line and the same four ports as G3, so the rung is a drop-in.",
  "coolant_in (south [1,2], 0.65 m flange pair) -> Coolant plant tank and paper-band filter -> high-pressure pump -> through-spindle feed at the machining centre and the dielectric circuit at the wire machine -> chip channel -> back to the tank. Docks a Coolant Valve coolant_out (north [1,0], 0.65 m) south of the pad.",
  "Chip from the machining centre -> hinged-belt chip conveyor -> briquetting press -> covered chute -> swarf_out (south [3,2], 0.80 m bulk chute mouth).",
  "Oil mist and spark fume -> roof filter unit and branch duct -> Mist extraction stack -> cowl at 5.20 m to air. There is no exhaust port on this ladder: the volume is small and the stack terminates in its own cowl."
 ],
 "paint": {
  "painted": "the upper casing bands of both machine enclosures above 2.2 m and the shroud at the foot of the mist stack - about 12 % of what the cameras see, inside the TL5 band of 8-25 %",
  "plain": "machine bases and lower casings, glazing frames, tool magazine, robot pedestal, pallet rack, coolant plant, chip conveyor and briquetter, cabinets, guarding and the metrology column stay stainless, light grey and glass"
 },
 "accents": [
  "led_teal: the vertical strip up the beacon mast at the north-east, the TL5 cue on the tall element",
  "led_teal: strips in the head rail of the guard glazing and a lamp band over the metrology plate; the cabinet row carries a lamp cluster and selector switches only",
  "robot_orange: the six-axis load arm between the two machines, the one thing that moves at human height",
  "safety_yellow: the light-curtain posts at the conveyor and rack openings, set back more than 1 m from every port",
  "beacon_green, beacon_amber, beacon_red: the three-lens stack light on the mast",
  "cable_black: drive and signal cables on trays from the cabinet row to both machines, the robot pedestal and the coolant plant",
  "AirBand: colour bands on the high-pressure coolant feed lines"
 ],
 "moving_groups": [
  {
   "name": "Trunnion",
   "pivot": "trunnion axis at 1.25 m inside the machining centre, running east-west, with the table's own axis on top of it",
   "motion": "tilts through 120 degrees and rotates continuously while the spindle cuts"
  },
  {
   "name": "ToolChanger",
   "pivot": "changer arm axis at 1.9 m on the enclosure wall",
   "motion": "swings 180 degrees to swap a tool between magazine and spindle, every minute or two"
  },
  {
   "name": "RobotArm",
   "pivot": "base yaw axis on the pedestal at x -0.2 m, 0.9 m",
   "motion": "swings between pallet rack, both machine doors and the metrology plate, one pallet at a time"
  },
  {
   "name": "WireHead",
   "pivot": "upper wire head slide at 1.65 m on the wire machine column",
   "motion": "tracks slowly across the work tank while the wire spool feeds and the take-up drum turns"
  },
  {
   "name": "ChipConveyor",
   "pivot": "drive sprocket axis at the discharge end, 1.30 m",
   "motion": "the hinged belt climbs east while the machining centre cuts"
  }
 ],
 "differs_from_previous": [
  "hero changes from an open 2.8 m grinder bed to a fully enclosed 3.0 x 2.4 x 2.9 m stainless and glass cabinet with a second machine beside it: the cell reads as one closed box pair instead of a line of open machines, and the tall element grows from 5.0 to 6.0 m",
  "material era moves from painted steel and stainless with yellow guarding (TL4) to stainless, glazed guards, LED strips and an orange robot arm (TL5)",
  "accent count goes from four groups to seven, and the pad gains a load robot and a pallet pool - the first Machine Tool rung with no worker standing at a machine"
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
  "era": "modern automated, 1990 on",
  "required_accents": [
   "led_teal"
  ],
  "paint_share": [
   0.08,
   0.25
  ],
  "accent_share": [
   0.03,
   0.12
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
