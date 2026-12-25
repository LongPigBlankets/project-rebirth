extends RefCounted
## One reservation per machine for the entire scheduler pass. The primary
## pays and runs the clock. Other nodes cannot also run their own orders.
static func names(kinds:Array) -> String:
	var labels:=PackedStringArray()
	for kind in kinds:
		labels.append(str(Definitions.BUILDINGS[kind].name).split(" · ")[0])
	if labels.size()>1:
		var stem:=labels[0].trim_suffix(" G1")
		var consecutive:=true
		for i in labels.size():
			if labels[i]!=stem+" G"+str(i+1): consecutive=false
		if consecutive: return stem+" G1–G"+str(labels.size())
	return " / ".join(labels)

static func instruction(source,edge:Dictionary) -> String:
	return "Connect %s (%s) to %s (%s)" % [names(edge.kinds),edge.peer.replace("_"," "),
		names([source]),edge.port.replace("_"," ")]

static func guide(kind:String,edges:Array) -> String:
	var hints:=PackedStringArray()
	for edge in edges:
		hints.append(instruction(kind,edge) if edge.source==0 else
			"Then join %s on that module to %s (%s)" % [edge.port.replace("_"," "),names(edge.kinds),edge.peer.replace("_"," ")])
	return ".\n".join(hints)+".\nAssign workers here for the whole line."

static func plan(world,ordered:Array) -> Dictionary:
	var reservations:={}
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
		for edge in spec.line:
			var source=nodes[int(edge.source)]
			var helper=world.industry.connected(world,source,edge.port)
			if (helper==null or helper.kind not in edge.kinds or helper in nodes
					or world.industry.direct.get(source.id,{}).get(edge.port)!=edge.peer
					or world.industry.connected(world,helper,edge.peer)!=source):
				reason=instruction(source.kind,edge)
				break
			if reservations.get(helper.id,{}).has("owner"):
				reason="Already in use · "+names([helper.kind])
				break
			nodes.append(helper)
		if not reason.is_empty():
			reservations[b.id]={"reason":reason}
			continue
		var ids:=nodes.map(func(node): return node.id)
		for node in nodes: reservations[node.id]={"owner":b.id,"members":ids}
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
	var speed:=2.0 if b.kind in Definitions.PROCESS_G2 else 1.0
	if not spec.has("line"): return speed
	# Only the five scalable equipment families throttle the process.
	# Fixed auxiliaries such as a condenser do not cancel the G2 upgrade.
	var fast:=false
	var slow:=false
	for id in reservation(world,b).members:
		var member=world.get_building(id)
		if member.kind in Definitions.PROCESS_G1: slow=true
		if member.kind in Definitions.PROCESS_G2: fast=true
		if member==b: continue
		member.operation_working=true
		member.status="Running with "+Definitions.BUILDINGS[b.kind].name
	return 2.0 if fast and not slow else 1.0
