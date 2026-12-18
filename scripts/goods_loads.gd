extends RefCounted
## Metre-scale cargo exports. The pickup rows follow tools/goods_icons/loads.py.
## Small vehicles and hand loads use the same scenes scaled into standard slots.
const Inventory := preload("res://scripts/graded_inventory.gd")
const SHAPES := {
	"alloy_scrap":"bin",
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
	"ferrochrome":"pallet",
	"ferromanganese":"pallet",
	"flexible_alloy":"pallet",
	"gold":"pallet",
	"high_temperature_alloy":"pallet",
	"lead":"pallet",
	"lightweight_alloy":"pallet",
	"lithium":"pallet",
	"magnesium":"pallet",
	"magnetic_core":"pallet",
	"molybdenum":"pallet",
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
const SILICON_LOADS := {
	"pickup":[
		preload("res://assets/goods/props/silicon_pickup_25.glb"),
		preload("res://assets/goods/props/silicon_pickup_50.glb"),
		preload("res://assets/goods/props/silicon_pickup_75.glb"),
		preload("res://assets/goods/props/silicon_pickup_100.glb"),
	],
	"lorry":[
		preload("res://assets/goods/props/silicon_lorry_25.glb"),
		preload("res://assets/goods/props/silicon_lorry_50.glb"),
		preload("res://assets/goods/props/silicon_lorry_75.glb"),
		preload("res://assets/goods/props/silicon_lorry_100.glb"),
	],
}

const CARRY_SCALE := {"pallet":0.64,"can":1.0,"bottle":0.69,"tall":0.49,"drum":0.52,"tank":0.395,"bin":0.225,"ore":1.0}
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
	"alloy_scrap":[
		preload("res://assets/goods/props/alloy_scrap_fill25_lod0.glb"),
		preload("res://assets/goods/props/alloy_scrap_fill50_lod0.glb"),
		preload("res://assets/goods/props/alloy_scrap_fill75_lod0.glb"),
		preload("res://assets/goods/props/alloy_scrap_lod0.glb"),
	],
}
# Number of loads at each quarter. Liquid tanks and scrap bins change fill mesh.
const PICKUP_COUNT := {
	"can":[21,45,72,93], "tall":[14,25,37,51], "bottle":[3,5,7,10],
	"drum":[2,3,5,6], "pallet":[1,2,2,3], "tank":[1,1,1,1], "bin":[1,1,1,1],
}
# Columns, rows, horizontal spacing and depth spacing on the 2.3 m flatbed.
const LORRY := {
	"can":Vector4(4,22,0.55,0.52), "tall":Vector4(4,22,0.55,0.52),
	"bottle":Vector4(4,21,0.55,0.54), "drum":Vector4(3,19,0.65,0.60),
	"pallet":Vector4(2,18,0.92,0.64), "tank":Vector4(2,9,1.08,1.26),
	"bin":Vector4(1,5,0,2.12),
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
		"pallet":
			for row in 3: positions.append(Vector2(0,0.71+row*0.64))
		"tank": positions.append(Vector2(0,1.01))
		"bin": positions.append(Vector2(0,1.40))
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

static func load_truck(root:Node3D,kind:String,bed:Dictionary,good:String,base:PackedScene,plan:Array[String]) -> void:
	var shape:String=SHAPES[good]
	var quarter:=roundi(4.0*plan.size()/(bed.rows*bed.columns))
	var pickup:=kind=="pickup"
	if shape=="ore":
		# The lorry hopper rests directly on its own frame, below the usual deck.
		var centre:=Vector3(0,bed.floor,1.4) if pickup else Vector3(0,HOPPER_MOUNT_Y,2.2065)
		if not pickup:
			var hopper:=ORE_HOPPER.instantiate() as Node3D
			hopper.name="OreHopper"
			hopper.position=centre
			root.add_child(hopper)
		var heap:=SILICON_LOADS[kind][quarter-1].instantiate() as Node3D
		heap.name="SiliconHeap"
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
