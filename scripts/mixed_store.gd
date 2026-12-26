extends RefCounted
## Mixed Storage: six bays under a stepped roof that take goods of any kind (owner, 2026-12-25). Each bay is fitted out as the
## stock needs it: racks or stacks of pallets, a pen for one loose good, or drums and tanks for one liquid. As the stock
## changes, bays go over from one to another by themselves; a bay that is still needed keeps its place.
## In the rules both grades are Storage: hauled goods, drinking water and vehicles all go there. Goods still belong to the
## whole settlement: the capacity is where the bays are drawn full, not a limit.
const Inventory=preload("res://scripts/graded_inventory.gd")
const Loose=preload("res://scripts/loose_store.gd")
const Pallets=preload("res://scripts/pallet_store.gd")
const KINDS:=["mixed_store_g1","mixed_store_g2"]
const BAYS:=6
const PACKED:="packed"
## What each bay would rather be, best first. Tanks go under the tall middle, pens between, racks at the ends.
const PLACES:={"liquid":[2,3,1,4,0,5],"loose":[1,4,2,3,0,5],"packed":[0,5,3,2,4,1]}
const SPARE:=.12 # Of a bay: how far a kind of goods must shrink below a full bay before it gives the bay up.
const REFRESH:=400 # Milliseconds between two looks at the stock.
## Goods with a look of their own here. Everything else on pallets looks as it does in Palletised Storage.
const LOOKS:={"wood":"board","berries":"crate","mushrooms":"crate","fish":"crate","cooked_mushrooms":"crate","cooked_meat":"crate","cooked_fish":"crate","food":"crate"}
const LIQUIDS:={"water":"5b7f96","diesel":"8a4a3a","crude_oil":"3a3836","lubricant":"6f6a3a","milk":"d8d4c4","acid":"a8964a","black_water":"4a4a42","oil_waste":"4a443c","kerosene":"8a5f3a","ethanol":"7a8f7a","methanol":"6f8490"}
const DRUM:="6d7f6a"
const SALVAGED:=["8a4c3c","5f7a62"] # Every third drum had another use before.
## Heavy goods go to the bottom. Goods with an uneven top carry nothing.
const HEAVY:=["ingot","plate","brick","pipe","part","board","crate","gas","box"]
const UNEVEN:=["pipe","part","gas"]
## Shown before the game knows what is held: in the build menu and while placing. In bays.
const SAMPLE:={"packed":{"crate":1.5,"plate":.8,"box":.45,"ingot":.25},"loose":{"coal":.95,"hematite":.95},"liquid":{"water":.95}}
## The bays as tools/blender/mixed_store_builder.py draws them, in the model's own metres (Y up, front at +Z).
const FLOOR:=.15
const WIDE:=10./6.
const YARD:={"scale":1.20,"rows":[-1.65,-.57,.51,1.59]}         # Rows from the back. The front one stands in the open, one high.
const HALL:={"scale":1.33,"rows":[-.97,.225,1.42],"level":1.27}
const DRUMS:=[-.62,.04,.70,1.36]
const CAGE:=-1.58
const TALL:=[2,3]
## Goods under the roof stand in shade; painted lighter, they still read from above.
const LIT:=1.32
## The red pointer on each tank's level board, empty and full.
const POINTER:={"tank2":[.775,2.385],"tank3":[.775,4.365]}
## The pallet waiting in front of the hall, on the hand truck.
const TROLLEY:=[Vector3(-.33,.15,2.55),1.0]
static var meshes:={}

static func is_store(kind:String) -> bool: return kind in KINDS
static func capacity(kind:String) -> float: return float(Definitions.BUILDING_TYPES[kind].storage_capacity)
static func hall(kind:String) -> bool: return kind==KINDS[1]
static func _class(good:String) -> String: return str(Definitions.GOODS.get(good,{}).get("transport_class",""))
## "loose", "liquid", "packed", or "" for what no store shows: heat and power, molten metal, frozen goods, whole machines.
static func form(good:String) -> String:
	if Definitions.building_only(good) or good.begins_with("frozen_"): return ""
	if good=="water": return "liquid"
	if LOOKS.has(good) or Pallets.takes(good) or good in Pallets.REFUSED: return PACKED
	match _class(good):
		"bulk": return "loose"
		"liquid": return "liquid"
		"gas","hazardous": return PACKED
	return ""
