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
static func quote(grade:int,widths:Array,height:int) -> Dictionary:
	var length:=0
	for w in widths: length+=int(w)
	var area:=length*height
	match grade:
		1: return {"wood":area*2,"scrap":length}
		2: return {"brick":area*3,"scrap":length*2}
		3: return {"concrete":area*3,"steel":length*2}
	return {}
static func spend(world,cost:Dictionary) -> bool:
	for good in cost:
		if float(world.stock.get(good,0))<cost[good]: return false
	for good in cost:
		world.stock[good]-=cost[good]
		world.GoodsAccounting.record(world,good,0,cost[good])
	return true
static func place(world,a:Dictionary) -> String:
	var sim=world.surface_water
	if sim==null: return "Enable dynamic water first."
	var tile:Vector2i=DataSchema.vector2i_value(a.get("tile"))-world.GameWater.ORIGIN
	var d:Dictionary={"id":1,"x":tile.x,"z":tile.y,"half":a.get("half",0),"east":a.get("east",false),"grade":a.get("grade",1),"height":a.get("height",1),"widths":a.get("widths",[]),"datum":0.0,"condition":1.0}
	if not valid(sim,d): return "Invalid span, segment widths or grade height."
	var bed_low:=INF
	for pair in keys(sim,d):
		var i:=int(pair[0].get_slice(":",0)); var j:int=i+(1 if d.east else sim.width)
		bed_low=minf(bed_low,minf(sim.bed[i],sim.bed[j]))
		var cell:Vector2i=Vector2i(i%sim.width,i/sim.width)+world.GameWater.ORIGIN
		for b in world.buildings:
			if Rect2i(b.tile,b.footprint()).has_point(cell) or Rect2i(b.tile,b.footprint()).has_point(cell+(Vector2i.RIGHT if d.east else Vector2i.DOWN)): return "Dam conflicts with a building."
	var coverage:=keys(sim,d)
	var first:=int(coverage[0][0].get_slice(":",0)); var last:=int(coverage[-1][0].get_slice(":",0))
	var along:int=sim.width if d.east else 1
	var before:=first-along; var after:=last+along
	if before<0 or after>=sim.bed.size() or (not d.east and (before/sim.width!=first/sim.width or after/sim.width!=last/sim.width)): return "Anchor both ends inside the river terrain."
	if sim.bed[before]<bed_low+0.25 or sim.bed[after]<bed_low+0.25 or sim.depth[before]>=0.1 or sim.depth[after]>=0.1: return "Span the river between two dry bank abutments. Low banks may overflow."
	d.datum=bed_low
	for old in sim.dams: d.id=maxi(d.id,int(old.id)+1)
	sim.dams.append(d)
	if not restore(sim): sim.dams.pop_back(); restore(sim); return "Dam segments overlap an existing structure."
	var cost:=quote(int(d.grade),d.widths,int(d.height))
	if not spend(world,cost): sim.dams.pop_back(); restore(sim); return "Needs materials: "+str(cost)
	sim.terrain_revision+=1; world.water_revision+=1
	return ""
static func change(world,id:int,action:String,value:int=0) -> String:
	var sim=world.surface_water
	if sim==null: return "No dynamic river."
	for i in sim.dams.size():
		var d:Dictionary=sim.dams[i]
		if int(d.id)!=id: continue
		var updated:=d.duplicate(true)
		match action:
			"remove": sim.dams.remove_at(i)
			"upgrade":
				if int(d.grade)>=3: return "Already G3."
				updated.grade=int(d.grade)+1
				if not spend(world,quote(updated.grade,d.widths,int(d.height))): return "Insufficient upgrade materials."
				sim.dams[i]=updated
			"height":
				if value<1 or value>LIMITS[int(d.grade)]: return "Height outside grade range."
				if value>int(d.height) and not spend(world,quote(int(d.grade),d.widths,value-int(d.height))): return "Insufficient materials to raise crest."
				updated.height=value; sim.dams[i]=updated
			"repair":
				if d.condition>=1: return "Already intact."
				if not spend(world,quote(int(d.grade),d.widths,int(d.height))): return "Insufficient repair materials."
				updated.condition=1.0; sim.dams[i]=updated
			_: return "Unknown dam action."
		restore(sim); sim.terrain_revision+=1; world.water_revision+=1
		return ""
	return "Select an existing dam."
