extends RefCounted
## Deliberately allowlisted game cheats, never shell commands or evaluated code.
const COMMANDS={"unlock all":"Unlock every research topic. Does not grant goods or settler skills.","steel mill":"Build a roofed steel mill on the nearest clear, level ground: the steelworks in a steel hall, with the ventilation and exhaust chimneys outside. Free. Needs Steelmaking."}
const Enclosures=preload("res://scripts/enclosures.gd")
## The documented steelworks (docs/graded-tools-and-steelworks.md, chamber at 40,30) and
## the hall round it (docs/enclosures.md), each module's tile from the hall's corner: the
## ventilation and the exhaust chimneys stand outside the east wall.
const MILL:=[["process_chamber",Vector2i(4,4)],["heat_source",Vector2i(1,5)],["carbon_feeder",Vector2i(5,1)],["rudimentary_ventilation",Vector2i(9,5)],["casting_mould",Vector2i(5,9)],["cooling",Vector2i(5,12)],["exhaust_chimneys",Vector2i(9,2)]]
const MILL_HALL:=Vector2i(9,15)
const MILL_HOME:=Vector2i(36,26)
const NO_SITE:=Vector2i(-9999,-9999)
const MAX_QUANTITY:=1000000
const MAX_SETTLERS:=100
static func execute(world,command: String) -> String:
	var normalized: String=" ".join(command.replace("\t"," ").replace("\n"," ").strip_edges().to_lower().split(" ",false))
	if normalized=="help": return "unlock all — "+COMMANDS["unlock all"]+"\nadd <good ID or name> [quantity] — Spawn a pickup pile by the tent, or bridge. Quantity defaults to 1 (maximum 1,000,000). Building-only Heat and Carbon cannot be spawned as piles.\nspawn settler [count] — Spawn settlers near the tent or bridge. Default 1; maximum 100 per command.\nspawn wheelbarrow — Place a hand-pushed wheelbarrow near camp.\nspawn lorry — Place a driveable flatbed on clear ground near camp.\nspawn crane — Place a G3 tower crane near camp.\nspawn enemies [count] — Unarmed attackers at the map edge; default 1, maximum 100.\nsteel mill — "+COMMANDS["steel mill"]+"\nExamples: add hematite · add wood 5 · spawn settler 10"
	if normalized=="spawn enemies" or normalized.begins_with("spawn enemies "):
		var args:=normalized.trim_prefix("spawn enemies").strip_edges()
		if not args.is_empty() and (not args.is_valid_int() or args.length()>3): return "Error: use spawn enemies [1–100]."
		var count:=1 if args.is_empty() else int(args)
		return "Spawned %d unarmed enemies at the map edge."%count if world.combat.spawn_enemies(world,count) else "Error: count must be 1–100 and enough reachable map-edge ground must be available."
	if normalized=="spawn settler" or normalized.begins_with("spawn settler "): return _spawn_settlers(world,normalized.trim_prefix("spawn settler").strip_edges())
	if normalized=="spawn wheelbarrow":
		var spot:=spawn_location(world)
		if spot.is_empty(): return "Error: no accessible dry ground near a tent or bridge."
		world.Carts.create(world,spot.tile,"wheelbarrow")
		return "Spawned wheelbarrow "+spot.description+"."
	if normalized in ["spawn lorry","spawn crane"]: return _spawn_machine(world,normalized=="spawn crane")
	if normalized=="add" or normalized.begins_with("add "): return _add(world,normalized.trim_prefix("add").strip_edges())
	if normalized=="steel mill": return _steel_mill(world)
	if normalized!="unlock all": return "Unknown command. Type help for available cheats."
	world.research.cheat_unlock_all=true
	world.apply_research()
	DebugLog.write("CHEAT","cheat_executed",{"command":normalized},world.elapsed)
	return "All research unlocked. Goods, skills and construction costs are unchanged. Saved with this settlement."

static func _alias(value: String) -> String:
	return " ".join(value.to_lower().strip_edges().trim_prefix('"').trim_suffix('"').replace("_"," ").replace("-"," ").split(" ",false))

