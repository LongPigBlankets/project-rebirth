extends RefCounted
const Gas=preload("res://scripts/gas_pipes.gd")
const Goods=preload("res://scripts/goods_lines.gd")
const Heat=preload("res://scripts/furnace_heat.gd")
## One reservation per machine for the entire scheduler pass. The primary
## pays and runs the clock. Other nodes cannot also run their own orders.
static func names(kinds:Array) -> String:
	var labels:=PackedStringArray()
	for kind in kinds:
		labels.append(str(Definitions.BUILDINGS[kind].name).split(" · ")[0])
	if labels.size()>1:
		var first:=int(labels[0].right(1))
		var stem:=labels[0].trim_suffix(" G"+str(first))
		var consecutive:=true
		for i in labels.size():
			if labels[i]!=stem+" G"+str(first+i): consecutive=false
		if consecutive: return stem+" G%d–G%d"%[first,first+labels.size()-1]
	return " / ".join(labels)

## The machines an order needs beside the one it is given to. A better grade may have some of them built in.
## An optional one stands last in its line: without it the order runs at half speed.
static func edges(kind:String,spec:Dictionary) -> Array:
	return DataSchema.array(spec.get("line")).filter(func(edge): return kind not in edge.get("unless",[]))

static func instruction(source,edge:Dictionary) -> String:
	if edge.get("optional",false): return "Stand %s against this module for full speed: alone it runs at half speed" % names(edge.kinds)
	if edge.get("beside",false): return "Connect %s: it must touch %s" % [names(edge.kinds),names([source])]
	if edge.get("touch",false): return "Connect %s: it must touch %s, %s to %s" % [names(edge.kinds),names([source]),edge.port.replace("_"," "),edge.peer.replace("_"," ")]
	return "Connect %s (%s) to %s (%s)" % [names(edge.kinds),edge.peer.replace("_"," "),
		names([source]),edge.port.replace("_"," ")]

static func guide(kind:String,needs:Array) -> String:
	if needs.is_empty(): return ""
	var hints:=PackedStringArray()
	for edge in needs:
		hints.append(instruction(kind,edge) if edge.source==0 else
			"Then join %s on that module to %s (%s)" % [edge.port.replace("_"," "),names(edge.kinds),edge.peer.replace("_"," ")])
	var piped:=needs.any(func(edge): return edge.has("peer") and not edge.get("touch",false) and edge.kinds.any(func(to): return gas_port(to,edge.peer)))
	if needs.all(func(edge): return edge.get("optional",false)): return ".\n".join(hints)+"."
	return ".\n".join(hints)+"."+("\nGas goes from one to the next where they touch, or by Gas Pipe"+(", but not in the first step." if needs[0].get("touch",false) else ".") if piped else "")+"\nAssign workers here for the whole line."

static func gas_port(kind:String,id:String) -> bool:
	return DataSchema.array(Definitions.BUILDING_TYPES[kind].get("ports")).any(func(p): return p.id==id and p.transport_class=="gas")

## Every module that stands ready at an outlet: the one that touches it, then those a finished Gas Pipe leads to.
## Each is [module, the pipes on the way, the pipe line they belong to].
static func choices(world,source,edge:Dictionary) -> Array:
	var net=world.industry; var found:=[]
	if edge.get("beside",false): # It only has to stand against the other. Nothing passes between them that could be a good.
		for other in world.buildings:
			if other.id!=source.id and other.kind in edge.kinds and world.usable_building(other) and other.mode=="production" and Heat.touching(other,source): found.append([other,[],-1])
		return found
	var near=net.connected(world,source,edge.port)
	if near!=null and near.kind in edge.kinds and net.direct.get(source.id,{}).get(edge.port)==edge.peer and net.connected(world,near,edge.peer)==source:
		found.append([near,[],-1])
	if edge.get("touch",false): return found
	for end in DataSchema.array(net.gases.ends.get(source.id,{}).get(edge.port)):
		var far=world.get_building(int(end.site))
		if end.port==edge.peer and net.open(world,end) and world.usable_building(far) and far.mode=="production" and far.kind in edge.kinds:
			found.append([far,end.via,int(net.gases.pieces[end.via[0]].run)])
	return found

