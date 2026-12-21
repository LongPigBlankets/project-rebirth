extends Node3D
## Visual woodland and scree on the outer land. Keep these separate from
## harvestable valley trees. Each patch has a stable seed and a bounded lifetime.
const Trees=preload("res://scripts/tree_library.gd")
const Rocks=preload("res://scripts/rock_library.gd")
const Land=preload("res://scripts/world_extent.gd")
const SIZE:=160
const RADIUS:=3
var patches:Dictionary={}
var cleared:Dictionary={}
var trees_shown:=true
var last:=Vector2i.MAX
var granite:=StandardMaterial3D.new()
var woods:=FastNoiseLite.new()

func _init() -> void:
	granite.albedo_color=Color("a4a9ad")
	granite.albedo_texture=preload("res://assets/terrain/rock_color.png")
	granite.uv1_triplanar=true
	granite.uv1_world_triplanar=true
	granite.uv1_scale=Vector3.ONE*0.14
	granite.roughness=0.92
	woods.seed=5928
	woods.frequency=0.005
	woods.fractal_octaves=3

func set_trees_shown(shown:bool) -> void:
	trees_shown=shown
	for patch in patches.values():
		for batch in patch.get_children():
			if batch.material_override==null: batch.visible=shown

func clear_sites(buildings:Array) -> void:
	var fresh:={}
	for b in buildings:
		var area:=Rect2i(b.tile,b.footprint()).grow(3)
		if Land.CORE.encloses(area): continue
		for z in range(area.position.y,area.end.y):
			for x in range(area.position.x,area.end.x):
				fresh[Vector2i(x,z)]=true
	if fresh==cleared: return
	cleared=fresh
	for patch in patches.values(): patch.queue_free()
	patches.clear()
	last=Vector2i.MAX

func follow(p:Vector3) -> void:
	var at:=Vector2i(floori(p.x/SIZE),floori(p.z/SIZE))
	if at==last: return
	last=at
	var area:=Rect2i(at,Vector2i.ONE).grow(RADIUS)
	for key in patches.keys():
		if area.has_point(key): continue
		patches[key].queue_free()
		patches.erase(key)
	for z in range(area.position.y,area.end.y):
		for x in range(area.position.x,area.end.x):
			var key:=Vector2i(x,z)
			if patches.has(key): continue
			var patch:=Node3D.new()
			add_child(patch)
			patches[key]=patch
			_grow(patch,key)

func _grow(patch:Node3D,key:Vector2i) -> void:
	var rng:=RandomNumberGenerator.new()
	rng.seed=hash(Vector3i(key.x,Land.SEED,key.y))
	var batches:=[[],[],[]]
	var base:=Vector2(key)*SIZE
	if base.x < -4860.0 or base.x>5100.0 or absf(base.y)>10200.0: return
	for group in 11:
		var centre:=base+Vector2(rng.randf(),rng.randf())*SIZE
		var grove:=woods.get_noise_2d(centre.x,centre.y)>0.13
		var shore:=centre.x-Land.shore(centre.y)
		var stone:=shore<40.0 or Land.mountain(centre.x,centre.y)>0.0 or rng.randf()<0.19
		var kind:=2 if stone else (0 if rng.randf()<0.73 else 1)
		var number:=rng.randi_range(3,8) if grove or stone else int(rng.randf()<0.24)
		var radius:=rng.randf_range(0.35,2.4) if stone else rng.randf_range(0.68,1.34)
		for i in number:
			var p:=centre+Vector2.from_angle(rng.randf()*TAU)*rng.randf_range(0.0,10.0 if stone else 24.0)
			var s:=radius*rng.randf_range(0.5,1.2)
			var basis:=Basis(Vector3.UP,rng.randf()*TAU).scaled_local(Vector3(s,0.72*s if stone else s,0.82*s))
			if p.x>=-545.0 and p.x<=473.0 and p.y>=-305.0 and p.y<=713.0: continue
			if p.x-Land.shore(p.y)<(-14.0 if stone else 32.0): continue
			if cleared.has(Vector2i(floori(p.x/2.0),floori(p.y/2.0))): continue
			var h:=Land.ground(p.x,p.y)
			if h>36.0: continue
			batches[kind].append(Transform3D(basis,Vector3(p.x,h-0.17*s,p.y)))
	for i in batches.size():
		var positions:Array=batches[i]
		if positions.is_empty(): continue
		var batch:=MultiMesh.new()
		batch.transform_format=MultiMesh.TRANSFORM_3D
		batch.mesh=Rocks.mesh(Rocks.FRACTURED,1,2) if i==2 else Trees.tree(Trees.SPRUCE if i==0 else Trees.BIRCH,i,Trees.STAND,1)
		batch.instance_count=positions.size()
		for j in positions.size(): batch.set_instance_transform(j,positions[j])
		var node:=MultiMeshInstance3D.new()
		node.multimesh=batch
		if i==2: node.material_override=granite
		else: node.visible=trees_shown
		patch.add_child(node)
