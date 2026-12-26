extends RefCounted
## Builds a hall's meshes (enclosures.gd, enclosure.gdshader) from its rectangle, doors and
## the openings ports pass through, over the ground as it lies:
## - a concrete floor;
## - walls on the outline: a brick plinth, box-profile steel cladding above it, a framed
##   doorway with its shutter rolled up in each door, and a framed opening banded in the
##   port's class colour wherever a port passes through;
## - exposed steel I-section columns every bay and at the corners, gutters and downpipes;
## - a low-pitched roof with its ridge along the longer side, gable ends, and a raised
##   ridge vent (a monitor with louvred sides) along the middle bays.
## Every surface carries its material in the vertex colour (alpha: id; rgb: a tint) and
## its UV in metres, so one material draws the whole hall.
const TILE:=2.0
## Material ids (enclosure.gdshader).
enum {BRICK, CLADDING, STEEL, SHUTTER, LOUVRE, BAND, DARK, ROOF, CONCRETE, INNER, HAZARD}
const THICK:=0.22
const OVERHANG:=0.45
const Enclosures=preload("res://scripts/enclosures.gd")
## How far a wall poster's board stands out from the wall's outline (clear of the columns'
## flanges), and its paint.
const MOUNT:=THICK*0.5+0.45
const POSTER_PAINT:=Color("ddd5bf")

## Built meshes: walls (with the floor, the frame, the gables and the wall posters' boards)
## and roof (with the ridge vent and the roof posters' boards); the height the walls are
## cut down to when cut away (just over the plinth); the eaves, the top of the ridge vent
## and the highest ground under the hall; the hall's frame (frame()); and where each poster
## hangs (its face and transform, for its lettering).
static func build(hall: Dictionary, kit: Dictionary, openings: Array, ground: Callable) -> Dictionary:
	var f:=frame(hall,kit,ground)
	var r: Rect2i=f.r
	var doors: Array=Enclosures.doors(hall)
	var walls:=SurfaceTool.new()
	walls.begin(Mesh.PRIMITIVE_TRIANGLES)
	var roof:=SurfaceTool.new()
	roof.begin(Mesh.PRIMITIVE_TRIANGLES)
	var x0: float=f.x0
	var z0: float=f.z0
	var x1: float=f.x1
	var z1: float=f.z1
	_floor(walls,r,ground)
	# Doors and openings by edge.
	var holes:={}
	for d in doors: holes[_edge_id(d[0],d[1])]={"door":true}
	for o in openings: holes[_edge_id(o.tile,o.direction)]=o
	var sides:=[
		{"start":Vector3(x0,0,z0),"along":Vector3.RIGHT,"out":Vector3.FORWARD,"tiles":r.size.x,"first":r.position,"step":Vector2i.RIGHT,"dir":Vector2i.UP},
		{"start":Vector3(x1,0,z0),"along":Vector3.BACK,"out":Vector3.RIGHT,"tiles":r.size.y,"first":Vector2i(r.end.x-1,r.position.y),"step":Vector2i.DOWN,"dir":Vector2i.RIGHT},
		{"start":Vector3(x1,0,z1),"along":Vector3.LEFT,"out":Vector3.BACK,"tiles":r.size.x,"first":Vector2i(r.end.x-1,r.end.y-1),"step":Vector2i.LEFT,"dir":Vector2i.DOWN},
		{"start":Vector3(x0,0,z1),"along":Vector3.FORWARD,"out":Vector3.LEFT,"tiles":r.size.y,"first":Vector2i(r.position.x,r.end.y-1),"step":Vector2i.UP,"dir":Vector2i.LEFT},
	]
	for side in sides: _wall(walls,side,holes,ground,f.plinth,f.eave,f.door_height,f.bay)
	_gables(walls,x0,z0,x1,z1,f.along_x,f.eave,f.ridge)
	_roof(roof,x0,z0,x1,z1,f.along_x,f.eave,f.pitch,f.ridge)
	_monitor(roof,x0,z0,x1,z1,f.along_x,f.length,f.span,f.ridge,f.pitch,f.bay)
	_gutters(walls,x0,z0,x1,z1,f.along_x,f.eave,f.pitch,ground)
	var posters:=[]
	for poster in hall.get("posters",[]):
		var xform:=poster_transform(f,poster)
		_poster(walls if poster.face=="wall" else roof,xform,poster.face=="wall")
		posters.append({"face":str(poster.face),"xform":xform})
	return {"walls":walls.commit(),"roof":roof.commit(),"cut":float(f.plinth)+0.05,"eave":f.eave,"ridge":float(f.ridge)+0.9,"top_ground":f.top_ground,"frame":f,"posters":posters}

