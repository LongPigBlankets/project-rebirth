extends RefCounted
## Loose Stores: open bays, bunkers and bins for coal, slag, ore and everything else that is tipped rather than stacked.
## Each holds the one loose good the player chooses. Settlers who carry that good by hand bring it to the nearest of these or
## Storage. Goods still belong to the whole settlement, as they do in Storage, so the heap shows how much of the
## settlement's stock this store would hold: its capacity is where the heap is drawn full, not a limit.
const Inventory=preload("res://scripts/graded_inventory.gd")
const KINDS:=["loose_store_g1","loose_store_g2","loose_store_g3","loose_store_g4"]
const FIRST:="coal"
## What the heap stands on, above the ground, by grade. It is squeezed down onto it as the store empties. In the closed
## bins it stands on the foot of the window, which is the node's own origin.
const FLOORS:=[.15,.15,5.68,-1.]
const LOWEST:=.10
## Grades 3 and 4 stand on legs over a lane, the plot's middle row of tiles. A pickup or a lorry drives in at one end, waits
## under the loading sleeves while its bed fills, and drives out at the other.
## Where the sleeves hang, in metres along the lane from the plot's middle, and how high their gates are.
const MOUTHS:={"loose_store_g3":[-1.75,.82,3.39],"loose_store_g4":[-1.52,2.74]}
const GATE:=4.40
## Game minutes to fill an empty bed to the brim. A part load takes its share of them.
const MINUTES:={"pickup":30.,"lorry":60.}
## A vehicle's bed: how far its middle lies behind the vehicle's, half its length, its floor and the top of its sides.
const BEDS:={"pickup":[1.35,.62,.84,1.35],"lorry":[2.25,5.2,1.50,3.07]}
## Tiles a vehicle lines up over before the lane, so that it comes in straight.
const RUN_UP:={"pickup":2,"lorry":5}
const STOWED:=.08
## The heaps' colours. Loose goods not named here are earth brown.
const COLOURS:={"coal":"2b2b2e","fuel_coal":"2d2c2c","coke":"3a3a3d","charcoal":"262322","carbon":"242426","slag":"6f6a66","scrap":"8a6a55","alloy_scrap":"9a9c9e","waste_metal":"85674f",
	"broken_glass":"8fb0a4","glass":"a9c4bc","clay":"a06a4a","hematite":"8c4a38","mixed_ore":"8a6a5a","dirt":"6d5440","spoil":"77654f","limestone":"cfc9b8","lime":"e2dfd4","flux":"d3ccba","gypsum":"dcd6c8",
	"industrial_salt":"e6e4de","mineral_salts":"dcd8cc","fertiliser":"d8d2bf","sulfur":"d8c24a","sand":"d2b98a","cement":"a3a29d","concrete":"8a8a86","silicon":"6c7076","ferromanganese":"77747a","ferrochrome":"8b8d92","bog_iron_oxide":"9a5a34",
	"bauxite":"a85c3e","chromium_ore":"4b4844","cobalt_ore":"6a6470","copper_ore":"5f8a74","gold_ore":"a08a58","cassiterite":"54483f","galena":"70757c","ilmenite":"45423f","lithium_ore":"cbbfc4","manganese_ore":"4d4650",
	"nickel_ore":"74805f","rare_earth_ore":"9c7a62","silver_ore":"8d8f92","tantalum_ore":"4f4a48","zinc_ore":"8c7250","molybdenum_ore":"6e747c","platinum_group_ore":"82807c","tungsten_ore":"6b6052",
	"grains":"d2ae62","rice":"e2d8be","starch_roots":"b98f62","sugar_beets":"c2ab8e","sugarcane":"a4a456","grasses":"8f9a50","legumes":"9aa05a","oilseed":"6a5a3a","animal_feed":"b59660","flour":"e8e0cc","perished_food":"5f5638",
	"agricultural_waste":"a8904f","forestry_waste":"7d6143","lignin":"5a4232","compost":"493723","fibre_crops":"b8ab7a","woodchips":"c09a68","solid_biofuel":"8a6a44","salvaged_plastic":"8a96a0","solid_rubbish":"74706a"}
