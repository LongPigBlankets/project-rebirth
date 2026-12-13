"""Gas-storage ladder for the three-ladder articulated-geometry pilot.

The two water-sealed holders are authored in their fully raised rest poses.  Their
lift, roller and access assemblies remain separate for the later motion pass; the
pressure-sphere rung likewise keeps its machine pivots independent.  This builder
does not claim working animation.
"""
from pathlib import Path
import sys
project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(), 'candidate_kit', 'exec'))


WATER = paint('Water')
AIR_BAND = paint('AirBand')


def uv_sphere(b, name, center, radius, material, segments=None, rings=None):
    """Lean editable UV sphere using the kit's normal/UV-decorated surface path."""
    segments = segments or lod_pick(b, 32, 20, 12)
    rings = rings or lod_pick(b, 16, 10, 6)
    x, y, z = center
    points = [(x, y - radius, z)]
    for j in range(1, rings):
        phi = -math.pi / 2 + math.pi * j / rings
        rr = radius * math.cos(phi)
        yy = y + radius * math.sin(phi)
        points.extend((x + rr * math.cos(i * math.tau / segments), yy,
                       z + rr * math.sin(i * math.tau / segments))
                      for i in range(segments))
    top = len(points)
    points.append((x, y + radius, z))
    faces = []
    for i in range(segments):
        faces.append((0, 1 + (i + 1) % segments, 1 + i))
    for j in range(rings - 2):
        a0 = 1 + j * segments
        a1 = a0 + segments
        for i in range(segments):
            k = (i + 1) % segments
            faces.append((a0 + i, a0 + k, a1 + k, a1 + i))
    last = 1 + (rings - 2) * segments
    for i in range(segments):
        faces.append((last + i, last + (i + 1) % segments, top))
    return surface(b, name, points, faces, material, True)


def sphere_band(b, name, center, radius, y0, y1, material):
    """A conformal vessel band, lifted 12 mm to stay clean over the steel shell."""
    x, cy, z = center
    r = radius + .012
    phi0 = math.asin((y0 - cy) / r)
    phi1 = math.asin((y1 - cy) / r)
    segments = lod_pick(b, 32, 20, 12)
    rows = lod_pick(b, 5, 3, 2)
    points = []
    for j in range(rows + 1):
        phi = phi0 + (phi1 - phi0) * j / rows
        rr = r * math.cos(phi)
        yy = cy + r * math.sin(phi)
        points.extend((x + rr * math.cos(i * math.tau / segments), yy,
                       z + rr * math.sin(i * math.tau / segments))
                      for i in range(segments))
    faces = []
    for j in range(rows):
        for i in range(segments):
            k = (i + 1) % segments
            faces.append((j * segments + i, j * segments + k,
                          (j + 1) * segments + k, (j + 1) * segments + i))
    return surface(b, name, points, faces, material, True)


def dome(b, name, center, radius, rise, material):
    """Shallow closed crown whose spring line is center.y."""
    x, y, z = center
    segments = lod_pick(b, 32, 20, 12)
    rows = lod_pick(b, 7, 4, 2)
    points = []
    for j in range(rows + 1):
        t = j / rows
        rr = radius * math.cos(t * math.pi / 2)
        yy = y + rise * math.sin(t * math.pi / 2)
        points.extend((x + rr * math.cos(i * math.tau / segments), yy,
                       z + rr * math.sin(i * math.tau / segments))
                      for i in range(segments))
    faces = []
    for j in range(rows):
        for i in range(segments):
            k = (i + 1) % segments
            faces.append((j * segments + i, j * segments + k,
                          (j + 1) * segments + k, (j + 1) * segments + i))
    faces.append(tuple(range(segments - 1, -1, -1)))
    return surface(b, name, points, faces, material, True)


def dome_cap(b, name, center, crown_radius, cap_radius, rise, material):
    """Central panel following the curvature of a larger shallow dome."""
    x, y, z = center
    segments = lod_pick(b, 32, 20, 12)
    rows = lod_pick(b, 5, 3, 2)
    start = math.acos(cap_radius / crown_radius)
    points = []
    for j in range(rows + 1):
        t = start + (math.pi / 2 - start) * j / rows
        rr = crown_radius * math.cos(t)
        yy = y + rise * math.sin(t) + .012
        points.extend((x + rr * math.cos(i * math.tau / segments), yy,
                       z + rr * math.sin(i * math.tau / segments))
                      for i in range(segments))
    faces = []
    for j in range(rows):
        for i in range(segments):
            k = (i + 1) % segments
            faces.append((j * segments + i, j * segments + k,
                          (j + 1) * segments + k, (j + 1) * segments + i))
    return surface(b, name, points, faces, material, True)


