extends RefCounted
## A turntable that shares what comes down one belt between the belts that lead away. Goods may enter and leave on all four
## sides. The player gives each way out a share: 0 shuts it, and 2 gets twice what 1 gets. A way out that cannot take the goods
## is passed over, and the others get its part. A plain merge shares evenly and cannot be set.
## goods_lines.gd moves the goods; this says which way may go next, and turns the table (conveyor_splitter_builder.py).
const MOST:=3
const Channel:=preload("res://scripts/molten_channel.gd")

static func is_splitter(kind:String) -> bool: return kind.begins_with("flat_conveyor_") and kind.ends_with("_splitter")
## The share of each way out, in the order of Channel.openings.
static func shares(b) -> Array:
	var split:Array=DataSchema.array(b.stats.get("split"))
	return range(4).map(func(i): return clampi(int(DataSchema.number(split[i],1)),0,MOST) if i<split.size() else 1)
static func set_share(b,way:int,share:int) -> bool:
	if b==null or not is_splitter(b.kind) or way<0 or way>3 or share<0 or share>MOST: return false
	var split:=shares(b); split[way]=share; b.stats.split=split; b.stats.erase("split_sent")
	return true

## The splitters on a line, with the way out it takes at each: [[building, way]].
static func _on(world,line:Dictionary) -> Array:
	var result:=[]
	for id in line.via:
		var b=world.get_building(id)
		if b!=null and is_splitter(b.kind): result.append([b,int(line.ways[id][1])])
	return result
static func passes(world,line:Dictionary) -> bool: return _on(world,line).all(func(at): return shares(at[0])[at[1]]>0)
## The same for a trough of carbon, whose way is a list of pieces from the source to the inlet.
static func lets_through(world,via:Array,pieces:Dictionary) -> bool:
	for i in via.size()-1:
		var b=world.get_building(via[i])
		if b==null or not is_splitter(b.kind): continue
		var way:int=pieces.get(via[i],{}).get("meets",[]).find(via[i+1])
		if way>=0 and shares(b)[way]==0: return false
	return true

## Puts the lines that part at a splitter in the order of who is furthest behind. The places they hold in the queue stay theirs,
## so belts elsewhere lose nothing.
static func order(world,turns:Array) -> Array:
	var splitters:={}
	for line in turns:
		for at in _on(world,line): splitters[at[0].id]=at[0]
	for id in splitters:
		var places:=[]; var ranked:=[]
		for i in turns.size():
			for at in _on(world,turns[i]):
				if at[0].id==id: places.append(i); ranked.append([_filled(at[0],at[1]),i,turns[i]])
		ranked.sort_custom(func(a,z): return a[0]<z[0] or (a[0]==z[0] and a[1]<z[1]))
		for i in places.size(): turns[places[i]]=ranked[i][2]
	return turns
## How much of its share a way out has had.
static func _filled(b,way:int) -> float:
	var share:int=shares(b)[way]
	return float(_sent(b)[way])/share if share>0 else INF
static func _sent(b) -> Array:
	var sent:Array=DataSchema.array(b.stats.get("split_sent"))
	return sent.map(func(n): return DataSchema.number(n)) if sent.size()==4 else [0.,0.,0.,0.]
## Counts what went through. A way out that was blocked for a while may not claim more than one turn afterwards.
static func sent(world,line:Dictionary,amount:float) -> void:
	for at in _on(world,line):
		var b=at[0]; var tally:=_sent(b); var split:=shares(b); tally[at[1]]+=amount
		var level:float=tally[at[1]]/maxi(1,split[at[1]])
		for i in 4: tally[i]=maxf(tally[i],(level-maxf(1.,amount))*split[i])
		var low:=INF
		for i in 4:
			if split[i]>0: low=minf(low,tally[i]/split[i])
		b.stats.split_sent=range(4).map(func(i): return tally[i]-low*split[i])

