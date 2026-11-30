extends SceneTree
## Run with a rendering backend: verifies packed terrain data survives GPU upload.
const Terrain=preload("res://scripts/terrain_layer.gd")
func _init()->void: run.call_deferred()
func run()->void:
 var terrain:=Terrain.new()
 var packed:=terrain._surface_maps()
 var failures:=0
 var names:=["grass_surface","soil_surface","rock_surface","dirt_surface"]
 for i in names.size():
  var expected:Image=Terrain.BAKED[names[i]].get_image()
  if expected.is_compressed(): expected.decompress()
  expected.convert(Image.FORMAT_RGBA8)
  expected.clear_mipmaps()
  var actual:=packed.get_layer_data(i)
  if actual==null:
   push_error("Missing surface layer: "+names[i]);failures+=1;continue
  if not actual.has_mipmaps():
   push_error("Missing surface mipmaps: "+names[i]);failures+=1
  actual.clear_mipmaps()
  if actual.get_data()!=expected.get_data():
   push_error("Surface data changed: "+names[i]);failures+=1
 terrain.free()
 print("TERRAIN_SURFACE_ARRAY: 4 layers checked, failures=",failures)
 quit(0 if failures==0 else 1)