static func takes(good:String) -> bool: return form(good)!=""
static func look(good:String) -> String:
	if _class(good)=="gas": return "gas"
	return LOOKS.get(good,"crate" if _class(good)=="hazardous" else Pallets.look(good))

## Kilograms the settlement keeps in stores like these: all its stock but what its Loose and Palletised Stores hold.
static func held(world) -> Dictionary:
	var out:={"packed":{},"loose":{},"liquid":{}}
	var racks:=0.; var heaps:={}; var on_racks:=0.; var racked:={}
	for b in world.buildings:
		if not world.usable_building(b): continue
		if Pallets.is_store(b.kind): racks+=Pallets.capacity(b.kind)
		elif Loose.is_store(b.kind): heaps[Loose.good(b)]=float(heaps.get(Loose.good(b),0.))+Loose.capacity(b.kind)
	for token in world.stock:
		var id:=Inventory.good(token); var kg:=DataSchema.number(world.stock[token])*Definitions.unit_weight(id); var of:=form(id)
		if kg<=0. or of=="": continue
		var key:=look(id) if of==PACKED else id
		out[of][key]=float(out[of].get(key,0.))+kg
		if of==PACKED and Pallets.takes(id): on_racks+=kg; racked[key]=float(racked.get(key,0.))+kg
	for id in heaps:
		if out.loose.has(id): out.loose[id]=maxf(0.,out.loose[id]-heaps[id]*Definitions.unit_weight(id))
	if on_racks>0.:
		var share:=minf(1.,racks/on_racks)
		for key in racked: out.packed[key]-=racked[key]*share
	for of in out:
		for key in out[of].keys():
			if out[of][key]<.5: out[of].erase(key)
	return out
static func total(mix:Dictionary) -> float: return mix.values().reduce(func(sum,part): return sum+Pallets.total(part),0.)
static func report(world,b) -> String:
	if not world.usable_building(b): return "Unavailable"
	var mix:=held(world); var parts:=PackedStringArray()
	for row in [[PACKED,"packed"],["loose","loose"],["liquid","liquid"]]:
		var kg:=Pallets.total(mix[row[0]])
		if kg>=.5: parts.append("%.0f kg %s"%[kg,row[1]])
	return "Bays empty" if parts.is_empty() else "Settlement stock: "+" · ".join(parts)

## How many bays' worth of each kind of goods one store of this kind shows: {"packed":1.4,"loose:coal":.6}. All these
## stores fill together.
static func shares(world,kind:String,mix:Dictionary) -> Dictionary:
	var room:=0.
	for b in world.buildings:
		if is_store(b.kind) and world.usable_building(b): room+=capacity(b.kind)
	return demand(mix,BAYS/room) if room>0. else {}
static func demand(mix:Dictionary,per_kg:float) -> Dictionary:
	var out:={}
	for of in mix:
		if of==PACKED:
			if not mix[of].is_empty(): out[PACKED]=Pallets.total(mix[of])*per_kg
		else:
			for good in mix[of]: out[of+":"+good]=float(mix[of][good])*per_kg
	return out
