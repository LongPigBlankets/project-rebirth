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
const DETAILED:=["Kiln_Brick","FiredBrick","Steelworks_Iron","Timber","weathering","baked albedo","_albedo","Canvas","timber_grain","timber_boards","slate_courses"]
## The brick picture holds 11 courses. Most models lay it once per 4.2 m, which makes a course 38 cm high.
const BRICK_REPEAT:=3.7
const BRICK_KINDS:=["boiler","burner_g2","process_chamber_g2","coking_furnace","water_wheel","piston_chamber","shaft_corner","shaft_tee","shaft_cross","compressor_g1","rolling_mill","rolling_mill_g2","steam_engine","steam_turbine","drawing_extrusion","process_heat_recovery_g2","transmission_g2","transmission_g2_corner","transmission_g2_tee","transmission_g2_cross","heat_battery_g1","joining_g1","liquid_storage_g1","crusher_g1","gas_storage_g1","gas_storage_g2","exhaust_tower","retort","brick_retort","particulate_filter_g1","contactor_g1","workshop_room_electrical","workshop_room_forge","workshop_room_forge_g2","workshop_room_mechanical","workshop_room_tools","liquid_filter_g1","process_column_g1","separator_g1","machine_tool_g1","machine_works","assembly_g1","furnace_g2"]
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
## Single faults from the finish review of 2026-12-23. "Node/Part" names one node's part, "Part" every node's.
const RECOATED:={
	# Yellow is for safety only, but these access rails are plain steel (owner, 2026-12-23).
	"contactor_g3":{"Access/SafetyYellow":"plate"},
	"contactor_g4":{"Access/SafetyYellow":"plate"},
	# Tech Level 1: wood where it had iron, sheet or paint.
	"separator_g1":{"Static/ForgedIron":"timber","Vessels/ForgedIron":"timber","FeedHoppers/ForgedIron":"timber","DrawGates/ForgedIron":"timber"},
	"workshop":{"Reclaimed_Roof":"boards"},
	"workshop_room_tools":{"Paint":"timber"},
	"pump":{"Painted_Timber":"timber"},
	"bridge":{"wood":"timber"},
	# Tech Level 2 and 3: near-black iron that hid its shape, fresh paint and sheet roofs.
	"advanced_workshop":{"Reclaimed_Roof":"slate"},
	"boiler":{"Shell":"cast","Iron":"cast"},
	"drawing_extrusion":{"Static/Iron":"cast","Iron":"gunmetal","Blue":"brass"},
	"joining_g1":{"ForgedIron":"cast","JoiningG1CastIron":"gunmetal","JoiningG1Concrete":"paving"},
	"machine_tool_g1":{"ForgedIron":"cast","MachinePaint":"gunmetal"},
	"press_g1":{"ForgedIron":"cast"},
	"particulate_filter_g1":{"ForgedIron":"cast"},
	"gas_storage_g1":{"ForgedIron":"cast"},
	"surface_treatment_g1":{"Blue":"cast","ForgedIron":"cast"},
	"machine_works":{"Timber":"timber"},
	"assembly_g2":{"Timber":"timber"},
	"block_processing_station_g1":{"Kiln brick 0":"courses","Kiln brick 1":"courses","Kiln brick 2":"courses"},
	"mine_waste_handling_g1":{"RockTip/Mine Waste Handling G1 finish 0.25 0.50":"cast","Scrubber/Mine Waste Handling G1 finish 0.25 0.50":"cast","SettlingCells/Mine Waste Handling G1 finish 0.25 0.50":"cast"},
	"workshop_room_forge_g2":{"SheetGrey":"steel","SatinSteel":"gunmetal"},
	"gas_storage_g2":{"CleanEnamel":"steel"},
	# Tech Level 4 and 5: pale painted steel and dull stainless instead of iron and mirrors.
	"drawing_extrusion_g2":{"Static/Iron":"plate","Iron":"gunmetal","Stone":"yard"},
	"drawing_extrusion_g3":{"Iron":"plate"},
	"alloy_retort":{"Blue":"paint","Fittings":"plate","Stone":"yard","Brick":"yard"},
	"gas_storage_g3":{"SatinSteel":"stainless"},
	"process_column_g3":{"Stainless":"stainless"},
}
## Maps kept, but darker and less polished: part -> brightness.
const DULLED:={
	"mine_waste_handling_g1":{"Cyclone/Mine Waste Handling G1 finish 0.75 0.50":.34,"Cyclone/Mine Waste Handling G1 finish 0.50 0.50":.42,"Scrubber/Mine Waste Handling G1 finish 0.75 0.50":.34,"Scrubber/Mine Waste Handling G1 finish 0.50 0.50":.5,"WaterReturn/Mine Waste Handling G1 finish 0.50 0.75":.45},
	"surface_treatment_g1":{"AcidPaver":.72,"Timber":.62,"PicklingOak":.5},
}
## Most models merge everything of one material, so one rail or tank inside it is picked out by where it stands:
## part -> [coat, boxes in the model's metres]. Triangles wholly inside a box move to a surface of their own.
const CARVED:={
	# The stop button in the same red stays red.
	"compressor_g3":{"SignalRed":["paint",[AABB(Vector3(2.5,.2,-2.3),Vector3(1.1,3.4,1.1))]]},
	"kaplan_turbine":{"ForgedIron":["rail",[AABB(Vector3(.86,.17,.54),Vector3(1.88,1.27,.08)),AABB(Vector3(.86,.17,-.62),Vector3(1.88,1.27,.08))]]},
	"process_column_g2":{"SatinSteel":["rail",[AABB(Vector3(-5,1.97,-5),Vector3(10,.1,10)),AABB(Vector3(-5,6.97,-5),Vector3(10,.1,10)),AABB(Vector3(-5,11.97,-5),Vector3(10,.1,10))]]},
	"drawing_extrusion_g2":{"Iron":["rail",[AABB(Vector3(2.05,2.98,-.63),Vector3(3.8,.24,.16)),AABB(Vector3(.98,1.29,1.15),Vector3(4.6,.22,.16))]]},
	"crusher_g2":{"Iron":["yard",[AABB(Vector3(-15.1,.14,-10.1),Vector3(30.2,.08,20.2))]]},
	"heat_source":{"Charcoal":["cast",[AABB(Vector3(-1.9,3.05,-1.9),Vector3(3.8,.06,3.8))]]},
	"boiler":{"Iron":["brass",[AABB(Vector3(-1.42,.7,-.45),Vector3(.12,2.2,2.2)),AABB(Vector3(1.08,.7,-.45),Vector3(.12,2.2,2.2)),AABB(Vector3(-.16,.7,-.45),Vector3(.12,2.2,2.2))]]},
}
## Small parts no model has: status strips at Tech Level 5, stack bands and one handrail at Tech Level 4.
## [coat, centre, size] is a box; [coat, centre, height, lower radius, upper radius] a band round a stack.
const FITTED:={
	"advanced_workshop_g4":[["led",Vector3(0,4.75,3.8),Vector3(7.3,.06,.04)],["led",Vector3(0,4.88,-3.78),Vector3(7.3,.06,.04)],["led",Vector3(3.78,4.88,0),Vector3(.04,.06,7.3)],["led",Vector3(-3.78,4.88,0),Vector3(.04,.06,7.3)]],
	"rolling_mill_g3":[["led",Vector3(3.15,1.93,1.97),Vector3(1.54,.06,.8)],["led",Vector3(-4.875,1.52,-1.83),Vector3(.88,.05,.5)]],
	"supercritical_co2_turbine":[["led",Vector3(3.4,1.64,1.78),Vector3(.94,.05,.24)],["led",Vector3(-1.975,1.5,1.025),Vector3(1.19,.05,1.49)]],
	"supercritical_turbine":[["led",Vector3(3.25,3.2,2.2),Vector3(3.94,.07,1.04)]],
	"transformer_g2":[["led",Vector3(-1,2.03,2.8),Vector3(1.4,.05,.7)]],
	"alloy_retort":[["led",Vector3(-2.6,1.97,1.85),Vector3(.84,.05,.54)],["led",Vector3(-3.35,2.07,0),Vector3(.64,.05,1.84)]],
	"exhaust_chimneys":[["paint",Vector3(1.5,8.95,-.425),.7,.505,.49],["paint",Vector3(0,8.05,-.425),.7,.505,.49],["paint",Vector3(-1.5,7.15,-.425),.7,.505,.49]],
	"boiler_g2":[["rail",Vector3(-1,1.25,1.84),Vector3(3.3,.05,.05)],["rail",Vector3(-1,.75,1.84),Vector3(3.3,.04,.04)],["rail",Vector3(-1,.28,1.84),Vector3(3.3,.12,.02)],["rail",Vector3(-2.62,.74,1.84),Vector3(.05,1.08,.05)],["rail",Vector3(-1.54,.74,1.84),Vector3(.05,1.08,.05)],["rail",Vector3(-.46,.74,1.84),Vector3(.05,1.08,.05)],["rail",Vector3(.62,.74,1.84),Vector3(.05,1.08,.05)]],
}
const FITTED_RANGE:=300.
## The far version left out the guards that make up most of what this machine looks like.
const NO_FAR_VERSION:=["drawing_extrusion_g3"]
## Models coloured per vertex, whose shader takes the change instead: node prefix -> its settings.
const GRAINED:={
	"settling_tank_g1":{"":{"bare_iron":true}},
	"valve_g1":{"":{"bare_iron":true}},
	"marine_g1":{"Cargobay":{"faded":.42,"aged":true},"Stockracks":{"faded":.3,"aged":true}},
}
## Colour (sRGB), metallic, roughness, and a picture with the metres it covers.
const COATS:={"iron":["#383734",.45,.66],"gunmetal":["#454949",.45,.66],"brass":["#6e542b",.75,.48],"steel":["#4b5a58",.3,.5],"grey":["#707a78",.3,.52],
	"cast":["#40423e",.45,.64],"plate":["#98a09f",.35,.52],"stainless":["#a4a8aa",.4,.56],"rail":["#f3ad00",0.,.5],"yard":["#a09c92",0.,.92],"paving":["#76736b",0.,.92],
	"timber":["#d6cec4",0.,.9,"timber_grain",2.],"boards":["#d2cdc6",0.,.92,"timber_boards",2.],"slate":["#ffffff",0.,.78,"slate_courses",2.4],
	"courses":["#dccfc2",0.,1.],"paint":["#ffffff",.3,1.],"led":["#00cec8",0.,.4]}
