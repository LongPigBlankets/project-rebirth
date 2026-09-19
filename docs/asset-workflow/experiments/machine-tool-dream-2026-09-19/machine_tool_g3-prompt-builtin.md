Use case: stylized-concept
Asset type: physically coherent industrial strategy-game module production target, NOT a finished game render.
Create ONE detailed three-quarter southwest elevated orthographic concept of Machine Tool G3 · Precision grinder. Design freshly from the specification below. No existing asset image is supplied.

Composition: full 10 m east-west by 6 m north-south module, 9.6 x 5.6 m foundation visible, camera looking from southwest so west stock input and south machine working faces are visible. Keep identical neutral soft-daylight style, a grey-green unobtrusive ground plane and generous margins. Do not crop the base, connectors or tallest element. The entire asset must be readable at small strategy-game scale. Human-scale controls but no people or adjacent buildings. No text, labels or logos. No roof/shed covering the module.

Coordinate convention below: X east, Y up, Z south, metres. Footprint spans X [-5,5], Z [-3,3]; maximum height 5.0 m. Actual engineering dimensions and ports take precedence over decorative composition. The target is for a real Blender mesh build, so favour clear broad shapes, readable assembly, purposeful detail and geometry reproducible within a game asset budget. Avoid a pile of generic boxes. Machines must have distinctive cast or fabricated shapes matching their real mechanism. Preserve visible negative spaces around cutting and handling areas. Every major item stands on a support. Bearings support shafts; rotating parts clear solid guards; tools and workpieces occupy usable work envelopes. Trays and ducts connect with plausible continuous paths.

Manufacturing industry paint is muted burnt orange #b8611b, NOT blue: the JSON material alias blue means shared industry paint, resolved to orange for this family. Apply it only to specified painted panels/guards; keep most structure plain weathered iron, machine-grey or stainless as specified. No wholesale orange machines. Localized wear and restrained material variation, no baked dramatic lighting, no exaggerated corrosion, no fantasy steampunk ornament.

