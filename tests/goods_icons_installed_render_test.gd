extends SceneTree
## Icons installed in assets/goods/ as the game draws them: in the Resources panel and in a
## recipe row. With a renderer, saves captures to test-results/goods-icons/.
const Icons := preload("res://scripts/good_icons.gd")
const Cargo := preload("res://scripts/cargo_visual.gd")
const Crates := preload("res://scripts/freight_crate.gd")
const BIOMASS := ["biowaste","perished_food","solid_biofuel","agricultural_waste","forestry_waste","lignin"]
const STARTER_ART := ["wood","scrap","plastic","leather","blunt_weapons","bottles","medicine"]
const GOODS := ["scrap","wire","broken_glass","car"]
const CONSTRUCTION := ["cement","rebar","concrete_block","roof_tiles","window_frame","sawn_lumber",
	"insulation","window_glazing","window_hardware","copper_plates","sand","gypsum"]
const STAPLES := ["flour","grains","rice","sugar"]
const PRESERVES := ["preserved_fruit","preserved_vegetables","preserved_meat","preserved_fish"]
const PRODUCE := ["vegetables","fruit","starch_roots"]
const PREPARED := ["bread","cooked_food","cooked_rice"]
const TEXTILES := ["clothing","fabric","thread","wool"]
const MACHINERY := ["compressor","engine","hydraulic_equipment"]
const ELECTRICAL := ["electrical_components","printed_circuit_board","transformer","battery",
	"chips","computers","motor","lighting"]
const RESTORED := ["alkali","cleaning_products","explosive","fertiliser","flux","hematite","industrial_salt","lime","limestone","lithium_salt","meat","mineral_salts","pigment","piping","sulfur","toiletries"]
const FILES := ["mixed_scrap","broken_glass","car","e_waste","broken_electronics","stale_diesel","broken_car","wire","fastener","frame","insulator","moving_parts","sheet","tool","vessel"]
var app
var failures := 0

func expect(ok: bool,label: String) -> void:
	if not ok:
		failures += 1
		push_error(label)

func _init() -> void: run.call_deferred()

func settle() -> void:
	for i in range(8): await process_frame

func capture(label: String) -> void:
	await settle()
	if DisplayServer.get_name()=="headless": return
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png("res://test-results/goods-icons/"+label+".png")==OK,"Saved "+label)

