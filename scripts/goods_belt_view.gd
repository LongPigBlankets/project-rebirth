extends RefCounted
## Packed goods riding a conveyor, as the pallets of the Palletised Storage. Presentation only: goods_lines.gd decides what
## moves and which way. Every piece of a run is at the same point of its cycle, so a pallet that leaves one enters the next.
const Pallets:=preload("res://scripts/pallet_store.gd")
const Trough:=preload("res://scripts/carbon_trough.gd")
const Splitter:=preload("res://scripts/conveyor_splitter.gd")
const GAP:=2.       # Metres between two pallets, and the length of every piece's shortest way through.
const SPEED:=.30    # Metres a second of play.
const DECK:=.86
const SCALE:=.78
const LANES:=[-.52,.52]
const RANGES:={"near":Vector2(0,30),"medium":Vector2(30,150)}

static func reach(kind:String) -> float:
	if "_double" in kind: return 1. if kind.ends_with("_half") else 2.
	return Trough.reach(kind)
## Where a pallet is after a share `t` of its way between two openings, and which way it faces.
static func place(into:Vector3,out:Vector3,half:float,t:float,lane:float) -> Transform3D:
	var at:Vector3; var ahead:Vector3
	if into.dot(out)<-.5: at=into*half*(1.-2.*t); ahead=out
	else: at=(into+out)*half-(out*cos(t*PI/2)+into*sin(t*PI/2))*half; ahead=(out*sin(t*PI/2)-into*cos(t*PI/2)).normalized()
	return Transform3D(Basis(Vector3.UP,atan2(ahead.x,ahead.z)).scaled(Vector3.ONE*SCALE),at+ahead.cross(Vector3.UP)*lane+Vector3.UP*DECK)

static func sync(visual:Node3D,b,seconds:float) -> void:
	if Splitter.is_splitter(b.kind): _turn(visual,b,seconds); return
	var line:Dictionary=DataSchema.dictionary(b.stats.get("line"))
	var good:String=str(line.get("good","")); var way:Array=line.get("way",[])
	if not good.is_empty() and not Pallets.takes(good): good=""
	if str(visual.get_meta("riding",""))!=good+str(way if not good.is_empty() else []):
		visual.set_meta("riding",good+str(way if not good.is_empty() else [])); _load(visual,b.kind,good)
	if good.is_empty(): return
	var clock:=fposmod(float(visual.get_meta("ride",0.))+maxf(seconds,0.)*SPEED,GAP); visual.set_meta("ride",clock)
	var ways:Array=Trough.OUT[Trough.shape(b.kind)]; var half:=reach(b.kind); var n:=maxi(1,roundi(half*2./GAP))
	var lanes:Array=LANES if "_double" in b.kind else [0.]
	var i:=0
	for ride in visual.get_node("Riding").get_children():
		ride.transform=place(ways[way[0]],ways[way[1]],half,(i/lanes.size()+clock/GAP)/n,lanes[i%lanes.size()]); i+=1
## A splitter carries one load at a time, a pallet or a heap, and turns it.
static func _turn(visual:Node3D,b,seconds:float) -> void:
	var line:Dictionary=DataSchema.dictionary(b.stats.get("line")); var good:=str(line.get("good","")); var way:Array=line.get("way",[])
	if good.is_empty() and not str(b.stats.get("flow","")).is_empty(): good=str(b.stats.flow); way=b.stats.get("trough_way",[])
	if way.size()<2 or way[0]==way[1]: good=""
	var pallet:=good if Pallets.takes(good) else ""
	if str(visual.get_meta("riding",""))!=pallet: visual.set_meta("riding",pallet); _load(visual,b.kind,pallet)
	var ways:Array=Trough.OUT.splitter
	if good.is_empty(): Splitter.turn_table(visual,Vector3.FORWARD,Vector3.BACK,0.,null); return
	var clock:=fposmod(float(visual.get_meta("ride",0.))+maxf(seconds,0.)*SPEED,GAP); visual.set_meta("ride",clock)
	Splitter.turn_table(visual,ways[way[0]],ways[way[1]],clock/GAP,Trough.powder(0.,0.,good) if pallet.is_empty() else null)
	if pallet.is_empty(): return
	var spot:=Splitter.place(ways[way[0]],ways[way[1]],clock/GAP)
	visual.get_node("Riding").get_child(0).transform=Transform3D(spot[1].scaled(Vector3.ONE*SCALE),spot[0]+Vector3.UP*DECK)
static func _load(visual:Node3D,kind:String,good:String) -> void:
	var old:=visual.get_node_or_null("Riding")
	if old!=null: visual.remove_child(old); old.free()
	if good.is_empty(): return
	var holder:=Node3D.new(); holder.name="Riding"; visual.add_child(holder)
	for i in maxi(1,roundi(reach(kind)*2./GAP))*(2 if "_double" in kind else 1):
		var ride:=Node3D.new(); holder.add_child(ride)
		for part in RANGES:
			var mesh:=MeshInstance3D.new(); mesh.mesh=Pallets.sample(Pallets.look(good),part); ride.add_child(mesh)
			mesh.visibility_range_begin=RANGES[part].x; mesh.visibility_range_end=RANGES[part].y
