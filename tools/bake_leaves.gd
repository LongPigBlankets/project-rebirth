extends SceneTree
## Bakes the trees' leaf atlas from leaf sprays (scripts/leaf_shapes.gd): each species'
## sprays are rendered straight down with a transparent background and written as tiles
## of assets/trees/leaf_atlas_color.png (colour, coverage in alpha) and
## leaf_atlas_normal.png (normal x and z, each leaf's own random number, coverage). tree_library.gd's leaf cards
## index the atlas by species and variant. Needs a display:
##   godot --path . --script res://tools/bake_leaves.gd
const Leaves=preload("res://scripts/leaf_shapes.gd")
const DEST:="res://assets/trees/"
const TILE:=512
const RENDER:=1024
## Tiles per row; species by row pairs: species s, variant v at tile s*VARIANTS+v.
const COLUMNS:=4
const VARIANTS:=2
var viewport:SubViewport
var material:ShaderMaterial
var spray:MeshInstance3D

func _init() -> void: run.call_deferred()

func run() -> void:
	viewport=SubViewport.new()
	viewport.size=Vector2i(RENDER,RENDER)
	viewport.own_world_3d=true
	viewport.transparent_bg=true
	viewport.msaa_3d=Viewport.MSAA_4X
	viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(viewport)
	var camera:=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=1.0
	camera.near=0.05
	camera.far=5.0
	camera.position=Vector3(0,2,0)
	camera.rotation_degrees=Vector3(-90,0,0)
	var environment:=Environment.new()
	environment.background_mode=Environment.BG_CLEAR_COLOR
	environment.tonemap_mode=Environment.TONE_MAPPER_LINEAR
	camera.environment=environment
	viewport.add_child(camera)
	material=ShaderMaterial.new()
	material.shader=preload("res://shaders/leaf_bake.gdshader")
	spray=MeshInstance3D.new()
	spray.material_override=material
	viewport.add_child(spray)
	var tiles:=Leaves.COUNT*VARIANTS
	var rows:=ceili(float(tiles)/COLUMNS)
	var color_atlas:=Image.create(COLUMNS*TILE,rows*TILE,false,Image.FORMAT_RGBA8)
	var normal_atlas:=Image.create(COLUMNS*TILE,rows*TILE,false,Image.FORMAT_RGBA8)
	for species in range(Leaves.COUNT):
		for variant in range(VARIANTS):
			spray.mesh=Leaves.spray(species,variant)
			var slot:=species*VARIANTS+variant
			var at:=Vector2i(slot%COLUMNS,slot/COLUMNS)*TILE
			var colour:=await _pass(0)
			var normal:=await _pass(1)
			# Normals keep the colour pass's coverage; bare texels point straight up.
			for y in range(TILE):
				for x in range(TILE):
					var n:=normal.get_pixel(x,y)
					var a:=colour.get_pixel(x,y).a
					normal.set_pixel(x,y,Color(n.r,n.g,n.b,a) if a>0.0 else Color(0.5,0.5,0.0,0.0))
			color_atlas.blit_rect(colour,Rect2i(Vector2i.ZERO,Vector2i(TILE,TILE)),at)
			normal_atlas.blit_rect(normal,Rect2i(Vector2i.ZERO,Vector2i(TILE,TILE)),at)
			print("BAKED_LEAVES ",Leaves.NAMES[species]," ",variant)
	DirAccess.make_dir_recursive_absolute(DEST)
	# Bleed colour into transparent texels so mipmaps do not fringe leaves with black.
	color_atlas.fix_alpha_edges()
	assert(color_atlas.save_png(DEST+"leaf_atlas_color.png")==OK)
	assert(normal_atlas.save_png(DEST+"leaf_atlas_normal.png")==OK)
	quit(0)

func _pass(which:int) -> Image:
	material.set_shader_parameter("bake_pass",which)
	# Draw the frames here rather than wait for the display's: macOS stops drawing a window
	# other windows cover, and the bake would wait for ever.
	for i in range(4):
		await process_frame
		RenderingServer.force_draw(false)
	var image:=viewport.get_texture().get_image()
	image.convert(Image.FORMAT_RGBA8)
	image.resize(TILE,TILE,Image.INTERPOLATE_LANCZOS)
	return image