def hipped_house(b, name, center, size, wall_height):
    x, z = center
    sx, sz = size
    plate(b, name + '_brick', (x, wall_height / 2, z), (sx, wall_height, sz), brick)
    points = [(x - sx * .58, wall_height, z - sz * .58),
              (x + sx * .58, wall_height, z - sz * .58),
              (x + sx * .58, wall_height, z + sz * .58),
              (x - sx * .58, wall_height, z + sz * .58),
              (x, wall_height + .55, z)]
    surface(b, name + '_roof', points,
            [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], roof)
    plate(b, name + '_door', (x, .85, z + sz / 2 + .012),
          (sx * .36, 1.65, .045), wood)
    if b.lod != 'far':
        plate(b, name + '_window', (x - sx * .28, 1.45, z - sz / 2 - .012),
              (sx * .25, .55, .045), dark)


def sloped_ladder(b, name, bottom, top, width=.45, material=iron):
    """Straight access ladder with rungs transverse to its horizontal run."""
    p = Vector(bottom)
    q = Vector(top)
    run = Vector((q.x - p.x, 0, q.z - p.z))
    side = (Vector((-run.z, 0, run.x)).normalized()
            if run.length > .001 else Vector((1, 0, 0)))
    for sign in (-1, 1):
        off = side * width * .5 * sign
        b.beam(name + '_stile', tuple(p + off), tuple(q + off), .045, material)
    if b.lod == 'far':
        return
    count = max(2, int((q - p).length / .32))
    for i in range(count + 1):
        at = p.lerp(q, i / count)
        b.beam(name + '_rung', tuple(at - side * width * .5),
               tuple(at + side * width * .5), .025, material)


def lattice_ring(b, name, radius, y, depth, count, material=iron):
    """Polygonal paired chords and alternating diagonals around a guide frame."""
    pts = [(radius * math.cos(i * math.tau / count),
            radius * math.sin(i * math.tau / count)) for i in range(count)]
    for i, (x0, z0) in enumerate(pts):
        x1, z1 = pts[(i + 1) % count]
        b.beam(name + '_lower', (x0, y - depth / 2, z0),
               (x1, y - depth / 2, z1), .075, material)
        b.beam(name + '_upper', (x0, y + depth / 2, z0),
               (x1, y + depth / 2, z1), .075, material)
        if b.lod != 'far':
            if i % 2:
                b.beam(name + '_lattice', (x0, y - depth / 2, z0),
                       (x1, y + depth / 2, z1), .045, material)
            else:
                b.beam(name + '_lattice', (x0, y + depth / 2, z0),
                       (x1, y - depth / 2, z1), .045, material)


def tank_and_water(b, radius, floor_y, coping_y):
    b.ring('BelowGround_Tank_wall', floor_y, coping_y, radius - .35, radius,
           brick, count=lod_pick(b, 28, 18, 12))
    b.cyl('BelowGround_Tank_floor', (0, floor_y + .08, 0), radius - .35, .16,
          concrete, n=lod_pick(b, 28, 18, 12))
    annulus(b, 'Tank_dressed_coping', (0, coping_y - .05, 0), 'y',
            radius - .38, radius + .18, .26, concrete,
            n=lod_pick(b, 32, 20, 12))
    b.cyl('Seal_water', (0, coping_y - .12, 0), radius - .48, .035, WATER,
          n=lod_pick(b, 32, 20, 12))


def holder_headers(b, radius, pipe_radius, with_governor=True, governor_x=.65):
    north = port_back('gas_in')
    south = port_back('gas_out')
    pipe(b, 'Inlet_header', [north, (north[0], .45, -radius - .18),
                             (0, .45, -radius + .15)], pipe_radius, iron)
    pipe(b, 'BelowGround_DipPipe_in', [(0, .45, -radius + .15),
                                       (0, -.72, -radius + .15),
                                       (0, -.72, -radius + .85)], pipe_radius, iron)
    pipe(b, 'BelowGround_DipPipe_out', [(0, -.72, radius - .85),
                                        (0, -.72, radius - .15),
                                        (0, .45, radius - .15)], pipe_radius, iron)
    pipe(b, 'Outlet_header', [(0, .45, radius - .15),
                              (south[0], .45, radius + .18), south],
         pipe_radius, iron)
    for z in (-radius - .28, radius + .28):
        brick_pier(b, 'Header_pier', 0, z, 0, .31, .45, .42, brick)
    if with_governor:
        plate(b, 'Governor_box', (governor_x, .72, radius + .32),
              (1.05, .92, .72), iron)
        gauge(b, 'Accent_01_GovernorGauge', (governor_x, 1.02, radius + .60),
              'z', .13, .10, brass)


