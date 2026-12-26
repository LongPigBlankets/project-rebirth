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
	# Chalk symbols for the red oxide plates and keys (owner, 23 December 2026): one flat colour, so a
	# chosen key can turn them dark.
	"info":'<circle cx="12" cy="12" r="9.6" fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="12" cy="7.4" r="1.35" fill="#f1ebe0"/><path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.3" d="M12 11v6.2"/>',
	"close":'<circle cx="12" cy="12" r="9.6" fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.4" d="m8.4 8.4 7.2 7.2M15.6 8.4l-7.2 7.2"/>',
	"eye":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M2 12c2.6-4.6 6-6.9 10-6.9S19.400 7.400 22 12c-2.6 4.600-6 6.900-10 6.900S4.600 16.600 2 12Z"/><circle cx="12" cy="12" r="3.300" fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
	"hammer":'<path fill="#f1ebe0" d="m3.200 18.700 8.600-8.600 2.200 2.200-8.600 8.600a1.550 1.550 0 0 1-2.200-2.200ZM10.200 5.200 13.600 2.600l3.700 1.500 4.600 4.600-2.300 2.300-1.700-1-2.700 2.700-4.800-4.800 1.200-1.300Z"/>',
	"box":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.800" d="M12 2.600 20.500 7v10L12 21.400 3.500 17V7ZM3.500 7l8.500 4.400L20.500 7M12 11.400v10M7.800 4.800l8.500 4.400v3.600"/>',
	"links":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.200" d="M10.200 7.200 12.800 4.600a4.300 4.300 0 0 1 6.100 6.100l-2.600 2.600M13.800 16.800l-2.600 2.600a4.300 4.300 0 0 1-6.100-6.100l2.600-2.600M8.900 15.100l6.200-6.200"/>',
	"flask":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M9.500 2.800h5M10.400 3v6L4.800 18.600a1.700 1.700 0 0 0 1.500 2.600h11.400a1.700 1.700 0 0 0 1.500-2.600L13.600 9V3"/><path fill="#f1ebe0" d="M8 14.600h8l2 3.700a.9.9 0 0 1-.8 1.300H6.800a.9.9 0 0 1-.8-1.300Z"/>',
	"notes":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M5 3h14v18H5Z"/><path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.900" d="M8.500 7.600h7M8.500 11h7M8.500 14.400h7M8.500 17.500h4"/>',
	"prompt":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.500" d="m4 6.500 5.500 5.500L4 17.500M12.500 18h8"/>',
	"person":'<path fill="#f1ebe0" d="M6.400 3.400h11.200v2.900H6.400ZM7.400 7h9.200v6.300H7.400ZM4.300 14.300h15.400V21H4.300Z"/>',
	"loop":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.200" d="M20 12a8 8 0 0 1-13.700 5.600M4 12a8 8 0 0 1 13.700-5.600"/><path fill="#f1ebe0" d="M18.900 2.600v5.600h-5.600ZM5.100 21.400v-5.600h5.600Z"/>',
	"cross":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="3.200" d="m6 6 12 12M18 6 6 18"/>',
	"red_cross":'<path fill="none" stroke="#e86050" stroke-width="3.400" stroke-linecap="round" d="m6 6 12 12M18 6 6 18"/>',
	"missing":'<circle cx="12" cy="12" r="11" fill="#d23c30" stroke="#f1ebe0" stroke-width="1.200"/><path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="m8 8 8 8M16 8l-8 8"/>',
	"check":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="3.400" d="m4.500 12.800 5 5L19.700 6.500"/>',
	"plus":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M12 4.500v15M4.500 12h15"/>',
	"padlock":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.400" d="M7.700 11V7.600a4.300 4.300 0 0 1 8.600 0V11"/><path fill="#f1ebe0" d="M4.800 10.600h14.400v10.600H4.800Z"/>',
	"wrench":'<path fill="#f1ebe0" d="M21.300 6.400a5.600 5.600 0 0 1-7.500 6.600l-7.400 7.700a2.350 2.350 0 0 1-3.300-3.300l7.700-7.400a5.600 5.600 0 0 1 6.600-7.300l-3.100 3.200.6 2.700 2.700.6Z"/>',
	"grid":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.700" d="M3.500 3.500h17v17h-17ZM9.200 3.500v17M14.800 3.500v17M3.500 9.200h17M3.500 14.800h17"/>',
	"clock":'<circle cx="12" cy="12" r="9.300" fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M12 6.300V12l3.800 2.300"/>',
	"star":'<path fill="#f1ebe0" d="M12.00 1.80L14.72 9.06L22.46 9.40L16.39 14.23L18.47 21.70L12.00 17.42L5.53 21.70L7.61 14.23L1.54 9.40L9.28 9.06Z"/>',
	"cog":'<path fill="#f1ebe0" fill-rule="evenodd" d="M10.23 4.61L10.31 1.33L13.69 1.33L13.77 4.61L15.97 5.52L18.35 3.26L20.74 5.65L18.48 8.03L19.39 10.23L22.67 10.31L22.67 13.69L19.39 13.77L18.48 15.97L20.74 18.35L18.35 20.74L15.97 18.48L13.77 19.39L13.69 22.67L10.31 22.67L10.23 19.39L8.03 18.48L5.65 20.74L3.26 18.35L5.52 15.97L4.61 13.77L1.33 13.69L1.33 10.31L4.61 10.23L5.52 8.03L3.26 5.65L5.65 3.26L8.03 5.52ZM12 8.200a3.800 3.800 0 1 0 0 7.600 3.800 3.800 0 0 0 0-7.600Z"/>',
	"cot":'<path fill="#f1ebe0" d="M1.800 5.500H4V13h18v6h-2.200v-3H4v3H1.800ZM9 8.800h10a3 3 0 0 1 3 3v.4H9Z"/><circle cx="6.500" cy="10" r="1.900" fill="#f1ebe0"/>',
	"house":'<path fill="#f1ebe0" d="M12 3 2 11.600h2.700V21h5.300v-6h4v6h5.300v-9.400H22L18.500 8.600V4h-2.600v2.300Z"/>',
	"leaf":'<path fill="#f1ebe0" d="M20.800 3c.5 9.600-2.600 15.300-9.500 15.300-1.800 0-3.300-.4-4.500-1.200C9 13 12 10.200 16 8.200 11 9.600 7.200 12.400 5 16.400c-.8 1.500-1.400 3.100-1.700 4.800l-1.800-.4c.4-2 1-3.800 1.900-5.400C2.200 8.200 9 3.600 20.800 3Z"/>',
	"pick":'<path fill="#f1ebe0" d="M3.600 4.900C8.700 1.700 15.300 3.300 19 7.300c2 2.200 2.800 5 2.500 8.200-1.500-3.200-3.500-5.500-6-7L5.200 20.800a1.650 1.650 0 0 1-2.300-2.300L13 6.900C10.200 5.300 7 4.600 3.600 4.900Z"/>',
	"minecart":'<path fill="#f1ebe0" d="M2 8h20l-2.500 8.500h-15ZM5 7c.3-2 1.800-3.200 3.500-2.500C9.800 2.500 13 2.500 14 4.600c2-.7 4 .3 4.600 2.400Z"/><circle cx="8" cy="19.300" r="2.200" fill="#f1ebe0"/><circle cx="16" cy="19.300" r="2.200" fill="#f1ebe0"/>',
	"anvil":'<path fill="#f1ebe0" d="M1.500 6.500h5V5H22v3.300c-3 .3-5 1.700-5.600 4.200-.4 1.900.6 3.300 2.600 4V20H7v-3.500c2-.7 3-2 2.800-3.700-4.600 0-7.500-2-8.300-6.300Z"/>',
	"bolt":'<path fill="#f1ebe0" d="M14.500 1.500 4 13.700h6.600L8.300 22.500 20 9.800h-6.800Z"/>',
	"truck":'<path fill="#f1ebe0" d="M1.500 5h12.700v11.300h1V8h3.700l3.600 4.400v5.100h-2.200a2.700 2.700 0 0 1-5.300 0H9.300a2.700 2.700 0 0 1-5.300 0H1.500ZM17 9.800v2.800h3.300L18 9.800Z"/><circle cx="6.650" cy="17.900" r="1.500" fill="#f1ebe0"/><circle cx="17.650" cy="17.900" r="1.500" fill="#f1ebe0"/>',
	"swords":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.300" d="M3.500 3.500 15.500 15.500M20.500 3.500 8.500 15.500"/><path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.600" d="m13 18.500 5.500-5.500M17 17l3.500 3.500M11 18.500 5.500 13M7 17l-3.500 3.500"/>',
	"factory":'<path fill="#f1ebe0" d="M2 21V10.500l5.500 3.200v-3.200l5.500 3.200v-3.200l2.600 1.500L16.400 3h3.200L21.500 21Z"/>',
	"hall":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M2.500 21V9.500L12 4l9.500 5.500V21"/><path fill="#f1ebe0" d="M6 12h12v2H6ZM6 15.500h12v2H6ZM6 19h12v2H6Z"/>',
	"fold":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="m5 9 7 7 7-7"/>',
	"unfold":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="m5 15.500 7-7 7 7"/>',
	"prev":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="m15 5-7 7 7 7"/>',
	"next":'<path fill="none" stroke="#f1ebe0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="m9 5 7 7-7 7"/>',
	"store_in":'<path fill="none" stroke="#f1ebe0" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" d="M12 2.500V13M7.500 9 12 13.500 16.500 9M3 13.500V21h18v-7.500"/>',
	"store_out":'<path fill="none" stroke="#f1ebe0" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" d="M12 13.500V3M7.500 7 12 2.500 16.500 7M3 13.500V21h18v-7.500"/>',
	"arrow":'<path fill="#f1ebe0" d="M2 9.600h11V4.300L22.500 12 13 19.700v-5.300H2Z"/>',
	"drop_out":'<path fill="#f1ebe0" d="M12 2.500C15.500 7.500 19 11 19 15a7 7 0 0 1-14 0c0-4 3.500-7.500 7-12.500Z"/>',
	"club":'<path fill="#f1ebe0" d="M15.500 3a4 4 0 0 1 5.500 5.500L6.500 21.300a2.100 2.100 0 0 1-3.800-3.800Z"/>',
	"vest":'<path fill="#f1ebe0" d="M6 3h3.200c.3 2 1.300 3 2.800 3s2.500-1 2.800-3H18c0 3 1 5 3 6v12H3V9c2-1 3-3 3-6Z"/>',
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
