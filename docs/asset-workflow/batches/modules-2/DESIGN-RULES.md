# Batch 2: rules for writing a component brief

A component brief is the text design of one module, written before any geometry. A later agent flow turns each brief
into a spec (`tools/candidates/*.json`), a Blender builder and a staged build. Write for that reader: a builder that
has never seen the game, knows the candidate kit, and will place what you name where you say. Everything below is an
owner ruling or a check the build tooling enforces; `tools/component_briefs.py validate` applies most of them.

Read with this file: `context.json` (port classes and heights, materials by technology level, industries, installed
contracts to dock with, the ladder registry, goods), `example-brief.json` (the shape, filled in), and
`../modules-1/BRIEF.md`, `GRADE-LANGUAGE.md`, `OWNER-FEEDBACK.md` for the long form.

## 1. The game, in the terms a brief uses

- A tile is 2 m. A footprint `[w, h]` is in tiles, centred on the model origin, ground at y = 0, +x east, +z south.
  Tile `[i, j]` counts from the north-west corner. Cameras look from the south-west and north-east and from a high
  strategy view; **the top and the south and west faces are what the player sees most**.
- A port sits in the middle of an edge tile at its class height. Two modules connect only when facing ports touch,
  with the same class and the same height. Heights per class are in `context.json` → `port_classes`. The first height
  is the class tier; use another only where the context lists it and say why.
- **Connection forms** (owner): **pipes** for liquids and gases, **conveyors** (class `palletized`) for solid objects,
  **chutes** (class `bulk`, or `carbon` for Pure Carbon powder) for loose bulk, the **square refractory throat** for
  `heat`, a **half coupling** for `mechanical`. **Electricity is never a visible connection**: no electricity ports,
  no cables to the edge; machines that need power simply have it.
- **Water pipes** are copper with bolted iron flanges, a contents band (blue cold, orange hot) and no flow arrows.
  Build them with `tools/blender/water_pipe_builder.py`.
- **A run of belt is one machine**: one motor at its head, however many sections long. Only corners, merges and changes
  of grade end a run. Corners are driven rollers at Grades 1–2 and curved belts at Grades 3–4
  (`tools/blender/conveyor_piece_builder.py`, `scripts/conveyor_runs.gd`).
- **Bends are never built directly** (owner). The player sets anchors and the belt routes itself between them
  (`scripts/conveyor_route.gd`). Pieces only a route lays, the corners and one-tile sections, are `"routed": true` in
  the catalogue and stay out of the build menu.
- **Heat is one ungraded good.** Heat ports are 1.05 m. The heat port band and the Recovery module's header are
  **orange, never red** (red is reserved for mechanical transmission and real red pressure vessels at TL4). A heat
  port is **not a player connection**: heat passes between two modules that touch, or through the Process Heat
  Recovery module's own map-mode interface. Never describe a heat pipe the player routes (see `DECISIONS.md` §1).
- **A module rotates.** The player presses R, and both the port's tile and its facing rotate with the building, so
  no port face is fixed and no module is unreachable because its only source "faces the wrong way". What does
  constrain a layout is tile occupancy: a 3×3 neighbour docked on one port covers three tiles of that edge.
- **Connector areas.** Two or more connections of the same class gather into one area on a single edge tile, not one
  port per good (`context.json` -> `port_areas`): a `pipe` area holds six (liquids and gases together), a `conveyor`
  area four, a `chute` area four. **Inputs and outputs never share an edge** and sit opposite each other unless the
  brief gives an `adjacent_areas_reason`. The classes in `context.json` -> `adjacency_classes` (heat, mechanical,
  molten steel, hot cast steel, exhaust) keep a single port with its height tier, because they connect by touching.
  A brief writes an area as `{"id", "kind": "in"|"out", "area": "pipe"|"conveyor"|"chute", "offset", "direction",
  "connections": [{"id", "transport_class", "carries": [...]}]}` in `port_areas`, beside any single `ports`.
- Rungs of one ladder keep a **drop-in contract**: same footprint, same ports in the same places. A rung may add a
  port or move one only with a stated reason (`contract_delta`). If the ladder has rungs in `context.json` →
  `ladders`, reuse that contract.
- Dock with what exists. If a module's product feeds an installed module, put the port where that module's port can
  meet it (same class and height, facing edges) and name the pairing in `circuits`.

