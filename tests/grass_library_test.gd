extends SceneTree
## Grass and wild flower variants: budgets per level, levels nest, the atlas matches the
## strips.
const Library=preload("res://scripts/grass_library.gd")
var checks:=0
var failures:=0
func _init() -> void: run.call_deferred()
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func run() -> void:
	var started:=Time.get_ticks_usec()
	check(Library.GRASSES==10 and Library.VARIANTS.size()<=16,"Ten grasses, then wild flowers (up to sixteen variants in all)")
	for variant in range(Library.VARIANTS.size()):
		var info:Dictionary=Library.VARIANTS[variant]
		check(info.id==variant,"Variant ids are their index")
		var kept:=Library.kept(variant)
		for lod in range(Library.LOD_COUNT):
			check(kept[lod]<=Library.STRIPS[lod],"%s keeps %d strips at level %d (budget %d)"%[info.name,kept[lod],lod,Library.STRIPS[lod]])
		check(kept[3]>=2,"%s still shows at the farthest level"%info.name)
		var list:Array=Library.strips(variant)
		var ordered:=true
		for i in range(1,list.size()):
			if list[i].keep>list[i-1].keep: ordered=false
		check(ordered,"%s strips are ordered by the coarsest level keeping them"%info.name)
		# Level 1 is the front of level 0: the same vertices for every strip it keeps.
		var near:=Library.variant_mesh(variant,0).surface_get_arrays(0)
		var mid:=Library.variant_mesh(variant,1).surface_get_arrays(0)
		var n1:int=Library.STRIPS[1]*Library.vertices_per_strip(1)
		check(PackedVector3Array(near[Mesh.ARRAY_VERTEX]).slice(0,n1)==PackedVector3Array(mid[Mesh.ARRAY_VERTEX]),"%s level 1 reuses level 0 vertices"%info.name)
		var box:=Library.variant_mesh(variant,0).get_aabb()
		check(box.size.y>0.05 and box.size.y<1.3 and box.size.x<1.4,"%s has a plausible size %s"%[info.name,box.size])
		print("GRASS_VARIANT %d %-12s strips=%s height=%.2f width=%.2f"%[variant,info.name,kept,box.size.y,maxf(box.size.x,box.size.z)])
	for lod in range(Library.LOD_COUNT):
		var template:=Library.template(lod)
		var arrays:=template.surface_get_arrays(0)
		check(PackedVector3Array(arrays[Mesh.ARRAY_VERTEX]).size()==Library.STRIPS[lod]*Library.vertices_per_strip(lod),"Template %d has one vertex per strip point"%lod)
		check(PackedInt32Array(arrays[Mesh.ARRAY_INDEX]).size()==Library.triangles(lod)*3,"Template %d draws %d triangles"%[lod,Library.triangles(lod)])
		check(template==Library.template(lod),"Templates are cached")
		print("GRASS_LOD %d triangles=%d vertices=%d"%[lod,Library.triangles(lod),Library.STRIPS[lod]*Library.vertices_per_strip(lod)])
	var atlas:=Library.atlas()
	var image:=atlas.get_image()
	check(image.get_format()==Image.FORMAT_RGBAF and image.get_width()==Library.ATLAS_WIDTH,"Atlas is a float texture")
	var first:=Library.first_vertices()
	check(first.size()==Library.VARIANTS.size()*Library.BLOCKS,"One first vertex per variant and block")
	# The atlas holds exactly what the standalone meshes hold.
	var v:=Library.VARIANTS.size()-1
	var mesh:=Library.variant_mesh(v,2).surface_get_arrays(0)
	var positions:PackedVector3Array=mesh[Mesh.ARRAY_VERTEX]
	var same:=true
	for i in range(positions.size()):
		var texel:=(first[v*Library.BLOCKS+1]+i)*Library.TEXELS
		var c:=image.get_pixel(texel%Library.ATLAS_WIDTH,texel/Library.ATLAS_WIDTH)
		if not Vector3(c.r,c.g,c.b).is_equal_approx(positions[i]): same=false; break
	check(same,"Atlas block matches the variant's level-2 mesh")
	check(atlas==Library.atlas(),"Atlas is cached")
	print("GRASS_ATLAS %dx%d built in %.1f ms"%[image.get_width(),image.get_height(),(Time.get_ticks_usec()-started)/1000.0])
	print("GRASS_LIBRARY_TEST: %d checks, %d failures"%[checks,failures])
	quit(failures)
