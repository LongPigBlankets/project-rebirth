extends RefCounted
## Cached vector silhouettes: no scene instances, viewports or per-frame rendering.
static var cache: Dictionary={}
## Goods are shown as 60x60 icons, with their name only on hover (owner, 10 December 2026), and never
## smaller than 60 screen pixels at any resolution (11 December). The layout is 1920 × 1080, stretched to
## the window, so on a smaller window the slot grows to make up: use size(), not DISPLAY, for a slot.
const DISPLAY:=60
## An icon installed as assets/goods/<good>.png replaces the silhouette. Icons and silhouettes are made
## once at three times 60 px, so they stay sharp in the goods graph's 1.5x cards on a 2x display.
const INSTALLED:="res://assets/goods/%s.png"
# Borrow existing silhouettes until these six production goods have dedicated art.
const TEMPORARY_ART:={"vanadium_ore":"tantalum_ore","magnesium_ore":"gypsum","brine":"water",
	"e_waste":"scrap","alumina":"industrial_salt","vanadium":"aluminium"}
const INSTALLED_SIZE:=DISPLAY*3
const Slot:="res://scripts/good_icon_rect.gd"
static func root_window() -> Window:
	var tree:=Engine.get_main_loop() as SceneTree
	return tree.root if tree!=null else null
## Screen pixels per layout pixel (1 at 1080p, 0.67 at 720p, 1.875 on a 3600-wide 2x display).
static func screen_scale() -> float:
	var root:=root_window()
	if root==null: return 1.0
	var scale: float=root.get_stretch_transform().get_scale().x
	return scale if scale>0.0 else 1.0
## A slot's side in layout pixels: 60 (times `factor`), grown so it covers at least 60 screen pixels.
static func size(factor: float=1.0) -> int:
	return ceili(maxf(DISPLAY,DISPLAY/screen_scale())*factor)
## A good's icon in a slot that keeps itself at size(factor) as the window changes.
static func picture(good: String,factor: float=1.0) -> TextureRect:
	var rect: TextureRect=load(Slot).new()
	rect.name="Icon"
	rect.factor=factor
	rect.texture=icon(good)
	rect.fit()
	return rect
## A good's name, for hover text only.
static func name_of(good: String) -> String:
	return str(Definitions.GOODS.get(good,{}).get("name",good.capitalize()))
## One good as shown everywhere: its quantity, if any, before a 60 px icon, with the name (and any
## detail) only on hover. With `named`, the name sits small under the icon; only for hover panels,
## which cannot themselves be hovered.
static func term(good: String,quantity: String="",detail: String="",named: bool=false,factor: float=1.0) -> Control:
	var box:=HBoxContainer.new()
	box.name="Good_"+good
	box.add_theme_constant_override("separation",3)
	box.mouse_filter=Control.MOUSE_FILTER_STOP
	box.tooltip_text=name_of(good)+("\n"+detail if not detail.is_empty() else "")
	if not quantity.is_empty():
		var qty:=Label.new(); qty.name="Quantity"; qty.text=quantity
		qty.add_theme_font_size_override("font_size",18)
		qty.mouse_filter=Control.MOUSE_FILTER_IGNORE
		box.add_child(qty)
	var slot:=picture(good,factor)
	if not named:
		box.add_child(slot)
		return box
	var column:=VBoxContainer.new(); column.add_theme_constant_override("separation",0)
	column.mouse_filter=Control.MOUSE_FILTER_IGNORE
	column.add_child(slot)
	var label:=Label.new(); label.name="Name"; label.text=name_of(good)
	label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size",11)
	label.add_theme_color_override("font_color",Color("b6ad95"))
	column.add_child(label)
	box.add_child(column)
	return box
static func symbol(text: String) -> Label:
	var label:=Label.new(); label.text=text
	label.add_theme_font_size_override("font_size",20)
	label.mouse_filter=Control.MOUSE_FILTER_IGNORE
	return label
## Goods with quantities as "10 [icon] + 2 [icon]". `amounts` is {good: amount}; `wrap` lets a long
## sum run onto further lines in a narrow card.
static func sum(amounts: Dictionary,wrap: bool=false,named: bool=false) -> Container:
	var row: Container=HFlowContainer.new() if wrap else HBoxContainer.new()
	row.name="Goods"
	row.add_theme_constant_override("separation",8)
	if row is HFlowContainer: row.add_theme_constant_override("v_separation",4)
	for good in amounts:
		if row.get_child_count()>0: row.add_child(symbol("+"))
		var value: float=float(amounts[good])
		row.add_child(term(str(good),str(int(value)) if is_equal_approx(value,roundf(value)) else str(snappedf(value,0.01)),"",named))
	if amounts.is_empty(): row.add_child(symbol("∅"))
	return row
