extends Node3D
## The halls in the world (enclosures.gd), each drawn by enclosure_builder.gd in one
## material (shaders/enclosure.gdshader), with bodies to pick it by.
## A hall is cut away, its roof hidden and its walls cut down to the brick plinth, while
## the player works inside it (main.gd decides when: the hall, or a building or settler
## in it, is selected; buildings or halls are being placed; or roofs are hidden, H).
const Builder=preload("res://scripts/enclosure_builder.gd")
const Enclosures=preload("res://scripts/enclosures.gd")
const SHADER=preload("res://shaders/enclosure.gdshader")
const CLOSED:=10000.0
var material:ShaderMaterial
## Hall id -> {node, walls, roof, cut, volume (its picking shape), key (what it was built from)}.
var halls:={}
## Halls cut away (id -> true).
var opened:={}

func _init() -> void:
	name="Enclosures"
	material=ShaderMaterial.new()
	material.shader=SHADER

## Builds the halls that changed since the last call (a hall, the ground under it or the
## ports through its walls) and takes down those that are gone.
func refresh(state) -> void:
	var seen:={}
	for hall in state.enclosures:
		var id:=int(hall.id)
		seen[id]=true
		var r:=Enclosures.rect(hall)
		var openings:=Enclosures.openings(state,r)
		var ground:=[]
		for y in range(r.position.y-1,r.end.y+1):
			for x in range(r.position.x-1,r.end.x+1): ground.append(snappedf(state.walking_surface_height(Definitions.tile_center(Vector2i(x,y))),0.001))
		var key:=str([hall.kind,hall.rect,hall.doors,openings,ground])
		if halls.has(id) and halls[id].key==key: continue
		if halls.has(id): halls[id].node.queue_free()
		halls[id]=_build(state,hall,openings)
		halls[id].key=key
		_apply(id)
	for id in halls.keys():
		if seen.has(id): continue
		halls[id].node.queue_free()
		halls.erase(id)
		opened.erase(id)

func _build(state, hall: Dictionary, openings: Array) -> Dictionary:
	var kit:=Enclosures.kit(hall.kind)
	var built:=Builder.build(hall,kit,openings,func(point: Vector3) -> float: return state.walking_surface_height(point))
	var node:=Node3D.new()
	node.name="Hall%d"%int(hall.id)
	add_child(node)
	var walls:=MeshInstance3D.new()
	walls.name="Walls"
	walls.mesh=built.walls
	walls.material_override=material
	node.add_child(walls)
	var roof:=MeshInstance3D.new()
	roof.name="Roof"
	roof.mesh=built.roof
	roof.material_override=material
	node.add_child(roof)
	# Picking: the whole hall while it is closed; its plinth, all round, always (so an open
	# hall can still be picked by its walls, and what stands inside it by itself).
	var r:=Enclosures.rect(hall)
	var lo:=Vector3(r.position.x,0,r.position.y)*Builder.TILE
	var hi:=Vector3(r.end.x,0,r.end.y)*Builder.TILE
	var bottom:=float(built.top_ground)-1.0
	var volume:=_body(node,hall,(lo+hi)*0.5+Vector3.UP*(bottom+float(built.ridge))*0.5,Vector3(hi.x-lo.x,float(built.ridge)-bottom,hi.z-lo.z))
	var plinth:=float(built.cut)
	var middle:=(bottom+plinth)*0.5
	var tall:=plinth-bottom
	_body(node,hall,Vector3((lo.x+hi.x)*0.5,middle,lo.z),Vector3(hi.x-lo.x,tall,0.4))
	_body(node,hall,Vector3((lo.x+hi.x)*0.5,middle,hi.z),Vector3(hi.x-lo.x,tall,0.4))
	_body(node,hall,Vector3(lo.x,middle,(lo.z+hi.z)*0.5),Vector3(0.4,tall,hi.z-lo.z))
	_body(node,hall,Vector3(hi.x,middle,(lo.z+hi.z)*0.5),Vector3(0.4,tall,hi.z-lo.z))
	return {"node":node,"walls":walls,"roof":roof,"cut":plinth,"volume":volume}

func _body(parent: Node3D, hall: Dictionary, centre: Vector3, size: Vector3) -> CollisionShape3D:
	var body:=StaticBody3D.new()
	body.set_meta("category","enclosure")
	body.set_meta("entity_id",int(hall.id))
	var shape:=CollisionShape3D.new()
	var box:=BoxShape3D.new()
	box.size=size
	shape.shape=box
	shape.position=centre
	body.add_child(shape)
	parent.add_child(body)
	return shape

## Cuts these halls away (ids -> true) and closes the rest.
func set_open(ids: Dictionary) -> void:
	if ids==opened: return
	opened=ids.duplicate()
	for id in halls: _apply(id)

func is_open(id: int) -> bool:
	return opened.has(id)

func _apply(id: int) -> void:
	var hall: Dictionary=halls[id]
	var open:=opened.has(id)
	hall.roof.visible=not open
	hall.walls.set_instance_shader_parameter("cut_height",float(hall.cut) if open else CLOSED)
	hall.volume.disabled=open