## The measures a hall is built to: its rectangle and corners (metres), the highest ground
## under it, over which the eaves and the plinth course stand level, its door height and
## bay, and its roof: the ridge along the longer side (x or z) at `centre` across it, from
## a0 to a1 along it, its pitch, half span and slope length to the wall line.
static func frame(hall: Dictionary, kit: Dictionary, ground: Callable) -> Dictionary:
	var r: Rect2i=Enclosures.rect(hall)
	var x0:=r.position.x*TILE
	var z0:=r.position.y*TILE
	var x1:=r.end.x*TILE
	var z1:=r.end.y*TILE
	var top_ground:=-INF
	for y in range(r.position.y,r.end.y+1):
		for x in range(r.position.x,r.end.x+1):
			top_ground=maxf(top_ground,float(ground.call(Vector3(x*TILE,0,y*TILE))))
	var eave:=top_ground+float(kit.get("eave_height",5.6))
	var pitch:=deg_to_rad(float(kit.get("pitch_degrees",12)))
	var along_x:=r.size.x>=r.size.y
	var span:=(z1-z0) if along_x else (x1-x0)
	return {"r":r,"x0":x0,"z0":z0,"x1":x1,"z1":z1,"top_ground":top_ground,"eave":eave,
		"plinth":top_ground+float(kit.get("plinth_height",1.2)),"door_height":float(kit.get("door_height",3.4)),"bay":int(kit.get("bay_tiles",3)),
		"pitch":pitch,"along_x":along_x,"length":(x1-x0) if along_x else (z1-z0),"span":span,"half":span*0.5,
		"ridge":eave+span*0.5*tan(pitch),"slope":span*0.5/cos(pitch),"centre":(z0+z1)*0.5 if along_x else (x0+x1)*0.5,
		"a0":x0 if along_x else z0,"a1":x1 if along_x else z1,"tiles_along":r.size.x if along_x else r.size.y}

## Where a poster hangs (enclosures.gd): its centre, and its basis with x along it (as read
## from outside), y up it and z out of it. A wall poster stands off the cladding on
## brackets, clear of the columns; a roof poster lies on its slope, low toward the eaves.
static func poster_transform(f: Dictionary, poster: Dictionary) -> Transform3D:
	var side:=Vector2i(int(poster.side[0]),int(poster.side[1]))
	var at:=int(poster.at)
	var r: Rect2i=f.r
	var size:=Enclosures.POSTER_SIZE
	if poster.face=="wall":
		var out:=Vector3(side.x,0,side.y)
		var y:=float(f.top_ground)+Enclosures.POSTER_BOTTOM+size*0.5
		var centre: Vector3=Vector3((r.position.x+at)*TILE+size*0.5,y,f.z0 if side.y<0 else f.z1) if side.y!=0 else Vector3(f.x0 if side.x<0 else f.x1,y,(r.position.y+at)*TILE+size*0.5)
		return Transform3D(Basis(Vector3.UP.cross(out),Vector3.UP,out),centre+out*MOUNT)
	var s:=float(side.y if f.along_x else side.x)
	var pitch: float=f.pitch
	var a:=((r.position.x if f.along_x else r.position.y)+at)*TILE+size*0.5
	var d:=float(f.slope)-Enclosures.POSTER_EAVE_GAP-size*0.5
	var centre:=_ridge_point(f.along_x,a,s*d*cos(pitch),float(f.ridge)+0.06-d*sin(pitch)+0.07,f.centre)
	var normal:=_ridge_point(f.along_x,0.0,s*sin(pitch),cos(pitch),0.0).normalized()
	var up:=_ridge_point(f.along_x,0.0,-s*cos(pitch),sin(pitch),0.0).normalized()
	return Transform3D(Basis(up.cross(normal),up,normal),centre)

