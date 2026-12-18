extends RefCounted
## Full-sized materials on the open deck. Dimensions are in metres.
const FRAME := preload("res://assets/goods/props/loose_window_frame.glb")
const RACK := preload("res://assets/goods/props/loose_window_rack.glb")
const PER_RACK := 8
const LORRY_ROWS := 8
const LUMBER := preload("res://assets/goods/props/loose_sawn_lumber.glb")
const BUNDLE_KG := 10
const COMPACT := {"window_frame":.44,"sawn_lumber":.26}

static func frame_limit(kind:String) -> int:
	return PER_RACK if kind=="pickup" else PER_RACK*2*LORRY_ROWS

static func frame_rack(parent:Node3D,base:Vector3,count:int) -> void:
	var rack:=RACK.instantiate() as Node3D
	rack.position=base
	parent.add_child(rack)
	# Alternate sides, leaning the top rails inwards along the A-frame.
	for i in count:
		var side:float=-1. if i%2==0 else 1.
		var frame:=FRAME.instantiate() as Node3D
		frame.basis=Basis(Vector3.BACK,side*.096)*Basis(Vector3.UP,side*PI/2)
		frame.position=Vector3(side*(.19+.08*floori(i*.5)),.0836,0)
		rack.add_child(frame)

static func ground_frames(parent:Node3D,count:int) -> void:
	if count>1:
		frame_rack(parent,Vector3.ZERO,mini(count,PER_RACK))
	elif count==1:
		var frame:=FRAME.instantiate() as Node3D
		frame.rotation.x=PI/2
		frame.position=Vector3(0,.0368,-.55)
		parent.add_child(frame)

static func load_frames(parent:Node3D,kind:String,count:int,floor_y:float) -> void:
	count=mini(count,frame_limit(kind))
	if kind=="pickup":
		frame_rack(parent,Vector3(0,floor_y,1.4),count)
		return
	var racks:=ceili(float(count)/PER_RACK)
	var rows:=ceili(racks*.5)
	for i in racks:
		var x:=0. if i==racks-1 and racks%2==1 else (i%2-.5)*1.08
		var z:=2.2065+(floori(i*.5)-(rows-1)*.5)*1.42
		frame_rack(parent,Vector3(x,floor_y,z),mini(PER_RACK,count-i*PER_RACK))

static func bundles(kg:int) -> int:
	return ceili(float(kg)/BUNDLE_KG)

static func place_lumber(parent:Node3D,count:int,base:Vector3,lorry:bool=false) -> void:
	# Keep each bundle full length. Ten across, five rows and two tiers on
	# a lorry. Six fit between the pickup arches. A ground stack uses one row.
	var columns:=10 if lorry else 6
	var rows:=mini(5,ceili(float(count)/columns)) if lorry else 1
	var layer_size:=columns*rows
	for i in count:
		var layer:=floori(float(i)/layer_size)
		var row:=floori(float(i%layer_size)/columns)
		var width:=mini(columns,count)
		var bundle:=LUMBER.instantiate() as Node3D
		bundle.position=base+Vector3((i%columns-(width-1)*.5)*.16,layer*.129,(row-(rows-1)*.5)*1.96)
		if (i+row+layer)%2: bundle.rotation.y=PI
		parent.add_child(bundle)
