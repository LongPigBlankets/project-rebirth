extends Node3D
## The grade 1 casting wheel: twelve mould plates that turn one place for every batch, the pan that is filled, lifted and
## tipped, and the hoist that takes the oldest casting out as one comb and breaks it on the table.
## Presentation only. Every pose follows from the recipe's progress and the number of batches, so a saved game reopens as it was.
const Glow:=preload("res://shaders/hot_casting.gdshader")
# Measures of tools/blender/casting_ingot_wheel_builder.py, in Godot's axes: X east, Y up, Z south.
const HUB:=Vector3(-1,0,1.4)
const PAN:=Vector3(-1,0,-11)
const PAN_DOWN:=.70
const PAN_UP:=6.30
const BORE:=1.20
const DEEP:=.42
const TIP:=.66                 # Radians: the pan is empty.
const LIP:=1.50
const HEAD:=4.35               # The metal in the box at the top of the trough.
const THROW:=1.35              # Metres a second at which the metal leaves the lip.
const SHEAVE_Y:=9.98
const SHEAVE:=.42
const STATIONS:=12
const POUR:=3                  # Places clockwise from the south: 0 lifted out, 1 and 2 empty, 3 poured, 11 the oldest.
const MIDDLE:=5.65             # From the wheel's middle to the middle of a casting.
const TOP:=1.488
const TABLE_Z:=14.75
const HOIST:=6.10
const HANG:=2.05               # From the hook's eye to the top of the casting.
const CARRY:=3.20
const RIDGE:=1.19              # Top of a casting whose underside rests on the ridge.
const LOOSE:=.95
const FIRST_OUT:=9             # Batches before the first casting reaches the hoist.
static var glow:ShaderMaterial
var parts:={}
var castings:Array[Node3D]=[]
var carried:Node3D
var hot:={}                    # The glowing meshes of each casting, and what each was last told.
var pose:={}                   # What the last call showed, for tests and the tool that makes pictures.
func fit() -> void:
	if glow==null: glow=ShaderMaterial.new(); glow.shader=Glow; glow.resource_name="Hot_Casting"
	for id in ["CastingWheel","PanLift","Pan","PanGlow","metal_pan","PanRope","WeightRope","Counterweight","SheaveFront","SheaveBack","ChannelFlap","metal_flap","metal_channel","metal_fill","metal_pour","metal_trough","metal_runoff","metal_pot","metal_chute","metal_mould","HoistTrolley","HoistRope","Spreader","LooseIngots","CastingPinion","CastingCrank"]:
		parts[id]=find_child(id,true,false)
	preload("res://scripts/molten_channel.gd").dress(self,true)
	var one:=find_child("Casting",true,false) as Node3D
	for station in range(POUR,STATIONS):
		var node:Node3D=one if station==POUR else one.duplicate()
		if node!=one: node.name="Casting%d"%station; one.get_parent().add_child(node)
		castings.append(node)
	carried=one.duplicate(); carried.name="CarriedCasting"; parts.Spreader.add_child(carried)
	carried.transform=Transform3D(Basis(Vector3.UP,-PI/2),Vector3(0,-HANG,-MIDDLE))
	for node in castings+[carried,parts.LooseIngots,parts.PanGlow]:
		hot[node]=[node.find_children("*","MeshInstance3D",true,false),-1.,-1.]
		for mesh in hot[node][0]:
			for i in mesh.mesh.get_surface_count(): mesh.set_surface_override_material(i,glow)
			mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func _shine(node:Node3D,heat:float,reach:=100.) -> void:
	if is_equal_approx(hot[node][1],heat) and is_equal_approx(hot[node][2],reach): return
	hot[node][1]=heat; hot[node][2]=reach
	for mesh in hot[node][0]:
		mesh.set_instance_shader_parameter("heat",heat); mesh.set_instance_shader_parameter("reach",reach)
