extends RefCounted
## Metre-scale cargo exports. The pickup rows follow tools/goods_icons/loads.py.
## Small vehicles and hand loads use the same scenes scaled into standard slots.
const Inventory := preload("res://scripts/graded_inventory.gd")
const Labels := preload("res://scripts/freight_crate.gd")
const TANK := preload("res://assets/goods/props/freight_tank_lod0.glb")
const TOTE := preload("res://assets/goods/props/freight_tote_lod0.glb")
const ROAD_TANKER := preload("res://assets/goods/props/road_tanker_lod0.glb")
const ROAD_LIQUIDS := ["wastewater","sludge","water","diesel","kerosene","naphtha","crude_oil","light_oil","medium_oil_fraction",
	"heavy_oil_fraction","vacuum_residue","tar","oil_waste","black_water","milk","beer","wine","carbonated_beverage"]
const TANKER_LIQUIDS := ["toxic_waste","toxic_sludge","red_mud","methanol","ethanol","sour_water"]
# Shell and frame, sampled from the subject and trim of each freight poster.
# Keep fittings in bare steel and avoid repainting a shared mesh across goods.
const TANK_COLOURS := {
	"brine":["65b0e2","286699"],
	"diesel":["efb006","96672c"], "stale_diesel":["bc8628","913f25"],
	"water":["65b0e2","286699"],
	"milk":["e8dfcb","6387a8"], "beer":["da8c14","244932"],
	"wine":["781630","35392e"], "carbonated_beverage":["c02735","6babb2"],
	"kerosene":["124899","e4b021"], "air_gas":["3f7c88","d8ac51"],
	"hydrogen":["e5e5de","8594a4"], "nitrogen":["384eb0","ccd2d6"],
	"oxygen":["cd3927","e4d4af"], "carbon_dioxide":["8c96a0","344253"],
	"acetylene":["854b2c","2e3c4b"], "coal_gas":["222733","516277"],
	"methane":["7d273c","45657a"], "ethane":["1084ba","31445c"],
	"fuel_gas":["edb211","313d54"], "fluorine":["b6a0d4","39455b"],
	"chlorine":["b6c02a","38455f"], "phosgene":["e4751f","354458"],
	"ammonia":["579b42","344452"], "carbon_monoxide":["505660","aab4bc"],
	"crude_oil":["be222a","38201a"], "heavy_oil_fraction":["50271b","8095aa"],
	"medium_oil_fraction":["b86022","8296a9"], "light_oil":["e7a332","8398aa"],
	"vacuum_residue":["402b22","556882"], "olefins":["7dbec3","485773"],
	"naphtha":["eddb91","698299"], "ethanol":["acdad7","618093"],
	"sludge":["814420","52758d"],
	"wastewater":["827b69","52758d"],
	"toxic_waste":["e17326","253240"],
	"toxic_sludge":["ffc939","192e40"],
	"red_mud":["b82e0d","15536a"],
	"black_water":["1c202c","8194a2"], "sour_water":["22324b","5e8796"],
	"oil_waste":["302219","536e87"], "tar":["1b2025","777f8b"],
	"methanol":["c6b2e2","6995a7"],
	# Caged totes match the pickup containers' body and cap.
	"acid":["f4e6bc","e72922"], "ammonia_liquor":["a4c890","414b62"],
	"formaldehyde":["d67516","38465c"], "solvent":["08434d","986836"],
	"lubricant":["006149","ed9d22"], "ultrapure_water":["abcdda","4076a1"],
	"vinegar":["a14326","721828"], "vegetable_oil":["e89805","6b6621"],
}
static var _paints:Dictionary={}

static func tank_paint(art:String,frame:bool=false) -> StandardMaterial3D:
	var palette:Array=TANK_COLOURS.get(art,["ede7d7","455d70"])
	var colour:String=palette[1 if frame else 0]
	if not _paints.has(colour):
		var paint:=StandardMaterial3D.new()
		paint.albedo_color=Color(colour)
		paint.roughness=.46
		paint.metallic=.14
		_paints[colour]=paint
	return _paints[colour]