static var heaps:={}
static var finishes:={}
static var streams:={}

static func is_store(kind:String) -> bool: return kind in KINDS
static func loose(good:String) -> bool: return str(Definitions.GOODS.get(good,{}).get("transport_class",""))=="bulk"
static func good(b) -> String: return str(b.stats.get("loose_good",FIRST))
static func capacity(kind:String) -> float: return float(Definitions.BUILDING_TYPES[kind].storage_capacity)
static func set_good(b,id:String) -> bool:
	if b==null or not is_store(b.kind) or not loose(id): return false
	b.stats.loose_good=id
	b._snapshot_revision+=1
	return true
## Coal and slag, whatever loose goods the settlement has, and what the store is set to now.
static func choices(world,b) -> Array:
	var out:=[FIRST,"slag"]
	for token in world.stock:
		var id:=Inventory.good(token)
		if DataSchema.number(world.stock[token])>0. and loose(id) and id not in out: out.append(id)
	if good(b) not in out: out.append(good(b))
	return out

## The nearest store that takes what this settler carries and can be walked to, or null.
static func nearest(world,s,from:Vector2i):
	if s.carried_amount<=0 or not loose(s.carried_good): return null
	var fit:Array=world.buildings.filter(func(b): return is_store(b.kind) and good(b)==s.carried_good and world.usable_building(b))
	fit.sort_custom(func(a,b): return [s.position.distance_squared_to(a.world_position()),a.id]<[s.position.distance_squared_to(b.world_position()),b.id])
	for b in fit:
		if world.navigation.can_reach(from,b.entrance_tile()): return b
	return null

## How full the heap is drawn, 0 to 1. Stores set to the same good fill together.
static func level(world,b) -> float:
	var room:=0.
	for other in world.buildings:
		if is_store(other.kind) and good(other)==good(b) and world.usable_building(other): room+=capacity(other.kind)
	return clampf(Inventory.quantity(world.stock,good(b))/room,0.,1.) if room>0. else 0.
static func amount(id:String,value:float) -> String:
	return "%.0f %s"%[value,str(Definitions.GOODS[id].get("display_unit","kg"))]
static func report(world,b) -> String:
	if not world.usable_building(b): return "Unavailable"
	var id:=good(b)
	return "%s · %s in the settlement"%[Definitions.GOODS[id].name,amount(id,Inventory.quantity(world.stock,id))]

## Works on the simulation's buildings and on the views' snapshots of them.
static func _tile(b,column:int,row:int) -> Vector2i:
	return b.tile+preload("res://scripts/industrial_modules.gd").rotate(Vector2i(column,row),b.quarter_turns,Definitions.BUILDINGS[b.kind].size)
static func has_lane(kind:String) -> bool: return kind in MOUTHS
static func lane(b) -> Rect2i:
	var a:Vector2i=_tile(b,0,1); var c:Vector2i=_tile(b,4,1)
	return Rect2i(a.min(c),(a-c).abs()+Vector2i.ONE)
static func dock(b) -> Vector2i: return _tile(b,2,1)
## The vehicle under this store's sleeves or on its way there, or an empty record.
static func visitor(world,b) -> Dictionary:
	for cart in world.frontier.carts:
		if cart.mode=="loading" and int(cart.get("store",-1))==b.id: return cart
	return {}
## The furthest clear tile straight out from each end of the lane, up to this many tiles.
static func ends(world,b,tiles:int) -> Array:
	var out:=[]
	for side in [[_tile(b,0,1),_tile(b,0,1)-_tile(b,1,1)],[_tile(b,4,1),_tile(b,4,1)-_tile(b,3,1)]]:
		var tile:Vector2i=side[0]; var n:=0
		while n<tiles and world.walkable(tile+side[1]): tile+=side[1]; n+=1
		if n>0: out.append({"tile":tile,"clear":n})
	return out