static func plan(world,ordered:Array) -> Dictionary:
	var reservations:={}
	var piped:={} # Which gas each pipe line holds, as [recipe, step]. One gas to a pipe.
	# Ignore default selections at unstaffed sites. If two orders compete
	# for the same machine, use normal building priority and then ID.
	for b in ordered:
		if not b.current_recipe.begins_with("order_"): continue
		var spec:Dictionary=Definitions.RECIPES.get(b.current_recipe,{}).get("production",{})
		if not spec.has("line") or not world.usable_building(b) or b.mode!="production": continue
		if not world.recipe_unlocked(b.current_recipe): continue
		if reservations.get(b.id,{}).has("owner"): continue
		if not world.workplace_candidates(b.id).any(func(s): return s.workplace_id==b.id):
			reservations[b.id]={"reason":"Waiting for workers"}
			continue
		if world.industry.dirty: world.industry.rebuild(world)
		var nodes:=[b]
		var reason:=""
		var pipes:=[]
		var holds:={}
		for edge in edges(b.kind,spec):
			var source=nodes[int(edge.source)]
			var ready:=choices(world,source,edge).filter(func(one): return one[0] not in nodes)
			if edge.get("optional",false): # Without it, or while another order uses it, this one goes on slowly.
				ready=ready.filter(func(one): return not reservations.get(one[0].id,{}).has("owner"))
				if ready.is_empty(): continue
			if ready.is_empty():
				reason=instruction(source.kind,edge)
				break
			var free:=ready.filter(func(one): return not reservations.get(one[0].id,{}).has("owner"))
			if free.is_empty():
				reason="Already in use · "+names([ready[0][0].kind])
				break
			var gas:=[b.current_recipe,nodes.size()]
			free=free.filter(func(one): return one[2]<0 or holds.get(one[2],piped.get(one[2],gas))==gas)
			if free.is_empty():
				reason=Gas.MIXED
				break
			var helper=free[0][0]
			if free[0][2]>=0: holds[free[0][2]]=gas
			if edge.has("peer") and gas_port(helper.kind,edge.peer):
				if free[0][1].is_empty(): pipes.append([[source.id,edge.port],Gas.RATE[mini(Goods.grade(source.kind),Goods.grade(helper.kind))-1]])
				for id in free[0][1]: pipes.append([id,Gas.RATE[0]])
			nodes.append(helper)
		if not reason.is_empty():
			reservations[b.id]={"reason":reason}
			continue
		piped.merge(holds)
		var ids:=nodes.map(func(node): return node.id)
		for node in nodes: reservations[node.id]={"owner":b.id,"members":ids,"pipes":pipes}
	return reservations

static func reservation(world,b) -> Dictionary:
	# Standalone production ticks (including previews) have no batch cache.
	var lines=world.industry.reservations
	if lines==null: lines=plan(world,world.prioritized_buildings())
	return lines.get(b.id,{})

static func rate(world,b,spec:Dictionary) -> float:
	# Gas plant orders already specify the hourly rating of each grade.
	if b.kind in Definitions.GAS_POWER_PLANTS: return 1.0
	if b.kind in Definitions.INDUSTRIAL_CORES:
		return 2.0 if Definitions.BUILDING_TYPES[b.kind].grade==2 else 1.0
	# Concrete an hour: 12, 24 and 48 in the three Mixers.
	if b.kind in Definitions.MIXERS and spec.get("station")=="Concrete mixer": return pow(2.,Definitions.MIXERS.find(b.kind))
	# Lumber an hour: 12, 24, 48, 96 and 192 in the five Machine Tools.
	if b.kind in Definitions.MACHINE_TOOLS and spec.get("station")=="Sawing": return [1.,2.,4.,8.,16.][Definitions.MACHINE_TOOLS.find(b.kind)]
	var own:Dictionary=spec.get("paces",{})
	if not spec.has("line"): return own.get(b.kind,1.)
	# The slowest machine that comes in several grades sets the pace of a line.
	# Fixed auxiliaries such as a condenser do not cancel a better grade.
	var needs:=edges(b.kind,spec)
	var paces:=[]
	if own.has(b.kind): paces.append(own[b.kind])
	var members:Array=reservation(world,b).members
	for i in range(1,members.size()):
		var member=world.get_building(members[i])
		var among:Dictionary=needs[i-1].get("paces",{})
		if among.has(member.kind) and not needs[i-1].get("optional",false): paces.append(among[member.kind])
		member.operation_working=true
		member.status="Running with "+Definitions.BUILDINGS[b.kind].name
	var speed:float=paces.min() if not paces.is_empty() else 1.
	# Only an optional machine can be missing here.
	return speed if members.size()>needs.size() else speed*.5

## The gas one batch sends down the line: what it uses or makes of gas, whichever is more. A line with steam or vapour
## only between its machines counts as one.
static func gas_in(recipe:Dictionary) -> float:
	var sum:=func(entries:Array) -> float:
		return entries.reduce(func(total,e): return total+(float(e.qty) if Definitions.GOODS[e.good].transport_class=="gas" else 0.),0.)
	return maxf(1.,maxf(sum.call(recipe.consumes),sum.call(recipe.produces)))

## How much of its speed the pipes leave this line, from 0 to 1, and books that much gas. Buildings are visited by
## priority, so the most important line takes its gas first.
static func gas_share(world,b,recipe:Dictionary,batches:float) -> float:
	var pipes:Array=DataSchema.array(reservation(world,b).get("pipes")) if recipe.production.has("line") else []
	if pipes.is_empty() or batches<=0.: return 1.
	var net=world.industry
	# A tick outside the scheduler, as previews make, shares its pipes with nobody.
	if net.reservations==null or net.gas_used.get("at",-1.)!=world.elapsed: net.gas_used={"at":world.elapsed,"sent":{},"for":{}}
	var need:=gas_in(recipe)*batches; var share:=1.
	for pipe in pipes: share=minf(share,maxf(0.,pipe[1]-float(net.gas_used.sent.get(pipe[0],0.)))/need)
	for pipe in pipes:
		net.gas_used.sent[pipe[0]]=float(net.gas_used.sent.get(pipe[0],0.))+need*share
		net.gas_used["for"][pipe[0]]=recipe.produces[0].good
	return share
