extends RefCounted
## Cached vector silhouettes: no scene instances, viewports or per-frame rendering.
static var cache: Dictionary={}
static func icon(good: String) -> Texture2D:
	if cache.has(good): return cache[good]
	var shape: String='<path fill="#a4aca5" d="M5 14L17 7L29 13V25L16 30L5 24Z"/><path fill="#747f78" d="M16 20L29 13V25L16 30Z"/>'
	var colors: Dictionary={"concrete":"#96958a","medicine":"#d8e4d1","hematite":"#9b5141","coal":"#4d514f","clay":"#bf9869","scrap":"#ad7861","iron":"#a6b1b4","steel":"#99afc4","iron_parts":"#a6b1b4","steel_parts":"#99afc4","charcoal":"#353d38","molten_steel":"#ffaf68","hot_cast_steel":"#cf7756","waste_metal":"#70685f","glass":"#a7d4ce","broken_glass":"#87bfcc","brick":"#b27155","parts":"#879eaa","dirt":"#846749","molten_hematite":"#f3a459","fuels":"#be914e","hides":"#ae9476","car_engine":"#949fab","engine_knowledge":"#b7b994","motorised_cart":"#a69a6f"}
	if colors.has(good):
		shape='<path fill="%s" d="M3 21L8 10L15 7L20 15L28 13L31 25L20 29L13 24L5 28Z"/><path fill="#242c30" opacity=".35" d="M15 7L20 15L15 23L8 10ZM20 29L24 20L31 25Z"/>'%colors[good]
	if good=="mechanical_power":
		shape='<path fill="#c5a367" d="M13 2H21L22 7L26 5L31 11L27 15L32 17L30 25L24 24L22 30H14L12 25L7 28L2 21L6 17L2 13L6 6L11 8Z"/><circle cx="17" cy="17" r="7" fill="#27382f"/><circle cx="17" cy="17" r="3" fill="#dac18e"/>'
	elif good=="electricity":
		shape='<path fill="#f1d966" d="M19 2L5 20H15L12 33L30 13H20L25 2Z"/>'
	elif Definitions.Heat.is_heat(good):
		shape='<path fill="#f6a04c" d="M17 2C24 12 12 12 24 17C32 24 24 32 16 32C5 31 2 21 10 12C9 22 19 15 17 2Z"/><path fill="#ffe3a0" d="M17 17C25 25 19 30 15 28C10 27 12 22 17 17Z"/>'
		shape=shape.replace("#f6a04c",str(Definitions.GOODS[good].indicator_color))
		var digits: Array=["M24 5L26 3V12M23 12H29", "M23 5Q26 1 29 5L23 12H29", "M23 3H29L26 7Q31 7 28 12H23", "M27 3L23 9H30M28 3V13"]
		shape+='<path fill="none" stroke="#ffffff" stroke-width="1.5" stroke-linejoin="round" d="%s"/>'%digits[Definitions.Heat.GOODS.find(good)]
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
	elif good in ["basic_tools","broken_tools"]:
		shape='<path stroke="#b1946a" stroke-width="5" d="M9 28L23 8"/><path stroke="%s" stroke-width="7" d="M15 6L29 16"/>'%('#bcc6c9' if good=="basic_tools" else '#a36f51')
	elif good in ["iron","steel","iron_parts","steel_parts","brick","scrap","glass","waste_metal"]:
		shape='<path fill="%s" d="M3 17L12 11L29 13L31 23L20 29L3 26Z"/><path fill="#203035" opacity=".3" d="M3 17L20 20L31 13V23L20 29L3 26Z"/>'%colors[good]
	elif good=="copper_plates":
		shape='<path fill="#875234" d="M3 23L15 17L31 21V24L18 31L3 27Z"/><path fill="#b87b51" d="M3 17L15 11L31 15V18L18 25L3 21Z"/><path fill="#d09b72" d="M3 11L15 5L31 9V12L18 19L3 15Z"/>'
	elif good=="armour":
		shape='<path fill="#9caaa6" d="M8 5L13 3H20L25 5L30 12L25 17L23 29H9L7 17L2 12Z"/><path stroke="#546864" stroke-width="2" d="M16 8V27M9 18H23"/>'
	elif good=="ranged_weapons":
		shape='<path stroke="#998366" stroke-width="4" fill="none" d="M8 3Q31 16 8 29"/><path stroke="#d0c5ab" stroke-width="1" d="M8 3V29"/><path stroke="#b2c1b9" stroke-width="3" d="M3 16H29"/>'
	elif good in ["blunt_weapons","weapons","broken_weapons"]:
		shape='<path stroke="#876347" stroke-width="5" d="M6 28L27 6M6 6L27 28"/><path stroke="%s" stroke-width="7" d="M13 21L27 6M13 13L27 28"/>'%("#a7b8c7" if good=="weapons" else "#98684b")
	elif good=="car_engine":
		shape='<path fill="#929da5" d="M7 10H24V14H30V27H5V15H7Z"/><path stroke="#3d5056" stroke-width="3" d="M10 18H24M10 23H24"/><path fill="#bec9c7" d="M9 6H14V11H9ZM18 6H23V11H18Z"/>'
	elif good=="motorised_cart":
		shape='<path fill="#ad9670" d="M5 9H24V22H5Z"/><path stroke="#afb8ac" stroke-width="3" fill="none" d="M24 22H29V13"/><circle fill="#4b5351" cx="9" cy="25" r="5"/><circle fill="#4b5351" cx="25" cy="25" r="5"/>'
	elif good=="fuels":
		shape='<path fill="#b89750" d="M7 8H24V28H7Z"/><path stroke="#e1c47f" fill="none" stroke-width="3" d="M10 8V4H20V8M11 14L20 24M20 14L11 24"/>'
	elif good in ["berries","mushrooms","fish","wild_game","cooked_mushrooms","cooked_fish","cooked_meat"]:
		var color: String="#9d5946" if good.begins_with("cooked_") else ("#ceba98" if good=="mushrooms" else "#c95659")
		shape=''
		for p in [Vector2(8,24),Vector2(17,24),Vector2(26,24),Vector2(12,15),Vector2(22,15)]:
			shape+='<circle cx="%d" cy="%d" r="5" fill="%s"/><circle cx="%d" cy="%d" r="1.4" fill="#efdfc4" opacity=".5"/>'%[p.x,p.y,color,p.x-1,p.y-2]
	var image:=Image.new()
	image.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 34 34">'+shape+'</svg>')
	var texture:=ImageTexture.create_from_image(image)
	cache[good]=texture
	return texture
