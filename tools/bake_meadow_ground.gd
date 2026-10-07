extends SceneTree
## Bakes the meadow's ground textures from its own tufts (grass_library.gd). For each
## family of variants it lays a seamless tile of dense grass, looks straight down on it
## with an orthographic camera and writes, in the ground textures' packing
## (bake_ground_materials.gd):
##   meadow_<family>_color.png    albedo, height in alpha
##   meadow_<family>_surface.png  plane normal x and z, roughness, occlusion
## The ground draws these wherever tufts are too far off to draw (ground.gdshader),
## weighted by the same variant rules that place the tufts (grass_field.gd), so a patch
## of flowers or straw stays put as the camera zooms. Needs a display:
##   godot --path . --script res://tools/bake_meadow_ground.gd
## MEADOW_FAMILIES=flowers (comma-separated) bakes only the families named.
const Library=preload("res://scripts/grass_library.gd")
const DEST:="res://assets/terrain/"
## Metres per repeat, texels per repeat, and the supersampled render size.
const TILE:=3.0
const SIZE:=1024
const RENDER:=2048
## Tufts per metre each way: sixteen per square metre, denser than the game's nine, so
## from above the canopy closes. Low sward needs more ("density" per family).
const DENSITY:=4
## The ground's layers (ground.gdshader, terrain_layer.gd), each a mix of variants; tint
## leans the mix yellower (dry) or greener (lush), as grass_field.gd tints tufts.
const FAMILIES:=[
	{"name":"meadow","mix":{0:0.45,1:0.35,4:0.12,2:0.08},"tint":0.0},
	{"name":"dry","mix":{3:0.55,1:0.35,0:0.10},"tint":0.35},
	{"name":"sward","mix":{8:0.55,7:0.40,0:0.05},"tint":-0.15,"density":7},
	{"name":"flowers","mix":{5:0.14,6:0.08,10:0.12,11:0.05,12:0.04,13:0.05,14:0.04,15:0.05,16:0.05,17:0.05,18:0.04,19:0.04,0:0.18,1:0.07},"tint":0.0},
	{"name":"rank","mix":{2:0.5,9:0.3,0:0.2},"tint":-0.2},
]
var viewport:SubViewport
var materials:Array[ShaderMaterial]=[]
var tufts:MultiMeshInstance3D

func _init() -> void: run.call_deferred()

func run() -> void:
	viewport=SubViewport.new()
	viewport.size=Vector2i(RENDER,RENDER)
	viewport.own_world_3d=true
	viewport.msaa_3d=Viewport.MSAA_4X
	viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(viewport)
	var camera:=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=TILE
	camera.near=0.05
	camera.far=10.0
	# Straight down: image right is +x, image down is +z, as the ground samples it.
	camera.position=Vector3(TILE*0.5,5.0,TILE*0.5)
	camera.rotation_degrees=Vector3(-90,0,0)
	var environment:=Environment.new()
	environment.background_mode=Environment.BG_COLOR
	environment.background_color=Color.BLACK
	environment.tonemap_mode=Environment.TONE_MAPPER_LINEAR
	camera.environment=environment
	viewport.add_child(camera)
	var grass:=ShaderMaterial.new()
	grass.shader=preload("res://shaders/grass_bake.gdshader")
	grass.set_shader_parameter("grass_atlas",Library.atlas())
	grass.set_shader_parameter("variant_first",Library.first_vertices())
	var soil:ShaderMaterial=grass.duplicate()
	soil.set_shader_parameter("ground",true)
	materials=[grass,soil]
	var plane:=MeshInstance3D.new()
	var mesh:=PlaneMesh.new()
	mesh.size=Vector2(TILE*3.0,TILE*3.0)
	plane.mesh=mesh
	plane.position=Vector3(TILE*0.5,-0.004,TILE*0.5)
	plane.material_override=soil
	viewport.add_child(plane)
	tufts=MultiMeshInstance3D.new()
	tufts.material_override=grass
	viewport.add_child(tufts)
	DirAccess.make_dir_recursive_absolute(DEST)
	# MEADOW_FAMILIES=flowers,dry bakes only those families and leaves the rest as they are.
	var only:=OS.get_environment("MEADOW_FAMILIES").split(",",false)
	for family in FAMILIES:
		if not only.is_empty() and not only.has(family.name): continue
		tufts.multimesh=_tile(family)
		var albedo:=await _pass(0)
		var surface:=await _pass(1)
		var extra:=await _pass(2)
		for y in range(SIZE):
			for x in range(SIZE):
				var c:=albedo.get_pixel(x,y)
				var s:=surface.get_pixel(x,y)
				var e:=extra.get_pixel(x,y)
				albedo.set_pixel(x,y,Color(c.r,c.g,c.b,e.r))
				surface.set_pixel(x,y,Color(s.r,s.g,s.b,e.g))
		assert(albedo.save_png(DEST+"meadow_%s_color.png"%family.name)==OK)
		assert(surface.save_png(DEST+"meadow_%s_surface.png"%family.name)==OK)
		print("BAKED_MEADOW ",family.name," ",tufts.multimesh.instance_count," tufts")
	quit(0)

