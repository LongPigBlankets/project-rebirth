extends SceneTree
## Check the imported meshes, including large models with normalized UVs.
const Works=preload("res://scripts/craft_works_view.gd")
const REPORT="res://docs/asset-workflow/reviews/industrial-cores/large/oil-bays/building-finishes.csv"
var failures:=0
var packed:=0

func check(ok:bool,reason:String) -> void:
	if not ok:
		failures+=1
		push_error(reason)

func _init() -> void:
	run.call_deferred()

func inspect(row:PackedStringArray) -> void:
	var path:="res://"+row[0]
	var scene:=ResourceLoader.load(path,"PackedScene",ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
	check(scene!=null,path)
	if scene==null: return
	var model:=scene.instantiate()
	var count:=0
	var metal:=false
	var families:={}
	var pairs:={}
	for part:MeshInstance3D in model.find_children("*","MeshInstance3D",true,false):
		if not Works._has_finish(part):
			var name:=String(part.name)
			check(name.begins_with("WindowPane") or name.begins_with("Goods_") or name.begins_with("HoistedPickup") or name.begins_with("FarmPlants_") or name.begins_with("FarmDistant_") or name=="FarmWindowglass",path+" missing finish on "+name)
			continue
		for i in part.mesh.get_surface_count():
			var arrays:=part.mesh.surface_get_arrays(i)
			var uv:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV]
			var colors:PackedColorArray=arrays[Mesh.ARRAY_COLOR]
			check(not uv.is_empty() and colors.size()==uv.size(),path+" incomplete channels")
			for j in range(0,uv.size(),maxi(1,uv.size()/1024)):
				var pair:=uv[j]
				check(pair.is_finite() and pair==pair.clamp(Vector2.ZERO,Vector2.ONE),path+" invalid finish")
				metal=metal or pair.x>.38
				pairs[Vector2i((pair*100).round())]=true
				families[roundi((1.-colors[j].a)*16.)]=true
			count+=1
	check(count==row[2].to_int(),path+" packed surfaces "+str(count)+" expected "+row[2])
	check(metal and pairs.size()>=2 and families.has(6),path+" missing differentiated steel response")
	packed+=count
	model.free()

# Check the actual materials after loading, including the factory overrides.
func concrete(path:String) -> void:
	var unit:Node3D=load("res://assets/"+path+".glb").instantiate()
	if path.contains("lance"):
		preload("res://scripts/power_factory.gd").configure(unit,"metallurgy")
	else:
		preload("res://scripts/workshop_factory.gd").configure(unit,"metallurgy")
	preload("res://scripts/shared_finish.gd").refine(unit,path.get_file())
	var found:=0
	for part:MeshInstance3D in unit.find_children("*","MeshInstance3D",true,false):
		for i in part.mesh.get_surface_count():
			if not part.mesh.surface_get_material(i).resource_name in ["Power_Concrete","Workshop_Concrete"]: continue
			found+=1
			var m:=part.get_active_material(i) as StandardMaterial3D
			check(m!=null and m.albedo_texture!=null and m.normal_enabled and m.normal_texture!=null and m.roughness_texture!=null and m.vertex_color_use_as_albedo,path+" missing concrete or vertex shading")
	check(found>0,path+" foundation")
	unit.free()

func run() -> void:
	for lance in ["injection_lance","electric_injection_lance"]: concrete("buildings/steelworks/"+lance)
	for runner in ["furnace_iron","chamber_iron","chamber_steel"]: concrete("buildings/steelworks/runners/"+runner+"_runner")
	for suffix in ["","_corner","_half","_splitter"]: concrete("conveyors/molten/molten_channel_g1"+suffix)
	concrete("conveyors/carbon/chamber_carbon_hopper")
	var finish:=Works._well_finish("Steel",false,true) as ShaderMaterial
	for family in preload("res://scripts/valley_finish.gd").MAPS:
		for channel in ["normal","color"]:
			check(finish.get_shader_parameter(family+"_"+channel) is Texture2D,family+" missing "+channel)
	check(finish.get_shader_parameter("timber_grain") is Texture2D,"timber")
	var file:=FileAccess.open(REPORT,FileAccess.READ)
	if file==null:
		push_error("Missing "+REPORT)
		quit(1)
		return
	file.get_csv_line()
	var models:=0
	while not file.eof_reached():
		var row:=file.get_csv_line()
		if row.size()<3: continue
		inspect(row)
		models+=1
		if models%8==0: await process_frame
	check(models==92,"Building coverage")
	print("Industrial finishes ",models," models, ",packed," surfaces, ",failures," failures")
	quit(int(failures>0))
