Use case: stylized-concept
Asset type: physically coherent industrial strategy-game module production target, NOT a finished game render.
Create ONE detailed three-quarter southwest elevated orthographic concept of Machine Tool G1 · Lathe and drill. Design freshly from the specification below. No existing asset image is supplied.

Composition: full 10 m east-west by 6 m north-south module, 9.6 x 5.6 m foundation visible, camera looking from southwest so west stock input and south machine working faces are visible. Keep identical neutral soft-daylight style, a grey-green unobtrusive ground plane and generous margins. Do not crop the base, connectors or tallest element. The entire asset must be readable at small strategy-game scale. Human-scale controls but no people or adjacent buildings. No text, labels or logos. No roof/shed covering the module.

Coordinate convention below: X east, Y up, Z south, metres. Footprint spans X [-5,5], Z [-3,3]; maximum height 4.0 m. Actual engineering dimensions and ports take precedence over decorative composition. The target is for a real Blender mesh build, so favour clear broad shapes, readable assembly, purposeful detail and geometry reproducible within a game asset budget. Avoid a pile of generic boxes. Machines must have distinctive cast or fabricated shapes matching their real mechanism. Preserve visible negative spaces around cutting and handling areas. Every major item stands on a support. Bearings support shafts; rotating parts clear solid guards; tools and workpieces occupy usable work envelopes. Trays and ducts connect with plausible continuous paths.

Manufacturing industry paint is muted burnt orange #b8611b, NOT blue: the JSON material alias blue means shared industry paint, resolved to orange for this family. Apply it only to specified painted panels/guards; keep most structure plain weathered iron, machine-grey or stainless as specified. No wholesale orange machines. Localized wear and restrained material variation, no baked dramatic lighting, no exaggerated corrosion, no fantasy steampunk ornament.

