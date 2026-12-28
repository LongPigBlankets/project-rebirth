extends SceneTree
const Works=preload("res://scripts/craft_works_view.gd")
const DIR="res://art_source/industrial_cores/large/oil_bays/"

func _init() -> void:
	show_plant.call_deferred()

func show_plant() -> void:
	# Offscreen render dimensions independent of the game window or monitor aspect.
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
	var options_g2:=OS.get_cmdline_user_args()
	if "blending-g2" in options_g2:
		await blending_cycle_g2(viewport,camera)
		quit()
		return
	if "rubber-g2" in options_g2:
		await rubber_cycle_g2(viewport,camera)
		quit()
		return
	if "polymer-heat-g2" in options_g2:
		await polymer_heat_cycle(viewport,camera)
		quit()
		return
	if "extrusion-g2" in options_g2:
		await extrusion_cycle(viewport,camera)
		quit()
		return
	for target in ["distillation-g2","finishing-g2","steam-cracker-g2","reformer-g2","gas-treatment-g2","synthesis-finishing-g2","solvent-recovery-g2"]:
		if target in options_g2:
			await oil_cycle_g2(viewport,camera,target)
			quit()
			return
	if "coker-g2" in OS.get_cmdline_user_args():
		await coker_g2(viewport,camera)
		quit()
		return
	if "coker-cycle" in OS.get_cmdline_user_args():
		await coker_cycle(viewport,camera)
		quit()
		return
	if "chassis" in OS.get_cmdline_user_args():
		await chassis_comparison(viewport,camera)
		quit()
		return
	if "finishes" in OS.get_cmdline_user_args():
		await finish_comparison(viewport,camera)
		quit()
		return
	for kind in ["petroleum_refinery_g1","petrochemical_plant_g1","petroleum_refinery_g2","petrochemical_plant_g2","polymer_works_g1","polymer_works_g2","chemical_plant_g1","chemical_plant_g2"]:
		if not OS.get_cmdline_user_args().is_empty() and kind not in OS.get_cmdline_user_args(): continue
		var core:=BuildingData.new()
		core.kind=kind
		core.id=1
		var world:=WorldState.new()
		world.buildings.append(core)
		var nodes:=[core]
		var options:=WorldState.Manufacturing.options(kind)
		if "tray" in OS.get_cmdline_user_args() and kind in Definitions.PETROLEUM_REFINERIES:
			options=[Definitions.FRACTIONATING_TRAY]
		elif "coker" in OS.get_cmdline_user_args() and kind in Definitions.PETROLEUM_REFINERIES:
			options=["cracking_coking"]
		for i in options.size():
			var block:=BuildingData.new()
			block.kind=options[i]
			block.stats.refinery_core=core.id
			block.stats.bay=["WS","ES","WN","EN"][i]
			var site:=WorldState.Manufacturing.layout(core,block.stats.bay)
			block.tile=site.tile
			block.quarter_turns=site.rotation
			nodes.append(block)
		var plant:=Node3D.new()
		viewport.add_child(plant)
		var rubber:Node3D
		var line:BuildingData
		for b in nodes:
			var model:=Node3D.new()
			plant.add_child(model)
			model.position=b.world_position()-core.world_position()
			model.rotation.y=-PI*.5*b.quarter_turns
			Works.build(model,b,world)
			b.operation_working=true
			Works.sync(model,b,.25)
			if b.kind==Definitions.RUBBER_CURING:
				rubber=model
				line=b
		var focus:=Vector3(-17 if nodes.size()==2 else 0,18,0)
		var shots=[["installed",focus,Vector3(-.31,1.25,1),184. if nodes.size()==2 else 187.],["station",Vector3(-20,3,30),Vector3(.23,1.61,1),31.],["bays",Vector3(-19 if nodes.size()==2 else 0,14,29),Vector3(.09,.98,1),108. if nodes.size()==2 else 140.]]
		if "tray" in OS.get_cmdline_user_args() and kind in Definitions.PETROLEUM_REFINERIES:
			options=[Definitions.FRACTIONATING_TRAY]
		for i in options.size():
			var sign_x:= -1. if i%2==0 else 1.
			var tall:bool=kind=="petroleum_refinery_g2" and options[i]=="fuel_finishing_recovery"
			shots.append([options[i],Vector3(sign_x*34,21 if tall else 14,-29 if i>=2 else 29),Vector3(sign_x*.31,.83,-1 if i>=2 else 1),107. if tall else 97.])
		if "synthesis_finishing" in options:
			shots.append(["synthesis-front",Vector3(40,12,-30),Vector3(.61,1.,.66),82.])
		if kind in Definitions.POLYMER_WORKS:
			shots=[["recovery",Vector3(-37,13,30),Vector3(-.88,1.06,.65),95.],["installed",Vector3(0,12,4),Vector3(.24,1.35,1),172.],
				["extrusion",Vector3(40,10,30),Vector3(-1,1.28,-.41),79.],
				["drawing",Vector3(31,2.7,7.4),Vector3(-.38,1.2,1),26.],
				["rubber",Vector3(-40,6,-30),Vector3(.51,1.42,-1),87.],
				["rubber-transfer",Vector3(-32,5.3,-30),Vector3(.245,.81,-1),38.]]
			if "rubber" in OS.get_cmdline_user_args(): shots=shots.slice(4)
		if kind in Definitions.CHEMICAL_PLANTS:
			shots=[["installed",focus,Vector3(-.38,1.26,1),172.],
				["blending",Vector3(-29,11,28),Vector3(-.37,1.36,1),106.],
				["pumps",Vector3(-32,4,45),Vector3(.52,1.05,1),42.],
				["catalyst",Vector3(27,10,29),Vector3(.42,1.17,1),106.],
				["catalyst-yard",Vector3(29,5,51),Vector3(-.61,.85,1),31.],
				["salts",Vector3(-34,11,-30),Vector3(-.41,1.2,.86),91.],
				["salts-feed",Vector3(-42,13,-28),Vector3(.19,.84,1),23.],
				["salts-inlet",Vector3(-26,3,-21),Vector3(.18,2,1),37.]]
			shots.append(["reaction",Vector3(31,11,-27),Vector3(.34,1.16,1),93.])
			if "salts" in OS.get_cmdline_user_args(): shots=[shots[0]]+shots.slice(5,8)
			if "reaction" in OS.get_cmdline_user_args(): shots=[shots[0],shots[-1]]
		if "tray" in OS.get_cmdline_user_args() and kind in Definitions.PETROLEUM_REFINERIES:
			shots=[["rotary-tray",Vector3(-37,11,30),Vector3(.27,.71,1),78.],
				["rotary-site",focus,Vector3(-.48,1.27,1),187.]]
		elif "coker" in OS.get_cmdline_user_args() and kind in Definitions.PETROLEUM_REFINERIES:
			shots=[["coker",Vector3(-40,14,30),Vector3(-.35,.73,1),89.],
				["coker-site",focus,Vector3(-.48,1.27,1),187.]]
		for shot in shots:
			camera.size=shot[3]
			camera.position=shot[1]+shot[2]*138
			camera.look_at(shot[1])
			for i in 3: await process_frame
			RenderingServer.force_draw(false)
			viewport.get_texture().get_image().save_png(DIR+kind+"-"+shot[0]+".png")
		if rubber and "rubber-cycle" in OS.get_cmdline_user_args():
			viewport.size=Vector2i(1152,720)
			camera.size=37.
			DirAccess.make_dir_recursive_absolute("/tmp/rebirth-rubber-capture")
			for frame in 144:
				Works.sync(rubber,line,1./24.)
				await process_frame
				RenderingServer.force_draw(false)
				viewport.get_texture().get_image().save_png("/tmp/rebirth-rubber-capture/rubber-%03d.png"%frame)
			print(ProjectSettings.globalize_path("/tmp/rebirth-rubber-capture/rubber-000.png"))
		plant.free()
	quit()

