extends SceneTree
const Books=preload("res://scripts/workshop_manuals.gd")
const Skills=preload("res://scripts/skill_progression.gd")
var failures:=0
var checks:=0
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func worker(w) -> SettlerData:
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	w.settlers.append(s)
	return s

func practice(w,s,amount:float,others:Array=[]) -> void:
	for person in [s]+others: Skills.record(w,person,"mechanical",amount*3600)
	if w._core==null: Skills.finish_tick(w)
	else: w._core.practice(w,Skills)

func progression(native:bool) -> void:
	var w:=WorldState.new()
	if native: w.native_world()
	var s:=worker(w)
	var peer:=worker(w)
	var expert:=worker(w)
	for rank in 5:
		var target:float=[160,320,480,800,1200][rank]
		practice(w,s,target-1)
		Skills.midnight(w)
		check(Skills.level(s,"mechanical")==rank,"No early award at L%d"%rank)
		practice(w,s,1)
		check(Skills.progress(s,"mechanical")==1 and Skills.level(s,"mechanical")==rank,"Await midnight")
		Skills.midnight(w)
		check(Skills.level(s,"mechanical")==rank+1,"Promotion to L%d"%(rank+1))
		check(Skills.multiplier(s,"mechanical")==[1.1,1.2,1.3,1.6,2.0][rank],"Productivity L%d"%(rank+1))
	practice(w,s,1)
	check(not s.skill_practice.has("mechanical"),"Master stops accumulating hours")
	practice(w,peer,1,[expert,s])
	check(is_equal_approx(Skills.hours(peer,"mechanical"),3.5),"Best mentor wins")
	peer.position=Vector3(50,0,50)
	expert.position=Vector3(100,0,100)
	expert.skills.mechanical=2
	peer.workplace_id=10
	expert.workplace_id=10
	practice(w,peer,1,[s,expert])
	check(is_equal_approx(Skills.hours(peer,"mechanical"),6.5),"Same workplace spans more than 10 metres")
	check(expert.practice_mode.mechanical=="solo","Lower colleagues give no bonus")
	peer.workplace_id=-1
	practice(w,peer,154)
	Skills.midnight(w)
	check(is_equal_approx(Skills.hours(peer,"mechanical"),0.5),"Excess practice retained")
	var restored:=SettlerData.from_dict(peer.to_dict())
	check(is_equal_approx(Skills.hours(restored,"mechanical"),0.5),"Credit retained after save")
	var snapshot:=WorldSnapshot.new(w)
	check(snapshot.get_pose(peer.id).skills.mechanical==1,"Skill in roster pose")
	peer.skills.mechanical=3
	peer.changed_data()
	var updated:=WorldSnapshot.new(w,null,snapshot)
	check(updated.get_pose(peer.id).skills.mechanical==3 and snapshot.get_pose(peer.id).skills.mechanical==1,"New roster retains old snapshot")

func recover(w,id:int) -> void:
	var s=w.settlers[2]
	var site:Dictionary=w.Frontier.FACTORIES.get(id,{})
	s.work_tile=w.Frontier.ruin_approach(id) if site.is_empty() else w.Frontier.Factory.door(site,site.stock.keys()[0])
	s.position=Definitions.tile_center(s.work_tile)
	s.job="ExploreRuin"
	w.frontier._recover_on_arrival(w,s)
	check(Books.searched(w,id),"Successfully surveyed ruin %d"%id)

func manufacture(w,b) -> void:
	var s=worker(w)
	s.position=Definitions.tile_center(b.work_tiles()[0])
	s.workplace_id=b.id
	s.job="Work"
	for id in Definitions.RECIPES:
		if id.begins_with("order_communications_equipment_3_"): b.current_recipe=id
	var recipe:=Definitions.cached_recipe(b.kind,b.current_recipe)
	for line in recipe.consumes:
		var pool:Dictionary=w.production_state if line.good in w.Production.FLOWS else w.stock
		w.Inventory.add(pool,line.good,line.qty,line.min_grade)
	b.progress=recipe.duration-1
	w._lookup.index_crews(w.settlers)
	w._production_tick(b)
	check(b.batches==1,"G3 Communications Equipment recipe completed · "+b.status)

