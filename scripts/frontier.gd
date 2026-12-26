extends RefCounted
## Excavation and progression state, independent of scene/UI nodes.
const PATCH:=Rect2(Vector2(138,100),Vector2(10,10))
const PATCH_TILES:=Rect2i(69,50,5,5)
const RUIN:=Vector2i(-24,93)
# Stable save and selection IDs. Zero retains the original garage and research flag.
const Carts := preload("res://scripts/cart_logistics.gd")
const Shop := preload("res://scripts/machine_shop.gd")
const Mill := preload("res://scripts/textile_mill.gd")
const Factory := preload("res://scripts/factory_salvage.gd")
const Plant := preload("res://scripts/bottling_plant.gd")
const Foundry := preload("res://scripts/foundry.gd")
const Works := preload("res://scripts/assembly_works.gd")
const Refinery := preload("res://scripts/refinery.gd")
const ChemicalStore := preload("res://scripts/chemical_store.gd")
const SolventPlant := preload("res://scripts/solvent_plant.gd")
const TankFarm := preload("res://scripts/tank_farm.gd")
const Apartment := preload("res://scripts/apartment.gd")
const Grocery := preload("res://scripts/grocery.gd")
const Supermarket := preload("res://scripts/supermarket.gd")
const Hypermarket := preload("res://scripts/hypermarket.gd")
const District=preload("res://scripts/neighbourhood.gd")
const VALLEY_FACTORIES := {Shop.ID:Shop.SITE, Mill.ID:Mill.SITE, Plant.ID:Plant.SITE,
	Foundry.ID:Foundry.SITE, Works.ID:Works.SITE, Refinery.ID:Refinery.SITE,
	ChemicalStore.ID:ChemicalStore.SITE, SolventPlant.ID:SolventPlant.SITE, TankFarm.ID:TankFarm.SITE,
	Apartment.ID:Apartment.SITE, Apartment.TOWER_ID:Apartment.TOWER, Apartment.GARDEN_ID:Apartment.GARDEN,
	Grocery.ID:Grocery.SITE,
	Supermarket.ID:Supermarket.SITE,
	Hypermarket.ID:Hypermarket.SITE}