# Compare identical meshes, light and camera with and without the extra channels.
func finish_comparison(viewport:SubViewport,camera:Camera3D) -> void:
	viewport.size=Vector2i(1320,1040)
	for shot in [["maintenance_g3",Vector3(0,4,0),38.],["chemical_plant_g2",Vector3(0,10,22),74.],["textiles_g2",Vector3(0,3,0),29.],["oil_g1",Vector3(0,5,0),46.]]:
		var b:=BuildingData.new()
		b.kind=shot[0]
		var model:=Node3D.new()
		viewport.add_child(model)
		Works.build(model,b)
		camera.size=shot[2]
		camera.position=shot[1]+Vector3(.48,.78,1)*115.
		camera.look_at(shot[1])
		for mode in ["restored","previous"]:
			if mode=="previous":
				for part in model.find_children("*","MeshInstance3D",true,false):
					var surface:=part.material_override as ShaderMaterial
					if surface and surface.shader==preload("res://shaders/wellhead.gdshader"):
						part.material_override=Works._well_finish(String(part.name),b.kind=="oil_g1",false)
			for i in 3: await process_frame
			await RenderingServer.frame_post_draw
			viewport.get_texture().get_image().save_png(DIR+b.kind+"-"+mode+".png")
		model.free()

func chassis_comparison(viewport:SubViewport,camera:Camera3D) -> void:
	viewport.size=Vector2i(1120,860)
	camera.size=2.65
	camera.position=Vector3(6.5,4.2,4.2)
	camera.look_at(Vector3(0,.28,0))
	var model:=Node3D.new()
	viewport.add_child(model)
	preload("res://scripts/cargo_visual.gd").pile(model,"chassis",1)
	for mode in ["restored","previous"]:
		if mode=="previous":
			for part:MeshInstance3D in model.find_children("*","MeshInstance3D",true,false):
				part.material_override=null
		for i in 3: await process_frame
		await RenderingServer.frame_post_draw
		viewport.get_texture().get_image().save_png(DIR+"chassis-"+mode+".png")
	model.free()


