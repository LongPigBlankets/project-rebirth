extends RefCounted
## Full-sized materials on the open deck. Dimensions are in metres.
const FRAME := preload("res://assets/goods/props/loose_window_frame.glb")
const GLAZING := preload("res://assets/goods/props/loose_window_glazing.glb")
const WINDOW := preload("res://assets/goods/props/loose_window.glb")
const WINDOWS := {"window": WINDOW, "window_frame": FRAME, "window_glazing": GLAZING}
const RACK := preload("res://assets/goods/props/loose_window_rack.glb")
const PER_RACK := 8
const LORRY_ROWS := 8
const LUMBER := preload("res://assets/goods/props/loose_sawn_lumber.glb")
const PLANK := preload("res://assets/goods/props/loose_lumber_plank.glb")
const GROUND_BUNDLE_KG := 10
# Columns, layers and longitudinal bays at full payload.
const STACKS := {"pickup":Vector3i(6,7,1),"lorry":Vector3i(14,25,5)}
const PLANK_PITCH := Vector3(.154,.0404,2.09)
const BEARER_HEIGHT := .054
const COMPACT := {"window":.44,"window_glazing":.5,"window_frame":.44,"sawn_lumber":.26}

static func frame_limit(kind:String) -> int:
	return PER_RACK if kind=="pickup" else PER_RACK*2*LORRY_ROWS

static func frame_rack(parent:Node3D,good:String,base:Vector3,count:int) -> void:
	var rack:=RACK.instantiate() as Node3D
	rack.position=base
	parent.add_child(rack)
	# Alternate sides, leaning the top rails inwards along the A-frame.
	for i in count:
		var side:float=-1. if i%2==0 else 1.
		var frame:=WINDOWS[good].instantiate() as Node3D
		frame.basis=Basis(Vector3.BACK,side*.096)*Basis(Vector3.UP,side*PI/2)
		frame.position=Vector3(side*(.19+.08*floori(i*.5)),.0825 if good=="window_glazing" else .0836,0)
		rack.add_child(frame)

static func ground_frames(parent:Node3D,good:String,count:int) -> void:
	if count>1:
		frame_rack(parent,good,Vector3.ZERO,mini(count,PER_RACK))
	elif count==1:
		var frame:=WINDOWS[good].instantiate() as Node3D
		frame.rotation.x=PI/2
		frame.position=Vector3(0,.026,-.485) if good=="window_glazing" else Vector3(0,.0368,-.55)
		parent.add_child(frame)

static func load_frames(parent:Node3D,good:String,kind:String,count:int,floor_y:float) -> void:
	count=mini(count,frame_limit(kind))
	if kind=="pickup":
		frame_rack(parent,good,Vector3(0,floor_y,1.4),count)
		return
	var racks:=ceili(float(count)/PER_RACK)
	var rows:=ceili(racks*.5)
	for i in racks:
		var x:=0. if i==racks-1 and racks%2==1 else (i%2-.5)*1.08
		var z:=2.2065+(floori(i*.5)-(rows-1)*.5)*1.42
		frame_rack(parent,good,Vector3(x,floor_y,z),mini(PER_RACK,count-i*PER_RACK))

static func ground_lumber(parent:Node3D,kg:int) -> void:
	var count:=mini(ceili(float(kg)/GROUND_BUNDLE_KG),18)
	var width:=mini(6,count)
	for i in count:
		var bundle:=LUMBER.instantiate() as Node3D
		bundle.position=Vector3((i%6-(width-1)*.5)*.16,floori(i/6.)*.129,0)
		if (i+floori(i/6.))%2: bundle.rotation.y=PI
		parent.add_child(bundle)

static func plank_count(kind:String,kg:int,capacity:int) -> int:
	var grid:Vector3i=STACKS[kind]
	return ceili(float(mini(kg,capacity)*grid.x*grid.y*grid.z)/capacity)

