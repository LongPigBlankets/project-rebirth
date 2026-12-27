extends RefCounted
## Handing over between a model's near, medium and far meshes, so that one of them always shows.
##
## The levels are separate meshes, and the engine decides on each by itself. Two things follow:
## - No margins. A margin only holds on to a level already showing, so a model that first appears
##   inside it (just built, or a whole wood when a game loads) would show no level at all.
## - One shared centre. Distance is measured to the middle of each mesh's own bounds, and a simpler
##   mesh is often a little off its detailed one, so exact ranges alone still leave a sliver.
const LEVELS:=["near","medium","far"]

## The mesh's name without its level ("Vent_near_2" → "Vent_2"), or "" when it names none.
static func part(id: String) -> String:
	var words:=id.split("_")
	for i in words.size():
		if words[i].to_lower() in LEVELS:
			words.remove_at(i)
			return "_"+"_".join(words)
	return ""

## Distances are measured to the middle of a model. From just outside a tower 80 m tall that is already 40 m, so what is
## larger than an ordinary module hands over later, by as much as it is larger. Without this the towers were always
## shown in their simplest version (27 December 2026).
const ORDINARY:=14.
static func allow_for_size(root: Node3D) -> void:
	var span:=AABB(); var meshes:=[]
	for mesh: MeshInstance3D in root.find_children("*","MeshInstance3D",true,false):
		if mesh.mesh==null or (mesh.visibility_range_begin<=0 and mesh.visibility_range_end<=0): continue
		var at:=mesh.transform; var up:=mesh.get_parent()
		while up!=root and up is Node3D: at=(up as Node3D).transform*at; up=up.get_parent()
		var box:=at*mesh.get_aabb(); span=box if meshes.is_empty() else span.merge(box); meshes.append(mesh)
	var more:=span.size.length()*.5-ORDINARY
	if more<=0.: return
	for mesh: MeshInstance3D in meshes:
		if mesh.visibility_range_begin>0.: mesh.visibility_range_begin+=more
		if mesh.visibility_range_end>0.: mesh.visibility_range_end+=more

## Gives the levels of every part under `root` the same bounds. Call it once the model is complete.
static func join(root: Node) -> void:
	var parts:={}
	for mesh: MeshInstance3D in root.find_children("*","MeshInstance3D",true,false):
		if mesh.mesh==null or is_zero_approx(mesh.transform.basis.determinant()) or (mesh.visibility_range_begin<=0 and mesh.visibility_range_end<=0): continue
		var id:=part(str(mesh.name))
		if id.is_empty(): continue
		var key:=[mesh.get_parent().get_instance_id(),id]
		if not parts.has(key): parts[key]=[]
		parts[key].append(mesh)
	for key in parts: share(parts[key])

## The same bounds for these meshes, which hang from one parent.
static func share(meshes: Array) -> void:
	if meshes.size()<2: return
	var whole: AABB=meshes[0].transform*meshes[0].get_aabb()
	for mesh in meshes: whole=whole.merge(mesh.transform*mesh.get_aabb())
	for mesh in meshes: mesh.custom_aabb=mesh.transform.affine_inverse()*whole
