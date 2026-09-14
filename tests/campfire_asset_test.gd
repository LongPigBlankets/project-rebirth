extends SceneTree
const Fire=preload("res://scripts/campfire_model.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var fire:=Fire.new(); var other:=Fire.new(3)
	expect(fire.frames.size()==5 and other.frame_index==3,"Five frames and offset phase for multiple fires")
	for i in range(5):
		expect(fire.frames[i]!=null and fire.frames[i]==other.frames[i],"Frames shared across instances")
		expect(fire.frames[i].get_surface_count()==1 and fire.frames[i].get_faces().size()/3<800,"One cheap surface per frame")
		if i>0: expect(fire.frames[i].get_faces()!=fire.frames[i-1].get_faces(),"Distinct authored flame shape")
		fire.show_frame(i)
		expect(fire.flame.mesh==fire.frames[i],"One MeshInstance swaps mesh, not five overlapping flames")
		expect(fire.glow.light_energy>1.2 and fire.glow.light_energy<1.5,"Restrained existing firelight")
	var previous:=10000
	for level in ["near","medium","far"]:
		var mesh:MeshInstance3D=fire.find_child("Campfire_"+level,true,false)
		var tris:int=mesh.mesh.get_faces().size()/3
		expect(tris<previous and tris<3000,"Decreasing static LOD budget"); previous=tris
		expect(mesh.mesh.get_surface_count()==3,"Three static surfaces")
		var bounds:AABB=mesh.transform*mesh.get_aabb()
		expect(bounds.position.x>=-1 and bounds.end.x<=1 and bounds.position.z>=-1 and bounds.end.z<=1,"Fits two-metre campfire footprint")
		for i in range(mesh.mesh.get_surface_count()):
			var mat:StandardMaterial3D=mesh.get_active_material(i)
			expect(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Static base remains opaque")
			if mat.albedo_texture!=null: expect(mat.albedo_texture.get_image().has_mipmaps(),"Shared texture keeps mipmaps")
	expect(fire.find_children("*","OmniLight3D",true,false).size()==1 and not fire.glow.shadow_enabled,"Only one existing non-shadowed light")
	expect(fire.glow.omni_range==Definitions.CAMPFIRE_RADIUS,"Original light radius retained")
	expect(fire.flame.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF,"No flame shadow casting")
	fire.phase=0; fire.show_frame(0)
	for i in range(1,11):
		fire.advance_animation(.12); expect(fire.frame_index==i%5,"Loop visits all five frames and wraps")
	fire.set_burning(false); var stopped:=fire.frame_index
	fire.advance_animation(12)
	expect(not fire.flame.visible and fire.frame_index==stopped and not fire.is_processing(),"Disabled fire stops light/flames/animation")
	fire.set_burning(true); fire.advance_animation(.12)
	expect(fire.flame.visible and fire.frame_index==(stopped+1)%5,"Re-enabled flame resumes")
	fire.phase=0; fire.advance_animation(6000.24)
	expect(fire.frame_index==2,"Large frame delta is bounded by modulo, no update backlog")
	fire.free(); other.free()
	var w:=WorldState.new(); w.needs_enabled=false
	var b:=w.place_building("campfire",Vector2i(10,10),0,true)
	expect(b!=null and b.worker_capacity()==0,"Worker-free campfire gameplay retained")
	var s:=SettlerData.new(); s.position=b.world_position()+Vector3(4.9,0,0)
	expect(w.is_warm(s),"Warms settler inside five metres")
	s.position=b.world_position()+Vector3(5.1,0,0); expect(not w.is_warm(s),"No warmth beyond five metres")
	s.position=b.world_position(); b.enabled=false; expect(not w.is_warm(s),"Disabled fire provides no warmth")
	print("CAMPFIRE_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