## What each side of a splitter leads to, for its panel: [[what comes in], [what it leads to]] for each side.
static func report(world,network,b) -> void:
	var sides:=range(4).map(func(_i): return [[],[]])
	var name:=func(id:int) -> String:
		var other=world.get_building(id); return str(other.display_name) if other!=null else ""
	var note:=func(way:int,out:int,id:int) -> void:
		if way>=0 and name.call(id) not in sides[way][out]: sides[way][out].append(name.call(id))
	for line in network.goods.lines:
		if line.ways.has(b.id): note.call(line.ways[b.id][0],0,line.from); note.call(line.ways[b.id][1],1,line.to)
	var meets:Array=network.channels.pieces.get(b.id,{}).get("meets",[])
	for site in network.channels.ends:
		for port in network.channels.ends[site]:
			for end in network.channels.ends[site][port]:
				var at:int=end.via.find(b.id)
				if at<0 or Channel._pours(world,world.get_building(site),port).is_empty(): continue # Every trough is listed from both its ends.
				note.call(meets.find(end.via[at-1] if at>0 else Channel.SOURCE),0,site)
				if at<end.via.size()-1: note.call(meets.find(end.via[at+1]),1,end.site)
	b.stats.split_sides=sides

# ---------------------------------------------------------------- the panel

static func side_name(b,way:int) -> String:
	return {Vector2i(0,1):"South",Vector2i(0,-1):"North",Vector2i(1,0):"East",Vector2i(-1,0):"West"}[Channel.openings(b)[way]]
static func panel(ui,b) -> void:
	var sides:Array=DataSchema.array(b.stats.get("split_sides")); var split:=shares(b); var leads:=0
	for way in 4:
		var side:Array=sides[way] if way<sides.size() else [[],[]]
		if side[1].is_empty():
			if not side[0].is_empty(): ui._label(ui.inspector,"%s · comes in from %s"%[side_name(b,way),", ".join(side[0])],14)
			continue
		leads+=1
		var row:=HBoxContainer.new(); row.name="Split_%d"%way; ui.inspector.add_child(row)
		var text:Label=ui._label(row,"%s · to %s"%[side_name(b,way),", ".join(side[1])],14); text.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		for step in [-1,1]:
			if step==1: ui._label(row,"shut" if split[way]==0 else str(split[way]),15,ui.GOLD).name="Share"
			var press:Button=ui._button(row,"−" if step<0 else "+",func(): ui._command("split_share",{"building":b.id,"way":way,"share":split[way]+step}); ui._show_building.call_deferred(ui.state.get_building(b.id)))
			press.name="Less" if step<0 else "More"; press.disabled=split[way]+step<0 or split[way]+step>MOST
	ui._hint(ui.inspector,"Shares what comes in between the ways out: a share of 2 gets twice what 1 gets, and a shut way gets nothing. If one cannot take the goods, the others get its part." if leads>0 else "Lead a belt in on one side and others out to stores, or to modules that use the goods. Then set how much each gets. It works by itself.")

# ---------------------------------------------------------------- what is seen of it

## When a load is on the table: it runs in, the table turns, it runs out, and the table goes back for the next one.
const IN:=.32
const ROUND:=.56
const OUT:=.86
## How far the table is turned at this point of a cycle, from the way in to the way out. Its trough is open at both ends.
static func angle(into:Vector3,out:Vector3,t:float) -> float:
	var from:=atan2(-into.x,-into.z); var turn:=wrapf(atan2(out.x,out.z)-from,-PI,PI)
	return from+turn*(smoothstep(IN,ROUND,t) if t<OUT else 1.-smoothstep(OUT,1.,t))
## Where the load is and which way it faces.
static func place(into:Vector3,out:Vector3,t:float) -> Array:
	var at:=into*(1.-t/IN) if t<IN else Vector3.ZERO if t<ROUND else out*((t-ROUND)/(1.-ROUND))
	return [at,Basis(Vector3.UP,angle(into,out,clampf(t,0.,OUT)))]
static func turn_table(visual:Node3D,into:Vector3,out:Vector3,t:float,loose:Material) -> void:
	for level in ["near","medium","far"]:
		var table:=visual.find_child("table_"+level,true,false); var load:=visual.find_child("load_"+level,true,false)
		if table==null or load==null: return
		var now:=angle(into,out,t); table.rotation.y=now
		load.visible=loose!=null
		if loose==null: continue
		var spot:=place(into,out,t); load.position=spot[0]; load.basis=spot[1].scaled(Vector3.ONE*clampf(minf(t,1.-t)*8.,.05,1.)); load.material_override=loose
