class_name WorldState
extends RefCounted
const Manufacturing=preload("res://scripts/manufacturing_bays.gd")
const TurbineBays=preload("res://scripts/gas_turbine_bays.gd")
const MapGenerator = preload("res://scripts/map_generator.gd")
const Research = preload("res://scripts/research.gd")
const BridgeLayout = preload("res://scripts/bridge_layout.gd")
const Priorities = preload("res://scripts/settler_priorities.gd")
const Keepers = preload("res://scripts/store_keepers.gd")
const Orders=preload("res://scripts/job_reservations.gd")
const Movement = preload("res://scripts/settler_movement.gd")
const Needs = preload("res://scripts/settler_needs.gd")
const Water = preload("res://scripts/water_access.gd")
const Access = preload("res://scripts/site_access.gd")
const Frontier=preload("res://scripts/frontier.gd")
const Field=preload("res://scripts/field_expeditions.gd")
const Carts=preload("res://scripts/cart_logistics.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Industry=preload("res://scripts/industrial_modules.gd")
var industry:=Industry.new()
const Combat=preload("res://scripts/combat_system.gd")
const Construction=preload("res://scripts/construction.gd")
const Restoration=preload("res://scripts/restoration.gd")
const StartingSupplies=preload("res://scripts/starting_supplies.gd")
var cache_seed: int=0
var combat:=Combat.new()
var support=preload("res://scripts/settlement_support.gd").new()
func movement_people() -> Array[SettlerData]:
	var people: Array[SettlerData]=settlers.duplicate()
	people.append_array(combat.enemies)
	return people
const GoodsAccounting=preload("res://scripts/goods_accounting.gd")
var goods_history: Array=[]
var goods_totals: Dictionary={}
var frontier:=Frontier.new()
var river_banks: Array[Vector2i]=[]
var research := Research.new()
## Pure simulation model: no camera, meshes or Control nodes.

# Optional benchmark observer. Phase boundaries never drive game decisions.
var _profile:RefCounted
const Decisions=preload("res://scripts/native_dispatch.gd")
const NativeWorld=preload("res://scripts/native_world.gd")
var _core:RefCounted

func native_world() -> RefCounted:
	if not NativeWorld.available():
		_core=null
		return null
	if _core==null: _core=NativeWorld.new()
	_core.audit=_profile
	return _core

const Production=preload("res://scripts/production_orders.gd")
var production_state:Dictionary={}
var _schedule:=preload("res://scripts/production_schedule.gd").new()
var _lookup:=preload("res://scripts/world_lookup.gd").new()
var settlers: Array[SettlerData] = []
var buildings: Array[BuildingData] = []
var resources: Array[Dictionary] = []
var cells: Dictionary = {}
var caches: Array = []
var events: Array = []
var ground_goods: Array[Dictionary] = []
const Rivers=preload("res://scripts/water/active_rivers.gd")
var _rivers:Rivers
var water_tiles: Dictionary = {}
## Water surface height (m) of water tiles that are not at the floodplain level. A stand-in
## for simulated levels; regenerated with the map, like water_tiles.
var water_surface: Dictionary = {}
const FLOODPLAIN_WATER_LEVEL := -0.12
## Buildings flatten their footprint and access ring when the ground there varies by at
## most this much; rougher ground has to be flattened first.
const FLATTEN_LIMIT := 1.0
## Increases whenever buildings reshape the ground, so views know to redraw it.
var terrain_revision: int = 0
## Foot traffic: how much settlers have walked each half-metre square of the map, 0-255
## (a pass across a square adds about four). Worn ground loses its grass and shows bare
## earth (terrain_layer.gd update_wear); it grows back about 7% a day.
const TRAFFIC_ORIGIN:=Vector2(-260.0,-150.0)
const TRAFFIC_CELLS:=Vector2i(1020,1340)
const TRAFFIC_CELL:=0.5
const TRAFFIC_RECOVERY:=0.93
var foot_traffic:=PackedByteArray()
## Squares with any wear, so the daily recovery visits only them.
var worn_cells:=PackedInt32Array()
## Wear each square took this hour: a square gains at most HOURLY_WEAR an hour, so a crowd
## waiting at a door cannot wear a disc of bare earth in an afternoon.
const HOURLY_WEAR:=12
var hour_wear:=PackedByteArray()
var hour_cells:=PackedInt32Array()
## Each walker's current trip length (m), set when a route is planned and not saved.
## Trips shorter than SHORT_TRIP (shuffling about a door or a queue) wear nothing.
const SHORT_TRIP:=3.0
var trip_lengths:={}
## Bumped at most once a game hour when traffic changed, so the view redraws worn ground.
var foot_traffic_revision:int=0
var foot_traffic_changed:=false
var foot_traffic_hour:int=-1
var foot_traffic_day:int=-1
## Fixed bridges from the map (the concrete bridge over the western gorge): rect (tiles),
## deck (walking height, m), kind and condition. Regenerated with the map.
var fixed_bridges: Array = []
var stock: Dictionary = {"wood": 12, "coal": 6, "scrap": 10, "glass": 0, "clay": 8, "berries": 50, "mushrooms": 0, "fish": 0, "hides": 0, "brick": 0, "moving_parts": 0, "water": 20, "hot_water": 0}
const Elevation=preload("res://scripts/terrain_elevation.gd")
const NorthSwamp=preload("res://scripts/north_swamp.gd")
const TerrainNavigation=preload("res://scripts/terrain_navigation.gd")
var terrain_heights: Dictionary={}
const Skills=preload("res://scripts/skill_progression.gd")
var practice_jobs: Dictionary={}
var _driver_metres: Dictionary={}
var navigation: TerrainNavigation = TerrainNavigation.new()
var navigation_revision:=0
const Enclosures=preload("res://scripts/enclosures.gd")
const ConveyorRoute=preload("res://scripts/conveyor_route.gd")
## Player-built halls (enclosures.gd): id, kind, name, rect [x, y, w, h], doors, paid.
var enclosures: Array=[]
var enclosure_revision:=0
var movement_index=preload("res://scripts/settler_spatial_index.gd").new()
var movement_index_active:=false
var elapsed: float = 0.0
var tick_remainder: float = 0.0
var pending_seconds: float = 0.0 # Unprocessed fractional time; persisted, never discarded on speed changes.
var next_id: int = 1
var needs_enabled: bool = true
var depot: Vector2i = Vector2i(49, 53)

func _init(initialize_navigation:bool=true,snapshot_query:bool=false) -> void:
	# A detached query gets both the exact frozen stock and its navigation
	# from the captured generation. No default catalogue is needed.
	if snapshot_query: return
	_rivers=Rivers.new()
	for good in Definitions.GOODS:
		if not stock.has(good): stock[good] = 0.0
	for grade in Definitions.GOOD_GRADES:
		if grade.level>1: stock[Inventory.key(grade.good_id,grade.level)]=0.0
	for good in stock: stock[good] = float(stock[good])
	navigation.region = Definitions.valley_region()
	navigation.expanded=true
	navigation.cell_size = Vector2.ONE * Definitions.TILE_SIZE
	navigation.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	navigation.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	navigation.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	if initialize_navigation: navigation.update()

func create_map(seed_value: int=0, fresh: bool=true) -> void:
	_rivers=Rivers.new()
	MapGenerator.populate(self)
	Frontier.District.populate(self)
	if fresh:
		Frontier.Station.site(self)
		Frontier.District.seed_gardens(self)
	rebuild_navigation()
	var names := ["Ada", "Rowan", "Mira", "Jonah", "Iris", "Finn", "Nadia", "Ash", "Leila", "Theo", "Ruth", "Eli", "Freya", "Omar", "Cora", "Leon", "Sana", "Hugo", "Mae", "Ezra"]
	for i in range(20):
		var settler := SettlerData.new()
		settler.id = next_id
		next_id += 1
		settler.display_name = names[i]
		if i==0: settler.skills.mechanical=1
		if i==1: settler.skills.exploration=1
		if i==2: settler.skills.survival=1
		if i==3: settler.skills.medical=1
		settler.position = Definitions.tile_center(Vector2i(47 + i % 5, 48 + i / 5))
		settler.home_cell = depot
		for recipe_id in Definitions.RECIPES:
			if Definitions.RECIPES[recipe_id].remembered:
				settler.remembered_recipes.append(recipe_id)
		settlers.append(settler)
	place_building("bridge_g2", Vector2i(19, 49), 0, true)
	if fresh: Restoration.populate(self)
	combat.ensure_caches(self)
	if fresh:
		cache_seed=seed_value if seed_value!=0 else int(randi())
		StartingSupplies.distribute(self)
		StartingSupplies.seed_caches(self,cache_seed)
		Carts.create_arrival_trucks(self)
	DebugLog.write("INFO", "world_created", {"settlers": settlers.size(), "resources": resources.size(), "seed": 24062026}, elapsed)

func _add_resource(kind: String, tile: Vector2i, amount: int) -> void:
	for r in resources:
		if r.cell == tile:
			return
	var deposit := DataSchema.normalize("deposit", {"id": resources.size(), "good": kind, "cell": [tile.x, tile.y], "quantity": amount})
	deposit.cell = tile
	deposit.regen_rate = Definitions.DEPOSIT_REGEN_PER_DAY.get(kind, 0.0)
	deposit.renewable = deposit.regen_rate > 0
	deposit.capacity = 200.0 if kind=="fish" else 0.0
	if kind=="vegetables": deposit.capacity=amount
	if kind == "fish": deposit.site_type = "pond"
	resources.append(deposit)

func get_cell(tile: Vector2i) -> Dictionary:
	var cell := DataSchema.normalize("cell", cells.get(tile))
	cell.elevation=Elevation.level(terrain_heights,tile)
	cell.position = [tile.x, tile.y]
	cell.terrain = "water" if water_tiles.has(tile) else cell.terrain
	cell.deposits = []
	cell.buildings = []
	cell.ground_goods = []
	for deposit in resources:
		if deposit.cell == tile: cell.deposits.append(deposit.id)
	for building in buildings:
		if Rect2i(building.tile, building.footprint()).has_point(tile): cell.buildings.append(building.id)
	for pile in ground_goods:
		if pile.cell == tile: cell.ground_goods.append(pile.id)
	return cell

func knowledge_domain(id: String) -> Dictionary:
	var domain := DataSchema.normalize("knowledge_domain", Definitions.KNOWLEDGE_DOMAINS.get(id))
	domain.id = id
	domain.aggregate_level = 0.0
	for settler in settlers: domain.aggregate_level += maxf(0, DataSchema.number(settler.skills.get(id)))
	return domain

var bridge_tiles: Dictionary = {}

func rebuild_navigation() -> void:
	if _lookup.sites_ready: _lookup.index_sites(self)
	bridge_tiles.clear()
	navigation_revision+=1
	industry.dirty=true
	retire_deposits()
	Water.rebuild_banks(self)
	navigation.update()
	navigation.configure(terrain_heights)
	var edges:Dictionary=Enclosures.wall_edges(self)
	Frontier.District.Streets.add_medians(edges)
	edges.merge(Frontier.District.fences(Frontier.RUINS))
	navigation.set_walls(edges)
	# update() does not clear points unless dirty; explicitly clear occupied cells.
	navigation.fill_solid_region(navigation.region, false)
	if navigation.expanded:
		navigation.reset_exterior()
	else:
		navigation.fill_solid_region(Definitions.NORTHWEST_GAP,true)
		navigation.fill_solid_region(Definitions.SOUTHEAST_GAP,true)
	for crater in Frontier.District.Streets.CRATERS:
		navigation.fill_solid_region(Frontier.District.Streets.global_rect(crater),true)
	navigation.fill_solid_region(Frontier.PATCH_TILES,true)
	Frontier.Station.reserve(navigation,frontier.station)
	Restoration.reserve(navigation,buildings)
	for id in Frontier.RUINS:
		if Frontier.RUINS[id].has("wreck") and id in frontier.recovered_houses: continue
		if id not in frontier.omitted_houses:
			if Frontier.RUINS[id].has("blockade"):
				for tile in Frontier.RUINS[id].blockade.tiles: navigation.set_point_solid(tile)
				continue
			for block in Frontier.ruin_blocks(id,frontier.omitted_houses):
				navigation.fill_solid_region(block, true)
	for tile in water_tiles:
		navigation.set_point_solid(tile, true)
	for bridge in fixed_bridges:
		navigation.fill_solid_region(bridge.rect, false)
	for r in resources:
		if int(r.quantity) > 0:
			navigation.set_point_solid(r.cell, true)
	for building in buildings:
		var open_bridge: bool = BridgeLayout.supports(building.kind) and usable_building(building)
		if BridgeLayout.supports(building.kind):
			building.stats.navigation_open = open_bridge
			if building.hp <= 0: continue # Keep the underlying river blocked.
			if open_bridge:
				var deck := Rect2i(building.tile, building.footprint())
				for x in range(deck.position.x, deck.end.x):
					for z in range(deck.position.y, deck.end.y):
						bridge_tiles[Vector2i(x,z)] = building
		navigation.fill_solid_region(Rect2i(building.tile, building.footprint()), not open_bridge and building.kind not in Definitions.TRAPS and building.hp>0)
		if building.kind in Definitions.HANGARS and not building.under_construction and building.hp>0:
			# Reserve the land for the airfield but only block the hangar itself.
			var a:=building.local_tile(19,0)
			var c:=building.local_tile(30,8)
			navigation.fill_solid_region(Rect2i(building.tile,building.footprint()),false)
			navigation.fill_solid_region(Rect2i(a.min(c),(a-c).abs()+Vector2i.ONE),true)
		if Industry.Loose.has_lane(building.kind) and not building.under_construction and building.hp>0:
			navigation.fill_solid_region(Industry.Loose.lane(building),false)
		if building.kind in Definitions.INDUSTRIAL_FARMS and not building.under_construction:
			navigation.fill_solid_region(Definitions.farm_yard(building),false)
	Enclosures.apply_stands(self)

func walkable(tile: Vector2i) -> bool:
	return navigation.is_in_boundsv(tile) and not navigation.is_point_solid(tile)

func retire_deposits() -> bool:
	var changed:=false
	for r in resources:
		if r.get("exhausted",false) or r.quantity<1:
			if not r.get("exhausted",false): changed=true
			r.exhausted=true
			r.quantity=0.0
			r.depletion_state="depleted"
	return changed

func recipe_progress(b: BuildingData) -> float:
	if b.under_construction: return clampf(b.construction_progress/(Restoration.duration(b) if b.stats.has("yard") else Construction.duration(b.kind)),0,1)
	if b.kind=="digsite":
		var cycle:float=frontier.shift(b)
		var progress:=b.progress/cycle
		if b.stats.get("pooled_dig_progress",false): return clampf(progress,0,1)
		for s in settlers:
			if not assigned_to(s,b.id): continue
			var work: float=s.task_progress if s.need_task.is_empty() else DataSchema.number(s.suspended_task.get("progress"))
			progress+=work/cycle
		return clampf(progress,0,1)
	var recipe:=Definitions.cached_recipe(b.kind,b.current_recipe)
	return clampf(b.progress/recipe.duration,0,1) if recipe.duration>0 else 0.0

func carried_bottles() -> Vector2i:
	var count:=Vector2i.ZERO # Empty, filled personal bottles; distinct from Storage.
	for s in settlers:
		if s.bottle=="bottles": count.x+=1
		elif s.bottle=="bottled_water": count.y+=1
		if s.carried_good=="bottles": count.x+=s.carried_amount
		elif s.carried_good=="bottled_water": count.y+=s.carried_amount
	return count

## Lowest and highest ground under a footprint and its access ring.
func _site_range(rect: Rect2i, shore:bool=false) -> Vector2:
	var lo:=INF
	var hi:=-INF
	for z in range(rect.position.y-1,rect.end.y+1):
		for x in range(rect.position.x-1,rect.end.x+1):
			if shore and water_tiles.has(Vector2i(x,z)): continue
			var height: float=Elevation.level(terrain_heights,Vector2i(x,z))
			lo=minf(lo,height)
			hi=maxf(hi,height)
	return Vector2(lo,hi)

## Levels a new building's footprint and access ring at the median of the ground there,
## on the half-metre lattice, or at `to` when it is one of several laid on one level.
## Water, trees and other buildings' ground keep their height.
func _flatten_site(b: BuildingData, to: float=NAN) -> void:
	if BridgeLayout.supports(b.kind): return
	var rect:=b.shore_bank()
	var heights:=PackedFloat32Array()
	for z in range(rect.position.y-1,rect.end.y+1):
		for x in range(rect.position.x-1,rect.end.x+1):
			if not water_tiles.has(Vector2i(x,z)): heights.append(Elevation.level(terrain_heights,Vector2i(x,z)))
	if heights.is_empty(): return
	heights.sort()
	var pad:=snappedf(heights[heights.size()/2],Elevation.STEP) if is_nan(to) else to
	if is_nan(to) and (b.kind in Definitions.POWER_ATTACHMENTS or b.kind in Definitions.JOB_ATTACHMENTS):
		var core:=get_building(int(b.stats.get("refinery_core",b.stats.get("manufacturing_core",b.stats.get("power_core",-1)))))
		pad=Elevation.level(terrain_heights,core.tile)
	var changed:=false
	for z in range(rect.position.y-1,rect.end.y+1):
		for x in range(rect.position.x-1,rect.end.x+1):
			var tile:=Vector2i(x,z)
			if water_tiles.has(tile) or not navigation.is_in_boundsv(tile) or not Definitions.Extent.usable(tile): continue
			if not rect.has_point(tile) and _keeps_ground(tile,b): continue
			if is_equal_approx(Elevation.level(terrain_heights,tile),pad): continue
			if pad>0.0 or not navigation.region.has_point(tile): terrain_heights[tile]=pad
			else: terrain_heights.erase(tile)
			changed=true
	if changed:
		terrain_revision+=1
		_rivers.bank_edit(self,rect)

## Ring tiles a new building must not reshape: trees and other buildings' ground.
func _keeps_ground(tile: Vector2i, b: BuildingData) -> bool:
	for r in resources:
		if r.cell==tile and int(r.quantity)>0: return true
	for other in buildings:
		if other!=b and Rect2i(other.tile,other.footprint()).has_point(tile): return true
	return false

## Water surface height on a water tile; -1000 on dry land.
func water_level(tile: Vector2i) -> float:
	if not water_tiles.has(tile): return -1000.0
	return float(water_surface.get(tile, FLOODPLAIN_WATER_LEVEL))

func walking_surface_height(position: Vector3) -> float:
	var tile := Definitions.world_tile(position)
	for bridge in fixed_bridges:
		if bridge.rect.has_point(tile): return float(bridge.deck)
	for building in (_lookup.bridges.get(tile,[]) if _lookup.sites_ready else buildings):
		if BridgeLayout.supports(building.kind) and usable_building(building) and Rect2i(building.tile, building.footprint()).has_point(tile): return BridgeLayout.height_at(building,position)
	return Elevation.height_at(terrain_heights,position)

func terrain_edge_allowed(a: Vector2i,b: Vector2i) -> bool:
	return Elevation.edge_allowed(terrain_heights,a,b) and not navigation.crosses_wall(a,b)

func get_building(id: int) -> BuildingData:
	return _lookup.buildings.find(buildings,id)

func get_settler(id: int) -> SettlerData:
	return _lookup.people.find(settlers,id)

func get_cart(id: int) -> Dictionary:
	var cart: Variant=_lookup.carts.find(frontier.carts,id)
	return cart if cart!=null else {}

func workplace_candidates(id: int) -> Array:
	return _lookup.crews.get(id,[]) if _lookup.crews_ready else settlers

func tent_candidates() -> Array[BuildingData]:
	return _lookup.tents if _lookup.sites_ready else buildings

func near_supply(s: SettlerData) -> bool:
	return not _lookup.sites_ready or _lookup.supplies.has(Definitions.world_tile(s.position))

func assigned_to(s: SettlerData, building_id: int) -> bool:
	return s.workplace_id==building_id or int(s.suspended_task.get("workplace",-1))==building_id

func staff_counts(b: BuildingData) -> Vector2i:
	var result:=Vector2i.ZERO
	for s in settlers:
		if assigned_to(s,b.id): result.x+=1
		if s.workplace_id==b.id and s.working: result.y+=1
	return result

func placement_error(kind: String, tile: Vector2i, rotation: int, ignore_id: int = -1, scenario: bool=false) -> String:
	if not Definitions.BUILDING_TYPES.has(kind): return "Unknown building type."
	if kind in Definitions.JOB_ATTACHMENTS:
		if ignore_id>=0: return "Mounted attachments stay with their core."
		if Manufacturing.mount(self,tile,rotation,kind).is_empty():
			if kind==Definitions.POLYMER_HEAT: return "Choose a bay on a completed Polymer Works without Heat Recovery."
			if kind in Definitions.PROCESS_ATTACHMENTS: return "Choose a bay on a completed "+Manufacturing.process_host(kind)+"."
			if kind in Definitions.METAL_ATTACHMENTS: return "Choose the matching bay on a completed Metal Refinery."
			return "Choose an empty bay on a completed Manufacturing Core."
	elif kind in Definitions.POWER_ATTACHMENTS:
		if ignore_id>=0: return "Mounted attachments stay with their gas plant."
		var mount:=TurbineBays.mount(self,tile,rotation)
		if mount.is_empty(): return "Choose an empty bay on a completed Gas Power Plant."
		if kind==Definitions.CONDITIONER and TurbineBays.conditioner(self,get_building(mount.power_core))!=null:
			return "One conditioning block serves the whole plant."
		if kind in [Definitions.HEAT_RECOVERY,Definitions.EXHAUST_TREATMENT] and not TurbineBays.available(TurbineBays.blocks(self,get_building(mount.power_core)),kind):
			return "One exhaust treatment block serves the whole plant." if kind==Definitions.EXHAUST_TREATMENT else "Up to two heat recovery blocks per plant."
	elif not Definitions.BUILDING_TYPES[kind].get("placeable",true): return "This part mounts on a compatible host."
	if ignore_id>=0 and kind in Definitions.JOB_CORES and not Manufacturing.blocks(self,ignore_id).is_empty():
		return "This core has mounted attachments."
	if ignore_id>=0 and kind in Definitions.GAS_POWER_PLANTS and get_building(ignore_id)!=null and not TurbineBays.blocks(self,get_building(ignore_id)).is_empty():
		return "This plant has attached power blocks."
	var unlocked_by: String=Definitions.BUILDING_TYPES[kind].get("research","")
	if not unlocked_by.is_empty() and not research.unlocked(unlocked_by): return "Research required: "+research.TOPICS[unlocked_by].name
	var frontier_error:=frontier.placement_error(self,kind,tile,rotation,ignore_id)
	if not frontier_error.is_empty(): return frontier_error
	var candidate := BuildingData.new()
	candidate.kind = kind
	if kind=="trap" and ignore_id>=0:
		var previous := get_building(ignore_id)
		if previous!=null: candidate.stats.compact_pit=previous.stats.get("compact_pit",false)
	candidate.under_construction=ignore_id<0 and not scenario
	candidate.tile = tile
	candidate.quarter_turns = rotation
	# A bridge's length follows the water it spans.
	if BridgeLayout.supports(kind): BridgeLayout.fit(self, candidate, ignore_id)
	var rect := Rect2i(candidate.tile, candidate.footprint())
	var region_error:=Frontier.Station.placement_error(frontier.station,kind,rect)
	if not region_error.is_empty(): return region_error
	var yard_error:=Restoration.placement_error(rect,buildings)
	if not yard_error.is_empty(): return yard_error
	if ignore_id<0 and not scenario:
		var shortage:=Construction.shortage(self,kind)
		if not shortage.is_empty(): return shortage
	if not navigation.bounds().encloses(rect):
		return "Keep the footprint inside the map."
	if not Definitions.in_valley(rect.position) or not Definitions.in_valley(rect.end-Vector2i.ONE):
		for z in range(rect.position.y-1,rect.end.y+1):
			for x in range(rect.position.x-1,rect.end.x+1):
				var edge_tile:=Vector2i(x,z)
				if Definitions.Extent.trails.has(edge_tile) and not (Definitions.Extent.trails[edge_tile].y&Definitions.Extent.PAD):
					return "Keep the mountain approach clear."
				if Definitions.Extent.sea(edge_tile): return "Keep the site above the high tide line."
				if Definitions.Extent.bank(x*2.0+1.0,z*2.0+1.0)<1.0: return "Keep river crossings clear."
				if not Definitions.Extent.usable(edge_tile) or navigation.apron.has(edge_tile): return "Keep the site clear of mountain slopes and river channels."
	if rect.has_point(depot):
		return "The communal stockpile must remain accessible."
	for bridge in fixed_bridges:
		if rect.intersects(bridge.rect): return "The concrete bridge stands here."
	var shore:=kind in Definitions.LIQUID_VALVES or kind=="marine_g1"
	var bank:=candidate.shore_bank() if shore else rect
	if kind=="marine_g1":
		# Require clear water for the entire 30 m beam, with room either side.
		for x in range(115,120):
			for y in range(12,28):
				if not water_tiles.has(candidate.local_tile(x,y)):
					return "Point the Shipworks launch rails over water. The north bank of the wide western river fits."
	elif kind in Definitions.LIQUID_VALVES:
		var size:Vector2i=Definitions.BUILDINGS[kind].size
		for row in range(4 if kind=="valve_g2" else 3,size.y):
			if not water_tiles.has(candidate.valve_tile(2,row)):
				return "Rotate the outlet toward open water and keep the station on land."
	var hall_error:=Enclosures.building_error(self,kind,rect,candidate)
	if not hall_error.is_empty(): return hall_error
	if not BridgeLayout.supports(kind):
		var site:=_site_range(bank,shore)
		if site.y-site.x>FLATTEN_LIMIT+0.001: return "The ground here varies by more than 1 m. Flatten it first."
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			var cell := Vector2i(x, y)
			if shore and not bank.has_point(cell) and water_tiles.has(cell): continue
			if water_tiles.has(cell) and not BridgeLayout.supports(kind) and kind not in ["water_wheel"]:
				return "Build on dry land."
			if NorthSwamp.boggy(cell): return "Too boggy to build here."
	# The Shipworks footprint spans 4,800 tiles. Check each resource once.
	for r in resources:
		if int(r.quantity)<=0 or not rect.has_point(r.cell): continue
		if shore and not bank.has_point(r.cell) and water_tiles.has(r.cell): continue
		return "Clear resources before building here."
	for b in buildings:
		if b.id != ignore_id:
			if Industry.is_connectable(candidate) and Industry.is_connectable(b):
				if rect.intersects(Rect2i(b.tile,b.footprint())): return "A module occupies this space."
				continue
			if rect.intersects(Rect2i(b.tile, b.footprint())) or (not Definitions.is_field_defence(b.kind) and rect.has_point(b.entrance_tile())):
				return "A building or its entrance occupies this space."
			if not BridgeLayout.supports(b.kind) and not Definitions.is_field_defence(b.kind):
				for access in b.entry_tiles()+b.work_tiles():
					if rect.has_point(access): return "Keep building entry areas and worker slots clear."
	for cart in frontier.carts:
		var p: Vector3=Carts.position(cart)
		if Rect2(Vector2(rect.position)*2,Vector2(rect.size)*2).intersects(Rect2(Vector2(p.x-1,p.z-2.3),Vector2(2,4.6))): return "A vehicle occupies this space."
	for s in settlers:
		if rect.has_point(Definitions.world_tile(s.position)):
			return "A settler is standing in the footprint."
	if Definitions.is_field_defence(kind): return ""
	if kind=="water_wheel":
		var shore_error:=preload("res://scripts/power_network.gd").shore_error(self,candidate)
		if not shore_error.is_empty(): return shore_error
	if kind=="pump" and not Production.Fields.fresh_water(self,candidate):
		if not Production.Fields.near_sea(candidate) and Production.Fields.at_site(candidate).is_empty():
			return "Place the pump within 3 tiles of water or over a brine deposit."
	if Industry.is_connectable(candidate): return Industry.placement_error(self,candidate,ignore_id)
	var entrance := candidate.entrance_tile()
	if BridgeLayout.supports(kind):
		var error := BridgeLayout.placement_error(self, candidate)
		if not error.is_empty(): return error
		if not scenario:
			for stand in candidate.work_tiles():
				if not walkable(stand) or water_tiles.has(stand):
					return "Clear space for two builders on the bank or rotate twice to use the opposite bank."
	if not Definitions.Extent.usable(entrance) or navigation.apron.has(entrance) or water_tiles.has(entrance):
		return "The entrance needs a clear land tile."
	for r in resources:
		if r.cell == entrance and int(r.quantity)>0:
			return "A resource blocks the entrance."
	for b in buildings:
		if b.id != ignore_id and Rect2i(b.tile, b.footprint()).has_point(entrance):
			return "A building blocks the entrance."
	if not BridgeLayout.supports(kind):
		for access in candidate.entry_tiles()+candidate.work_tiles():
			if not Definitions.Extent.usable(access) or navigation.apron.has(access) or water_tiles.has(access): return "Entry areas and worker slots need clear land."
			for resource in resources:
				if resource.cell==access and int(resource.quantity)>0: return "Clear resources from the entry area and worker slots."
			for existing in buildings:
				if existing.id==ignore_id: continue
				if Rect2i(existing.tile,existing.footprint()).has_point(access): return "A building blocks the entry area or worker slots."
				if not BridgeLayout.supports(existing.kind) and access in existing.entry_tiles()+existing.work_tiles(): return "Building access areas must not overlap."
	return ""

func place_building(kind: String, tile: Vector2i, rotation: int, scenario: bool=false) -> BuildingData:
	var error := placement_error(kind, tile, rotation,-1,scenario)
	if not error.is_empty():
		DebugLog.write("WARN", "placement_rejected", {"kind": kind, "tile": str(tile), "reason": error}, elapsed)
		return null
	var b := _set_down(kind,tile,rotation,scenario)
	if b==null: return null
	_flatten_site(b)
	rebuild_navigation()
	_replan_paths()
	DebugLog.write("INFO", "building_placed", b.to_dict(), elapsed)
	return b

## Lays a conveyor along these points (conveyor_route.gd): every section and bend, on one level, or nothing at all.
## Returns the ids in the order goods meet them.
func build_conveyor(kind: String, points: Array, scenario: bool=false) -> Array:
	var error := ConveyorRoute.error(self,kind,points,scenario)
	if not error.is_empty():
		DebugLog.write("WARN", "conveyor_rejected", {"kind": kind, "points": str(points), "reason": error}, elapsed)
		return []
	var route := ConveyorRoute.laid(self,kind,points)
	var level := ConveyorRoute.level(self,points,route)
	var built: Array = []
	for piece in route:
		var b := _set_down(piece.kind,piece.tile,piece.turn,scenario)
		if b!=null: built.append(b)
	for b in built: _flatten_site(b,level)
	rebuild_navigation()
	_replan_paths()
	DebugLog.write("INFO", "conveyor_placed", {"kind": kind, "points": str(points), "sections": built.size()}, elapsed)
	return built.map(func(b): return b.id)

## The way on to `to` from the points fixed so far, as {points, error}.
func conveyor_plan(kind: String, points: Array, to: Vector2i, other: bool=false) -> Dictionary:
	return ConveyorRoute.plan(self,kind,points,to,other)
func conveyor_pieces(kind: String, points: Array) -> Array:
	return ConveyorRoute.laid(self,kind,points)

## Pays for a building already checked by placement_error and stands it on its tiles.
func _set_down(kind: String, tile: Vector2i, rotation: int, scenario: bool) -> BuildingData:
	var b := BuildingData.new()
	if not scenario and not Construction.pay(self,kind,b): return null
	b.id = next_id
	next_id += 1
	b.kind = kind
	if kind=="trap": b.stats.compact_pit=false
	if kind in Definitions.POWER_ATTACHMENTS:
		b.stats.merge(TurbineBays.mount(self,tile,rotation))
	elif kind in Definitions.JOB_ATTACHMENTS:
		b.stats.merge(Manufacturing.mount(self,tile,rotation,kind))
	b.under_construction=not scenario
	b.status="Construction needs 2 builders present · 0/2" if b.under_construction else "Unstaffed"
	b.current_recipe = Definitions.recipe_for(kind).id
	if kind in Definitions.METAL_ATTACHMENTS or kind in Definitions.PROCESS_ATTACHMENTS:
		for order in Definitions.BUILDING_TYPES[kind].allowed_recipes:
			if Manufacturing.matches(Definitions.RECIPES[order],kind) and recipe_unlocked(order):
				b.current_recipe=order
				break
	b.hp = DataSchema.normalize("building_type", Definitions.BUILDING_TYPES[kind]).max_hp
	b.display_name = Definitions.BUILDINGS[kind].name
	b.tile = tile
	b.quarter_turns = rotation
	if kind in Definitions.WELLHEADS or (kind in Production.Fields.PUMPS and not Production.Fields.fresh_water(self,b)):
		b.current_recipe=Production.Fields.default_order(b)
	if BridgeLayout.supports(kind): BridgeLayout.fit(self, b, b.id)
	buildings.append(b)
	if scenario and kind in Skills.Manuals.SHOPS: Skills.Manuals.file_pending(self)
	return b

## Why a hall of this kind cannot enclose these tiles, or "" (enclosures.gd).
func enclosure_error(kind: String, rect: Rect2i, scenario: bool=false) -> String:
	return Enclosures.error(self,kind,rect,-1,scenario)

## Builds a hall round a rectangle of tiles: paid for at once from storage and carried
## loads (scenario: free), standing at once. Returns its id, or -1.
func build_enclosure(kind: String, rect: Rect2i, scenario: bool=false) -> int:
	var error:=enclosure_error(kind,rect,scenario)
	if not error.is_empty():
		DebugLog.write("WARN","enclosure_rejected",{"kind":kind,"rect":str(rect),"reason":error},elapsed)
		return -1
	if not scenario and not Construction.pay_for(self,Enclosures.cost(kind,rect)): return -1
	var hall:={"id":next_id,"kind":kind,"name":str(Enclosures.kit(kind).get("name","Hall")),
		"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"doors":Enclosures.choose_doors(self,rect),"paid":not scenario,"posters":[]}
	next_id+=1
	enclosures.append(hall)
	enclosure_revision+=1
	rebuild_navigation()
	_replan_paths()
	DebugLog.write("INFO","enclosure_built",hall,elapsed)
	return int(hall.id)

## Takes a hall down, returning what it cost to storage.
func remove_enclosure(id: int) -> bool:
	for i in range(enclosures.size()):
		var hall: Dictionary=enclosures[i]
		if int(hall.id)!=id: continue
		if hall.get("paid",false): Construction.refund(self,Enclosures.cost(hall.kind,Enclosures.rect(hall)))
		enclosures.remove_at(i)
		enclosure_revision+=1
		rebuild_navigation()
		_replan_paths()
		DebugLog.write("INFO","enclosure_removed",{"id":id},elapsed)
		return true
	return false

## Why a poster cannot hang on this hall there, or "" (enclosures.gd).
func poster_error(hall_id: int, poster: Dictionary) -> String:
	var hall:=Enclosures.get_hall(self,hall_id)
	if hall.is_empty(): return "That hall is gone."
	return Enclosures.poster_error(self,hall,poster)

## Hangs a poster on a hall: free, and up at once. Returns why it cannot, or "".
func place_poster(hall_id: int, poster: Dictionary) -> String:
	var error:=poster_error(hall_id,poster)
	if not error.is_empty(): return error
	var hall:=Enclosures.get_hall(self,hall_id)
	var entry:={"face":str(poster.face),"side":[int(poster.side[0]),int(poster.side[1])],"at":int(poster.at)}
	if not hall.has("posters"): hall.posters=[]
	hall.posters.append(entry)
	enclosure_revision+=1
	DebugLog.write("INFO","poster_placed",{"hall":hall_id,"poster":entry},elapsed)
	return ""

func remove_poster(hall_id: int, index: int) -> bool:
	var hall:=Enclosures.get_hall(self,hall_id)
	if hall.is_empty() or index<0 or index>=hall.get("posters",[]).size(): return false
	hall.posters.remove_at(index)
	enclosure_revision+=1
	DebugLog.write("INFO","poster_removed",{"hall":hall_id,"index":index},elapsed)
	return true

func relocate_building(b: BuildingData, tile: Vector2i, rotation: int) -> String:
	var error := placement_error(b.kind, tile, rotation, b.id)
	if not error.is_empty():
		return error
	b.tile = tile
	b.quarter_turns = rotation
	if BridgeLayout.supports(b.kind): BridgeLayout.fit(self, b, b.id)
	_flatten_site(b)
	rebuild_navigation()
	_replan_paths()
	for s in settlers:
		if s.workplace_id == b.id or s.resting_building_id == b.id:
			if s.inside_building==b.id: continue
			if s.workplace_id==b.id:
				var slot:=Access.available(self,s,b.work_tiles())
				if slot!=Vector2i(-1,-1):
					s.work_tile=slot
					command_move(s,slot,false)
			else: command_move(s,b.entrance_tile(),false)
	DebugLog.write("INFO", "building_relocated", b.to_dict(), elapsed)
	return ""

func _replan_paths() -> void:
	for s in movement_people():
		if not s.path.is_empty():
			var destination := Definitions.world_tile(s.path[-1])
			s.clear_path()
			if not command_move(s, destination, false):
				if s.cart_id>=0:
					var cart:=get_cart(s.cart_id)
					if not cart.is_empty() and cart.mode=="collect": Carts.cancel_load(self,cart)
				if not s.need_task.is_empty(): Needs.resume(self,s)
				elif s.cart_id<0 and s in settlers: assign(s,"Idle")
				s.activity = "Route blocked"
				DebugLog.write("WARN", "route_blocked", {"settler": s.id, "destination": str(destination)}, elapsed)

func command_move(s: SettlerData, tile: Vector2i, clear_job: bool = true) -> bool:
	if clear_job and s.cart_id>=0: return false
	if s.inside_building>=0 and not Access.exit_tent(self,s): return false
	if not walkable(tile):
		if clear_job: DebugLog.write("WARN", "move_rejected", {"settler": s.id, "tile": str(tile), "reason": "blocked"}, elapsed)
		return false
	var from := Definitions.world_tile(s.position)
	if not walkable(from):
		return false
	var route:=navigation.trip(from,tile,s.position,Movement.access(self,s))
	var points:PackedVector3Array=route[2]
	if points.is_empty():
		if clear_job: DebugLog.write("WARN", "move_rejected", {"settler": s.id, "tile": str(tile), "reason": "unreachable"}, elapsed)
		return false
	if clear_job:
		Orders.cancel(self,s)
		support.cancel(self,s)
		s.changed_data()
		s.combat.target=-1; s.combat.engaged=false
		s.work_tile=Vector2i(-1,-1)
		s.resource_id=-1
		s.hold_seconds=21600
		s.hold_arrived=false
		s.hold_target=tile
		s.need_task=""
		s.suspended_task={}
		s.eating=false
		s.manual_wait = false
		s.loose_target = -1
		s.auto_task = ""
		s.job = "Idle"
		s.workplace_id = -1
		s.resting_building_id = -1
		s.working = false
		s.returning = false
		s.task_progress = 0
		s.preferred_resource_id = -1
		DebugLog.write("INFO", "move_command", {"settler": s.id, "from": str(s.position), "tile": str(tile), "speed_m_s": s.walking_speed(), "waypoints": points.size()}, elapsed)
	s.changed_view()
	s.path=points
	var trip:float=route[1]
	if s.driving and not s.pushing:
		Movement.NativeMovement.align_vehicle(self,s)
	trip_lengths[s.id]=trip
	s.activity = "Walking"
	return true

func teleport(s: SettlerData, position: Vector3) -> bool:
	if not Movement.clear_position(self,s,position):
		return false
	Orders.cancel(self,s)
	support.cancel(self,s)
	s.position = Vector3(position.x, 0, position.z)
	s.inside_building=-1
	s.hold_seconds=0
	s.work_tile=Vector2i(-1,-1)
	s.need_task=""
	s.suspended_task={}
	s.eating=false
	s.manual_wait=false
	s.loose_target=-1
	s.auto_task=""
	s.clear_path()
	s.workplace_id = -1
	s.resting_building_id = -1
	s.working = false
	s.job = "Idle"
	s.returning = false
	s.activity = "Resting"
	s.preferred_resource_id = -1
	DebugLog.write("INFO", "settler_teleported", {"settler": s.id, "position": str(s.position)}, elapsed)
	return true

## "Keep" is Work at a store, even for someone with goods in hand, who would otherwise only bring them there.
func assign(s: SettlerData, job: String, workplace_id: int = -1) -> bool:
	var stay:=job=="Keep"
	if stay: job="Work"
	if s.cart_id>=0 and job!="Cart": return false
	if s.inside_building>=0 and not Access.exit_tent(self,s): return false
	apply_research()
	if Definitions.RESOURCE_TYPES.has(job) and not s.can_carry(job): return false
	var b := get_building(workplace_id)
	if not stay and b!=null and s.carried_amount>0 and usable_building(b) and (Definitions.general_store(b.kind) or Industry.Loose.is_store(b.kind) and Industry.Loose.good(b)==s.carried_good or Industry.Pallets.is_store(b.kind) and Industry.Pallets.takes(s.carried_good)):
		if not command_move(s,b.entrance_tile(),false): return false
		Orders.cancel(self,s)
		s.job="Haul"
		s.work_tile=Vector2i(-1,-1)
		s.resource_id=-1
		s.hold_seconds=0
		s.need_task=""
		s.suspended_task={}
		s.eating=false
		s.workplace_id=b.id
		s.resting_building_id=-1
		s.loose_target=-1
		s.manual_wait=false
		s.auto_task=""
		s.working=false
		return true
	if not stay and b!=null and not b.under_construction and Definitions.keeper_slots(b.kind)>0 and s.carried_amount>0 and not Keepers.takes(b,s.carried_good): return false
	if (job == "Rest" or (b != null and (b.kind == "campfire" or Access.sleep_capacity(b)>0))) and (b==null or not b.under_construction):
		return assign_rest(s, b)
	if workplace_id >= 0:
		if b == null or b.worker_capacity() == 0:
			return false
		var count: int = 0
		for person in settlers:
			if person != s and assigned_to(person,workplace_id):
				count += 1
		if count >= b.worker_capacity():
			return false
		var slot:=Access.available(self,s,b.work_tiles())
		if slot==Vector2i(-1,-1) or not command_move(s, slot, false):
			return false
		s.work_tile=slot
	else:
		s.clear_path()
	Orders.cancel(self,s)
	support.cancel(self,s)
	s.changed_data()
	s.combat.target=-1; s.combat.engaged=false
	s.job = job
	s.hold_seconds=0
	if workplace_id<0: s.work_tile=Vector2i(-1,-1)
	s.need_task=""
	s.suspended_task={}
	s.eating=false
	s.manual_wait = false
	s.loose_target = -1
	s.auto_task = ""
	s.workplace_id = workplace_id
	s.resting_building_id = -1
	s.working = false
	s.resource_id = -1
	s.returning = false
	s.task_progress = 0
	s.preferred_resource_id = -1
	DebugLog.write("INFO", "job_assigned", {"settler": s.id, "job": job, "workplace": workplace_id}, elapsed)
	if job in ["scrap","broken_glass"] and not s.basic_tool:
		Needs.interrupt(self,s,"tool")
	elif job not in ["Idle","Rest"] and needs_enabled and s.bottle!="bottled_water" and (stock.bottled_water>=1 or (Water.total_stored(self)>=1 and (stock.bottles>=1 or s.bottle=="bottles"))):
		Needs.interrupt(self,s,"provision")
	return true

func assign_rest(s: SettlerData, building: BuildingData) -> bool:
	if building != null and BridgeLayout.supports(building.kind): return false
	if s.cart_id>=0 or not usable_building(building): return false
	if Access.sleep_capacity(building)>0 and not Access.bed_available(self,building,s): return false
	if not command_move(s, building.entrance_tile(), false): return false
	Orders.cancel(self,s)
	support.cancel(self,s)
	s.job = "Rest"
	s.hold_seconds=0
	s.work_tile=Vector2i(-1,-1)
	s.need_task=""
	s.suspended_task={}
	s.eating=false
	s.manual_wait = false
	s.loose_target = -1
	s.auto_task = ""
	s.resting_building_id = building.id
	s.workplace_id = -1
	s.working = false
	s.resource_id = -1
	s.preferred_resource_id = -1
	s.task_progress = 0
	if Access.sleep_capacity(building)>0: Needs.interrupt(self,s,"sleep",building)
	return true

func usable_building(building: BuildingData) -> bool:
	return building != null and not building.under_construction and building.enabled and building.condition > 0 and building.hp > 0

# Waiting for inputs at a stand still counts as being on site. Walking
# to work, leaving for a service or boarding a vehicle immediately restores
# normal avoidance. An assignment alone never removes a street obstacle.
func stationed_at_work(s:SettlerData) -> bool:
	if s.job!="Work" or s.workplace_id<0 or s.driving or not s.path.is_empty(): return false
	if not s.need_task.is_empty() or s.combat.engaged or s.inside_building>=0: return false
	var b:=get_building(s.workplace_id)
	if at_building(s,b): return true
	# Construction sites accept builders before a building becomes usable.
	return b!=null and b.under_construction and b.enabled and b.condition>0 and b.hp>0 \
		and s.work_tile in b.work_tiles() and s.position.distance_to(Definitions.tile_center(s.work_tile))<1.2

func at_building(s: SettlerData, building: BuildingData) -> bool:
	if not usable_building(building): return false
	if s.inside_building==building.id: return true
	if not s.path.is_empty(): return false
	if s.job!="Work": return _at_tile(s.position,building.entry_tiles())
	# Exclude footprints derived from mutable stats. For an ordinary
	# building the scalar revision, wall mask and worker capacity determine
	# its available stands. A new assignment still tests the actual position.
	if building.kind=="trap" or BridgeLayout.supports(building.kind):
		return _at_tile(s.position,building.work_tiles())
	var owner:=building.get_instance_id()
	var capacity:=building.worker_capacity()
	if owner!=s._crew_stand_owner or building._snapshot_revision!=s._crew_stand_revision \
			or s.position!=s._crew_stand_position or building.walled_out!=s._crew_stand_walls or capacity!=s._crew_stand_capacity:
		s._crew_stand_owner=owner
		s._crew_stand_revision=building._snapshot_revision
		s._crew_stand_position=s.position
		s._crew_stand_walls=building.walled_out.duplicate()
		s._crew_stand_capacity=capacity
		s._crew_at_stand=_at_tile(s.position,building.work_tiles())
	return s._crew_at_stand

static func _at_tile(point:Vector3,tiles:Array[Vector2i]) -> bool:
	for tile in tiles:
		if point.distance_to(Definitions.tile_center(tile))<1.2: return true
	return false

func is_warm(s: SettlerData) -> bool:
	var indoor_id := s.workplace_id if s.job == "Work" else (s.resting_building_id if s.job == "Rest" or s.need_task=="sleep" else -1)
	var indoor := get_building(indoor_id)
	if indoor != null and indoor.kind != "campfire" and at_building(s, indoor): return true
	var candidates: Array=_lookup.fires.get(_lookup.fire_cell(s.position),[]) if _lookup.sites_ready else buildings
	for building: BuildingData in candidates:
		if building.kind == "campfire" and usable_building(building):
			var offset := s.position - building.world_position()
			if Vector2(offset.x, offset.z).length() <= Definitions.CAMPFIRE_RADIUS: return true
	return false

func _find_rest(s: SettlerData) -> void:
	var options: Array[BuildingData] = []
	for building in buildings:
		if building.kind in ["tent", "campfire"] and usable_building(building): options.append(building)
	options.sort_custom(func(a: BuildingData, b: BuildingData) -> bool: return s.position.distance_squared_to(a.world_position()) < s.position.distance_squared_to(b.world_position()))
	for building in options:
		if assign_rest(s, building): return

func day_index() -> int:
	return floori((elapsed + 0.0000001) / Definitions.DAY_SECONDS)

func hour_of_day() -> float:
	return maxf(0, elapsed - day_index() * Definitions.DAY_SECONDS) / Definitions.SECONDS_PER_HOUR

func advance_real_seconds(delta: float, speed: float) -> void:
	advance(maxf(0, delta) * clampf(speed, 0, Definitions.MAX_SPEED) * Definitions.GAME_SECONDS_PER_REAL_SECOND)

func apply_research() -> void:
	var goods := research.goods()
	for person in settlers:
		if person.recovery_goods!=goods: person.recovery_goods=goods.duplicate()

func can_recover(good: String) -> bool:
	return SettlerData.new().can_carry(good) or good in research.goods()

func food_total() -> float:
	var total := 0.0
	for token in stock:
		if stock[token]>0 and "food" in Definitions.GOODS.get(Inventory.good(token),{}).get("tags",[]):
			total+=stock[token]
	return total

func set_recipe(building: BuildingData, recipe_id: String) -> bool:
	var recipe := Definitions.recipe_for(building.kind, recipe_id)
	if not recipe_unlocked(recipe_id): return false
	if recipe.placeholder: return false
	if not DataSchema.dictionary(building.stats.get("industrial_batch")).is_empty(): return false
	if building.current_recipe != recipe_id:
		building.current_recipe = recipe_id
		building.progress = 0.0
		building.operation_batch = -1
		building.operation_working = false
		for s in settlers:
			if assigned_to(s,building.id):
				s.task_progress=0
				if not s.suspended_task.is_empty():
					s.changed_data()
					s.suspended_task.progress=0
	return true

func recipe_unlocked(id: String) -> bool:
	var gate: String=Definitions.RECIPES.get(id,{}).get("research","")
	if not gate.is_empty() and not research.unlocked(gate): return false
	if id=="inspect_engine": return frontier.ruin_recovered and research.progress("engines_inspected")==0
	if id=="build_cart": return research.unlocked("motorised_cart")
	if id == "smelt_scrap": return research.unlocked("scrap_smelting")
	return true

func _begin_tick() -> void:
	if not frontier.expeditions.is_empty(): Field.begin(self)
	# Both movement backends maintain the odometer. Capture before movement
	# so arrivals also earn the fraction of the minute spent driving.
	_driver_metres.clear()
	for cart in frontier.carts:
		if cart.driver>=0: _driver_metres[cart.id]=cart.get("distance_driven",0.0)
	if _profile!=null: _profile.mark(&"deposit_retirement")
	if retire_deposits(): rebuild_navigation()
	if _profile!=null: _profile.mark(&"research")
	apply_research()
	if _profile!=null: _profile.mark(&"discovery")
	if _core!=null: _core.discover(self)
	else: Access.discover(self)
	if _profile!=null: _profile.mark(&"bridge_check")
	for bridge in buildings:
		if BridgeLayout.supports(bridge.kind) and bridge.stats.get("navigation_open") != usable_building(bridge):
			rebuild_navigation()
			_replan_paths()
			break
	if _profile!=null: _profile.mark(&"dispatch")
	_lookup.begin_services()
	var day := day_index()
	var night:=hour_of_day()>=22.0 or hour_of_day()<6.0
	var start := (day * 7) % maxi(1, settlers.size())
	var decisions:=PackedInt32Array()
	if _core!=null:
		_core.prepare_water(self,start)
		decisions=Decisions.plan(self,Decisions.Phase.DISPATCH,night and int(elapsed)%Definitions.JOB_INTERVAL==0)
		_core.prepare_sleep(self,start,decisions)
	var probe:RefCounted=_profile.get("stall") if _profile!=null else null
	# Keep the daily rotation and the live stock check. Most ordinary
	# minutes only ask to clear fear and possibly fill a bottle.
	const CLEAR=Decisions.Effect.CLEAR
	const PROVISION=CLEAR|Decisions.Effect.PROVISION
	var count:=settlers.size()
	for i in count:
		var slot:=start+i
		if slot>=count: slot-=count
		var s:=settlers[slot]
		if _core!=null:
			var op:=decisions[slot]
			if probe!=null: probe.begin_service(op)
			if op==CLEAR or op==PROVISION:
				if s.fear!=0: s.fear=0
				if op==PROVISION and near_supply(s) and Needs.can_provision(self,s) and Needs.at_supply(self,s):
					Needs.equip_water(self,s)
			elif op!=0: Decisions.apply_service(self,s,op)
			if probe!=null: probe.end_service(s)
		else: Needs.dispatch(self,s,night)
		if not needs_enabled: continue
		if s.needs_day != day:
			s.changed_data()
			s.health_components.warmth = 1.0 if s.needs_day >= 0 and s.warmth_seconds >= Definitions.DAY_SECONDS * 0.5 - 0.000001 else 0.0
			s.warmth_seconds = 0
			s.needs_day = day
	_lookup.assigning=false
	if _core!=null: _core.finish_services(self)
	if int(elapsed)%Definitions.JOB_INTERVAL!=0: return
	if _profile!=null: _profile.mark(&"priorities")
	var reservations:=Priorities.Reservations.new()
	_lookup.choosing_jobs=true
	if _core!=null:
		decisions=Decisions.plan(self,Decisions.Phase.PRIORITY)
		reservations.remaining=decisions
	for i in settlers.size():
		var s:=settlers[i]
		reservations.mark(s,-1)
		if _core!=null: Decisions.apply_priority(self,s,decisions[i],reservations)
		else: Priorities.update(self,s,reservations)
		reservations.mark(s,1)
	if reservations.staged: navigation.finish_batch()
	_lookup.finish_jobs()

func assign_pickup(s: SettlerData, id: int, manual: bool = true) -> bool:
	apply_research()
	if id<0 or id>=ground_goods.size(): return false
	var pile := ground_goods[id]
	if s.cart_id>=0:
		return Carts.assign_load(self,s,id,manual)
	if pile.quantity<1 or pickup_capacity(s,pile)<=0: return false
	if s.carried_amount>0 and (s.carried_good!=pile.good or s.carried_grade!=int(pile.get("grade",1)) or s.carried_amount>=pickup_capacity(s,pile)): return false
	var units:=mini(Orders.available_pile(self,id,s),pickup_capacity(s,pile)-s.carried_amount)
	var target:Dictionary={}
	if not manual:
		target=Carts.delivery_target(self,s,pile.good)
		if target.is_empty():
			if _delivery_target(s).get("mode")!="storage": return false
		else: units=mini(units,Orders.room(self,get_cart(target.cart),pile.good,s))
	if units<=0 or not command_move(s,pile.cell,false): return false
	Orders.cancel(self,s)
	if not target.is_empty(): Orders.reserve(self,s,get_cart(target.cart),pile.good,units)
	s.resource_id=-1
	s.preferred_resource_id=-1
	s.pickup_units=units
	support.cancel(self,s)
	s.job="Pickup"
	s.workplace_id=-1
	s.resting_building_id=-1
	s.working=false
	s.task_progress=0
	s.loose_target=id
	s.need_task=""
	s.suspended_task={}
	s.eating=false
	s.manual_wait=manual
	s.hold_seconds=0
	s.work_tile=Vector2i(-1,-1)
	s.auto_task="" if manual else "haul"
	return true

func sync_pile(pile:Dictionary) -> void:
	for cache in caches:
		if DataSchema.vector2i_value(cache.location)==pile.cell:
			for entry in cache.contents:
				if entry.good==pile.good: entry.qty=pile.quantity

func _loose_tick(s: SettlerData) -> void:
	if not s.path.is_empty(): return
	if s.job=="Pickup":
		if s.loose_target>=0 and s.loose_target<ground_goods.size():
			var pile := ground_goods[s.loose_target]
			if s.position.distance_to(Definitions.tile_center(pile.cell))>1.2:
				if command_move(s,pile.cell,false): return
			else:
				var amount := mini(int(pile.quantity),pickup_capacity(s,pile)-s.carried_amount)
				if s.pickup_units>0: amount=mini(amount,s.pickup_units)
				else: amount=mini(amount,Orders.available_pile(self,s.loose_target,s))
				if amount>0:
					s.carried_good=pile.good
					s.carried_grade=int(pile.get("grade",1))
					s.cheat_cargo=s.cheat_cargo or pile.get("cheat_spawned")==true
					s.carried_amount+=amount
					pile.quantity-=amount
					sync_pile(pile)
		s.loose_target=-1
		s.pickup_units=0
		if s.carried_amount<=0:
			Orders.release_delivery(s)
			s.job="Idle"
			s.auto_task=""
			return
		s.job="Idle" if s.manual_wait else "Haul"
		s.activity="Waiting for instructions" if s.manual_wait else "Taking goods to storage"
	if s.job=="Haul":
		var target := _delivery_target(s,true)
		var ordered_store := get_building(s.workplace_id)
		if usable_building(ordered_store) and (Definitions.general_store(ordered_store.kind) or Industry.Loose.is_store(ordered_store.kind) or Industry.Pallets.is_store(ordered_store.kind)): target={"mode":"storage","tile":ordered_store.entrance_tile(),"building":ordered_store.id}
		if target.get("mode") not in ["storage","cart"]:
			s.job="Idle"
			s.workplace_id=-1
			s.auto_task=""
			return
		if s.position.distance_to(Definitions.tile_center(target.tile))<1.2:
			if target.mode=="cart":
				Carts.deposit(self,s,target)
				if s.carried_amount==0:
					s.job="Idle"
					s.auto_task=""
				return
			Inventory.add(stock,s.carried_good,s.carried_amount,s.carried_grade)
			if s.carried_good=="water":
				var store:=get_building(int(target.building))
				store.inventory_buffers.water=Water.stored(store)+s.carried_amount
			_empty_hands(s)
			s.job="Idle"
			s.workplace_id=-1
			s.auto_task=""
		elif not command_move(s,target.tile,false):
			Orders.release_delivery(s)
			s.job="Idle"
			s.workplace_id=-1
			s.auto_task=""

func assign_resource(s: SettlerData, id: int) -> bool:
	apply_research()
	if id < 0 or id >= resources.size() or int(resources[id].quantity) <= 0:
		return false
	var r: Dictionary = resources[id]
	var count:=0
	for person in settlers:
		if person!=s and (person.preferred_resource_id==id or person.resource_id==id or int(person.suspended_task.get("preferred",-1))==id): count+=1
	if count>=6: return false
	if not s.can_carry(r.good): return false
	var units:=mini(s.carry_capacity(r.good,int(r.get("grade",1))),Orders.available_deposit(self,id,s))
	if units<=0: return false
	var slot:=Access.available(self,s,Access.resource_tiles(r.cell))
	if slot==Vector2i(-1,-1) or not assign(s,r.good): return false
	s.preferred_resource_id=id
	s.resource_id=id
	s.harvest_units=units
	s.work_tile=slot
	if not s.need_task.is_empty():
		s.changed_data()
		s.suspended_task.preferred=id
		s.suspended_task.resource=id
	else: command_move(s,slot,false)
	DebugLog.write("INFO", "resource_assigned", {"settler": s.id, "resource": id, "good": r.good}, elapsed)
	return true

func _delivery_target(s: SettlerData, allow_cart: bool=false) -> Dictionary:
	if allow_cart:
		var cart_target:=Carts.delivery_target(self,s)
		if not cart_target.is_empty(): return cart_target
	var from:=Definitions.world_tile(s.position)
	if not walkable(from): return {}
	var store:=_nearest_delivery_building(s,from,_lookup.stores if _lookup.sites_ready else buildings,"storage")
	if allow_cart: # Someone with goods in hand: a Loose Store set to that good will do, when it is nearer.
		var heap=Industry.Loose.nearest(self,s,from)
		if heap==null: heap=Industry.Pallets.nearest(self,s,from) # No good belongs in both.
		if heap!=null and (store==null or s.position.distance_squared_to(heap.world_position())<s.position.distance_squared_to(store.world_position())): store=heap
	if store!=null: return {"mode":"storage","tile":store.entrance_tile(),"building":store.id}
	var tent:=_nearest_delivery_building(s,from,_lookup.tents if _lookup.sites_ready else buildings,"tent")
	if tent!=null: return {"mode":"drop","tile":tent.entrance_tile(),"building":tent.id}
	return {}

func _nearest_delivery_building(s:SettlerData,from:Vector2i,sites:Array[BuildingData],kind:String) -> BuildingData:
	var closest:BuildingData
	var best:=INF
	var tied:=false
	for b in sites:
		if (b.kind!=kind and not (kind=="storage" and Definitions.general_store(b.kind))) or not usable_building(b): continue
		var distance:=s.position.distance_squared_to(b.world_position())
		if distance<best:
			best=distance
			closest=b
			tied=false
		elif distance==best: tied=true
	if closest==null: return null
	if not tied and navigation.can_reach(from,closest.entrance_tile()): return closest
	# Preserve the original sort input and comparator for ties. Godot does
	# not promise a stable sort, including ties behind an unreachable site.
	var choices:Array[BuildingData]=[]
	for b in sites:
		if b.kind==kind and usable_building(b): choices.append(b)
	choices.sort_custom(func(a:BuildingData,b:BuildingData)->bool:
		return s.position.distance_squared_to(a.world_position())<s.position.distance_squared_to(b.world_position()))
	for b in choices:
		if b==closest and not tied: continue
		if navigation.can_reach(from,b.entrance_tile()): return b
	return null

func pickup_capacity(s: SettlerData,pile: Dictionary) -> int:
	if not Definitions.can_transport(pile.good,"settler"): return 0
	if pile.get("cheat_spawned")==true and Definitions.GOODS.has(pile.good): return Definitions.units_that_fit(pile.good,SettlerData.CARRY_CAPACITY)
	return s.carry_capacity(pile.good,int(pile.get("grade",1)))

func drop_goods(good: String, amount: int, tile: Vector2i, cheat_spawned: bool=false, grade: int=1) -> bool:
	if Definitions.building_only(good): return false
	if amount <= 0 or not Definitions.GOODS.has(good): return false
	if not (cheat_spawned or SettlerData.new().can_carry(good,grade) or good in research.goods() or Orders.vehicle_only(good)): return false
	for pile in ground_goods:
		if pile.good == good and pile.cell == tile and int(pile.get("grade",1))==grade:
			pile.quantity += amount
			pile.cheat_spawned=pile.get("cheat_spawned",false) or cheat_spawned
			return true
	var pile := DataSchema.normalize("ground_good", {"id": ground_goods.size(), "good": good, "cell": [tile.x, tile.y], "quantity": amount,"grade":grade,"cheat_spawned":cheat_spawned})
	pile.cell = tile
	ground_goods.append(pile)
	return true

func _empty_hands(s: SettlerData) -> void:
	Orders.release_delivery(s)
	s.cheat_cargo=false
	s.carried_grade=1
	s.carried_amount = 0
	s.carried_good = "wood"
	s.returning = false
	s.resource_id = -1

func nearby_work_target(point: Vector3, radius: float = 2.0) -> Dictionary:
	point.y=0 # Input ray hits the elevated surface; simulation locations are planar.
	for pile in ground_goods:
		if pile.quantity>0 and point.distance_to(Definitions.tile_center(pile.cell))<1.1:
			return {"kind":"ground_good","id":pile.id}
	var best: Dictionary = {}
	var best_distance: float = radius + 0.001
	var p := Vector2(point.x, point.z)
	for b in buildings:
		var rect := Rect2(Vector2(b.tile) * 2, Vector2(b.footprint()) * 2)
		var closest := p.clamp(rect.position, rect.end)
		var distance := p.distance_to(closest)
		if distance < best_distance:
			best_distance = distance
			best = {"kind": "building", "id": b.id}
	for r in resources:
		if int(r.quantity) <= 0: continue
		var center := Definitions.tile_center(r.cell)
		var rect := Rect2(Vector2(center.x - 1, center.z - 1), Vector2(2, 2))
		var distance := p.distance_to(p.clamp(rect.position, rect.end))
		if distance < best_distance:
			best_distance = distance
			best = {"kind": "resource", "id": r.id}
	return best

func advance(delta: float) -> void:
	# Only complete, fixed steps can mutate authoritative state. Frame-sized tails
	# used to change avoidance, need thresholds and delivery timings at each speed.
	if not is_finite(delta) or delta <= 0: return
	if native_world()!=null:
		_core.drive(self,delta)
		return
	pending_seconds += delta
	while true:
		# Finish an old save's partial minute before returning to the regular grid.
		var cadence: float=Definitions.SIMULATION_STEP if combat.enemies.is_empty() else Definitions.COMBAT_STEP
		var step := minf(cadence, Definitions.TICK - tick_remainder)
		if pending_seconds + 0.0000001 < step: break
		pending_seconds = maxf(0, pending_seconds - step)
		var part:=tick_remainder+step
		_fixed_step(step,elapsed+step,pending_seconds,0.0 if part>=Definitions.TICK-0.000001 else part)

# The clock supplies the new time, but arrivals still observe it only after
# movement and combat. A combat transition can change the very next cadence.
func _fixed_step(step:float,now:float,left:float,part:float) -> bool:
	pending_seconds=left
	if _profile!=null: _profile.mark(&"site_refresh")
	_lookup.refresh_sites(self)
	if tick_remainder < 0.000001: _begin_tick()
	if _profile!=null: _profile.mark(&"combat")
	combat.plan(self)
	if _profile!=null: _profile.mark(&"movement_grid")
	var combine:=_core!=null and needs_enabled and part==0 and tick_remainder==0 and combat.enemies.is_empty() and not settlers.is_empty()
	Movement.advance(self,step,now if combine else -1.0)
	if _profile!=null: _profile.mark(&"needs_and_warmth")
	var vitals:PackedFloat64Array=_core.advance_needs(self,step) if _core!=null else PackedFloat64Array()
	var due:=int(now)%Definitions.NEED_INTERVAL==0
	for i in settlers.size():
		var s:=settlers[i]
		if vitals.is_empty():
			Needs.advance(self,s,step)
		else:
			s.uphill_seconds=0
			s.fear=0
			s.need_drain=vitals[4*i]
			s.awake_drain=vitals[4*i+1]
			s.sleep_progress=vitals[4*i+2]
			s.hold_seconds=vitals[4*i+3]
			if due:
				var offset:=4*settlers.size()+3*i
				s.food_seconds=vitals[offset]
				s.water_seconds=vitals[offset+1]
				s.sleep_seconds=vitals[offset+2]
				s.water_credit=0
				Needs.finish_drain(self,s)
				_core.applied_needs(i,s)
		if s.need_task in support.TASKS: support.service(self,s,step)
		if s.working: s.work_animation_time+=step*s.working_speed
		if needs_enabled and _warm_cached(s):
			s.warmth_seconds += step
			if s.warmth_seconds >= Definitions.DAY_SECONDS * 0.5 - 0.000001 and s.health_components.get("warmth")!=1.0:
				s.changed_data()
				s.health_components.warmth=1.0
	if _profile!=null: _profile.mark(&"combat")
	combat.step(self,step)
	if _profile!=null: _profile.mark(&"clock")
	elapsed=now
	GoodsAccounting.prune(self)
	tick_remainder=part
	if part==0: _tick()
	if _profile!=null: _profile.mark(&"hydraulics")
	_rivers.advance(self,step)
	if _profile!=null: _profile.mark(&"")
	return not combat.enemies.is_empty()

func _warm_cached(s:SettlerData) -> bool:
	if s._crew_heat_layout!=_lookup.warm_revision or s._crew_heat_revision!=s._snapshot_revision \
			or s._crew_heat_position!=s.position or s._crew_heat_still!=s.path.is_empty() or s._crew_heat_world!=get_instance_id():
		s._crew_heat_world=get_instance_id()
		s._crew_heat_layout=_lookup.warm_revision
		s._crew_heat_revision=s._snapshot_revision
		s._crew_heat_position=s.position
		s._crew_heat_still=s.path.is_empty()
		s._heated=is_warm(s)
	return s._heated

func _encode_foot_traffic() -> Variant:
	if worn_cells.is_empty(): return null
	return {"cells":[TRAFFIC_CELLS.x,TRAFFIC_CELLS.y],"zstd":Marshalls.raw_to_base64(foot_traffic.compress(FileAccess.COMPRESSION_ZSTD))}

func _decode_foot_traffic(saved:Variant) -> void:
	foot_traffic=PackedByteArray()
	worn_cells=PackedInt32Array()
	if not saved is Dictionary: return
	var size:=DataSchema.array(saved.get("cells"))
	if size.size()!=2: return
	var cells := Vector2i(int(size[0]),int(size[1]))
	if cells not in [TRAFFIC_CELLS,Vector2i(1020,700),Vector2i(700,500)]: return
	var raw:=Marshalls.base64_to_raw(str(saved.get("zstd",""))).decompress(cells.x*cells.y,FileAccess.COMPRESSION_ZSTD)
	if raw.size()!=cells.x*cells.y: return
	# The first expansion moved the origin. The southwest extension only adds rows.
	var shift := Vector2i(320,200) if cells.x==700 else Vector2i.ZERO
	foot_traffic.resize(TRAFFIC_CELLS.x*TRAFFIC_CELLS.y)
	for i in range(raw.size()):
		if raw[i]==0: continue
		var index := (i/cells.x+shift.y)*TRAFFIC_CELLS.x+i%cells.x+shift.x
		foot_traffic[index]=raw[i]
		worn_cells.append(index)
	foot_traffic_revision+=1

## A settler walked from one point to another: wear the squares along the way.
func tread(person:SettlerData,from:Vector3,to:Vector3) -> void:
	if combat.enemies.has(person) or float(trip_lengths.get(person.id,INF))<SHORT_TRIP: return
	if foot_traffic.is_empty(): foot_traffic.resize(TRAFFIC_CELLS.x*TRAFFIC_CELLS.y)
	var steps:=maxi(1,ceili(from.distance_to(to)/(TRAFFIC_CELL*0.5)))
	var last:=-1
	# Footfalls stray up to about 0.35 m either side of the route, differently for each
	# settler, so a much-used way wears into a soft path rather than a line.
	var across:=Vector3(from.z-to.z,0.0,to.x-from.x).normalized()
	for k in range(1,steps+1):
		var p:=from.lerp(to,float(k)/steps)
		var roll:=float(hash(Vector3i(floori(p.x*4.0),floori(p.z*4.0),person.id))%1024)/1023.0
		p+=across*(roll-0.5)*0.7
		var c:=Vector2i(((Vector2(p.x,p.z)-TRAFFIC_ORIGIN)/TRAFFIC_CELL).floor())
		if c.x<0 or c.y<0 or c.x>=TRAFFIC_CELLS.x or c.y>=TRAFFIC_CELLS.y: continue
		var i:=c.y*TRAFFIC_CELLS.x+c.x
		if i==last: continue
		last=i
		if hour_wear.is_empty(): hour_wear.resize(TRAFFIC_CELLS.x*TRAFFIC_CELLS.y)
		var this_hour:=hour_wear[i]
		if this_hour>=HOURLY_WEAR: continue
		if this_hour==0: hour_cells.append(i)
		hour_wear[i]=this_hour+1
		var worn:=foot_traffic[i]
		if worn==0: worn_cells.append(i)
		if worn<255: foot_traffic[i]=worn+1
		foot_traffic_changed=true

## Once a game hour publish changed traffic; once a day let worn grass grow back a little.
func _update_foot_traffic() -> void:
	var hour:=floori(elapsed/Definitions.SECONDS_PER_HOUR)
	if hour!=foot_traffic_hour:
		for i in hour_cells: hour_wear[i]=0
		hour_cells=PackedInt32Array()
	if foot_traffic_changed and hour!=foot_traffic_hour:
		foot_traffic_changed=false
		foot_traffic_revision+=1
	foot_traffic_hour=hour
	var today:=day_index()
	if today==foot_traffic_day: return
	foot_traffic_day=today
	if worn_cells.is_empty(): return
	var kept:=PackedInt32Array()
	for i in worn_cells:
		var worn:=int(foot_traffic[i]*TRAFFIC_RECOVERY)
		foot_traffic[i]=worn
		if worn>0: kept.append(i)
	worn_cells=kept
	foot_traffic_changed=true

func _reference_arrivals() -> void:
	for s in settlers:
		s.working = false
		if s.combat.engaged: continue
		if not s.need_task.is_empty():
			Needs.service(self,s)
			continue
		while not s.work_history.is_empty() and float(s.work_history[0][1]) < elapsed - 7 * Definitions.DAY_SECONDS:
			s.work_history.pop_front()
			s.changed_history()
		if s.eating: continue
		if s.job in ["Pickup","Haul"]:
			_loose_tick(s)
			continue
		if s.job not in ["Idle", "Rest"]:
			s.record_work(elapsed - Definitions.TICK, elapsed)
		if s.job in [Frontier.Station.REPAIR,Frontier.Station.DELIVERY] or s.job in Restoration.JOBS: continue
		if s.workplace_id < 0:
			_gather_tick(s)
		elif s.path.is_empty():
			s.activity = "Resting at workplace"

func _tick() -> void:
	if _profile!=null: _profile.mark(&"frontier_and_wear")
	_update_foot_traffic()
	_lookup.begin_services()
	practice_jobs.clear()
	if not frontier.expeditions.is_empty(): Field.tick(self)
	frontier.tick(self)
	if _profile!=null: _profile.mark(&"arrivals_and_work")
	if _core!=null: Decisions.arrivals(self)
	else: _reference_arrivals()
	_lookup.assigning=false
	Frontier.Station.tick(self,Definitions.TICK)
	Restoration.tick(self)
	if _profile!=null: _profile.mark(&"production")
	var detail:RefCounted=_profile.get("detail") if _profile!=null else null
	if detail!=null: detail.production(&"crews_and_catalogue")
	if _core!=null:
		_core.index_crews(self)
		_core.factory.begin(self)
	else:
		_lookup.index_crews(settlers)
		_schedule.begin(stock)
	if detail!=null: detail.production(&"prepare_sites")
	for b in buildings:
		b.operation_working=false
		b._view_before_progress=b.progress
		b._view_before_batches=b.batches
		b._view_before_status=b.status
	var ordered:=prioritized_buildings()
	industry.reservations=Production.Lines.plan(self,ordered)
	if detail!=null:
		detail.visits+=ordered.size()
		detail.production(&"site_checks_and_special_cases")
	if _core!=null:
		_core.factory.visit_all(self,ordered)
	else:
		for b in ordered: _production_tick(b)
		_schedule.finish()
	industry.reservations=null
	if detail!=null: detail.production(&"status_changes")
	for b:BuildingData in ordered:
		if b.operation_working and b.kind in Definitions.JOB_ATTACHMENTS:
			var factory=Manufacturing.Dispatch.owner(self,b)
			if factory!=null and (factory.kind==Manufacturing.Dispatch.CORE or b.kind=="steelmaking" or b.kind in Definitions.PROCESS_ATTACHMENTS):
				factory.operation_working=true
		if b.kind==Definitions.POLYMER_HEAT and not b.under_construction:
			var host=Manufacturing.Dispatch.owner(self,b)
			b.status="Recovering heat · −25% heat and power" if b.operation_working else ("Standby" if host!=null and Production.Energy.recovery(self,host)==b else "Unavailable")
		var previous_status:=b._view_before_status
		if b.status!=previous_status:
			DebugLog.write("INFO","building_status",{"building":b.id,"previous":previous_status,"status":b.status},elapsed)
	if detail!=null: detail.production(&"")
	if _profile!=null: _profile.mark(&"industry_and_poses")
	industry.tick(self)
	Keepers.tick(self)
	for b in buildings:
		var progressed:=b.progress!=b._view_before_progress or b.batches!=b._view_before_batches
		b.stats.phase_state="active" if progressed or (b.operation_working and (b.kind in Definitions.CORE_JOB_SITES or b.kind==Definitions.POLYMER_HEAT or b.kind in Definitions.PROCESS_EQUIPMENT or b.stats.has("process_owner"))) or b.stats.get("power_running")==true else ("blocked" if b.progress>0 or not b.stats.get("industrial_batch",{}).is_empty() else "idle")
	if _profile!=null: _profile.mark(&"combat")
	combat.watch_tick(self,Definitions.TICK)
	_lookup.crews_ready=false
	if _profile!=null: _profile.mark(&"skills")
	for cart in frontier.carts:
		if cart.driver<0 or not _driver_metres.has(cart.id): continue
		var distance:float=cart.get("distance_driven",0.0)-_driver_metres[cart.id]
		if distance<=0: continue
		var driver:=get_settler(int(cart.driver))
		if driver!=null and driver.driving:
			Skills.record(self,driver,"logistics",minf(Definitions.TICK,distance/driver.walking_speed()))
	if _core!=null and not practice_jobs.is_empty(): _core.practice(self,Skills)
	else: Skills.finish_tick(self)
	if int(elapsed)%int(Definitions.DAY_SECONDS)==0: Skills.midnight(self)
	if _profile!=null: _profile.mark(&"hourly")
	if int(elapsed)%int(Definitions.SECONDS_PER_HOUR)==0:
		for deposit in resources:
			if deposit.renewable and not deposit.get("exhausted",false):
				deposit.quantity+=deposit.regen_rate/24.0
				if deposit.capacity>0: deposit.quantity=minf(deposit.quantity,deposit.capacity)
				deposit.depletion_state="available" if deposit.quantity>=1.0 else "depleted"
		if needs_enabled: _needs_tick()
	if _profile!=null: _profile.mark(&"vehicles")
	Carts.tick(self)

func prioritized_buildings() -> Array:
	if _lookup.sites_ready and not _lookup.ordered.is_empty(): return _lookup.ordered
	var result: Array=buildings.duplicate()
	result.sort_custom(func(a,b): return a.priority<b.priority if a.priority!=b.priority else a.id<b.id)
	if _lookup.sites_ready:
		result.make_read_only()
		_lookup.ordered=result
	return result

func _gather_tick(s: SettlerData) -> void:
	if Access.hold(self,s): return
	if s.job in ["scrap","broken_glass"] and not s.basic_tool:
		Needs.interrupt(self,s,"tool")
		return
	if not s.path.is_empty():
		return
	if s.job == "Idle":
		s.activity = "Waiting for instructions" if s.manual_wait else ("Staying by the "+s.auto_task if s.auto_task in ["fire","tent"] else "Resting")
		return
	if s.job == "Rest":
		var shelter := get_building(s.resting_building_id)
		if at_building(s,shelter) and Access.sleep_capacity(shelter)>0:
			Needs.interrupt(self,s,"sleep")
			return
		s.activity = "Resting at " + shelter.display_name if at_building(s, shelter) else "Shelter unavailable"
		return
	if not Definitions.RESOURCE_TYPES.has(s.job):
		return
	if not s.can_carry(s.job):
		s.activity = "Cannot carry " + Definitions.GOODS[s.job].name
		return
	if s.carried_amount > 0:
		var target := _delivery_target(s,true)
		if target.is_empty():
			drop_goods(s.carried_good, s.carried_amount, Definitions.world_tile(s.position),s.cheat_cargo,s.carried_grade)
			DebugLog.write("INFO", "goods_dropped", {"settler": s.id, "good": s.carried_good, "amount": s.carried_amount, "reason": "no storage or tent"}, elapsed)
			_empty_hands(s)
		elif s.position.distance_to(Definitions.tile_center(target.tile)) < 1.2:
			if target.mode=="cart":
				Carts.deposit(self,s,target)
				return
			elif target.mode == "storage":
				Inventory.add(stock,s.carried_good,s.carried_amount,s.carried_grade)
				if s.carried_good=="water":
					var store:=get_building(int(target.building))
					store.inventory_buffers.water=Water.stored(store)+s.carried_amount
				DebugLog.write("INFO", "delivery", {"settler": s.id, "good": s.carried_good, "amount": s.carried_amount, "storage": target.building}, elapsed)
			else:
				drop_goods(s.carried_good, s.carried_amount, target.tile,s.cheat_cargo,s.carried_grade)
				DebugLog.write("INFO", "goods_dropped", {"settler": s.id, "good": s.carried_good, "amount": s.carried_amount, "tent": target.building}, elapsed)
			_empty_hands(s)
		else:
			s.activity = "Returning to storage" if target.mode == "storage" else "Returning to tent drop"
			if not command_move(s, target.tile, false):
				drop_goods(s.carried_good, s.carried_amount, Definitions.world_tile(s.position),s.cheat_cargo,s.carried_grade)
				_empty_hands(s)
				s.activity = "Dropped goods: destination unreachable"
			return
	if s.resource_id < 0 or int(resources[s.resource_id].quantity) <= 0 or s.work_tile==Vector2i(-1,-1) or s.position.distance_to(Definitions.tile_center(s.work_tile)) > 1.2:
		var options: Array[Dictionary] = []
		for r in resources:
			if r.good == s.job and int(r.quantity) > 0:
				options.append(r)
		options.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return s.position.distance_squared_to(Definitions.tile_center(a.cell)) < s.position.distance_squared_to(Definitions.tile_center(b.cell)))
		if s.preferred_resource_id >= 0:
			var preferred: Dictionary = resources[s.preferred_resource_id]
			if int(preferred.quantity) > 0 and preferred.good == s.job:
				options.erase(preferred)
				options.push_front(preferred)
			else:
				s.preferred_resource_id = -1
		for r in options:
			var count:=0
			for person in settlers:
				if person!=s and (person.resource_id==int(r.id) or person.preferred_resource_id==int(r.id)): count+=1
			if count>=6: continue
			var units:=mini(s.carry_capacity(r.good,int(r.get("grade",1))),Orders.available_deposit(self,r.id,s))
			if units<=0: continue
			var slot:=Access.available(self,s,Access.resource_tiles(r.cell))
			if slot!=Vector2i(-1,-1) and command_move(s,slot,false):
				s.work_tile=slot
				s.resource_id=int(r.id)
				s.harvest_units=units
				return
		s.activity = "No reachable resource"
		return
	s.activity = "Hunting Wild Game" if s.job=="meat" else "Gathering " + Definitions.GOODS[s.job].name
	s.working = true
	var domain:=Skills.gathering_domain(s.job)
	s.task_progress += Definitions.TICK * Skills.speed(s,domain)
	Skills.record(self,s,domain,Definitions.TICK)
	if s.task_progress >= Definitions.GATHER_CYCLE_SECONDS:
		var r: Dictionary = resources[s.resource_id]
		var amount: int = mini(s.carry_capacity(s.job), Orders.available_deposit(self,s.resource_id,s))
		if s.harvest_units>0: amount=mini(amount,s.harvest_units)
		s.harvest_units=0
		r.quantity = float(r.quantity) - amount
		research.record(s.job, amount)
		GoodsAccounting.record(self,s.job,amount,0,int(r.get("grade",1)))
		# Gathering byproducts stay at the site for hauling. The worker's full
		# hand load and the original resource yield are unchanged.
		if s.job=="meat" and amount>0:
			drop_goods("hides",amount,r.cell)
			record_product("hides",amount)
		elif s.job=="wood" and amount>0 and int(r.quantity)==0:
			# One batch of bark and branches only when the tree is felled.
			drop_goods("forestry_waste",5,r.cell)
			record_product("forestry_waste",5)
		elif s.job=="vegetables" and amount>0:
			# Backyard plots leave trimmings as each group of four is cleared.
			var remaining:=int(r.quantity)
			var trimmings:=ceili((remaining+amount)/4.0)-ceili(remaining/4.0)
			if trimmings>0:
				drop_goods("agricultural_waste",trimmings,r.cell)
				record_product("agricultural_waste",trimmings)
		apply_research()
		r.depletion_state = "depleted" if r.quantity <= 0 else "available"
		s.carried_good = s.job
		s.carried_grade=int(r.get("grade",1))
		s.carried_amount = amount
		s.task_progress = 0
		DebugLog.write("INFO", "resource_gathered", {"settler": s.id, "resource": r.id, "good": s.job, "amount": amount, "remaining": r.quantity}, elapsed)
		if int(r.quantity) == 0:
			r.exhausted=true
			r.quantity=0.0
			rebuild_navigation()

func record_product(good: String, amount: float, grade: int=1) -> void:
	GoodsAccounting.record(self,good,amount,0,grade)
	if good=="tool": research.record("tools_produced",int(amount))
	if good=="glass" and grade==1: research.record("glass_g1_produced",int(amount))
	if good=="iron" and grade==1: research.record("iron_g1_produced",int(amount))
	if good=="steel": research.record("steel_produced",int(amount))

# Only the output event needs the learning curve. Boilers also check whether
# the pending output fits their local buffer before every minute of work.
func _batch_yield(b: BuildingData, recipe: Dictionary, output_multiplier: float) -> float:
	var run_counts:=DataSchema.dictionary(b.stats.get("recipe_runs"))
	var completed:=int(DataSchema.number(run_counts.get(recipe.id)))
	output_multiplier*=DataSchema.efficiency(recipe,completed)
	if recipe.remembered and recipe.learning_runs>0:
		output_multiplier*=lerpf(clampf(recipe.remembered_yield,0,1),1.0,clampf(float(completed)/recipe.learning_runs,0,1))
	return output_multiplier

func _worker_status(recipe:Dictionary) -> String:
	return "Requires Ada" if recipe.id=="inspect_engine" else "Requires Metallurgy" if recipe.id in ["preheat_hematite","cast_hematite"] else "Requires Mechanical" if recipe.id=="repair_tools" else "Waiting for qualified workers / tools"

func _work_recipe(s:SettlerData,b:BuildingData,recipe:Dictionary) -> void:
	s.working=true
	s.activity="Working at "+b.display_name
	Skills.record(self,s,recipe.knowledge_domain,Definitions.TICK)
	if b.kind=="furnace": s.furnace_seconds+=Definitions.TICK

func _production_tick(b: BuildingData) -> void:
	if b.kind in Definitions.GAS_POWER_PLANTS:
		# Reset before every early return, including construction and pause.
		TurbineBays.reset(self,b)
		b.stats.electrical_kw=0.0
		b.stats.power_running=false
		b.operation_working=false
	if _core!=null and (b.under_construction or b.kind=="digsite" or b.kind in Definitions.INDUSTRIAL_FARMS or b.current_recipe.begins_with("order_") or b.stats.has("robot_grade")): _core.factory.flush(self)
	if Construction.tick(self,b,Definitions.TICK): return
	if b.kind in Definitions.POWER_ATTACHMENTS or b.kind==Definitions.POLYMER_HEAT: return
	if b.kind in Definitions.CORE_JOB_SITES:
		Manufacturing.tick(self,b)
		return
	if b.kind==Definitions.SCRUBBER:
		TurbineBays.Byproducts.standalone(self,b)
		return
	b.stats.erase("process_owner")
	var owner=Production.line_owner(self,b)
	if owner!=null:
		b.stats.process_owner=owner.id
		b.status=("Running with " if b.operation_working else "Linked to ")+Definitions.BUILDINGS[owner.kind].name
		return
	if Definitions.process_base(b.kind)=="heat_exchanger_g1":
		b.status="Waiting for process line" if usable_building(b) and b.mode=="production" else "Unavailable"
		return
	# Selected catalogue orders own their batch, including on buildings
	# which normally run a dedicated port, support or extraction simulation.
	if b.kind=="pump" and b.current_recipe=="pump" and not Production.Fields.fresh_water(self,b):
		b.status="Requires fresh water within 3 tiles"
		return
	if not b.current_recipe.begins_with("order_"):
		if support.building_tick(self,b): return
		if Industry.is_module(b): return
		if b.kind=="digsite": frontier.dig_tick(self,b); return
	elif b.kind in Definitions.MEDICAL_STATIONS and usable_building(b): support.care(self,b)
	var recipe := Definitions.cached_recipe(b.kind,b.current_recipe)
	b.status="Idle"
	if not usable_building(b): b.status="Unavailable"; return
	if preload("res://scripts/module_routes.gd").prototype(b.kind):
		b.status="Processing not configured · %s prototype"%Definitions.BUILDINGS[b.kind].name
		return
	if _core!=null and _core.factory.research_dirty and not recipe_unlocked(b.current_recipe):
		_core.factory.flush(self)
	if not recipe_unlocked(b.current_recipe): b.status="Research required"; return
	if recipe.placeholder or recipe.duration<=0 or (recipe.produces.is_empty() and recipe.id!="inspect_engine" and recipe.production.get("action")!="discharge"): b.status="Unconfigured recipe"; return
	if b.mode!="production": b.status="Research mode pending"; return
	if not recipe.production.is_empty() or b.stats.has("robot_grade"):
		Production.tick(self,b,recipe)
		return
	if b.kind=="furnace" and Industry.furnace_full(b,recipe):
		b.status="Molten iron is full · "+("waiting for the Process Chamber" if not industry.reached(self,b,"molten_iron").is_empty() else "place it against a Process Chamber, or run a Molten Metal Channel to one")
		return
	if b.kind in ["furnace","kiln"]:
		var cold:=Industry.Heat.stoke(self,b,recipe)
		if not cold.is_empty(): b.status=cold; return
		recipe=Industry.Heat.without(recipe)
	if not recipe.capital.is_empty() or recipe.energy>0: b.status="Requires tooling, capital or utilities"; return
	var capabilities: Dictionary=Definitions.BUILDING_TYPES[b.kind].capabilities
	for requirement in recipe.requires:
		if DataSchema.number(capabilities.get(requirement.capability))<requirement.min_level or not requirement.lining.is_empty():
			b.status="Requires capability: "+requirement.capability; return
	for need in recipe.labour:
		if need.role!="labourer" or (need.min_skill>0 and need.domain.is_empty()): b.status="Requires skilled labour"; return
	for emission in recipe.emits:
		if emission.must_be_captured: b.status="Requires captured emission sink"; return
	for entry in recipe.consumes+recipe.produces:
		if not Definitions.GOODS.has(entry.good): b.status="Unsupported good or grade"; return
	if _core!=null:
		_core.factory.queue(self,b,recipe)
		return
	var workers: Array=[]
	for s in workplace_candidates(b.id):
		if s.workplace_id!=b.id or not s.need_task.is_empty() or s.eating or s.combat.engaged or not at_building(s,b): continue
		if not frontier.skilled(s,recipe.id) or not Skills.qualified(s,recipe): continue
		if recipe.tooling_min_grade>1 and (not s.basic_tool or s.tool_grade<recipe.tooling_min_grade): continue
		workers.append(s)
	var automated := b.kind=="garden_g4"
	if workers.is_empty() and not automated:
		b.status=_worker_status(recipe)
		return
	var piped:=DataSchema.number(b.inventory_buffers.get("water")) if b.kind in Definitions.GARDENS else 0.0
	var chosen:=_schedule.inputs(stock,recipe,piped,DataSchema.number(b.inventory_buffers.get("molten_hematite")))
	var output_multiplier: float=chosen.multiplier
	if not chosen.ok: b.status="Needs "+chosen.missing; return
	# Check each local utility before paying the fuel or labour for a batch.
	if b.kind=="boiler":
		output_multiplier=_batch_yield(b,recipe,output_multiplier)
		for output in recipe.produces:
			if output.good not in ["steam","hot_water"]: continue
			for port in Definitions.BUILDING_TYPES.boiler.ports:
				if port.id!=output.good+"_out": continue
				var after:=Inventory.quantity(b.inventory_buffers,output.good)+float(output.qty)*output_multiplier
				if after>port.storage_capacity+0.000001:
					b.status="Steam buffer full · select hot water" if output.good=="steam" else "Hot water buffer full · extend the hot water pipe or select steam"
					return
	for s in workers: _work_recipe(s,b,recipe)
	b.note_recipe_work()
	var complete:=_schedule.due(b,recipe,workers,automated,elapsed)
	if b.kind=="kiln": research.record("kiln_seconds",int(Definitions.TICK))
	b.status="Producing · automated" if automated else "Producing · %d worker%s"%[workers.size(),"s" if workers.size()>1 else ""]
	if not complete: return
	b.progress-=recipe.duration
	if b.kind!="boiler": output_multiplier=_batch_yield(b,recipe,output_multiplier)
	var run_counts:=DataSchema.dictionary(b.stats.get("recipe_runs"))
	var completed:=int(DataSchema.number(run_counts.get(recipe.id)))
	for token in chosen.items:
		var good:=Inventory.good(token); var grade:=Inventory.grade(token); var amount: float=chosen.items[token]
		# Inspection only observes the selected engine. Keep its exact grade and ledger intact.
		if recipe.id=="inspect_engine" and good=="engine": continue
		if good=="water":
			var from_pipe:=minf(piped,amount)
			if from_pipe>0:
				piped-=from_pipe
				b.inventory_buffers.water=piped
				GoodsAccounting.record(self,good,0,from_pipe)
			if amount>from_pipe: Water.consume_stock(self,amount-from_pipe)
		else:
			Inventory.take(b.inventory_buffers if good=="molten_hematite" else stock,{token:amount})
			GoodsAccounting.record(self,good,0,amount,grade)
	# Inspection awards one milestone, without consuming or producing a physical item.
	if recipe.id=="inspect_engine": research.record("engines_inspected",1)
	for entry in recipe.produces:
		var amount: float=entry.qty*output_multiplier
		_deliver_product(b,entry,amount)
	_finish_batch(b,recipe,completed,chosen.items)

func _add_product(entry:Dictionary,amount:float,committed:float) -> void:
	if committed>=0: stock[Inventory.key(entry.good,entry.grade)]=committed
	else: Inventory.add(stock,entry.good,amount,entry.grade)

func _deliver_product(b:BuildingData,entry:Dictionary,amount:float,committed:float=-1.0) -> void:
	if b.kind=="pump" and entry.good=="water":
		var intake:=Rivers.nearest(self,Rect2i(b.tile,b.footprint()),3)
		if intake!=Vector2i.MAX:
			var litres:=_rivers.withdraw(self,intake,amount*.001)*1000.
			amount=minf(amount,litres)
			if amount<=0.:
				b.status="Intake dry"
				return
	Skills.Manuals.manufactured(self,entry.good,entry.grade,amount)
	record_product(entry.good,amount,entry.grade)
	if (b.kind in Definitions.MANUFACTURING_SITES or b.kind in Definitions.METAL_REFINERIES) and Manufacturing.Dispatch.deliver(self,b,entry,amount): return
	if (b.kind in Definitions.POLYMER_WORKS or b.kind in Definitions.POLYMER_ATTACHMENTS) and entry.good in ["thermoplastic","thermoset_plastic","rubber"]:
		# Consolidate each grade at a reachable dock. Either vehicle can collect it.
		var works=Manufacturing.Dispatch.owner(self,b)
		var docks:=[works.local_tile(7,-1),works.local_tile(4,-1)]
		var bay:Vector2i=docks[b.batches%2]
		for pile in ground_goods:
			if pile.cell in docks and pile.quantity>0 and pile.good==entry.good and int(pile.get("grade",1))==entry.grade:
				bay=pile.cell
				break
		if not walkable(bay): bay=docks[1-docks.find(bay)]
		if walkable(bay):
			drop_goods(entry.good,roundi(amount),bay,false,entry.grade)
			return
	if b.kind in Definitions.INDUSTRIAL_FARMS and entry.good!="agricultural_waste":
		# Keep the primary harvest local for the normal pickup/lorry loading orders.
		# Reuse an existing pile and keep the second crane free for a different crop.
		var bays:=[Definitions.farm_tile(b,Vector2i(3,23)),Definitions.farm_tile(b,Vector2i(7,23))]
		var bay:Vector2i=bays[0]
		for pile in ground_goods:
			if pile.quantity<=0 or pile.cell not in bays: continue
			if pile.good==entry.good:
				bay=pile.cell
				break
			if pile.cell==bays[0]: bay=bays[1]
		drop_goods(entry.good,roundi(amount),bay,false,entry.grade)
		return
	var token:=Inventory.key(entry.good,entry.grade)
	if Carts.BUILT.has(token):
		Carts.build(self,b,token,amount)
		return
	match entry.good:
		"steam","hot_water","molten_hematite": Inventory.add(b.inventory_buffers,entry.good,amount,entry.grade)
		"water":
			if b.kind=="pump":
				var overflow:=industry.irrigate(self,b,amount)
				if overflow>0: drop_goods("water",int(overflow),b.entrance_tile(),false,entry.grade)
			else: _add_product(entry,amount,committed)
		_: _add_product(entry,amount,committed)

func _finish_batch(b:BuildingData,recipe:Dictionary,completed:int,inputs:Dictionary) -> void:
	var run_counts:=DataSchema.dictionary(b.stats.get("recipe_runs"))
	b.batches+=1; run_counts[recipe.id]=completed+1; b.stats.recipe_runs=run_counts
	if b.kind in ["furnace","kiln"] and recipe.production.is_empty(): Industry.Heat.spend(self,b,recipe.id)
	if not recipe.emits.is_empty():
		var cell:=get_cell(b.pollution_cell())
		for emission in recipe.emits:
			if emission.field=="surface_water" and _rivers.emit(self,b.pollution_cell(),emission.qty): continue
			cell.pollution_fields[emission.field]=DataSchema.number(cell.pollution_fields.get(emission.field))+emission.qty
		cells[b.pollution_cell()]=cell
	DebugLog.write("INFO","production_batch",{"building":b.id,"kind":b.kind,"inputs":inputs,"outputs":recipe.produces,"batches":b.batches},elapsed)

func _needs_tick() -> void:
	if _core!=null:
		_core.wellbeing(self)
		return
	for s in settlers:
		var observed_days := clampf(elapsed / Definitions.DAY_SECONDS, 1.0 / 24.0, 7.0)
		var daily_work := s.work_hours(elapsed) / observed_days
		var overwork := clampf((daily_work - 8) / 8, 0, 2)
		var happy_target := clampf(-6 + 8 * s.food_access + 3 * s.hot_water_access + 5 * s.entertainment_access - 5 * overwork, -10, 10)
		s.happiness = move_toward(s.happiness, happy_target, 2.0 * Definitions.SECONDS_PER_HOUR / Definitions.DAY_SECONDS)
		s.health = move_toward(s.health, s.health_target(), 2.0 * Definitions.SECONDS_PER_HOUR / Definitions.DAY_SECONDS)

func save_to(path: String) -> Error:
	var people: Array = []
	var structures: Array = []
	var deposits: Array = []
	var dropped: Array = []
	for s in settlers:
		people.append(s.to_dict())
	for b in buildings:
		b.staff_assigned.clear()
		for person in settlers:
			if assigned_to(person,b.id): b.staff_assigned.append(person.id)
		structures.append(b.to_dict())
	for r in resources:
		var record := r.duplicate(true)
		record.cell = [r.cell.x, r.cell.y]
		deposits.append(record)
	for pile in ground_goods:
		var record := pile.duplicate(true)
		record.cell = [pile.cell.x, pile.cell.y]
		dropped.append(record)
	var cell_records := []
	for tile in cells: cell_records.append(get_cell(tile))
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		DebugLog.write("ERROR", "save_failed", {"path": path, "error": FileAccess.get_open_error()}, elapsed)
		return FileAccess.get_open_error()
	file.store_string(JSON.stringify({"version": DataSchema.VERSION,"rivers":_rivers.save(),"geography": Definitions.Extent.VERSION,"cache_seed":cache_seed,"production_state":production_state,"combat":combat.to_dict(),"outer_rivers":true,"terrain_heights":Elevation.encode(terrain_heights),"goods_history":goods_history,"cheats":{"unlock_all":research.cheat_unlock_all},"frontier":frontier.to_dict(), "research_extracted": research.extracted, "settlers": people, "buildings": structures, "resources": deposits, "ground_goods": dropped, "cells": cell_records, "caches": caches, "events": events, "stock": stock, "elapsed": elapsed, "tick_remainder": tick_remainder, "pending_seconds":pending_seconds, "next_id": next_id, "needs_enabled": needs_enabled, "foot_traffic": _encode_foot_traffic(), "enclosures": enclosures}, "\t"))
	file.flush()
	var write_error:=file.get_error()
	file.close()
	DebugLog.write("INFO" if write_error==OK else "ERROR", "save_completed" if write_error==OK else "save_failed", {"path": path}, elapsed)
	return write_error

static func load_from(path: String) -> WorldState:
	if not FileAccess.file_exists(path):
		return null
	var decoded: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not decoded is Dictionary:
		return null
	var d: Dictionary = decoded
	if d.get("neighbourhood",false): # Retired preview reused valley IDs and terrain.
		return null
	if int(DataSchema.number(d.get("version"))) not in [1, 2, 3, 4, 5, 6, DataSchema.VERSION]:
		return null
	preload("res://scripts/data/goods_migration.gd").apply(d)
	var state := WorldState.new()
	state.research.restore(d.get("research_extracted"))
	state.research.cheat_unlock_all=DataSchema.dictionary(d.get("cheats")).get("unlock_all")==true
	state.frontier.restore(d.get("frontier"))
	state.combat.restore(d.get("combat"))
	state.cache_seed=int(DataSchema.number(d.get("cache_seed")))
	state.create_map(state.cache_seed,false)
	state.production_state=DataSchema.dictionary(d.get("production_state"))
	state.settlers.clear()
	state.buildings.clear()
	var new_woods := []
	var add_district:=DataSchema.number(DataSchema.dictionary(d.get("frontier")).get("ruin_count"))<=Frontier.District.FIRST_FLAT
	if add_district: state.frontier.factory_damage.merge(Frontier.District.DAMAGE)
	for resource in state.resources:
		if resource.cell.y>=100:
			if add_district: new_woods.append(resource)
		elif not d.has("outer_rivers") and (resource.cell.x < -50 or resource.cell.y < -25):
			new_woods.append(resource)
	state.resources.clear()
	state.ground_goods.clear()
	state.caches.clear()
	var overflow:=[]
	for entry in DataSchema.array(d.get("settlers")):
		if not entry is Dictionary: continue
		var person := SettlerData.from_dict(entry)
		person.recovery_goods = state.research.goods()
		var saved_amount:=int(DataSchema.number(entry.get("amount")))
		person.carried_amount = clampi(saved_amount, 0, person.cargo_capacity())
		var previously_haulable:=person.cheat_cargo and Definitions.GOODS.has(person.carried_good)
		if person.combat.hp>0 and (person.carried_amount>0 or previously_haulable) and saved_amount>person.carried_amount and saved_amount<=5:
			overflow.append([person,saved_amount-person.carried_amount])
		if person.combat.hp>0: state.settlers.append(person)
		if not d.has("combat") and person.id==4: person.skills.medical=maxf(1,DataSchema.number(person.skills.get("medical")))
	for entry in DataSchema.array(d.get("buildings")):
		if not entry is Dictionary: continue
		entry = entry.duplicate(true)
		entry.schema_version = d.version
		# Migrate retired kinds before the unknown-building fallback creates a tent.
		var legacy_kind := DataSchema.string_value(entry.get("building_type"),DataSchema.string_value(entry.get("kind")))
		if legacy_kind == "crucible":
			# The link owned no goods. Each furnace keeps its own molten buffer.
			var retired_id := int(DataSchema.number(entry.get("id"),-1))
			if retired_id < 0: continue
			for worker in state.settlers:
				if int(worker.suspended_task.get("workplace",-1)) == retired_id:
					worker.suspended_task.clear()
				if worker.workplace_id == retired_id:
					worker.workplace_id = -1
					worker.job = "Idle"
					worker.working = false
					worker.path.clear()
			continue
		if legacy_kind == "oven":
			entry.kind = "improvised_kitchen"
			entry.building_type = entry.kind
			if entry.get("name") == "Oven": entry.name = Definitions.BUILDINGS[entry.kind].name
		if legacy_kind == "palisade":
			entry.kind = "fortification"
			entry.building_type = "fortification"
			if entry.get("name") == "Palisade": entry.name = Definitions.BUILDINGS.fortification.name
		var building := BuildingData.from_dict(entry)
		if state.navigation.bounds().encloses(Rect2i(building.tile, building.footprint())): state.buildings.append(building)
	for entry in DataSchema.array(d.get("resources")):
		if not entry is Dictionary: continue
		var source: Dictionary = entry.duplicate(true)
		if d.version == 1:
			source.good = entry.get("kind")
			source.cell = entry.get("tile")
			source.quantity = entry.get("amount")
		var deposit := DataSchema.normalize("deposit", source)
		if deposit.good == "hides": deposit.good = "meat"
		if int(d.version)<5 and deposit.good=="glass": deposit.good="broken_glass"
		deposit.cell = DataSchema.vector2i_value(deposit.cell)
		if Frontier.PATCH_TILES.has_point(deposit.cell): deposit.quantity=0
		if not Definitions.RESOURCE_TYPES.has(deposit.good) or not state.navigation.bounds().has_point(deposit.cell): continue
		deposit.id = state.resources.size()
		deposit.regen_rate = Definitions.DEPOSIT_REGEN_PER_DAY.get(deposit.good, 0.0)
		if deposit.good=="fish":
			deposit.regen_rate=2.0 if deposit.site_type=="river" else 1.0
			deposit.capacity=300.0 if deposit.site_type=="river" else 200.0
		deposit.renewable = deposit.regen_rate > 0
		state.resources.append(deposit)
	for entry in DataSchema.array(d.get("ground_goods")):
		if not entry is Dictionary: continue
		var pile := DataSchema.normalize("ground_good", entry)
		pile.cell = DataSchema.vector2i_value(pile.cell)
		if Definitions.GOODS.has(pile.good) and (pile.get("cheat_spawned")==true or SettlerData.new().can_carry(pile.good,pile.grade) or pile.good in state.research.goods() or Orders.vehicle_only(pile.good)) and pile.quantity >= 0 and state.navigation.bounds().has_point(pile.cell):
			pile.id = state.ground_goods.size()
			state.ground_goods.append(pile)
	# Append excess from old five-unit loads after restoring pile IDs used by active orders.
	for load in overflow:
		var carrier:SettlerData=load[0]
		var building:=state.get_building(carrier.inside_building)
		var tile:=building.entrance_tile() if building!=null else Definitions.world_tile(carrier.position)
		state.drop_goods(carrier.carried_good,load[1],tile,carrier.cheat_cargo,carrier.carried_grade)
	for entry in DataSchema.array(d.get("cells")):
		var cell := DataSchema.normalize("cell", entry)
		state.cells[DataSchema.vector2i_value(cell.position)] = cell
	for entry in DataSchema.array(d.get("caches")):
		if entry is Dictionary: state.caches.append(DataSchema.normalize("cache", entry))
	for entry in DataSchema.array(d.get("events")):
		if entry is Dictionary: state.events.append(DataSchema.normalize("event", entry))
	for good in state.stock:
		state.stock[good] = maxf(0, DataSchema.number(DataSchema.dictionary(d.get("stock")).get(good)))
	var calendar_scale := 1.0
	if int(d.version) < 3: calendar_scale = Definitions.SECONDS_PER_HOUR / 60.0
	elif int(d.version) == 3: calendar_scale = 2.0 * Definitions.SECONDS_PER_HOUR
	state.elapsed = maxf(0, DataSchema.number(d.get("elapsed"))) * calendar_scale
	GoodsAccounting.restore(state,d.get("goods_history"))
	state.tick_remainder = clampf(DataSchema.number(d.get("tick_remainder")), 0, Definitions.TICK - 0.000001)
	state.pending_seconds = clampf(DataSchema.number(d.get("pending_seconds")), 0, Definitions.SIMULATION_STEP)
	state.next_id = maxi(1, int(DataSchema.number(d.get("next_id"), 1)))
	for person in state.settlers: state.next_id = maxi(state.next_id, person.id + 1)
	for building in state.buildings: state.next_id = maxi(state.next_id, building.id + 1)
	for cart in state.frontier.carts: state.next_id=maxi(state.next_id,int(cart.id)+1)
	# Halls (saves before them have none).
	state.enclosures=Enclosures.restore(d.get("enclosures"))
	for hall in state.enclosures: state.next_id=maxi(state.next_id,int(hall.id)+1)
	if not d.has("frontier") and state.settlers.size()>2: state.settlers[2].skills.survival=1
	state.needs_enabled = d.get("needs_enabled") != false
	state._decode_foot_traffic(d.get("foot_traffic"))
	for resource in new_woods:
		state._add_resource(resource.good,resource.cell,resource.quantity)
	Frontier.District.seed_gardens(state)
	state.terrain_heights=Elevation.decode(d.terrain_heights,state.navigation.bounds()) if d.get("terrain_heights") is Array else Elevation.generate(state)
	if not d.has("outer_rivers"): Elevation.grade_west_bank(state.terrain_heights)
	if not d.has("geography"): Elevation.extend_headwaters(state.terrain_heights)
	if int(d.version) < 4:
		state.tick_remainder = 0
		for s in state.settlers:
			s.warmth_seconds *= calendar_scale
			s.eating_until *= calendar_scale
			for interval in s.work_history:
				interval[0] *= calendar_scale
				interval[1] *= calendar_scale
		var old_durations := {"kiln": 20.0, "workshop": 30.0, "pump": 10.0, "boiler": 20.0}
		for building in state.buildings:
			if old_durations.has(building.kind): building.progress = building.progress / old_durations[building.kind] * Definitions.WORK_CYCLE_SECONDS
	if int(d.version)<5:
		state.stock.broken_glass+=state.stock.glass
		state.stock.glass=0
		if not state.settlers.is_empty(): state.settlers[0].skills.mechanical=1
		for person in state.settlers:
			if person.job=="glass": person.job="broken_glass"
		state.drop_goods("broken_tools",20,Vector2i(2,2))
		state.caches.append(DataSchema.normalize("cache",{"id":"northwest_tools","location":[2,2],"discovered":true,"contents":[{"good":"broken_tools","qty":20}]}))
	if int(d.version)<7: preload("res://scripts/map_expansion.gd").populate(state)
	var saved_frontier := DataSchema.dictionary(d.get("frontier"))
	var previous_count := int(DataSchema.number(saved_frontier.get("ruin_count"), Frontier.FIRST_WAREHOUSE if saved_frontier.has("omitted_houses") else 1))
	if previous_count < Frontier.RUINS.size():
		state.frontier.preserve_occupied_sites(state, maxi(1,previous_count))
	Frontier.Station.migrate(state,DataSchema.dictionary(saved_frontier.get("station")))
	state.rebuild_navigation()
	var drivers: Dictionary={}
	for cart in state.frontier.carts:
		var driver: SettlerData=null
		for s in state.settlers:
			if s.id==int(cart.driver) and s.cart_id==int(cart.id) and not drivers.has(s.id): driver=s
		if driver==null: cart.driver=-1
		else:
			drivers[driver.id]=true
			if driver.need_task.is_empty() and driver.position.distance_to(Carts.position(cart))<1.2:
				driver.driving=true
				driver.pushing=Carts.hand_pushed(cart)
	for s in state.settlers:
		if s.cart_id>=0 and not drivers.has(s.id):
			s.cart_id=-1
			if s.job=="Cart": s.job="Idle"
	if int(d.version)<6 and state.settlers.size()>1: state.settlers[1].skills.exploration=1
	for s in state.settlers:
		if s.eating_until>state.elapsed and s.need_task=="food":
			s.eating=true
			s.activity="Eating"
			s.clear_path()
			continue
		if s.need_task in ["latrine","medical"] and s.combat.in_latrine:
			# Existing saves kept the visitor at the door. Restore the interior slot.
			s.inside_building=int(s.combat.service_building)
			s.eating=true
			s.clear_path()
			continue
		if s.inside_building>=0:
			s.need_task="sleep"
			s.eating=true
			s.activity="Sleeping"
			s.clear_path()
			continue
		if s.hold_seconds>0:
			if not s.hold_arrived: state.command_move(s,s.hold_target,false)
			continue
		s.eating = s.need_task=="sleep" and s.activity=="Sleeping"
		if not s.need_task.is_empty():
			if (s.need_task=="water" and s.water_source.is_empty()) or (s.need_task=="sleep" and s.resting_building_id<0) or (s.need_task=="food" and s.meal_good.is_empty()): continue
			state.command_move(s,s.need_target,false)
			continue # Resume the visit, not the suspended workplace/rest destination.
		if s.combat.engaged:
			s.clear_path()
			continue # Combat restores the saved journey when the encounter ends.
		if s.preferred_resource_id >= state.resources.size(): s.preferred_resource_id = -1
		if s.resource_id>=state.resources.size(): s.resource_id=-1
		if not s.path.is_empty() and s.need_task.is_empty() and s.workplace_id<0:
			var destination:=Definitions.world_tile(s.path[-1])
			s.clear_path()
			state.command_move(s,destination,false)
		if s.workplace_id >= 0:
			var b := state.get_building(s.workplace_id)
			if b != null:
				var slot:=Access.available(state,s,b.work_tiles())
				if slot!=Vector2i(-1,-1):
					s.work_tile=slot
					state.command_move(s,slot,false)
		if s.resting_building_id >= 0:
			var shelter := state.get_building(s.resting_building_id)
			if shelter != null: state.command_move(s, shelter.entrance_tile(), false)
	for enemy in state.combat.enemies: state.next_id=maxi(state.next_id,enemy.id+1)
	state.combat.ensure_caches(state)
	Skills.Manuals.restore(state)
	Access.enforce_beds(state)
	if d.has("rivers") and not state._rivers.restore(state,d.rivers): return null
	DebugLog.write("INFO", "load_completed", {"path": path}, state.elapsed)
	return state
