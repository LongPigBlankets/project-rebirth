"""Corners, merges and continuous runs for the flat conveyors, from the straight belts' own parts and materials.
blender -b --factory-startup --python-exit-code 1 --python tools/blender/conveyor_piece_builder.py -- --output DIR [--only TEXT]

For each grade and width it writes these models beside the installed straight:
  *_run     start, mid and end of a belt that runs on across several 4 m sections: one loop, one drive at the head
  *_half    a straight one tile (2 m) long, so that a route can cover any number of tiles; *_half_run as *_run
  *_corner  a quarter turn in one tile (2 x 2 tiles for the paired belts). Grades 1 and 2 turn on driven tapered
            rollers; Grades 3 and 4 on a curved belt between conical pulleys
  *_merge   a through belt with a roller table let into its east side
Corner and merge look the same with the flow reversed, so one model serves left and right, joining and leaving.
Axes are Godot's: X east, Y up, Z south; a straight carries goods from -Z to +Z at 0.80 m.
"""
import argparse, json, math, random, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, str(Path(__file__).resolve().parent))
import curved_shapes
import dataclasses
import flat_conveyor_builder as F
from workshop_mesh import Build, xyz

ROOT = Path(__file__).resolve().parents[2]
STRAIGHTS = ROOT/'assets/conveyors/flat'
R, THICK, TOP = F.R, F.THICK, .80
LANES = {'single': [0], 'double': [-.45, .45]}
WRAP = {'near': 16, 'medium': 10, 'far': 6}  # as the straights', whose drums are cut to fit
NAMES = {'canvas': 'Conveyor_Canvas', 'rubber': 'Conveyor_Rubber', 'wood': 'Workshop_Timber', 'iron': 'Workshop_Iron',
         'steel': 'Workshop_SatinSteel', 'alloy': 'Workshop_DarkAlloy', 'orange': 'Conveyor_Manufacturing_Orange',
         'sheet': 'Conveyor_Clean_Grey_Guard', 'green': 'Workshop_BeaconGreen', 'black': 'Workshop_CableBlack'}


def base(ob): return ob.name.split('.')[0]


@dataclasses.dataclass
class Look:
    """What each grade is made of; the same choices as the straight belts."""
    grade: int
    def __post_init__(self):
        g, m = self.grade, F.M
        self.frame = m['wood'] if g == 1 else m['steel'] if g == 2 else m['alloy']
        self.belt = m['canvas'] if g == 1 else m['rubber']
        self.metal = m['iron'] if g == 1 else m['steel']
        self.fitting = m['iron'] if g == 1 else m['alloy']