func coker_cycle(viewport:SubViewport,camera:Camera3D) -> void:
	# Isolate the rear of the installed GLB. Keep the foreground clear so the
	# travelling grab, load and hoist cables can all be inspected in one shot.
	var block:=BuildingData.new()
	block.kind="cracking_coking"
	block.operation_working=true
	var unit:=Node3D.new()
	viewport.add_child(unit)
	Works.build(unit,block)
	for part in unit.find_children("*","MeshInstance3D",true,false):
		var key:=String(part.name)
		var show_part:=key.begins_with("Coker") or key.begins_with("Cokedrum") or key.begins_with("Drumframe") or key.begins_with("Cuttingtower") or key in ["Wetcokepit","Reclaimbridge","Coveredcoketransfer","Pavingmovementjoints"]
		part.layers=1 if show_part else 2
	camera.cull_mask=1
	viewport.size=Vector2i(816,1020)
	camera.size=36.
	var target:=Vector3(-7.6,19.,-18.5)
	camera.position=target+Vector3(-.24,.27,1.)*92.
	camera.near=90.
	camera.look_at(target)
	var folder:="/tmp/rebirth-coker-cycle"
	DirAccess.make_dir_recursive_absolute(folder)
	for frame in 504:
		Works.sync(unit,block,1./20.)
		await process_frame
		RenderingServer.force_draw(false)
		viewport.get_texture().get_image().save_png(folder+"/%03d.png"%frame)


func coker_g2(viewport:SubViewport,camera:Camera3D) -> void:
	var world:=WorldState.new()
	var core:=world.place_building("petroleum_refinery_g2",Vector2i(69,110),0,true)
	var site:=WorldState.Manufacturing.layout(core,"WS")
	var block:=world.place_building("cracking_coking",site.tile,site.rotation,true)
	var unit:=Node3D.new()
	viewport.add_child(unit)
	var host:=Node3D.new()
	viewport.add_child(host)
	host.position=core.world_position()-block.world_position()
	Works.build(host,core,world)
	Works.build(unit,block,world)
	assert(unit.get_meta("mechanisms").has("Beltflights1"))
	block.operation_working=true
	var folder:="/tmp/rebirth-g2-coker"
	DirAccess.make_dir_recursive_absolute(folder)
	viewport.size=Vector2i(1280,960)
	var shots:=[
		[0,Vector3(4,13,-4),Vector3(-.35,.74,1),94.],
		[72,Vector3(-5,30,-20),Vector3(.29,.22,1),32.],
		[168,Vector3(-16.5,6,-2),Vector3(-1,.84,.27),37.],
		[264,Vector3(-7,5,11),Vector3(.22,1,1),32.],
		[324,Vector3(19,20,-27),Vector3(-.49,1.2,1),200.]]
	for f in 384:
		for shot in shots:
			if f==shot[0]:
				camera.size=shot[3]
				camera.position=shot[1]+shot[2]*154.
				camera.look_at(shot[1])
		Works.sync(unit,block,1./24.)
		await process_frame
		RenderingServer.force_draw(false)
		viewport.get_texture().get_image().save_png(folder+"/%03d.png"%f)