def g1(b):
    tank_and_water(b, 4.20, -5.40, .60)
    # The compact governor is offset clockwise from the south pipe pier so the
    # west access ladder and its landings retain an unmistakably clear route.
    holder_headers(b, 4.20, .125, governor_x=1.55)

    # Six cast standards, two lattice tiers and useful stop rails.
    frame_r = 4.55
    for i in range(6):
        t = i * math.tau / 6
        x, z = frame_r * math.cos(t), frame_r * math.sin(t)
        column(b, 'Guide_cast_column', x, z, .60, 7.05, .27, iron)
        b.cyl('Guide_capital', (x, 7.03, z), .24, .22, iron,
              n=lod_pick(b, 12, 8, 6))
        b.cyl('Guide_finial', (x, 7.40, z), .10, .80, iron,
              n=lod_pick(b, 12, 8, 6))
        # Rails finish at the real 5.4 m stop rather than continuing blank.
        b.box('Guide_rail', (x * .94, 3.18, z * .94), (.07, 4.36, .07), iron)
        b.box('Guide_stop', (x * .94, 5.40, z * .94), (.22, .16, .22), iron)
    lattice_ring(b, 'Lower_lattice_girder', frame_r, 3.40, .72, 6)
    lattice_ring(b, 'Upper_lattice_girder', frame_r, 6.70, .70, 6)
    annulus(b, 'Top_curb_ring', (0, 7.03, 0), 'y', 4.46, 4.58, .12,
            iron, n=lod_pick(b, 32, 20, 12))

    def bell():
        b.cyl('Hero_Bell_lower_courses', (0, 2.32, 0), 3.80, 4.64, iron,
              n=lod_pick(b, 32, 20, 12))
        b.cyl('Hero_Bell_green_course', (0, 4.82, 0), 3.80, .36, blue,
              n=lod_pick(b, 32, 20, 12))
        dome(b, 'Hero_Bell_iron_crown', (0, 5.00, 0), 3.80, .40, iron)
        dome_cap(b, 'Hero_Bell_green_crown_panel', (0, 5.00, 0),
                 3.80, 2.20, .40, blue)
        annulus(b, 'Hero_Bell_grip', (0, .10, 0), 'y', 3.72, 3.88, .18,
                iron, n=lod_pick(b, 32, 20, 12))
        for i in range(lod_pick(b, 8, 8, 4)):
            t = i * math.tau / lod_pick(b, 8, 8, 4)
            plate(b, 'Hero_Bell_weight_box',
                  (3.48 * math.cos(t), 5.18, 3.48 * math.sin(t)),
                  (.38, .26, .38), iron)
        if b.lod == 'near':
            for y in (1.55, 3.05, 4.62):
                riveted_band(b, 'Hero_Bell_plate_lap', (0, y, 0), 'y',
                             3.815, .065, 28, iron)
    moving(b, 'Bell', (0, 0, 0), bell)

    def rollers():
        for i in range(6):
            t = i * math.tau / 6
            x, z = 4.03 * math.cos(t), 4.03 * math.sin(t)
            tangent = 'z' if abs(math.cos(t)) > .55 else 'x'
            b.cyl('GuideRoller_wheel', (x, 5.18, z), .16, .22, iron,
                  axis=tangent, n=lod_pick(b, 12, 8, 6))
            if b.lod != 'far':
                b.cyl('Accent_01_RollerGreaseCup', (x, 5.42, z), .035, .10,
                      brass, n=6)
    moving(b, 'GuideRollers', (0, 5.18, 0), rollers)

    def governor_lever():
        b.beam('Governor_weighted_lever', (1.12, 1.18, 4.60),
               (2.05, 1.54, 4.60), .075, iron)
        b.cyl('Governor_weight', (2.05, 1.54, 4.60), .15, .22, iron,
              axis='z', n=lod_pick(b, 12, 8, 6))
    moving(b, 'GovernorLever', (1.12, 1.18, 4.60), governor_lever)

    def crown_ladder():
        sloped_ladder(b, 'Counterweighted_crown_ladder',
                      (-4.18, .92, 0), (-3.25, 5.22, 0), .50)
        b.cyl('Ladder_counterweight', (-4.02, 1.08, .42), .14, .24, iron,
              axis='z', n=lod_pick(b, 12, 8, 6))
    moving(b, 'CrownLadder', (-4.18, .92, 0), crown_ladder)

    # Keep both access ladders outside the tank masonry and south governor. The
    # west-side landings bridge from the coping to the guide standard without
    # putting either stile through the blockwork.
    ladder(b, 'Fixed_frame_ladder', -4.88, 0, .82, 6.10, 'x', .48, iron)
    platform(b, 'Lower_service_landing', -4.96, -4.14, -.58, .58,
             .86, iron, .08)
    platform(b, 'Upper_service_landing', -4.96, -4.16, -.58, .58,
             7.02, iron, .08)
    for y in (1.25, 3.45, 5.72):
        b.beam('Frame_ladder_standoff', (-4.55, y, -.22),
               (-4.88, y, -.22), .055, iron)
        b.beam('Frame_ladder_standoff', (-4.55, y, .22),
               (-4.88, y, .22), .055, iron)
    hipped_house(b, 'Valve_house', (3.86, 3.88), (1.45, 1.25), 2.22)
    b.cyl('Accent_01_WaterGaugeCock', (4.24, .92, .15), .045, .18,
          brass, axis='x', n=lod_pick(b, 10, 8, 6))


