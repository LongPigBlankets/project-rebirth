"""Approved corner/tee/cross mechanical transmission variants.

Reuses read-only straight-family materials and mesh helpers. All branch cores
stop inside an enclosed distribution casing; no crossed through-shafts or
invented operating gear ratio is modeled. Godot metres, rest-pose groups.
"""
from pathlib import Path
import math
import sys

project = sys.argv[sys.argv.index('--project') + 1]
_straight = Path(project, 'tools/blender/transmission_builder.py').read_text()
exec(compile(_straight.split('\ndef build(b):')[0], 'transmission_straight_helpers', 'exec'))
from mathutils import Matrix

SHAPE = SPEC['id'].rsplit('_', 1)[1]
ARMS = ['west', 'south'] + (['east'] if SHAPE != 'corner' else []) + (['north'] if SHAPE == 'cross' else [])
HAS_DECK = GRADE == 3 and SHAPE != 'corner'
CASE_WIDTH = (1.48 if GRADE == 2 else 1.76) if SHAPE == 'cross' else (1.32 if GRADE == 2 else (1.68 if SHAPE == 'corner' else 1.62))
CASE_HALF = CASE_WIDTH/2
CASE_Y0, CASE_Y1 = (.48, 1.50) if GRADE == 2 else (.48, 1.60)
ARM_ANGLE = {'east': 0, 'south': math.pi/2, 'west': math.pi, 'north': -math.pi/2}

if GRADE == 3:
    # The imported family map is already .35 of shared ForgedIron. Re-bake
    # only the neutral junction iron, retaining its original shared grain.
    recoloured_map(OILED_IRON, .06/.35, 'TransmissionJunction_G3_OiledIron')
    OILED_CONCRETE = paint('OiledTransmissionConcrete')
    industrial_finishes.bind(OILED_CONCRETE, project, 'FineConcrete')
    recoloured_map(OILED_CONCRETE, .18, 'TransmissionJunction_G3_Concrete')
    JUNCTION_SATIN = paint('SatinTransmissionSteel')
    industrial_finishes.bind(JUNCTION_SATIN, project, 'SatinSteel')
    recoloured_map(JUNCTION_SATIN, .55, 'TransmissionJunction_G3_SatinSteel')

_straight_finish = finish


def finish(b):
    _straight_finish(b)
    if GRADE == 3:
        # A separate family token preserves the embedded map in Godot, whose
        # compatibility binder intentionally replaces legacy FineConcrete.
        for ob in b.col.objects:
            if ob.type == 'MESH':
                for i, material in enumerate(ob.data.materials):
                    if material == FINISHES['FineConcrete']:
                        ob.data.materials[i] = OILED_CONCRETE
                    elif material == FINISHES['SatinSteel']:
                        ob.data.materials[i] = JUNCTION_SATIN


def radial(point, direction):
    x, y, z = point
    angle = ARM_ANGLE[direction]
    return (x*math.cos(angle)-z*math.sin(angle), y,
            x*math.sin(angle)+z*math.cos(angle))


def arm_space(b, direction, draw):
    """Author one supported east arm, then rotate its complete assembly."""
    before = set(b.col.objects)
    draw()
    # Beam helpers assign location/rotation after creating mesh data. Resolve
    # those transforms before reading matrix_world for the radial rotation.
    bpy.context.view_layer.update()
    rotate = Matrix.Rotation(-ARM_ANGLE[direction], 4, 'Z')
    for ob in set(b.col.objects)-before:
        ob.matrix_world = rotate @ ob.matrix_world
    group = 'Shaft'+direction.title()
    if group in PIVOTS:
        PIVOTS[group] = radial(PIVOTS[group], direction)


def octagon(half, bevel):
    return [(-half+bevel, -half), (half-bevel, -half), (half, -half+bevel),
            (half, half-bevel), (half-bevel, half), (-half+bevel, half),
            (-half, half-bevel), (-half, -half+bevel)]


def shell(b, name, half, y0, y1, wall, bevel, material):
    outer, inner = octagon(half, bevel), octagon(half-wall, bevel-wall*.59)
    vertices = [(x, y, z) for y in (y0, y1) for ring in (outer, inner) for x, z in ring]
    faces = []
    for i in range(8):
        j = (i+1)%8
        faces += [(i, j, 16+j, 16+i), (8+i, 24+i, 24+j, 8+j),
                  (i, 8+i, 8+j, j), (16+i, 16+j, 24+j, 24+i)]
    return surface(b, name, vertices, faces, material, False)