## These follow each piece's own length, so their UVs are laid again in metres.
const ALONG_PIECE:=["timber","boards","slate"]
## Their far versions merge a whole deck or roof into one piece, whose boards run across its shorter side.
const BOARDED_ACROSS:=["bridge","workshop","advanced_workshop"]
static var shared:Dictionary={}
static var remade:Dictionary={}
static var fittings:Dictionary={}

static func refine(root:Node,kind:String) -> void:
	if kind in NO_FAR_VERSION: _hold_medium(root)
	for mesh in root.find_children("*","MeshInstance3D",true,false):
		if mesh.mesh==null: continue
		if mesh.material_override!=null:
			_grained(mesh,kind)
			continue
		if CARVED.has(kind) or RECOATED.has(kind): _remake(mesh,kind,root)
		for i in mesh.mesh.get_surface_count():
			var active:Material=mesh.get_active_material(i)
			if active is ShaderMaterial and _coat_of(kind,String(mesh.name),active.resource_name)!="":
				var plain:=StandardMaterial3D.new()
				plain.resource_name=active.resource_name
				active=plain
			var source:=active as StandardMaterial3D
			if source==null or source.emission_enabled or source.shading_mode==BaseMaterial3D.SHADING_MODE_UNSHADED: continue
			var result:=finished(source,kind,String(mesh.name))
			if result!=source: mesh.set_surface_override_material(i,result)
	if FITTED.has(kind): _fit(root,kind)