## The poster slot that a ray (from the camera) meets first on a hall, on the outer face of
## a wall below the eaves or on a slope of its roof: {face, side, at, distance}, the slot's
## two tiles centred near the point it meets; {} if it misses the hall.
static func poster_hit(f: Dictionary, origin: Vector3, ray: Vector3) -> Dictionary:
	var best:={}
	var r: Rect2i=f.r
	for side in [Vector2i.UP,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT]:
		var out:=Vector3(side.x,0,side.y)
		var facing:=ray.dot(out)
		if facing>-1e-4: continue
		var face: Vector3=(Vector3(0,0,f.z0 if side.y<0 else f.z1) if side.y!=0 else Vector3(f.x0 if side.x<0 else f.x1,0,0))+out*THICK*0.5
		var t:=(face-origin).dot(out)/facing
		var p:=origin+ray*t
		var u: float=(p.x-float(f.x0)) if side.y!=0 else (p.z-float(f.z0))
		var count:=r.size.x if side.y!=0 else r.size.y
		if t<=0.0 or u<0.0 or u>count*TILE or p.y<float(f.top_ground)-1.0 or p.y>float(f.eave): continue
		if best.is_empty() or t<float(best.distance): best={"face":"wall","side":[side.x,side.y],"at":clampi(floori(u/TILE-0.5),0,count-2),"distance":t}
	for s in [-1,1]:
		var normal:=_ridge_point(f.along_x,0.0,s*sin(f.pitch),cos(f.pitch),0.0).normalized()
		var facing:=ray.dot(normal)
		if facing>-1e-4: continue
		var t:=(_ridge_point(f.along_x,0.0,0.0,float(f.ridge)+0.06,f.centre)-origin).dot(normal)/facing
		var p:=origin+ray*t
		var a: float=p.x if f.along_x else p.z
		var b: float=(p.z if f.along_x else p.x)-float(f.centre)
		if t<=0.0 or b*s<0.0 or absf(b)>float(f.half)+OVERHANG or a<float(f.a0) or a>float(f.a1): continue
		if best.is_empty() or t<float(best.distance):
			var side: Vector2i=Vector2i(0,s) if f.along_x else Vector2i(s,0)
			best={"face":"roof","side":[side.x,side.y],"at":clampi(floori((a-float(f.a0))/TILE-0.5),0,int(f.tiles_along)-2),"distance":t}
	return best

## A poster's board, 4 m square: a pale painted panel in a frame painted like the hall's
## steel, and on a wall the four brackets that hold it off the cladding.
static func _poster(st: SurfaceTool, xform: Transform3D, on_wall: bool) -> void:
	var h:=Enclosures.POSTER_SIZE*0.5
	_oriented_box(st,xform,Vector3(-h,-h,-0.03),Vector3(h,h,0.03),_colour(BAND,POSTER_PAINT))
	var steel:=_colour(STEEL)
	var w:=0.1
	_oriented_box(st,xform,Vector3(-h,h-w,0.03),Vector3(h,h,0.06),steel)
	_oriented_box(st,xform,Vector3(-h,-h,0.03),Vector3(h,-h+w,0.06),steel)
	_oriented_box(st,xform,Vector3(-h,-h+w,0.03),Vector3(-h+w,h-w,0.06),steel)
	_oriented_box(st,xform,Vector3(h-w,-h+w,0.03),Vector3(h,h-w,0.06),steel)
	if on_wall:
		for x in [-h+0.4,h-0.4]:
			for y in [-h+0.4,h-0.4]: _oriented_box(st,xform,Vector3(x-0.05,y-0.05,-(MOUNT-THICK*0.5)),Vector3(x+0.05,y+0.05,-0.03),steel)

## A box in a transform's frame (lo and hi in its local coordinates).
static func _oriented_box(st: SurfaceTool, xform: Transform3D, lo: Vector3, hi: Vector3, colour: Color) -> void:
	var c:=[]
	for k in range(8): c.append(xform*Vector3(hi.x if (k&1)!=0 else lo.x,hi.y if (k&2)!=0 else lo.y,hi.z if (k&4)!=0 else lo.z))
	var faces:=[[0,2,3,1,Vector3.FORWARD],[4,5,7,6,Vector3.BACK],[0,4,6,2,Vector3.LEFT],[1,3,7,5,Vector3.RIGHT],[2,6,7,3,Vector3.UP],[0,1,5,4,Vector3.DOWN]]
	for face in faces:
		var n: Vector3=(xform.basis*face[4]).normalized()
		_quad(st,c[face[0]],c[face[1]],c[face[2]],c[face[3]],Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,1),n,colour)

static func _edge_id(tile: Vector2i, direction: Vector2i) -> Vector4i:
	return Vector4i(tile.x,tile.y,direction.x,direction.y)

static func _colour(id: int, tint: Color=Color.WHITE) -> Color:
	return Color(tint.r,tint.g,tint.b,(float(id)+0.5)/16.0)

## One triangle, wound so its front faces along `normal` (Godot's front faces wind
## clockwise seen from the front).
static func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, ua: Vector2, ub: Vector2, uc: Vector2, normal: Vector3, colour: Color) -> void:
	if (b-a).cross(c-a).dot(normal)>0.0:
		var t:=b; b=c; c=t
		var tu:=ub; ub=uc; uc=tu
	for v in [[a,ua],[b,ub],[c,uc]]:
		st.set_normal(normal)
		st.set_color(colour)
		st.set_uv(v[1])
		st.add_vertex(v[0])

