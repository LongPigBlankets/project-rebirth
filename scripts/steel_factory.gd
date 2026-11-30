extends RefCounted
## Shared, renderer-culled steelworks meshes. Gameplay remains in IndustrialModules.
const SUPPORTED=["heat_source","carbon_feeder","process_chamber","rudimentary_ventilation","casting_mould","cooling","exhaust_tower","exhaust_chimneys","furnace"]
const RANGES={"Steel_near":Vector2(0,40),"Steel_medium":Vector2(40,100),"Steel_far":Vector2(100,0)}
static var masonry:StandardMaterial3D
static func brick_material() -> StandardMaterial3D:
	if masonry==null:
		masonry=preload("res://scripts/kiln_factory.gd").brick_material().duplicate()
		masonry.resource_name="Steelworks_Masonry"; masonry.normal_scale=.10
	return masonry
static func create(kind:String,compact_furnace:bool=false,furnace_layout:int=3) -> Node3D:
	if kind not in SUPPORTED: return null
	# Session-only visual pilot; default assets and saves remain unchanged.
	if kind=="heat_source" and "--heat-source-pilot" in OS.get_cmdline_user_args():
		return load("res://scripts/heat_pilot_factory.gd").create()
	var path:="res://assets/buildings/steelworks/"+kind+".glb"
	if kind in ["exhaust_tower","exhaust_chimneys"]: path="res://assets/buildings/steelworks/exhaust/"+kind+".glb"
	if kind=="furnace": path="res://assets/buildings/furnace/basic_blast_furnace.glb"
	if kind=="furnace" and compact_furnace: path="res://assets/buildings/furnace/basic_blast_furnace_compact.glb"
	if kind=="heat_source" and "--heat-source-legacy" not in OS.get_cmdline_user_args():
		var octagonal:="res://assets/buildings/steelworks/octagonal/heat_source_octagonal.glb"
		if ResourceLoader.exists(octagonal): path=octagonal
	if kind=="rudimentary_ventilation" and "--ventilation-legacy" not in OS.get_cmdline_user_args():
		var salvaged:="res://assets/buildings/steelworks/ventilation/ventilation_salvaged.glb"
		if ResourceLoader.exists(salvaged): path=salvaged
	if kind=="carbon_feeder" and "--carbon-source-legacy" not in OS.get_cmdline_user_args():
		var carbon:="res://assets/buildings/steelworks/carbon/carbon_grinder.glb"
		if ResourceLoader.exists(carbon): path=carbon
	if kind=="process_chamber" and "--process-chamber-legacy" not in OS.get_cmdline_user_args():
		var chamber:="res://assets/buildings/steelworks/chamber/process_chamber_industrial.glb"
		if ResourceLoader.exists(chamber): path=chamber
	if kind=="casting_mould" and "--casting-legacy" not in OS.get_cmdline_user_args():
		var casting:="res://assets/buildings/steelworks/casting/casting_press.glb"
		if ResourceLoader.exists(casting): path=casting
	if kind=="cooling" and "--cooling-legacy" not in OS.get_cmdline_user_args():
		var cooler:="res://assets/buildings/steelworks/cooling/cooling_spray.glb"
		if ResourceLoader.exists(cooler): path=cooler
	var reviewed_path:=preload("res://scripts/module_routes.gd").asset(kind)
	if not reviewed_path.is_empty() and (kind!="furnace" or (not compact_furnace and furnace_layout>=3)): path=reviewed_path
	if not ResourceLoader.exists(path): return null
	var scene:=load(path) as PackedScene
	if scene==null: return null
	var model:Node3D=scene.instantiate()
	model.name="DetailedSteel_"+kind
	if kind=="rudimentary_ventilation" and model.find_child("VentilationPinion",true,false)!=null:
		model.set_script(load("res://scripts/ventilation_model.gd"))
	if kind=="carbon_feeder" and model.find_child("CarbonLoaderCrank",true,false)!=null:
		model.set_script(load("res://scripts/carbon_model.gd"))
	if kind=="process_chamber" and model.find_child("ChamberLid",true,false)!=null:
		model.set_script(load("res://scripts/process_chamber_model.gd"))
	if kind=="casting_mould" and model.find_child("CastingRig",true,false)!=null:
		preload("res://scripts/casting_model.gd").bind(model)
	if kind=="cooling" and model.find_child("CoolingRig",true,false)!=null:
		model.set_script(load("res://scripts/cooling_model.gd"))
	if kind=="process_chamber" and model.find_child("CarbonRoundInlet",true,false)==null and "--carbon-source-legacy" not in OS.get_cmdline_user_args():
		var adapter:="res://assets/buildings/steelworks/carbon/carbon_chamber_adapter.glb"
		if ResourceLoader.exists(adapter):
			var inlet:Node3D=load(adapter).instantiate()
			inlet.name="CarbonRoundInlet"
			model.add_child(inlet)
	configure(model)
	if model.has_method("sync_state"): model.sync_state(false,false,false)
	if model.has_method("sync_cycle"): model.sync_cycle(0,0,false,false,0,false)
	if model.has_method("sync_cooling"): model.sync_cooling(0,0,false,false,false,false)
	var engine:=model.find_child("MountedEngine",true,false) as Node3D
	if engine!=null: engine.visible=false
	return model
