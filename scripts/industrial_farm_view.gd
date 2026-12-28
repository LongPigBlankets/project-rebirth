extends RefCounted
## Crop templates and fixed plant share a GLB. One instanced crop is drawn per farm.
const Works=preload("res://scripts/craft_works_view.gd")
const Cart = preload("res://scripts/cart_logistics.gd")
static var glass:StandardMaterial3D
static var finish:ShaderMaterial

static func build(parent:Node3D,b) -> void:
	var model:Node3D=load(Definitions.BUILDING_TYPES[b.kind].asset).instantiate()
	if finish==null:
		finish=ShaderMaterial.new()
		finish.shader=preload("res://shaders/crop_field.gdshader")
		glass=StandardMaterial3D.new()
		glass.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		glass.albedo_color=Color(.53,.71,.77,.18)
		glass.roughness=.24
	var crops:={}
	for item in model.find_children("*","MeshInstance3D",true,false):
		if str(item.name).begins_with("FarmPlants_") or str(item.name).begins_with("FarmDistant_"):
			crops[str(item.name).trim_prefix("FarmPlants_")]=item.mesh
			item.free()
		else:
			item.material_override=glass if item.name=="FarmWindowglass" else Works._well_finish(String(item.name).trim_prefix("Farm"),false,Works._has_finish(item))
	parent.add_child(model)
	parent.set_meta("farm_crops",crops)
	var field:=MultiMeshInstance3D.new()
	field.name="Harvest"
	field.material_override=finish
	var tiles:=MultiMesh.new()
	tiles.transform_format=MultiMesh.TRANSFORM_3D
	var nx:=12 if b.kind=="industrial_farm_g1" else 13
	var nz:=10 if b.kind=="industrial_farm_g1" else 12
	tiles.instance_count=nx*nz
	var distant:=MultiMesh.new()
	distant.transform_format=MultiMesh.TRANSFORM_3D
	distant.instance_count=tiles.instance_count
	for i in nx:
		for j in nz:
			var pos:=Vector3(10+(i+.5-nx*.5)*6,0,(j+.5-nz*.5)*4)
			# A regular turn showed as a chequerboard: turn by position, and let the stand vary a little in height.
			var turn:=hash(Vector2i(i*7+3,j*13+5))
			var unit:=Transform3D(Basis(Vector3.UP,PI*(turn%2)).scaled(Vector3(1.,.9+.2*float(turn/2%16)/15.,1.)),pos)
			tiles.set_instance_transform(i*nz+j,unit)
			distant.set_instance_transform(i*nz+j,unit)
	field.multimesh=tiles
	field.visibility_range_end=110.
	parent.add_child(field)
	var far:=MultiMeshInstance3D.new()
	far.name="DistantHarvest"
	far.material_override=finish
	far.multimesh=distant
	far.visibility_range_begin=110.
	far.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(far)
	var spray=model.find_child("FarmSpray",true,false)
	if spray:
		var water:=StandardMaterial3D.new()
		water.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		water.albedo_color=Color(.72,.90,1,.27)
		spray.material_override=water
		spray.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		spray.visible=false
		parent.set_meta("farm_spray",spray)
	set_crop(parent,b)
	parent.set_meta("loaders",[model.find_child("FarmLoader0",true,false),model.find_child("FarmLoader1",true,false)])
	var boom=model.find_child("FarmBoom",true,false)
	if boom: parent.set_meta("farm_boom",boom)

static func set_crop(parent:Node3D,b) -> void:
	var recipe:Dictionary=Definitions.cached_recipe(b.kind,b.current_recipe)
	var crop:String=recipe.production.get("crop","grains")
	parent.get_node("Harvest").multimesh.mesh=parent.get_meta("farm_crops")[crop]
	parent.get_node("DistantHarvest").multimesh.mesh=parent.get_meta("farm_crops")["FarmDistant_"+crop]
	parent.set_meta("harvest_order",b.current_recipe)

static func sync(parent:Node3D,b,state,delta:float) -> void:
	if not parent.has_meta("farm_crops"): return
	if parent.get_meta("harvest_order")!=b.current_recipe: set_crop(parent,b)
	if parent.has_meta("farm_boom"):
		var boom:Node3D=parent.get_meta("farm_boom")
		boom.position.z=-21.8*cos(TAU*state.recipe_progress(b))
	if parent.has_meta("farm_spray"):
		var jets:Node3D=parent.get_meta("farm_spray")
		jets.visible=b.operation_working and b.enabled and b.hp>0
		if parent.has_meta("farm_boom"): jets.position.z=parent.get_meta("farm_boom").position.z
	var arms:Array=parent.get_meta("loaders")
	for j in 2:
		var bay:=Definitions.farm_tile(b,Vector2i(3+4*j,23))
		var target:=.87 if j==0 else -.87
		for vehicle in state.frontier.carts:
			if Cart.single_good(vehicle) and Cart.position(vehicle).distance_to(Definitions.tile_center(bay))<3.0:
				target=0.
				break
		arms[j].rotation.y=move_toward(arms[j].rotation.y,target,maxf(delta,0.)*2.)