def g2_stair(b):
    """Open zig-zag frame stair in the one-metre annulus east of the holder."""
    x = 5.30
    levels = [.75, 4.40, 8.80, 13.20]
    zs = [-3.8, 3.8, -3.8, 3.8]
    for i in range(3):
        p = Vector((x, levels[i], zs[i]))
        q = Vector((x, levels[i + 1], zs[i + 1]))
        for dx in (-.34, .34):
            b.beam('Wrapping_stair_stringer', tuple(p + Vector((dx, 0, 0))),
                   tuple(q + Vector((dx, 0, 0))), .07, iron)
        if b.lod != 'far':
            count = max(5, int((q - p).length / .48))
            for j in range(count + 1):
                at = p.lerp(q, j / count)
                b.beam('Wrapping_stair_tread', tuple(at + Vector((-.34, 0, 0))),
                       tuple(at + Vector((.34, 0, 0))), .045, iron)
        platform(b, 'Wrapping_stair_landing', 4.88, 5.72,
                 zs[i + 1] - .48, zs[i + 1] + .48, levels[i + 1], iron)


def g2(b):
    tank_and_water(b, 4.50, -5.50, .70)
    holder_headers(b, 4.50, .175)

    frame_r = 5.02
    for i in range(8):
        t = i * math.tau / 8
        x, z = frame_r * math.cos(t), frame_r * math.sin(t)
        column(b, 'Lattice_standard', x, z, .70, 13.22, .22, iron)
        # Flat guide rail and two real stop blocks.
        b.box('Guide_rail', (x * .958, 6.18, z * .958), (.065, 10.98, .065), iron)
        b.box('Outer_lift_stop', (x * .958, 5.70, z * .958), (.22, .18, .22), iron)
        b.box('Inner_lift_stop', (x * .958, 11.60, z * .958), (.22, .18, .22), iron)
        if b.lod == 'near':
            # Small alternating lacings make each standard read as built-up steel.
            side = Vector((-math.sin(t), 0, math.cos(t))) * .16
            for y in (1.7, 3.4, 5.2, 7.0, 8.8, 10.6, 12.2):
                c = Vector((x, y, z))
                b.beam('Standard_lacing', tuple(c - side + Vector((0, -.32, 0))),
                       tuple(c + side + Vector((0, .32, 0))), .035, iron)
    for y in (4.40, 8.80, 12.68):
        lattice_ring(b, 'Radial_lattice_girder', frame_r, y, 1.02, 8)
    annulus(b, 'Top_curb_ring', (0, 13.22, 0), 'y', 4.91, 5.05, .13,
            iron, n=lod_pick(b, 40, 24, 12))
    b.cyl('Lightning_finial', (0, 13.70, 0), .065, 1.0, iron,
          n=lod_pick(b, 10, 8, 6))

    def outer_lift():
        b.cyl('Hero_OuterLift_lower', (0, 2.45, 0), 4.10, 4.70, iron,
              n=lod_pick(b, 36, 22, 12))
        b.cyl('Hero_OuterLift_green_course', (0, 5.25, 0), 4.10, .90, blue,
              n=lod_pick(b, 36, 22, 12))
        annulus(b, 'Hero_OuterLift_water_cup', (0, 5.66, 0), 'y',
                3.79, 4.16, .22, iron, n=lod_pick(b, 36, 22, 12))
        if b.lod == 'near':
            for y in (1.65, 3.25, 4.77):
                riveted_band(b, 'Hero_OuterLift_plate_lap', (0, y, 0), 'y',
                             4.115, .06, 32, iron)
    moving(b, 'OuterLift', (0, .10, 0), outer_lift)

    def inner_lift():
        b.cyl('Hero_InnerLift_lower', (0, 8.00, 0), 3.80, 4.60, iron,
              n=lod_pick(b, 36, 22, 12))
        b.cyl('Hero_InnerLift_green_course', (0, 10.74, 0), 3.80, .88, blue,
              n=lod_pick(b, 36, 22, 12))
        dome(b, 'Hero_InnerLift_green_crown', (0, 11.18, 0), 3.80, .42, blue)
        annulus(b, 'Hero_InnerLift_grip', (0, 5.76, 0), 'y', 3.70, 3.88, .18,
                iron, n=lod_pick(b, 36, 22, 12))
        if b.lod != 'far':
            handrail(b, 'InnerLift_crown_rail', [(-2.3, 0), (0, -2.3), (2.3, 0)],
                     11.34, .45, iron, 1.2)
    moving(b, 'InnerLift', (0, 5.70, 0), inner_lift)

    # Electrified water make-up plant and the only TL3 cable route.
    hipped_house(b, 'Valve_house', (4.62, 4.72), (1.75, 1.55), 2.55)
    plate(b, 'Pump_plinth', (3.46, .16, 4.92), (1.55, .32, .90), concrete)
    def pump_group():
        b.cyl('MakeUpPump_body', (3.25, .62, 4.92), .28, .62, iron,
              axis='x', n=lod_pick(b, 16, 10, 6))
        b.cyl('MakeUpPump_motor', (3.80, .62, 4.92), .34, .66, iron,
              axis='x', n=lod_pick(b, 16, 10, 6))
        b.cyl('MakeUpPump_coupling', (3.52, .62, 4.92), .12, .28, iron,
              axis='x', n=lod_pick(b, 12, 8, 6))
    moving(b, 'MakeUpPump', (3.52, .62, 4.92), pump_group)
    pipe(b, 'Pump_makeup_line', [(3.18, .60, 4.92), (2.92, .60, 4.20),
                                  (3.78, .72, 3.20)], .075, iron)
    pipe(b, 'Accent_01_CleatedPumpCable', [(4.94, 1.30, 3.88),
                                            (4.94, .42, 3.82),
                                            (4.45, .42, 4.72),
                                            (3.82, .42, 4.92)], .085,
         cable_black, sides=lod_pick(b, 8, 6, 4))
    plate(b, 'Accent_01_CleatedCableTray', (4.38, .39, 4.72),
          (1.28, .08, .20), cable_black)
    pipe(b, 'Accent_01_DoorLampCable', [(4.94, 1.30, 3.88),
                                         (4.94, 2.72, 3.86),
                                         (4.50, 2.92, 3.86)], .055,
         cable_black, sides=lod_pick(b, 8, 6, 4))
    plate(b, 'Accent_02_InstrumentCabinet', (4.65, 1.48, 3.84),
          (1.30, 1.58, .22), cabinet_grey)
    plate(b, 'Accent_02_JunctionBox', (5.05, 1.34, 3.70),
          (.44, .62, .12), cabinet_grey)
    b.cyl('Valve_house_door_lamp', (4.48, 2.91, 3.82), .12, .16,
          cabinet_grey, axis='z', n=lod_pick(b, 12, 8, 6))

    def recorder():
        b.cyl('Accent_02_RecorderChart', (4.38, 1.72, 3.68), .38, .18,
              cabinet_grey, axis='z', n=lod_pick(b, 14, 10, 6))
    moving(b, 'RecorderChart', (4.38, 1.72, 3.68), recorder)
    gauge(b, 'Accent_03_GovernorGauge', (.70, 1.05, 4.98), 'z', .22, .10, brass)
    gauge(b, 'Accent_03_BoardGauge', (4.00, 1.38, 3.67), '-z', .24, .10, brass)
    b.cyl('Accent_03_WaterGaugeCock', (4.48, .96, .20), .045, .20,
          brass, axis='x', n=lod_pick(b, 10, 8, 6))

    g2_stair(b)
    def boarding_ladder():
        sloped_ladder(b, 'Counterweighted_boarding_ladder',
                      (5.05, 13.15, 3.78), (2.92, 11.48, 2.18), .50)
        b.cyl('Boarding_counterweight', (4.82, 12.90, 3.62), .16, .26,
              iron, axis='x', n=lod_pick(b, 12, 8, 6))
    moving(b, 'BoardingLadder', (5.05, 13.15, 3.78), boarding_ladder)