## The table entry for a part of one node, else for that part anywhere.
static func _entry(table:Dictionary,node_name:String,material_name:String) -> Variant:
	for id:String in [part(material_name),material_name]:
		for key:String in table:
			if key.contains("/") and node_name.begins_with(key.get_slice("/",0)) and key.get_slice("/",1)==id: return table[key]
		if table.has(id): return table[id]
	return null
static func _coat_of(kind:String,node_name:String,material_name:String) -> String:
	# A carved surface is named after its coat.
	if material_name.begins_with("Carved_"): return material_name.trim_prefix("Carved_").get_slice(".",0)
	var found:Variant=_entry(RECOATED.get(kind,{}),node_name,material_name)
	return str(DARKENED.get(kind,{}).get(part(material_name),"")) if found==null else str(found)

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
	var coat:=_coat_of(kind,node_name,source.resource_name)
	var dull:Variant=_entry(DULLED.get(kind,{}),node_name,source.resource_name)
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
	var key:=[source.resource_name,map,source.albedo_color,source.metallic,source.roughness,source.transparency,source.cull_mode,repeat,tint if painted or recoloured or coat=="paint" else null,stripped,coat,dull]
	if shared.has(key): return shared[key]
	var m:=source.duplicate() as StandardMaterial3D
	if coat=="paint": _paint(m,tint)
	elif not coat.is_empty(): _coat(m,coat)
	elif oven: _oven(m)
	elif brick: _brick(m,repeat)
	elif stripped: _iron(m)
	elif painted or (map.is_empty() and Tokens.paintable(source.resource_name)): _paint(m,tint if painted or recoloured else source.albedo_color)
	elif recoloured: m.albedo_color=tint
	elif id=="Monitor_Glass": _glass(m)
	elif id=="ReclaimedSheet": m.albedo_texture=null; m.albedo_color=Color(.33,.36,.37)
	elif id.contains("Oiled"): m.albedo_texture=null; m.albedo_color=OILED_IRON; m.metallic=.55; m.roughness=.62
	if dull!=null:
		m.albedo_color=Color(m.albedo_color*float(dull),1.); m.metallic=minf(m.metallic,.4); m.roughness=maxf(m.roughness,.62)
	var belt:=source.resource_name.begins_with("Conveyor_Canvas") or source.resource_name.begins_with("Conveyor_Rubber")
	# Rubber was near-black with no visible surface.
	if belt and id.begins_with("Rubber"): m.albedo_color=Color(2.1,2.05,1.95)
	if PALE_SLABS.has(id): m.albedo_color=Color(m.albedo_color*float(PALE_SLABS[id]),1.)
	if not painted and coat.is_empty() and SOFT_METALS.has(id): m.roughness=SOFT_METALS[id]
	if m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED and (belt or not _detailed(m)): _wear(m,"Concrete" if coat in ["yard","paving"] else "" if not coat.is_empty() else id,belt)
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
	var look:Array=COATS[coat]
	m.albedo_texture=null; m.roughness_texture=null; m.metallic_texture=null; m.normal_enabled=false; m.vertex_color_use_as_albedo=false
	m.albedo_color=Color.html(look[0]); m.metallic=look[1]; m.roughness=look[2]; m.metallic_specular=.5
	m.uv1_triplanar=false; m.uv1_scale=Vector3.ONE; m.uv1_offset=Vector3.ZERO
	if coat=="courses":
		_maps(m,STEELWORKS+"octagonal/heat_source_octagonal_Pilot_Kiln_Brick")
		m.uv1_triplanar=true; m.uv1_triplanar_sharpness=16.; m.uv1_scale=Vector3.ONE*.9
	elif look.size()>3:
		m.albedo_texture=load("res://assets/materials/industrial/%s.png"%look[3])
		m.uv1_scale=Vector3.ONE/float(look[4]); m.metallic_specular=.35
		m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
