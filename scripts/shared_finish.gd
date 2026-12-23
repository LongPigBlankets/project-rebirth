extends RefCounted
## One finishing pass over a finished building model, whichever factory made it. The factories' shared steel,
## enamel and concrete maps are almost blank, so plain surfaces get a wear layer here, measured in metres
## and independent of each model's UVs. It also sets brick size, the darkest irons, the palest slabs, and which
## part carries the industry's paint. Model files and the materials they own are never changed: every
## result is a shared copy.
const Tokens=preload("res://scripts/style_tokens.gd")
const Finish=preload("res://scripts/building_finish.gd")
const STEELWORKS:="res://assets/buildings/steelworks/"
const PAINT_WEAR:="res://assets/materials/industrial/surface_wear_paint.png"
const CONCRETE_WEAR:="res://assets/materials/industrial/surface_wear_concrete.png"
## Colour maps with real detail of their own. Everything else opaque takes a wear layer.
const DETAILED:=["Kiln_Brick","FiredBrick","Steelworks_Iron","Timber","weathering","baked albedo","_albedo","Canvas"]
## The brick picture holds 11 courses. Most models lay it once per 4.2 m, which makes a course 38 cm high.
const BRICK_REPEAT:=3.7
const BRICK_KINDS:=["boiler","burner_g2","process_chamber_g2","coking_furnace","water_wheel","piston_chamber","shaft_corner","shaft_tee","shaft_cross","compressor_g1","rolling_mill","rolling_mill_g2","steam_engine","steam_turbine","drawing_extrusion","process_heat_recovery_g2","transmission_g2","transmission_g2_corner","transmission_g2_tee","transmission_g2_cross","heat_battery_g1","joining_g1","liquid_storage_g1","crusher_g1","gas_storage_g1","gas_storage_g2","exhaust_tower","retort","brick_retort","alloy_retort","particulate_filter_g1","contactor_g1","workshop_room_electrical","workshop_room_forge","workshop_room_forge_g2","workshop_room_mechanical","workshop_room_tools","liquid_filter_g1","process_column_g1","separator_g1","machine_tool_g1","machine_works","assembly_g1","furnace_g2"]
## Laid at a course of about 18 cm.
const BRICK_HALF_KINDS:=["workshop","advanced_workshop"]
## Large and right-sized brick in one mesh: projected in metres instead of by UV.
const BRICK_MIXED_KINDS:=["burner_g1","process_heat_recovery","furnace"]
## Slab maps so pale that they burn out in daylight.
const PALE_SLABS:={"PressConcrete":.62,"JoiningConcrete":.62,"PlatingConcrete":.72,"GasReactorConcrete":.68}
## Metals whose mirror finish turned them sky blue. The value scales their roughness map.
const SOFT_METALS:={"DarkAlloy":1.0,"ForgedIron":.85,"JoiningCastIron":.85,"SatinSteel":.72,"SatinTransmissionSteel":.85,"SheetGrey":.85}
const OILED_IRON:=Color(.30,.325,.335)
## Machines that carried no industry paint, nearly all Tech Level 4 and 5: the material that takes it. Which
## colour that is comes from the tokens: chemistry has one of the new plants' accents per family (owner, 2026-12-23).
const PAINTED:={
	"furnace_g3":["CleanEnamel"],
	"ventilation_g2":["SheetGrey","CleanEnamel"],
	"ventilation_g3":["ForgedIron"],
	"exhaust_chimneys":["BrushedFittings"],
	"kaplan_turbine":["CleanEnamel"],
	"carbon_feeder_g2":["SheetGrey"],
	"casting_mould_g2":["CleanEnamel"],
	"casting_mould_g3":["CleanEnamel"],
	"workshop_room_electrical_g2":["NeutralEnamel"],
	"workshop_room_mechanical_g2":["NeutralEnamel","CleanEnamel"],
	"workshop_room_forge_g3":["SheetGrey"],
	"cooling_g2":["CleanEnamel"],
	"separator_g3":["SheetGrey"],
	"separator_g4":["SheetGrey"],
	"generator_g3":["DarkAlloy"],
	"generator_g4":["SheetGrey","CleanEnamel"],
	"generator_g5":["CleanEnamel"],
	"generator_g6":["CleanEnamel"],
	"rolling_mill_g3":["CleanEnamel"],
	"machine_tool_g4":["CleanEnamel"],
	"assembly_g3":["CabinetGrey"],
	"assembly_g4":["CabinetGrey","Iron"],
	"supercritical_turbine":["DarkAlloy"],
	"supercritical_co2_turbine":["CleanEnamel"],
	"boiler_g2":["CleanEnamel"],
	"separator_g2":["CleanEnamel"],
	"hydro_turbine":["CleanEnamel"],
	"gas_storage_g3":["DarkAlloy"],
	"workshop_room_chemical_g2":["CleanEnamel"],
	"compressor_g3":["CleanEnamel"],
	"compressor_g4":["CleanEnamel"],
	"condenser_g2":["CleanEnamel"],
	"condenser_g3":["CleanEnamel"],
	"contactor_g3":["CleanEnamel"],
	"contactor_g4":["CleanEnamel","SheetGrey"],
	"coolant_tank_g3":["CleanEnamel"],
	"coolant_tank_g4":["CleanEnamel"],
	"fractionating_tray_g2":["CleanEnamel"],
	"fractionating_tray_g3":["CleanEnamel"],
	"fractionating_tray_g4":["NeutralEnamel"],
	"liquid_filter_g3":["CleanEnamel"],
	"liquid_filter_g4":["SheetGrey","WhiteComposite"],
	"process_column_g2":["CleanEnamel"],
	"process_column_g3":["CleanEnamel"],
	"particulate_filter_g3":["CleanEnamel"],
	"particulate_filter_g4":["CleanEnamel"],
}
## Tech Level 2 machines painted past the 10% limit go back to bare iron, except nodes whose name starts so.
## Four of them carry all their paint in one mesh, so none of it can stay.
const PAINT_KEPT:={"process_chamber":["ChamberLid"],"cooling":[],"casting_mould":[],"electric_turbine":[],"rolling_mill":[]}
## Tech Level 2 and 3 modules that were as pale as Tech Level 4 and 5. The owner keeps those levels darker than
## the new plants (2026-12-23): riveted iron and brass at 2, dark painted steel at 3. Material -> coat.
const DARKENED:={
	"condenser":{"SatinSteel":"iron","SteelFittings":"brass"},
	"coolant_valve":{"TankGrey":"iron","SteelFittings":"brass"},
	"process_column_g1":{"CoatedCabinet":"iron"},
	"joining_g2":{"JoiningCastIron":"iron"},
	"furnace_g2":{"SheetGrey":"steel","CleanEnamel":"steel","Refractory":"grey"},
	"separator_g2":{"SheetGrey":"steel","SatinSteel":"gunmetal"},
	"steam_turbine":{"CleanEnamel":"steel"},
	"modern_workshop":{"SheetGrey":"grey","SatinSteel":"steel"},
	"workshop_room_tools_g2":{"SheetGrey":"grey","NeutralEnamel":"steel","SatinSteel":"steel"},
	"workshop_room_computer":{"SheetGrey":"grey","NeutralEnamel":"grey","CleanEnamel":"steel","SatinSteel":"steel"},
	"machine_tool_g2":{"CleanEnamel":"steel","DarkAlloy":"gunmetal"},
	"rolling_mill_g2":{"CleanEnamel":"steel","SheetGrey":"steel","DarkAlloy":"gunmetal"},
	"particulate_filter_g2":{"SheetGrey":"steel","CleanEnamel":"steel"},
	"heat_battery_g1":{"HeatBatteryPaleCladding":"steel"},
}
## Colour (sRGB), metallic, roughness.
const COATS:={"iron":["#383734",.45,.66],"gunmetal":["#454949",.45,.66],"brass":["#6e542b",.75,.48],"steel":["#4b5a58",.3,.5],"grey":["#707a78",.3,.52]}
static var shared:Dictionary={}

