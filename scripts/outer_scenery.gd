extends Node3D
## Visual woodland and scree on the outer land. Keep these separate from
## harvestable valley trees. Each patch has a stable seed and a bounded lifetime.
const Trails=preload("res://scripts/mountain_trails.gd")
const Walls=preload("res://scripts/pass_walls.gd")
const Trees=preload("res://scripts/tree_library.gd")
const Rocks=preload("res://scripts/alpine_rock.gd")
const Land=preload("res://scripts/world_extent.gd")
const STONE_BIN:=12.
const SIZE:=160
const RADIUS:=4
const DistantTree=preload("res://scripts/distant_conifer.gd")
const DETAIL_RANGE:=260.
const FIR:=Trees.FIR
enum {FRACTURE=Trees.COUNT, BLOCK, SLAB}
const Valley=preload("res://scripts/valley_station.gd")
var patches:Dictionary={}
var cleared:Dictionary={}
var trees_shown:=true
var last:=Vector2i.MAX
var granite:=ShaderMaterial.new()
var masonry:=Walls.material()
var shoals:=preload("res://scripts/river_shoals.gd").new()
var walls:Dictionary=Trails.ROADS.get_meta("walls")
var woodland:Dictionary=Trails.ROADS.get_meta("woodland")
var tree_meshes:Array[Mesh]=[]
var stone_meshes:Array[Mesh]=[]
var far_trees:Array[Mesh]=[]
var cover:=preload("res://scripts/outer_cover.gd").new()

func _init() -> void:
	granite.shader=preload("res://shaders/outcrop.gdshader")
	granite.set_shader_parameter("cliff_color",preload("res://assets/terrain/cliff_color.png"))
	granite.set_shader_parameter("fracture",preload("res://assets/terrain/cliff_surface.png"))

func set_trees_shown(shown:bool) -> void:
	trees_shown=shown
	if cover.material!=null: cover.material.set_shader_parameter("show_canopy",shown)
	for patch in patches.values():
		for batch in patch.get_children():
			if batch.material_override==null: batch.visible=shown

func clear_sites(buildings:Array) -> void:
	var fresh:={}
	for b in buildings:
		var area:=Rect2i(b.tile,b.footprint()).grow(3)
		if b.kind in Definitions.GAS_POWER_PLANTS and b.stats.get("yard","")=="valley_power":
			area=Rect2i(Valley.CENTRE-Vector2i(40,40),Vector2i(80,80))
		if Land.CORE.encloses(area): continue
		for z in range(area.position.y,area.end.y):
			for x in range(area.position.x,area.end.x):
				fresh[Vector2i(x,z)]=true
	if fresh==cleared: return
	cleared=fresh
	for patch in patches.values(): patch.queue_free()
	patches.clear()
	cover.marks.clear()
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
		cover.marks.erase(key)
	for z in range(area.position.y,area.end.y):
		for x in range(area.position.x,area.end.x):
			var key:=Vector2i(x,z)
			if patches.has(key): continue
			var patch:=Node3D.new()
			add_child(patch)
			patches[key]=patch
			_grow(patch,key)
	cover.refresh(area,SIZE)

func _prepare_meshes() -> void:
	# Open crowns catch more light than the narrow trees inside the valley
	# forest. Keep the tint local to the outer conifers.
	var needles:ShaderMaterial=Trees.materials()[1].duplicate()
	needles.set_shader_parameter("leaf_tint",Vector3(1.78,1.98,1.69))
	needles.set_shader_parameter("inner_shade",.38)
	var leaves:ShaderMaterial=Trees.materials()[1].duplicate()
	leaves.set_shader_parameter("broadleaf_tint",Vector3(1.08,1.09,1.02))
	leaves.set_shader_parameter("inner_shade",.49)
	for species in Trees.COUNT:
		var conifer:=species>=Trees.SPRUCE
		var crown:=Trees.tree(species,0,Trees.OPEN if conifer else Trees.STAND,1)
		crown=crown.duplicate()
		crown.surface_set_material(1,needles if conifer else leaves)
		tree_meshes.append(crown)
		far_trees.append(DistantTree.mesh(species) if conifer else Trees.distant_broadleaf(species,leaves))
	for variant in Rocks.VARIANTS:
		for shape in [Rocks.BOULDER,Rocks.LEDGE,Rocks.SLAB]:
			stone_meshes.append(Rocks.mesh(shape,variant))

