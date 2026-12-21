extends RefCounted
## Structural records own one-metre face coverage; they never move water.
const LIMITS := [0,2,5,10]
static func keys(sim,d: Dictionary) -> Array:
	var result: Array=[]
	var length:=0
	for width in d.widths: length+=int(width)
	for metre in range(length):
		var offset:=int(d.get("half",0))+metre
		var x:int=int(d.x)+(0 if d.east else offset/2)
		var z:int=int(d.z)+(offset/2 if d.east else 0)
		if not sim.valid_cell(x,z) or (d.east and x==sim.width-1) or (not d.east and z==sim.height-1): return []
		result.append([str(sim.index(x,z))+":"+str(int(d.east)),offset%2])
	return result
static func valid(sim,d: Dictionary) -> bool:
	for key in ["id","x","z","grade","height","datum","condition","half"]:
		var v:Variant=d.get(key)
		if not (v is int or v is float) or not is_finite(v): return false
	for key in ["id","x","z","grade","height","half"]:
		if d[key]!=floor(d[key]): return false
	if d.id<1 or d.grade<1 or d.grade>3 or d.height<1 or d.height>LIMITS[int(d.grade)] or d.condition<0 or d.condition>1 or (d.half!=0 and d.half!=1): return false
	if not d.get("east") is bool or not d.get("widths") is Array or d.widths.is_empty() or d.widths.size()>200: return false
	for width in d.widths:
		if width!=1 and width!=2: return false
	return not keys(sim,d).is_empty()
static func restore(sim) -> bool:
	var occupied:Dictionary={}; var ids:Dictionary={}
	for d in sim.dams:
		if not d is Dictionary or not valid(sim,d) or ids.has(int(d.id)): return false
		ids[int(d.id)]=true
		for pair in keys(sim,d):
			var key:String=pair[0]
			if not occupied.has(key): occupied[key]=[null,null]
			if occupied[key][pair[1]]!=null: return false
			occupied[key][pair[1]]=float(d.datum)+float(d.height) if d.condition>0 else -1e20
	sim.half_barriers=occupied
	return true
