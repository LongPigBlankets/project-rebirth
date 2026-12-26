class_name SimulationSession
extends RefCounted
const TurretSlot = preload("res://scripts/data/g4_turret_slot.gd")
## Single owner of mutable state. Commands run serially between fixed steps.
const Snapshot=preload("res://scripts/world_snapshot.gd")
var _world:WorldState
var _snapshot:WorldSnapshot
# Only an uninterrupted, session-owned native step may reuse the journal.
# Commands and explicit publications validate arbitrary nested edits.
var _watched:Array[SettlerData]=[]
var _edits:Array[int]=[]
var _work_edits:Dictionary={}
var _step_publish:=false
var _source_core:RefCounted
var _source_epoch:=-1
const TerrainNavigation=preload("res://scripts/terrain_navigation.gd")
var _navigation: TerrainNavigation
var _nav_revision:=-1
var _commands:Array[Dictionary]=[]
var command_sequence:=0
var snapshot:WorldSnapshot:
	get: return _snapshot
func _init(world:WorldState=null) -> void:
	_world=world if world!=null else WorldState.new()
func create_map() -> void:
	_world.create_map()
	publish()
func publish() -> void:
	if _navigation==null or _nav_revision!=_world.navigation_revision:
		_navigation=_world.TerrainNavigation.new()
		_navigation.region=_world.navigation.region
		_navigation.expanded=_world.navigation.expanded
		_navigation.exterior_sites=_world.navigation.exterior_sites
		_navigation.exterior=_world.navigation.exterior.duplicate()
		_navigation.apron=_world.navigation.apron.duplicate()
		_navigation.cell_size=_world.navigation.cell_size
		_navigation.update()
		_navigation.diagonal_mode=AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		_navigation.configure(_world.terrain_heights)
		_navigation.set_walls(_world.navigation.walls)
		var region: Rect2i=_navigation.region
		for y in range(region.position.y,region.end.y):
			for x in range(region.position.x,region.end.x):
				# A fresh grid is clear, so only the blocked tiles are copied.
				if _world.navigation.grid.is_point_solid(Vector2i(x,y)): _navigation.set_point_solid(Vector2i(x,y))
		_nav_revision=_world.navigation_revision
	var core:=_world._core
	var can_track:bool=core!=null and core._prior.size()>=4*_world.settlers.size() and _world.needs_enabled
	var same_roster:bool=can_track and core==_source_core and _watched==_world.settlers and not _edits.has(-1)
	var incremental:bool=_step_publish and same_roster and _source_epoch==core.view_epoch and _snapshot!=null
	if not same_roster:
		for s in _watched:
			if is_same(s._view_edits,_edits): s._view_slot=-1
		_watched=[]
		_edits=[]
		_work_edits.clear()
		_work_edits={}
		_source_core=null
		if can_track and _world.settlers.all(func(s):return s.get_script()==SettlerData):
			_source_core=core
			_watched=_world.settlers.duplicate()
			for i in _watched.size():
				var s:=_watched[i]
				# A different session may have taken ownership of these resources.
				if s._view_slot>=0: s._view_edits.append(-1)
				s._view_slot=i
				s._view_edits=_edits
				s._view_work=_work_edits
				s._view_dirty=false
				s._view_data_dirty=false
	if _source_core!=null: _source_epoch=core.view_epoch
	_snapshot=Snapshot.new(_world,_navigation,_snapshot,_edits if incremental else null, _work_edits if incremental else null)
	_work_edits.clear()
	for slot in _edits:
		if slot>=0 and slot<_watched.size():
			_watched[slot]._view_dirty=false
			_watched[slot]._view_data_dirty=false
	_edits.clear()
	# A service may have changed a timer after movement. Revisit it on
	# the next publication so that it rejoins the packed clock columns.
	if _source_core!=null:
		for slot in _snapshot._timer_overrides: _watched[slot].changed_view()
# Include the unpublished fraction of a minute for smooth surface motion.
# The solver only ever sees completed simulation steps.
func water_clock() -> float:
	return _world.elapsed+_world.pending_seconds

