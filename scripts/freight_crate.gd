extends RefCounted
## Goods that travel boxed use a shared timber crate
## with their inventory icon printed flat on its sides and lid. Used wherever the good is
## moved or set down: on vehicles, in a settler's hands and in piles on the ground.

const REFRIGERATED := preload("res://assets/goods/props/refrigerated_container.glb")
const COOLER := preload("res://assets/goods/props/cooler.glb")
const CONTAINER := preload("res://assets/goods/props/freight_container.glb")
const Icons := preload("res://scripts/good_icons.gd")
const LODS := [
	preload("res://assets/goods/props/freight_crate_lod0.glb"),
	preload("res://assets/goods/props/freight_crate_lod1.glb"),
	preload("res://assets/goods/props/freight_crate_lod2.glb"),
]
# Each level starts a little before the last one ends, and none has a margin. A margin only
# holds on to a level already showing: a crate made inside it would show none at all.
const RANGES := [Vector2(0,25),Vector2(24.9,60),Vector2(59.9,0)]
const SIZE := Vector3(0.54,0.42,0.50)
const SMALL_GOODS := ["diamond", "luxury_goods"]
const SMALL_SCALE := 0.60
const POSTER_MATERIAL := "crate_poster"

# The printed sheet, as on the packaged-solids trailer: cream paper, a thin border line.
const POSTER_PIXELS := 512
const PAPER := Color("f6ecd0")
# Printed paper returns less light than its colour alone says; at full strength noon bleaches it.
const REFLECTANCE := Color(0.84,0.84,0.84)
const BORDER := Color("102038")
const ART_SHARE := 0.88

static var _meshes: Array[Mesh] = []
static var _materials: Dictionary = {}

## The good's icon printed on a sheet. Opaque, so clouds shade it like the crate's wood
## (cloud_shade.gd leaves transparent materials alone).
static func poster(good: String) -> Image:
	var art := Icons.icon(good).get_image()
	# The headless renderer has no texture data.
	if art == null or art.is_empty(): return null
	if art.is_compressed(): art.decompress()
	art.convert(Image.FORMAT_RGBA8)
	art = art.get_region(art.get_used_rect())
	var room := POSTER_PIXELS*ART_SHARE
	var shrink := minf(room/art.get_width(),room/art.get_height())
	art.resize(roundi(art.get_width()*shrink),roundi(art.get_height()*shrink),Image.INTERPOLATE_LANCZOS)
	var sheet := Image.create_empty(POSTER_PIXELS,POSTER_PIXELS,false,Image.FORMAT_RGBA8)
	sheet.fill(PAPER)
	var inset := roundi(POSTER_PIXELS*0.018)
	var line := maxi(2,roundi(POSTER_PIXELS*0.009))
	var inner := POSTER_PIXELS-2*inset
	for edge in [Rect2i(inset,inset,inner,line),Rect2i(inset,inset+inner-line,inner,line),Rect2i(inset,inset,line,inner),Rect2i(inset+inner-line,inset,line,inner)]:
		sheet.fill_rect(edge,BORDER)
	sheet.blend_rect(art,Rect2i(Vector2i.ZERO,art.get_size()),(Vector2i(POSTER_PIXELS,POSTER_PIXELS)-art.get_size())/2)
	sheet.convert(Image.FORMAT_RGB8)
	sheet.generate_mipmaps()
	return sheet

static func material(good: String) -> StandardMaterial3D:
	if not _materials.has(good):
		var sheet := StandardMaterial3D.new()
		sheet.resource_name = POSTER_MATERIAL+"_"+good
		var image := poster(good)
		if image != null: sheet.albedo_texture = ImageTexture.create_from_image(image)
		sheet.albedo_color = REFLECTANCE
		sheet.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		sheet.texture_repeat = false
		sheet.roughness = 0.8
		_materials[good] = sheet
	return _materials[good]

static func _load_meshes() -> void:
	if not _meshes.is_empty(): return
	for scene: PackedScene in LODS:
		var root: Node = scene.instantiate()
		var found: Array[Node] = root.find_children("*","MeshInstance3D",true,false)
		if root is MeshInstance3D: found.push_front(root)
		_meshes.append((found[0] as MeshInstance3D).mesh)
		root.free()

## One crate of a good, standing on its parent's origin.
static func create(good: String) -> Node3D:
	_load_meshes()
	var crate := Node3D.new()
	crate.name = "Crate"
	crate.set_meta("good",good)
	if good in SMALL_GOODS:
		crate.scale = Vector3.ONE * SMALL_SCALE
	for level in range(_meshes.size()):
		var part := MeshInstance3D.new()
		part.name = "Lod%d" % level
		part.mesh = _meshes[level]
		for surface in range(part.mesh.get_surface_count()):
			if part.mesh.surface_get_material(surface).resource_name == POSTER_MATERIAL:
				part.set_surface_override_material(surface,material(good))
		part.visibility_range_begin = RANGES[level].x
		part.visibility_range_end = RANGES[level].y
		crate.add_child(part)
	return crate

static func cooler(good:String) -> Node3D:
	var chest:=COOLER.instantiate() as Node3D
	chest.set_meta("good",good)
	var lid:=MeshInstance3D.new()
	var face:=QuadMesh.new()
	face.size=Vector2.ONE*.378
	face.material=material(good)
	lid.mesh=face
	lid.position.y=.432
	lid.rotation.x=-PI/2
	chest.add_child(lid)
	return chest

## One full-length container per boxed lorry load. Share the same printed art
## on both flanks and the roof so the good is legible from a high camera.
static func container(good:String) -> Node3D:
	var body:=(REFRIGERATED if good.begins_with("frozen_") else CONTAINER).instantiate() as Node3D
	body.name="FreightContainer"
	body.set_meta("good",good)
	var sign:=QuadMesh.new()
	sign.size=Vector2(1.5,1.5)
	sign.material=material(good)
	for side in [-1,0,1]:
		var panel:=MeshInstance3D.new()
		panel.mesh=sign
		if side==0:
			panel.position.y=2.379
			panel.rotation.x=-PI/2
		else:
			panel.position=Vector3(side*1.2,1.204,0)
			panel.rotation.y=side*PI/2
		body.add_child(panel)
	return body
