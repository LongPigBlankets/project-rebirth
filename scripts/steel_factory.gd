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
const MODELS={"heat_source":"salvage/heat_source_tunnel","carbon_feeder":"salvage/carbon_source_drum","process_chamber":"chamber/process_chamber_drum","rudimentary_ventilation":"salvage/ventilation_blower","casting_mould":"salvage/casting_ingot_wheel","cooling":"salvage/cooling_ubend","exhaust_tower":"salvage/exhaust_small_chimney","exhaust_chimneys":"salvage/exhaust_brick_chimney"}
static func create(kind:String) -> Node3D:
	if kind not in SUPPORTED: return null
	var path:="res://assets/buildings/furnace/furnace_tall_g1.glb" if kind=="furnace" else "res://assets/buildings/steelworks/%s.glb"%MODELS[kind]
	if not ResourceLoader.exists(path): return null
	var scene:=load(path) as PackedScene
	if scene==null: return null
	var model:Node3D=scene.instantiate()
	model.name="DetailedSteel_"+kind
	if kind=="rudimentary_ventilation" and model.find_child("VentilationRotor",true,false)!=null: model.set_script(load("res://scripts/ventilation_blower_model.gd"))
	if kind=="heat_source" and model.find_child("HeatSkip",true,false)!=null: model.set_script(load("res://scripts/heat_model.gd"))
	if kind=="carbon_feeder" and model.find_child("CarbonLoaderCrank",true,false)!=null:
		model.set_script(load("res://scripts/carbon_model.gd"))
	if kind=="process_chamber" and model.find_child("ChamberLid",true,false)!=null:
		model.set_script(load("res://scripts/process_chamber_model.gd"))
	if kind=="casting_mould" and model.find_child("CastingWheel",true,false)!=null: model.set_script(load("res://scripts/casting_wheel_model.gd"))
	if kind=="cooling" and model.find_child("DriveWheel",true,false)!=null: model.set_script(load("res://scripts/cooling_ubend_model.gd"))
	configure(model)
	if kind in ["process_chamber","carbon_feeder","heat_source","rudimentary_ventilation","exhaust_tower","exhaust_chimneys","casting_mould","cooling","furnace"]: preload("res://scripts/power_factory.gd").configure(model,"metallurgy") # The same iron and sheet metal as the higher grades.
	if kind in ["process_chamber","furnace"]: # Where a Molten Metal Channel meets them.
		for metal in ["iron","steel"] if kind=="process_chamber" else ["iron"]:
			var runner:Node3D=load("res://assets/buildings/steelworks/runners/%s_%s_runner.glb"%["furnace" if kind=="furnace" else "chamber",metal]).instantiate()
			runner.name=metal.capitalize()+"Runner"
			preload("res://scripts/workshop_factory.gd").configure(runner,"metallurgy")
			preload("res://scripts/molten_channel.gd").dress(runner)
			model.add_child(runner)
		var site:Dictionary=Definitions.BUILDING_TYPES[kind]
		for port in site.ports:
			if port.id!="molten_iron" or model.find_child("Port_molten_iron",true,false)!=null: continue
			var mark:=Marker3D.new(); mark.name="Port_molten_iron"; model.add_child(mark)
			mark.position=preload("res://scripts/asset_contract.gd").position(port,site.footprint)
	if kind=="furnace": model.find_child("Yard_slag_se",true,false).hide() # Its iron runner lies there (molten_runners.gd).
	if kind=="process_chamber": preload("res://scripts/carbon_trough.gd").fit_hopper(model)
	if kind in STUBS: _stubs(model,kind)
	if model.has_method("fit"): model.fit()
	if model.has_method("sync_state"): model.sync_state(false,false,false)
	if model.has_method("sync_cycle"): model.sync_cycle(0,0,false,false,0,false)
	if model.has_method("sync_cooling"): model.sync_cooling(0,0,false,false,false,false)
	var engine:=model.find_child("MountedEngine",true,false) as Node3D
	if engine!=null: engine.visible=false
	return model
## The flanged pipe ends for heat and fumes: from the edge of the plot in to the machine, by port, in the model's own metres.
const STUBS:={"heat_source":{"exhaust":[Vector3(3,3.2,-3.3)]}}
static func _stubs(model:Node3D,kind:String) -> void:
	var Pipes=preload("res://scripts/snap_pipes.gd"); var site:Dictionary=Definitions.BUILDING_TYPES[kind]
	for port in site.ports:
		if not STUBS[kind].has(port.id): continue
		var from:Vector3=preload("res://scripts/asset_contract.gd").position(port,site.footprint); var tool:=SurfaceTool.new(); var radius:=.3
		var anchor:=Marker3D.new(); anchor.name="Port_"+port.id; model.add_child(anchor); anchor.position=from
		for to:Vector3 in STUBS[kind][port.id]:
			var way:=(to-from).normalized(); var long:=from.distance_to(to); var turn:=Basis(Quaternion(Vector3.UP,way))
			Pipes._rod(tool,(from+to)*.5,turn,radius,long)
			for at in [.05,long*.6]: Pipes._rod(tool,from+way*at,turn,radius*1.45,.1)
			var foot:=from+way*long*.6; Pipes._rod(tool,Vector3(foot.x,(foot.y-radius)*.5,foot.z),Basis.IDENTITY,.07,foot.y-radius)
			if to!=STUBS[kind][port.id][-1]:
				var bend:=SphereMesh.new(); bend.radius=radius*1.2; bend.height=radius*2.4; bend.radial_segments=16; bend.rings=8; tool.append_from(bend,0,Transform3D(Basis.IDENTITY,to))
			from=to
		var mesh:=MeshInstance3D.new(); mesh.name="Stub_"+port.id; mesh.mesh=tool.commit(); mesh.material_override=Pipes._finish("Pipe_ForgedIron"); mesh.visibility_range_end=160.; model.add_child(mesh)
static func configure(node:Node) -> void:
	if node is MeshInstance3D:
		for i in range(node.mesh.get_surface_count()):
			if node.mesh.surface_get_material(i).resource_name=="Kiln_Brick": node.set_surface_override_material(i,brick_material())
			var material:StandardMaterial3D=node.mesh.surface_get_material(i)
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
