extends SceneTree
const V=preload("res://scripts/pipes/pipe_visual.gd")
const Underground=preload("res://scripts/pipes/underground_pipe.gd")
var clay_grade:=false
var checks:=0
var failures:=0
func expect(value:bool,message:String) -> void:
	checks+=1
	if not value:failures+=1;push_error(message)
func _init() -> void:run.call_deferred()
func run() -> void:
	var c:=V.contract()
	var goods:Array=JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/goods.json"))
	var count:=0
	expect(is_equal_approx(c.band_width_m,.18*1.5),"Liquid identifier grows exactly 50 percent")
	expect(is_equal_approx(c.gas_band_width_m,.06*1.5),"Gas stripes grow exactly 50 percent")
	expect(is_equal_approx(c.gas_band_gap_m,.06*1.5),"Gas identifier spacing scales 50 percent")
	for good in goods:
		if good.get("transport_class","") in ["liquid","gas","steam","air","hot_water"] or good.get("category","")=="volume":
			count+=1;expect(c.indicators.has(good.id),"Missing indicator "+good.id)
	expect(count==c.indicators.size(),"No stale or invented fluid indicators")
	expect(c.elevated_centerlines_m==[1.0,2.0,3.0,4.0,5.0],"Five supported elevation tiers")
	var data:=V.contract();data.indicators.clear();expect(not V.contract().indicators.is_empty(),"Caller cannot mutate shared contract")
	var build:="build-v15"
	var asset_dir:="res://assets/pipes/reviewed"
	for arg in OS.get_cmdline_user_args():
		if arg=="--clay":clay_grade=true
		if arg.begins_with("--build="):
			build=arg.trim_prefix("--build=")
			asset_dir="res://../review/water-system/pipes-g1/"+build
		if arg.begins_with("--asset-dir="):asset_dir=arg.trim_prefix("--asset-dir=")
	var path:=ProjectSettings.globalize_path(asset_dir+"/straight_200.glb")
	var first:=V.load_candidate(path);var second:=V.load_candidate(path)
	expect(first!=null and second!=null,"Both GLB instances loaded")
	if first==null or second==null:quit(1);return
	root.add_child(first);root.add_child(second)
	for good in c.indicators:
		expect(V.set_contents(first,good),"Apply "+good)
		var mat:=V.contents_material(good)
		expect(mat.get_shader_parameter("paired")== (c.indicators[good].phase=="gas"),"Correct band pattern "+good)
		expect(mat.get_shader_parameter("contents_color")==Color(c.indicators[good].color),"Correct colour "+good)
	V.set_contents(first,"water");V.set_contents(second,"oxygen")
	expect(first.get_meta("contents_id")=="water" and second.get_meta("contents_id")=="oxygen","Independent contents per instance")
	expect(not V.set_contents(first,"not_a_good"),"Unknown contents rejected")
	expect(first.get_meta("contents_id")=="water","Rejected update leaves previous contents")
	for lod in ["near","medium","far"]:
		V.set_lod(first,lod)
		var visible:=0;var band_overrides:=0
		for mesh in first.find_children("*","MeshInstance3D",true,false):
			if mesh.visible:visible+=1;expect(str(mesh.name).ends_with("_"+lod),"Requested LOD visible")
			for surface in mesh.mesh.get_surface_count():
				if mesh.get_surface_override_material(surface)==(V.cloth_material("water") if clay_grade else V.material_for(mesh,"water")):band_overrides+=1
		expect(visible==1,"Exactly one LOD visible")
		expect(band_overrides==3,"Contents update reaches all three LODs")
	first.free();second.free()
	# A junction patch must span both sides of the gas-band gap; otherwise a
	# straight looks correct but switching the same gas into a tee gives one band.
	for kind in ["tee","cross"]:
		var junction:=V.load_candidate(ProjectSettings.globalize_path(asset_dir+"/"+kind+".glb"))
		expect(junction!=null,"Load "+kind)
		if junction==null:continue
		expect(V.set_contents(junction,"oxygen"),"Gas identifier on "+kind)
		for mesh in junction.find_children("*","MeshInstance3D",true,false):
			for surface in mesh.mesh.get_surface_count():
				var mat:Material=mesh.mesh.surface_get_material(surface)
				if mat.resource_name=="Pipe_HempString":
					expect(mesh.get_surface_override_material(surface)==null,"String keeps neutral colour when contents change")
				if mat.resource_name=="Pipe_ContentsCloth" and clay_grade:
					expect(mesh.get_surface_override_material(surface)==V.cloth_material("oxygen"),"Junction cloth accepts gas identity")
					continue
				if mat.resource_name!="Pipe_Contents":continue
				var uv:PackedVector2Array=mesh.mesh.surface_get_arrays(surface)[Mesh.ARRAY_TEX_UV]
				var lo:=INF;var hi:=-INF
				for point in uv:lo=minf(lo,point.y);hi=maxf(hi,point.y)
				# glTF flips V, so Blender [-.135,.135] arrives as [.865,1.135].
				var center:=roundf((lo+hi)*.5)
				expect(lo<center-.08 and hi>center+.08,"Paired-band UV span on "+kind)
		junction.free()
	var clay:=V.load_candidate(ProjectSettings.globalize_path(asset_dir+"/grade_g1_clay_lead.glb"))
	expect(clay!=null,"Lead-lined clay sample loads")
	if clay!=null:
		expect(V.set_contents(clay,"water"),"Cloth accepts contents identity")
		var cloth_surfaces:=0
		for mesh in clay.find_children("*","MeshInstance3D",true,false):
			for surface in mesh.mesh.get_surface_count():
				var base:Material=mesh.mesh.surface_get_material(surface)
				var override:Material=mesh.get_surface_override_material(surface)
				if base.resource_name=="Pipe_ContentsCloth":
					cloth_surfaces+=1;expect(override==V.cloth_material("water"),"Cloth uses woven contents material")
				else:expect(override==null,"Contents change preserves clay and lead")
		expect(cloth_surfaces==3,"Cloth is present in all three LODs")
		clay.free()
	for good in ["water","oxygen"]:
		for length in [.03,2.0]:
			var underground:=Underground.create([Vector3(0,-1,0),Vector3(length,-1,0)],good)
			expect(underground!=null,"Underground route supports "+good)
			var pipe:MeshInstance3D=underground.get_node("SimpleTube")
			for surface in pipe.mesh.get_surface_count():
				var m:StandardMaterial3D=pipe.get_surface_override_material(surface)
				var grey:bool=pipe.mesh.surface_get_name(surface)=="grey"
				expect(m.emission_enabled==grey,"Only grey underground surfaces emit light")
				if not grey:expect(m.albedo_color==Color(c.indicators[good].color).srgb_to_linear(),"Underground contents colour preserved")
			if length>1:
				var tips:=0
				for surface in pipe.mesh.get_surface_count():
					if pipe.mesh.surface_get_name(surface)!="contents":continue
					var arrays:=pipe.mesh.surface_get_arrays(surface)
					var positions:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
					var normals:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
					var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
					for i in range(0,indices.size(),3):
						var a:Vector3=positions[indices[i]];var b:Vector3=positions[indices[i+1]];var third:Vector3=positions[indices[i+2]]
						if Vector2(a.y+1,a.z).length()<.0905:continue
						tips+=1
						expect((b-a).cross(third-a).dot(normals[indices[i]])<.000001,"Underground point faces outward")
					expect(tips>0,"Underground contents include visible direction points")
			var halo:MeshInstance3D=underground.get_node("GreyHalo")
			for surface in halo.mesh.get_surface_count():
				expect(halo.mesh.surface_get_name(surface)=="grey","No halo surface over contents bands")
			var b:=pipe.get_aabb();expect(b.end.y<0,"Buried route retains negative depth")
			underground.free()
	expect(Underground.create([Vector3.ZERO,Vector3.ZERO],"water")==null,"Zero length underground route rejected")
	expect(Underground.create([Vector3.ZERO,Vector3.RIGHT],"unknown")==null,"Unknown underground contents rejected")
	print("PIPE_VISUAL_TEST: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