static func refine(root:Node,kind:String) -> void:
	for mesh in root.find_children("*","MeshInstance3D",true,false):
		if mesh.mesh==null or mesh.material_override!=null: continue
		for i in mesh.mesh.get_surface_count():
			var source:=mesh.get_active_material(i) as StandardMaterial3D
			if source==null or source.emission_enabled or source.shading_mode==BaseMaterial3D.SHADING_MODE_UNSHADED: continue
			var result:=finished(source,kind,String(mesh.name))
			if result!=source: mesh.set_surface_override_material(i,result)

## "Power_SatinSteel.001" -> "SatinSteel"
static func part(material_name:String) -> String:
	var value:=material_name.get_slice(".",0)
	return value.substr(value.find("_")+1)

static func finished(source:StandardMaterial3D,kind:String,node_name:String) -> StandardMaterial3D:
	var id:=part(source.resource_name)
	var industry:=Finish.industry(kind)
	var brick:=id.contains("Brick") and not source.resource_name.begins_with("Kiln")
	var oven:=source.resource_name in ["Oven_Fired_Brick","Kiln_Brick"]
	var repeat:=0.0
	if brick and not oven:
		repeat=BRICK_REPEAT if kind in BRICK_KINDS else 1.75 if kind in BRICK_HALF_KINDS else -1.0 if kind in BRICK_MIXED_KINDS else 1.0
	var painted:bool=id in PAINTED.get(kind,[])
	var coat:=str(DARKENED.get(kind,{}).get(id,""))
	var stripped:=false
	var shell:bool=id.contains("Blue") or Tokens.paintable(source.resource_name)
	var tint:=Tokens.kind_paint(kind,industry)
	# The factories tint by industry; a family with its own accent is tinted again here.
	var recoloured:=shell and not tint.is_equal_approx(Tokens.paint(industry))
	if PAINT_KEPT.has(kind) and shell:
		stripped=true
		for start:String in PAINT_KEPT[kind]: stripped=stripped and not node_name.begins_with(start)
	# Workshop materials are copied per building, so the key is what the material looks like, not which it is.
	var map:=source.albedo_texture.resource_path if source.albedo_texture!=null else ""
	var key:=[source.resource_name,map,source.albedo_color,source.metallic,source.roughness,source.transparency,repeat,tint if painted or recoloured else null,stripped,coat]
	if shared.has(key): return shared[key]
	var m:=source.duplicate() as StandardMaterial3D
	if oven: _oven(m)
	elif brick: _brick(m,repeat)
	elif stripped: _iron(m)
	elif not coat.is_empty(): _coat(m,coat)
	elif painted or (map.is_empty() and Tokens.paintable(source.resource_name)): _paint(m,tint if painted or recoloured else source.albedo_color)
	elif recoloured: m.albedo_color=tint
	elif id=="Monitor_Glass": _glass(m)
	elif id=="ReclaimedSheet": m.albedo_texture=null; m.albedo_color=Color(.33,.36,.37)
	elif id.contains("Oiled"): m.albedo_texture=null; m.albedo_color=OILED_IRON; m.metallic=.55; m.roughness=.62
	var belt:=source.resource_name.begins_with("Conveyor_Canvas") or source.resource_name.begins_with("Conveyor_Rubber")
	# Rubber was near-black with no visible surface.
	if belt and id.begins_with("Rubber"): m.albedo_color=Color(2.1,2.05,1.95)
	if PALE_SLABS.has(id): m.albedo_color=Color(m.albedo_color*float(PALE_SLABS[id]),1.)
	if not painted and coat.is_empty() and SOFT_METALS.has(id): m.roughness=SOFT_METALS[id]
	if m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED and (belt or not _detailed(m)): _wear(m,id,belt)
	shared[key]=m
	return m