func _free_site(p:Vector2,margin:float) -> bool:
	if p.x>=-545. and p.x<=473. and p.y>=-305. and p.y<=713.: return false
	if p.y-Land.shore(p.x)<margin or Land.bank(p.x,p.y)<minf(margin,5.): return false
	return true

func _gradient(p:Vector2) -> Vector2:
	return Vector2(Land.ground(p.x+4.,p.y)-Land.ground(p.x-4.,p.y),
		Land.ground(p.x,p.y+4.)-Land.ground(p.x,p.y-4.))*.125

func placements(key:Vector2i) -> Array:
	var base:=Vector2(key)*SIZE
	if not Rect2(Vector2(Land.CORNER)-Vector2(160.,160.),Vector2(10160.,22760.)).has_point(base): return []
	var rng:=RandomNumberGenerator.new()
	rng.seed=hash(Vector3i(key.x,Land.SEED,key.y))
	var batches:=[]
	for kind in SLAB+1: batches.append([])
	# The river, hill and mountain trees share one baked distribution.
	# Scatter loose stone separately, including along the northern beach.
	for group in 12:
		var centre:=base+Vector2(rng.randf(),rng.randf())*SIZE
		if centre.y-Land.shore(centre.x)>=40. and rng.randf()>=.17: continue
		var radius:=rng.randf_range(.35,2.4)
		for i in rng.randi_range(3,8):
			var p:=centre+Vector2.from_angle(rng.randf()*TAU)*rng.randf_range(0.,10.)
			if not _free_site(p,0.): continue
			var h:=Land.ground(p.x,p.y)
			var grade:=_gradient(p).length()
			if grade>.76 or h>128. or (h>35. and grade<.012): continue
			var size:=radius*rng.randf_range(.56,1.22)
			var basis:=Basis(Vector3.UP,rng.randf()*TAU).scaled_local(Vector3(1.,.72,.95)*size)
			batches[FRACTURE].append(Transform3D(basis,Vector3(p.x,h-.24*size,p.y)))
	_outcrops(base,batches,rng)
	_chips(batches,rng)
	for i in range(FRACTURE,SLAB+1):
		batches[i]=batches[i].filter(func(t:Transform3D)->bool:
			var p:=t.origin
			if not cleared.is_empty() and cleared.has(Definitions.world_tile(p)): return false
			if Land.past_border(p.x,p.z)>0.: return false
			return Land.mountain(p.x,p.z)<=.012 and not Trails.cut(Vector2(p.x,p.z)))
	_roadside(key,batches,rng)
	_woodland(key,batches)
	if cleared.has(Valley.CENTRE) and base.distance_to(Vector2(Valley.CENTRE)*2.)<375.:
		# Uneven tree belts beyond the ring. Leave the approaches open.
		var grove:=RandomNumberGenerator.new()
		grove.seed=981233
		for side in 4:
			var normal:=Vector2.RIGHT.rotated(side*PI/2.)
			for i in 41:
				var offset:=grove.randf_range(-82.,82.)
				var p:=Vector2(Valley.CENTRE)*2.+normal*grove.randf_range(82.,104.)+normal.orthogonal()*offset
				var kind:=grove.randi_range(0,Trees.FIR)
				var scale_factor:=grove.randf_range(.74,1.44)
				if absf(offset)<10. or not Rect2(base,Vector2.ONE*SIZE).has_point(p):continue
				var anchor:=Vector3(p.x,Land.ground(p.x,p.y)-.36*scale_factor,p.y)
				if not cleared.has(Definitions.world_tile(anchor)):
					batches[kind].append(Transform3D(Basis(Vector3.UP,i*2.4).scaled(Vector3.ONE*scale_factor),anchor))
	_rockfall(key,batches,rng)
	return batches

func _woodland(key:Vector2i,batches:Array) -> void:
	if not woodland.has(key): return
	var stones:=_stone_footprints(batches)
	for item:Vector4 in woodland[key]:
		var anchor:=Vector3(item.x,item.y,item.z)
		if not cleared.is_empty() and cleared.has(Definitions.world_tile(anchor)): continue
		var trunk:=Vector2(item.x,item.z)
		var blocked:=false
		for stone:Vector3 in stones.get(Vector2i((trunk/STONE_BIN).floor()),[]):
			if trunk.distance_squared_to(Vector2(stone.x,stone.y))<stone.z:
				blocked=true
				break
		if blocked: continue
		# Integer part selects the tree, fractional part stores half its scale.
		var kind:=int(item.w)
		var size:=(item.w-kind)*2.
		var basis:=Basis(Vector3.UP,fposmod(item.x*2.13+item.z*5.07,TAU)).scaled_local(Vector3.ONE*size)
		anchor.y-=size*.42
		batches[kind].append(Transform3D(basis,anchor))