def octagonal_plate(b, name, half, y0, y1, bevel, material):
    profile = octagon(half, bevel)
    vertices = [(x, y, z) for y in (y0, y1) for x, z in profile]
    faces = [tuple(range(7, -1, -1)), tuple(range(8, 16))]
    faces += [(i, (i+1)%8, (i+1)%8+8, i+8) for i in range(8)]
    return surface(b, name, vertices, faces, material, False)


def lower_case_finish(housing):
    """A dark lower casting beneath the satin upper housing.

    Split existing coplanar faces at Godot Y=1.0 (Blender Z=1.0); do not
    translate/remove/fill any surface. Bores, bounds and the closed shell stay
    identical. Selecting unsplit face centres alone would miss whole walls.
    """
    index = len(housing.data.materials)
    housing.data.materials.append(iron)
    mesh = bmesh.new()
    mesh.from_mesh(housing.data)
    bmesh.ops.bisect_plane(mesh, geom=list(mesh.verts)+list(mesh.edges)+list(mesh.faces),
                          dist=1e-6, plane_co=(0, 0, 1.0), plane_no=(0, 0, 1),
                          clear_inner=False, clear_outer=False)
    for face in mesh.faces:
        if face.calc_center_median().z < 1.0-1e-6:
            face.material_index = index
    mesh.to_mesh(housing.data)
    mesh.free()
    housing.data.update()
    housing['lower_casting_finish_height_m'] = 1.0


def central_case(b):
    material = iron if GRADE == 2 else stainless
    bevel = .16 if GRADE == 2 else (.32 if SHAPE == 'cross' else .22)
    b.box('Hub_concrete_foundation', (0, .15, 0), (CASE_WIDTH+.12, .30, CASE_WIDTH+.12), concrete, bevel=.03)
    foot_offset = CASE_HALF-(.24 if GRADE == 3 else .16)
    for x in (-foot_offset, foot_offset):
        for z in (-foot_offset, foot_offset):
            b.box('Hub_cast_mounting_foot', (x, .39, z), (.20, .18, .20), iron)
            if b.lod != 'far':
                b.cyl('Hub_anchor_bolt', (x, .49, z), .032, .08, iron, n=6)
    housing = shell(b, 'Hero_CentralHousing', CASE_HALF, CASE_Y0, CASE_Y1, .075, bevel, material)
    # Each machining operation opens one wall only. Inactive directions stay
    # closed; radial shafts terminate in the free enclosed cavity.
    for direction in ARMS:
        point = radial((CASE_HALF, AXLE, 0), direction)
        axis = 'x' if direction in ('west', 'east') else 'z'
        bore(b, housing, point, .115, .32, axis)
        annulus(b, 'Hub_'+direction+'_bearing_bore', point, axis, .089, .255, .18, material)
        bolt_circle(b, 'Hub_'+direction+'_cover_bolt', point, axis, .205, 8, .025, .21, iron)
    if GRADE == 3:
        lower_case_finish(housing)
    octagonal_plate(b, 'Hub_bottom_closure', CASE_HALF-.02, CASE_Y0, CASE_Y0+.05, bevel, material)
    octagonal_plate(b, 'Hub_sealed_lid', CASE_HALF-.0125, CASE_Y1, CASE_Y1+.07, bevel, material)
    b.box('Hub_red_inspection_cover', (0, CASE_Y1+.085, 0), (CASE_WIDTH*.57, .04, CASE_WIDTH*.57), blue, bevel=.03)
    for x in (-CASE_HALF+.20, CASE_HALF-.20):
        for z in (-CASE_HALF+.20, CASE_HALF-.20):
            b.cyl('Hub_lid_bolt', (x, CASE_Y1+.09, z), .026, .055, material, n=6)
    for x in (-.22, .22):
        annulus(b, 'Hub_lifting_eye', (x, CASE_Y1+.135, .20), 'z', .035, .055, .027, material)


