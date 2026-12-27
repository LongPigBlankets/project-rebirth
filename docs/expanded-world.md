# Expanded world

The world is 10 km across. The original 20 km north–south span now extends into two valleys inside the southern mountains. Press **C** for the northern beach, **V** for the delta, **P** to cycle through the low crossings, **M** for the eastern rim, **L** for the southern lake and **Home** for camp. Use **J** for the new southwest shelf, **U** for the southeast pocket and **K** for a plateau near the inland divide. Press **N** to tour the six climbs, **I** for the four branching paths, **O** for the 29 elevated passes, **Shift+O** for bends, **Y** for passing bays and **Shift+Y** for retaining walls. Repeat a key to advance. Hold **Shift** while panning for faster travel. Zoom ranges from 14 to 820 m. Use **Pristine** with Forward+ for the weather sky. The normal weather cycle starts with two clear days.

## Geography and saves

World X runs from −5,000 to +5,000 m and the terrain field spans Z −10,000 to +12,600 m. The southernmost rows are scenery. One tile spans two metres. These are survey metres, the frame used in this document and in the terrain tools. Geography version 13 uses seed 24062026 independently of supplies and weather.

The camp stands in the southwest highlands, the southwesternmost region, with its depot at survey (−2,622, 7,786). It used to stand at the centre of the map. The settlement, its ruins, deposits and bridges keep their old world coordinates near the origin, and the regional survey is shifted around them: world = survey − (−2,720, 7,680). Use `placed()` in [world_extent.gd](../scripts/world_extent.gd) to convert a survey point and `survey_frame.gdshaderinc` in shaders. The western river now passes the camp, and the old site is open valley. Older saves do not match this layout.

Two level yards hold the [repairable mine and manufacturing works](repairable-sites.md), 1.3 km and 2.0 km from the depot. [The mine bake](../tools/terrain/minescape.py) raises a quarried hill around the first yard, then lays its ring road, two access roads and dirt paths in the 1 m road map and replants the woods. It changes nothing more than 300 m from the yard.

The northern sea extends 198–1,446 m into the map. The western inlet and eastern estuary each have one river. The largest river reaches a delta in the north with six mouths spread over 2.80 km. The delta has two channels connecting the branches. The west and east mountain belts have independently phased sine waves with a 125 m mean width and 50–200 m bounds, sampled every 10 m. The mountains taper at the beach.

The southern range curves behind the lake, dips about 1.6 km beyond the southwest foothills and turns back into the western wall. A separate seeded sequence varies the width and height of the ridges and grows crooked side branches. The crest and foothills use one continuous surface across the southern boundary. The boundary follows the inside of the ridges. Flood filling from the north closes off the far side of the range, including low saddles and the lake. Both approaches to the dam remain open. The 20 m routing guide finds about 1.85 km² of additional connected land in the southwest highlands and 0.18 km² in the southeast uplands beyond Z +10,000 m. These estimates exclude steep slopes and water.

Rolling hills rise around the mountains. Sixteen plateaus have level centres with room for construction. Four have exposed rock on one side and a long approach on the other. The terrain tests check access from camp, a storage footprint and a settler walking from the lower foothills to each summit. A step can rise or fall by up to 0.5 m. A diagonal also checks both cardinal alternatives. Unedited outer slopes count towards uphill speed and effort even when the sparse dictionary has no entries. Terrain edits outside the core retain heights above 32 m when saved.

The coastal plain and central valley cover about 48 and 37 km². Southern spurs extend into connecting ridges that divide the remaining land into the northwest foothills, western basin, southwest highlands, eastern basin and southeast uplands. These five regions measure 13–19 km² apiece before the passes and gorges are cut. The ranges turn and taper into the perimeter. The river gorges remain open. Thirteen low saddles narrow to 20 m where the ridges meet.

The main river winds about 25 km from a 4.15 km² lake in the southern mountains to the delta. Its half-width grows from about 64 m at the gorge to 110 m at the delta fork, with wider pools and narrower bends. Each reach has a seeded pattern of bends between fixed junctions. The lake and far shore are scenery. Both banks at the future dam site (X 2,260 m, Z 9,800 m) are reachable inside the map. The dam and its repair mechanic are deferred.

