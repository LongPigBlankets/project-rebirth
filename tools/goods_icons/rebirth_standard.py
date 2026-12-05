"""Project Rebirth goods icons: the shared standard.

A small set of camera views, one light, one canvas, two line weights, one ink, one palette, one
reflection rule and one stipple rule for every good. Builders read these values; nothing here is
tuned per icon. Pure Python (no bpy), so both the 3D builders and the 2D export import it.

The geometry and export machinery come from the Carbon and Capital kit (kit/). The look does
not: the camera, the light, the reflective materials and the stipple below are Rebirth's own.
"""
import os

RB_STANDARD_REVISION = 'rebirth_goods_v11'

# Style. 'stepped': a gloss material takes two flat tones (shade and mid) and its relief lines
# take a third. 'flat': one flat tone per material, with every reflection in the paper cream, so
# form is carried only by the cream shapes, the dots and the ink, as on a poster printed from a
# few inks. The owner leans to flat (2026-11-30) but wants to compare both on a more colourful
# good before settling, so both stay. Set RB_STYLE in the environment to choose; builders do
# not change.
RB_STYLE = os.environ.get('RB_STYLE', 'flat')

# Canvas (Goods icon spec: 512 x 512 RGBA, about 8% transparent padding at the widest extent).
RB_CANVAS = 512
RB_MARGIN = 0.025
# An icon comes within 2 px of all four edges of its frame at 60 px, and within 5 px at 110 px, or it looks too
# small (owner, 2026-12-04; it was 5 px at 60 from 2026-12-01). The margin is 1.5 px at 60 (2.75 px at 110), so
# the composition has to be nearly square. Fill it by moving or turning whole objects, resizing them evenly, or
# turning the view. Never stretch or reshape an object (owner). The export prints the gaps. Icons built before
# this, and not rebuilt since, do not meet it.
RB_FILL = {'shown_at': 60, 'max_gap': 2.0, 'also': (110, 5.0)}
# The kit draws its ink from yes/no masks (silhouette, part labels, openings), so at the final
# size every curved line comes out in pixel steps. Everything is therefore made four times
# larger and reduced at the very end: the render is RB_RENDER_RES square, the 2D export runs at
# RB_CANVAS * RB_SUPERSAMPLE, and only the finished image is scaled down to RB_CANVAS.
RB_RENDER_RES = 2048
RB_SUPERSAMPLE = 4

# Camera views, all orthographic. yaw turns the camera round the object (0 = straight on to the
# front, -Y); elevation lifts it off the ground. Most goods are drawn head on; long vehicles
# that do not read head on take the three-quarter view.
RB_VIEWS = {
    'front':         {'yaw': 0.0, 'elevation': 10.0},
    'three_quarter': {'yaw': 35.0, 'elevation': 18.0},
    'turned':        {'yaw': 16.0, 'elevation': 10.0},     # head on, turned just enough to show a box's side
    'container':     {'yaw': 37.0, 'elevation': 18.0},     # long things that would fill only half an icon from the side
    'stock':         {'yaw': 32.0, 'elevation': 32.0},     # bars and plates on the ground, running up to the right
    'bars':          {'yaw': 42.5, 'elevation': 25.0},     # stacked bars, as the 2D Conductive Alloy
    'cores':         {'yaw': 36.0, 'elevation': 30.0},     # standing frames, turned enough that they do not read as letters
    'coil':          {'yaw': 0.0, 'elevation': 30.0},      # things lying on the ground, the view straight on
    'vane':          {'yaw': 41.0, 'elevation': 22.0},     # a tall blade on its block
    'ingots':        {'yaw': 28.0, 'elevation': 17.0},     # stacked ingots, worked back from the 2D Copper icon
    'crossed':       {'yaw': 36.0, 'elevation': 22.0},     # Aluminium: both layers' directions show
    'bar':           {'yaw': 50.0, 'elevation': 25.7},     # one long bar, worked back from the 2D Silver draft
    'slabs':         {'yaw': 16.5, 'elevation': 11.5},     # wide slabs, nearly end on
    'notched':       {'yaw': 36.0, 'elevation': 25.5},     # ingots side by side, as the 2D Titanium icon
    'scrap':         {'yaw': -8.0, 'elevation': 44.0},      # a loose pile, seen from above
    'block_low':     {'yaw': 29.0, 'elevation': 27.0},      # a long block with things on it, after the 2D Tantalum draft
    'rounds':        {'yaw': 0.0, 'elevation': 36.5},      # Nickel's rounds: high enough to see their tops
    'crucible':      {'yaw': 50.0, 'elevation': 22.0},     # Platinum Group Metals: a bar's end on the left, as the 2D icon
    'billets':       {'yaw': 50.0, 'elevation': 23.0},     # Lithium's billets: as 'crucible', a little higher so the group fills the frame
    'plates':        {'yaw': 0.0, 'elevation': 45.0},      # Cobalt's stacked plates: high, so a flat stack fills the frame
    'turnings':      {'yaw': 28.0, 'elevation': 34.0},     # Magnesium: its long bar turned toward us, so it runs up the picture and fills the frame
    'lumps':         {'yaw': 0.0, 'elevation': 44.0},      # Ferromanganese: stacked lumps
    'samples':       {'yaw': 0.0, 'elevation': 34.0},      # Rare Earths: solids and powder heaps on the ground
    'crystal_bars':  {'yaw': 0.0, 'elevation': 45.0},      # Tungsten, the alternate: two crystal bars lying corner to corner
    'rod':           {'yaw': 0.0, 'elevation': 55.0},      # Tungsten: long pieces lying corner to corner, seen from high enough to show their length
    'pipe':          {'yaw': 54.0, 'elevation': 30.0},     # Lead: high enough to see across a thin plate
    'block':         {'yaw': 43.0, 'elevation': 35.0},     # a block seen almost corner on
    'group':         {'yaw': 0.0, 'elevation': 20.0},      # several things on the ground: high enough to see how they are arranged
    'raised':        {'yaw': 0.0, 'elevation': 18.0},      # head on from higher up: lids, and puddles on the ground
}


