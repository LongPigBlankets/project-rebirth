extends "res://scripts/street_view.gd"
## The apron for each vacant bay can disappear independently when built over.
const Valley=preload("res://scripts/valley_station.gd")
var centre:Vector3
var ring:=false

func setup(at:Vector3,bay:String) -> void:
	centre=at
	if bay=="ring":
		ring=true
		build(Valley.ROAD)
		name="PerimeterRoad"
		return
	name="Apron"+bay
	rng.seed=hash(bay)
	origin=Vector3.ZERO
	along=Vector3.RIGHT
	crosswise=Vector3.BACK
	pavement.begin(Mesh.PRIMITIVE_TRIANGLES)
	trim.begin(Mesh.PRIMITIVE_TRIANGLES)
	pavement.set_normal(Vector3.UP)
	pavement.set_tangent(Plane(Vector3.RIGHT,1.))
	var corner:Vector2i=Valley.LOTS[bay]
	for x in range(corner.x,corner.x+40,4):
		for z in range(corner.y,corner.y+60,4):
			var p:=Vector2(x+2,z+2)
			var margin:=_margin(p,bay)
			if margin < -4.: continue
			for delta in [Vector2.ZERO,Vector2(4,0),Vector2(4,4),Vector2.ZERO,Vector2(4,4),Vector2(0,4)]:
				var point:Vector2=Vector2(x,z)+delta
				pavement.set_uv2(Vector2(-2.,_margin(point,bay)))
				pavement.set_uv(delta)
				pavement.add_vertex(_at(point.x,point.y))
			if margin<2.:
				for j in 8: _grass(x+rng.randf()*4.,z+rng.randf()*4.,.002)
				continue
			if rng.randf()<.22: _crack(x+2,z+2,rng.randf()*TAU,6)
			if rng.randf()<.38: _grass(x,z,.006)
			if rng.randf()<.19:
				for k in 12:
					var r:=rng.randf_range(.08,.5)
					_box(x+rng.randf_range(-1.,1.),z+rng.randf_range(-1.,1.),.004,r,r*.74,r*.64,KERB.darkened(rng.randf_range(.11,.55)))
	var first:=43 if bay=="ES" else -55
	var row:float={"ES":11.,"WS":13.,"WN":-49.}[bay]
	for x in range(first,59 if bay=="ES" else -21,3):
		for j in 6:
			if rng.randf()<.16: continue
			_box(x,row-2.5+j,.023,.117,.99,.006,Color("dbcca2").darkened(rng.randf_range(.14,.47)))
	_finish_street()

# The edge weathers away along the impact line and the joint between lots.
func _margin(p:Vector2,bay:String) -> float:
	if bay!="ES": return absf(p.y)-1.8
	var closest:=Geometry2D.get_closest_point_to_segment(p,Valley.START,Valley.START+Valley.FALL*Valley.LENGTH)
	return p.distance_to(closest)-8.25

func _at(u:float,v:float,y:=0.) -> Vector3:
	var p:=super._at(u,v,y)
	p.y+=Valley.Land.ground(centre.x+p.x,centre.z+p.z)-centre.y+.052
	return p

func _finish_street() -> void:
	if ring:
		origin=Vector3.ZERO
		along=Vector3.RIGHT
		crosswise=Vector3.BACK
		for e in Valley.ENTRIES:
			_paving(e.x,e.y,0.,8.,8.,0)
			_crack(e.x+3.,e.y+4.,rng.randf()*TAU,6)
	super._finish_street()

func _strip(length:float,width:float,lanes:int,terminal:int) -> void:
	# Follow the terrain while keeping the 7 m road paint repeat in phase.
	var start:=origin
	var offset:=0.
	while offset<length:
		origin=start+along*offset
		var span:=minf(14.,length-offset)
		var at_entrance:=false
		for entry in Valley.ENTRIES:
			var delta:=Vector3(entry.x,0,entry.y)-origin
			if absf(delta.dot(crosswise))!=width: continue
			var ahead:=delta.dot(along)
			if ahead==0.:
				span=8.
				at_entrance=true
				break
			if ahead>0.: span=minf(ahead,span)
		super._strip(span,width,0 if at_entrance else lanes,terminal)
		if lanes>0 and span>10.:
			_crack(6.,rng.randf_range(1.,width-1.),rng.randf()*TAU,8)
			if int(offset/14.)%3==0: _lamp(7.,-.46)
		offset+=span
	origin=start
