extends Node3D
## Bake road and furniture surfaces together. Wrecks must clear individually.
const Plan=preload("res://scripts/street_plan.gd")
const ASPHALT=preload("res://assets/buildings/ruins/refinery_asphalt_color.png")
const NORMAL=preload("res://assets/buildings/ruins/refinery_asphalt_normal.png")
const ROUGH=preload("res://assets/buildings/ruins/refinery_asphalt_roughness.png")
var wreck_nodes:Dictionary={}
var furniture:=StandardMaterial3D.new()
var pavement:=SurfaceTool.new()
var trim:=SurfaceTool.new()
var rng:=RandomNumberGenerator.new()
var origin:Vector3
var along:Vector3
var crosswise:Vector3
var lamps:=0
var drains:=0
const IRON:=Color("47413b")
const RUST:=Color("985d39")
const KERB:=Color("978c79")
const GRIT:=Color("877762")
const TAR:=Color("37332f")
const LEAVES:=[Color("6f7336"),Color("9a903f"),Color("596335"),Color("b19e58")]

func build(runs:=Plan.RUNS, model=null) -> void:
	name="OldStreets"
	pavement.begin(Mesh.PRIMITIVE_TRIANGLES)
	trim.begin(Mesh.PRIMITIVE_TRIANGLES)
	for part in Plan.pieces(runs):
		var area:Rect2i=part.area
		origin=Vector3(area.position.x*2,0,area.position.y*2)
		along=Vector3.RIGHT if part.axis==0 else Vector3.BACK
		crosswise=Vector3.BACK if part.axis==0 else Vector3.RIGHT
		rng.seed=hash(area)
		var terminal:=0
		if model!=null:
			var start:=area.position-Plan.ORIGIN
			var end:=area.end-Plan.ORIGIN
			if part.axis==0:
				if start.x==0: terminal=-1
				if end.x==120: terminal=1
			else:
				if start.y in [-30,0]: terminal=-1
				if end.y==118: terminal=1
		_strip(area.size[part.axis]*2.,area.size[1-part.axis]*2.,part.lanes,terminal)
	if model!=null:
		_furnish(model)
	_finish_street()

func _finish_street() -> void:
	var shader:=ShaderMaterial.new()
	shader.shader=preload("res://shaders/old_road.gdshader")
	shader.set_shader_parameter("tarmac",ASPHALT)
	shader.set_shader_parameter("slabs",preload("res://assets/buildings/ruins/walkup_concrete_color.png"))
	shader.set_shader_parameter("relief",NORMAL)
	shader.set_shader_parameter("wear",ROUGH)
	_finish(pavement,shader,"Asphalt")
	furniture.vertex_color_use_as_albedo=true
	furniture.cull_mode=BaseMaterial3D.CULL_DISABLED
	furniture.roughness=.91
	_finish(trim,furniture,"StreetFurniture")

func _finish(tool:SurfaceTool,material:Material,label:String,parent:Node3D=self) -> void:
	tool.index()
	tool.set_material(material)
	var model:=MeshInstance3D.new()
	model.name=label
	model.mesh=tool.commit()
	if label=="Asphalt": model.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(model)

func _at(u:float,v:float,y:=0.) -> Vector3:
	return origin+along*u+crosswise*v+Vector3.UP*y

func _quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,color:Color) -> void:
	var normal:=(c-a).cross(b-a).normalized()
	if normal.y<0:
		normal=-normal
		var prior:=b
		b=d
		d=prior
	trim.set_color(color.srgb_to_linear())
	trim.set_normal(normal)
	for vertex in [a,b,c,a,c,d]: trim.add_vertex(vertex)

