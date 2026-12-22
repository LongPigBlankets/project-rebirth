extends SceneTree
## Validate the packed river scenery at its rendered coordinates.
const Shoals=preload("res://scripts/river_shoals.gd")
const Land=preload("res://scripts/world_extent.gd")
var table:Image=Shoals.MAP.get_meta("lookup")
var atlas:Image=Shoals.MAP.get_meta("wakes")
var failures:=0

func check(ok:bool,message:String) -> void:
	if ok: return
	failures+=1
	if failures<=6: push_error(message)

func wake(p:Vector2) -> Color:
	var cell:=(p-Vector2(Land.CORNER))/32.
	var address:=table.get_pixelv(Vector2i(cell))
	var pixel:=Vector2i(address.r8,address.g8)*65+Vector2i(((cell-cell.floor())*64.).round())
	return atlas.get_pixelv(pixel)

func _init() -> void:
	var counts:=[0,0,0]
	var downstream:=0
	for key in Shoals.bars:
		for stone:Vector4 in Shoals.bars[key]:
			var p:=Vector2(stone.x,stone.z)
			check(Vector2i((p/160.).floor())==key,"Wrong river scenery patch")
			check(stone.w>0. and absf(Land.ground(p.x,p.y)-stone.y)<.003,"Disconnected river stone")
			check(Land.bank(p.x,p.y)<-stone.w,"Stone on dry land")
			check(p.y-Land.shore(p.x)>47. and p.y<Land.CORNER.y+19560.,"Stone at sea, dam or lake")
			var tile:=Vector2i((p/2.).floor())
			check(not Land.trails.has(tile),"Stone on mountain road")
			var q:=(p-Vector2(Land.CORNER))*.1
			var i:=Vector2i(q.floor())
			for step in [Vector2i.ZERO,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.ONE]:
				check(Land.FIELD.get_pixelv(i+step+Vector2i.DOWN).a8>=128,"Stone in a ford")
			var kind:=0 if stone.w>=.65 else (1 if stone.w>=.23 else 2)
			counts[kind]+=1
			if kind!=0: continue
			var top:=Shoals.MAP.get_pixelv(i).lerp(Shoals.MAP.get_pixelv(i+Vector2i.RIGHT),q.x-i.x)
			var bottom:=Shoals.MAP.get_pixelv(i+Vector2i.DOWN).lerp(Shoals.MAP.get_pixelv(i+Vector2i.ONE),q.x-i.x)
			var vector:=top.lerp(bottom,q.y-i.y)
			var direction:=Vector2(vector.r,vector.g)*255.-Vector2(128.,128.)
			check(direction.length()>.61*127.,"No river current at boulder")
			var shift:=direction.normalized()*stone.w*3.
			if wake(p+shift).g>wake(p-shift).g: downstream+=1
			check(wake(p).g>.45,"Boulder missing its silt plume")
	check(counts.min()>0 and downstream>.8*counts[0],"Missing gravel or sediment flowing upstream")
	print("RIVER SHOALS ",counts," boulders, cobbles, pebbles, ",downstream," downstream plumes, failures ",failures)
	quit(1 if failures else 0)
