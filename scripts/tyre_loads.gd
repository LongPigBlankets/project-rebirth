extends RefCounted
## A tyre lies on its side, 620 mm across. Keep the central pickup stack
## between the wheel arches. Four layers on the lorry stay below its rails.
const PICKUP := [Vector2(-.327,.66),Vector2(.327,.66),Vector2(0,1.4),
		Vector2(-.327,2.14),Vector2(.327,2.14)]
const LORRY := Vector2i(3,18)
const PITCH := .203

static func limit(kind:String) -> int:
	return PICKUP.size()*2 if kind=="pickup" else LORRY.x*LORRY.y*4

static func pose(kind:String,index:int,floor_y:float) -> Transform3D:
	var at:Vector2
	var layer:int
	if kind=="pickup":
		at=PICKUP[index%PICKUP.size()]
		layer=floori(float(index)/PICKUP.size())
	else:
		var cell:=index%(LORRY.x*LORRY.y)
		at=Vector2((cell%LORRY.x-1)*.655,2.2065+(floori(float(cell)/LORRY.x)-8.5)*.641)
		layer=floori(float(index)/(LORRY.x*LORRY.y))
	return Transform3D(Basis(Vector3.UP,index*.43),Vector3(at.x,floor_y+layer*PITCH,at.y))

static func load_deck(parent:Node3D,scene:PackedScene,kind:String,count:int,floor_y:float) -> void:
	var model:=scene.instantiate()
	var tyre:MeshInstance3D=model.get_child(0)
	var batch:=MultiMesh.new()
	batch.transform_format=MultiMesh.TRANSFORM_3D
	batch.mesh=tyre.mesh
	batch.instance_count=count
	for i in count:
		batch.set_instance_transform(i,pose(kind,i,floor_y)*tyre.transform)
	model.free()
	var stack:=MultiMeshInstance3D.new()
	stack.name="Tyres"
	stack.multimesh=batch
	parent.add_child(stack)

static func ground(parent:Node3D,scene:PackedScene,amount:int) -> void:
	# Cap the preview at three stacks on a single tile.
	for i in mini(12,amount):
		var item:=scene.instantiate() as Node3D
		var at:Vector2=[Vector2.ZERO,Vector2(.645,.04),Vector2(-.29,.59)][floori(i/4.)]
		item.position=Vector3(at.x,PITCH*(i%4),at.y)
		item.rotation.y=i*.43
		parent.add_child(item)