func run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results/goods-icons")
	for file in FILES+STARTER_ART+RESTORED+ELECTRICAL+MACHINERY+TEXTILES+PRESERVES+PREPARED+STAPLES+PRODUCE+CONSTRUCTION+BIOMASS:
		var icon: Texture2D = Icons.icon(file)
		expect(ResourceLoader.exists(Icons.INSTALLED%file) and icon!=null and icon.get_size()==Vector2(Icons.INSTALLED_SIZE,Icons.INSTALLED_SIZE),"Installed icon is used, scaled once: "+file)
		expect(Icons.icon(file)==icon,"Installed icon is cached: "+file)
	expect(Icons.installed("heat")==null and Icons.icon("heat").get_size()==Vector2(Icons.INSTALLED_SIZE,Icons.INSTALLED_SIZE),"A good with no installed icon keeps its silhouette")

	app = load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed = 0
	app.set_process(false)
	await process_frame
	var w: WorldState = app.simulation._world
	if "--wheelbarrow" in OS.get_cmdline_user_args():
		w.elapsed=12*3600
		await check_wheelbarrow(w)
		app.queue_free()
		await process_frame
		quit(1 if failures else 0)
		return
	await check_starting_supplies(w)
	w.research.cheat_unlock_all = true
	w.needs_enabled = false
	w.elapsed = 12*3600
	for good in GOODS:
		expect(Definitions.GOODS.has(good),"The catalogue has the good: "+good)
		w.GoodsAccounting.record(w,good,5,0)
	app.simulation.publish()
	app._sync_snapshot()
	app._refresh_summary()
	app.food_button.pressed.emit()
	await process_frame
	var panel = app.food_popup
	for good in GOODS:
		expect(panel.rows[good].get_icon(0)==Icons.icon(good),"Resources row shows the installed icon: "+good)
	panel.search.text = "metal scrap"
	panel.search.text_changed.emit("scrap")
	expect(panel.rows.scrap.visible,"Metal Scrap is searchable by its new name")
	await capture("resources-scrap")
	panel.search.text = "glass"
	panel.search.text_changed.emit("glass")
	await capture("resources-glass")
	panel.search.text = "car"
	panel.search.text_changed.emit("car")
	await capture("resources-car")
	panel.search.text = ""
	panel.search.text_changed.emit("")
	await capture("resources-all")
	panel.find_child("CloseResources",true,false).pressed.emit()

	for r in w.resources:
		if Rect2i(34,25,25,25).has_point(r.cell): r.quantity = 0; r.exhausted = true
	for y in range(25,50):
		for x in range(34,59): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var b := w.place_building("workshop",Vector2i(40,35),0,true)
	expect(b!=null,"The workshop is placed: "+w.placement_error("workshop",Vector2i(40,35),0,-1,true))
	if b==null:
		quit(1)
		return
	w.set_recipe(b,"scrap_tools")
	app.simulation.publish()
	app._sync_snapshot()
	app.view.refresh_buildings()
	app.camera_target = b.world_position()
	app.distance = 38
	app._update_camera()
	app._select("building",b.id)
	await settle()
	expect(app.recipe_row.recipe_id=="scrap_tools","The recipe row shows tools from scrap")
	var term = app.recipe_row.equation.get_node_or_null("Input_scrap")
	expect(term!=null,"The recipe row has a scrap input")
	if term!=null:
		var shown: Array = term.find_children("*","TextureRect",true,false)
		expect(shown.size()>0 and shown[0].texture==Icons.icon("scrap"),"The recipe row shows the installed scrap icon")
	await capture("recipe-scrap-tools")
	for feedstock in ["agricultural_waste","forestry_waste"]:
		expect(w.set_recipe(b,"press_"+feedstock),"Select biofuel feedstock "+feedstock)
		sync_cargo()
		app._select("building",b.id)
		await capture("recipe-press-"+feedstock)
		for key in ["Input_"+feedstock,"Output_solid_biofuel","Output_lignin"]:
			expect(app.recipe_row.equation.has_node(key),"Press equation shows "+key)
	await check_drops(w)
	await check_vehicles(w)
	await check_wheelbarrow(w)
	print("GOODS_ICONS_INSTALLED_RENDER_TESTS: %d failures"%failures)
	app.queue_free()
	await process_frame
	quit(1 if failures else 0)

func check_starting_supplies(w:WorldState) -> void:
	var manifest:Dictionary=preload("res://scripts/data/catalog.gd").document("starting_supplies")
	expect(Icons.name_of("bottles")=="Small Containers" and Icons.name_of("bottled_water")=="Bottled Water","Empty containers and bottled water remain distinct")
	expect(Icons.name_of("scrap")=="Metal Scrap" and Icons.name_of("alloy_scrap")=="Alloy Scrap","Metal and alloy scrap remain distinct")
	app.view.update_people()
	app.food_button.pressed.emit()
	for good in manifest:
		var row:TreeItem=app.food_popup.rows[good]
		expect(row.visible and row.get_icon(0)==Icons.icon(good) and row.get_text(1)==str(int(manifest[good])),"Starting inventory matches "+good)
	await capture("starting-inventory")
	var panel = app.food_popup
	panel.search.text = "wood"
	panel.search.text_changed.emit("wood")
	expect(panel.rows.wood.visible,"Wood appears in the starting inventory search")
	await capture("starting-wood")
	panel.search.text = ""
	panel.search.text_changed.emit("")
	app.food_button.pressed.emit()
	var checked:={}
	for s in w.settlers:
		var carry:Node3D=app.view.people_nodes[s.id].get_node("CarryVisual")
		if not s.carried_amount:
			expect(not carry.visible,"Empty hands have no sprite")
			continue
		var good:String=s.carried_good
		expect(carry.visible,"Carrying "+good)
		check_item(carry.get_child(0),good)
		var rig:Node3D=app.view.people_nodes[s.id]
		for arm in ["LeftArm","RightArm"]:
			var hand:Node3D=rig.get_node("Waist/"+arm+"/Hand")
			var grip:=carry.to_local(hand.global_position)
			if good in Cargo.MODELS:
				if good=="bottles": expect(absf(grip.x)<0.12,"Hands close under the smaller containers")
				expect(absf(grip.x)<0.20 and absf(grip.y+0.09)<0.02 and absf(grip.z)<0.03,"Palms support "+good)
				continue
			expect(absf(absf(grip.x)-Crates.SIZE.x/2-0.09)<0.01 and absf(grip.y-Crates.SIZE.y/2)<0.03 and absf(grip.z)<0.03,"Hands touch the load")
		if checked.has(good): continue
		checked[good]=true
		app._select("settler",s.id)
		expect(app.settler_facts.carry.icon==Icons.icon(good) and app.carry_goods_control.icon==Icons.icon(good),"Inspector shows "+good)
	expect(checked.size()==manifest.size(),"All starting goods have carriers")
	app._close_left_panel()
	app.view.selection.hide()
	app.camera_target=Vector3(99,0,100)
	app.yaw=PI-0.2
	app.distance=13.0
	app._update_camera()
	await capture("starting-carriers")