func advance_real_seconds(delta:float,speed:float) -> void:
	var before:=_world.elapsed
	_world.advance_real_seconds(delta,speed)
	if _world.elapsed!=before:
		_step_publish=true
		publish()
		_step_publish=false
func save_to(path:String) -> Error: return _world.save_to(path)
func load_from(path:String) -> bool:
	var loaded:=WorldState.load_from(path)
	if loaded==null: return false
	_world=loaded
	_snapshot=null
	_commands.clear()
	_nav_revision=-1
	publish()
	return true
func submit(kind:String,args:Dictionary={}) -> Dictionary:
	if not _value_only(args): return {"ok":false,"id":-1,"message":"Commands accept values and entity IDs, never live objects."}
	# Commands contain values, not live entities. Copy at admission so callers
	# cannot change an accepted command through a retained Dictionary reference.
	_commands.append({"kind":kind,"args":args.duplicate(true)})
	var result:Dictionary={}
	while not _commands.is_empty():
		var command:Dictionary=_commands.pop_front()
		command_sequence+=1
		result=_execute(command.kind,command.args)
		DebugLog.write("INFO" if result.ok else "WARN","simulation_command",{"sequence":command_sequence,"kind":command.kind,"args":command.args,"ok":result.ok,"message":result.message},_world.elapsed)
	publish()
	return result
func _value_only(value:Variant) -> bool:
	if value is Object: return false
	if value is Dictionary:
		for key in value:
			if not _value_only(key) or not _value_only(value[key]): return false
	elif value is Array:
		for item in value:
			if not _value_only(item): return false
	return true
func _person(id:int) -> SettlerData:
	return _world.get_settler(id)