func _box(u:float,v:float,y:float,length:float,width:float,h:float,color:Color) -> void:
	var a:=_at(u-length*.5,v-width*.5,y)
	var b:=a+along*length
	var c:=b+crosswise*width
	var d:=a+crosswise*width
	var rise:=Vector3.UP*h
	_quad(a+rise,b+rise,c+rise,d+rise,color)
	if h<.02: return
	for pair in [[a,b],[b,c],[c,d],[d,a]]:
		_quad(pair[0],pair[1],pair[1]+rise,pair[0]+rise,color.darkened(.22))

func _bar(a:Vector3,b:Vector3,w:float,color:Color) -> void:
	var dir:=(b-a).normalized()
	var right:=dir.cross(Vector3.RIGHT if absf(dir.x)<.8 else Vector3.UP).normalized()*w
	var up:=dir.cross(right)
	for delta in [[right,up],[up,-right],[-right,-up],[-up,right]]:
		_quad(a+delta[0],a+delta[1],b+delta[1],b+delta[0],color)

func _lamp(u:float,v:float) -> void:
	lamps+=1
	_box(u,v,.09,.67,.68,.24,KERB)
	_box(u,v,.33,.4,.4,.12,RUST)
	var broken:=lamps%5
	var tilt:=rng.randf_range(-.54,.38)
	var knee:=_at(u+tilt*.18,v,1.5)
	_bar(_at(u,v,.41),knee,.166,IRON)
	_box(u+tilt*.18,v,1.4,.24,.24,.15,RUST)
	if broken==0:
		var stump:=knee+along*.46+Vector3.UP*.84
		_bar(knee,stump,.115,RUST)
		_bar(stump,stump+along*.32+Vector3.DOWN*.64,.028,TAR)
		_grass(u,v,.3)
		return
	if broken==1: tilt+=3.35
	var crown:=_at(u+tilt,v,4.87 if broken==1 else 6.85)
	_bar(knee,crown,.109,Color("665f54"))
	if broken==1:
		_bar(crown,crown+along*1.2+Vector3.DOWN*.62,.064,RUST)
		_bar(crown,crown+Vector3.DOWN*1.5,.017,TAR)
		return
	for s in [-1,1]:
		if broken==2 and s==1:
			_bar(crown,crown+crosswise*.87-Vector3.UP*.71,.072,RUST)
			continue
		var tip:=_at(u+tilt,v+s*1.72,7.61+rng.randf_range(-.39,.16))
		_bar(crown-Vector3.UP*.19,tip,.079,IRON)
		_bar(crown-Vector3.UP*.87,tip.lerp(crown,.34),.038,RUST)
		_box(u+tilt,v+s*1.95,tip.y-.12,.4,.93,.19,IRON)
		_box(u+tilt,v+s*1.95,tip.y-.17,.31,.78,.072,Color("d3c9a2"))

func _grass(u:float,v:float,h:float) -> void:
	for j in 15:
		var root:=_at(u+rng.randf_range(-.18,.18),v+rng.randf_range(-.08,.08),h)
		var dir:=Vector3(cos(j*2.4),0,sin(j*2.4))
		var tip:=root+Vector3.UP*rng.randf_range(.18,.62)+dir*rng.randf_range(.06,.24)
		var side:=dir.cross(Vector3.UP)*.037
		_quad(root-side,root+side,tip+side*.13,tip-side*.13,LEAVES[rng.randi()%4])

func _drain(x:float,v:float) -> void:
	drains+=1
	_box(x,v,.006,1.28,.37,.016,IRON)
	_box(x,v,.024,1.17,.29,.006,Color("211f1b"))
	for k in 12: _box(x-.552+k*.1,v,.033,.039,.304,.013,KERB.darkened(.37))

