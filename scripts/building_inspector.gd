extends PanelContainer
## Dedicated building surface; never contains settler meters or the roster.
signal closed
signal priority_changed(id: int,value: int)
var content: VBoxContainer
var priority_button: Button
var building_id: int=-1
var priority: int=3
func _ready() -> void:
	name="BuildingInspector"
	anchor_bottom=1; offset_left=18; offset_top=96; offset_right=410; offset_bottom=-172
	var column:=VBoxContainer.new(); column.add_theme_constant_override("separation",12); add_child(column)
	var header:=HBoxContainer.new(); column.add_child(header)
	var title:=Label.new(); title.text="BUILDING OPERATIONS"; title.size_flags_horizontal=Control.SIZE_EXPAND_FILL; header.add_child(title)
	var close:=Button.new(); close.text="Close ×"; header.add_child(close); close.pressed.connect(func(): closed.emit())
	priority_button=Button.new(); priority_button.name="BuildingPriority"; column.add_child(priority_button)
	priority_button.tooltip_text="1 highest · 5 lowest. Controls shared-input production order and idle cooking choices. Does not reassign your workers."
	priority_button.pressed.connect(func():
		priority=priority%5+1; refresh_priority(); priority_changed.emit(building_id,priority))
	var scroll:=ScrollContainer.new(); scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL; scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED; column.add_child(scroll)
	content=VBoxContainer.new(); content.size_flags_horizontal=Control.SIZE_EXPAND_FILL; content.add_theme_constant_override("separation",10); scroll.add_child(content)
	hide()
func bind(building) -> void:
	building_id=building.id; priority=building.priority; refresh_priority()
func refresh_priority() -> void:
	priority_button.text="Priority  %d / 5  · %s  ↻"%[priority,["Highest","High","Normal","Low","Lowest"][priority-1]]
