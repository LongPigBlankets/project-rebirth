extends SceneTree
## Validates candidate models that are not yet in the catalog against their spec (tools/candidates):
## port markers in all four rotations, LOD naming and budgets, opaque mipmapped materials, footprint
## and height bounds, and declared moving groups. Run by tools/asset-preview inside a project copy.
## Arguments after "--": --spec candidates.json (a JSON array of candidate entries with glb and factory)
const Modules=preload("res://scripts/industrial_modules.gd")
const FACTORIES:={"power":"res://scripts/power_factory.gd","retort":"res://scripts/retort_factory.gd","workshop":"res://scripts/workshop_factory.gd"}
const TRIANGLE_ALLOWANCE:=1.2
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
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
	for lod in ["near","medium","far"]:
		var meshes:=model.find_children("*_"+lod,"MeshInstance3D",true,false)
		expect(not meshes.is_empty(),"%s has %s meshes"%[id,lod])
		var triangles:=0; var surfaces:=0
		for mesh in meshes:
			triangles+=mesh.mesh.get_faces().size()/3
			surfaces+=mesh.mesh.get_surface_count()
			for i in range(mesh.mesh.get_surface_count()):
				var material:=mesh.get_active_material(i) as StandardMaterial3D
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
		# Triangle budgets may run up to 20 % over (textures are baked later); surface limits are strict.
		expect(triangles<=int(float(budget[lod])*TRIANGLE_ALLOWANCE),"%s %s triangles %d within budget %d"%[id,lod,triangles,int(float(budget[lod])*TRIANGLE_ALLOWANCE)])
		expect(surfaces<=int(budget.surfaces),"%s %s surfaces %d within budget %d"%[id,lod,surfaces,int(budget.surfaces)])
		expect(triangles<previous,"%s LOD triangles decrease at %s"%[id,lod])
		previous=triangles
	var markers:=model.find_children("Port_*","Node3D",true,false)
	var declared:=[]
	for port in c.ports: declared.append("Port_"+str(port.id))
	for marker in markers: expect(str(marker.name) in declared,"%s has no undeclared port marker %s"%[id,marker.name])
	for turn in range(4):
		model.rotation.y=-turn*PI*.5
		var size:=footprint if turn%2==0 else Vector2i(footprint.y,footprint.x)
		var centre:=Vector2(size)*Definitions.TILE_SIZE*.5
		for port in c.ports:
			var anchor=model.find_child("Port_"+str(port.id),true,false)
			expect(anchor!=null,"%s marker Port_%s exists"%[id,port.id])
			if anchor==null: continue
			var cell:=Modules.rotate(Vector2i(int(port.offset[0]),int(port.offset[1])),turn,footprint)
			var direction:=Modules.rotate(Modules.DIRECTIONS[str(port.direction)],turn)
			var expected:=(Vector2(cell)+Vector2(.5,.5))*Definitions.TILE_SIZE-centre+Vector2(direction)
			var actual:Vector3=model.transform*model_transform(anchor,model).origin
			expect(Vector2(actual.x,actual.z).distance_to(expected)<.002,"%s Port_%s on its edge tile in rotation %d"%[id,port.id,turn])
			expect(absf(actual.y-float(port.height))<.005,"%s Port_%s at height %.2f"%[id,port.id,float(port.height)])
	model.rotation=Vector3.ZERO
	for group in c.get("moving_groups",[]):
		var node=model.find_child(str(group),true,false)
		expect(node!=null and node.find_children("*_near","MeshInstance3D",true,false).size()>0,"%s moving group %s with near mesh"%[id,group])
	model.free()
func _init() -> void:
	var path:=arg("spec")
	var parsed=JSON.parse_string(FileAccess.get_file_as_string(path)) if not path.is_empty() else null
	expect(parsed is Array and not parsed.is_empty(),"Candidate spec array loads from "+path)
	if parsed is Array:
		for candidate in parsed: check_candidate(candidate)
	print("CANDIDATE_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