func manuals() -> void:
	var w:=WorldState.new()
	w.create_map(731)
	w.needs_enabled=false
	for domain in Books.SUBJECTS:
		var sites:=Books.sites(w,domain)
		check(sites.size()==8 and sites==Books.sites(w,domain),"Eight seeded caches for "+domain)
		var seen:={}
		for id in sites:
			check(w.Frontier.RUINS.has(id) and not seen.has(id),"Distinct location for "+domain)
			seen[id]=true
	var ids:=Books.sites(w,"mechanical")
	recover(w,ids[0])
	var entry:Dictionary=Books.library(w).mechanical
	check(entry.host==-1 and Books.complete(entry,1) and not Books.complete(entry,5),"L1 and partial L5 before workshop")
	var a:=w.place_building("workshop",Vector2i(40,40),0,true)
	var b:=w.place_building("workshop",Vector2i(20,20),0,true)
	check(entry.host==a.id,"First workshop receives archived manuals")
	var s=w.settlers[5]
	s.position=a.world_position()+Vector3.RIGHT*20
	check(Books.applies(w,s.position,"mechanical",1),"Exactly 20 metres included")
	check(not Books.applies(w,s.position+Vector3.RIGHT*0.01,"mechanical",1),"Outside 20 metres")
	check(not Books.applies(w,s.position,"mechanical",2),"No bonus from other editions")
	a.enabled=false
	check(not Books.applies(w,s.position,"mechanical",1),"Disabled workshop")
	a.enabled=true
	var mentor=w.settlers[0]
	mentor.position=s.position
	practice(w,s,35,[mentor])
	check(is_equal_approx(Skills.progress(s,"mechanical"),35.0/36.0),"Mentor plus complete L1 set")
	practice(w,s,1,[mentor])
	Skills.midnight(w)
	check(s.skills.mechanical==1,"36 hours with mentor and book")
	for i in range(1,7): recover(w,ids[i])
	check(not Books.complete(entry,5),"Seven sites leave a volume missing")
	recover(w,ids[7])
	for rank in range(1,6): check(Books.complete(entry,rank),"Complete L%d collection"%rank)
	var session:=SimulationSession.new(w)
	session.publish()
	check(session.submit("host_manuals",{"domain":"mechanical","building":b.id}).ok,"Move library")
	check(Books.applies(session.snapshot,b.world_position(),"mechanical",5),"New host in snapshot")
	check(not Books.applies(w,a.world_position(),"mechanical",5),"Only new host teaches")
	w.record_product("communications_equipment",120,3)
	w._deliver_product(a,{"good":"communications_equipment","grade":2},120)
	w._deliver_product(a,{"good":"communications_equipment","grade":4},99)
	check(not Books.shared(w),"Exclude acquisitions and lower grades")
	var assembly:=BuildingData.new()
	assembly.id=w.next_id
	w.next_id+=1
	assembly.kind="assembly_g3"
	assembly.tile=Vector2i(60,60)
	w.buildings.append(assembly)
	manufacture(w,assembly)
	check(Books.shared(w) and Books.applies(w,a.world_position(),"mechanical",5),"G3 and G4 together unlock sharing")
	check(not Books.applies(w,Vector3(200,0,150),"mechanical",5),"Shared bonus stays local")
	b.enabled=false
	check(Books.applies(w,a.world_position(),"mechanical",5) and not Books.applies(w,b.world_position(),"mechanical",5),"Shared copy survives host shutdown")
	b.enabled=true
	s.position=a.world_position()
	practice(w,s,96)
	check(is_equal_approx(Skills.progress(s,"mechanical"),0.5),"Shared L2 bonus")
	check(Skills.describe(s,w).contains("manual −40%"),"Inspector shows active bonus")
	var path:="/private/tmp/rebirth-training-%d.json"%Time.get_ticks_usec()
	check(w.save_to(path)==OK,"Save training")
	var restored:=WorldState.load_from(path)
	check(Books.shared(restored) and Books.library(restored)==Books.library(w),"Save retains books and network")
	check(Books.sites(restored,"mechanical")==ids,"Seeded sites remain stable")
	check(is_equal_approx(Skills.progress(restored.get_settler(s.id),"mechanical"),0.5),"Manual progress retained")
	check(Books.applies(restored,a.world_position(),"mechanical",5),"Restored network works")

func inspectors() -> void:
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.set_process(false)
	await process_frame
	var w:WorldState=app.simulation._world
	var id:int=Books.sites(w,"mechanical")[0]
	app._select("ruin",id)
	check(app.inspector.get_node("ManualCache").text.contains("Survey"),"Unopened cache hides details")
	recover(w,id)
	var shop:=w.place_building("workshop",Vector2i(40,40),0,true)
	w.settlers[5].position=shop.world_position()
	app.simulation.publish()
	app._sync_snapshot()
	app._refresh_live_details()
	check(app.inspector.get_node("ManualCache").text.contains("Mechanics Manual · L1 · Volume 1"),"Recovered volume label")
	app._select("building",shop.id)
	var panel=app.inspector.get_node("WorkshopManuals")
	check(panel.details.text.contains("L1 · Complete") and panel.details.text.contains("L2 · Missing"),"Workshop editions")
	check(panel.picker.get_item_text(panel.picker.selected).contains("2/15"),"Recovered volume count")
	check(panel.network.text.contains("20 m") and panel.network.text.contains("0/100"),"Workshop range and network counter")
	app._select("settler",w.settlers[5].id)
	check(app.skills_label.text.contains("manual −40%"),"Settler bonus label")
	app.queue_free()
	for i in 5: await process_frame

func _init() -> void: run.call_deferred()
func run() -> void:
	progression(false)
	progression(true)
	manuals()
	await inspectors()
	print("WORKSHOP_MANUALS_TEST: %d checks, %d failures"%[checks,failures])
	quit(int(failures>0))
