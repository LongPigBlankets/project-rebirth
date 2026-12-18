extends RefCounted
## Blender supplies local bed centres, planting depth, pipe ends and mechanical pivots.
const STEEL:=Color("78918c")
const PIPE:=Color("386475")
const LIBRARY:=preload("res://assets/buildings/gardens/garden_crops.glb")
const LOD:={"near":Vector2(0,34),"medium":Vector2(34,88),"far":Vector2(88,0)}
static var plants:Dictionary={}
static var materials:Dictionary={}

static func finish(key:String) -> StandardMaterial3D:
	if materials.has(key): return materials[key]
	var mat:=StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo=true
	mat.roughness=.81
	mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	match key:
		"plant":
			mat.cull_mode=BaseMaterial3D.CULL_DISABLED
		"wood":
			mat=preload("res://scripts/workshop_factory.gd").wood_material().duplicate()
			mat.albedo_color=Color(1.05,1.02,.97)
		"metal":
			mat.metallic=.48
			mat.roughness=.39
			mat.albedo_texture=preload("res://assets/buildings/fortification/fortification_g3_weathering.png")
		"soil":
			mat.albedo_texture=preload("res://assets/terrain/soil_color.png")
			mat.albedo_color=Color(1.36,1.28,1.25)
		"glass":
			mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.albedo_color=Color(.91,.94,.96,.115)
			mat.roughness=.12
			mat.cull_mode=BaseMaterial3D.CULL_DISABLED
		"lamp":
			mat.emission_enabled=true
			mat.emission=Color("ffcc70")
			mat.emission_energy_multiplier=4.
		_: mat.albedo_texture=preload("res://assets/buildings/fortification/fortification_g3_weathering.png")
	materials[key]=mat
	return mat

static func detail(node:GeometryInstance3D,level:String) -> void:
	var limits:Vector2=LOD[level]
	node.visibility_range_begin=limits.x
	node.visibility_range_end=limits.y

static func load_plants() -> void:
	if not plants.is_empty(): return
	var kit:=LIBRARY.instantiate()
	for item in kit.find_children("*","MeshInstance3D",true,false):
		plants[str(item.name)]=item.mesh
	kit.free()

static func plant_set(parent:Node3D,b,product:String) -> void:
	var old:=parent.get_node_or_null("Crops")
	if old!=null:
		parent.remove_child(old)
		old.queue_free()
	var crops:=Node3D.new()
	crops.name="Crops"
	parent.add_child(crops)
	parent.set_meta("crop",product)
	var rng:=RandomNumberGenerator.new()
	rng.seed=709+b.id
	var rows:=parent.find_children("Bed??","Node3D",true,false)
	var half:=absf((parent.find_child("BedEnd",true,false) as Node3D).position.z)
	var groups:={}
	for row in rows:
		var index:=int(str(row.name).substr(3))
		var origin:Vector3=row.position
		var count:=floori(half*2/.40)
		for j in count:
			var z:float=lerpf(-half,half,(j+.5)/count)
			var tree:=product=="fruit" and j%5==2 and j+1<count
			# Alternate orchard trunks either side of the centre drip hose.
			var trunk:=.116 if (index+j/5)%2==0 else -.116
			for lane in ([trunk] if tree else [-.235,.235]):
				var species:String
				match product:
					"fruit": species="Apple" if tree else "Strawberries"
					"starch_roots": species="Potato" if (index+j/3)%2==0 else "SweetPotato"
					_:
						# G1 splits both short beds in half so every crop is visible.
						var slot:=index%4 if rows.size()>2 else index*2+int(j>=count/2)
						species=["Greens","Carrots","Tomato","Onions"][slot]
				if not groups.has(species): groups[species]=[]
				var point:=origin+Vector3(lane+rng.randf_range(-.025,.025),0,z+rng.randf_range(-.025,.025))
				if species in ["Carrots","Onions"]: point.y-=.039
				if species in ["Potato","SweetPotato"]: point.y-=.027
				var scale:=rng.randf_range(.84,.98) if tree else rng.randf_range(.86,1.06)
				if species in ["Greens","Potato","SweetPotato","Strawberries"]: scale*=1.13
				var pose:=Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*scale),point)
				groups[species].append(pose)
	for species in groups:
		for level in LOD:
			var batch:=MultiMesh.new()
			batch.transform_format=MultiMesh.TRANSFORM_3D
			batch.mesh=plants[species+"_"+level]
			batch.instance_count=groups[species].size()
			for i in batch.instance_count: batch.set_instance_transform(i,groups[species][i])
			var node:=MultiMeshInstance3D.new()
			node.name=species+"_"+level
			node.multimesh=batch
			node.material_override=finish("plant")
			if level!="near": node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			detail(node,level)
			crops.add_child(node)

