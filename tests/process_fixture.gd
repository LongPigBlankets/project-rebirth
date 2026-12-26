extends RefCounted
const Modules=preload("res://scripts/industrial_modules.gd")

static func socket(b,name:String) -> Dictionary:
	for p in Modules.ports(b):
		if p.id==name: return p
	assert(false,"Unknown connection "+b.kind+"."+name)
	return {}

# Align adjacent tiles, independently of the mesh positions checked by the tests.
static func assemble(w,b,spec:Dictionary,choices:Array=[]) -> Array:
	var nodes:=[b]
	for edge in spec.get("line",[]):
		var source=nodes[int(edge.source)]
		var output:=socket(source,edge.port)
		var helper:=BuildingData.new()
		helper.id=maxi(w.next_id,b.id+nodes.size())
		w.next_id=helper.id+1
		helper.kind=edge.kinds[0] if choices.is_empty() else choices[nodes.size()-1]
		helper.current_recipe=Definitions.recipe_for(helper.kind).id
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