# Use the standard mechanism driver for the installed G2 process attachments.
func oil_cycle_g2(viewport:SubViewport,camera:Camera3D,target:String) -> void:
	var recovery:=target=="solvent-recovery-g2"
	var synthesis:=target=="synthesis-finishing-g2"
	var treatment:=target=="gas-treatment-g2"
	var cracker:=target=="steam-cracker-g2"
	var reformer:=target=="reformer-g2"
	var finishing:=target=="finishing-g2"
	var petrochemical:=cracker or reformer or treatment or synthesis
	var kind:="fuel_finishing_recovery" if finishing else target.trim_suffix("-g2").replace("-","_")
	var world:=WorldState.new()
	var core:=world.place_building("polymer_works_g2" if recovery else "petrochemical_plant_g2" if petrochemical else "petroleum_refinery_g2",Vector2i(69,110),0,true)
	var site:=WorldState.Manufacturing.layout(core,"WS")
	var block:=world.place_building(kind,site.tile,site.rotation,true)
	var host:=Node3D.new()
	viewport.add_child(host)
	host.position=core.world_position()-block.world_position()
	Works.build(host,core,world)
	var unit:=Node3D.new()
	viewport.add_child(unit)
	Works.build(unit,block,world)
	var model:=unit.get_child(0)
	var asset_key:String="reformer_attachment" if reformer else block.kind
	assert(model.scene_file_path=="res://assets/buildings/%s/%s_g2.glb"%[asset_key,asset_key])
	var parts:Dictionary=unit.get_meta("mechanisms")
	var fans:=unit.find_children("Aircoolerrotor*","MeshInstance3D",true,false)
	var pumps:=unit.find_children("Pumpcoupling*","MeshInstance3D",true,false)
	var shafts:=unit.find_children("Compressorcoupling*","MeshInstance3D",true,false)
	if synthesis or recovery:
		if recovery:assert(fans.size()==10 and pumps.size()==4 and shafts.is_empty())
		else:assert(fans.size()==6 and pumps.size()==5 and shafts.size()==1)
		var glazing:=unit.find_child("WindowPane",true,false) as MeshInstance3D
		assert(glazing!=null and glazing.material_override==Works.glass and Works.glass.albedo_color.a<.25)
	elif treatment:
		assert(fans.size()==8 and pumps.size()==2 and shafts.is_empty())
		assert(unit.find_children("LPGsphere*","MeshInstance3D",true,false).size()==2)
	elif reformer:
		assert(fans.size()==6 and pumps.is_empty() and shafts.size()==2)
	elif cracker:
		assert(fans.size()==9 and pumps.is_empty() and shafts.size()==1)
	else:
		assert(fans.size()==(6 if finishing else 8) and pumps.size()==2 and shafts.size()==int(finishing))
	var moving:=fans+pumps+shafts
	var pose:=func():return moving.map(func(part):return part.transform)
	var start:Array=pose.call()
	var station:=host.find_child("Station_west_south",true,false) as Node3D
	for i in 5:
		var socket:=unit.find_child("Port_service_"+str(i),true,false) as Node3D
		assert(socket.global_position.distance_to(station.global_position+Vector3.FORWARD*(i-2)*1.057)<.001)
	for part in model.find_children("*","MeshInstance3D",true,false):
		assert(Works._has_finish(part) or ((synthesis or recovery) and part.name=="WindowPane"))
	block.operation_working=true
	Works.sync(unit,block,.127,world)
	var running:Array=pose.call()
	for i in moving.size():
		assert(not running[i].is_equal_approx(start[i]))
		assert(running[i].origin.is_equal_approx(start[i].origin))
		var axis:=Vector3.UP if i<fans.size() else (Vector3.RIGHT if finishing or petrochemical or recovery else Vector3.FORWARD)
		assert((running[i].basis*axis).is_equal_approx(axis))
	block.operation_working=false
	Works.sync(unit,block,.35,world)
	assert((recovery or synthesis or treatment or finishing or not parts.Burnerports.visible) and running==pose.call())
	block.operation_working=true
	Works.sync(unit,block,3.473,world)
	for i in moving.size():assert(moving[i].transform.is_equal_approx(start[i]))
	print("Verified five coupled sockets, packed finishes, %d fans, %d pumps, %d compressor, pause and restart."%[fans.size(),pumps.size(),shafts.size()])
	if "check" in OS.get_cmdline_user_args():return
	var folder:="/tmp/rebirth-finishing-cycle" if finishing else "/tmp/rebirth-distillation-cycle"
	if recovery:folder="/tmp/rebirth-solvent-cycle"
	elif synthesis:folder="/tmp/rebirth-synthesis-cycle"
	elif treatment:folder="/tmp/rebirth-treatment-cycle"
	elif reformer:folder="/tmp/rebirth-reformer-cycle"
	elif cracker:folder="/tmp/rebirth-steam-cycle"
	DirAccess.make_dir_recursive_absolute(folder)
	viewport.size=Vector2i(1280,960)
	var shots:=[
		[0,Vector3(3,13,-2),Vector3(-.42,.85,1),96.],
		[72,Vector3(-10,7,22),Vector3(.13,1.45,1),22.],
		[180,Vector3(11.9,2.4,21.45),Vector3(.71,1.17,.58),14.],
		[288,Vector3(4,13,-2),Vector3(-.42,.85,1),96.]]
	var stops:=[[105,132],[213,240]]
	if finishing:
		shots=[
			[0,Vector3(4,21,-2),Vector3(-.42,.85,1),112.],
			[60,Vector3(-7.85,13,-20.68),Vector3(.05,1.6,1),21.],
			[135,Vector3(11.9,2.4,8.9),Vector3(.07,1.4,1),15.5],
			[210,Vector3(-9.7,1.85,22.75),Vector3(.12,1.33,1),18.],
			[300,Vector3(11.73,2.35,8.9),Vector3(.03,.47,1),4.4],
			[360,Vector3(-13.7,1.89,24.77),Vector3(-.11,.78,1),3.7]]
		stops=[[90,112],[165,187],[240,262],[322,339],[382,399]]
	if recovery:
		shots=[
			[0,Vector3(5,14,-1),Vector3(-.35,.88,1),103.],
			[60,Vector3(-12.5,16.4,-6),Vector3(.6,2.8,.21),45.],
			[129,Vector3(12,9,-20),Vector3(1,.36,.42),31.],
			[177,Vector3(10.4,3.8,1),Vector3(1,.69,.33),31.],
			[215,Vector3(12.98,1.35,4.5),Vector3(.015,.32,1),1.76,1.11],
			[265,Vector3(2,13,-2),Vector3(-.57,.86,.91),98.]]
		stops=[[87,102],[233,247]]
	elif synthesis:
		shots=[
			[0,Vector3(3,14,-1),Vector3(-.31,.78,1),99.],
			[60,Vector3(-8,23,-14),Vector3(.14,2.65,1),21.],
			[120,Vector3(-8,13,-5),Vector3(.14,.19,1),29.],
			[165,Vector3(7,3,10),Vector3(.09,.89,1),10.5],
			[210,Vector3(10.5,2,23),Vector3(.1,.73,1),23.],
			[248,Vector3(10.58,.9,26.08),Vector3(.12,.36,1),3.8]]
		stops=[[89,103],[265,282]]
	elif treatment:
		shots=[
			[0,Vector3(4,14,-1),Vector3(-.32,.84,1),98.],
			[60,Vector3(7.05,8.17,-27.21),Vector3(.08,2.7,-1),24.],
			[150,Vector3(0,2.4,25.37),Vector3(.025,.95,1),37.],
			[210,Vector3(6.43,2.52,25.37),Vector3(.11,.55,1),5.3]]
		stops=[[94,117],[238,262]]
	elif reformer:
		shots=[
			[0,Vector3(3,13,-1),Vector3(-.33,.8,1),96.],
			[60,Vector3(0,4.8,24.15),Vector3(.08,2.,1),17.],
			[150,Vector3(0,3.2,17.),Vector3(.075,.86,1),37.],
			[210,Vector3(-3.77,3.13,16.85),Vector3(.12,1.37,1),5.7]]
		stops=[[94,117],[238,262]]
	elif cracker:
		shots=[
			[0,Vector3(3,13,-1),Vector3(-.33,.8,1),96.],
			[60,Vector3(12.18,6.35,20.),Vector3(.03,1.66,1),22.],
			[150,Vector3(-7.83,3.48,24.51),Vector3(.084,.78,1),24.],
			[210,Vector3(-2.7,3.44,24.51),Vector3(.09,.22,1),6.4]]
		stops=[[94,117],[238,262]]
	var first:=300 if finishing and "closeups" in OS.get_cmdline_user_args() else 0
	var last:=300 if petrochemical or recovery else (420 if finishing else 324)
	if recovery and "closeups" in OS.get_cmdline_user_args():
		first=129
		last=265
	for f in range(first,last):
		for shot in shots:
			if f==shot[0]:
				camera.size=shot[3]
				camera.position=shot[1]+shot[2]*(2.4 if finishing and f>=300 else 136.)
				camera.look_at(shot[1])
				if recovery:
					# Look in from the coupling side without cutting through the core.
					host.visible=f<129 or f>=265
					camera.near=camera.position.distance_to(shot[1])-shot[4] if shot.size()>4 else .05
		block.operation_working=true
		for stop in stops:
			if f>=stop[0] and f<stop[1]:block.operation_working=false
		Works.sync(unit,block,1./30.,world)
		await process_frame
		RenderingServer.force_draw(false)
		viewport.get_texture().get_image().save_png(folder+"/%03d.png"%f)

