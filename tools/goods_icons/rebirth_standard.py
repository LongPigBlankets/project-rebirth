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
    'bucket':        {'yaw': 0.0, 'elevation': 28.0},      # an open bucket: high enough to see what is in it
    'pan':           {'yaw': 0.0, 'elevation': 38.0},      # a pan full to the brim: from high enough to see what is in it
    'tray':          {'yaw': -14.0, 'elevation': 40.0},    # a shallow tray, as in the AI Oil Waste icon: high enough to see across what is in it, turned a little
    'tin':           {'yaw': 14.0, 'elevation': 15.0},     # a rectangular tin's front, its narrow side and its top just showing
    'jerrycan':      {'yaw': 26.0, 'elevation': 16.0},     # a jerry can's broad side, turned to show its narrow end and its top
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
    'pine':          {'ramp': ((168, 100, 47), (223, 164, 92), (255, 213, 144)), 'gloss': False},
    'pine_side':     {'ramp': ((175, 99, 43), (179, 109, 53), (222, 149, 73)), 'gloss': False},
    'pine_end':      {'ramp': ((189, 122, 62), (249, 197, 122), (255, 219, 152)), 'gloss': False},
    'pine_ring':     {'ramp': ((151, 85, 36), (212, 139, 66), (220, 152, 78)), 'gloss': False},
    'pine_shadow':   {'ramp': ((121, 64, 29), (145, 76, 35), (172, 96, 47)), 'gloss': False},
    'tile_clay': {'ramp': ((140,46,27),(197,66,31),(246,124,61)), 'gloss': False},
    'tile_burnt': {'ramp': ((125,41,26),(179,58,29),(227,103,48)), 'gloss': False},
    'clay_crest': {'ramp': ((190,73,35),(254,142,68),(255,175,95)), 'gloss': False},
    'clay_edge': {'ramp': ((120,41,28),(161,49,25),(201,69,33)), 'gloss': False},
    'tile_lip': {'ramp': ((95,36,26),(129,46,26),(183,76,39)), 'gloss': False},
    'cedar_grain':   {'ramp': ((93, 46, 30), (153, 74, 26), (188, 89, 34)), 'gloss': False},
    'slate_cleft':   {'ramp': ((33, 49, 69), (49, 67, 91), (56, 75, 98)), 'gloss': False},
    'slate_edge':    {'ramp': ((54, 71, 90), (75, 94, 121), (88, 109, 133)), 'gloss': False},
    'cedar':         {'ramp': ((142, 68, 29), (224, 131, 52), (244, 159, 69)), 'gloss': False},
    'roof_slate':    {'ramp': ((40, 53, 74), (62, 82, 103), (69, 91, 113)), 'gloss': False},
    'cast_concrete': {'ramp': ((155, 143, 130), (209, 195, 175), (247, 231, 204)), 'gloss': False},
    'concrete_core': {'ramp': ((43, 54, 66), (77, 82, 87), (109, 108, 100)), 'gloss': False},
    'kraft_shadow':  {'ramp': ((161, 118, 79), (190, 143, 99), (212, 160, 106)), 'gloss': False},
    'kraft_paper':   {'ramp': ((173, 122, 76), (247, 199, 136), (255, 219, 168)), 'gloss': False},
    'cement_shade':  {'ramp': ((101, 99, 98), (140, 137, 134), (164, 159, 152)), 'gloss': False},
    'cement_powder': {'ramp': ((105, 105, 107), (159, 157, 153), (212, 206, 196)), 'gloss': False},
    'egg_pasta':     {'ramp': ((170, 85, 6), (246, 173, 26), (255, 222, 117)), 'gloss': False},
    'rice_white':    {'ramp': ((209, 185, 146), (246, 232, 205), (255, 250, 234)), 'gloss': False},
    'grain_husk':    {'ramp': ((173, 97, 21), (239, 169, 59), (255, 215, 119)), 'gloss': False},
    'wheat_light':   {'ramp': ((199, 131, 34), (251, 197, 89), (255, 229, 155)), 'gloss': False},
    'jute':          {'ramp': ((107, 63, 34), (178, 119, 65), (223, 170, 104)), 'gloss': False},
    'jute_light':    {'ramp': ((149, 91, 47), (206, 152, 89), (246, 202, 138)), 'gloss': False},
    'flour_white':   {'ramp': ((190, 162, 125), (237, 218, 184), (255, 244, 222)), 'gloss': False},
    'cured_ham':     {'ramp': ((160, 54, 51), (227, 111, 97), (254, 159, 135)), 'gloss': False},
    'smoked_skin':   {'ramp': ((97, 30, 21), (163, 51, 21), (213, 85, 30)), 'gloss': True},
    'terracotta':    {'ramp': ((109, 39, 22), (190, 73, 35), (237, 130, 75)), 'gloss': True},
    'yarn_teal':     {'ramp': ((23, 59, 75), (60, 111, 125), (128, 174, 172)), 'gloss': False},
    'yarn_dark':     {'ramp': ((12, 37, 55), (28, 64, 80), (68, 110, 119)), 'gloss': False},
    'yarn_high':     {'ramp': ((40, 86, 106), (99, 153, 155), (199, 214, 186)), 'gloss': False},
    'thread_red':    {'ramp': ((123, 40, 43), (191, 64, 54), (235, 117, 89)), 'gloss': False},
    'denim':         {'ramp': ((24, 51, 87), (56, 88, 136), (103, 143, 183)), 'gloss': False},
    'denim_light':   {'ramp': ((48, 75, 119), (111, 148, 186), (242, 220, 179)), 'gloss': False},
    'denim_dark':    {'ramp': ((10, 28, 55), (17, 38, 70), (30, 53, 94)), 'gloss': False},
    'canvas_ochre':  {'ramp': ((151, 81, 40), (216, 145, 58), (248, 186, 93)), 'gloss': False},
    'canvas_gold':   {'ramp': ((185, 107, 48), (240, 165, 65), (255, 208, 119)), 'gloss': False},
    'enamel_black': {'ramp': ((14, 21, 33), (22, 30, 44), (66, 76, 94)), 'gloss': True},
    'steel':        {'ramp': ((112, 122, 138), (158, 168, 182), (214, 220, 226)), 'gloss': True},
    'steel_dark':   {'ramp': ((50, 58, 74), (76, 86, 104), (134, 144, 160)), 'gloss': True},
    'cream':        {'ramp': ((206, 192, 160), (236, 224, 194), (253, 244, 218)), 'gloss': False},
    # Enamels for gas containers. Each keeps its own hue so containers that share a shape stay
    # apart at 60 px.
    'enamel_yellow': {'ramp': ((206, 140, 8), (252, 188, 10), (255, 222, 120)), 'gloss': True},
    'enamel_brown':  {'ramp': ((84, 46, 26), (122, 70, 38), (182, 128, 88)), 'gloss': True},
    'enamel_forest': {'ramp': ((12, 43, 30), (25, 72, 47), (62, 107, 74)), 'gloss': True},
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
    'enamel_cobalt':  {'ramp': ((0, 52, 140), (0, 72, 182), (84, 138, 200)), 'gloss': True},      # Kerosene's safety can, read off its AI icon
    'tin_teal':       {'ramp': ((0, 38, 54), (4, 68, 76), (14, 96, 104)), 'gloss': True},       # Solvent's tin, read off its AI icon
    'tin_gold':       {'ramp': ((124, 94, 54), (162, 132, 86), (226, 188, 116)), 'gloss': True},    # a tin's lacquered seams and cap
    'tin_plate':      {'ramp': ((122, 110, 94), (184, 170, 148), (204, 192, 170)), 'gloss': True},  # a tin's bare top, read off the AI Solvent icon
    'galvanised':     {'ramp': ((86, 94, 108), (158, 158, 160), (190, 190, 192)), 'gloss': True},   # Tar's bucket, read off its AI icon
    'tar_black':      {'ramp': ((6, 9, 12), (14, 19, 23), (26, 33, 39)), 'gloss': True},          # tar, read off the AI Tar icon
    'pan_steel':      {'ramp': ((50, 70, 96), (96, 112, 134), (132, 146, 166)), 'gloss': True},     # Vacuum Residue's saucepan, read off its AI icon
    'residue_brown':  {'ramp': ((40, 24, 18), (58, 34, 26), (82, 52, 40)), 'gloss': False},       # vacuum residue, read off the AI icon
    'tray_blue':      {'ramp': ((44, 66, 96), (82, 112, 142), (112, 140, 166)), 'gloss': True},     # Oil Waste's drain pan, read off its AI icon
    'oil_used':       {'ramp': ((22, 12, 6), (32, 18, 10), (44, 28, 18)), 'gloss': False},          # used oil, read off the AI Oil Waste icon
    'milk':           {'ramp': ((149, 163, 152), (235, 224, 208), (242, 234, 220)), 'gloss': False},      # milk, read off the AI Milk icon (its surface: milk_top)
    'glass_bottle':   {'ramp': ((120, 150, 146), (168, 196, 193), (214, 232, 228)), 'gloss': True},      # Milk's bottle and tumbler glass
    'cap_milk':       {'ramp': ((46, 78, 120), (83, 123, 165), (150, 180, 210)), 'gloss': True},         # Milk's crimped cap
    'vinegar_red':    {'ramp': ((64, 13, 25), (107, 8, 35), (145, 16, 40)), 'gloss': False},        # Vinegar: wine vinegar, read off its AI icon
    'vinegar_amber':  {'ramp': ((150, 63, 9), (216, 118, 6), (226, 136, 12)), 'gloss': False},      # cider vinegar
    'glass_clear':    {'ramp': ((146, 144, 136), (180, 177, 170), (214, 208, 192)), 'gloss': True},  # Vinegar's clear glass, as grey as in its AI icon
    'cap_wine':       {'ramp': ((75, 15, 22), (160, 20, 41), (176, 28, 46)), 'gloss': True},
    'cap_gold':       {'ramp': ((158, 97, 12), (238, 170, 38), (246, 182, 50)), 'gloss': True},
    'label_paper':    {'ramp': ((233, 191, 121), (251, 227, 179), (252, 233, 192)), 'gloss': False},   # paper labels on food and drink
    'oil_veg':        {'ramp': ((180, 109, 4), (244, 183, 4), (250, 198, 39)), 'gloss': False},      # Vegetable Oil, read off its AI icon
    'cap_olive':      {'ramp': ((72, 85, 57), (118, 124, 51), (134, 140, 62)), 'gloss': True},       # its knurled cap
    'soda_orange':    {'ramp': ((195, 65, 1), (249, 111, 1), (250, 124, 16)), 'gloss': False},     # Carbonated Beverage: orange soda, read off its AI icon
    'soda_clear':     {'ramp': ((63, 114, 122), (143, 186, 185), (162, 198, 194)), 'gloss': False},  # clear soda
    'cap_cream':      {'ramp': ((199, 184, 151), (238, 220, 191), (244, 228, 200)), 'gloss': True},  # the crown caps
    'cap_soda_teal':  {'ramp': ((76, 129, 136), (156, 192, 191), (176, 206, 200)), 'gloss': True},
    'can_red':        {'ramp': ((81, 14, 28), (166, 21, 34), (182, 36, 46)), 'gloss': True},        # the drinks can
    'can_green':      {'ramp': ((8, 36, 20), (32, 72, 44), (44, 88, 56)), 'gloss': True},         # the beer can, read off the AI Beer icon
    'foam':           {'ramp': ((232, 204, 146), (252, 240, 204), (252, 248, 236)), 'gloss': False},   # the beer's head
    'oiler_green':    {'ramp': ((2, 60, 52), (10, 88, 66), (20, 108, 80)), 'gloss': True},         # Lubricant's oil can, read off its AI icon
    'oiler_brass':    {'ramp': ((124, 76, 36), (196, 140, 58), (218, 164, 76)), 'gloss': True},    # the oiler's collar, pump and spout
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
    'drum_brown':    {'ramp': ((72, 40, 22), (108, 64, 36), (150, 98, 62)), 'gloss': True},      # Vacuum Residue's and Oil Waste's drums (owner: brown)
    'drum_black':    {'ramp': ((22, 24, 28), (40, 44, 50), (80, 86, 94)), 'gloss': True},       # Tar's drum: black enamel, light enough for its beads to read
    'label_navy':    {'ramp': ((16, 32, 66), (26, 50, 98), (44, 74, 130)), 'gloss': False},
    'label_light_blue':  {'ramp': ((100, 160, 198), (146, 202, 232), (200, 230, 246)), 'gloss': False},
    'label_pink_purple': {'ramp': ((134, 66, 148), (184, 106, 196), (222, 168, 228)), 'gloss': False},
    'label_black':       {'ramp': ((8, 9, 12), (26, 27, 31), (74, 78, 86)), 'gloss': False},
})
RB_FLAT = {
    'cream_print': RB_CREAM,            # printed marks and labels
    'ink_print':   RB_INK_RGB,          # lettering and dark marks
    'drop_yellow': (252, 188, 10),      # Kerosene's barrel: the droplet in its can's lever yellow
    'milk_top':    (249, 241, 224),     # the top of the milk, lit from above (AI Milk icon)
    'vinegar_red_top': (183, 30, 50),   # Vinegar (AI icon): each vinegar's top, its edge, and the light on it
    'vinegar_red_edge': (64, 13, 25),
    'vinegar_red_glint': (242, 156, 139),
    'vinegar_amber_top': (225, 131, 4),
    'vinegar_amber_edge': (150, 63, 9),
    'vinegar_amber_glint': (251, 208, 105),
    'grape_purple': (101, 39, 78),      # the label prints
    'leaf_green':  (67, 98, 43),
    'apple_red':   (197, 36, 32),
    'apple_stem':  (90, 43, 28),
    'oil_veg_top': (250, 200, 48),      # Vegetable Oil (AI icon): the oil's top, edge, half-shade, light and raised bottom
    'oil_veg_edge': (180, 109, 4),
    'oil_veg_deep': (215, 144, 5),
    'oil_veg_glint': (255, 212, 54),
    'oil_veg_base': (252, 209, 80),
    'cap_olive_rib': (39, 45, 35),      # the cap's knurling and the light on its top
    'cap_olive_glint': (160, 168, 100),
    'sunflower_petal': (240, 171, 0),
    'sunflower_centre': (110, 50, 20),
    'soda_orange_top': (249, 171, 66),  # Carbonated Beverage (AI icon): the orange soda's top and the light on it
    'soda_orange_glint': (252, 220, 174),
    'soda_glass':  (176, 208, 200),     # the bottles' pale green glass, its shade side, its lit rim, and the bubbles' shadows
    'soda_glass_shade': (59, 112, 122),
    'soda_glass_rim': (168, 204, 197),
    'soda_clear_top': (227, 236, 226),  # the clear soda's top, its far edge, its lit rim, its bubbles
    'soda_clear_edge': (91, 137, 140),
    'soda_clear_rim': (162, 198, 194),
    'soda_bubble': (192, 218, 210),
    'can_red_glint': (251, 170, 148),   # the can: the light on its paint above and below the band, the band and its shade
    'can_red_glint_low': (221, 93, 92),
    'can_band': (249, 230, 194),
    'can_band_shade': (228, 203, 163),
    'can_rim': (240, 228, 213),         # its seam, its lid, the lid's inner wall, its ring pull, its bare bottom
    'can_lid': (178, 177, 176),
    'can_lid_dark': (91, 103, 115),
    'can_tab': (240, 222, 201),
    'can_silver': (187, 192, 194),
    'can_green_glint': (152, 180, 132),  # the beer can: the light down its paint; the opened mouth in its lid
    'can_mouth': (28, 38, 50),
    'beer_ridge': (252, 182, 2),        # beer, seen through the panelled mug: between the panels, in a panel, a panel's shaded wall,
    'beer_orange': (233, 140, 0),       # under the head, the glint down the lit panel
    'beer_panel_dark': (155, 76, 1),
    'beer_top_band': (199, 108, 6),
    'beer_glint': (251, 215, 118),
    'foam_glass': (248, 220, 164),      # the head inside the glass
    'beer_glass': (176, 176, 172),      # the mug's glass: its walls and handle, its thick base, the light through the base
    'beer_glass_dark': (120, 128, 132),
    'beer_base_light': (210, 204, 188),
    'wine_bottle': (68, 74, 27),        # the wine bottle's green glass: lit, its shade, the pale light down it below the shoulder
    'wine_bottle_shade': (20, 27, 44),
    'wine_bottle_glint': (182, 170, 104),
    'capsule_red': (138, 24, 48),       # the foil capsule over its cork: lit, shade, its glint
    'capsule_dark': (82, 8, 32),
    'capsule_glint': (228, 98, 104),
    'wine_label': (236, 212, 176),      # its plain paper label
    'wine_label_shade': (204, 180, 140),
    'wine_glass': (146, 162, 176),      # the wine glass, and the light on its far side and foot
    'wine_glass_light': (174, 186, 192),
    'wine_red': (93, 0, 26),            # red wine, seen through the glass: its body, shade, surface and glint
    'wine_dark': (62, 0, 18),
    'wine_top': (164, 8, 42),
    'wine_glint': (222, 4, 42),
    'wine_top_glint': (242, 175, 172),  # the glass's glint where the wine's surface shows through it
    'water_lit': (164, 219, 251),       # the water droplets (Water): the front one lit, mid and shaded; the two behind it
    'water_mid': (134, 204, 245),
    'water_shade': (63, 142, 206),
    'water_back_lit': (146, 210, 244),
    'water_back_mid': (96, 172, 227),
    'water_back_shade': (40, 116, 184),
    'bw_air': (180, 222, 238),          # the water-cooler bottle (Bottled Water): its plastic above the water, the water, its surface
    'bw_water': (156, 207, 232),
    'bw_surface': (220, 243, 250),
    'bw_meniscus': (125, 188, 220),     # the surface's edge, and the band just under it
    'bw_edge': (189, 232, 248),         # light down the left edge, then beside the cream stripe
    'bw_left': (169, 215, 237),
    'bw_shade': (88, 150, 185),         # the shade down the right, the lit rim beyond it
    'bw_rim': (154, 210, 236),
    'bw_ring_face': (144, 201, 229),    # a moulded ring: its face, the light along its top, its sloping top, its edge lines
    'bw_ring_light': (170, 219, 240),
    'bw_ring_bevel': (120, 186, 220),
    'bw_ring_line': (66, 140, 185),
    'bw_shoulder_shade': (115, 179, 209),
    'bw_neck': (146, 200, 218),
    'bw_neck_shade': (88, 157, 190),
    'bw_collar_line': (42, 112, 154),
    'bw_cap': (29, 122, 204),           # its cap: side, top, light, shade, ribs
    'bw_cap_top': (50, 138, 208),
    'bw_cap_light': (165, 214, 246),
    'bw_cap_shade': (18, 94, 181),
    'bw_cap_rib': (9, 62, 132),
    'bw_left_dark': (131, 191, 222),    # the bottle again: the darker band inside the left edge, its plastic's rim above the water,
    'bw_air_rim': (156, 208, 227),      # the collar, the deep water in the bottom ring and below it
    'bw_collar': (161, 210, 229),
    'bw_deep': (106, 175, 211),
    'bw_bottom': (117, 182, 215),
    'up_air': (232, 234, 227),          # the wash bottle (Ultrapure Water): its frosted plastic above the water, then by angle
    'up_air_mid': (216, 226, 226),      # to screen right its middle tone, shade and lit rim
    'up_air_shade': (180, 192, 196),
    'up_air_rim': (209, 220, 219),
    'up_crease': (184, 196, 199),       # the line where the shoulder meets the neck
    'up_edge': (228, 230, 223),         # its wall's edge down the left, in the water
    'up_water_left': (203, 224, 235),
    'up_glint': (244, 247, 244),        # the light down the left, in the water
    'up_water': (194, 218, 231),        # the water seen through it, by angle as above
    'up_water_mid': (186, 214, 229),
    'up_water_shade': (150, 181, 197),
    'up_water_rim': (204, 219, 223),
    'up_surface': (204, 227, 241),      # the water's top, its right part, its front edge
    'up_surface_shade': (188, 216, 234),
    'up_surface_edge': (230, 243, 247),
    'up_floor': (206, 230, 242),        # the bottle's floor seen through the water, the band along its foot
    'up_bottom': (193, 215, 221),
    'up_tube': (211, 224, 223),         # the dip tube: in the air (body, edges, light), in the water, its cut end
    'up_tube_edge': (192, 211, 217),
    'up_tube_light': (253, 250, 237),
    'up_tube_wet': (203, 223, 228),
    'up_tube_wet_edge': (160, 195, 216),
    'up_tube_wet_light': (240, 245, 241),
    'up_tube_end': (149, 185, 206),
    'up_spout': (216, 225, 224),        # the spout: its middle tone, shade, light, lit rim, the bore at its tip
    'up_spout_shade': (193, 210, 214),
    'up_spout_light': (253, 250, 236),
    'up_spout_rim': (232, 237, 236),
    'up_bore': (8, 40, 72),
    'up_cap': (84, 168, 231),           # its cap: side, top, shade, grooves (lit and shaded side), top edge, its glint
    'up_cap_top': (91, 174, 235),
    'up_cap_shade': (72, 155, 217),
    'up_cap_groove': (42, 113, 170),
    'up_cap_groove_dark': (31, 98, 154),
    'up_cap_edge': (154, 204, 239),
    'hw_cream': (254, 243, 208),        # the radiator (Hot Water): its cream enamel by tone, and the rim where it turns away
    'hw_cream_light': (253, 252, 232),
    'hw_cream_shade': (213, 202, 176),
    'hw_cream_rim': (222, 210, 185),
    'hw_brass': (210, 146, 44),         # its valve's brass
    'hw_brass_light': (253, 235, 153),
    'hw_brass_shade': (131, 86, 21),
    'hw_brass_rim': (225, 156, 46),
    'hw_wheel': (236, 50, 48),          # the handwheel: its red, its gloss, its shade and the rim where it turns away
    'hw_wheel_light': (252, 122, 76),
    'hw_wheel_shade': (154, 20, 31),
    'hw_wheel_rim': (234, 41, 51),
    'hw_heat': (253, 144, 10),          # the heat lines and the light along them
    'hw_heat_light': (254, 224, 150),
    'oil_sheen':   (126, 78, 16),       # the amber sheen marbled through used oil (AI Oil Waste icon)
    'oil_stream':  (222, 140, 10),      # the stream of oil from Lubricant's oiler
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
