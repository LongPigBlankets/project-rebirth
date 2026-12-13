# Vehicle and settlement scenery art brief

**For concept review · 26 November 2026**
**49 requested appearances across 16 families** — 16 vehicle and handcart appearances, 27 building appearances, three parks and three road surfaces.

The settlement should look like one lived-in place before and after the damage. A player looking down from the strategy camera should be able to name both the object and its condition. Give each family one silhouette feature that survives its worst state. Keep scale, street frontage and pivots fixed when switching appearances.

The vehicle entries describe in-game objects. Buildings, parks and roads are environmental scenery. The scope here is appearance and model preparation. Capacity, combat behaviour, occupancy, production, traffic effects and build-menu entries are outside this art brief. Dimensions below are proposed modelling envelopes in metres. The existing pickup provides the scale reference, and the game grid uses 2 m tiles.

## Vehicles and handcart · 16 appearances

| Family | Proposed dimensions | Shared form and materials |
|---|---|---|
| Motorised cart | 2.4 long × 1.4 wide | One driver, a low exposed engine and a deep rear trunk made from salvaged panels. |
| Pickup | 4.7 long × 2.2 wide × 1.9 high before accessories | Short single cab, pronounced bonnet and separate open bed. Keep the current pickup’s faded blue-grey paint, roughly 3 m wheelbase and dark rubber tyres. Exposed galvanised bed ribs identify it even stripped. |
| Articulated trailer truck | About 16.0 long × 2.55 wide, up to 4.0 high laden | One blunt-nosed tractor with a raised cab, contrasting lower step and rear axle group. All eight versions use the same coupling and trailer wheel positions. Keep daylight visible between cab and trailer. |
| Utility drone | 1.2 × 1.2 rotor span, 0.45 high on skids | A compact quadrotor with four widely spaced arms, a pale instrument shell, dark motor pods and two landing skids. An offset ochre access panel gives the body an identifiable front. |
| Wheelbarrow | 1.45 long × 0.68 wide × 0.72 high | One rubber wheel, shallow galvanised tub, two worn timber handles and two steel parking feet. The single wheel and splayed handles should read in plan view. |

### Motorised cart · G1 recovered cart · TL2

The settler’s first powered hauler uses a recovered car engine on a stripped four-wheel chassis. The engine occupies the short nose. A single worn car seat and steering wheel sit ahead of a full-width cargo trunk over the rear axle. The left sill gives the driver a clear step to the pedals. The trunk has a plank floor, a rear loading gate and a salvaged steel locker door with its original vents and label holder still visible on the side.

Use welded angle-iron supports under the trunk, bolted repairs at the sill, a bent mesh engine guard and one working headlamp. Concentrate rust at seams and exposed edges. Leave faded green paint on the trunk and bare metal around the latches. Preserve the four wheel pivots and cargo attachment points on the roadmap when modelling.

The owner approved the [cart concept](../../../../.asset-image/motorised-cart/concepts/motorised-cart-g1-v1.png). The approved v2 cart is installed in the frontier vehicle view. It measures 2.42 m long × 1.40 m wide × 1.10 m high including the fittings. It has four wheel pivots, a driver seat marker and a cargo marker on the plank floor. The seat-side panels end inside the corner posts. [Corner detail](../../../../.asset-image/motorised-cart/renders/motorised-cart-g1-v2-seat-corner.png) · [Front three-quarter render](../../../../.asset-image/motorised-cart/renders/motorised-cart-g1-v2.png) · [Rear three-quarter render](../../../../.asset-image/motorised-cart/renders/motorised-cart-g1-v2-rear.png) · [Installed source](../../../../art_source/motorised_cart/motorised_cart_g1.blend) · [Runtime model](../../../../assets/vehicles/motorised_cart/motorised_cart_g1.glb) · [In-game capture](../../../../.asset-image/motorised-cart/renders/motorised-cart-g1-installed.png).

### Pickup · 4

All four appearances were approved on 26 November 2026. The [editable Blender sources](../../../../art_source/pickups/) preserve regular v3, damaged v3, destroyed v3 and enhanced v11. The [Godot models](../../../../assets/vehicles/pickups/) include wheel pivots and distance transitions at 30 m and 75 m. The arrival pair uses regular for the working pickup and destroyed for the salvage wreck. A pickup’s optional `appearance` field can select any of the four models independently of its gameplay state.

