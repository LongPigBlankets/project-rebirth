extends SceneTree
## Verify the installed Reaction & Recovery attachment with the gameplay animation clock.
const View=preload("res://scripts/craft_works_view.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Bays=preload("res://scripts/manufacturing_bays.gd")
var failures:=0
func check(ok:bool,label:String) -> void:
	if not ok:
		failures+=1
		push_error(label)

func _init() -> void:
	run.call_deferred()

const DIR="res://art_source/industrial_cores/large/chemical/reaction-recovery/"
func run() -> void:
	var building:=BuildingData.new()
	building.kind=Definitions.REACTION_RECOVERY
	var unit:=Node3D.new()
	root.add_child(unit)
	View.build(unit,building)
	var players:=unit.find_children("*","AnimationPlayer",true,false)
	if players.size()!=1 or players[0].get_animation_list().is_empty():
		push_error("Missing reactor work cycle")
		unit.free()
		quit(1)
		return
	var player:=players[0] as AnimationPlayer
	var clip=player.get_animation(&"Scene")
	check(is_equal_approx(clip.length,4.),"Four-second work cycle")
	print("Tracks ",clip.get_track_count()," length ",clip.length)
	var packed:=0
	for item in unit.find_children("*","MeshInstance3D",true,false):
		if String(item.name).begins_with("WindowPane"):
			check(item.material_override==View.glass,"Clear glass "+item.name)
			continue
		check(item.mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]!=null,"No colour "+item.name)
		check(View._has_finish(item),"No finish "+item.name)
		packed+=1
	check(unit.find_child("WindowPaneCrown",true,false)!=null,"Rooflight present")
	check(unit.find_child("WindowPane",true,false)!=null,"Curtain wall present")
	check(unit.find_children("Outdoortank*","MeshInstance3D",true,false).size()==3,"Three vessels outside")
	for prefix in ["Hallreactor","Hallbridgebranches","Bridgerun"]:
		for i in 4:
			check(unit.find_child(prefix+str(i),true,false)!=null,"Missing "+prefix+str(i))
	var drives:=unit.find_children("Agitatorcoupling*","MeshInstance3D",true,false)
	drives.append_array(unit.find_children("Pumpdrive*","MeshInstance3D",true,false))
	check(drives.size()==6,"Four gear drives and two pumps")
	var pose=func():return drives.map(func(d):return d.transform)
	var home=pose.call()
	View.sync(unit,building,.25)
	check(pose.call()==home,"Idle holds the drive shafts")
	building.operation_working=true
	View.sync(unit,building,.125)
	for i in drives.size():check(not drives[i].transform.is_equal_approx(home[i]),"Running "+drives[i].name)
	var current=pose.call()
	building.enabled=false
	View.sync(unit,building,1.)
	check(pose.call()==current,"Disabled holds the drive shafts")
	building.enabled=true
	View.sync(unit,building,3.875)
	for i in drives.size():check(drives[i].transform.is_equal_approx(home[i]),"Cycle closure")
	var count:=0
	var worst:=0.
	for kind in Definitions.CHEMICAL_PLANTS:
		var core:=BuildingData.new()
		core.kind=kind
		core.tile=Vector2i(84,120)
		var plant:=Node3D.new()
		View.build(plant,core)
		for bay in Bays.Bays.BAYS:
			var station:Node3D=plant.find_child("Station_"+("west" if bay[0]=="W" else "east")+("_north" if bay[1]=="N" else "_south"),true,false)
			for turn in 4:
				core.quarter_turns=turn
				var layout:=Bays.layout(core,bay)
				var b:=BuildingData.new()
				b.kind=Definitions.REACTION_RECOVERY
				b.tile=layout.tile
				b.quarter_turns=layout.rotation
				for j in 5:
					var marker:Node3D=unit.find_child("Port_service_"+str(j),true,false)
					var pos=marker.global_position
					if bay[0]=="E":pos=Basis.FLIP_Z*pos
					var point:Vector3=b.world_position()+Contract.rotate_position(pos,b.quarter_turns)
					var target:=core.world_position()+Contract.rotate_position(station.position+Vector3.FORWARD*(j-2)*1.057,turn)
					worst=maxf(worst,target.distance_to(point))
					check(target.distance_to(point)<.001,"%s %s turn %d port %d"%[kind,bay,turn,j])
					count+=1
		if "render" in OS.get_cmdline_user_args(): await capture(unit,plant,kind)
		plant.free()
	unit.free()
	print("Installed model ",packed," finishes, ",count," positions, max error mm ",worst*1000," failures ",failures)
	quit(int(failures>0))

func capture(unit:Node3D,plant:Node3D,kind:String) -> void:
	var viewport:=SubViewport.new()
	viewport.size=Vector2i(1760,1430)
	viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	viewport.own_world_3d=true
	root.add_child(viewport)
	var camera:=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect=Camera3D.KEEP_WIDTH
	viewport.add_child(camera)
	var sky:=WorldEnvironment.new()
	sky.environment=Environment.new()
	# A flat card behind the plant should not mean a black sky in its metalwork.
	sky.environment.sky=Sky.new()
	sky.environment.sky.sky_material=ProceduralSkyMaterial.new()
	sky.environment.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	sky.environment.background_mode=Environment.BG_COLOR
	sky.environment.background_color=Color("d8d6d3")
	sky.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color=Color("dddfe4")
	sky.environment.ambient_light_energy=.77
	viewport.add_child(sky)
	var sun:=DirectionalLight3D.new()
	sun.rotation=Vector3(-1.,-.51,0)
	sun.light_energy=1.81
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=370
	viewport.add_child(sun)
	viewport.msaa_3d=Viewport.MSAA_4X
	viewport.add_child(plant)
	unit.reparent(viewport)
	unit.position=Vector3(-40,0,30)
	var shots=[["-mounted",Vector3(-24,10,27),Vector3(.22,1.1,1),96.],
		["-site",Vector3(-15,12,1),Vector3(-.52,1.42,1),169.],
		["-glass",Vector3(-50,10,47),Vector3(.58,.34,1),36.]]
	for shot in shots:
		camera.size=shot[3]
		camera.position=shot[1]+shot[2]*138
		camera.look_at(shot[1])
		for i in 3: await process_frame
		RenderingServer.force_draw(false)
		check(viewport.get_texture().get_image().save_png(DIR+kind+shot[0]+".png")==OK,"Preview image")
	unit.reparent(root)
	unit.position=Vector3.ZERO
	viewport.remove_child(plant)
	viewport.free()