static func _paint_tank(tank:Node3D, art:String) -> void:
	var body:MeshInstance3D=tank.find_children("*","MeshInstance3D",true,false)[0]
	for i in body.mesh.get_surface_count():
		var surface:=body.mesh.surface_get_material(i).resource_name
		if surface not in ["tank_shell","tank_frame"]: continue
		body.set_surface_override_material(i,tank_paint(art,surface=="tank_frame"))

const SHAPES := {
	"vanadium_ore":"ore","magnesium_ore":"ore","alumina":"ore","e_waste":"ore","vanadium":"pallet","brine":"drum",
	"iron":"pallet",
	"steel":"pallet",
	"sponge_iron":"pallet",
	"brick":"pallet",
	"glass":"ore",
	"copper_foil":"pallet",
	"tungsten":"pallet",
	"tantalum":"pallet",
	"water":"drum",
	"large_munitions":"pallet",
	"catalyst_ziegler_natta":"pallet",
	"fibre_crops":"pallet",
	"rubber":"pallet",
	"grasses":"pallet",
	"sugarcane":"pallet",
	"sugar_beets":"ore",
	"perished_food":"ore",
	"solid_biofuel":"slabs",
	"agricultural_waste":"ore",
	"forestry_waste":"ore",
	"lignin":"ore",
	"compost":"ore",
	"starch_roots":"ore",
	"waste_metal":"ore",
	"coke":"ore",
	"charcoal":"ore",
	"sand":"ore",
	"gypsum":"ore",
	"spoil":"ore",
	"clay":"ore",
	"dirt":"ore",
	"mixed_ore":"ore",
	"tungsten_ore":"ore",
	"carbon":"ore",
	"bauxite":"ore",
	"chromium_ore":"ore",
	"cobalt_ore":"ore",
	"copper_ore":"ore",
	"gold_ore":"ore",
	"cassiterite":"ore",
	"galena":"ore",
	"ilmenite":"ore",
	"lithium_ore":"ore",
	"manganese_ore":"ore",
	"nickel_ore":"ore",
	"rare_earth_ore":"ore",
	"silver_ore":"ore",
	"tantalum_ore":"ore",
	"zinc_ore":"ore",
	"molybdenum_ore":"ore",
	"platinum_group_ore":"ore",
	"woodchips":"ore",
	"bog_iron_oxide":"ore",
	"limestone":"ore",
	"fuel_coal":"ore",
	"salvaged_plastic":"ore",
	"sulfur":"ore",
	"coal":"ore",
	"alloy_scrap":"ore",
	"scrap":"ore",
	"broken_glass":"ore",
	"hematite":"ore",
	"slag":"ore",
	"acetylene":"bottle",
	"ammonia":"bottle",
	"chlorine":"bottle",
	"coal_gas":"bottle",
	"ethane":"bottle",
	"fluorine":"bottle",
	"fuel_gas":"bottle",
	"methane":"bottle",
	"olefins":"bottle",
	"phosgene":"bottle",
	"acid":"can",
	"ammonia_liquor":"can",
	"formaldehyde":"can",
	"lubricant":"can",
	"black_water":"drum",
	"solid_rubbish":"ore",
	"sludge":"drum",
	"toxic_sludge":"drum",
	"toxic_waste":"drum",
	"wastewater":"drum",
	"red_mud":"drum",
	"crude_oil":"drum",
	"ethanol":"drum",
	"heavy_oil_fraction":"drum",
	"light_oil":"drum",
	"medium_oil_fraction":"drum",
	"methanol":"drum",
	"naphtha":"drum",
	"oil_waste":"drum",
	"sour_water":"drum",
	"tar":"drum",
	"vacuum_residue":"drum",
	"aluminium":"pallet",
	"calcium_carbide":"pallet",
	"cobalt":"pallet",
	"conductive_alloy":"pallet",
	"copper":"pallet",
	"durable_alloy":"pallet",
	"ferrochrome":"ore",
	"ferromanganese":"ore",
	"flexible_alloy":"pallet",
	"gold":"pallet",
	"high_temperature_alloy":"pallet",
	"lead":"pallet",
	"lightweight_alloy":"pallet",
	"lithium":"pallet",
	"magnesium":"pallet",
	"magnetic_core":"pallet",
	"molybdenum":"rods",
	"nickel":"pallet",
	"platinum_group_metals":"pallet",
	"rare_earths":"pallet",
	"silicon":"ore",
	"silver":"pallet",
	"sodium_metal":"pallet",
	"tin":"pallet",
	"titanium":"pallet",
	"zinc":"pallet",
	"air_gas":"tall",
	"carbon_dioxide":"tall",
	"carbon_monoxide":"tall",
	"hydrogen":"tall",
	"nitrogen":"tall",
	"oxygen":"tall",
	"amine":"tank",
	"aromatics":"tank",
}
const HOPPER_MOUNT_Y := 1.37
const ORE_HOPPER := preload("res://assets/vehicles/trailer_trucks/ore_hopper.glb")
# Load the current fill on demand. Each heap stays resident for the life
# of its visible instances, so unused haulage variants cost no mesh memory.
static func heap_path(good:String,kind:String,quarter:int) -> String:
	good={"vanadium_ore":"tantalum_ore","magnesium_ore":"gypsum","alumina":"gypsum","e_waste":"scrap","compost":"lignin"}.get(good,good)
	return "res://assets/goods/props/%s_%s_%d.glb" % [good,kind,25*quarter]

