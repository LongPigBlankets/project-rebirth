extends RefCounted
## Straight belts laid end to end become one run: a tail at the start, open sections between and a single drive
## at the head. A belt on its own, or one that meets a corner, a merge or another grade, keeps both ends and its motor.
const FOLDER:="res://assets/conveyors/flat/"
const LENGTH:=4.
const FLOW:=[Vector3(0,0,1),Vector3(-1,0,0),Vector3(0,0,-1),Vector3(1,0,0)] # by quarter turn

## A belt the player picks. The one-tile sections a route adds are `_half` of these.
static func straight(kind:String) -> bool:
	return kind.begins_with("flat_conveyor_") and (kind.ends_with("_single") or kind.ends_with("_double"))

## The part each of `count` sections in a row draws. A merge stands on its own and ends the run on either side of it.
static func parts(count:int,merges:Array=[]) -> Array[String]:
	var result:Array[String]=[]
	for i in count:
		var before:=i>0 and i-1 not in merges
		var after:=i<count-1 and i+1 not in merges
		result.append("merge" if i in merges else _part(before,after))
	return result

static func _part(before:bool,after:bool) -> String:
	return "mid" if before and after else "end" if before else "start" if after else ""

## Building id -> part, for every finished straight belt that joins another.
static func survey(buildings:Array) -> Dictionary:
	var belts:={}
	var heads:={}
	for b in buildings:
		if _runs(b): belts[_key(b,-1)]=b.id; heads[_key(b,1)]=b.id
	var found:={}
	for b in buildings:
		if not _runs(b): continue
		var piece:=_part(heads.has(_key(b,-1)),belts.has(_key(b,1)))
		if not piece.is_empty(): found[b.id]=piece
	return found

static func _runs(b) -> bool: return straight(b.kind.trim_suffix("_half")) and not b.under_construction

## Where a belt's tail (-1) or head (1) lies: two belts of a kind that share the place join there.
static func _key(b,end:int) -> Array:
	var turn:int=posmod(b.quarter_turns,4)
	var at:Vector3=b.world_position()+FLOW[turn]*(LENGTH*(.25 if b.kind.ends_with("_half") else .5)*end)
	return [b.kind.trim_suffix("_half"),turn,roundi(at.x*2.),roundi(at.z*2.)]

## The bare model of one section, with only the meshes of its part.
static func model(kind:String,which:String) -> Node3D:
	if which.is_empty() and not kind.begins_with("flat_conveyor_"): return load(preload("res://scripts/module_routes.gd").asset(kind)).instantiate()
	if which.is_empty() or which=="merge": return load(FOLDER+kind+("_merge.glb" if which=="merge" else ".glb")).instantiate()
	var node:Node3D=load(FOLDER+kind+"_run.glb").instantiate()
	for mesh in node.find_children("*","MeshInstance3D",true,false):
		if not str(mesh.name).begins_with(which+"_"): mesh.get_parent().remove_child(mesh); mesh.free()
	return node

## The same as a building the player placed, finished like every other workshop model.
static func create(kind:String,which:String) -> Node3D:
	var factory:=preload("res://scripts/workshop_factory.gd")
	if which.is_empty(): return factory.create(kind)
	var node:=model(kind,which)
	node.name="DetailedWorkshop"
	factory.configure(node,preload("res://scripts/building_finish.gd").industry(kind))
	return node
