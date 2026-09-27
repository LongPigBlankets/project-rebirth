extends SceneTree
func silhouette(path:String) -> Image:
    var mask:=Image.load_from_file(path)
    if mask==null: return null
    var used:=Rect2i()
    var first:=true
    for y in range(mask.get_height()):
        for x in range(mask.get_width()):
            if mask.get_pixel(x,y).r<.5: continue
            used=Rect2i(x,y,1,1) if first else used.expand(Vector2i(x,y)); first=false
    if first or used.size.x<8 or used.size.y<8: return null
    var cropped:=mask.get_region(used.grow(1).intersection(Rect2i(Vector2i.ZERO,mask.get_size())))
    cropped.resize(64,64,Image.INTERPOLATE_BILINEAR)
    return cropped
func xor_share(a:Image,b:Image) -> float:
    var different:=0; var either:=0
    for y in range(64):
        for x in range(64):
            var in_a:=a.get_pixel(x,y).r>=.5; var in_b:=b.get_pixel(x,y).r>=.5
            if in_a or in_b: either+=1
            if in_a!=in_b: different+=1
    return float(different)/maxf(1,either)
func _init() -> void:
    var args:=OS.get_cmdline_user_args()
    var a:=silhouette(args[0]); var b:=silhouette(args[1])
    if a==null or b==null: quit(2); return
    var share:=xor_share(a,b)
    var tokens=JSON.parse_string(FileAccess.get_file_as_string(args[2]))
    var threshold:float=tokens.legibility.silhouette_xor_min_adjacent_rungs
    var result={"scope":"G1 to G2 only, using unchanged ladder_test.gd image functions", "silhouette_xor_share":share, "threshold":threshold, "passed":share>=threshold}
    var f=FileAccess.open(args[3],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  "));f.close()
    print(JSON.stringify(result));quit(0 if result.passed else 1)
