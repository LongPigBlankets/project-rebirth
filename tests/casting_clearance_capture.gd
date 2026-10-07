extends SceneTree
## Export actual runtime part transforms for mesh-level clearance checks.
const Factory=preload("res://scripts/steel_factory.gd")
func relative(node:Node3D,model:Node3D)->Transform3D:
	var t:=node.transform;var parent:=node.get_parent()
	while parent!=null and parent!=model:
		if parent is Node3D:t=parent.transform*t
		parent=parent.get_parent()
	return t
func matrix(t:Transform3D)->Array:
	return [[t.basis.x.x,t.basis.y.x,t.basis.z.x,t.origin.x],[t.basis.x.y,t.basis.y.y,t.basis.z.y,t.origin.y],[t.basis.x.z,t.basis.y.z,t.basis.z.z,t.origin.z],[0,0,0,1]]
func _init()->void:
	var model:=Factory.create("casting_mould")
	var samples:=[]
	for slot in range(3):
		for step in range(601):
			var progress:=float(step)/600
			model.sync_cycle(progress,slot,true,true,0,true,false)
			var transforms:={"Steel":matrix(Transform3D.IDENTITY)}
			for group in ["CraneChain","CraneGrab","CastingBar","PressCarriage","PressRam"]:
				transforms[group]=matrix(relative(model.parts[group],model))
			samples.append({"slot":slot,"progress":progress,"transforms":transforms,"bar_visible":model.parts.CastingBar.visible,"phase":model.pose_index})
	var file:=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
	file.store_string(JSON.stringify({"glb_sha256":FileAccess.get_sha256("res://assets/buildings/steelworks/casting/casting_press.glb"),"samples":samples}));file.close()
	model.free();print("CASTING_CLEARANCE_CAPTURE: ",samples.size()," runtime poses");quit()