static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, ua: Vector2, ub: Vector2, uc: Vector2, ud: Vector2, normal: Vector3, colour: Color) -> void:
	_tri(st,a,b,c,ua,ub,uc,normal,colour)
	_tri(st,a,c,d,ua,uc,ud,normal,colour)

## An axis-aligned box (UV from its world position, so patterns meet across faces).
static func _box(st: SurfaceTool, lo: Vector3, hi: Vector3, colour: Color) -> void:
	var p:=[Vector3(lo.x,lo.y,lo.z),Vector3(hi.x,lo.y,lo.z),Vector3(hi.x,hi.y,lo.z),Vector3(lo.x,hi.y,lo.z),
		Vector3(lo.x,lo.y,hi.z),Vector3(hi.x,lo.y,hi.z),Vector3(hi.x,hi.y,hi.z),Vector3(lo.x,hi.y,hi.z)]
	var faces:=[[0,1,2,3,Vector3.FORWARD],[5,4,7,6,Vector3.BACK],[4,0,3,7,Vector3.LEFT],[1,5,6,2,Vector3.RIGHT],[3,2,6,7,Vector3.UP],[4,5,1,0,Vector3.DOWN]]
	for f in faces:
		var n: Vector3=f[4]
		var uv:=func(v: Vector3) -> Vector2: return Vector2(v.x+v.z,v.y) if absf(n.y)<0.5 else Vector2(v.x,v.z)
		_quad(st,p[f[0]],p[f[1]],p[f[2]],p[f[3]],uv.call(p[f[0]]),uv.call(p[f[1]]),uv.call(p[f[2]]),uv.call(p[f[3]]),n,colour)

## A box along a wall: u along it, n out of it, both unit and horizontal.
static func _wall_box(st: SurfaceTool, origin: Vector3, along: Vector3, out: Vector3, u0: float, u1: float, n0: float, n1: float, y0: float, y1: float, colour: Color) -> void:
	var a:=origin+along*u0+out*n0
	var b:=origin+along*u1+out*n1
	_box(st,Vector3(minf(a.x,b.x),y0,minf(a.z,b.z)),Vector3(maxf(a.x,b.x),y1,maxf(a.z,b.z)),colour)

static func _floor(st: SurfaceTool, r: Rect2i, ground: Callable) -> void:
	var colour:=_colour(CONCRETE)
	for y in range(r.position.y,r.end.y):
		for x in range(r.position.x,r.end.x):
			var c:=[Vector3(x,0,y),Vector3(x+1,0,y),Vector3(x+1,0,y+1),Vector3(x,0,y+1)]
			var p:=[]
			for k in c:
				var w: Vector3=k*TILE
				p.append(Vector3(w.x,float(ground.call(w))+0.04,w.z))
			_quad(st,p[0],p[1],p[2],p[3],Vector2(p[0].x,p[0].z),Vector2(p[1].x,p[1].z),Vector2(p[2].x,p[2].z),Vector2(p[3].x,p[3].z),Vector3.UP,colour)

## The rectangles of a wall segment's face, round its hole: u from 0 to `length`, v from
## bottom to top.
static func _around(length: float, bottom: float, top: float, hole: Rect2) -> Array:
	if not hole.has_area(): return [Rect2(0,bottom,length,top-bottom)]
	var parts:=[]
	var hu0:=hole.position.x
	var hu1:=hole.end.x
	if hu0>0.0: parts.append(Rect2(0,bottom,hu0,top-bottom))
	if hu1<length: parts.append(Rect2(hu1,bottom,length-hu1,top-bottom))
	if hole.position.y>bottom: parts.append(Rect2(hu0,bottom,hu1-hu0,hole.position.y-bottom))
	if hole.end.y<top: parts.append(Rect2(hu0,hole.end.y,hu1-hu0,top-hole.end.y))
	return parts

## A face of a wall between u0..u1 and v0..v1 (the plane `offset` out from the outline).
static func _face(st: SurfaceTool, start: Vector3, along: Vector3, out: Vector3, offset: float, u0: float, u1: float, v0: float, v1: float, normal: Vector3, colour: Color, u_base: float) -> void:
	var a:=start+along*u0+out*offset
	var b:=start+along*u1+out*offset
	_quad(st,Vector3(a.x,v0,a.z),Vector3(b.x,v0,b.z),Vector3(b.x,v1,b.z),Vector3(a.x,v1,a.z),
		Vector2(u_base+u0,v0),Vector2(u_base+u1,v0),Vector2(u_base+u1,v1),Vector2(u_base+u0,v1),normal,colour)

