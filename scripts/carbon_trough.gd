extends RefCounted
## Loose carbon on a flat conveyor. A belt that meets a carbon port gets side boards, which make it an open trough, and a
## bed of powder that moves while carbon runs. Carbon hoppers stand 40 cm above the belts, so the section that tips into
## one climbs. Presentation only: molten_channel.gd decides what is connected and which way it runs.
const Channel:=preload("res://scripts/molten_channel.gd")
const FOLDER:="res://assets/conveyors/carbon/"
## How far the last section climbs, from the belts' 0.80 m to just over the rim of a hopper at 1.20 m, and the height
## above which a belt is moved whole. Below it the legs grow longer.
const RISE:=.5
const LEGS:=.5
const SPEED:=.16
const FALL:=.8
## The unturned ways out of each shape, in the order of Channel.openings.
const OUT:={"":[Vector3.BACK,Vector3.FORWARD],"corner":[Vector3.FORWARD,Vector3.RIGHT],"merge":[Vector3.BACK,Vector3.FORWARD,Vector3.RIGHT],
	"splitter":[Vector3.BACK,Vector3.FORWARD,Vector3.RIGHT,Vector3.LEFT]}
const PIECE:={"inlet":"lip","source":"spout","":"end"}
static var beds:={}
static var raised:={}

static func shape(kind:String) -> String:
	return "corner" if kind.ends_with("_corner") else "merge" if kind.ends_with("_merge") else "splitter" if kind.ends_with("_splitter") else ""
static func reach(kind:String) -> float: return 2. if Channel.Runs.straight(kind) else 1.
## Carbon on the move: metres a second along the belt, and along a side branch.
static func powder(main:float,side:float=0.,good:="carbon") -> ShaderMaterial:
	var key:=[main,side,good]
	if not beds.has(key):
		var made:=ShaderMaterial.new(); made.shader=preload("res://shaders/carbon_powder.gdshader"); made.resource_name="Carbon_Powder"
		made.set_shader_parameter("speed",Vector2(main,side)); beds[key]=made
		if good!="carbon": # Other loose goods: the heaps' colours, and coarser lumps.
			var tone:=Color(preload("res://scripts/loose_store.gd").COLOURS.get(good,"75604a")).srgb_to_linear()
			made.set_shader_parameter("tone",Vector3(tone.r,tone.g,tone.b).lerp(Vector3.ONE*tone.get_luminance(),.45)*.40); made.set_shader_parameter("lumps",1.)
	return beds[key]

## `b.stats.trough` says what each way out meets: "belt", "source", "inlet" or nothing.
static func sync(visual:Node3D,b) -> void:
	if shape(b.kind)=="splitter": return # Its table is a trough already, and goods_belt_view.gd turns it.
	var ends:Array=b.stats.get("trough",[])
	if str(visual.get_meta("trough",[]))!=str(ends):
		visual.set_meta("trough",ends.duplicate()); visual.remove_meta("carbon"); _build(visual,b.kind,ends)
	if ends.is_empty(): return
	var way:Array=b.stats.get("trough_way",[0,0]) if not str(b.stats.get("flow","")).is_empty() else []
	var good:=str(b.stats.get("flow","")) if not way.is_empty() else ""
	if str(visual.get_meta("carbon","none"))==good+str(way): return
	visual.set_meta("carbon",good+str(way))
	for mesh in visual.get_node("CarbonTrough").find_children("*","MeshInstance3D",true,false):
		if str(mesh.name).begins_with("bed_"):
			mesh.visible=not way.is_empty()
			if mesh.visible: mesh.material_override=powder(float(way[0])*SPEED,float(way[1])*SPEED,good)
		elif str(mesh.name).begins_with("fall_"): mesh.visible=not way.is_empty(); mesh.material_override=powder(FALL)

