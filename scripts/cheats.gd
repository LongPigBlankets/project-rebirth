extends RefCounted
## Deliberately allowlisted game cheats, never shell commands or evaluated code.
const COMMANDS={"unlock all":"Unlock every research topic. Does not grant goods or settler skills."}
const MAX_QUANTITY:=1000000
const MAX_SETTLERS:=100
static func execute(world,command: String) -> String:
	var normalized: String=" ".join(command.replace("\t"," ").replace("\n"," ").strip_edges().to_lower().split(" ",false))
	if normalized=="help": return "unlock all — "+COMMANDS["unlock all"]+"\nadd <good ID or name> [quantity] — Spawn a pickup pile by the tent, or bridge. Quantity defaults to 1 (maximum 1,000,000). Building-only Heat and Carbon cannot be spawned as piles.\nspawn settler [count] — Spawn settlers near the tent or bridge. Default 1; maximum 100 per command.\nspawn enemies [count] — Unarmed attackers at the map edge; default 1, maximum 100.\nExamples: add hematite · add wood 5 · spawn settler 10"
	if normalized=="spawn enemies" or normalized.begins_with("spawn enemies "):
		var args:=normalized.trim_prefix("spawn enemies").strip_edges()
		if not args.is_empty() and (not args.is_valid_int() or args.length()>3): return "Error: use spawn enemies [1–100]."
		var count:=1 if args.is_empty() else int(args)
		return "Spawned %d unarmed enemies at the map edge."%count if world.combat.spawn_enemies(world,count) else "Error: count must be 1–100 and enough reachable map-edge ground must be available."
	if normalized=="spawn settler" or normalized.begins_with("spawn settler "): return _spawn_settlers(world,normalized.trim_prefix("spawn settler").strip_edges())
	if normalized=="add" or normalized.begins_with("add "): return _add(world,normalized.trim_prefix("add").strip_edges())
	if normalized!="unlock all": return "Unknown command. Type help for available cheats."
	world.research.cheat_unlock_all=true
	world.apply_research()
	DebugLog.write("CHEAT","cheat_executed",{"command":normalized},world.elapsed)
	return "All research unlocked. Goods, skills and construction costs are unchanged. Saved with this settlement."

static func _alias(value: String) -> String:
	return " ".join(value.to_lower().strip_edges().trim_prefix('"').trim_suffix('"').replace("_"," ").replace("-"," ").split(" ",false))

static func resolve_good(value: String) -> String:
	var wanted:=_alias(value)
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
		return "Error: unknown or ambiguous good '%s'. Use its resource-panel name or ID (e.g. hematite, basic_tools)."%name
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

static func spawn_location(world) -> Dictionary:
	for kind in ["tent","bridge"]:
		for building in world.buildings:
			if building.kind!=kind or not world.usable_building(building): continue
			var anchors: Array[Vector2i]=[]
			if kind=="tent":
				var outward: Vector2i=[Vector2i.DOWN,Vector2i.RIGHT,Vector2i.UP,Vector2i.LEFT][building.quarter_turns%4]
				anchors.append(building.entrance_tile()+outward)
			else:
				var horizontal: bool=building.quarter_turns%2==0
				anchors.append(building.tile+(Vector2i(-1,0) if horizontal else Vector2i(0,-1)))
				anchors.append(building.tile+(Vector2i(6,0) if horizontal else Vector2i(0,6)))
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
