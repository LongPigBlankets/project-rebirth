extends SceneTree
## Bridges span 2 to 10 m of water (1 to 5 tiles) with dry bank at both ends.
const Bridges=preload("res://scripts/bridge_layout.gd")
var failures:=0
var checks:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func strip(width:int,jagged:=false) -> WorldState:
	var w:=WorldState.new()
	for y in range(10,12):
		for x in range(10,10+width): w.water_tiles[Vector2i(x+(1 if jagged and y==11 else 0),y)]=true
	w.rebuild_navigation()
	return w

func _init() -> void:
	for width in range(1,6):
		var w:=strip(width)
		expect(Bridges.span_at(w,Vector2i(9,10),0)==width,"A bridge spans %d m of water" % (width*2))
		var b:=w.place_building("bridge",Vector2i(9,10),0,true)
		expect(b!=null and b.bridge_span()==width and b.footprint()==Vector2i(width+2,2),"Its deck is %d tiles long" % (width+2))
		for x in range(10,10+width): expect(w.walkable(Vector2i(x,10)),"The deck makes the water walkable")
	expect(Bridges.span_at(strip(6),Vector2i(9,10),0)==0,"12 m of water is too wide for a bridge")
	expect(not strip(6).placement_error("bridge",Vector2i(9,10),0,-1,true).is_empty(),"Placing across 12 m of water is refused")
	expect(Bridges.span_at(strip(3,true),Vector2i(9,10),0)==4,"Uneven banks: the span covers both rows")
	var gap:=strip(4)
	gap.water_tiles.erase(Vector2i(11,10))
	expect(Bridges.span_at(gap,Vector2i(9,10),0)==0,"No bridge over dry ground in the middle of the span")
	var turned:=WorldState.new()
	for y in range(11,14):
		for x in range(10,12): turned.water_tiles[Vector2i(x,y)]=true
	turned.rebuild_navigation()
	var rotated:=turned.place_building("bridge",Vector2i(10,10),1,true)
	expect(rotated!=null and rotated.footprint()==Vector2i(2,5) and turned.walkable(Vector2i(10,12)),"A turned bridge spans north to south")
	var high:=strip(3)
	for y in range(10,12):
		for x in range(10,13): high.water_surface[Vector2i(x,y)]=3.0
	expect(high.placement_error("bridge",Vector2i(9,10),0,-1,true).contains("floodplain"),"Wooden bridges stay on floodplain water")
	var world:=WorldState.new()
	world.create_map()
	for b in world.buildings:
		if b.kind=="bridge": expect(b.bridge_span()==4 and b.footprint()==Vector2i(6,2),"The starting bridge keeps its length")
	print("bridge_span_test: %d checks, %d failures" % [checks,failures])
	quit(1 if failures else 0)