static func configure(node:Node) -> void:
	if node is MeshInstance3D:
		for i in range(node.mesh.get_surface_count()):
			if node.mesh.surface_get_material(i).resource_name=="Kiln_Brick": node.set_surface_override_material(i,brick_material())
			var material:StandardMaterial3D=node.mesh.surface_get_material(i)
			# The soot ORM map already transitions metal into matte deposits.
			# A global roughness multiplier would polish the soot and darken its clean edge.
			if material.resource_name!="Chimney_RimSoot":
				preload("res://scripts/building_finish.gd").polish_metal(material)
			preload("res://scripts/building_finish.gd").paint_accent(material,"metallurgy")
			if material.resource_name.begins_with("Chimney_"):
				# Preserve clean PBR metal; never rebind the legacy rusty iron maps.
				material.vertex_color_use_as_albedo=true
				material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			# GLBs embed self-contained bakes for portability; bind identical maps
			# back to existing resources so the grinder/adapter do not duplicate VRAM.
			var maps:=""
			if material.resource_name=="Furnace_Iron": maps="res://assets/buildings/steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron"
			if material.resource_name=="Furnace_Brick": maps="res://assets/buildings/steelworks/octagonal/heat_source_octagonal_Pilot_Kiln_Brick"
			if material.resource_name=="Furnace_Refractory": maps="res://assets/buildings/steelworks/chamber/process_chamber_industrial_Pilot_Chamber_Refractory"
			if material.resource_name.begins_with("Furnace_"):
				material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				material.vertex_color_use_as_albedo=true
				material.normal_scale=.18
			if material.resource_name=="Carbon_WornIron": maps="res://assets/buildings/steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron"
			if material.resource_name=="Carbon_Brick": maps="res://assets/buildings/steelworks/octagonal/heat_source_octagonal_Pilot_Kiln_Brick"
			if material.resource_name=="Chamber_Iron": maps="res://assets/buildings/steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron"
			if material.resource_name=="Chamber_Brick": maps="res://assets/buildings/steelworks/octagonal/heat_source_octagonal_Pilot_Kiln_Brick"
			if material.resource_name=="Cast_Iron": maps="res://assets/buildings/steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron"
			if material.resource_name=="Cast_Blue": maps="res://assets/buildings/steelworks/chamber/process_chamber_industrial_Pilot_Chamber_BlueShell"
			if material.resource_name=="Cast_Refractory": maps="res://assets/buildings/steelworks/chamber/process_chamber_industrial_Pilot_Chamber_Refractory"
			if material.resource_name=="Cool_Iron": maps="res://assets/buildings/steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron"
			if material.resource_name=="Cool_Blue": maps="res://assets/buildings/steelworks/chamber/process_chamber_industrial_Pilot_Chamber_BlueShell"
			if material.resource_name=="Cool_Concrete": maps="res://assets/buildings/steelworks/chamber/process_chamber_industrial_Pilot_Chamber_Refractory"
			if material.resource_name=="Exhaust_Iron": maps="res://assets/buildings/steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron"
			if material.resource_name=="Exhaust_Blue": maps="res://assets/buildings/steelworks/chamber/process_chamber_industrial_Pilot_Chamber_BlueShell"
			if material.resource_name=="Exhaust_Concrete": maps="res://assets/buildings/steelworks/chamber/process_chamber_industrial_Pilot_Chamber_Refractory"
			if material.resource_name=="Exhaust_Brick": maps="res://assets/buildings/steelworks/octagonal/heat_source_octagonal_Pilot_Kiln_Brick"
			if material.resource_name=="Exhaust_Brown":
				maps="res://assets/buildings/steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron"
				material.albedo_color=Color(.82,.60,.40)
			if not maps.is_empty():
				material.albedo_texture=load(maps+"_color.png")
				material.normal_texture=load(maps+"_normal.png")
				material.roughness_texture=load(maps+"_roughness.png")
			if material.resource_name.begins_with("Vault_") or material.resource_name.begins_with("Vent_") or material.resource_name.begins_with("Carbon_") or material.resource_name.begins_with("Chamber_") or material.resource_name.begins_with("Cast_") or material.resource_name.begins_with("Cool_") or material.resource_name.begins_with("Exhaust_"):
				material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				material.vertex_color_use_as_albedo=true
				material.normal_scale=.18
		var level:String=str(node.name).get_slice("_",str(node.name).get_slice_count("_")-1)
		var limits:Vector2=RANGES.get("Steel_"+level,Vector2.ZERO)
		node.visibility_range_begin=limits.x; node.visibility_range_end=limits.y
		# Independent merged meshes cannot share hysteresis state: a model first
		# seen in the margin can otherwise have NO visible LOD. Exact boundaries
		# keep first-frame visibility deterministic without overlap or fade cost.
		node.visibility_range_begin_margin=0
		node.visibility_range_end_margin=0
		node.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	for child in node.get_children(): configure(child)