static func _wall(st: SurfaceTool, side: Dictionary, holes: Dictionary, ground: Callable, plinth: float, eave: float, door_height: float, bay: int) -> void:
	var start: Vector3=side.start
	var along: Vector3=side.along
	var out: Vector3=side.out
	var tiles: int=side.tiles
	var u_base:=start.x*absf(along.x)+start.z*absf(along.z)
	for i in range(tiles):
		var tile: Vector2i=side.first+side.step*i
		var u0:=i*TILE
		var u1:=u0+TILE
		# The wall runs a little past the corners so the sides meet.
		var e0:=u0-(THICK*0.5 if i==0 else 0.0)
		var e1:=u1+(THICK*0.5 if i==tiles-1 else 0.0)
		var g0:=float(ground.call(start+along*u0))
		var g1:=float(ground.call(start+along*u1))
		var bottom:=minf(g0,g1)-0.4
		var hole:=Rect2()
		var hole_info: Dictionary=holes.get(_edge_id(tile,side.dir),{})
		var mid_ground:=float(ground.call(start+along*(u0+u1)*0.5))
		if hole_info.get("door",false):
			hole=Rect2(u0+0.15,bottom,TILE-0.3,mid_ground+door_height-bottom)
			hole_info={"door":true,"ground":mid_ground}
		elif not hole_info.is_empty():
			var size:=_aperture(str(hole_info.transport))
			var centre:=mid_ground+float(hole_info.height)
			hole=Rect2(u0+(TILE-size.x)*0.5,centre-size.y*0.5,size.x,size.y)
		for part in _around(e1-e0,bottom,eave,Rect2(hole.position-Vector2(e0,0),hole.size)):
			var p0: float=e0+part.position.x
			var p1: float=e0+part.end.x
			# Below the plinth course, brick both sides (standing a little proud outside); above
			# it, cladding outside and a liner within.
			if part.position.y<plinth:
				var top:=minf(part.end.y,plinth)
				_face(st,start,along,out,THICK*0.5+0.04,p0,p1,part.position.y,top,out,_colour(BRICK),u_base)
				_face(st,start,along,out,-THICK*0.5,p0,p1,part.position.y,top,-out,_colour(BRICK),u_base)
			if part.end.y>plinth:
				var low:=maxf(part.position.y,plinth)
				_face(st,start,along,out,THICK*0.5,p0,p1,low,part.end.y,out,_colour(CLADDING),u_base)
				_face(st,start,along,out,-THICK*0.5,p0,p1,low,part.end.y,-out,_colour(INNER),u_base)
		# The flashing where the cladding meets the brick, broken by a hole across it.
		var runs:=[Vector2(e0,e1)]
		if hole.has_area() and hole.position.y<plinth+0.03 and hole.end.y>plinth-0.02: runs=[Vector2(e0,hole.position.x),Vector2(hole.end.x,e1)]
		for run in runs:
			if run.y-run.x>0.01: _wall_box(st,start,along,out,run.x,run.y,THICK*0.5-0.01,THICK*0.5+0.09,plinth-0.02,plinth+0.03,_colour(STEEL))
		if hole.has_area(): _frame(st,start,along,out,hole,hole_info,u_base)
	# Columns: exposed I-sections every bay, and posts at the corners (each side starts with
	# one).
	var length:=tiles*TILE
	var u:=0.0
	while u<=length+0.01:
		var g:=float(ground.call(start+along*u))-0.1
		if u<0.01: _wall_box(st,start,along,out,-THICK*0.5-0.2,-THICK*0.5+0.2,THICK*0.5,THICK*0.5+0.42,g,eave+0.08,_colour(STEEL))
		elif u<length-0.01: _column(st,start,along,out,u,g,eave)
		u+=bay*TILE

## An I-section column standing against the wall's outside at u.
static func _column(st: SurfaceTool, start: Vector3, along: Vector3, out: Vector3, u: float, bottom: float, eave: float) -> void:
	var steel:=_colour(STEEL)
	var face:=THICK*0.5+0.04
	_wall_box(st,start,along,out,u-0.17,u+0.17,face,face+0.035,bottom,eave+0.05,steel)
	_wall_box(st,start,along,out,u-0.17,u+0.17,face+0.33,face+0.365,bottom,eave+0.05,steel)
	_wall_box(st,start,along,out,u-0.016,u+0.016,face+0.035,face+0.33,bottom,eave+0.05,steel)
	_wall_box(st,start,along,out,u-0.28,u+0.28,face-0.02,face+0.5,bottom,bottom+0.22,_colour(CONCRETE))