## 2. How a module must look

- **Technology level, not grade, sets the materials** (`context.json` → `tech_levels`, `materials`):
  TL2 brick and dark iron with **brass** fittings; TL3 dark painted steel with **black cables** on cleats and cast
  junction boxes; TL4 painted steel with **safety-yellow** rails, guards and hazard bands, stack lights, pipe colour
  bands; TL5 stainless and light cabinets with **LED strips**, glass guards, orange robot arms. Each level has one
  required accent; leave it out only with an `accent_waivers` entry and a real reason (a water turbine has no cables).
- **Module ladders start at TL2.** TL1 (timber, rope, thatch) is for primitive buildings only.
- **Industry paint** (material `blue`, tinted in game: metallurgy muted blue, power dark red, manufacturing orange,
  agriculture straw, civic limewash) marks the module without covering it: **2–25 % of what the cameras see** at TL4,
  8–25 % at TL5, at most 25 % at TL3, at most 10 % at TL2. **Put it high**: upper casings, vessel tops,
  hoods, the top band of a tower. Lower halves, skids and ducts stay plain (iron, stainless, brick, concrete).
  Large shells are two-toned, paint above the waist.
- **Chemistry follows the new plants** (owner, 2026-12-23), not forest green. Any module may use any of their accents,
  but a family keeps one at every grade: purple for petrochemicals and separation towers
  (owner, 2026-12-27), oxide red for hot reactors, teal for other chemistry, blue for gas and
  cooling, dark green for liquids. Add a new family to `family_accents` in `style_tokens.json`; the game tints it.
- **In chemistry the colour is the function** (owner, 2026-12-23). Yellow is for safety only and never names a function,
  and red means hot, so a gas receiver is blue even where a real one may be red. Two exceptions follow from this:
  `contactor_g4` has plain steel rails and no safety yellow, and `compressor_g3` has a
  blue receiver. Power and the mechanical transmission keep their reds.
- **Accents are 3–12 % and functional**: a cable runs from somewhere to a motor; a yellow guard guards something.
  Put the level cue on one tall element and near the drive. No yellow within 1 m of a port.
- **The hero** is the defining vessel or machine. It takes a large share of the footprint, stands where the
  south-west and north-east cameras see it, and services route around it and meet it at real nozzles. Every product
  starts at a visible exit on the equipment that makes it.
- **Process legibility** (owner reviews as a plant engineer): heads that suit the pressure, insulation or refractory
  on hot surfaces, supports that allow expansion, separate feed, product and waste paths, relief devices,
  instruments, a visible heat source with its flue where there is one. Detail that lives only in text does not count.
- **Mechanisms must work**: cranks have throws, gears share axes, shafts sit in bearings, pipes end in flanges on
  equipment or at a port, nothing passes through a solid, controls are reachable (handwheels 1.0–1.5 m, platforms
  with rails and a stair or ladder above 2 m).
- **Never**: roofs or sheds on modules (only the Workshop, housing and storage have roofs), fire points or
  extinguishers, computers or consoles unless the owner asked, unexplained tanks or props, oversized box ducts for
  anything but heat or low-pressure air, dangling pipe or cable ends.
- **Each rung looks clearly different from its neighbours**: change at least two of hero scale (about 25 % or more),
  material era and accent count, and give each rung its own silhouette.
- **One tall element** per module, growing along the ladder: a stack, a tower, a gantry, a stack light. It is the
  far-zoom cue and, later, the roof cut-out of an enclosure.
- **Moving parts** are named groups with a pivot, even though nothing animates yet: what turns, slides or tilts, and
  how idle, running and blocked differ (a glow, a flow, a lamp, a stopped wheel).
- **Component count: 2–10.** A brief names the parts a builder places, not every bolt. Ten is the working ceiling;
  **10–15 is an exception** that a higher technology level or grade has to earn (a TL5 cell with a robot loader,
  gowning lobby and filter wall), never a TL2 or TL3 rung. Group small fittings into the assembly they belong to: a
  valve train, a gauge board, a pipe run with its supports are each **one** component, described in its `form`.
- Budgets: about 8–16 thousand triangles near for a 3×3 to 4×3 module, up to 24 thousand for 5×5; ten surfaces
  (materials) at most, sixteen for a module with several moving groups.