static func _ease(p:float,a:float,b:float) -> float: return smoothstep(a,b,p)
static func heat_at(place:float) -> float: return lerpf(1.,.78,clampf((place-POUR)/9.,0,1))
func sync_cycle(progress:float,batches:int,active:bool,has_batch:bool,buffered:float,usable:bool,_exit_connected:=true) -> void:
	var p:=clampf(progress,0,1) if has_batch else 0.
	var running:=active and usable
	# The wheel turns one place in the first part of a batch. Its twelve plates are alike, so the turn itself is all there is to show.
	var turn:=_ease(p,0,.13) if has_batch else 1.
	var left:=TAU/STATIONS*(1.-turn)          # What it still has to turn.
	parts.CastingWheel.rotation.y=left
	parts.CastingPinion.rotation.y=-(1.-turn)*9./8.*TAU       # Nine shoes of the track to a place, eight teeth.
	parts.CastingCrank.rotation.z=(1.-turn)*5.*TAU
	var warm:=1. if has_batch or running else .55
	var fill:=_ease(p,.20,.60) if has_batch else 1.
	for i in castings.size():
		var place:=float(POUR+i)
		# Between batches the plate under the chute holds the last batch's casting.
		var shown:=batches-i>=(0 if has_batch else 1)
		if i==0 and fill<=0.: shown=false
		castings[i].visible=shown and usable
		castings[i].rotation.y=_bearing(place)+(left if i>0 else 0.)
		_shine(castings[i],heat_at(place-(1.-turn))*warm if i>0 else warm,2.9+5.45*fill if i==0 else 100.)
	# The oldest casting rides round to the south, and the hoist takes it.
	var due:=has_batch and batches>=FIRST_OUT
	var south:=HUB.z+MIDDLE
	var z:=south; var eye:=CARRY+HANG
	if has_batch:
		z=lerpf(south,TABLE_Z,_ease(p,.30,.44))
		if p>.60: z=lerpf(TABLE_Z,south,_ease(p,.72,.90))
		var bottom:=TOP if p<.30 else RIDGE
		var down:=_ease(p,.14,.20)*(1.-_ease(p,.23,.30)) if p<.30 else _ease(p,.44,.52)*(1.-_ease(p,.60,.70))
		eye=lerpf(CARRY,bottom,down)+HANG
	parts.HoistTrolley.position.z=z
	parts.Spreader.position.y=eye
	parts.HoistRope.scale.y=maxf(.02,HOIST-eye)
	var hung:=due and p<.54
	carried.visible=hung and usable
	if hung:
		# Until the tongs close on it, it lies in its plate.
		var held:=p>=.21
		carried.position=Vector3(0,-HANG,-MIDDLE)
		if not held:
			var here:=Transform3D(Basis(Vector3.UP,_bearing(12.)+left),HUB+Vector3(0,TOP,0))
			carried.transform=(parts.HoistTrolley.transform*parts.Spreader.transform).affine_inverse()*here
		else: carried.basis=Basis(Vector3.UP,-PI/2)
		_shine(carried,heat_at(12.-(1.-turn))*warm)
	# Broken off their strip, the ingots roll out across the plot's south edge.
	var rolling:=due and p>=.54
	var waiting:=not has_batch and buffered>0.
	var run:=_ease(p,.60,1.)*5.75 if rolling else 0.
	parts.LooseIngots.visible=(rolling or waiting) and usable
	parts.LooseIngots.position=Vector3(HUB.x,LOOSE,TABLE_Z-MIDDLE+run)
	_shine(parts.LooseIngots,.76*warm,18.-(TABLE_Z-MIDDLE+run))
	_pan(p,has_batch,running,batches)
	parts.metal_pot.visible=usable and (has_batch or batches>0)
	parts.metal_chute.visible=running and has_batch and p>.20 and p<.60
	parts.metal_mould.visible=parts.metal_chute.visible
	_arc(parts.metal_mould,Vector3(HUB.x-2.62,2.42,HUB.z),Vector3(.38,.93,1.))
	pose={"turn":turn,"fill":fill,"hung":hung,"rolling":rolling,"run":run,"eye":eye,"z":z}
