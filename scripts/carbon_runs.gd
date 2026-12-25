extends RefCounted
## Carbon inside the steelworks modules, where its port has moved to a shared edge (port_slide.gd; owner, 2026-12-25). Loose
## carbon goes in an open trough 1.2 m up, with a screw under the powder that pushes it along. What an Injection Lance blows
## with air goes in a closed pipe. The ways are worked out beforehand (tools/bake_molten_ways.gd), like those for liquid metal.
const LEVEL:=1.2
const KINDS:={"process_chamber":"carbon","carbon_feeder":"carbon","injection_lance":"carbon_in"}
## Half the cross-section: distance from the middle and height, from the bottom up over the rim and down inside to the powder.
const SHELL:=[Vector2(0,.94),Vector2(.14,.97),Vector2(.24,1.07),Vector2(.30,1.42),Vector2(.36,1.42),Vector2(.36,1.45),Vector2(.27,1.45),Vector2(.225,1.16)]
const BED:=.245
const BED_AT:=1.27
const PIPE:=.17
static func _runners(): return load("res://scripts/molten_runners.gd")

static func dress(model:Node3D,b,joints:Array) -> void:
	var old:=model.find_child("MovedCarbon",true,false)
	if old!=null: old.name="GoneCarbon"; old.free()
	var R=_runners(); var port:String=KINDS[b.kind]; var made:=Node3D.new(); made.name="MovedCarbon"
	for joint in joints:
		if joint.transport!="carbon": continue
		for way in R.used(b,port,[joint],false):
			if way.has("home"): continue
			var line:PackedVector2Array=R.line(way)
			if joint.closed: _pipe(made,line)
			else: _trough(made,line,-1. if b.kind=="carbon_feeder" else 1.)
			for name in way.get("aside",[]):
				var stock:=model.find_child(name,true,false)
				if stock!=null: stock.visible=false
	model.set_meta("carbon_moved",made.get_child_count()>0)
	if made.get_child_count()==0: made.free(); return
	model.add_child(made)
## The powder moves while the machine takes it or gives it.
static func run(model:Node3D,moving:bool) -> void:
	var bed:=model.get_node_or_null("MovedCarbon/bed") as MeshInstance3D
	if bed==null or bed.get_meta("moving",null)==moving: return
	bed.set_meta("moving",moving); bed.material_override=_powder(bed.get_meta("way") if moving else 0.)
static func _powder(way:float) -> Material: var Trough=load("res://scripts/carbon_trough.gd"); return Trough.powder(way*Trough.SPEED)

## The short piece at the shared edge while a module is being placed, and for a module without troughs of its own.
static func fitting(joint:Dictionary) -> Node3D:
	var node:=Node3D.new(); var way:=Vector2(joint.way); var at:Vector2=_runners().at(joint); var line:=PackedVector2Array([at-way*.6,at+way*.6])
	if joint.closed: _pipe(node,line)
	else: _trough(node,line,1.)
	return node

static func _sweep(tool:SurfaceTool,points:PackedVector2Array,profile:Array,sides:Array,up:=false) -> void:
	var R=_runners(); var far:=0.
	for i in points.size()-1:
		var length:=points[i].distance_to(points[i+1])
		for s in 2:
			for n in profile.size()-1:
				var corners:=[]
				for t in [[0,profile[n]],[1,profile[n]],[1,profile[n+1]],[0,profile[n+1]]]:
					var p:Vector2=points[i+t[0]]+(sides[s][i+t[0]] as Vector2)*t[1].x; corners.append(Vector3(p.x,t[1].y,p.y))
				R._quad(tool,corners,(s==1)!=up,far,far+length,profile[n].x+profile[n].y,profile[n+1].x+profile[n+1].y)
		far+=length
static func _legs(tool:SurfaceTool,points:PackedVector2Array,wide:float,top:float) -> void:
	var R=_runners()
	for i in points.size()-1:
		var length:=points[i].distance_to(points[i+1]); var along:=(points[i+1]-points[i])/length; var many:=maxi(1,roundi(length/2.)) if length>.8 else 0
		for k in many:
			var p:=points[i]+along*length*(k+.5)/many; var across:=Vector2(-along.y,along.x)
			for s in [-1.,1.]: R._block(tool,p+across*s*wide,along,Vector3(.07,top-.14,.07),.14+(top-.14)*.5); R._block(tool,p+across*s*wide,along,Vector3(.2,.03,.2),.165)
			R._block(tool,p,along,Vector3(.06,.06,wide*2.+.07),top-.02)
static func _trough(parent:Node3D,points:PackedVector2Array,way:float) -> void:
	var R=_runners(); var sides:=[R._side(points,1.),R._side(points,-1.)]; var iron:SurfaceTool=R._start(); var bed:SurfaceTool=R._start()
	_sweep(iron,points,SHELL,sides); _legs(iron,points,.24,1.0)
	var along:Vector2=(points[-1]-points[-2]).normalized(); R._block(iron,points[-1]-along*.12,along,Vector3(.24,.62,.86),1.2) # The end box, with the screw's bearing.
	R._add(parent,iron,R._material(null,"Workshop_Iron"),"trough")
	var far:=0.
	for i in points.size()-1:
		var length:=points[i].distance_to(points[i+1]); var corners:=[]
		for t in [[i,0],[i+1,0],[i+1,1],[i,1]]: # The powder's shader counts metres from the middle and along the trough.
			var p:Vector2=points[t[0]]+(sides[t[1]][t[0]] as Vector2)*BED; corners.append([Vector3(p.x,BED_AT,p.y),Vector2(BED*(1. if t[1]==0 else -1.),1.-far-length*(t[0]-i))])
		var order:=[0,1,2,0,2,3]
		if (corners[1][0]-corners[0][0]).cross(corners[2][0]-corners[0][0]).y>0.: order=[0,2,1,0,3,2]
		for n in order: bed.set_color(Color.WHITE); bed.set_uv(corners[n][1]); bed.set_normal(Vector3.UP); bed.add_vertex(corners[n][0])
		far+=length
	var mesh:MeshInstance3D=R._add(parent,bed,_powder(0.),"bed"); mesh.set_meta("way",way); mesh.set_meta("moving",false)
static func _pipe(parent:Node3D,points:PackedVector2Array) -> void:
	var R=_runners(); var iron:SurfaceTool=R._start(); var round_:=[]
	for i in 9: var a:=-PI/2.+PI*i/8.; round_.append(Vector2(cos(a)*PIPE,LEVEL+sin(a)*PIPE))
	_sweep(iron,points,round_,[R._side(points,1.),R._side(points,-1.)])
	for i in points.size(): # A flange at both ends and on each side of a bend.
		for next in [i-1,i+1]:
			if next<0 or next>=points.size(): continue
			var along:=(points[next]-points[i]).normalized(); var p:=points[i]+along*(.06 if i in [0,points.size()-1] else .26)
			if points[next].distance_to(points[i])>.6 or i in [0,points.size()-1]: R._block(iron,p,along,Vector3(.09,.5,.5),LEVEL)
	_legs(iron,points,.16,LEVEL-PIPE); R._add(parent,iron,R._material(null,"Workshop_Iron"),"pipe")
