extends SceneTree
## Recovery by Mechanics level, scrap weight, grades, access rules and reloads.
const Frontier=preload("res://scripts/frontier.gd")
const Factory=preload("res://scripts/factory_salvage.gd")
const Dismantling=preload("res://scripts/dismantling.gd")
const Station=preload("res://scripts/substation.gd")
const SAVE:="res://test-results/dismantling.json"
var checks:=0
var failures:=0

func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func weight(stock:Dictionary) -> float:
	var n:=0.0
	for token in stock: n+=stock[token]*Definitions.unit_weight(Dismantling.Inventory.good(token))
	return n

func _init() -> void:
	run.call_deferred()

func run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results")
	for good in Dismantling.SCRAP:
		check(Definitions.GOODS.has(good),"Known equipment "+good)
		var share:=0.0
		for output in Dismantling.SCRAP[good]:
			check(Definitions.GOODS.has(output) and Definitions.can_transport(output,"pickup"),"Scrap can be hauled "+output)
			share+=Dismantling.SCRAP[good][output]
		check(is_equal_approx(share,1.0),"Scrap shares add up "+good)
	var sites:=Frontier.SALVAGE_SITES.values()
	sites.append(Station.lorry_site(Station.fresh()))
	for site in sites:
		for section in site.stock:
			var initial:Dictionary=site.stock[section]
			var last:=-1
			for rank in 6:
				var result:=Dismantling.strip(initial,rank)
				var kept:=Dismantling.equipment(result)
				check(kept>=last,"Better mechanics never recover less")
				last=kept
				check(absf(weight(result)-weight(initial))<=3.0,"Weight kept %s %s L%d"%[site.title,section,rank])
				if rank==0: check(kept==0,"Unskilled crews get scrap only")
				if rank==5: check(result==initial,"An L5 mechanic recovers everything")
	var pipes:=Dismantling.strip({"piping@4":100,"diesel":10},3)
	check(pipes=={"piping@4":65,"diesel":10,"alloy_scrap":35},"L3 keeps 65% at the original grade")

	var w:=WorldState.new()
	w.create_map(42)
	w.needs_enabled=false
	var session:=SimulationSession.new(w)
	var site:Dictionary=Frontier.FACTORIES[Frontier.Refinery.ID]
	var novice:=w.settlers[2]
	var expert:=w.settlers[0]
	for person in w.settlers: person.skills.mechanical=0
	expert.skills.mechanical=3
	w._empty_hands(novice)
	var door:=Factory.door(site,"columns")
	novice.position=Definitions.tile_center(door)
	expert.position=Definitions.tile_center(door+Vector2i(0,40))
	var order:={"ruin":site.id,"section":"columns","settler":novice.id}
	check(not session.submit("factory_dismantle",order).ok,"Survey before dismantling")
	w.frontier[site.surveys].assign(site.stock.keys())
	var pick:={"ruin":site.id,"section":"columns","settler":novice.id,"good":"piping@4"}
	check(not session.submit("factory_collect",pick).ok,"Installed pipes stay put")
	check(not session.submit("factory_dismantle",{"ruin":site.id,"section":"tanks","settler":novice.id}).ok,"Nothing to dismantle in the tanks")
	# An expert 80 m away does not help. Another section shows the unskilled result.
	novice.position=Definitions.tile_center(Factory.door(site,"electrical"))
	check(session.submit("factory_dismantle",{"ruin":site.id,"section":"electrical","settler":novice.id}).ok,"Anyone can dismantle")
	var ruined:Dictionary=w.frontier.refinery_stock.electrical
	check(Dismantling.equipment(ruined)==0 and ruined.alloy_scrap==1500 and ruined.e_waste==500,"Unskilled dismantling leaves scrap "+str(ruined))
	novice.position=Definitions.tile_center(door)
	expert.position=Definitions.tile_center(door+Vector2i(0,2))
	var done:=session.submit("factory_dismantle",order)
	check(done.ok and expert.display_name in done.message,"The best mechanic present leads · "+str(done.message))
	var columns:Dictionary=w.frontier.refinery_stock.columns
	check(columns["piping@4"]==65 and columns["piping@2"]==455 and columns["vessel@4"]==5 and columns.kerosene==2000,"Grades survive "+str(columns))
	check(not session.submit("factory_dismantle",order).ok,"A section is dismantled once")
	check(session.submit("factory_collect",pick).ok and novice.carried_good=="piping" and novice.carried_grade==4,"Anyone can carry intact G4 pipe")
	check(session.save_to(SAVE)==OK and session.load_from(SAVE),"Save and reload")
	w=session._world
	check(w.frontier.refinery_stock.columns==columns and w.frontier.refinery_stock.electrical==ruined,"Results survive a reload")
	check(Factory.dismantled(site,w.frontier).size()==2 and Factory.locked(site,w.frontier,"maintenance","motor@3"),"Other sections stay locked")
	check(session.snapshot.frontier.dismantled==w.frontier.dismantled,"Published to the interface")
	var lorry:=Station.lorry_site(w.frontier.station)
	w.frontier.station.lorry.surveyed.append("vehicle")
	novice=w.settlers[2]
	w._empty_hands(novice)
	novice.position=Definitions.tile_center(Factory.door(lorry,"vehicle"))
	for person in w.settlers:
		if person!=novice: person.position=Definitions.tile_center(w.depot)
	check(session.submit("factory_dismantle",{"ruin":Station.LORRY_ID,"section":"vehicle","settler":novice.id}).ok,"Dismantle the station lorry")
	var remains:Dictionary=w.frontier.station.lorry.stock.vehicle
	check(remains.wire==0 and remains.alloy_scrap==8 and remains.e_waste==4,"Lorry scrap "+str(remains))
	check(session.save_to(SAVE)==OK and session.load_from(SAVE),"Reload the lorry")
	check(session._world.frontier.station.lorry.stock.vehicle==remains,"Lorry scrap survives a reload")
	DirAccess.remove_absolute(SAVE)
	print("DISMANTLING_TEST ",checks," checks, ",failures," failures")
	quit(1 if failures else 0)