Authoritative scoped specification:
{
 "real_world": "A cylindrical grinder and a surface grinder of the Churchill, Landis and Jones and Shipman pattern, 1955-1975: a hydraulic table traverse, a wheelhead with its own motor on a swivel slide, a diamond dresser, and a coolant tank with a magnetic separator and a paper-band filter. References: Churchill Machine Tool Company, Broadheath, Manchester, cylindrical grinders; Landis Tool Company, Waynesboro, Pennsylvania; the Jones and Shipman 540 surface grinder, Leicester; Machinery's Handbook, grinding wheels, dressing and allowances.",
 "role": "Finishes hardened work to a size no cutter can hold. Heat-treated blanks and rough-machined parts arrive west, are ground between centres or on a magnetic chuck, washed, gauged and sent east; grinding sludge leaves south. Makes the same goods as the rungs below, but to the tolerance that bearings, valve seats, gauges, hydraulic spools and Tool G4 actually need - which is what stops a Motor, a Compressor or a Pump from leaking or running hot.",
 "hero": "The cylindrical grinder along the work line: a 2.8 m cast bed on a fabricated base, a hydraulic table carrying a headstock and tailstock on centres, and a wheelhead on a swivel slide with a 0.50 m wheel under a heavy guard, its motor and belt housing behind. Set just south of centre with the table travel east-west, wheel guard open to the south-west camera.",
 "tall_element": "The coolant and mist stack at the north-east: the filtration cabinet at 2.2 m with the separator drum on top, and a 0.40 m extraction duct rising from the two machine hoods to a cowl at 4.60 m, with the stack light on a short mast to 5.00 m.",
 "components": [
  {
   "name": "Pad, machine bases and coolant channel",
   "function": "carries the grinders on bases stiff and heavy enough to hold a micrometre, and returns coolant to the filtration plant",
   "form": "concrete raft 9.6 x 5.6 x 0.35 m with two grouted machine bases 0.25 m proud, isolation pads under each, and a stainless-lined coolant channel 0.25 m wide under a grating running east to the filtration cabinet",
   "materials": [
    "concrete",
    "iron",
    "stainless"
   ],
   "place": "whole footprint less a 0.20 m margin; cylindrical grinder base at z +0.6 m, surface grinder base at x +1.6 m, z -0.8 m",
   "connects_to": [
    "Coolant filtration, separator, sludge chute and mist stack"
   ]
  },
  {
   "name": "Cylindrical grinder",
   "function": "the hero; grinds shafts, spindles and bores round and to size between centres",
   "form": "cast bed 2.8 x 0.8 m on a fabricated base, a hydraulic table 1.8 x 0.35 m with dogs and stops, headstock with a driving plate and tailstock with a spring-loaded centre, a wheelhead on a swivel slide with a 0.50 x 0.06 m wheel, a motor and vee-belt housing, a diamond dresser on the tailstock, hand wheels with 0.002 mm dials at 1.05 m, a heavy pressed wheel guard 0.70 m across with a hinged inspection flap and yellow banding over that wheel, the machine's own hydraulic power unit in a 0.9 x 0.6 x 0.7 m case with a sight gauge on the back of the base, and a painted upper casing over the wheelhead",
   "materials": [
    "iron",
    "MachinePaint",
    "blue",
    "safety_yellow"
   ],
   "place": "south of centre at z +0.6 m, base 0.0-0.55 m, table top at 1.00 m, wheel axis east-west at 1.25 m, casing top 1.80 m",
   "connects_to": [
    "Wheel balancing stand, ring-test post and wheel store",
    "Coolant filtration, separator, sludge chute and mist stack",
    "Roller tables, part washer and stillage"
   ]
  },
  {
   "name": "Surface grinder and magnetic chuck",
   "function": "grinds flats, steps and die faces on a chuck that holds the work by magnetism rather than by clamps",
   "form": "column-and-knee surface grinder 1.6 x 1.2 x 1.9 m with a 0.60 x 0.25 m electromagnetic chuck, a hydraulic reciprocating table with 0.55 m of travel, a 0.30 m wheel on a direct motor spindle, a pressed wheel guard 0.45 m across with a hinged inspection flap and yellow banding, a bellows way cover, a painted upper casing",
   "materials": [
    "iron",
    "MachinePaint",
    "blue",
    "safety_yellow"
   ],
   "place": "north-east of centre at x +1.6 m, z -0.8 m, chuck at 0.95 m, casing top 1.95 m",
   "connects_to": [
    "Wheel balancing stand, ring-test post and wheel store",
    "Coolant filtration, separator, sludge chute and mist stack"
   ]
  },
  {
   "name": "Wheel balancing stand, ring-test post and wheel store",
   "function": "keeps the wheels true and balanced and stores the spares that a grinding shop lives on",
   "form": "a bench-mounted wheel balancing stand with its arbors and a ring-test post, and a steel wheel store 1.4 x 0.5 x 1.8 m with shelves of wheels on edge and a diamond dresser drawer",
   "materials": [
    "iron",
    "MachinePaint"
   ],
   "place": "store against the north edge at x -1.0 m with the balancing stand and the ring-test post beside it, all more than 1.2 m from any port",
   "connects_to": [
    "Cylindrical grinder",
    "Surface grinder and magnetic chuck"
   ]
  },
  {
   "name": "Coolant filtration, separator, sludge chute and mist stack",
   "function": "cleans the grinding coolant, pulls the magnetic fines out of it takes the magnetic fines and spent filter cake out as waste metal, and takes the oil mist off both machines; the tall element",
   "form": "a filtration cabinet 1.6 x 1.0 x 2.2 m with a paper-band filter and a sight window, a magnetic separator drum 0.45 m on top with its sludge lip over a 0.8 x 0.6 m stainless hopper with a screw dewatering box and a 0.30 m outlet falling to a covered chute 0.50 m wide at 35 degrees to the south port mouth at 0.80 m with a slide gate, a pump set and a small chiller, and two flexible extraction hoods over the machine wheel guards feeding a 0.40 m duct that rises at the north-east to a cowl at 4.60 m",
   "materials": [
    "stainless",
    "iron",
    "MachinePaint",
    "cable_black",
    "Water"
   ],
   "place": "north-east corner at x +3.2 m, z -1.6 m, cabinet 0.0-2.2 m, drum at 2.2-2.7 m, duct to 4.60 m; hopper under the drum lip with its chute running south-west to the south edge tile [3,2]",
   "connects_to": [
    "coolant_in",
    "Cylindrical grinder",
    "Surface grinder and magnetic chuck",
    "swarf_out"
   ]
  },
  {
   "name": "Guarding, hazard bands and stack light",
   "function": "keeps people clear of the wheel line and the hydraulic table, and shows the state of the cell from the yard",
   "form": "welded rails 1.10 m tall along the north and west of the wheel line with a hinged gate and limit switch, 0.10 m hazard bands on the gate post and the table ends, a red pull-wire post at the west end, and a 0.6 m mast on the mist stack carrying a three-lens stack light 0.18 m across",
   "materials": [
    "safety_yellow",
    "iron",
    "signal_red",
    "beacon_green",
    "beacon_amber",
    "beacon_red",
    "cable_black"
   ],
   "place": "rails round the machine line set back more than 1.2 m from every port mouth; stack light lenses at 4.6-5.0 m on the mist stack",
   "connects_to": [
    "Coolant filtration, separator, sludge chute and mist stack"
   ]
  },
  {
   "name": "Roller tables, part washer and stillage",
   "function": "brings blanks off the west conveyor, washes the coolant and grit off finished parts, and feeds the east conveyor",
   "form": "an in roller table 2.4 x 0.80 m at 0.80 m with a stop bar, a stainless cabinet washer 1.0 x 0.8 x 1.4 m with a basket and a drain to the coolant channel, an out roller table 1.6 x 0.80 m and a stillage 1.2 x 0.8 m of part trays",
   "materials": [
    "iron",
    "stainless"
   ],
   "place": "in table from the west edge tile [0,1] east 2.4 m; washer at x +2.0 m, z +1.4 m; out table to the east edge tile [4,1]",
   "connects_to": [
    "stock_in",
    "Cylindrical grinder",
    "Inspection bench and gauge cabinet",
    "product_out"
   ]
  },
  {
   "name": "Inspection bench and gauge cabinet",
   "function": "the reason the rung exists: nothing leaves until it has been measured",
   "form": "a granite surface plate 1.0 x 0.63 m on a welded stand at 0.90 m with bench centres, a dial comparator stand and an air gauge column, and a light grey gauge cabinet 0.9 x 0.5 x 1.8 m of plug and ring gauges with a lamp over the plate",
   "materials": [
    "stainless",
    "cabinet_grey",
    "iron",
    "cable_black"
   ],
   "place": "south-east against the south edge at x +1.0 m, plate at 0.90 m, cabinet beside it",
   "connects_to": [
    "Roller tables, part washer and stillage"
   ]
  }
 ],
 "circuits": [
  "stock_in (west [0,1], 0.80 m palletized roller end) -> in roller table -> Cylindrical grinder and Surface grinder -> part washer -> Inspection bench -> out roller table and stillage -> product_out (east [4,1], 0.80 m). The same west-east line and the same conveyor ports as G1 and G2, so the rung is a drop-in.",
  "coolant_in (south [1,2], 0.65 m flange pair) -> Coolant filtration cabinet -> pump and chiller -> flood nozzles at both wheels -> coolant channel -> paper-band filter and magnetic separator -> back to the cabinet. Docks a Coolant Valve coolant_out (north [1,0], 0.65 m) south of the pad.",
  "Magnetic fines and spent filter cake -> separator lip -> the filtration plant's own hopper, dewatering screw and covered chute -> slide gate -> swarf_out (south [3,2], 0.80 m bulk chute mouth).",
  "Oil mist from both wheel guards -> flexible extraction hoods -> 0.40 m duct -> cowl at 4.60 m to air. There is no exhaust port on this ladder: the volume is small and the duct terminates in its own cowl."
 ],
 "paint": {
  "painted": "the upper casings over both wheelheads, the top panel of the filtration cabinet and the shroud at the foot of the mist stack - the highest surfaces on each machine and about 13 % of what the cameras see, inside the TL4 band of 8-25 %",
  "plain": "pad and bases, grinder beds and tables, headstock and tailstock, wheel guards, chuck, balancing stand and store, washer, roller tables, inspection bench, cabinets and ducting stay machine grey, iron and stainless"
 },
 "accents": [
  "safety_yellow: banding on both wheel guards and their inspection flaps, and on the gate post of the machine-line rail - the guard that guards a bursting wheel, all more than 1 m from every port",
  "signal_red: the pull-wire post at the west end of the wheel line",
  "beacon_green, beacon_amber, beacon_red: the three-lens stack light on the mist stack at 4.6-5.0 m",
  "cable_black: the tray run along the north edge with a drop cable and a lockable isolator box at every motor - wheelheads, tables, coolant pump and the grinder's own power unit - and the lamp cable over the surface plate"
 ],
 "moving_groups": [
  {
   "name": "GrinderWheel",
   "pivot": "wheelhead spindle axis at 1.25 m, running east-west",
   "motion": "turns fast and continuously while the machine is live; the wheel visibly shrinks between dressings"
  },
  {
   "name": "GrinderTable",
   "pivot": "slides east-west on the bed ways at 1.00 m",
   "motion": "traverses 1.2 m and reverses on its hydraulic dogs, several times a minute"
  },
  {
   "name": "SurfaceTable",
   "pivot": "slides east-west on the surface grinder knee at 0.95 m",
   "motion": "reciprocates 0.55 m and steps across between strokes"
  },
  {
   "name": "SeparatorDrum",
   "pivot": "drum axis at 2.45 m on the filtration cabinet",
   "motion": "turns slowly, lifting a dark band of magnetic fines to the scraper lip"
  }
 ],
 "differs_from_previous": [
  "hero changes from an upright 2.2 m milling column to a low 2.8 m grinder bed with a wheelhead: the silhouette goes back to horizontal but gains a 4.6 m mist stack and filtration cabinet at the north-east, so the tall element grows from a 4.4 m jib to 5.0 m",
  "material era moves from belted machine grey with cables on cleats (TL3) to painted steel and stainless with yellow wheel guarding, a red pull-wire and a three-lens stack light (TL4); the line shaft and both leather belts are gone",
  "accent count goes from three cable runs to four groups - yellow guarding, a red pull-wire, three beacons and a tray run - and the paint moves from guard hoods to the machines' own upper casings"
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
  "era": "post-war industrial, 1940-1990",
  "required_accents": [
   "safety_yellow"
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
