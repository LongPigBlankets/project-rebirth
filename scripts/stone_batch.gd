extends Node3D
## Stones of several shapes as one detail layer: a detail batch (detail_batch.gd) per
## shape and variant, all sharing one material, behind the interface of a single batch
## (instance count, material, shadow casting, culling), so terrain code and tests treat
## "FieldRocks" or "HillOutcrops" as before.
const DetailBatch=preload("res://scripts/detail_batch.gd")
var batches:Array=[]
## Every batch's chunks, as detail_batch.gd lists its own.
var chunks:Array[Dictionary]:
	get:
		var out:Array[Dictionary]=[]
		for batch in batches: out.append_array(batch.chunks)
		return out
var total_instances:int=0
var material_override:Material
var full_mesh:Mesh
var cast_shadow:int=GeometryInstance3D.SHADOW_CASTING_SETTING_ON:
	set(value):
		cast_shadow=value
		for batch in batches: batch.cast_shadow=value

## groups: {Vector2i(shape, variant): Array[Transform3D]}; meshes: {same key: [near,
## medium, far]}. Stones switch to the medium mesh past the batches' medium distance and
## vanish past `limit` (the far mesh is not used: with one, a batch keeps drawing
## anything still a pixel wide). The terrain culls each batch itself (batches).
func build(groups:Dictionary,meshes:Dictionary,material:Material,limit:float) -> void:
	material_override=material
	var keys:=groups.keys()
	keys.sort()
	for key in keys:
		var batch:=DetailBatch.new()
		batch.name="%d_%d"%[key.x,key.y]
		batch.cell_size=24.0
		add_child(batch)
		var levels:Array=meshes[key]
		batch.build(levels[0],levels[1],material,groups[key],limit)
		batches.append(batch)
		total_instances+=batch.total_instances
		if full_mesh==null: full_mesh=levels[0]

func update_visibility(camera:Camera3D) -> void:
	for batch in batches: batch.update_visibility(camera)

func stats() -> Dictionary:
	var result:={}
	for batch in batches:
		var part:Dictionary=batch.stats()
		for key in part:
			if part[key] is int or part[key] is float: result[key]=result.get(key,0)+part[key]
	return result