# ------------------------------------------------------------------ belts
def belt(b, x, mat, half, tail=True, head=True):
    """A belt loop along Z from -half to +half. An open end is cut square on the tile edge, where the next one starts."""
    n = WRAP[b.lod]; yc = TOP-R; c = half-R-.010; profile = []
    z0, z1 = (-c if tail else -half), (c if head else half)
    if head: profile += [(yc+R*math.cos(j*math.pi/n), z1+R*math.sin(j*math.pi/n), yc, z1) for j in range(n+1)]
    else: profile += [(TOP, z1, yc, z1), None, (yc-R, z1, yc, z1)]
    if tail: profile += [(yc-R*math.cos(j*math.pi/n), z0-R*math.sin(j*math.pi/n), yc, z0) for j in range(n+1)]
    else: profile += [(yc-R, z0, yc, z0), None, (TOP, z0, yc, z0)]
    points = [p for p in profile if p]; gaps = set(); k = -1
    for p in profile:
        if p is None: gaps.add(k)
        else: k += 1
    verts, faces, along = [], [], [z1]
    for i, (y, z, cy, cz) in enumerate(points):
        if i: along.append(along[-1]+math.dist(points[i][:2], points[i-1][:2]))
        for r in (R, R-THICK):
            for dx in (-.4, .4): verts.append((x+dx, cy+(y-cy)*r/R, cz+(z-cz)*r/R))
    for i in range(len(points)):
        j = (i+1) % len(points); a, d = i*4, j*4
        if i in gaps: continue
        faces += [(a, a+1, d+1, d), (a+2, d+2, d+3, a+3), (a, d, d+2, a+2), (a+1, a+3, d+3, d+1)]
    for i in range(len(points)):
        if i in gaps: faces += [(i*4, i*4+1, i*4+3, i*4+2), (i*4+4, i*4+6, i*4+7, i*4+5)]
    ob = b.mesh('Endless_flat_belt', verts, faces, mat); curved_shapes.smooth(ob); uv = ob.data.uv_layers.active
    top = {0, len(points)-1}
    for face in ob.data.polygons:
        ids = [ob.data.loops[li].vertex_index//4 for li in face.loop_indices]
        for li in face.loop_indices:
            v = ob.data.loops[li].vertex_index; i = v//4
            # The carrying run is measured by its place on the tile, so the weave lines up from section to section.
            uv.data[li].uv = ((ob.data.vertices[v].co.x-x)*4, points[i][1] if set(ids) <= top else along[i])
    return ob


# ------------------------------------------------------------------ run sections
END_PARTS = ('End_drum', 'Nose_transfer_lip', 'Nose_lip_stiffener', 'Nose_lip_mount', 'Common_pulley_axle', 'Bearing_pillow',
             'Bearing_cap', 'Bearing_bolt', 'Tension_screw_block', 'Takeup_screw')
DRIVE_PARTS = ('External_shaft_coupling', 'Shaft_end_flange', 'Shaft_guard', 'Shaft_guard_mount', 'Reduction_gearbox', 'Electric_gearmotor',
               'Motor_end_cover', 'Motor_cooling_ring', 'Motor_mount', 'Motor_support', 'Sealed_drum_motor_end', 'Drive_electronics',
               'Drive_status_strip', 'Drive_guard_orange')
REPLACED = ('Endless_flat_belt', 'Slider_bed', 'Longitudinal_frame', 'Iron_edge_guide', 'Outer_guide', 'Control_conduit')
SENSORS = ('Photoeye_bracket', 'Photoeye_lens')


def build_run(grade, variant, part, lod):
    """The installed straight with its ends opened: `start` has only a tail, `end` only a head and the drive, `mid` neither."""
    tail, head = part == 'start', part == 'end'
    col = F.build(grade, variant, lod); look = Look(grade)
    for ob in list(col.objects):
        name = base(ob); z = -sum(v.co.y for v in ob.data.vertices)/len(ob.data.vertices)
        opened = name in END_PARTS and not (tail if z < 0 else head)
        if opened or name in REPLACED or (not head and name in DRIVE_PARTS) or (part == 'mid' and name in SENSORS):
            bpy.data.objects.remove(ob, do_unlink=True)
    b = Build(lod, col, F.M['steel'], None); outer = max(LANES[variant])+.49
    def rail(name, closed, x, y, size, mat):
        """A lengthwise member that stops short of a closed end and reaches the tile edge at an open one."""
        z0, z1 = (-closed if tail else -2), (closed if head else 2)
        b.box(name, (x, y, (z0+z1)/2), (size[0], size[1], z1-z0), mat)
    for x in LANES[variant]:
        belt(b, x, look.belt, 2, tail, head)
        rail('Slider_bed', F.C, x, .770, (.76, .020), look.metal)
    for sign in (-1, 1):
        x = sign*outer
        rail('Longitudinal_frame', 1.955, x, .658, (.105, .215), look.frame)
        if grade == 1: rail('Iron_edge_guide', 1.775, x, .81, (.045, .10), F.M['iron'])
        else: rail('Outer_guide', 1.775, x, .822, (.045, .105), F.M['steel'])
    if grade >= 3:
        z0, z1 = (-1.5 if tail else -2), (1.32 if head else 2); x = outer+.13
        b.tube('Control_conduit', ([(x, .55, z0)] if tail else [])+[(x, .48, z0), (x, .48, z1)], .016, F.M['black'])
    return col


LEGS = ('Support_leg', 'Ground_shoe', 'Levelling_screw', 'Leg_mounting_plate', 'Low_cross_tie', 'Frame_knee_brace')
CENTRED = ('Return_idler', 'Return_roller_axle', 'Return_bearing_hanger', 'Guide_standoff', 'Removable_guard', 'Orange_panel_inlay',
           'Quarter_turn_fastener', 'Panel_reinforcement_rib')


def build_half(grade, variant, part, lod):
    """The straight in half its length, from the same parts: each end's fittings moved in by a metre, the middle's kept."""
    tail, head = part in ('half', 'start'), part in ('half', 'end')
    col = F.build(grade, variant, lod); look = Look(grade)
    for ob in list(col.objects):
        name = base(ob); z = -sum(v.co.y for v in ob.data.vertices)/len(ob.data.vertices); move = None
        if name in END_PARTS or name in SENSORS: move = (1 if tail else None) if z < 0 else (-1 if head else None)
        elif name in DRIVE_PARTS: move = -1 if head else None
        elif name in LEGS:
            # A section on its own stands on two pairs of legs; in a run its neighbours carry the open ends.
            if part == 'half': move = -math.copysign(.96, z)
            elif z < 0: move = 1.38
        elif name == 'Frame_iron_band': move = -math.copysign(.56, z)
        elif name in CENTRED and abs(z) < .5: move = 0
        if move is None: bpy.data.objects.remove(ob, do_unlink=True); continue
        for v in ob.data.vertices: v.co.y -= move
    b = Build(lod, col, F.M['steel'], None); outer = max(LANES[variant])+.49
    def rail(name, closed, x, y, size, mat):
        z0, z1 = (-closed if tail else -1), (closed if head else 1)
        b.box(name, (x, y, (z0+z1)/2), (size[0], size[1], z1-z0), mat)
    for x in LANES[variant]:
        belt(b, x, look.belt, 1, tail, head)
        rail('Slider_bed', F.C-1, x, .770, (.76, .020), look.metal)
    for sign in (-1, 1):
        x = sign*outer
        rail('Longitudinal_frame', .955, x, .658, (.105, .215), look.frame)
        if grade == 1: rail('Iron_edge_guide', .775, x, .81, (.045, .10), F.M['iron'])
        else: rail('Outer_guide', .775, x, .822, (.045, .105), F.M['steel'])
    if grade >= 3:
        z0, z1 = (-.5 if tail else -1), (.32 if head else 1); x = outer+.13
        b.tube('Control_conduit', ([(x, .55, z0)] if tail else [])+[(x, .48, z0), (x, .48, z1)], .016, F.M['black'])
    return col


# ------------------------------------------------------------------ merge
def post(b, look, x, z, turn=0):
    """One leg with its shoe, as on the straights."""
    g = look.grade
    b.box('Support_leg', (x, .38 if g >= 3 else .31, z), (.14, .48 if g >= 3 else .62, .18), look.frame)
    b.box('Ground_shoe', (x, .028, z), (.24, .055, .28), look.fitting)
    if g >= 3:
        b.cyl('Levelling_screw', (x, .09, z), .041, .12, F.M['steel']); b.box('Leg_mounting_plate', (x, .50, z), (.14, .10, .25), F.M['orange'])


def motor(b, look, place):
    """The straights' drive on a corner's or merge's quiet side. `place(out, y, along)` maps to the model's axes, with
    `out` measured outward from the frame."""
    g, m = look.grade, F.M
    def block(name, o, y, t, so, sy, st, mat):
        corners = [(o+i*so/2, y+j*sy/2, t+k*st/2) for i, j, k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        return b.mesh(name, [place(*c) for c in corners], [(0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)], mat)
    def rod(name, o0, o1, y, t, r, mat): return b.tube(name, [place(o0, y, t), place(o1, y, t)], r, mat)
    if g == 1:
        rod('External_shaft_coupling', .04, .31, .666, 0, .063, m['iron']); rod('Shaft_end_flange', .285, .315, .666, 0, .085, m['steel'])
        block('Shaft_guard', .16, .80, 0, .30, .03, .24, m['orange']); block('Shaft_guard_mount', .05, .775, 0, .03, .05, .24, m['iron'])
    elif g < 4:
        box = block('Reduction_gearbox', .16, .625, 0, .19, .33, .35, m['orange'] if g == 2 else m['alloy'])
        if b.lod == 'near': F.bevel(box, .035)
        rod('Electric_gearmotor', .215, .465, .56, 0, .13, m['alloy']); rod('Motor_end_cover', .462, .497, .56, 0, .12, m['steel'])
        if b.lod != 'far':
            for j in range(6): rod('Motor_cooling_ring', .2655+j*.035, .2745+j*.035, .56, 0, .138, m['alloy'])
        block('Motor_mount', .29, .41, 0, .42, .04, .26, m['steel']); b.beam('Motor_support', place(0, .49, 0), place(.29, .41, 0), .07, m['alloy'])
    else:
        rod('Sealed_drum_motor_end', .06, .14, .666, -.42, .10, m['steel'])
        box = block('Drive_electronics', .15, .58, 0, .19, .26, .46, m['sheet'])
        if b.lod == 'near': F.bevel(box, .035)
        block('Drive_status_strip', .25, .62, 0, .008, .025, .21, m['green'])


def build_merge(grade, variant, lod):
    half = 1 if variant == 'single' else 2
    col, b, look = fresh(grade, f'g{grade}_{variant}_merge_{lod}', lod); m = F.M
    lanes = LANES[variant]; outer = max(lanes)+.49; c = half-R-.010; yc = TOP-R
    # The table is as wide as whatever can meet it: one belt on a single, a pair or two singles on a double.
    wide = .49 if variant == 'single' else 1.49
    for x in lanes:
        belt(b, x, look.belt, half); b.box('Slider_bed', (x, .770, 0), (.76, .020, 2*c), look.metal)
        for z in (-c, c): b.cyl('End_drum', (x, yc, z), (R-THICK)*math.cos(math.pi/(2*WRAP[lod]))-.001, .83, look.metal, axis='x')
        for z in ([0] if half == 1 else [-1.15, 0, 1.15]): b.cyl('Return_idler', (x, .502, z), .030, .82, m['iron'], axis='x')
    for sign in (-1, 1):
        b.box('Nose_transfer_lip', (0, .7975, sign*(half-.0225)), (2*outer+.08, .005, .045), look.metal)
        b.box('Nose_lip_stiffener', (0, .773, sign*(half-.004)), (2*outer+.08, .050, .008), look.metal)
        b.cyl('Common_pulley_axle', (0, yc, sign*c), .032, 2*outer+.10, m['steel'], axis='x')
        x = sign*outer
        b.box('Longitudinal_frame', (x, .658, 0), (.105, .215, 2*half-.09), look.frame)
        for z in (-c, c):
            b.box('Nose_lip_mount', (x, .775, math.copysign(half-.044, z)), (.070, .045, .045), look.metal)
            b.box('Bearing_pillow', (x, yc, z), (.15, .19, .23), m['iron'] if grade < 3 else m['alloy'])
            b.cyl('Bearing_cap', (x+sign*.083, yc, z), .069, .025, m['steel'], axis='x')
        for z in (-half+.62, half-.62): post(b, look, x, z)
    for z in (-half+.62, half-.62): b.box('Low_cross_tie', (0, .24, z), (2*outer, .10, .12), look.frame)
    for sign in (-1, 1): b.beam('Side_diagonal', (sign*outer, .20, -half+.7), (sign*outer, .52, half-.7), .045, look.fitting)
    guide_y, guide_h = (.81, .10) if grade == 1 else (.822, .105); guide = m['iron'] if grade == 1 else m['steel']
    reach = half-.225
    # West: an unbroken guide, raised where goods arrive so that they square up against it.
    b.box('Outer_guide', (-outer, guide_y, 0), (.045, guide_h, 2*reach), guide)
    b.box('Stop_rail', (-outer, .935, 0), (.040, .05, 2*wide+.30), guide)
    for z in (-wide-.10, 0, wide+.10): b.box('Stop_rail_post', (-outer-.035, .83, z), (.03, .26, .05), look.fitting)
    # East: the table. Its rollers run level with the belt from the frame to the tile edge.
    edge = half; first = outer+.095; last = edge-.045; count = max(4, round((last-first)/.078)+1)
    banks = [(-wide+.03, wide-.03)] if variant == 'single' else [(-wide+.03, -.52), (-.48, .48), (.52, wide-.03)]
    b.box('Transfer_plate', (outer+.012, .7975, 0), (.094, .005, 2*wide), look.metal)
    b.box('Table_edge_lip', (edge-.006, .7975, 0), (.012, .005, 2*wide+.06), look.metal)
    b.box('Table_edge_angle', (edge-.004, .757, 0), (.008, .080, 2*wide+.06), look.metal)
    for z0, z1 in banks:
        for i in range(count if lod != 'far' else (count+1)//2):
            x = first+(last-first)*i/((count if lod != 'far' else (count+1)//2)-1)
            b.cyl('Table_roller', (x, .770, (z0+z1)/2), .030, z1-z0, look.metal, axis='z')
    for z in [-wide, wide]+([-.50, .50] if variant == 'double' else []):
        side = abs(z) == wide
        b.box('Table_side', ((outer+edge)/2+.03, .700, z), (edge-outer-.06, .13, .055 if side else .03), look.frame)
        if side:
            s = math.copysign(1, z); middle = (outer+edge)/2+.05; span = edge-outer-.16
            # The table's outer faces carry the grade's guards, like the side of a straight.
            if grade == 2: b.box('Drive_guard_orange', (middle, .700, z+s*.034), (span, .085, .014), m['orange'])
            elif grade >= 3:
                b.box('Removable_guard', (middle, .700, z+s*.036), (span, .165, .018), m['sheet'] if grade == 4 else m['steel'])
                b.box('Orange_panel_inlay', (middle, .660, z+s*.048), (span-.08, .050, .008), m['orange'])
                if grade == 4 and lod != 'far':
                    for f in (-.3, 0, .3): b.box('Panel_reinforcement_rib', (middle+f*span, .735, z+s*.050), (.030, .055, .016), m['alloy'])
            b.box('Table_guide', ((outer+.17+edge)/2, guide_y, z), (edge-outer-.17, guide_h, .045), guide)
            # A flare turns the corner between the two guides.
            b.beam('Flared_guide', (outer+.19, guide_y, z), (outer, guide_y, z+s*.19), .045, guide, guide_h)
            if reach > abs(z)+.19: b.box('Outer_guide', (outer, guide_y, s*(abs(z)+.18+reach)/2), (.045, guide_h, reach-abs(z)-.18), guide)
    for z in ([-wide, wide] if variant == 'single' else [-wide, -.50, .50, wide]):
        b.box('Table_leg', (edge-.12, .335, z), (.09, .60, .09), look.frame); b.box('Table_shoe', (edge-.12, .028, z), (.17, .055, .20), look.fitting)
    b.box('Table_tie', (edge-.12, .30, 0), (.06, .08, 2*wide), look.frame)
    # The drive sits on the quiet side and turns both drums through a long chain case.
    b.box('Chain_case', (-outer-.075, .660, 0), (.045, .150, 2*c-.24), m['orange'] if grade == 2 else look.fitting)
    if grade >= 3:
        spans = [0] if half == 1 else [-.95, .95]
        for z in spans:
            b.box('Removable_guard', (-outer-.108, .66, z), (.024, .20, .62 if half == 1 else .94), m['sheet'] if grade == 4 else m['steel'])
            b.box('Orange_panel_inlay', (-outer-.123, .600, z), (.010, .060, .46 if half == 1 else .75), m['orange'])
        for z in (-half+.36, half-.36):
            for sign in (-1, 1):
                x = sign*(outer+.035); b.box('Photoeye_bracket', (x, .876, z), (.09, .14, .08), m['alloy'])
                b.cyl('Photoeye_lens', (x-sign*.048, .910, z), .022, .009, m['green'] if sign == 1 else m['black'], axis='x')
    motor(b, look, lambda o, y, t: (-outer-o-.010, y, t))
    return col


# ------------------------------------------------------------------ corner
class Arc:
    """Polar helpers about the tile corner the turn goes round. Angle 0 is the north edge (straight belt arriving from
    -Z), 90 degrees the east edge."""
    def __init__(self, b, half): self.b, self.s = b, half

    def at(self, r, a, y, side=0):
        """Point at radius r, angle a (degrees), `side` metres further along the direction of travel."""
        t = math.radians(a)
        return (self.s-r*math.cos(t)+side*math.sin(t), y, -self.s+r*math.sin(t)+side*math.cos(t))

    def sector(self, name, r0, r1, y0, y1, a0, a1, steps, mat, circumscribe=False, uv=None):
        """A bent bar of rectangular section. y may depend on radius: pass (at r0, at r1)."""
        (l0, l1), (h0, h1) = (y0 if isinstance(y0, tuple) else (y0, y0)), (y1 if isinstance(y1, tuple) else (y1, y1))
        grow = 1/math.cos(math.radians((a1-a0)/steps/2)) if circumscribe else 1; verts = []; faces = []
        for i in range(steps+1):
            a = a0+(a1-a0)*i/steps; g = grow if 0 < i < steps else 1
            verts += [self.at(r0*g, a, l0), self.at(r1*g, a, l1), self.at(r1*g, a, h1), self.at(r0*g, a, h0)]
        for i in range(steps):
            for k in range(4): faces.append((i*4+k, i*4+(k+1) % 4, i*4+4+(k+1) % 4, i*4+4+k))
        faces += [(3, 2, 1, 0), tuple(steps*4+k for k in range(4))]
        ob = self.b.mesh(name, verts, faces, mat)
        if not circumscribe: curved_shapes.smooth(ob)
        layer = ob.data.uv_layers.active  # Along the bar and round its section, in metres, as on the straights.
        for face in ob.data.polygons:
            for li in face.loop_indices:
                v = ob.data.loops[li].vertex_index; i, k = divmod(v, 4); r = (r0, r1, r1, r0)[k]; y = (l0, l1, h1, h0)[k]
                layer.data[li].uv = (math.radians(a0+(a1-a0)*i/steps)*(r0+r1)/2, r+y)
        return ob

    def block(self, name, r, a, y, size, mat, side=0):
        """A box standing square to the radius; size is (radial, up, along)."""
        c = [self.at(r+i*size[0]/2, a, y+j*size[1]/2, side+k*size[2]/2) for i, j, k in
             [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        return self.b.mesh(name, c, [(0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)], mat)

    def cone(self, name, r0, r1, a, k, mat, cap=0, n=None):
        """A tapered roller lying on a radius. Its radius is k times the distance from the turn's centre, so its top
        line is level and it rolls without scrubbing."""
        n = n or {'near': 12, 'medium': 8, 'far': 6}[self.b.lod]; verts = []
        for r in (r0, r1):
            # Inside a belt the cone clears the flats of the wrapped loop.
            rad = (k*r-cap)*math.cos(math.pi/(2*WRAP[self.b.lod]))-.001 if cap else k*r
            for i in range(n):
                t = math.tau*i/n
                verts.append(self.at(r, a, TOP-k*r+rad*math.cos(t), rad*math.sin(t)))
        ob = self.b.mesh(name, verts, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], mat)
        curved_shapes.smooth(ob); return ob


def curved_belt(arc, r0, r1, k, a0, a1, mat):
    """A belt that turns on the flat between two conical pulleys. Its carrying side is level; its return side dips
    outward, following the cones."""
    b = arc.b; n = WRAP[b.lod]; steps = {'near': 16, 'medium': 10, 'far': 6}[b.lod]
    # Each profile point is (degrees along the turn, tangent offset / cone radius, height below the cone's axis / radius).
    profile = [(a0+(a1-a0)*i/steps, 0, 1) for i in range(steps+1)]
    profile += [(a1, math.sin(j*math.pi/n), math.cos(j*math.pi/n)) for j in range(1, n+1)]
    profile += [(a1+(a0-a1)*i/steps, 0, -1) for i in range(1, steps+1)]
    profile += [(a0, -math.sin(j*math.pi/n), -math.cos(j*math.pi/n)) for j in range(1, n)]
    verts = []; along = [0]
    for i, (a, t, u) in enumerate(profile):
        for skin in (0, THICK):
            for r in (r0, r1):
                rad = k*r; verts.append(arc.at(r, a, TOP-rad+(rad-skin)*u, (rad-skin)*t))
    middle = [((Vector(verts[i*4])+Vector(verts[i*4+1]))/2) for i in range(len(profile))]
    for i in range(1, len(profile)): along.append(along[-1]+(middle[i]-middle[i-1]).length)
    total = along[-1]+(middle[0]-middle[-1]).length; faces = []
    for i in range(len(profile)):
        a, d = i*4, (i+1) % len(profile)*4
        faces += [(a, a+1, d+1, d), (a+2, d+2, d+3, a+3), (a, d, d+2, a+2), (a+1, a+3, d+3, d+1)]
    ob = b.mesh('Curved_belt', verts, faces, mat); curved_shapes.smooth(ob); uv = ob.data.uv_layers.active
    for face in ob.data.polygons:
        ids = [ob.data.loops[li].vertex_index//4 for li in face.loop_indices]; seam = 0 in ids and len(profile)-1 in ids
        for li in face.loop_indices:
            v = ob.data.loops[li].vertex_index; uv.data[li].uv = ((v % 2)*(r1-r0)*4, total if seam and v//4 == 0 else along[v//4])
    return ob


def build_corner(grade, variant, lod):
    half = 1 if variant == 'single' else 2
    col, b, look = fresh(grade, f'g{grade}_{variant}_corner_{lod}', lod); m = F.M; arc = Arc(b, half)
    lanes = LANES[variant]; outer = max(lanes)+.49; inside, outside = half-outer, half+outer
    fine = {'near': 20, 'medium': 12, 'far': 7}[lod]; guide = m['iron'] if grade == 1 else m['steel']
    for a, turn in ((0, 1), (90, -1)):
        # Fixed lips level with the neighbours' own, at both edges.
        arc.block('Nose_transfer_lip', half, a, .7975, (2*outer+.08, .005, .016), look.metal, turn*.008)
        arc.block('Nose_lip_stiffener', half, a, .770, (2*outer+.08, .052, .008), look.metal, turn*.004)
    if grade < 3:
        # Live rollers: thick at the outside, thin at the inside.
        r0, r1 = inside+.065, outside-.075; count = 13 if variant == 'single' else 25; k = .0505 if variant == 'single' else .0268
        if lod == 'far': count = (count+1)//2
        for i in range(count):
            a = 90*(i+.5)/count; arc.cone('Tapered_roller', r0, r1, a, k, look.metal)
            if lod == 'near':
                b.tube('Roller_axle', [arc.at(inside-.065, a, TOP-k*(inside-.065)), arc.at(r0+.01, a, TOP-k*r0)], .012, m['steel'])
    else:
        k = .10/(outside-.09); wrap = math.degrees(k+.0105/(inside+.09))
        for x in lanes:
            curved_belt(arc, half+x-.4, half+x+.4, k, wrap, 90-wrap, look.belt)
            arc.sector('Slider_bed', half+x-.38, half+x+.38, .757, .779, 2.2*wrap, 90-2.2*wrap, fine, m['steel'])
        for a in (wrap, 90-wrap):
            arc.cone('Conical_pulley', inside+.05, outside-.05, a, k, m['steel'], THICK, n={'near': 20, 'medium': 12, 'far': 8}[lod])
            b.tube('Common_pulley_axle', [arc.at(inside-.08, a, TOP-k*(inside-.08)), arc.at(outside+.08, a, TOP-k*(outside+.08))], .018, m['steel'])
            for r in (inside, outside):
                arc.block('Bearing_pillow', r, a, TOP-k*r-.035, (.15, .15, min(.16, 2*r*math.sin(math.radians(wrap))-.012)), m['alloy'])
        # Small wheels hold the belt's outer edge down and out against the pull of the turn.
        if lod != 'far':
            for a in range(18, 80, 9 if variant == 'single' else 6):
                b.cyl('Edge_retainer', arc.at(outside-.062, a, .815), .022, .020, m['black'])
                arc.block('Edge_retainer_arm', outside-.045, a, .832, (.070, .012, .024), m['alloy'])
    # Frames. Grade 1's are straight lengths of timber, strapped with iron where they meet.
    pieces = 5 if grade == 1 else fine
    for r in (inside, outside):
        trim = math.degrees(.022/r)
        arc.sector('Curved_frame', r-.0525, r+.0525, .5505, .7655, trim, 90-trim, pieces, look.frame, circumscribe=grade == 1)
        y, h = (.81, .10) if grade == 1 else (.822, .105); lead = math.degrees(.05/r)
        arc.sector('Curved_guide', r-.0225, r+.0225, y-h/2, y+h/2, lead, 90-lead, fine, guide)
        if grade == 1:
            for i in range(1, pieces):
                if r == outside or i in (2, 3): arc.block('Frame_iron_band', r*1.006, 90*i/pieces, .658, (.135, .235, .07), m['iron'])
        elif lod != 'far':
            for a in ((12, 45, 78) if r == outside else (45,)): arc.block('Guide_standoff', r, a, .75, (.10, .12, .065), m['alloy'])
    # Legs: a tripod under the single turn, braced pairs under the double.
    feet = [(inside, 45), (outside, 11), (outside, 79)] if variant == 'single' else [(inside, 14), (inside, 76), (outside, 8), (outside, 31), (outside, 59), (outside, 82)]
    for r, a in feet:
        arc.block('Support_leg', r, a, .38 if grade >= 3 else .31, (.14, .48 if grade >= 3 else .62, .16), look.frame)
        arc.block('Ground_shoe', r, a, .028, (.24, .055, .26), look.fitting)
        if grade >= 3:
            b.cyl('Levelling_screw', arc.at(r, a, .09), .041, .12, m['steel']); arc.block('Leg_mounting_plate', r, a, .50, (.15, .10, .22), m['orange'])
    ties = [((inside, 45), (outside, 11)), ((inside, 45), (outside, 79))] if variant == 'single' else \
           [((inside, 14), (outside, 8)), ((inside, 14), (outside, 31)), ((inside, 76), (outside, 59)), ((inside, 76), (outside, 82))]
    for p, q in ties: b.beam('Low_cross_tie', arc.at(*p, .24), arc.at(*q, .24), .10, look.frame, .08)
    # The chain that turns the rollers, or the pulleys, runs round the outside under a cover.
    r = outside+.075
    arc.sector('Chain_case', r-.040, r+.022, .585, .735, 7, 83, fine, look.fitting if grade != 2 else m['steel'])
    if grade == 2: arc.sector('Drive_guard_orange', r+.022, r+.034, .60, .72, 16, 74, fine, m['orange'])
    if grade >= 3:
        spans = [(8, 34), (56, 82)] if variant == 'single' else [(6, 22), (24, 39), (51, 66), (68, 84)]
        for a0, a1 in spans:
            arc.sector('Removable_guard', r+.018, r+.042, .56, .76, a0, a1, max(3, fine//3), m['sheet'] if grade == 4 else m['steel'])
            pad = (a1-a0)*.10; arc.sector('Orange_panel_inlay', r+.042, r+.051, .575, .640, a0+pad, a1-pad, max(3, fine//3), m['orange'])
            if grade == 4 and lod != 'far':
                for f in (.25, .5, .75): arc.block('Panel_reinforcement_rib', r+.046, a0+(a1-a0)*f, .690, (.020, .075, .035), m['alloy'])
        for a in (15, 75):
            arc.block('Photoeye_bracket', outside+.035, a, .876, (.09, .14, .08), m['alloy'])
            b.tube('Photoeye_lens', [arc.at(outside-.015, a, .910), arc.at(outside-.006, a, .910)], .022, m['green'])
        b.tube('Control_conduit', [arc.at(outside+.13, a, .48) for a in range(12, 79, 6)], .016, m['black'], 6)
    motor(b, look, lambda o, y, t: arc.at(outside+o+.03, 45, y, t))
    return col


# ------------------------------------------------------------------ checks and export
def fresh(grade, name, lod):
    random.seed(640+grade); col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    return col, Build(lod, col, F.M['steel'], None), Look(grade)


def build(piece, grade, variant, part, lod):
    if piece == 'run': return build_run(grade, variant, part, lod)
    if piece in ('half', 'half_run'): return build_half(grade, variant, part, lod)
    return (build_corner if piece == 'corner' else build_merge)(grade, variant, lod)


def check(col, half, long, carry):
    """Nothing leaves its tiles or the ground, the carrying parts stay level, and no belt cuts through what holds it."""
    solid = {ob: BVHTree.FromPolygons([v.co for v in ob.data.vertices], [list(f.vertices) for f in ob.data.polygons]) for ob in col.objects}
    for ob in col.objects:
        if base(ob) not in ('Endless_flat_belt', 'Curved_belt'): continue
        for other in col.objects:
            # The return rollers are meant to touch the belt's underside.
            if other is not ob and base(other) != 'Return_idler': assert not solid[ob].overlap(solid[other]), (col.name, 'belt cuts', other.name)
    for ob in col.objects:
        for v in ob.data.vertices:
            x, y, z = v.co.x, v.co.z, -v.co.y
            assert abs(x) <= half+.001 and abs(z) <= long+.001 and -.001 <= y <= 1.25, (col.name, ob.name, x, y, z)
            if base(ob) in carry: assert y <= TOP+.0012, (col.name, ob.name, 'above the belt', y)


def load_materials():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name in ('flat_conveyor_g1_single', 'flat_conveyor_g4_single'): bpy.ops.import_scene.gltf(filepath=str(STRAIGHTS/(name+'.glb')))
    F.M = {key: bpy.data.materials[name] for key, name in NAMES.items()}
    for mat in F.M.values(): mat.use_fake_user = True
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
    F.SPEC = {'variants': {v: {'lane_centres_x_m': LANES[v], 'envelope_m': [2 if v == 'single' else 4, 1.25, 4]} for v in LANES}}


CARRY = ('Endless_flat_belt', 'Curved_belt', 'Table_roller', 'Tapered_roller', 'Transfer_plate', 'Nose_transfer_lip', 'Table_edge_lip')


def main(out, only):
    out.mkdir(parents=True, exist_ok=True); report = {}
    for grade in (1, 2, 3, 4):
        for variant in LANES:
            half = 1 if variant == 'single' else 2
            for piece in ('run', 'half', 'half_run', 'corner', 'merge'):
                name = f'flat_conveyor_g{grade}_{variant}_{piece}'
                if only and only not in name: continue
                load_materials(); runtime = []; report[name] = {}
                for lod in ('near', 'medium', 'far'):
                    for part in (('start', 'mid', 'end') if piece.endswith('run') else (piece,)):
                        col = build(piece, grade, variant, part, lod)
                        check(col, half, 2 if piece == 'run' else 1 if piece.startswith('half') else half, CARRY)
                        bpy.ops.object.select_all(action='DESELECT'); obs = list(col.objects)
                        for ob in obs: ob.select_set(True)
                        bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join()
                        ob = bpy.context.object; ob.name = ob.data.name = f'{part}_{lod}'; ob.data.calc_loop_triangles(); runtime.append(ob)
                        report[name][ob.name] = (len(ob.data.loop_triangles), len(ob.data.materials))
                bpy.ops.object.select_all(action='DESELECT')
                for ob in runtime: ob.select_set(True)
                bpy.context.view_layer.objects.active = runtime[0]
                bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')), export_format='GLB', use_selection=True, export_yup=True,
                                          export_apply=True, export_animations=False, export_vertex_color='NAME', export_vertex_color_name='Weathering')
    share_textures(out, report)
    print('CONVEYOR_PIECES', json.dumps(report))


def share_textures(out, names):
    """Point every picture at the file the straight belts already use, by the picture's name."""
    sys.path.insert(0, str(ROOT/'tools')); import dedupe_textures as D
    known = {}
    for glb in STRAIGHTS.glob('flat_conveyor_g?_single.glb'):
        for image in D.read_glb(glb)[0].get('images', []):
            if 'uri' in image: known[Path(image['uri']).stem] = image['uri']
    for name in names:
        document, binary = D.read_glb(out/(name+'.glb'))
        uris = {i: known[image_name] for i, image_name, _ in D.embedded_images(document, binary)}
        D.write_glb(out/(name+'.glb'), *D.externalise(document, binary, uris))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--only', default='')
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:]); main(Path(a.output).resolve(), a.only)
