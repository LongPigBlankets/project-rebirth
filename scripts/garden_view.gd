extends RefCounted
## Repeated parts share a draw call. All measurements are in local metres.
const STEEL:=Color("78918c")
const PIPE:=Color("386475")
const FRAME:=Color("c1c7b8")
const SOIL:=Color("533d2e")
var parts:={}
var visual:Node3D

func part(pos:Vector3,size:Vector3,tint:Color,group:="Beds",angle:=0.) -> void:
	if not parts.has(group): parts[group]=[]
	parts[group].append([Transform3D(Basis(Vector3.FORWARD,angle)*Basis.from_scale(size),pos),tint])

# A folded leaf rosette shared by every plant. Outside leaves lie lower.
static func crop() -> ArrayMesh:
	var tool:=SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 9:
		var axis:=Vector3.RIGHT.rotated(Vector3.UP,i*2.4)
		var reach:=.49-i*.037
		var mid:=axis*reach*.55+Vector3.UP*(.4+i*.027)
		var tip:=axis*reach+Vector3.UP*(.3+i*.083)
		var wing:=axis.cross(Vector3.UP)*(.18-i*.008)
		var left:=mid+wing+Vector3.UP*.08
		var right:=mid-wing+Vector3.UP*.08
		for v in [Vector3.ZERO,left,mid, mid,left,tip, Vector3.ZERO,mid,right, mid,tip,right]:
			tool.set_color(Color.WHITE.lerp(Color("707c46"),.6 if v==Vector3.ZERO else .28 if v==mid else .0))
			tool.add_vertex(v)
	tool.generate_normals()
	return tool.commit()

func flush() -> void:
	for group in parts:
		var batch:=MultiMesh.new()
		batch.transform_format=MultiMesh.TRANSFORM_3D
		batch.use_colors=true
		batch.mesh=BoxMesh.new()
		if group=="Leaves":
			batch.mesh=crop()
		var mat:=StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo=true
		mat.roughness=.82
		var node:=MultiMeshInstance3D.new()
		node.name=group
		if group=="Glass":
			mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.roughness=.14
			mat.cull_mode=BaseMaterial3D.CULL_BACK
			node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if group=="Lights":
			mat.emission_enabled=true
			mat.emission=Color("ffe8ad")
			mat.emission_energy_multiplier=2.4
			node.visible=false
		if group=="Leaves":
			node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mat.cull_mode=BaseMaterial3D.CULL_DISABLED
			node.visibility_range_end=125
		batch.instance_count=parts[group].size()
		for i in batch.instance_count:
			batch.set_instance_transform(i,parts[group][i][0])
			batch.set_instance_color(i,parts[group][i][1].srgb_to_linear())
		node.multimesh=batch
		node.material_override=mat
		visual.add_child(node)
	parts.clear()

func build(parent:Node3D,b) -> void:
	visual=parent
	var grade:int=Definitions.BUILDING_TYPES[b.kind].grade
	var side:=3. if grade==1 else float(Definitions.BUILDINGS[b.kind].size.x)*2.
	var edge:=side*.5
	var rng:=RandomNumberGenerator.new()
	rng.seed=43271+b.id
	var rows:=int(side/1.5)
	var length:=side-.84
	if grade>=3: part(Vector3(0,.04,0),Vector3(side,.08,side),Color("999b8d"))
	for i in rows:
		var x:float=-edge+.75+i*1.5
		part(Vector3(x,.18,0),Vector3(1.06,.24,length),SOIL)
		for sign in [-1,1]:
			var rim:=Color("896341") if grade<3 else STEEL
			part(Vector3(x+sign*.55,.2,0),Vector3(.07,.3,length),rim)
			part(Vector3(x,.2,sign*length*.5),Vector3(1.16,.3,.07),rim)
		if grade>1:
			part(Vector3(x,.365,0),Vector3(.055,.055,side-.44),PIPE)
		for j in int(length/.43):
			for lane in [-.25,.25]:
				var center:=Vector3(x+lane+rng.randf_range(-.06,.06),.3,-length*.5+.23+j*.43+rng.randf_range(-.04,.04))
				var tint:=Color("709239") if i%3==0 else Color("496f39") if i%3==1 else Color("81954d")
				var scale:=Vector3(.53,rng.randf_range(.23,.44),.5)
				var basis:=Basis(Vector3.UP,rng.randf()*TAU)*Basis.from_scale(scale)
				if not parts.has("Leaves"): parts.Leaves=[]
				parts.Leaves.append([Transform3D(basis,center),tint.lightened(rng.randf_range(0,.14))])
		if grade<3:
			for z in [-length*.5,length*.5]:
				for dx in [-.55,.55]:
					part(Vector3(x+dx,.2,z),Vector3(.1,.4,.1),Color("5f422f"))
	if grade>=2:
		var inlet:float=1. if int(edge)%2==0 else 0.
		var tap:=Marker3D.new()
		tap.name="Port_water_in"
		tap.position=Vector3(-edge,.35,inlet)
		visual.add_child(tap)
		part(tap.position+Vector3.RIGHT*.15,Vector3(.3,.17,.17),PIPE)
		part(Vector3(-edge+.24,.35,(inlet-edge+.24)*.5),Vector3(.12,.12,edge+inlet-.24),PIPE)
		part(Vector3(0,.35,-edge+.24),Vector3(side-.36,.11,.11),PIPE)
		part(Vector3(-edge+.24,.54,inlet),Vector3(.09,.36,.09),STEEL)
		part(Vector3(-edge+.24,.73,inlet),Vector3(.34,.08,.11),Color("bc562e"))
	if grade>=3: greenhouse(edge,grade==4)
	flush()