static func full_load(world,cart:Dictionary,id:String) -> int:
	var units:=Definitions.units_that_fit(id,world.Carts.capacity(cart)); var limit:int=world.Carts.deck_limit(cart,id)
	return units if limit<0 else mini(units,limit)
## Of a good kept in several grades, the one the settlement has most of.
static func token(world,id:String) -> String:
	var best:=""
	for t in world.stock:
		if Inventory.good(t)==id and DataSchema.number(world.stock[t])>=1. and (best.is_empty() or world.stock[t]>world.stock[best]): best=t
	return best
static func refuse(message:String) -> Dictionary: return {"ok":false,"message":message}

## Sends a vehicle and its driver to load here.
static func dispatch(world,b,cart:Dictionary) -> Dictionary:
	if b==null or not is_store(b.kind) or cart.is_empty(): return refuse("Choose a vehicle and a Loose Store.")
	if not MINUTES.has(cart.get("vehicle_kind")) or cart.get("broken",false): return refuse("Only a Pickup Truck or a Lorry loads here.")
	if not has_lane(b.kind): return refuse("Only grades 3 and 4 stand high enough to load a vehicle from above.")
	if not world.usable_building(b): return refuse("This store is not in use.")
	if int(cart.driver)<0: return refuse("Assign a driver first.")
	var id:=good(b); var name:String=Definitions.GOODS[id].name
	if not world.Carts.compatible(cart,id): return refuse(world.Carts.UNLOAD_FIRST)
	if world.Carts.room_for(cart,id)<1: return refuse("The vehicle is full.")
	if token(world,id).is_empty(): return refuse("There is no %s to load."%name)
	var other:=visitor(world,b)
	if not other.is_empty() and other.id!=cart.id: return refuse("Another vehicle is loading here.")
	var from:=Definitions.world_tile(world.Carts.position(cart)); var access:int=world.Carts.access(cart); var ways:=[]
	for end in ends(world,b,RUN_UP[cart.vehicle_kind]):
		var path:Array=world.navigation.get_id_path(from,end.tile,false,access)
		if not path.is_empty(): ways.append([-int(end.clear),path.size(),end.tile])
	if ways.is_empty(): return refuse("The vehicle cannot reach the lane under this store.")
	# The clearer end to come in by, then the nearer one. It leaves by the other.
	ways.sort()
	if not world.Carts.order(world,cart,ways[0][2],false): return refuse("The vehicle cannot reach the lane under this store.")
	cart.mode="loading"; cart.store=b.id; cart.leg="approach"; cart.owed=0.; cart.leave=[ways[-1][2].x,ways[-1][2].y]
	return {"ok":true,"message":"Going to load %s."%name}
## One step of a vehicle's visit: line up, drive in, fill, drive out.
static func tick(world,cart:Dictionary,s) -> void:
	var b=world.get_building(int(cart.get("store",-1)))
	if b==null or not has_lane(b.kind) or not world.usable_building(b): _leave(world,cart,s); return
	var goal:=dock(b) if cart.get("leg")!="approach" else DataSchema.vector2i_value(cart.site)
	if s.position.distance_to(Definitions.tile_center(goal))>=(1.2 if cart.leg=="approach" else .3):
		if s.path.is_empty() and not world.command_move(s,goal,false): _leave(world,cart,s)
		return
	if cart.leg=="approach":
		cart.leg="enter"
		if not world.command_move(s,dock(b),false): _leave(world,cart,s)
		return
	if cart.leg=="enter": cart.leg="pour"; cart.clock=world.elapsed; return
	var id:=good(b); var all:=full_load(world,cart,id); var t:=token(world,id)
	cart.owed=float(cart.get("owed",0.))+all*clampf(world.elapsed-float(cart.get("clock",world.elapsed)),0.,2.*Definitions.TICK)/(MINUTES[cart.vehicle_kind]*60.)
	cart.clock=world.elapsed
	var due:=floori(cart.owed+.0001)
	if t.is_empty() or not world.Carts.compatible(cart,id): _leave(world,cart,s); return
	if due>0:
		var units:int=world.Carts.load_cargo(cart,t,mini(due,floori(DataSchema.number(world.stock[t])+.0001)))
		if units>0: Inventory.take(world.stock,{t:units})
		cart.owed-=due
	s.activity="Loading %s · %d%%"%[Definitions.GOODS[id].name,floori(100.*world.Carts.count(cart)/maxf(1.,all))]
	if world.Carts.room_for(cart,id)<1: _leave(world,cart,s)
