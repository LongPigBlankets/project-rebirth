extends RefCounted
## Installed grade-aware pipe visuals. Routing and hydraulic rules are separate.
const CONTENTS_SHADER=preload("res://shaders/pipe_contents.gdshader")
const CLOTH_SHADER=preload("res://shaders/pipe_cloth_contents.gdshader")
static var _cloth_materials:Dictionary={}
static var _contract:Dictionary={}
static var _materials:Dictionary={}

static func contract() -> Dictionary:
	if _contract.is_empty():
		_contract=JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/pipe_visuals.json"))
	return _contract.duplicate(true)

static func contents_material(good:String,body:BaseMaterial3D=null) -> ShaderMaterial:
	var data:=contract()
	if not data.indicators.has(good):return null
	var key:=good if body==null else good+"/"+body.resource_name
	if not _materials.has(key):
		var info:Dictionary=data.indicators[good]
		var m:=ShaderMaterial.new();m.shader=CONTENTS_SHADER;m.resource_name="PipeContents_"+good
		m.set_shader_parameter("contents_color",Color(info.color))
		m.set_shader_parameter("paired",info.phase=="gas")
		m.set_shader_parameter("gas_gap_half_m",float(data.gas_band_gap_m)*.5)
		m.set_shader_parameter("body_color",Color("A66A44"))
		if body!=null:
			m.set_shader_parameter("body_color",body.albedo_color)
			m.set_shader_parameter("body_roughness",body.roughness)
			m.set_shader_parameter("body_metallic",body.metallic)
			m.set_shader_parameter("body_has_texture",body.albedo_texture!=null)
			if body.albedo_texture!=null:m.set_shader_parameter("body_texture",body.albedo_texture)
			m.set_shader_parameter("body_has_roughness",body.roughness_texture!=null)
			if body.roughness_texture!=null:m.set_shader_parameter("body_roughness_texture",body.roughness_texture)
		_materials[key]=m
	return _materials[key]

static func cloth_material(good:String) -> ShaderMaterial:
	var data:=contract()
	if not data.indicators.has(good):return null
	if not _cloth_materials.has(good):
		var m:=ShaderMaterial.new();m.shader=CLOTH_SHADER;m.resource_name="PipeCloth_"+good
		m.set_shader_parameter("contents_color",Color(data.indicators[good].color))
		m.set_shader_parameter("weave",load("res://assets/materials/pipes/ClothWeave.png"))
		_cloth_materials[good]=m
	return _cloth_materials[good]

static func material_for(mesh:MeshInstance3D,good:String) -> ShaderMaterial:
	var role:String=str(mesh.get_meta("pipe_body_role",mesh.get_meta("extras",{}).get("pipe_body_role","Copper")))
	if role!="Copper":
		for surface in mesh.mesh.get_surface_count():
			var body:=mesh.mesh.surface_get_material(surface) as BaseMaterial3D
			if body!=null and body.resource_name=="Pipe_"+role:return contents_material(good,body)
	return contents_material(good)

static func set_contents(root:Node,good:String) -> bool:
	var m:=contents_material(good)
	if m==null:return false
	for child in root.find_children("*","MeshInstance3D",true,false):
		for surface in child.mesh.get_surface_count():
			var base:Material=child.mesh.surface_get_material(surface)
			if base!=null and base.resource_name=="Pipe_Contents":
				child.set_surface_override_material(surface,material_for(child,good))
			elif base!=null and base.resource_name=="Pipe_ContentsCloth":
				child.set_surface_override_material(surface,cloth_material(good))
	root.set_meta("contents_id",good)
	return true

static func set_lod(root:Node,lod:String="near") -> void:
	assert(lod in ["near","medium","far"])
	for child in root.find_children("*","MeshInstance3D",true,false):
		for tier in ["near","medium","far"]:
			if str(child.name).ends_with("_"+tier):child.visible=tier==lod

static func load_candidate(path:String,lod:String="near") -> Node3D:
	var doc:=GLTFDocument.new();var state:=GLTFState.new()
	if doc.append_from_file(path,state)!=OK:return null
	var root:=doc.generate_scene(state)
	for child in root.find_children("*","MeshInstance3D",true,false):
		for i in child.mesh.get_surface_count():
			var material:=child.mesh.surface_get_material(i) as BaseMaterial3D
			preload("res://scripts/building_finish.gd").concrete(material)
	set_lod(root,lod)
	return root

static func create(piece:String,good:String="water",lod:String="near",grade:int=2) -> Node3D:
	var catalog:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/pipe_assets.json"))
	for entry in catalog.assets:
		if str(entry.id)==piece and int(entry.get("grade",2))==grade:
			var model:=load_candidate(ProjectSettings.globalize_path(entry.asset),lod)
			if model!=null and not set_contents(model,good):model.free();return null
			return model
	return null
