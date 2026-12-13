extends RefCounted
## Installed and candidate flat-belt visual control. One phase drives both lanes of a double route.
const SHADER=preload("res://shaders/flat_conveyor_belt.gdshader")
static func contract()->Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/flat_conveyor_visuals.json"))
static func allows_size(variant:String,size_class:String)->bool:
	var variants:Dictionary=contract().variants
	return variants.has(variant) and size_class in variants[variant].allowed_sizes
static func load_candidate(path:String,lod:String="near")->Node3D:
	if lod not in ["near","medium","far"]:return null
	var doc:=GLTFDocument.new();var state:=GLTFState.new()
	if doc.append_from_file(path,state)!=OK:return null
	var root:=doc.generate_scene(state)
	bind(root)
	for mesh in root.find_children("*","MeshInstance3D",true,false):
		mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_"+lod)
	return root
static func bind(root:Node3D)->void:
	var belts:Array=[]
	for mesh in root.find_children("*","MeshInstance3D",true,false):
		for i in mesh.mesh.get_surface_count():
			var base:StandardMaterial3D=mesh.mesh.surface_get_material(i)
			if base.resource_name in ["Conveyor_Canvas","Conveyor_Rubber"]:
				var material:=ShaderMaterial.new();material.shader=SHADER;material.set_shader_parameter("belt_texture",base.albedo_texture);material.set_shader_parameter("canvas",base.resource_name=="Conveyor_Canvas")
				material.set_shader_parameter("loop_length_m",4.0*(2.0-.134-.010)+TAU*.134)
				mesh.set_surface_override_material(i,material);belts.append(material)
	root.set_meta("belt_materials",belts);root.set_meta("travel_m",0.0)
static func set_travel(root:Node3D,travel_m:float)->bool:
	if not is_finite(travel_m) or travel_m<0:return false
	for material in root.get_meta("belt_materials",[]):material.set_shader_parameter("travel_m",travel_m)
	root.set_meta("travel_m",travel_m);return true

static func create(grade:int,variant:String)->Node3D:
	if grade<1 or grade>4 or variant not in ["single","double"]:return null
	return load("res://scripts/workshop_factory.gd").create("flat_conveyor_g%d_%s"%[grade,variant])