def kerb_apron(b):
    plate(b, 'Containment_apron', (0, .10, 0), (10.35, .20, 10.35), concrete)
    for x in (-5.20, 5.20):
        plate(b, 'Containment_kerb', (x, .45, 0), (.30, .90, 10.40), concrete)
    for z in (-5.20, 5.20):
        # Leave a clear pipe notch around the north/south port column.
        plate(b, 'Containment_kerb', (-3.15, .45, z), (3.80, .90, .30), concrete)
        plate(b, 'Containment_kerb', (2.15, .45, z), (5.80, .90, .30), concrete)
    plate(b, 'BelowGround_Sump', (4.56, -.22, 4.55), (.65, .55, .65), dark)


def sphere_legs(b, center):
    cx, cy, cz = center
    # The six battered legs terminate in a real lower-hemisphere cradle.  The
    # ring is centred on the sphere's calculated section so no support floats
    # below the shell or disappears through it.
    contact_y = cy - 1.75
    contact_r = math.sqrt(2.10 ** 2 - (contact_y - cy) ** 2)
    annulus(b, 'Sphere_cradle_ring', (cx, contact_y, cz), 'y',
            contact_r - .11, contact_r + .11, .20, iron,
            n=lod_pick(b, 28, 18, 12))
    for i in range(6):
        t = i * math.tau / 6
        foot = Vector((cx + 1.52 * math.cos(t), .42, cz + 1.52 * math.sin(t)))
        top = Vector((cx + contact_r * math.cos(t), contact_y,
                      cz + contact_r * math.sin(t)))
        b.beam('Sphere_tubular_leg', tuple(foot), tuple(top), .19, iron)
        plate(b, 'Sphere_leg_plinth', (foot.x, .25, foot.z), (.62, .50, .62), concrete)
        if b.lod != 'far':
            nt = (i + 1) * math.tau / 6
            next_foot = Vector((cx + 1.52 * math.cos(nt), .42,
                                cz + 1.52 * math.sin(nt)))
            next_top = Vector((cx + contact_r * math.cos(nt), contact_y,
                               cz + contact_r * math.sin(nt)))
            b.beam('Sphere_cradle_brace', tuple(foot + Vector((0, .55, 0))),
                   tuple(next_top - Vector((0, .10, 0))), .06, iron)
            b.beam('Sphere_cradle_brace', tuple(next_foot + Vector((0, .55, 0))),
                   tuple(top - Vector((0, .10, 0))), .06, iron)