func _rockfall(key:Vector2i,batches:Array,rng:RandomNumberGenerator) -> void:
	for wall in walls.get(key,[]):
		for rock:Vector4 in wall.rocks:
			var anchor:=Vector3(rock.x,rock.y,rock.z)
			var basis:=Basis(Vector3.UP,rng.randf()*TAU)*Basis(Vector3.RIGHT,rng.randf_range(-.28,.28))
			basis=basis.scaled_local(Vector3(1.,.87,.93)*rock.w)
			batches[FRACTURE].append(Transform3D(basis,anchor))

var shoulders:Dictionary=Trails.ROADS.get_meta("shoulders")

func _roadside(key:Vector2i,batches:Array,rng:RandomNumberGenerator) -> void:
	# Reuse the regular tree and stone batches, canopy shading, visibility
	# switch and clearance rules. Positive scale marks a fir, negative a rock.
	var props:PackedVector4Array=shoulders.get(key,PackedVector4Array()).duplicate()
	var area:=Rect2(Vector2(key)*SIZE,Vector2.ONE*SIZE)
	for site in Trails.sites:
		if not area.intersects(Rect2(Vector2(site.origin),Vector2.ONE*Trails.SPAN)): continue
		props.append_array(site.props)
	for prop:Vector4 in props:
		if not area.has_point(Vector2(prop.x,prop.z)): continue
		var tree:=prop.w>0.
		var size:=absf(prop.w)
		var anchor:=Vector3(prop.x,prop.y,prop.z)
		var yaw:=rng.randf_range(0.,TAU)
		if cleared.has(Definitions.world_tile(anchor)): continue
		var basis:=Basis(Vector3.UP,yaw)
		if not tree: basis=basis*Basis(Vector3.RIGHT,sin(yaw)*.31)
		basis=basis.scaled_local(Vector3.ONE*size if tree else Vector3(1.,.93,.79)*size)
		anchor.y-=size*(.36 if tree else .21)
		batches[FIR if tree else FRACTURE].append(Transform3D(basis,anchor))

func _stone_footprints(batches:Array) -> Dictionary:
	# Keep tree trunks out of the local boulders. Test only rocks from the
	# same 12 m bin as the trunk. Chips are too small to cover a trunk.
	var stones:={}
	for kind in [FRACTURE,BLOCK,SLAB]:
		for t:Transform3D in batches[kind]:
			var r:=t.basis.x.length()*.83
			if r<.58: continue
			var centre:=Vector2(t.origin.x,t.origin.z)
			var first:=Vector2i(((centre-Vector2.ONE*r)/STONE_BIN).floor())
			var last_cell:=Vector2i(((centre+Vector2.ONE*r)/STONE_BIN).floor())
			for z in range(first.y,last_cell.y+1):
				for x in range(first.x,last_cell.x+1):
					var bin_id:=Vector2i(x,z)
					if not stones.has(bin_id): stones[bin_id]=[]
					stones[bin_id].append(Vector3(centre.x,centre.y,r*r))
	return stones

func _grow(patch:Node3D,key:Vector2i) -> void:
	shoals.grow(patch,key)
	if walls.has(key):
		var facing:=MeshInstance3D.new()
		facing.mesh=Walls.mesh(walls[key])
		facing.material_override=masonry
		patch.add_child(facing)
	var batches:=placements(key)
	for i in batches.size():
		var positions:Array=batches[i]
		if positions.is_empty(): continue
		if tree_meshes.is_empty(): _prepare_meshes()
		var batch:=MultiMesh.new()
		batch.transform_format=MultiMesh.TRANSFORM_3D
		if i>=FRACTURE:
			var variant:=posmod(hash(key),Rocks.VARIANTS)
			batch.mesh=stone_meshes[variant*3+i-FRACTURE]
		else:
			batch.mesh=tree_meshes[i]
		batch.instance_count=positions.size()
		for j in positions.size():
			var t:Transform3D=positions[j]
			batch.set_instance_transform(j,t)
			var width:=t.basis.x.length()
			if i<FRACTURE: cover.add(key,t.origin,(8.5 if i>=Trees.SPRUCE else 6.8)*width,true)
			elif width>.80: cover.add(key,t.origin,2.42*width,false)
		var node:=MultiMeshInstance3D.new()
		node.multimesh=batch
		if i>=FRACTURE: node.material_override=granite
		else: node.visible=trees_shown
		patch.add_child(node)
		if i<FRACTURE:
			# Identical bounds keep both batches on the same distance switch.
			var far_batch:=MultiMesh.new()
			far_batch.transform_format=MultiMesh.TRANSFORM_3D
			far_batch.mesh=far_trees[i]
			far_batch.instance_count=positions.size()
			for j in positions.size(): far_batch.set_instance_transform(j,positions[j])
			var distant:=MultiMeshInstance3D.new()
			distant.multimesh=far_batch
			distant.visible=trees_shown
			var bounds:=batch.get_aabb().merge(far_batch.get_aabb())
			node.custom_aabb=bounds
			distant.custom_aabb=bounds
			node.visibility_range_end=DETAIL_RANGE
			distant.visibility_range_begin=DETAIL_RANGE
			patch.add_child(distant)