const HANGAR := 7
const OLD_HANGAR := Rect2i(103,12,5,13)
const FIRST_WAREHOUSE := 6
const VALLEY_RUINS := {
	0: {"name":"Ruined garage", "area":Rect2i(RUIN-Vector2i.ONE,Vector2i(3,3)), "door":1, "height":3.5,
		"grades":{"diesel":2}, "goods":{"car":1, "diesel":10}},
	1: {"overgrowth":true, "name":"Ruined bungalow", "area":Rect2i(-12,52,5,4), "door":2, "height":6.3,
		"goods":{"fabric":3, "bottles":3, "roof_tiles":5}},
	2: {"overgrowth":true, "name":"Ruined brick house", "area":Rect2i(-6,63,4,4), "door":1, "height":8.8,
		"grades":{"silk":2}, "goods":{"brick":9, "clothing":3, "silk":1}},
	3: {"overgrowth":true, "name":"Ruined L-shaped house", "area":Rect2i(-15,93,6,4), "door":3, "height":4.9,
		"goods":{"sawn_lumber":8, "preserved_vegetables":3}},
	4: {"overgrowth":true, "name":"Ruined solar house", "area":Rect2i(-4,93,4,4), "door":0, "height":8.3,
		"goods":{"battery":1, "wire":6}},
	5: {"overgrowth":true, "name":"Ruined concrete villa", "area":Rect2i(-8,83,6,5), "door":1, "height":7.0,
		"grades":{"silk":3}, "goods":{"electrical_components":3, "window_hardware":3, "silk":2}},
	6: {"overgrowth":true, "name":"Ruined brick depot", "area":Rect2i(44,83,6,6), "door":3, "height":8.1,
		"goods":{"preserved_fruit":8, "preserved_meat":6}},
	7: {"overgrowth":true, "name":"Ruined storage hangar", "area":Rect2i(114,40,5,13), "door":2, "height":6.5,
		"goods":{"sawn_lumber":24, "wire":12}},
	8: {"overgrowth":true, "name":"Ruined freight warehouse", "area":Rect2i(95,37,13,11), "door":7, "wing":4, "height":7.8,
		"goods":{"fastener":16, "piping":6, "steel":4}},
	9: {"overgrowth":true, "name":"Ruined distribution centre", "area":Rect2i(106,64,16,11), "door":11, "height":10.6,
		"goods":{"cleaning_products":8, "toiletries":10, "bandage":6}},
	Shop.ID: {"name":"Ruined machine shop", "area":Shop.AREA, "door":1, "height":7.5},
	Mill.ID: {"name":"Ruined textile mill", "area":Mill.AREA, "door":2, "height":9.4},
	Plant.ID: {"name":"Ruined bottling plant", "area":Plant.AREA, "door":2, "height":16},
	Foundry.ID: {"name":"Ruined foundry", "area":Foundry.AREA, "door":8, "height":26, "wing":7},
	Works.ID: {"name":"Ruined assembly works", "area":Works.AREA, "door":10, "height":17, "wing":8, "east":true},
	Refinery.ID: {"name":"Ruined oil refinery", "area":Refinery.AREA, "door":15, "height":29},
	ChemicalStore.ID: {"name":"Ruined chemical store", "area":ChemicalStore.AREA, "door":4, "height":7.95},
	SolventPlant.ID: {"name":"Ruined solvent blending plant", "area":SolventPlant.AREA, "door":6, "height":13},
	TankFarm.ID: {"name":"Ruined fuel tank farm", "area":TankFarm.AREA, "door":10, "height":13.8, "wing":7, "east":true},
	Apartment.ID: {"name":"Ruined apartment block", "area":Apartment.AREA, "door":5, "height":17.2},
	Apartment.TOWER_ID: {"name":"Ruined apartment tower", "area":Apartment.TOWER_AREA, "door":5, "height":33.1},
	Apartment.GARDEN_ID: {"name":"Ruined roof garden apartments", "area":Apartment.GARDEN_AREA, "door":5, "height":33.1},
	Grocery.ID: {"name":"Ruined neighbourhood grocery", "area":Grocery.AREA, "door":3, "height":7.45},
	Supermarket.ID: {"name":"Ruined supermarket", "area":Supermarket.AREA, "door":5, "height":9},
	Hypermarket.ID: {"name":"Ruined hypermarket", "area":Hypermarket.AREA, "door":10, "height":14},
}

# The active site registry stays fixed for the lifetime of a game process.
static var RUINS:Dictionary=District.lots(VALLEY_RUINS)
static var FACTORIES:Dictionary=District.sections(VALLEY_FACTORIES,RUINS)
static var SALVAGE_SITES:Dictionary=District.salvage_sites(FACTORIES,RUINS)
const Station=preload("res://scripts/substation.gd")
var station:=Station.fresh()
const Restoration=preload("res://scripts/restoration.gd")
# Parts and equipment held at the repairable sites, by site key.
var yards:=Restoration.fresh()
var wrecks:Dictionary={}
# Sections already taken apart, listed by site ID.
var dismantled:Dictionary={}

static func salvage_site(id:int,st:Dictionary) -> Dictionary:
	if id==Station.LORRY_ID: return Station.lorry_site(st)
	return SALVAGE_SITES.get(id,{})

# If an old settlement cannot fit the works or the hangar's new site, the
# hangar stays in its original yard. Its salvage ID never changes.
static func ruin_area(id: int, omitted: Array = []) -> Rect2i:
	if id == HANGAR and Works.ID in omitted: return OLD_HANGAR
	return RUINS[id].area

# L and U shaped sites leave their yards navigable.
static func ruin_blocks(id: int, omitted: Array = []) -> Array[Rect2i]:
	var area := ruin_area(id,omitted)
	if id==Refinery.ID: return Refinery.BLOCKS
	var wing: int = RUINS[id].get("wing",0)
	if not wing: return [area]
	var side := Vector2i(wing,area.size.y-wing)
	var blocks: Array[Rect2i] = [Rect2i(area.position,Vector2i(area.size.x,wing)),
		Rect2i(area.position+Vector2i(0,wing),side)]
	if RUINS[id].get("east",false): blocks.append(Rect2i(area.end-side,side))
	return blocks