static func _paint(m:StandardMaterial3D,tint:Color) -> void:
	_maps(m,STEELWORKS+"chamber/process_chamber_industrial_Pilot_Chamber_BlueShell")
	m.albedo_color=tint; m.metallic=.3; m.roughness=1.; m.metallic_specular=.5
static func _glass(m:StandardMaterial3D) -> void:
	m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color=Color(.50,.62,.66,.42); m.metallic=0.; m.roughness=.14; m.metallic_specular=.7

## The vertex-coloured modules share one shader per setting; a changed one is a shared copy too.
static func _grained(mesh:MeshInstance3D,kind:String) -> void:
	var source:=mesh.material_override as ShaderMaterial
	if source==null or not GRAINED.has(kind): return
	for prefix:String in GRAINED[kind]:
		if not String(mesh.name).begins_with(prefix): continue
		var key:=[source.get_instance_id(),kind,prefix]
		if not shared.has(key):
			shared[key]=source.duplicate()
			for setting:String in GRAINED[kind][prefix]: shared[key].set_shader_parameter(setting,GRAINED[kind][prefix][setting])
		mesh.material_override=shared[key]

static func _hold_medium(root:Node) -> void:
	for far:MeshInstance3D in root.find_children("*_far*","MeshInstance3D",true,false):
		var medium:=far.get_parent().get_node_or_null(NodePath(String(far.name).replace("_far","_medium"))) as MeshInstance3D
		if medium==null: continue
		far.mesh=medium.mesh
		for i in medium.get_surface_override_material_count(): far.set_surface_override_material(i,medium.get_surface_override_material(i))