def arm_foundation(b, pfx):
    start, end = CASE_HALF, 2.84
    if GRADE == 2:
        b.box(pfx+'ConcreteBed', ((start+end)/2, .20, 0), (end-start, .40, .84), concrete)
        for x in (start+.20, 2.58):
            for z in (-.445, .445):
                b.box(pfx+'BrickHaunch', (x, .17, z), (.36, .34, .09), brick)
    else:
        for x in (start+.22, 2.52):
            b.box(pfx+'ConcretePad', (x, .075, 0), (.48, .15, .88), concrete)
        for z in (-.32, .32):
            b.box(pfx+'SkidWeb', ((start+end)/2, .27, z), (end-start, .24, .065), iron)
            b.box(pfx+'SkidFlange', ((start+end)/2, .17, z), (end-start, .045, .15), iron)
        b.box(pfx+'SkidTop', ((start+end)/2, .415, 0), (end-start, .05, .79), iron)


def arm_drivetrain(b, direction, pfx):
    material = iron if GRADE == 2 else stainless
    start, end = CASE_HALF-.12, 2.90
    def core():
        b.cyl(pfx+'TorqueCore', ((start+end)/2, AXLE, 0), .08, end-start, material, axis='x')
        b.cyl(pfx+'CouplingHub', (1.94, AXLE, 0), .18, .25, material, axis='x')
        for x in (1.81, 2.07):
            annulus(b, pfx+'CouplingFlange', (x, AXLE, 0), 'x', .08, .215, .05, material)
            bolt_circle(b, pfx+'CouplingBolt', (x, AXLE, 0), 'x', .165, 6, .022, .065, material)
    moving(b, 'Shaft'+direction.title(), ((start+end)/2, AXLE, 0), core)
    base = .40 if GRADE == 2 else .44
    x = 2.50
    b.box(pfx+'BearingSole', (x, base+.045, 0), (.42, .09, .56), iron)
    b.box(pfx+'BearingPedestal', (x, (base+.09+.83)/2, 0), (.24, .83-base-.09, .37), iron)
    annulus(b, pfx+'BearingBore', (x, AXLE, 0), 'x', .089, .24, .25, iron)
    if b.lod != 'far':
        for sign in (-1, 1):
            b.box(pfx+'BearingCapLug', (x, AXLE, sign*.235), (.30, .08, .08), iron)
            b.cyl(pfx+'BearingCapBolt', (x, AXLE+.06, sign*.235), .026, .065, iron, n=6)
            b.cyl(pfx+'BearingFootBolt', (x, base+.11, sign*.22), .028, .07, iron, n=6)


_straight_grid_side = grid_side


def grid_side(b, name, x0, x1, y0, y1, z):
    if not name.endswith('Guard_Terminal_south'):
        return _straight_grid_side(b, name, x0, x1, y0, y1, z)
    # Small bounded feed/drain glands are reserved before mesh wires. These
    # are pipe penetrations, not pipes accidentally crossing closed guards.
    gap, wire = lod_pick(b, .09, .18, .30), lod_pick(b, .009, .012, .016)
    nx, ny = math.ceil((x1-x0)/gap), math.ceil((y1-y0)/gap)
    holes = [(2.46, 2.54, yy-.04, yy+.04) for yy in (.72, .95)]
    def trim(a0, a1, cuts):
        spans = [(a0, a1)]
        for c0, c1 in cuts:
            spans = [(l, h) for lo, hi in spans for l, h in
                     ((lo, min(hi, c0)), (max(lo, c1), hi)) if h-l > .001]
        return spans
    bars = []
    for j in range(nx+1):
        x = x0+(x1-x0)*j/nx
        for lo, hi in trim(y0, y1, [(c,d) for a,b_,c,d in holes if a-wire/2 < x < b_+wire/2]):
            bars.append(((x, (lo+hi)/2, z), (wire, hi-lo, wire)))
    for j in range(ny+1):
        y = y0+(y1-y0)*j/ny
        for lo, hi in trim(x0, x1, [(a,b_) for a,b_,c,d in holes if c-wire/2 < y < d+wire/2]):
            bars.append((((lo+hi)/2, y, z), (hi-lo, wire, wire)))
    bar_mesh(b, name+'_mesh', bars)
    for y in (y0, y1):
        b.box(name+'_frame', ((x0+x1)/2, y, z), (x1-x0, .026, .026), iron, bevel=0)
    for x in (x0, x1):
        b.box(name+'_jamb', (x, (y0+y1)/2, z), (.026, y1-y0, .026), iron, bevel=0)
    for y in (.72, .95):
        annulus(b, name+'_pipe_gland', (2.5, y, z), 'z', .026, .048, .028, iron)