# Review A3 against the installed Polymer Works without changing the live model.
func extrusion_cycle(viewport:SubViewport,camera:Camera3D) -> void:
	var world:=WorldState.new()
	var core:=world.place_building("polymer_works_g2",Vector2i(69,110),0,true)
	var site:=WorldState.Manufacturing.layout(core,"WS")
	var block:=world.place_building(Definitions.EXTRUSION,site.tile,site.rotation,true)
	var host:=Node3D.new()
	viewport.add_child(host)
	host.position=core.world_position()-block.world_position()
	Works.build(host,core,world)
	var unit:=Node3D.new()
	viewport.add_child(unit)
	Works.build(unit,block,world)
	assert(unit.get_child(0).scene_file_path=="res://assets/buildings/extrusion_granulation/extrusion_granulation_g2.glb")
	var station:=host.find_child("Station_west_south",true,false) as Node3D
	for i in 5:
		var port:=unit.find_child("Port_service_"+str(i),true,false) as Node3D
		assert(port.global_position.distance_to(station.global_position+Vector3.FORWARD*(i-2)*1.057)<.001)
	var parts:Dictionary=unit.get_meta("mechanisms")
	var axes:Dictionary={}
	for mesh in unit.find_children("*","MeshInstance3D",true,false):
		if mesh.name=="WindowPane":
			assert(mesh.material_override==Works.glass and Works.glass.albedo_color.a<.25)
		else:
			assert(Works._has_finish(mesh),str(mesh.name))
	for i in 4:
		axes["Drawroll"+str(i)]=Vector3.FORWARD
	for i in 3:
		axes["Line"+str(i+1)+"shaftcoupling"]=Vector3.FORWARD
	for i in 2:
		axes["Pumpcoupling"+str(i)]=Vector3.RIGHT
	for key in parts:
		if key.begins_with("Aircoolerrotor"):
			axes[key]=Vector3.UP
			assert(parts[key].get_aabb().size.y<.55)
	var fixed:=unit.find_child("Hallfixedairhandlers",true,false) as MeshInstance3D
	var roof_pose:=fixed.transform
	assert(axes.size()==13 and parts.Basinwatersurface.material_override==Works.drawing_water)
	var pose:=func():return axes.keys().map(func(key):return parts[key].transform)
	var start:Array=pose.call()
	block.operation_working=true
	Works.sync(unit,block,.125,world)
	var running:Array=pose.call()
	assert(parts.Basinreturnjet.visible)
	for i in axes.size():
		var axis:Vector3=axes.values()[i]
		assert(not running[i].is_equal_approx(start[i]),str(axes.keys()[i]))
		assert(running[i].origin.is_equal_approx(start[i].origin))
		assert((running[i].basis*axis).is_equal_approx(axis))
	block.operation_working=false
	Works.sync(unit,block,.42,world)
	assert(running==pose.call() and not parts.Basinreturnjet.visible)
	block.operation_working=true
	Works.sync(unit,block,7.875,world)
	for i in axes.size():assert(pose.call()[i].is_equal_approx(start[i]))
	assert(fixed.transform==roof_pose)
	print("Verified G2 extrusion sockets, finishes, 3 drives, 4 fans, 4 draw rolls, 2 pump couplings, jet, pause and 8 s loop.")
	if "check" in OS.get_cmdline_user_args():return
	var folder:="/tmp/rebirth-extrusion-cycle"
	DirAccess.make_dir_recursive_absolute(folder)
	viewport.size=Vector2i(1280,960)
	var shots:={
		0:[Vector3(4,13,0),Vector3(-.34,1.31,1),103.],
		42:[Vector3(0,14,0),Vector3(1,.53,.24),78.],
		78:[Vector3(7,5,11),Vector3(1,1.06,.44),47.],
		118:[Vector3(12.98,4.,21.15),Vector3(1,.55,.012),4.5],
		174:[Vector3(9.1,2.53,-22.6),Vector3(.63,1.4,.92),25.],
		236:[Vector3(-7,20,-13),Vector3(1,.65,.25),40.],
		274:[Vector3(2,13,-2),Vector3(-.6,1.26,.64),106.]}
	for f in 312:
		if shots.has(f):
			var shot:Array=shots[f]
			camera.size=shot[2]
			camera.position=shot[0]+shot[1]*96.
			camera.look_at(shot[0])
			host.visible=f<42 or f>=274
			camera.near=camera.position.distance_to(shot[0])-2. if f==118 else .05
		block.operation_working=not ((f>=137 and f<152) or (f>=197 and f<211))
		Works.sync(unit,block,1./30.,world)
		await process_frame
		RenderingServer.force_draw(false)
		viewport.get_texture().get_image().save_png(folder+"/%03d.png"%f)

