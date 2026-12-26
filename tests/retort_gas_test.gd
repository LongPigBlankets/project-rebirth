extends SceneTree

const Gas=preload("res://scripts/retort_gas.gd")
const Row=preload("res://scripts/recipe_row.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
var checks:=0
var failures:=0

func expect(ok:bool,why:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		if failures<12: push_error(why)

func staff(w,b) -> void:
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	for tile in b.work_tiles():
		if w.walkable(tile):
			s.position=Definitions.tile_center(tile)
			break
	w.settlers.append(s)
	expect(w.assign(s,"Work",b.id),"Assign "+b.kind)
	s.position=Definitions.tile_center(s.work_tile)
	s.path.clear()

func finish(w,b) -> void:
	b.progress=Definitions.RECIPES[b.current_recipe].duration-1
	w._production_tick(b)

func alignments() -> void:
	for kind in Gas.RETORTS:
		var b:=BuildingData.new()
		b.kind=kind
		b.tile=Vector2i(40,40)
		for rotation in 4:
			b.quarter_turns=rotation
			for dest in Gas.CONDENSERS+Gas.BURNERS:
				var site:=Gas.receiver_site(b,dest)
				expect(site!=null,"Preview "+dest)
				if site==null: continue
				var output:=preload("res://tests/process_fixture.gd").socket(b,"gas_out")
				var input:=preload("res://tests/process_fixture.gd").socket(site,Gas.inlet(dest))
				expect(Modules.ports_match(output,input) and input.position.distance_to(output.position)<.001,"Ports meet "+kind+" "+dest)
				expect(not Rect2i(b.tile,b.footprint()).intersects(Rect2i(site.tile,site.footprint())),"Clear plots")

func exercise(producer:String,kind:String) -> void:
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	w.needs_enabled=false
	var b:=w.place_building(producer,Vector2i(40,40),0,true)
	var site:=Gas.receiver_site(b,kind)
	var receiver:=w.place_building(kind,site.tile,site.quarter_turns,true)
	expect(receiver!=null,"Place "+kind)
	if receiver==null:return
	var burn:=kind in Gas.BURNERS
	if burn: expect(w.set_recipe(receiver,"order_burn_retort_gas"),"Select burner")
	expect(b.current_recipe=="order_retort_gas","Retort default")
	var r:Dictionary=Definitions.RECIPES[receiver.current_recipe]
	expect(r.production.get("retort")==("burn" if burn else "condense"),"Receiver order "+kind)
	staff(w,b)
	staff(w,receiver)
	w.stock={"coal@2":12,"water":0,"retort_gas":500}
	w.production_state={"retort_gas":500}
	b.inventory_buffers.heat=6.; receiver.inventory_buffers.erase("heat")
	finish(w,receiver)
	expect(receiver.batches==0 and not Row.availability(w,receiver,r).ready,"Remote stock cannot substitute")
	for i in 4: finish(w,b)
	expect(Gas.amount(b)==8 and w.stock["coal@2"]==4 and b.inventory_buffers.heat==2,"Retort runs alone until full")
	finish(w,b)
	expect(b.batches==4 and w.stock["coal@2"]==4 and b.inventory_buffers.heat==2 and b.status.contains("full"),"Full outlet pauses without spending")
	if not burn:
		finish(w,receiver)
		expect(receiver.batches==0 and Gas.amount(b)==8,"Condenser needs water")
	w.stock.water=2
	b.enabled=false
	finish(w,receiver)
	expect(receiver.batches==0 and Gas.amount(b)==8,"Offline source")
	b.enabled=true
	receiver.quarter_turns=(site.quarter_turns+2)%4
	w.industry.dirty=true
	finish(w,receiver)
	expect(receiver.batches==0 and not Row.availability(w,receiver,r).ready,"Disconnected")
	receiver.quarter_turns=site.quarter_turns
	w.industry.dirty=true
	var session:=SimulationSession.new(w)
	session.publish()
	var visible=session.snapshot.get_building(receiver.id)
	var state:=Row.availability(session.snapshot,visible,r)
	expect(state.ready and state.inputs[0].have==8 and state.inputs[0].source=="Connected retort buffer","Snapshot reads gas from its neighbour")
	expect(Gas.summary(session.snapshot,visible).contains("8 / 8"),"Show level in receiver")
	finish(w,receiver)
	expect(receiver.batches==1 and Gas.amount(b)==6,"Draw only one batch "+kind+" "+receiver.status)
	expect(w.stock.retort_gas==500 and w.production_state.retort_gas==500,"No global exchange")
	expect(w.stock.water==(2 if burn else 1) and b.inventory_buffers.heat==2 and Inventory.quantity(receiver.inventory_buffers,"heat")==(2 if burn else 0),"Exclusive inputs and heat")
	for product in ["tar","ammonia_liquor","fuel_gas"]:
		expect(Inventory.quantity(w.stock,product)==(0 if burn else 1),"Exclusive product "+product)
	finish(w,b)
	expect(Gas.amount(b)==8 and b.batches==5,"Space reopens upstream")
	if producer=="retort" and kind=="condenser":
		var path:="user://retort-gas.json"
		expect(w.save_to(path)==OK,"Save")
		var loaded:=WorldState.load_from(path)
		expect(Gas.amount(loaded.get_building(b.id))==8,"Persist gas")
		expect(Gas.source(loaded,loaded.get_building(receiver.id))==loaded.get_building(b.id),"Restore connection")

func live_preview() -> void:
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	w.needs_enabled=false
	var b:=w.place_building("brick_retort",Vector2i(35,35),1,true)
	var app:=preload("res://scripts/main.gd").new()
	app.simulation=SimulationSession.new(w)
	app.simulation.publish()
	app.view=WorldView.new()
	app.view.preview=Node3D.new()
	app.inspector=VBoxContainer.new()
	app._recipe_controls(app.state.get_building(b.id))
	var buttons:=app.inspector.find_children("*","Button",true,false)
	var previews:=0
	for button in buttons:
		if not button.text.begins_with("Preview "):continue
		button.pressed.emit()
		var expected:="burner_g1" if button.text.ends_with("burner") else "condenser"
		expect(app.build_kind==expected and app.retort_preview!=null,"Correct preview "+expected)
		expect(w.buildings.size()==1 and app.build_rotation==app.retort_preview.quarter_turns,"Preview only")
		app._cancel_build()
		expect(app.retort_preview==null and app.build_kind.is_empty(),"Cancel preview")
		previews+=1
	expect(previews==2,"Both gas destinations visible")
	app.inspector.free()
	app.camera_controller.camera.free()
	app.camera_controller.free()
	app.view.operations.free()
	app.view.preview.free()
	app.view.free()
	app.free()
	var site:=Gas.receiver_site(b,"burner_g1")
	var burner:=w.place_building(site.kind,site.tile,site.quarter_turns,true)
	expect(w.set_recipe(burner,"order_burn_retort_gas"),"Select live gas route")
	staff(w,b)
	staff(w,burner)
	w.stock={"coal@2":2}
	b.inventory_buffers.heat=1.
	b.progress=3599
	w.advance(Definitions.TICK)
	expect(b.batches==1 and Gas.amount(b)==2 and burner.batches==0,"Separate scheduler clocks")
	burner.progress=3599
	w.advance(Definitions.TICK)
	expect(burner.batches==1 and Gas.amount(b)==0 and burner.inventory_buffers.heat==2,"Scheduled transfer and combustion")

func _init() -> void:
	call_deferred("run")

func run() -> void:
	var icons=preload("res://scripts/good_icons.gd")
	var art=icons.installed("retort_gas")
	expect(art!=null and art!=icons.installed("coal_gas"),"Independent installed Retort Gas icon")
	live_preview()
	expect(Definitions.can_transport("retort_gas","building_connection"),"Local transfer")
	for method in ["cart","lorry","pickup","pipe","settler","wheelbarrow","conveyor"]:
		expect(not Definitions.can_transport("retort_gas",method),"No remote delivery via "+method)
	alignments()
	for producer in Gas.RETORTS:
		for k in Gas.CONDENSERS+Gas.BURNERS:
			exercise(producer,k)
	print("RETORT_GAS_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