The [river bake](../tools/terrain/bake.py) varies the left and right banks independently using four sine waves with seeded phases and wavelengths. The waves follow distance along each channel. They taper out around fords and the future dam. The same bank field drives the rendered waterline and the walking and vehicle checks. Only the fine wet edge varies within the dry navigation margin. The wider drainage basin stays fixed. Trees on the newly cut banks are refitted to the ground or removed if they would stand in water.

[Gravel bars](../tools/terrain/river_shoals.py) contain 7,129 exposed boulders, 35,625 cobbles and 54,831 pebbles. The bake stores downstream vectors and half-metre samples of whitewater and suspended silt in small patches around the boulders. [The shader](../shaders/river_shoals.gdshaderinc) moves foam and ripples with the game clock. Short white wakes give way to wider, darker sediment trails. At active sites the water carries suspended sediment and a separate pollutant tracer. The baked wakes still supply detail smaller than a simulation cell.

### Water from the mountains to the sea

The [regional surface](../shaders/northern_sea.gdshader) spans rivers, the reservoir and the sea on one camera-centred grid. The riverbed is carved below the surveyed stage for screen refraction. At each mouth, Swash displacement fades upstream over 78 m. Breakers bend around the beach and break up over the shoals. A sediment plume spreads along the last bend and fades offshore. The plume is visual. The model has no salinity or offshore hydraulic grid.

The [estuary bake](../tools/terrain/estuaries.py) widens all eight mouths according to the local channel width, direction and distance to the coast. The main outlet opens from 112 m to 192 m to 304 m across three east–west sections at Z −9,401 m, −9,521 m and −9,631 m. A hooked spit shelters a narrow inlet along the eastern bank. The bank survey determines where people can walk and build. A separate 5 m coastal texture records sand deposition, plume intensity, distance to dry land and beach coverage. Both the riverbed shader and active hydraulic sections use the sand profile. The bed stays fixed as the tide moves across it.

