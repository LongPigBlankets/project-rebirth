class_name SimulationSession
extends RefCounted
## Single owner of mutable state. Commands run serially between fixed steps.
const Snapshot=preload("res://scripts/world_snapshot.gd")
var _world:WorldState
var _snapshot:WorldSnapshot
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
	_world.GameWater.enable(_world)
	publish()
func publish() -> void:
	if _navigation==null or _nav_revision!=_world.navigation_revision:
		_navigation=_world.TerrainNavigation.new()
		_navigation.region=_world.navigation.region
		_navigation.cell_size=_world.navigation.cell_size
		_navigation.update()
		_navigation.diagonal_mode=AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		_navigation.configure(_world.terrain_heights)
		var region: Rect2i=_navigation.region
		for y in range(region.position.y,region.end.y):
			for x in range(region.position.x,region.end.x):
				_navigation.set_point_solid(Vector2i(x,y),_world.navigation.is_point_solid(Vector2i(x,y)))
		_nav_revision=_world.navigation_revision
	_snapshot=Snapshot.new(_world,_navigation)
func advance_real_seconds(delta:float,speed:float) -> void:
	var before:=_world.elapsed
	_world.advance_real_seconds(delta,speed)
	if _world.elapsed!=before: publish()
func save_to(path:String) -> Error: return _world.save_to(path)
func load_from(path:String) -> bool:
	var loaded:=WorldState.load_from(path)
	if loaded==null: return false
	_world=loaded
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
	for s in _world.settlers:
		if s.id==id: return s
	return null
