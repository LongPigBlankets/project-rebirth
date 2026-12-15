extends Button
## One ⓘ per panel that holds its explanations and how-tos, shown on hover instead of as paragraphs
## (owner, 11 December 2026: less text, less tutorial, more icons).
var notes: PackedStringArray=[]
func _init() -> void:
	name="Hints"
	text="ⓘ"
	flat=true
	focus_mode=Control.FOCUS_NONE
	size_flags_horizontal=Control.SIZE_SHRINK_BEGIN
	add_theme_font_size_override("font_size",20)
	add_theme_color_override("font_color",Color("9eafa6"))
	mouse_default_cursor_shape=Control.CURSOR_HELP
func add_note(note: String) -> void:
	if note.strip_edges().is_empty() or note in notes: return
	notes.append(note)
	tooltip_text="\n\n".join(notes)
func _make_custom_tooltip(for_text: String) -> Object:
	var label:=Label.new()
	label.text=for_text
	label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	label.custom_minimum_size.x=420
	return label