static func _detailed(m:StandardMaterial3D) -> bool:
	if m.albedo_texture==null: return false
	var file:=m.albedo_texture.resource_path.get_file()
	for word in DETAILED:
		if file.contains(word): return true
	return false
static func _wear(m:StandardMaterial3D,id:String,belt:bool=false) -> void:
	var masonry:=(belt and id.begins_with("Rubber")) or id.contains("Concrete") or id.contains("Stone") or id.contains("Refractory") or id.contains("Paving") or id.contains("Brick")
	m.detail_enabled=true
	m.detail_blend_mode=BaseMaterial3D.BLEND_MODE_MUL
	m.detail_albedo=load(CONCRETE_WEAR if masonry else PAINT_WEAR)
	m.detail_uv_layer=BaseMaterial3D.DETAIL_UV_2
	m.uv2_triplanar=true
	m.uv2_triplanar_sharpness=4.
	m.uv2_scale=Vector3.ONE*(.35 if belt and masonry else .11 if masonry else .2)
static func _maps(m:StandardMaterial3D,path:String) -> void:
	m.albedo_texture=load(path+"_color.png")
	m.normal_enabled=true; m.normal_texture=load(path+"_normal.png"); m.normal_scale=.18
	m.roughness_texture=load(path+"_roughness.png"); m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
static func _brick(m:StandardMaterial3D,repeat:float) -> void:
	if m.albedo_texture==null:
		_maps(m,STEELWORKS+"octagonal/heat_source_octagonal_Pilot_Kiln_Brick")
		m.albedo_color=Color(.86,.81,.76); m.vertex_color_use_as_albedo=false
	if repeat<0.:
		m.uv1_triplanar=true; m.uv1_triplanar_sharpness=16.; m.uv1_scale=Vector3.ONE*.9
	else: m.uv1_scale=Vector3(repeat,repeat,1.)
static func _oven(m:StandardMaterial3D) -> void:
	# The courses are modelled, so the bricks need colour and grain, not another brick pattern.
	m.albedo_texture=null; m.normal_enabled=false
	m.albedo_color=Color(.60,.39,.28)*m.albedo_color
static func _iron(m:StandardMaterial3D) -> void:
	_maps(m,STEELWORKS+"ventilation/ventilation_salvaged_Pilot_Steelworks_Iron")
	m.albedo_color=Color(1.6,1.56,1.52); m.metallic=.55; m.roughness=.6
static func _coat(m:StandardMaterial3D,coat:String) -> void:
	m.albedo_texture=null; m.roughness_texture=null
	m.albedo_color=Color.html(COATS[coat][0]); m.metallic=COATS[coat][1]; m.roughness=COATS[coat][2]; m.metallic_specular=.5
static func _paint(m:StandardMaterial3D,tint:Color) -> void:
	_maps(m,STEELWORKS+"chamber/process_chamber_industrial_Pilot_Chamber_BlueShell")
	m.albedo_color=tint; m.metallic=.3; m.roughness=1.; m.metallic_specular=.5
static func _glass(m:StandardMaterial3D) -> void:
	m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color=Color(.50,.62,.66,.42); m.metallic=0.; m.roughness=.14; m.metallic_specular=.7