| Appearance | Direction for the model |
|---|---|
| Destroyed | Cab roof folded toward one corner, bonnet missing and one front rim on the ground. Retain the rusted bed sides and the holes in the rear bodywork. Settle the chassis onto the blown right rear tyre. Keep loose debris beside the collapsed corner. |
| Damaged | The cab and all four wheels retain their stance. Hang one front wing low, crack one pane and replace the tailgate corner with a bare-metal patch. The uneven nose should read from across the street. |
| Regular | Closed bonnet, clear cab glazing, level suspension and empty open bed. Wear belongs on the top lip of the tailgate, the cab step and the wheel arches. |
| Enhanced | Use the approved 2010s four-door crew cab. Raise a slatted cargo rack above the bed sides, add two lidded panniers and leave a central load visible between them. Put a compact fictional remote weapon pod above the cab, with a short barrel silhouette distinct from the luggage. The rack and pod must both read in the same three-quarter view. |

### Articulated trailer truck · 8

The owner approved regular v4, damaged v2 and destroyed v1. All three are installed as standalone articulated vehicle assets. The tractor and trailer pivot separately at the coupling, with six axle stations and independent wheel centres. Their detail levels switch at 30 m and 75 m. [Editable Blender sources](../../../../art_source/trailer_trucks/) · [Godot models](../../../../assets/vehicles/trailer_trucks/).

The revised damaged flatbed uses a tied blue tarp for the door and reclaimed painted planks. The destroyed flatbed has a collapsed cab and a split deck, with the centre wheel on the near side of the trailer down on its rim. [Regular render](../../../../.asset-image/trailer-trucks/renders/flatbed-regular-v4.png) · [Damaged render](../../../../.asset-image/trailer-trucks/renders/flatbed-damaged-v2.png) · [Destroyed render](../../../../.asset-image/trailer-trucks/renders/flatbed-destroyed-v1.png).

The specialist trailers share the approved regular tractor. The cargo body references are linked below. [Liquid tanker](../../../../.asset-image/trailer-trucks/concepts/liquid-v2.png) · [Framed gas tank](../../../../.asset-image/trailer-trucks/concepts/gas-v2.png) · [Packaged solids](../../../../.asset-image/trailer-trucks/concepts/packaged-solids-v1.png) · [Loose bulk tipper](../../../../.asset-image/trailer-trucks/concepts/loose-bulk-v2.png).

The owner approved liquid tanker v1 on 27 November 2026. Its shell measures 2.56 m across and reaches 3.84 m above the road before the walkway and hatches. [Liquid tanker render](../../../../.asset-image/trailer-trucks/renders/liquid-v1.png) · [Editable tanker source](../../../../.asset-image/trailer-trucks/builds/liquid-v1.blend).

The owner approved gas trailer v4 on 27 November 2026. The approved regular tractor hauls two removable 20 ft ISO tank containers end-to-end. Each measures 6.058 × 2.438 × 2.591 m and has four corner seats and its own serial. The service ends face outwards. [Two-tank trailer render](../../../../.asset-image/trailer-trucks/renders/gas-v4.png) · [Editable gas trailer](../../../../.asset-image/trailer-trucks/builds/gas-v4.blend) · [Individual container detail](../../../../.asset-image/trailer-trucks/renders/gas-v3-container.png).

The owner accepted both v4 packaged-solids renders on 27 November 2026. The open load has a long closed case, a compact braced crate and two strapped pallets of sealed cartons in different sizes. The printed sheets cover each lid edge to edge beneath the tie-downs. Each side sheet is square, with its edge set by the shorter dimension of the package face. The timber-plank and glass-bottle pictograms retain their proportions. The contents are concealed so the same model can represent timber planks, ball bearings, alloy components, electronics, glass bottles or other manufactured goods. The container version carries one 40 ft dry freight box on the four outer corner seats of the approved gas chassis, with 2.357 m square circuit-board placards on the walls and a 3.10 × 2.264 m roof placard. [Open load render](../../../../.asset-image/trailer-trucks/renders/packaged-solids-crates-v4.png) · [Open load source](../../../../.asset-image/trailer-trucks/builds/packaged-solids-crates-v4.blend) · [Containers render](../../../../.asset-image/trailer-trucks/renders/packaged-solids-containers-v4.png) · [Containers source](../../../../.asset-image/trailer-trucks/builds/packaged-solids-containers-v4.blend).

The latest freight review brings the tipper rim 0.50 m forward and the bottom of its front wall 0.90 m forward. Galvanised clevis plates and diagonal supports identify the ram mounts. The blue ribbed body retains the rear-quarter ladder, twin gate panels and partly gathered silver covers. On the other four variants the cargo front moves 0.50 m forward and the lower chassis extends 0.90 m. The ISO tanks and dry container retain their corner spacing.

