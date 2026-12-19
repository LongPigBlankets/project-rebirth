extends RefCounted
## Full-size upright salvage. Pickup slots are (x, z, yaw), including the wheel
## arch clearances. Lorry rows run from the headboard to the rear of the deck.
const PICKUP := {
	"furniture":[Vector3(0,1.4,PI/2)],
	"home_appliances":[Vector3(0,1.4,PI/2)],
	"agri_forestry_robots":[Vector3(0,1.400,0)],
	"medical_imaging_equipment":[Vector3(0,1.400,0)],
	"medical_robots":[Vector3(0,0.707,0),Vector3(0,1.400,0),Vector3(0,2.093,0)],
	"industrial_robots":[Vector3(0,0.707,0),Vector3(0,1.400,0),Vector3(0,2.093,0)],
	"drill":[Vector3(0,0.880,0),Vector3(0,1.920,0)],
	"drones":[Vector3(0,0.620,0),Vector3(0,1.140,0),Vector3(0,1.660,0),Vector3(0,2.180,0)],
	"medical_equipment":[Vector3(0,0.707,0),Vector3(0,1.400,0),Vector3(0,2.093,0)],
	# The first two rows face each other, with the shafts 90 mm apart.
	"motor":[Vector3(-.295,.713,0),Vector3(.205,.713,0),
		Vector3(-.205,1.326,PI),Vector3(.295,1.326,PI),
		Vector3(-.25,2.077,0),Vector3(.25,2.077,0)],
	"hydraulic_equipment":[Vector3(0,.687,PI/2),Vector3(0,1.396,PI/2),Vector3(0,2.105,PI/2)],
	"engine":[Vector3(0,.88,0),Vector3(0,1.92,0)],
	"compressor":[Vector3(0,.88,0),Vector3(0,1.92,0)],
}
const LORRY := {
	"furniture":Vector2i(2,6),
	"home_appliances":Vector2i(1,21),
	"agri_forestry_robots":Vector2i(2,6),
	"medical_imaging_equipment":Vector2i(1,6),
	"medical_robots":Vector2i(2,19),
	"industrial_robots":Vector2i(2,19),
	"drill":Vector2i(2,14),
	"drones":Vector2i(3,22),
	"medical_equipment":Vector2i(3,18),
	"motor":Vector2i(5,17),
	"hydraulic_equipment":Vector2i(2,16),
	"engine":Vector2i(2,12),
	"compressor":Vector2i(2,16),
}
# Smaller carts use representative loads as they do for other oversize goods.
const COMPACT := {"furniture":.265,"home_appliances":.285,"agri_forestry_robots":0.256,"medical_imaging_equipment":0.247,
	"medical_robots":0.442,"industrial_robots":0.419,"drill":0.442,"drones":0.629,"medical_equipment":0.612,
	"compressor":.44,"engine":.45,"hydraulic_equipment":.39}

static func limit(good:String,kind:String) -> int:
	if kind=="pickup": return PICKUP[good].size()
	var grid:Vector2i=LORRY[good]
	return grid.x*grid.y

static func slot(good:String,kind:String,i:int) -> Vector3:
	if kind=="pickup": return PICKUP[good][i]
	var grid:Vector2i=LORRY[good]
	var row:=floori(float(i)/grid.x)
	var column:=i%grid.x-(grid.x-1)*.5
	if good=="motor":
		# Facing rows interleave their 75 mm shafts.
		# Offset the shaft centres by 84 mm and leave 10 mm between rear caps.
		var facing_cab:=row%2==1
		var x_motor:=column*.472+(.042 if facing_cab else -.042)
		var z_motor:=-3.232+floori(row/2.0)*1.358+(.608 if facing_cab else 0.0)
		return Vector3(x_motor,z_motor,PI if facing_cab else 0.0)
	if good=="furniture":
		return Vector3(column*1.06,-3.605+11.53/grid.y*(row+.5),PI/2 if column>0 else -PI/2)
	if good=="home_appliances":
		# A 1.29 x .872 m pallet fits in two lanes if one lane is turned.
		# Alternate between lanes, distributing 13 straight and 8 sideways.
		var straight:=floori(i*13.0/21.0)
		if floori((i+1)*13.0/21.0)>straight:
			return Vector3(-.47,-3.605+11.53/13*(straight+.5),0)
		return Vector3(.68,-3.605+11.53/8*(i-straight+.5),PI/2)
	if good=="engine": return Vector3(column*1.18,-3.112+row*.968,0)
	if good=="hydraulic_equipment":
		return Vector3(column*1.22,-3.224+row*.726,PI/2 if column>0 else -PI/2)
	if good!="compressor":
		var pitch:=11.53/grid.y
		return Vector3(column*2.3/grid.x,-3.605+pitch*(row+.5),0)
	var x:=column*1.20
	return Vector3(x,-3.224+row*.726,0.0 if x<0 else PI)
