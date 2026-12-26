extends SceneTree
const T=preload("res://scripts/thermal_pipes.gd")
const Orders=preload("res://scripts/production_orders.gd")
const Row=preload("res://scripts/recipe_row.gd")
var failures:=0
var checks:=0

func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func part(w,kind:String,tile:Vector2i,rotation:int=0) -> BuildingData:
	var b:=BuildingData.new()
	b.kind=kind
	b.id=w.next_id
	w.next_id+=1
	b.tile=tile
	b.quarter_turns=rotation
	w.buildings.append(b)
	w.industry.dirty=true
	return b

func boundaries() -> void:
	for heat in range(5):
		for d in range(0,10002,2):
			var a:=T.state_at(heat,d)
			var fluid:="water" if d>=heat*1000+5000 else ("hot_water" if d>=heat*1000 else "steam")
			expect(a.fluid==fluid and a.heat==maxi(heat-floori(d/1000.),0),"Heat %d at %d m"%[heat,d])
			var first:=T.state_at(heat,d/2)
			expect(a==T.advance_range(first.range,d-d/2),"Continuous route")

func long_line() -> void:
	var w:=WorldState.new()
	var b:=part(w,"boiler",Vector2i(4510,20))
	T.add(b,"steam@2",2,4000)
	for j in 4500:
		var pipe:=part(w,"steam_pipe",Vector2i(4509-j,20))
		if j in [498,499,999,1499,1998,1999,4498,4499]:
			w.industry.rebuild(w)
			T.route(w,w.industry,b,true)
			var state:=T.state_at(4,(j+1)*2)
			var key:String="steam@2" if state.heat else state.fluid
			var lots:=T.batches(pipe,key)
			expect(lots.size()==1 and lots[0].range==state.range and lots[0].qty==2,"Extend to %d m"%((j+1)*2))
			T.route(w,w.industry,b,true)
			expect(T.batches(pipe,key)==lots,"Standing stock retains range")
	var total:=0.
	for item in w.buildings: total+=T.volume(item)
	expect(total==2,"Volume conservation")
	var hot:=part(w,"boiler",Vector2i(4510,2540))
	T.add(hot,"hot_water",1,0)
	for j in 2500: part(w,"hot_water_pipe",Vector2i(4511,2539-j),1)
	w.industry.rebuild(w)
	T.route(w,w.industry,hot,false)
	expect(w.buildings.back().inventory_buffers.get("water")==1,"Direct hot water cools at 5 km")

func working_route() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var b:=w.place_building("boiler",Vector2i(20,20),0,true)
	var worker:=SettlerData.new()
	worker.id=w.next_id
	w.next_id+=1
	worker.skills.mechanical=3
	w.settlers.append(worker)
	worker.position=Definitions.tile_center(b.work_tiles()[0])
	expect(w.assign(worker,"Work",b.id),"Operator")
	worker.path.clear()
	worker.position=Definitions.tile_center(worker.work_tile)
	expect(w.set_recipe(b,"order_steam_1_13d1a5a8f743"),"Select process steam")
	var elbow:=w.place_building("steam_pipe_elbow",Vector2i(19,20),2,true)
	expect(elbow!=null,"Place raised elbow")
	var sim:=SimulationSession.new(w)
	expect(sim.submit("steam_heat",{"building":b.id,"level":4}).ok,"Select superhigh heat")
	w.stock.water=4
	b.inventory_buffers.merge({"heat":1.,"heat@4":1.})
	b.progress=3599
	w._production_tick(b)
	expect(b.inventory_buffers["heat@4"]==0 and b.inventory_buffers.heat==1 and not w.production_state.has("steam"),"Attach heat once")
	w.industry.tick(w)
	expect(T.batches(elbow,"steam")==[{"qty":1.,"range":3998}],"Elbow counts 2 m")
	var file:="/private/tmp/rebirth-thermal-test.json"
	expect(w.save_to(file)==OK,"Save")
	var restored:=WorldState.load_from(file)
	expect(T.batches(restored.get_building(elbow.id),"steam")==T.batches(elbow,"steam"),"Range persists")
	var line:=part(w,"steam_pipe",Vector2i(19,21),1)
	var receiver:=part(w,"steam_engine",Vector2i(18,22))
	receiver.current_recipe="order_mechanical_power_1_3a721af4639f"
	line.enabled=false
	w.industry.tick(w)
	expect(T.volume(receiver)==0 and T.volume(elbow)==1,"Closed line")
	line.enabled=true
	w.industry.tick(w)
	var recipe:=Definitions.recipe_for(receiver.kind,receiver.current_recipe)
	expect(T.batches(receiver,"steam")==[{"qty":1.,"range":3996}],"Engine receives once across elbow")
	expect(Row.availability(w,receiver,recipe).ready,"Inspector sees local inlet")
	var choice:=Orders.plan(w,receiver,recipe)
	expect(choice.ok,"Engine can consume")
	Orders.spend(w,receiver,choice.items)
	w.production_state.steam=98
	expect(not Orders.plan(w,receiver,recipe).ok,"No remote steam")
	var bill:=[{"good":"steam","qty":1,"min_grade":1},{"good":"heat","qty":1,"min_grade":2}]
	T.add(receiver,"steam",1,1001)
	T.add(receiver,"steam",1,1000)
	expect(T.adjust_inputs(receiver,bill).size()==1,"G2 heat carried by steam")
	T.take(receiver,"steam",1)
	expect(T.adjust_inputs(receiver,bill).size()==2,"Low heat cannot pay for medium")
	expect(bill[1].qty==1,"Authored recipe unmodified")

func _init() -> void:
	boundaries()
	long_line()
	working_route()
	print("Thermal pipes · ",checks," checks, ",failures," failures")
	quit(int(failures>0))