const CARRY_SCALE := {"rods":0.82,"pallet":0.64,"can":1.0,"bottle":0.69,"tall":0.49,"drum":0.52,"tank":0.395,"ore":1.0,"slabs":1.0}
const AIR := [
	preload("res://assets/goods/props/air_gas_compressed_air_lod0.glb"),
	preload("res://assets/goods/props/air_gas_argon_lod0.glb"),
	preload("res://assets/goods/props/air_gas_neon_lod0.glb"),
	preload("res://assets/goods/props/air_gas_krypton_lod0.glb"),
	preload("res://assets/goods/props/air_gas_xenon_lod0.glb"),
	preload("res://assets/goods/props/air_gas_helium_lod0.glb"),
]
const FILL := {
	"amine":[
		preload("res://assets/goods/props/amine_fill20_lod0.glb"),
		preload("res://assets/goods/props/amine_fill60_lod0.glb"),
		preload("res://assets/goods/props/amine_fill80_lod0.glb"),
		preload("res://assets/goods/props/amine_lod0.glb"),
	],
	"aromatics":[
		preload("res://assets/goods/props/aromatics_fill20_lod0.glb"),
		preload("res://assets/goods/props/aromatics_fill60_lod0.glb"),
		preload("res://assets/goods/props/aromatics_fill80_lod0.glb"),
		preload("res://assets/goods/props/aromatics_lod0.glb"),
	],
}
# Number of loads at each quarter. Liquid tanks change fill mesh.
const PICKUP_COUNT := {
	"can":[21,45,72,93], "tall":[14,25,37,51], "bottle":[3,5,7,10],
	"drum":[2,3,5,6], "rods":[4,8,11,15], "pallet":[1,2,2,3], "tank":[1,1,1,1],
}
# Columns, rows, horizontal spacing and depth spacing on the 2.3 m flatbed.
const LORRY := {
	"can":Vector4(4,22,0.55,0.52), "tall":Vector4(4,22,0.55,0.52),
	"bottle":Vector4(4,21,0.55,0.54), "drum":Vector4(3,19,0.65,0.60),
	"rods":Vector4(3,54,0.68,0.212),
	"pallet":Vector4(2,18,0.92,0.64), "tank":Vector4(2,9,1.08,1.26),
}