func _strip(length:float,width:float,lanes:int,terminal:int) -> void:
	pavement.set_normal(Vector3.UP)
	pavement.set_tangent(Plane(Vector3.RIGHT,1.))
	# Store the distance to a broken road end in the second UV channel.
	if terminal:
		for i in int(width*5.):
			var d:=rng.randf_range(-.9,2.35)
			_grass(d if terminal<0 else length-d,rng.randf_range(0.,width),.013)
	var corners:=[Vector2.ZERO,Vector2(length,0),Vector2(length,width),Vector2(0,width)]
	for i in ([0,1,2,0,2,3] if along.x>0 else [0,3,2,0,2,1]):
		var uv:Vector2=corners[i]
		var distance:=uv.x if terminal<0 else length-uv.x
		pavement.set_uv2(Vector2(lanes,distance if terminal else 12.))
		pavement.set_uv(uv)
		pavement.add_vertex(_at(uv.x,uv.y,.002))
	if lanes==0: return
	for j in floori(length/15.):
		_crack(rng.randf_range(3.,length-3.),rng.randf_range(1.,width-1.),rng.randf()*TAU,8)
	for side in [0.,width]:
		var inward:=1. if side==0. else -1.
		for j in floori(length):
			if lanes>=2 and rng.randf()>.072:
				_box(j+.5,side+inward*.112,-.028,.977,.217,rng.randf_range(.103,.163),KERB.darkened(rng.randf_range(.06,.44)))
			if rng.randf()<.58: _grass(j+.48,side+inward*.26,.007)
			for k in (6 if lanes==1 else 2):
				var u:=j+rng.randf()
				var v:float=side+inward*rng.randf_range(-.09,.42)
				var size:=rng.randf_range(.027,.115)
				_box(u,v,.004,size,size*.8,size*.44,GRIT.darkened(rng.randf()*.37))
		if lanes>1:
			for j in range(rng.randi_range(2,6),int(length)-1,13):
				_drain(j,side+inward*.435)
	if lanes==6:
		_box(length*.5,12.,.002,length,.9,.07,Color("66573c"))
		for j in floori(length):
			for v in [11.56,12.44]:
				_box(j+.5,v,.004,.983,.19,.172,KERB.darkened(rng.randf_range(.05,.25)))
			if rng.randf()>.13:
				for k in 6: _grass(j+rng.randf(),rng.randf_range(11.77,12.23),.075)
		var n:=roundi(length/29.)
		for j in n: _lamp(length*(j+.5)/n,12.)
	# Fine branching tar seams and exposed aggregate catch the light at low zoom.
	for j in int(length*width/21.):
		var u:=rng.randf_range(.55,length-.55)
		var v:=rng.randf_range(.38,width-.38)
		if lanes==6 and absf(v-12.)<.7: continue
		if j%5==0:
			var z:=.005
			var rx:=rng.randf_range(.16,.51)
			var ry:=rng.randf_range(.08,.32)
			var last:=_at(u+rx,v,z)
			for k in range(1,11):
				var t:=k*TAU/10.
				var p:=_at(u+rx*cos(t)*rng.randf_range(.76,1.17),v+ry*sin(t),z)
				var mid:=_at(u,v,z)
				_quad(mid,last,(last+p)*.5,p,TAR)
				_bar(last,p,.022,GRIT)
				last=p
		var p:=_at(u,v,.01)
		for k in 7:
			u=clampf(u+rng.randf_range(-.17,.4),.04,length-.04)
			v=clampf(v+rng.randf_range(-.41,.26),.04,width-.04)
			var q:=_at(u,v,.01)
			var offset:=(q-p).cross(Vector3.UP).normalized()*rng.randf_range(.009,.026)
			_quad(p-offset,p+offset,q+offset,q-offset,TAR)
			p=q

var sidewalks:Array[Rect2i]=[]

