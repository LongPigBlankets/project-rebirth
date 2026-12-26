extends PanelContainer
## Dedicated building surface; never contains settler meters or the roster.
signal closed
signal priority_changed(id: int,value: int)
var content: VBoxContainer
var priority_button: Button
var building_id: int=-1
var priority: int=5
const PRIORITY_HINT:="1 comes first, 10 last. Who gets shared goods first, whose finished goods are fetched first, and whom the storekeepers serve first. It does not move your workers."
func _ready() -> void:
	name="BuildingInspector"
	anchor_bottom=1; offset_left=14; offset_top=76; offset_right=410; offset_bottom=-80
	var column:=VBoxContainer.new(); column.add_theme_constant_override("separation",12); add_child(column)
	var header:=HBoxContainer.new(); column.add_child(header)
	var title:=Label.new(); title.text="BUILDING OPERATIONS"; title.size_flags_horizontal=Control.SIZE_EXPAND_FILL; header.add_child(title)
	var close:=Button.new(); close.text="Close ×"; header.add_child(close); close.pressed.connect(func(): closed.emit())
	priority_button=Button.new(); priority_button.name="BuildingPriority"; column.add_child(priority_button)
	priority_button.tooltip_text=PRIORITY_HINT
	priority_button.pressed.connect(func():
		priority=priority%10+1; refresh_priority(); priority_changed.emit(building_id,priority))
	var scroll:=ScrollContainer.new(); scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL; scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED; column.add_child(scroll)
	content=VBoxContainer.new(); content.size_flags_horizontal=Control.SIZE_EXPAND_FILL; content.add_theme_constant_override("separation",10); scroll.add_child(content)
	hide()
func bind(building) -> void:
	building_id=building.id; priority=building.priority; refresh_priority()
func refresh_priority() -> void:
	priority_button.text=priority_text(priority)+"  ↻"
static func priority_text(value: int) -> String:
	return "Priority %d of 10 · %s"%[value,"First" if value==1 else "High" if value<4 else "Above normal" if value==4 else "Normal" if value==5 else "Below normal" if value==6 else "Low" if value<10 else "Last"]