## What each bay is for: "packed", "loose:coal", "liquid:water" or "" for an empty one. `before` is the last answer.
static func arrange(wants:Dictionary,before:Array=[]) -> Array:
	var keys:=wants.keys(); keys.sort_custom(func(a,z): return wants[a]>wants[z] if wants[a]!=wants[z] else a<z)
	keys=keys.slice(0,BAYS) # With more kinds than bays, the smallest are not shown.
	var need:={}; var sum:=0
	for key in keys:
		need[key]=maxi(1,ceili(wants[key]-.0001))
		var had:=before.count(key)
		if had==need[key]+1 and wants[key]>need[key]-SPARE: need[key]=had
		sum+=need[key]
	while sum>BAYS: # Too much of everything: whoever has the most bays for the least goods gives one up.
		var least:=""
		for key in keys:
			if need[key]>1 and (least=="" or wants[key]/need[key]<wants[least]/need[least]): least=key
		need[least]-=1; sum-=1
	var out:=[]; out.resize(BAYS); out.fill("")
	for i in mini(before.size(),BAYS): # Bays that are still wanted stay as they are.
		if need.get(before[i],0)>0: out[i]=before[i]; need[before[i]]-=1
	keys.sort_custom(func(a,z): return [["liquid","loose","packed"].find(a.get_slice(":",0)),a]<[["liquid","loose","packed"].find(z.get_slice(":",0)),z])
	for key in keys:
		for i in PLACES[key.get_slice(":",0)]:
			if need[key]>0 and out[i]=="": out[i]=key; need[key]-=1
	return out
## How full each bay is, 0 to 1. Of several bays for one thing, the best placed fill first.
static func fills(wants:Dictionary,bays:Array) -> Array:
	var left:=wants.duplicate(); var out:=[]; out.resize(bays.size()); out.fill(0.)
	for of in PLACES:
		for i in PLACES[of]:
			var key:String=bays[i]
			if key.get_slice(":",0)!=of: continue
			out[i]=clampf(float(left.get(key,0.)),0.,1.); left[key]=float(left.get(key,0.))-out[i]
	return out

## The middle of a bay. The yard's end walls stand a little inside the plot.
static func middle(bay:int,kind:String) -> float: return -5.+WIDE*(bay+.5)+(0. if hall(kind) else .07 if bay==0 else -.07 if bay==BAYS-1 else 0.)
static func top_of(shape:String) -> float: return _mesh(shape,"near").get_aabb().end.y
## Where the pallets of one bay stand: [{look, at, scale}].
static func pallets(kind:String,bay:int,looks:Array) -> Array:
	var out:=[]; var x:=middle(bay,kind); var heavy:=looks.duplicate()
	heavy.sort_custom(func(a,z): return HEAVY.find(a)<HEAVY.find(z))
	if hall(kind):
		for i in heavy.size(): out.append({"look":heavy[i],"at":Vector3(x,FLOOR+.002+HALL.level*(i/3),HALL.rows[2-i%3]),"scale":HALL.scale})
		return out
	var flat:=heavy.filter(func(id): return id not in UNEVEN); var rough:=heavy.filter(func(id): return id in UNEVEN)
	var rows:Array=YARD.rows; var ground:=[]; ground.resize(4)
	for i in [3,2,1,0]:
		if not rough.is_empty(): ground[i]=rough.pop_front()
	for i in [0,1,2,3]:
		if ground[i]==null and not flat.is_empty(): ground[i]=flat.pop_front()
	for i in 4:
		if ground[i]==null: continue
		out.append({"look":ground[i],"at":Vector3(x,FLOOR+.002,rows[i]),"scale":YARD.scale})
		if i<3 and ground[i] not in UNEVEN and not flat.is_empty():
			out.append({"look":flat.pop_front(),"at":Vector3(x,FLOOR+.004+top_of(ground[i])*YARD.scale,rows[i]),"scale":YARD.scale})
	return out