static func overlaps_ruin(area: Rect2i, omitted: Array, recovered:Array=[]) -> bool:
	for id in FACTORIES:
		if id not in omitted and area.intersects(FACTORIES[id].lane): return true
	for id in RUINS:
		if id in recovered and RUINS[id].has("wreck"): continue
		if id not in omitted and area.intersects(ruin_area(id,omitted)): return true
	return false

static func ruin_approach(id: int, omitted: Array = []) -> Vector2i:
	if RUINS[id].has("wreck"): return Factory.door(RUINS[id],"vehicle")
	var area := ruin_area(id,omitted)
	return Vector2i(area.position.x + RUINS[id].door, area.position.y + int(RUINS[id].get("wing",area.size.y)))

static func supports_overgrowth(id: int) -> bool:
	return FACTORIES.get(id,RUINS.get(id,{})).get("overgrowth",false)

static func ruin_grade(id: int, good: String) -> int:
	return RUINS[id].get("grades",{}).get(good,1)

static func ruin_center(id: int, omitted: Array = []) -> Vector3:
	var area := ruin_area(id,omitted)
	var mid := (Vector2(area.position) + Vector2(area.size) * 0.5) * Definitions.TILE_SIZE
	return Vector3(mid.x, 0, mid.y)

const DAY:=86400.0
const HEMATITE_PER_BLOCK:=1920 # 40 hours of digging for a full crew of eight at 48 an hour. A cubic metre of ore is about 5 t.
var depths: Array[int]=[]
var hematite_mined: Array[int]=[] # Units extracted from each current 1m ore block.
var revision:=0
var focused_plots: Array[int]=[]
# Compatibility for older callers/saves that knew only one selected plot.
var focused_plot: int:
	get: return focused_plots[0] if not focused_plots.is_empty() else -1
var factory_damage := {}
var ruin_overgrowth := {}
var foundation_bricks := {}
var plant_stock := Plant.STOCK.duplicate(true)
var plant_surveyed: Array[String] = []
var foundry_stock := Foundry.STOCK.duplicate(true)
var foundry_surveyed: Array[String] = []
var chemical_store_stock := ChemicalStore.STOCK.duplicate(true)
var chemical_store_surveyed: Array[String] = []
var solvent_plant_stock := SolventPlant.STOCK.duplicate(true)
var solvent_plant_surveyed: Array[String] = []
var tank_farm_stock := TankFarm.STOCK.duplicate(true)
var tank_farm_surveyed: Array[String] = []
var apartment_stock := Apartment.STOCK.duplicate(true)
var apartment_surveyed: Array[String] = []
var tower_stock := Apartment.TOWER.stock.duplicate(true)
var tower_surveyed: Array[String] = []
var garden_tower_stock := Apartment.GARDEN.stock.duplicate(true)
var garden_tower_surveyed: Array[String] = []
var hypermarket_stock := Hypermarket.SITE.stock.duplicate(true)
var hypermarket_surveyed: Array[String] = []
var supermarket_stock := Supermarket.SITE.stock.duplicate(true)
var supermarket_surveyed: Array[String] = []
var grocery_stock := Grocery.SITE.stock.duplicate(true)
var grocery_surveyed: Array[String] = []
var refinery_stock := Refinery.STOCK.duplicate(true)
var refinery_surveyed: Array[String] = []
var works_stock := Works.STOCK.duplicate(true)
var works_surveyed: Array[String] = []
var mill_stock := Mill.STOCK.duplicate(true)
var mill_surveyed: Array[String] = []
var shop_stock := Shop.STOCK.duplicate(true)
var shop_surveyed: Array[String] = []
var ruin_recovered:=false
# Historical save keys include all non-garage ruins.
var recovered_houses: Array[int] = []
var omitted_houses: Array[int] = []
var expeditions:Dictionary={}
var refugees_arrived:=false
var carts: Array[Dictionary]=[]

var flats_25_stock:Dictionary={}
var flats_25_surveyed:Array[String]=[]
var flats_26_stock:Dictionary={}
var flats_26_surveyed:Array[String]=[]
var flats_27_stock:Dictionary={}
var flats_27_surveyed:Array[String]=[]
var flats_28_stock:Dictionary={}
var flats_28_surveyed:Array[String]=[]
var flats_29_stock:Dictionary={}
var flats_29_surveyed:Array[String]=[]

