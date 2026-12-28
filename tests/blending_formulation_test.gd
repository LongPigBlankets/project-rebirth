extends SceneTree
## Exercise the installed scene through the normal workshop clock.
const View=preload("res://scripts/craft_works_view.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Bays=preload("res://scripts/manufacturing_bays.gd")
const KEY=Definitions.BLENDING_FORMULATION
var failures:=0

func check(ok:bool,label:String) -> void:
	if not ok:
		failures+=1
		push_error(label)

func check_finish(host:Node3D,part_name:String,family:int) -> void:
	var part:=host.find_child(part_name,true,false) as MeshInstance3D
	if not part or not part.mesh or not View._has_finish(part):
		check(false,"Missing packed finish on "+part_name)
		return
	var shader:=part.material_override as ShaderMaterial
	check(shader!=null and shader.get_shader_parameter("packed_finish")==true,"Industrial shader on "+part_name)
	var colors:PackedColorArray=part.mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]
	for color in colors:
		if roundi((1.-color.a)*16.)==family: return
	check(false,"Missing surface family %d on %s"%[family,part_name])

func _init() -> void:
	run.call_deferred()

func run() -> void:
	check(KEY in Bays.options("chemical_plant_g1") and KEY in Bays.options("chemical_plant_g2"),"Installed for both plant grades")
	check(Definitions.BUILDING_TYPES[KEY].tech_level==4 and not Definitions.BUILDING_TYPES[KEY].placeable,"TL4 host-only attachment")
	var host:=Node3D.new()
	root.add_child(host)
	var b:=BuildingData.new()
	b.kind=KEY
	View.build(host,b)
	var drum:Node3D=host.find_child("Mixingdrum",true,false)
	var motor:Node3D=host.find_child("Drumpinion",true,false)
	var hood:Node3D=host.find_child("Hoodinlet",true,false)
	var port:Node3D=host.find_child("Port_service_0",true,false)
	var pan:Node3D=host.find_child("Panshell",true,false)
	var scraper:Node3D=host.find_child("Panscraperbridge",true,false)
	if not drum or not motor or not hood or not port or not pan or not scraper:
		push_error("Incomplete animated GLB")
		host.free()
		quit(1)
		return
	check_finish(host,"Loadinghallstandingseamsandroofdrainage",4)
	for label in ["Mixingdrum","Feedsilo1","Panshell","Premixpump0","Premixpump1","Liquidmixer2"]:
		check_finish(host,label,7)
	check_finish(host,"Feedsilo1",5)
	check_finish(host,"Liquidmixer2",6)
	var home:=drum.transform
	var initial_pan:=pan.transform
	var fixed_scraper:=scraper.transform
	var pinion:=motor.transform
	var fixed:=hood.transform
	var joint:=port.transform
	var wheels:=host.find_children("Trunnion*","MeshInstance3D",true,false)
	check(wheels.size()==4,"All trunnion drive meshes present")
	for i in 5:
		var inlet:Node3D=host.find_child("Port_service_"+str(i),true,false)
		check(inlet.position.distance_to(Vector3(20,1.52,(2-i)*1.057))<.0001,"Exported coupling "+str(i))
	View.sync(host,b,2.)
	check(home.is_equal_approx(drum.transform) and initial_pan.is_equal_approx(pan.transform),"Idle shaft and pan")
	b.operation_working=true
	View.sync(host,b,2.5)
	check(drum.transform.is_equal_approx(home*Transform3D(Basis(Vector3.RIGHT,PI*.5),Vector3.ZERO)),"Quarter turn about the inclined plot axis")
	check(motor.transform.is_equal_approx(pinion*Transform3D(Basis(Vector3.RIGHT,PI),Vector3.ZERO)),"6:1 pinion")
	for wheel in wheels: check(wheel.basis.is_equal_approx(home.basis*Basis(Vector3.RIGHT,-PI*.5)),"5:1 roller")
	check(pan.transform.is_equal_approx(initial_pan*Transform3D(Basis(Vector3.UP,PI),Vector3.ZERO)),"Half turn about the pan normal")
	check(fixed_scraper.is_equal_approx(scraper.transform),"Scraper stays fixed over the turning pan")
	var moving_pan:=pan.transform
	var moving:=drum.transform
	for flag in ["operation_working","enabled","condition","hp","mode","under_construction"]:
		var original=b.get(flag)
		b.set(flag,{"operation_working":false,"enabled":false,"condition":0.,"hp":0.,"mode":"off","under_construction":true}[flag])
		View.sync(host,b,1.6)
		check(moving.is_equal_approx(drum.transform) and moving_pan.is_equal_approx(pan.transform),"Hold phase "+flag)
		b.set(flag,original)
	for step in range(6,21):
		View.sync(host,b,.5)
		var angle:=TAU*step/20.
		check(drum.transform.is_equal_approx(home*Transform3D(Basis(Vector3.RIGHT,angle),Vector3.ZERO)),"Drum phase %d"%step)
		check(pan.transform.is_equal_approx(initial_pan*Transform3D(Basis(Vector3.UP,2.*angle),Vector3.ZERO)),"Pan phase %d"%step)
	check(home.is_equal_approx(drum.transform),"Resume and wrap after ten working seconds")
	check(initial_pan.is_equal_approx(pan.transform) and fixed_scraper.is_equal_approx(scraper.transform),"Pan wrap and fixed scraper")
	check(fixed.is_equal_approx(hood.transform) and joint.is_equal_approx(port.transform),"Feed hood and flanges stay fixed")
	check(host.find_child("WindowPane",true,false).material_override==View.glass,"Exported hall glazing")
	host.free()
	for kind in Definitions.CHEMICAL_PLANTS:
		var core:=BuildingData.new()
		core.kind=kind
		core.tile=Vector2i(84,120)
		var plant:=Node3D.new()
		View.build(plant,core)
		for bay in Bays.Bays.BAYS:
			var unit:=Node3D.new()
			b.stats.bay=bay
			View.build(unit,b)
			var station:Node3D=plant.find_child("Station_"+("west" if bay[0]=="W" else "east")+("_north" if bay[1]=="N" else "_south"),true,false)
			for turn in 4:
				core.quarter_turns=turn
				var layout:=Bays.layout(core,bay)
				b.tile=layout.tile
				b.quarter_turns=layout.rotation
				for j in 5:
					var marker:Node3D=unit.find_child("Port_service_"+str(j),true,false)
					var point:Vector3=b.world_position()+Contract.rotate_position(marker.get_parent().transform*marker.position,b.quarter_turns)
					var target:=core.world_position()+Contract.rotate_position(station.position+Vector3.FORWARD*(j-2)*1.057,turn)
					check(target.distance_to(point)<.001,"%s %s turn %d port %d"%[kind,bay,turn,j])
			unit.free()
		plant.free()
	print("Blending working cycle failures ",failures)
	quit(int(failures>0))