## A hover panel: the text, then lines of goods as icons ([heading, {good: amount}] each).
static func tooltip(text: String,lines: Array) -> Control:
	var column:=VBoxContainer.new()
	column.add_theme_constant_override("separation",6)
	var label:=Label.new(); label.text=text
	column.add_child(label)
	for line in lines:
		var row:=HBoxContainer.new(); row.add_theme_constant_override("separation",10)
		var heading:=Label.new(); heading.text=str(line[0])
		heading.size_flags_vertical=Control.SIZE_SHRINK_BEGIN
		heading.custom_minimum_size.y=size()
		heading.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
		row.add_child(heading)
		row.add_child(sum(line[1],false,true))
		column.add_child(row)
	return column
# Two 60 px illustrations share ten pixels. Keep the material in front.
static func process_picture(good:String,grade:int) -> Control:
	var cast:=good.begins_with("hot_cast_")
	if good=="heat":
		return picture("process/heat_g%d"%clampi(grade,1,4))
	if good=="molten_glass" or not (cast or good.begins_with("molten_")): return picture(good)
	var metal:=good.trim_prefix("hot_cast_").trim_prefix("molten_")
	if metal=="hematite": metal="iron"
	var phases:Dictionary=preload("res://scripts/data/catalog.gd").document("production").rules.phases
	var heat:=int(phases.get(good,{}).get(str(grade),3))
	var markers:=["cast_red","cast_orange","cast_gold","cast_white"] if cast else ["molten_hematite","molten_orange","molten_steel","molten_white"]
	var pair:=HBoxContainer.new()
	pair.name="MetalState"
	pair.mouse_filter=Control.MOUSE_FILTER_IGNORE
	pair.add_theme_constant_override("separation",-roundi(size()/6.0))
	pair.add_child(picture("process/"+markers[heat-1]))
	pair.add_child(picture(metal))
	return pair

static func installed(good: String) -> Texture2D:
	if good=="heat": good="process/heat_g1"
	if good!="molten_glass" and good not in ["hot_cast_steel","molten_steel","molten_hematite"] and (good.begins_with("molten_") or good.begins_with("hot_cast_")):
		good=good.trim_prefix("hot_cast_").trim_prefix("molten_")
	var path: String=INSTALLED%good
	if not ResourceLoader.exists(path) and good in TEMPORARY_ART:
		path=INSTALLED%TEMPORARY_ART[good]
	if not ResourceLoader.exists(path): return null
	var texture:=load(path) as Texture2D
	if texture==null: return null
	var image:=texture.get_image()
	if image==null or image.is_empty(): return texture # headless runs have no pixels to scale
	if image.is_compressed(): image.decompress()
	image.resize(INSTALLED_SIZE,INSTALLED_SIZE,Image.INTERPOLATE_LANCZOS)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)
