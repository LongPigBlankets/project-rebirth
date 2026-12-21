extends RefCounted
## One set of stones and flow masks for the regional rivers. The valley
## has its own detailed channel and the reservoir stays open.
const MAP:Image=preload("res://data/river_shoals.res")
const Rocks=preload("res://scripts/rock_library.gd")
static var bars:Dictionary=MAP.get_meta("bars")
var stone:=ShaderMaterial.new()

func bind(water:ShaderMaterial,granite:ShaderMaterial) -> void:
	# Match the surrounding mineral palette, with a wet line just above
	# the river surface. The shared textures stay on the original material.
	stone=granite.duplicate()
	stone.set_shader_parameter("river_stone",true)
	water.set_shader_parameter("river_current",ImageTexture.create_from_image(MAP))
	water.set_shader_parameter("river_lookup",ImageTexture.create_from_image(MAP.get_meta("lookup")))
	water.set_shader_parameter("river_wakes",ImageTexture.create_from_image(MAP.get_meta("wakes")))
	water.set_shader_parameter("river_froth",preload("res://assets/water/water_foam.png"))

func grow(patch:Node3D,key:Vector2i) -> void:
	if not bars.has(key): return
	var rng:=RandomNumberGenerator.new()
	rng.seed=hash(Vector3i(key.x,3208,key.y))
	var groups:=[[],[],[]]
	for site:Vector4 in bars[key]:
		var r:=site.w
		var kind:=0 if r>=.65 else (1 if r>=.23 else 2)
		var basis:=Basis(Vector3.UP,rng.randf()*TAU)
		basis=basis.scaled_local(Vector3(1.,rng.randf_range(.32,.82),rng.randf_range(.7,1.1))*r)
		# The stone intersects the channel surface at its waterline.
		groups[kind].append(Transform3D(basis,Vector3(site.x,site.y-.035,site.z)))
	for kind in groups.size():
		if groups[kind].is_empty(): continue
		var batch:=MultiMesh.new()
		batch.transform_format=MultiMesh.TRANSFORM_3D
		var shape:int=[Rocks.BOULDER,Rocks.ROUND,Rocks.ROUND][kind]
		batch.mesh=Rocks.mesh(shape,posmod(hash(key),Rocks.VARIANTS),2-kind)
		batch.instance_count=groups[kind].size()
		for i in batch.instance_count: batch.set_instance_transform(i,groups[kind][i])
		var node:=MultiMeshInstance3D.new()
		node.multimesh=batch
		node.material_override=stone
		if kind>0:
			node.visibility_range_end=435. if kind==1 else 240.
			node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		patch.add_child(node)
