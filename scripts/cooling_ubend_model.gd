extends Node3D
## The grade 1 Cooling Station: rows of two ingots ride round a U of rollers under four spray arches, slide into the
## bath four abreast, and climb out cold. Presentation only: where every ingot lies follows from the number of batches and
## the recipe's progress, so a saved game reopens as it was. The shader lays them; `place` tells tests where.
const Ingots:=preload("res://shaders/cooling_ingots.gdshader")
const Water:=preload("res://shaders/station_water.gdshader")
# Measures of tools/blender/cooling_ubend_builder.py, in Blender's axes: X east, Y north, Z up.
const PITCH:=.455
const EAST:=2.
const WEST:=-.9
const BEND:=-7.5
const IN_Z:=.80
const END_Z:=1.65
const END_Y:=8.4
const BX:=-4.37
const L1:=18.5
const L2:=PI*(EAST-WEST)/2.
const L3:=END_Y-BEND
const LAST:=(L1+L2+L3)/PITCH   # Rows on the rollers.
const ROWS:=170                # And those in the bath and on the way out.
const PER_BATCH:=12            # Twenty-four ingots, two abreast.
const PIVOT:=Vector3(5.35,1.98,.30)
static var laid:MultiMesh
static var steel:ShaderMaterial
static var waters:Array[ShaderMaterial]=[]
var ingots:MultiMeshInstance3D
var parts:={}
var wet:={}
var pose:={}
func fit() -> void:
	if steel==null:
		steel=ShaderMaterial.new(); steel.shader=Ingots; steel.resource_name="Cooling_Ingots"
		for i in 5:
			var m:=ShaderMaterial.new(); m.shader=Water; m.set_shader_parameter("kind",i); m.resource_name="Station_Water%d"%i; waters.append(m)
	for id in ["Pusher","PumpBeam","PumpRodSouth","PumpRodNorth","DriveWheel","Spray","Spouts","Pool","Steam"]: parts[id]=find_child(id,true,false)
	for id in ["Pool","Spray","Spouts","Steam"]:
		wet[id]=parts[id].find_children("*","MeshInstance3D",true,false)
		for mesh in wet[id]:
			mesh.set_surface_override_material(0,waters[["Pool","Spray","Spouts","","Steam"].find(id)]); mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	preload("res://scripts/loose_store.gd").coat(self)
	var one:=find_child("Ingot",true,false) as Node3D
	if laid==null:
		laid=MultiMesh.new(); laid.transform_format=MultiMesh.TRANSFORM_3D; laid.use_custom_data=true
		laid.mesh=(one.find_child("Ingot_near",true,false) as MeshInstance3D).mesh; laid.instance_count=ROWS*2
		for i in ROWS*2: laid.set_instance_transform(i,Transform3D.IDENTITY); laid.set_instance_custom_data(i,Color(i/2,-1. if i%2==0 else 1.,0,0))
	one.visible=false
	ingots=MultiMeshInstance3D.new(); ingots.name="Ingots"; ingots.multimesh=laid; ingots.material_override=steel
	ingots.custom_aabb=AABB(Vector3(-7,0,-11),Vector3(14,2.2,22)); ingots.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ingots)
static func slide(x:float) -> float: return END_Z if x>-1.98 else END_Z+.62*(x+1.98) if x>-2.80 else maxf(.42,1.1416+(x+2.80)*2.4)
static func bed(y:float) -> float: return .42 if y>-1.6 else .42+.96*(-1.6-y)/4.5 if y>-6.1 else 1.38-.58*(-6.1-y)/4.9
## The middle of an ingot's foot, in Blender's axes: row `j` of the shader, `k` -1 or 1, `turn` rows of 0 to 2.
static func place(j:int,k:float,turn:float) -> Vector3:
	var age:=turn+j-1.; var s:=age*PITCH; var lead:=j%2==1
	if s<L1: return Vector3(EAST-k*.47,11.-s,IN_Z)
	if s<L1+L2:
		var r:=(EAST-WEST)/2.; var a:=-(s-L1)/r; return Vector3((EAST+WEST)/2.+(r-k*.47)*cos(a),BEND+(r-k*.47)*sin(a),IN_Z)
	if s<L1+L2+L3: return Vector3(WEST+k*.47,BEND+s-L1-L2,IN_Z+(END_Z-IN_Z)*(s-L1-L2)/L3)
	var u:=smoothstep(.05,.75,clampf(age-LAST,0,1)); var b:=(age-LAST-(2. if lead else 1.))/2.
	var x:=lerpf(WEST,BX+(-.81 if lead else .81),u)+k*lerpf(.47,.405,u)
	var y:=END_Y-.5*(0. if b<0. else floorf(b)+smoothstep(0.,.3,b-floorf(b)))
	return Vector3(x,y,slide(x) if u<.999 else bed(y))
func sync_cooling(progress:float,batches:int,active:bool,has_batch:bool,watered:bool,usable:bool) -> void:
	var p:=clampf(progress,0,1) if has_batch else 0.
	var rows:=(maxi(0,batches)+p)*PER_BATCH
	var running:=active and usable and watered
	ingots.visible=usable and rows>0.
	ingots.set_instance_shader_parameter("turn",fposmod(rows,2.)); ingots.set_instance_shader_parameter("filled",minf(rows,400.))
	ingots.set_instance_shader_parameter("seed",fposmod(floorf(rows/2.)*2.,1024.)); ingots.set_instance_shader_parameter("warm",1. if has_batch or running else .6)
	# The tractor wheel makes one turn for every row; the pump one stroke for two.
	parts.DriveWheel.rotation.x=fposmod(rows,1.)*TAU
	var rock:=.15*sin(fposmod(rows,2.)*PI); parts.PumpBeam.rotation.x=rock
	parts.PumpRodSouth.position.y=PIVOT.y-.45*sin(rock); parts.PumpRodNorth.position.y=PIVOT.y+.45*sin(rock)
	# A pair is pushed off the table as soon as it stands on it.
	var t:=fposmod(rows-LAST,1.); parts.Pusher.position.x=.24-1.40*smoothstep(.05,.40,t)*(1.-smoothstep(.42,.65,t))
	parts.Spray.visible=running; parts.Spouts.visible=running; parts.Steam.visible=running
	for id in wet:
		for mesh in wet[id]: mesh.set_instance_shader_parameter("phase",fposmod(rows,8.)*1.); mesh.set_instance_shader_parameter("busy",1. if running else 0.)
	pose={"rows":rows,"turn":fposmod(rows,2.),"filled":minf(rows,400.),"push":parts.Pusher.position.x}
