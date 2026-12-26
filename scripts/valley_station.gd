extends RefCounted
## The station and four bays fit inside a 120 m square. All measurements in
## this file are relative to the centre of that square, with south positive.
const Land=preload("res://scripts/world_extent.gd")
const SURVEY:=Vector2i(320,1020)
const CENTRE:=(SURVEY-Land.ORIGIN)/2
const ROAD:=[Vector4i(-38,-38,76,2),Vector4i(-38,34,76,2),Vector4i(-38,-38,-76,2),Vector4i(34,-38,-76,2)]
# Eight-metre entrances from the ring to the two west aprons, southeast
# apron and front delivery dock. Coordinates are the north-west corners.
const ENTRIES:=[Vector2i(-68,-36),Vector2i(-68,20),Vector2i(60,20),Vector2i(-4,60)]
const LOTS:={"WN":Vector2i(-60,-60),"WS":Vector2i(-60,0),"ES":Vector2i(20,0)}
# Original rear chimney axis, in Godot coordinates (+Z south).
const START:=Vector2(10.7,-1.3)
const FALL:=Vector2(.70710678,.70710678)
const LENGTH:=46.
static var debris:=_fallen_tiles()

static func _fallen_tiles() -> Array[Rect2i]:
	var strips:Array[Rect2i]=[]
	for z in range(1,24):
		var row:=Rect2i()
		for x in range(10,30):
			var p:=Vector2(2*x+1,2*z+1)
			if p.distance_to(Geometry2D.get_closest_point_to_segment(p,START,START+FALL*LENGTH))>3.62: continue
			var cell:=Rect2i(CENTRE+Vector2i(x,z),Vector2i.ONE)
			row=cell if not row.has_area() else row.merge(cell)
		if row.has_area(): strips.append(row)
	return strips

static func ring() -> Array[Rect2i]:
	var regions:=preload("res://scripts/street_plan.gd").regions(ROAD)
	for r in regions.size(): regions[r].position+=CENTRE
	for e in ENTRIES: regions.append(Rect2i(CENTRE+e/2,Vector2i(4,4)))
	return regions
