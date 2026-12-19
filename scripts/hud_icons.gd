extends RefCounted
## Small vector icons for the HUD's buttons (people, needs, power, region, loyalty, tools). Drawn once at
## 96 px from SVG and cached; shown at SIZE layout pixels, so they stay sharp on a 2x display.
## Placeholders in the game's palette until the owner approves drawn versions.
const SIZE:=30
const RASTER:=96
static var cache: Dictionary={}
const CREAM:="#e9e6d9"
# Non-inventory concepts. Both sizes use the same transparent WPA artwork.
const META_ICONS:={
	"knowledge":preload("res://assets/ui/knowledge.png"),
	"research":preload("res://assets/ui/research.png"),
}
const SHAPES:={
	"people":'<circle cx="9" cy="7" r="3.4" fill="#e9e6d9"/><path fill="#e9e6d9" d="M2.5 21c0-4.6 2.9-7.6 6.5-7.6s6.5 3 6.5 7.6Z"/><circle cx="16.5" cy="8.5" r="2.8" fill="#b8c4bb"/><path fill="#b8c4bb" d="M14.6 13.6c.6-.2 1.2-.3 1.9-.3 3 0 5.2 2.6 5.2 6.4v1.3h-4.6c0-2.9-.9-5.6-2.5-7.4Z"/>',
	"food":'<path fill="#c9925a" d="M2 11h20c0 5.5-4.5 9.5-10 9.5S2 16.5 2 11Z"/><path fill="#e3b77c" d="M2 11h20v1.4H2Z"/><path fill="none" stroke="#e9e6d9" stroke-width="1.6" stroke-linecap="round" d="M8 8c-1-1.4 1-2.4 0-4M12 8c-1-1.4 1-2.4 0-4M16 8c-1-1.4 1-2.4 0-4"/>',
	"water":'<path fill="#54c6d3" d="M12 2.5C15.5 7.5 19 11 19 15a7 7 0 0 1-14 0c0-4 3.5-7.5 7-12.5Z"/><path fill="#c9f0f4" d="M8.6 15.2a3.6 3.6 0 0 0 2.6 3.6c-.4.6-1.5.4-2.3-.3a4 4 0 0 1-1.2-3.3Z"/>',
	"needs":'<path fill="#d8756b" d="M12 21S2.5 15 2.5 8.6A4.9 4.9 0 0 1 12 6.6a4.9 4.9 0 0 1 9.5 2C21.5 15 12 21 12 21Z"/><path fill="#f2b3a8" d="M6.6 6.4c-1.6.4-2.4 1.8-2.2 3.3.8-1.3 1.8-2 3-2.3Z"/>',
	"power":'<path fill="#f1d966" d="M14 1.5 4 13.5h6.5L8.5 22.5l11.5-13h-6.7L16 1.5Z"/>',
	"region":'<path fill="none" stroke="#b8c4bb" stroke-width="2" stroke-linecap="round" d="M5 22V3"/><path fill="#dcc18a" d="M6 3.5h13l-3 4.5 3 4.5H6Z"/>',
	"loyalty":'<path fill="#8fb3c9" d="M12 2 20.5 5v6.5c0 5-3.6 8.6-8.5 10.5-4.9-1.9-8.5-5.5-8.5-10.5V5Z"/><path fill="#e9e6d9" d="M12 16.4s-4.4-2.8-4.4-5.8a2.3 2.3 0 0 1 4.4-1 2.3 2.3 0 0 1 4.4 1c0 3-4.4 5.8-4.4 5.8Z"/>',
	"menu":'<path fill="none" stroke="#e9e6d9" stroke-width="2.4" stroke-linecap="round" d="M4 6.5h16M4 12h16M4 17.5h16"/>',
	"build":'<path fill="#a77c52" d="m4 18.6 8.3-8.3 1.9 1.9-8.3 8.3a1.35 1.35 0 0 1-1.9-1.9Z"/><path fill="#b8c4bb" d="M11 4.2 15 2.5l6.5 6.5-1.8 1.8-1.6-1.6-3.2 3.2-3.8-3.8 1.5-1.5Z"/>',
	"resources":'<path fill="#b48a5a" d="M3 8h18v13H3Z"/><path fill="#d2a873" d="M2 4h20v4.5H2Z"/><path fill="none" stroke="#7c5a37" stroke-width="1.4" d="M3 13h18M9 8v13M15 8v13"/>',
	"graph":'<path fill="none" stroke="#8bbab1" stroke-width="1.8" d="M6 6.5 18 12 6 17.5"/><circle cx="5.5" cy="6.5" r="3" fill="#dcc18a"/><circle cx="5.5" cy="17.5" r="3" fill="#dcc18a"/><circle cx="18.5" cy="12" r="3.4" fill="#e9e6d9"/>',
	"log":'<path fill="#e9e6d9" d="M5 2.5h10l4 4v15H5Z"/><path fill="#b8c4bb" d="M15 2.5v4h4Z"/><path fill="none" stroke="#4f6a5f" stroke-width="1.5" d="M8 10h8M8 13.5h8M8 17h5"/>',
	"terminal":'<path fill="#2b3a36" stroke="#b8c4bb" stroke-width="1.5" d="M2.5 4h19v16h-19Z"/><path fill="none" stroke="#8cdb91" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="m6 9 3 3-3 3M11 16h6"/>',
	"bed":'<path fill="#b8c4bb" d="M2 6h2v12H2ZM20 13h2v5h-2Z"/><path fill="#8fb3c9" d="M4 13h18v3H4Z"/><path fill="#e9e6d9" d="M9 10h11a2 2 0 0 1 2 2v1H9Z"/><circle cx="6.5" cy="11" r="2" fill="#e9e6d9"/>',
	"footprint":'<path fill="none" stroke="#b8c4bb" stroke-width="1.4" d="M3 3h18v18H3ZM9 3v18M15 3v18M3 9h18M3 15h18"/><path fill="#dcc18a" d="M3 3h6v6H3Z"/>',
	"skill":'<path fill="#dcc18a" d="m12 2 2.9 6.2 6.6.7-5 4.5 1.4 6.6L12 16.6 6.1 20l1.4-6.6-5-4.5 6.6-.7Z"/>',
	"sleep":'<path fill="#c9c4e8" d="M14.5 3a8.6 8.6 0 1 0 6.9 13.4A7.2 7.2 0 0 1 14.5 3Z"/><path fill="none" stroke="#e9e6d9" stroke-width="1.5" stroke-linejoin="round" d="M16 5h4l-4 4.5h4"/>',
	"warmth":'<path fill="#e58a4e" d="M12 22c-4.2 0-7-2.8-7-6.6 0-3.4 2.3-5.4 3.6-8.4.6 1.6 1.3 2.6 2.4 3.2C11.2 6.4 13 3.6 15.6 2c-.6 3.4.6 5.4 2 7.4 1.2 1.7 1.4 3.3 1.4 5.2 0 4.4-3 7.4-7 7.4Z"/><path fill="#f6cf74" d="M12 21c-1.9 0-3.3-1.3-3.3-3.2 0-1.8 1.4-3 2.2-4.8.5 1 1 1.4 1.6 1.7.3-1.3 1-2.3 2-3 .1 1.8 1 2.6 1 4.3 0 2.9-1.5 5-3.5 5Z"/>',
	"walk":'<path fill="#b8c4bb" d="M7 3.5c1.8-.2 3 1.4 3.1 3.6.1 1.8-.5 3.5-.9 4.8l-3.4-.4C5.4 10 5 8.3 5 7c0-2 .7-3.3 2-3.5Z"/><path fill="#b8c4bb" d="M5.8 12.6 9 13c.2 1.8-.4 3.1-1.8 3-1.3-.1-1.7-1.4-1.4-3.4Z"/><path fill="#e9e6d9" d="M17 8.5c-1.8-.2-3 1.4-3.1 3.6-.1 1.8.5 3.5.9 4.8l3.4-.4c.4-1.5.8-3.2.8-4.5 0-2-.7-3.3-2-3.5Z"/><path fill="#e9e6d9" d="m18.2 17.6-3.2.4c-.2 1.8.4 3.1 1.8 3 1.3-.1 1.7-1.4 1.4-3.4Z"/>',
	"work":'<path fill="#b8c4bb" d="M10.3 2h3.4l.5 2.6 1.8.8 2.2-1.5 2.4 2.4-1.5 2.2.8 1.8 2.6.5v3.4l-2.6.5-.8 1.8 1.5 2.2-2.4 2.4-2.2-1.5-1.8.8-.5 2.6h-3.4l-.5-2.6-1.8-.8-2.2 1.5-2.4-2.4 1.5-2.2-.8-1.8L2 13.7v-3.4l2.6-.5.8-1.8-1.5-2.2 2.4-2.4 2.2 1.5 1.8-.8Z"/><circle cx="12" cy="12" r="3.4" fill="#2b3a36"/>',
	"combat":'<path fill="none" stroke="#e9e6d9" stroke-width="2.2" stroke-linecap="round" d="M4 4l12.5 12.5M20 4 7.5 16.5"/><path fill="none" stroke="#a77c52" stroke-width="2.6" stroke-linecap="round" d="m14.5 19 4.5-4.5M9.5 19 5 14.5"/>',
	"pause":'<path fill="#e9e6d9" d="M6 4h4.2v16H6ZM13.8 4H18v16h-4.2Z"/>',
	"play":'<path fill="#e9e6d9" d="M6 3.5 20 12 6 20.5Z"/>',
}
static func icon(id: String) -> Texture2D:
	if cache.has(id): return cache[id]
	var image:=Image.new()
	if id in META_ICONS:
		image=META_ICONS[id].get_image()
		image.resize(RASTER,RASTER,Image.INTERPOLATE_LANCZOS)
	else:
		image.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'+str(SHAPES.get(id,SHAPES.menu))+'</svg>',RASTER/24.0)
	var texture:=ImageTexture.create_from_image(image)
	cache[id]=texture
	return texture

static func badge(id:String,side:int) -> TextureRect:
	var node:=TextureRect.new()
	node.name=id.capitalize()+"Icon"
	node.texture=icon(id)
	node.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	node.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	node.custom_minimum_size=Vector2(side,side)
	node.tooltip_text=id.capitalize()
	return node
