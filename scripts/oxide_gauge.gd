extends Control
## The small drawn instruments on the plates: skill pips, supply bars, the ten priority steps and the
## on/off switch. `kind` says which; steps and the switch can be clicked.
signal picked(value: int)
const MINT:=Color("a9cdb8")
const AMBER:=Color("f0ad4e")
const CHALK:=Color("f1ebe0")
const DARK:=Color("231a18")
const STEPS:=10
const EDGE:=Color("63514b")
var kind:="bar"
var value:=0.0:
	set(v):
		if not is_equal_approx(v,value): value=v; queue_redraw()
var low:=false:
	set(v):
		if v!=low: low=v; queue_redraw()
var faded:=false
static func make(parent: Node,which: String,amount: float,area: Vector2,hover: String="") -> Control:
	var made:=new()
	made.kind=which
	made.value=amount
	made.custom_minimum_size=area
	made.tooltip_text=hover
	made.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	made.mouse_filter=Control.MOUSE_FILTER_STOP if which in ["steps","switch"] else Control.MOUSE_FILTER_PASS
	if which in ["steps","switch"]: made.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
	if parent!=null: parent.add_child(made)
	return made
func _gui_input(event: InputEvent) -> void:
	if not event is InputEventMouseButton or not event.pressed or event.button_index!=MOUSE_BUTTON_LEFT: return
	if kind=="steps": picked.emit(clampi(int(event.position.x/size.x*STEPS)+1,1,STEPS))
	elif kind=="switch": picked.emit(0 if value>0 else 1)
	else: return
	accept_event()
func _draw() -> void:
	match kind:
		"pips":
			var step:=size.x/5.0
			var r:=minf(step*0.34,size.y*0.42)
			for i in 5:
				var at:=Vector2(step*(i+0.5),size.y*0.5)
				var line:=CHALK if not faded else Color(CHALK,0.45)
				if i<int(value): draw_circle(at,r,MINT if not faded else Color(MINT,0.5),true,-1.0,true)
				else: draw_arc(at,r-0.6,0,TAU,20,line,1.4,true)
		"bar":
			draw_rect(Rect2(Vector2.ZERO,size),DARK)
			draw_rect(Rect2(Vector2.ZERO,Vector2(maxf(size.x*clampf(value,0,1),3.0 if value>0 or low else 0.0),size.y)),AMBER if low else MINT)
			draw_rect(Rect2(Vector2.ZERO,size),EDGE,false,1.0)
		"steps":
			var wide:=(size.x-(STEPS-1)*3.0)/STEPS
			for i in STEPS:
				var box:=Rect2(i*(wide+3.0),0,wide,size.y)
				var on:=i+1==int(value)
				draw_rect(box,MINT if on else DARK)
				draw_rect(box,Color("dcefe3") if on else EDGE,false,1.0)
				var font:=get_theme_default_font(); var number:=str(i+1); var high:=15 if on else 12
				var span:=font.get_string_size(number,HORIZONTAL_ALIGNMENT_LEFT,-1,high).x
				draw_string(font,Vector2(box.position.x+(wide-span)*.5,size.y*.5+high*.36),number,HORIZONTAL_ALIGNMENT_LEFT,-1,high,DARK if on else Color(CHALK,.55))
		"switch":
			var r:=size.y*0.5
			var on:=value>0
			var track:=Color("4f9d7c") if on else Color("3a302d")
			draw_circle(Vector2(r,r),r,track,true,-1.0,true)
			draw_circle(Vector2(size.x-r,r),r,track,true,-1.0,true)
			draw_rect(Rect2(r,0,size.x-2*r,size.y),track)
			draw_circle(Vector2(size.x-r if on else r,r),r-2.5,CHALK if on else Color("a3938c"),true,-1.0,true)
