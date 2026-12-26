extends SceneTree
## The conveyor splitter: how it shares goods between its ways out, what shuts one, and what it looks like at work.
const Lines:=preload("res://scripts/goods_lines.gd")
const Splitter:=preload("res://scripts/conveyor_splitter.gd")
const Channel:=preload("res://scripts/molten_channel.gd")
const Route:=preload("res://scripts/conveyor_route.gd")
const View:=preload("res://scripts/goods_belt_view.gd")
const Trough:=preload("res://scripts/carbon_trough.gd")
const KIND:="flat_conveyor_g1_single_splitter"
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func world() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock.clear(); return w
func put(w:WorldState,kind:String,at:Vector2i,turn:=0) -> BuildingData:
	if kind=="digsite":
		var dig:=BuildingData.new(); dig.kind=kind; dig.id=w.next_id; w.next_id+=1; dig.tile=at; dig.quarter_turns=turn; dig.hp=100; w.buildings.append(dig); w.industry.dirty=true; return dig
	var b=w.place_building(kind,at,turn,true); expect(b!=null,"Placed %s: %s"%[kind,w.placement_error(kind,at,turn,-1,true)]); return b
func facing(w:WorldState,kind:String,id:String,tile:Vector2i,out:Vector2i) -> BuildingData:
	for turn in 4:
		var b:=BuildingData.new(); b.kind=kind; b.quarter_turns=turn; b.tile=Vector2i.ZERO
		for p in w.Industry.ports(b):
			if p.id==id and p.direction==out: return put(w,kind,tile-p.cell-out,turn)
	return null
func run(w:WorldState,hours:float) -> void:
	for i in roundi(hours*3600./Definitions.TICK): w.elapsed+=Definitions.TICK; w.industry.tick(w)
func near(a:float,b:float,by:=.01) -> bool: return absf(a-b)<=by
const AT:=Vector2i(70,110)
## A dig site north of the splitter and a Loose Storage on each other side, at the end of a belt. Returns [world, splitter, pit, stores by way].
func yard(turn:=0,ways:=[Vector2i(0,1),Vector2i(1,0),Vector2i(-1,0)]) -> Array:
	var w:=world(); var b:=put(w,KIND,AT,turn); var pit:=facing(w,"digsite","ore",AT,Vector2i(0,1)); var stores:={}
	for way in ways: # Two tiles of belt, laid with the tool.
		var end:Vector2i=AT+way*4; stores[Channel.openings(b).find(way)]=facing(w,"loose_store_g1","loose_in",end,-way)
		var laid:Array=w.build_conveyor("flat_conveyor_g1_single",[AT+way,end],true); expect(laid.size()>=2,"A belt leads away: %s"%Route.error(w,"flat_conveyor_g1_single",[AT+way,end],true))
	w.industry.rebuild(w); return [w,b,pit,stores]
## How much each way out sent, by what its splitter counted.
func sent(w:WorldState,b,pit,hours:float) -> Array:
	var tally:=[0.,0.,0.,0.]; var last:=w.elapsed
	for i in roundi(hours*3600./Definitions.TICK):
		pit.inventory_buffers.hematite=60.; var before:=float(w.stock.get("hematite",0.)); run(w,Definitions.TICK/3600.)
		var moved:=float(w.stock.get("hematite",0.))-before
		if moved>0.: tally[int(w.industry.moved[b.id].way[1])]+=moved
	expect(w.elapsed>last,"Time passed"); return tally
