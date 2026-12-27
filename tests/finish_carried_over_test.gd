extends SceneTree
## What a model looks like in Blender has to be what it looks like in the game. For every surface of a module built with
## the salvage and advanced kits, the exported file is compared with the material the placed building really wears.
const Definitions=preload("res://scripts/data/definitions.gd")
const Power=preload("res://scripts/power_factory.gd")
const Finish=preload("res://scripts/shared_finish.gd")
const Building=preload("res://scripts/building_finish.gd")
const Routes=preload("res://scripts/module_routes.gd")
var checks:=0
var failures:=0
var told:={}
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		if not told.has(label): told[label]=true; push_error(label)
## The materials as the exported file has them, by name.
static func exported(path:String) -> Dictionary:
	var file:=FileAccess.open(path,FileAccess.READ); file.seek(12); var size:=file.get_32(); file.get_32()
	var json:Dictionary=JSON.parse_string(file.get_buffer(size).get_string_from_utf8()); var result:={}
	for m:Dictionary in json.get("materials",[]):
		var body:Dictionary=m.get("pbrMetallicRoughness",{}); var tint:Array=body.get("baseColorFactor",[1.,1.,1.,1.])
		result[m.name]={"color":Color(tint[0],tint[1],tint[2],tint[3]).linear_to_srgb(),"picture":body.has("baseColorTexture"),"metallic":float(body.get("metallicFactor",1.)),"roughness":float(body.get("roughnessFactor",1.)),
			"rough_map":body.has("metallicRoughnessTexture"),"normal":m.has("normalTexture"),"clear":m.get("alphaMode","")=="BLEND","glow":m.has("emissiveFactor")}
	return result
func check(kind:String) -> void:
	var path:=Routes.asset(kind); var files:=exported(path); var model:=Power.create(kind); Finish.refine(model,kind)
	for mesh:MeshInstance3D in model.find_children("*","MeshInstance3D",true,false):
		if mesh.mesh==null: continue
		for i in mesh.mesh.get_surface_count():
			var source:=mesh.mesh.surface_get_material(i) as StandardMaterial3D
			if source==null or not files.has(source.resource_name) or not (Building.finished_in_blender(source.resource_name) or source.resource_name.contains("FineConcrete")): continue
			if mesh.get_active_material(i) is ShaderMaterial: continue # The gauge of a tank, which tank_finish.gd made.
			var file:Dictionary=files[source.resource_name]; var worn:=mesh.get_active_material(i) as StandardMaterial3D; var name:="%s %s: "%[kind,source.resource_name]
			var arrays:=mesh.mesh.surface_get_arrays(i) if told.get(mesh.mesh,0)==0 else []
			expect(worn!=null,name+"has a material")
			if worn==null: continue
			expect((worn.albedo_texture!=null)==file.picture and worn.albedo_texture==source.albedo_texture,name+"keeps its colour picture")
			expect(worn.albedo_color.is_equal_approx(source.albedo_color) and (file.picture or absf(worn.albedo_color.r-file.color.r)<.02),name+"keeps its colour, %s in the file, %s in the game"%[file.color.to_html(),worn.albedo_color.to_html()])
			expect(absf(worn.metallic-file.metallic)<.01,name+"is as metallic, %.2f in the file, %.2f in the game"%[file.metallic,worn.metallic])
			expect(absf(worn.roughness-file.roughness)<.01,name+"is as rough, %.2f in the file, %.2f in the game"%[file.roughness,worn.roughness])
			expect((worn.roughness_texture!=null)==file.rough_map,name+"keeps its roughness picture")
			expect((worn.normal_texture!=null and worn.normal_enabled)==file.normal,name+"keeps its relief")
			expect((worn.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED)==file.clear,name+"is as clear")
			# Every concrete slab in the game takes the same weathering, so that neighbours match.
			if not source.resource_name.contains("Concrete"): expect(not worn.detail_enabled,name+"gets no dirt that Blender does not show")
			expect(absf(worn.metallic_specular-.5)<.01,name+"reflects as much, %.2f"%worn.metallic_specular)
			if not arrays.is_empty():
				expect(arrays[Mesh.ARRAY_COLOR]!=null and worn.vertex_color_use_as_albedo and not worn.vertex_color_is_srgb,name+"shows its painted colours")
				if file.picture: expect(arrays[Mesh.ARRAY_TEX_UV]!=null,name+"knows where its picture goes")
	closeness(kind,model)
	model.free()
## Somebody who stands just outside a module's bounds sees its best version, however large it is.
func closeness(kind:String,model:Node3D) -> void:
	var span:=AABB(); var first:=true; var ends:=INF
	for mesh:MeshInstance3D in model.find_children("*_near","MeshInstance3D",true,false):
		var at:=mesh.transform; var up:=mesh.get_parent()
		while up!=model and up is Node3D: at=(up as Node3D).transform*at; up=up.get_parent()
		var box:=at*mesh.get_aabb(); span=box if first else span.merge(box); first=false
		if mesh.visibility_range_end>0.: ends=minf(ends,mesh.visibility_range_end)
	if not first: expect(ends>span.size.length()*.5+10.,"%s shows its best version from close by: up to %.0f m from its middle, and it reaches %.0f m"%[kind,ends,span.size.length()*.5])
func _init() -> void:
	var seen:=0
	for kind in Definitions.BUILDING_TYPES:
		var path:=Routes.asset(kind)
		if path.is_empty() or not ResourceLoader.exists(path) or not Power.supports(kind): continue
		if exported(path).keys().any(func(n:String): return Building.finished_in_blender(n)): check(kind); seen+=1
	expect(seen>20,"%d modules were compared"%seen)
	print("FINISH_CARRIED_OVER_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
