extends PanelContainer
var game
var text:Label
var rain:SpinBox
var tile_x:SpinBox
var tile_z:SpinBox
var timer:=0.0
var enable_button:Button
var grade:OptionButton
var orientation:OptionButton
var crest:SpinBox
var widths:LineEdit
var dam_id:SpinBox
var inlet:SpinBox
var outlet:SpinBox
var building_id:SpinBox
var source:OptionButton
var notice:Label
var cost:Label
func label(parent,value:String) -> Label:
	var l:=Label.new(); l.text=value; parent.add_child(l); return l
func spin(parent,min_v:float,max_v:float,value:float,step_v:float=1) -> SpinBox:
	var s:=SpinBox.new(); s.min_value=min_v;s.max_value=max_v;s.step=step_v;s.value=value;parent.add_child(s);return s
func select(parent,items:Array) -> OptionButton:
	var o:=OptionButton.new()
	for item in items:o.add_item(item)
	parent.add_child(o);return o
func tab(tabs,title:String) -> VBoxContainer:
	var scroll:=ScrollContainer.new();scroll.name=title;tabs.add_child(scroll)
	var col:=VBoxContainer.new(); col.size_flags_horizontal=Control.SIZE_EXPAND_FILL; col.add_theme_constant_override("separation",8); scroll.add_child(col);return col
func _ready() -> void:
	position=Vector2(350,100);custom_minimum_size=Vector2(430,650)
	var style:=StyleBoxFlat.new(); style.bg_color=Color("1c302bed");style.content_margin_left=14;style.content_margin_right=14;style.content_margin_top=14;style.content_margin_bottom=14;add_theme_stylebox_override("panel",style)
	var outer:=VBoxContainer.new();add_child(outer);label(outer,"RIVER · DAMS AND WATER")
	var tabs:=TabContainer.new();tabs.size_flags_vertical=Control.SIZE_EXPAND_FILL;outer.add_child(tabs)
	var col:=tab(tabs,"Water")
	button(col,"Focus river",func():game.camera_target=Vector3(50,0,100);game.distance=65)
	enable_button=button(col,"Enable on this older save",func():command("water_enable"))
	label(col,"Rain (mm/hour)");rain=spin(col,0,120,0,5)
	rain.value_changed.connect(func(v):command("water_rain",{"mm_hour":v}))
	label(col,"Cell X / Z · also used as dam start")
	var row:=HBoxContainer.new();col.add_child(row);tile_x=spin(row,16,35,23);tile_z=spin(row,0,99,30)
	button(col,"Lower bank 0.5 m",func():edit(-.5));button(col,"Raise bank 0.5 m",func():edit(.5))
	text=label(col,"")
	col=tab(tabs,"Dams")
	label(col,"Span from the selected water cell to the far bank.\nCrest height is measured from the lowest bed.")
	grade=select(col,["G1 · timber · 1–2 m","G2 · brick/metal · 1–5 m","G3 · concrete/metal · 1–10 m"])
	orientation=select(col,["Across X · blocks north/south flow","Across Z · blocks east/west flow"])
	label(col,"Crest height (m)");crest=spin(col,1,2,2)
	grade.item_selected.connect(func(i):crest.max_value=[2,5,10][i])
	label(col,"Segment widths (m) · comma separated 1 or 2")
	widths=LineEdit.new();widths.text="2,2,2,2";col.add_child(widths)
	cost=label(col,"")
	button(col,"Build dam · consume displayed materials",build_dam)
	label(col,"Existing dam ID");dam_id=spin(col,1,99999,1)
	button(col,"Upgrade grade · retain crest",func():dam_action("upgrade"))
	button(col,"Set selected crest height",func():dam_action("height"))
	button(col,"Repair dam",func():dam_action("repair"))
	button(col,"Remove dam · release retained water",func():dam_action("remove"))
	col=tab(tabs,"Machinery")
	label(col,"Building ID · select a pump or turbine first")
	building_id=spin(col,0,99999,0)
	button(col,"Use selected building",func():building_id.value=game.selected_id)
	source=select(col,["Automatic source","River water","Groundwater"])
	button(col,"Set pump source",func():command("water_pump_source",{"building":int(building_id.value),"source":["auto","river","groundwater"][source.selected]}))
	label(col,"Turbine input / output · 0.5 m steps")
	row=HBoxContainer.new();col.add_child(row);inlet=spin(row,1,10,1.5,.5);outlet=spin(row,1,10,1,.5)
	button(col,"Load committed turbine heights",load_heights)
	button(col,"Save heights · output must be lower",func():command("hydro_heights",{"building":int(building_id.value),"input":inlet.value,"output":outlet.value}))
	button(col,"Upgrade G2 → G3 · 20 Steel, 10 Parts",func():command("hydro_upgrade",{"building":int(building_id.value)}))
	label(col,"G2/G3 mount against a dam's downstream face.\nTheir west inlet must meet the outlet directly.\nLonger supply routes will use future pipe modules.")
	notice=label(outer,"");notice.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	button(outer,"Close",hide)
func button(parent,value:String,action:Callable) -> Button:
	var b:=Button.new();b.text=value;b.pressed.connect(action);parent.add_child(b);return b
func command(kind:String,args:Dictionary={}) -> void:
	var result:Dictionary=game._command(kind,args)
	notice.text=("Saved." if result.message.is_empty() else result.message) if result.ok else ("Cannot apply these settings." if result.message.is_empty() else result.message)
	if result.ok:game.view.refresh_buildings()
func segments() -> Array:
	var result:Array=[]
	for part in widths.text.split(","):
		if not part.strip_edges().is_valid_int():return []
		var width:=int(part.strip_edges())
		if width!=1 and width!=2:return []
		result.append(width)
	return result
func build_dam() -> void:
	command("water_dam_place",{"tile":Vector2i(int(tile_x.value),int(tile_z.value)),"grade":grade.selected+1,"height":int(crest.value),"east":orientation.selected==1,"widths":segments()})
func dam_action(action:String) -> void:
	command("water_dam_change",{"dam":int(dam_id.value),"action":action,"height":int(crest.value)})
func edit(delta:float) -> void:command("water_earthwork",{"tile":Vector2i(int(tile_x.value),int(tile_z.value)),"delta":delta})
func load_heights() -> void:
	var b=game.state.get_building(int(building_id.value))
	if b!=null and not b.hydro_connections.is_empty():inlet.value=b.hydro_connections.input;outlet.value=b.hydro_connections.output
func _process(delta:float) -> void:
	if not visible:return
	timer+=delta
	if timer<.3:return
	timer=0
	cost.text="Cost: "+str(preload("res://scripts/water/river_dams.gd").quote(grade.selected+1,segments(),int(crest.value)))
	var record:Dictionary=game.state.water_frame
	enable_button.disabled=not record.is_empty();enable_button.text="Dynamic river enabled" if not record.is_empty() else "Enable on this older save"
	if record.is_empty():text.text="Legacy fixed river; use Enable above.";return
	rain.set_value_no_signal(record.rain_mps*3600000)
	text.text="Water: %.2f m³ · simulated %.1f s\nWater balance: %.8f m³\nSediment balance: %.8f kg\nPollution balance: %.8f kg\nWhite froth = machinery and current mixing.\nStrong brown = pollution, not natural sediment.\nDams: %s"%[record.volume,record.elapsed,record.balance,record.sediment_balance,record.get("pollution_balance",0),str(record.get("dams",[]).map(func(d):return "#%d G%d / %dm"%[d.id,d.grade,d.height]))]
