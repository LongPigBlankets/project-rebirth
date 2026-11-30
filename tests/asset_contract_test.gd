extends SceneTree
const Contract=preload("res://scripts/asset_contract.gd")
const Pose=preload("res://scripts/module_pose_model.gd")
const Assembly=preload("res://scripts/module_assembly.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var family:Array=JSON.parse_string(FileAccess.get_file_as_string("res://tools/fixtures/pipeline.json"))
	var host_spec:Dictionary=family[0].candidates[0]; var part_spec:Dictionary=family[1].candidates[0]
	var endpoints:=Contract.ports(host_spec)
	expect(endpoints.size()==2,"two independently addressable bank connections")
	expect(str(endpoints[0].id)=="feed__water" and str(endpoints[1].id)=="feed__gas","stable bank identity")
	expect(Contract.position(endpoints[0],[3,3]).is_equal_approx(Vector3(-.6,.65,-3)),"first bank slot spacing and row")
	expect(Contract.position(endpoints[1],[3,3]).is_equal_approx(Vector3(.6,1.25,-3)),"explicit last bank slot")
	expect(not Modules.ports_match(endpoints[0],endpoints[1]),"banks never auto-connect by adjacency")
	for turn in range(4):
		expect(Contract.rotate_position(Vector3(-.6,.65,-3),turn).is_equal_approx(Vector3(-.6,.65,-3).rotated(Vector3.UP,-turn*PI/2)),"bank rotation "+str(turn))
	var sampled:=Pose.sample(host_spec,.5,"active",3.5)
	expect(sampled.Rotor.pos==[0.0,.3,0.0],"shared midpoint translation")
	expect(sampled.Rotor.rot_deg==[0.0,1260.0,0.0],"saved cycles drive rotation")
	expect(Pose.sample(host_spec,.5,"blocked")==Pose.sample(host_spec,.5,"active"),"blocked holds the authoritative phase")
	expect(Pose.sample(host_spec,.5,"idle").Rotor.pos==[0.0,0.0,0.0],"explicit idle pose")
	var host:=Node3D.new(); var socket:=Node3D.new();socket.name="Socket_tool";host.add_child(socket);socket.transform=Contract.transform(host_spec.sockets[0])
	var part:=Node3D.new();var origin:=Node3D.new();origin.name="Mount";part.add_child(origin);origin.transform=Contract.transform(part_spec.mount)
	var rotor:=Node3D.new();rotor.name="Rotor";part.add_child(rotor);rotor.position.y=1
	var mesh:=MeshInstance3D.new();mesh.name="Rotor_near";mesh.mesh=BoxMesh.new();mesh.mesh.size=Vector3(.2,.2,.2);rotor.add_child(mesh)
	var driver:=Pose.bind(part,part_spec);expect(driver!=null,"moving group bound")
	driver.sync(.5,"active");expect(is_equal_approx(rotor.position.y,1.3),"pose offset from authored pivot")
	driver.sync(0,"idle");expect(is_equal_approx(rotor.position.y,1.0),"idempotent replay restores rest")
	expect(Assembly.validate(host,host_spec,part,part_spec,"tool").is_empty(),"compatible attachment inside envelope")
	var wrong:=part_spec.duplicate(true);wrong.mount.interface="wrong"
	expect(not Assembly.validate(host,host_spec,part,wrong,"tool").is_empty(),"mismatched attachment refused")
	rotor.position.y=5
	expect(not Assembly.validate(host,host_spec,part,part_spec,"tool").is_empty(),"moving part outside socket refused")
	var extended:=host_spec.duplicate(true)
	extended.sockets[0]["component_clearances"]=[{"part_id":part_spec.id,"group":"Rotor","min":[-.3,0,-.3],"max":[.3,6,.3]}]
	expect(Assembly.validate(host,extended,part,part_spec,"tool").is_empty(),"Explicit group extension accepted")
	var impostor:=part_spec.duplicate(true);impostor.id="different_part"
	expect(not Assembly.validate(host,extended,part,impostor,"tool").is_empty(),"Other part cannot use extension")
	extended.sockets[0].component_clearances[0].group="WrongGroup"
	expect(not Assembly.validate(host,extended,part,part_spec,"tool").is_empty(),"Other group cannot use extension")
	extended.sockets[0].component_clearances[0].group="Rotor"
	rotor.position.x=2
	expect(not Assembly.validate(host,extended,part,part_spec,"tool").is_empty(),"Named group still constrained horizontally")
	rotor.position.x=0
	rotor.position.y=1
	expect(Assembly.mount(host,host_spec,part,part_spec,"tool").is_empty(),"attachment mounted")
	expect((part.transform*origin.transform).is_equal_approx(Transform3D.IDENTITY),"mount and socket align")
	expect(not Assembly.validate(host,host_spec,part,part_spec,"tool").is_empty(),"occupied socket refused")
	var lifecycle:=part_spec.duplicate(true)
	lifecycle.animation.keys=[{"phase":0.0,"groups":{"Rotor":{"visible":true}}},{"phase":.4,"groups":{"Rotor":{"visible":false}}},{"phase":.7,"groups":{"Rotor":{"visible":true}}}]
	driver.spec=lifecycle
	for sample_phase in [.399,.4,.699,.7,.2]:
		driver.sync(sample_phase,"active")
		expect(rotor.visible==(sample_phase<.4 or sample_phase>=.7),"Visibility is discrete and supports replay")
		expect(rotor.scale.is_equal_approx(Vector3.ONE),"Lifecycle does not shrink payload")
	host.free()
	print("ASSET_CONTRACT_TEST: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
