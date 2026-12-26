extends SceneTree
const Anywhere=preload("res://tests/any_map.gd")
const Factory=preload("res://scripts/power_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	expect(Definitions.BUILDINGS.electric_turbine.name=="Rudimentary Magnetic Generator","Renamed existing turbine, not duplicate")
	expect(Definitions.BUILDING_TYPES.electric_turbine.allowed_recipes==["generate_electricity"],"Existing recipe ID preserved")
	var model:=Factory.create("electric_turbine")
	var rotor:Node3D=model.find_child("GeneratorRotor",true,false)
	var frame:MeshInstance3D=model.find_child("Static_near",true,false)
	var rotating:MeshInstance3D=rotor.find_child("GeneratorRotor_near",true,false)
	var fixed_materials:Array=[]; var rotating_materials:Array=[]
	for i in range(frame.mesh.get_surface_count()): fixed_materials.append(frame.get_active_material(i).resource_name)
	for i in range(rotating.mesh.get_surface_count()): rotating_materials.append(rotating.get_active_material(i).resource_name)
	# Potted coils stay in the editable source/cutaway; only visible terminals are exported.
	expect("Power_Copper" in fixed_materials and "Power_Copper" not in rotating_materials,"Electrical copper contacts remain stationary")
	expect("Generator_Ferrite" in rotating_materials and "Generator_Ferrite" not in fixed_materials,"Magnets belong to driven rotor")
	var fixed_before:=frame.transform; model.sync_power(.15); var rotating_before:=rotor.transform
	model.sync_power(.45)
	expect(frame.transform==fixed_before and rotor.transform!=rotating_before,"Only the two magnet discs and shaft move")
	expect(is_equal_approx(rotor.rotation.x,.45),"Direct shaft drive has no fictional speed-up gearbox")
	var front:Node3D=model.find_child("Rotor_front_inner_face",true,false)
	var rear:Node3D=model.find_child("Rotor_rear_inner_face",true,false)
	var stator_front:Node3D=model.find_child("Stator_front_face",true,false)
	var stator_rear:Node3D=model.find_child("Stator_rear_face",true,false)
	expect(is_equal_approx(front.position.x-stator_front.position.x,.003),"Front mechanical clearance 3mm")
	expect(is_equal_approx(stator_rear.position.x-rear.position.x,.003),"Rear mechanical clearance 3mm")
	expect(is_equal_approx(front.position.x-rear.position.x,.021),"Total magnet-face separation includes stator, not just air")
	expect(model.find_children("Coil_*","Node3D",true,false).size()==9,"Nine fixed coils")
	for i in range(12):
		var front_pole:="N" if i%2==0 else "S"
		var rear_pole:="S" if i%2==0 else "N"
		expect(model.find_child("Front_Pole_%02d_%s"%[i,front_pole],true,false)!=null and model.find_child("Rear_Pole_%02d_%s"%[i,rear_pole],true,false)!=null,"Opposite inward poles and alternating neighbours %d"%i)
	for name in ["Bearing_west","Bearing_east"]:
		expect(is_equal_approx(model.find_child(name,true,false).position.y,1.05),"Coaxial bearing "+name)
	for id in ["mechanical_in","electricity_out"]:
		var anchor:Node3D=model.find_child("Port_"+id,true,false)
		expect(is_equal_approx(anchor.position.y,1.05),"Preserved standard dock height")
	model.free()
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	w.create_map(); w.resources.clear(); w.terrain_heights.clear()
	w.rebuild_navigation()
	var at:Vector2i=Anywhere.row(w,[["water_wheel",Vector2i.ZERO],["piston_chamber",Vector2i(3,0)],["electric_turbine",Vector2i(6,0)]],w.depot)
	var wheel:=w.place_building("water_wheel",at,0,true)
	var piston:=w.place_building("piston_chamber",at+Vector2i(3,0),0,true)
	var generator:=w.place_building("electric_turbine",at+Vector2i(6,0),0,true)
	expect(wheel!=null and piston!=null and generator!=null,"Place original chain")
	if generator==null: quit(1); return
	w.industry.tick(w)
	expect(is_equal_approx(generator.stats.mechanical_kw,10) and is_equal_approx(generator.stats.electrical_kw,8),"Piston power converted, existing rate unchanged")
	expect(w.Industry.port_matches(w,generator).has("mechanical_in"),"Green matched mechanical inlet")
	piston.enabled=false; w.industry.tick(w)
	expect(generator.stats.electrical_kw==0 and generator.status.contains("shaft network"),"Disconnected/disabled input gives actionable UI")
	piston.enabled=true; w.industry.tick(w)
	# Existing save ID and user-assigned name are retained; no migration needed.
	generator.display_name="My camp dynamo"
	var path:="/private/tmp/rebirth-magnetic-generator-save.json"
	expect(w.save_to(path)==OK,"Save generator")
	var restored:=WorldState.load_from(path)
	expect(restored!=null and restored.get_building(generator.id).kind=="electric_turbine" and restored.get_building(generator.id).display_name=="My camp dynamo","Save identity and custom name survive")
	if restored!=null:
		restored.industry.tick(restored)
		expect(restored.get_building(generator.id).stats.electrical_kw==8,"Loaded chain generates")
	print("MAGNETIC_GENERATOR_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