static func _build(visual:Node3D,kind:String,ends:Array) -> void:
	var old:=visual.get_node_or_null("CarbonTrough")
	if old!=null: visual.remove_child(old); old.free()
	for mesh in visual.find_children("*","MeshInstance3D",true,false):
		if mesh.has_meta("level_mesh"): mesh.mesh=mesh.get_meta("level_mesh"); mesh.remove_meta("level_mesh")
	if ends.is_empty(): return
	var holder:=Node3D.new(); holder.name="CarbonTrough"
	var form:=shape(kind); var half:=reach(kind)
	holder.add_child(_part("carbon_trough"+("_"+form if not form.is_empty() else "" if half==2. else "_half")))
	for i in ends.size():
		if ends[i]=="belt": continue
		var part:=_part("carbon_trough_"+PIECE[ends[i]]); holder.add_child(part)
		part.position=OUT[form][i]*half; part.rotation.y=atan2(OUT[form][i].x,OUT[form][i].z)
	preload("res://scripts/workshop_factory.gd").configure(holder,"metallurgy")
	if "_g1_" not in kind: # Timber boards suit the timber conveyor, iron ones the steel conveyors.
		for mesh in holder.find_children("boards_*","MeshInstance3D",true,false):
			for i in mesh.mesh.get_surface_count():
				if mesh.mesh.surface_get_material(i).resource_name=="Workshop_Timber": mesh.set_surface_override_material(i,_iron())
	visual.add_child(holder)
	if "inlet" not in ends or form=="merge": return
	for mesh in visual.find_children("*","MeshInstance3D",true,false):
		mesh.set_meta("level_mesh",mesh.mesh)
		mesh.mesh=climbing(mesh.mesh,_within(mesh,visual),form,half,ends.find("inlet"))
static var iron:Material
static func _iron() -> Material:
	if iron==null:
		var part:=_part("carbon_trough_end"); preload("res://scripts/workshop_factory.gd").configure(part,"metallurgy")
		iron=part.find_child("boards_near",true,false).get_surface_override_material(0); part.free()
	return iron
static func _part(name:String) -> Node3D: return load(FOLDER+name+".glb").instantiate()
static func _within(node:Node3D,top:Node3D) -> Transform3D:
	var result:=Transform3D.IDENTITY; var at:Node=node
	while at!=top: result=at.transform*result; at=at.get_parent()
	return result

## How far up the climb a point is, 0 where the section begins and 1 at the hopper.
static func climb(p:Vector3,form:String,half:float,end:int) -> float:
	var t:=atan2(1.+p.z,1.-p.x)*2./PI if form=="corner" else .5-.5*p.z/half
	return clampf(1.-t if end==0 else t,0.,1.)
## The same mesh on a slope. Every belt of a kind shares it.
static func climbing(mesh:Mesh,place:Transform3D,form:String,half:float,end:int) -> Mesh:
	var key:=[mesh,place,form,half,end]
	if raised.has(key): return raised[key]
	var made:=ArrayMesh.new(); var back:=place.affine_inverse()
	for i in mesh.get_surface_count():
		var arrays:=mesh.surface_get_arrays(i); var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		for v in points.size():
			var p:=place*points[v]; var up:=RISE*climb(p,form,half,end)
			p.y+=up*clampf(p.y/LEGS,0.,1.); points[v]=back*p
		arrays[Mesh.ARRAY_VERTEX]=points
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays); made.surface_set_material(i,mesh.surface_get_material(i))
	raised[key]=made
	return made

## The grade 1 Process Chamber takes loose carbon in an open hopper with a hand-turned screw. Its closed pipe is for a
## Carbon Source or an Injection Lance that touches it.
static func fit_hopper(model:Node3D) -> void:
	if model.find_child("CarbonPipe_near",true,false)==null: return
	var hopper:=_part("chamber_carbon_hopper"); hopper.name="CarbonHopper"
	preload("res://scripts/workshop_factory.gd").configure(hopper,"metallurgy")
	for mesh in hopper.find_children("bed_*","MeshInstance3D",true,false): mesh.material_override=powder(0.)
	hopper.position.z=5.-Definitions.BUILDING_TYPES.process_chamber.footprint[1] # Drawn for a port 5 m from the middle.
	for port in Definitions.BUILDING_TYPES.process_chamber.ports:
		if port.id=="carbon": hopper.position.x=2.*port.offset[0]+1.-Definitions.BUILDING_TYPES.process_chamber.footprint[0]
	model.add_child(hopper); show_inlet(model,false,false)
static func show_inlet(model:Node3D,touching:bool,feeding:bool) -> void:
	var hopper:=model.get_node_or_null("CarbonHopper")
	if hopper==null: return
	var moved:bool=model.get_meta("carbon_moved",false) # Its own trough or pipe goes to the shared edge (carbon_runs.gd).
	hopper.visible=not touching and not moved
	for mesh in hopper.find_children("bed_*","MeshInstance3D",true,false): mesh.visible=feeding
	for level in ["near","medium","far"]: model.find_child("CarbonPipe_"+level,true,false).visible=touching and not moved
