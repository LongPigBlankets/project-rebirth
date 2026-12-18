extends RefCounted
## Full-size upright salvage. Pickup slots are (x, z, yaw), including the wheel
## arch clearances. Lorry rows run from the headboard to the rear of the deck.
const PICKUP := {
	"hydraulic_equipment":[Vector3(0,.687,PI/2),Vector3(0,1.396,PI/2),Vector3(0,2.105,PI/2)],
	"engine":[Vector3(0,.88,0),Vector3(0,1.92,0)],
	"compressor":[Vector3(0,.88,0),Vector3(0,1.92,0)],
}
const LORRY := {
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
	if good=="engine": return Vector3(column*1.18,-3.112+row*.968,0)
	if good=="hydraulic_equipment":
		return Vector3(column*1.22,-3.224+row*.726,PI/2 if column>0 else -PI/2)
	var x:=column*1.20
	return Vector3(x,-3.224+row*.726,0.0 if x<0 else PI)