# Batch the timber bearers, tie-downs and buckles into one draw per bay.
class Lashings:
	static var unit_box:BoxMesh
	var poses:Array[Transform3D]=[]
	var colors:Array[Color]=[]

	func bar(a:Vector3,b:Vector3,height:float,width:float,color:Color) -> void:
		var span:=b-a
		var basis:=Basis(Vector3.BACK,atan2(span.y,span.x))
		poses.append(Transform3D(basis.scaled_local(Vector3(span.length(),height,width)),(a+b)*.5))
		colors.append(color)

	func secure(z:float,edge:float,top:float,h:float,anchor:float) -> void:
		var y:=BEARER_HEIGHT*.5
		bar(Vector3(-edge,y,z),Vector3(edge,y,z),BEARER_HEIGHT,.103,Color("936036"))
		# Bend over the edges of the last course and land on the deck rings.
		var strap:=Color("25425b")
		var crown:=h+.006
		bar(Vector3(-top,crown,z),Vector3(top,crown,z),.012,.082,strap)
		for sign_x in [-1.,1.]:
			var corner:=Vector3(sign_x*top,crown,z)
			var foot:=Vector3(sign_x*anchor,.008,z)
			if top<edge:
				var shoulder:=Vector3(sign_x*edge,crown-PLANK_PITCH.y,z)
				bar(corner,shoulder,.012,.082,strap)
				corner=shoulder
			bar(corner,foot,.012,.082,strap)
			bar(foot-Vector3(.012,0,0),foot+Vector3(.012,0,0),.016,.112,Color("44505b"))
			if anchor>1.:
				# Hook over the lorry's edge rail at x = ±1.224 m.
				var hook:=Vector3(sign_x*1.235,.008,z)
				bar(foot,hook,.016,.10,Color("65727c"))
				bar(hook,hook-Vector3.UP*.091,.017,.10,Color("3e4953"))
				bar(hook-Vector3.UP*.077,hook-Vector3.UP*.052,.021,.067,Color("c3c9c7"))
		var latch:=Vector3(minf(top*.65,top-.055),crown+.014,z)
		bar(latch-Vector3(.052,0,0),latch+Vector3(.052,0,0),.016,.096,Color("9dabb6"))
		latch.y+=.014
		bar(latch-Vector3(.037,0,0),latch+Vector3(.037,0,0),.014,.061,Color("ed8c22"))

	func attach(parent:Node3D) -> void:
		if not unit_box:
			unit_box=BoxMesh.new()
			var mat:=StandardMaterial3D.new()
			mat.vertex_color_use_as_albedo=true
			unit_box.material=mat
		var batch:=MultiMesh.new()
		batch.transform_format=MultiMesh.TRANSFORM_3D
		batch.use_colors=true
		batch.mesh=unit_box
		batch.instance_count=poses.size()
		for i in poses.size():
			batch.set_instance_transform(i,poses[i])
			batch.set_instance_color(i,colors[i].srgb_to_linear())
		var node:=MultiMeshInstance3D.new()
		node.name="TieDowns"
		node.multimesh=batch
		parent.add_child(node)

static func plank_pose(kind:String,size:int,index:int,seed_value:int) -> Transform3D:
	var columns:int=STACKS[kind].x
	var layer:=floori(float(index)/columns)
	var width:=mini(size-layer*columns,columns)
	var x:float=(index%columns-(width-1)*.5)*PLANK_PITCH.x
	var yaw:=PI if seed_value%2 else 0.
	return Transform3D(Basis(Vector3.UP,yaw),Vector3(x,BEARER_HEIGHT+layer*PLANK_PITCH.y,0))

static func stack_ties(kind:String,size:int) -> Lashings:
	var columns:int=STACKS[kind].x
	var layers:=ceili(float(size)/columns)
	var last:=size-(layers-1)*columns
	var ties:=Lashings.new()
	for z in [-.62,.62]:
		ties.secure(z,mini(size,columns)*PLANK_PITCH.x*.5,last*PLANK_PITCH.x*.5,
				BEARER_HEIGHT+layers*PLANK_PITCH.y,.476 if kind=="pickup" else 1.198)
	return ties

static func load_lumber(parent:Node3D,kind:String,count:int,floor_y:float) -> void:
	var grid:Vector3i=STACKS[kind]
	var per_bay:=grid.x*grid.y
	var bays:=ceili(float(count)/per_bay)
	var pickup:=kind=="pickup"
	var model:=PLANK.instantiate()
	var plank:MeshInstance3D=model.get_child(0)
	for i in bays:
		var size:=mini(per_bay,count-i*per_bay)
		var batch:=MultiMesh.new()
		batch.transform_format=MultiMesh.TRANSFORM_3D
		batch.use_colors=true
		batch.mesh=plank.mesh
		batch.instance_count=size
		for j in size:
			var seed_value:=hash(Vector2i(i,j))
			var pose:=plank_pose(kind,size,j,seed_value)
			batch.set_instance_transform(j,pose*plank.transform)
			batch.set_instance_color(j,Color.WHITE.lerp(Color(.68,.56,.47),float(seed_value%17)/16.))
		var boards:=MultiMeshInstance3D.new()
		boards.name="Stack%d"%(i+1)
		boards.multimesh=batch
		# Centre first, then alternate toward the cab and tail without shifting tied stacks.
		var offset:=ceili(i*.5)*(-1 if i%2 else 1)
		boards.position=Vector3(0,floor_y,1.4 if pickup else 2.2065+offset*PLANK_PITCH.z)
		parent.add_child(boards)
		stack_ties(kind,size).attach(boards)
	model.free()