| Review model | Minimum clearance to the rear cab fittings plane over ±75° of level yaw | Review files |
|---|---:|---|
| Loose bulk v3 | 0.447 m | [Render](../../../../.asset-image/trailer-trucks/renders/loose-bulk-v3.png) · [Tight-turn detail](../../../../.asset-image/trailer-trucks/renders/loose-bulk-v3-turn.png) · [Source](../../../../.asset-image/trailer-trucks/builds/loose-bulk-v3.blend) |
| Gas v5 | 0.808 m | [Render](../../../../.asset-image/trailer-trucks/renders/gas-v5.png) · [Source](../../../../.asset-image/trailer-trucks/builds/gas-v5.blend) |
| Liquid v2 | 0.637 m | [Render](../../../../.asset-image/trailer-trucks/renders/liquid-v2.png) · [Source](../../../../.asset-image/trailer-trucks/builds/liquid-v2.blend) |
| Boxed freight v5 | 0.783 m | [Render](../../../../.asset-image/trailer-trucks/renders/packaged-solids-crates-v5.png) · [Source](../../../../.asset-image/trailer-trucks/builds/packaged-solids-crates-v5.blend) |
| Single container v5 | 0.808 m | [Render](../../../../.asset-image/trailer-trucks/renders/packaged-solids-containers-v5.png) · [Source](../../../../.asset-image/trailer-trucks/builds/packaged-solids-containers-v5.blend) |

**Regular** is the tractor coupled to a plain, empty platform. Each specialist version is a complete regular-condition tractor and trailer. The two damage versions use the base platform. **Solids** means packaged or discrete freight. **Loose** means unpackaged bulk such as gravel. This gives eight appearances without multiplying each body by each damage state.

| Appearance | Direction for the model |
|---|---|
| Destroyed | Cab shell collapsed, platform buckled at its midpoint and one trailer wheel set down on a bare rim. The coupled tractor and long trailer outline should still read as one wreck. |
| Damaged | A tied blue tarp covers the near doorway of the upright cab. Mix reclaimed painted planks with bare timber. One side guard hangs low and a short section of deck edge has peeled upward. Keep the trailer straight on its axles. |
| Regular | Bare platform with a low headboard, scuffed deck planks and steel rub rails. Leave enough open deck visible behind the cab to establish the baseline. |
| Liquid | Full-width oval tanker with a crown at cab-roof height, dished ends, one narrow top walkway and a side hose locker. Use a muted blue stripe along satin metal. The long uninterrupted flank is its distance cue. |
| Gas | Two 20 ft containers run lengthwise along the chassis. Each white clad vessel fills a blue intermodal frame with eight corner castings. Show the flush end jacket, clipped corners, metal bands, end ladder, roof grating and low service cabinet. Keep the complete container movable as one assembly. |
| Solids | A stake-sided deck with closed timber cases at the front and wrapped pallets of plain cartons at the rear. Keep the packages closed and use swappable cargo pictograms on the tops and sides. Keep the squared load tops, gaps between pallets and fork pockets visible from the rear. |
| Containerised solids | One 40 ft dry freight box secured lengthwise on four corner locks, with corrugated sidewalls, serial markings and double cargo doors. |
| Loose | A deep blue steel tipper with ribbed walls flaring slightly beyond the wheel guards. The rim reaches cab-roof height. Two arched silver-grey covers leave a section of gravel visible. Keep the sloped front, broad panelled tailgate and rear access ladder. The hollow trapezoidal body should also identify it when empty. |

### Drone and wheelbarrow · 3

The wheelbarrow review model follows the [approved concept](../../../../.asset-image/wheelbarrow/concepts/wheelbarrow-v1.png). It measures 1.45 m long × 0.67 m wide × 0.72 m high. Four exterior straps hold the rolled-rim tub to the ash shafts. The tyre and both feet contact the ground when parked, and both feet clear it when the handles lift about the axle. [Front render](../../../../.asset-image/wheelbarrow/renders/wheelbarrow-v1.png) · [Rear render](../../../../.asset-image/wheelbarrow/renders/wheelbarrow-v1-rear.png) · [Editable source](../../../../.asset-image/wheelbarrow/builds/wheelbarrow-v1.blend).

