extends RefCounted
## Asset mounting contract. A part keeps its grade and receives services/recipe selection from its host.
## Socket clearances are local to the named socket. This API does not invent placement or research UI.
const Contract=preload("res://scripts/asset_contract.gd")
static func validate(host:Node3D,host_spec:Dictionary,part:Node3D,part_spec:Dictionary,socket_id:String) -> Array[String]:
	var errors:Array[String]=[]
	var socket:Dictionary={}
	for entry in host_spec.get("sockets",[]):
		if str(entry.id)==socket_id: socket=entry
	var mount:Dictionary=part_spec.get("mount",{})
	if socket.is_empty() or mount.is_empty(): return ["Missing socket or mount contract"]
	if str(socket.interface)!=str(mount.interface): errors.append("Mount interface does not match socket")
	var anchor:Node3D=host.find_child("Socket_"+socket_id,true,false)
	var origin:Node3D=part.find_child("Mount",true,false)
	if anchor==null or origin==null: return ["Missing exported Socket_ or Mount marker"]
	if not relative_transform(anchor,host).is_equal_approx(Contract.transform(socket)): errors.append("Socket marker transform differs from contract")
	if not relative_transform(origin,part).is_equal_approx(Contract.transform(mount)): errors.append("Mount marker transform differs from contract")
	if anchor.has_meta("occupied"): errors.append("Socket already occupied")
	var clearance:Dictionary=socket.get("clearance",{})
	if not clearance.has("min") or not clearance.has("max"): return ["Socket has no clearance envelope"]
	var lo:=Vector3(clearance.min[0],clearance.min[1],clearance.min[2])
	var hi:=Vector3(clearance.max[0],clearance.max[1],clearance.max[2])
	var mount_inverse:=Contract.transform(mount).affine_inverse()
	for mesh in part.find_children("*","MeshInstance3D",true,false):
		var t:Transform3D=relative_transform(mesh,part)
		for vertex in mesh.mesh.get_faces():
			var p:Vector3=mount_inverse*t*vertex
			var fits:=_inside(p,lo,hi)
			if not fits:
				for extension in socket.get("component_clearances",[]):
					if str(extension.get("part_id",""))!=str(part_spec.get("id","")):continue
					var group:=part.find_child(str(extension.get("group","")),true,false)
					if group==null or not (group==mesh or group.is_ancestor_of(mesh)):continue
					var a:Array=extension.get("min",[]);var b:Array=extension.get("max",[])
					if a.size()!=3 or b.size()!=3:continue
					if _inside(p,Vector3(a[0],a[1],a[2]),Vector3(b[0],b[1],b[2])):fits=true;break
			if not fits:
				errors.append("Part exceeds socket clearance envelope: "+str(mesh.name)); break
	return errors
static func _inside(p:Vector3,lo:Vector3,hi:Vector3)->bool:
	return p.x>=lo.x-.002 and p.y>=lo.y-.002 and p.z>=lo.z-.002 and p.x<=hi.x+.002 and p.y<=hi.y+.002 and p.z<=hi.z+.002
static func relative_transform(node:Node3D,root:Node3D) -> Transform3D:
	var t:=node.transform; var parent:=node.get_parent()
	while parent!=null and parent!=root:
		if parent is Node3D: t=(parent as Node3D).transform*t
		parent=parent.get_parent()
	return t
static func mount(host:Node3D,host_spec:Dictionary,part:Node3D,part_spec:Dictionary,socket_id:String) -> Array[String]:
	var errors:=validate(host,host_spec,part,part_spec,socket_id)
	if not errors.is_empty(): return errors
	var anchor:Node3D=host.find_child("Socket_"+socket_id,true,false)
	if part.get_parent()!=null: part.get_parent().remove_child(part)
	anchor.add_child(part)
	part.transform=Contract.transform(part_spec.mount).affine_inverse()
	anchor.set_meta("occupied",true)
	return []
