extends RefCounted
## Full-size upright salvage. Pickup slots are (x, z, yaw), including the wheel
## arch clearances. Lorry rows run from the headboard to the rear of the deck.
const PICKUP := {
	# The first two rows face each other, with the shafts 90 mm apart.
	"motor":[Vector3(-.295,.713,0),Vector3(.205,.713,0),
		Vector3(-.205,1.326,PI),Vector3(.295,1.326,PI),
		Vector3(-.25,2.077,0),Vector3(.25,2.077,0)],
	"hydraulic_equipment":[Vector3(0,.687,PI/2),Vector3(0,1.396,PI/2),Vector3(0,2.105,PI/2)],
	"engine":[Vector3(0,.88,0),Vector3(0,1.92,0)],
	"compressor":[Vector3(0,.88,0),Vector3(0,1.92,0)],
}
const LORRY := {
	"motor":Vector2i(5,17),
	"hydraulic_equipment":Vector2i(2,16),
	"engine":Vector2i(2,12),
	"compressor":Vector2i(2,16),
}
# Smaller carts use representative loads as they do for other oversize goods.
const COMPACT := {"compressor":.44,"engine":.45,"hydraulic_equipment":.39}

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
	if good=="engine": return Vector3(column*1.18,-3.112+row*.968,0)
	if good=="hydraulic_equipment":
		return Vector3(column*1.22,-3.224+row*.726,PI/2 if column>0 else -PI/2)
	var x:=column*1.20
	return Vector3(x,-3.224+row*.726,0.0 if x<0 else PI)