The [regular](../../../../.asset-image/drones/concepts/drone-regular-v1.png) and [destroyed](../../../../.asset-image/drones/concepts/drone-destroyed-v2.png) utility drone concepts were approved on 26 November 2026. The owner approved regular v1 and destroyed v2. Both [editable Blender sources](../../../../art_source/drones/) and [Godot models](../../../../assets/vehicles/drones/) are installed as standalone vehicle assets. The regular drone has four independent rotor pivots. The wreck includes separate hanging arm, cable and detached motor groups. Both models use the 30 m and 75 m distance transitions. The front-left arm hangs from its motor cable with the motor resting on the ground. Stripped enamel exposes the alloy shell, with rust on the steel tubes and fittings.

| Appearance | Direction for the model |
|---|---|
| Drone, destroyed | Rest the shell on one flank and a bent skid. Two arms retain the original span, one folds under and one motor pod lies alongside. Leave one motor hub bare and only one full-length blade across the wreck. Give the snapped blades uneven, frayed ends and place a loose tip beside the skid. Keep the ochre panel visible from above. |
| Drone, regular | Level body on two skids, four complete rotor discs and a small underslung sensor. Separate hubs and blades so the same model can be shown parked or in flight. |
| Wheelbarrow, regular | Park the empty tub level on the tyre and both feet. Show a rolled rim, a worn streak down the inside of the bowl and fully exposed grips. Tilting the handles about the axle should lift both feet clear. |

## Scenery buildings · 27 appearances

Use one master plan per row. The stated width follows the street frontage and depth runs back from it. Height is the almost-intact height. Keep the entrance position, structural bays and one identity cue across all three meshes. Use a roof break, missing volume or exposed interior to carry the condition at a distance. Use local staining, broken glazing and small debris for close views.

| Family and proposed envelope (W × D × H) | Almost intact | Damaged | Ruins |
|---|---|---|---|
| **Shop** · 10 × 8 × 4 | A single-storey brick shop with a corner display window, recessed door and faded canvas awning. One patched fold in the awning breaks the straight frontage. | Half the awning sags over a boarded display bay. A short roof section behind it exposes stock shelving. | The sales floor lies open. Keep the tiled threshold, a corner pier and one triangular awning bracket so the storefront is still legible. |
| **Clinic** · 18 × 12 × 6 | Low rendered wings flank a covered patient drop-off. Pale glazed entrance tiles, double doors and a high window band identify the waiting room. | One wing loses its roof and exposes a row of tiled rooms. The drop-off canopy survives on the entrance side. | Retain the canopy portal, tiled corridor spine and fragments of two consulting rooms. Keep the shallow access ramp visible among the rubble. |
| **Apartment building** · 20 × 14 × 16 | Five storeys of paired windows and projecting balconies around a shared stairwell. A few mismatched balcony screens give it a residential scale. | An end stack of balconies has fallen away. Exposed party walls and floor finishes reveal individual flats beside the standing stairwell. | A short stair tower, one stacked pair of balconies and a patchwork of small room floors remain. Fallen slabs collect in the former courtyard. |
| **Office building** · 24 × 16 × 22 | A mid-rise slab with horizontal window ribbons, a recessed lobby and a set-back rooftop plant room. The long sill lines define each floor. | A corner of the glazed facade is stripped across several floors, exposing open floor plates and a suspended-ceiling grid. | Keep the lift core, lobby canopy edge and short lengths of uninterrupted office floor. Fragments of mullions lie in parallel runs below the facade. |
| **Administrative building** · 24 × 16 × 12 | A symmetrical, three-storey civic building with a broad central stair, deep portico and two lower wings. Use pale stone trim against dark masonry. | One wing roof and a section of parapet have fallen in. Keep the central stair and a full-height pair of portico piers together. | A flight of wide steps leads to a surviving portico pier and lintel. Low wing walls still trace the formal plan on both sides. |
| **House** · 8 × 10 × 7 | A modest two-storey detached house with a pitched roof, chimney, porch and small rear addition. Show repaired roof tiles and a worn garden gate. | A roof slope opens above the rear addition. The front gable, porch and domestic-scale windows still stand. | Retain the hearth, chimney stump, front steps and the outline of a few small rooms. Broken rafters fall inside the old roof line. |
| **Skyscraper** · 28 × 24 × 78 | A tall, slender tower rises from a squat podium to a stepped crown. Use vertically grouped facade bays so it reads differently from the wide office slab. | A bite out of the crown and a vertical strip of missing cladding reveal several stories. The podium and most of the tower remain continuous. | A jagged lift core and incomplete clusters of floor plates rise above the podium ruins. Preserve a tall fragment for the skyline and keep fallen cladding within the lot. |
| **Generic industrial building** · 24 × 16 × 10 | A brick works hall with a sawtooth roof, high clerestories and a broad workshop door. Roof trusses and one short vent stack give it a recognisable profile. | Two adjacent roof bays are open. Steel trusses remain visible over a cracked workshop floor while the other sawteeth hold their shape. | Keep one sawtooth gable, a row of column bases, a fallen truss and a fragment of the workshop door. The repeating structural bays carry the identity. |
| **Warehouse** · 28 × 18 × 9 | A long, low sheet-clad shed with a shallow pitched roof, three raised loading bays and a continuous dock canopy. | One end of the canopy folds onto the apron. A torn panel exposes storage racks, and two dock doors remain clearly visible. | The raised dock edge and three recessed door thresholds survive. A few rack uprights mark the former storage aisles behind them. |