func _furnish(model) -> void:
	var paving:={}
	var blocked:={}
	for r in model.resources: blocked[r.cell]=true
	for id in model.Frontier.RUINS:
		if id in model.frontier.omitted_houses: continue
		var area:Rect2i=model.Frontier.ruin_area(id)
		for x in range(area.position.x,area.end.x):
			for z in range(area.position.y,area.end.y): blocked[Vector2i(x,z)]=true
	for run in Plan.RUNS:
		if run.w<2: continue
		var r:=Plan.area(run)
		var axis:=0 if run.z>0 else 1
		for k in range(r.position[axis],r.end[axis]):
			for side in [r.position[1-axis]-1,r.end[1-axis]]:
				var t:=Vector2i(k,side) if axis==0 else Vector2i(side,k)
				paving[t]=true
	origin=Vector3.ZERO
	along=Vector3.RIGHT
	crosswise=Vector3.BACK
	for t in paving:
		var rect:=Rect2i(t,Vector2i.ONE)
		if t in blocked or t in model.water_tiles or not Definitions.in_valley(t) or Plan.overlaps(rect): continue
		sidewalks.append(rect)
		var u:float=t.x*2.
		var v:float=t.y*2.
		_paving(u,v,.015,2.,2.,-1)
		if rng.randf()<.15: _grass(u+.37,v+.04,.017)
	for e in model.Frontier.District.fences(model.Frontier.RUINS):
		_fence(e)
	var garden_seed:=rng.state
	for id in range(model.Frontier.District.FIRST_HOME,model.Frontier.District.FIRST_HOME+model.Frontier.District.HOMES.size()):
		_garden(model.Frontier.RUINS[id])
	rng.state=garden_seed
	origin=Vector3(Plan.ORIGIN.x*2,0,Plan.ORIGIN.y*2)
	for rect in Plan.PARKING:
		_court(rect,true)
		if rect.position.y!=35:
			# Shared frontage between the doors, bays and delivery points.
			var strip:=Rect2i(rect.position.x,rect.position.y-1,rect.size.x,1)
			sidewalks.append(Plan.global_rect(strip))
			_paving(strip.position.x*2.,strip.position.y*2.,.013,strip.size.x*2.,2.,-1)
	for rect in Plan.APRONS: _court(rect,false)
	# Continue the freight paving into the open side of the L-shaped warehouse.
	var yard:=Rect2i(90,64,9,7)
	sidewalks.append(Plan.global_rect(yard))
	_paving(180.,128.,.008,18.,14.,0)
	for j in 5: _crack(183.+j*2.8,131.+rng.randf_range(0.,8.),1.,6)
	for u in [7,30,52,82,112,141,178,211,232]:
		for v in [23,87,113,135,145,221]:
			if u>150 and v in [23,135,145]: continue
			if v==87 and u in [30,112]: continue
			if v==221 and u in [30,112,211]: continue
			if rng.randf()<.74: _lamp(u,v)
	for impact in Plan.CRATERS: _crater(impact)
	for id in Plan.WRECKS: _wreck(id,Plan.WRECKS[id][0],Plan.WRECKS[id][1])
	var corner:=origin
	for crossing in [Vector4i(29,88,24,0),Vector4i(113,88,24,0),
			Vector4i(203,88,24,0),Vector4i(75,136,8,0),Vector4i(174,160,8,0),
			Vector4i(152,83,16,1),Vector4i(152,117,16,1),Vector4i(152,217,16,1)]:
		var turn:bool=crossing.w==1
		var width:=float(crossing.z)
		origin=corner+Vector3(crossing.x,0,crossing.y)
		along=Vector3.BACK if turn else Vector3.RIGHT
		crosswise=Vector3.RIGHT if turn else Vector3.BACK
		for n in crossing.z-1:
			if rng.randf()<.094: continue
			var tint:=Color("b6aea1").darkened(rng.randf_range(.07,.4))
			_box(0,n+.93,.015,rng.randf_range(2.1,2.73),.41,.003,tint)
		for s in [-1,1]:
			_box(s*2.4,width*(.5-s*.25),.014,.18,width*.44,.003,Color("a39c8b"))