## A doorway's or an opening's frame; a doorway's shutter rolled up in its box above it;
## an opening's band in its port's class colour.
static func _frame(st: SurfaceTool, start: Vector3, along: Vector3, out: Vector3, hole: Rect2, info: Dictionary, u_base: float) -> void:
	var a:=hole.position.x
	var b:=hole.end.x
	var lo:=hole.position.y
	var hi:=hole.end.y
	var inner:=-THICK*0.5
	var outer:=THICK*0.5+0.04
	# Reveals: the wall's thickness round the hole.
	var dark:=_colour(DARK)
	_face_v(st,start,along,out,a,inner,outer,lo,hi,along,dark)
	_face_v(st,start,along,out,b,inner,outer,lo,hi,-along,dark)
	if info.get("door",false):
		var steel:=_colour(STEEL)
		var waist:=float(info.get("ground",lo))+1.1
		_face_h(st,start,along,out,a,b,inner,outer,hi,Vector3.DOWN,dark)
		# The jambs, striped in safety yellow up to waist height, and the head.
		_wall_box(st,start,along,out,a-0.14,a,outer-0.02,outer+0.16,lo,waist,_colour(HAZARD))
		_wall_box(st,start,along,out,b,b+0.14,outer-0.02,outer+0.16,lo,waist,_colour(HAZARD))
		_wall_box(st,start,along,out,a-0.14,a,outer-0.02,outer+0.16,waist,hi+0.12,steel)
		_wall_box(st,start,along,out,b,b+0.14,outer-0.02,outer+0.16,waist,hi+0.12,steel)
		_wall_box(st,start,along,out,a-0.14,b+0.14,outer-0.02,outer+0.16,hi,hi+0.14,steel)
		# The shutter's box, and the guide rails the shutter runs down.
		_wall_box(st,start,along,out,a-0.1,b+0.1,outer+0.16,outer+0.6,hi+0.14,hi+0.62,_colour(SHUTTER))
		return
	var band:=_colour(BAND,preload("res://scripts/style_tokens.gd").port_color(str(info.transport)))
	var w:=0.09
	_wall_box(st,start,along,out,a-w,b+w,outer-0.02,outer+0.06,hi,hi+w,band)
	_wall_box(st,start,along,out,a-w,b+w,outer-0.02,outer+0.06,lo-w,lo,band)
	_wall_box(st,start,along,out,a-w,a,outer-0.02,outer+0.06,lo,hi,band)
	_wall_box(st,start,along,out,b,b+w,outer-0.02,outer+0.06,lo,hi,band)
	# Sill and head of the opening.
	_face_h(st,start,along,out,a,b,inner,outer,lo,Vector3.UP,dark)
	_face_h(st,start,along,out,a,b,inner,outer,hi,Vector3.DOWN,dark)

## A vertical face across the wall (a reveal), at u, from n0 to n1.
static func _face_v(st: SurfaceTool, start: Vector3, along: Vector3, out: Vector3, u: float, n0: float, n1: float, v0: float, v1: float, normal: Vector3, colour: Color) -> void:
	var a:=start+along*u+out*n0
	var b:=start+along*u+out*n1
	_quad(st,Vector3(a.x,v0,a.z),Vector3(b.x,v0,b.z),Vector3(b.x,v1,b.z),Vector3(a.x,v1,a.z),Vector2(n0,v0),Vector2(n1,v0),Vector2(n1,v1),Vector2(n0,v1),normal,colour)

## A horizontal face across the wall (a sill or a head).
static func _face_h(st: SurfaceTool, start: Vector3, along: Vector3, out: Vector3, u0: float, u1: float, n0: float, n1: float, y: float, normal: Vector3, colour: Color) -> void:
	var a:=start+along*u0+out*n0
	var b:=start+along*u1+out*n0
	var c:=start+along*u1+out*n1
	var d:=start+along*u0+out*n1
	_quad(st,Vector3(a.x,y,a.z),Vector3(b.x,y,b.z),Vector3(c.x,y,c.z),Vector3(d.x,y,d.z),Vector2(u0,n0),Vector2(u1,n0),Vector2(u1,n1),Vector2(u0,n1),normal,colour)

## How big a hole a port's class needs (metres across and high).
static func _aperture(transport: String) -> Vector2:
	if transport in ["palletized","hot_cast_steel","molten_iron","molten_steel","bulk","carbon"]: return Vector2(1.3,0.9)
	if transport in ["air","exhaust","heat"]: return Vector2(0.8,0.8)
	return Vector2(0.6,0.6)

