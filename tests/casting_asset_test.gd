extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
const Model=preload("res://scripts/casting_model.gd")
var checks:=0
var failures:=0
var motion:Script
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func relative(node:Node3D,root_node:Node3D) -> Transform3D:
	var t:=node.transform; var p:=node.get_parent()
	while p!=null and p!=root_node:
		if p is Node3D: t=p.transform*t
		p=p.get_parent()
	return t
func create_model() -> Node3D:
	var args:=OS.get_cmdline_user_args()
	var at:=args.find("--candidate")
	if at<0: return Factory.create("casting_mould")
	var model:Node3D=load(args[at+1]).instantiate()
	Model.bind(model)
	Factory.configure(model)
	model.sync_cycle(0,0,false,false,0,false)
	return model
func _init() -> void:
	var model:=create_model(); var other:=create_model()
	motion=model.get_script()
	var revised:=motion==Model
	expect(revised==("--candidate" in OS.get_cmdline_user_args()),"Matching motion driver for installed or revised rig")
	expect(model!=null and model.has_method("sync_cycle"),"Animated casting model is default")
	if model==null or not model.has_method("sync_cycle"): quit(1); return
	expect(model.parts.size()==14,"All articulated groups cached")
	var previous:=16000
	for lod in ["near","medium","far"]:
		var tris:=0; var surfaces:=0
		for mesh in model.find_children("*","MeshInstance3D",true,false):
			if not str(mesh.name).ends_with("_"+lod): continue
			tris+=mesh.mesh.get_faces().size()/3; surfaces+=mesh.mesh.get_surface_count()
			expect(mesh.mesh==other.find_child(str(mesh.name),true,false).mesh,"Mesh shared: "+str(mesh.name))
			expect(mesh.visibility_range_begin==Factory.RANGES["Steel_"+lod].x and mesh.visibility_range_end==Factory.RANGES["Steel_"+lod].y,"Engine-managed LOD")
			for s in range(mesh.mesh.get_surface_count()):
				var mat:StandardMaterial3D=mesh.get_active_material(s)
				expect(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque surface")
				for tex in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture]:
					if tex!=null: expect(tex.get_image().has_mipmaps(),"Mipmaps retained: %s / %s"%[mat.resource_name,tex.resource_path])
			expect(mesh.mesh==other.find_child(str(mesh.name),true,false).mesh,"No frame mesh copies")
		expect(tris<previous and tris<{"near":16000,"medium":8000,"far":4000}[lod],"Complete-assembly LOD budget"); previous=tris
		expect(surfaces<=(22 if "--finish-study" in OS.get_cmdline_user_args() else 18),"Bounded total surfaces before visibility culling")
		print("CASTING ",lod,": ",tris," triangles, ",surfaces," surfaces")
	for batch in range(6):
		for frame in range(Model.POSES.size()):
			var p:float=motion.phase_progress(frame,.5)
			model.sync_cycle(p,batch,true,true,0,true)
			expect(model.active_slot==batch%3 and model.pose_index==frame,"Sequential slot/frame")
			expect(model.parts.CastingStream.visible==(frame in [1,2]),"Pour only during fill")
			expect(model.parts.CastingBar.visible==(frame>=6),"Hot bar follows pressing and stays hot during rollout")
			expect(not model.parts.OutputBar.visible,"No output invented during current batch")
			if frame==5: expect(is_equal_approx(model.parts.PressRam.position.y,-.91),"Full press stroke")
			if frame==3: expect(is_zero_approx(model.parts.PressRam.position.y) and not model.parts.CastingStream.visible,"Pour ends before pressure")
			# A stopped recipe freezes mechanism/fill positions; only stream shuts off.
			var ram:Vector3=model.parts.PressRam.position; var bar:Vector3=model.parts.CastingBar.position
			model.sync_cycle(p,batch,false,true,0,true)
			expect(not model.parts.CastingStream.visible,"Stopped work closes feed")
			expect(model.parts.PressRam.position==ram and model.parts.CastingBar.position==bar,"Stopped work retains pose")
			other.sync_cycle(p,batch,false,true,0,true)
			expect(other.parts.PressRam.position==ram and other.parts.CastingBar.position==bar,"Fresh model reconstructs saved progress")
	# Fixed rig stays inside its footprint; only the hot bar crosses the matched
	# south port into the connected Cooling inlet (a 0.7m-wide supported corridor).
	for slot in range(3):
		for sample in range(49):
			var p:float=float(sample)/48
			model.sync_cycle(p,slot,true,true,0,true)
			var fits:=true
			for mesh in model.find_children("*","MeshInstance3D",true,false):
				if not str(mesh.name).ends_with("_near"): continue
				var t:=relative(mesh,model)
				for vertex in mesh.mesh.get_faces():
					var v:Vector3=t*vertex
					var handoff:bool=str(mesh.get_parent().name) in ["CastingBar","OutputBar"] and v.z>3
					if absf(v.x)>3.001 or v.z< -3.001 or v.y<-.002 or v.y>=4: fits=false
					if handoff:
						if absf(v.x)>.351 or v.z>4.741 or v.y<.78 or v.y>1.06: fits=false
					elif v.z>3.001: fits=false
			expect(fits,"Rig footprint / dedicated Cooling handoff corridor: %d %.3f"%[slot,p])
		# Actual global grab position must coincide with this slot before lifting.
		model.sync_cycle(motion.phase_progress(7,.36 if revised else .30),slot,true,true,0,true)
		var grab:=relative(model.parts.CraneGrab,model).origin
		expect(grab.distance_to(Vector3(Model.SLOT_X[slot],.46,.27))<.002,"Crane grasps correct mould %d"%slot)
		expect(is_equal_approx(model.parts.CraneGrab.scale.x,1),"Tongs closed for pickup")
		model.sync_cycle(motion.phase_progress(9,.99),slot,true,true,0,true)
		expect(model.parts.CastingBar.position.distance_to(Model.OUTPUT)<.001 and model.parts.CraneGrab.scale.x>1.45,"Bar remains on rollers until open grab retracts")
		var last_z:=Model.OUTPUT.z
		for sample in range(17):
			model.sync_cycle(lerpf(motion.phase_progress(10),1.0,float(sample)/16),slot,true,true,0,true)
			expect(model.parts.CastingBar.position.z>=last_z,"Forward-only roller motion")
			last_z=model.parts.CastingBar.position.z
	# Animation pacing contract: slow the actual loaded movement, not just the
	# review video, while preserving supported endpoints and pause/save behavior.
	expect(Model.phase_progress(8)-Model.phase_progress(7)>=.30,"At least 30% of unchanged recipe cycle allocated to crane transfer")
	for slot in range(3):
		var peak_speed:=0.0
		var previous_state:Dictionary=Model.cycle(Model.phase_progress(7),slot,true,true)
		for sample in range(1,361):
			var progress:float=lerpf(Model.phase_progress(7),Model.phase_progress(8),float(sample)/360)
			var state:Dictionary=Model.cycle(progress,slot,true,true)
			peak_speed=maxf(peak_speed,state.bar_position.distance_to(previous_state.bar_position)/((Model.phase_progress(8)-Model.phase_progress(7))/360))
			previous_state=state
		expect(peak_speed<35,"Loaded transfer speed bounded in metres per complete cycle: slot %d"%slot)
		for boundary in [.08,.20,.36,.60,.82,1.0]:
			var p:float=Model.phase_progress(7,boundary)
			var before:Dictionary=Model.cycle(p-.000001,slot,true,true)
			var after:Dictionary=Model.cycle(p+.000001,slot,true,true)
			expect(before.bar_position.distance_to(after.bar_position)<.001 and before.grab_position.distance_to(after.grab_position)<.001,"Crane segment boundaries remain continuous")
	model.sync_cycle(1.0,2,true,true,0,true)
	expect(model.parts.CastingBar.position.distance_to(Model.EXIT)<.001,"Bar rolls fully off to Cooling inlet")
	model.sync_cycle(0,3,false,false,2,true)
	expect(model.active_slot==0 and model.parts.OutputBar.visible,"Next batch wraps to slot 1; buffered hot output remains")
	expect(model.parts.OutputBar.position==Model.EXIT,"Buffered output does not jump backwards after rollout")
	model.sync_cycle(1,2,false,true,2,true,false)
	expect(model.parts.CastingBar.position==Model.OUTPUT,"Disconnected Cooling cannot send bar into empty space")
	model.sync_cycle(.6,3,false,true,2,false)
	for id in ["CastingBath","CastingFill","CastingStream","CastingBar","OutputBar"]: expect(not model.parts[id].visible,"Unavailable building hides hot work")
	for p in [null,NAN,INF,-1.0,99.0,"bad"]:
		model.sync_cycle(p,null,false,false,null,true)
		expect(model.active_slot==0 and model.pose_index==-1,"Null/nonfinite inputs safe")
	var partial:=Model.new(); partial.sync_cycle(null,null,false,false,null); partial.free()
	expect(not model.is_processing(),"No frame timer/process callback")
	expect(model.find_children("*","Light3D",true,false).is_empty(),"No extra dynamic lights")
	for port in ["molten","casting"]:
		expect(is_equal_approx(model.find_child("Port_"+port,true,false).position.y,.8),"Existing 0.8m connector")
	model.free(); other.free()
	print("CASTING_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