def rb_camera_euler_deg(view):
    v = RB_VIEWS[view]
    return (90.0 - v['elevation'], 0.0, v['yaw'])


# Light and reflection are fixed to the camera, so every view is lit the same way on screen.
# Vectors are (screen right, screen up, toward the camera).
RB_LIGHT_CAM = (-0.50, 0.55, 0.67)                 # toward the light: upper left, in front


# Reflections: the picture of a few bar-shaped lights, measured on the approved 2D butane
# canister. Each light is a bar on the surface normal: a range of azimuth (degrees to screen left
# of the camera) over a range of elevation (degrees above level, so an upright wall is 0 in every
# view). Because a bar is a range of azimuth it follows a round body's contour: straight down a
# wall and curving in over a dome.
#   azimuth      (lo, hi) at the bottom of the elevation range.
#   azimuth_top  (lo, hi) at the top of the elevation range; the bar leans between the two.
#   height       (g0, g1): the bar only shows between these heights of the part it falls on
#                (0 at a part's bottom, 1 at its top), which insets it from the part's ends.
#   tone         'cream' (the paper colour) or 'lit' (the material's lit tone).
# A material takes every light unless its builder names the ones it wants.
RB_REFLECTION = [
    {'name': 'wall',     'elevation': (-10.0, 10.0),  'azimuth': (39.0, 53.0), 'height': (0.32, 0.59), 'tone': 'cream'},
    {'name': 'shoulder', 'elevation': (5.0, 56.0),    'azimuth': (31.0, 50.0), 'azimuth_top': (21.0, 41.0), 'tone': 'cream'},
    {'name': 'belly',    'elevation': (-33.0, -10.0), 'azimuth': (31.0, 47.0), 'tone': 'cream'},
    {'name': 'edge',     'elevation': (3.0, 52.0),    'azimuth': (66.0, 75.0), 'azimuth_top': (58.0, 67.0), 'tone': 'cream'},
    {'name': 'relief',   'elevation': (26.0, 91.0),   'azimuth': (-70.0, 80.0), 'tone': 'lit'},   # the upper edge of a bead, rim or cap
]
RB_CREAM = (253, 244, 218)                         # paper, prints and reflection cores

# Ink. Two weights only, in pixels on the 512 canvas (icons are shown at about 60 px).
RB_INK_RGB = (16, 32, 56)
RB_LINE_PX = {'outer': 4.5, 'inner': 2.5}