## The load stays aboard until the player says where it goes.
static func _leave(world,cart:Dictionary,s) -> void:
	var out:=DataSchema.vector2i_value(cart.get("leave",cart.site))
	cart.mode="manual"; cart.site=[out.x,out.y]; cart.keep=world.Carts.count(cart)>0
	for key in ["store","leg","owed","clock","leave"]: cart.erase(key)
	world.command_move(s,out,false)

## Which way a vehicle faces in the lane: +1 toward the plot's local east.
static func heading(b,cart:Dictionary) -> float:
	var east:Vector2i=_tile(b,4,1)-_tile(b,0,1); var way:Vector2i=dock(b)-DataSchema.vector2i_value(cart.get("site",[0,0]))
	return 1. if east.x*way.x+east.y*way.y>=0 else -1.
## Where the middle of its bed waits, along the lane: under one sleeve for a pickup, under all of them for a lorry.
static func bed_at(b,cart:Dictionary) -> float:
	var mouths:Array=MOUTHS[b.kind]
	if cart.vehicle_kind=="lorry": return (mouths[0]+mouths[-1])/2.
	var here:float=-heading(b,cart)*BEDS.pickup[0]; var best:float=mouths[0]
	for m in mouths:
		if absf(m-here)<absf(best-here): best=m
	return best
## Drawn a step from the middle of the lane, so that the bed is under the sleeve.
static func berth(b,cart:Dictionary) -> Vector3:
	return b.world_position()+Vector3(bed_at(b,cart)+heading(b,cart)*BEDS[cart.vehicle_kind][0],0,0).rotated(Vector3.UP,-b.quarter_turns*PI/2)
## The vehicle's own turn: its front looks along local -Z.
static func facing(b,cart:Dictionary) -> float: return -b.quarter_turns*PI/2-heading(b,cart)*PI/2
## For each sleeve, how far it reaches down and how far below the gate the load's surface is; [] where it stays up.
static func reaches(world,b) -> Array:
	var cart:=visitor(world,b); var out:=[]
	for m in MOUTHS[b.kind]:
		if cart.is_empty() or cart.get("leg")!="pour" or absf(m-bed_at(b,cart))>BEDS[cart.vehicle_kind][1]-.2: out.append([]); continue
		var bed:Array=BEDS[cart.vehicle_kind]; var share:=float(world.Carts.count(cart))/maxf(1.,full_load(world,cart,good(b)))
		out.append([GATE-bed[3]-.45,GATE-lerpf(bed[2],bed[3]+.1,share)])
	return out

static func heap(id:String) -> StandardMaterial3D:
	if not heaps.has(id):
		var m:=StandardMaterial3D.new(); m.resource_name="Loose_Goods"; m.vertex_color_use_as_albedo=true
		m.albedo_color=Color(COLOURS.get(id,"75604a")); m.roughness=.62; m.metallic_specular=.45
		heaps[id]=m
	return heaps[id]
## Gives another module's model the clean sheet, paint and timber made here.
static func coat(model:Node3D) -> void:
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		for i in mesh.mesh.get_surface_count():
			var id:=String(mesh.mesh.surface_get_material(i).resource_name)
			if id.begins_with("Loose_"): mesh.set_surface_override_material(i,_finish(id.trim_prefix("Loose_")))