def arm_guards(b, direction, pfx):
    start = CASE_HALF-.015
    point = port_back('shaft_'+direction)
    end = math.hypot(point[0], point[2])
    bottom = .40 if GRADE == 2 else .44
    if GRADE == 2:
        guard_bay(b, pfx+'Guard_Coupling', start, 2.25, .46, bottom, True, (False, True))
    else:
        guard_bay(b, pfx+'Guard_Sleeve', start, 1.62, .37, bottom, False, (False, False), True)
        guard_bay(b, pfx+'Guard_Coupling', 1.62, 2.25, .50, bottom, True, (True, True))
        if direction == 'west':
            for i in range(4):
                x = start+.13+(1.49-start-.13)*i/3
                annulus(b, 'WestSleeve_RedRing_%02d'%i, (x, AXLE, 0), 'x', .365, .415, .050, blue)
    before_terminal = set(b.col.objects)
    guard_bay(b, pfx+'Guard_Terminal', 2.25, end, .31, bottom, False, (False, True))
    if GRADE == 3:
        crown = next(ob for ob in set(b.col.objects)-before_terminal
                     if ob.name.startswith(pfx+'Guard_Terminal_crown_1'))
        # The actual vertical vent passes through a machined aperture in the
        # curved crown, with a joined annular boss. Far hexagonal bore retains
        # >.023m inscribed clearance radius around the .014m vent tube.
        bore(b, crown, (2.50, 1.355, .06), .028, .16, 'y')
        annulus(b, pfx+'VentCrownGland', (2.50, 1.355, .06), 'y', .029, .046, .035, iron)


def arm_lubrication(b, direction, pfx):
    metal = brass if GRADE == 2 else stainless
    feed_r, drain_r = CASE_HALF+.08, CASE_HALF+.17
    pipe(b, pfx+'Feed', [(feed_r, .32, .50), (2.50, .32, .50),
                       (2.50, .95, .50), (2.50, .95, .205)], .018, metal)
    pipe(b, pfx+'Drain', [(2.50, .855, .11), (2.50, .72, .11),
                        (2.50, .72, .50), (2.50, .25, .50), (drain_r, .18, .50)], .022, metal)
    for x in (CASE_HALF+.23, 1.85, 2.50):
        b.box(pfx+'PipeSupportFoot', (x, .025, .50), (.13, .05, .13), iron)
        b.box(pfx+'PipeSupport', (x, .16, .50), (.03, .27, .03), iron, bevel=0)
        if b.lod != 'far':
            annulus(b, pfx+'PipeClip', (x, .32, .50), 'x', .020, .035, .025, iron)
    if GRADE == 2:
        b.cyl('Accent_01_BrassSight_'+direction, (2.5, .96, -.275), .060, .03, brass, axis='z')
        if b.lod != 'far':
            b.cyl(pfx+'OilSightFace', (2.5, .96, -.292), .044, .008, refractory, axis='z')
    else:
        vent_r = CASE_HALF+.10
        pipe(b, pfx+'Vent', [(2.5, 1.25, .06), (2.5, 1.50, .06),
                           (2.5, 1.50, .42), (vent_r, 1.50, .42)], .014, stainless)
        for x in (CASE_HALF+.15, 2.5):
            b.box(pfx+'VentUpright', (x, .77, .50), (.025, 1.46, .025), iron, bevel=0)
            b.box(pfx+'VentUprightFoot', (x, .02, .50), (.12, .04, .12), iron, bevel=0)
            b.beam(pfx+'VentClipSupport', (x, 1.50, .50), (x, 1.50, .42), .025, iron)
        # Cables run inside the guarded arm, through its base/skid; the
        # temperature sensor sits on the bearing itself, not a floating dial.
        pipe(b, 'Accent_02_ControlCable_'+direction, [(CASE_HALF, .36, -.27), (2.50, .36, -.27), (2.50, 1.18, -.20)], .016, cable_black)
        b.box(pfx+'TemperatureSensor', (2.5, 1.18, -.20), (.065, .065, .06), stainless)