func sharing() -> void:
	for turn in 4:
		var y:=yard(turn); var w:WorldState=y[0]; expect(w.industry.goods.lines.size()==3,"Turn %d: one outlet, three stores: %d"%[turn,w.industry.goods.lines.size()])
		if turn>0: continue
		var b=y[1]; var tally:=sent(w,b,y[2],3.); var sum:float=tally[0]+tally[1]+tally[2]+tally[3]
		expect(near(sum,90.,1.5),"One grade 1 splitter passes 30 an hour: %s"%[tally])
		for way in y[3]: expect(near(tally[way],sum/3.,1.),"Even shares: %s"%[tally])
		expect(b.status.begins_with("Carrying Iron Ore"),"And says so: "+b.status)
		var ways:Array=y[3].keys(); expect(Splitter.set_share(b,ways[0],2),"A double share"); tally=sent(w,b,y[2],4.)
		expect(near(tally[ways[0]],60.,2.) and near(tally[ways[1]],30.,2.) and near(tally[ways[2]],30.,2.),"2 to 1 to 1: %s"%[tally])
		expect(Splitter.set_share(b,ways[1],0),"One shut"); tally=sent(w,b,y[2],3.)
		expect(tally[ways[1]]==0. and near(tally[ways[0]],60.,2.) and near(tally[ways[2]],30.,2.),"Nothing goes through a shut way: %s"%[tally])
		y[3][ways[0]].enabled=false; w.industry.dirty=true; tally=sent(w,b,y[2],2.)
		expect(tally[ways[0]]==0. and near(tally[ways[2]],60.,2.),"The rest get the part of one that is out of use: %s"%[tally])
		y[3][ways[0]].enabled=true; w.industry.dirty=true; tally=sent(w,b,y[2],2.)
		expect(near(tally[ways[0]],40.,3.) and near(tally[ways[2]],20.,3.),"And it does not claim it back later: %s"%[tally])
		for way in ways: Splitter.set_share(b,way,0)
		expect(Lines.leaving(w,w.industry,y[2],"ore","hematite").is_empty(),"All shut: the pit keeps its ore for a hauler")
		expect(not Splitter.set_share(b,4,1) and not Splitter.set_share(b,0,9) and not Splitter.set_share(y[2],0,1),"Nonsense is refused")
## One splitter behind another: 1/3, 1/3 and two sixths.
func chained() -> void:
	var w:=world(); var a:=put(w,KIND,AT); var c:=put(w,KIND,AT+Vector2i(0,1)); var pit:=facing(w,"digsite","ore",AT,Vector2i(0,1))
	var stores:=[facing(w,"loose_store_g1","loose_in",AT+Vector2i(0,1),Vector2i(0,-1))]; w.build_conveyor("flat_conveyor_g1_single",[AT+Vector2i(1,0),AT+Vector2i(5,0)],true); stores.append(facing(w,"loose_store_g1","loose_in",AT+Vector2i(5,0),Vector2i(-1,0)))
	stores.append(null)
	w.build_conveyor("flat_conveyor_g1_single",[AT+Vector2i(-1,1),AT+Vector2i(-5,1)],true); stores[2]=facing(w,"loose_store_g1","loose_in",AT+Vector2i(-5,1),Vector2i(1,0))
	w.industry.rebuild(w); expect(w.industry.goods.lines.size()==3,"Three stores behind two splitters: %d"%w.industry.goods.lines.size())
	var got:={}
	for i in roundi(4.*3600./Definitions.TICK):
		pit.inventory_buffers.hematite=60.; run(w,Definitions.TICK/3600.)
		for line in w.industry.goods.lines:
			if line.get("at",-1.)==w.elapsed: got[line.to]=got.get(line.to,0)+1
	expect(near(got.get(stores[1].id,0),60.,3.) and near(got.get(stores[0].id,0),30.,3.) and near(got.get(stores[2].id,0),30.,3.),"Half at the first, a quarter each at the second: %s"%[got.values()])
	expect(a.id!=c.id,"Two of them")
func routes() -> void:
	for turn in 4:
		var w:=world(); var b:=put(w,KIND,AT,turn); expect(Channel.openings(b).size()==4,"Four sides")
		for way in Route.FLOW:
			expect(Route.joins(w.buildings,"flat_conveyor_g1_single",AT+way,AT+way*5).arriving==way,"A belt can leave any side")
			expect(Route.joins(w.buildings,"flat_conveyor_g1_single",AT+way*5,AT+way).leaving==-way,"Or come in by it")
	var pipe:=BuildingData.new(); pipe.kind="molten_channel_g1_splitter"; expect(Channel.openings(pipe).size()==3,"The molten one keeps its three")
