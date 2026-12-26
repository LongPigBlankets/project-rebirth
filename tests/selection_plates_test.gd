extends SceneTree
## The plates around a selected building or settler, and setting a new building down.
const Oxide:=preload("res://scripts/oxide.gd")
var app
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	create_timer(50).timeout.connect(func(): push_error("Timed out"); quit(1))
	run.call_deferred()
func settle(frames:=3) -> void:
	for i in frames: await process_frame
func part(id:String) -> Node: return app.plates.find_child(id,true,false)
func publish() -> void: app.simulation.publish(); app._sync_snapshot()
func key(code:Key,early:=false) -> void:
	var event:=InputEventKey.new(); event.pressed=true; event.keycode=code; event.physical_keycode=code
	if early: app._input(event)
	else: app._unhandled_input(event)
func run() -> void:
	expect(range(1,7).map(func(g): return Oxide.roman(g))==["I","II","III","IV","V","VI"],"Grades are Roman numerals")
	expect(Oxide.grades("Need Iron G2, G1–G3 and G4+ for GAS")=="Need Iron II, I–III and IV+ for GAS","Text swaps every grade")
	root.size=Vector2i(1920,1080)
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0
	var w:WorldState=app.simulation._world
	w.research.cheat_unlock_all=true
	for s in w.settlers: w.assign(s,"Idle",-1)
	var shop=w.place_building("workshop",Vector2i(54,42),0,true)
	w.set_recipe(shop,"scrap_tools")
	var domain:String=Definitions.cached_recipe("workshop","scrap_tools").knowledge_domain
	w.settlers[3].skills[domain]=3; print("DOMAIN ",domain)
	expect(w.assign(w.settlers[0],"Work",shop.id),"Fixture worker assigned")
	publish(); app.view.refresh_buildings()
	expect(not app.building_panel.visible and not app.founders_panel.visible,"No panel is open to begin with")

	# A building.
	app._select("building",shop.id); await settle()
	for id in ["NamePlate","WorkersPlate","JobPlate","FactsPlate","PriorityPlate"]:
		var plate=part(id)
		expect(plate!=null and plate.is_visible_in_tree(),"A building shows its "+id)
		if plate!=null: expect(app.ui.get_global_rect().encloses(plate.get_global_rect()),id+" stays on screen (%s of %s)"%[plate.get_global_rect(),app.ui.size])
	expect(part("NamePlate").find_child("Grade",true,false).text=="I","Its grade is a Roman numeral")
	expect(part("Worker%d"%w.settlers[0].id)!=null,"Its worker is on the workers plate")
	expect(not app.building_panel.visible,"The full panel stays closed")
	app.toggle_details(); expect(app.building_panel.visible,"The mark opens the full panel")
	app.toggle_details(); expect(not app.building_panel.visible,"And closes it again")

	# Assigning somebody.
	app.plates.toggle_assign(); await settle()
	expect(part("Candidates")!=null,"The list of people opens")
	expect(app.plates.candidate==w.settlers[3].id,"The most skilled free settler is offered first (%s)"%[app.plates.candidates(app.state.get_building(shop.id)).slice(0,3).map(func(s): return [s.id,s.job,s.skills])])
	app.plates.assign_candidate(); await settle()
	expect(app.state.assigned_to(app.state.get_settler(w.settlers[3].id),shop.id),"Assign gives them the job")
	expect(part("Worker%d"%w.settlers[3].id)!=null,"And adds them to the plate")
	app.plates.toggle_assign(); await settle()
	app.plates.unassign(w.settlers[3].id); await settle()
	expect(not app.state.assigned_to(app.state.get_settler(w.settlers[3].id),shop.id),"Taking someone off works")
	app.plates.close_lists()

	# Changing the job.
	app.plates.toggle_jobs(); await settle()
	expect(part("Jobs")!=null,"The list of jobs opens")
	key(KEY_ESCAPE,true); await settle()
	expect(part("Jobs")==null and not app.game_menu.visible,"Escape closes the list, not the game")
	var other:=""
	for id in Definitions.BUILDING_TYPES.workshop.allowed_recipes:
		if id!="scrap_tools" and app.state.recipe_unlocked(id): other=id; break
	app.plates.choose_job(other); await settle()
	expect(app.state.get_building(shop.id).current_recipe==other,"Choosing a job sets it")

	# A settler.
	app._select("settler",w.settlers[1].id); await settle()
	for id in ["SettlerPlate","NeedsPlate","ConditionPlate","SkillPlate","PeopleStrip"]: expect(part(id)!=null,"A settler shows the "+id)
	expect(part("NamePlate")==null,"The building's plates are gone")
	app.plates.step(1); await settle()
	expect(app.selected_id==w.settlers[2].id,"The arrow goes to the next settler")
	app.deselect(); await settle()
	expect(not app.plates.visible and app.selected_kind.is_empty(),"The cross lets go of the selection")

	# Setting a building down.
	app._set_build_panel(true); app._begin_build("tent"); await settle()
	expect(app.plates.mode=="build" and part("SitePlate")!=null,"The site plate follows a new building")
	var tile:=Vector2i(-1,-1)
	for x in range(30,60):
		for y in range(30,60):
			if tile.x<0 and app.state.placement_error("tent",Vector2i(x,y),0).is_empty(): tile=Vector2i(x,y)
	if tile.x<0:
		w.stock.merge({"wood":500,"leather":500,"textile":500,"fastener":500,"brick":500,"iron":500},true); publish()
		for x in range(30,60):
			for y in range(30,60):
				if tile.x<0 and app.state.placement_error("tent",Vector2i(x,y),0).is_empty(): tile=Vector2i(x,y)
	expect(tile.x>=0,"There is room for a tent")
	var count:int=app.state.buildings.size()
	app.site_tile=tile; await settle()
	expect(app.state.buildings.size()==count,"Setting it down does not build it")
	app.rotate_site(); app.rotate_site(); app.rotate_site(); app.rotate_site()
	key(KEY_ENTER); await settle()
	expect(app.state.buildings.size()==count+1,"Enter builds it")
	app._begin_build("tent"); app.site_tile=tile; app.unpin_site()
	expect(app.site_tile==null and app.build_kind=="tent","The cross lifts it again")
	app._set_build_panel(false); await settle()
	expect(app.build_kind.is_empty() and app.plates.mode!="build","Closing Build puts it away")
	print("SELECTION_PLATES_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