static func icon(good: String) -> Texture2D:
	if cache.has(good): return cache[good]
	var drawn:=installed(good)
	if drawn!=null:
		cache[good]=drawn
		return drawn
	var shape: String='<path fill="#a4aca5" d="M5 14L17 7L29 13V25L16 30L5 24Z"/><path fill="#747f78" d="M16 20L29 13V25L16 30Z"/>'
	var colors: Dictionary={"concrete_block":"#96958a","medicine":"#d8e4d1","hematite":"#9b5141","coal":"#4d514f","clay":"#bf9869","scrap":"#ad7861","iron":"#a6b1b4","steel":"#99afc4","charcoal":"#353d38","molten_steel":"#ffaf68","hot_cast_steel":"#cf7756","waste_metal":"#70685f","glass":"#a7d4ce","broken_glass":"#87bfcc","brick":"#b27155","moving_parts":"#879eaa","dirt":"#846749","molten_hematite":"#f3a459","diesel":"#be914e","hides":"#ae9476","engine":"#949fab","motorised_cart":"#a69a6f"}
	if colors.has(good):
		shape='<path fill="%s" d="M3 21L8 10L15 7L20 15L28 13L31 25L20 29L13 24L5 28Z"/><path fill="#242c30" opacity=".35" d="M15 7L20 15L15 23L8 10ZM20 29L24 20L31 25Z"/>'%colors[good]
	if good=="mechanical_power":
		shape='<path fill="#c5a367" d="M13 2H21L22 7L26 5L31 11L27 15L32 17L30 25L24 24L22 30H14L12 25L7 28L2 21L6 17L2 13L6 6L11 8Z"/><circle cx="17" cy="17" r="7" fill="#27382f"/><circle cx="17" cy="17" r="3" fill="#dac18e"/>'
	elif good=="electricity":
		shape='<path fill="#f1d966" d="M19 2L5 20H15L12 33L30 13H20L25 2Z"/>'
	elif good=="heat":
		shape='<path fill="#f6a04c" d="M17 2C24 12 12 12 24 17C32 24 24 32 16 32C5 31 2 21 10 12C9 22 19 15 17 2Z"/><path fill="#ffe3a0" d="M17 17C25 25 19 30 15 28C10 27 12 22 17 17Z"/>'
	elif good=="carbon":
		shape='<path fill="#91a29b" d="M16 3L29 10V24L16 31L3 24V10Z"/><path fill="#28342f" d="M23 10H12L8 16V23L13 27H23V22H15L13 20V17L15 15H23Z"/>'
	elif good=="wood":
		shape='<path stroke="#775033" stroke-width="7" stroke-linecap="round" d="M7 10L24 6M7 20L25 16M10 28L28 24"/><path stroke="#c09b68" stroke-width="5" stroke-linecap="round" d="M7 10h.1M7 20h.1M10 28h.1"/>'
	elif good=="steam":
		shape='<path fill="none" stroke="#dce9ec" stroke-width="3" stroke-linecap="round" d="M8 29C2 22 15 18 9 11M17 29C10 19 25 15 18 4M26 29C20 23 32 17 27 10"/>'
	elif good in ["water","hot_water"]:
		shape='<path fill="#8c6040" d="M6 9H27L25 29H8Z"/><ellipse fill="#54c6d3" cx="16.5" cy="9" rx="10.5" ry="5"/><path stroke="#bd9568" fill="none" stroke-width="2" d="M6 17H26M8 24H25"/>'
	elif good in ["bottles","bottled_water"]:
		shape='<path fill="%s" stroke="#b9dcd1" stroke-width="2" d="M13 3H20V10L24 15V28H9V15L13 10Z"/>'%('#47b9ce' if good=="bottled_water" else '#6c958b')
	elif good in ["tool","broken_tools"]:
		shape='<path stroke="#b1946a" stroke-width="5" d="M9 28L23 8"/><path stroke="%s" stroke-width="7" d="M15 6L29 16"/>'%('#bcc6c9' if good=="tool" else '#a36f51')
	elif good in ["iron","steel","brick","scrap","glass","waste_metal"]:
		shape='<path fill="%s" d="M3 17L12 11L29 13L31 23L20 29L3 26Z"/><path fill="#203035" opacity=".3" d="M3 17L20 20L31 13V23L20 29L3 26Z"/>'%colors[good]
	elif good=="copper_plates":
		shape='<path fill="#875234" d="M3 23L15 17L31 21V24L18 31L3 27Z"/><path fill="#b87b51" d="M3 17L15 11L31 15V18L18 25L3 21Z"/><path fill="#d09b72" d="M3 11L15 5L31 9V12L18 19L3 15Z"/>'
	elif good=="armour":
		shape='<path fill="#9caaa6" d="M8 5L13 3H20L25 5L30 12L25 17L23 29H9L7 17L2 12Z"/><path stroke="#546864" stroke-width="2" d="M16 8V27M9 18H23"/>'
	elif good=="ranged_weapons":
		shape='<path stroke="#425b70" stroke-width="3" d="M12 19L30 5M8 15L17 8M14 12L17 16"/><path fill="#ad5524" d="M2 26L13 18L23 11L24 15L15 22L7 32Z"/>'
	elif good in ["melee_weapons","broken_weapons"]:
		shape='<path stroke="#876347" stroke-width="5" d="M6 28L27 6M6 6L27 28"/><path stroke="%s" stroke-width="7" d="M13 21L27 6M13 13L27 28"/>'%("#a7b8c7" if good=="melee_weapons" else "#98684b")
	elif good=="engine":
		shape='<path fill="#929da5" d="M7 10H24V14H30V27H5V15H7Z"/><path stroke="#3d5056" stroke-width="3" d="M10 18H24M10 23H24"/><path fill="#bec9c7" d="M9 6H14V11H9ZM18 6H23V11H18Z"/>'
	elif good=="motorised_cart":
		shape='<path fill="#ad9670" d="M5 9H24V22H5Z"/><path stroke="#afb8ac" stroke-width="3" fill="none" d="M24 22H29V13"/><circle fill="#4b5351" cx="9" cy="25" r="5"/><circle fill="#4b5351" cx="25" cy="25" r="5"/>'
	elif good=="diesel":
		shape='<path fill="#b89750" d="M7 8H24V28H7Z"/><path stroke="#e1c47f" fill="none" stroke-width="3" d="M10 8V4H20V8M11 14L20 24M20 14L11 24"/>'
	elif good in ["berries","mushrooms","fish","meat","cooked_mushrooms","cooked_fish","cooked_meat"]:
		var color: String="#9d5946" if good.begins_with("cooked_") else ("#ceba98" if good=="mushrooms" else "#c95659")
		shape=''
		for p in [Vector2(8,24),Vector2(17,24),Vector2(26,24),Vector2(12,15),Vector2(22,15)]:
			shape+='<circle cx="%d" cy="%d" r="5" fill="%s"/><circle cx="%d" cy="%d" r="1.4" fill="#efdfc4" opacity=".5"/>'%[p.x,p.y,color,p.x-1,p.y-2]
	var image:=Image.new()
	image.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 34 34">'+shape+'</svg>',INSTALLED_SIZE/32.0)
	var texture:=ImageTexture.create_from_image(image)
	cache[good]=texture
	return texture