var flats_30_stock:Dictionary={}
var flats_30_surveyed:Array[String]=[]
var flats_31_stock:Dictionary={}
var flats_31_surveyed:Array[String]=[]
var flats_32_stock:Dictionary={}
var flats_32_surveyed:Array[String]=[]
var store_33_stock:Dictionary={}
var store_33_surveyed:Array[String]=[]
var store_34_stock:Dictionary={}
var store_34_surveyed:Array[String]=[]
var store_35_stock:Dictionary={}
var store_35_surveyed:Array[String]=[]
var store_36_stock:Dictionary={}
var store_36_surveyed:Array[String]=[]
var office_80_stock:Dictionary={}
var office_80_surveyed:Array[String]=[]
var office_81_stock:Dictionary={}
var office_81_surveyed:Array[String]=[]
var office_82_stock:Dictionary={}
var office_82_surveyed:Array[String]=[]
var store_83_stock:Dictionary={}
var store_83_surveyed:Array[String]=[]

func _init() -> void:
	for id in FACTORIES:
		if id<District.FIRST_FLAT: continue
		var site:Dictionary=FACTORIES[id]
		self[site.inventory]=site.stock.duplicate(true)
	factory_damage=District.DAMAGE.duplicate()
	for id in District.wreck_ids():
		wrecks[str(id)]={"stock":RUINS[id].stock.duplicate(true),"surveyed":[]}
	depths.resize(100)
	depths.fill(0)
	hematite_mined.resize(100)
	hematite_mined.fill(0)

func focus_plot(index: int) -> bool:
	if index < -1 or index>=100: return false
	focused_plots.clear()
	if index>=0: focused_plots.append(index)
	revision+=1
	return true

func toggle_plot(index: int) -> bool:
	if index<0 or index>=100: return false
	if index in focused_plots: focused_plots.erase(index)
	else: focused_plots.append(index)
	focused_plots.sort()
	revision+=1
	return true

func ore_remaining(index: int) -> int:
	if index<0 or index>=100 or depths[index]<2: return 0
	return HEMATITE_PER_BLOCK-hematite_mined[index]

func placement_error(world,kind: String,tile: Vector2i,rotation: int,ignore_id: int) -> String:
	var candidate:=BuildingData.new()
	candidate.kind=kind
	candidate.tile=tile
	candidate.quarter_turns=rotation
	var rect:=Rect2i(tile,candidate.footprint())
	if District.Streets.overlaps(rect): return "Keep the road clear."
	if rect.intersects(PATCH_TILES): return "Keep the excavation patch clear."
	# Keep one tile free for salvage and hauling.
	if overlaps_ruin(rect.grow(1), omitted_houses, recovered_houses):
		return "The ruined building occupies this site."
	if kind=="digsite":
		var footprint:=Rect2(Vector2(tile)*2,Vector2(candidate.footprint())*2)
		var gap:=Vector2(maxf(maxf(PATCH.position.x-footprint.end.x,footprint.position.x-PATCH.end.x),0),maxf(maxf(PATCH.position.y-footprint.end.y,footprint.position.y-PATCH.end.y),0))
		if gap.length()>5: return "Place a Digsite within 5m of the excavation patch."
	if kind=="furnace":
		if not world.research.unlocked("basic_furnace"): return "Run kilns for 5 combined days to unlock Basic Furnace."
	return ""

func skilled(s: SettlerData,recipe: String) -> bool:
	if recipe=="inspect_engine": return s.id==1 # Ada's stable identity, not editable name.
	if recipe in ["preheat_hematite","cast_hematite"]: return DataSchema.number(s.skills.get("metallurgy"))>=1
	return true

## How long one batch takes: a 1 m block of dirt is a full shift, ore comes out by the hour.
static func shift(b: BuildingData) -> float:
	return Definitions.cached_recipe(b.kind,"mine_hematite").duration if b.current_recipe=="mine_hematite" else Definitions.WORK_CYCLE_SECONDS