static func resolve_good(value: String) -> String:
	var wanted:=_alias(value)
	if wanted in ["tools","basic tools"]: return "tool"
	var matches: Array[String]=[]
	# Exact IDs win over any future conflicting display names.
	if Definitions.GOODS.has(value.to_lower()): return value.to_lower()
	for id in Definitions.GOODS:
		var good: Dictionary=Definitions.GOODS[id]
		if wanted==_alias(id) or wanted==_alias(str(good.get("name",""))) or wanted==_alias(str(good.get("display_name",""))): matches.append(id)
	return matches[0] if matches.size()==1 else ""

static func _add(world,args: String) -> String:
	if args.is_empty(): return "Error: use add <good ID or name> [quantity]. Example: add wood 5"
	var tokens: PackedStringArray=args.split(" ",false)
	var quantity:=1
	var name:=args
	if tokens[-1].is_valid_int():
		if tokens[-1].length()>8: return "Error: quantity must be a whole number from 1 to 1,000,000."
		quantity=int(tokens[-1])
		name=" ".join(tokens.slice(0,-1))
		if quantity<1 or quantity>MAX_QUANTITY: return "Error: quantity must be a whole number from 1 to 1,000,000."
	var good:=resolve_good(name)
	if good.is_empty():
		if tokens.size()>1 and not resolve_good(" ".join(tokens.slice(0,-1))).is_empty(): return "Error: quantity must be a whole number from 1 to 1,000,000."
		return "Error: unknown or ambiguous good '%s'. Use its resource-panel name or ID (e.g. hematite, tool)."%name
	var destination:=spawn_location(world)
	if Definitions.building_only(good): return "Error: %s is building-only. Produce it at its source module; it cannot be spawned or hauled as a pickup pile."%Definitions.GOODS[good].name
	if destination.is_empty(): return "Error: no accessible dry ground near a tent or bridge. Build one or clear its entrance first."
	world.drop_goods(good,quantity,destination.tile,true)
	DebugLog.write("CHEAT","goods_spawned",{"good":good,"quantity":quantity,"cell":[destination.tile.x,destination.tile.y]},world.elapsed)
	return "Added %d %s in a pickup pile %s. Select a settler and right-click the pile."%[quantity,Definitions.GOODS[good].name,destination.description]

static func _spawn_settlers(world,args: String) -> String:
	var count:=1
	if not args.is_empty():
		if not args.is_valid_int() or args.length()>3: return "Error: use spawn settler [count], a whole number from 1 to 100."
		count=int(args)
		if count<1 or count>MAX_SETTLERS: return "Error: count must be a whole number from 1 to 100."
	var location:=spawn_location(world)
	if location.is_empty(): return "Error: no reachable spawning area near a tent or bridge."
	var anchor: Vector2i=location.tile
	var positions: Array[Vector2i]=[]
	for radius in range(21):
		if positions.size()==count: break
		for y in range(-radius,radius+1):
			for x in range(-radius,radius+1):
				if positions.size()==count: break
				if maxi(absi(x),absi(y))!=radius: continue
				var tile:=anchor+Vector2i(x,y)
				if not world.walkable(tile): continue
				var point:=Definitions.tile_center(tile)
				var blocked:=false
				for s in world.settlers:
					if s.inside_building<0 and (s.position.distance_to(point)<1.5 or s.work_tile==tile): blocked=true; break
				for b in world.buildings:
					if tile in b.entry_tiles(): blocked=true; break
				for cart in world.frontier.carts:
					if world.Carts.position(cart).distance_to(point)<2: blocked=true; break
				if blocked or world.navigation.get_id_path(anchor,tile).is_empty(): continue
				positions.append(tile)
	if positions.size()<count: return "Error: not enough clear, reachable ground for %d settlers. No settlers spawned."%count
	var ids: Array=[]
	for tile in positions:
		var s:=SettlerData.new()
		s.id=world.next_id; world.next_id+=1
		s.display_name="Settler %d"%s.id
		s.position=Definitions.tile_center(tile)
		s.home_cell=world.depot
		s.needs_day=world.day_index(); s.last_eaten_day=world.day_index()
		world.settlers.append(s); ids.append(s.id)
	world.apply_research()
	DebugLog.write("CHEAT","settlers_spawned",{"count":count,"ids":ids},world.elapsed)
	return "Spawned %d settler%s %s."%[count,"" if count==1 else "s",location.description]