static func places(kind:String,bay:int) -> int: return (3 if bay in TALL else 2)*3 if hall(kind) else 7
## Every single thing in every bay: {look: [[Transform3D, Color]]}.
static func things(kind:String,bays:Array,full:Array,mix:Dictionary) -> Dictionary:
	var out:={}; var turn:=0
	for i in BAYS:
		var key:String=bays[i]; var x:=middle(i,kind)
		if key==PACKED:
			var looks:=[]
			for n in maxi(1,roundi(full[i]*places(kind,i))): looks.append(_pick(mix.packed,turn)); turn+=1
			for one in pallets(kind,i,looks):
				var shade:=lerpf(.84,1.10,fposmod(one.at.x*.77+one.at.y*1.3+one.at.z*.57,1.))*(LIT if hall(kind) or one.at.z<.7 else 1.)
				_put(out,one.look,Transform3D(Basis(Vector3.UP,PI if fposmod(one.at.z*3.1+one.at.y+i,2.)<1. else 0.).scaled(Vector3.ONE*one.scale),one.at),Color.WHITE*shade)
		elif key.begins_with("liquid:") and not hall(kind):
			var hue:=Color(LIQUIDS.get(key.get_slice(":",1),DRUM))
			_put(out,"cage",Transform3D(Basis.IDENTITY.scaled(Vector3.ONE*1.12),Vector3(x,FLOOR,CAGE)),Color.WHITE*1.0)
			for n in roundi(full[i]*8.): _put(out,"drum",Transform3D(Basis(Vector3.UP,n*1.9),Vector3(x+(-.325 if n%2==0 else .325),FLOOR,DRUMS[n/2])),(hue if n%3!=1 else hue.lerp(Color(SALVAGED[(n/3)%2]),.75)).srgb_to_linear()*lerpf(1.,1.35,fposmod(n*.618+i*.3,1.)))
	if hall(kind) and not mix.packed.is_empty(): _put(out,_pick(mix.packed,1),Transform3D(Basis.IDENTITY.scaled(Vector3.ONE*TROLLEY[1]),TROLLEY[0]),Color.WHITE*1.1)
	return out
static func _put(out:Dictionary,id:String,at:Transform3D,hue:Color) -> void:
	if not out.has(id): out[id]=[]
	hue.a=1.; out[id].append([at,hue])
## The n-th pallet's look, so that each look has its share.
static func _pick(looks:Dictionary,n:int) -> String:
	var at:=fposmod((n+.5)*.6180339887,1.)*Pallets.total(looks); var shape:=""
	for id in HEAVY:
		if float(looks.get(id,0.))<=0.: continue
		shape=id; at-=looks[id]
		if at<0.: break
	return shape
static func _mesh(shape:String,part:String) -> Mesh:
	if meshes.has(shape+"_"+part): return meshes[shape+"_"+part]
	return Pallets.sample(shape,part)

## Takes the loads out of the model for the batches, and hides the fittings until a bay needs one.
static func dress(model:Node3D,kind:String) -> void:
	Loose.coat(model)
	for shape in ["drum","cage","gas"]:
		var load_:Node3D=model.find_child("Load_"+shape,true,false)
		if load_==null: continue
		for part in Pallets.RANGES:
			if meshes.has(shape+"_"+part): continue
			var source:MeshInstance3D=load_.find_child("Load_%s_%s"%[shape,part],true,false); var mesh:Mesh=source.mesh.duplicate()
			for i in mesh.get_surface_count(): mesh.surface_set_material(i,source.get_active_material(i))
			meshes[shape+"_"+part]=mesh
		load_.get_parent().remove_child(load_); load_.free()
	for id in ["pen","rack2","rack3","tank2","tank3"]:
		var fit:Node3D=model.find_child("Fit_"+id,true,false)
		if fit!=null: fit.visible=false
	for id in ["Heap","Pointer"]:
		var fit:Node3D=model.find_child(id,true,false)
		if fit!=null: fit.visible=false
	var site:Dictionary=Definitions.BUILDING_TYPES[kind]
	for port in site.get("ports",[]):
		if model.find_child("Port_"+port.id,true,false)!=null: continue
		var anchor:=Marker3D.new(); anchor.name="Port_"+port.id; model.add_child(anchor)
		anchor.position=preload("res://scripts/asset_contract.gd").position(port,site.footprint)
	model.set_meta("mixed",kind)
	show(model,SAMPLE,demand(SAMPLE,1.))