## Carbon runs through it to a chamber, unless that way is shut.
func carbon() -> void:
	var w:=world(); var b:=put(w,KIND,AT); var source:=facing(w,"carbon_feeder","carbon",AT,Vector2i(0,1))
	w.build_conveyor("flat_conveyor_g1_single",[AT+Vector2i(0,1),AT+Vector2i(0,5)],true); var chamber:=facing(w,"process_chamber","carbon",AT+Vector2i(0,5),Vector2i(0,-1)); w.industry.rebuild(w)
	expect(w.industry.connections(source).get("carbon",-1)==chamber.id,"A trough with a splitter joins them: %s"%[w.industry.channels.pieces.get(b.id)])
	w.industry.tick(w); expect(b.stats.split_sides[0][1]==[chamber.display_name] and b.stats.split_sides[1][0]==[source.display_name],"The panel can say so: %s"%[b.stats.split_sides])
	var end:Dictionary=w.industry.channels.ends[source.id].carbon[0]; expect(w.industry.open(w,end),"Open")
	Splitter.set_share(b,0,0); expect(not w.industry.open(w,end),"Shut")
	var tight:=world(); put(tight,KIND,AT); facing(tight,"carbon_feeder","carbon",AT,Vector2i(0,1)); facing(tight,"process_chamber","carbon",AT,Vector2i(0,-1)); tight.industry.rebuild(tight)
	expect(tight.industry.channels.pieces.values()[0].get("blunt",false),"The table cannot climb into a hopper itself")
func looks() -> void:
	var node:=preload("res://scripts/conveyor_runs.gd").create(KIND,""); expect(node!=null,"A model")
	for level in ["near","medium","far"]: expect(node.find_child("table_"+level,true,false)!=null and node.find_child("load_"+level,true,false)!=null,"A table that turns, "+level)
	var ways:Array=Trough.OUT.splitter
	for i in 4:
		for j in 4:
			if i==j: continue
			var a:=Splitter.place(ways[i],ways[j],0.); var z:=Splitter.place(ways[i],ways[j],1.)
			expect(a[0].distance_to(ways[i])<.001 and z[0].distance_to(ways[j])<.001 and a[1].z.distance_to(-ways[i])<.001 and z[1].z.distance_to(ways[j])<.001,"%d to %d runs edge to edge and faces ahead"%[i,j])
			expect(absf(wrapf(Splitter.angle(ways[i],ways[j],0.)-Splitter.angle(ways[i],ways[j],1.),-PI,PI))<.001,"The table goes back for the next")
	var b:=BuildingData.new(); b.kind=KIND
	for good in ["steel","hematite"]:
		b.stats={"line":{"good":good,"way":[1,2]}}; node.set_meta("ride",0.); View.sync(node,b,0.); var before:float=node.find_child("table_near",true,false).rotation.y; View.sync(node,b,View.GAP/View.SPEED*.6)
		expect(near(absf(wrapf(node.find_child("table_near",true,false).rotation.y-before,-PI,PI)),PI/2.,.01),"The table turns a quarter with "+good)
		expect((node.get_node_or_null("Riding")!=null)==(good=="steel") and node.find_child("load_near",true,false).visible==(good=="hematite"),"A pallet or a heap: "+good)
	b.stats={}; View.sync(node,b,1.); expect(node.get_node_or_null("Riding")==null and not node.find_child("load_near",true,false).visible,"Nothing on an idle one"); node.free()
func ordering() -> void:
	var session=preload("res://scripts/simulation_session.gd").new(); var w:WorldState=session._world; w.research.cheat_unlock_all=true; var b=null
	for x in range(30,110,4):
		for y in range(30,150,4):
			if b==null and w.placement_error(KIND,Vector2i(x,y),0,-1,true).is_empty(): b=w.place_building(KIND,Vector2i(x,y),0,true)
	expect(b!=null,"Stands on the map")
	if b==null: return
	var said=session.submit("split_share",{"building":b.id,"way":2,"share":3})
	expect(Splitter.shares(b)==[1,1,3,1],"The panel's order reaches it: %s %s"%[said,Splitter.shares(b)])
func _init() -> void:
	sharing(); chained(); routes(); carbon(); looks(); ordering()
	print("CONVEYOR_SPLITTER_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