The curved bars and channels draw on [NASA’s Elbe estuary images](https://science.nasa.gov/earth/earth-observatory/how-the-tide-turns-at-the-mouth-of-the-elbe/). [NASA’s Zambezi Delta image](https://science.nasa.gov/photojournal/zambezi-river-delta/) informed the spit and suspended sediment.

The [tide clock](../scripts/swash.gd) follows elapsed game time, including the fractional time between simulation steps. A sine wave with a period of 12 hours 25 minutes gives two high waters per [lunar day](https://oceanservice.noaa.gov/education/tutorial_tides/tides05_lunarday.html). The 1.05 m amplitude is a design choice for this coast. The full range is 2.10 m. The offset is strongest at sea and fades between 42 and 310 m inland. Water level, breaking waves, the wet sand band and the exposed bars change together. A full cycle lasts 74.5 real seconds at 1× and 14.9 seconds at 5×.

Tides affect rendering only. Low water leaves the bars off limits to walkers, vehicles and builders. A high-water wave can cover a strip of beach without blocking a route or flooding a building. The regional solver retains its mean-level boundary, so the tide creates no extra active sections, reversible tidal currents or changes to water withdrawals. The original water clock restores the phase on load.

The original settlement retains its finer mesh, bridge and debris wakes, rapids and three water quality settings. The [water lab optics](../shaders/surface_water.gdshaderinc) use the same live current, mixing and concentration data on both meshes. The high setting also traces local reflections. The animation clock follows game speed and stops when paused.

[Active rivers](../scripts/water/active_rivers.gd) adapt the solver and quality model from [c08143e](https://github.com/LongPigBlankets/project-rebirth/commit/c08143efc98b047b072b423562a347924af43dc6). Each square covers 32 × 32 m with 256 two-metre cells. A usable bridge, water wheel, pump, tent or storage building within three tiles of water keeps its nearest reach active. Drinking, pumping, nearby surface-water discharge and changes to the bank also activate a reach for two game hours. Camera position has no effect. Sleeping sections retain state in saves and stop stepping. Unvisited sections require no solver allocation.

The fixed simulation clock supplies one 0.2 s water step per two game minutes. Neighbouring sections share the same stability substeps and exchange volume, sediment and pollutant across each face once. At the perimeter, a stage-dependent discharge models exchange with the surveyed river. Tracers leaving the active area are recorded as discharged. They do not travel across an inactive gap. Rain follows the world weather seed. Large boulders displace water, and running wheels increase mixing. Pumps and drinking withdraw volume. Water quality is tracked separately from the existing rules for choosing a drinking spot. The dam repair scenario and construction UI remain future work.

Shallow fords are open to walkers and vehicles. Deep water and steep ridge faces block navigation. Construction checks keep building footprints off the crossings.

The starting settlement, stockpile, deposits, bridges and drinking sites retain their world coordinates. The regional channels have surveyed bed profiles, local hydraulic activity and predetermined crossings. Terrain edits remain sparse. Old saves keep their coordinates, including sites and travellers that may now lie on water or a ridge. Use a new map for the revised geography when testing distant settlements.

## Mountain switchbacks

Press **N** to visit these climbs in order. The destination height is a fraction of the rise from the approach to the highest point on a 300 m uphill profile. The lengths follow the centre of the winding path.

| Destination | Route | Rise | Height fraction | Length | Terrace |
| --- | --- | ---: | ---: | ---: | ---: |
| Northwest overlook | Pickup track | 75.6 m | 50% | 691 m | 500 m² |
| Valley lookout | Footpath | 69.9 m | 50% | 715 m | 350 m² |
| Western spur | Footpath | 56.8 m | 75% | 587 m | 400 m² |
| Eastern shoulder | Footpath | 77.3 m | 50% | 632 m | 300 m² |
| Southeast pass | Pickup track | 48.8 m | 50% | 450 m | 450 m² |
| Southern heights | Footpath | 75.0 m | 75% | 709 m | 350 m² |

People and wheelbarrows can use every path. Pickups and motorised carts can travel on the two wider tracks. Choose the middle of the track or landing to leave room for the vehicle to turn. Lorries must stay below. The terrace area measures the level polygon inside each stone wall. The number of usable 2 m cells depends on the outline and clearance at the rim. All ten terraces have room for a storage building and its apron.

[The path baker](../tools/terrain/trails.py) starts with the approach, landing and a set of turns for each hillside. It samples the underlying relief and shifts the route towards the contour at each target height. It then rounds the bends, limits the grade to 16% on the pickup tracks and 17.4% on footpaths, and levels the final 18 m. The bake checks the polygon area, turning radius, vehicle clearance and connectivity of every marked tile at the 0.5 m step limit.

The regional guide routes via each entrance. Rust and GDScript use the same sparse centimetre heights and access flags for the final climb and local detours. The camera loads one detailed terrain patch sampled at 0.5 m intervals. Ground picking, feet and wheels use that surface. Fir clusters grow on gentler shoulders, with boulders on exposed cuts. Both use the existing local scenery batches, remain outside the walking and driving lanes, and are purely decorative.

### Branches and upper terraces

Press **I** to visit a fork. The first three leave a bend on the main climb. The last starts on a pickup terrace. A driver can leave the pickup there and walk to the upper lookout. Each landing has a gap in its retaining wall where the footpath arrives.

| From | New terrace | Footpath | Change in elevation | Terrace |
| --- | --- | ---: | ---: | ---: |
| Northwest overlook | Pine ledge | 139 m | +14.5 m | 350 m² |
| Valley lookout | West balcony | 93 m | +6.5 m | 300 m² |
| Western spur | Juniper bench | 134 m | −11.2 m | 350 m² |
| Southeast pass | Upper lookout | 173 m | +17.9 m | 400 m² |

### Mountain passes

Press **O** to cycle through each border in order of increasing height fraction. Hold **Shift** while pressing **O** to visit the tightest turn on the next pass. Press **Y** to visit a passing bay on each dirt route. The [pass baker](../tools/terrain/passes.py) measures the rise from the mean height of the two approaches to the highest ground within 210 m on each axis of the natural crossing. Heights are local to each route. The 25% crossing has a paved road, 8.5 m wide with two lanes or 15.5 m with four. All 11 borders also have a 4.5 m single-track dirt route at 50%. Seven borders have a second dirt route at 75%.

| Shared border | Paved lanes | Dirt routes |
| --- | ---: | ---: |
| Coastal plain to Central valley | 4 | 2 |
| Coastal plain to Northwest foothills | 2 | 2 |
| Central valley to Northwest foothills | 2 | 2 |
| Central valley to Western basin | 2 | 1 |
| Central valley to Southwest highlands | 2 | 1 |
| Central valley to Eastern basin | 4 | 2 |
| Northwest foothills to Western basin | 2 | 1 |
| Western basin to Southwest highlands | 4 | 2 |
| Southwest highlands to Eastern basin | 2 | 1 |
| Southwest highlands to Southeast uplands | 2 | 2 |
| Eastern basin to Southeast uplands | 2 | 2 |

#### Opening a crossing

At the start, wrecks block the four-lane roads through 13 low saddles and all 11 paved mountain passes at 25% elevation. The 18 higher dirt passes remain open to walkers, wheelbarrows, pickups and motorised carts. Lorries need a cleared saddle or paved road to cross the ridges.

Each road closure contains 30–50 vehicles, including angled cars on both verges. Seed 24062026 places 1,096 vehicles across the 24 sites. The game reuses the car, pickup and flatbed models. The main crash blocks the centre, and the queues follow the road grade and bends. Broken concrete barriers, exposed rebar and boulders fill gaps along the edges. Cars can straddle the asphalt and verge. Each boulder stays off the pavement, with clearance for its rotation and the maximum displacement applied by the rock shader. The vehicles are scenery with a shared inventory per site. Damaged vehicles contribute ordinary salvage for their type and [sometimes an engine, motor, battery or tyres](neighbourhood.md#wreck-salvage), while burned shells yield scrap only.

1. Press **P** to find a crossing. Select the pileup and send a settler with at least one point in Survival to **Survey wreck**.
2. [Dismantle](frontier-progression.md#dismantling-equipment) the vehicles with your best mechanic, then collect the salvage by hand or send a staffed vehicle. Stale diesel, engines and motors need a vehicle. Each side has a work position and a separate loading point, and both sides draw from the same stock.
3. Take the final load to clear the road. The game saves the survey, remaining goods and cleared state separately for each crossing. Clearing one route leaves the others unchanged.

#### Traffic and terrain

People, wheelbarrows, pickups and motorised carts can use all reopened crossings. Motor traffic prefers the right side on paved roads and can detour around obstacles. The 18 dirt roads have 108 passing bays, about 199 m apart on average when counting the approaches. Each bay widens the gravel bed from 4.5 m to 10 m for 36 m, with a 16 m taper at each end.

Only one motor vehicle can occupy a narrow stretch at a time, including vehicles travelling in the same direction. The first to enter claims the stretch. A pickup waits on its right in the bay until the vehicle ahead has fully pulled into the next bay. Normal collision checks still apply. A parked or stranded pickup holds the stretch until it moves. Both movement engines rebuild occupancy from actual positions, so a save does not need a reservation table.

The terrain bake fits each approach to the hillside by sampling contours up to 90 m either side of the original survey. It compares pairs of hairpins on the longer dirt approaches, on both flanks of some high passes and on longer two-lane climbs. Four-lane roads use gentler curves. The 29 roads now end at the foothills and total 34.0 km. Irregular spurs rise against the roads while gaps at the entrances let travellers reach the valley floor. The 13 low saddles have separate stretches of paving that fade into the surrounding terrain. The terrain bake records the queue centreline, the full width of the obstructed shoulders, and work and loading positions beyond each end. Clearing the pileup removes all its wrecks and debris and restores the underlying terrain restrictions.

The [scenery bake](../tools/terrain/pass_scenery.py) samples both banks every 2 m. It selects steep sections outside the full road width, including the tapers into passing bays. [Retaining walls](../scripts/pass_walls.gd) follow the bank, with projecting pillars, stone caps and a shelf that catches loose rock. The 167 sections cover parts of all 29 pass roads and both sides of the 13 low saddles. At blocked crossings the walls stand outside the salvage area and stay in place after clearance.

The guide excludes displaced banks and the middle of road cuts from its coarse grid. The bake labels connected lowlands with the saddles closed. Each navigation update accounts for cleared saddles and available mountain roads. The guide compares routes across the lowlands and through the passes, including journeys that require two cleared paved roads. Each selected pass contributes both entrances as waypoints. The tile search then follows the road at its actual width. A sparse atlas stores the height, lateral position and blend strength in 64 m blocks with shared edge samples. Trees and rocks on cut banks use this same surface.

## Simulation

The full bounding box contains 56.5 million possible tiles sharing a 10 m terrain field. The mountain mask restricts playable ground inside that box. Godot and Rust interpolate the same samples for 2 m tile heights and check riverbanks, ridges and fords using integer weights. The extension keeps a single immutable copy across navigation rebuilds. The detailed 255 × 335 valley retains its own terrain and routing graph. Exterior construction, terrain overrides and walls remain sparse.

Long trips with an exterior endpoint use a 20 m route guide to locate passes and fords. The simulation and view create their guides lazily. Every leg then uses the existing weighted eight-way search with slope and wall checks, deterministic ties and no diagonal corner cutting. The GDScript fallback uses the same guide and priorities. The fine search still has a limit of 180,000 discovered cells. A complicated detour may fail or take a longer path. Harvestable deposits, permanent wear, enemies and starter content remain concentrated in the valley.

## Past the edge of the map

Mountains go on to the horizon past the west, east and south edges, and the coast carries on with bays and headlands. This land is only for looks: nobody can walk or build on it.

- **At the edge** the slope inside runs straight on, so there is no line to see.
- **Within 100 m** it gives way to `data/border_mountains.res`, a square of peaks 5.1 km across that repeats without a seam. It knows nothing about the map, so it still fits after the map changes.
- The shaders (`border_level` in [ridge.gdshaderinc](../shaders/ridge.gdshaderinc)) and the camera and mouse (`border_surface` in [ridge_spurs.gd](../scripts/ridge_spurs.gd)) do the same sums. Change both together. `tests/explore_map_test.gd` checks that the land joins up at each edge and is not drawn out into stripes.

To make new peaks, edit [border.py](../tools/terrain/border.py) and run:

```sh
python3 -B tools/terrain/border.py .runtime/terrain
godot --headless --path . --script tools/terrain/pack_border.gd -- "$PWD/.runtime/terrain"
```

## Rebuilding the terrain

The game ships with `data/terrain.res` for simulation, `data/ridge_relief.res` for ridge scenery, `data/mountain_trails.res` for the climbs and terraces and `data/pass_roads.res` for the pass surfaces and roadside scenery. Rebuilding requires NumPy and SciPy. Run these commands from the game root.

```sh
mkdir -p .runtime/terrain
python3 -B tools/terrain/bake.py .runtime/terrain
python3 -B tools/terrain/check_woodland.py .runtime/terrain
godot --headless --script tools/terrain/pack.gd -- "$PWD/.runtime/terrain"
```

Edit the metre coordinates in [geography.py](../tools/terrain/geography.py). The [bake](../tools/terrain/bake.py) bends the authored lines, checks the seven regions before opening the passes and river gorges, routes runoff over the relief, and incises gullies. It checks independent river systems, delta outlets, coarse travel connectivity and a continuous ridge above 85 m between the outer walls behind the lake. The resulting metrics include catchment estimates and a separate allowance for direct coastal runoff. These are terrain design checks. The game steps the fluid solver only in active reaches.

The packed image stores centimetre heights with a 16 m bias in RG, signed bank distance in B and ridge or ford strength in A. The first row holds the shoreline. All 2,261 terrain rows feed rendering, camera height and both pathfinders. The alpha channel also blocks land on the far side of the ridge. Image metadata stores the blocked runs for the route guide, the seven region IDs and the camera limits. Restart the game after rebuilding the resource.

### Local walking checks

The bake writes `access.json` using [access.py](../tools/terrain/access.py). It samples the packed centimetre heights at 2 m tile centres and connects adjacent dry cells only across legal height changes. Each non-ridge dry cell between 35% and 100% of the authored shelf radius counts towards the slope sample. The proportion connected to the summit within the local window ranges from 92.6% to 100% on geography 6. A cell with one steep edge can still be reached from another direction.

The bake requires at least 80% of those samples to connect and at least 1,000 m² of connected foothills 5 m or more below the summit in the 90–110% ring. These checks cover just the sixteen plateau sites. The separate gameplay test walks each approach and checks that the four exposed cliffs reject direct steps in both directions.

## Rendering

The original detailed ground and river meshes own the settlement. Two camera-centred grids cover the outer land and the continuous river and sea surface. Their vertex spacing grows with distance. Terrain edits near the focus use a 512 × 512 floating point texture. Woodland and rocks load in a moving nine-by-nine set of 160 m patches. These trees and rocks are decorative, clear at building sites and add no simulation actors. The forest toggle hides both tree meshes and canopy shading. Firs and spruces follow the same species plans at both distances, switching to 131 triangles per crown and trunk at a patch distance of 405 m. Contact shading and loose gravel share one 720 × 720 local map, refreshed on patch changes.

Like the meadow, the cliff uses an offline material bake and nearby geometry. [The cliff baker](../tools/bake_cliff.gd) writes two seamless 768 × 768 textures. Run `godot --headless --script tools/bake_cliff.gd` followed by `godot --headless --import` to regenerate them. It uses a fixed seed for the mineral layers, joints and smaller chips. Colour, normal tilt, cavity shade and relief feed the terrain and outcrops at different scales. Higher ledges collect snow and steep faces shed it. Additional surface displacement is confined to blocked ridges. Walking and construction still use the regional field. The survey camera and ground picks include the visual height on closed ridges. Decorative stones and projecting slabs have no collision shapes.

[The relief bake](../tools/terrain/relief.py) samples the regional field at 5 m intervals. It stretches noise downhill to form branching spurs and cuts into inclined beds to create irregular steps. Benches give way to sharper peaks above the snow line. The red channel stores height changes in half metres, with 128 meaning no change. A buffer keeps the filtered height changes away from usable ground and water. The green channel stores shelter in gullies and contact shade under the rock groups. Six samples towards the current sun estimate shadows beyond the normal shadow maps.

The bake stores rock transforms by 320 m sector. [Ridge spurs](../scripts/ridge_spurs.gd) loads the nearest eleven by eleven sectors and shares twelve meshes across them. Each mesh combines three to five slanted slabs. Their bases extend into the hillside and recede on level ground. Groups sink into the slope before their sector unloads. The land grid uses 704 subdivisions per axis, with closer spacing at survey distances. The sea keeps its original grid.

The [forest bake](../tools/terrain/forest.py) uses three overlapping sine waves to bend the edges of the elevation bands along the slopes. Tree density increases downhill from 200 m to the 20–40 m foothills. The forest thins as the ground levels out away from the ridge. Separate stands follow the riverbanks and hills with pronounced local relief. The northern beach stays open and inland density returns gradually over the first 1.85 km from the sea.

The [distribution check](../tools/terrain/check_woodland.py) counts baked tree sites per hectare of dry land within 350 m of a ridge, including open glades and rock faces. The current bake gives the following averages.

| Elevation | Sites per hectare |
| --- | ---: |
| 120–200 m | 10.2 |
| 80–120 m | 40.6 |
| 40–80 m | 76.6 |
| 20–40 m | 111.0 |

At 20–40 m elevation, land over 850 m from a ridge averages 25.2 sites per hectare. The bake checks the ground over 1 m and 4 m around each trunk, including the fine ridge displacement. It leaves space for river channels, road cuts, trails, terrace centres, retaining walls and exposed crags. Pine and fir take over from the mixed woods by 100 m. The elevation ceiling remains 1,000 m.

[Outer scenery](../scripts/outer_scenery.gd) streams the 1,021,500 decorative tree sites in nearby 160 m patches. Local boulders and buildings can hide individual trees. The distant meshes use at most 150 triangles per tree. The starter valley retains its original harvestable trees. These decorations leave navigation, collision and salvage unchanged.

[Alpine rocks](../scripts/alpine_rock.gd) come in four seeded variants each for boulders, projecting ledges and broken slabs. Each patch batches one variant of each shape. The detailed mesh softens the edges between split faces, while the distant mesh keeps just the original corners. Small stones take their shade from their position. Larger outcrops follow the same tilted mineral layers and faults as the cliffs, from near-black basalt to pale feldspar. The shared height field darkens the foot of each stone where it meets the slope. Small chips gather beside larger stones, and tree placement checks the footprints of nearby rocks within each patch.

The sea uses a [Swash](https://github.com/Zicore/swash/tree/339d120f44c268ef43c3d9b30b94b7cc63fcadc8) port of the long-wave spectrum, finite-depth dispersion, directional spreading and phase packing. A Godot shader adds shoaling, wind ripples, foam and wet sand. The shoreline is fixed for gameplay. The WebGPU shallow-water solver, FFT wind sea and sediment transport remain outside this implementation.

[Cloud Lab](https://github.com/lovisdotio/cloud-lab/tree/ca81df11147cdfc32b9a65cac83fc8c7dc6e5ba3) supplies the basis for the phase function and multiple scattering. The half-resolution sky pass integrates through a 390 m slab with 3D erosion noise. The existing weather, wind, rain and time of day drive the sky. Ground shadows, river reflections and the sky radiance used for sea reflections take their coverage from the same weather field. They approximate the visible volume with its broad footprint. See [third-party notices](../THIRD_PARTY_NOTICES.md).

## Reproduction

Build the extension using `python3 tools/build_simulation.py` and import the project with `godot --headless --import`. From the game root, run the checks with the following commands.

```sh
godot --headless --script tests/alpine_scenery_test.gd
godot --headless --script tests/river_shoals_test.gd
godot --headless --script tests/water/surface_water_test.gd
godot --headless --script tests/water/water_quality_test.gd
godot --headless --script tests/active_rivers_test.gd
godot --headless --script tests/simulation_timing_test.gd
godot --headless --script tests/river_water_test.gd
REBIRTH_SIM=rust godot --headless --script tests/mountain_trails_test.gd
REBIRTH_SIM=gdscript godot --headless --script tests/mountain_trails_test.gd
REBIRTH_SIM=rust godot --headless --script tests/mountain_blockades_test.gd
REBIRTH_SIM=gdscript godot --headless --script tests/mountain_blockades_test.gd
REBIRTH_SIM=rust godot --headless --script tests/mountain_passes_test.gd
REBIRTH_SIM=gdscript godot --headless --script tests/mountain_passes_test.gd
REBIRTH_SIM=rust godot --headless --script tests/mountain_traffic_test.gd
REBIRTH_SIM=gdscript godot --headless --script tests/mountain_traffic_test.gd
REBIRTH_SIM=rust godot --headless --script tests/expanded_world_test.gd
REBIRTH_SIM=gdscript godot --headless --script tests/expanded_world_test.gd
REBIRTH_SIM=rust godot --headless --script tests/benchmark_day.gd -- 1 24 --expanded-map
REBIRTH_SIM=rust godot --headless --script tests/benchmark_day.gd -- 5 24 --expanded-map
```

The benchmark places 1,000 settlers, 200 pickups, 30 lorries and 520 buildings within the valley on the expanded map. Omitting `--expanded-map` keeps the earlier valley-only fixture. Compare the 24 hourly digests. The benchmark times simulation calls and excludes rendering, setup and hashing. It does not measure a dispersed population or GPU performance.

### Expanded map replay

Before moving the coast north, one pair of runs on an Apple M5 Pro using Godot 4.6.2 and the release Rust extension produced the following result. Starting lanes and buildings were restricted to the original valley footprint. The two former cutouts were open to travel. All 24 hourly state digests matched between speeds.

| Speed | Time spent in simulation | Real-time budget for one day | Longest call |
| --- | ---: | ---: | ---: |
| 1× | 28.085 s | 144 s | 567 ms |
| 5× | 28.153 s | 28.8 s | 565 ms |

The 5× result leaves 0.65 s for all other work over the day. It misses the sub-28 s target. A single run at each speed cannot show sustained performance.

### Four-region replay

One further pair of runs on geography version 3 produced 27.469 s at 1× and 27.530 s at 5×. The longest calls took 549 ms and 552 ms respectively. All 24 hourly state digests matched both each other and the earlier expanded-world replay above. The fixture keeps the population near camp. The corresponding route tests exercised all four regions, the delta islands and a driven ford crossing.

### Seven-region routes

A run at each speed on geography version 4 took 27.037 s at 1× and 27.096 s at 5×. All 24 hourly state digests matched across speeds and against the four-region replay. These timings cover the valley fixture and exclude rendering.

Rust and GDScript produced identical route signatures for the northern beach, the full northwest-to-southeast journey, trips from camp to the six other regions, a delta island and both sides of the lake outlet. The tests also checked the thirteen passes and drove a lorry over a ford on the main river.

### Southern range replay

Geography version 5 took 26.922 s at 1× and 27.159 s at 5× in the same valley fixture. All 24 hourly digests matched each other and version 4. Rust and GDScript agreed on all 11 routes. The route to the west bank of the proposed dam changed course and retained its 5,018 tiles. The riverbanks and fords stayed in place.

### Mountain valley checks

Geography version 6 gave the same 28 routes in Rust and GDScript, including trips to all 16 plateau centres and both approaches to the dam. The terrain and position tests also cover high building pads after save and reload, blocked sites beyond the mountains and the old settlement boundary.

The final valley fixture took 27.316 s at 1× and 28.672 s at 5×. All 24 hourly digests matched each other and version 5. The 5× run missed the 28 s target. An earlier pair before a 1 cm correction at four terrain samples took 27.808 s and 27.903 s. The difference between these two pairs does not establish the cause of the timing variation.

### Low crossing checks

The [blockade test](../tests/mountain_blockades_test.gd) checks the blocked footprints, vehicle inventories and approach paths from both sides. It exercises partial collections, saves and reloads, and reopening a saddle, a four-lane pass and a two-lane pass. The [pass test](../tests/mountain_passes_test.gd) exercises the full road network with all sites cleared. The [scene check](../tests/pass_blockade_capture.gd) surveys a pileup and loads it via the in-game inspector, then checks that both the wrecks and their pick target disappear.

### Scene checks

The visual checks need a renderer. Supply an existing output directory after `--`. Append `--all` after the directory in the blockade capture to visit all 24 crossings. Both capture modes check rock mesh clearance against the road atlas.

```sh
AGENT_GODOT_WINDOW=1 godot --windowed --resolution 1280x768 --script tests/mountain_trail_capture.gd -- /private/tmp
AGENT_GODOT_WINDOW=1 godot --windowed --resolution 1440x900 --script tests/pass_blockade_capture.gd -- /private/tmp
AGENT_GODOT_WINDOW=1 godot --windowed --resolution 1440x900 --script tests/pass_walls_capture.gd -- /private/tmp
AGENT_GODOT_WINDOW=1 godot --windowed --resolution 1440x900 --script tests/woodland_capture.gd -- /private/tmp
AGENT_GODOT_WINDOW=1 godot --windowed --resolution 1440x900 --script tests/river_shoals_capture.gd -- /private/tmp
AGENT_GODOT_WINDOW=1 godot --windowed --resolution 1280x720 --script tests/river_shoals_capture.gd -- /private/tmp movie shallows_live riverside basin
AGENT_GODOT_WINDOW=1 godot --windowed --resolution 1440x900 --script tests/mountain_traffic_capture.gd -- /private/tmp
AGENT_GODOT_WINDOW=1 godot --windowed --resolution 1440x900 --script tests/expanded_game_capture.gd -- /private/tmp
AGENT_GODOT_WINDOW=1 godot --windowed --resolution 1120x680 --script tests/expanded_landscape_capture.gd -- /private/tmp
```
