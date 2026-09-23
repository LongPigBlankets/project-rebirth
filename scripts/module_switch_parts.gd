extends RefCounted
## Optional pieces of one model that are shown or hidden by state instead of moved (tools/asset_contract.py
## "switch parts", mirrored exactly). The Process Heat Recovery's rake is the first user: each buried run the
## player connects in the module's own interface enables one collar slot, and the edge_manifold selector turns
## the enabled slots into the tines, manifold runs and hub piece to show. No _process: callers apply a state.
const SIDES:=["west","east"]

static func slots(contract:Dictionary) -> Array:
	var parts:Dictionary=contract.get("switch_parts",{})
	var result:=[]
	for side in SIDES: result.append_array(parts.get("slots",{}).get(side,[]))
	return result

static func groups(contract:Dictionary) -> Array:
	var parts:Dictionary=contract.get("switch_parts",{})
	if parts.is_empty(): return []
	var result:=["Switch_Hub_T","Switch_Hub_W","Switch_Hub_E","Switch_Hub_0"]
	for side in SIDES:
		var list:Array=parts.slots[side]
		for i in range(list.size()):
			result.append_array(["Switch_Lid_"+str(list[i]),"Switch_End_"+str(list[i])])
			if i<list.size()-1: result.append_array(["Switch_Tee_"+str(list[i]),"Switch_Run_"+str(list[i])])
	return result

static func visible(contract:Dictionary,enabled:Array) -> Array:
	var parts:Dictionary=contract.get("switch_parts",{})
	var shown:=[]; var reach:={}
	for side in SIDES:
		var list:Array=parts.slots[side]
		reach[side]=-1
		for i in range(list.size()):
			if list[i] in enabled: reach[side]=i
		for i in range(list.size()):
			var slot:=str(list[i])
			if not (slot in enabled): shown.append("Switch_Lid_"+slot)
			elif i==int(reach[side]): shown.append("Switch_End_"+slot)
			else: shown.append("Switch_Tee_"+slot)
			if i<int(reach[side]): shown.append("Switch_Run_"+slot)
	var west:=int(reach.west)>=0; var east:=int(reach.east)>=0
	shown.append("Switch_Hub_"+("T" if west and east else "W" if west else "E" if east else "0"))
	return shown

## Largest per-group sum (triangles, surfaces) over every set of enabled slots.
static func worst(contract:Dictionary,per_group:Dictionary) -> int:
	var list:=slots(contract); var best:=0
	for mask in range(1<<list.size()):
		var enabled:=[]
		for bit in range(list.size()):
			if mask>>bit&1: enabled.append(list[bit])
		var total:=0
		for group in visible(contract,enabled): total+=int(per_group.get(group,0))
		best=maxi(best,total)
	return best

## The switch group a node belongs to, or "" for the static model.
static func owner_group(node:Node,names:Array) -> String:
	var current:=node
	while current!=null:
		if str(current.name) in names: return str(current.name)
		current=current.get_parent()
	return ""

## Show the pieces for a set of enabled slots; null means the contract's default (a freshly placed module).
static func apply(model:Node3D,contract:Dictionary,enabled:Variant=null) -> void:
	var parts:Dictionary=contract.get("switch_parts",{})
	if parts.is_empty(): return
	var on:Array=enabled if enabled is Array else parts.get("default",[])
	var shown:=visible(contract,on)
	for name in groups(contract):
		var node:=model.find_child(str(name),true,false)
		if node==null: push_error("Missing switch part "+str(name)); continue
		(node as Node3D).visible=name in shown
	model.set_meta("switch_enabled",on.duplicate())
