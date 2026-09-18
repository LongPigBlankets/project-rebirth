extends SceneTree
const Power=preload("res://scripts/power_network.gd")
const Factory=preload("res://scripts/power_factory.gd")
const RecipeRow=preload("res://scripts/recipe_row.gd")
var failures:=0
var checks:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func fixture() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	for y in range(-25,100): w.water_tiles[Vector2i(30,y)]=true
	w.rebuild_navigation()
	return w
func placed(w,kind,tile) -> BuildingData:
	var b:BuildingData=w.place_building(kind,tile,0,true)
	expect(b!=null,"Place "+kind+" "+w.placement_error(kind,tile,0,-1,true))
	return b
func asset_checks() -> void:
	for kind in Factory.POWER_KIT:
		var model:=Factory.create(kind); var copy:=Factory.create(kind)
		var previous:=100000
		for lod in ["near","medium","far"]:
			var total:=0
			for mesh in model.find_children("*"+lod,"MeshInstance3D",true,false):
				total+=mesh.mesh.get_faces().size()/3
				expect(mesh.mesh==copy.find_child(mesh.name,true,false).mesh,"Geometry shared "+kind)
				for i in range(mesh.mesh.get_surface_count()):
					var mat:StandardMaterial3D=mesh.get_active_material(i)
					expect(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque "+kind)
					if mat.albedo_texture!=null: expect(mat.albedo_texture.get_image().has_mipmaps(),"Mipmaps "+kind)
			expect(total>0 and total<previous,"Decreasing articulated LOD budget "+kind+" "+lod); previous=total
			expect(total<10000,"All moving and static geometry below 10k "+kind)
		for turn in range(4):
			var b:=BuildingData.new(); b.kind=kind; b.quarter_turns=turn
			model.rotation.y=-turn*PI*.5
			for port in w_ports(b):
				var anchor:Node3D=model.find_child("Port_"+port.id,true,false)
				expect(anchor!=null,"Physical shaft anchor "+kind)
				if anchor==null: continue
				var actual:Vector3=model.transform*anchor.position
				var expected:Vector3=Definitions.tile_center(port.cell)-b.world_position()+Vector3(port.direction.x,0,port.direction.y)
				expect(Vector2(actual.x,actual.z).distance_to(Vector2(expected.x,expected.z))<.002,"Rotated port alignment "+kind)
		model.sync_power(.5)
		model.rotation=Vector3.ZERO
		var half:Vector2=Vector2(DataSchema.vector2i_value(Definitions.BUILDING_TYPES[kind].footprint))
		for phase in [0.0,.6,1.57,3.14,4.71]:
			model.sync_power(phase)
			for mesh in model.find_children("*_near","MeshInstance3D",true,false):
				var transform:Transform3D=mesh.transform
				var parent:Node3D=mesh.get_parent()
				while parent!=model:
					transform=parent.transform*transform; parent=parent.get_parent()
				# Test transformed vertices, not an overconservative rotated AABB.
				var inside:=true
				var wheel:bool=kind=="water_wheel" and mesh.get_parent().name=="WheelRotor"
				for point in mesh.mesh.get_faces():
					var p:Vector3=transform*point
					# Only the wheel may dip below ground: its lowest third runs under the river, inside the wet strip.
					var lowest:=-1.95 if wheel and p.x<-.95 else -.16
					if absf(p.x)>half.x+.16 or absf(p.z)>half.y+.16 or p.y<lowest or p.y>5.3: inside=false; break
				expect(inside,"No floating / out-of-footprint geometry "+kind+" "+mesh.name+" "+str(phase))
		model.sync_power(.5)
		for name in ["WheelRotor","GeneratorRotor","DriveRotor","BranchSouthRotor","BranchNorthRotor"]:
			var rotor:Node3D=model.find_child(name,true,false)
			if rotor!=null:
				expect(absf(rotor.rotation.x)+absf(rotor.rotation.z)>.1,"Rotor animated "+kind)
				var before:Transform3D=rotor.transform; model.sync_power(.5)
				expect(before.is_equal_approx(rotor.transform),"Same saved phase holds rotor "+kind)
		var drive:Node3D=model.find_child("DriveRotor",true,false)
		for name in ["BranchSouthRotor","BranchNorthRotor"]:
			var branch:Node3D=model.find_child(name,true,false)
			if branch!=null and drive!=null:
				# Mitre gears: equal speed, south branch follows the drive, north branch reverses.
				expect(is_equal_approx(branch.rotation.z,drive.rotation.x*(-1 if name=="BranchNorthRotor" else 1)),"Bevel branch sense "+kind+" "+name)
		if kind=="water_wheel": wheel_checks(model)
		model.free(); copy.free()
func wheel_checks(model) -> void:
	var froth=model.find_child("WheelFroth",true,false); var spray=model.find_child("WheelSpray",true,false)
	expect(froth!=null and spray!=null and froth.material_override is ShaderMaterial and spray.material_override!=froth.material_override,"Wheel froth and spray sheets")
	if froth==null or spray==null: return
	model.sync_power(1.2,false)
	expect(froth.material_override.get_shader_parameter("churn")==0.0,"Stopped wheel does not froth")
	model.sync_power(1.2,true)
	expect(froth.material_override.get_shader_parameter("churn")==1.0 and is_equal_approx(spray.material_override.get_shader_parameter("phase"),1.2),"Froth follows the saved wheel phase")
	var rotor:Node3D=model.find_child("WheelRotor",true,false)
	for downstream in [1.0,-1.0]:
		model.set_river(-.12,downstream)
		model.sync_power(.7); var before:Basis=rotor.transform.basis
		model.sync_power(.72); var after:Basis=rotor.transform.basis
		# Undershot: the paddle at the bottom must travel with the current as the phase advances.
		var paddle:Vector3=before.inverse()*Vector3.DOWN
		expect(signf((after*paddle).z)==downstream,"Bottom paddles move downstream "+str(downstream))
		expect(is_equal_approx(froth.position.y,-.10) and is_equal_approx(spray.position.z,2.71*downstream),"Froth sits on the river surface at the exit side "+str(downstream))
	expect(model.river_downstream(0,Vector2(.05,1))==1.0 and model.river_downstream(2,Vector2(.05,1))==-1.0,"Wheel rotation compared with the river direction")
func w_ports(b) -> Array: return preload("res://scripts/industrial_modules.gd").ports(b)
func _init() -> void:
	asset_checks()
	var w:=fixture()
	var wheel:=placed(w,"water_wheel",Vector2i(30,30))
	var piston:=placed(w,"piston_chamber",Vector2i(33,30))
	var turbine:=placed(w,"electric_turbine",Vector2i(36,30))
	if wheel==null or piston==null or turbine==null: quit(1); return
	w.industry.tick(w)
	expect(wheel.stats.mechanical_kw==10 and piston.stats.mechanical_kw==10,"Wheel and connector 10kW")
	expect(turbine.stats.electrical_kw==8,"Mechanical to electric 80%")
	expect(RecipeRow.availability(w,turbine,Definitions.recipe_for(turbine.kind,turbine.current_recipe)).ready,"Live shaft UI input ready")
	expect(RecipeRow.amount(.008)=="0.008","Small MWh output never rounds to zero")
	var generated:float=turbine.stats.generated_mwh
	w.buildings.reverse(); w.industry.tick(w)
	expect(is_equal_approx(turbine.stats.generated_mwh,2*generated),"Independent of building traversal order")
	var phase:float=turbine.stats.power_phase
	wheel.mode="paused"; w.industry.tick(w)
	expect(turbine.stats.electrical_kw==0 and turbine.stats.power_phase==phase,"Paused source stops generation and animation")
	wheel.mode="production"; piston.enabled=false; w.industry.tick(w)
	expect(turbine.stats.electrical_kw==0,"Disabled connector stops downstream")
	piston.enabled=true; wheel.hp=0; w.industry.tick(w)
	expect(turbine.stats.electrical_kw==0,"Destroyed source stops downstream")
	wheel.hp=100; wheel.under_construction=true; w.industry.tick(w)
	expect(turbine.stats.electrical_kw==0,"Unbuilt wheel never produces")
	wheel.under_construction=false; piston.condition=.5; w.industry.tick(w)
	expect(turbine.stats.electrical_kw==4,"Poor transmission condition derates output")
	piston.condition=1; turbine.stats.power_phase=null; turbine.stats.generated_mwh=null; w.industry.tick(w)
	expect(is_finite(turbine.stats.power_phase) and turbine.stats.generated_mwh>0,"Null new save fields safe")
	expect(w.stock.electricity==0 and w.stock.mechanical_power==0,"No magical stockpiled power")
	expect(not Definitions.can_transport("mechanical_power","settler") and not Definitions.can_transport("electricity","cart"),"Power cannot be hauled")
	for kind in Power.KINDS: expect(Definitions.worker_slots(kind)==0,"Passive equipment "+kind)
	for kind in Factory.SUPPORTED: expect(kind in preload("res://scripts/build_catalog.gd").grouped_buildings().production,"Build menu "+kind)
	var current:Dictionary=w.industry.links.duplicate(true)
	w.industry.links[piston.id].shaft_west=turbine.id
	w.industry.tick(w); expect(turbine.stats.electrical_kw==0,"Invalid cyclic chain cannot self-power")
	w.industry.links=current
	piston.tile+=Vector2i(0,5); w.rebuild_navigation(); w.industry.tick(w)
	expect(turbine.stats.electrical_kw==0,"Disconnected shaft stops without stale cached rates")
	var land:=BuildingData.new(); land.kind="water_wheel"; land.tile=Vector2i(40,40)
	expect(not Power.shore_error(w,land).is_empty(),"Dry-land wheel rejected")
	for z in range(3): w.water_tiles[land.tile+Vector2i(0,z)]=true
	expect(not Power.shore_error(w,land).is_empty(),"Pond wheel rejected")
	for turn in range(4):
		var r:=fixture(); var b:=BuildingData.new(); b.kind="water_wheel"; b.tile=Vector2i(50,20); b.quarter_turns=turn
		r.water_tiles.clear()
		for z in range(3): r.water_tiles[b.tile+r.Industry.rotate(Vector2i(0,z),turn,Vector2i(3,3))]=true
		var flow:Dictionary=r.water_tiles.duplicate()
		expect(Power.shore_error(r,b,flow).is_empty(),"Rotated wet strip "+str(turn))
		r.water_tiles[b.tile+r.Industry.rotate(Vector2i(2,1),turn,Vector2i(3,3))]=true
		expect(not Power.shore_error(r,b,flow).is_empty(),"Rotated gearing must stay dry "+str(turn))
	var coke:=placed(w,"coking_furnace",Vector2i(50,30))
	if coke!=null:
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(Vector2i(48,33)); w.settlers.append(s)
		expect(w.assign(s,"Work",coke.id),"Assign coking operator")
		s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
		w.stock.charcoal=3; w.stock["coal@2"]=0; coke.progress=28800-60
		w._production_tick(coke)
		expect(w.stock.charcoal==0 and w.stock["coal@2"]==1,"Charcoal converts into visible G2 coal")
		expect(w.set_recipe(coke,"coke_coal"),"Change coking dropdown recipe")
		w.stock.coal=3; coke.progress=28800-60; w._production_tick(coke)
		expect(w.stock.coal==0 and w.stock["coal@2"]==2,"Coal G1 upgrades to Coal G2")
		coke.progress=28800-60; w._production_tick(coke)
		expect(w.stock["coal@2"]==2 and coke.batches==2,"Never burns its own Coal G2 as G1 feed")
	var save_path:="/private/tmp/rebirth-power-test-save.json"
	expect(w.save_to(save_path)==OK,"Save power buildings")
	var restored:=WorldState.load_from(save_path)
	expect(restored!=null and is_equal_approx(restored.get_building(turbine.id).stats.power_phase,turbine.stats.power_phase),"Restore saved motion phase")
	print("POWER_BUILDINGS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