# Stipple. Dots grow from nothing as a surface turns away from the light, so they fade in.
# Two levels: the first lattice starts at `levels[0]`; a second lattice, set between the dots of
# the first, starts at `levels[1]` and doubles the density in deep shade. Each level is
# (lit value where its dots start, lit range over which they reach full size); the lit value is
# 0.5 + 0.5 * cos(angle to the light). Pitch and radius are fractions of the subject's long side.
RB_STIPPLE = {
    'pitch_fraction': 0.022,
    'dot_radius_fraction': 0.0042,
    'levels': [(0.68, 0.16), (0.47, 0.10)],
    'strength': 0.60,                              # ink dots on light materials
}
# Third level (owner, 2026-11-30): almost continuous dots, only where no direct light arrives at
# all. All four positions of the two lattices are filled with dots that nearly touch. Always ink:
# pale dots here would make the deepest shadow the lightest. They stop `edge_gap_px` (512 canvas)
# short of an ink line, so two unlit faces that meet can still be told apart.
RB_STIPPLE_UNLIT = {'dot_radius_fraction': 0.0053, 'strength': 0.75, 'edge_gap_px': 1.6}
# The inside of a hollow part is in shadow: its lit value is lowered by this much, which puts
# first-level dots on an inside face that looks at the camera.
RB_RECESS_SHADOW = 0.33
# On dark materials ink dots would not show, so the dots are pale.
# A good may set its own luma for this (`dots_dark_below`), as saturated reds look chalky under pale dots.
RB_STIPPLE_ON_DARK = {'below_luma': 72, 'rgb': (158, 166, 178), 'strength': 0.62}