## Sets up the best kit in Storage, or packs it back there.
static func install_equipment(world,b,install: bool) -> bool:
	if b==null or b.kind!="digsite" or b.under_construction or install==(world.Skills.equipment_grade(b)>0): return false
	var from: Dictionary=world.stock if install else b.inventory_buffers
	var best:=""
	for token in from:
		if world.Inventory.good(token)=="mining_equipment" and float(from[token])>=1. and (best.is_empty() or world.Inventory.grade(token)>world.Inventory.grade(best)): best=token
	if best.is_empty(): return false
	world.Inventory.take(from,{best:1})
	world.Inventory.add(b.inventory_buffers if install else world.stock,"mining_equipment",1,world.Inventory.grade(best))
	return true

func dig_tick(world,b: BuildingData) -> void:
	b.status="Waiting for workers"
	if not world.usable_building(b) or b.mode!="production":
		b.status="Unavailable"
		return
	# Pool old per-person shifts once, including sleepers' suspended progress.
	if not b.stats.get("pooled_dig_progress",false):
		for s in world.settlers:
			if not world.assigned_to(s,b.id): continue
			if s.need_task.is_empty():
				b.progress+=s.task_progress; s.task_progress=0
			else:
				b.progress+=DataSchema.number(s.suspended_task.get("progress"))
				s.changed_data()
				s.suspended_task.progress=0.0
		b.stats.pooled_dig_progress=true
	var mining: bool=b.current_recipe=="mine_hematite"
	var plot: int=-1
	var lowest:=2147483647
	for i in range(100):
		if not focused_plots.is_empty() and i not in focused_plots: continue
		if (depths[i]>=2 if mining else depths[i]<2) and depths[i]<lowest:
			plot=i
			lowest=depths[i]
	if plot<0:
		b.status="Expose hematite at 2m in the selected plots first" if mining else ("Selected plots reached 2m — choose more plots or Mine Hematite" if not focused_plots.is_empty() else "Hematite exposed — select Mine Hematite")
		return
	var people: Array=[]
	for s in world.settlers:
		if s.job!="Work" or s.workplace_id!=b.id or not s.need_task.is_empty() or s.eating or s.combat.engaged or not world.at_building(s,b): continue
		if mining and not s.basic_tool:
			world.Needs.interrupt(world,s,"tool")
			continue
		people.append(s)
	if people.is_empty(): return
	if mining and world.Industry.Lines.jammed(b,"ore"): b.status="Iron Ore waits for the conveyor"; return
	var domain: String="mining" if mining else "digging"
	for s in people:
		s.working=true
		s.activity="Mining hematite" if mining else "Digging a 1m plot"
		world.Skills.record(world,s,domain,Definitions.TICK)
		b.status=s.activity
	b.operation_plot = plot
	b.operation_floor = -float(depths[plot])
	b.note_recipe_work()
	b.progress+=Definitions.TICK*world.Skills.site_speed(b,people,domain)*b.condition
	var cycle:=shift(b)
	if b.progress<cycle: return
	b.progress-=cycle
	var ore:=int(Definitions.cached_recipe(b.kind,"mine_hematite").produces[0].qty)
	if mining:
		hematite_mined[plot]+=ore
		if hematite_mined[plot]>=HEMATITE_PER_BLOCK:
			hematite_mined[plot]-=HEMATITE_PER_BLOCK
			depths[plot]+=1
	else: depths[plot]+=1
	revision+=1
	b.batches+=1
	if mining:
		if not world.Industry.Lines.hand_over(world,world.industry,b,"ore","hematite",ore): world.drop_goods("hematite",ore,b.entrance_tile())
		world.GoodsAccounting.record(world,"hematite",ore,0)
		world.research.record("hematite",ore)

