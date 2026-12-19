extends RefCounted
## The inventory counts kilograms. A partly filled sack still takes one slot.
const SACK_KG := 10
# Each loose mesh represents eight kg. Grow its volume in proportion to
# inventory and let the load spread lengthwise along the bed.
const BULK := ["grains","rice","legumes","oilseed"]
const HEAP_KG := 8.0
# Vertical pitch in metres, including the print and seam.
const SACKS := {
	"mineral_salts":.137,"lithium_salt":.137,
	"fertiliser":.137,"flux":.137,"industrial_salt":.137,"lime":.137,
	"animal_feed":.151,"flour":.151,"sugar":.116,"cement":.108}
const PICKUP_ROWS := [5,3,3,5]
const PICKUP_PER_LAYER := 16
const PICKUP_Z := [.615,1.135,1.655,2.175]
const LORRY_COLUMNS := 5
const LORRY_ROWS := 36

static func sack_layers(good:String,kind:String) -> int:
	var clearance:=.473 if kind=="pickup" else .88
	return floori(clearance/SACKS[good])

static func sack_slots(good:String,kind:String) -> int:
	var per_layer:=PICKUP_PER_LAYER if kind=="pickup" else LORRY_ROWS*LORRY_COLUMNS
	return per_layer*sack_layers(good,kind)

static func sack_pose(good:String,kind:String,index:int) -> Transform3D:
	# Stack in pairs, then spread the load. The pickup's narrow rows
	# clear both arches. Load the trailer from its centre, alternating ends.
	var pickup:=kind=="pickup"
	var per_layer:=PICKUP_PER_LAYER if pickup else LORRY_ROWS*LORRY_COLUMNS
	var tier:=floori(float(index)/(2*per_layer))*2
	var depth:=mini(2,sack_layers(good,kind)-tier)
	index%=2*per_layer
	var layer:=tier+index%depth
	var slot:=floori(float(index)/depth)
	var row:=0
	var width:=LORRY_COLUMNS
	if pickup:
		while slot>=PICKUP_ROWS[row]:
			slot-=PICKUP_ROWS[row]
			row+=1
		width=PICKUP_ROWS[row]
	else:
		var pair_row:=floori(float(slot)/width)
		var middle:=floori(LORRY_ROWS*.5)
		row=middle-1-floori(pair_row*.5) if pair_row%2==0 else middle+floori(pair_row*.5)
	var col:=slot%width
	var offset:=ceili(col*.5)*(-1 if col%2 else 1)
	var x:=offset*(.316 if pickup else .48)
	var z:float=PICKUP_Z[row] if pickup else -3.394+row*.32
	var yaw:float=(PI/2 if pickup else 0)+PI*((row+layer+col)%2)
	yaw+=.011*sin(row*3.7+index*5.31)
	# Allow for the shallow ridges on the low-detail trailer.
	return Transform3D(Basis(Vector3.UP,yaw),Vector3(x,layer*SACKS[good]+(.005 if not pickup else 0),z))

static func load_sacks(parent:Node3D,kind:String,good:String,kg:int,floor_y:float,scene:PackedScene) -> void:
	for i in mini(ceili(float(kg)/SACK_KG),sack_slots(good,kind)):
		var sack:=scene.instantiate() as Node3D
		sack.transform=sack_pose(good,kind,i)
		sack.position.y+=floor_y
		parent.add_child(sack)

static func ground_sacks(parent:Node3D,good:String,kg:int,scene:PackedScene) -> void:
	var count:=clampi(ceili(float(kg)/SACK_KG),1,6)
	for i in count:
		var sack:=scene.instantiate() as Node3D
		sack.position=Vector3(0,floori(i*.5)*SACKS[good],0 if count==1 else (i%2-.5)*.35)
		sack.rotation.y=.07*sin(4.17*i)+PI*(i%2)
		parent.add_child(sack)

static func heap_scale(kg:int,truck:bool) -> Vector3:
	var factor:=pow(maxi(1,kg)/HEAP_KG,1.0/3.0)
	var spread:=1.5 if truck else 1.0
	return Vector3(factor,factor/spread,factor*spread)

static func load_heap(parent:Node3D,kind:String,kg:int,floor_y:float,scene:PackedScene) -> void:
	var heap:=scene.instantiate() as Node3D
	heap.name="Heap"
	heap.position=Vector3(0,floor_y+(.005 if kind=="lorry" else 0),2.2065 if kind=="lorry" else 1.397)
	heap.scale=heap_scale(kg,true)
	parent.add_child(heap)