Authoritative scoped specification:
{
 "real_world": "A line-shaft machine shop of about 1860: a gap-bed screw-cutting engine lathe with a leadscrew and change wheels, and a pillar drilling machine, both belted from one overhead shaft. References: Joseph Whitworth and Co., Manchester, gap-bed screw-cutting lathes (1850s) and the Whitworth thread standard; William Sellers and Co., Philadelphia, pillar drilling machines (1870s); Holtzapffel, Turning and Mechanical Manipulation vol. 2 (1846), on the slide rest and screw cutting.",
 "role": "The settlement's first module that cuts metal to a size rather than beating it to a shape. Stock and rough forgings arrive west, are turned, faced, bored, screw-cut and drilled, and leave east; swarf goes out south as waste metal. Makes Moving Parts, Tool, Fastener and finished Iron and Steel Parts, and is the module that puts a thread on anything. Stands in the open on its own pad with belt guards and no cover of any kind.",
 "hero": "The gap-bed engine lathe lying along the work line: a 3.4 m cast bed on two low brick plinths with its bed top at 0.85 m and its centres at 1.125 m, 0.55 m swing over the bed and 0.9 m in the gap, headstock with a four-step cone pulley and backgear, leadscrew and change wheels at the west end, saddle, apron and tailstock. Set just south of centre with the spindle axis east-west, broadside to the south-west camera so the whole bed and the belt down from the shaft read in one look.",
 "tall_element": "The line-shaft post and its guard hood: a 0.20 m cast post 3.4 m tall at the north-west carrying the shaft and its widest pulley, the sheet-iron hood over that pulley topping out at 3.90 m.",
 "components": [
  {
   "name": "Pad, machine plinths and swarf channel",
   "function": "carries the machines on something stiff enough to hold a cut, and gathers swarf where it falls",
   "form": "concrete raft 9.6 x 5.6 x 0.30 m with a 0.15 m brick plinth under the lathe bed, which puts the centre of the 0.55 m swing at 1.125 m where an engine lathe's centres belong, and a 0.40 m plinth under the drill column, and a 0.35 m wide swarf channel under a cast grating running south-east between them",
   "materials": [
    "concrete",
    "brick",
    "iron"
   ],
   "place": "whole footprint less a 0.20 m margin; lathe plinth at z +0.6 m, drill plinth at x +1.4 m, channel to the south edge",
   "connects_to": [
    "Swarf tray, hopper and chute"
   ]
  },
  {
   "name": "Line shaft, posts and belt drive",
   "function": "brings shaft power up from the north port and hands it to both machines by belt; the only prime mover on the pad",
   "form": "half coupling at the north port at 1.05 m into a cast bevel box, a 0.09 m vertical shaft in a pedestal to a second bevel at 3.20 m, a 6.0 m line shaft in drop hangers on two 0.20 m cast posts with brass oil cups, three pulleys including a fast-and-loose pair with a striking fork and handle at 1.30 m, and two 0.15 m leather belts down to the lathe cone pulley and the drill",
   "materials": [
    "iron",
    "Leather",
    "brass"
   ],
   "place": "north edge tile [2,0] up to the shaft at 3.20 m running east between posts at x -3.4 m and x +2.6 m",
   "connects_to": [
    "mechanical_in",
    "Gap-bed engine lathe",
    "Pillar drill and marking-off table"
   ]
  },
  {
   "name": "Gap-bed engine lathe",
   "function": "the hero; turns, faces, bores and screw-cuts everything round the settlement makes",
   "form": "cast bed 3.4 x 0.55 m with V and flat ways, a gap 0.45 m deep at the headstock, headstock with a four-step cone pulley and backgear, a 0.35 m faceplate and a three-jaw chuck, leadscrew with change wheels under a hinged cover, saddle with cross slide and compound rest, hand wheels at 1.05 and 1.20 m, tailstock with a 0.05 m barrel, a brass index plate on the headstock and brass oil cups on both spindle bearings",
   "materials": [
    "iron",
    "MachinePaint",
    "brass"
   ],
   "place": "south of centre at z +0.6 m, bed top at 0.85 m, spindle axis at 1.125 m running east-west with the headstock west",
   "connects_to": [
    "Line shaft, posts and belt drive",
    "Suds tank, pump and swan necks",
    "Roller tables and stillage"
   ]
  },
  {
   "name": "Pillar drill and marking-off table",
   "function": "drills and reams to a marked centre, and gives the flat reference the shop measures from",
   "form": "a 0.22 m cast column 2.6 m tall with a bevel head and a 0.32 m cone pulley, hand-lever and screw feed, a swivelling 0.5 m table with T-slots and a machine vice; beside it a marking-off table 1.6 x 1.0 m of planed cast iron at 0.90 m with vee blocks, a scribing block and an angle plate",
   "materials": [
    "iron",
    "MachinePaint"
   ],
   "place": "north-east of centre at x +1.4 m, z -0.4 m; table against the east third of the north edge",
   "connects_to": [
    "Line shaft, posts and belt drive",
    "Roller tables and stillage"
   ]
  },
  {
   "name": "Belt guards and pulley hoods",
   "function": "keeps hands and sleeves out of the belts and the shaft nips - the module's own guarding, in place of any cover over it - and carries the paint",
   "form": "sheet-iron hoods 0.9 x 0.5 m over the three shaft pulleys, two half-round belt guards 2.4 m long following the belt runs down to each machine, and a knee-high rail round the drill belt, all on light iron brackets",
   "materials": [
    "blue",
    "iron"
   ],
   "place": "hoods at 3.20-3.90 m on the line shaft, belt guards running down the north face of each machine to 1.6 m",
   "connects_to": [
    "Line shaft, posts and belt drive"
   ]
  },
  {
   "name": "Suds tank, pump and swan necks",
   "function": "keeps the tool cool and washes the chip out of the cut; the reason the module takes a liquid port",
   "form": "riveted iron tank 1.2 x 0.6 x 0.6 m holding soluble oil and water with a strainer basket, a hand-primed lift pump with a brass cock, and two swan-neck pipes 0.9 m long with hand valves over the lathe tool post and the drill spindle, draining back through the trays",
   "materials": [
    "iron",
    "Water",
    "brass"
   ],
   "place": "tank under the lathe bed at z +1.2 m, rim at 0.60 m; feed from the south edge tile [1,2] at 0.65 m through a flanged pair and the strainer",
   "connects_to": [
    "coolant_in",
    "Gap-bed engine lathe",
    "Pillar drill and marking-off table"
   ]
  },
  {
   "name": "Swarf tray, hopper and chute",
   "function": "collects turnings and drillings and sends them out as waste metal",
   "form": "sheet-iron trays under the lathe bed and the drill table falling into a 1.0 x 0.8 m hopper with a 0.30 m outlet, then a covered chute 0.50 m wide at 35 degrees to the south port mouth at 0.80 m with a hand slide gate",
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
   "form": "two gravity roller tables of 0.10 m iron rollers on trestles at 0.80 m - the in table 2.4 x 0.80 m with a stop bar, the out table 2.0 x 0.80 m - and a timber stillage 1.2 x 0.8 m with part trays beside the out table",
   "materials": [
    "iron",
    "wood"
   ],
   "place": "in table from the west edge tile [0,1] east 2.4 m; out table from x +2.4 m to the east edge tile [4,1]",
   "connects_to": [
    "stock_in",
    "Gap-bed engine lathe",
    "Pillar drill and marking-off table",
    "product_out"
   ]
  },
  {
   "name": "Tool rack, chuck stand and grindstone",
   "function": "holds the cutting tools, chucks and gauges the two machines swap all day, and puts an edge back on them",
   "form": "an iron rack 1.8 x 0.4 x 1.6 m of turning tools, drills and taps with a timber shelf of gauges and a chuck stand below, and a treadle grindstone 0.5 m across in a wet trough",
   "materials": [
    "iron",
    "wood"
   ],
   "place": "south-west beside the lathe headstock, rack against the south edge at x -2.4 m, grindstone at its east end"
  }
 ],
 "circuits": [
  "stock_in (west [0,1], 0.80 m palletized roller end) -> in roller table -> Gap-bed engine lathe and Pillar drill -> out roller table and stillage -> product_out (east [4,1], 0.80 m). West to east across the pad, so a Press product_out (east, 0.80 m) docks straight onto stock_in and an Assembly parts_in (west, 0.80 m) takes the product_out.",
  "mechanical_in (north [2,0], 1.05 m half coupling) -> bevel box -> vertical shaft -> line shaft at 3.20 m -> fast-and-loose pulleys -> two leather belts -> the lathe cone pulley and the drill head. A Shaft: Tee north of the pad delivers on its shaft_south (1.05 m).",
  "coolant_in (south [1,2], 0.65 m flange pair) -> strainer -> Suds tank -> hand pump -> swan necks over the lathe tool post and the drill spindle -> trays -> back to the tank. Docks a Coolant Valve coolant_out (north [1,0], 0.65 m) placed south of the pad.",
  "Turnings and drillings -> Swarf tray and hopper -> slide gate -> swarf_out (south [3,2], 0.80 m bulk chute mouth)."
 ],
 "paint": {
  "painted": "the three sheet-iron pulley hoods on the line shaft at 3.20-3.90 m and the two belt guards below them - the highest ironwork on the pad and about 8 % of what the cameras see, inside the TL2 ceiling of 10 %",
  "plain": "pad, plinths, lathe bed and headstock, drill column, marking-off table, tanks, trays, chutes, racks and the line-shaft posts stay concrete, brick and plain machine iron"
 },
 "accents": [
  "brass: the index plate on the lathe headstock and the oil cups on both spindle bearings, where the operator's hand goes",
  "brass: the oil cups on the line-shaft drop hangers and the cock on the suds pump"
 ],
 "moving_groups": [
  {
   "name": "LineShaft",
   "pivot": "shaft axis at 3.20 m running east-west",
   "motion": "turns continuously whenever the module has drive, with the belts running whether or not a machine is cutting"
  },
  {
   "name": "LatheSpindle",
   "pivot": "headstock spindle axis at 1.125 m, running east-west",
   "motion": "turns the chuck or faceplate; the cone pulley steps set the speed"
  },
  {
   "name": "LatheSaddle",
   "pivot": "slides east-west along the bed ways at 0.85 m",
   "motion": "creeps 1.2 m along the bed under the leadscrew during a cut, then is wound back by hand"
  },
  {
   "name": "DrillSpindle",
   "pivot": "drill spindle axis at 1.6 m, vertical",
   "motion": "turns and feeds down 0.20 m on the hand lever, then springs back"
  }
 ],
 "differs_from_previous": [],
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
  "era": "early industrial, 1800-1880",
  "required_accents": [
   "brass"
  ],
  "paint_share": [
   0.0,
   0.1
  ],
  "accent_share": [
   0.0,
   0.05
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
