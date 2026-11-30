extends RefCounted
const SUPPORTED=["coking_furnace","water_wheel","piston_chamber","shaft_corner","shaft_tee","shaft_cross","electric_turbine","burner_g1","burner_g2","burner_g3","burner_g4","process_chamber_g2","process_chamber_g3","process_chamber_g4","injection_lance","electric_injection_lance"]
## Mill and shaft pieces: moving parts, one shared 10k-triangle and 5.3 m envelope.
const POWER_KIT=["coking_furnace","water_wheel","piston_chamber","shaft_corner","shaft_tee","shaft_cross","electric_turbine"]
## Metallurgy rungs built from the same kit. Placeable prototypes: no recipes yet, and each carries
## its own triangle and height budget from tools/candidates.
const BURNERS=["burner_g1","burner_g2","burner_g3","burner_g4"]
const CHAMBERS=["process_chamber_g2","process_chamber_g3","process_chamber_g4"]
const LANCES=["injection_lance","electric_injection_lance"]
const PROTOTYPES=["burner_g1","burner_g2","burner_g3","burner_g4","process_chamber_g2","process_chamber_g3","process_chamber_g4","injection_lance","electric_injection_lance"]
const MAPS={"Power_Iron":"steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron","Power_Brick":"steelworks/octagonal/heat_source_octagonal_Pilot_Kiln_Brick","Power_Stone":"steelworks/chamber/process_chamber_industrial_Pilot_Chamber_Refractory","Power_Blue":"steelworks/chamber/process_chamber_industrial_Pilot_Chamber_BlueShell","Power_Timber":"storage/timber_storage_Storage_Timber"}
static var materials:Dictionary={}
const Routes=preload("res://scripts/module_routes.gd")
static func supports(kind:String) -> bool:
	return kind in SUPPORTED or Routes.factory(kind)=="power"
static func create(kind:String,hillside:bool=false,wall_tiers:int=1,wall_angle:int=0) -> Node3D:
	if not supports(kind): return null
	# Chambers and lances ship with the steelworks assets; everything else with the power kit.
	var folder:String="steelworks" if kind in CHAMBERS or kind in LANCES else "power"
	var path:String="res://assets/buildings/"+folder+"/"+kind+".glb"
	# Modules installed by asset-promote --new name their model in the catalog.
	if not Routes.asset(kind).is_empty(): path=Routes.asset(kind)
	return create_from(kind,path,hillside,wall_tiers,wall_angle)
static func create_from(kind:String,path:String,hillside:bool=false,wall_tiers:int=1,wall_angle:int=0) -> Node3D:
	if not ResourceLoader.exists(path): return null
	var model:Node3D=load(path).instantiate()
	model.name="DetailedPower_"+kind
	if kind=="block_processing_station_g1":
		model.get_node("SplitStones").hide()
		model.get_node("SizedFeed").hide()
	if kind=="block_handling_g1": model.get_node("Jib/HookBlock/FaceSlings").hide()
	if kind=="pit_development_g1":
		model.get_node("FlatCut").visible=not hillside
		model.get_node("HillsideCut").visible=hillside
	if kind=="shaft_depth_works_g1": preload("res://scripts/mine_cart.gd").powered_pose(model,0,false)
	if kind == "quarry_wall_support_g1": preload("res://scripts/mine_support.gd").assemble(model,wall_tiers,wall_angle)
	model.set_script(preload("res://scripts/power_model.gd"))
	configure(model,preload("res://scripts/building_finish.gd").industry(kind))
	if kind=="concentrate_beneficiation_g1": preload("res://scripts/iron_jig_view.gd").install(model)
	if kind=="water_wheel": add_froth(model)
	preload("res://scripts/module_pose_model.gd").bind(model,Routes.row(kind))
	return model
static func add_froth(model:Node3D) -> void:
	# Churned water where the paddles cut the river surface, plus spray where they lift out.
	# Each wheel owns its materials because phase, churn and river direction differ per wheel.
	var surface:=MeshInstance3D.new(); surface.name="WheelFroth"
	var plane:=PlaneMesh.new(); plane.size=Vector2(2.05,12.0); surface.mesh=plane
	surface.position=Vector3(-1.975,-.10,0)
	var spray:=MeshInstance3D.new(); spray.name="WheelSpray"
	# Two crossed 1.9 × 1.4 m sheets, so the spray reads from any camera angle.
	var sheets:=SurfaceTool.new(); sheets.begin(Mesh.PRIMITIVE_TRIANGLES)
	for corners in [[Vector3(-.95,-.7,0),Vector3(.95,-.7,0),Vector3(.95,.7,0),Vector3(-.95,.7,0)],[Vector3(0,-.7,-.95),Vector3(0,-.7,.95),Vector3(0,.7,.95),Vector3(0,.7,-.95)]]:
		for i in [0,1,2,0,2,3]: sheets.add_vertex(corners[i])
	spray.mesh=sheets.commit()
	spray.position=Vector3(-1.865,.58,2.71)
	for sheet in [surface,spray]:
		var material:=ShaderMaterial.new(); material.shader=preload("res://shaders/wheel_froth.gdshader")
		material.set_shader_parameter("spray",sheet==spray)
		sheet.material_override=material
		sheet.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		model.add_child(sheet)
static func configure(node:Node,paint_industry:String="power") -> void:
	if node is MeshInstance3D:
		for index in range(node.mesh.get_surface_count()):
			var original:StandardMaterial3D=node.mesh.surface_get_material(index)
			var id:String=original.resource_name
			var key:String=id+"|"+paint_industry
			if not materials.has(key):
				var material:StandardMaterial3D=original.duplicate()
				material.vertex_color_use_as_albedo=true
				material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				var token:=preload("res://scripts/style_tokens.gd").token_for(id)
				if not bool(preload("res://scripts/style_tokens.gd").material(token).get("preserve_finish",false)):
					material.normal_scale=.16
				if id=="Power_Timber": material.albedo_color=Color(.68,.61,.53) # weathered timber; darker or redder tints read as rusted iron
				if id=="Power_Stone": material.albedo_color=Color(.52,.53,.51)
				if id=="Power_Brick": material.albedo_color=Color(.75,.70,.65)
				if MAPS.has(id):
					var prefix:String="res://assets/buildings/"+MAPS[id]
					var timber:bool=id=="Power_Timber"
					material.albedo_texture=load(prefix+("_Color.png" if timber else "_color.png"))
					material.normal_enabled=true
					material.normal_texture=load(prefix+("_Normal.png" if timber else "_normal.png"))
					material.roughness_texture=load(prefix+("_Roughness.png" if timber else "_roughness.png"))
				preload("res://scripts/building_finish.gd").polish_metal(material)
				preload("res://scripts/building_finish.gd").paint_accent(material,paint_industry)
				materials[key]=material
			node.set_surface_override_material(index,materials[key])
		var label:String=node.name
		if label.ends_with("_near"): node.visibility_range_end=40
		if label.ends_with("_medium"): node.visibility_range_begin=40; node.visibility_range_end=100
		if label.ends_with("_far"): node.visibility_range_begin=100
		node.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	for child in node.get_children(): configure(child,paint_industry)
