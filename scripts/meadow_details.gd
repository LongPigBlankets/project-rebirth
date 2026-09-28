extends RefCounted
## Deterministic visual scatter only: no bodies, navigation or simulation work.
const NEAR_BLADES:int=24
const MEDIUM_BLADES:int=8
const FAR_BLADES:int=4
const SAMPLES_PER_METRE:int=4
# Independent stream, preserving the existing rock layout as grass is refined.
const ROCK_LAYOUT_STATE:int=426870019339230926
const GroundCover=preload("res://scripts/ground_cover.gd")
const NorthSwamp=preload("res://scripts/north_swamp.gd")
static func grass_mesh(detailed:bool,far:bool=false) -> ArrayMesh:
	var rng:=RandomNumberGenerator.new()
	rng.seed=78934
	var surface:=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for blade in range(NEAR_BLADES):
		var angle:=rng.randf()*TAU
		var base:=Vector3(rng.randf_range(-0.30,0.30),0,rng.randf_range(-0.30,0.30))
		var side:=Vector3(cos(angle),0,sin(angle))*rng.randf_range(0.026,0.042)
		var tip:=base+Vector3(sin(angle)*0.24,rng.randf_range(0.38,0.76),cos(angle)*0.24)
		var middle:=base.lerp(tip,0.58)+Vector3(0,0.025,0)
		var tint:=rng.randf_range(0.88,1.12)
		if not detailed and blade>=MEDIUM_BLADES: continue
		if far and blade>=FAR_BLADES: continue
		# Alpha is a LOD tier, NOT transparency: 0 core, .5 medium, 1 near.
		surface.set_color(Color(tint,tint,tint,1.0 if blade>=MEDIUM_BLADES else (0.5 if blade>=FAR_BLADES else 0.0)))
		# The eight persistent blades need only a tapered triangle. Detailed bent
		# ribbons fill the near canopy; the medium mesh keeps field coverage cheaply.
		if blade<MEDIUM_BLADES:
			for point in [base-side,base+side,tip]: surface.add_vertex(point)
			continue
		for point in [base-side,base+side,middle+side*0.55,base-side,middle+side*0.55,middle-side*0.55,middle-side*0.55,middle+side*0.55,tip]:
			surface.add_vertex(point)
	surface.generate_normals()
	return surface.commit()

static func rock_mesh() -> ArrayMesh:
	var sphere:=SphereMesh.new()
	sphere.radial_segments=7
	sphere.rings=3
	sphere.radius=1
	sphere.height=2
	var arrays:=sphere.surface_get_arrays(0)
	var source:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var surface:=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_smooth_group(-1)
	for index in arrays[Mesh.ARRAY_INDEX]:
		var p:Vector3=source[index]
		var factor:=1.0+0.16*sin(p.x*8.1+p.z*3.7)+0.09*cos(p.y*9.2-p.x*4.1)
		p*=factor
		p.x+=p.y*0.18
		p.y=maxf(-0.55,p.y)
		surface.add_vertex(p)
	surface.generate_normals()
	return surface.commit()

static func grass_positions(terrain,thin_terrain:bool=true) -> Array[Transform3D]:
	var rng:=RandomNumberGenerator.new()
	rng.seed=71932
	var meadow:=FastNoiseLite.new()
	meadow.seed=901
	meadow.frequency=0.055
	var grass:Array[Transform3D]=[]
	# Four jittered half-metre candidates per square metre. Bare material patches
	# remove candidates deterministically at build time, identically for every LOD.
	for region in [Rect2i(-100,0,300,200),Rect2i(0,-50,250,50),Rect2i(200,0,50,200)]:
		for z in range(region.position.y,region.end.y):
			for x in range(region.position.x,region.end.x):
				if x<0 and z<100: continue
				for attempt in range(SAMPLES_PER_METRE):
					var px:=x+((attempt%2)+rng.randf_range(0.08,0.92))*0.5
					var pz:=z+(floori(float(attempt)/2.0)+rng.randf_range(0.08,0.92))*0.5
					# Every candidate draws all its random values before any filter, so a
					# moved shoreline changes only the tufts along it, not the whole meadow.
					var size_roll:=rng.randf_range(0.83,1.10)
					var yaw:=rng.randf()*TAU
					# Turf approaches the river's soil lip; pond keeps its wider shore.
					var wet:float=terrain.wetness(px,pz)
					# Turf never stops below wetness 0.13, so most candidates skip the lookup.
					if wet>0.13 and wet>terrain.grass_reach(px,pz): continue
					# Open peat in the backswamp: sedge grows in tussocks, not a lawn.
					if z<-10 and x>=90 and x<150:
						var bog:=NorthSwamp.marsh(px,pz)
						if bog>0.3 and meadow.get_noise_2d(px*2.0,pz*2.0)<bog*0.7-0.25: continue
					var fertility:float=clampf(meadow.get_noise_2d(px,pz)*0.5+0.5,0,1)
					var scale_value:=size_roll*lerpf(0.87,1.03,fertility)
					# Thinning is deterministic per candidate; rocks use their own stream.
					if thin_terrain and GroundCover.rank(x,z,attempt)>=GroundCover.retention(GroundCover.coverage(px,pz),wet,px): continue
					grass.append(Transform3D(Basis(Vector3.UP,yaw).scaled(Vector3.ONE*scale_value),Vector3(px,terrain.surface_height(px,pz),pz)))
	return grass

static func scatter(terrain) -> void:
	var grass:=grass_positions(terrain)
	var rng:=RandomNumberGenerator.new()
	rng.seed=71932
	var grass_mat:=ShaderMaterial.new()
	grass_mat.shader=preload("res://shaders/meadow.gdshader")
	terrain.add_detail_batch("MeadowTufts",grass_mesh(true),grass_mesh(false),grass_mat,grass,600,grass_mesh(false,true))
	var rock_mat:=ShaderMaterial.new()
	rng.state=ROCK_LAYOUT_STATE
	rock_mat.shader=preload("res://shaders/scatter_rock.gdshader")
	rock_mat.set_shader_parameter("rock_color",terrain.material_textures.rock_color)
	var stones:Array[Transform3D]=[]
	# Small irregular groups, not uniform noise. Keep the camp/special sites clear.
	for cluster in range(400):
		var center:=Vector2(rng.randf_range(-97,197),rng.randf_range(3,197))
		for i in range(rng.randi_range(2,5)):
			var p:=center+Vector2(rng.randf_range(-2.2,2.2),rng.randf_range(-2.2,2.2))
			# Draw the whole stone before filtering, so shorelines do not reshuffle the rest.
			var radius:=rng.randf_range(0.20,0.72)
			var basis:=Basis.from_euler(Vector3(rng.randf_range(-0.15,0.15),rng.randf()*TAU,rng.randf_range(-0.15,0.15)))
			var shape:=Vector3(radius,radius*rng.randf_range(0.38,0.72),radius*rng.randf_range(0.7,1.35))
			if p.x<0 and p.y<100: continue
			if p.distance_to(Vector2(100,100))<8: continue
			if terrain.wetness(p.x,p.y)>0.10: continue
			stones.append(Transform3D(basis.scaled(shape),Vector3(p.x,terrain.surface_height(p.x,p.y)-0.035,p.y)))
	terrain.add_detail_batch("FieldRocks",rock_mesh(),null,rock_mat,stones,220)