static func _place(mesh:Node3D,root:Node) -> Transform3D:
	var at:=Transform3D.IDENTITY
	var node:Node=mesh
	while node!=null and node!=root:
		if node is Node3D: at=node.transform*at
		node=node.get_parent()
	return at

## Gives `mesh` a copy with carved parts on their own surfaces and timber and slate laid along each piece.
static func _remake(mesh:MeshInstance3D,kind:String,root:Node) -> void:
	var wanted:=false
	var own:=[]
	for i in mesh.mesh.get_surface_count():
		var m:=mesh.get_active_material(i)
		var id:=m.resource_name if m!=null else ""
		var carve:Variant=_entry(CARVED.get(kind,{}),String(mesh.name),id)
		var laid:=_coat_of(kind,String(mesh.name),id)
		wanted=wanted or carve!=null or laid in ALONG_PIECE
		own.append([m,carve,laid])
	if not wanted: return
	var key:=[kind,String(mesh.name),mesh.mesh.resource_path if not mesh.mesh.resource_path.is_empty() else str(mesh.mesh.get_instance_id())]
	if not remade.has(key):
		var made:=ArrayMesh.new()
		var materials:=[]
		var at:=_place(mesh,root)
		for i in own.size():
			var arrays:=mesh.mesh.surface_get_arrays(i)
			var sets:=[[arrays,own[i][0]]]
			if own[i][1]!=null: sets=_split(arrays,own[i][0],own[i][1],at)
			elif own[i][2] in ALONG_PIECE: _lay_along(arrays,kind in BOARDED_ACROSS)
			for row in sets:
				made.add_surface_from_arrays(mesh.mesh.surface_get_primitive_type(i),row[0])
				made.surface_set_material(made.get_surface_count()-1,row[1])
		made.custom_aabb=mesh.mesh.get_aabb()
		remade[key]=made
	mesh.mesh=remade[key]
	for i in mesh.mesh.get_surface_count(): mesh.set_surface_override_material(i,mesh.mesh.surface_get_material(i))

static func _split(arrays:Array,material:Material,rule:Array,at:Transform3D) -> Array:
	var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var index:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	if index.is_empty(): index=PackedInt32Array(range(points.size()))
	var inside:=PackedByteArray()
	inside.resize(points.size())
	for i in points.size():
		var p:=at*points[i]
		for j in rule[1].size():
			if rule[1][j].has_point(p): inside[i]=j+1; break
	var kept:=PackedInt32Array()
	var moved:=PackedInt32Array()
	for t in range(0,index.size(),3):
		var a:=index[t]; var b:=index[t+1]; var c:=index[t+2]
		var target:=moved if inside[a]>0 and inside[a]==inside[b] and inside[a]==inside[c] else kept
		target.append(a); target.append(b); target.append(c)
	if moved.is_empty(): return [[arrays,material]]
	var sets:=[]
	if not kept.is_empty(): sets.append([_only(arrays,kept),material])
	var coat:=StandardMaterial3D.new()
	coat.resource_name="Carved_"+str(rule[0])
	# A lid can be a single sheet: one-sided, it would let the sun through.
	if material is BaseMaterial3D: coat.cull_mode=material.cull_mode
	sets.append([_only(arrays,moved),coat])
	return sets