static func air(grade:int,index:int) -> PackedScene:
	# Grade 3 groups three noble gases. Vary them within the same load.
	match grade:
		2: return AIR[1]
		3: return AIR[2+index%3]
		4: return AIR[5]
		_: return AIR[0]

static func _row(positions:Array[Vector2],count:int,z:float,spacing:float) -> void:
	for col in count:
		positions.append(Vector2((col-(count-1)*0.5)*spacing,z))

static func _pickup(shape:String,quarter:int) -> Array[Vector2]:
	var positions:Array[Vector2]=[]
	match shape:
		"can","tall":
			var cans:=shape=="can"
			var widths: Array = [7,7,7,7,7,5,5,5,5,5,5,7,7,7,7] if cans else [7,7,7,4,4,4,4,7,7]
			for row in widths.size():
				var z:=0.445625+row*0.131 if cans else 0.4732+row*0.2264
				_row(positions,widths[row],z,0.206 if cans else 0.2264)
		"bottle":
			_row(positions,3,0.676,0.53)
			_row(positions,2,1.135,0.53)
			_row(positions,2,1.665,0.53)
			_row(positions,3,2.124,0.53)
		"drum":
			# Stagger the columns to clear the wheel arches.
			for row in 3:
				positions.append(Vector2(-0.2575,0.6525+row*0.585))
				positions.append(Vector2(0.2575,0.93+row*0.585))
		"rods":
			var widths:=[2,2,2,1,1,1,1,1,2,2]
			for row in widths.size():
				_row(positions,widths[row],.4775+row*.205,.585)
		"pallet":
			for row in 3: positions.append(Vector2(0,0.71+row*0.64))
		"tank": positions.append(Vector2(0,1.01))
	positions.resize(PICKUP_COUNT[shape][quarter-1])
	return positions

static func _lorry(shape:String,quarter:int) -> Array[Vector2]:
	var layout:Vector4=LORRY[shape]
	var positions:Array[Vector2]=[]
	var first:=2.16-(layout.y-1)*layout.w*0.5
	for row in int(layout.y):
		_row(positions,int(layout.x),first+layout.w*row,layout.z)
	positions.resize(roundi(layout.x*layout.y*quarter/4.0))
	return positions

static func needs_tank(good: String) -> bool:
	var spec: Dictionary = Definitions.GOODS.get(good,{})
	if Definitions.building_only(good): return false
	return spec.get("transport_class") in ["liquid","gas"] or spec.get("category")=="volume"

static func uses_vessel(good: String) -> bool:
	return good in ROAD_LIQUIDS or good in TANKER_LIQUIDS or Definitions.GOODS[good].transport_class=="gas"

static func _placard(tank: Node3D, art: String, point: Vector3, yaw: float, size: float) -> void:
	var panel:=MeshInstance3D.new()
	var face:=QuadMesh.new()
	face.size=Vector2.ONE*size
	face.material=Labels.material(art)
	panel.mesh=face
	panel.position=point
	panel.rotation.y=yaw
	tank.add_child(panel)

# One full-length cistern even at a partial load. Mixed diesel travels
# in two labelled compartments, with the two distinct grades first in plan.
static func _road_tanker(root:Node3D, good:String, plan:Array[String], floor_y:float) -> void:
	var body:=ROAD_TANKER.instantiate() as Node3D
	body.position=Vector3(0,floor_y,2.16)
	body.rotation.y=PI/2
	body.set_meta("good",good)
	body.set_meta("grade",Inventory.grade(plan[0]))
	root.add_child(body)
	for i in 2:
		var token:=plan[mini(i,plan.size()-1)]
		var art:="stale_diesel" if token=="diesel" else good
		if i==0: _paint_tank(body,art)
		for side in [-1,1]:
			_placard(body,art,Vector3(2.98 if i==0 else -2.98,1.18,side*1.177),0 if side>0 else PI,1.31)
		if i==1: _placard(body,art,Vector3(-5.407,1.18,-.22),-PI/2,.95)