## Park and road · 6 appearances

**Park.** Use one 24 × 20 m neighbourhood green with two gate piers, a curved path around a circular planter and a central pavilion. Keep those three landmarks in the same positions. Place tree crowns so the pavilion and the condition of the path remain visible from above.

| Appearance | Direction for the model |
|---|---|
| Bombed | A crater interrupts the curved path. A split tree lies across the grass, the pavilion roof has fallen and part of the planter rim remains visible. Put lifted paving and displaced soil around the break. |
| Fortified | Show the park repurposed as a sheltered gathering place. Heavy barrier panels and patched screens change the outline of the pavilion, with water drums, covered benches and an improvised noticeboard inside the gate. Preserve the trees and curved path as park landmarks. |
| Almost intact | The pavilion roof and planter are whole. An overgrown flower bed, one missing bench slat and a faded gate show interrupted maintenance. |

**Road.** Author an 8 m wide × 8 m long repeatable street section, with a 6 m carriageway and two 1 m shoulders. Give all three sections the same edge profile, lane marking positions and road-surface elevation. Keep deformation inside the piece so any condition can meet another on the 2 m grid.

| Appearance | Direction for the model |
|---|---|
| Bombed | One asymmetric crater breaks the lane marking and reveals aggregate and soil beneath lifted asphalt plates. Keep its lip and loose fragments inside the segment. |
| Damaged | Retain the road crown and both edges. A broad sunken repair crosses one lane, with a pothole on its edge and a broken stretch of paint. |
| Regular | Continuous asphalt, faded centre marking, compacted shoulders and subtle wheel wear. Match colour and texture phase at the joins so a run of regular pieces reads as a single road. |

## Blender handoff and review

- **Placement and motion.** Author in metres. Follow the vehicle roadmap’s Godot convention of +Z forward, +X right and +Y up. Put the vehicle root on the ground under the wheelbase centre, wheel pivots at axle centres, the trailer pivot at the coupling and each drone rotor pivot at its hub. The cart controller moves along local −Z. Its visual wrapper turns the pickup model 180° to align the bonnet with travel. For scenery, use a ground-centred root and a consistent street-facing edge. Use the same root and lot bounds for all conditions in a family.
- **Materials and debris.** Reuse painted sheet steel, galvanised metal, rubber, glazing, masonry, timber and asphalt across the set. Match rust to exposed metal, water streaks to sills, dust to sheltered surfaces and debris to the opening it fell from. Group large fragments with their parent asset so damage reads consistently from front and back.
- **Delivery.** One editable family source may supply all its appearances. Export individually selectable runtime variants with stable condition or cargo names. Keep scenery outside the production-building catalog. Ordinary vehicle articulation and visible cargo can be prepared in the source without assigning gameplay statistics.
- **Scale and performance.** Review a standing settler beside a cab step, wheelbarrow grips and civic entrances. Provide near, medium and far meshes. Start vehicle distance reviews at the roadmap’s 30 m and 75 m transitions. Preserve cargo silhouettes, roof breaks and surviving landmarks in the far mesh. Instance repeated windows, wheels and facade bays where practical. Set numerical triangle and surface budgets after measuring a representative street containing vehicles, buildings and repeated road pieces.
- **Approval views.** Show each family at one scale, in soft daylight, from the same high three-quarter camera. Include a rear truck lineup for the four cargo bodies, a plan view of the three parks, and a strip chaining regular, damaged and bombed road pieces end to end. Review the city block once at strategy zoom with signs and labels hidden. A reviewer should be able to distinguish apartment, office and skyscraper, and industrial works and warehouse, even in ruins.

Project references include the [shared art style](../../style.md), [vehicle roadmap](../../../asset-roadmap/05-linear-assets-and-vehicles.md), [current pickup visual](../../../../scripts/pickup_view.gd) and [frontier scenery and vehicle presentation](../../../../scripts/frontier_view.gd).