def radial_arm(b, direction):
    pfx = 'Arm_'+direction+'_'
    def draw():
        arm_foundation(b, pfx)
        arm_drivetrain(b, direction, pfx)
        arm_guards(b, direction, pfx)
        arm_lubrication(b, direction, pfx)
    arm_space(b, direction, draw)


def service_manifolds(b):
    metal = brass if GRADE == 2 else stainless
    for name, radius, y, chamfer, width in (
        ('FeedManifold', CASE_HALF+.08, .32, .10, .018),
        ('DrainManifold', CASE_HALF+.17, .18, .10, .024)):
        profile = octagon(radius, chamfer)
        pipe(b, name, [(x, y, z) for x, z in profile+[profile[0]]], width, metal, bend=.06)
    for x, z in ((CASE_HALF+.08, -.25), (-CASE_HALF-.08, .25)):
        b.box('Manifold_ground_support', (x, .15, z), (.055, .30, .055), iron)
    # The hub is a real oil consumer/return source on these closed manifolds.
    pipe(b, 'Hub_oil_feed', [(CASE_HALF+.08, .32, -.50), (CASE_HALF+.08, .90, -.50), (CASE_HALF-.015, .90, -.50)], .018, metal)
    pipe(b, 'Hub_oil_drain', [(CASE_HALF-.015, .55, -.40), (CASE_HALF+.17, .55, -.40), (CASE_HALF+.17, .18, -.40)], .023, metal)
    b.box('Scavenge_pot_pad', (1.15, .025, -.65), (.30, .05, .30), concrete)
    b.cyl('Scavenge_collection_pot', (1.15, .17, -.65), .12, .24, iron)
    b.cyl('Scavenge_pot_lid', (1.15, .30, -.65), .13, .025, iron)
    pipe(b, 'Gravity_return_to_pot', [(CASE_HALF+.17, .18, -.50), (1.15, .18, -.50), (1.15, .18, -.55)], .024, metal)
    b.box('Scavenge_pump', (1.45, .18, -.65), (.18, .17, .18), iron)
    b.box('Scavenge_pump_foot', (1.45, .05, -.65), (.24, .10, .24), iron)
    b.cyl('Scavenge_motor', (1.66, .18, -.65), .078, .24, iron, axis='x')
    b.box('Scavenge_motor_foot', (1.66, .055, -.65), (.24, .11, .17), iron)
    pipe(b, 'Scavenge_suction', [(1.26, .15, -.65), (1.45, .15, -.65)], .023, metal)
    if GRADE == 3:
        r = CASE_HALF+.10
        # Generous NE clipping keeps the elevated manifold behind the deck
        # railing; its final rise ends in a casing-mounted separator, no U-trap.
        chamfer = .50 if SHAPE == 'cross' else .36
        profile = octagon(r, chamfer)
        pipe(b, 'Bearing_vent_manifold', [(x, 1.50, z) for x,z in profile+[profile[0]]], .014, stainless, bend=.04)
        for sign in (-1, 1):
            b.beam('Vent_manifold_casing_bracket', (sign*(CASE_HALF-.025), 1.50, .20), (sign*r, 1.50, .20), .025, iron)
        b.cyl('Hub_mist_separator', (.28, 1.735, -.28), .095, .10, stainless)
        b.cyl('Hub_separator_breather', (.28, 1.785, -.28), .065, .02, iron)
        pipe(b, 'Hub_separator_vent_inlet', [(r, 1.50, -.20), (r, 1.74, -.20), (.28, 1.74, -.20), (.28, 1.74, -.28)], .014, stainless)
        pipe(b, 'Hub_separator_internal_drain', [(.28, 1.70, -.28), (.28, 1.64, -.28)], .017, stainless)