# Broken buttresses on steep faces. Each one sheds a fan of smaller fragments
# downhill, including a few pebbles on the grassy side of the slope break.
func _outcrops(base:Vector2,batches:Array,rng:RandomNumberGenerator) -> void:
	for cell in 49:
		var centre:=base+(Vector2(cell%7,cell/7)+Vector2(rng.randf(),rng.randf()))*(SIZE/7.)
		var gradient:=_gradient(centre)
		var grade:=gradient.length()
		if grade<.18 or grade>3.6 or Land.ground(centre.x,centre.y)>160.: continue
		if not _free_site(centre,12.): continue
		var down:=-gradient/grade
		var across:=down.orthogonal()
		var radius:=rng.randf_range(4.,10.)*smoothstep(.16,.53,grade)
		var yaw:=atan2(down.x,down.y)
		var count:=rng.randi_range(9,15)
		for i in count:
			var slab:=i<4 and radius>3. and grade<1.6
			var offset:=rng.randf_range(-5.,4.) if slab else rng.randf_range(9.,55.)
			var p:=centre+across*rng.randf_range(-12.,12.)+down*offset
			var h:=Land.ground(p.x,p.y)
			if not _free_site(p,6.) or h>128.: continue
			var local_grade:=_gradient(p).length()
			if slab:
				if local_grade<.41 or local_grade>1.35: continue
			elif local_grade<.04 or local_grade>.58: continue
			var size:=radius*rng.randf_range(.55,1.1) if slab else rng.randf_range(.48,3.55)
			if local_grade<.25: size=minf(size,1.46+size*.13)
			var kind:=BLOCK if slab else (SLAB if rng.randf()<.33 else FRACTURE)
			var basis:=Basis(Vector3.UP,yaw+rng.randf_range(-.54,.54))
			basis=basis*Basis(Vector3.RIGHT,rng.randf_range(-.64,.06))
			if slab: basis=basis*Basis(Vector3.FORWARD,rng.randf_range(-.51,.51))
			basis=basis.scaled_local(Vector3(1.,rng.randf_range(.85,1.69) if slab else .86,.61)*size)
			batches[kind].append(Transform3D(basis,Vector3(p.x,h-(.56 if slab else .16)*size,p.y)))

# Small fragments stay near a parent boulder, away from summits and water.
# Run after the main placement pass so the tree and outcrop seeds stay stable.
func _chips(batches:Array,rng:RandomNumberGenerator) -> void:
	var pieces:=[]
	for b:Transform3D in batches[FRACTURE]:
		var radius:=b.basis.x.length()
		if radius<1.3 or rng.randf()>.60: continue
		var origin:=Vector2(b.origin.x,b.origin.z)
		var angle:=rng.randf()*TAU
		for j in rng.randi_range(2,4):
			var p:=origin+Vector2.from_angle(angle+rng.randf_range(-.8,.8))*radius*rng.randf_range(.76,1.65)
			if not _free_site(p,3.): continue
			var h:=Land.ground(p.x,p.y)
			if h>128. or absf(h-b.origin.y)>radius: continue
			var size:=rng.randf_range(.14,.48)
			var basis:=Basis(Vector3.UP,TAU*rng.randf()).scaled_local(Vector3(1.,.82,.67)*size)
			pieces.append(Transform3D(basis,Vector3(p.x,h-.15*size,p.y)))
	batches[FRACTURE].append_array(pieces)