func _paving(x:float,z:float,h:float,w:float,d:float,kind:int) -> void:
	pavement.set_uv2(Vector2(kind,0))
	for offset in [Vector2.ZERO,Vector2(w,0),Vector2(w,d),Vector2.ZERO,Vector2(w,d),Vector2(0,d)]:
		pavement.set_uv(offset)
		pavement.add_vertex(_at(x+offset.x,z+offset.y,h))

func _fence(edge:Vector4i) -> void:
	var x:=edge.z*2.
	var z:=edge.w*2.
	var dir:=Vector3.RIGHT if edge.x==edge.z else Vector3.BACK
	var a:=_at(x,z)
	var shade:=Color("907353").darkened(rng.randf()*.38)
	var fall:=rng.randf_range(.34,.78) if rng.randf()<.12 else .04
	_bar(a,a+Vector3.UP*1.26,.103,shade)
	for height in [.34,.97]:
		_bar(a+Vector3.UP*height,a+dir*2+Vector3.UP*height*(1.-fall),.065,shade.darkened(.25))
	for j in range(1,10):
		if rng.randf()<.18: continue
		var root:=a+dir*j*.2
		var h:=rng.randf_range(1.09,1.31)*(1.-j*.095*fall)
		var w:=dir*.077
		var top:=root+Vector3.UP*h+dir*rng.randf_range(-.08,.08)
		_quad(root-w,root+w,top+w,top-w,shade.lightened(rng.randf()*.22))
	if rng.randf()<.52: _grass(x,z,0.)

func _garden(lot:Dictionary) -> void:
	var rect:Rect2i=lot.area
	var gate:=rect.position.x+int(lot.door)
	var south:=rect.end.y-Plan.ORIGIN.y
	var kerb:=12 if south<12 else 68 if south<68 else 86
	var tiles:=kerb-south-int(kerb!=86)
	var path:=Rect2i(gate,rect.end.y,1,tiles)
	sidewalks.append(path)
	for j in tiles*2:
		_paving(gate*2+.36,rect.end.y*2+j,.008,1.28,.944,-1)
	# Raised beds run across the back garden, with occasional old bean frames.
	var rear:=rect.position.y*2.-2.03
	var bed:=rect.position.x*2.+rect.size.x
	var length:=rect.size.x*1.36
	sidewalks.append(Rect2i(rect.position-Vector2i(0,2),Vector2i(rect.size.x,2)))
	_box(bed,rear,.01,length,1.52,.13,Color("503c2c"))
	for s in [-1.,1.]:
		_box(bed,rear+.76*s,.01,length,.12,.25,Color("74634b"))
		_box(bed+s*length*.5,rear,.01,.117,1.61,.23,Color("574535"))
	for j in floori(length/.48):
		var u:=bed-length*.5+.24+j*.48
		for side in [-.37,.37]:
			var v:float=rear+side
			if rng.randf()<.18: continue
			_grass(u,v,.14)
			for leaf in 6:
				var root:=_at(u,v,.16)
				var axis:=Vector3.RIGHT.rotated(Vector3.UP,leaf*PI/3.+rng.randf()*.26)
				var width:=axis.cross(Vector3.UP)*.12
				var mid:=root+axis*.13+Vector3.UP*.2
				var tip:=mid+axis*.18+Vector3.UP*rng.randf_range(-.08,.28)
				_quad(root,mid+width,tip,mid-width,LEAVES[leaf%3].darkened(rng.randf_range(.07,.5)))
	if rect.position.x%2==0:
		for j in 4:
			var u:=bed-1.5+j
			var high:=_at(u+.17,rear,1.72)
			for side in [-.57,.57]: _bar(_at(u,rear+side,.1),high,.062,Color("756749"))
		_bar(_at(bed-1.61,rear,1.66),_at(bed+1.81,rear,1.66),.073,IRON)
	for z in [rect.position.y*2.-3.,rect.end.y*2.+1.2]:
		var x:=rect.position.x*2.+rng.randf_range(.2,2.)
		for j in 8:
			var u:=x+j*.57
			if z>rect.end.y*2. and absf(u-gate*2.-1.)<1.3: continue
			var h:=rng.randf_range(.2,.62)
			_box(u,z,0.,.68,.62,h,LEAVES[j%3].darkened(.39))
			_grass(u,z,h-.08)
			_grass(u,z+.37,.01)
			if j%3==0: _grass(u,z-.35,.01)