static func product_for(b) -> String:
	var id:String=b.get("current_recipe","") if b is Dictionary else b.current_recipe
	var recipe:Dictionary=Definitions.RECIPES.get(id,{})
	return recipe.get("product_family","vegetables")

func build(parent:Node3D,b) -> void:
	load_plants()
	var model:Node3D=load(Definitions.BUILDING_TYPES[b.kind].asset).instantiate()
	for item in model.find_children("*","MeshInstance3D",true,false):
		var label:=str(item.name)
		detail(item,label.get_slice("_",1))
		for i in item.mesh.get_surface_count():
			var key:=str(item.mesh.surface_get_material(i).resource_name).trim_prefix("Garden_")
			if label.begins_with("Glass_"):
				key="glass"
				item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif label.begins_with("Beds_") and key=="finish": key="soil"
			item.set_surface_override_material(i,finish(key))
	for child in model.find_children("*","",true,false): child.owner=null
	for child in model.get_children(): child.reparent(parent,false)
	model.free()
	plant_set(parent,b,product_for(b))
	if parent.has_node("Lights"):
		var lamp:=OmniLight3D.new()
		lamp.name="GrowLight"
		lamp.position.y=2.5
		lamp.omni_range=Definitions.BUILDINGS[b.kind].size.x
		lamp.light_color=Color("ffe6ad")
		lamp.visible=false
		parent.add_child(lamp)
		parent.get_node("Lights").hide()

static func sync(parent:Node3D,b,progress:float,delta:float=0.) -> void:
	if b.under_construction or not parent.has_meta("crop"): return
	var product:=product_for(b)
	if parent.get_meta("crop")!=product: plant_set(parent,b,product)
	var lights:=parent.get_node_or_null("Lights")
	if lights==null: return
	var active:bool=b.operation_working and b.enabled and b.hp>0 and b.condition>0 and b.mode=="production"
	lights.visible=active
	parent.get_node("GrowLight").visible=active
	var gantry:=parent.get_node_or_null("Gantry") as Node3D
	if gantry!=null and (active or not gantry.has_meta("positioned")):
		# Five return trips per harvest. A stopped machine holds its last pose.
		var target:=-14.*cos(TAU*5.*progress)
		if delta>0. and gantry.has_meta("positioned"):
			gantry.position.z=lerpf(gantry.position.z,target,1.-exp(-16.*delta))
		else:
			gantry.position.z=target
		gantry.set_meta("positioned",true)

static func pipe(view,parent:Node3D,kind:String) -> void:
	for port in Definitions.BUILDING_TYPES[kind].ports:
		var direction:Vector2i=preload("res://scripts/industrial_modules.gd").DIRECTIONS[port.direction]
		var axis:=Vector3(direction.x,0,direction.y)
		var center:=Vector3(0,.35,0)
		var stub:=Marker3D.new()
		stub.name="Port_"+port.id
		stub.position=center+axis
		parent.add_child(stub)
		var tube:=view.cylinder(parent,.095,1.,center+axis*.5,PIPE) as MeshInstance3D
		tube.rotation=Vector3(direction.y,0,-direction.x)*PI*.5
		var collar:=view.cylinder(parent,.14,.13,center+axis*.91,STEEL) as MeshInstance3D
		collar.rotation=tube.rotation
		view.box(parent,Vector3(.22,.25,.22),axis*.65+Vector3.UP*.125,STEEL)
	view.sphere(parent,.13,Vector3.UP*.35,PIPE)
