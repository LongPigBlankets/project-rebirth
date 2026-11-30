# Component briefs: civic_storage

Rendered from `civic_storage.json` by `tools/component_briefs.py render`. Edit the JSON, not this file.

## Low-density Housing G2 · Communal Shack (`housing_g2`)

housing · G2 · TL1 · civic · building · footprint 6×4, up to 4.2 m

**Role.** One clean corrugated-metal shack shelters ten residents in five two-tier bunks. A shared porch leads to the stove-heated room and wash yard.

**Real machine.** A gabled timber-frame bunkhouse clad in unpainted galvanised sheet, raised on stone piers.

**Why it is better than the rung below.** The raised plank floor keeps bedding dry. A rigid skin and a stove provide warmer shelter than the tent, while salvaged material keeps construction accessible.

**Hero.** A continuous silver-grey corrugated gable roof covers the shared porch. Two shuttered windows flank the timber door.

**Tall element.** A sleeved stovepipe and rain cap over the west hearth rise to 4.2 m.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Pad | Supports the dwelling and keeps the approach dry. | Stone pads under timber sleepers, one gravel path and a boarded doorstep. | concrete, wood | Inside the 12 × 8 m plot, with the approach on the south. |
| Shared frame and floor | Houses the communal sleeping room. | A timber frame carries a raised floor and five two-tier bunks. Each upper berth has an aisle-end ladder. | wood | On the main pad, east of the wash yard. |
| Cladding and porch | Keeps the sleeping space dry and shelters the entrance. | Clean galvanised corrugated-metal walls, timber casements, two pairs of shutters and a plank entrance with a shared bench. | wood, iron | On the outer walls and at the south entrance. |
| Roof and flashing | Sheds rain and seals the flue penetration. | Neatly lapped galvanised sheets, a folded ridge cap and an eaves gutter discharging into a hooped water butt. | iron | Over the main frame, with a lower covered porch. |
| Stove and flue | the pad's only heat; burns hand-carried fuel and vents through the roof | A small iron stove on a stone hearth with a flue, roof flashing, storm collar and rain cap. | iron, refractory, copper, ember | At the rear of the west wall. |
| Wash yard | Stores water and fuel for residents. | A stave butt with iron hoops, a bench and bowl, a drying line and a split-log rack. | wood, iron, Water | Along the east wall, clear of the entry path. |

**Paths.**
- The south path leads to the shared porch. Fuel goes from the covered woodpile to the stove. The eaves gutter empties into the wash-yard butt.

**Paint.** painted: ; plain: Bare galvanised sheet, timber joinery, stone and natural textiles.; none_reason: Unpainted TL1 construction.

**Accents.** none

**Moves.** EntryDoor (Swings inward to clear the porch.); Shutters (Swing closed in wet weather.)

**States.** idle: Door closed and bench empty.; running: Stove lit, shutters open and washing on the line.; blocked: Cold stove, closed shutters and an empty wood rack.

**Differs from the rung below.** Rigid braced walls and a raised floor replace the tent poles and fabric sides.; A broad sheet roof, stove flue and shared porch identify a permanent dwelling.

**Capital components.** sawn_lumber, sheet, fastener, salvaged_plastic, scrap

**Open questions.**
- Construction costs remain open.

## Low-density Housing G3 · Shared House (`housing_g3`)

housing · G3 · TL2 · civic · building · sleeps 15 · footprint 8×5, up to 7.4 m

**Role.** Shared home for 15 residents, with five individual beds downstairs and ten upstairs. The ground floor has a fitted kitchen and dining space for all residents. Each floor has an enclosed bathroom with a flushing toilet, handbasin and tub.

**Real machine.** The British and northern-European workers' cottage of about 1840-1880, built either as a brick two-up two-down with a slate roof or as the same plan in weatherboard on a brick plinth. References: the model cottages of the Society for Improving the Condition of the Labouring Classes (Henry Roberts, 1850) for the plan, the stack and the through ventilation; Saltaire and Akroydon company housing, Yorkshire 1853-63, for the terrace detail and the rear service yard; the New England and Scandinavian weatherboard cottage on a masonry plinth for the timber variant. The two variants are one rung: same plan, same massing, same openings, same roof pitch and the same ports; only the wall skin and its trim change.

**Why it is better than the rung below.** Communal Shack loses heat through every lap in its sheet skin and burns hand-carried fuel in a drum stove that throws most of its heat up the flue. A built house has a continuous wall, a floor over a ventilated void, a roof with a real covering and a masonry stack that keeps its heat in the fabric of the house instead of the sky. Because the heat now arrives through a pipe from a plant that burns fuel far more completely than a drum stove ever could, the same fuel warms several houses; and because the walls hold it, the supply runs at a lower rate for the same comfort. The result is more settlers per pad, kept warm through the cold nights that would otherwise kill them.

**Hero.** Two-storey brick house on a 16 × 10 m plot, four metres wider and two metres deeper than the Communal Shack. The house measures 12.4 × 7.6 m, with eaves at 5.2 m, ridge at 6.6 m and the shared entrance facing south.