# Two framed vessels fit end-to-end. Specialty liquids use 2 x 9 one-metre totes.
static func load_tanks(root: Node3D, good: String, plan: Array[String], floor_y: float, quarter: int) -> void:
	if good in ROAD_LIQUIDS:
		_road_tanker(root,good,plan,floor_y)
		return
	var vessel:=uses_vessel(good)
	# Amine and aromatics already have dedicated coloured pickup totes.
	var scene:PackedScene=TANK if vessel else (FILL[good][-1] if good in FILL else TOTE)
	var spots:Array[Vector2]=[Vector2(0,-.69)]
	if not vessel and quarter>0: spots=_lorry("tank",quarter)
	# load_plan puts each distinct grade first, before repeating any grade.
	if vessel and (quarter>2 or (plan.size()>1 and plan[0]!=plan[1])):
		spots.append(Vector2(0,5.01))
	for i in spots.size():
		var token:=plan[i]
		var item:Node3D=scene.instantiate()
		item.position=Vector3(spots[i].x,floor_y,spots[i].y)
		item.set_meta("good",good)
		item.set_meta("grade",Inventory.grade(token))
		root.add_child(item)
		if scene==TANK or scene==TOTE: _paint_tank(item,good)
		if vessel:
			item.rotation.y=PI/2
			for sign_x in [-1,1]:
				_placard(item,good,Vector3(0,1.24,sign_x*1.01),0 if sign_x>0 else PI,1.14)
			_placard(item,good,Vector3(-2.60,1.21,0),-PI/2,1.04)
		else:
			var side:=signf(item.position.x)
			_placard(item,good,Vector3(side*.509,.64,0),side*PI/2,.57)
			if i+2>=spots.size():
				_placard(item,good,Vector3(0,.64,.61),0,.55)

static func load_truck(root:Node3D,kind:String,bed:Dictionary,good:String,base:PackedScene,plan:Array[String]) -> void:
	var shape:String=SHAPES[good]
	var quarter:=roundi(4.0*plan.size()/(bed.rows*bed.columns))
	var pickup:=kind=="pickup"
	if shape=="slabs":
		var stack:Node3D=load(heap_path(good,kind,quarter)).instantiate()
		stack.name="SlabStacks"
		stack.set_meta("good",good)
		stack.position=Vector3(0,bed.floor,1.4 if pickup else 2.2065)
		root.add_child(stack)
		return
	if shape=="ore":
		# The lorry hopper rests directly on its own frame, below the usual deck.
		var centre:=Vector3(0,bed.floor,1.4) if pickup else Vector3(0,HOPPER_MOUNT_Y,2.2065)
		if not pickup:
			var hopper:=ORE_HOPPER.instantiate() as Node3D
			hopper.name="OreHopper"
			hopper.position=centre
			root.add_child(hopper)
		var scene:=load(heap_path(good,kind,quarter)) as PackedScene
		var heap:=scene.instantiate() as Node3D
		heap.name="BulkHeap"
		heap.set_meta("good",good)
		heap.position=centre
		root.add_child(heap)
		return
	var spots:=_pickup(shape,quarter) if pickup else _lorry(shape,quarter)
	if pickup and good in FILL: base=FILL[good][quarter-1]
	for i in spots.size():
		var scene:=base
		if good=="air_gas":
			var token:=plan[floori(float(i)*plan.size()/spots.size())]
			scene=air(Inventory.grade(token),i)
		var model:=scene.instantiate() as Node3D
		# Point the projecting valves into the diagonal gaps between cylinders.
		if pickup and shape=="tall":
			model.rotation.y=PI/4
			model.scale*=0.99
		model.set_meta("good",good)
		model.position=Vector3(spots[i].x,bed.floor,spots[i].y)
		root.add_child(model)