func _execute(kind:String,a:Dictionary) -> Dictionary:
	var s:=_person(int(a.get("settler",-1)))
	var b:=_world.get_building(int(a.get("building",-1)))
	var cart:Dictionary=_world.Carts.get_cart(_world,int(a.get("cart",-1)))
	var ok:=false
	var id:=-1
	var message:=""
	match kind:
		"water_dam_place":
			message=preload("res://scripts/water/river_dams.gd").place(_world,a); ok=message.is_empty()
		"water_dam_change":
			message=preload("res://scripts/water/river_dams.gd").change(_world,int(a.get("dam",-1)),str(a.get("action","")),int(a.get("height",0))); ok=message.is_empty()
		"water_pump_source":
			if b!=null and b.kind=="pump" and a.get("source") in ["auto","river","groundwater"]: b.stats.water_source=a.source; ok=true
		"hydro_upgrade":
			message=preload("res://scripts/water/hydro_power.gd").upgrade(_world,b); ok=message.is_empty()
		"hydro_heights":
			if b!=null and b.kind in ["hydro_turbine","kaplan_turbine"]:
				var H=preload("res://scripts/water/hydro_power.gd")
				H.defaults(_world,b)
				var previous:Dictionary=b.hydro_connections.duplicate(true)
				var input:Variant=a.get("input"); var output:Variant=a.get("output")
				if H.Connections.numeric(input) and H.Connections.numeric(output) and not previous.is_empty():
					message=b.set_hydro_heights(input,output,previous.bed_local_y,int(a.get("revision",previous.revision)))
					if message.is_empty(): message=H.connection_error(_world,b)
					ok=message.is_empty()
					if not ok: b.hydro_connections=previous
					else: _world.industry.dirty=true
		"water_enable":
			ok=_world.GameWater.enable(_world)
			message="Dynamic river enabled." if ok else "Dynamic river is already enabled."
		"water_rain":
			var value: Variant=a.get("mm_hour")
			if _world.surface_water!=null and (value is int or value is float) and is_finite(value) and value>=0 and value<=120:
				_world.surface_water.rain_mps=float(value)/3600000; _world.water_revision+=1; ok=true
		"water_earthwork":
			var value: Variant=a.get("delta")
			if (value is int or value is float) and is_finite(value): ok=_world.GameWater.edit(_world,DataSchema.vector2i_value(a.get("tile")),float(value))
			message="River-bank terrain updated." if ok else "Choose an unoccupied river-corridor cell and a half-metre adjustment."
		"attack":
			if s!=null: ok=_world.combat.order_attack(_world,s,int(a.get("enemy",-1)))
		"equip_combat":
			if s!=null: ok=_world.support.request_equipment(_world,s,str(a.get("good","")),int(a.get("grade",1)))
			message="Going to Armoury to collect equipment." if ok else "Needs available equipment, an accessible Armoury and a settler not busy meeting needs."
		"medical_visit":
			if s!=null and b!=null and b.kind=="medical_station": ok=_world.support.visit(_world,s,b,"medical")
		"rearm_trap":
			if b!=null and b.kind=="trap" and _world.usable_building(b): b.stats.sprung=false; ok=true
		"move":
			if s!=null: ok=_world.command_move(s,DataSchema.vector2i_value(a.get("tile")))
		"assign":
			var job:=str(a.get("job","Idle"))
			if b!=null and job=="Work" and b.worker_capacity()==0 and _world.Access.sleep_capacity(b)==0 and b.kind!="campfire" and not (b.kind=="storage" and s!=null and s.carried_amount>0):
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
		"place_building":
			var created:=_world.place_building(str(a.get("kind","")),DataSchema.vector2i_value(a.get("tile")),int(a.get("rotation",0)),false,int(a.get("wall_tiers",1)),int(a.get("wall_angle",0)))
			ok=created!=null
			if ok: id=created.id
		"recipe":
			if b!=null: ok=_world.set_recipe(b,str(a.get("recipe","")))
		"edit_settler":
			if s!=null: ok=_edit_settler(s,a)
		"edit_building":
			if b!=null:
				match str(a.get("field","")):
					"display_name": b.display_name=str(a.get("value","")).left(40); ok=true
					"enabled": b.enabled=a.get("value")==true; ok=true
					"priority": b.priority=clampi(int(DataSchema.number(a.get("value"),3)),1,5); ok=true
					"condition": b.condition=clampf(DataSchema.number(a.get("value")),0,1); ok=true
					"hp": b.hp=clampf(DataSchema.number(a.get("value")),0,Definitions.BUILDING_TYPES[b.kind].max_hp); ok=true
		"start_mine_survey":
			var host := _world.get_building(int(a.get("host", a.get("building", -1))))
			ok = preload("res://scripts/mine_survey.gd").start(_world, b, host)
			message = "Geological survey started." if ok else "Survey unavailable. Check the station, its range and any survey already underway."
		"set_iron_workings":
			if preload("res://scripts/iron_pit.gd").office(b) and _world.usable_building(b):
				_world.frontier.iron_seams = 63 if a.get("all") == true else 1
				ok = true
				message = "Working all available seams." if a.get("all") == true else "Working the first seam."
		"set_iron_seam":
			ok=preload("res://scripts/iron_pit.gd").set_seam(_world,b,int(a.get("seam",-1)),a.get("enabled")==true)
		"clear_east_working":
			message = _world.frontier.assign_clearance(_world, b)
			ok = message.is_empty()
			if ok: message = "Clearance assigned to this yard."
		"focus_dig":
			ok=_world.frontier.toggle_plot(int(a.get("plot",-1))) if a.get("toggle")==true else _world.frontier.focus_plot(int(a.get("plot",-1)))
		"recover_ruin":
			if s!=null: ok=_world.frontier.recover_ruin(_world,s)
		"collect_loadout":
			if b!=null and b.kind=="haulage_loadout_g1" and _world.usable_building(b) and not cart.is_empty():ok=_world.Carts.order(_world,cart,_world.Carts.dock_cell(b),true)
			message="Vehicle heading to the loading bay." if ok else "Assign a driver and keep the loading bay reachable."
		"deploy_lorry":
			ok=_world.Carts.deploy_lorry(_world,b)
			message="Lorry deployed." if ok else "Requires one Truck in stock and a clear vehicle bay."
		"cart_salvage":
			if s!=null and not cart.is_empty(): ok=_world.Carts.assign_salvage(_world,cart,s)
			message="Walking to dismantle the broken pickup for 30 Scrap." if ok else "This vehicle cannot be salvaged, or the settler cannot reach it."
		"cart_driver":
			if s!=null and not cart.is_empty(): ok=_world.Carts.assign_driver(_world,cart,s)
		"cart_deliver":
			if s!=null and not cart.is_empty(): ok=_world.Carts.assign_delivery(_world,cart,s)
		"cart_release":
			if not cart.is_empty(): _world.Carts.release(_world,cart); ok=true
		"cart_unload":
			if not cart.is_empty(): cart.mode="unload"; ok=true
		"cart_order":
			if not cart.is_empty(): ok=_world.Carts.order(_world,cart,DataSchema.vector2i_value(a.get("tile")),a.get("site")==true)
		"ventilation_engine":
			ok=_world.Industry.install_engine(_world,b,a.get("install",true)==true)
		"connect_furnaces":
			if b!=null: ok=_world.frontier.connect_furnaces(_world,b,int(a.get("source",-1)),int(a.get("destination",-1)))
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