**Tall element.** The east-end brick flue rises from the kitchen range to a corbelled stack and a clay pot at 7.4 m.

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `service_area.hot_water_in` | [1, 0] | north | in | hot_water | row 0, column 0 | 0.65 m | ['hot_water'] |
| `service_area.gas_in` | [1, 0] | north | in | gas | row 0, column 1 | 0.65 m | ['coal_gas', 'fuel_gas'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth and footing | carries the walls, keeps the ground floor above the damp and makes the two wall variants sit identically | brick footing 0.45 m wide standing 0.5 m proud of the ground, with a slate damp course showing as a dark line at 0.4 m and three 0.22 x 0.14 m airbricks to the underfloor void on the south face | brick, concrete | Beneath the two-storey house on the 16 × 10 m plot. |
| Walls (brick or weatherboard variant) | the skin of this rung in either material - structure and weather in one - and the limewashed civic surface that marks the building as a dwelling from the strategy camera | one envelope built two ways, swapped whole, with no change to plan, openings, roof or the service area. Variant A: 0.34 m solid brick in stretcher bond, segmental arches over the openings, brick-on-edge sills, a plat band at first-floor level and a dentil course under the eaves. Variant B: horizontal weatherboard of 0.15 m boards with a 0.03 m lap on a studded frame, 0.2 m corner boards, a moulded water table over the plinth and plain architraves to every opening. Either skin carries the same limewash, which is a finish on this component and not a part of its own: a rendered panel filling the west gable from 3.8 m to the ridge, 7.6 m wide at its base and following the verge lines to the apex (about 12 m2, with a scribed margin at the plat band), a rendered door surround 1.4 x 2.3 m on the south face, and limewashed reveals to every opening | brick, wood, blue | house block, 0.5 to 5.2 m on all four faces; the limewashed gable panel 3.8 to 6.6 m on the west gable (the gables face east and west, because the ridge runs east-west), the door surround 0 to 2.3 m in the middle of the south face, nothing limewashed below the plat band elsewhere |
| Roof, chimney stack and rainwater goods | sheds water over the whole house, flues the range and the front-room fire, and carries the run-off to the ground | Individually laid clay tiles cover a 12.8 × 8.1 m roof at about 21 degrees. Ridge tiles cap the joint. A brick stack serves the range. Metal gutters and a downpipe feed the rain barrel. | roof, wood, brick, iron, dark | roof eaves 5.2 m and ridge 6.6 m running east-west; stack on the east gable 0 to 7.4 m; gutters at 5.2 m, downpipes to 0.1 m |
| Windows, front door and step | every opening in the house: daylight, the night glow that reads occupancy, and the way in | Six timber sash windows per storey on the front, with stone lintels and sills. A panelled timber door with a transom sits on two stone steps. High-level rear bathroom windows preserve privacy. | wood, dark, iron | The front door faces south, the back door and bathroom windows north. |
| Service area and heating risers | the one face where every supply lands, is metered and is carried into the house, so no connection is a dead end and the player reads the house's heating choice off the stubs | a 1.6 x 0.5 m recess in the north wall on the area tile, carrying the pipe area's bank of six spaced stubs across its face - three columns 0.6 m apart at 0.65 m and 1.25 m, each with its class-coloured band. Two are live: the low left stub takes gas through a brass meter 0.4 x 0.3 m on a bracket with its union and a quarter-turn stopcock with a brass tag; the high left stub takes hot water through a service flange with an isolating valve and a pressure gauge. The other four carry blank caps. Inboard of the recess a 0.05 m lagged hot-water riser and a 0.025 m gas riser run side by side up the inside face of the north wall, visible for 0.6 m through the opening, each with a union and a bracket | brick, brass, copper, Lagging, iron | north face on the area tile [1,0], recess 0.3 to 1.6 m so the 0.65 m stub row clears its sill; risers 0.6 to 2.2 m |
| Yard, coal store and front plot | Shelters fuel for the range and provides a kitchen garden and shared entrance path. | A timber coal store against the west gable, front flagstones, a low picket fence, rain barrel, vegetable rows and climbing-bean canes. | brick, wood, roof, concrete | Around the 12.4 × 7.6 m house, within the 16 × 10 m plot. |
| Fitted kitchen and dining room | Prepares and serves meals for the household. | Cast-iron range, two hobs, a pot, a plumbed Belfast sink with two taps, preparation counter, cupboards and pantry shelves. Two long benches and an end stool serve fifteen places at the dining table. | wood, iron, brass, ceramic | East wing of the ground floor. |
| Stacked bathrooms and indoor plumbing | Provides a private toilet and washing facilities on each floor. | Each room contains a high-cistern WC, pedestal handbasin, enamel tub and a door off the hall. Water risers supply the taps and cisterns. Fixture drains join the rear cast-iron soil stack. | copper, iron, ceramic, wood | North-east corner of both floors, above a shared ground drain. |

**Paths.**
- service_area (north edge, tile [1,0], pipe area, six stubs at 0.65 and 1.25 m) -> connection hot_water_in (hot_water) -> Service area and heating risers: service flange, isolating valve and gauge on the high left stub, then the lagged riser to the range boiler and the first-floor rooms. Hot water is a piped class, so this connection is not a tile-to-tile dock at all: the player draws a pipe run from a Boiler's hot_water_out to this stub, and the Boiler may stand anywhere on the network (DECISIONS.md section 11 - each connection in an area routes on its own run). A street of houses is normally one main with a branch to each.
- service_area -> connection gas_in (gas) -> Service area and heating risers: brass meter and stopcock on the low left stub, then the gas riser to the range and the front-room fire, burnt at the point of use with no distribution loss. Either this connection or hot_water_in is used, never both, and because each stub takes its own run the two may come from different supplies entirely - a Boiler on one side of the settlement and a gas main from the other. The unused stub shows its blank cap, which is how a player reads a house's heating choice from the north side.
- No goods connection: settlers walk in at the front door in Windows, front door and step and out through the back door to the yard; fuel for the range when neither supply is connected is hand-carried into the coal store in Yard, coal store and front plot, and the chimney stack takes the combustion products away in every case.

**Paint.** painted: the limewash on Walls (brick or weatherboard variant): the rendered west gable panel, the door surround and the window reveals, about 9 % of what the cameras see, all of it above the plat band or framing an opening. It is a finish on the wall, not a component; plain: brickwork or weatherboard, plinth, roof tiles, chimney, rainwater goods, yard walls and the whole service bay stay the material they are made of

**Accents.** brass: the gas meter body, its union and the stopcock tag in the north service area recess, the TL2 fitting cue and the only bright metal on the building; copper: the hot-water service riser and its isolating valve in the same recess, so the two supplies read as different metals at a glance

**Moves.** FrontDoor (swings inward as settlers arrive and leave; closed at night); UpperSashes (slide up about 0.2 m in warm weather and shut in cold); GasMeterDial (the index dial turns slowly while gas is being drawn; still when the house is on hot water or unsupplied)

**States.** idle: no smoke from the pots, windows dark, both live stubs shut, no washing on the line; running: a thin shimmer or smoke at the chimney pots, warm light in the ground and first-floor windows at night, the live stub's valve open and the meter dial turning, washing on the yard line; blocked: no supply connected: all six stubs capped, tags hanging, windows dark and shutters to the north closed, and frost held on this roof while the slates of heated neighbours are clear

**Differs from the rung below.** The ten-bed corrugated shack on six by four tiles gives way to a 15-bed, two-storey brick house on eight by five tiles, with a fitted kitchen, two bathrooms and a shared dining table.; material era moves from salvaged sheet, pallet timber and tarpaulin (TL1) to solid brick or weatherboard on a brick plinth with a tiled roof and a masonry stack (TL2); gains the ladder's first paint (limewash on the west gable and the door surround, a finish on the walls rather than a component of its own) and its first accents (brass gas meter, copper hot-water riser), and with them the ladder's first connector area; the improvised pad had none of these

**Capital components.** brick, sawn_lumber, roof_tiles, window_frame, window_glazing, piping

**Open questions.**
- The wood and brick variants are one component with a swapped skin, as this brief always described them, and are no longer counted twice. If the game wants a material cost difference it can read the variant flag; confirm no second asset is wanted.
- The kit has no glazing material below TL5 (glass is TL5-only), so every window here is the dark soot material. Should a low-tech 'glazing' material be added, or is dark glass with painted bars the intended reading at TL2-TL4?
- TL2 (1800-1880, brass fittings) against the design's 'Shared House (wood or brick; requires electricity)' (buildings-and-modules.md section 4). Electric supply is the TL3 cue - cleated black cable and a cast junction box - and an 1840-1880 cottage cannot carry it. Either move Shared House to TL3, which swaps the accent set from brass and copper to cable_black and makes the ladder 1 -> 3 -> 4, or record that the electricity requirement is a simulation abstraction with no visible trace on a TL2 model. This brief assumes the second until the owner rules.
- An area's stubs sit at the area's own rows, 0.65 and 1.25 m, so hot water no longer arrives at its 1.05 m class tier and gas no longer at 0.45 m. Nothing in the kit depends on that today - the batch orphan check in tools/component_briefs.py now walks port_areas and answers a banked connection by its class alone - but it does mean a class height tier stops describing what an area carries, and the linear pipe kit will need a stub fitting at both area rows as well as at the tier heights. Confirm that is the intended consequence of DECISIONS.md section 11.

## Low-density Housing G4 · Generous Housing (`housing_g4`)

housing · G4 · TL4 · civic · building · sleeps 15 · footprint 9×6, up to 8.0 m

**Role.** A detached, insulated home for fifteen residents in five three-bed rooms. Both storeys have an indoor bathroom. Shared spaces include a separate lounge, kitchen and dining area, laundry and a sheltered garden terrace.

**Real machine.** The post-war serviced suburban house of about 1950-1990: a cavity-walled or timber-framed two-storey with a low-pitch tiled roof, a balanced flue, a sealed external meter cabinet and a plumbed bathroom. References: the Parker Morris standards, 'Homes for Today and Tomorrow' (UK, 1961), for the plan, the services and the storage; Levittown, New York 1947-51, for the repeatable serviced plot and the standard service entry; the Swedish Smahus timber-frame house of the 1970s for the insulated timber variant and its rainscreen. As at G3, brick, concrete-block-and-render and timber are one rung: the same envelope, the same openings, the same ports, a different skin.

**Why it is better than the rung below.** The Shared House holds heat in its mass and loses it through single glazing, an open flue and an unfilled cavity; whatever supply it takes, it takes a lot of it. This rung insulates the envelope and the roof, glazes double, and burns or exchanges its heat in a sealed appliance with a balanced flue instead of an open fire, so the heat that arrives stays in. The same district supply therefore heats several of these for every one Shared House, and the house stays comfortable on the coldest nights instead of merely survivable. The mains water inlet closes the other loop: the house deals with its own sanitation and washing, so the settlement stops carrying that load to a Waste Sink.

**Hero.** Two-storey house, 13.6 × 7.63 m on an 18 × 12 m garden plot. Pale concrete blocks define the lower storey. Warm vertical wood–polymer composite boards wrap the upper storey and gables. A picture window opens the lounge to the terrace.

**Tall element.** A block-faced service stack near the east end of the ridge carries a stainless terminal and a separate vent to 7.98 m.

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `service_area.hot_water_in` | [1, 0] | north | in | hot_water | row 0, column 0 | 0.65 m | ['hot_water'] |
| `service_area.water_in` | [1, 0] | north | in | liquid | row 0, column 1 | 0.65 m | ['water'] |
| `service_area.gas_in` | [1, 0] | north | in | gas | row 0, column 2 | 0.65 m | ['fuel_gas', 'methane', 'coal_gas'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Raft and plinth | the level insulated base for the ground floor | Concrete raft with an exposed basalt-coloured edge and a sheltered entry landing. | concrete | Beneath the 13.6 × 7.63 m house on the 18 × 12 m plot. |
| Concrete blocks and composite rainscreen | Insulated envelope with distinguishable masonry and ventilated cladding. | Warm grey split-face concrete blocks in running bond on the ground floor. Cedar-tone wood–polymer composite cladding, raised vertical ribs, dark drip flashing and corner channels on the upper floor. | brick, concrete, wood, blue | Blockwork up to the first-floor flashing at 3.06 m, composite cladding from the flashing to eaves and gables. |
| Roof and rainwater goods | a shallow insulated roof with a real overhang, and the water it sheds taken clear of the raft | Shallow graphite standing-seam roof with overhanging eaves, rafter tails, metal fascia, ridge cap and gutters draining to the four corners. | roof, wood, dark, concrete | Eaves at 5.98 m, ridge at 7.23 m, with the ridge running east–west. |
| Service stack and flue terminal | carries the sealed appliance flue and the soil vent above the roof; the tall element | a 0.6 x 0.6 m rendered stack rising from the plant cupboard against the east gable wall and breaking the south slope 0.8 m in from the east verge, with a 0.15 m stainless flue terminal and cowl to 8.0 m and a 0.11 m soil vent pipe with a cage beside it | concrete, stainless, dark | against the east gable of the house block, 4.0 to 8.0 m |
| Glazing, front door and canopy | the double-glazed openings and the sheltered entrance; the south-west corner the cameras see first | A 4.72 m lounge picture window, wide upper casements and privacy glazing over the bathrooms. A composite canopy with a slatted side screen shelters the front door. | dark, concrete, wood, stainless | South facade, with the picture window to the west and the ramped entrance east of centre. |
| Meter cabinet and service risers | the single sealed service point where every supply in the area lands, and the risers that take them into the house | a recessed cabinet 1.8 x 0.9 x 0.35 m on the area tile with two hinged doors and a louvred panel, its back face carrying the pipe area's bank of six spaced stubs - three columns 0.6 m apart at 0.65 m and 1.25 m, each with its class-coloured band. Three are live: a gas meter and regulator, a water stopcock with strainer and meter, and the hot-water heat-exchanger set with isolating valves and a pressure gauge, every service labelled and colour-banded where it enters; the other three carry blank caps. Behind the cabinet three risers 0.05, 0.028 and 0.022 m run up the inside of the north wall to the first-floor plant cupboard, visible for 0.8 m through the louvre, each clipped and unioned | concrete, stainless, Lagging, AirBand, iron | north face on the area tile [1,0], cabinet 0.4 to 2.0 m so the 0.65 m stub row clears its sill; risers 1.2 to 3.4 m |
| Drainage and gully | the plumbed half of the house: what makes it absorb its own sanitation | a 0.11 m soil stack against the east gable with three branch connections and a rodding eye, an inspection chamber with a 0.45 m square cover set flush in the east standing, and a trapped gully under the kitchen waste | concrete, dark, iron | east gable 0 to 4.0 m; chamber cover flush in the east standing, clear of the wheel track |
| Plot, drive and external lighting | the serviced plot that reads as a modern dwelling at strategy zoom, lit at night | An outdoor dining set on a paved terrace, a continuous ramp to the front landing, entry lamps, a small tree and planted beds. A paved east-side path reaches the louvred heat pump and drainage cover. | concrete, wood, stainless, ember | Front garden and east service strip inside the 18 × 12 m plot. |

**Paths.**
- service_area (north edge, tile [1,0], pipe area, six stubs at 0.65 and 1.25 m) -> connection hot_water_in (hot_water) -> Meter cabinet and service risers: heat-exchanger set and isolating valves, then the lagged riser to the first-floor plant cupboard and the room emitters. Same tile and same area as Housing G3, so a street pipe run serves either rung unchanged; the run is drawn from a Boiler anywhere on the network, not docked against the edge.
- service_area -> connection gas_in (gas) -> Meter cabinet and service risers: meter and regulator, then the banded riser to the sealed appliance in the plant cupboard, whose products leave through the Service stack and flue terminal. Either gas_in or hot_water_in supplies the heating, never both, and each stub takes its own run, so the three services here may come from three different sources; the unused stub is capped behind the cabinet door.
- service_area -> connection water_in (liquid) -> Meter cabinet and service risers: stopcock, strainer and meter, then the cold riser to kitchen, bathroom and appliance make-up. Its waste leaves through the Drainage and gully soil stack to the inspection chamber and the settlement's sewer; this is the loop that lets a Generous Housing absorb its own sanitation instead of loading the Waste Sink.
- No goods connection: settlers walk in at the front door in Glazing, front door and canopy, and refuse leaves by the bin standing in Plot, drive and external lighting.

**Paint.** painted: the limewash on Concrete blocks and composite rainscreen: the rendered band at first-floor head level across the south and west faces, the entrance panel and the soffit line, about 12 % of what the cameras see and all of it high or framing the door. It is a finish on the wall, not a component; plain: brick, render, timber cladding, roof tiles, the service stack, the meter cabinet, drainage, fences and paving stay unpainted

**Accents.** AirBand: the identification bands where the three services enter the meter cabinet and on the risers behind the louvre - the TL4 pipe-colour-band practice, and the way a player tells water from gas from heating at the one place they are all visible; stainless: the flue terminal and cowl at the top of the service stack, the door furniture and the canopy posts

**Moves.** CabinetDoors (the two doors swing open about 100 degrees when the house is being connected or read, otherwise shut); FrontDoor (swings inward as settlers arrive and leave); FlueTerminal (the cowl turns slowly with the wind; a plume shows at the terminal while the sealed appliance fires); RotaryLine (turns a few degrees in wind when it is loaded)

**States.** idle: no plume at the flue terminal, windows dark, bulkhead light off, cabinet doors shut; running: a plume at the flue terminal in cold weather, warm light behind the picture window and upper casements at night, the bulkhead and bollard lights on, washing on the rotary line; blocked: no heating supply connected: both heating stubs capped behind an open cabinet door, no plume, condensation or frost held on this roof while neighbouring roofs are clear, and the bins uncollected on the standing

**Differs from the rung below.** The fifteen beds are grouped into five bedrooms, with a separate lounge and garden dining terrace. A broad picture window, shallow standing-seam roof and screened canopy distinguish G4 from the brick Shared House.; material era moves from solid brick or weatherboard with a tiled roof and an open masonry stack (TL2) to an insulated cavity or rainscreen envelope with double glazing, a stainless balanced-flue terminal and a sealed meter cabinet (TL4); accent count and kind change: the brass meter and copper riser of TL2 are gone, replaced by TL4 pipe identification bands at the cabinet and stainless at the flue terminal; and a third connection (mains water) joins the service area, with the soil stack and inspection chamber that no rung below has

**Capital components.** brick, concrete, insulation, window_frame, window_glazing, piping, roof_tiles

**Open questions.**
- Does mains water become a hard requirement at G4, or may a Generous Housing run unplumbed at reduced effect? As written the connection exists and the drainage is modelled, so an unconnected house should show a capped stub rather than a different model.

## Low-density Housing G5 · Luxury Housing (`housing_g5`)

housing · G5 · TL5 · civic · building · sleeps 15 · footprint 10×8, up to 8.6 m

**Role.** A courtyard residence for fifteen people in seven twin bedrooms and one single suite. Nine beds are downstairs and six are in the upper pavilion. Residents share three indoor bathrooms, a kitchen, a dining table for fifteen, a lounge and a study.

**Real machine.** A contemporary stepped courtyard house with a recessed upper floor and deep covered terrace.

**Why it is better than the rung below.** The recessed upper storey shades the living spaces and leaves room for a private terrace. A compact service core keeps the kitchen and bathrooms close to their supplies.

**Hero.** An L-shaped limestone ground floor shelters a travertine garden court. Recessed full-height windows sit behind vertical oak fins on the upper pavilion. Folded dark zinc edges both flat roof levels.

**Tall element.** The upper pavilion parapet and screened service upstand stay below 8.6 m.

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `service_area.hot_water_in` | [1, 0] | north | in | hot_water | row 0, column 0 | 0.65 m | ['hot_water'] |
| `service_area.water_in` | [1, 0] | north | in | liquid | row 0, column 1 | 0.65 m | ['water'] |
| `service_area.gas_in` | [1, 0] | north | in | gas | row 0, column 2 | 0.65 m | ['fuel_gas', 'methane', 'coal_gas'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Courtyard plinth | Supports both wings around an open court. | An L-shaped ground floor within a 17.96 × 11.09 m envelope. The projecting east wing and west end pier shelter the south-facing garden. | concrete | Within a proposed 20 × 16 m plot. |
| Living wings | Enclose shared living space and private rooms. | Stone-faced lower walls, timber-clad recessed upper pavilion and deeply set windows. | concrete, wood, glass | Along the north and east sides of the garden. |
| Garden terrace | Extends the living room into the court. | Sliding glazed doors open beneath the upper-floor overhang onto one paved terrace and a planted bed. | glass, iron, concrete | Within the stepped southern court, with a Japanese maple, gravel borders, woven seating, a slatted garden bench and inset lighting. |
| Roof and rainwater goods | Drains the two stepped roof levels. | Warm flat roofs with folded metal flashings and side outlets feeding downpipes to the drainage chamber. | iron, concrete | Upper pavilion and lower east wing. |
| Service core | Distributes heat and domestic water. | A discreet street-side meter door opens onto valves and risers grouped behind the kitchen and bathrooms. | iron, stainless | On the north utility face. |

**Paths.**
- service_area on north tile [1,0] brings hot_water_in to the heat exchanger, water_in to kitchen and bathrooms, and gas_in to the heating appliance. Each service has an isolating valve inside the meter door.

**Paint.** painted: Pale mineral finish on the courtyard reveals.; plain: Stone facing, timber screens, metal flashings and glazing.

**Accents.** Brushed metal at the entrance and meter cabinet.

**Moves.** TerraceDoors (Slide behind the fixed glazing to open the court.)

**States.** idle: Terrace doors closed, blinds open.; running: Interior lamps and open garden doors show occupancy.; blocked: Rooms dark and terrace closed.

**Differs from the rung below.** A stepped L-shaped plan encloses a private court where G4 has a broad pitched-roof house.; Deep glazing, stone facing and timber privacy screens concentrate the detail around the sheltered terrace.

**Capital components.** brick, concrete, insulation, window_frame, window_glazing, piping, roof_tiles

**Open questions.**
- The owner specified fifteen beds. Unlocks and construction costs remain open.

## Dense Housing G1 · Basic Apartments (`dense_housing_g1`)

dense_housing · G1 · TL2 · civic · building · footprint 15×10, up to 13.4 m

**Role.** TL2–3 prefabricated walk-up for 50 residents in ten five-bed flats. Two ground-floor flats share the level with the communal kitchen and dining room. Four flats on each upper level open onto shared galleries.

**Real machine.** A low-cost workers’ estate assembled from repeatable timber wall panels and braced posts. Repairs use spare boards and corrugated offcuts.

**Why it is better than the rung below.** Party walls and stacked dwellings put 50 beds under one roof. Residents share cooking, washing and yard space.

**Hero.** Three stacked rows of plain flat doors, two long timber galleries and an exposed return stair stretch across the south face. Faded green and putty panels show uneven replacements.

**Tall element.** Short capped stove flues break the shallow corrugated roofline.

**Authoritative override.** Approved 30 × 20 m site, south entrance and north utility area. All three grades grow taller on the same plot.

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `service_area.hot_water_in` | [1, 0] | north | in | hot_water | row 0, column 0 | 0.65 m | ['hot_water'] |
| `service_area.gas_in` | [1, 0] | north | in | gas | row 0, column 1 | 0.65 m | ['coal_gas', 'fuel_gas'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Panelised shell | Carry three floors on a repeatable frame. | A 23 × 12 m timber-framed block on concrete footings. Board panels, exposed battens, plain casements and corrugated repair sheets share a regular bay spacing. | wood, concrete, iron | Long axis east–west. Reserve the south side for galleries and yard access. |
| Corrugated roof and flues | Shelter the flats and vent the shared stoves. | A shallow single-pitch corrugated iron roof with lapped sheets, restrained edge rust, three sleeved flues and a gutter draining to the yard. | iron, wood | Above the upper flats and their gallery. |
| Flats and common rooms | Give all 50 residents a bed and somewhere to eat. | Each five-bed flat has two sleeping rooms with two and three beds, a table and an operable window. Show the shared range, pantry shelves and long dining tables on the ground floor. | wood, iron, brick | Two flats downstairs and four on each floor above. |
| Stairs and galleries | Give each flat a continuous route to the street. | Braced posts support two continuous timber galleries. A switchback stair joins both to the south yard. Align open landing thresholds and fit pipe rails. | wood, concrete, iron | South facade with the stair at the west end. |
| Washhouse and yard | Support washing and shared sanitation before domestic plumbing. | A copper wash boiler, stone basin, yard tap, three screened privies and lines for drying clothes leave a clear walking route back to the passage. | brick, wood, copper | Shared wash facilities beside the drying yard, clear of the approach to the stair. |
| Utility recess | Connect the street heat supply to occupied floors. | Show capped spare stubs, gas meter, shutoff, lagged heating header and a covered run to the stair riser. | brass, iron, Lagging | North boundary at tile [1,0], clear of resident routes. |

**Paths.**
- The south gate and concrete paths lead to the common kitchen and the foot of the gallery stair. Each upper landing opens directly onto its row of flat doors.
- North service_area feeds hot_water_in to the heating header or gas_in to the stove and heater branch. The yard tap and privies represent shared facilities.

**Paint.** painted: Faded sage and putty paint on replaceable wall panels and doors.; plain: Weathered timber decks, dark iron rails and patched corrugated sheets.

**Accents.** Exposed panel battens, plain iron rail joints and visibly mismatched replacement boards.

**Moves.** EntranceDoors (Doors swing as residents pass.)

**States.** idle: Entrance shut and shared paths clear.; running: Occupied windows show a varied pattern of curtains and warm interior lights.; blocked: An unavailable service is shown at the meter room.

**Differs from the rung below.** The repeated bays and two galleries make a full block of flats legible from street level.; A shallow roof and external timber circulation give G1 a broad, low silhouette.

**Capital components.** sawn_lumber, sheet, frame, window_frame, window_glazing, concrete, piping

## Dense Housing G2 · Modern Apartments (`dense_housing_g2`)

dense_housing · G2 · TL3 · civic · building · footprint 15×10, up to 19.6 m

**Role.** TL3–4 mid-rise for 100 residents. Each of five floors has five four-bed flats. Each flat has two twin bedrooms, a kitchen, a plumbed bathroom and living space.

**Real machine.** A five-storey walk-up with a reinforced-concrete frame, brick infill and a glazed stair on the street face. Long balcony bands reveal the stacked floors.

**Why it is better than the rung below.** Repeating the kitchen and bathroom plan around shared risers brings water, electricity and private sanitation to 25 flats. Two stairways distribute residents across the block.

**Hero.** Five strong horizontal bands of recessed balconies flank a vertical stair window. Deep reveals, cream concrete and warm brick distinguish the rectangular slab from G1’s pitched tenement.

**Tall element.** The stair head and enclosed service cistern rise above the flat parapet to 19.6 m.

**Authoritative override.** Approved 30 × 20 m site, south entrance and north utility area. All three grades grow taller on the same plot.

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `service_area.hot_water_in` | [1, 0] | north | in | hot_water | row 0, column 0 | 0.65 m | ['hot_water'] |
| `service_area.water_in` | [1, 0] | north | in | liquid | row 0, column 1 | 0.65 m | ['water'] |
| `service_area.gas_in` | [1, 0] | north | in | gas | row 0, column 2 | 0.65 m | ['coal_gas', 'fuel_gas'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Frame and infill | Support five floors of flats. | A 25 × 15 m rectangular block of fair-faced concrete columns, recessed brick panels and steel-framed casements. Expose floor edges and put the civic colour at the stair entrance. | concrete, brick, iron, blue | Allow 2.5 m at each end and share the remaining 5 m depth between entry and rear service walk. |
| Balcony bays | Give the flats outdoor space and break up the long elevation. | Recess the balcony slabs behind the column line. Use painted steel guardrails, drain outlets and a few drying racks, chairs and blinds. | concrete, iron | South facade with short returns at both ends. |
| Stairs and lobby | Connect the street to all five landings. | A level entrance opens to a bright dogleg stair. A second enclosed stair discharges independently to the side walk. Glaze one core so its half-landings read from outside. | concrete, iron, dark | Street-facing central bay and far end. |
| Apartment plans | Provide 25 self-contained dwellings. | Stack the kitchens and bathrooms back to back. Give both twin rooms windows. Fit entrance cupboards, an eat-in kitchen and a separate living area. | wood, concrete, iron | Five flats and 20 beds on every floor, including the entrance level. |
| Meter room and risers | Supply domestic water, heat and power. | Route water through a stop valve to stacked wet rooms. Give the heating header and gas meter separate branches. Show a fuse board and conduit behind the service door. | iron, copper, cabinet_grey, Lagging | North service walk and vertical ducts beside the stairs. |
| Roof and service yard | Drain the flat roof and keep the communal work spaces accessible. | Low parapet, stair-head volume, enclosed cistern and internal rainwater drops. Fit a cycle store, refuse doors and an entrance bench at ground level. | roof, concrete, iron | Roof core aligned over the service shaft, doors onto the rear walk. |

**Paths.**
- North service_area connects hot_water_in and gas_in to the heating header and metered gas branch. water_in feeds the cistern and stacked wet rooms. Electricity is an internal building service.
- Both stairs meet the residential hallway on each floor and discharge to open paths at ground level.

**Paint.** painted: Civic colour on the entrance and glazed stair frame.; plain: Exposed concrete and warm infill brick carry the facade.

**Accents.** Recessed balcony shadows, steel window frames and glazed stair landings.

**Moves.** EntranceDoors (Doors swing as residents pass.)

**States.** idle: Entrance shut and shared paths clear.; running: Occupied windows show a varied pattern of curtains and warm interior lights.; blocked: An unavailable service is shown at the meter room.

**Differs from the rung below.** A five-storey concrete slab rises above the shallow-roofed timber prefab.; Recessed concrete balcony bands, a glazed stair and repeated wet-room risers express the change in construction and amenities.

**Capital components.** concrete, brick, rebar, window_frame, window_glazing, piping, wire, motor

## Dense Housing G3 · Luxury Apartments (`dense_housing_g3`)

dense_housing · G3 · TL5 · civic · building · footprint 15×10, up to 39 m

**Role.** TL5 tower for 150 residents. A shared entrance and amenities occupy the ground floor. Each of ten residential floors holds five flats with 2, 2, 3, 4 and 4 beds. All 50 flats have a private kitchen, bathroom and outdoor space.

**Real machine.** A contemporary residential tower on a stone-clad podium with twin lifts, two enclosed stairs, deep loggias and upper-floor setbacks. The lift core, occupied terraces and roof plant each have a distinct outline.

**Why it is better than the rung below.** Lifts and vertically stacked services make ten apartment floors practical. Recessing the upper two floors gives the top apartments planted terraces without expanding the ground footprint.

**Hero.** A limestone podium supports a slender, vertically screened tower. Two upper floors step back beneath a shallow solar canopy. Deep corner loggias, warm soffits and planted roof terraces read as homes from the street.

**Tall element.** The solar canopy and screened lift overrun form a 39 m crown above the stepped terraces.

**Authoritative override.** Approved 30 × 20 m site, south entrance and north utility area. All three grades grow taller on the same plot.

**Connector areas.** Each stub is routed independently; slots are row-major and remain stable.

| Area / connection | Tile | Edge | Kind | Class | Slot | Height | Carries |
|---|---|---|---|---|---|---|---|
| `service_area.hot_water_in` | [1, 0] | north | in | hot_water | row 0, column 0 | 0.65 m | ['hot_water'] |
| `service_area.water_in` | [1, 0] | north | in | liquid | row 0, column 1 | 0.65 m | ['water'] |
| `service_area.gas_in` | [1, 0] | north | in | gas | row 0, column 2 | 0.65 m | ['fuel_gas', 'methane', 'coal_gas'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Podium and entrance | Give residents a level route to the lifts and shared facilities. | Use a 26 × 16 m stone podium with an inset glazed entrance, mail room, parcel lockers, lounge, cycle store and accessible shared WC. Place service doors away from the entrance. | concrete, dark, wood | South entrance faces a 2 m forecourt. Reserve 2 m for the northern service walk. |
| Tower and flats | House 50 apartments with private amenities. | A 25 × 15 m tower sits over the podium. Set the upper two floors back 1.5 m along the south face. Pair and stack wet rooms. Give living rooms and bedrooms external glazing and use sliding screens at direct sun. | concrete, dark, wood | Ten residential floors above the shared ground floor. |
| Loggias and terraces | Give each flat usable outdoor space. | Recess the corner bays into the floor plates. Detail stone returns, warm timber soffits, planting troughs with drains, slim metal handrails and full-height sliding doors. | concrete, wood, stainless | Deep stacked loggias below, planted terraces on the two setbacks. |
| Passenger lifts and stairs | Connect all 11 levels to street exits. | Two lift doors share a visible lobby on each floor. Separate enclosed stairs at opposing ends have full landings and independent ground exits. Align the lift overrun with its shafts. | concrete, stainless, dark | Lifts near the central lobby, stairs at opposite ends. |
| Services and rainwater | Keep heating, water and drainage legible in section. | Route the northern connection bank into a screened meter room with a heat exchanger and water booster. Stack kitchens, bathrooms and soil vents. Terrace drains connect to drops inside the building. | stainless, Lagging, AirBand | North service edge, interior risers and screened roof plant. |
| Solar crown | Make the tower’s final setback recognisable from above. | A shallow pitched metal canopy carries dark photovoltaic glass parallel to the roof. Show slim module joints, a discreet gutter, screened heat pumps and a clear maintenance path from the stair head. | roof, dark, stainless | Crown over the tenth residential floor, with plant behind the screen. |

**Paths.**
- North service_area receives hot_water_in at the heat exchanger, water_in at the booster and gas_in at the metered service branch. Electrical distribution stays internal.
- The level south entrance leads to both lifts. Each flat also reaches two separated stairs. The roof maintenance route lands inside the guardrail.

**Paint.** painted: Muted civic enamel on the entrance and lift-lobby wayfinding.; plain: Pale stone, dark metal, glazing and warm soffits carry the facade.

**Accents.** Bronze-toned screens, low-gloss solar glass and sheltered warm entrance lighting.

**Moves.** EntranceDoors (Doors swing as residents pass.); LiftDoors (Landing doors slide open when a car arrives.)

**States.** idle: Entrance shut and shared paths clear.; running: Occupied windows show a varied pattern of curtains and warm interior lights.; blocked: An unavailable service is shown at the meter room.

**Differs from the rung below.** Eleven levels, a stepped crown and vertical loggias replace G2’s continuous five-storey slab.; Light stone, bronze-toned fins, deep glazing and planted terraces establish the TL5 finish. Twin lifts and the roof plant express the Construction Equipment G3 gate.

**Capital components.** concrete, rebar, concrete_block, window_frame, window_glazing, piping, motor, hydraulic_equipment, insulation

## Dry Storage G2 · Two-storey granary (`storage_g2`)

dry_storage · G2 · TL2 · civic · building · footprint 3×3, up to 6.65 m

**Role.** A hand-worked two-storey granary on the same 6 × 6 m plot as the timber storehouse. The lower door accepts hand-carried goods. A manual sack hoist at the south gable serves the upper storey while workers use an internal stair.

**Real machine.** A compact early industrial granary with masonry infill and a riveted wrought-iron frame. The exposed plate-and-angle posts, bearing plates and built-up lintels take their construction cues from nineteenth-century industrial warehouses. A hand-powered winding barrel and upper loading door serve the loft.

**Why it is better than the rung below.** G2 gains a second usable floor without taking a larger plot. Heavy crates can stay near the lower door while the hoist lifts sacks clear of the apron to dry loft storage. Cross-ventilation and dunnage keep the stock away from damp masonry.

**Hero.** A 5.10 × 4.05 m two-storey granary with rough cast concrete blocks below, red brick loft bays above and exposed dark wrought-iron framing. The flanged loft beam and lintels frame the two south loading doors and the projecting manual hoist beneath the slate gable.

**Tall element.** The main slate ridge runs north–south at about 6.50 m, with its cap within 6.65 m. The projecting iron-bracketed sack hoist stands over the upper doorway on the south gable.

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Solid concrete-block walls and plinth | Supports the ground enclosure and spreads the iron post loads into the plinth. | Large solid cast concrete blocks with rough faces and staggered mortar joints form the lower walls over a continuous plinth. Corner and intermediate posts have full bearing plates and visible anchors. Keep the loading threshold, short steps and ventilated raised working deck clear. | concrete, iron, wood, blue | The body spans x = −2.55 to +2.55 m and z = −2.65 to +1.40 m. The lower floor is at 0.32 m. |
| Iron frame, brick loft and internal stair | Carries the brick loft, upper working deck and gable loads while preserving a separate worker route. | Dark riveted wrought-iron posts align with the bearing plates below. A continuous flanged loft-edge beam carries the red brick bays, and iron lintels span the door openings with their ends bearing at the jamb posts. Riveted cleats join the members. The timber loft deck and stair comprise the working surfaces. Keep the stair handhold, headroom and clear landings. A straight flight can rise 2.43 m in 14 equal rises with 13 goings of about 0.24 m. | iron, brick, wood | Upper floor at 2.75 m. Keep the internal stair, its landing and the hoist operator clear of stacked goods. |
| Slate roof and fixed vents | Sheds rain and provides passive ventilation. | Iron rafters and purlins support the slate roof and ridge cap. Gable infill carries the fixed louvred vents for cross-ventilation. Keep the lifting bay clear of gutters, braces and overhangs. | roof, wood, iron, dark | Eaves at 4.98 m and main ridge at about 6.50 m, running north–south over the 5.10 m span. |
| Sack hoist and projecting gable | Lifts sacks from the apron to the upper loading door. | A projecting iron beam carries the outboard sheave and bears back into the gable frame. Riveted knee brackets return its load to the jamb posts. Lead the rope to a hand-cranked timber winding barrel with ratchet and brass bearing oiler at a protected loft position. A receiving board lets the operator land the sack at the sill. Keep the vertical lift clear of the door, brackets and apron obstacles. | wood, iron, brass, roof | Centre the lift outside the south upper doorway. Keep the beam, pulley and load inside the plot. |
| Loading doors and apron | Receives goods and gives the operator direct access to each storey. | The 2.35 m ground opening and 1.52 m loft opening each have a single timber door strapped to its west jamb. Swing the 2.35 m ground leaf inward and keep its interior sweep clear of the stair and stock. The upper leaf can swing outward at the west jamb and fold back clear of the rope. The lower threshold has steps and the loft sill a removable or hinged guard. The apron gives a sack barrow space to approach and turn away from the suspended load. | wood, iron, concrete | South apron from the front wall at z = +1.40 m to z = +2.95 m. Keep the landing, door swing and lift clear. |
| Storage bays and dunnage | Keeps stock dry and leaves the access routes usable. | Raised working-deck boards keep sacks and hand-carried crates off the masonry. Reserve the receiving space, loft sill and both stair landings. Distinguish the stored goods from the permanent wall and floor structure. | wood, brown, iron | At both floor levels, with the heavier stock downstairs. |

**Paths.**
- Carriers enter from the south apron through the ground loading door to the lower-floor storage bays. Goods leave by the same route. Both grades use hand handling and have no freight ports.
- A sack for the loft is attached to the rope on the apron, raised by the manual winch over the projecting sheave, landed at the upper sill and drawn inside. A worker reaches the loft by the internal stair. Lowering follows the same guarded lift path.

**Paint.** painted: A small civic identification mark on the south concrete blockwork.; plain: Rough cast concrete, red brick, dark wrought iron and slate. Exposed timber is limited to the doors, working decks and receiving board, stair, winding barrel and gable infill.

**Accents.** brass on the manual hoist bearing oiler; dark iron on the frame, rivets, hoist brackets, door straps and winch fittings

**Moves.** SackHoist (The barrel winds or pays out rope over the outboard sheave and the ratchet holds the load between lifts.); GroundDoor (The single door opens clear of the receiving aisle.); UpperDoor (The single loft door opens clear of the rope and sill during a lift.)

**States.** idle: Doors closed, rope and hook secured, fixed gable vents open.; running: The upper door is open, the hoist carries a sack above the apron and the receiving bay is clear.; blocked: The winch is secured, the hook unloaded and incoming sacks wait on the apron when there is no room to receive them.

**Differs from the rung below.** The footprint remains 3×3 tiles. A full upper storey, a 6.5 m gable and a projecting hoist distinguish the silhouette from G1’s single timber storehouse.; A solid concrete-block base and red brick loft in a dark riveted iron frame distinguish G2 from the single-storey timber G1. The slate roof and manual sack hoist retain the early industrial character.

**Capital components.** concrete, brick, iron, sawn_lumber, frame, moving_parts, fastener

## Dry Storage G3 · Industrial dry storage (`storage_g3`)

dry_storage · G3 · TL4 · civic · building · footprint 4×5, up to 10.45 m

**Role.** A single-storey, high-bay pallet warehouse. Independent powered roller lines receive goods from the west and dispatch them to the east. Two south loading bays serve vehicles, with a separate personnel entrance beside the dock.

**Real machine.** A post-war portal-frame distribution shed with profiled steel cladding, translucent rooflights and adjustable pallet racking. A raised concrete dock, roller shutters, hinged levellers and rubber bumpers follow the arrangement used in regional goods depots.

**Why it is better than the rung below.** G2 hoists individual sacks or crates to a loft. G3 handles unit loads on powered rollers and stores them on several rack levels accessible from the main aisle. The loading dock, lifting tables and warehouse floor allow pallets to pass between the two handling levels.

**Hero.** A narrow steel warehouse on an 8 × 10 m plot. Dark ribbed cladding, a cream upper band and two south roller shutters frame the concrete dock. One open bay reveals orange rack beams and the main working aisle.

**Tall element.** A continuous louvred monitor follows the north–south ridge. Its cap stays below 7.95 m and the fixed extract cowls top out at about 8.13 m. A hinged yard mast rises to 10.45 m, carrying the floodlight and amber dock-status lamp above the roof equipment.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `goods_in` | [0, 2] | west | in | palletized | 0.8 m | ['parts', 'steel_parts', 'basic_tools', 'fertiliser', 'preserved_vegetables'] |
| `goods_out` | [3, 2] | east | out | palletized | 0.8 m | ['parts', 'steel_parts', 'basic_tools', 'fertiliser', 'preserved_vegetables'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Slab, dock and levellers | Supports the racks and provides level transfer between warehouse and vehicle. | The raised concrete slab and south dock have a common top at 1.20 m. A recessed dock leveller aligns with a freight door, its hinge behind the edge and its lip spanning to a vehicle bed when deployed. Use rubber bumpers at the vehicle faces. Provide slab cut-outs for the side-port transfer lifts. | concrete, iron, safety_yellow | Warehouse body x = −3.35 to +3.35 m and z = −4.65 to +3.28 m. The south apron ends at z = +4.96 m. |
| Steel portal frame | Supports the high-bay roof and leaves a clear handling aisle. | Bolted steel portal frames span east–west over the 6.70 m body width. Keep columns at the sides and show baseplates, haunches, purlins and end bracing. Frame the south openings and the two side conveyor penetrations independently. | iron | Along the 7.93 m building depth. Eaves at 6.15 m and main ridge at 7.10 m. |
| Cladding, gutters and painted upper band | Keeps out the weather and admits daylight above the stores. | Dark ribbed steel wall and roof sheets, a cream band around the upper walls, and rooflights set into the slopes on each side of the monitor. Flash the ridge, rooflights and side-port hatches. Keep downpipes off door guides, stair landings and transfer paths. | iron, blue, concrete | All four elevations and both roof slopes. |
| Roller doors and personnel door | Separates freight, weather closures and the pedestrian entrance. | Two vehicle-width roller shutters face south, each serving a freight bay. Reserve roughly 2.40 m clear per bay and about 0.90 m for the separate personnel door, leaving room for the portal jambs. The review pose has one raised curtain with its barrel above the opening and the other down. Give the personnel door a clear landing reached from the south, outside both vehicle paths. | iron, safety_yellow, dark | South face, serving the 1.20 m dock. Set racks and stacked pallets back from the openings. |
| Ridge monitor and mast | Exhausts warm air above the racks and signals dock activity. | A continuous ridge monitor and fixed weather cowls sit above the roof openings. Each fan turns beneath its cowl. The separate yard mast has a pinned hinge and a locking point accessible from the guarded monitor walkway. Its floodlight and amber signal lower with the mast to a supported service position alongside the walkway. Keep the swept path clear of the cowls, guardrails and access opening. Carry the supply across the hinge with a flexible cable loop. | iron, beacon_amber, safety_yellow, ember | Along the north–south ridge. The monitor cap stays below 7.95 m, the cowls reach about 8.13 m, and the top of the erected mast is at 10.45 m. |
| Conveyor infeed and outfeed | Moves pallets through each side opening and changes their elevation at the slab. | Two independent, supported roller sections meet the boundary at 0.80 m. The west lift receives a pallet at 0.80 m and raises it to the 1.20 m floor. The east lift accepts a pallet at floor height and lowers it to the 0.80 m exit. Fit drives, end stops and guarded lifting pockets. A clear cross-aisle connects these stations to the working aisle. | iron, cable_black, AirBand, concrete | West input and east output at the centre of tile row 2, z = 0 m. Keep the slab clear beneath the transfer pockets. |
| Racking and aisles | Stores unit loads on several levels reachable from the working aisle. | Bolted steel rack uprights, orange horizontal load beams and pallets of sacks or cartons match the open bay in the concept. Keep the upper loads beneath roof haunches. Face every rack run onto an aisle. Break rows at the side-transfer stations, maintain operating space at both lifts and keep loads clear of the personnel route. | iron, MachinePaint, safety_yellow, wood, brown | Within a single high-bay floor. The main aisle opens onto the south receiving bay. |
| Dock nose, bollards and lighting | Gives workers independent access and keeps the truck docking faces visible. | A handrailed stair approaches the personnel entrance from the south. Within the 1.68 m available apron, recess the top landing into its bay or turn the stair along the dock edge while preserving a south approach. Keep the open door sweep, jamb protectors, stairs, brake edge and lamps outside the leveller path. Use yellow edge markings and dock lamps at the two freight openings. | concrete, iron, safety_yellow, ember | South apron and personnel entrance, with all steps, handrails, bumpers and deployed approach geometry contained by the plot. |

**Paths.**
- goods_in at west [0,2], 0.80 m → infeed rollers → west lift at the slab cut-out → 1.20 m warehouse floor → cross-aisle and main aisle → storage racks.
- Stored pallet → working aisle → east lift at 1.20 m → lower to 0.80 m → outfeed rollers → goods_out at east [3,2].
- A vehicle backs to the protected south dock face. The leveller bridges to the bed, and the open shutter exposes the receiving aisle. Pedestrians climb the separate south stair to their own landing and door.
- Warm air rises through the monitor openings and exits beneath the cowls. Rooflights remain unobstructed beside the monitor.

**Paint.** painted: Cream civic band on the upper elevations and gable peak, with orange industrial coating on rack load beams.; plain: Dark profiled cladding, steel roof and shutter laths, concrete dock, translucent rooflights and roller faces.

**Accents.** safety_yellow on dock nosings, jamb guards and pedestrian protection; beacon_amber on the mast signal head; cable_black on roller and extract drives

**Moves.** Shutter (The lath curtain lifts clear of the cargo opening.); DockLeveller (The dock plate tilts to bridge to the vehicle bed and parks flush.); InfeedRollers (The west rollers carry a pallet inward to the receiving lift.); OutfeedRollers (The east rollers send a lowered pallet through the outlet.); RoofExtract (The impeller turns to draw air through the ridge monitor.)

**States.** idle: The dock plate is parked flush, the rollers are still and the aisle is clear.; running: A shutter is raised over the receiving aisle, one pallet is in transfer and the exhaust fan is turning.; blocked: A pallet waits at the infeed stop, the drive is stopped and the amber signal indicates a held transfer.

**Differs from the rung below.** The 3×3-tile two-storey G2 granary gives way to a 4×5-tile single-storey high-bay shed with multi-level pallet racking.; Timber loading doors and a manual sack hoist are replaced by steel shutters, a truck dock and separate powered pallet interfaces. Dark cladding, the cream band, roof monitor and orange rack beams distinguish the modern building at a distance.

**Capital components.** frame, sheet, concrete, rebar, moving_parts, motor, lighting

## Dry Storage G4 · Automated high-bay warehouse (`storage_g4`)

dry_storage · G4 · TL5 · civic · building · footprint 6×8, up to 13.2 m

**Role.** A unit-load store with two rack banks served by one automatic stacker crane. Pallets enter at the west transfer, wait at the end of the aisle and leave through a separate east dispatch lane. A south vehicle dock and personnel entrance serve the low hall.

**Real machine.** A single-aisle unit-load automated storage and retrieval system, of the floor-running stacker-crane type used by Daifuku. The mast travels along the aisle, the carriage rises on the mast and its telescopic forks transfer pallets sideways into fixed rack bays.

**Why it is better than the rung below.** G3 brings pallets to a warehouse floor where the rack aisle still has to be worked. G4 retrieves individual pallets by rack address and presents them to a dispatch station. The narrow crane aisle leaves more of the high bay available for storage and removes routine pedestrian traffic from the rack faces.

**Hero.** A roughly 13 m rear high bay rises behind a 4.5 m south dispatch hall. Tall inspection glazing in its south façade reveals an orange stacker mast, two banks of stored pallets, cross-braced uprights and the lifting carriage. Low side conveyors align with the hall.

**Tall element.** Sixteen low-tilt graphite solar modules sit below raised, outward-angled eaves on the high bay. A weatherproof electrical cabinet shares the lower dispatch roof with the screened air units. Both roofs drain into side cisterns within the 12 × 15 m envelope.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `goods_in` | [0, 5] | west | in | palletized | 0.8 m | ['parts', 'steel_parts', 'basic_tools', 'fertiliser', 'preserved_vegetables'] |
| `goods_out` | [5, 5] | east | out | palletized | 0.8 m | ['parts', 'steel_parts', 'basic_tools', 'fertiliser', 'preserved_vegetables'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| High-bay shell and slab | Supports the rack feet, crane guides and weather enclosure. | A load-bearing slab beneath the entire rack aisle carries the floor rail and both rack banks. Steel roof framing carries the upper guide. Use pale civic insulated panels, dark trim, tall inspection glazing and upswept eaves. Form open side gutters with hoppers and connected downpipes into slimline rainwater tanks. Place mullions clear of the main sightline to the carriage. | concrete, iron, blue, glass | North part of the 12 × 15 m exterior envelope. The high-bay roofline is about 13 m and all features stay at or below 13.2 m. |
| Rack banks and aisle | Holds addressable pallets either side of the crane. | Two fixed, single-deep rack banks face a common straight aisle. Fit tied uprights, load beams, footplates and row ends. Provide pallet support ledges with room for the fork blades to enter, raise the load and withdraw. Leave the highest pallet clear of the roof and upper guide. | iron, wood, MachinePaint, safety_yellow | Rear high bay, with the long aisle running north–south. Leave its south terminal station accessible from the dispatch hall. |
| Rail-mounted stacker | Travels to the selected rack column. | The driven base carriage sits on a north–south floor rail with supported ends and end stops. A braced upright mast carries lift guides and follows a continuous, aligned upper guide. Keep the entire retracted mast and loaded carriage between the rack faces over the full working travel. The lower rail ends on the high-bay slab at the transfer station. | iron, MachinePaint, cable_black, safety_yellow | In the central aisle behind the glazing. Provide a hard stop before the wall at each end. |
| Lift carriage and telescopic forks | Reaches the selected level and handles a pallet on either side. | A guided carriage climbs the mast on its hoist and guide shoes. A bidirectional fork assembly extends across the aisle into either rack or terminal nest. Tines fit the pallet openings and the nests have open pockets beneath the load. Travel and lift take place with forks retracted. Show the guides, hoist transmission and pallet support. | iron, stainless, cable_black | On the moving mast, below the upper guide even at the highest storage level. |
| Side conveyors and terminal nests | Exchanges pallets between the two boundary ports and the crane. | Two independent powered roller lines connect the west receiving and east dispatch portals to their respective pickup and delivery nests on opposite sides of the southern crane position. Provide an explicit right-angle transfer wherever a lane changes direction. Keep both nests reachable with the crane stopped and keep conveyor frames, gates and cables clear of the crane sweep. | iron, cable_black, led_teal, safety_yellow | Inside the low hall and at the high-bay slab interface. External roller faces are 0.80 m high and centred on z = +3.0 m. |
| Dispatch hall and dock | Provides staging and manual vehicle loading outside the crane aisle. | A low flat-roofed south hall houses the transfer approaches and dispatch staging. A sheltered loading shutter opens above a dock plate with bumpers and impact posts. Place the solar electrical cabinet and its feeder on the opaque west pier, opposite the screened air units. Keep both clear of the inspection glass. Align the dock approach and the internal staging area with the freight opening. | concrete, iron, blue, safety_yellow | South of the high bay. Hall roof about 4.5 m above the apron. The dock face, apron and roller ends fit inside the exterior envelope. |
| Controls, guarding and personnel exit | Keeps the pedestrian route separate from automated transfer and permits supervised maintenance. | Mesh screens and interlocked gates protect the exposed roller portals, machine aisle and maintenance access. Stop buttons and status lamps face the accessible side of the guarding. A separate south personnel door, canopy and clear one-metre approach lead away from the transfer portals and vehicle bay. Retain an accessible exit when the dock shutter is closed. | iron, cabinet_grey, led_teal, safety_yellow, cable_black | South hall and side transfer portals, outside the working aisle. |

**Paths.**
- goods_in, west [0,5] at 0.80 m → receiving rollers → west end-of-aisle nest → fork under the pallet → lift and retract → rail travel and lift → selected rack address.
- Selected rack pallet → carriage forks → retraction and return to the southern terminal station → east delivery nest → dispatch rollers → goods_out, east [5,5] at 0.80 m.
- For manual dispatch, a released load moves through the low hall staging area to the south vehicle dock. Staff enter and leave by the separate personnel door outside the automated cell.
- Position sensing and transfer confirmation release the next move. An occupied destination, unconfirmed fork retraction or open machine guard holds the crane and the affected transfer.

**Paint.** painted: Pale civic panels cover the two building volumes. Dark metal outlines the parapets and inspection glass. A local orange equipment finish identifies the stacker mast.; plain: Concrete apron and plinth, galvanized rollers, steel rail surfaces, pallet loads and rooftop guards.

**Accents.** safety_yellow at genuine impact and access points; led_teal at transfer sensors and portal status lamps; cable_black on drive and carriage services

**Moves.** StackerTravel (The whole stacker travels along the aisle while its head follows the upper guide.); LiftCarriage (The carriage rises or falls between transfer and rack levels.); TelescopicFork (The forks extend to either rack face or terminal nest, then retract within the loaded travel envelope.); DockShutter (The curtain rises clear of the dispatch bay and lowers onto its sill.)

**States.** idle: The crane is parked with forks retracted, the transfer positions are clear and the dock shutter can close.; running: A pallet occupies a confirmed nest or carriage, the mast and lift serve the selected address and the appropriate portal status lamp is lit.; blocked: A held pallet sits against the receiving stop. The affected transfer is inhibited while the destination is occupied or a guard is open.

**Differs from the rung below.** The 8 × 10 m single-storey G3 warehouse with a pitched monitor roof gives way to a 12 × 15 m two-volume building with a tall flat rear bay, low dispatch roof and full-height inspection glass.; A rail-mounted automatic stacker, independent end-of-aisle transfer positions and guarded controls replace G3’s manually worked storage aisle.

**Capital components.** frame, sheet, concrete, rebar, moving_parts, motor, lighting, wire

## Liquid Storage G1 · Riveted tank (`liquid_storage_g1`)

liquid_storage · G1 · TL2 · chemistry · building · footprint 3×3, up to 7.2 m

**Role.** The first liquid store: one riveted iron or timber-stave tank on a brick ring wall, holding water, tar, crude oil, acid or fuel between the plant that makes it and the plant that uses it. Liquid enters and leaves through single pipe ports at 0.65 m, the standard liquid height, on opposite edges, so it drops straight into a line between a Retort, a Condenser or a Water Pump and whatever draws from it.

**Real machine.** The mid-Victorian storage tank in two common forms: a riveted wrought-iron tank on a brick ring wall, as built at railway depots and gasworks, and the timber-stave tank hooped with iron rod used where the liquid attacked iron or the tank had to be built on site. References: the riveted wrought-iron locomotive water tank on brick piers, Great Western and Midland Railway depots, 1850-1900; the gasworks tar well and liquor tank described in Newbigging's 'Handbook for Gas Engineers' (1889); the American timber-stave tank of the Caldwell pattern (1890s) for the stave, hoop and chime detail.

**Why it is better than the rung below.** This is the first rung, so the comparison is with having no store at all: without it a Retort's tar must be drawn the moment it is made or vented, and a pump can only supply what is being used that minute. A tank decouples the two - it buffers hours of production so neither side has to wait on the other - and it does it with the cheapest containment there is, a riveted shell whose seams are caulked rather than welded, standing on a brick ring that carries the load and keeps the base out of the wet. The float gauge on the side is the whole instrument: one pointer that tells a player how much is in there without opening anything.

**Hero.** The tank: a riveted cylinder 4.4 m in diameter and 4.0 m tall standing on a brick ring wall, its shell plates in three courses of visible lap joints with double rows of snap-head rivets, the whole vessel filling most of the 3x3 pad and turned so the gauge board and the ladder face the south-west camera.

**Tall element.** The vent and gauge post: a 0.15 m goose-neck vent pipe rising from the tank top to 7.2 m with a mesh cap, with the float-gauge pulley bracket on the same post and the counterweight hanging beside the shell on a visible cord. It is a thin vertical, but it is the only one, and the moving counterweight is what catches the eye.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `liquid_in` | [1, 0] | north | in | liquid | 0.65 m | ['water', 'tar', 'crude_oil', 'acid', 'diesel'] |
| `liquid_out` | [1, 2] | south | out | liquid | 0.65 m | ['water', 'tar', 'crude_oil', 'acid', 'diesel'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Ring wall and base | carries the tank's weight to the ground and keeps the bottom plates out of standing water | a brick ring wall 4.8 m outside diameter, 0.34 m thick and 1.0 m tall on a rubble footing, filled with compacted sand topped with a bitumen-sanded layer, with four weep holes and a shallow brick catch kerb 0.15 m tall around the outside falling to a gully on the east side | brick, concrete, dark | centre of the pad, -0.3 to 1.0 m |
| Tank shell (riveted-iron or timber-stave variant) | the containment, built two ways for two duties, and the industry paint on its upper course | one 4.4 m diameter, 4.0 m tall shell built two ways and swapped whole, with no change to size, ports or fittings. Variant A, the default for water, tar and oil: three courses of 6 mm plate lapped and double-riveted with snap heads, a riveted angle chime at top and bottom, two 0.5 m bolted inspection covers and a rusted drip stain below each seam. Variant B, for acid and anything else that attacks iron: vertical staves 0.075 m thick with chamfered edges drawn up by six iron hoops of 0.024 m rod with cast lugs and tightening nuts, a chime hoop at the base, and dark weathering below each hoop - and, because a stave shell alone does not make an acid tank, variant B also carries a lead-lined top and manway seat, a stoneware draw nozzle and plug cock with a lead-lined strainer pot, and an external lead-lined float chamber 0.2 m across strapped to the south-west shell in place of the float inside. The top 0.8 m of either shell is painted in the chemistry colour with a scribed edge at the course line, and a painted contents plate 0.5 x 0.3 m sits on the north shell; the two lower courses stay bare riveted iron or weathered stave timber | iron, wood, dark, blue | on the ring wall, 1.0 to 5.0 m; the painted band 4.2 to 5.0 m, the contents plate on the north shell at 3.0 m |
| Tank top, manway, vent and access | closes the tank, lets it breathe as it fills and empties, gives access to clean it, and carries the painted crown | a shallow conical iron top falling 0.25 m to the rim with radial stiffeners - lead-lined on variant B - a 0.6 m hinged manway with six dogs and a hand rail beside it, a 0.15 m goose-neck vent with a mesh cap rising to 7.2 m, and a dip hatch with a brass-rimmed cover; reached by a straight iron ladder of 0.45 m rungs from 0.8 m to the top chime with a back hoop above 2.2 m and a plain iron hand rail 0.9 m tall around the north half of the top. The whole conical top is painted in the chemistry colour, a finish on this assembly rather than a part of its own | iron, brass, dark, blue | over the shell, 5.0 to 5.5 m, vent to 7.2 m; ladder on the east face of the shell 0.8 to 5.4 m, rail on the top |
| Fill and draw pipework | the two ports and the valves that work them; every drop in and out passes here | a 0.075 m fill line entering at the north port at 0.65 m and immediately splitting at a tee into the two ways a source can fill this tank: a top branch rising on two brackets up the north shell to a swan neck over the rim, which cannot siphon back but asks the source for 4.5 m of head; and a bottom branch running straight to a flanged branch in the bottom course through a check valve, which asks for none. A two-way cock at the tee selects the branch. Out: a 0.075 m draw line from a flanged nozzle in the bottom course - stoneware on variant B - through a plug cock with a hand lever and a strainer pot to the south port at 0.65 m, with a 0.05 m drain branch and a bucket-filling cock beside it | iron, brass, dark | fill line on the north face, the tee at 0.8 m, the top branch to 5.2 m and the bottom branch to 1.0 m; draw line on the south face 0.3 to 1.2 m |
| Float gauge and board | the one instrument: shows the level from outside without opening the tank | a cast float inside the tank on a cord over a pulley at the vent post - on variant B a lead float in the external chamber instead, reading the same way - the cord running down the south-west shell to a cast-iron counterweight 0.18 m across hanging beside a painted board 0.3 x 3.6 m marked in feet with brass number plates, the weight riding low when the tank is full | iron, brass, wood | south-west face of the shell, board 1.2 to 4.8 m, pulley at 5.6 m |
| Kerb, sump and standing | catches what spills and gives somewhere to stand while working the cocks | a brick catch kerb enclosing 5.4 x 5.4 m with a 0.4 m square brick sump and a grating at the south-east, a gravelled standing, two timber chocks and a pair of buckets on a rack by the draw cock | brick, concrete, iron, wood | around the ring wall, 0 to 0.4 m |

**Paths.**
- liquid_in (north edge, tile [1,0], liquid 0.65 m) -> Fill and draw pipework: a tee with a two-way cock at 0.8 m picks the branch. The top branch rises 4.5 m up the north shell to a swan neck over the rim and discharges into the top of the tank, so the contents cannot siphon back down the line - but that 4.5 m is head the source has to provide, so it is the branch a pumped source uses, a Water Pump or any module with a discharge pump. The bottom branch goes straight into a flanged branch in the bottom course through a check valve at 0.65 m from end to end, which is what a gravity source uses: a Retort's liquor run, or a Coolant Valve coolant_out. Liquid is a piped class, so the source is joined by a pipe run the player draws and may stand anywhere uphill of the tank; its port face does not have to meet this one.
- Tank shell -> bottom-course nozzle -> plug cock and strainer pot -> Fill and draw pipework draw line -> liquid_out (south edge, tile [1,2], liquid 0.65 m). A Condenser coolant_in is the usual consumer, joined by a pipe run rather than by standing against the south edge. A 0.05 m drain branch and a bucket cock come off the same line below the plug cock, which is how a store is emptied or sampled by hand; neither is a player connection.
- The Float gauge and board is not a port: the float in the tank, or in variant B's external chamber, hangs on a cord over the vent-post pulley to the counterweight on the south-west shell, so the level reads from outside at all times.

**Paint.** painted: the chemistry colour on the two surfaces it sits on: the top 0.8 m of Tank shell (riveted-iron or timber-stave variant) with its contents plate, and the whole conical crown of Tank top, manway, vent and access - about 9 % of what the cameras see, all of it above the waist of the vessel as the two-tone rule requires. Neither is a component of its own; plain: the two lower shell courses in bare riveted iron or weathered stave timber, the brick ring wall, all pipework, the gauge board, ladder, kerb and sump

**Accents.** brass: the number plates on the gauge board, the rim of the dip hatch and the bodies of the plug cock and the bucket cock (stoneware on variant B, where the brass moves to the float-chamber flanges) - the TL2 fitting cue, on the instrument and on every valve a person turns; iron: the hoops, rivets and chime angles left black and unpainted so the tank's construction reads at close range

**Moves.** FloatCounterweight (the counterweight slides down the gauge board as the tank fills and rises as it empties; it is the building's main animation); DrawCock (the hand lever swings a quarter turn when the store is being drawn); Manway (lifts open when the tank is cleaned or dipped, otherwise dogged down)

**States.** idle: counterweight steady on the board, draw cock lever across the pipe, no drip at the sump, vent quiet; running: the counterweight creeping up or down the board, a wet run at the swan neck while filling, the draw cock lever along the pipe, and a faint breathing at the vent cap; blocked: full with nowhere to go: the counterweight hard at the bottom of the board, liquid standing in the catch kerb and a stain down the north shell from the overfilled rim, the draw cock shut

**Differs from the rung below.** first rung

**Capital components.** vessel, piping, brick, sawn_lumber, fastener

**Open questions.**
- Capacity per rung: the tank drawn here is 4.4 m across and 4.0 m tall, about 60 cubic metres. What does a Liquid Storage G1 actually hold, and does the number scale with the same doubling as module throughput?
- The riveted-iron and timber-stave forms are one asset with a swapped shell and are now one component. The swap is larger than the first draft admitted: acid duty also needs the lead-lined top, the stoneware draw nozzle and cock and an external float chamber, because the iron top, iron pipework and cast float would all be destroyed (review M14). That makes the variant a duty choice rather than a player choice - confirm the game picks it from the stored good.
- Should a liquid store be restricted to one good at a time? The contents plate on the shell is drawn as if it is, and a tank that held several liquids at once would be hard to make credible.
- Is there a lead token, or should there be? Variant B needs a lining, a manway seat and a float that acid will not eat. The kit has no lead, so the brief uses the dark soot token for those surfaces, which reads as a dull grey-black lining. Add a lead material, or accept the dark token?

## Liquid Storage G2 · Industrial floating-roof tank (`liquid_storage_g2`)

liquid_storage · G2 · TL4 · chemistry · building · footprint 6×6, up to 13.6 m

**Role.** A bulk liquid store with a single external floating roof. The roof follows the liquid surface while a side-entry mixer and a motor-operated draw valve serve the connected plant.

**Real machine.** Post-war external floating-roof storage, exemplified by the Chicago Bridge & Iron Horton pontoon roof. A shell-mounted stair leads to the top curb. A hinged rolling ladder follows the roof as its rim seal moves against the fixed shell.

**Why it is better than the rung below.** The floating roof reduces the exposed surface and vapour space compared with G1’s vented fixed roof. The rim seal limits breathing losses from volatile liquids. Roof position shows the level directly, and the mixer can keep a compatible stored liquid uniform during draw-off.

**Hero.** The tank: a welded shell 9.0 m in diameter and 9.7 m tall on a ring foundation, filling most of the pad, with the spiral stair wrapping the south and west of the shell so the cameras read the curve, the stair and the open top in one view.

**Tall element.** The fixed stair landing sits at 11.68 m. A gauge pole and instrument head stand above the handrails within the 13.6 m height envelope.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `liquid_in` | [1, 0] | north | in | liquid | 0.65 m | ['crude_oil', 'diesel', 'naphtha', 'water', 'acid'] |
| `liquid_out` | [1, 5] | south | out | liquid | 0.65 m | ['crude_oil', 'diesel', 'naphtha', 'water', 'acid'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Kerbed catchment, ring foundation and base | Supports the shell and collects small local releases in the kerbed apron. | A 9.36 m ring foundation carries the shell above a paved catchment. The working surface is at 0.17 m and the crest at 0.57 m. A grated sump and local culvert drain the apron. Full-tank spill storage, where required, belongs to a separate site impoundment. | concrete, dark, iron, safety_yellow | Inside the 12 × 12 m plot, with the bearing pad at 1.90 m and the sump near the south-east corner. |
| Welded shell | Contains the liquid and guides the roof rim seal. | a welded steel cylinder 9.0 m diameter x 9.7 m tall in five plate courses stepping from 10 mm at the base to 6 mm at the top, with visible weld beads, a 0.75 m bolted base manway, two shell nozzles, a top curb angle at 11.6 m and a wind girder at 8.0 m; gross volume to the curb about 617 cubic metres. The top 2.4 m of the shell and the curb are painted in the chemistry colour with a scribed line at the course joint, and a number and contents panel 1.2 x 0.8 m sits on the south shell just under the band - a finish on the plate, not a part of its own; the four lower courses stay plain | iron, blue | on the ring foundation, 1.9 to 11.6 m - 9.7 m of shell, which is what 1.9 to 11.6 actually measures; the painted band 9.2 to 11.6 m all round |
| Floating roof and rim seal | sits on the liquid and rises with it; the reason the rung exists and its best state cue | An 8.65 m pontoon roof fits inside the 9.0 m shell with 0.175 m nominal clearance radially for the rim seal. A central deck carries wheel tracks, adjustable leg housings, a gauger’s hatch and vacuum breakers. Keep the hatch, legs and fittings clear of the wheel corridor. | iron, dark | On the liquid between the 3.2 m landed and 10.8 m full roof positions. The reviewed pose is 9.03 m. |
| Spiral stair and top platform | the way up the outside and the fixed high point over the roof | A 0.81 m wide spiral stair turns 270 degrees from the apron to a fixed landing at the top curb. Brackets carry its steel grating and yellow rails. The 1.07 × 1.18 m landing has openings aligned with the top tread and the rolling ladder. | iron, safety_yellow | From the 0.18 m approach to the 11.68 m landing, with the fixed hinge at 11.72 m. |
| Rolling ladder | reaches the moving roof from the fixed platform; the mechanism that makes a floating roof workable | An 8.60 m hinge-to-axle ladder pivots 4.42 m from the shell axis. Its two wheels ride on an 8.51 m straight track on the floating deck. The axle sits 0.313 m above deck level. Measured along the track from the shell axis, the axle reaches +1.85 m with the roof landed and −4.16 m with it full, leaving 0.096 m of rail beyond the full-level wheel contact. The treads are horizontal in the displayed pose, with a side exit onto the deck. | iron, safety_yellow | Across a roof diameter between the fixed upper landing and the wheeled end on the pontoon deck. |
| Nozzles, valve set and mixer | the two ports, the valves that work them and the mixer that keeps the contents even | a 0.15 m fill nozzle in the base course to a rising-stem gate valve and a swing check on a pipe support run to the north port at 0.65 m; a 0.15 m draw nozzle with a swing-arm suction inside the tank to a gate valve, a strainer and a motor-operated valve with a grey actuator to the south port at 0.65 m; a 0.3 m side-entry mixer with a 0.5 m ribbed motor on a shell flange at 2.6 m, its cable in a galvanised tray; every line banded at the kerb | iron, cabinet_grey, AirBand, cable_black, concrete | Fill nozzle on the north shell, draw on the south shell, both at 2.44 m stepping down to their edge ports at 0.65 m. The guarded mixer enters the south-east shell at 2.60 m. |
| Level and instrument panel | the readings a floating-roof tank still needs, gathered at ground level where they can be reached | a grey instrument cabinet 0.9 x 0.7 m at 1.4 m on the bund wall holding the tank-gauge counter, a temperature indicator and a high-level alarm lamp, fed by a taped run from the gauge head down the shell in a guide, with a beacon-amber lamp on the cabinet top and a banded impulse line | cabinet_grey, beacon_amber, AirBand, iron | south-west on the bund wall, 1.0 to 2.1 m |

**Paths.**
- liquid_in at the north edge feeds the isolation and check valves, the shell nozzle and the liquid below the floating roof.
- The draw nozzle feeds the strainer and motor-operated valve to liquid_out at the south edge. The mixer has its own sealed shaft penetration.
- The external spiral stair rises from the apron to the fixed landing. The rolling ladder pivots from the landing and its wheels travel on the roof-mounted rails.
- The roof drain discharges to the kerbed catchment. The apron sump drains through the culvert to the site drainage system. Neither drain is a player connector.

**Paint.** painted: the chemistry colour on Welded shell: the top 2.4 m of the plate and the top curb with the contents panel under it, about 16 % of what the cameras see, all of it in the upper quarter of a large shell. It is a finish on the shell, not a component; plain: the four lower shell courses, the floating roof and its seal, spiral stair, rolling ladder, kerb, valve set, mixer, instrument cabinet and standing

**Accents.** safety_yellow: the spiral stair handrail top rail and toe plates, the rolling ladder handrails, the top platform rail and the four bollards at the valve set - all of it fall protection and vehicle protection, and the bollards stand more than 1 m clear of both ports at the north and south kerb; beacon_amber: the high-level alarm lamp on the instrument cabinet, lit when the roof is near the top curb; AirBand: pipe identification bands on the fill and draw lines where they cross the kerb and on the mixer's impulse line

**Moves.** FloatingRoof (rises and falls with the level between 3.2 and 10.8 m; it is the building's main animation and its gauge); RollingLadder (the slope flattens as the roof rises and steepens as it falls; the self-levelling treads stay horizontal throughout); MixerShaft (turns whenever the contents are being blended or drawn); GaugeCounter (digits roll as the roof moves, following the tape from the gauge head)

**States.** idle: The deck holds its level, the mixer is still and the local gauge is steady.; running: Roof position follows inventory, the ladder changes inclination and the mixer shaft turns when blending.; blocked: The high-level indication marks a full tank. At empty the roof rests on its legs at 3.2 m.

**Differs from the rung below.** A 9.0 m welded shell with an open curb replaces G1’s 4.4 m riveted tank, fixed cone roof and brick ring.; A ground-to-curb spiral stair, wheeled roof ladder and visible floating deck replace the vertical access ladder and hanging float indicator.; The TL4 motor-operated draw valve, mixer, grey instruments and yellow access rails distinguish the modern tank from G1’s manual fittings.

**Capital components.** vessel, piping, concrete, motor, moving_parts, frame, sheet

## Liquid Storage G3 · Automated twin-tank farm (`liquid_storage_g3`)

liquid_storage · G3 · TL5 · chemistry · building · footprint 8×6, up to 9.8 m

**Role.** A two-tank transfer station for independently held batches. An operator selects the source or destination at the local control panel. Instrumented branch valves, radar levels and a transfer meter provide feedback through a single inlet and a single outlet.

**Real machine.** A modern atmospheric tank terminal with fixed cone roofs, metered transfer piping and programmable valve selection. Non-contact radar level heads monitor the two vessels while local valve drives report their positions to a PLC.

**Why it is better than the rung below.** Two isolated tanks let the operator hold one compatible batch while receiving or drawing another. The PLC checks the selected route and tank limits, and the meter records the transfer. Segregation and controlled changeover are this grade’s benefits over the single G2 vessel.

**Hero.** Two 5.0 m diameter welded tanks stand on 6.60 m centres at x = −3.30 m and +3.30 m, leaving 1.60 m between the shells. Their common 8.53 m roof bridge and separate radar heads join the larger paired silhouette to the low automated transfer station.

**Tall element.** The east pressure-vacuum vent is the high point, within the existing 9.8 m height envelope. The two radar heads have distinct roof connections and a clear view down into their tanks.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `liquid_in` | [1, 0] | north | in | liquid | 0.65 m | ['water', 'tar', 'crude_oil', 'acid', 'diesel', 'naphtha'] |
| `liquid_out` | [1, 5] | south | out | liquid | 0.65 m | ['water', 'tar', 'crude_oil', 'acid', 'diesel', 'naphtha'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Bund, base and ring foundations | Carries both vessels and contains a release inside a continuous impermeable liner. | A 0.25 m reinforced wall encloses 13.9 × 9.8 m inside. The buried liner floor is at −1.45 m and the wall crest at +1.10 m. The raised working deck drains through grated openings to the liner, with a sump and a normally closed drain. Seal the wall around pipe penetrations. The stair crosses above the intact crest. Use separate bearing pads for the two tank shells. | concrete, dark, iron, wood | Inside the 16 × 12 m plot, with the pump and controls on the exterior service apron. |
| Welded tanks | Separately holds the selected batches. | Two welded steel shells, each 5.0 m in diameter, rise 7.58 m from their bearing surface to the eaves. Show the welded courses, wind girders, green upper band and separate radial shell manways. Place the lower manways clear of the branch pipe flanges and valve-drive access. | iron, blue | On centres x = ±3.30 m. Steel starts at 0.44 m and the eaves are at 8.02 m. |
| Cone roofs, vents and radar heads | Closes and vents each tank and independently measures its liquid level. | Retain the original cone apex at 8.39 m and the 8.53 m bridge surface. Each roof has a dedicated pressure-vacuum vent, a radar level head on its own nozzle, and a dipping hatch in a gated or open-sided service bay. Cable glands and a tray connect each level head to the PLC. A separate float tape and glazed local reader remain at each tank for checking the remote indication. Keep breathers and radar heads outside the walking width of the bridge. | iron, stainless, blue, cable_black | Above the two shells, with the east vent the higher of the two. |
| Motorised tank selection manifolds | Selects one fill destination and one draw source without mixing the stored batches. | A fill header at the rear and a distinct draw header at the front each branch once to each tank. Four independently driven valves have visible position indication, local manual override wheels and flanged shell connections; the fill route includes a check valve. Keep supports, elbows and actuators clear of the spiral stair and both manways. | stainless, iron, cabinet_grey, cable_black | Inside the bund with accessible branch drives and sealed wall penetrations. |
| Metered transfer pump skid | Draws the selected batch and measures delivery to the outlet. | A supported suction line and strainer feed the axial inlet of a centrifugal pump with a guarded coupling and finned electric motor. The discharge passes through a check valve and an inline meter with upstream and downstream connections. Support the rigid spools independently. The pressure gauge and meter transmitter are readable from the apron. | iron, stainless, cabinet_grey, cable_black | South of the wall on the exterior working apron, clear of the bund crossing and south port. |
| Access stair and roof walkway | gets a worker over the bund wall and onto the tank tops | An outside stair and inside return flight meet on a deck crossing above the continuous wall. Keep a walk-off landing inside the bund. A shell-supported stair rises around the west tank to the open entrance on the common bridge, which runs to both dipping-hatch service bays. Carry the bridge on identifiable steel supports, preserve its 8.53 m elevation and protect the stair and both bays with rails. | iron, safety_yellow | South compound crossing, west tank stair and the 8.53 m roof bridge. |
| Local control station and standing | Supervises batch selection and gives the operator outside access to the pump and manifold indications. | A weatherproof PLC cabinet and local HMI display tank A/B selection, levels, valve confirmation and transfer total. Link radar transmitters, branch drives and the meter through cable trays. Place the operator panel on clear standing with access for opening the cabinet door and servicing the skid. | concrete, cabinet_grey, glass, led_teal, cable_black | On the exterior service apron beside the pump and clear of its maintenance approach. |

**Paths.**
- liquid_in → rear fill header → selected tank’s motorised fill valve → shell fill nozzle. The other fill valve stays closed. High-level indication inhibits further filling of that tank.
- Selected tank draw nozzle → its motorised draw valve → separate front suction header → strainer → axial pump inlet → discharge check → inline transfer meter → liquid_out. The pump starts after the selected draw route is confirmed and stops at low level.
- Each roof radar and valve position indicator reports to the PLC. The meter reports the delivered total. The control station selects and verifies the permitted route before changing batches. Shared pipework is cleared between grades where required; incompatible fluids must not be routed together.
- Local spills drain from the working deck to the buried containment liner and sump. The normally closed sump drain is independent of both process headers.

**Paint.** painted: Chemistry green on the upper shell courses and fixed cone roofs of the two tanks.; plain: Lower tank courses, welded seams, concrete containment, pump and straight meter spools.

**Accents.** safety_yellow on bridge and stair rails; cabinet_grey and led_teal on the operator panel, with grey valve drives; cable_black on instrument leads and stainless on the radar nozzles and meter body

**Moves.** PumpRotor (The shaft turns behind its fixed guard during delivery.); PVValves (A vent pallet lifts when its tank breathes.); LevelTapes (The retained float tapes follow the individual levels alongside the independent radar measurements.); ValveHandwheels (A handwheel turns when its valve is switched to local manual override.); ValvePositionIndicators (The indicator turns with the selected valve.)

**States.** idle: Both roof levels are displayed, the pump is still and the panel shows no active transfer.; running: The selected tank and proven valve route light on the panel. On delivery the pump runs and the metered total increases.; blocked: An unconfirmed valve route, full receiving tank or low sending tank inhibits transfer and lights the panel alarm.

**Differs from the rung below.** Two broad fixed-roof tanks on a 16 × 12 m plot replace G2’s single floating-roof shell on 12 × 12 m. Each tank is 1.2 m wider than the earlier 3.8 m twin-tank design.; Paired radar heads, four motorised route valves, a PLC operator panel and a transfer meter distinguish the TL5 station from G2’s roof-mounted mechanical ladder and local gauge.; The separate vessels permit batch segregation and metered automatic changeover. Gameplay storage capacity is set by the simulation.

**Capital components.** vessel, piping, concrete, motor, moving_parts, frame

## Gas Storage G1 · Gasholder (`gas_storage_g1`)

gas_storage · G1 · TL2 · chemistry · building · footprint 5×5, up to 7.8 m

**Role.** The first gas store: a single-lift bell floating in a water-sealed tank inside a guide frame, buffering the hours between a gas works making coal gas and the burners, houses and plant drawing it. Gas cannot be stored for weeks - the holder behaves like a battery, not a warehouse - so it exists to smooth a day, and its own weight is what keeps the mains at pressure.

**Real machine.** The early-Victorian water-sealed gasholder, about 1820-1870: a wrought-iron bell hung in a brick-lined water tank, rising and falling in a frame of cast columns and lattice girders, with the crown weighted to set the main pressure. References: Samuel Clegg's guide-framed holders for the Gas Light and Coke Company, London, from the 1820s; the cast-column and lattice-girder frames of the King's Cross and Fulham holders (1860s-1880s); William Newbigging, 'Handbook for Gas Engineers and Managers' (1889), on tank, bell, cups and grips.

**Why it is better than the rung below.** This is the first rung, so the comparison is with no store at all: a retort bench makes gas continuously while the settlement draws it in bursts, and without a holder everything made while nobody is burning is vented and lost. A holder takes that surplus and gives it back at the evening peak, so the works runs steadily instead of chasing demand. It also does something a tank cannot: the bell's own weight sets the pressure in the main, so the whole distribution network works without a pump. The price is that the store is shallow - hours, not weeks - and the seal is water, so it freezes, it evaporates, and the bell can only rise as far as its rim can travel and still stay under the water: 4.2 m on this tank, not a metre more.

**Hero.** The bell: a riveted iron drum 7.6 m in diameter and 5.4 m deep with a slightly domed crown, hanging in the water tank and rising through the frame between 1.2 m (empty, crown 0.7 m clear of the water) and 5.4 m (full, the lower rim level with the pad and still 0.5 m into the seal water). Its painted crown is the largest single surface on the pad and the thing that moves.

**Tall element.** The guide frame: six cast-iron columns 0.35 m across with moulded capitals standing on the tank coping and rising to 7.0 m - about 1.5 m above the crown's full position, which is as high as a frame needs to be - tied by two tiers of riveted lattice girders and a top curb ring with a finial at each column head to 7.8 m. The frame stands whether the bell is up or down, so it is the constant silhouette.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `gas_in` | [2, 0] | north | in | gas | 0.45 m | ['coal_gas', 'fuel_gas'] |
| `gas_out` | [2, 4] | south | out | gas | 0.45 m | ['coal_gas', 'fuel_gas'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Water tank and coping | holds the water that seals the bell, takes the whole structure's load, and keeps its own level topped up - the seal is the whole safety of the thing | a circular brick-lined tank 8.4 m across and 6.0 m deep, mostly below ground, floor at -5.4 m, with a 0.5 m dressed stone coping standing 0.6 m above the pad and an overflow weir cut in it on the east side that holds the water surface at 0.5 m; a stepped brick apron outside, the water showing dark inside with a slow ripple, a 0.05 m make-up branch with a ball valve in a small brick box on the coping, a brass gauge cock showing the level, a channel from the weir to a gully, and a timber lid over the syphon pot beside it | brick, concrete, Water, dark, iron, brass, wood | centre of the pad, -5.4 to 0.6 m, water surface at 0.5 m; make-up box, gauge cock and weir on the east of the coping, 0 to 0.9 m |
| Bell | the store itself: it rises as gas fills it, its weight pushes gas back out, and its painted crown is the gauge | a riveted iron drum 7.6 m diameter and 5.4 m deep in three plate courses with double-riveted laps, a domed crown with radial stiffeners and a central king post, a cup and grip ring at the lower rim, and eight cast weight boxes bolted round the crown edge. The domed crown and the top 0.7 m of the drum are painted in the chemistry colour with a scribed line at the plate course and a painted holder number on the crown edge - a finish on the bell plate, not a part of its own; the two lower courses stay tarred riveted iron | iron, blue | inside the tank and frame, crown travelling from 1.2 m to 5.4 m - 4.2 m of rise, which sweeps about 190 cubic metres. At the top the lower rim stands at 0.0 m, 0.5 m below the water surface, so the seal still holds; the painted crown travels with it |
| Guide frame | holds the bell true as it rises; the tall element and the building's permanent shape | six cast-iron columns 0.35 m across with moulded bases and capitals on the coping, rising 6.4 m to a head at 7.0 m, tied by two tiers of riveted lattice girders 0.9 m deep at 3.4 m and 7.0 m, cross-braced in every bay with turnbuckle rods, and a top curb ring carrying a small finial at each column head to 7.8 m | iron | on the tank coping, 0.6 to 7.8 m, ring 9.2 m across |
| Guide rollers and rails | the running gear between bell and frame: what makes the rise smooth instead of a jam | twelve cast roller carriages on the bell crown edge, each with a 0.3 m grooved roller on a bracket, running on flat-bar guide rails bolted up the inner face of every column, with grease cups on the roller pins and a stop block on each rail set at the crown's full position of 5.4 m, so the blocks are what the carriages actually meet and no rail runs on blank above them | iron, brass | crown edge and the inner faces of the six columns, rails 1.0 to 5.6 m with the stop blocks at 5.4 m |
| Inlet, outlet and dip pipes | carries gas under the water seal into the bell and back out to the main; both ports live here | a 0.25 m inlet from the north port at 0.45 m running to the tank wall and turning down as a dip pipe under the water seal, with a hydraulic valve box and a lever; a matching 0.25 m outlet dip pipe to the south port at 0.45 m through a governor box 0.6 x 0.6 m with a weighted lever and a brass-cased pressure gauge; both pipes on brick piers with flanged joints and a syphon pot at the low point of each | iron, brick, brass | north and south of the tank, 0.2 to 1.2 m, dipping into the tank below the coping |
| Valve house | the small brick shelter where the holder is worked and watched from | a brick house 1.8 x 1.4 m to 2.8 m with a slated hipped roof, a plank door, one barred window, and inside a slate board with a brass-cased pressure gauge, a holder-position pointer on a cord from the crown, and a hand-wheeled shut-off on the outlet | brick, roof, wood, brass, iron | south-east corner of the pad outside the 9.2 m frame ring, its nearest corner 4.8 m from the pad centre and so clear of the columns, 0 to 2.8 m |
| Crown ladder and catwalk | reach to the crown for tarring, and to the frame top for the rollers | a fixed iron ladder with a back hoop up the south column to the upper girder tier at 7.0 m with a small grid landing and a plain rail, and a hinged ladder from the coping onto the bell crown with a counterweight so it follows the bell, plus a 0.7 m grid catwalk across the crown to the king post | iron | south column 0.6 to 7.0 m; hinged ladder from the coping to the moving crown |

**Paths.**
- gas_in (north edge, tile [2,0], gas 0.45 m) -> Inlet, outlet and dip pipes: hydraulic valve box, then down the inlet dip pipe under the water seal and up inside the Bell, which rises as it fills. Gas is a piped class, so this is not a tile-to-tile dock: the player runs a pipe from a Retort's gas_out to it and the works may stand anywhere on the network. In practice the holder is a stop on the gas main between the works and the settlement.
- Bell -> the bell's own weight pushes gas back down under the seal -> outlet dip pipe and governor box, where the weighted lever sets the main pressure -> gas_out (south edge, tile [2,4], gas 0.45 m). A Burner's fuel_in is the usual consumer, at the same class and height, reached down the same main. Because the holder pressurises the main by weight alone, no pump appears anywhere in this path.
- Seal and water path: Water tank and coping keeps itself topped up through the ball valve and lets surplus run over the coping weir at 0.5 m to a gully, which is what fixes the water line the bell seals against; the syphon pots at the low point of each dip pipe catch condensate and tar carried over from the works, and are drained by hand into a bucket at the Valve house. Neither is a player connection.

**Paint.** painted: the chemistry colour on Bell: the domed crown and its top plate course with the holder number on the crown edge, about 10 % of what the cameras see, and it moves up and down with the bell so the painted surface is also the level indicator. It is a finish on the bell, not a component; plain: the two lower bell courses in tarred riveted iron, the cast guide frame and its lattice girders, the brick tank and coping, all dip pipes, the valve house and the ladders

**Accents.** brass: the pressure gauge cases on the governor box and the valve house board, the grease cups on the twelve roller pins and the water gauge cock on the coping - the TL2 fitting cue, on every instrument and every bearing; iron: the cast columns, capitals and finials left dark and unpainted so the frame reads as the period structure it is

**Moves.** Bell (the crown travels between 1.2 m and 5.4 m as the holder fills and empties; this is the building's whole animation and its gauge); GuideRollers (each roller turns against its column rail as the bell moves); GovernorLever (rocks slightly as the draw changes; the gauge needle beside it follows); CrownLadder (the counterweighted ladder swings up and down to stay on the crown as the bell travels)

**States.** idle: bell part risen and steady, water surface still, governor lever level, gauge needle steady; running: the bell visibly climbing while the works makes gas and sinking while the settlement burns it, ripples spreading from the dip pipes, the boarding ladder tracking the crown, the governor lever working; blocked: full with nowhere to go: the crown at 5.4 m with the roller carriages hard against the stop blocks, gas breaking out at the seal as a line of bubbles round the bell rim, and the inlet valve lever thrown shut - or empty and dead, the crown down on the tank floor with the seal water showing all round it

**Differs from the rung below.** first rung

**Capital components.** vessel, frame, piping, brick, moving_parts, fastener

**Open questions.**
- Capacity per rung: the bell sweeps about 190 cubic metres, not the 250 the first draft claimed. A 5.4 m bell with 4.7 m of immersion cannot rise 5.6 m without lifting its rim clear of the water and losing the seal (review C1), so the travel is capped at 4.2 m. The alternative is to dig the tank and deepen the bell by 1.0 m each, which buys back the 250 at the cost of a deeper excavation - the owner's call.
- Since gas buffers hours, not weeks, should holder capacity be expressed as hours of a works' output rather than a volume, and shown that way in the inspector?
- The bell's height is the level, which is the best gauge in the game - should the model's bell position be driven by actual stored quantity like the floating roof at Liquid Storage G3?
- A water seal freezes. Does the game model a frozen or evaporated seal as a winter failure for this rung, which would give the holder a real reason to be upgraded rather than just enlarged?
- height_max drops from 12.4 m to 7.8 m, because a frame standing to 11.0 m over a crown that stops at 5.4 m is 5.6 m of blank guide rail with a stop block that nothing can reach (review M9). The frame now heads at 7.0 m with finials to 7.8 m. That is a real loss of silhouette, and it is deliberate: it leaves the two-lift G2 at 14.2 m as the rung that is visibly taller. If the owner wants the tall frame back, say so and the brief will record that the rails above the stops are built for a future second lift.

## Gas Storage G2 · Large telescopic holder (`gas_storage_g2`)

gas_storage · G2 · TL3 · chemistry · building · footprint 6×6, up to 14.2 m

**Role.** The middle gas rung: a two-lift telescopic holder in a lattice guide frame, where the crowned inner lift rises first and then draws the open outer drum up after it, sealed against it by a ring of water in a cup, so the same tank stores far more gas and the bell travels much higher. It still sets the main pressure by weight, and it still buffers hours rather than weeks.

**Real machine.** The late-Victorian and inter-war telescopic gasholder, about 1880-1930: two lifts with cup-and-grip seals, running in a frame of riveted lattice standards rather than cast columns, with an electrically driven make-up pump and a pressure recorder in the valve house. References: the two- and three-lift holders of the London, Manchester and Glasgow gasworks from the 1880s; the riveted lattice standard and radial girder frames built by Clayton Son & Co and R & J Dempster; Newbigging's 'Handbook for Gas Engineers and Managers' (1889) on cups, grips and telescopic lifts.

**Why it is better than the rung below.** A single-lift holder can only hold what one bell sweeps, and making that bell deeper means digging the tank deeper, which is the most expensive thing on the site. A telescopic holder gets the extra volume upward instead. Gas can only push on a crown, so the crowned inner lift rises first, out of an outer drum that is open at the top; when the inner lift's grip ring reaches the cup round the outer drum's rim it picks the drum up and the two travel on together, sealed by a ring of water in that cup. The store roughly trebles for the cost of one more bell and a taller frame, with no more excavation at all. The lattice frame does the same trick structurally - riveted lattice standards carry the same guide loads as cast columns at a fraction of the weight, so the frame can be far taller than the tank is wide.

**Hero.** The two lifts: a crowned inner lift 7.6 m across and 5.9 m deep rising first out of an open outer drum 8.2 m across and 5.6 m deep, the inner crown travelling from 1.6 m to 11.6 m, so the hero changes height by 10 m as the store fills.

**Tall element.** The lattice guide frame: eight riveted lattice standards 0.4 m square rising 12.5 m from the tank coping to a head at 13.2 m - about 1.6 m above the inner crown's full position - tied by three tiers of radial lattice girders and a top curb ring with a lightning finial to 14.2 m. It is the tallest chemistry structure in the civic set and reads as a cage of open steel at any zoom.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `gas_in` | [2, 0] | north | in | gas | 0.45 m | ['coal_gas', 'fuel_gas', 'methane'] |
| `gas_out` | [2, 5] | south | out | gas | 0.45 m | ['coal_gas', 'fuel_gas', 'methane'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Water tank and coping | holds the seal water and carries the frame and both lifts | a circular brick-lined tank 9.0 m across and 6.2 m deep with a concrete base slab, a 0.5 m dressed coping standing 0.7 m above the pad with an overflow weir cut in it that holds the water surface at 0.6 m, eight frame bases cast into the coping, a stepped apron outside and the water showing dark within | brick, concrete, Water, dark | centre of the pad, -5.5 to 0.7 m, water surface at 0.6 m; coping outside diameter 10.0 m |
| Outer lift | the second bell to move: an open drum with no crown, so gas cannot lift it directly. It seals in the tank water and carries the cup the inner lift seals in, and it is drawn up by the inner lift's grip ring | a riveted steel drum 8.2 m diameter and 5.6 m deep in three courses, open at the top, with a continuous water cup 0.35 m wide formed round its top rim, a grip ring, sixteen roller carriages on the top curb - two straddling each of the eight standards - and eight bolted weight boxes. The top 0.9 m of the drum is painted in the chemistry colour with a scribed line at the plate course, a finish on the plate rather than a part of its own; the courses below stay tarred riveted steel | iron, blue | in the tank, top rim travelling from 1.4 m to 5.7 m - 4.3 m of rise, which is all the travel it has: its lower rim starts at -4.2 m and at the top stands at 0.1 m, still 0.5 m below the 0.6 m water surface, so the seal holds to the end of the stroke |
| Inner lift | the first bell to move: the only one with a crown, so it is the one gas can push on. It rises out of the outer drum, seals in its cup and then lifts it - and its painted crown is the gauge | a riveted steel drum 7.6 m diameter and 5.9 m deep with a domed crown, radial stiffeners and a king post, a grip ring at its lower rim that hangs in the outer lift's cup, sixteen roller carriages on its crown edge - two straddling each standard - and a crown handrail. The domed crown and the top 0.9 m of the drum are painted in the chemistry colour with a painted holder number on the crown edge, a finish on the plate; the courses below stay tarred riveted steel | iron, blue | inside the outer lift, crown travelling from 1.6 m to 11.6 m: 5.7 m of it alone, until the grip ring meets the outer cup at 1.4 m and the crown stands at 7.3 m, then 4.3 m more with both lifts rising together |
| Lattice guide frame | guides both lifts through their whole travel; the tall element | eight riveted lattice standards 0.4 m square on cast bases, rising 12.5 m to a head at 13.2 m, tied by three tiers of radial lattice girders 1.1 m deep at 4.4, 8.8 and 13.2 m, cross-braced in every bay, with flat-bar guide rails on the inner faces and stop blocks set at each lift's actual top position - the outer carriages at 5.7 m, the inner at 11.6 m - so no rail runs on blank above a block; a top curb ring and a lightning finial and conductor tape to 14.2 m | iron | on the tank coping, 0.7 to 14.2 m, ring 9.6 m across with the standards' outer faces at 10.0 m |
| Inlet, outlet and governor | gas in and out under the seal, and the weighted governor that sets main pressure; both ports live here | a 0.35 m inlet from the north port at 0.45 m on brick piers, turning down as a dip pipe under the seal with a hydraulic valve box and a quadrant lever; a 0.35 m outlet dip pipe to the south port at 0.45 m through a governor box 0.9 x 0.9 m with a weighted lever, a brass-cased pressure gauge and a bypass; syphon pots with screwed caps at the low point of each run | iron, brick, brass | north and south of the tank, 0.2 to 1.3 m |
| Valve house, recorder and make-up pump | where the holder is watched and its seal is kept up; the rung's electrification | a brick house 2.4 x 1.8 m to 3.2 m with a slated roof, a steel door and a barred window, holding a slate board with a brass-cased pressure gauge and a clockwork chart recorder, a grey cast junction box, and outside on a concrete plinth 1.4 x 0.8 m a 0.3 m centrifugal make-up pump close-coupled to a 0.4 m ribbed motor with a guarded coupling, its suction from a small well and its delivery to the tank, with black cable on cleats from the junction box to the motor and to a lamp over the door | brick, roof, cable_black, cabinet_grey, brass, concrete, iron | south-east corner of the pad outside the frame ring, the house's nearest corner 5.5 m from the pad centre and so clear of the 5.0 m standards, 0 to 3.2 m |
| Stairs, landings and crown ladder | access up the frame and onto whichever crown is where | a 0.9 m steel stair wrapping the frame in the 1.0 m annulus between the standards and the pad edge, rising clockwise with a landing at each girder tier to 13.2 m, with a two-rail handrail and toe plates, and a counterweighted boarding ladder from the top landing onto the inner lift crown that follows it through its travel, plus a grid catwalk across the crown to the king post | iron | wrapping the frame, 0.7 to 13.2 m; boarding ladder tracking the crown between 1.6 and 11.6 m |
| Water service, overflow and compound | keeps the seal up, takes what runs over, and gives ground to work from | a make-up line from the pump with a ball valve in a brick box on the coping, a brass water gauge cock, the overflow weir cut in the coping on the east with a channel to a gully, a gravelled standing in the 1.0 m annulus round the tank with a stone kerb, four bollards at the valve house and a wire fence with a gate to the north-east | brick, concrete, iron, brass, Water | the margin of the pad around the tank, 0 to 0.9 m. Plot budget on the 12.0 x 12.0 m pad: coping outside diameter 10.0 m centred, leaving a 1.0 m annulus all round for the wrapping stair and the standing, with the valve house and pump plinth in the south-east corner outside the frame ring; nothing crosses the pad edge |

**Paths.**
- gas_in (north edge, tile [2,0], gas 0.45 m) -> Inlet, outlet and governor: hydraulic valve box and inlet dip pipe under the seal -> into the Inner lift, which is the only bell with a crown for gas to push on, so it is the one that rises first. It climbs alone from a crown at 1.6 m to 7.3 m, at which point its grip ring reaches the cup on the Outer lift's rim at 1.4 m and picks the drum up; from there both rise together for 4.3 m more to a crown at 11.6 m, where the outer drum's lower rim is still 0.5 m under the water. Same class, height and column as Gas Storage G1, so an existing works line docks unchanged.
- Inner lift and Outer lift -> the weight of both bells pushes gas back down under the seal -> outlet dip pipe and governor box, whose weighted lever sets main pressure -> gas_out (south edge, tile [2,5], gas 0.45 m). On the way down the outer drum grounds first and the inner lift settles back into it. As at G1 there is no pump in the gas path; the store pressurises the main by weight.
- Seal and water path: the motor-driven make-up pump in Valve house, recorder and make-up pump draws from a small well and feeds the tank through the ball valve in Water service, overflow and compound; surplus runs over the coping weir at 0.6 m to a gully, which is what fixes the water line both seals work against, and the cup between the two lifts is topped from the tank as the bells work. Syphon pots on both dip pipes catch tar and condensate and are drained by hand. None of this is a player connection.

**Paint.** painted: the chemistry colour on the two surfaces it sits on: the domed crown and top course of Inner lift with the holder number on the crown edge, and the top course of Outer lift - about 12 % of what the cameras see. It rides up and down with the bells, so the painted band doubles as the level indicator. Neither is a component of its own; plain: the lower courses of both lifts in tarred riveted steel, the whole lattice frame, the brick tank and coping, dip pipes, governor, valve house, stairs and compound

**Accents.** cable_black: the cleated cable from the grey cast junction box in the valve house to the make-up pump motor and the lamp over the door - the TL3 cue, on the holder's only drive; cabinet_grey: the junction box and the chart recorder case on the valve house board; brass: the pressure gauge cases on the governor and the board, and the water gauge cock on the coping

**Moves.** InnerLift (the crown travels from 1.6 m to 11.6 m. It is the crowned bell, so gas lifts it first: it rises alone to 7.3 m, then its grip ring engages the outer cup and the two go on together); OuterLift (stays down until the inner lift's grip ring reaches its cup, then travels with it from a top rim of 1.4 m to 5.7 m; it has no crown, so nothing else can lift it); MakeUpPump (the guarded coupling turns whenever the seal is being topped up); BoardingLadder (the counterweighted ladder swings to follow the inner crown through its 10 m of travel); RecorderChart (the chart turns and the pen traces main pressure while the holder is working)

**States.** idle: both crowns steady, water still, pump stopped, recorder pen drawing a flat line; running: the inner lift climbing out of the outer drum first, then the drum coming up after it once the grip ring takes the cup, the painted bands walking up the frame, ripples at the dip pipes, the pump cutting in to top the seal, the recorder pen tracing a working line; blocked: full with nowhere to go: the inner crown at 11.6 m with its roller carriages hard on the stop blocks, bubbles breaking round the cup seal, the inlet lever thrown shut and the recorder pen pinned at the top of the chart - or empty, both lifts down in the tank and the frame standing over nothing

**Differs from the rung below.** hero scale changes from a single 7.6 m bell travelling 4.2 m to two lifts 8.2 and 7.6 m across with the inner crown travelling 10.0 m, about two and a half times the stored volume with no more excavation; material era moves from cast-iron columns with moulded capitals and hand-tended seals (TL2) to riveted lattice standards and radial girders with an electrically driven make-up pump, cleated cable, a grey junction box and a chart recorder (TL3); accent count and kind change from brass alone to the TL3 electrification set, with brass kept only on the gauges and the water cock; and the frame rises from 7.8 m to 14.2 m, which changes the building's silhouette on the skyline more than anything else on the ladder

**Capital components.** vessel, frame, piping, brick, moving_parts, motor

**Open questions.**
- Capacity per rung: the holder now sweeps about 486 cubic metres against G1's 190 - the inner lift's 45.4 square metres over its first 5.7 m of travel, then the outer lift's 52.8 over the last 4.3 m. The first draft claimed 780 from 9.6 and 9.0 m lifts, but an 11.4 m frame ring on a 12.0 m pad left a 0.3 m annulus with a stair, a valve house, a pump plinth, bollards and a fence all to fit in it (review M2), so the tank is 9.0 m and the lifts 8.2 and 7.6 m. Confirm 486, or grow the pad to 7x7.
- Both crowns move, and the painted bands move with them. Should the model expose two independent lift positions to the simulation, or a single fill fraction that drives them in sequence - inner alone to 7.3 m, then both together to 11.6 m?
- The make-up pump makes the holder depend on power at TL3, which the G1 holder does not. Is that the intended cost of the rung, or should the seal be gravity-fed so a gas store stays independent of the grid?
- height_max drops from 18.6 m to 14.2 m, because a frame standing to 17.6 m over a crown that stops at 11.6 m is six metres of blank guide rail (review M9). The frame heads at 13.2 m, 1.6 m above the crown, with the curb ring and finial to 14.2 m. If the owner wants the taller cage back, the brief will record that the rails above the stops are built for a third lift.

## Gas Storage G3 · Industrial pressure spheres (`gas_storage_g3`)

gas_storage · G3 · TL4 · chemistry · building · footprint 6×6, up to 14.8 m

**Role.** The top of the gas ladder: three spherical pressure vessels on legs, holding gas compressed to many times atmospheric instead of floating it on water. The same pad stores several times what a telescopic holder does, and the contents no longer leak away through a water seal - but a sphere needs a compressor to fill it and a regulator to let it out, so it is the first gas store that costs power to run.

**Real machine.** The post-war LPG and industrial-gas sphere farm, about 1950-1990: welded spherical vessels on braced tubular legs inside a bunded compound, with a compressor and regulator skid, relief valves piped to a vent riser, and a spiral stair to a top platform. References: the Horton sphere of Chicago Bridge & Iron (patented 1923, built in quantity from the 1950s); API 620 and BS 5500 practice for spherical storage; the post-war European gas-works sphere installations that replaced water-sealed holders from the 1960s.

**Why it is better than the rung below.** A water-sealed holder stores gas at the pressure its own weight makes, which is barely above atmospheric, so the volume it stores is very nearly the volume it occupies. A sphere holds the gas compressed, so the same steel encloses many times the gas - and a sphere is the shape that carries pressure with the least material of any vessel, which is why it is worth the difficulty of building one. It also fixes the holder's two real faults: there is no water to freeze or evaporate, and there is no vapour lost to a seal. What it costs is a compressor on the way in and a regulator on the way out, so the store now draws power where the holder ran on gravity.

**Hero.** Three welded spheres 4.2 m in diameter, their equators at 5.5 m and their crowns at 7.6 m, standing on six braced tubular legs each in an equilateral triangle of 5.0 m centres - two north, one south, 0.8 m of daylight between them - with a signal-red girth band round each equator so the group reads as pressure storage from any distance.

**Tall element.** The relief vent riser: a 0.2 m stainless header collecting the relief valves of all three spheres, carried up a braced mast at the north-east of the compound to a weather cap at 14.8 m with a beacon-red obstruction lamp under it. It is the only thing above the sphere crowns and the visible proof that the vessels are under pressure.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `gas_in` | [2, 0] | north | in | gas | 0.45 m | ['fuel_gas', 'methane', 'hydrogen', 'oxygen', 'carbon_dioxide'] |
| `gas_out` | [2, 5] | south | out | gas | 0.45 m | ['fuel_gas', 'methane', 'hydrogen', 'oxygen', 'carbon_dioxide'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Containment apron, plinths and standing | carries three spheres and catches fire water, condensate and anything washed off them; it is not a bund, because nothing stored here is a liquid at working pressure | a reinforced concrete kerb wall 0.3 m thick and 0.9 m tall enclosing 10.4 x 10.4 m with a stepped stairway at the south-west and a valved drain to a sump at the south-east, an apron floor falling 1:60 to that sump, and eighteen 0.7 m square plinths 0.4 m proud in three rings of six. What it holds is fire water from a deluge, rain and the drain pot's condensate - the gases stored here are compressed, not liquefied, so a release leaves as gas and is the detectors' business, not the apron's | concrete, dark | the footprint less a 0.5 m margin, -0.5 to 0.9 m; the kerb runs 0.5 to 11.5 m in both directions on the 12.0 x 12.0 m pad |
| Spheres | the containment: three pressure vessels holding gas compressed instead of floated | three welded steel spheres 4.2 m across built from curved petal plates with visible ground weld seams, each with a 0.6 m top manway and davit, three nozzle bosses, a vessel data plate and a fireproofed skirt at each leg joint. Both hemispheres are left plain welded steel; the pressure cue is a 1.0 m signal-red girth band centred on each equator at 5.5 m, about 13 square metres a sphere and 40 in all - a third of what whole red hemispheres would have been, and the cap the owner set when the spheres were confirmed as the industrial rung | iron, signal_red | three positions in an equilateral triangle of 5.0 m centres, two north and one south, 3.4 to 7.6 m; the red girth bands 5.0 to 6.0 m |
| Leg frames and bracing | holds each sphere clear of the ground and takes the wind load | six 0.35 m tubular legs per sphere rising from the plinths to a tangential joint at the lower hemisphere at 3.4 m, cross-braced with 0.05 m rods and turnbuckles in every bay, with a fire-resistant coating to 2.5 m and a grounding strap at two legs of each set | iron, concrete | under each sphere, 0.9 to 3.8 m |
| Nozzles, relief and valve skid | everything the pressure system needs at grade: fill, draw, relief and isolation; both ports live here, and the regulator canopy carries the industry paint | a 0.15 m fill header from the north port at 0.45 m, running down the west side of the apron to the compressor and back through a check and a motor-operated valve with a grey actuator to a branch and gate valve under each sphere; a 0.15 m draw header from each sphere's bottom nozzle through an excess-flow valve to a two-stage regulator skid 2.4 x 1.2 m in the south-east with a stainless body, pressure gauges and a banded outlet to the south port at 0.45 m; two spring relief valves on each sphere crown, their bonnets in signal red, piped into the vent header. The regulator skid's canopy 2.4 x 1.2 m at 2.3 m is finished in the chemistry colour with a painted plant number on it - a finish on the canopy, not a part of its own. Every line is identification-banded and supported on sleepered pipe stands | iron, stainless, cabinet_grey, AirBand, concrete, signal_red, blue | fill header down the west and along the north inside the kerb at 0.45 to 1.4 m, draw header along the south, regulator skid in the south-east corner 0.9 to 2.6 m with its painted canopy at 2.3 m; relief lines up the east legs to the crowns |
| Relief vent riser and mast | takes anything the reliefs lift well above head height; the tall element | a 0.2 m stainless vent header collecting all six relief valves, run up a braced lattice mast 0.5 m square from the apron floor to a weather cap at 14.8 m - 7.2 m clear of the sphere crowns, which is the point of a relief stack - with a drain pot at the base, a hazard-banded exclusion kerb round the mast foot, a beacon-red obstruction lamp under the cap and a 0.4 m chemistry-colour band round the mast head below it | stainless, iron, safety_yellow, beacon_red, blue | north-east inside the kerb, 0.9 to 14.8 m; the painted head band 13.9 to 14.3 m |
| Compressor skid | fills the spheres against their own pressure; the machine that makes the rung work, and the largest painted surface on the pad | a two-stage reciprocating compressor with a 0.9 m flywheel and finned intercooler, belt-guarded to a 0.7 m ribbed motor on a 3.0 x 1.6 x 0.35 m plinth, with a knockout pot, a discharge check, an unloader, a pressure gauge board and a grey control cabinet with a run lamp, fed by black cable in a galvanised tray from the cabinet to the motor. Its upper casing and the control cabinet plinth top are finished in the chemistry colour, a finish on the casing rather than a part of its own | iron, cabinet_grey, cable_black, concrete, safety_yellow, blue | south-west inside the kerb, 0.9 to 2.6 m, with the painted casing at 2.3 to 2.6 m; the fill header reaches it down the west side from the north port |
| Stairs, platform and davits | reach to the crowns for the manways and the relief valves | a spiral stair 0.8 m wide wrapping the south sphere's legs to a grid platform at 7.8 m, a handrailed catwalk 0.8 m wide bridging all three crowns with kick plates, and a hand davit beside each manway; handrails and kick plates in safety yellow | iron, safety_yellow | south sphere and across all three crowns, 0.9 to 8.2 m |
| Compound, gas detection and lighting | the ground round the bund, and the instruments a pressurised store needs to be credible | a gravelled standing in the 0.5 m margin along the south and west with a stone kerb, six bollards at the two skids, four gas detector heads on 1.6 m stands at the inside corners of the apron wired back to a grey panel with three lamps beside the stair, two 4.0 m column lights on the apron inside the kerb, and a wire fence with a gate to the north-east | concrete, iron, cabinet_grey, safety_yellow, ember | the 0.5 m margin of the pad outside the kerb wall and the apron inside it, 0 to 4.0 m. Plot budget on the 12.0 x 12.0 m pad: 0.5 m margin + kerb wall and apron 11.0 m + 0.5 m margin = 12.0 m, with the three spheres' 9.2 x 8.5 m triangle, both skids and the mast all inside the 10.4 m enclosure; the detector stands and column lights stand on the apron, not in the margin, so nothing crosses the pad edge |

**Paths.**
- gas_in (north edge, tile [2,0], gas 0.45 m) -> the fill header in Nozzles, relief and valve skid runs down the west side to the Compressor skid: knockout pot, two-stage compression and intercooler, discharge check -> back to the fill header, motor-operated valve and per-sphere gate valves -> the three Spheres. Gas is a piped class, so the supply reaches this port along a pipe run drawn by the player, not by a neighbour standing against the edge. The compressor is what lets this rung take gas at main pressure and store it at vessel pressure; the two rungs below could not.
- Spheres -> bottom nozzles and excess-flow valves -> Nozzles, relief and valve skid draw header -> two-stage regulator skid in the south-east, which lets the pressure down to main pressure and holds it there -> gas_out (south edge, tile [2,5], gas 0.45 m). Same class, height and column as both rungs below, so a main laid to a gasholder meets the spheres unchanged.
- Relief path: the two spring reliefs on each sphere crown, bonnets in signal red, are piped down the east legs into the Relief vent riser and mast header and up to the weather cap at 14.8 m, with a drain pot at the base. Nothing on this building vents at ground level, which is the reason the mast exists. Not a player connection.
- Fire water and detection path: what a deluge or the drain pot puts on the floor runs down the 1:60 apron of Containment apron, plinths and standing to the sump and out only through the locked drain valve, while the four detector heads in Compound, gas detection and lighting report to the grey panel beside the stair. A compressed-gas release leaves as gas, so detection and not containment is what catches it.

**Paint.** painted: the chemistry colour on the three plant surfaces it sits on: the upper casing and cabinet plinth of Compressor skid, the regulator canopy in Nozzles, relief and valve skid with its plant number, and the head band of Relief vent riser and mast - about 9 % of what the cameras see. The spheres are not in the industry colour: the owner's ruling gives them signal red as real pressure vessels, so the chemistry paint stays on the plant beside them. None of it is a component of its own; plain: both hemispheres of all three spheres outside the girth bands, all eighteen legs and their bracing, headers, pipe stands, stairs, catwalk, kerb wall and compound

**Accents.** signal_red: a 1.0 m girth band round the equator of each sphere at 5.5 m, the six relief-valve bonnets and the vent header - about 40 square metres in all. Signal red is reserved at TL4 for real red pressure vessels, and the owner confirmed these are that; the band is the capped form of the allowance, a third of the whole upper hemispheres the first draft painted, so the cue reads at distance without swamping the accent share; safety_yellow: the stair and catwalk handrails and kick plates, the six bollards at the two skids, the compressor's belt guard and the hazard-banded exclusion kerb at the mast foot - none of it within 1 m of the two gas ports on the north and south kerb; beacon_red: the obstruction lamp under the vent cap at 14.8 m; cable_black: the tray run from the compressor control cabinet to its motor and from the detector heads to the panel

**Moves.** CompressorFlywheel (the 0.9 m flywheel and its belt turn behind the guard while the spheres are being filled; the gauge board needles climb with it); ReliefValves (a spindle lifts and a red bonnet lifts and a plume shows at the vent cap when a sphere is overpressured; they sit shut the rest of the time); RegulatorDiaphragm (breathes as the draw changes; the outlet gauge needle stays steady while it works); MOVActuator (the grey actuator turns when the fill path is opened or shut)

**States.** idle: flywheel still, gauges steady, no plume at the vent cap, detector panel lamps green, obstruction lamp off by day; running: the compressor flywheel turning and its gauge board climbing, the regulator holding a steady outlet pressure, the obstruction lamp flashing at night; blocked: full with nowhere to go: gauge needles at the red mark, the fill actuator driven shut, the compressor stopped on its unloader, and if it is overpressured a relief lifting with a plume at the weather cap 14.8 m up and the detector panel showing amber - the one failure on this building that is visible from across the map

**Differs from the rung below.** hero scale and shape change completely: two cylindrical lifts 8.2 and 7.6 m across floating in water become three 4.2 m spheres standing on legs, and the store goes from atmospheric volume to compressed volume - about 116 cubic metres of vessel holding roughly 1,160 at atmospheric equivalent, against the telescopic holder's 486, in a much smaller silhouette; material era moves from riveted lattice standards, tarred plate and a water seal (TL3) to welded pressure spheres on braced tubular legs with stainless relief headers, motor-operated valves, a regulator skid and gas detection (TL4); accent count and kind change from the TL3 electrification set to the TL4 safety set plus the owner's allowed signal red, capped to a girth band round each sphere's equator and the relief bonnets, a beacon-red obstruction lamp and pipe identification bands throughout; the level cue is lost and replaced: the rising bell that was the gauge for two rungs becomes a pressure gauge board and a set of needles, because a sphere does not change shape as it fills

**Capital components.** vessel, frame, piping, compressor, motor, concrete, moving_parts

**Open questions.**
- Capacity per rung: three 4.2 m spheres hold about 116 cubic metres of vessel, roughly 1,160 at atmospheric equivalent if the working pressure is 10 bar, against the telescopic holder's 486. The spheres are 4.2 m and not 5.6 m because three 5.6 m spheres in an equilateral triangle could not be spaced inside the enclosure without touching, let alone leave room for the two skids and the mast (review M3). Confirm the working pressure, because the sphere count and diameter should follow it - two 5.6 m spheres at 7.1 m centres is the alternative the review offered.
- The red is capped as the review asked: a 1.0 m girth band at each equator plus the relief bonnets, about 40 square metres instead of 148. Confirm that reads as a pressure vessel at strategy zoom; if it does not, the next step up is a second band at each crown rather than a return to whole hemispheres.
- Losing the bell costs the ladder its best readout: two rungs show their stock by height and this one shows it only on a gauge. Is a large external pressure dial or a lit level band on each sphere acceptable, or does the design accept that the top gas rung is not readable at strategy zoom?
- The enclosure is now an apron with a kerb, not a bund: none of fuel_gas, methane, hydrogen, oxygen or carbon_dioxide is a liquid at 10 bar, so there is nothing for a bund to hold (review m3). If the intent was ever liquefied storage, say so and the brief will add a vapour-return line at the fill header and put the bund back.

## Frozen Storage G1 · Cold store (`frozen_storage_g1`)

frozen_storage · G1 · TL4 · civic · building · footprint 6×5, up to 12.2 m

**Role.** The only rung of the frozen ladder: an insulated panel cold store with its refrigeration plant standing outside, holding frozen raw and cooked food, vaccines and biological samples on pallets. It needs continuous power - a long outage does not degrade the stock, it destroys all of it at once - which makes a cold store a genuine risk decision rather than a free upgrade.

**Real machine.** The post-war insulated-panel cold store, about 1960-1990: a steel frame clad in foamed panels with a vapour seal, sliding insulated doors onto a dock, and an ammonia or halocarbon plant on an external deck with a reciprocating compressor, receiver and evaporative condenser. References: the Sabroe and Frick reciprocating ammonia plant of the 1960s-80s for the compressor, oil separator and receiver set; the ASHRAE Refrigeration Handbook chapters on cold-store construction, floor heating and door protection; the Isowall and Kingspan panel systems that replaced cork and slab insulation from the 1970s.

**Why it is better than the rung below.** This is the first rung, so the comparison is with a dry store: food kept dry still perishes, and vaccines and samples cannot be kept at all. Cold storage stops the decay rather than slowing it, so a settlement can hold a harvest through a winter and keep medicine that would otherwise be made and used in the same week. The building's whole design is about keeping the cold in - a continuous insulated envelope with no thermal bridge, doors that are air-locked rather than merely shut, and a floor heated underneath so the ground below does not freeze and heave. What it costs is a duty compressor that must never stop, with a second machine standing by for pull-down and for the days the first one is off.

**Hero.** The insulated box: a panel-clad store 10.4 x 7.2 m in plan with a flat cambered roof at 8.2 m, its joints and fixings in a strict grid, its whole floor held at dock height so the loading edge and the two insulated doors on its south face meet a vehicle bed, and the cameras see the doors, the strip curtains and the frost at the thresholds.

**Tall element.** The condenser and mast: an evaporative condenser 2.4 x 1.4 x 2.0 m on a steel deck over the plant bay with two fan cowls and a drift plume, and beside it a 0.25 m mast to 12.2 m carrying a three-lamp stack light, a floodlight and the temperature-alarm beacon. The plume and the lit beacon are what read at far zoom.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `goods_in` | [0, 2] | west | in | palletized | 0.8 m | ['frozen_raw_food', 'frozen_cooked_food', 'vaccines', 'medicine', 'preserved_fish'] |
| `goods_out` | [5, 2] | east | out | palletized | 0.8 m | ['frozen_raw_food', 'frozen_cooked_food', 'vaccines', 'medicine', 'preserved_fish'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Slab, heated floor and dock | an insulated floor that will not freeze the ground under it, and the raised edge goods roll across | a reinforced concrete slab 10.8 x 7.6 x 0.25 m over 0.15 m of board insulation and a vapour seal, its top held at 1.2 m so the whole store floor is at vehicle-bed height, with a grid of under-floor heating loops shown as a manifold box at the north-west corner; a precast dock edge beam along the south face with one hinged leveller, four bumpers and a stepped access with a tubular rail at each end | concrete, iron, safety_yellow | under the store, 0 to 1.2 m, running 0.6 to 11.4 m east-west and 0.2 to 7.8 m north-south on the 12.0 x 10.0 m pad; the dock edge on the south face at 1.2 m |
| Insulated panel envelope and roof | the continuous cold envelope - the whole point of the building - and the civic limewash across the top of it | a light steel frame clad in 0.15 m foamed panels with a 0.3 m module joint grid and concealed fixings, sealed corner and base trims, a cambered flat roof of the same panels at 8.2 m falling to two outlets, a 0.3 m eaves gutter, and a visible vapour-seal flashing at every junction. There is no structural penetration anywhere: the plant deck stands on its own columns clear of the panel line, the only wall crossing is the sealed pipe boot on the north, and the two conveyor hatches and the two roof outlets are framed in insulated kerbs with a thermal break at every fixing. The top 1.6 m of all four walls and the roof fascia are finished in the civic limewash with a scribed line on a panel joint and a painted store number 1.0 x 0.7 m on the south face - a finish on the panel, not a part of its own | Shell, iron, concrete, blue | 1.2 to 8.2 m on all four faces, the box standing 10.4 x 7.2 m at 0.8 to 11.2 m east-west and 0.4 to 7.6 m north-south; the limewashed band 6.6 to 8.2 m all round |
| Cold-store doors and air locks | how a pallet gets in and out without letting the cold out with it | two 2.4 x 2.6 m sliding insulated doors on external top tracks with heated frames, counterweights and a pull handle, each behind a 2.6 m run of clear PVC strip curtain, and an insulated personnel door 0.9 x 2.1 m with a viewing port, a safety release handle and a heated jamb; white frost on the thresholds and a wet run on the dock below each | Shell, iron, dark, safety_yellow | south face on the dock, doors 1.2 to 3.8 m; personnel door at the south-east |
| Refrigeration plant deck | the machine the whole building depends on, standing outside the cold envelope on its own feet so it can be worked on and so it bridges nothing | an open steel deck 4.4 x 2.0 m at 2.4 m on four independent columns founded outside the store slab and standing 0.1 m clear of the panel line, so nothing structural crosses the insulation; open-grid floor, handrail and a caged ladder. On it a duty reciprocating compressor with a 0.6 m flywheel and belt guard on anti-vibration mounts, close-coupled to a 0.75 m ribbed motor, and beside it a second machine of the same size as a standby - one compressor holds temperature and the other runs only on pull-down or when the duty machine is off, which is why the condenser is sized for one. With them an oil separator, a horizontal liquid receiver 1.6 m long with a level glass, a suction accumulator, a gauge board and a grey control cabinet with duty, standby and trip lamps. The louvred screen 4.4 x 1.0 m along the top of the deck is finished in the civic limewash to match the wall band | iron, cabinet_grey, safety_yellow, concrete, stainless, blue | north of the store on its own columns, 0 to 5.0 m, the deck 0.1 m clear of the panel line and occupying the pad from 0.2 to 2.2 m north-south; the painted screen at 4.0 to 5.0 m |
| Condenser and mast | throws the heat taken out of the store into the air; the tall element | an evaporative condenser 2.4 x 1.4 x 2.0 m on the plant deck roof - sized to the duty machine alone, not to both - with two 0.7 m fan cowls, a louvred air inlet band, a sump with a float valve and a bleed line, and a drift plume above it in cold weather; beside it a 0.25 m steel mast to 12.2 m with a three-lamp stack light, a floodlight over the dock and a beacon-red temperature alarm lamp, with a climbing rung set and hoops | iron, stainless, beacon_red, beacon_green, safety_yellow | over the plant deck at the north, 5.0 to 7.0 m; mast to 12.2 m |
| Lagged pipe runs and headers | carries refrigerant from the plant into the store and back, without dumping heat into the cold side | a 0.1 m suction line and a 0.05 m liquid line from the plant deck through the single sealed boot in the north wall, both in 0.05 m closed-cell lagging with a metal cladding and identification bands, running inside the store to two ceiling-mounted evaporator coolers 2.4 x 1.0 m with three fans each and a drip tray per unit; a hot-gas defrost branch, and trace heating taped along every defrost drain from the tray to the trap, without which the drains freeze solid the first time they are used; a frosted line where the lagging ends at the compressor suction | Lagging, AirBand, stainless, iron | plant deck to the north wall boot at 4.2 m, then across the store ceiling at 7.4 m |
| Conveyor infeed and outfeed | the two automatic paths through the envelope, each one a hole in the insulation that has to be closed | a powered roller conveyor 0.9 m wide through a 1.1 x 1.2 m hatch in the west wall at the palletized tier of 0.8 m, its kerb insulated and thermally broken, with a guillotine door that drops between pallets and an air curtain over it; inside it climbs on a 1-in-12 incline over 4.8 m to the 1.2 m floor and ends at a transfer table with a stop bar; a matching outfeed falls to a hatch in the east wall at 0.8 m whose last roller is painted as the out cue; both on tubular stands with guarded drives and a black cable from the ceiling tray | iron, Shell, cable_black, AirBand, concrete | west wall at [0,2] and east wall at [5,2], hatches at 0.8 m, runs 4.8 m inboard; no yellow within 1 m of either hatch |
| Racking and aisle | the stored stock itself, held off the cold floor with air able to move round it and behind it - which is why the runs stop short of the walls | two runs of pallet racking either side of one aisle - 1.1 m of frame, a 3.2 m aisle and 1.1 m of frame, which is 5.4 m in a 6.9 m clear width and leaves 0.75 m at each wall for air to circulate behind the pallets. Uprights 5.8 m tall with three beam levels at 1.7 m pitch and mesh decks, upright guards at the aisle ends, painted floor lines, and pallets of shrouded frozen cases and two insulated vaccine containers at mixed fill, everything rimed white. Three 2.7 m bays a run over the 10.1 m clear length, two pallets a bay, three levels: seventy-two pallet positions | iron, safety_yellow, wood, brown | the store floor, 1.2 to 7.0 m, runs east-west with the single aisle on the centre line |
| Dock nose, control cabinet and alarms | the edge a vehicle draws up to, and the instruments that say whether the stock is safe | the dock nose along the south face with six bollards and painted approach lines on the slab edge, a trapped gully in the kerb, a grey instrument cabinet 0.9 x 0.7 m at 1.5 m beside the personnel door holding two temperature recorders, a high-temperature alarm and a run-hours counter, wired to the mast beacon, and a wire fence with a gate to the north-east. The vehicle apron is the street on the neighbouring ground tiles and is not part of this asset: on a 12.0 x 10.0 m pad the plant deck, the store and its slab already run from 0.2 m to 7.8 m north-south, leaving 2.2 m in front of the dock | concrete, iron, cabinet_grey, safety_yellow, cable_black | south strip of the pad in front of the dock, 0 to 1.5 m. Plot budget on the 12.0 x 10.0 m pad: east-west 0.6 m margin + slab 10.8 m + 0.6 m margin = 12.0 m; north-south 0.2 m margin + plant deck 2.0 m + 0.1 m gap + store and slab 7.6 m + 0.1 m margin = 10.0 m |

**Paths.**
- goods_in (west wall, tile [0,2], palletized 0.8 m, stop-bar in cue) -> insulated hatch with its guillotine door and air curtain -> the inclined roller run in Conveyor infeed and outfeed, which climbs from the 0.8 m port tier to the 1.2 m floor -> transfer table -> put-away into Racking and aisle. Palletized goods arrive along a conveyor run, so any palletized out-port at 0.8 m can feed it, typically a Farm or a food-processing line, wherever it stands.
- Racking and aisle -> picked pallet to the outfeed transfer table -> roller run -> east hatch with its guillotine door -> goods_out (east wall, tile [5,2], palletized 0.8 m, painted last roller as the out cue). In and out are on opposite walls on the same row, so the store cross-docks in a straight line.
- Refrigeration circuit, which has no port because it never leaves the building: the duty compressor on the Refrigeration plant deck discharges through the oil separator to the Condenser and mast, condensed liquid falls to the receiver, and the liquid line in Lagged pipe runs and headers feeds the two ceiling evaporators inside the store; the suction line returns through the same sealed wall boot to the accumulator and back to the compressor; the standby machine is valved into the same headers and takes over on pull-down or when the duty machine is off. A hot-gas branch off the discharge defrosts each evaporator in turn, and the melt runs out through a trace-heated, trapped defrost drain.
- Vehicle and people path: a vehicle reverses to the dock nose in Dock nose, control cabinet and alarms, a sliding door in Cold-store doors and air locks opens behind its strip curtain and pallets cross on the leveller; the personnel door beside the instrument cabinet is the only other way in.

**Paint.** painted: the civic limewash on the two surfaces it sits on: the top 1.6 m of all four walls, the roof fascia and the store number on Insulated panel envelope and roof, and the louvred screen along the top of Refrigeration plant deck - about 15 % of what the cameras see, all of it above 6.6 m on the walls so the panelled box is two-toned above the waist. Neither is a component of its own; plain: the lower panels with their joint grid, the dock and levellers, sliding doors, plant deck, compressors, condenser, pipe runs, racking, conveyors, apron and fencing

**Accents.** safety_yellow: the dock edge and leveller nosings, the four bumpers and six bollards at the dock nose, the plant deck handrail and ladder hoops, both compressor belt guards, the racking upright guards and the sliding doors' safety release handles - all of it where a vehicle strikes something or a person can be shut in, and none of it within 1 m of the two conveyor hatches on the west and east walls; beacon_red: the high-temperature alarm lamp on the mast, which is the building's most important single signal - it means the stock is being lost; beacon_green: the healthy lamp on the same stack light, steady while the plant is holding temperature; cable_black: the tray runs from the grey control cabinet to the compressor motors, the condenser fans and the mast beacons

**Moves.** CompressorFlywheels (the duty machine's flywheel and belt turn behind their guard while the plant is holding temperature, cycling on and off rather than running continuously; the standby machine's flywheel stands still except on pull-down, when both turn together); CondenserFans (turn whenever a compressor runs, throwing a drift plume in cold weather); SlidingDoors (slide aside on their counterweights for a pallet and close again; the strip curtain sways behind them); GuillotineHatches (the insulated blade drops between pallets and lifts as the next one arrives, so the envelope is open as little as possible); EvaporatorFans (run continuously except during a defrost cycle, when they stop and the hot-gas branch opens)

**States.** idle: plant cycling slowly, the duty compressor running and the standby still, green lamp steady, doors shut with frost at the thresholds, no vehicle at the dock nose; running: the duty compressor turning and the condenser plume up - both machines only on pull-down after a big delivery - evaporator fans driving, a sliding door open behind its strip curtain with cold air falling onto the dock, pallets moving on the conveyor, the recorder pens tracing; blocked: power lost or plant tripped: both flywheels still, condenser fans stopped and no plume, the beacon-red alarm lamp flashing on the mast and the trip lamp lit in the control cabinet, the recorder pens climbing, frost melting off the door thresholds into a puddle on the dock and the rime going off the pallets - the whole stock is being lost while the player watches

**Differs from the rung below.** first rung

**Capital components.** compressor, motor, insulation, frame, sheet, piping, concrete, moving_parts

**Open questions.**
- How long is a survivable outage? The design says a long outage spoils the entire stock at once, and the model is drawn with a thermal buffer (insulated envelope, frozen mass, no fans) that would give a few hours. A stated grace period would let the alarm beacon and the melting-frost cue be timed to it.
- Capacity per rung: two racking runs either side of one aisle, three bays a run, three beam levels, two pallets a bay - seventy-two positions. The first draft drew four runs and one 3.0 m aisle, which needed 7.4 m in a 6.9 m clear width and left two of the four runs unreachable anyway (review M6). Frozen Storage has only one rung in the design, so this is also the whole ladder - should there be a G2 (larger, or a blast freezer that makes Frozen Raw Food rather than only holding it)?
- The store both holds frozen goods and would be the obvious place to freeze them. Is freezing a recipe that runs elsewhere, with this building only a store, as the brief assumes?
- Nine components at G1 is the top of the ordinary range, and the brief asks for them deliberately: the refrigeration plant deck, the condenser and mast, the air-locked doors and the lagged runs are not decoration, they are the four things that make a cold store different from a shed, and none of them can be folded into another without losing what the building is. The rung is TL4 even though it is G1, which is what earns the count.
- The plant is halved from the first draft: one duty compressor and one standby, with the condenser sized to one machine, because two machines, a 2.2 m receiver and a 3.2 x 1.8 x 2.6 m condenser were about four times what a 490 cubic metre store needs (review M8). Confirm that a visible standby is wanted rather than a single machine, since it is what makes the continuous-power risk legible.

## Waste Sink G2 · Public toilets (`public_toilets`)

waste_sink · G2 · TL3 · civic · building · footprint 4×3, up to 8.4 m

**Role.** The second rung of the Waste Sink ladder, above the Latrine: a brick sanitary block with flushing WCs, a urinal range and a wash trough, fed with mains water and discharging to a septic tank under its own yard. It serves the settlers of housing that has no plumbing of its own, so its demand falls away as Modern Houses and apartment blocks are built - it is a building a settlement should eventually need less of.

**Real machine.** The municipal public convenience of about 1900-1935: a brick block with a glazed-brick dado, a slate or fireclay urinal range, high-level cast cisterns with chain pulls, a cast-iron soil vent pipe carried above the eaves, and a two-chamber septic tank with a distribution box. References: the London County Council and borough public convenience pattern of 1900-1935; George Jennings' and Doulton's sanitary fittings catalogues (from 1852) for the range, the stalls and the cisterns; British septic tank practice as set out in Ministry of Health guidance of the 1930s and in Escritt's 'Sewage Disposal Works'.

**Why it is better than the rung below.** A latrine is a pit: one visitor at a time, it fills, and while it is full it cannot be used at all. This rung replaces storage with flow. Six WCs and a four-stall urinal range serve many settlers at once, water carries the waste away the moment it is made so nothing accumulates where people stand, and the septic tank settles and digests it into a far smaller volume of sludge that is drawn off occasionally instead of a pit that has to be dug again. The vent stack takes the gases above head height rather than leaving them at the door, and a tiled, drained floor can be washed down, which is what actually stops a sanitary block spreading disease.

**Hero.** The brick block: 7.2 x 4.0 m in plan with a shallow hipped roof at 29 degrees, eaves at 3.4 m and ridge at 4.6 m, its two screened entrances and the long louvred clerestory band facing the south-west camera so the building reads immediately as sanitary rather than domestic.

**Tall element.** The soil vent stack: a 0.11 m cast pipe on the east elevation, carried on collar brackets from the drain at ground level and taken out past the hip eaves - a hipped roof has no gable to run up - to a wire balloon cap at 8.4 m, with a painted band at its head. A pipe taken that far above the roof is the one detail that tells a player this block is plumbed and not a pit.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `water_in` | [1, 0] | north | in | liquid | 0.65 m | ['water'] |
| `waste_out` | [2, 2] | south | out | liquid | 0.65 m | ['black_water'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Plinth, floor and falls | a hard floor that can be washed down, laid to fall so water leaves instead of standing | a concrete slab 7.6 x 4.4 x 0.2 m on hardcore with a 0.35 m engineering-brick plinth, a granolithic floor finish falling 1:80 to three trapped gullies, a coved skirting at every wall and two stone thresholds | concrete, brick | under the block, -0.3 to 0.35 m; the block stands 0.4 m in from the west and east pad edges and 0.7 m in from the north edge on the 8.0 x 6.0 m pad |
| Brick walls and glazed dado | the shell, with a lower wall that can be scrubbed | 0.34 m brick in stretcher bond with a 1.5 m glazed-brick dado inside on every wall, a bullnose capping course, three brick piers on the long faces, a stone cill band and a corbelled eaves course; two 0.45 x 0.3 m airbricks per wall low down and a louvred clerestory band 0.5 m deep under the eaves on the south and north | brick, dark | 0.35 to 3.4 m on all four faces |
| Roof and rainwater goods | covers the block and takes its water away from the entrances | a shallow hipped tiled roof 7.6 x 4.4 m on plan with 0.2 m of overhang all round (eaves 3.4 m to ridge 4.6 m over the 4.0 m span is 29 degrees), a lead ridge and two 0.4 m mushroom roof vents, 0.1 m half-round gutters on iron brackets with two downpipes into gullies, and a lead soaker where the vent stack passes out under the hip eaves | roof, wood, iron | eaves 3.4 m, ridge 4.6 m, ridge running east-west; the roof spans 0.2 to 7.8 m east-west and 0.5 to 4.9 m north-south, inside the pad |
| Soil vent stack | takes the drain's gases above head height; the tall element | a 0.11 m cast soil and vent pipe rising from the drain at 0.2 m on collar brackets up the east elevation, taken out past the hip eaves on a pair of cranked brackets and carried on to a wire balloon cap at 8.4 m, with a rodding access at 1.0 m, a branch from the WC range at 1.4 m and a painted 0.4 m band at the head | iron, blue, dark | east elevation, 0.2 to 8.4 m, standing 0.25 m off the wall face clear of the eaves |
| Screened entrances and doors | two ways in with privacy but no door to touch on the way; the reason a block like this stays usable | two 1.1 m openings with a brick baffle screen wall 1.8 m long and 2.4 m high set 0.9 m in front of each, an iron sign bracket over both, a personnel door 0.9 x 2.0 m to the attendant's store on the west face with a rim lock - on the west and not the north, because the WC range runs along the north wall and a door there would open into the back of a cubicle - and inside six WC cubicle doors 0.7 x 1.7 m of painted board on gallows brackets with turn indicators | brick, wood, iron, cabinet_grey | screens on the south face at the east and west ends, 0 to 2.4 m, standing 0.9 m out to z 5.6 m on the pad; store door on the west face |
| Sanitary fittings | what the building is: the WCs, the urinal range, the cisterns and the wash trough | six fireclay WC pans with hinged seats in cubicles with painted board partitions at 1.7 m, six high-level cast cisterns at 2.1 m with chain pulls and lever arms, a four-stall slate urinal range 3.2 m long with a fireclay channel and an automatic flushing cistern over it, a fireclay wash trough 2.4 m long with three bib taps and a duckboard, a mirror strip and a hand-towel rail | dark, wood, iron, concrete | WC range along the north wall in six 0.88 m cubicles, urinals on the east wall, trough on the south wall between the two entrance openings, the attendant's store walled off at the west end; all 0 to 2.4 m |
| Water service and cisterns | brings mains water in, meters it and holds enough to flush; the water_in port ends here | a 0.032 m service from the north port at 0.65 m through a stopcock, strainer and meter in a brick box 0.6 x 0.4 m with a hinged lid, rising inside the north wall to a 0.25 cubic metre galvanised storage cistern on a timber-and-iron stand at 2.6 m with a ball valve, an overflow turned out through the wall and a lagged jacket; down-services to the six WC cisterns, the automatic urinal cistern and the trough taps, all clipped on the glazed dado | iron, Lagging, wood, brick, brass | meter box outside the north wall in the 0.7 m north strip at 0.4 to 1.0 m; cistern and runs inside the north and east walls, 0.6 to 3.0 m |
| Drainage and septic tank | settles and digests what the block produces, then lifts the liquor to the port - the tank outlet sits below ground and the port does not, so something has to pump | a 0.1 m salt-glazed drain from the WC and urinal branches with two inspection chambers and 0.6 m covers, falling south to a two-chamber brick septic tank 2.4 x 1.2 x 2.8 m deep buried under the south apron between the two entrance screens, with precast covers flush in the paving, a dip pipe between chambers, a scum board and a sludge draw-off with a capped standpipe; the second chamber's outlet inverts at about -0.6 m, below its own water line. Beside it a brick pump chamber 0.9 x 0.9 x 1.5 m with its own flush cover, holding a duplex ejector set on guide rails with float switches, a grey control box on a short post and a 0.05 m rising main that lifts the settled liquor about 1.6 m to the south port at 0.65 m through a reflux valve. Without it nothing leaves the building: black water cannot climb to the port on its own | brick, concrete, iron, dark, cabinet_grey, cable_black | drain along the south of the block at -0.6 m; tank buried in the south strip at x 2.3 to 4.7 m and z 4.7 to 5.9 m, from 0.05 down to -2.75 m; pump chamber beside it at x 4.8 to 5.7 m, 0.05 down to -1.45 m; rising main up the south wall face to 0.65 m |
| Limewashed band, lighting and yard | the civic paint, the light that makes the block usable after dark, and the ground around it | a limewashed rendered band 7.2 x 0.6 m under the eaves on the south and west faces with a painted sign panel 0.9 x 0.4 m over each screened entrance; two bulkhead lights on the screen walls and one inside each range, fed by black cable on cleats from a grey cast junction box beside the store door; a paved apron 7.6 x 1.3 m in the south strip with a stone kerb, the septic tank and pump chamber covers flush in it, a bench and a bin. The hedge of the first draft is dropped: the strip is 1.3 m and the screens and the tank covers already use it | blue, cable_black, cabinet_grey, concrete, ember, iron | band on the south and west faces 2.7 to 3.3 m; lights at 2.2 m; apron in the south strip z 4.7 to 6.0 m, 0 to 0.5 m. Plot budget on the 8.0 x 6.0 m pad: east-west 0.4 m margin + block 7.2 m + 0.4 m margin = 8.0 m; north-south 0.7 m north strip for the meter box + block 4.0 m + south strip 1.3 m carrying the screens, the apron and the buried tank = 6.0 m |

**Paths.**
- water_in (north edge, tile [1,0], liquid 0.65 m) -> Water service and cisterns: stopcock, strainer and meter in the brick box, then the rising main to the galvanised storage cistern at 2.6 m with its ball valve, and down-services to the six high-level WC cisterns, the automatic urinal cistern and the three trough taps in Sanitary fittings. Liquid is a piped class, so the supply is a run the player draws from a Water Pump or a main, not a neighbour docked against the edge. The stored cistern is what lets the block keep flushing for a while when the mains are drawn down elsewhere.
- Sanitary fittings -> WC and urinal branches -> the 0.1 m salt-glazed drain and its two inspection chambers in Drainage and septic tank -> first chamber of the septic tank, where solids settle under the scum board -> dip pipe to the second chamber -> its outlet at about -0.6 m into the pump chamber -> the duplex ejector set, which lifts the liquor about 1.6 m up the rising main through a reflux valve -> waste_out (south edge, tile [2,2], liquid 0.65 m), carrying black water on to whatever treatment or irrigation the settlement has. The ejectors are the only reason this path closes: gravity ends 1.2 m below the port. Settled sludge is not piped: it is drawn off by hand at the capped standpipe.
- Vent path: both chambers of the septic tank, the pump chamber and the drain breathe up the Soil vent stack on the east elevation to the balloon cap at 8.4 m, so nothing vents at the entrances; the two roof mushroom vents and the louvred clerestory band ventilate the rooms themselves. Not a player connection.
- People path: settlers enter past the two brick baffle screens on the south face without touching a door, and the attendant reaches the store and the junction box through the personnel door on the west.

**Paint.** painted: the limewash on the two components that carry it: the render band under the eaves on the south and west faces of Limewashed band, lighting and yard with its sign panel over each entrance, and the 0.4 m band at the head of Soil vent stack - about 10 % of what the cameras see and all of it under the eaves, at a sign, or at the top of the stack. Neither is a paint component: the band is a finish carried by the lighting and yard assembly the rules already allow, which is why this brief and storage_g3 were the two the review held up as the pattern; plain: brickwork and the glazed dado, roof tiles, rainwater goods, the vent stack below its head band, screen walls, the septic tank covers and the apron

**Accents.** cable_black: the cleated cable from the grey cast junction box beside the store door to the two screen bulkheads, the two internal lights and the ejector control box at the pump chamber - the TL3 cue, on the block's only electrical run, and it stops at the building line; cabinet_grey: the junction box, the ejector control box on its post at the pump chamber, and the cubicle turn indicators; brass: the bib taps on the wash trough and the stopcock and meter fittings in the north meter box

**Moves.** CisternLevers (a chain pull swings a lever and the cistern empties and refills; the ball valve arm follows); UrinalFlush (tips and discharges along the channel on its own cycle, whether or not anyone is there); CubicleDoors (swing and their turn indicators change between vacant and engaged); StorageBallValve (rises and falls as the cistern refills; the overflow drips outside the wall when it sticks); EjectorFloats (the floats rise with the liquor and drop as an ejector runs; the control box lamp lights while it is pumping, which is the only sign outside that the drain is working)

**States.** idle: no one in, cubicle indicators all vacant, lights off by day, the urinal cistern tipping on its slow cycle, nothing at the overflow; running: cubicle indicators turning, cisterns filling and flushing, water in the urinal channel, the bulkheads lit at dusk, a settler at the wash trough; blocked: no water or a full tank: the storage cistern showing empty with its ball valve arm hard down, every cubicle indicator vacant and the doors hooked open, the urinal channel dry and stained, and at the septic tank a wet patch round the pump chamber cover with the sludge standpipe cap off and the ejector control lamp dark - the block cannot be used and the settlement's Waste Sink demand goes unmet

**Differs from the rung below.** hero scale changes from a 1x1 latrine hut about 2.2 m tall to a 4x3 brick block 7.2 x 4.0 m in plan with a hipped roof at 4.6 m and a vent stack to 8.4 m - one visitor at a time becomes ten places at once; material era moves from a timber hut over a pit (TL1) to brick with a glazed-brick dado, a granolithic floor laid to falls, fireclay and slate sanitary ware, cast cisterns and electric light (TL3); the waste changes from a stored good to a flow: the latrine accumulates Biowaste until it is full and unusable, while this block takes mains water in and passes black water out continuously through a septic tank, so it gains the ladder's first two ports and its first tall element

**Capital components.** brick, concrete, piping, sawn_lumber, roof_tiles, lighting, wire, motor

**Open questions.**
- Does the septic tank produce a drawn-off sludge the settlement can use (Biowaste or Fertiliser feedstock), or is the black water port the only output? The tank is drawn with a sludge standpipe, which would support a periodic by-product if the design wants one.
- Capacity: the block is drawn as six WCs, four urinal stalls and a three-tap trough. How many settlers does one Waste Sink G2 serve, and should the cubicle count follow that number?
- The design says Waste Sink demand falls once housing has plumbing. Should a block whose demand has gone show it - doors hooked open, lights off, the urinal cistern still tipping into a dry channel - so a player can see which civic buildings the settlement has outgrown?
- DESIGN-RULES section 5 allows roofs on housing, storage and workshop, and waste_sink is not on that list, so this block's hipped tiled roof is strictly not permitted (review m6). A public convenience obviously needs a roof; the rule simply does not say so yet. Extend the allowance to civic sanitary blocks, or record a waiver for this building.
- The ejector set makes this rung depend on power, which the Latrine below it does not, and the brief's blocked state assumes a settlement that loses power loses its public toilets too. The alternative the review offered was to raise the whole block on a 1.3 m plinth so the tank outlet inverts above the port and gravity does the work - cheaper to run, but it puts every entrance up a flight of steps. Confirm the ejectors.