# Palette: 8-bit sRGB. Matte materials take three flat steps (shade, mid, lit). Gloss materials
# take two (shade, mid) and use `lit` for the reflection halo, with the cream core on top.
RB_GLOSS_SHADE_BELOW = 0.66
RB_THREE_TONE = (0.66, 0.935)           # three-tone materials: shade below the first value, lit above the second
RB_PALETTE = {
    'enamel_black': {'ramp': ((14, 21, 33), (22, 30, 44), (66, 76, 94)), 'gloss': True},
    'steel':        {'ramp': ((112, 122, 138), (158, 168, 182), (214, 220, 226)), 'gloss': True},
    'steel_dark':   {'ramp': ((50, 58, 74), (76, 86, 104), (134, 144, 160)), 'gloss': True},
    'cream':        {'ramp': ((206, 192, 160), (236, 224, 194), (253, 244, 218)), 'gloss': False},
    # Enamels for gas containers. Each keeps its own hue so containers that share a shape stay
    # apart at 60 px.
    'enamel_yellow': {'ramp': ((206, 140, 8), (252, 188, 10), (255, 222, 120)), 'gloss': True},
    'enamel_brown':  {'ramp': ((84, 46, 26), (122, 70, 38), (182, 128, 88)), 'gloss': True},
    'enamel_green':  {'ramp': ((50, 104, 34), (82, 148, 46), (158, 206, 112)), 'gloss': True},
    'enamel_blue':   {'ramp': ((10, 88, 148), (20, 126, 194), (116, 190, 232)), 'gloss': True},
    'enamel_orange': {'ramp': ((180, 76, 14), (236, 112, 26), (252, 178, 112)), 'gloss': True},
    'enamel_lime':   {'ramp': ((140, 150, 18), (188, 200, 34), (226, 234, 128)), 'gloss': True},
    'enamel_lavender': {'ramp': ((124, 108, 158), (170, 152, 204), (216, 204, 236)), 'gloss': True},
    'enamel_aqua':   {'ramp': ((84, 150, 160), (128, 196, 202), (196, 232, 232)), 'gloss': True},
    'enamel_wine':    {'ramp': ((80, 24, 42), (118, 38, 58), (152, 58, 78)), 'gloss': True},
    'enamel_red':     {'ramp': ((150, 26, 26), (218, 50, 40), (242, 116, 96)), 'gloss': True},
    'enamel_sky':     {'ramp': ((98, 154, 190), (152, 200, 228), (206, 230, 244)), 'gloss': True},
    'enamel_emerald': {'ramp': ((10, 92, 58), (30, 146, 92), (112, 204, 156)), 'gloss': True},
    'enamel_violet':  {'ramp': ((88, 46, 124), (134, 80, 172), (188, 144, 216)), 'gloss': True},
    'enamel_gold':    {'ramp': ((176, 116, 10), (226, 162, 30), (250, 212, 112)), 'gloss': True},
    'enamel_magenta': {'ramp': ((148, 30, 92), (212, 62, 134), (244, 142, 188)), 'gloss': True},
    'enamel_teal':    {'ramp': ((6, 78, 92), (16, 120, 138), (98, 186, 198)), 'gloss': True},
    'enamel_olive':   {'ramp': ((80, 82, 34), (122, 124, 58), (178, 180, 110)), 'gloss': True},
    'enamel_royal':   {'ramp': ((32, 46, 126), (58, 84, 190), (120, 146, 230)), 'gloss': True},
    'enamel_white':   {'ramp': ((170, 182, 194), (236, 238, 234), (252, 251, 246)), 'gloss': True},
    'enamel_grey':       {'ramp': ((90, 98, 106), (132, 140, 148), (178, 186, 192)), 'gloss': True},
    'enamel_light_grey': {'ramp': ((140, 150, 158), (192, 199, 204), (228, 232, 234)), 'gloss': True},
    'enamel_dark_grey':  {'ramp': ((46, 52, 62), (78, 86, 96), (126, 134, 144)), 'gloss': True},
    'alloy_grey':     {'ramp': ((98, 105, 124), (150, 157, 172), (198, 203, 214)), 'gloss': True},      # lighter than the 2D icons' metal, which fades on dark panels
    'alloy_dark':     {'ramp': ((54, 57, 67), (80, 83, 94), (128, 131, 140)), 'gloss': True},      # hardened steel
    'alloy_carbide':  {'ramp': ((70, 73, 84), (106, 109, 119), (156, 159, 167)), 'gloss': True},    # a step lighter, so that the insert stands out from the block
    'alloy_silver':   {'ramp': ((118, 121, 130), (146, 146, 152), (176, 173, 177)), 'gloss': True},
    'alloy_core':     {'ramp': ((74, 79, 91), (124, 129, 139), (152, 155, 163)), 'gloss': True},      # electrical steel
    'alloy_strip':    {'ramp': ((86, 92, 110), (135, 138, 151), (151, 154, 166)), 'gloss': True},      # springy strip
    'alloy_joint':    {'ramp': ((170, 100, 64), (195, 120, 78), (220, 155, 101)), 'gloss': True},      # copper shape-memory alloy
    'alloy_hot':      {'ramp': ((66, 74, 87), (116, 119, 132), (130, 133, 147)), 'gloss': True},      # nickel superalloy
    'alloy_duct':    {'ramp': ((90, 95, 109), (116, 119, 132), (130, 133, 147)), 'gloss': True},     # the same, with softer shade for round parts
    'metal_copper':   {'ramp': ((116, 43, 28), (212, 99, 56), (224, 111, 65)), 'gloss': True},
    'metal_tin':      {'ramp': ((36, 50, 70), (84, 93, 110), (137, 142, 151)), 'gloss': True},      # read off the early draft (owner: darker, like the draft)
    'metal_zinc':     {'ramp': ((101, 120, 143), (160, 176, 190), (176, 190, 201)), 'gloss': True},
    'metal_aluminium': {'ramp': ((133, 142, 152), (194, 196, 199), (214, 213, 210)), 'gloss': True},      # read off the early draft
    'metal_silver':   {'ramp': ((122, 128, 136), (169, 174, 180), (184, 188, 194)), 'gloss': True},      # read off the early draft
    'metal_gold':     {'ramp': ((184, 112, 4), (240, 169, 21), (250, 184, 33)), 'gloss': True},      # read off the early draft
    'metal_titanium': {'ramp': ((46, 54, 64), (107, 110, 117), (137, 137, 141)), 'gloss': True},
    'metal_lead':     {'ramp': ((45, 54, 72), (74, 76, 98), (96, 95, 116)), 'gloss': False},
    'slag_rock':      {'ramp': ((42, 42, 46), (80, 78, 78), (136, 130, 112)), 'gloss': False},      # read off the 2D icon
    'slag_glass':     {'ramp': ((28, 53, 57), (60, 87, 92), (104, 130, 131)), 'gloss': True},
    'scrap_sheet':    {'ramp': ((98, 106, 123), (146, 156, 174), (194, 201, 212)), 'gloss': True},      # Alloy Scrap's three pieces, read off the 2D icon
    'scrap_gear':     {'ramp': ((38, 54, 74), (106, 139, 171), (148, 175, 201)), 'gloss': True},
    'scrap_bar':      {'ramp': ((54, 56, 64), (92, 92, 100), (134, 134, 142)), 'gloss': True},
    'metal_molybdenum': {'ramp': ((62, 68, 82), (109, 114, 122), (168, 168, 167)), 'gloss': True},      # read off the 2D draft
    'metal_tantalum': {'ramp': ((94, 100, 112), (112, 117, 126), (127, 131, 138)), 'gloss': True},      # read off the 2D draft
    'resin_gold':     {'ramp': ((206, 126, 14), (246, 174, 30), (254, 206, 92)), 'gloss': True},      # a tantalum capacitor's coating
    'lamp_brass':     {'ramp': ((150, 92, 30), (212, 150, 52), (240, 190, 96)), 'gloss': True},      # the carbide lamp
    'lamp_steel':     {'ramp': ((112, 126, 146), (164, 176, 190), (206, 213, 220)), 'gloss': True},
    'metal_nickel':   {'ramp': ((52, 56, 64), (110, 107, 107), (167, 157, 148)), 'gloss': True},      # read off the 2D icon
    'metal_platinum': {'ramp': ((104, 106, 117), (150, 148, 154), (172, 170, 176)), 'gloss': True},      # read off the 2D icon
    'metal_lithium':  {'ramp': ((80, 60, 78), (150, 114, 130), (214, 172, 182)), 'gloss': True},      # pink as a gameplay cue (owner: lithium goods are pink), toward Lithium Salt's hue; steps after the approved mockup
    'metal_cobalt':   {'ramp': ((21, 51, 82), (62, 85, 115), (103, 120, 147)), 'gloss': True},      # read off the 2D icon: blue-grey tops, deep navy sides
    'metal_magnesium': {'ramp': ((105, 111, 125), (141, 142, 149), (187, 186, 191)), 'gloss': True},      # read off the 2D icon
    'metal_ferromanganese': {'ramp': ((58, 59, 65), (110, 106, 110), (145, 138, 140)), 'gloss': False},      # read off the 2D icon; bronze where the light catches it
    'metal_ferrochrome': {'ramp': ((58, 68, 93), (104, 113, 134), (170, 174, 186)), 'gloss': False},      # read off the 2D icon: pale blue-grey
    'metal_silicon':  {'ramp': ((60, 68, 94), (100, 107, 132), (173, 174, 186)), 'gloss': False},      # read off the 2D icon
    'oil_sodium':     {'ramp': ((68, 109, 130), (105, 170, 196), (164, 204, 224)), 'gloss': True},      # Sodium Metal's pale blue oil, read off the 2D icon
    'cap_teal':       {'ramp': ((14, 58, 66), (28, 95, 101), (58, 132, 136)), 'gloss': True},      # Sodium Metal's cap
    'pallet_wood':    {'ramp': ((132, 100, 66), (176, 138, 94), (206, 172, 128)), 'gloss': False},    # props only
    'alloy_copper':   {'ramp': ((178, 62, 36), (220, 96, 54), (238, 112, 62)), 'gloss': True},
    'wire_gold':      {'ramp': ((238, 160, 6), (247, 186, 48), (251, 206, 92)), 'gloss': True},
    'wire_copper':    {'ramp': ((214, 70, 30), (244, 106, 58), (252, 154, 108)), 'gloss': True},
    'spool_dark':     {'ramp': ((46, 55, 66), (80, 91, 107), (126, 134, 148)), 'gloss': True},
    'symbol_gold':    {'ramp': ((226, 146, 4), (253, 184, 8), (255, 222, 110)), 'gloss': True},
    'brass':          {'ramp': ((150, 96, 24), (214, 156, 52), (248, 212, 128)), 'gloss': True},
}
# Glass, stoppers and racks. A liquid's `lit` tone is its flat top surface.
RB_PALETTE.update({
    'cap_steel':     {'ramp': ((82, 96, 112), (130, 146, 158), (188, 200, 204)), 'gloss': True},   # ribbed screw caps: light enough to stand clear of ink grooves
    'glass':         {'ramp': ((158, 178, 188), (196, 212, 218), (232, 240, 242)), 'gloss': True},
    'cork':          {'ramp': ((170, 108, 50), (216, 150, 80), (242, 196, 136)), 'gloss': False},
    'rack_teal':     {'ramp': ((26, 60, 66), (46, 92, 98), (118, 160, 162)), 'gloss': True},
    'liquid_straw':  {'ramp': ((196, 168, 84), (228, 202, 116), (246, 232, 176)), 'gloss': True},
    'liquid_plum':   {'ramp': ((98, 54, 118), (140, 84, 160), (188, 142, 204)), 'gloss': True},
    'liquid_aqua':     {'ramp': ((132, 184, 186), (182, 222, 216), (224, 242, 236)), 'gloss': True},
    'liquid_lavender': {'ramp': ((146, 116, 208), (194, 168, 236), (226, 210, 250)), 'gloss': True},
    'liquid_black':    {'ramp': ((8, 12, 20), (20, 26, 36), (46, 57, 72)), 'gloss': True},      # coal-wash water
    'oil_naphtha':   {'ramp': ((226, 206, 122), (248, 232, 154), (255, 246, 204)), 'gloss': True},
    'oil_light':     {'ramp': ((178, 116, 22), (224, 158, 36), (246, 200, 96)), 'gloss': True},
    'oil_medium':    {'ramp': ((122, 44, 8), (166, 68, 14), (214, 118, 52)), 'gloss': True},
    'oil_heavy':     {'ramp': ((36, 10, 8), (62, 20, 12), (116, 54, 36)), 'gloss': True},
    # Plastic canisters, drums and the methane tank.
    'plastic_ivory': {'ramp': ((178, 160, 122), (222, 205, 168), (243, 232, 204)), 'gloss': True},
    'plastic_sage':  {'ramp': ((104, 138, 98), (140, 174, 128), (180, 208, 166)), 'gloss': True},
    'plastic_amber': {'ramp': ((132, 64, 10), (184, 100, 20), (220, 142, 52)), 'gloss': True},
    'cap_red':       {'ramp': ((146, 22, 22), (204, 42, 36), (232, 82, 70)), 'gloss': True},
    'drum_red':      {'ramp': ((136, 12, 18), (188, 26, 32), (218, 58, 54)), 'gloss': True},
    'drum_slate':    {'ramp': ((54, 82, 98), (80, 112, 132), (116, 150, 170)), 'gloss': True},
    'label_navy':    {'ramp': ((16, 32, 66), (26, 50, 98), (44, 74, 130)), 'gloss': False},
    'label_light_blue':  {'ramp': ((100, 160, 198), (146, 202, 232), (200, 230, 246)), 'gloss': False},
    'label_pink_purple': {'ramp': ((134, 66, 148), (184, 106, 196), (222, 168, 228)), 'gloss': False},
    'label_black':       {'ramp': ((8, 9, 12), (26, 27, 31), (74, 78, 86)), 'gloss': False},
})
RB_FLAT = {
    'cream_print': RB_CREAM,            # printed marks and labels
    'ink_print':   RB_INK_RGB,          # lettering and dark marks
    'hazard_red':  (222, 28, 36),       # hazard signs use the industry's own colours: red, white and black
    'hazard_white': (255, 255, 255),
    'hazard_black': (0, 0, 0),
    'crude_brown': (58, 32, 20),        # crude oil: its droplet and its puddle
    'crude_edge':  (34, 18, 14),        # the puddle's rim and the drum's shadow on it
    'crude_sheen': (156, 106, 70),
    'milky_white': (240, 241, 234),     # sour water: its droplet and its puddle
    'milky_edge':  (186, 198, 202),
    'milky_sheen': (255, 255, 255),
    'rust':        (170, 86, 44),
    'cube_white':  (242, 243, 238),     # the caged cube: its top, the empty plastic above the liquid, and the liquids seen through it
    'cube_frosted': (220, 227, 226),
    'cube_yellow': (248, 238, 190),
    'cube_yellow_line': (254, 250, 226),
    'cube_purple': (146, 88, 168),
    'cube_purple_line': (190, 144, 206),
    'slag_crack':  (226, 184, 117),     # the rusty edge where slag's glassy crust broke
    'slag_crack_shade': (180, 148, 95),
    'flame_orange': (246, 140, 34),     # the carbide lamp's flame
    'flame_yellow': (255, 228, 132),
    'bore':        (16, 32, 56),        # openings, slots and bores: the ink colour
}
for _oil in ('oil_naphtha', 'oil_light', 'oil_medium', 'oil_heavy'):
    RB_FLAT[_oil + '_print'] = RB_PALETTE[_oil]['ramp'][1]      # a fraction's droplet: the same colour as its barrel and its liquid