## The arrays with this index list. Vertices left over cost little and are never drawn.
static func _only(arrays:Array,index:PackedInt32Array) -> Array:
	var copy:=arrays.duplicate()
	copy[Mesh.ARRAY_INDEX]=index
	return copy

## New UVs in metres, V along the longest side of each connected piece, shifted so no two pieces match.
static func _lay_along(arrays:Array,boarded:bool) -> void:
	var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var normals:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
	var index:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	if index.is_empty(): index=PackedInt32Array(range(points.size()))
	var seen:={}
	var parent:=PackedInt32Array()
	var group:=PackedInt32Array()
	group.resize(points.size())
	for i in points.size():
		var at:=(points[i]*500.).round()
		if not seen.has(at): seen[at]=parent.size(); parent.append(parent.size())
		group[i]=seen[at]
	for t in range(0,index.size(),3):
		var top:=_top(parent,group[index[t]])
		parent[_top(parent,group[index[t+1]])]=top
		parent[_top(parent,group[index[t+2]])]=top
	var boxes:={}
	for i in points.size():
		group[i]=_top(parent,group[i])
		boxes[group[i]]=boxes[group[i]].expand(points[i]) if boxes.has(group[i]) else AABB(points[i],Vector3.ZERO)
	var uv:=PackedVector2Array()
	uv.resize(points.size())
	for i in points.size():
		var box:AABB=boxes[group[i]]
		var along:=box.get_longest_axis_index()
		if boarded and box.get_shortest_axis_size()<box.get_longest_axis_size()*.5:
			var middle:=3-along-box.get_shortest_axis_index()
			if box.size[middle]>2.5: along=middle
		var face:=normals[i].abs().max_axis_index()
		var p:=points[i]-box.position
		var shift:=Vector2(fposmod(box.position.x*1.37+box.position.z*2.11+box.position.y*.73,2.),fposmod(box.position.x*.91+box.position.z*1.7,2.))
		# The end of a piece shows its rings; the two cross axes stand in for them.
		var across:=3-along-face if face!=along else (along+1)%3
		uv[i]=Vector2(p[across],p[along] if face!=along else p[(along+2)%3])+shift
	arrays[Mesh.ARRAY_TEX_UV]=uv
	arrays[Mesh.ARRAY_TANGENT]=null
static func _top(parent:PackedInt32Array,i:int) -> int:
	while parent[i]!=i: i=parent[i]
	return i

static func _fit(root:Node,kind:String) -> void:
	if not fittings.has(kind):
		var groups:={}
		for row:Array in FITTED[kind]:
			var shape:PrimitiveMesh
			if row[2] is Vector3: shape=BoxMesh.new(); shape.size=row[2]
			else:
				shape=CylinderMesh.new(); shape.height=row[2]; shape.bottom_radius=row[3]; shape.top_radius=row[4]
				shape.radial_segments=32; shape.rings=1; shape.cap_top=false; shape.cap_bottom=false
			if not groups.has(row[0]):
				groups[row[0]]=SurfaceTool.new()
				groups[row[0]].begin(Mesh.PRIMITIVE_TRIANGLES)
			groups[row[0]].append_from(shape,0,Transform3D(Basis.IDENTITY,row[1]))
		var made:=ArrayMesh.new()
		for coat:String in groups:
			groups[coat].commit(made)
			var m:=StandardMaterial3D.new()
			m.resource_name="Carved_"+coat
			if coat=="led":
				_coat(m,coat); m.emission_enabled=true; m.emission=m.albedo_color; m.emission_energy_multiplier=1.1
			else: m=finished(m,kind,"Fitted")
			made.surface_set_material(made.get_surface_count()-1,m)
		fittings[kind]=made
	var mesh:=MeshInstance3D.new()
	mesh.name="FinishFittings"
	mesh.mesh=fittings[kind]
	mesh.visibility_range_end=FITTED_RANGE
	mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(mesh)
