extends SceneTree
const Works=preload("res://scripts/craft_works_view.gd")
func _init(): go.call_deferred()
func go():
	var camera=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect=Camera3D.KEEP_WIDTH
	camera.size=26
	root.add_child(camera)
	camera.position=Vector3(11,17,32)
	camera.look_at(Vector3(0,3.7,0))
	var sky=WorldEnvironment.new()
	sky.environment=Environment.new()
	sky.environment.background_mode=Environment.BG_COLOR
	sky.environment.background_color=Color("c2c5bd")
	sky.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color=Color("dddfe4")
	sky.environment.ambient_light_energy=.65
	root.add_child(sky)
	var sun=DirectionalLight3D.new()
	sun.rotation=Vector3(-.94,-.68,0)
	sun.light_energy=1.76
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=186
	root.add_child(sun)
	for kind in Definitions.CRAFT_WORKS:
		if OS.get_cmdline_user_args() and kind not in OS.get_cmdline_user_args(): continue
		var leather=kind in Definitions.LEATHER_WORKS
		var paper=kind in Definitions.PAPER_WORKS
		camera.size=28 if paper else 20 if leather else 26
		camera.position=Vector3(18,17,32) if leather else Vector3(11,17,32)
		camera.look_at(Vector3(0,4.24 if paper else 2.95 if leather else 3.7,0))
		if kind in Definitions.WELLHEADS:
			camera.size=48
			camera.position=Vector3(17,21,37)
			camera.look_at(Vector3(0,5.04,0))
		if kind=="marine_g1":
			camera.size=254
			camera.position=Vector3(242,154,-186)
			camera.look_at(Vector3(0,19,0))
		if kind in Definitions.HANGARS:
			camera.size=33
			camera.position=Vector3(14,15,24)
			camera.look_at(Vector3(0,3.34,-9))
		if kind in Definitions.RAIL_WORKS:
			camera.size=42
			camera.position=Vector3(38,18,17)
			camera.look_at(Vector3(0,5.26,0))
		if kind in Definitions.GARAGES:
			camera.size=28
			camera.position=Vector3(13,14,33)
			camera.look_at(Vector3(0,3.92,0))
		if kind in Definitions.LIQUID_VALVES:
			camera.size=32 if kind=="valve_g2" else 16
			camera.position=Vector3(16,23,32)
			camera.look_at(Vector3(0,2.55 if kind=="valve_g2" else 1.6,0))
		if kind in Definitions.PROCESS_EQUIPMENT:
			var tall=Definitions.process_base(kind) in ["granulator_g1"]
			camera.size=43 if kind in Definitions.PROCESS_G2 else 30
			camera.position=Vector3(12,23 if tall else 29,32)
			camera.look_at(Vector3(0,3.28 if tall else 1.61,0))
		if kind in Definitions.INDUSTRIAL_CORES:
			camera.size=158
			camera.position=Vector3(130,106,141)
			camera.look_at(Vector3(0,15,0))
		if kind=="polymer_works_g2":
			camera.size=161
			camera.position=Vector3(180,117,130)
			camera.look_at(Vector3(0,16,0))
		if kind=="petrochemical_plant_g2":
			camera.size=170
			camera.position=Vector3(180,117,131)
			camera.look_at(Vector3(0,25,0))
		if kind=="petroleum_refinery_g2":
			camera.size=193
			camera.position=Vector3(215,134,100)
			camera.look_at(Vector3(0,30,0))
		var b=BuildingData.new()
		b.kind=kind
		b.current_recipe=Definitions.recipe_for(kind).id
		if kind in Definitions.MAINTENANCE_CENTRES:
			camera.size=36 if kind=="maintenance_g3" else 26
			camera.position=Vector3(11,18,32)
			camera.look_at(Vector3(0,5.2 if kind=="maintenance_g3" else 2.7,0))
		if kind in Definitions.WASTE_TREATMENT:
			camera.size=37 if kind=="waste_g2" else 23
			camera.position=Vector3(12,21,32)
			camera.look_at(Vector3(0,2.5,0))
			for order in Definitions.BUILDING_TYPES[kind].allowed_recipes:
				if Definitions.RECIPES[order].product_family=="scrap": b.current_recipe=order
		if kind in Definitions.WATER_TREATMENT:
			camera.size=31 if kind=="water_g2" else 25
			camera.position=Vector3(11,23,32)
			camera.look_at(Vector3(0,1.58,0))
			b.current_recipe="order_water_1_94a0e040a42f" if kind=="water_g2" else "order_water_1_7253b5fb9ef9"
		if paper:
			for order in Definitions.BUILDING_TYPES[kind].allowed_recipes:
				if Definitions.recipe_for(kind,order).product_family==("paper" if kind=="paper_g2" else "sawn_lumber"):
					b.current_recipe=order
					break
		var n=Node3D.new()
		root.add_child(n)
		Works.build(n,b)
		if kind=="marine_g1":
			var river=MeshInstance3D.new()
			river.mesh=BoxMesh.new()
			river.mesh.size=Vector3(10,1,80)
			river.position=Vector3(115,-.62,0)
			river.material_override=StandardMaterial3D.new()
			river.material_override.albedo_color=Color("356476")
			n.add_child(river)
		if kind in Definitions.LIQUID_VALVES:
			# The shore is terrain in game. Stand it in for these isolated shots.
			var water=MeshInstance3D.new()
			water.mesh=BoxMesh.new()
			water.mesh.size=Vector3(10,2.36,12 if kind=="valve_g2" else 2.85)
			water.position=Vector3(0,-1.06,4 if kind=="valve_g2" else 2.575)
			water.material_override=StandardMaterial3D.new()
			water.material_override.albedo_color=Color("356476")
			n.add_child(water)
		b.progress=920
		b.operation_working=true
		Works.sync(n,b,.32)
		await process_frame
		for i in 3:RenderingServer.force_draw(false)
		print("Capturing ",kind)
		if kind in Definitions.METAL_REFINERIES:
			var path:="res://art_source/industrial_cores/large/metals_g2/" if kind=="metal_refinery_g2" else "res://art_source/industrial_cores/large/metals/"
			root.get_texture().get_image().save_png(path+"godot.png")
			camera.size=41
			camera.position=Vector3(37,15,31)
			camera.look_at(Vector3(10,6,11))
			await process_frame
			for i in 3:RenderingServer.force_draw(false)
			root.get_texture().get_image().save_png(path+"godot-channel.png")
		elif kind in Definitions.CHEMICAL_PLANTS:
			var path:="res://art_source/industrial_cores/large/chemical_g2/" if kind=="chemical_plant_g2" else "res://art_source/industrial_cores/large/chemical/"
			root.get_texture().get_image().save_png(path+"godot.png")
			camera.size=89
			camera.position=Vector3(71,64,9)
			camera.look_at(Vector3(0,11,-31))
			await process_frame
			for i in 3:RenderingServer.force_draw(false)
			root.get_texture().get_image().save_png(path+"godot-terraces.png")
		elif kind in Definitions.PETROCHEMICAL_PLANTS:
			var path:="res://art_source/industrial_cores/large/cracker_g2/" if kind=="petrochemical_plant_g2" else "res://art_source/industrial_cores/large/cracker/"
			root.get_texture().get_image().save_png(path+"godot.png")
			camera.size=60
			camera.position=Vector3(29,47,96)
			camera.look_at(Vector3(0,10,26))
			await process_frame
			for i in 3:RenderingServer.force_draw(false)
			root.get_texture().get_image().save_png(path+"godot-heaters.png")
			if kind=="petrochemical_plant_g2":
				var hood:=Vector3(8.5,23.61,17)
				camera.size=25
				camera.position=hood+Vector3(.77,.552,1)*96
				camera.look_at(hood)
				await process_frame
				for i in 3:RenderingServer.force_draw(false)
				root.get_texture().get_image().save_png(path+"godot-hood.png")
				camera.size=32
				camera.position=Vector3(-25,27,-93)
				camera.look_at(Vector3(-8,3,-52))
				await process_frame
				for i in 3:RenderingServer.force_draw(false)
				root.get_texture().get_image().save_png(path+"godot-dispatch.png")
		elif kind in Definitions.PETROLEUM_REFINERIES:
			var path:="res://art_source/industrial_cores/large/refinery_g2/" if kind=="petroleum_refinery_g2" else "res://art_source/industrial_cores/large/refinery/"
			root.get_texture().get_image().save_png(path+"godot.png")
			camera.size=52
			camera.position=Vector3(37,38,111)
			camera.look_at(Vector3(0,8,43))
			await process_frame
			for i in 3:RenderingServer.force_draw(false)
			root.get_texture().get_image().save_png(path+"godot-yard.png")
		elif kind=="manufacturing_core_g2":
			var path:="res://art_source/industrial_cores/large/manufacturing_g2/"
			root.get_texture().get_image().save_png(path+"godot.png")
			for shot in [["dock",49,Vector3(22,40,-156),Vector3(0,5,-55)],["tower",57,Vector3(25,44,88),Vector3(7,25,-21.62)]]:
				camera.size=shot[1]
				camera.position=shot[2]
				camera.look_at(shot[3])
				Works.sync(n,b,1.47)
				await process_frame
				for i in 3:RenderingServer.force_draw(false)
				root.get_texture().get_image().save_png(path+"godot-"+shot[0]+".png")
		elif kind in Definitions.POLYMER_WORKS:
			var path:="res://art_source/industrial_cores/large/polymer_g2/" if kind=="polymer_works_g2" else "res://art_source/industrial_cores/large/polymer/"
			root.get_texture().get_image().save_png(path+"godot.png")
			camera.size=31
			camera.position=Vector3(-23,19,-93)
			camera.look_at(Vector3(-5,6,-56))
			await process_frame
			for i in 3:RenderingServer.force_draw(false)
			root.get_texture().get_image().save_png(path+"godot-dock.png")
			if kind=="polymer_works_g2":
				camera.size=40
				camera.position=Vector3(103,41.37,-29.175)
				camera.look_at(Vector3(3,8.57,-43.275))
				await process_frame
				for i in 3:RenderingServer.force_draw(false)
				root.get_texture().get_image().save_png(path+"godot-lines.png")
		else:
			root.get_texture().get_image().save_png("res://art_source/production_pass/"+kind.rsplit("_g",true,1)[0]+"/"+kind+"_godot.png")
		if kind in Definitions.WELLHEADS:
			var centre:=Vector3(7.38,5.32,-8.367) if kind=="oil_g1" else Vector3(-6.25,4.92,-7.43)
			camera.position=centre+Vector3(7.5 if kind=="oil_g1" else -8.0,11,15)
			camera.size=21
			camera.look_at(centre)
			await process_frame
			for i in 3:RenderingServer.force_draw(false)
			root.get_texture().get_image().save_png("res://art_source/production_pass/oil/"+kind+"_roof_godot.png")
		if kind in Definitions.HANGARS:
			camera.size=113
			camera.position=Vector3(23,85,56)
			camera.look_at(Vector3.ZERO)
			await process_frame
			for i in 3:RenderingServer.force_draw(false)
			root.get_texture().get_image().save_png("res://art_source/production_pass/hangar/"+kind+"_site_godot.png")
		if paper or kind in Definitions.INSULATION_WORKS:
			camera.size=14
			camera.position=Vector3(33,9,13)
			camera.look_at(Vector3(8,3.3,0) if paper else Vector3(4,3,0))
			await process_frame
			for i in 3:RenderingServer.force_draw(false)
			root.get_texture().get_image().save_png("res://art_source/production_pass/"+kind.get_slice("_",0)+"/"+kind+"_wall_godot.png")
		if Definitions.process_base(kind)=="granulator_g1":
			var half=Definitions.BUILDINGS[kind].size.x
			n.position.x=half
			var other=BuildingData.new()
			other.kind="mixer_g"+str(int(kind.right(1))+1)
			other.operation_working=true
			var linked=Node3D.new()
			root.add_child(linked)
			linked.position.x=-n.position.x
			Works.build(linked,other)
			Works.sync(linked,other,.32)
			camera.size=58 if half==13 else 37
			camera.position=Vector3(-8,23,35)
			camera.look_at(Vector3(0,2.92,0))
			await process_frame
			for i in 3:RenderingServer.force_draw(false)
			root.get_texture().get_image().save_png("res://art_source/production_pass/"+kind.rsplit("_g",true,1)[0]+"/"+kind+"_line_godot.png")
			linked.queue_free()
		n.queue_free()
		await process_frame
	quit()
