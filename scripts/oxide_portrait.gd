extends Control
## A settler's portrait, drawn like the cube people in the world: slab cap, cube head, square
## shoulders, no face, in the colours that settler wears.
const SKIN:=Color("eeccac")
var settler:=-1
var dim:=false
## "" for a plain edge, "chosen" for mint, "preview" for dashed mint.
var frame:=""
static func make(parent: Node,id: int,side: float,hover: String="") -> Control:
	var made:=new()
	made.settler=id
	made.custom_minimum_size=Vector2(side,side)
	made.tooltip_text=hover
	made.mouse_filter=Control.MOUSE_FILTER_PASS
	made.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	made.size_flags_horizontal=Control.SIZE_SHRINK_CENTER
	if parent!=null: parent.add_child(made)
	return made
func _part(points: Array,color: Color) -> void:
	var shape:=PackedVector2Array()
	for p in points: shape.append(Vector2(p[0],p[1])*size/100.0)
	draw_colored_polygon(shape,color)
	var rim:=shape.duplicate(); rim.append(shape[0])
	draw_polyline(rim,color,0.8,true)
func _draw() -> void:
	var worn: Color=Definitions.SETTLER_COLORS[posmod(settler-1,Definitions.SETTLER_COLORS.size())]
	var shirt:=worn.lightened(0.16); shirt.s=minf(1.0,shirt.s*1.25)
	var cap:=worn.darkened(0.42)
	draw_rect(Rect2(Vector2.ZERO,size),Color("d3cec2"))
	_part([[14,72],[56,78],[56,100],[14,100]],shirt)
	_part([[56,78],[88,70],[88,100],[56,100]],shirt.darkened(0.18))
	_part([[14,72],[46,65],[88,70],[56,78]],shirt.lightened(0.14))
	_part([[24,34],[58,38],[58,76],[24,71]],SKIN)
	_part([[58,38],[78,32],[78,69],[58,76]],SKIN.darkened(0.14))
	_part([[21,20],[59,24],[59,40],[21,35]],cap)
	_part([[59,24],[81,18],[81,33],[59,40]],cap.darkened(0.2))
	_part([[21,20],[44,14],[81,18],[59,24]],cap.lightened(0.22))
	if dim: draw_rect(Rect2(Vector2.ZERO,size),Color(0.2,0.1,0.09,0.55))
	match frame:
		"chosen": draw_rect(Rect2(Vector2.ONE,size-Vector2.ONE*2),Color("a9cdb8"),false,3.0)
		"preview":
			var corners:=[Vector2.ONE,Vector2(size.x-1,1),size-Vector2.ONE,Vector2(1,size.y-1),Vector2.ONE]
			for i in 4: draw_dashed_line(corners[i],corners[i+1],Color("a9cdb8"),2.5,6.0)
		_: draw_rect(Rect2(Vector2.ZERO,size),Color(0,0,0,0.35),false,1.0)
