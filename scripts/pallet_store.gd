extends RefCounted
## Palletised Storage: racks for boxed goods and for plates, bars and parts stacked on pallets. It takes any mix of them, but
## nothing loose, liquid, molten or frozen, and nothing too big for a pallet. Settlers with such a good in hand bring it to
## the nearest of these or Storage. Goods still belong to the whole settlement, as they do in Storage and the Loose Stores:
## the capacity is where the racks are drawn full, not a limit.
const Inventory=preload("res://scripts/graded_inventory.gd")
const Loose=preload("res://scripts/loose_store.gd")
const KINDS:=["pallet_store_g1"]
## Stacked goods whose transport class doesn't say so, and packed ones that need something else.
const ALSO:=["iron","brick","broken_tools","bottles","bottled_water","hides","motor"]
const REFUSED:=["wood_ash"]
const STATES:=["molten_","hot_cast_","frozen_"]
## What a pallet of each good looks like. Anything not named here comes in cartons.
const LOOKS:=["box","crate","plate","pipe","ingot","part","brick","board"]
const SHAPES:={
	"plate":["steel","sheet","copper_plates","copper_foil","roof_tiles","window_glazing","silicon_wafer","durable_alloy","flexible_alloy","lightweight_alloy"],
	"pipe":["piping","rebar","vessel"],
	"ingot":["iron","sponge_iron","copper","tin","lead","zinc","aluminium","silver","gold","nickel","magnesium","molybdenum","tungsten","cobalt","titanium","lithium","rare_earths","tantalum","platinum_group_metals","vanadium","conductive_alloy","high_temperature_alloy","magnetic_core"],
	"part":["moving_parts","tyre","frame","wire","insulator","window_hardware"],
	"brick":["brick","concrete_block","ceramics"],
	"board":["sawn_lumber","window_frame","window"],
	"crate":["broken_weapons","ranged_weapons","melee_weapons","broken_ranged_weapons","armour","drill","mining_equipment","tool","broken_tools","welding_equipment","industrial_protective_equipment","battery","vegetables","fruit","meat","hops","bottles","bottled_water"]}
## The racks as tools/blender/pallet_store_builder.py draws them, in the model's own metres (Y up, front at +Z).
const FLOORS:=[.15,2.75,5.30]
const LEVELS:=[0.,1.13]
const ROWS:=[-.70,2.05]
const BAY:=1.80
const RACK0:=-3.78
## The pallet waiting in front and the one on the lift: where they stand and how large.
const EXTRA:=[[Vector3(-2.22,.15,2.50),1.10],[Vector3(2.99,2.745,1.16),1.04]]
## Shown before the game knows what is held: in the build menu and while placing.
const SAMPLE:={"box":34.,"crate":22.,"plate":14.,"pipe":10.,"ingot":10.,"part":6.,"brick":2.,"board":2.}
const RANGES:={"near":Vector2(0,40),"medium":Vector2(40,100),"far":Vector2(100,0)}
const INDOORS:=1.55 # Goods on the racks stand in the building's shade; painted lighter, they still read from above.
const REFRESH:=400 # Milliseconds between two looks at the stock.
static var meshes:={}
static var places:Array=[]
static var shapes:={}

static func is_store(kind:String) -> bool: return kind in KINDS
static func takes(good:String) -> bool:
	if good in REFUSED or STATES.any(func(state): return good.begins_with(state)): return false
	return good in ALSO or str(Definitions.GOODS.get(good,{}).get("transport_class","")) in ["palletized","fragile"]
static func capacity(kind:String) -> float: return float(Definitions.BUILDING_TYPES[kind].storage_capacity)
static func look(good:String) -> String:
	if shapes.is_empty():
		for shape in SHAPES:
			for id in SHAPES[shape]: shapes[id]=shape
	return shapes.get(good,"box")

## Kilograms the settlement has of everything that belongs on these racks, by the look of its pallets.
static func held(world) -> Dictionary:
	var out:={}
	for token in world.stock:
		var amount:=DataSchema.number(world.stock[token]); var id:=Inventory.good(token)
		if amount>0. and takes(id): out[look(id)]=float(out.get(look(id),0.))+amount*Definitions.unit_weight(id)
	return out
static func total(mix:Dictionary) -> float:
	var sum:=0.
	for shape in mix: sum+=mix[shape]
	return sum
## How full the racks are drawn, 0 to 1. All these stores fill together.
static func level(world,mix:Dictionary) -> float:
	var room:=0.
	for b in world.buildings:
		if is_store(b.kind) and world.usable_building(b): room+=capacity(b.kind)
	return clampf(total(mix)/room,0.,1.) if room>0. else 0.
static func report(world,b) -> String:
	if not world.usable_building(b): return "Unavailable"
	var kg:=total(held(world))
	return "Racks empty" if kg<=0. else "%s kg of stacked goods in the settlement"%("%.0f"%kg if kg>=10. else "%.1f"%kg)