## One pass, rendered at RENDER and filtered down to SIZE.
func _pass(which:int) -> Image:
	for material in materials: material.set_shader_parameter("bake_pass",which)
	# Draw the frames here rather than wait for the display's: macOS stops drawing a window
	# other windows cover, and the bake would wait for ever.
	for i in range(4):
		await process_frame
		RenderingServer.force_draw(false)
	var image:=viewport.get_texture().get_image()
	image.convert(Image.FORMAT_RGBA8)
	image.resize(SIZE,SIZE,Image.INTERPOLATE_LANCZOS)
	return image

## A seamless tile: tufts near an edge are also placed a tile over, so the texture wraps.
func _tile(family:Dictionary) -> MultiMesh:
	var rng:=RandomNumberGenerator.new()
	rng.seed=hash(family.name)
	var transforms:Array[Transform3D]=[]
	var customs:Array[Color]=[]
	var density:int=family.get("density",DENSITY)
	var cells:=int(TILE*density)
	var ids:Array=family.mix.keys()
	for gz in range(cells):
		for gx in range(cells):
			var at:=Vector2(gx+rng.randf_range(0.1,0.9),gz+rng.randf_range(0.1,0.9))/density
			var roll:=rng.randf()
			var variant:int=ids[0]
			for id in ids:
				roll-=float(family.mix[id])
				if roll<0.0:
					variant=id
					break
			var width:=rng.randf_range(0.83,1.10)
			var height:=width*rng.randf_range(0.78,1.28)*rng.randf_range(0.9,1.1)
			var basis:=Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3(width,height,width))
			var custom:=Color(clampf(rng.randf_range(-0.55,0.55)+float(family.tint),-1.0,1.0),rng.randf_range(0.88,1.12),0.0,variant)
			for oz in [-1,0,1]:
				for ox in [-1,0,1]:
					var p:=at+Vector2(ox,oz)*TILE
					if p.x<-0.8 or p.x>TILE+0.8 or p.y<-0.8 or p.y>TILE+0.8: continue
					transforms.append(Transform3D(basis,Vector3(p.x,0.0,p.y)))
					customs.append(custom)
	var multimesh:=MultiMesh.new()
	multimesh.transform_format=MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data=true
	multimesh.mesh=Library.template(0)
	multimesh.instance_count=transforms.size()
	for i in range(transforms.size()):
		multimesh.set_instance_transform(i,transforms[i])
		multimesh.set_instance_custom_data(i,customs[i])
	multimesh.custom_aabb=AABB(Vector3(-1.5,-0.1,-1.5),Vector3(TILE+3.0,2.0,TILE+3.0))
	return multimesh