static func _finish(id:String) -> StandardMaterial3D:
	if finishes.is_empty():
		var Finish:=preload("res://scripts/shared_finish.gd")
		for row in [["Paint",0.,.62,.09],["Galvanised",.45,.5,.14],["Timber",0.,.92,0.],["Canvas",0.,.97,0.]]:
			var m:=StandardMaterial3D.new(); m.resource_name="Loose_"+row[0]; m.vertex_color_use_as_albedo=true; m.metallic=row[1]; m.roughness=row[2]; finishes[row[0]]=m
			if row[3]>0.: Finish._wear(m,row[0]); m.uv2_scale=Vector3.ONE*row[3]
		finishes.Timber.albedo_texture=load("res://assets/materials/industrial/timber_grain.png"); finishes.Timber.metallic_specular=.25; finishes.Timber.albedo_color=Color(.80,.77,.74)
	return finishes.get(id)
## Sleeves come down over the bed and the good falls out of them. Seconds are play seconds, so all of it stops on pause.
static func pour(model:Node3D,id:String,reach:Array,seconds:float) -> void:
	var clock:=fposmod(float(model.get_meta("fall",0.))+maxf(seconds,0.),64.)
	for i in reach.size():
		var sleeve:Node3D=model.find_child("Sleeve%d"%i,true,false); var stream:Node3D=model.find_child("Stream%d"%i,true,false)
		var want:float=STOWED if reach[i].is_empty() else reach[i][0]
		sleeve.scale.y=move_toward(sleeve.scale.y,want,maxf(seconds,0.)*1.6)
		stream.visible=not reach[i].is_empty() and is_equal_approx(sleeve.scale.y,want)
		if not stream.visible: continue
		stream.position.y=GATE-want+.05; stream.scale.y=maxf(.05,reach[i][1]-want+.05)
		if not streams.has(id):
			var m:=ShaderMaterial.new(); m.shader=preload("res://shaders/loose_stream.gdshader"); m.set_shader_parameter("tone",Color(COLOURS.get(id,"75604a"))); streams[id]=m
		for mesh in stream.find_children("*","MeshInstance3D",true,false):
			mesh.material_override=streams[id]; mesh.set_instance_shader_parameter("clock",clock)
	model.set_meta("fall",clock)

## The materials the model only names, and the markers where conveyors meet it.
static func dress(model:Node3D,kind:String) -> void:
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		for i in mesh.mesh.get_surface_count():
			var id:=String(mesh.mesh.surface_get_material(i).resource_name).get_slice(".",0)
			if not id.begins_with("Loose_"): continue
			mesh.set_surface_override_material(i,heap(FIRST) if id=="Loose_Goods" else _finish(id.trim_prefix("Loose_")))
	for i in MOUTHS.get(kind,[]).size():
		model.find_child("Sleeve%d"%i,true,false).scale.y=STOWED
		model.find_child("Stream%d"%i,true,false).visible=false
	var site:Dictionary=Definitions.BUILDING_TYPES[kind]
	for port in site.ports:
		var anchor:=Marker3D.new(); anchor.name="Port_"+port.id; model.add_child(anchor)
		anchor.position=preload("res://scripts/asset_contract.gd").position(port,site.footprint)

## Shows what the store holds and how much.
static func sync(model:Node3D,kind:String,id:String,full:float) -> void:
	var share:=snappedf(full,.01)
	if model.get_meta("heap",[])==[id,share]: return
	model.set_meta("heap",[id,share])
	var goods:Node3D=model.find_child("Goods",true,false); var spill:Node3D=model.find_child("Spill",true,false)
	goods.visible=share>0.; spill.visible=share>0.
	var tall:=lerpf(LOWEST,1.,share); var base:float=FLOORS[KINDS.find(kind)]
	goods.scale.y=tall
	if base>=0.: goods.position.y=base*(1.-tall)
	# The barrows and tubs carry the same good.
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		if mesh.name.begins_with("Stream"): continue
		for i in mesh.mesh.get_surface_count():
			if String(mesh.mesh.surface_get_material(i).resource_name).begins_with("Loose_Goods"): mesh.set_surface_override_material(i,heap(id))