# Don't put newly introduced ruins on top of development in an older save.
func preserve_occupied_sites(world, first_id: int = 1) -> void:
	# Resolve the works first so pre-warehouse saves check the correct hangar site.
	var sites := RUINS.keys()
	sites.reverse()
	for id in sites:
		if RUINS[id].has("wreck"): continue # Already occupied road cells in older saves.
		var migrating_hangar: bool = id==HANGAR and first_id>HANGAR and first_id<=Works.ID
		if (id < first_id and not migrating_hangar) or id in omitted_houses: continue
		if migrating_hangar and Works.ID in omitted_houses: continue
		var area := ruin_area(id,omitted_houses)
		var occupied := false
		for building in world.buildings:
			var bounds := Rect2i(building.tile, building.footprint())
			if area.grow(1).intersects(bounds) or (FACTORIES.has(id) and FACTORIES[id].lane.grow(1).intersects(bounds)):
				occupied = true
				break
		for person in world.settlers:
			if area.has_point(Definitions.world_tile(person.position)): occupied = true
		for pile in world.ground_goods:
			if area.has_point(pile.cell): occupied = true
		for cache in world.caches:
			if not cache.discovered and area.has_point(DataSchema.vector2i_value(cache.location)): occupied = true
		for cart in carts:
			if area.has_point(Definitions.world_tile(world.Carts.position(cart))): occupied = true
		for hall in world.enclosures:
			var hall_area: Rect2i = world.Enclosures.rect(hall)
			if area.grow(1).intersects(hall_area) or (FACTORIES.has(id) and FACTORIES[id].lane.grow(1).intersects(hall_area)): occupied = true
		if id==Refinery.ID and not occupied: occupied = not Refinery.clear_site(world)
		if not occupied and FACTORIES.has(id) and FACTORIES[id].has("woodland"):
			var site: Dictionary = FACTORIES[id]
			occupied = not Factory.clear_trees(world,area,site.woodland,site.lane.grow(1))
		if migrating_hangar:
			for person in world.settlers:
				if person.job=="ExploreRuin" and person.work_tile==OLD_HANGAR.position+Vector2i(2,13): occupied=true
			if occupied and Works.ID not in omitted_houses: omitted_houses.append(Works.ID)
		elif occupied: omitted_houses.append(id)

func recover_ruin(world, s: SettlerData, id: int = 0, section: String = "") -> bool:
	var site:=salvage_site(id,station)
	if (site.is_empty() and not RUINS.has(id)) or id in omitted_houses: return false
	if id==Station.LORRY_ID and Station.cleared(station): return false
	if (ruin_recovered if id == 0 else id in recovered_houses): return false
	if DataSchema.number(s.skills.get("survival")) < 1: return false
	var approach:Vector2i
	if site.is_empty():
		approach=ruin_approach(id,omitted_houses)
	else:
		var key := Factory.next_section(site,world,section)
		if key.is_empty() or s.job=="ExploreRuin": return false
		approach = Factory.work_position(site,key,s.position)
	if site.has("blockade") and world.navigation.get_id_path(Definitions.world_tile(s.position),approach).is_empty():
		var sides:Array=site.blockade.doors
		approach=sides[1] if approach==sides[0] else sides[0]
	if not world.assign(s, "ExploreRuin"): return false
	if not s.need_task.is_empty():
		var destination := Definitions.tile_center(approach)
		s.changed_data()
		s.suspended_task.destination = [destination.x, destination.y, destination.z]
	elif not world.command_move(s, approach, false):
		world.assign(s, "Idle")
		return false
	s.work_tile = approach
	return true

func _recover_on_arrival(world, s: SettlerData) -> void:
	# Older garage orders did not store a work tile.
	var tile := ruin_approach(0) if s.work_tile == Vector2i(-1,-1) else s.work_tile
	if s.position.distance_to(Definitions.tile_center(tile)) >= 1.5: return
	if DataSchema.number(s.skills.get("survival")) >= 1:
		for site in SALVAGE_SITES.values()+[Station.lorry_site(station)]:
			if Factory.finish_survey(site,world,tile):
				world.assign(s,"Idle")
				s.manual_wait = true
				return
	for id in RUINS:
		if SALVAGE_SITES.has(id) or ruin_approach(id,omitted_houses) != tile or id in omitted_houses: continue
		if (ruin_recovered if id == 0 else id in recovered_houses): break
		if DataSchema.number(s.skills.get("survival")) < 1: break
		preload("res://scripts/workshop_manuals.gd").collect(world,id)
		if id == 0:
			ruin_recovered = true
			world.research.record("ruin_recovered", 1)
		else:
			recovered_houses.append(id)
		var goods: Dictionary = RUINS[id].goods
		for good in goods:
			if good=="car":
				# Register the whole vehicle for dismantling. It has no hand or truck slot.
				world.Inventory.add(world.stock,good,goods[good])
			else:
				world.drop_goods(good,goods[good],tile,false,ruin_grade(id,good))
		break
	world.assign(s, "Idle")