func polymer_heat_cycle(viewport:SubViewport,camera:Camera3D) -> void:
	var world:=WorldState.new()
	var core:=world.place_building("polymer_works_g2",Vector2i(69,110),0,true)
	var site:=WorldState.Manufacturing.layout(core,"WS")
	var block:=world.place_building(Definitions.POLYMER_HEAT,site.tile,site.rotation,true)
	var host:=Node3D.new()
	viewport.add_child(host)
	host.position=core.world_position()-block.world_position()
	Works.build(host,core,world)
	var unit:=Node3D.new()
	viewport.add_child(unit)
	Works.build(unit,block,world)
	assert(unit.get_child(0).scene_file_path=="res://assets/buildings/polymer_heat_recovery/polymer_heat_recovery_g2.glb")
	var station:=host.find_child("Station_west_south",true,false) as Node3D
	for i in 5:
		var port:=unit.find_child("Port_service_"+str(i),true,false) as Node3D
		assert(port.global_position.distance_to(station.global_position+Vector3.FORWARD*(i-2)*1.057)<.001)
	var parts:Dictionary=unit.get_meta("mechanisms")
	assert(parts.size()==9)
	var fixed:Dictionary={}
	for mesh in unit.find_children("*","MeshInstance3D",true,false):
		if mesh.name=="WindowPane":assert(mesh.material_override==Works.glass)
		else:assert(Works._has_finish(mesh),str(mesh.name))
		if not parts.has(String(mesh.name)):fixed[mesh]=mesh.transform
	# Confirm the GLB retained the ceramic, alloy and coated metal channels.
	for panel in ["Batteryceramiccassettes","Batteryremovableinsulatedcovers"]:
		var shell:=unit.find_child(panel,true,false) as MeshInstance3D
		var arrays:=shell.mesh.surface_get_arrays(0)
		var coats:PackedColorArray=arrays[Mesh.ARRAY_COLOR]
		var properties:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV]
		var families:Dictionary={}
		for i in coats.size():
			var family:=roundi((1.-coats[i].a)*16.)
			var finish:=properties[i]
			if family==5 and finish.x<.3 and finish.y>.3:families[5]=true
			if family==6 and finish.x>.65 and finish.y<.32:families[6]=true
			if family==7:families[7]=true
		assert(families.size()==3,panel+" missing finish "+str(families))
	assert(unit.find_child("Thermalcore",true,false).material_override.emission_enabled)
	assert(unit.find_children("Aircoolerrotor*","MeshInstance3D",true,false).size()==4)
	assert(unit.find_children("PumpcouplingX*","MeshInstance3D",true,false).size()==3)
	assert(unit.find_children("CompressorcouplingX*","MeshInstance3D",true,false).size()==2)
	var pose:=func():return parts.values().map(func(part):return part.transform)
	var start:Array=pose.call()
	block.operation_working=true
	Works.sync(unit,block,.15,world)
	var turning:Array=pose.call()
	for i in parts.size():
		var fan:bool=parts.keys()[i].begins_with("Aircoolerrotor")
		var axis:=Vector3.UP if fan else Vector3.RIGHT
		assert(not start[i].is_equal_approx(turning[i]))
		assert(turning[i].origin.is_equal_approx(start[i].origin))
		assert((turning[i].basis*axis).is_equal_approx(axis))
	block.operation_working=false
	Works.sync(unit,block,.46,world)
	assert(pose.call()==turning)
	block.operation_working=true
	block.enabled=false
	Works.sync(unit,block,.31,world)
	assert(pose.call()==turning)
	block.enabled=true
	Works.sync(unit,block,3.45,world)
	for i in parts.size():assert(pose.call()[i].is_equal_approx(start[i]))
	for mesh in fixed:assert(mesh.transform==fixed[mesh])
	print("G2 polymer heat recovery verified five services, finishes, inspection glow, four fans, three pumps, two compressors, idle, disabled and restart.")
	if "check" in OS.get_cmdline_user_args():return
	var folder:="/tmp/rebirth-g2-polymer-heat"
	DirAccess.make_dir_recursive_absolute(folder)
	viewport.size=Vector2i(1280,960)
	var shots:={
		0:[Vector3(19,12,-24),Vector3(.63,1.52,1),169.],
		40:[Vector3(0,9.5,0),Vector3(1,.48,.08),70.],
		80:[Vector3(-3.5,12.3,21.5),Vector3(1,1.36,.36),20.4],
		144:[Vector3(11.9,2.1,21.6),Vector3(1,.42,.23),14.3],
		208:[Vector3(-8.96,14.5,2),Vector3(1,.66,-.44),40.],
		238:[Vector3(9,10,-2),Vector3(1,1.5,.56),87.]}
	for f in 276:
		if shots.has(f):
			var shot:Array=shots[f]
			camera.size=shot[2]
			camera.position=shot[0]+shot[1]*96.
			camera.look_at(shot[0])
			host.visible=f<40 or f>=238
		block.operation_working=not ((f>=102 and f<121) or (f>=166 and f<185))
		Works.sync(unit,block,1./30.,world)
		await process_frame
		RenderingServer.force_draw(false)
		viewport.get_texture().get_image().save_png(folder+"/%03d.png"%f)