def pressure_sphere(b, index, center):
    uv_sphere(b, 'Hero_Sphere_%d' % index, center, 2.10, iron)
    cx, cy, cz = center
    # Current owner direction (2026-09-19) supersedes the earlier one-metre red
    # belt: retain only a thin identification line in the family chemistry paint.
    sphere_band(b, 'Chemistry_girth_line_%d' % index, center, 2.10,
                cy - .10, cy + .10, blue)
    b.cyl('Sphere_top_manway', (cx, cy + 2.26, cz), .30, .32, iron,
          n=lod_pick(b, 16, 10, 6))
    pipe(b, 'Sphere_bottom_nozzle', [(cx, cy - 2.12, cz), (cx, 1.05, cz)],
         .10, iron)
    if b.lod == 'near':
        # Orthogonal weld rings plus a few petal meridians give a welded-vessel read.
        for y in (cy - 1.32, cy + 1.32):
            rr = math.sqrt(max(0, 2.10 ** 2 - (y - cy) ** 2)) + .018
            annulus(b, 'Sphere_weld_seam', (cx, y, cz), 'y', rr - .025, rr, .035,
                    iron, n=28)


def g3(b):
    kerb_apron(b)
    centres = [(-2.50, 4.70, -1.80), (2.50, 4.70, -1.80),
               (0.0, 4.70, 2.53)]
    for i, center in enumerate(centres):
        sphere_legs(b, center)
        pressure_sphere(b, i + 1, center)

    north = port_back('gas_in')
    south = port_back('gas_out')
    # Fill circuit: edge -> compressor -> MOV -> three bottom branches.
    pipe(b, 'Fill_header', [north, (north[0], .45, -5.05),
                            (-4.45, .45, -5.05), (-4.45, .45, 2.35)],
         .075, iron)
    pipe(b, 'Compressed_fill_header', [(-3.05, 2.35, 2.35),
                                        (-3.05, 1.10, .30),
                                        (2.50, 1.10, .30)], .075, stainless)
    for cx, _, cz in centres:
        pipe(b, 'Sphere_fill_branch', [(cx, 1.10, .30), (cx, 1.10, cz)],
             .065, stainless)
    # Draw circuit: sphere nozzles -> regulator -> south port.
    for cx, _, cz in centres:
        pipe(b, 'Sphere_draw_branch', [(cx, 1.05, cz), (cx, .70, 4.45)],
             .065, stainless)
    pipe(b, 'Draw_header', [(-2.50, .70, 4.45), (3.10, .70, 4.45),
                             (3.55, .70, 4.05)], .085, stainless)
    pipe(b, 'Regulated_outlet', [(3.55, .70, 4.05), (3.55, .45, 5.05),
                                  (south[0], .45, 5.05), south], .075, iron)
    for x in (-4.45, -1.0, 2.50, 3.55):
        brick_pier(b, 'Pipe_sleeper', x, 4.45 if x > -4 else -4.80,
                   0, .34, .38, .42, concrete)

    # Compressor skid, intentionally west of the south sphere's access path.
    plate(b, 'Compressor_plinth', (-4.25, .35, 2.95), (2.65, .70, 1.30), concrete)
    b.cyl('Compressor_stage_one', (-4.50, 1.28, 2.72), .34, 1.08, blue,
          axis='x', n=lod_pick(b, 18, 12, 8))
    b.cyl('Compressor_stage_two', (-4.50, 1.28, 3.22), .26, .90, blue,
          axis='x', n=lod_pick(b, 18, 12, 8))
    plate(b, 'Compressor_green_upper_casing', (-4.38, 1.72, 2.95),
          (2.42, 1.02, 1.24), blue)
    b.cyl('Compressor_motor', (-3.55, 1.18, 2.95), .40, .82, iron,
          axis='x', n=lod_pick(b, 18, 12, 8))
    plate(b, 'Compressor_control_cabinet', (-5.05, 1.45, 2.96),
          (.46, 1.20, .72), cabinet_grey)
    plate(b, 'Compressor_green_cabinet_plinth', (-5.05, .82, 2.96),
          (.72, .18, .96), blue)
    def flywheel():
        spoked_wheel(b, 'Compressor_flywheel', (-3.98, 1.34, 2.34), 'x',
                     .45, .08, .18, 6, .10, .055, iron)
    moving(b, 'CompressorFlywheel', (-3.98, 1.34, 2.34), flywheel)
    # Open yellow guard in front of the real wheel, not a solid proxy.
    for y0, z0, y1, z1 in [(.80, 1.78, .80, 2.90),
                            (1.88, 1.78, 1.88, 2.90),
                            (.80, 1.78, 1.88, 1.78),
                            (.80, 2.90, 1.88, 2.90)]:
        b.beam('Accent_02_BeltGuard', (-3.72, y0, z0),
               (-3.72, y1, z1), .055, safety_yellow)
    if b.lod != 'far':
        for y in (1.00, 1.22, 1.44, 1.66):
            b.beam('Accent_02_BeltGuardSlat', (-3.72, y, 1.82),
                   (-3.72, y, 2.86), .065, safety_yellow)
    pipe(b, 'Accent_04_CompressorCable', [(-5.05, .92, 3.20),
                                           (-4.55, .62, 3.52),
                                           (-3.54, .72, 3.48)], .035,
         cable_black, sides=lod_pick(b, 8, 6, 4))

    # Regulator skid and canopy on the south-east side.
    plate(b, 'Regulator_plinth', (4.18, .35, 3.72), (2.55, .70, 1.35), concrete)
    plate(b, 'Regulator_green_canopy', (4.18, 2.34, 3.72),
          (2.45, .14, 1.24), blue)
    for x, z, sx, sz in [(4.18, 3.10, 2.45, .18),
                         (4.18, 4.34, 2.45, .18),
                         (2.96, 3.72, .18, 1.24),
                         (5.40, 3.72, .18, 1.24)]:
        plate(b, 'Regulator_green_canopy_fascia', (x, 2.16, z),
              (sx, .42, sz), blue)
    for x in (3.35, 5.0):
        for z in (3.25, 4.20):
            column(b, 'Regulator_canopy_post', x, z, .70, 2.30, .08, iron, False)
    def diaphragm():
        b.cyl('Regulator_diaphragm', (4.10, 1.35, 3.72), .43, .32,
              stainless, axis='x', n=lod_pick(b, 18, 12, 8))
    moving(b, 'RegulatorDiaphragm', (4.10, 1.35, 3.72), diaphragm)
    gauge(b, 'Regulator_inlet_gauge', (3.68, 1.82, 3.26), '-z', .12, .08, stainless)
    gauge(b, 'Regulator_outlet_gauge', (4.15, 1.82, 3.26), '-z', .12, .08, stainless)

    def actuator():
        b.cyl('MOVActuator_drive', (-3.04, 1.42, .30), .24, .46,
              cabinet_grey, axis='y', n=lod_pick(b, 14, 10, 6))
        b.box('MOVActuator_case', (-3.04, 1.70, .30), (.46, .34, .46),
              cabinet_grey)
    moving(b, 'MOVActuator', (-3.04, 1.10, .30), actuator)

    # Six relief bonnets form one articulated service assembly.  Their stainless
    # collection line rises at the east mast and remains visible end-to-end.
    def reliefs():
        for cx, cy, cz in centres:
            for dx in (-.28, .28):
                b.cyl('Relief_stem', (cx + dx, cy + 2.42, cz), .055, .34,
                      stainless, n=lod_pick(b, 12, 8, 6))
                b.cyl('Accent_01_ReliefBonnet', (cx + dx, cy + 2.62, cz), .11, .20,
                      signal_red, n=lod_pick(b, 14, 10, 6))
    relief_y = centres[0][1] + 2.62
    header_y = relief_y + .30
    moving(b, 'ReliefValves', (0, relief_y, 0), reliefs)
    for cx, _, cz in centres:
        pipe(b, 'Accent_01_ReliefHeader', [(cx, relief_y, cz),
                                            (cx, header_y, -3.85),
                                            (4.45, header_y, -3.85)], .065,
             signal_red, sides=lod_pick(b, 12, 8, 6))

    mast_x, mast_z = 4.55, -4.45
    for dx, dz in ((-.22, -.22), (.22, -.22), (.22, .22), (-.22, .22)):
        b.beam('Relief_mast_leg', (mast_x + dx, .90, mast_z + dz),
               (mast_x + dx, 14.35, mast_z + dz), .07, iron)
    for y in (2.2, 4.8, 7.4, 10.0, 12.6):
        if b.lod != 'far':
            b.beam('Relief_mast_brace', (mast_x - .22, y - .45, mast_z - .22),
                   (mast_x + .22, y + .45, mast_z - .22), .035, iron)
            b.beam('Relief_mast_brace', (mast_x - .22, y + .45, mast_z + .22),
                   (mast_x + .22, y - .45, mast_z + .22), .035, iron)
    pipe(b, 'Relief_vent_riser', [(4.45, header_y, -3.85),
                                   (mast_x, header_y, mast_z),
                                   (mast_x, 14.53, mast_z)], .10, stainless)
    b.cyl('Vent_green_head_band', (mast_x, 14.10, mast_z), .145, .40, blue,
          n=lod_pick(b, 14, 10, 6))
    b.cyl('Vent_weather_cap', (mast_x, 14.65, mast_z), .25, .30, stainless,
          n=lod_pick(b, 16, 10, 6))
    b.cyl('Accent_03_ObstructionBeacon', (mast_x, 14.43, mast_z), .095, .16,
          beacon_red, n=lod_pick(b, 14, 10, 6))
    if b.lod != 'far':
        hazard_band(b, 'Accent_02_MastExclusionPost',
                    (mast_x - .48, 1.25, mast_z + .48), 'y', .07, .70, 6)

    # Crown access is a narrow supported catwalk, not a solid deck driven through
    # all three manways. The ladder sits clear of the south sphere skin.
    catwalk_y = 6.99
    ladder(b, 'Sphere_access_ladder', -2.45, 2.53, .90, catwalk_y, 'z', .42, iron)
    platform(b, 'North_crown_catwalk', -2.80, 2.80, -2.55, -2.15,
             catwalk_y, iron, .09)
    platform(b, 'Crown_catwalk_spine', -1.40, -.90, -2.35, 2.55,
             catwalk_y, iron, .09)
    platform(b, 'South_crown_catwalk', -2.60, -.45, 2.28, 2.78,
             catwalk_y, iron, .09)
    # Short standoffs land on the vessel crowns and make the grating read as
    # carried rather than hovering above the spheres.
    for x, y, z in ((-2.50, 6.72, -2.35), (2.50, 6.72, -2.35),
                    (-1.15, 6.31, -2.35), (-1.15, 6.45, 2.53)):
        b.beam('Crown_catwalk_standoff', (x, y, z),
               (x, catwalk_y - .05, z), .065, iron)
    handrail(b, 'Accent_02_CrownHandrail', [(-2.80, -2.55), (2.80, -2.55)],
             catwalk_y, .74, safety_yellow, 1.4)
    handrail(b, 'Accent_02_CrownHandrail', [(-1.40, -2.35), (-1.40, 2.55)],
             catwalk_y, .74, safety_yellow, 1.4)
    handrail(b, 'Accent_02_CrownHandrail', [(-2.60, 2.78), (-.45, 2.78)],
             catwalk_y, .74, safety_yellow, 1.4)
    for x, z in [(-5.35, 2.10), (-3.10, 2.10), (-5.35, 3.90),
                 (3.00, 2.80), (5.38, 2.80), (5.38, 4.55)]:
        b.cyl('Accent_02_SkidBollard', (x, .72, z), .16, 1.04,
              safety_yellow, n=lod_pick(b, 12, 8, 6))
    # Detector wiring is separate from the compressor feed and stays legible.
    for x, z in ((-4.65, -4.55), (4.00, -4.55), (-4.65, 4.35), (4.00, 4.35)):
        column(b, 'Gas_detector_post', x, z, .20, 1.62, .055, iron, False)
        b.cyl('Gas_detector_head', (x, 1.66, z), .095, .16, cabinet_grey,
              axis='x', n=lod_pick(b, 12, 8, 6))
        if b.lod != 'far':
            pipe(b, 'Accent_04_DetectorCable', [(x, 1.45, z),
                                                 (x, .22, z),
                                                 (4.72, .22, 2.60)], .022,
                 cable_black, sides=lod_pick(b, 8, 6, 4))


BUILD = {
    'gas_storage_g1': g1,
    'gas_storage_g2': g2,
    'gas_storage_g3': g3,
}


def build(b):
    BUILD[SPEC['id']](b)


export_candidate(
    build,
    port_markers(),
    below_ground=(
        ('BelowGround_Tank', -5.55, (-5.10, 5.10), (-5.10, 5.10)),
        ('BelowGround_DipPipe', -1.10, (-.50, .50), (-5.10, 5.10)),
        ('BelowGround_Sump', -.55, (4.20, 4.95), (4.20, 4.95)),
    ),
)
