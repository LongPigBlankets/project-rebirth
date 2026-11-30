extends SceneTree
const Factory=preload("res://scripts/workshop_factory.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Assembly=preload("res://scripts/module_assembly.gd")
const Covers=preload("res://scripts/workshop_attachment_visual.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String)->void:
	checks+=1
	if not ok:failures+=1;push_error(label)
func _init()->void:
	var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/workshop_attachment_contracts.json")).hosts.advanced_workshop
	var footprints:Array[AABB]=[]
	for socket in spec.sockets:
		var t:=Contract.transform(socket)
		var area:=AABB(t*Vector3(-2,0,0),Vector3.ZERO)
		for corner in [Vector3(-2,0,0),Vector3(2,0,0),Vector3(-2,1,4),Vector3(2,1,4)]:area=area.expand(t*corner)
		for prior in footprints:
			var shared:=area.intersection(prior).size
			expect(not (shared.x>.001 and shared.z>.001),"Adjacent room footprints may touch, not overlap beyond 1mm float tolerance")
		footprints.append(area)
	var host:=Factory.create("advanced_workshop")
	expect(spec.sockets.size()==4,"Four side attachment bays")
	for socket in spec.sockets:
		var marker:=host.find_child("Socket_"+str(socket.id),true,false) as Node3D
		var cover:=host.find_child(str(socket.cover_group),true,false) as Node3D
		expect(marker!=null and cover!=null,"Named mount and removable cover: "+str(socket.id))
		if marker==null or cover==null:continue
		expect(Assembly.relative_transform(marker,host).is_equal_approx(Contract.transform(socket)),"Exact dock transform")
		expect(cover.get_child_count()==3,"Cover has all three LODs")
		for turns in range(4):
			host.rotation.y=turns*PI/2
			var outward:Vector3=(host.transform*marker.transform).basis.z
			var radial:Vector3=host.basis*Vector3(float(socket.position[0]),0,0).normalized()
			expect(outward.dot(radial)>.999,"Socket points outward through every host rotation")
		expect(Covers.set_open(host,spec,socket.id,true) and not cover.visible,"Room opening removes whole cassette")
		expect(Covers.set_open(host,spec,socket.id,false) and cover.visible,"Empty bay restores cover")
		var part:=Node3D.new();var origin:=Node3D.new();origin.name="Mount";part.add_child(origin)
		var mesh:=MeshInstance3D.new();var box:=BoxMesh.new();box.size=Vector3(3.8,2.4,3.8);mesh.mesh=box;mesh.position=Vector3(0,1.2,2);part.add_child(mesh)
		var part_spec:={"mount":{"interface":"workshop/room-door-v1","position":[0,0,0]}}
		expect(Assembly.validate(host,spec,part,part_spec,socket.id).is_empty(),"Representative room fits outward reserved footprint")
		box.size=Vector3(4.2,2.4,3.8)
		expect(not Assembly.validate(host,spec,part,part_spec,socket.id).is_empty(),"Oversize room rejected")
		part.free()
	host.rotation=Vector3.ZERO
	for mesh in host.find_children("*","MeshInstance3D",true,false):
		var t:=Assembly.relative_transform(mesh,host)
		var fits:=true
		for v in mesh.mesh.get_faces():
			var p:Vector3=t*v
			if abs(p.x)>4.001 or abs(p.z)>4.001 or p.y<-.001 or p.y>4:fits=false
		expect(fits,"Whole static shell and covers inside footprint/height: "+str(mesh.name))
	host.free()
	print("WORKSHOP_SLOTS_TEST: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