func tick(world) -> void:
	for s in world.settlers:
		if s.job == "ExploreRuin" and s.need_task.is_empty() and s.path.is_empty():
			_recover_on_arrival(world, s)
	# Day 1 begins at elapsed=0; day 12 begins after eleven complete days.
	if not refugees_arrived and world.elapsed>=11*DAY:
		refugees_arrived=true
		for i in range(3):
			var s:=SettlerData.new()
			s.id=world.next_id
			world.next_id+=1
			s.display_name=["Sable","Anika","Bram"][i]
			s.changed_data()
			s.skills[["survival","metallurgy","weaponry"][i]]=1
			s.home_cell=world.depot
			s.position=Definitions.tile_center(Vector2i(-24+i*2,51))
			world.settlers.append(s)
			world.command_move(s,world.depot+Vector2i(i-1,2))
		world.apply_research()

func to_dict() -> Dictionary:
	var data := {"depths":depths,"hematite_mined":hematite_mined,"focused_plots":focused_plots,"focused_plot":focused_plot,"ruin_recovered":ruin_recovered,"recovered_houses":recovered_houses,"omitted_houses":omitted_houses,"ruin_count":RUINS.size(),"factory_damage":factory_damage,"foundation_bricks":foundation_bricks,"refugees_arrived":refugees_arrived,"carts":carts}
	data["ruin_overgrowth"]=ruin_overgrowth
	data["station"]=station
	data["yards"]=yards
	data["expeditions"]=expeditions
	data["wrecks"]=wrecks
	data["dismantled"]=dismantled
	for site in FACTORIES.values():
		data[site.inventory]=self[site.inventory]
		data[site.surveys]=self[site.surveys]
	return data