func _court(rect:Rect2i,parking:bool) -> void:
	sidewalks.append(Plan.global_rect(rect))
	var x:=rect.position.x*2.
	var z:=rect.position.y*2.
	var w:=rect.size.x*2.
	var depth:=rect.size.y*2.
	_paving(x,z,.008,w,depth,0)
	var throat:=x+w*.5
	if rect.position.y<40:
		for gap in Plan.DRIVEWAYS:
			if gap.x>=rect.position.x and gap.y<=rect.end.x: throat=gap.x+gap.y
	for j in floori(w/2.):
		var u:=x+j*2.+1.
		if absf(u-throat)<4.: continue
		_paving(u-1.,z+depth-2.,.028,2.,2.,-1)
		_box(u,z+depth-2.,.01,1.97,.19,.14,KERB.darkened(.35))
		if j%3==1: _grass(u,z+depth-2.18,.018)
	if not parking:
		for j in range(1,int(w/4.)):
			var u:=x+j*4.
			if absf(u-throat)<4.: continue
			_box(u,z+4.8,.024,.145,8.6,.006,Color("b29151"))
			_box(u,z+9.,.024,1.12,.16,.006,Color("ac925a"))
		for j in int(w/9.): _crack(x+j*9.+4.,z+12.,rng.randf()*TAU,7)
		return
	# Two 5 m rows on either side of a 6 m manoeuvring aisle.
	for row in [0,1]:
		var centre:float=z+2.5+row*11.
		for j in range(1,floori(w/2.5)):
			var u:=x+j*2.5
			if absf(u-throat)<3.25: continue
			if j%9==1 and row==0 and w>30.:
				_box(u+.68,centre,.01,1.57,4.91,.14,KERB.darkened(.28))
				_box(u+.68,centre,.15,1.35,4.69,.035,Color("514532"))
				for k in 25: _grass(u+rng.randf_range(.05,1.25),centre+rng.randf_range(-2.17,2.17),.18)
				continue
			for i in range(5):
				if rng.randf()<.08: continue
				var tint:=Color("dbcfad").darkened(rng.randf_range(.18,.57))
				_box(u,centre-2.+i,.022,.108,.998,.005,tint)
			if absf(u+1.25-throat)<4.: continue
			var v:=centre+(-1.94 if row==0 else 1.94)
			_box(u+1.25,v,.01,1.49,.26,.137,KERB.darkened(rng.randf_range(.18,.53)))
			if rng.randf()<.43: _grass(u+1.85,v,.033)
	for i in int(w/10.): _crack(x+3.+i*10.,z+8.,rng.randf()*TAU,6)

func _crack(u:float,v:float,angle:float,count:int) -> void:
	var start:=_at(u,v,.033)
	for i in count:
		var dir:=angle+rng.randf_range(-.85,.85)
		u+=cos(dir)*.58
		v+=sin(dir)*.58
		var end:=_at(u,v,.033)
		var wide:=(end-start).cross(Vector3.UP).normalized()*(.092-.008*i)
		_quad(start-wide,start+wide,end+wide,end-wide,Color("201c19"))
		if i==3 and count>5: _crack(u,v,angle+1.18,4)
		if rng.randf()<.54: _box(u+.09,v,.012,.16,.12,.055,GRIT.darkened(.45))
		start=end