func _execute(kind:String,a:Dictionary) -> Dictionary:
	var s:=_person(int(a.get("settler",-1)))
	var b:=_world.get_building(int(a.get("building",-1)))
	var cart:Dictionary=_world.Carts.get_cart(_world,int(a.get("cart",-1)))
	var ok:=false
	var id:=-1
	var message:=""
	match kind:
		"appoint_lieutenant":
			if not a.has("settler"): return _world.Frontier.Station.result(false,"Choose a settler.")
			return _world.Frontier.Station.appoint(_world,int(a.settler))
		"send_expedition":
			return _world.Field.dispatch(_world,int(a.get("region",-1)),DataSchema.array(a.get("members")))
		"cancel_expedition":
			return _world.Field.cancel(_world,int(a.get("region",-1)))
		"field_talk":
			return _world.Field.talk(_world,int(a.get("region",-1)),str(a.get("action","")))
		"settle_dispute":
			return _world.Field.settle(_world,int(a.get("settler",-1)))
		"negotiate_bandit":
			return _world.combat.negotiate(_world,s,int(a.get("enemy",-1)))
		"attack":
			if s!=null: ok=_world.combat.order_attack(_world,s,int(a.get("enemy",-1)))
		"equip_combat":
			if s!=null: ok=_world.support.request_equipment(_world,s,str(a.get("good","")),int(a.get("grade",1)))
			message="Going to Armoury to collect equipment." if ok else "Needs available equipment, an accessible Armoury and a settler not busy meeting needs."
		"medical_visit":
			if s!=null and b!=null and b.kind in Definitions.MEDICAL_STATIONS: ok=_world.support.visit(_world,s,b,"medical")
		"rearm_trap":
			if b!=null and b.kind in Definitions.TRAPS and _world.usable_building(b): b.stats.sprung=false; ok=true
		"move":
			if s!=null: ok=_world.command_move(s,DataSchema.vector2i_value(a.get("tile")))
		"assign":
			var job:=str(a.get("job","Idle"))
			# Sending someone to the flats also gives them a bed there.
			if s!=null and job in ["Work","Rest"] and _world.Restoration.housing(b) and _world.usable_building(b): _world.Restoration.house(_world,b,[s])
			if b!=null and job=="Work" and b.worker_capacity()==0 and b.kind!="campfire" and _world.Access.sleep_capacity(b)==0 and not (Definitions.general_store(b.kind) and s!=null and s.carried_amount>0):
				message="This building doesn't need workers"
			elif s!=null:
				ok=_world.assign(s,job,int(a.get("building",-1)))
				if not ok: message="Cannot assign: all worker slots are filled, access is blocked, or the settler must be released from their cart."
		"assign_resource":
			if s!=null: ok=_world.assign_resource(s,int(a.get("resource",-1)))
		"pickup":
			if s!=null: ok=_world.assign_pickup(s,int(a.get("pile",-1)))
		"drink":
			if s!=null:
				s.hold_seconds=0
				_world.Needs.interrupt(_world,s,"water")
				message=s.activity
				ok=true
		"teleport":
			if s!=null and a.get("position") is Vector3: ok=_world.teleport(s,a.position)
		"steam_heat":
			var level:=int(a.get("level",-1))
			if b!=null and b.kind in _world.Industry.Thermal.BOILERS and level>=0 and level<=4:
				if level==0: b.stats.erase("steam_heat")
				else: b.stats.steam_heat=level
				ok=true
		"recovery_mode":
			if b!=null and b.kind==Definitions.HEAT_RECOVERY and a.get("output") in ["steam","hot_water"]:
				b.stats.recovery_mode=a.output
				ok=true
		"power_fuel":
			var token:=str(a.get("token",""))
			if b!=null and b.kind in Definitions.GAS_POWER_PLANTS and token in _world.TurbineBays.PENALTY:
				var disabled:Array=b.stats.get("disabled_fuels",[])
				disabled.erase(token)
				if not a.get("enabled",true): disabled.append(token)
				b.stats.disabled_fuels=disabled
				ok=true
		"place_building":
			var created:=_world.place_building(str(a.get("kind","")),DataSchema.vector2i_value(a.get("tile")),int(a.get("rotation",0)))
			ok=created!=null
			if ok: id=created.id
		"build_conveyor":
			var points:=DataSchema.array(a.get("points")).map(func(p): return DataSchema.vector2i_value(p))
			message=_world.ConveyorRoute.error(_world,str(a.get("kind","")),points)
			var laid:=_world.build_conveyor(str(a.get("kind","")),points) if message.is_empty() else []
			ok=not laid.is_empty()
			if ok: id=laid[-1]
		"build_enclosure":
			var r:=DataSchema.array(a.get("rect"))
			if r.size()==4:
				var rect:=Rect2i(int(r[0]),int(r[1]),int(r[2]),int(r[3]))
				message=_world.enclosure_error(str(a.get("kind","")),rect)
				id=_world.build_enclosure(str(a.get("kind","")),rect)
				ok=id>=0
			else: message="A hall needs a rectangle of tiles."
		"remove_enclosure":
			ok=_world.remove_enclosure(int(a.get("id",-1)))
		"place_poster":
			var side:=DataSchema.array(a.get("side"))
			if side.size()==2:
				message=_world.place_poster(int(a.get("hall",-1)),{"face":str(a.get("face","")),"side":[int(side[0]),int(side[1])],"at":int(a.get("at",-1))})
				ok=message.is_empty()
			else: message="A poster needs a wall or a slope to face."
		"remove_poster":
			ok=_world.remove_poster(int(a.get("hall",-1)),int(a.get("index",-1)))
		"fit_repair_attachment":
			ok=_world.Production.fit_attachment(_world,b)
		"split_share":
			ok=_world.Industry.Lines.Splitter.set_share(b,int(a.get("way",-1)),int(a.get("share",-1)))
		"manufacturing_dispatch":
			ok=_world.Manufacturing.Dispatch.select(_world,b,str(a.get("route","")))
		"second_recipe":
			if b!=null: ok=_world.Manufacturing.select_second(_world,b,str(a.get("recipe","")))
		"recipe":
			if b!=null: ok=_world.set_recipe(b,str(a.get("recipe","")))
		"edit_settler":
			if s!=null: ok=_edit_settler(s,a)
		"place_turret", "remove_turret":
			message = TurretSlot.change(b, kind == "place_turret")
			ok = message.is_empty()
		"host_manuals":
			ok=_world.Skills.Manuals.transfer(_world,b,str(a.get("domain","")))
			message="Manuals moved." if ok else "Choose a recovered subject and an operational workshop."
		"edit_building":
			if b!=null:
				match str(a.get("field","")):
					"display_name": b.display_name=str(a.get("value","")).left(40); ok=true
					"enabled": b.enabled=a.get("value")==true; ok=true
					"priority": b.priority=clampi(int(DataSchema.number(a.get("value"),5)),1,10); ok=true
					"condition": b.condition=clampf(DataSchema.number(a.get("value")),0,1); ok=true
					"hp": b.hp=clampf(DataSchema.number(a.get("value")),0,Definitions.BUILDING_TYPES[b.kind].max_hp); ok=true
		"focus_dig":
			ok=_world.frontier.toggle_plot(int(a.get("plot",-1))) if a.get("toggle")==true else _world.frontier.focus_plot(int(a.get("plot",-1)))
		"station_salvage":
			id=int(a.get("ruin",-1))
			var site:=_world.Frontier.salvage_site(id,_world.frontier.station)
			if site.is_empty() or cart.is_empty():
				return _world.Frontier.Station.result(false,"Choose a salvage site and vehicle.")
			var surveyed:Array=_world.Frontier.Factory.surveys(site,_world.frontier)
			if surveyed.is_empty() or not _world.Frontier.Factory.parked(site,_world,cart):
				return _world.Frontier.Station.result(false,"Survey a section and park a staffed vehicle first.")
			var bay:=_world.Frontier.Station.dock(_world.frontier.station)
			if _world.navigation.get_id_path(Definitions.world_tile(_world.Carts.position(cart)),bay).is_empty():
				return _world.Frontier.Station.result(false,"No route to the substation bay.")
			var load_args:={"cart":cart.id,"section":surveyed[0],"all":true,"substation":true}
			var loaded:=_world.Frontier.Factory.collect(site,_world,load_args,null,cart)
			if not loaded.ok: return _world.Frontier.Station.result(false,loaded.message)
			return _world.Frontier.Station.dispatch(_world,cart)
		"yard_vehicle": return _world.Restoration.dispatch(_world,str(a.get("yard","")),cart)
		"yard_equipment": return _world.Restoration.load_equipment(_world,str(a.get("yard","")),cart)
		"yard_delivery": return _world.Restoration.errand(_world,str(a.get("yard","")),s,_world.Restoration.DELIVERY)
		"yard_search": return _world.Restoration.errand(_world,str(a.get("yard","")),s,_world.Restoration.SEARCH)
		"restore_module": return _world.Restoration.start(_world,b)
		"restore_crew": return _world.Restoration.send_crew(_world,b)
		"house": return _world.Restoration.house(_world,b,[s] if s!=null else [])
		"house_miners": return _world.Restoration.house(_world,b,_world.Restoration.miners(_world,b) if _world.Restoration.housing(b) else [])
		"insulate": return _world.Needs.Rest.insulate(_world,b)
		"heating": return _world.Needs.Rest.set_heating(_world,b,str(a.get("source","")))
		"evict": return _world.Restoration.evict(_world,b,int(a.get("settler",-1)))
		"load_vehicle": return _world.Industry.Loose.dispatch(_world,b,cart)
		"station_vehicle": return _world.Frontier.Station.dispatch(_world,cart)
		"station_delivery": return _world.Frontier.Station.send(_world,s,-1)
		"station_repair": return _world.Frontier.Station.send(_world,s,int(a.get("role",-2)))
		"station_start_repair": return _world.Frontier.Station.start_repair(_world.frontier.station)
		"ruin_overgrowth":
			id = int(a.get("ruin",-1))
			if _world.Frontier.supports_overgrowth(id) and id not in _world.frontier.omitted_houses and a.get("enabled") is bool:
				_world.frontier.ruin_overgrowth[str(id)] = a.enabled
				ok=true
		"factory_damage":
			id = int(a.get("ruin",-1))
			var level := int(a.get("level",-1))
			if _world.Frontier.FACTORIES.has(id) and id not in _world.frontier.omitted_houses and level in [0,1,2]:
				_world.frontier.factory_damage[str(id)] = level
				ok=true
		"shop_collect", "factory_collect":
			var ruin_id := _world.Frontier.Shop.ID if kind=="shop_collect" else int(a.get("ruin",-1))
			var site:=_world.Frontier.salvage_site(ruin_id,_world.frontier.station)
			if not site.is_empty():
				return _world.Frontier.Factory.collect(site,_world,a,s,cart)
			message="Unknown salvage site."
		"factory_dismantle":
			var target:=_world.Frontier.salvage_site(int(a.get("ruin",-1)),_world.frontier.station)
			if not target.is_empty():
				return _world.Frontier.Factory.dismantle(target,_world,str(a.get("section","")),s)
			message="Unknown salvage site."
		"recover_ruin":
			if s!=null: ok=_world.frontier.recover_ruin(_world,s,int(a.get("ruin",0)),str(a.get("section","")))
		"cart_salvage":
			if s!=null and not cart.is_empty(): ok=_world.Carts.assign_salvage(_world,cart,s)
			message="Walking to dismantle the broken pickup for 30 Metal Scrap." if ok else "This vehicle cannot be salvaged, or the settler cannot reach it."
		"cart_driver":
			if s!=null and not cart.is_empty(): ok=_world.Carts.assign_driver(_world,cart,s)
		"cart_deliver":
			if s!=null and not cart.is_empty():
				ok=_world.Carts.assign_delivery(_world,cart,s)
				if not ok and not _world.Carts.compatible(cart,s.carried_good): message=_world.Carts.UNLOAD_FIRST
			if message.is_empty(): message="Taking goods to vehicle." if ok else "Cannot deliver to this vehicle."
		"cart_release":
			if not cart.is_empty(): _world.Carts.release(_world,cart); ok=true
		"cart_unload":
			if not cart.is_empty():
				_world.Carts.cancel_load(_world,cart)
				cart.mode="unload"
				ok=true
		"cart_order":
			if not cart.is_empty(): ok=_world.Carts.order(_world,cart,DataSchema.vector2i_value(a.get("tile")),a.get("site")==true)
		"mining_equipment":
			ok=_world.Frontier.install_equipment(_world,b,a.get("install",true)==true)
		"store_duty":
			ok=_world.Keepers.set_duty(b,str(a.get("duty","")),str(a.get("good","")))
		"loose_store_good":
			ok=_world.Industry.Loose.set_good(b,str(a.get("good","")))
		"ventilation_engine":
			ok=_world.Industry.install_engine(_world,b,a.get("install",true)==true)
		"cheat":
			message=preload("res://scripts/cheats.gd").execute(_world,str(a.get("command","")))
			ok=not message.begins_with("Unknown") and not message.begins_with("Error:")
	return {"ok":ok,"id":id,"message":message}
func _edit_settler(s:SettlerData,a:Dictionary) -> bool:
	var field:=str(a.get("field",""))
	var value:Variant=a.get("value")
	match field:
		"display_name": s.display_name=str(value).left(40)
		"happiness","health": s.set(field,clampf(DataSchema.number(value),-10,10))
		"hot_water_access","entertainment_access": s.set(field,clampf(DataSchema.number(value),0,1))
		"warmth","pollution","disease": s.health_components[field]=clampf(DataSchema.number(value),0,1)
		"carried_good":
			if str(value)!=s.carried_good:
				if not s.can_carry(str(value)): return false
				s.cheat_cargo=false
			s.carried_good=str(value)
			s.carried_grade=1
			s.carried_amount=mini(s.carried_amount,s.cargo_capacity())
		"carried_amount":
			s.carried_amount=clampi(int(DataSchema.number(value)),0,s.cargo_capacity())
			if s.carried_amount==0: s.cheat_cargo=false
		_: return false
	return true
