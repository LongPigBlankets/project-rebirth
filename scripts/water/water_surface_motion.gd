extends RefCounted
## Fine surface-wave/foam presentation simulation. Hydraulic depth and mass remain
## owned by SurfaceWater. Residual waves propagate, damp and respond to shear;
## foam is a visual coverage field advected by measured hydraulic velocity.
const DT:=1.0/30.0
var width:=0
var height:=0
var spacing:=1.0
var elevation:=PackedFloat32Array()
var vertical_speed:=PackedFloat32Array()
var foam:=PackedFloat32Array()
var depths:=PackedFloat32Array()
var current_x:=PackedFloat32Array()
var current_z:=PackedFloat32Array()
var mixing:=PackedFloat32Array()
var next_height:=PackedFloat32Array()
var next_speed:=PackedFloat32Array()
var next_foam:=PackedFloat32Array()
var active:=PackedInt32Array()
var elapsed:=0.0
var pending:=0.0
var texture:ImageTexture
var flow_texture:ImageTexture
var forcing_scale:=1.0
var blocked_east:=PackedByteArray()
var blocked_south:=PackedByteArray()
var steps:=0
var last_step_usec:=0
func configure(sim) -> void:
	var w:int=sim.width*2;var h:int=sim.height*2
	if w!=width or h!=height:
		width=w;height=h;spacing=sim.cell_size*.5
		for key in ["elevation","vertical_speed","foam","depths","current_x","current_z","mixing","next_height","next_speed","next_foam"]:
			var a:=PackedFloat32Array();a.resize(w*h);set(key,a)
		blocked_east.resize(w*h);blocked_south.resize(w*h)
		elapsed=0;pending=0;steps=0
	active.clear();blocked_east.fill(0);blocked_south.fill(0)
	var flow:=Image.create(width,height,false,Image.FORMAT_RGBAF)
	for z in height:
		for x in width:
			var i:int=z*width+x
			var px:float=(x+.5)*.5-.5;var pz:float=(z+.5)*.5-.5
			var x0:int=floori(px);var z0:int=floori(pz)
			var d:=0.0;var vx:=0.0;var vz:=0.0;var shear:=0.0
			for dz in 2:
				for dx in 2:
					var j:int=sim.index(clampi(x0+dx,0,sim.width-1),clampi(z0+dz,0,sim.height-1))
					var weight:float=(1-absf(px-(x0+dx)))*(1-absf(pz-(z0+dz)))
					var v:Vector2=sim.velocity(j)
					d+=sim.depth[j]*weight;vx+=v.x*weight;vz+=v.y*weight;shear+=sim.quality.mixing[j]*weight
			var cell:int=sim.index(x/2,z/2)
			if x%2==1 and x<width-1:
				blocked_east[i]=int(is_finite(sim.crest_x[cell]) or sim.half_barriers.has("%d:1"%cell) or absf(sim.surface(cell)-sim.surface(cell+1))>.3)
			if z%2==1 and z<height-1:
				blocked_south[i]=int(is_finite(sim.crest_z[cell]) or sim.half_barriers.has("%d:0"%cell) or absf(sim.surface(cell)-sim.surface(cell+sim.width))>.3)
			depths[i]=d;current_x[i]=vx;current_z[i]=vz;mixing[i]=shear
			flow.set_pixel(x,z,Color(vx,vz,d,shear))
			if d>.04 and x>0 and z>0 and x<width-1 and z<height-1:active.append(i)
			else:elevation[i]=0;vertical_speed[i]=0;foam[i]=0
	if flow_texture==null:flow_texture=ImageTexture.create_from_image(flow)
	else:flow_texture.set_image(flow)
	if texture==null:upload()

func sample(field:PackedFloat32Array,x:float,z:float) -> float:
	x=clampf(x,0,width-1.001);z=clampf(z,0,height-1.001)
	var ix:=int(x);var iz:=int(z);var fx:=x-ix;var fz:=z-iz
	var i:=iz*width+ix
	return lerpf(lerpf(field[i],field[i+1],fx),lerpf(field[i+width],field[i+width+1],fx),fz)

func advance(seconds:float,max_steps:int=10000) -> void:
	if width==0 or seconds<0:return
	pending+=seconds
	var start:=Time.get_ticks_usec();var ran:=false;var count:=0
	while pending+1e-8>=DT and count<max_steps:
		step();pending-=DT;ran=true;count+=1
	if ran:upload()
	last_step_usec=Time.get_ticks_usec()-start

func step() -> void:
	elapsed+=DT;steps+=1
	for i in active:
		var x:int=i%width;var z:int=i/width
		var h:float=elevation[i]
		# No wave transmission through dry rock/bank cells; they reflect ripples.
		var lap:=0.0
		for side in 4:
			var j:int=[i-1,i+1,i-width,i+width][side]
			var wall:bool=[blocked_east[i-1],blocked_east[i],blocked_south[i-width],blocked_south[i]][side]>0
			lap+=(elevation[j] if depths[j]>.04 and not wall else h)-h
		var speed:=Vector2(current_x[i],current_z[i]).length()
		var moving:=smoothstep(.025,.55,speed)
		var shore:=smoothstep(.04,.32,depths[i])
		var c2:=minf(5.0,9.81*depths[i])
		var phase:=x*.73+z*.41
		# Wind generates millimetric lake ripples. Shear excites larger packets
		# around rocks and constrictions; phases vary spatially, not in straight bands.
		var drive:float=forcing_scale*(.009+moving*.11+mixing[i]*.25)*sin(elapsed*4.5+phase)*sin(elapsed*1.7-z*.28+x*.17)
		var back_x:float=x-clampf(current_x[i]*DT/spacing,-.5,.5);var back_z:float=z-clampf(current_z[i]*DT/spacing,-.5,.5)
		if (back_x<x and blocked_east[i-1]) or (back_x>x and blocked_east[i]):back_x=x
		if (back_z<z and blocked_south[i-width]) or (back_z>z and blocked_south[i]):back_z=z
		var v:float=sample(vertical_speed,back_x,back_z)
		v+=(c2*lap/(spacing*spacing)+drive-v*2.3)*DT
		var limit:float=minf(.09,depths[i]*.16)*shore
		next_height[i]=clampf(sample(elevation,back_x,back_z)+v*DT,-limit,limit)
		next_speed[i]=v
		var carried:=sample(foam,back_x,back_z)*exp(-DT/5.5)
		var breaking:=smoothstep(.20,.70,mixing[i])*smoothstep(.04,.24,speed)
		var patch:=.5+.5*sin(x*2.31+z*1.77+elapsed*2.3)
		next_foam[i]=clampf(carried+breaking*patch*DT*.48,0,.85)*shore
	for i in active:
		elevation[i]=next_height[i];vertical_speed[i]=next_speed[i];foam[i]=next_foam[i]

func upload() -> void:
	var image:=Image.create(width,height,false,Image.FORMAT_RGBAF)
	for i in active:
		var dx:float=(elevation[i+1]-elevation[i-1])/(spacing*2)
		var dz:float=(elevation[i+width]-elevation[i-width])/(spacing*2)
		image.set_pixel(i%width,i/width,Color(elevation[i],dx,dz,foam[i]))
	if texture==null:texture=ImageTexture.create_from_image(image)
	else:texture.set_image(image)
