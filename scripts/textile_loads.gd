extends RefCounted
## Inventory units per full package. Only the final package may be partly full.
const BOLTS := ["carbon_fibre","fabric","silk","aramid"]
const PACK := {"carbon_fibre":10,"silk":10,"aramid":10,"clothing":6,"thread":6,"fabric":10,"wool":1}
# Stagger the rows, leaving room for both wheel arches.
const WOOL_ROWS := [6,5,6,4,4,4,4,5,6]
const WOOL_Z := [.457,.676,.895,1.145,1.394,1.643,1.892,2.111,2.330]
const LORRY_WOOL := 2000

static func limit(good:String,kind:String) -> int:
	var pickup:=kind=="pickup"
	if good=="wool": return 44 if pickup else LORRY_WOOL
	if good in BOLTS: return (6 if pickup else 77)*PACK[good]
	return 10*PACK[good] if pickup else -1 # Closed lorry containers use the weight limit.

## Deck-local x, z and yaw. Use the physical crate extents including its labels.
static func slot(good:String,kind:String,i:int) -> Vector3:
	if good in BOLTS:
		if kind=="pickup": return Vector3(0,.525+i*.35,.014*sin(i*5.0))
		return Vector3((i%7-3)*.347,-3.076+floori(i/7.0)*1.056,PI/2+.012*sin(i*5.0))
	# Turn the two outer rows to use the extra space beyond the wheel arches.
	if i<3 or i>=7:
		var col:=i if i<3 else i-7
		return Vector3((col-1)*.516,.61 if i<3 else 2.185,PI/2)
	return Vector3(-.274 if i%2 else .274,1.143 if i<5 else 1.653,0)

## The exported box contains one horizontal spool. Repeat its mesh in the
## remaining seats, leaving empty seats visible on a partial pickup load.
static func fill_thread_box(model:Node3D,amount:int) -> void:
	var spool:MeshInstance3D=model.get_node("Spool")
	for i in range(1,mini(amount,PACK.thread)):
		var copy:=MeshInstance3D.new()
		copy.mesh=spool.mesh
		copy.position=Vector3((i%3-1)*absf(spool.position.x),spool.position.y,
			spool.position.z if i<3 else -spool.position.z)
		model.add_child(copy)

# Build the shared layout once. Nest four layers below the 0.881 m rails.
static var _lorry_poses:Array[Transform3D]=[]
static var _lorry_floor:float
static func _lorry_wool(floor_y:float) -> Array[Transform3D]:
	if not _lorry_poses.is_empty() and _lorry_floor==floor_y: return _lorry_poses
	var rng:=RandomNumberGenerator.new()
	rng.seed=7403
	var poses:Array[Transform3D]=[]
	var order:Array[float]=[]
	var top_start:=0
	for layer in 4:
		if layer==3: top_start=poses.size()
		for row in 53:
			var columns:=10-(row+layer)%2
			for col in columns:
				var x:float=(col-(columns-1)*.5)*.2435+rng.randf_range(-.002,.002)
				var z:float=2.2065+(row-26)*.2189+rng.randf_range(-.002,.002)
				var yaw:=rng.randf_range(-.86,.86)+PI*rng.randi_range(0,1)
				var height:=layer*.211
				if layer==3: height+=rng.randf_range(0,.018)
				poses.append(Transform3D(Basis(Vector3.UP,yaw),Vector3(x,floor_y+height,z)))
				# Fill from the cab with a sloping, uneven edge on partial loads.
				order.append(z+layer*.69+x*x*.38+rng.randf_range(-.16,.16))
	# Remove only top balls so every remaining ball still has support.
	while poses.size()>LORRY_WOOL:
		var index:=rng.randi_range(top_start,poses.size()-1)
		poses.remove_at(index)
		order.remove_at(index)
	var indices:=range(poses.size())
	indices.sort_custom(func(a,b): return order[a]<order[b])
	var sorted:Array[Transform3D]=[]
	for i in indices: sorted.append(poses[i])
	sorted.make_read_only()
	_lorry_poses=sorted
	_lorry_floor=floor_y
	return sorted

static func wool_poses(kind:String,floor_y:float) -> Array[Transform3D]:
	if kind=="lorry": return _lorry_wool(floor_y)
	var poses:Array[Transform3D]=[]
	for row in WOOL_ROWS.size():
		var columns:int=WOOL_ROWS[row]
		for col in columns:
			var x:float=(col-(columns-1)*.5)*.246
			var yaw:float=sin((row*10+col)*13.74)*.44+PI*(col%2)
			poses.append(Transform3D(Basis(Vector3.UP,yaw),Vector3(x,floor_y,WOOL_Z[row])))
	return poses

## Thousands of balls share a draw call. A partial load is a prefix of the full
## layout, so the earlier balls stay still when more wool arrives.
static func load_wool(parent:Node3D,kind:String,floor_y:float,amount:int,scene:PackedScene) -> void:
	var model:=scene.instantiate()
	var yarn:MeshInstance3D=model.get_child(0)
	var batch:=MultiMesh.new()
	batch.transform_format=MultiMesh.TRANSFORM_3D
	batch.mesh=yarn.mesh
	var poses:=wool_poses(kind,floor_y)
	batch.instance_count=poses.size()
	for i in poses.size():
		batch.set_instance_transform(i,poses[i]*yarn.transform)
	batch.visible_instance_count=amount
	model.free()
	var balls:=MultiMeshInstance3D.new()
	balls.name="Yarn"
	balls.set_meta("good","wool")
	balls.multimesh=batch
	parent.add_child(balls)