static func _spawn_machine(world,crane: bool) -> String:
	var anchor: Vector2i = world.depot
	if not world.walkable(anchor):
		var location := spawn_location(world)
		if location.is_empty(): return "Error: no reachable spawning area near the camp."
		anchor = location.tile
	# Allow clearance around the 6 m crane base or the 16 m flatbed.
	var half := Vector2i(2,2) if crane else Vector2i(1,4)
	for radius in range(17):
		for y in range(-radius, radius + 1):
			for x in range(-radius, radius + 1):
				if maxi(absi(x), absi(y)) != radius: continue
				var tile := anchor + Vector2i(x, y)
				var area := Rect2i(tile-half,2*half+Vector2i.ONE)
				if not _machine_space_clear(world, area, tile, crane): continue
				if world.navigation.get_id_path(anchor, tile).is_empty(): continue
				if crane:
					world.drop_goods("construction_equipment",1,tile,true,3)
					return "Spawned tower crane at tile %d, %d." % [tile.x,tile.y]
				var cart: Dictionary = world.Carts.create(world, tile, "lorry")
				DebugLog.write("CHEAT", "lorry_spawned", {"cart": cart.id, "cell": [tile.x, tile.y]}, world.elapsed)
				return "Spawned lorry at tile %d, %d." % [tile.x, tile.y]
	return "Error: no clear, reachable ground for the %s near the camp." % ("crane" if crane else "lorry")

static func _machine_space_clear(world, area: Rect2i, tile: Vector2i, crane: bool) -> bool:
	if area.has_point(world.depot): return false
	for pile in world.ground_goods:
		if pile.quantity<=0: continue
		if pile.good=="construction_equipment" and pile.get("grade",1)==3:
			if area.grow(1).has_point(pile.cell): return false
		elif crane and area.has_point(pile.cell): return false
	var level: float = world.Elevation.level(world.terrain_heights, tile)
	for y in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var cell := Vector2i(x, y)
			if not world.walkable(cell) or world.water_tiles.has(cell): return false
			if not is_equal_approx(world.Elevation.level(world.terrain_heights, cell), level): return false
	for s in world.settlers:
		if s.inside_building < 0 and area.has_point(Definitions.world_tile(s.position)): return false
	for b in world.buildings:
		for entry in b.entry_tiles():
			if area.has_point(entry): return false
	for cart in world.frontier.carts:
		var other := Definitions.world_tile(world.Carts.position(cart))
		if area.grow(4).has_point(other): return false
	return true

static func spawn_location(world) -> Dictionary:
	for kind in ["tent","bridge","bridge_g2","bridge_g3","bridge_g4"]:
		for building in world.buildings:
			if building.kind!=kind or not world.usable_building(building): continue
			var anchors: Array[Vector2i]=[]
			if kind=="tent":
				var outward: Vector2i=[Vector2i.DOWN,Vector2i.RIGHT,Vector2i.UP,Vector2i.LEFT][building.quarter_turns%4]
				anchors.append(building.entrance_tile()+outward)
			else:
				var horizontal: bool=building.quarter_turns%2==0
				anchors.append(building.tile+(Vector2i(-1,0) if horizontal else Vector2i(0,-1)))
				anchors.append(building.tile+(Vector2i(building.footprint().x,0) if horizontal else Vector2i(0,building.footprint().y)))
				anchors.sort_custom(func(a,b): return a.distance_squared_to(world.depot)<b.distance_squared_to(world.depot))
			for anchor in anchors:
				for radius in range(4):
					for y in range(-radius,radius+1):
						for x in range(-radius,radius+1):
							if maxi(absi(x),absi(y))!=radius: continue
							var tile:=anchor+Vector2i(x,y)
							if not world.walkable(tile) or world.water_tiles.has(tile): continue
							var occupied:=false
							for b in world.buildings:
								if Rect2i(b.tile,b.footprint()).has_point(tile) or tile in b.entry_tiles(): occupied=true
							if occupied: continue
							var reachable: bool=world.settlers.is_empty()
							for s in world.settlers:
								var from:=Definitions.world_tile(s.position)
								if s.inside_building>=0:
									var shelter=world.get_building(s.inside_building)
									if shelter!=null: from=shelter.entrance_tile()
								if world.walkable(from) and not world.navigation.get_id_path(from,tile).is_empty():
									reachable=true
									break
							if reachable: return {"tile":tile,"description":"in front of the tent" if kind=="tent" else "beside the bridge"}
	return {}