def g2_service(b):
    tx, tz = 1.80, -1.22
    b.box('Reservoir_station_pad', (tx, .055, tz), (.74, .11, .74), concrete)
    for dx in (-.27, .27):
        for dz in (-.27, .27):
            b.box('Reservoir_stand_leg', (tx+dx, 1.04, tz+dz), (.05, 1.86, .05), iron)
        b.beam('Reservoir_stand_brace', (tx+dx, .26, tz-.27), (tx+dx, 1.88, tz+.27), .035, iron)
    for dz in (-.27, .27):
        b.beam('Reservoir_stand_crossbrace', (tx-.27, .26, tz+dz), (tx+.27, 1.88, tz+dz), .035, iron)
    b.box('Reservoir_stand_shelf', (tx, 1.94, tz), (.64, .07, .64), iron)
    b.cyl('Elevated_oil_reservoir', (tx, 2.22, tz), .225, .50, iron)
    b.cyl('Reservoir_lid', (tx, 2.49, tz), .24, .04, iron)
    b.cyl('Reservoir_breather', (tx, 2.555, tz), .055, .09, iron)
    b.box('Reservoir_sump', (tx, .31, tz), (.43, .38, .43), iron)
    b.cyl('Reservoir_circulation_motor', (tx, .60, tz), .10, .27, iron, axis='x')
    b.box('Reservoir_circulation_pump', (tx+.22, .60, tz), (.17, .17, .18), iron)
    pipe(b, 'Reservoir_sump_suction', [(tx+.15, .40, tz), (tx+.22, .40, tz), (tx+.22, .60, tz)], .024, brass)
    pipe(b, 'Reservoir_pumped_riser', [(tx+.28, .60, tz), (tx+.35, .60, tz), (tx+.35, 2.28, tz), (tx+.20, 2.28, tz)], .022, brass)
    # Actual low fill is a sealed hand-transfer pump into the high reservoir.
    b.box('Fill_pump_ground_foot', (tx, .025, -1.80), (.26, .05, .26), iron)
    b.box('Fill_pump_pedestal', (tx, .52, -1.80), (.07, .99, .07), iron)
    b.cyl('Fill_transfer_pump', (tx, 1.08, -1.80), .075, .26, iron)
    b.beam('Fill_pump_handle', (tx, 1.23, -1.80), (tx, 1.23, -2.02), .035, iron)
    b.cyl('Fill_connection_cap', (tx, 1.08, -1.94), .05, .10, brass, axis='z')
    pipe(b, 'Fill_transfer_riser', [(tx+.06, 1.10, -1.80), (tx+.33, 1.10, -1.80), (tx+.33, 2.28, -1.80), (tx+.33, 2.28, tz), (tx+.20, 2.28, tz)], .020, brass)
    dial(b, 'Accent_01_LowLevel', (tx-.16, 1.32, -1.87), .065, '-z', brass)
    pipe(b, 'Reservoir_level_connection', [(tx-.16, 1.32, -1.84), (tx-.16, 1.32, tz), (tx-.16, 2.02, tz)], .014, brass)
    pipe(b, 'Reservoir_feed_to_manifold', [(tx+.12, 2.02, tz), (tx+.41, 2.02, tz), (tx+.41, .32, tz), (tx+.41, .32, -.50), (CASE_HALF+.08, .32, -.50)], .023, brass)
    pipe(b, 'Scavenge_driven_return', [(1.52, .18, -.65), (2.40, .18, -.65), (2.40, .18, tz), (tx+.19, .18, tz)], .024, brass)
    b.box('Fill_junction_box', (tx+.16, 1.20, -1.78), (.17, .25, .12), iron)
    pipe(b, 'Accent_02_FillCable', [(tx+.16, 1.08, -1.78), (tx+.16, .75, -1.78), (tx+.16, .75, tz), (tx, .75, tz), (tx, .68, tz)], .023, cable_black)
    b.box('Accent_03_Warning', (tx+.18, 1.45, -1.80), (.22, .18, .025), safety_yellow)
    b.box('Warning_bracket', (tx+.18, 1.32, -1.76), (.035, .26, .035), iron)
    for y in (1.0, 1.65):
        b.box('Reservoir_riser_clip', (tx+.35, y, tz), (.065, .05, .065), iron)