func rubber_cycle_g2(viewport:SubViewport,camera:Camera3D) -> void:
	var world:=WorldState.new()
	var core:=world.place_building("polymer_works_g2",Vector2i(69,110),0,true)
	var site:=WorldState.Manufacturing.layout(core,"WS")
	var block:=world.place_building(Definitions.RUBBER_CURING,site.tile,site.rotation,true)
	var host:=Node3D.new()
	viewport.add_child(host)
	host.position=core.world_position()-block.world_position()
	Works.build(host,core,world)
	var unit:=Node3D.new()
	viewport.add_child(unit)
	Works.build(unit,block,world)
	assert(unit.get_child(0).scene_file_path=="res://assets/buildings/rubber_curing/rubber_curing_g2.glb")
	var station:=host.find_child("Station_west_south",true,false) as Node3D
	for i in 5:
		var port:=unit.find_child("Port_service_"+str(i),true,false) as Node3D
		assert(port.global_position.distance_to(station.global_position+Vector3.FORWARD*(i-2)*1.057)<.001)
	assert(unit.find_child("Port_rubber_out",true,false).global_position.distance_to(station.global_position+Vector3.UP*6.)<.001)
	var parts:Dictionary=unit.get_meta("mechanisms")
	for mesh in unit.find_children("*","MeshInstance3D",true,false):
		if mesh.name=="WindowPane":assert(mesh.material_override==Works.glass)
		else:assert(Works._has_finish(mesh),str(mesh.name))
	var pose:=func():return parts.values().map(func(part):return part.transform)
	var start:Array=pose.call()
	assert(parts.size()==39,str(parts.keys()))
	block.operation_working=true
	var moved:Dictionary={}
	for frame in 144:
		Works.sync(unit,block,1./24.,world)
		for i in 3:
			var travel:float=parts["Dieshuttle"+str(i)].position.x
			var drop:float=-parts["Ringram"+str(i)].position.y
			assert(travel<.001 or drop<.001,"Die table moved before ram cleared")
		for i in parts.size():
			if not start[i].is_equal_approx(parts.values()[i].transform):
				moved[parts.keys()[i]]=true
		if frame%12==0:
			var paused:Array=pose.call()
			block.operation_working=false
			Works.sync(unit,block,.15,world)
			assert(paused==pose.call())
			block.operation_working=true
			block.enabled=false
			Works.sync(unit,block,.15,world)
			assert(paused==pose.call())
			block.enabled=true
	assert(moved.size()==parts.size(),str(moved.keys()))
	print("G2 rubber verified all five pipes, transfer, glass, materials and ",moved.size()," moving parts, idle and disabled states.")
	if "check" in OS.get_cmdline_user_args():return
	var folder:="/tmp/rebirth-g2-rubber-hydraulic"
	DirAccess.make_dir_recursive_absolute(folder)
	viewport.size=Vector2i(1280,880)
	var shots:={
		0:[Vector3(20,11,-26),Vector3(.56,1.61,1),190.],
		36:[Vector3(0,10,0),Vector3(1,.65,.37),78.],
		76:[Vector3(-12.2,15.9,21.7),Vector3(1,.45,.62),48.],
		118:[Vector3(10,8.7,14.4),Vector3(1,.49,.43),36.],
		165:[Vector3(5.2,8.4,-15.5),Vector3(.79,1.02,.35),34.],
		236:[Vector3(-5.2,5.3,0),Vector3(.16,.28,-1),21.],
		378:[Vector3(17,6.5,0),Vector3(-.5,.65,1),22.]}
	for f in 450:
		if shots.has(f):
			var shot:Array=shots[f]
			camera.size=shot[2]
			camera.position=shot[0]+shot[1]*98.
			camera.look_at(shot[0])
			host.visible=f<36 or f>=378
		Works.sync(unit,block,1./24.,world)
		await process_frame
		RenderingServer.force_draw(false)
		viewport.get_texture().get_image().save_png(folder+"/%03d.png"%f)

