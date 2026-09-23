extends SceneTree
## Validates candidate models that are not yet in the catalog against their spec (tools/candidates):
## port markers in all four rotations, LOD naming and budgets, opaque mipmapped materials, footprint
## and height bounds, and declared moving groups. Then the style rules a second time, on the imported
## model, so a hand-edited GLB cannot pass: every material is a style token allowed at the spec's
## tech_level, the required accents are there, each port has its PortFitting_<id>_<in|out|two> node and a
## band in its class colour, and the measured colour coverage sits inside the token ranges. Style
## failures count unless the family opted out with "style_enforcement": "report"; then they are warnings.
## A token name is not enough: an untextured material must carry its token's colour, roughness and metallic.
## Run by tools/asset-preview inside a project copy.
## Arguments after "--": --spec candidates.json (a JSON array of candidate entries with glb and factory)
const Contract=preload("res://scripts/asset_contract.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
const Tokens=preload("res://scripts/style_tokens.gd")
const FITTING_SUFFIX:={"in":"in","out":"out","two_way":"two","utility":"two"}
const FACTORIES:={"power":"res://scripts/power_factory.gd","retort":"res://scripts/retort_factory.gd","workshop":"res://scripts/workshop_factory.gd"}
const Pose=preload("res://scripts/module_pose_model.gd")
const Assembly=preload("res://scripts/module_assembly.gd")
const Switch=preload("res://scripts/module_switch_parts.gd")
var by_id:={}
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
## A style rule: fails a strict family, warns for the others.
func style(ok:bool,strict:bool,label:String) -> void:
	if strict: expect(ok,label)
	elif not ok: push_warning("STYLE "+label)
func arg(name:String) -> String:
	var args:=OS.get_cmdline_user_args()
	var index:=args.find("--"+name)
	return args[index+1] if index>=0 and index+1<args.size() else ""
func model_transform(node:Node3D,root:Node3D) -> Transform3D:
	var t:=node.transform; var parent:=node.get_parent()
	while parent!=null and parent!=root:
		if parent is Node3D: t=(parent as Node3D).transform*t
		parent=parent.get_parent()
	return t
func check_candidate(c:Dictionary) -> void:
	var id:=str(c.id)
	var scene:=load(str(c.glb)) as PackedScene
	expect(scene!=null,"Candidate model loads "+id)
	if scene==null: return
	var model:Node3D=scene.instantiate()
	load(FACTORIES[str(c.factory)]).configure(model,str(c.get("industry",c.get("category","metallurgy"))))
	var budget:Dictionary=c.budget
	var footprint:=Vector2i(int(c.footprint[0]),int(c.footprint[1]))
	var half:=Vector2(footprint)*Definitions.TILE_SIZE*.5
	var previous:=1<<30
	var used:={}
	var colours:={}
	var strict:=str(c.get("style_enforcement","strict"))=="strict"
	var loaded:Variant=JSON.parse_string(FileAccess.get_file_as_string(str(c.get("metrics","")))) if FileAccess.file_exists(str(c.get("metrics",""))) else null
	var metrics:Dictionary=loaded if loaded is Dictionary else {}
	for lod in ["near","medium","far"]:
		var meshes:=model.find_children("*_"+lod,"MeshInstance3D",true,false)
		expect(not meshes.is_empty(),"%s has %s meshes"%[id,lod])
		var triangles:=0; var surfaces:=0
		# Switch parts (optional pieces shown by state) count only as far as the fullest state shows them.
		var switch_names:=Switch.groups(c); var part_triangles:={}; var part_surfaces:={}
		for mesh in meshes:
			var part:=Switch.owner_group(mesh,switch_names)
			var mesh_triangles:int=mesh.mesh.get_faces().size()/3
			if part.is_empty(): triangles+=mesh_triangles
			else: part_triangles[part]=int(part_triangles.get(part,0))+mesh_triangles
			for i in range(mesh.mesh.get_surface_count()):
				var material:=mesh.get_active_material(i) as StandardMaterial3D
				var token:=Tokens.token_for(str(material.resource_name)) if material!=null else ""
				# The kit's one shared port-band surface rides on top of the builder's surface budget.
				if token!="Port_Band" or not c.get("acceptance",{}).get("exclude_port_band_surface",false):
					if part.is_empty(): surfaces+=1
					else: part_surfaces[part]=int(part_surfaces.get(part,0))+1
				if material!=null: used[str(material.resource_name)]=token
				if material!=null and not token.is_empty(): colours[str(material.resource_name)]=mesh.mesh.surface_get_material(i)
				# Only the kit's glass may be transparent; everything else stays opaque for sorting and shadows.
				var glass:=material!=null and str(material.resource_name).contains("Glass")
				expect(material!=null and (material.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED or glass),"%s opaque material on %s"%[id,mesh.name])
				if material!=null and material.albedo_texture!=null: expect(material.albedo_texture.get_image().has_mipmaps(),"%s mipmaps on %s"%[id,mesh.name])
			# Transformed vertices, including moving groups at their rest pose.
			var t:=model_transform(mesh,model)
			var inside:=true
			for point in mesh.mesh.get_faces():
				var p:Vector3=t*point
				var floor_y:=-.03
				for rule in c.get("below_ground",[]):
					if mesh.name.begins_with(str(rule[0])) and p.x>=float(rule[2][0]) and p.x<=float(rule[2][1]) and p.z>=float(rule[3][0]) and p.z<=float(rule[3][1]): floor_y=float(rule[1])
				if absf(p.x)>half.x+.03 or absf(p.z)>half.y+.03 or p.y<floor_y or p.y>float(c.height_max)+.03: inside=false; break
			expect(inside,"%s geometry inside footprint and height at %s (%s)"%[id,lod,mesh.name])
		if not switch_names.is_empty():
			triangles+=Switch.worst(c,part_triangles); surfaces+=Switch.worst(c,part_surfaces)
		# Both limits come from the explicit acceptance contract.
		# Families that are not strict yet keep their own collars under the kit's fittings; those ride on top.
		var fittings:=0 if strict else int(metrics.get(lod,{}).get("fitting_triangles",0))
		expect(triangles-fittings<=int(float(budget[lod])*float(c.get("acceptance",{}).get("triangle_multiplier",1.0))),"%s %s triangles %d within budget %d"%[id,lod,triangles-fittings,int(float(budget[lod])*float(c.get("acceptance",{}).get("triangle_multiplier",1.0)))])
		expect(surfaces<=int(budget.surfaces),"%s %s surfaces %d within budget %d"%[id,lod,surfaces,int(budget.surfaces)])
		expect(triangles<previous,"%s LOD triangles decrease at %s"%[id,lod])
		previous=triangles
	var markers:=model.find_children("Port_*","Node3D",true,false)
	var declared:=[]
	for port in Contract.ports(c): declared.append("Port_"+str(port.id))
	for marker in markers: expect(str(marker.name) in declared,"%s has no undeclared port marker %s"%[id,marker.name])
	for turn in range(4):
		model.rotation.y=-turn*PI*.5
		var size:=footprint if turn%2==0 else Vector2i(footprint.y,footprint.x)
		var centre:=Vector2(size)*Definitions.TILE_SIZE*.5
		for port in Contract.ports(c):
			var anchor=model.find_child("Port_"+str(port.id),true,false)
			expect(anchor!=null,"%s marker Port_%s exists"%[id,port.id])
			if anchor==null: continue
			var cell:=Modules.rotate(Vector2i(int(port.offset[0]),int(port.offset[1])),turn,footprint)
			var direction:=Modules.rotate(Modules.DIRECTIONS[str(port.direction)],turn)
			var expected_point:=Contract.rotate_position(Contract.position(port,c.footprint),turn)
			var expected:=Vector2(expected_point.x,expected_point.z)
			var actual:Vector3=model.transform*model_transform(anchor,model).origin
			expect(Vector2(actual.x,actual.z).distance_to(expected)<.002,"%s Port_%s on its edge tile in rotation %d"%[id,port.id,turn])
			expect(absf(actual.y-float(port.height))<.005,"%s Port_%s at height %.2f"%[id,port.id,float(port.height)])
	model.rotation=Vector3.ZERO
	check_style(c,model,used)
	check_colours(c,colours)
	for group in c.get("moving_groups",[]):
		var node=model.find_child(str(group),true,false)
		expect(node!=null and node.find_children("*_near","MeshInstance3D",true,false).size()>0,"%s moving group %s with near mesh"%[id,group])
	for group in Switch.groups(c):
		var node=model.find_child(str(group),true,false)
		for lod in ["near","medium","far"]:
			expect(node!=null and node.find_children("*_"+lod,"MeshInstance3D",true,false).size()>0,"%s switch part %s with %s mesh"%[id,group,lod])
	if not Switch.groups(c).is_empty():
		for state in [[],c.switch_parts.get("preview",[]),Switch.slots(c)]:
			Switch.apply(model,c,state)
			var shown:=Switch.visible(c,state); var visible_count:=0
			for group in Switch.groups(c):
				var node=model.find_child(str(group),true,false)
				if node!=null and node.visible: visible_count+=1
			expect(visible_count==shown.size(),"%s switch state %s shows exactly its %d parts"%[id,str(state),shown.size()])
	check_contract(c,model,metrics)
	model.free()
func check_contract(c:Dictionary,model:Node3D,metrics:Dictionary) -> void:
	var anchors:Array=c.get("sockets",[]).duplicate(true)
	for anchor in anchors: anchor.id="Socket_"+str(anchor.id)
	if c.get("mount") is Dictionary and not c.mount.is_empty():
		var mount:Dictionary=c.mount.duplicate(true); mount.id="Mount"; anchors.append(mount)
	for anchor in anchors:
		var node:Node3D=model.find_child(str(anchor.id),true,false)
		expect(node!=null,"Anchor exists: "+str(anchor.id))
		if node!=null: expect(model_transform(node,model).is_equal_approx(Contract.transform(anchor)),"Anchor transform: "+str(anchor.id))
	var host:Node3D=null; var host_spec:Dictionary={}
	if c.get("kind","") in ["attachment","slot_section"]:
		host_spec=by_id.get(str(c.get("preview_mount",{}).get("host","")),{})
		expect(not host_spec.is_empty(),"Mounted part needs a staged preview host: "+str(c.id))
		if not host_spec.is_empty(): host=load(str(host_spec.glb)).instantiate()
	var driver:=Pose.bind(model,c)
	var phases:Array=[0.0]
	if c.get("motion","")=="animated":
		expect(driver!=null and metrics.get("motion_check",{}).get("status")=="passed","Animated asset has a pose driver and passing Blender sweep: "+str(c.id))
		phases=metrics.get("motion_check",{}).get("phases",[])
		expect(phases.size()>=33,"Motion sweep sampled across the full cycle")
	for state in ["active","idle","blocked","disabled","construction"]:
		for phase in phases:
			if driver!=null: driver.sync(float(phase),state)
			if host!=null:
				var errors:=Assembly.validate(host,host_spec,model,c,str(c.preview_mount.socket))
				expect(errors.is_empty(),"Mounted clearance at %.3f %s: %s"%[float(phase),state,str(errors)])
			if driver==null: continue
			var inside:=true
			for mesh in model.find_children("*","MeshInstance3D",true,false):
				var t:=model_transform(mesh,model)
				for vertex in mesh.mesh.get_faces():
					var point:Vector3=t*vertex
					var floor_y:=-.03
					for rule in c.get("below_ground",[]):
						if (str(mesh.name).begins_with(str(rule[0])) or str(mesh.get_parent().name)==str(rule[0])) and point.x>=float(rule[2][0]) and point.x<=float(rule[2][1]) and point.z>=float(rule[3][0]) and point.z<=float(rule[3][1]): floor_y=float(rule[1])
					if absf(point.x)>float(c.footprint[0])+.03 or absf(point.z)>float(c.footprint[1])+.03 or point.y<floor_y or point.y>float(c.height_max)+.03: inside=false; break
				expect(inside,"Imported motion bounds at %.3f %s: %s"%[float(phase),state,str(c.id)])
	if host!=null: host.free()
func check_style(c:Dictionary,model:Node3D,used:Dictionary) -> void:
	var id:=str(c.id); var strict:=str(c.get("style_enforcement","strict"))=="strict"
	var level:=int(c.get("tech_level",0))
	# Materials against the technology-level row.
	var accents:={}
	var waived_materials:=[]
	for waiver in c.get("material_waivers",[]): waived_materials.append(str(waiver.material))
	for material_name in used:
		var token:=str(used[material_name])
		style(not token.is_empty(),strict,"%s material %s is a style token"%[id,material_name])
		if token.is_empty(): continue
		style(Tokens.allowed_at(token,level) or token in waived_materials,strict,"%s %s (%s) is allowed at TL%d"%[id,material_name,token,level])
		if not Tokens.accent_id(token).is_empty(): accents[Tokens.accent_id(token)]=true
	var waived:=[]
	for waiver in c.get("accent_waivers",[]): waived.append(str(waiver.accent))
	for accent in Tokens.tech_level(level).get("required_accents",[]):
		style(accents.has(accent) or accent in waived,strict,"%s carries the %s accent TL%d requires"%[id,accent,level])
	# Fittings: the node says the kind, the band near it says the class.
	for port in Contract.ports(c):
		var fitting:="PortFitting_%s_%s"%[port.id,FITTING_SUFFIX.get(str(port.kind),"two")]
		var node=model.find_child(fitting,true,false)
		style(node!=null,strict,"%s has the fitting node %s"%[id,fitting])
		for other in model.find_children("PortFitting_%s_*"%port.id,"Node3D",true,false):
			style(str(other.name)==fitting,strict,"%s fitting %s matches the port kind %s"%[id,other.name,port.kind])
		if node==null: continue
		var anchor=model.find_child("Port_"+str(port.id),true,false)
		if anchor!=null: style(model_transform(node,model).origin.distance_to(model_transform(anchor,model).origin)<.002,strict,"%s fitting %s sits on its port"%[id,fitting])
		style(band_near(model,model_transform(node,model).origin,Tokens.port_color(str(port.transport_class)).srgb_to_linear()),strict,"%s port %s has a band in the %s class colour"%[id,port.id,port.transport_class])
	# Colour coverage measured by review_render.py --coverage, against the token ranges.
	var metrics:Variant=JSON.parse_string(FileAccess.get_file_as_string(str(c.get("metrics","")))) if FileAccess.file_exists(str(c.get("metrics",""))) else null
	var summary:Dictionary=metrics.get("coverage",{}).get("summary",{}) if metrics is Dictionary else {}
	style(not summary.is_empty(),strict,"%s metrics carry a coverage measurement"%id)
	if summary.is_empty(): return
	var row:=Tokens.tech_level(level); var rules:=Tokens.section("coverage")
	var overrides:Dictionary=c.get("coverage_overrides",{})
	for key in ["paint","accent"]:
		var limits:Array=overrides.get(key+"_share",row.get(key+"_share",[0,1]))
		style(float(summary[key])>=float(limits[0])-1e-6 and float(summary[key])<=float(limits[1])+1e-6,strict,"%s %s share %.1f %% inside %.0f-%.0f %% for TL%d"%[id,key,float(summary[key])*100,float(limits[0])*100,float(limits[1])*100,level])
	var red_cap:=float(overrides.get("signal_red_max",rules.signal_red_max_pressure_vessel if c.get("pressure_vessel",false) else rules.signal_red_max))
	style(float(summary.signal_red)<=red_cap,strict,"%s signal red %.1f %% under its cap"%[id,float(summary.signal_red)*100])
	var visible:=false
	for port in Contract.ports(c): visible=visible or str(Tokens.port(str(port.transport_class)).get("fitting",""))!="none_inboard_box"
	# The minimum is for a 3x3 module with three visible ports and scales with both; review_render.py records the result.
	var band_min:=float(summary.get("port_band_min",rules.port_band_min_selected))
	if visible: style(float(summary.port_band)>=band_min,strict,"%s port bands %.2f %% reach the minimum %.2f %%"%[id,float(summary.port_band)*100,band_min*100])
	style(float(summary.unknown)<=0.0,strict,"%s has no pixels outside the token materials"%id)
## The imported material itself against its token, so a GLB edited by hand under a token's name cannot pass.
## Textured materials import white with their maps; their colour lives in the shared texture set.
func check_colours(c:Dictionary,colours:Dictionary) -> void:
	var strict:=str(c.get("style_enforcement","strict"))=="strict"
	for material_name in colours:
		var material:=colours[material_name] as StandardMaterial3D
		var token:=Tokens.token_for(material_name); var row:=Tokens.material(token)
		if material==null or material.albedo_texture!=null or token=="Port_Band": continue
		var found:=material.albedo_color.srgb_to_linear(); var wanted:Array=row.get("albedo",[1,1,1])
		var same:=absf(found.r-float(wanted[0]))<.01 and absf(found.g-float(wanted[1]))<.01 and absf(found.b-float(wanted[2]))<.01
		style(same,strict,"%s material %s carries the colour of %s (found %.3f %.3f %.3f)"%[c.id,material_name,token,found.r,found.g,found.b])
		style(absf(material.metallic-float(row.get("metallic",0)))<.01 and absf(material.roughness-float(row.get("roughness",1)))<.01,strict,"%s material %s has the roughness and metallic of %s"%[c.id,material_name,token])
## True when the near LOD has port-band vertices within a metre of `point` in `colour` (linear).
func band_near(model:Node3D,point:Vector3,colour:Color) -> bool:
	for mesh in model.find_children("*_near","MeshInstance3D",true,false):
		var t:=model_transform(mesh,model)
		for i in range(mesh.mesh.get_surface_count()):
			var material:Material=mesh.mesh.surface_get_material(i)
			if material==null or Tokens.token_for(str(material.resource_name))!="Port_Band": continue
			var arrays:Array=mesh.mesh.surface_get_arrays(i)
			var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			if arrays[Mesh.ARRAY_COLOR]==null: continue
			var colours:PackedColorArray=arrays[Mesh.ARRAY_COLOR]
			for v in range(vertices.size()):
				if (t*vertices[v]).distance_to(point)>1.0: continue
				var found:=colours[v]
				if absf(found.r-colour.r)<.03 and absf(found.g-colour.g)<.03 and absf(found.b-colour.b)<.03: return true
	return false
func _init() -> void:
	var path:=arg("spec")
	var parsed=JSON.parse_string(FileAccess.get_file_as_string(path)) if not path.is_empty() else null
	expect(parsed is Array and not parsed.is_empty(),"Candidate spec array loads from "+path)
	if parsed is Array:
		for candidate in parsed: by_id[str(candidate.id)]=candidate
		for candidate in parsed: check_candidate(candidate)
	print("CANDIDATE_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
