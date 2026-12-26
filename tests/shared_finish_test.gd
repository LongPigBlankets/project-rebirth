extends SceneTree
## scripts/shared_finish.gd on the models it names: brick at a believable size, wear where the maps are blank,
## industry paint where the tables promise it, and the factories' own materials left as they were.
const Shared:=preload("res://scripts/shared_finish.gd")
const Finish:=preload("res://scripts/building_finish.gd")
const Tokens:=preload("res://scripts/style_tokens.gd")
const Buildings:=preload("res://scripts/data/building_data.gd")
const Industrial:=preload("res://scripts/industrial_view.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	create_timer(110).timeout.connect(func(): push_error("Timed out"); quit(1))
	run.call_deferred()

func plain(name:String,colour:=Color.WHITE) -> StandardMaterial3D:
	var m:=StandardMaterial3D.new(); m.resource_name=name; m.albedo_color=colour; return m

func model(kind:String) -> Node3D:
	var visual:=Node3D.new(); root.add_child(visual)
	var b:=Buildings.new(); b.id=1; b.kind=kind
	match kind:
		"boiler": visual.add_child(preload("res://scripts/boiler_factory.gd").create())
		"furnace","coking_furnace": visual.add_child(load("res://scripts/steel_factory.gd" if kind=="furnace" else "res://scripts/power_factory.gd").create(kind))
		"workshop","advanced_workshop": visual.add_child(preload("res://scripts/workshop_factory.gd").create(kind))
		_: Industrial.build(null,visual,b)
	return visual

func surfaces(visual:Node3D) -> Array:
	var found:=[]
	for mesh:MeshInstance3D in visual.find_children("*","MeshInstance3D",true,false):
		if mesh.mesh==null: continue
		for i in mesh.mesh.get_surface_count():
			var m:=mesh.get_active_material(i) as StandardMaterial3D
			if m!=null: found.append([m,str(mesh.name)])
	return found

## Material names of every surface that shows, node by node.
func named(visual:Node3D,kind:String) -> Array:
	Shared.refine(visual,kind)
	var found:=[]
	for mesh:MeshInstance3D in visual.find_children("*","MeshInstance3D",true,false):
		if mesh.mesh==null: continue
		for i in mesh.mesh.get_surface_count():
			var m:=mesh.get_active_material(i)
			if m!=null: found.append([m.resource_name,m,str(mesh.name),mesh])
	return found
func triangles(visual:Node3D) -> int:
	var count:=0
	for mesh:MeshInstance3D in visual.find_children("*","MeshInstance3D",true,false):
		if mesh.mesh==null or mesh.name=="FinishFittings": continue
		for i in mesh.mesh.get_surface_count():
			var arrays:=mesh.mesh.surface_get_arrays(i)
			var index=arrays[Mesh.ARRAY_INDEX]
			count+=(index.size() if index!=null and not index.is_empty() else arrays[Mesh.ARRAY_VERTEX].size())/3
	return count

## The single faults: every table entry finds its part, carving loses no triangle, and the owner's rulings hold.
func faults() -> void:
	for kind:String in Shared.RECOATED.keys()+Shared.CARVED.keys()+Shared.FITTED.keys()+Shared.DULLED.keys()+Shared.GRAINED.keys():
		expect(Definitions.BUILDINGS.has(kind),"%s is a building"%kind)
	for table:Dictionary in [Shared.RECOATED,Shared.CARVED,Shared.DULLED]:
		for kind:String in table:
			var visual:=model(kind)
			var parts:=surfaces(visual).map(func(row): return [Shared.part(row[0].resource_name),row[0].resource_name,row[1]])
			if kind in ["pump","bridge"]: visual.free(); continue
			for key:String in table[kind]:
				var id:=key.get_slice("/",key.get_slice_count("/")-1)
				var node:=key.get_slice("/",0) if key.contains("/") else ""
				expect(parts.any(func(row): return id in [row[0],row[1]] and row[2].begins_with(node)),"%s has a %s part"%[kind,key])
			visual.free()
	for kind:String in Shared.RECOATED:
		for key:String in Shared.RECOATED[kind]: expect(Shared.COATS.has(Shared.RECOATED[kind][key]),"%s names a real coat"%kind)
	for kind:String in Shared.CARVED:
		var visual:=model(kind)
		var before:=triangles(visual)
		var after:=named(visual,kind)
		expect(kind in Shared.NO_FAR_VERSION or triangles(visual)==before,"%s keeps every triangle"%kind)
		for id:String in Shared.CARVED[kind]:
			expect(after.any(func(row): return row[0]=="Carved_"+str(Shared.CARVED[kind][id][0])),"%s: %s has a carved part"%[kind,id])
		visual.free()
	for kind:String in Shared.FITTED:
		var visual:=model(kind)
		named(visual,kind)
		expect(visual.find_children("FinishFittings","MeshInstance3D",true,false).size()==1,"%s takes its fittings once"%kind)
		visual.free()
	for kind:String in ["contactor_g3","contactor_g4"]:
		var visual:=model(kind)
		var rows:=named(visual,kind).filter(func(row): return row[0].contains("SafetyYellow"))
		expect(rows.all(func(row): return not row[2].begins_with("Access") or row[1].albedo_color.s<.2),"%s: access rails are plain steel"%kind)
		if kind=="contactor_g3": expect(rows.any(func(row): return row[2].begins_with("PumpSkid") and row[1].albedo_color.s>.8),"contactor_g3 keeps the pump skid's yellow")
		visual.free()
	var compressor:=model("compressor_g3")
	var rows:=named(compressor,"compressor_g3")
	expect(rows.any(func(row): return row[0]=="Carved_paint" and row[1].albedo_color.is_equal_approx(Tokens.kind_paint("compressor_g3","chemistry"))),"compressor_g3: the tall receiver is compressor blue")
	expect(rows.any(func(row): return row[0].contains("SignalRed")),"compressor_g3: the stop button stays red")
	compressor.free()
	expect(Tokens.section("industries").chemistry.exceptions.keys()==["contactor_g4","compressor_g3"],"the two colour exceptions are written down")
	var press:=model("drawing_extrusion_g3")
	var parts:=named(press,"drawing_extrusion_g3")
	var far:=parts.filter(func(row): return row[2]=="Static_far")
	expect(not far.is_empty() and far[0][3].mesh==press.find_child("Static_medium",true,false).mesh,"drawing_extrusion_g3 keeps its guards at a distance")
	press.free()

func run() -> void:
	var steel:=plain("Power_SatinSteel",Color(.5,.5,.5))
	var worn:=Shared.finished(steel,"no_such_kind","Static")
	expect(worn!=steel and worn.detail_enabled and worn.uv2_triplanar,"plain steel takes the wear layer in a copy")
	expect(not steel.detail_enabled and is_equal_approx(steel.roughness,1.),"the factory's own steel is untouched")
	expect(Shared.finished(steel.duplicate(),"no_such_kind","Other")==worn,"equal surfaces share one material")
	expect(Shared.finished(plain("Power_Oiled"),"pump_g2","Static").albedo_color.get_luminance()>.25,"oiled iron is not black")
	expect(Shared.finished(plain("Workshop_Monitor_Glass"),"modern_workshop","Static").transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED,"windows can be seen through")
	var brick:=Shared.finished(plain("Workshop_Brick"),"machine_works","Static")
	expect(brick.albedo_texture!=null and brick.uv1_scale.x>3.,"untextured brick gets the brick picture at the right size")
	expect(Tokens.kind_color("gas_reactor_g2","chemistry").is_equal_approx(Color.html("983124")),"a family takes its accent at every grade")
	expect(Tokens.kind_color("boiler_g2","power").is_equal_approx(Tokens.paint_color("power")),"other industries keep one paint")
	for family:String in Tokens.section("industries").chemistry.family_accents:
		expect(Tokens.section("industries").chemistry.accents.has(Tokens.section("industries").chemistry.family_accents[family]),"%s names a real accent"%family)
		expect(Definitions.BUILDINGS.keys().any(func(id): return id==family or id.begins_with(family+"_g")),"%s is a family"%family)
	var green:=plain("Power_Blue",Tokens.paint("chemistry")); green.albedo_texture=load("res://assets/buildings/steelworks/chamber/process_chamber_industrial_Pilot_Chamber_BlueShell_color.png")
	expect(Shared.finished(green,"gas_reactor_g2","Static").albedo_color.is_equal_approx(Tokens.kind_paint("gas_reactor_g2","chemistry")),"a factory-painted shell takes the family's accent")
	for kind:String in Shared.DARKENED:
		expect(int(Definitions.BUILDINGS[kind].tech_level)<=3 if Definitions.BUILDINGS[kind].has("tech_level") else true,"%s is below Tech Level 4"%kind)
		var names:=surfaces(model(kind)).map(func(row): return Shared.part(row[0].resource_name))
		for id:String in Shared.DARKENED[kind]:
			expect(Shared.COATS.has(Shared.DARKENED[kind][id]),"%s names a real coat"%kind)
			expect(id in names,"%s has a %s part"%[kind,id])
	expect(Shared.finished(plain("Workshop_SheetGrey"),"modern_workshop","Static").albedo_color.is_equal_approx(Color.html(Shared.COATS.grey[0])),"a pale panel takes its darker coat")
	expect(Shared.finished(plain("Conveyor_Rubber"),"flat_conveyor_g2_single","Static").detail_enabled,"belts have a surface")
	faults()
	var kinds:={}
	for list in [Shared.BRICK_KINDS,Shared.BRICK_HALF_KINDS,Shared.BRICK_MIXED_KINDS,Shared.PAINTED.keys(),Shared.PAINT_KEPT.keys()]:
		for kind in list: kinds[kind]=true
	for kind:String in kinds:
		expect(Definitions.BUILDINGS.has(kind),"%s is a building"%kind)
		var visual:=model(kind)
		var before:=surfaces(visual)
		expect(not before.is_empty(),"%s has a model"%kind)
		var colours:=before.map(func(row): return [row[0].albedo_color,row[0].uv1_scale,row[0].detail_enabled])
		Shared.refine(visual,kind)
		expect(colours==before.map(func(row): return [row[0].albedo_color,row[0].uv1_scale,row[0].detail_enabled]),"%s: source materials are untouched"%kind)
		var after:=surfaces(visual)
		var tint:=Tokens.kind_paint(kind,Finish.industry(kind))
		if Shared.PAINTED.has(kind):
			for id in Shared.PAINTED[kind]:
				expect(after.any(func(row): return Shared.part(row[0].resource_name)==id and row[0].albedo_color.is_equal_approx(tint)),"%s: %s is painted for its industry"%[kind,id])
		if Shared.PAINT_KEPT.has(kind):
			var left:=after.filter(func(row): return row[0].resource_name.contains("Blue") and row[0].albedo_color.is_equal_approx(tint))
			expect(left.is_empty()==Shared.PAINT_KEPT[kind].is_empty(),"%s keeps paint only where it should"%kind)
		if kind in Shared.BRICK_KINDS or kind in Shared.BRICK_HALF_KINDS or kind in Shared.BRICK_MIXED_KINDS:
			var bricks:=after.filter(func(row): return row[0].resource_name.contains("Brick"))
			expect(not bricks.is_empty(),"%s has brick to resize"%kind)
			expect(bricks.all(func(row): return row[0].uv1_triplanar or row[0].uv1_scale.x>1.5),"%s: brick is resized"%kind)
		visual.free()
	print("SHARED_FINISH_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