## The nearest of these stores that this settler can walk to with what they carry, or null.
static func nearest(world,s,from:Vector2i):
	if s.carried_amount<=0 or not takes(s.carried_good): return null
	var fit:Array=world.buildings.filter(func(b): return is_store(b.kind) and world.usable_building(b))
	fit.sort_custom(func(a,b): return [s.position.distance_squared_to(a.world_position()),a.id]<[s.position.distance_squared_to(b.world_position()),b.id])
	for b in fit:
		if world.navigation.can_reach(from,b.entrance_tile()): return b
	return null

## Every place for a pallet, in the order they fill: scattered over the racks, so that a half-full store looks half full.
static func slots() -> Array:
	if not places.is_empty(): return places
	var racks:=[]
	for floor_ in FLOORS:
		for up in LEVELS:
			for row in ROWS:
				for i in 6: racks.append(Vector3(RACK0+BAY*(i/2)+BAY*.5+(.425 if i%2 else -.425),floor_+up,-row))
	for i in racks.size():
		var at:Vector3=racks[(i*31)%racks.size()]; var turned:=(i*7)%3==0
		places.append(Transform3D(Basis(Vector3.UP,PI if turned else 0.),at))
	for i in EXTRA.size(): places.insert(6+i*22,Transform3D(Basis.IDENTITY.scaled(Vector3.ONE*EXTRA[i][1]),EXTRA[i][0]))
	return places
## Which look stands in each of the first `count` places, so that each has its share. A place keeps its look while the mix does.
static func plan(mix:Dictionary,share:float) -> Array:
	var sum:=total(mix); var out:=[]
	if sum<=0. or share<=0.: return out
	for i in clampi(roundi(share*slots().size()),1,slots().size()):
		var at:=fposmod((i+.5)*.6180339887,1.)*sum; var shape:=""
		for id in LOOKS:
			if float(mix.get(id,0.))<=0.: continue
			shape=id; at-=mix[id]
			if at<0.: break
		out.append(shape)
	return out

## Turns the model's sample pallets into one batch for each look and distance.
static func dress(model:Node3D,kind:String) -> void:
	Loose.coat(model)
	for shape in LOOKS:
		var sample:Node3D=model.find_child("Load_"+shape,true,false)
		if sample==null: continue
		for part in RANGES:
			var source:MeshInstance3D=sample.find_child("Load_%s_%s"%[shape,part],true,false); var id:String=shape+"_"+part
			if not meshes.has(id):
				var mesh:Mesh=source.mesh.duplicate()
				for i in mesh.get_surface_count(): mesh.surface_set_material(i,source.get_active_material(i))
				meshes[id]=mesh
			var batch:=MultiMeshInstance3D.new(); batch.name="Pallets_"+id; batch.multimesh=MultiMesh.new()
			batch.multimesh.transform_format=MultiMesh.TRANSFORM_3D; batch.multimesh.use_colors=true; batch.multimesh.mesh=meshes[id]
			batch.custom_aabb=AABB(Vector3(-5,0,-3),Vector3(10,8.4,6)) # The same at every distance, so that no two are drawn at once.
			batch.visibility_range_begin=RANGES[part].x; batch.visibility_range_end=RANGES[part].y
			model.add_child(batch)
		sample.get_parent().remove_child(sample); sample.free()
	var site:Dictionary=Definitions.BUILDING_TYPES[kind]
	for port in site.ports:
		if model.find_child("Port_"+port.id,true,false)!=null: continue
		var anchor:=Marker3D.new(); anchor.name="Port_"+port.id; model.add_child(anchor)
		anchor.position=preload("res://scripts/asset_contract.gd").position(port,site.footprint)
	stack(model,plan(SAMPLE,.95))
## One loaded pallet, for whatever else shows such goods.
static func sample(shape:String,part:String) -> Mesh:
	if meshes.is_empty():
		var model:Node3D=load(Definitions.BUILDING_TYPES[KINDS[0]].asset).instantiate(); dress(model,KINDS[0]); model.free()
	return meshes[shape+"_"+part]
static func stack(model:Node3D,rows:Array) -> void:
	if model.get_meta("pallets",[null])==rows: return
	model.set_meta("pallets",rows)
	for shape in LOOKS:
		var mine:=[]
		for i in rows.size():
			if rows[i]==shape: mine.append(i)
		for part in RANGES:
			var batch:MultiMeshInstance3D=model.get_node_or_null("Pallets_%s_%s"%[shape,part])
			if batch==null: continue
			batch.visible=not mine.is_empty(); batch.multimesh.instance_count=mine.size()
			for n in mine.size():
				batch.multimesh.set_instance_transform(n,slots()[mine[n]])
				batch.multimesh.set_instance_color(n,Color.WHITE*lerpf(.84,1.10,fposmod(mine[n]*.7548777,1.))*(1. if slots()[mine[n]].origin.z>2. else INDOORS))
## Shows what the settlement holds. It looks a few times a second, not on every frame.
static func sync(model:Node3D,world,b) -> void:
	var now:=Time.get_ticks_msec()
	if now<int(model.get_meta("due",0)): return
	model.set_meta("due",now+REFRESH)
	var mix:=held(world) if world.usable_building(b) else {}
	stack(model,plan(mix,level(world,mix)))