func _crater(rect:Rect2i) -> void:
	var x:=rect.position.x*2.+rect.size.x
	var z:=rect.position.y*2.+rect.size.y
	var r:=rect.size.x*.78
	var centre:=_at(x,z,.048)
	var rim:=[]
	var oval:=rng.randf_range(.68,.94)
	for j in 33:
		var angle:=j*TAU/33.
		var dir:=(along*cos(angle)+crosswise*sin(angle)*oval)*r*rng.randf_range(.79,1.24)
		rim.append([centre+dir*rng.randf_range(.22,.51),centre+dir*rng.randf_range(.59,.86)+Vector3.UP*rng.randf_range(.08,.33),centre+dir])
		if j%6==0: _crack(x+dir.x*.93,z+dir.z*.93,angle,6)
	for j in 33:
		var a:Array=rim[j-1]
		var b:Array=rim[j]
		_quad(centre,a[0],(a[0]+b[0])*.5,b[0],Color("1a1513"))
		_quad(a[0],a[1],b[1],b[0],Color("35291d").darkened(rng.randf()*.38))
		_quad(a[1],a[2],b[2],b[1],Color("4c4137").darkened(rng.randf_range(.04,.36)))
		for i in 3:
			var p:Vector3=(a[2]-centre)*rng.randf_range(.48,1.34)
			var size:=rng.randf_range(.037,.31)
			var flake:=centre+p
			var axis:=along.rotated(Vector3.UP,rng.randf()*TAU)*size
			var side:=axis.cross(Vector3.UP)*.65
			_quad(flake-axis,flake+side,flake+axis+Vector3.UP*size*.81,flake-side,IRON.darkened(rng.randf()*.67))


static func weather_lorry(model:Node3D) -> void:
	for wheel in model.find_children("Wheel_Steer_L_pivot","Node3D",true,false): wheel.hide()
	# Scorched metal and opaque glazing on the stranded flatbeds.
	var finishes:={}
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		for i in mesh.mesh.get_surface_count():
			var paint:Material=mesh.mesh.surface_get_material(i)
			if not paint is StandardMaterial3D: continue
			if not finishes.has(paint):
				var worn:StandardMaterial3D=paint.duplicate()
				worn.albedo_color=Color("965e44") if i==0 else Color("322b25")
				worn.roughness=1.
				finishes[paint]=worn
			mesh.set_surface_override_material(i,finishes[paint])

func _wreck(id:int,rect:Rect2i,kind:String) -> void:
	var saved:=origin
	var street_trim:=trim
	var wreck:=Node3D.new()
	wreck.name="Wreck%d"%id
	wreck_nodes[id]=wreck
	add_child(wreck)
	wreck.position=saved+Vector3(rect.position.x*2+rect.size.x,0,rect.position.y*2+rect.size.y)
	origin=Vector3.ZERO
	if kind!="pickup":
		trim=SurfaceTool.new()
		trim.begin(Mesh.PRIMITIVE_TRIANGLES)
	var angle:=PI*.5 if rect.size.x>rect.size.y else 0.
	var spread:=.065 if kind=="lorry" else .31
	angle+=rng.randf_range(-spread,spread)+PI*(rng.randi()%2)
	_vehicle(wreck,kind,angle)
	if trim!=street_trim:
		_finish(trim,furniture,"Bodywork",wreck)
		trim=street_trim
	# The oil stain and scattered debris remain after dismantling.
	origin=wreck.position
	for i in 35:
		var x:=rng.randf_range(-.84,.84)
		var z:=rng.randf_range(-1.72,1.99)
		var patch:=_at(x,z,.026+rng.randf()*.004)
		var axis:=along.rotated(Vector3.UP,rng.randf()*TAU)*rng.randf_range(.27,.91)
		var side:=axis.cross(Vector3.UP)
		_quad(patch-axis,patch+side,patch+axis,patch-side,Color("282420").darkened(rng.randf()*.32))
	for j in 29:
		var u:=rng.randf_range(-1.67,1.67)
		var v:=rng.randf_range(-2.9,2.9)
		var size:=rng.randf_range(.02,.24)
		_box(u,v,.037,size,size*.56,size*.43,IRON if j%3 else RUST)
		if j%9==0: _grass(u,v,.04)
	origin=saved
	along=Vector3.RIGHT
	crosswise=Vector3.BACK

