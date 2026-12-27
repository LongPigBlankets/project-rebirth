extends RefCounted
const Modules=preload("res://scripts/industrial_modules.gd")
const Lines=preload("res://scripts/process_lines.gd")

static func socket(b,name:String) -> Dictionary:
	for p in Modules.ports(b):
		if p.id==name: return p
	assert(false,"Unknown connection "+b.kind+"."+name)
	return {}

# Align adjacent tiles, independently of the mesh positions checked by the tests.
static func assemble(w,b,spec:Dictionary,choices:Array=[]) -> Array:
	var nodes:=[b]
	for edge in Lines.edges(b.kind,spec):
		var source=nodes[int(edge.source)]
		var helper:=BuildingData.new()
		helper.id=maxi(w.next_id,b.id+nodes.size())
		w.next_id=helper.id+1
		helper.kind=edge.kinds[0] if choices.is_empty() else choices[nodes.size()-1]
		helper.current_recipe=Definitions.recipe_for(helper.kind).id
		if edge.get("beside",false): # It has no port to meet, only a side.
			helper.tile=source.tile-Vector2i(helper.footprint().x,0); nodes.append(helper); w.buildings.append(helper)
			continue
		var output:=socket(source,edge.port)
		for turn in 4:
			helper.quarter_turns=turn
			var inlet:=socket(helper,edge.peer)
			if inlet.direction==-output.direction:
				helper.tile=output.cell+output.direction-inlet.cell
				break
		nodes.append(helper)
		w.buildings.append(helper)
	w.industry.dirty=true
	return nodes
