extends RefCounted
## Deterministic visual scatter only: no bodies, navigation or simulation work.
# Independent stream, preserving the existing rock layout as grass is refined.
const ROCK_LAYOUT_STATE:int=426870019339230926
const GrassField=preload("res://scripts/grass_field.gd")
const Rocks=preload("res://scripts/rock_library.gd")
const GrassBatch=preload("res://scripts/grass_batch.gd")
static func rock_mesh() -> ArrayMesh:
	var sphere:=SphereMesh.new()
	sphere.radial_segments=7
	sphere.rings=3
	sphere.radius=1
	sphere.height=2
	var arrays:=sphere.surface_get_arrays(0)
	var source:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var surface:=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_smooth_group(-1)
	for index in arrays[Mesh.ARRAY_INDEX]:
		var p:Vector3=source[index]
		var factor:=1.0+0.16*sin(p.x*8.1+p.z*3.7)+0.09*cos(p.y*9.2-p.x*4.1)
		p*=factor
		p.x+=p.y*0.18
		p.y=maxf(-0.55,p.y)
		surface.add_vertex(p)
	surface.generate_normals()
	return surface.commit()

## Every tuft's transform, thinned by bare ground or not (tests and tools). The meadow
## itself is built by scatter() from the same field.
static func grass_positions(terrain,thin_terrain:bool=true) -> Array[Transform3D]:
	return GrassField.new(terrain).positions(thin_terrain)

static func scatter(terrain) -> void:
	# The meadow: ten variants of tuft, identified per half-metre spot and drawn by cell.
	var field:=GrassField.new(terrain)
	field.build()
	var grass_mat:=ShaderMaterial.new()
	grass_mat.shader=preload("res://shaders/meadow.gdshader")
	var grass:=GrassBatch.new()
	grass.name="MeadowTufts"
	terrain.add_child(grass)
	grass.build(field,grass_mat)
	terrain.detail_batches.append(grass)
	var rng:=RandomNumberGenerator.new()
	var rock_mat:=ShaderMaterial.new()
	rng.state=ROCK_LAYOUT_STATE
	rock_mat.shader=preload("res://shaders/stone.gdshader")
	rock_mat.set_shader_parameter("rock_color",terrain.material_textures.rock_color)
	var stones:Array[Transform3D]=[]
	# Small irregular groups, not uniform noise. Keep the camp/special sites clear.
	for cluster in range(400):
		var center:=Vector2(rng.randf_range(-97,197),rng.randf_range(3,197))
		for i in range(rng.randi_range(2,5)):
			var p:=center+Vector2(rng.randf_range(-2.2,2.2),rng.randf_range(-2.2,2.2))
			# Draw the whole stone before filtering, so shorelines do not reshuffle the rest.
			var radius:=rng.randf_range(0.20,0.72)
			var basis:=Basis.from_euler(Vector3(rng.randf_range(-0.15,0.15),rng.randf()*TAU,rng.randf_range(-0.15,0.15)))
			var shape:=Vector3(radius,radius*rng.randf_range(0.38,0.72),radius*rng.randf_range(0.7,1.35))
			if p.x<0 and p.y<100: continue
			if p.distance_to(Vector2(100,100))<8: continue
			if terrain.wetness(p.x,p.y)>0.10: continue
			stones.append(Transform3D(basis.scaled(shape),Vector3(p.x,terrain.surface_height(p.x,p.y)-0.035,p.y)))
			terrain.stone_footprints.append(Vector3(p.x,p.y,(shape.x+shape.z)*0.5))
	add_stones(terrain,"FieldRocks",stones,rock_mat,Rocks.SMALL,220)

## Stones as one layer in batches by shape (rock_library.gd, stone_batch.gd). Each
## placement's flatness picks its shape (flat ones are slabs, tall ones blocks, the rest
## water-worn or fractured, or only `shapes` when given), its index a variant; the
## shape's own proportions replace the placement's squash.
## With keep_height, a placement's own scale stays and the shape's crown lands where a
## unit sphere's top would (river boulders must clear the water, outcrops keep their
## silhouettes).
static func add_stones(terrain,label:String,stones:Array[Transform3D],material:Material,detail:Array,limit:float,shapes:Array=[],keep_height:bool=false) -> Node3D:
	var groups:={}
	var meshes:={}
	for i in range(stones.size()):
		var t:=stones[i]
		var width:=t.basis.x.length()
		var flat:=t.basis.y.length()/maxf(width,0.001)
		var roll:=GrassField.spot_hash(i,17,23)
		var shape:int
		if shapes.is_empty(): shape=Rocks.SLAB if flat<0.45 else (Rocks.BLOCK if flat>0.68 else (Rocks.ROUND if roll<0.55 else Rocks.FRACTURED))
		else: shape=shapes[int(roll*shapes.size())%shapes.size()]
		var variants:=1 if shape==Rocks.SLAB else 2
		var key:=Vector2i(shape,i%variants)
		if not groups.has(key):
			groups[key]=[] as Array[Transform3D]
			meshes[key]=Rocks.levels(key.x,key.y,detail)
		if keep_height:
			var k:=1.0/maxf(Rocks.top(key.x,key.y),0.1)
			groups[key].append(Transform3D(Basis(t.basis.x,t.basis.y*k,t.basis.z),t.origin))
			continue
		var turn:=t.basis.orthonormalized()
		var size:=(width+t.basis.z.length())*0.5
		groups[key].append(Transform3D(turn.scaled(Vector3(size,size,size)),t.origin))
	var layer:=preload("res://scripts/stone_batch.gd").new()
	layer.name=label
	terrain.add_child(layer)
	layer.build(groups,meshes,material,limit)
	terrain.detail_batches.append_array(layer.batches)
	return layer
