extends RefCounted
## Draws what power_lines.gd strings: two cables per span, each pole's crossarm turned across its line, and the generator's
## mast. Presentation only.
const Cables:=preload("res://scripts/power_lines.gd")
const LANDING:="res://assets/buildings/power/power_landing.glb"
const THICK:=.032
const REACH:=320. # Too thin to see beyond.
static var dark:StandardMaterial3D

static func material() -> StandardMaterial3D:
	if dark==null: dark=StandardMaterial3D.new(); dark.albedo_color=Color("2a2826"); dark.roughness=.75
	return dark
## The direction of the arm at one end: across the mean way of its cables on a pole, fixed on a machine.
static func arm(b,cables:Array) -> Vector3:
	if b.kind!=Cables.POLE: return Cables.turn(Vector3.RIGHT,b.quarter_turns)*Cables.REACH
	var way:=Vector2.ZERO
	for c in cables:
		if c.a!=b.id and c.b!=b.id: continue
		var d:=Vector2(c.to.x-c.from.x,c.to.z-c.from.z).normalized()
		way+=Vector2.from_angle(d.angle()*2.) # A line has no front, so its angle is doubled before taking the mean.
	var angle:float=way.angle()/2.+PI/2 if way.length()>.01 else b.quarter_turns*PI/2
	return Vector3(cos(angle),0,sin(angle))*Cables.ARM
static func build(buildings:Array,heights:Dictionary,nodes:Dictionary,omitted:=[],only:=-1) -> Node3D:
	var cables:Array=Cables.survey(buildings,heights,omitted); var by:={}; var arms:={}
	for b in buildings:
		if not Cables.part_of(b.kind) or b.under_construction: continue
		by[b.id]=b; arms[b.id]=arm(b,cables)
		var visual:Node3D=nodes[b.id].get_child(0) if nodes.has(b.id) else null
		if visual==null: continue
		if b.kind==Cables.POLE: visual.rotation.y=-atan2(arms[b.id].z,arms[b.id].x)
		elif b.kind in Cables.SOURCES and visual.get_node_or_null("PowerLanding")==null and ResourceLoader.exists(LANDING):
			var mast:Node3D=load(LANDING).instantiate(); mast.name="PowerLanding"; preload("res://scripts/power_factory.gd").configure(mast,"power")
			mast.position=Cables.MASTS[b.kind]*Vector3(1,0,1); visual.add_child(mast)
	var holder:=Node3D.new(); holder.name="PowerCables"
	for c in cables:
		if only>=0 and c.a!=only and c.b!=only: continue
		var one:Vector3=arms[c.a]; var two:Vector3=arms[c.b]
		if one.dot(two)<0.: two=-two # So that the pair does not cross.
		var line:=MeshInstance3D.new(); line.mesh=mesh([[c.from+one,c.to+two],[c.from-one,c.to-two]]); line.material_override=material()
		line.visibility_range_end=REACH; holder.add_child(line)
	return holder
static func mesh(pairs:Array) -> ArrayMesh:
	var made:=SurfaceTool.new(); made.begin(Mesh.PRIMITIVE_TRIANGLES); var first:=0
	for pair in pairs:
		var n:=clampi(ceili(pair[0].distance_to(pair[1])/2.),4,16); var side:Vector3=(pair[1]-pair[0]).cross(Vector3.UP).normalized()
		for i in n+1:
			var at:=Cables.hang(pair[0],pair[1],i/float(n))
			for k in 3:
				var out:Vector3=(side*cos(k*TAU/3)+Vector3.UP*sin(k*TAU/3)); made.set_normal(out); made.add_vertex(at+out*THICK)
		for i in n:
			for k in 3:
				var a:=first+i*3+k; var b:=first+i*3+(k+1)%3
				for index in [a,b,a+3,b,b+3,a+3]: made.add_index(index)
		first+=(n+1)*3
	return made.commit()
