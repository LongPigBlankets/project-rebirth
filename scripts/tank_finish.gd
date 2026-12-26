extends RefCounted
## Materials of the Coolant Tanks and Liquid Storage (tools/blender/tank_builder.py). The model only names its materials; they are made
## here and shared. Every picture is laid in metres, so no surface is blurred or blown up, and the colours are the finish standard's.
const WEAR:="res://assets/materials/industrial/"
const Coolant=preload("res://scripts/coolant.gd")
const Contract=preload("res://scripts/asset_contract.gd")
## How far away each of a tank's three models is drawn, in metres.
const RANGES:={"near":Vector2(0,40),"medium":Vector2(40,100),"far":Vector2(100,0)}
static var shared:Dictionary={}
static func make(c:Color,metal:float,rough:float,map:="",scale:=.25,spec:=.5) -> StandardMaterial3D:
	var m:=StandardMaterial3D.new(); m.albedo_color=c; m.metallic=metal; m.roughness=rough; m.metallic_specular=spec
	if map!="": m.albedo_texture=load(WEAR+map+".png"); m.uv1_triplanar=true; m.uv1_world_triplanar=true; m.uv1_scale=Vector3.ONE*scale; m.uv1_triplanar_sharpness=4.
	return m
static func table() -> Dictionary:
	var t:={}
	for k in [["Timber0",Color(.90,.87,.82)],["Timber1",Color(.76,.74,.71)],["Timber2",Color(.62,.61,.60)]]:
		var m:=StandardMaterial3D.new(); m.albedo_texture=load(WEAR+"timber_grain.png"); m.albedo_color=k[1]; m.roughness=.92; m.metallic_specular=.25; t[k[0]]=m
	t.Iron=make(Color(.27,.28,.285),.4,.6,"surface_wear_paint",.45); t.Plate=make(Color(.33,.335,.335),.45,.55,"surface_wear_paint",.3); t.Seam=make(Color(.42,.43,.43),.55,.45,"surface_wear_paint",.5)
	t.Steel=make(Color(.66,.68,.69),.55,.36,"surface_wear_paint",.16); t.Dome=make(Color(.60,.62,.63),.5,.44,"surface_wear_paint",.2)
	t.Pale=make(Color(.47,.51,.51),0.,.5,"surface_wear_paint",.1); t.PaleTrim=make(Color(.38,.42,.42),.2,.5,"surface_wear_paint",.4); t.Deck=make(Color(.40,.42,.43),.3,.7,"surface_wear_paint",.5)
	t.Blue=make(Color("21528e"),0.,.45,"surface_wear_paint",.3); t.Green=make(Color("184c3c")*1.15,0.,.45,"surface_wear_paint",.3); t.Yellow=make(Color("d99a14"),0.,.5,"surface_wear_paint",.5)
	t.Stone=make(Color("8a8377"),0.,.95,"surface_wear_concrete",.5); t.Slab=make(Color("8d897f"),0.,.95,"surface_wear_concrete",.11)
	t.Brass=make(Color("a5803a"),.7,.38); t.Dark=make(Color(.17,.18,.19),.3,.6,"surface_wear_paint",.4); t.Black=make(Color(.03,.03,.032),0.,.6); t.Band=make(Color("63bfcf"),0.,.5)
	t.Teal=make(Color("1fb9ad"),0.,.4); t.Teal.emission_enabled=true; t.Teal.emission=Color("1fb9ad"); t.Teal.emission_energy_multiplier=.7
	t.Rope=make(Color("9a8258"),0.,1.); t.Frost=make(Color(.80,.86,.90),0.,.85,"surface_wear_concrete",.6); t.Dial=make(Color("d8d2bf"),0.,.6)
	t.White=make(Color(.66,.69,.69),0.,.36,"surface_wear_paint",.07); t.Paint=make(Color(.20,.25,.285),.1,.5,"surface_wear_paint",.35); t.Porcelain=make(Color(.78,.77,.72),0.,.25); t.Grey=make(Color(.38,.40,.40),0.,.5,"surface_wear_paint",.4)
	t.Liquid=make(Color("0f5a5c"),0.,.15); t.Liquid.emission_enabled=true; t.Liquid.emission=Color("1fb9ad"); t.Liquid.emission_energy_multiplier=.28
	t.Glass=make(Color(.62,.80,.80,.20),0.,.06); t.Glass.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; t.Glass.cull_mode=BaseMaterial3D.CULL_DISABLED
	var b:=make(Color("c9bdb4"),0.,.95); b.albedo_texture=load("res://assets/buildings/steelworks/octagonal/heat_source_octagonal_Pilot_Kiln_Brick_color.png"); b.uv1_triplanar=true; b.uv1_world_triplanar=true; b.uv1_scale=Vector3.ONE*.17; t.Brick=b
	return t
static func dress(model:Node3D,kind:String) -> void:
	if shared.is_empty(): shared=table()
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		for i in mesh.mesh.get_surface_count():
			var id:=String(mesh.mesh.surface_get_material(i).resource_name).trim_prefix("Own_T_").get_slice(".",0)
			if shared.has(id): mesh.set_surface_override_material(i,shared[id])
			else: push_error("Unknown tank material "+id)
		var limits:Vector2=RANGES[str(mesh.name).get_slice("_",1)]
		mesh.visibility_range_begin=limits.x; mesh.visibility_range_end=limits.y; mesh.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	var site:Dictionary=Definitions.BUILDING_TYPES[kind]
	for port in site.ports:
		var anchor:=Marker3D.new(); anchor.name="Port_"+port.id; model.add_child(anchor)
		anchor.position=Contract.position(port,site.footprint)