func check_item(crate:Node3D,good:String) -> void:
	if good in ["scrap","wood","bottles","blunt_weapons","plastic","leather"]:
		# Godot assigns unique names to sibling props in a full truck bed.
		expect(crate.get_meta("good")==good,"Loose "+good)
		expect(crate.get_child(0).scene_file_path==Cargo.MODELS[good].resource_path,"Loose model for "+good)
		return
	expect(crate!=null and crate.get_meta("good")==good,"Freight crate for "+good)
	if crate==null: return
	for level in 3:
		var part:MeshInstance3D=crate.get_node("Lod%d"%level)
		var printed:=false
		for surface in part.mesh.get_surface_count():
			if part.get_active_material(surface)==Crates.material(good): printed=true
		expect(printed and Crates.material(good).albedo_texture!=null,"Printed label for %s LOD %d"%[good,level])

func sync_cargo() -> void:
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()

func check_drops(w:WorldState) -> void:
	var goods:Array=preload("res://scripts/data/catalog.gd").document("starting_supplies").keys()
	var first:=w.ground_goods.size()
	for i in goods.size():
		w.drop_goods(goods[i],5,Vector2i(43+i,44),true)
	sync_cargo()
	for i in goods.size():
		var node:Node3D=app.view.ground_good_nodes[first+i]
		check_item(node.get_child(0),goods[i])
	app._close_left_panel()
	app.view.selection.hide()
	app.camera_target=Vector3(93,0,89)
	app.yaw=0.0
	app.distance=11.0
	app._update_camera()
	await capture("starting-piles")

func check_wheelbarrow(w:WorldState) -> void:
	var tile:=Vector2i(51,41)
	var barrow:=w.Carts.create(w,tile,"wheelbarrow")
	var pusher:=w.settlers[0]
	w._empty_hands(pusher)
	pusher.position=w.Carts.position(barrow)
	expect(w.Carts.assign_driver(w,barrow,pusher),"Assign pusher")
	pusher.path.clear()
	w.Carts.tick(w)
	w.Carts.load_cargo(barrow,"wood",6)
	sync_cargo()
	var vehicle:Node3D=app.view.frontier_view.cart_nodes[barrow.id]
	var rig:Node3D=app.view.people_nodes[pusher.id]
	expect(vehicle.get_node("Cargo").get_child_count()==4,"Full wheelbarrow tray")
	for arm in ["LeftArm","RightArm"]:
		var grip:=vehicle.to_local(rig.get_node("Waist/"+arm+"/Hand").global_position)
		expect(absf(absf(grip.x)-.36)<.03 and absf(grip.y-.825)<.06 and absf(grip.z-.79)<.04,"Both hands reach barrow handles")
	app._select("cart",barrow.id)
	expect(app.live_details.text.contains("6 / 6") and not app.live_details.text.contains("Fuel"),"Wheelbarrow inspector")
	app._close_left_panel()
	app.view.selection.hide()
	app.camera_target=vehicle.position+Vector3(0,1.02,.25)
	app.distance=6.0
	app.yaw=1.1
	app.tilt=0.5
	app._update_camera()
	await capture("loaded-wheelbarrow")
	barrow.cargo.clear()
	w.Carts.load_cargo(barrow,"printed_circuit_board",11)
	sync_cargo()
	app._select("cart",barrow.id)
	expect(app.live_details.text.contains("5.5 / 6 weight"),"Wheelbarrow inspector shows half units of cargo weight")
	app._close_left_panel()

