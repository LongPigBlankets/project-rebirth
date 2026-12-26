extends SceneTree
## What belts, troughs, channels and pipes carry: who hands goods to whom, at what rate, and what is seen of it.
const Lines:=preload("res://scripts/goods_lines.gd")
const View:=preload("res://scripts/goods_belt_view.gd")
const Trough:=preload("res://scripts/carbon_trough.gd")
const Channel:=preload("res://scripts/molten_channel.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func near(a:float,b:float) -> bool: return absf(a-b)<.01
func world() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock.clear(); return w
func put(w:WorldState,kind:String,at:Vector2i,turn:=0) -> BuildingData:
	if kind=="digsite": # Only placed beside the excavation, which is nowhere near.
		var dig:=BuildingData.new(); dig.kind=kind; dig.id=w.next_id; w.next_id+=1; dig.tile=at; dig.quarter_turns=turn; dig.hp=100; w.buildings.append(dig); w.industry.dirty=true; return dig
	var b=w.place_building(kind,at,turn,true); expect(b!=null,"Placed %s: %s"%[kind,w.placement_error(kind,at,turn,-1,true)]); return b
## A module turned and set so that this port opens `out` onto `tile`.
func facing(w:WorldState,kind:String,id:String,tile:Vector2i,out:Vector2i) -> BuildingData:
	for turn in 4:
		var b:=BuildingData.new(); b.kind=kind; b.quarter_turns=turn; b.tile=Vector2i.ZERO
		for p in w.Industry.ports(b):
			if p.id==id and p.direction==out: return put(w,kind,tile-p.cell-out,turn)
	return null
func outlet(b,id:String) -> Vector2i: return preload("res://scripts/industrial_modules.gd").outlet(b,id)
## Runs the network for some hours. Time moves so that lines take turns.
func run(w:WorldState,hours:float) -> void:
	for i in roundi(hours*3600./Definitions.TICK): w.elapsed+=Definitions.TICK; w.industry.tick(w)
func lay(w:WorldState,kind:String,points:Array) -> Array:
	var made:=[]
	for piece in preload("res://scripts/conveyor_route.gd").laid(w,kind,points): made.append(put(w,piece.kind,piece.tile,piece.turn))
	w.industry.dirty=true
	return made
## A Cooling with steel waiting at its outlet and a Palletised Storage at the far end of a belt.
func works(kind:="flat_conveyor_g1_single") -> Dictionary:
	var w:=world(); var cooling:=put(w,"cooling",Vector2i(50,100)); var start:=outlet(cooling,"steel")
	var store:=put(w,"pallet_store_g1",start+Vector2i(6,4)); var end:=outlet(store,"goods_in")
	var belts:=lay(w,kind,[start,Vector2i(start.x,end.y),end])
	return {"w":w,"cooling":cooling,"store":store,"belts":belts,"start":start}
func steel_line() -> void:
	var f:=works(); var w:WorldState=f.w
	expect(f.belts.size()>=3 and f.belts.any(func(b): return b.kind.ends_with("_corner")),"The belt runs down and turns to the store: %d"%f.belts.size())
	w.industry.rebuild(w); var lines:Array=w.industry.goods.lines
	expect(lines.size()==1 and lines[0].from==f.cooling.id and lines[0].to==f.store.id and lines[0].via.size()==f.belts.size(),"One line joins them: %s"%[lines])
	expect(Lines.hand_over(w,w.industry,f.cooling,"steel","steel",45.,1),"The outlet hands its steel to the belt")
	run(w,1.)
	expect(near(w.stock.get("steel",0.),30.),"30 in the first hour: %s"%w.stock.get("steel",0.))
	expect(f.belts.all(func(b): return b.status=="Carrying Steel · up to 30 an hour"),"Every piece says so: %s"%[f.belts.map(func(b): return b.status)])
	run(w,1.); expect(near(w.stock.steel,45.) and near(Lines.waiting(f.cooling,"steel"),0.),"And the rest in the second: %s"%w.stock.steel)
	run(w,1.); expect(f.belts[0].status=="Connected · empty" and not f.belts[0].stats.has("line"),"Then it stands empty: "+f.belts[0].status)
	f.cooling.inventory_buffers.steel=Lines.TRAY; expect(Lines.jammed(f.cooling,"steel"),"The outlet holds only so much")
	# Goods still waiting when the belt goes are set down for a hauler.
	w.buildings.erase(f.belts[1]); w.industry.dirty=true; w.industry.tick(w)
	expect(w.ground_goods.any(func(p): return p.good=="steel" and p.quantity==60) and near(Lines.waiting(f.cooling,"steel"),0.),"Without the belt it is set down: %s"%[w.ground_goods])
	expect(not Lines.hand_over(w,w.industry,f.cooling,"steel","steel",1.,1),"And nothing more is handed over")
	# A damaged store takes nothing.
	f=works(); f.store.hp=0; f.w.industry.rebuild(f.w); expect(not Lines.hand_over(f.w,f.w.industry,f.cooling,"steel","steel",6.,1),"A ruined store takes nothing")
func grades() -> void:
	for g in 4:
		var f:=works("flat_conveyor_g%d_single"%(g+1)); f.w.industry.rebuild(f.w); f.cooling.inventory_buffers.steel=999.; run(f.w,1.)
		expect(near(f.w.stock.get("steel",0.),Lines.RATE[g]),"Grade %d carries %d an hour: %s"%[g+1,Lines.RATE[g],f.w.stock.get("steel",0.)])
	expect(Lines.rate("flat_conveyor_g1_double_corner")==60. and Lines.rate("molten_channel_g1_half")==30. and Lines.rate("water_pipe")==30.,"Paired twice, channel and pipe 30")
## A store standing against the outlet needs no belt.
func touching() -> void:
	var w:=world(); var cooling:=put(w,"cooling",Vector2i(50,100)); var at:=outlet(cooling,"steel"); var joined=null
	for turn in 4:
		var b:=BuildingData.new(); b.kind="pallet_store_g1"; b.quarter_turns=turn; b.tile=Vector2i.ZERO
		for p in w.Industry.ports(b):
			if p.id=="goods_in" and p.direction==Vector2i(0,-1): joined=put(w,"pallet_store_g1",at-p.cell,turn)
	w.industry.rebuild(w); expect(joined!=null and w.industry.goods.lines.size()==1 and w.industry.goods.lines[0].via.is_empty(),"Outlet to inlet, no belt needed")
	cooling.inventory_buffers.steel=50.; run(w,1.); expect(near(w.stock.get("steel",0.),30.),"At the same 30 an hour: %s"%w.stock.get("steel",0.))
## Ore from a dig site to a loose store, and on to a furnace.
func loose() -> void:
	var w:=world(); var dig:=put(w,"digsite",Vector2i(60,100)); var start:=outlet(dig,"ore")
	var store:=put(w,"loose_store_g1",start+Vector2i(5,5)); var end:=outlet(store,"loose_in"); var belts:=lay(w,"flat_conveyor_g1_single",[start,Vector2i(start.x,end.y),end])
	w.industry.rebuild(w); expect(w.industry.goods.lines.size()==1 and w.industry.goods.pieces[belts[0].id].loose,"Ore runs in a trough")
	expect(Lines.hand_over(w,w.industry,dig,"ore","hematite",40.),"The dig site hands over its ore"); run(w,1.)
	expect(near(w.stock.get("hematite",0.),30.),"30 an hour: %s"%w.stock.get("hematite",0.))
	expect(preload("res://scripts/loose_store.gd").good(store)=="hematite" and store.stats.has("loose_good"),"A store with no good chosen takes up the one that arrives")
	expect(belts.all(func(b): return b.stats.flow=="hematite" and b.stats.trough.size()==2) and "" not in belts[0].stats.trough,"The trough shows ore: %s"%[belts[0].stats])
	run(w,1.); expect(belts[0].stats.flow=="" and belts[0].stats.trough.size()==2,"It stays a trough when empty")
	store.stats.loose_good="coal"; expect(not Lines.hand_over(w,w.industry,dig,"ore","hematite",1.),"A coal store takes no ore")
	expect(Lines.docks({"kind":"in","transport":"bulk","height":.8}) and not Lines.docks({"kind":"in","transport":"bulk","height":.8},true),"A paired belt has no boards for loose goods")
	expect(not Lines.docks({"kind":"in","transport":"bulk","height":1.3}),"No belt climbs to a high inlet")
	# The furnace's ore belt starts at its south edge, left of the door.
	w=world(); var furnace:=put(w,"furnace",Vector2i(60,100)); start=outlet(furnace,"ore"); dig=facing(w,"digsite","ore",start+Vector2i(0,3),Vector2i(0,-1)); lay(w,"flat_conveyor_g1_single",[start+Vector2i(0,3),start])
	w.set_recipe(furnace,"preheat_hematite"); w.industry.rebuild(w); expect(w.industry.goods.lines.size()==1,"A dig site feeds a furnace")
	expect(Lines.accepts(furnace,"hematite") and not Lines.accepts(furnace,"steel"),"Which takes what its recipe needs")
	Lines.hand_over(w,w.industry,dig,"ore","hematite",10.); run(w,1.); expect(near(w.stock.get("hematite",0.),10.),"Ore reaches the furnace")
## Spare carbon goes to a store, but a chamber comes first.
func carbon() -> void:
	var w:=world(); var source:=facing(w,"carbon_feeder","carbon",Vector2i(70,110),Vector2i(1,0)); facing(w,"loose_store_g1","loose_in",Vector2i(74,110),Vector2i(-1,0))
	var belts:=lay(w,"flat_conveyor_g1_single",[Vector2i(70,110),Vector2i(74,110)])
	w.industry.rebuild(w); expect(w.industry.goods.lines.size()==1,"A Carbon Source and a store: %s"%[w.industry.goods.lines]); source.inventory_buffers.carbon=6.; run(w,.25)
	expect(near(w.stock.get("carbon",0.),6.) and belts.all(func(b): return b.stats.flow=="carbon"),"Its carbon goes to the store: %s %s"%[w.stock,belts[0].status])
## Two outlets on one belt share its rate.
func shared() -> void:
	var w:=world(); var tee:=Vector2i(70,110); var merge:=put(w,"flat_conveyor_g1_single_merge",tee); var side:=Channel.openings(merge)[2]
	var a:=facing(w,"digsite","ore",tee,Vector2i(0,1)); var b:=facing(w,"digsite","ore",tee,-side); facing(w,"loose_store_g1","loose_in",tee,Vector2i(0,-1))
	w.industry.rebuild(w); expect(w.industry.goods.lines.size()==2,"Both join the store: %s"%[w.industry.goods.lines.size()])
	a.inventory_buffers.hematite=60.; b.inventory_buffers.hematite=60.; run(w,2.)
	expect(near(w.stock.get("hematite",0.),60.),"Together they get 30 an hour: %s"%w.stock.get("hematite",0.))
	expect(absf(Lines.waiting(a,"ore")-Lines.waiting(b,"ore"))<=6.,"Shared out: %s and %s"%[Lines.waiting(a,"ore"),Lines.waiting(b,"ore")])
## Metal is drawn by the batch, up to 30 an hour.
func metal() -> void:
	var w:=world(); var chamber:=put(w,"process_chamber",Vector2i(60,114)); var furnace:=preload("res://tests/steel_line.gd").iron(w,chamber.tile,24.); w.industry.rebuild(w)
	var draw:=func(n:float) -> bool:
		var shares:=Lines.pull(w.industry,chamber,"molten_iron",[furnace],"molten_hematite",n)
		if shares.is_empty(): return false
		Lines.spend(w.industry,chamber,"molten_iron",shares,"molten_hematite"); furnace.inventory_buffers.molten_hematite=24.; return true
	expect(draw.call(12.) and draw.call(12.) and not draw.call(12.),"Two batches of 12 at once, not three")
	run(w,.3); expect(draw.call(12.),"And another once 6 more have had time to pass")
## Pallets ride from edge to edge, and leave one piece where they enter the next.
func riding() -> void:
	for kind in ["flat_conveyor_g1_single","flat_conveyor_g1_single_half","flat_conveyor_g1_single_corner","flat_conveyor_g1_single_merge","flat_conveyor_g1_double","flat_conveyor_g1_double_corner"]:
		var ways:Array=Trough.OUT[Trough.shape(kind)]; var half:=View.reach(kind)
		for i in ways.size():
			for j in ways.size():
				if i==j: continue
				var from:=View.place(ways[i],ways[j],half,0.,0.); var to:=View.place(ways[i],ways[j],half,1.,0.)
				expect(from.origin.distance_to(ways[i]*half+Vector3.UP*View.DECK)<.001 and to.origin.distance_to(ways[j]*half+Vector3.UP*View.DECK)<.001,"%s %d to %d runs edge to edge"%[kind,i,j])
				expect(from.basis.z.normalized().distance_to(-ways[i])<.001 and to.basis.z.normalized().distance_to(ways[j])<.001,"%s %d to %d faces ahead"%[kind,i,j])
		var node:=preload("res://scripts/conveyor_runs.gd").create(kind,""); var b:=BuildingData.new(); b.kind=kind; b.stats={"line":{"good":"steel","way":[1,0]}}
		View.sync(node,b,1.); var rides:=node.get_node("Riding"); var before:Vector3=rides.get_child(0).position; View.sync(node,b,1.)
		expect(rides.get_child_count()==roundi(half)*(2 if "_double" in kind else 1) and before.distance_to(rides.get_child(0).position)>.1,"%s carries pallets that move"%kind)
		View.sync(node,b,0.); before=rides.get_child(0).position; View.sync(node,b,0.); expect(before==rides.get_child(0).position,"And stop on pause")
		b.stats.erase("line"); View.sync(node,b,1.); expect(node.get_node_or_null("Riding")==null,"Nothing rides an empty belt"); node.free()
func _init() -> void:
	steel_line(); grades(); touching(); loose(); carbon(); shared(); metal(); riding()
	print("GOODS_LINES_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