## Puts these goods in the bays. `wants` is in bays, as shares() gives it.
static func show(model:Node3D,mix:Dictionary,wants:Dictionary) -> void:
	var kind:String=model.get_meta("mixed"); var bays:=arrange(wants,model.get_meta("bays",[])); var full:=fills(wants,bays).map(func(f): return snappedf(f,.02))
	var state:=[bays,full,mix.packed.keys().map(func(id): return [id,snappedf(mix.packed[id]/Pallets.total(mix.packed),.04)])]
	if model.get_meta("state",[])==state: return
	model.set_meta("state",state); model.set_meta("bays",bays)
	for i in BAYS:
		var key:String=bays[i]; var of:=key.get_slice(":",0); var tall:=i in TALL; var fit:=""
		if of=="loose": fit="pen"
		elif hall(kind): fit=("tank" if of=="liquid" else "rack")+("3" if tall else "2")
		for id in ["pen","rack2","rack3","tank2","tank3"]: _fitting(model,"Fit_"+id,i,id==fit)
		var heap:=_fitting(model,"Heap",i,of=="loose")
		if of=="loose":
			var deep:=lerpf(Loose.LOWEST,1.,full[i]); heap.scale.y=deep; heap.position.y=FLOOR*(1.-deep)
			for mesh in heap.find_children("*","MeshInstance3D",true,false)+([heap] if heap is MeshInstance3D else []): mesh.set_surface_override_material(0,Loose.heap(key.get_slice(":",1)))
		var hand:=_fitting(model,"Pointer",i,fit.begins_with("tank"))
		if fit.begins_with("tank"): hand.position.y=lerpf(POINTER[fit][0],POINTER[fit][1],full[i])
	var all:=things(kind,bays,full,mix)
	for shape in HEAVY+["drum","cage"]:
		for part in Pallets.RANGES:
			var id:String=shape+"_"+part; var batch:MultiMeshInstance3D=model.get_node_or_null("Pallets_"+id)
			if batch==null:
				if not all.has(shape): continue
				batch=MultiMeshInstance3D.new(); batch.name="Pallets_"+id; batch.multimesh=MultiMesh.new()
				batch.multimesh.transform_format=MultiMesh.TRANSFORM_3D; batch.multimesh.use_colors=true; batch.multimesh.mesh=_mesh(shape,part)
				batch.custom_aabb=AABB(Vector3(-5,0,-3),Vector3(10,7,6)) # The same at every distance, so that no two are drawn at once.
				batch.visibility_range_begin=Pallets.RANGES[part].x; batch.visibility_range_end=Pallets.RANGES[part].y
				model.add_child(batch)
			var mine:Array=all.get(shape,[])
			batch.visible=not mine.is_empty(); batch.multimesh.instance_count=mine.size()
			for n in mine.size(): batch.multimesh.set_instance_transform(n,mine[n][0]); batch.multimesh.set_instance_color(n,mine[n][1])
## This bay's own copy of a fitting, made when first needed; null if it has none and needs none.
static func _fitting(model:Node3D,id:String,bay:int,wanted:bool) -> Node3D:
	var node:Node3D=model.get_node_or_null("Bay%d_%s"%[bay,id])
	if node==null:
		if not wanted: return null
		var pattern:Node3D=model.find_child(id,true,false)
		if pattern==null: return null
		node=pattern.duplicate(); node.name="Bay%d_%s"%[bay,id]; node.position=Vector3(middle(bay,model.get_meta("mixed")),0,0); model.add_child(node)
	node.visible=wanted
	return node
## Shows what the settlement holds. It looks a few times a second, not on every frame.
static func sync(model:Node3D,world,b) -> void:
	var now:=Time.get_ticks_msec()
	if now<int(model.get_meta("due",0)): return
	model.set_meta("due",now+REFRESH)
	var mix:Dictionary=held(world) if world.usable_building(b) else {"packed":{},"loose":{},"liquid":{}}
	show(model,mix,shares(world,b.kind,mix))