static func _bearing(place:float) -> float: return -PI/2-TAU/STATIONS*place
static func _arc(node:Node3D,from:Vector3,size:Vector3) -> void:
	node.position=from; node.scale=size.max(Vector3.ONE*.01)
func _pan(p:float,has_batch:bool,running:bool,batches:int) -> void:
	# Up in the first tenth, tipped until .56, down by .70, then filled from the channel for the next pour.
	var full:=has_batch or batches>0 or running
	var lift:=_ease(p,.02,.12)*(1.-_ease(p,.60,.72)) if has_batch else 0.
	var tip:=(_ease(p,.13,.52)*(1.-_ease(p,.55,.60)))*TIP if has_batch else 0.
	var y:=lerpf(PAN_DOWN,PAN_UP,lift)
	var travel:=y-PAN_DOWN
	parts.PanLift.position.y=y
	parts.PanRope.scale.y=SHEAVE_Y-y-.50
	parts.Counterweight.position.y=.30+PAN_UP-PAN_DOWN-travel
	parts.WeightRope.scale.y=SHEAVE_Y-parts.Counterweight.position.y-1.75
	parts.SheaveFront.rotation.x=-travel/SHEAVE; parts.SheaveBack.rotation.x=-travel/SHEAVE
	parts.Pan.rotation.x=tip
	# The metal in a tipped round bowl still has a round, level face, straight below the middle of the bowl's sphere.
	var ball:=(BORE*BORE+DEEP*DEEP)/(2*DEEP)
	var over:=ball-DEEP
	var depth:=.36
	if has_batch and p>=.13: depth=minf(depth,ball-(over*cos(tip)+BORE*sin(tip))) if p<.53 else .36*_ease(p,.78,.98)
	parts.metal_pan.visible=full and depth>.004
	parts.PanGlow.visible=full; _shine(parts.PanGlow,.62-.30*_ease(p,.55,.76) if has_batch else .32)
	var radius:=sqrt(maxf(0.,ball*ball-(ball-depth)*(ball-depth)))
	var steep:=tip if p<.53 else 0.
	parts.metal_pan.position=Vector3(0,over*cos(steep)-(ball-depth),over*sin(steep))
	parts.metal_pan.scale=Vector3(maxf(.01,radius),1,maxf(.01,radius))
	# The channel's last piece folds up before the pan passes it.
	var feeding:=running and (p>.77 or not has_batch and depth<.30)
	parts.ChannelFlap.rotation.z=1.25*_ease(p,0,.02)*(1.-_ease(p,.72,.77)) if has_batch else 0.
	parts.metal_flap.visible=feeding; parts.metal_fill.visible=feeding
	parts.metal_channel.visible=running
	_arc(parts.metal_fill,Vector3(PAN.x-1.34,.775,PAN.z),Vector3(.30,maxf(.05,.775-(y+over-(ball-depth))),1.))
	# What leaves the lip flies outward a little as it falls into the box at the trough's head.
	var pouring:=running and has_batch and p>.17 and p<.53
	var lip:=Vector3(PAN.x,y-LIP*sin(tip)-.02*cos(tip),PAN.z+LIP*cos(tip))
	var drop:=lip.y-HEAD
	parts.metal_pour.visible=pouring
	_arc(parts.metal_pour,lip,Vector3(1.,maxf(.05,drop),THROW*sqrt(2.*maxf(.01,drop)/9.81)))
	parts.metal_trough.visible=running and has_batch and p>.19 and p<.60
	parts.metal_runoff.visible=parts.metal_trough.visible
	_arc(parts.metal_runoff,Vector3(HUB.x,3.79,HUB.z-.79),Vector3(1.,.17,.12))