static func _steel_mill(world) -> String:
	if not world.research.unlocked("steelmaking"): return "Error: the steel hall needs Steelmaking. Research it first, or enter unlock all."
	var origin:=mill_site(world)
	if origin==NO_SITE: return "Error: no clear, dry, level ground near the camp for a steel mill (15 × 19 tiles with its margin). Clear some land and try again."
	for part in MILL:
		var error: String=world.placement_error(part[0],origin+part[1],0,-1,true)
		if not error.is_empty(): return "Error: %s cannot stand at %d, %d: %s"%[Definitions.BUILDINGS[part[0]].name,origin.x+part[1].x,origin.y+part[1].y,error]
	for part in MILL: world.place_building(part[0],origin+part[1],0,true)
	world.industry.rebuild(world)
	var hall: int=world.build_enclosure("steel_hall",Rect2i(origin,MILL_HALL),true)
	DebugLog.write("CHEAT","steel_mill_built",{"origin":[origin.x,origin.y],"hall":hall},world.elapsed)
	if hall<0: return "Error: the steelworks stand at %d, %d, but its hall could not: %s"%[origin.x,origin.y,world.enclosure_error("steel_hall",Rect2i(origin,MILL_HALL),true)]
	return "Built a steel mill at tiles %d, %d: heat source, process chamber, carbon feeder, casting mould and cooling under a 9 × 15 steel hall, the ventilation and exhaust chimneys outside. It needs workers; nothing was charged."%[origin.x,origin.y]

## The corner of the nearest site for the mill, from the documented one outward, where it
## and a two-tile margin round it lie on clear, dry, level ground inside the map; NO_SITE if
## there is none within 40 tiles.
static func mill_site(world) -> Vector2i:
	var zone:=Rect2i(Vector2i.ZERO,MILL_HALL)
	for part in MILL: zone=zone.merge(Rect2i(part[1],Definitions.BUILDINGS[part[0]].size))
	zone=zone.grow(2)
	var blocked:={}
	for b in world.buildings:
		var r:=Rect2i(b.tile,b.footprint()).grow(1)
		for y in range(r.position.y,r.end.y):
			for x in range(r.position.x,r.end.x): blocked[Vector2i(x,y)]=true
	for r in world.resources:
		if int(r.quantity)>0: blocked[r.cell]=true
	var offsets:=[]
	for dy in range(-40,41,2):
		for dx in range(-40,41,2): offsets.append(Vector2i(dx,dy))
	offsets.sort_custom(func(a: Vector2i,b: Vector2i) -> bool: return a.length_squared()<b.length_squared())
	for offset in offsets:
		var origin: Vector2i=MILL_HOME+offset
		if _clear_site(world,Rect2i(zone.position+origin,zone.size),blocked): return origin
	return NO_SITE

static func _clear_site(world,area: Rect2i,blocked: Dictionary) -> bool:
	if not world.navigation.region.encloses(area) or area.intersects(Enclosures.ANNEX) or area.has_point(world.depot): return false
	if area.intersects(Enclosures.Frontier.PATCH_TILES) or Enclosures.Frontier.overlaps_ruin(area,world.frontier.omitted_houses): return false
	for bridge in world.fixed_bridges:
		if area.intersects(bridge.rect): return false
	for hall in world.enclosures:
		if Enclosures.rect(hall).grow(1).intersects(area): return false
	var level:=Enclosures.Elevation.level(world.terrain_heights,area.position)
	for y in range(area.position.y,area.end.y):
		for x in range(area.position.x,area.end.x):
			var tile:=Vector2i(x,y)
			if blocked.has(tile) or world.water_tiles.has(tile) or Enclosures.NorthSwamp.boggy(tile): return false
			if absf(Enclosures.Elevation.level(world.terrain_heights,tile)-level)>0.01: return false
	return true