## The triangles above the eaves at the ends of the ridge.
static func _gables(st: SurfaceTool, x0: float, z0: float, x1: float, z1: float, along_x: bool, eave: float, ridge: float) -> void:
	var clad:=_colour(CLADDING)
	var inner:=_colour(INNER)
	if along_x:
		var mid:=(z0+z1)*0.5
		for end in [[x0,Vector3.LEFT],[x1,Vector3.RIGHT]]:
			for face in [[THICK*0.5,end[1],clad],[-THICK*0.5,-end[1],inner]]:
				var x: float=end[0]+end[1].x*face[0]
				_tri(st,Vector3(x,eave,z0),Vector3(x,eave,z1),Vector3(x,ridge,mid),Vector2(z0,eave),Vector2(z1,eave),Vector2(mid,ridge),face[1],face[2])
	else:
		var mid:=(x0+x1)*0.5
		for end in [[z0,Vector3.FORWARD],[z1,Vector3.BACK]]:
			for face in [[THICK*0.5,end[1],clad],[-THICK*0.5,-end[1],inner]]:
				var z: float=end[0]+end[1].z*face[0]
				_tri(st,Vector3(x0,eave,z),Vector3(x1,eave,z),Vector3(mid,ridge,z),Vector2(x0,eave),Vector2(x1,eave),Vector2(mid,ridge),face[1],face[2])

## Maps a point given along the ridge (a), across it (b, from the ridge line) and up (y)
## to the world.
static func _ridge_point(along_x: bool, a: float, b: float, y: float, centre: float) -> Vector3:
	return Vector3(a,y,centre+b) if along_x else Vector3(centre+b,y,a)

static func _roof(st: SurfaceTool, x0: float, z0: float, x1: float, z1: float, along_x: bool, eave: float, pitch: float, ridge: float) -> void:
	var a0:=(x0 if along_x else z0)-OVERHANG*0.8
	var a1:=(x1 if along_x else z1)+OVERHANG*0.8
	var centre:=(z0+z1)*0.5 if along_x else (x0+x1)*0.5
	var half:=((z1-z0) if along_x else (x1-x0))*0.5
	var drop:=OVERHANG*tan(pitch)
	var sheet:=_colour(ROOF)
	var under:=_colour(DARK)
	var steel:=_colour(STEEL)
	var slope_len:=(half+OVERHANG)/cos(pitch)
	for s in [-1.0,1.0]:
		var edge: float=s*(half+OVERHANG)
		var n:=_ridge_point(along_x,0.0,s*sin(pitch),cos(pitch),0.0).normalized()
		var p0:=_ridge_point(along_x,a0,0.0,ridge+0.06,centre)
		var p1:=_ridge_point(along_x,a1,0.0,ridge+0.06,centre)
		var p2:=_ridge_point(along_x,a1,edge,eave-drop+0.06,centre)
		var p3:=_ridge_point(along_x,a0,edge,eave-drop+0.06,centre)
		_quad(st,p0,p1,p2,p3,Vector2(a0,0),Vector2(a1,0),Vector2(a1,slope_len),Vector2(a0,slope_len),n,sheet)
		var t:=Vector3.UP*-0.12
		_quad(st,p0+t,p1+t,p2+t,p3+t,Vector2(a0,0),Vector2(a1,0),Vector2(a1,slope_len),Vector2(a0,slope_len),-n,under)
		# Fascia along the eaves and barge boards up the gables.
		var down:=Vector3.DOWN*0.22
		var outward:=_ridge_point(along_x,0.0,s,0.0,0.0)
		_quad(st,p3,p2,p2+down,p3+down,Vector2(a0,0),Vector2(a1,0),Vector2(a1,0.2),Vector2(a0,0.2),outward,steel)
		for end in [[p0,p3,-1.0],[p1,p2,1.0]]:
			var along_dir:=_ridge_point(along_x,end[2],0.0,0.0,0.0)
			_quad(st,end[0],end[1],end[1]+down,end[0]+down,Vector2(0,0),Vector2(slope_len,0),Vector2(slope_len,0.2),Vector2(0,0.2),along_dir,steel)
	# Ridge capping.
	var lo:=_ridge_point(along_x,a0,-0.18,ridge+0.02,centre)
	var hi:=_ridge_point(along_x,a1,0.18,ridge+0.14,centre)
	_box(st,Vector3(minf(lo.x,hi.x),lo.y,minf(lo.z,hi.z)),Vector3(maxf(lo.x,hi.x),hi.y,maxf(lo.z,hi.z)),steel)