func restore(value: Variant) -> void:
	var d:=DataSchema.dictionary(value)
	station=Station.restore(d.get("station"))
	yards=Restoration.restore(d.get("yards"))
	expeditions={}
	var trip:=DataSchema.dictionary(DataSchema.dictionary(d.get("expeditions")).get(str(Station.REGION_ID)))
	if int(trip.get("region",-1))==Station.REGION_ID and trip.has("members") and trip.has("point") and trip.has("arrived"):
		expeditions[str(Station.REGION_ID)]=trip
	focused_plots.clear()
	if d.get("focused_plots") is Array:
		for value_index in d.focused_plots:
			if not (value_index is int or value_index is float): continue
			var index:=int(DataSchema.number(value_index,-1))
			if index>=0 and index<100 and float(value_index)==index and index not in focused_plots: focused_plots.append(index)
		focused_plots.sort()
	else:
		var legacy:=int(DataSchema.number(d.get("focused_plot"),-1))
		if legacy>=0 and legacy<100: focused_plots.append(legacy)
	depths.fill(0)
	hematite_mined.fill(0)
	var saved:=DataSchema.array(d.get("depths"))
	for i in range(mini(100,saved.size())): depths[i]=maxi(0,int(DataSchema.number(saved[i])))
	var mined:=DataSchema.array(d.get("hematite_mined"))
	for i in range(mini(100,mined.size())):
		if depths[i]>=2: hematite_mined[i]=clampi(int(DataSchema.number(mined[i])),0,HEMATITE_PER_BLOCK-1)
	ruin_recovered=d.get("ruin_recovered")==true
	recovered_houses.clear()
	omitted_houses.clear()
	# JSON decodes IDs as floats. Only accept known, integral house IDs.
	for field in ["recovered_houses", "omitted_houses"]:
		var ids: Array[int] = recovered_houses if field == "recovered_houses" else omitted_houses
		for raw in DataSchema.array(d.get(field)):
			var value_id := DataSchema.number(raw, -1)
			var house_id := int(value_id)
			if value_id == house_id and house_id > 0 and RUINS.has(house_id) and house_id not in ids:
				ids.append(house_id)
	factory_damage.clear()
	ruin_overgrowth.clear()
	var vegetation := DataSchema.dictionary(d.get("ruin_overgrowth"))
	for id in RUINS:
		var key := str(id)
		if supports_overgrowth(id) and vegetation.get(key) is bool:
			ruin_overgrowth[key]=vegetation[key]
	foundation_bricks.clear()
	dismantled.clear()
	var appearances := DataSchema.dictionary(d.get("factory_damage"))
	for site in FACTORIES.values():
		Factory.restore(site,self,d)
		var level := DataSchema.number(appearances.get(str(site.id)))
		if level in [1.0,2.0]: factory_damage[str(site.id)] = int(level)
	var saved_wrecks:=DataSchema.dictionary(d.get("wrecks"))
	for id in District.wreck_ids():
		var saved_wreck:=DataSchema.dictionary(saved_wrecks.get(str(id))).duplicate()
		saved_wreck["dismantled"]=d.get("dismantled")
		Factory.restore(RUINS[id],self,saved_wreck)
	refugees_arrived=d.get("refugees_arrived")==true
	carts.clear()
	for entry in DataSchema.array(d.get("carts")):
		if not entry is Dictionary: continue
		var id:=int(DataSchema.number(entry.get("id"),-1))
		if id<0: continue
		var duplicate:=false
		for cart in carts:
			if int(cart.id)==id: duplicate=true
		if duplicate: continue
		var p:=DataSchema.array(entry.get("position"))
		if p.size()!=3: p=[0,0,0]
		var site:=DataSchema.vector2i_value(entry.get("site"))
		var mode:=DataSchema.string_value(entry.get("mode"),"manual")
		if mode not in ["site","manual","unload","substation","collect","yard","loading"]: mode="manual"
		var yard:=str(entry.get("yard",""))
		if mode=="yard" and not Restoration.SITES.has(yard): mode="manual"
		var cargo: Dictionary={}
		# Restore by weight, preserving heavy loads allowed under old unit limits.
		var capacity:=Carts.capacity(entry)
		var legacy_limit:int={"cart":50,"lorry":200}.get(entry.get("vehicle_kind","cart"),capacity)
		var free_weight:=float(capacity)
		# Before motor deck limits, up to 1,000 motors could travel in one
		# lorry. Preserve those loads across grades until they are unloaded.
		var units:=Carts.count(entry)
		var old_motors:bool=entry.get("vehicle_kind")=="lorry" and units>legacy_limit \
			and units<=capacity and Carts.compatible(entry,"motor")
		if units<=legacy_limit or old_motors:
			free_weight=maxf(free_weight,Carts.weight(entry))
		for good in DataSchema.dictionary(entry.get("cargo")):
			var base:=Carts.Inventory.good(good)
			if not Definitions.GOODS.has(base): continue
			var amount:=clampi(int(DataSchema.number(entry.cargo[good])),0,Definitions.units_that_fit(base,free_weight))
			cargo[good]=amount
			free_weight-=amount*Definitions.unit_weight(base)
		var vehicle_kind := str(entry.get("vehicle_kind", "cart"))
		if vehicle_kind not in ["pickup", "lorry", "wheelbarrow", "car"]: vehicle_kind = "cart"
		# Preserve parking positions in both arms of the expanded map.
		var x:=DataSchema.number(p[0])
		var z:=DataSchema.number(p[2])
		if not Definitions.on_map(Definitions.world_tile(Vector3(x,0,z))):
			var bounds:=Definitions.map_region()
			x=clampf(x,bounds.position.x*2+1,bounds.end.x*2-1)
			z=clampf(z,bounds.position.y*2+1,bounds.end.y*2-1)
		carts.append({"id":id,"vehicle_kind":vehicle_kind,"grade":clampi(int(DataSchema.number(entry.get("grade"),1)),1,4),"broken":entry.get("broken")==true,"driver":int(DataSchema.number(entry.get("driver"),-1)),"position":[x,0,z],"site":[site.x,site.y],"mode":mode,"yard":yard,"auto_haul":entry.get("auto_haul")==true,"body_good":str(entry.get("body_good","")),"cargo":cargo,"fuel_metres":clampf(DataSchema.number(entry.get("fuel_metres")),0,Carts.tank_metres(entry)),"distance_driven":maxf(0,DataSchema.number(entry.get("distance_driven")))})
		if entry.get("keep")==true: carts[-1].keep=true
		if mode=="loading":
			for key in ["store","leg","owed","clock","leave"]:
				if entry.has(key): carts[-1][key]=entry[key]
	revision+=1