func greenhouse(edge:float,automated:bool) -> void:
	var glass:=Color(.56,.81,.84,.19)
	var bays:=int(edge/3.)
	var slope:=atan2(1.1,3.)
	var roof:=Vector2(3.,1.1).length()
	for sign in [-1,1]:
		part(Vector3(sign*(edge-.05),1.53,0),Vector3(.035,2.94,edge*2),glass,"Glass")
		part(Vector3(0,1.53,sign*(edge-.05)),Vector3(edge*2,2.94,.035),glass,"Glass")
		for n in range(-int(edge),int(edge)+1,2):
			part(Vector3(n,1.5,sign*(edge-.05)),Vector3(.07,3,.07),FRAME)
		for h in [.22,1.25,3.]:
			part(Vector3(0,h,sign*(edge-.05)),Vector3(edge*2,.09,.09),STEEL)
		part(Vector3(sign*.92,1.29,edge),Vector3(.12,2.58,.14),STEEL)
		part(Vector3(sign*.15,1.24,edge+.08),Vector3(.065,.53,.1),Color("3b4140"))
		if automated:
			part(Vector3(sign*(edge-.3),1.44,0),Vector3(.14,.16,edge*2),STEEL)
			part(Vector3(sign*(edge-.36),1.58,0),Vector3(.42,.6,.64),Color("d98030"),"Gantry")
	part(Vector3(0,2.58,edge),Vector3(2,.16,.16),STEEL)
	for i in bays+1:
		var x:float=-edge+i*6
		for z in range(-int(edge),int(edge)+1,3):
			part(Vector3(x,1.53,z),Vector3(.1,3.06,.1),STEEL)
		part(Vector3(x,3.,0),Vector3(.16,.16,edge*2),STEEL)
		if i==bays: break
		part(Vector3(x+3,4.1,0),Vector3(.14,.12,edge*2),FRAME)
		for sign in [-1,1]:
			var mid:float=x+3.+1.5*sign
			part(Vector3(mid,3.55,0),Vector3(roof,.036,edge*2),glass,"Glass",slope*sign)
			for z in range(-int(edge),int(edge)+1,2):
				part(Vector3(mid,3.55,z),Vector3(roof,.09,.075),FRAME,"Beds",slope*sign)
			for z in range(-int(edge),int(edge),3):
				part(Vector3(mid,2.74,z+1.5),Vector3(.3,.12,2.55),STEEL)
				part(Vector3(mid,2.66,z+1.5),Vector3(.22,.08,2.46),Color.WHITE,"Lights")
				part(Vector3(mid,2.85,z),Vector3(3,.09,.09),FRAME)
	if automated:
		part(Vector3(0,1.64,0),Vector3(edge*2-.6,.28,.32),Color("d38c36"),"Gantry")
		for index in int(edge*2/1.5):
			part(Vector3(-edge+.75+index*1.5,1.2,0),Vector3(.1,.75,.1),PIPE,"Gantry")
	var lamp:=OmniLight3D.new()
	lamp.name="GrowLight"
	lamp.position.y=2.32
	lamp.omni_range=edge
	lamp.light_color=Color("ffe6ad")
	lamp.visible=false
	visual.add_child(lamp)

static func sync(parent:Node3D,b,progress:float) -> void:
	var lights:=parent.get_node_or_null("Lights")
	if lights==null: return
	var active:bool=b.operation_working and b.enabled and b.hp>0 and b.condition>0
	lights.visible=active
	parent.get_node("GrowLight").visible=active
	var gantry:=parent.get_node_or_null("Gantry") as Node3D
	if gantry!=null:
		gantry.position.z=-14.*cos(TAU*progress)

static func pipe(view,parent:Node3D,kind:String) -> void:
	for port in Definitions.BUILDING_TYPES[kind].ports:
		var direction:Vector2i=preload("res://scripts/industrial_modules.gd").DIRECTIONS[port.direction]
		var axis:=Vector3(direction.x,0,direction.y)
		var center:=Vector3(0,.35,0)
		var stub:=Marker3D.new()
		stub.name="Port_"+port.id
		stub.position=center+axis
		parent.add_child(stub)
		var tube:=view.cylinder(parent,.095,1.,center+axis*.5,PIPE) as MeshInstance3D
		tube.rotation=Vector3(direction.y,0,-direction.x)*PI*.5
		var collar:=view.cylinder(parent,.14,.13,center+axis*.91,STEEL) as MeshInstance3D
		collar.rotation=tube.rotation
		view.box(parent,Vector3(.22,.25,.22),axis*.65+Vector3.UP*.125,STEEL)
	view.sphere(parent,.13,Vector3.UP*.35,PIPE)