def g3_service(b):
    x, z = (2.53, -1.40) if HAS_DECK else (2.15, -1.40)
    control_y = 1.70 if HAS_DECK else 1.20
    b.box('Local_service_pad', (x, .05, z), (.62, .10, .72), concrete)
    b.box('Local_compressor_enclosure', (x, .38, z), (.48, .55, .58), cabinet_grey)
    b.cyl('Compressor_intake_filter', (x+.13, .72, z+.12), .075, .11, iron)
    b.cyl('Local_oil_reservoir', (x+.10, .92, z-.13), .10, .50, stainless)
    b.cyl('Local_collection_vessel', (x+.10, .90, z+.17), .10, .46, stainless)
    b.box('Instrument_back_support', (x+.07, (control_y+.30)/2, z), (.05, control_y-.30, .05), iron)
    b.box('Accent_03_Instrument_cabinet', (x-.06, control_y, z), (.35, .30, .45), cabinet_grey)
    b.box('Accent_03_Instrument_glass', (x-.242, control_y+.025, z), (.012, .19, .35), glass, bevel=0)
    for dz in (-.10, .10):
        dial(b, 'Accent_03_ServiceDial', (x-.255, control_y+.025, z+dz), .060, '-x')
    b.cyl('Service_reset_handle', (x-.28, control_y-.09, z), .035, .09, iron, axis='x')
    b.cyl('Service_isolation_handle', (x-.28, control_y+.16, z+.13), .035, .09, iron, axis='x')
    b.cyl('Service_low_fill_cap', (x-.28, control_y+.13, z-.13), .04, .08, stainless, axis='x')
    pipe(b, 'Local_fill_service_line', [(x-.25, control_y+.13, z-.13), (x+.10, control_y+.13, z-.13), (x+.10, 1.15, z-.13)], .020, stainless)
    b.box('Mist_metering_manifold', (x-.08, .87, z-.15), (.18, .11, .16), stainless)
    pipe(b, 'Local_compressor_air', [(x, .60, z-.15), (x, .87, z-.15)], .023, stainless)
    pipe(b, 'Local_reservoir_oil_pickup', [(x+.10, .87, z-.13), (x-.08, .87, z-.13)], .017, stainless)
    pipe(b, 'Local_pressurized_feed', [(x-.08, .87, z-.15), (x+.23, .87, z-.15), (x+.23, .32, z-.15), (x+.23, .32, -.50), (CASE_HALF+.08, .32, -.50)], .021, stainless)
    pipe(b, 'Scavenge_driven_return', [(1.52, .18, -.65), (x+.23, .18, -.65), (x+.23, .18, z+.17), (x+.10, .18, z+.17), (x+.10, .70, z+.17)], .024, stainless)
    pipe(b, 'Accent_02_ServiceCable', [(CASE_HALF, .36, -.27), (x+.22, .36, -.27), (x+.22, .36, z), (x+.22, control_y, z), (x+.10, control_y, z)], .020, cable_black)
    # Control cable and rising plumbing are clipped to this grounded unit.
    for yy in (.50, 1.0):
        b.box('Service_riser_clip', (x+.23, yy, z-.15), (.055, .045, .055), iron)
    if HAS_DECK:
        mx, mz = 2.55, -1.85
        b.box('Beacon_ground_foot', (mx, .04, mz), (.28, .08, .24), concrete)
        b.box('Beacon_mast', (mx, 1.46, mz), (.065, 2.84, .065), iron)
        b.cyl('Accent_04_StackLight_base', (mx, 2.87, mz), .105, .06, iron)
        for yy, material in ((2.935, beacon_green), (3.025, beacon_amber), (3.115, beacon_red)):
            b.cyl('Accent_04_StackLight_lens', (mx, yy, mz), .09, .075, material)
            b.cyl('Accent_04_StackLight_separator', (mx, yy+.041, mz), .098, .012, iron)
        b.cyl('Accent_04_StackLight_cap', (mx, 3.18, mz), .106, .04, iron)
        pipe(b, 'Beacon_cable', [(x+.10, control_y, z), (mx, control_y, z), (mx, control_y, mz), (mx, 2.87, mz)], .013, cable_black)
    else:
        # Corner has no deck, stairs, mast, or upper platform railings.
        # Ground control guards stay behind the operator, outside the stance.
        for zz in (-1.72, -1.08):
            b.box('Corner_control_guard_post', (2.46, .55, zz), (.045, 1.10, .045), iron)
            b.box('Corner_guard_ground_foot', (2.46, .025, zz), (.12, .05, .12), iron)
        b.box('Accent_01_SafetyAccess', (2.46, 1.10, -1.40), (.045, .045, .64), safety_yellow)