## 3. Stacking: the Process Column (proposal for this batch)

The Column chassis is a 3×3 module: a concrete base with the feed pump and the bottom-product draw, and a steel
support frame with a stair tower on the north side. Stackable modules also exist as **slot sections**: a cylindrical
section 2.4 m in diameter and 2.6 m tall with a flanged joint at each end, one side-draw nozzle facing east and a
manway facing the stair landing. The chassis shows as many sections as it has slots filled (G1 two, G2 three, G3
four), with a domed head on top carrying the overhead vapour line. A Fractionating Tray exists only as a slot
section. Contactor, Condenser, Separator, Liquid Filter, Particulate Filter and Reactor each have a stand-alone module
form (their own footprint and ports) **and** a slot-section form; describe the stand-alone form in full and give the
slot form in `slot_form` (what the section shows on its outside so the player can tell sections apart: sight
glasses, jacket, tray-count bands, media hatch). Overall tower height: G1 about 9 m, G2 12 m, G3 15 m.

## 4. Chassis with slots: Workshop, Farm, Cleanroom

These are buildings with attachment modules. Describe the chassis and each attachment as its own brief
(`kind: "attachment"`), sized to bolt onto a named side of the chassis, sharing its eaves height and wall
material. Workshop rooms matter to progression: a module unlocks through its industry's room
(`docs/asset-workflow/promotion-rules.md`), so each room must be recognisable from outside by what stands on or
beside it (a forge chimney, a fume stack and carboys, a pole transformer and insulators, a lineshaft pulley).

## 5. Buildings that are not modules (housing, storage, defence, farms)

`kind: "building"`. They may be TL1, may have roofs where the rule allows (housing, storage, workshop), usually have
no ports; housing from Simple House up has utility ports for the heating supply the design names (`hot_water` at
1.05 m, `gas` at 0.45 m). Walls and wire are 1×1 pieces that repeat; describe the straight piece and say how corner
and gate pieces differ. The civic industry paint is limewash; most of these carry little or no paint, so set
`paint.none_reason`.

## 6. Fields of a brief

See `example-brief.json`. Every field is required; use `[]` or `""` where there is nothing to say.

| Field | What to write |
|---|---|
| `id`, `name`, `family`, `ladder`, `grade`, `tech_level`, `industry`, `kind` | `id` is snake_case and new; `name` follows "Ladder Gn · Type name"; `family` is the builder file the rung will live in; `kind` is `module`, `building`, `slot_section` or `attachment` |
| `role` | What it does in play: what goes in, what comes out, which buildings it completes |
| `real_world` | The one real machine and era it copies, with two or three named references (maker, plant, handbook) |
| `efficiency_story` | Why this rung makes more from less than the rung below, in physical terms the model can show |
| `footprint`, `height_max`, `ports` | The contract. Each port: `id`, `offset`, `direction`, `kind` (`in`, `out`, `two_way`), `transport_class`, `height`, `carries` (goods by catalogue id from `context.json` → `goods`; write `new:<id>` for a good the catalogue lacks) |
| `hero`, `tall_element` | One sentence each: what, how big, where |
| `components` | **2–10 entries** (see below).  `name`; `function`; `form` (shape and rough size in metres); `materials` (kit names from `context.json`); `place` (compass position and height, e.g. "centre, base at 0.4 m, top 4.2 m"); optional `connects_to` |
| `circuits` | One line per path, port to port through named components. Every port appears |
| `paint` | `painted`: which components carry `blue`; `plain`: what stays unpainted; `none_reason` if nothing is painted |
| `accents` | Each accent and the part it sits on |
| `moving_groups` | `name`, `pivot` (where), `motion` (what it does when running) |
| `state_cues` | `idle`, `running`, `blocked`: what the player sees |
| `differs_from_previous` | Two or three concrete differences from the rung below; `[]` for a first rung |
| `capital_components` | Goods from the catalogue the machine plainly contains (`motor`, `vessel`, `compressor`, `filter_media`, `moving_parts`, `piping`, `frame`, alloys…). They seed the provisional construction cost |
| `slot_form` | Only for stackable modules: the outside of the slot section |
| `accent_waivers`, `contract_delta` | Only when needed, each with a `reason` |
| `open_questions` | Decisions for the owner. Be specific; do not pad |
