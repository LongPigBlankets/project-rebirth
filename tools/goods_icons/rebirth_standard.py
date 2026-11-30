"""Project Rebirth goods icons: the shared standard.

A small set of camera views, one light, one canvas, two line weights, one ink, one palette, one
reflection rule and one stipple rule for every good. Builders read these values; nothing here is
tuned per icon. Pure Python (no bpy), so both the 3D builders and the 2D export import it.

The geometry and export machinery come from the Carbon and Capital kit (kit/). The look does
not: the camera, the light, the reflective materials and the stipple below are Rebirth's own.
"""
import os

RB_STANDARD_REVISION = 'rebirth_goods_v9'

# Style. 'stepped': a gloss material takes two flat tones (shade and mid) and its relief lines
# take a third. 'flat': one flat tone per material, with every reflection in the paper cream, so
# form is carried only by the cream shapes, the dots and the ink, as on a poster printed from a
# few inks. The owner leans to flat (2026-11-30) but wants to compare both on a more colourful
# good before settling, so both stay. Set RB_STYLE in the environment to choose; builders do
# not change.
RB_STYLE = os.environ.get('RB_STYLE', 'flat')

# Canvas (Goods icon spec: 512 x 512 RGBA, about 8% transparent padding at the widest extent).
RB_CANVAS = 512
RB_MARGIN = 0.08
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
# The inside of a hollow part is in shadow: its lit value is lowered by this much, which puts
# first-level dots on an inside face that looks at the camera.
RB_RECESS_SHADOW = 0.33
# On dark materials ink dots would not show, so the dots are pale.
RB_STIPPLE_ON_DARK = {'below_luma': 72, 'rgb': (158, 166, 178), 'strength': 0.62}

# Palette: 8-bit sRGB. Matte materials take three flat steps (shade, mid, lit). Gloss materials
# take two (shade, mid) and use `lit` for the reflection halo, with the cream core on top.
RB_GLOSS_SHADE_BELOW = 0.66
RB_PALETTE = {
    'enamel_black': {'ramp': ((14, 21, 33), (22, 30, 44), (66, 76, 94)), 'gloss': True},
    'steel':        {'ramp': ((112, 122, 138), (158, 168, 182), (214, 220, 226)), 'gloss': True},
    'steel_dark':   {'ramp': ((50, 58, 74), (76, 86, 104), (134, 144, 160)), 'gloss': True},
    'cream':        {'ramp': ((206, 192, 160), (236, 224, 194), (253, 244, 218)), 'gloss': False},
}
RB_FLAT = {
    'cream_print': RB_CREAM,            # printed marks and labels
    'bore':        (16, 32, 56),        # openings, slots and bores: the ink colour
}