def g3_deck(b):
    if not HAS_DECK:
        return
    b.box('Deck_walking_plate', (1.425, .41, -1.425), (1.25, .08, 1.25), iron, bevel=0)
    for x in (.86, 1.99):
        b.box('Deck_longitudinal_beam', (x, .33, -1.425), (.08, .08, 1.25), iron)
    for z in (-1.99, -.86):
        b.box('Deck_crossbeam', (1.425, .33, z), (1.25, .08, .08), iron)
    for x in (.88, 1.97):
        for z in (-1.97, -.88):
            floor = .30 if x == .88 and z == -.88 and SHAPE == 'cross' else 0
            b.box('Deck_leg', (x, (floor+.37)/2, z), (.065, .37-floor, .065), iron)
            b.box('Deck_leg_foot', (x, floor+.015, z), (.14, .03, .14), iron)
    # Three equal rises, with the third tread a supported top landing extension.
    for i, z in enumerate((-2.80, -2.50, -2.20), 1):
        y = i*.15
        b.box('Stair_Tread_%d'%i, (1.425, y-.035, z), (.90, .07, .30), iron, bevel=0)
        for x in (1.015, 1.835):
            b.box('Stair_TreadSeat', (x, y-.09, z), (.09, .04, .22), iron)
            support_bottom, support_top = max(0, y-.19), y-.09
            b.box('Stair_TreadRiser', (x, (support_bottom+support_top)/2, z), (.045, support_top-support_bottom, .045), iron)
    for x in (.995, 1.855):
        b.beam('Stair_stringer', (x, .04, -2.91), (x, .34, -2.03), .075, iron)
        b.box('Stair_lower_foot', (x, .025, -2.88), (.16, .05, .20), iron)
        b.box('Stair_top_connection', (x, .33, -2.05), (.15, .09, .17), iron)
    # Deck edges are closed except the real north stair opening.
    runs = [((.82, -.82), (2.03, -.82)), ((.82, -.82), (.82, -2.03)),
            ((2.03, -.82), (2.03, -2.03)), ((.82, -2.03), (.975, -2.03)),
            ((1.875, -2.03), (2.03, -2.03))]
    for i, ((x0,z0),(x1,z1)) in enumerate(runs):
        for y in (.50, 1.00, 1.55):
            b.beam('Accent_01_DeckRail_%02d'%i, (x0,y,z0), (x1,y,z1), .04 if y > .55 else .07, safety_yellow if y > 1.5 else iron)
    for x,z in ((.82,-.82),(2.03,-.82),(.82,-2.03),(2.03,-2.03),(.975,-2.03),(1.875,-2.03)):
        b.box('Deck_rail_post', (x, 1.00, z), (.045, 1.10, .045), iron)
        b.box('Deck_rail_post_seat', (x, .45, z), (.07, .06, .07), iron)
    for x in (.995,1.855):
        for z,y in ((-2.80,.15),(-2.20,.45)):
            b.box('Stair_rail_post', (x, y+.55, z), (.035, 1.10, .035), iron)
        for offset in (.55,1.10):
            # Short neutral west nose maintains the strict 1m yellow-port
            # clearance on CROSS while the handrail itself stays continuous.
            if x < 1.1 and offset > 1:
                b.beam('Stair_neutral_handrail_nose', (x,.15+offset,-2.95), (x,.30+offset,-2.65), .035, iron)
                b.beam('Accent_01_StairHandrail', (x,.30+offset,-2.65), (x,.45+offset,-2.20), .035, safety_yellow)
            else:
                b.beam('Accent_01_StairHandrail', (x,.15+offset,-2.95), (x,.45+offset,-2.20), .035, safety_yellow if offset > 1 else iron)
            b.beam('Stair_landing_handrail', (x,.45+offset,-2.20), (x,.45+offset,-2.03), .035, safety_yellow if offset > 1 else iron)


def build(b):
    central_case(b)
    for direction in ARMS:
        radial_arm(b, direction)
    service_manifolds(b)
    if GRADE == 2:
        g2_service(b)
    else:
        g3_service(b)
        g3_deck(b)
    finish(b)


export_candidate(build, port_markers())