## The ridge vent: a raised monitor along the middle bays, louvred on both sides under its
## own small roof, letting the heat of the furnaces out (on a hall of three bays or more).
static func _monitor(st: SurfaceTool, x0: float, z0: float, x1: float, z1: float, along_x: bool, length: float, span: float, ridge: float, pitch: float, bay: int) -> void:
	var bay_m:=bay*TILE
	if length<bay_m*3.0-0.01: return
	var a0:=(x0 if along_x else z0)+bay_m
	var a1:=(x1 if along_x else z1)-bay_m
	var centre:=(z0+z1)*0.5 if along_x else (x0+x1)*0.5
	var half:=clampf(span*0.12,1.0,2.0)
	var low:=ridge-half*tan(pitch)
	var top:=ridge+0.75
	var louvre:=_colour(LOUVRE)
	var clad:=_colour(CLADDING)
	var sheet:=_colour(ROOF)
	var steel:=_colour(STEEL)
	for s in [-1.0,1.0]:
		var n:=_ridge_point(along_x,0.0,s,0.0,0.0)
		var p0:=_ridge_point(along_x,a0,s*half,low,centre)
		var p1:=_ridge_point(along_x,a1,s*half,low,centre)
		_quad(st,p0,p1,Vector3(p1.x,top,p1.z),Vector3(p0.x,top,p0.z),Vector2(a0,low),Vector2(a1,low),Vector2(a1,top),Vector2(a0,top),n,louvre)
		# Its roof.
		var edge: float=s*(half+0.35)
		var crest:=top+(half+0.35)*tan(pitch)
		var roof_n:=_ridge_point(along_x,0.0,s*sin(pitch),cos(pitch),0.0).normalized()
		var q0:=_ridge_point(along_x,a0-0.3,0.0,crest+0.05,centre)
		var q1:=_ridge_point(along_x,a1+0.3,0.0,crest+0.05,centre)
		var q2:=_ridge_point(along_x,a1+0.3,edge,top-0.02,centre)
		var q3:=_ridge_point(along_x,a0-0.3,edge,top-0.02,centre)
		var slope:=(half+0.35)/cos(pitch)
		_quad(st,q0,q1,q2,q3,Vector2(a0,0),Vector2(a1,0),Vector2(a1,slope),Vector2(a0,slope),roof_n,sheet)
		_quad(st,q0+Vector3.DOWN*0.08,q1+Vector3.DOWN*0.08,q2+Vector3.DOWN*0.08,q3+Vector3.DOWN*0.08,Vector2(a0,0),Vector2(a1,0),Vector2(a1,slope),Vector2(a0,slope),-roof_n,_colour(DARK))
		_quad(st,q3,q2,q2+Vector3.DOWN*0.12,q3+Vector3.DOWN*0.12,Vector2(a0,0),Vector2(a1,0),Vector2(a1,0.12),Vector2(a0,0.12),n,steel)
	# Its ends.
	for end in [[a0,-1.0],[a1,1.0]]:
		var n:=_ridge_point(along_x,end[1],0.0,0.0,0.0)
		var crest:=top+half*tan(pitch)
		var l:=_ridge_point(along_x,end[0],-half,low,centre)
		var r:=_ridge_point(along_x,end[0],half,low,centre)
		_quad(st,l,r,Vector3(r.x,top,r.z),Vector3(l.x,top,l.z),Vector2(-half,low),Vector2(half,low),Vector2(half,top),Vector2(-half,top),n,clad)
		var apex:=_ridge_point(along_x,end[0],0.0,crest,centre)
		_tri(st,Vector3(l.x,top,l.z),Vector3(r.x,top,r.z),apex,Vector2(-half,top),Vector2(half,top),Vector2(0,crest),n,clad)

## Gutters along the eaves and downpipes at the corners.
static func _gutters(st: SurfaceTool, x0: float, z0: float, x1: float, z1: float, along_x: bool, eave: float, pitch: float, ground: Callable) -> void:
	var steel:=_colour(STEEL)
	var drop:=OVERHANG*tan(pitch)
	var y:=eave-drop-0.18
	var reach:=OVERHANG+0.05
	if along_x:
		for z in [z0-reach,z1+reach]:
			_box(st,Vector3(x0-OVERHANG*0.8,y,z-0.09),Vector3(x1+OVERHANG*0.8,y+0.16,z+0.09),steel)
			for x in [x0+0.3,x1-0.3]:
				_box(st,Vector3(x-0.06,float(ground.call(Vector3(x,0,z)))-0.05,z-0.06),Vector3(x+0.06,y,z+0.06),steel)
	else:
		for x in [x0-reach,x1+reach]:
			_box(st,Vector3(x-0.09,y,z0-OVERHANG*0.8),Vector3(x+0.09,y+0.16,z1+OVERHANG*0.8),steel)
			for z in [z0+0.3,z1-0.3]:
				_box(st,Vector3(x-0.06,float(ground.call(Vector3(x,0,z)))-0.05,z-0.06),Vector3(x+0.06,y,z+0.06),steel)