func _vehicle(wreck:Node3D,kind:String,angle:float) -> void:
	along=Vector3.RIGHT.rotated(Vector3.UP,angle)
	crosswise=Vector3.BACK.rotated(Vector3.UP,angle)
	if kind=="car":
		_sedan()
	else:
		var scene:=preload("res://assets/vehicles/pickups/pickup_destroyed.glb") if kind=="pickup" else preload("res://assets/vehicles/trailer_trucks/flatbed_regular.glb")
		var model:=scene.instantiate() as Node3D
		preload("res://scripts/detail_levels.gd").join(model)
		wreck.add_child(model)
		model.rotation=Vector3(.012,angle,-.108)
		model.position=origin+Vector3.DOWN*.108
		if kind=="lorry":
			model.position+=crosswise*4.35
			weather_lorry(model)
			_bar(_at(-1.54,7.45,.18),_at(1.25,7.91,.68),.19,RUST)
			_grass(-1.33,6.36,.02)

func _sedan() -> void:
	var paint:Color=[Color("745047"),Color("718080"),Color("968563"),Color("616852")][rng.randi()%4]
	_box(0,0,.19,1.76,4.38,.38,paint.darkened(.4))
	_box(0,0,.57,1.81,4.28,.24,paint)
	_box(0,-.12,.81,1.57,2.04,.45,Color("272826"))
	_quad(_at(-.82,1.51,.81),_at(.82,1.51,.81),_at(.76,.84,1.29),_at(-.77,.84,1.29),Color("343e3e"))
	_quad(_at(-.86,-1.48,.81),_at(.85,-1.48,.81),_at(.77,-1.09,1.29),_at(-.76,-1.09,1.29),Color("393631"))
	_box(.03,-.12,1.26,1.61,1.98,.096,paint.darkened(.22))
	for side in [-1.,1.]:
		for pair in [Vector2(-1.49,-1.09),Vector2(-.1,-.1),Vector2(1.52,.84)]:
			_bar(_at(side*.88,pair.x,.8),_at(side*.78,pair.y,1.31),.063,paint)
		_box(.58*side,-2.2,.52,.52,.1,.18,Color("762e21"))
		_box(.62*side,2.17,.55,.36,.08,.15,Color("b09b76"))
		for axle in [-1.43,1.43]:
			var flat:bool=side>0 and axle>0
			for j in 12:
				var a:=j*TAU/12.
				var b:=(j+1)*TAU/12.
				var hub:=_at(side*.99,axle,.27)
				var dy:=.22 if flat else .34
				var p:=hub+crosswise*.33*cos(a)+Vector3.UP*dy*sin(a)
				var q:=hub+crosswise*.33*cos(b)+Vector3.UP*dy*sin(b)
				_quad(p,q,q-along*side*.25,p-along*side*.25,TAR)
				_quad(hub.lerp(p,.5),p,q,hub.lerp(q,.5),Color("1c1d1a"))
				_quad(hub,hub.lerp(p,.5),hub.lerp((p+q)*.5,.5),hub.lerp(q,.5),RUST.darkened(.35))
	_quad(_at(-.85,1.35,.81),_at(.85,1.35,.81),_at(.77,2.05,.93),_at(-.79,2.,1.21),RUST.darkened(.25))
	_bar(_at(-1.07,2.43,.14),_at(.82,2.21,.45),.11,IRON)
	for i in 26:
		_box(rng.randf_range(-.71,.71),rng.randf_range(-1.,.76),1.36,rng.randf_range(.04,.26),.14,.01,RUST.darkened(rng.randf()*.5))
