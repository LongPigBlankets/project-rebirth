extends Node
## Deterministic articulation driven only by authoritative progress/cycles. No _process or wall clock.
const Contract=preload("res://scripts/asset_contract.gd")
const DEFAULTS={"pos":[0,0,0],"rot_deg":[0,0,0],"scale":[1,1,1]}
var spec:Dictionary={}
var rest:Dictionary={}
var groups:Dictionary={}
var spray_materials:Array[ShaderMaterial]=[]
static func sample(contract:Dictionary,phase:float,state:String="active",cycles:float=-1.0) -> Dictionary:
	phase=clampf(phase,0,1)
	if cycles<0: cycles=phase
	var animation:Dictionary=contract.get("animation",{})
	var result:Dictionary={}
	for name in contract.get("moving_groups",[]):
		var pose:Dictionary={}
		for channel in DEFAULTS:
			var track:Array=[[0.0,DEFAULTS[channel]]]
			for key in animation.get("keys",[]):
				var channels:Dictionary=key.get("groups",{}).get(name,{})
				if channels.has(channel):
					if float(key.phase)==0: track=[]
					track.append([float(key.phase),channels[channel]])
			var before:Array=track[0]; var after:Array=track[-1]
			for point in track:
				if float(point[0])<=phase: before=point
				if float(point[0])>=phase: after=point; break
			var t:=0.0 if float(after[0])<=float(before[0]) else (phase-float(before[0]))/(float(after[0])-float(before[0]))
			var values:Array=[]
			for i in range(3): values.append(lerpf(float(before[1][i]),float(after[1][i]),t))
			pose[channel]=values
		pose["visible"]=true
		for key in animation.get("keys",[]):
			if float(key.phase)<=phase:
				pose.visible=key.get("groups",{}).get(name,{}).get("visible",pose.visible)
		for loop in animation.get("loops",[]):
			if str(loop.group)==str(name):
				for i in range(3): pose.rot_deg[i]+=float(loop.rotation_deg[i])*cycles
		pose.merge(animation.get("states",{}).get(state,{}).get(name,{}),true)
		result[name]=pose
	return result
static func bind(model:Node3D,contract:Dictionary) -> Node:
	if contract.get("motion","")!="animated": return null
	var driver=load("res://scripts/module_pose_model.gd").new()
	driver.name="ModulePose"; driver.spec=contract.duplicate(true)
	for group in contract.get("moving_groups",[]):
		var node:Node3D=model.find_child(str(group),true,false)
		if node==null: push_error("Missing animation group "+str(group)); driver.free(); return null
		driver.groups[group]=node; driver.rest[group]=node.transform
	model.add_child(driver)
	# Optional declared water fans share G1's shader and authoritative progress clock.
	for name in contract.get("spray_groups",[]):
		if not driver.groups.has(name): continue
		driver.groups[name].hide()
		var material:=ShaderMaterial.new()
		material.shader=preload("res://shaders/cooling_spray.gdshader")
		driver.spray_materials.append(material)
		for mesh in driver.groups[name].find_children("*","MeshInstance3D",true,false):
			mesh.material_override=material
			mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return driver
func sync(phase:float,state:String,cycles:float=-1.0) -> void:
	var sampled:=sample(spec,phase,state,cycles)
	for name in sampled:
		var pose:Dictionary=sampled[name]
		var offset:=Contract.transform({"position":pose.pos,"rotation_deg":pose.rot_deg})
		offset.basis=offset.basis.scaled_local(Vector3(pose.scale[0],pose.scale[1],pose.scale[2]))
		groups[name].transform=rest[name]*offset
		groups[name].visible=bool(pose.visible)
	for material in spray_materials: material.set_shader_parameter("phase",clampf(phase,0,1)*140.0)
