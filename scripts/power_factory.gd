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
static func create(kind:String) -> Node3D:
	if not supports(kind): return null
	# Chambers and lances ship with the steelworks assets; everything else with the power kit.
	var folder:String="steelworks" if kind in CHAMBERS or kind in LANCES else "power"
	var path:String="res://assets/buildings/"+folder+"/"+kind+".glb"
	# Modules installed by asset-promote --new name their model in the catalog.
	if kind not in SUPPORTED: path=Routes.asset(kind)
	if kind=="injection_lance": path="res://assets/buildings/steelworks/salvage/injection_lance_silo.glb"
	return create_from(kind,path)
static func create_from(kind:String,path:String) -> Node3D:
	if not ResourceLoader.exists(path): return null
	var model:Node3D=load(path).instantiate()
	model.name="DetailedPower_"+kind
	var works:Script=preload("res://scripts/power_model.gd")
	if model.find_child("BellowsBeam",true,false)!=null: works=preload("res://scripts/lance_model.gd")
	elif model.find_child("CompressorBeam",true,false)!=null: works=preload("res://scripts/beam_compressor_model.gd")
	elif model.find_child("ArcElectrode0",true,false)!=null: works=preload("res://scripts/arc_furnace_model.gd")
	elif kind.begins_with("machine_tool_"): works=preload("res://scripts/machine_tool_model.gd")
	elif kind in Definitions.PROCESS_TOWERS: works=preload("res://scripts/process_tower_model.gd")
	elif kind in Definitions.REFORMERS: works=preload("res://scripts/reformer_model.gd")
	elif kind in Definitions.COKERS: works=preload("res://scripts/coker_model.gd")
	elif kind in Definitions.LIQUID_REACTORS: works=preload("res://scripts/liquid_reactor_model.gd")
	elif kind in Definitions.CONTACTORS: works=preload("res://scripts/contactor_rain_model.gd")
	elif kind in Definitions.ROLLING_MILLS: works=preload("res://scripts/rolling_plant_model.gd")
	elif kind in Definitions.PRESSES: works=preload("res://scripts/press_plant_model.gd")
	elif kind in Definitions.ELECTROLYSERS: works=preload("res://scripts/electrolyser_model.gd")
	elif kind=="granulator_g1": works=preload("res://scripts/granulator_salvage_model.gd")
	elif kind in Definitions.GRANULATORS: works=preload("res://scripts/granulator_model.gd")
	elif kind in Definitions.SETTLING_TANKS: works=preload("res://scripts/settling_tank_model.gd")
	elif kind in Definitions.COMPRESSORS: works=preload("res://scripts/compressor_plant_model.gd") # the first grade, with its beam, is above
	elif kind in Definitions.CONDENSERS: works=preload("res://scripts/condenser_plant_model.gd")
	elif kind in Definitions.DRAWING: works=preload("res://scripts/drawing_plant_model.gd")
	elif kind.begins_with("assembly_g"): works=preload("res://scripts/assembly_model.gd")
	elif model.find_child("MixerRotor",true,false)!=null or model.find_child("MixerPot",true,false)!=null or model.find_child("MixerShaft",true,false)!=null: works=preload("res://scripts/mixer_model.gd")
	model.set_script(works)
	var level=preload("res://scripts/coolant.gd").view(kind)
	if preload("res://scripts/coolant.gd").vessel(kind) and level==null:
		preload("res://scripts/tank_finish.gd").dress(model,kind)
		return model
	configure(model,preload("res://scripts/building_finish.gd").industry(kind))
	if preload("res://scripts/loose_store.gd").is_store(kind): preload("res://scripts/loose_store.gd").dress(model,kind)
	if preload("res://scripts/mixed_store.gd").is_store(kind): preload("res://scripts/mixed_store.gd").dress(model,kind)
	if preload("res://scripts/pallet_store.gd").is_store(kind): preload("res://scripts/pallet_store.gd").dress(model,kind)
	if level!=null: level.dress(model)
	if kind=="water_wheel": add_froth(model)
	if model.has_method("fit"): model.fit()
	preload("res://scripts/process_couplings.gd").fit(model,kind)
	preload("res://scripts/module_pose_model.gd").bind(model,Routes.row(kind))
	preload("res://scripts/detail_levels.gd").allow_for_size(model)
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
			# Two models may use one name for two finishes or two pictures, so the name alone is not enough.
			var key:String="%s|%s|%.2f|%.2f|%s|%s"%[id,paint_industry,original.metallic,original.roughness,original.albedo_color.to_html(),original.albedo_texture.resource_path if original.albedo_texture!=null else ""]
			if not materials.has(key):
				var material:StandardMaterial3D=original.duplicate()
				material.vertex_color_use_as_albedo=true
				material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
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