func check_vehicles(w:WorldState) -> void:
	var pickup:=w.Carts.create(w,Vector2i(49,41),"pickup")
	var lorry:=w.Carts.create(w,Vector2i(46,39),"lorry")
	for s in w.settlers:
		if s.carried_good=="scrap":
			s.position=Vector3(100.9,0,84.2)
			app.view.people_nodes[s.id].rotation.y=PI+0.65
			break
	w.Carts.load_cargo(pickup,"scrap",60)
	w.Carts.load_cargo(lorry,"scrap@2",200)
	w.Carts.load_cargo(lorry,"scrap",300)
	sync_cargo()
	var vehicles:Dictionary=app.view.frontier_view.cart_nodes
	var small:Node3D=vehicles[pickup.id]
	var large:Node3D=vehicles[lorry.id]
	expect(small.get_node("Cargo/BulkHeap").scene_file_path.ends_with("scrap_pickup_100.glb"),"Pickup bed full")
	expect(large.get_node("Cargo/BulkHeap").scene_file_path.ends_with("scrap_lorry_50.glb"),"Lorry hopper half full")
	expect(large.has_node("Cargo/OreHopper") and not small.has_node("Cargo/OreHopper"),"Hopper on lorry only")
	for vehicle in [small,large]:
		expect(vehicle.get_node("Cargo/BulkHeap").get_meta("good")=="scrap","Loose scrap fills the bed")
	app.camera_target=Vector3(95,0,81.5)
	app.yaw=1.27
	app.distance=20.5
	app._update_camera()
	await capture("starting-freight")
	app.camera_target=Vector3(99.7,0,84)
	app.distance=7.5
	app.yaw=0.54
	app._update_camera()
	await capture("starting-pickup")
	for s in w.settlers:
		if s.carried_good=="scrap":
			s.carried_good="leather"
			break
	pickup.cargo.clear()
	w.Carts.load_cargo(pickup,"leather",60)
	sync_cargo()
	for item in small.get_node("Cargo").get_children(): check_item(item,"leather")
	app.camera_target=Vector3(99.5,0,84.1)
	app.distance=6.1
	app.yaw=0.43
	app._update_camera()
	await capture("loose-pickup")
	pickup.cargo.clear()
	lorry.cargo.clear()
	sync_cargo()
	expect(not small.has_node("Cargo") and not large.has_node("Cargo"),"Unloading clears both beds")

	# A mined resource and an excavated material use the same vehicles as salvage.
	w.Carts.load_cargo(pickup,"coal",60)
	w.Carts.load_cargo(lorry,"clay",1000)
	sync_cargo()
	expect(small.get_node("Cargo/BulkHeap").get_meta("good")=="coal","Metallurgical Coal fills the pickup")
	expect(large.has_node("Cargo/OreHopper") and large.get_node("Cargo/BulkHeap").get_meta("good")=="clay","Clay uses hopper")
	app.camera_target=Vector3(95,0,81.5)
	app.distance=20.5
	app.yaw=1.27
	app._update_camera()
	await capture("bulk-freight")
	pickup.cargo.clear()
	lorry.cargo.clear()
	sync_cargo()

	# Switch both vehicles between the two kinds of harvest freight.
	for pair in [["vegetables","starch_roots"],["dirt","fruit"]]:
		w.Carts.load_cargo(pickup,pair[0],60)
		w.Carts.load_cargo(lorry,pair[1],1000)
		sync_cargo()
		expect(small.has_node("Cargo/BulkHeap")==(pair[0]=="dirt"),"Pickup bed for "+pair[0])
		expect(large.has_node("Cargo/OreHopper")==(pair[1]=="starch_roots"),"Lorry body for "+pair[1])
		await capture("harvest-"+pair[0])
		pickup.cargo.clear()
		lorry.cargo.clear()
		sync_cargo()

	# Crates and hoppers must both clear when switching to construction goods.
	var pickup_items:={"cement":6,"rebar":4,"concrete_block":4,"roof_tiles":6,"roof_tiles@2":6,"window_frame":1,"sawn_lumber":1,
		"insulation":12,"window_glazing":1,"window_hardware":8,"copper_plates":12}
	var lorry_items:={"cement":100,"rebar":10,"concrete_block":3,"roof_tiles@2":5,"window_frame":16,"sawn_lumber":5,
		"insulation":20,"window_glazing":16,"window_hardware":1,"copper_plates":9}
	for pair in [["cement","rebar"],["rebar","cement"],["concrete_block","roof_tiles@2"],["roof_tiles","concrete_block"],["roof_tiles@2","concrete_block"],
			["window_frame","sawn_lumber"],["sawn_lumber","window_frame"],
			["insulation","insulation"],["window_glazing","window_glazing"],
			["window_hardware","window_hardware"],["copper_plates","copper_plates"]]:
		w.Carts.load_cargo(pickup,pair[0],60)
		w.Carts.load_cargo(lorry,pair[1],1000)
		sync_cargo()
		expect(small.get_node("Cargo").get_child_count()==pickup_items[pair[0]],"Pickup "+pair[0])
		expect(large.get_node("Cargo").get_child_count()==lorry_items[pair[1]],"Lorry "+pair[1])
		await capture("construction-"+pair[0])
		pickup.cargo.clear()
		lorry.cargo.clear()
		sync_cargo()

	for good in ["wood"]+BIOMASS:
		w.Carts.load_cargo(pickup,good,60)
		w.Carts.load_cargo(lorry,good,1000)
		sync_cargo()
		if good=="wood":
			check_item(small.get_node("Cargo").get_child(0),good)
			check_item(large.get_node("Cargo").get_child(0),good)
			expect(not large.has_node("Cargo/OreHopper"),"Logs stay on the flatbed")
		elif good=="biowaste":
			check_item(small.get_node("Cargo").get_child(0),good)
			expect(large.get_node("Cargo").get_child(0).scene_file_path==Crates.CONTAINER.resource_path,"Biowaste container")
		elif good=="solid_biofuel":
			expect(small.has_node("Cargo/SlabStacks") and large.has_node("Cargo/SlabStacks"),"Both vehicles carry stacked slabs")
			expect(not large.has_node("Cargo/OreHopper"),"Slabs stay on the flatbed")
		else:
			expect(small.get_node("Cargo/BulkHeap").get_meta("good")==good,"Loose pickup "+good)
			expect(large.has_node("Cargo/OreHopper") and large.get_node("Cargo/BulkHeap").get_meta("good")==good,"Hopper "+good)
		await capture("biomass-"+good)
		pickup.cargo.clear()
		lorry.cargo.clear()
		sync_cargo()

	# Check every loose model on the same patch of cleared terrain.
	var goods:=["leather","plastic","broken_glass","wire","scrap","salvaged_plastic","hematite","sulfur","slag","sheet","tool","frame","vessel","moving_parts","fastener","piping","insulator","diesel","diesel@2","solvent","kerosene","bottled_water","milk","wine","beer","vinegar","carbonated_beverage","ultrapure_water","vegetable_oil","bottles","blunt_weapons"]
	goods.append_array(ELECTRICAL)
	goods.append_array(MACHINERY)
	goods.append_array(TEXTILES)
	goods.append_array(BIOMASS)
	app.yaw=0
	for page in ceili(goods.size()/15.0):
		var first:=w.ground_goods.size()
		for i in mini(15,goods.size()-page*15):
			var token:String=goods[i+page*15]
			w.drop_goods(w.Inventory.good(token),5,Vector2i(51+i%5,40+floori(i/5.0)),true,w.Inventory.grade(token))
			if page==0 and i==2:
				sync_cargo()
				app.camera_target=Vector3(105,0,80.5)
				app.distance=5.2
				app.tilt=0.63
				app._update_camera()
				await capture("loose-materials")
		sync_cargo()
		app.distance=9.7
		app.tilt=0.98
		app.camera_target=Vector3(107,0,82.5)
		app._update_camera()
		await capture("loose-goods-%d"%page)
		for i in range(first,w.ground_goods.size()): w.ground_goods[i].quantity=0