func blending_cycle_g2(viewport:SubViewport,camera:Camera3D) -> void:
	var world:=WorldState.new()
	var core:=world.place_building("chemical_plant_g2",Vector2i(69,110),0,true)
	var site:=WorldState.Manufacturing.layout(core,"WS")
	var block:=world.place_building(Definitions.BLENDING_FORMULATION,site.tile,site.rotation,true)
	var host:=Node3D.new()
	viewport.add_child(host)
	host.position=core.world_position()-block.world_position()
	Works.build(host,core,world)
	var unit:=Node3D.new()
	viewport.add_child(unit)
	var doc:=GLTFDocument.new()
	var state:=GLTFState.new()
	var path:="res://art_source/industrial_cores/large/chemical/blending-formulation-g2/stage/blending_formulation/blending_formulation_g2.glb"
	var err:=doc.append_from_file(path,state)
	assert(err==OK,path)
	Works.bind_model(unit,block,doc.generate_scene(state),world)
	var station:=host.find_child("Station_west_south",true,false) as Node3D
	var ports:Array[Node3D]=[]
	for i in 5:
		ports.append(unit.find_child("Port_service_"+str(i),true,false))
	assert(unit.find_child("WindowPane",true,false).material_override==Works.glass)
	for mesh in unit.find_children("*","MeshInstance3D",true,false):
		if mesh.name!="WindowPane":assert(Works._has_finish(mesh),str(mesh.name))
	var parts:=unit.find_children("Trunnion*","MeshInstance3D",true,false)
	assert(parts.size()==8)
	for key in ["Mixingdrum0","Mixingdrum1","Drumpinion0","Drumpinion1","Palletiserturret","Palletisergripper","Palletiserbag","Palletiserskid","Palletiserinfeed"]:
		parts.append(unit.find_child(key,true,false))
	var pose:=func():return parts.map(func(part):return part.transform)
	var start:Array=pose.call()
	var moved:Dictionary={}
	block.operation_working=true
	for f in 240:
		Works.sync(unit,block,1./24.,world)
		for i in parts.size():
			if not start[i].is_equal_approx(parts[i].transform):moved[i]=true
		for i in 5:
			assert(ports[i].global_position.distance_to(station.global_position+Vector3.FORWARD*(i-2)*1.057)<.001)
		if f%24==0:
			var paused:Array=pose.call()
			block.operation_working=false
			Works.sync(unit,block,.15,world)
			assert(paused==pose.call())
			block.operation_working=true
			block.enabled=false
			Works.sync(unit,block,.3,world)
			assert(paused==pose.call())
			block.enabled=true
		if f==59:
			for i in [8,9]:
				assert(parts[i].transform.is_equal_approx(start[i]*Transform3D(Basis(Vector3.RIGHT,PI*.5),Vector3.ZERO)))
		if f==147:
			assert(parts[13].position.y>1.35 and absf(parts[14].position.y)<.001,"Release sack on skid")
	assert(moved.size()==parts.size(),str(moved))
	for i in parts.size():assert(start[i].is_equal_approx(parts[i].transform),str(parts[i].name))
	print("Blending G2 passed. Five fixed couplings, glass, packed finishes, 17 moving meshes, pause, release and wrap.")
	if "check" in OS.get_cmdline_user_args():return
	var folder:="/tmp/rebirth-bf2"
	DirAccess.make_dir_recursive_absolute(folder)
	viewport.size=Vector2i(1280,960)
	var shots:={
		0:[Vector3(20,11,-28),Vector3(-.53,1.35,1),175.],
		57:[Vector3(0,15.6,0),Vector3(.29,.56,1),90.],
		115:[Vector3(-4,5,6),Vector3(.37,.87,1),43.],
		199:[Vector3(11,6,15),Vector3(.83,.72,1),34.],
		240:[Vector3(-12.84,2.4,26.18),Vector3(.23,.82,1),16.5],
		446:[Vector3(20,3,0),Vector3(.14,.41,1),17.]}
	for f in 500:
		if shots.has(f):
			var shot:Array=shots[f]
			camera.size=shot[2]
			camera.position=shot[0]+shot[1]*98.
			camera.look_at(shot[0])
			host.visible=f<57 or f>=446
		Works.sync(unit,block,1./24.,world)
		await process_frame
		RenderingServer.force_draw(false)
		viewport.get_texture().get_image().save_png(folder+"/%03d.png"%f)
