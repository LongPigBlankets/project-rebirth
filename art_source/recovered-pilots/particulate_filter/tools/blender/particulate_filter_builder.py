"""Particulate-filter ladder for the three-ladder production pilot.

The rungs share fixed port routing and a restrained material vocabulary while the
hero changes from masonry chamber, to cyclones, to bag house, to electrostatic
precipitator. Moving groups are articulated rest-pose geometry only.
"""
from pathlib import Path
import math
import sys
project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(), 'candidate_kit', 'exec'))


def frustum_y(b, name, x, z, y0, y1, r0, r1, material, n=None):
    """Closed vertical circular frustum in Godot coordinates."""
    n = n or lod_pick(b, 20, 12, 8)
    points = []
    for y, radius in ((y0, r0), (y1, r1)):
        for i in range(n):
            angle = math.tau * i / n
            points.append((x + radius * math.cos(angle), y, z + radius * math.sin(angle)))
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    return surface(b, name, points, faces, material, True)


def hopper(b, name, center, y0, y1, bottom_size, top_size, material):
    """Closed rectangular hopper, narrow at y0 and broad at y1."""
    x, z = center
    points = []
    for y, size in ((y0, bottom_size), (y1, top_size)):
        sx, sz = size
        points.extend([
            (x - sx / 2, y, z - sz / 2), (x + sx / 2, y, z - sz / 2),
            (x + sx / 2, y, z + sz / 2), (x - sx / 2, y, z + sz / 2),
        ])
    faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return surface(b, name, points, faces, material)


def rect_frustum_x(b, name, x0, x1, y, z, size0, size1, material):
    """Closed rectangular transition duct along X."""
    points = []
    for x, size in ((x0, size0), (x1, size1)):
        sy, sz = size
        points.extend([
            (x, y - sy / 2, z - sz / 2), (x, y + sy / 2, z - sz / 2),
            (x, y + sy / 2, z + sz / 2), (x, y - sy / 2, z + sz / 2),
        ])
    faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return surface(b, name, points, faces, material)


def arched_roof(b, name, x0, x1, zc, material):
    """Shallow solid barrel crown for the G1 masonry chamber."""
    profile = [(-1.70, 1.78), (-1.70, 1.85), (-1.15, 2.03),
               (0.0, 2.20), (1.15, 2.03), (1.70, 1.85), (1.70, 1.78)]
    points = [(x, y, zc + z) for x in (x0, x1) for z, y in profile]
    count = len(profile)
    faces = [tuple(range(count - 1, -1, -1)), tuple(range(count, 2 * count))]
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, j, count + j, count + i))
    return surface(b, name, points, faces, material)


def closed_door(b, name, center, size, material=iron):
    b.box(name, center, size, material, bevel=.025)
    x, y, z = center
    if b.lod != 'far':
        for dx in (-size[0] * .36, size[0] * .36):
            b.beam(name + '_wedge', (x + dx, y - size[1] * .32, z + size[2] * .58),
                   (x + dx, y + size[1] * .32, z + size[2] * .58), .035, material)


def foundation_and_frame(b, top, material=iron, slab=(5.6, 5.6, .30), prefix='Hero_'):
    sx, sz, height = slab
    b.box(prefix + 'Foundation', (0, height / 2, 0),
          (sx, height, sz), concrete, bevel=.035)
    for x in (-1.9, 1.9):
        for z in (-1.15, 1.15):
            column(b, prefix + 'FrameColumn', x, z, slab[2], top, .24, material)
    for z in (-1.15, 1.15):
        b.beam(prefix + 'FrameCross', (-1.9, top, z), (1.9, top, z), .16, material)
        if b.lod != 'far':
            b.beam(prefix + 'FrameBrace', (-1.9, slab[2] + .35, z),
                   (1.9, top - .20, z), .075, material)


def g1(b):
    # A primitive upright collector: a masonry settling body over a pronounced
    # hopper, carried by an external iron cage. Its construction is TL2, but its
    # vessel/frame/hopper silhouette now establishes the family used by G2-G4.
    b.box('Hero_Raft', (0, .15, 0), (5.6, .30, 5.6), concrete, bevel=.035)
    hopper(b, 'Hero_SettlingHopper', (0, 0), .48, 1.90,
           (.48, .48), (2.78, 2.08), brick)
    b.box('Hero_HopperShoulderCourse', (0, 1.88, 0), (2.84, .12, 2.14),
          refractory, bevel=.018)
    b.box('Hero_UprightChamber', (0, 2.50, 0), (2.80, 1.23, 2.10),
          brick, bevel=.025)
    # The broad field is soot-blackened sheet while the rim/straps remain iron,
    # so the lid reads as dark metal even under the bright strategy lighting.
    hopper(b, 'Hero_DarkMetalLid', (0, 0), 3.115, 3.42,
           (3.06, 2.34), (2.50, 1.75), dark)
    for z in (-1.14, 1.14):
        b.beam('Hero_LidRim', (-1.49, 3.13, z), (1.49, 3.13, z), .045, iron)
    for x in (-1.49, 1.49):
        b.beam('Hero_LidRim', (x, 3.13, -1.14), (x, 3.13, 1.14), .045, iron)
    for z in (-1.08, 0, 1.08):
        b.beam('Hero_LidStrap', (-1.46, 3.22, z),
               (1.46, 3.22, z), .032, iron)

    # Iron arris straps expose the hopper taper from SW and NE even when the
    # broad brick faces fall into shadow beneath the chamber.
    if b.lod != 'far':
        for x in (-1, 1):
            for z in (-1, 1):
                b.beam('Hero_HopperArris', (x * .23, .50, z * .23),
                       (x * 1.37, 1.88, z * 1.02), .038, iron)

    # Cage posts are outside the masonry, land on visible feet and are tied at
    # both hopper shoulder and lid. Lower diagonals carry the collector weight.
    for x in (-1.78, 1.78):
        for z in (-1.34, 1.34):
            column(b, 'Hero_FramePost', x, z, .30, 3.30, .085, iron)
            b.box('Hero_FrameFoot', (x, .34, z), (.34, .08, .34),
                  iron, bevel=.015)
    for y in (1.88, 3.28):
        for z in (-1.34, 1.34):
            b.beam('Hero_FrameCross', (-1.78, y, z), (1.78, y, z), .075, iron)
        for x in (-1.78, 1.78):
            b.beam('Hero_FrameEnd', (x, y, -1.34), (x, y, 1.34), .075, iron)
    if b.lod != 'far':
        for z in (-1.34, 1.34):
            b.beam('Hero_FrameBrace', (-1.78, .48, z), (-1.18, 1.80, z), .055, iron)
            b.beam('Hero_FrameBrace', (1.78, .48, z), (1.18, 1.80, z), .055, iron)

    # Staggered internal baffles hang inside the elevated chamber.
    if b.lod != 'far':
        for i, x in enumerate((-.70, 0, .70)):
            z = -.28 if i % 2 == 0 else .28
            b.box('Internal_Baffle', (x, 2.50, z), (.035, .90, 1.30),
                  iron, bevel=.008)
            b.beam('Internal_BaffleRail', (x, 2.96, -.78),
                   (x, 2.96, .78), .035, iron)

    # Tie rods and plate washers visibly clamp the masonry vessel to the cage.
    for x in (-1.05, -.35, .35, 1.05):
        b.beam('TieRod', (x, 2.52, -1.12), (x, 2.52, 1.12), .035, iron)
        for z in (-1.13, 1.13):
            b.cyl('TieRodWasher', (x, 2.52, z), .11, .045, iron,
                  axis='z', n=lod_pick(b, 12, 8, 6))

    # Low standard ports rise to opposite sides of the collector, making the
    # gas path and its relationship to later vertical machines immediately clear.
    gas_in = port_back('gas_in', .02)
    gas_out = port_back('gas_out', .02)
    pipe(b, 'InletRiser', [gas_in, (-1.96, .45, 0), (-1.96, 2.20, 0),
                           (-1.38, 2.20, 0)], .17, iron)
    b.box('InletSplay', (-1.36, 2.20, 0), (.32, .62, .76), brick, bevel=.02)
    b.box('OutletBreechingBrick', (1.28, 2.78, 0), (.42, .70, .78),
          brick, bevel=.02)
    b.box('OutletBreechingBonnet', (1.54, 2.91, 0), (.46, .64, .82),
          iron, bevel=.06)
    pipe(b, 'OutletDowncomer', [(1.56, 2.91, 0), (2.10, 2.91, 0),
                                (2.10, .45, 0), gas_out], .17, iron)

    # The hopper throat, slide gate and covered chute remain visible below the
    # vessel instead of being buried inside a ground-level shed.
    dust_back = port_back('dust_out', .08)
    b.box('HopperThroat', (0, .50, .18), (.46, .34, .46), brick, bevel=.02)
    b.beam('CoveredDustChute', (0, .66, .36),
           (dust_back[0], dust_back[1], dust_back[2] - .08), .38, iron)

    # Closed rest-pose doors are one articulated assembly; gate and dampers stay separate.
    def doors():
        closed_door(b, 'CleaningDoorWest', (-.62, 2.48, 1.19), (.62, .82, .10))
        closed_door(b, 'CleaningDoorEast', (.62, 2.48, 1.19), (.62, .82, .10))
    moving(b, 'CleaningDoors', (-.94, 2.48, 1.24), doors)

    def gate():
        b.box('HopperSlide', (0, .72, .44), (.52, .10, .40), iron, bevel=.015)
        b.beam('GateRack', (.20, .72, .58), (.74, .72, .58), .035, iron)
        handwheel(b, 'GateHandwheel', (.74, .72, .58), 'x', .16, iron)
    moving(b, 'HopperGate', (0, .72, .44), gate)

    def dampers():
        for x, y in ((-1.96, 1.28), (2.10, 1.36)):
            b.cyl('DamperShaft', (x, y, 0), .035, .52, iron, axis='z', n=8)
            b.beam('DamperLever', (x, y, .24), (x + .30, y + .22, .24), .035, iron)
    moving(b, 'Dampers', (-1.96, 1.28, 0), dampers)

    # A continuous, fully supported south service deck reaches both raised doors.
    # Its west end grows into a true stair-head landing so the full top tread
    # finishes over wood rather than merely clipping the old deck edge.
    platform(b, 'DoorPlatform', -1.35, 1.35, 1.30, 2.18, 1.86, wood)
    platform(b, 'DoorPlatformLanding', -2.02, -1.35, 1.68, 2.30, 1.86, wood)
    for x in (-1.16, -.30, .30, 1.16):
        for z in (1.42, 2.0):
            b.beam('DoorPlatform_Trestle', (x, .30, z), (x, 1.82, z), .075, wood)
        b.beam('DoorPlatform_Knee', (x, .72, 2.0), (x, 1.80, 1.44), .055, iron)
    # Two posts and transverse joists carry the projecting landing down to the
    # raft; knees tie it back to the main deck frame.
    for z in (1.76, 2.22):
        b.beam('DoorPlatformLanding_Post', (-1.90, .30, z),
               (-1.90, 1.82, z), .075, wood)
        b.beam('DoorPlatformLanding_Joist', (-1.98, 1.79, z),
               (-1.38, 1.79, z), .060, wood)
        b.beam('DoorPlatformLanding_Knee', (-1.90, .72, z),
               (-1.38, 1.80, z), .050, iron)

    # The south guard starts east of the stair width, leaving a deliberate
    # access opening. A west return guards the exposed landing edge.
    handrail(b, 'DoorPlatform_OuterRail', [(-1.02, 2.18), (1.35, 2.18)],
             1.86, .72, iron, 1.08)
    handrail(b, 'DoorPlatformLanding_WestRail', [(-2.02, 1.68), (-2.02, 2.30)],
             1.86, .72, iron, 1.08)

    # Dark iron treads sit on two continuous stringers. The top tread overlaps
    # the west/front platform corner in X, Y and Z instead of stopping short.
    step_count = 7 if b.lod != 'far' else 4
    for i in range(step_count):
        t = i / (step_count - 1)
        b.box('IronStairTread', (-1.52, .36 + 1.46 * t, 2.70 - .72 * t),
              (.84, .09, .30), iron, bevel=.012)
    for x in (-1.82, -1.22):
        b.beam('IronStairStringer', (x, .34, 2.70),
               (x, 1.78, 1.98), .060, iron)
    # Handrails follow the flight sides and stop at the open landing head.
    for x in (-1.98, -1.06):
        for t in (0, .5, 1):
            y = .36 + 1.46 * t
            z = 2.70 - .72 * t
            b.beam('IronStairRail_Post', (x, y, z),
                   (x, y + .72, z), .038, iron)
        b.beam('IronStairRail_Top', (x, 1.08, 2.70),
               (x, 2.54, 1.98), .040, iron)

    # Tools and gauge board are fixed to the vessel/frame, not floating props.
    if b.lod != 'far':
        for i in range(4):
            b.beam('PokingBar', (-.24 + i * .11, 2.02, 1.25),
                   (-.24 + i * .11, 2.84, 1.25), .024, iron)
    b.box('GaugeBoard', (-1.22, 2.48, 1.25), (.50, .70, .08), iron, bevel=.02)
    b.beam('GaugeBoardBracket', (-1.22, 2.08, 1.22),
           (-1.22, 2.18, 1.25), .045, iron)
    for x in (-1.34, -1.10):
        b.cyl('Accent_01_ManometerCase', (x, 2.52, 1.305), .10, .035,
              brass, axis='z', n=lod_pick(b, 14, 10, 6))
        if b.lod == 'near':
            pipe(b, 'ManometerImpulse', [(x, 2.42, 1.30), (x, 2.20, 1.30),
                                         (-1.50 if x < -1.2 else 1.46, 2.20, 1.08)],
                 .012, brass)


def g2(b):
    foundation_and_frame(b, 4.58, iron, slab=(5.4, 5.4, .25))
    cyclone_z = (-.72, .72)
    for z in cyclone_z:
        frustum_y(b, 'Hero_CycloneCone', 0, z, 2.0, 4.6, .15, .55, iron)
        b.cyl('Hero_CycloneBarrel', (0, 5.40, z), .55, 1.60, blue,
              n=lod_pick(b, 24, 14, 8))
        b.cyl('Hero_CycloneCover', (0, 6.22, z), .60, .08, blue,
              n=lod_pick(b, 20, 12, 8))
        for y in (2.65, 3.35, 4.55):
            radius = .15 + (y - 2.0) / 2.6 * .40
            annulus(b, 'ConeStiffener', (0, y, z), 'y',
                    radius - .025, radius + .025, .07, iron)

    hopper(b, 'DustHopper', (0, 0), 1.05, 2.02, (.34, .34), (1.65, 1.15), iron)
    dust_back = port_back('dust_out', .08)
    b.beam('CoveredDustChute', (0, 1.10, .28),
           (dust_back[0], dust_back[1], dust_back[2] - .08), .42, iron)

    gas_in = port_back('gas_in', .02)
    pipe(b, 'InletRiser', [gas_in, (-2.38, .45, 0), (-2.38, 5.38, 0)], .17, iron)
    for z in cyclone_z:
        pipe(b, 'TangentialBranch', [(-2.38, 5.38, 0), (-.48, 5.38, z)], .15, iron)
        b.box('TangentialInlet', (-.30, 5.38, z), (.42, .28, .48), iron, bevel=.03)

    for z in cyclone_z:
        pipe(b, 'VortexFinder', [(0, 6.20, z), (0, 6.88, z),
                                 (.82, 6.88, z)], .15, iron)
    # Both vortex finders enter one transverse collector; the shared riser then
    # feeds the east downcomer. No branch terminates as an orphan.
    pipe(b, 'CleanGasCollector', [(.82, 6.88, -.72), (.82, 6.88, .72)],
         .18, iron)
    gas_out = port_back('gas_out', .02)
    pipe(b, 'CleanHeader', [(.82, 6.88, 0), (.82, 7.10, 0),
                            (2.38, 7.10, 0), (2.38, .45, 0), gas_out], .18, iron)

    platform(b, 'AccessPlatform', -1.45, 1.45, -1.72, -1.30, 4.42, iron)
    handrail(b, 'AccessRail', [(-1.45, -1.72), (1.45, -1.72)], 4.42, .86, iron)
    ladder(b, 'AccessLadder', 1.72, -1.52, .25, 4.38, 'z', .42, iron)

    def rapper():
        b.cyl('RapperMotor', (-.42, 3.22, 0), .18, .42, iron,
              axis='x', n=lod_pick(b, 16, 10, 6))
        b.cyl('RapperCam', (-.14, 3.22, 0), .14, .08, iron,
              axis='x', n=lod_pick(b, 14, 10, 6))
        for z in (-.46, .46):
            b.beam('RapperHammer', (-.08, 3.22, z * .35), (.10, 3.02, z), .045, iron)
    moving(b, 'Rapper', (-.14, 3.22, 0), rapper)

    def flap():
        b.box('FlapPlate', (0, 1.55, .22), (.42, .08, .42), iron, bevel=.02)
        b.beam('FlapArm', (.18, 1.55, .22), (.48, 1.78, .22), .035, iron)
        b.cyl('FlapCounterweight', (.52, 1.82, .22), .09, .12, iron, axis='z', n=10)
    moving(b, 'FlapValve', (0, 1.55, .22), flap)

    # Cable/junction-box and gauge assemblies are the two declared era accents.
    pipe(b, 'Accent_01_RapperCable', [(-.62, 3.22, -.16), (-1.48, 3.22, -1.18),
                                      (-1.48, 1.25, -1.18)], .045, cable_black, bend=.12)
    b.box('Accent_01_JunctionBox', (-1.48, 1.25, -1.18), (.52, .68, .28),
          cable_black, bevel=.025)
    b.box('GaugeBoard', (-1.76, 1.48, 1.46), (.62, .78, .10), iron, bevel=.02)
    for x in (-1.91, -1.61):
        b.cyl('Accent_02_ManometerCase', (x, 1.52, 1.525), .15, .055,
              brass, axis='z', n=lod_pick(b, 14, 10, 6))


def g3(b):
    foundation_and_frame(b, 4.0, iron, slab=(5.6, 5.6, .35))
    # Hero includes the carrying frame and clean plenum, not the unrelated riser.
    b.box('Hero_CasingLower', (0, 5.20, 0), (4.60, 2.40, 2.60), iron, bevel=.035)
    b.box('Hero_CasingPaintBand', (0, 6.90, 0), (4.60, 1.00, 2.60), blue, bevel=.035)
    b.box('Hero_CleanPlenum', (0, 7.85, 0), (4.60, .90, 2.60), blue, bevel=.04)
    for z in (-1.315, 1.315):
        b.box('CasingPaintPanel', (0, 5.90, z), (4.52, 1.00, .04), blue, bevel=.012)
    b.box('CasingDivision', (0, 5.70, 1.325), (.06, 3.35, .05), iron)
    if b.lod != 'far':
        for x in (-1.15, 1.15):
            closed_door(b, 'AccessDoor', (x, 5.30, 1.335), (.82, 1.55, .08), iron)
            b.box('SightWindow', (x, 5.75, 1.385), (.30, .24, .025), glass, bevel=.025)
        # Existing Shared_Soot is used for bag media; no invented cloth/lagging texture.
        columns = 6 if b.lod == 'near' else 4
        rows = 4 if b.lod == 'near' else 3
        for ix in range(columns):
            for iz in range(rows):
                x = -1.72 + 3.44 * ix / max(1, columns - 1)
                z = -.82 + 1.64 * iz / max(1, rows - 1)
                b.cyl('Internal_Bag', (x, 5.90, z), .075, 3.0, dark,
                      n=lod_pick(b, 10, 8, 6))

    for x in (-1.15, 1.15):
        hopper(b, 'BagHopper', (x, 0), 1.58, 4.0, (.32, .32), (2.20, 2.38), iron)
    b.box('ScrewTrough', (0, 1.50, .48), (4.20, .38, .46), iron, bevel=.08)
    b.box('AirlockHousing', (1.62, 1.16, .72), (.62, .58, .62), iron, bevel=.10)
    dust_back = port_back('dust_out', .08)
    b.beam('CoveredDustChute', (1.62, 1.02, .92),
           (dust_back[0], dust_back[1], dust_back[2] - .08), .46, iron)

    gas_in = port_back('gas_in', .02)
    pipe(b, 'DirtyGasRiser', [gas_in, (-2.46, .45, 0), (-2.46, 3.42, 0)], .21, iron)
    b.box('InletSplitter', (-2.30, 3.42, 0), (.42, .72, .72), iron, bevel=.04)
    for z in (-.70, .70):
        pipe(b, 'InletBranch', [(-2.30, 3.42, 0), (-1.88, 3.42, z)], .16, iron)
    air_band = paint('AirBand')
    annulus(b, 'Accent_03_DirtyGasBand', (-2.46, 2.55, 0), 'y', .205, .255, .18, air_band)

    gas_out = port_back('gas_out', .02)
    pipe(b, 'CleanGasRiser', [(1.72, 8.28, 0), (1.72, 8.95, 0),
                              (2.42, 8.95, 0), (2.42, .45, 0), gas_out], .21, iron)

    platform(b, 'NorthPlatform', -2.38, 2.38, -1.75, -1.32, 4.22, iron)
    platform(b, 'TopLanding', -.95, 1.45, -1.72, -1.35, 8.30, iron)
    handrail(b, 'Accent_01_NorthRail', [(-2.38, -1.75), (2.38, -1.75)],
             4.22, .92, safety_yellow)
    handrail(b, 'Accent_01_TopRail', [(-.95, -1.72), (1.45, -1.72)],
             8.30, .72, safety_yellow)
    ladder(b, 'RoofLadder', 2.15, -1.47, 4.22, 8.18, 'z', .42, iron)

    # Guards remain static; bars, poppets, screw and airlock retain independent pivots.
    for x in (-1.15, 1.15):
        b.box('Accent_01_ShakerGuard', (x, 8.58, -.20), (.72, .42, .62),
              safety_yellow, bevel=.10)

    def shakers():
        for x in (-1.15, 1.15):
            b.beam('ShakerBar', (x - .62, 8.54, -.20), (x + .62, 8.54, -.20), .055, iron)
            b.cyl('ShakerCrank', (x, 8.56, -.55), .13, .08, iron,
                  axis='z', n=lod_pick(b, 14, 10, 6))
    moving(b, 'ShakerBars', (-1.15, 8.54, -.20), shakers)

    def poppets():
        for x in (-1.15, 1.15):
            b.cyl('PoppetDisc', (x, 7.83, .52), .23, .08, iron,
                  axis='y', n=lod_pick(b, 16, 10, 6))
            b.beam('PoppetStem', (x, 7.83, .52), (x, 8.42, .52), .035, iron)
            b.box('PoppetFlag', (x + .14, 8.40, .52), (.28, .12, .05), safety_yellow)
    moving(b, 'PoppetDampers', (-1.15, 7.83, .52), poppets)

    def screw():
        b.cyl('DustScrewShaft', (0, 1.50, .48), .105, 4.10, iron,
              axis='x', n=lod_pick(b, 14, 10, 6))
        if b.lod == 'near':
            for x in (-1.6, -.8, 0, .8, 1.6):
                annulus(b, 'DustScrewFlight', (x, 1.50, .48), 'x', .10, .17, .035, iron, n=10)
    moving(b, 'DustScrew', (0, 1.50, .48), screw)

    def airlock():
        b.cyl('AirlockRotor', (1.62, 1.16, .72), .22, .68, iron,
              axis='x', n=lod_pick(b, 14, 10, 6))
        for angle in range(0, 360, 90 if b.lod != 'far' else 180):
            radians = math.radians(angle)
            b.beam('AirlockVane', (1.27, 1.16, .72),
                   (1.27, 1.16 + .20 * math.cos(radians),
                    .72 + .20 * math.sin(radians)), .035, iron)
    moving(b, 'RotaryAirlock', (1.62, 1.16, .72), airlock)

    b.box('Accent_01_ScrewGuard', (2.25, 1.50, .48), (.48, .56, .62),
          safety_yellow, bevel=.10)
    pipe(b, 'Accent_02_Conduit', [(1.42, 8.48, -.52), (2.06, 8.48, -1.12),
                                  (2.06, 1.72, -1.12), (-1.70, 1.72, 1.38)],
         .035, cable_black, bend=.16)
    b.box('ControlCabinet', (-1.78, 1.50, 1.48), (.82, 1.20, .34),
          cabinet_grey, bevel=.05)
    gauge(b, 'DifferentialGauge', (-1.78, 1.65, 1.67), 'z', .17, .05, iron)
    stack_light(b, 'Accent_04_StackLight', (-1.50, 2.10, 1.48),
                ('green', 'amber'), .38)


def g4(b):
    casing_grey = paint('CasingGrey')
    lagging = paint('Lagging')
    air_band = paint('AirBand')
    arc_glow = glow('ArcGlow')
    foundation_and_frame(b, 3.2, stainless, slab=(5.6, 5.6, .40))
    b.box('Hero_Casing', (0, 5.20, 0), (4.40, 4.00, 3.00), casing_grey, bevel=.04)
    b.box('Hero_CasingTopBand', (0, 7.50, 0), (4.40, .60, 3.00), blue, bevel=.04)
    for z in (-1.515, 1.515):
        b.box('CasingPaintPanel', (0, 6.60, z), (4.32, 1.20, .04), blue, bevel=.012)
    for x in (-1.45, 0, 1.45):
        b.box('LaggedPanelSeam', (x, 5.15, 1.515), (.08, 3.72, .035),
              lagging, bevel=.012)

    # Closed gas-tight doors and a small live-field sight port face the review camera.
    for x in (-1.05, 1.05):
        closed_door(b, 'GasTightDoor', (x, 5.20, 1.54), (.92, 1.62, .10), stainless)
    b.cyl('SightPortGlass', (-1.05, 5.30, 1.615), .20, .035, glass,
          axis='z', n=lod_pick(b, 18, 12, 8))
    b.cyl('CoronaGlow', (-1.05, 5.30, 1.635), .135, .012, arc_glow,
          axis='z', n=lod_pick(b, 18, 12, 8))
    if b.lod != 'far':
        for i in range(7 if b.lod == 'near' else 4):
            x = -.42 + i * .14
            b.box('PlateBankGlimpse', (x - 1.05, 5.30, 1.655),
                  (.035, .58, .015), stainless)

    # The transformer-rectifier is integrated on the machine deck; no electricity port exists.
    b.box('Hero_TransformerTank', (1.02, 8.38, -.45), (1.40, 1.10, 1.02),
          casing_grey, bevel=.10)
    if b.lod != 'far':
        for x in (.48, .68, .88, 1.08, 1.28, 1.48):
            b.box('TransformerCoolingFin', (x, 8.38, .075), (.08, .84, .055),
                  stainless, bevel=.008)
    b.box('Hero_RectifierCabinet', (-.30, 8.34, -.48), (.82, 1.02, .92),
          casing_grey, bevel=.05)
    for x in (.62, 1.22):
        b.cyl('TransformerBushing', (x, 8.98, -.43), .10, .46, glass,
              n=lod_pick(b, 16, 10, 6))

    # Collecting surfaces remain editable and partly visible through the sight port.
    if b.lod != 'far':
        for row in (-.72, 0, .72):
            plate_count = 6 if b.lod == 'near' else 3
            for i in range(plate_count):
                x = -1.48 + i * (2.96 / max(1, plate_count - 1))
                b.box('Internal_CollectingPlate', (x, 5.30, row),
                      (.035, 3.0, .42), stainless)
            wire_count = 5 if b.lod == 'near' else 2
            for i in range(wire_count):
                x = -1.18 + i * (2.36 / max(1, wire_count - 1))
                b.beam('Internal_DischargeWire', (x, 3.90, row + .22),
                       (x, 6.70, row + .22), .012, iron)

    gas_in = port_back('gas_in', .02)
    pipe(b, 'DirtyGasRiser', [gas_in, (-2.48, .45, 0), (-2.48, 4.95, 0)],
         .21, stainless)
    rect_frustum_x(b, 'DistributionNozzle', -2.48, -2.18, 4.95, 0,
                   (.70, .70), (2.65, 2.20), stainless)
    annulus(b, 'Accent_04_DirtyGasBand', (-2.48, 2.58, 0), 'y',
            .205, .255, .18, air_band)
    if b.lod != 'far':
        for x in (-2.34, -2.22):
            b.box('DistributionScreen', (x, 4.95, 0), (.025, 2.45, 2.05), stainless)

    gas_out = port_back('gas_out', .02)
    pipe(b, 'CleanOutletDuct', [(1.72, 7.76, 0), (1.72, 10.12, 0),
                                (2.42, 10.12, 0), (2.42, .45, 0), gas_out],
         .21, stainless)

    # Twin heated hoppers converge on one airlock and the standard south chute.
    for x in (-1.05, 1.05):
        hopper(b, 'HeatedHopper', (x, 0), 1.55, 3.20,
               (.34, .34), (2.00, 2.18), stainless)
        b.box('HopperLaggingBand', (x, 2.32, 1.08), (1.22, .18, .08),
              lagging, bevel=.015)
    b.box('AirlockHousing', (0, 1.26, .58), (.78, .62, .70), stainless, bevel=.12)
    dust_back = port_back('dust_out', .08)
    b.beam('CoveredDustChute', (0, 1.03, .82),
           (dust_back[0], dust_back[1], dust_back[2] - .08), .48, stainless)

    platform(b, 'MachineWalkway', -2.38, 2.38, -1.86, -1.43, 3.42, stainless)
    platform(b, 'TopDeck', -2.18, 2.18, -1.42, 1.42, 7.82, stainless)
    handrail(b, 'Accent_02_TopHazardRail', [(-2.18, -1.42), (2.18, -1.42),
                                             (2.18, 1.42)], 7.82, .82,
             safety_yellow)
    b.box('Accent_02_WalkwayKick', (0, 3.51, -1.87), (4.72, .22, .08), safety_yellow)
    ladder(b, 'TopDeckLadder', 2.22, -1.62, 3.42, 7.72, 'z', .42, stainless)

    def rappers():
        for i in range(8):
            x = -1.72 + i * .49
            b.cyl('MagneticRapper', (x, 8.12, .84), .12, .34, casing_grey,
                  n=lod_pick(b, 14, 10, 6))
            b.beam('RapperRod', (x, 7.95, .84), (x, 7.36, .84), .025, stainless)
    moving(b, 'Rappers', (-1.72, 8.12, .84), rappers)

    def screen_rappers():
        for y in (4.45, 5.45):
            b.cyl('ScreenRapperHead', (-2.38, y, 1.08), .11, .22, stainless,
                  axis='x', n=lod_pick(b, 14, 10, 6))
            b.beam('ScreenRapperArm', (-2.27, y, 1.08),
                   (-2.10, y - .18, 1.08), .03, stainless)
    moving(b, 'ScreenRappers', (-2.38, 4.45, 1.08), screen_rappers)

    def airlock():
        b.cyl('AirlockRotor', (0, 1.26, .58), .24, .82, stainless,
              axis='x', n=lod_pick(b, 16, 10, 6))
        for angle in range(0, 360, 90 if b.lod != 'far' else 180):
            radians = math.radians(angle)
            b.beam('AirlockVane', (-.42, 1.26, .58),
                   (-.42, 1.26 + .22 * math.cos(radians),
                    .58 + .22 * math.sin(radians)), .035, stainless)
    moving(b, 'RotaryAirlock', (0, 1.26, .58), airlock)

    def outlet_damper():
        b.cyl('OutletDamperShaft', (2.42, 1.30, 0), .035, .52, stainless,
              axis='z', n=8)
        b.beam('OutletDamperLever', (2.42, 1.30, .24),
               (2.10, 1.58, .24), .04, stainless)
    moving(b, 'OutletDamper', (2.42, 1.30, 0), outlet_damper)

    # Five declared accents, each tied to its actual assembly.
    b.box('Accent_01_SequenceCabinet', (-1.35, 8.42, .54),
          (.66, .92, .48), casing_grey, bevel=.04)
    b.box('Accent_01_SequenceEdge', (-1.68, 8.42, .79),
          (.045, .82, .025), led_teal)
    b.box('ControlCabinet', (-1.72, 1.54, 1.48),
          (1.0, 1.80, .38), casing_grey, bevel=.05)
    b.box('Accent_01_ControlEdge', (-2.20, 1.54, 1.69),
          (.045, 1.62, .025), led_teal)
    b.box('Accent_02_AirlockGuard', (.66, 1.26, .58),
          (.72, .78, .92), safety_yellow, bevel=.12)
    pipe(b, 'Accent_03_HVCable', [(1.20, 8.94, -.42), (1.82, 8.94, -.98),
                                  (1.82, 1.82, -1.08), (-1.30, 1.82, 1.30)],
         .038, cable_black, bend=.18)

    # Teal mast band and two-colour beacon terminate below the hard 11 m envelope.
    b.cyl('BeaconMast', (2.04, 9.34, .48), .055, 2.78, stainless, n=8)
    b.cyl('Accent_01_TealMastBand', (2.04, 10.20, .48), .075, .48,
          led_teal, n=10)
    b.cyl('Accent_05_BeaconGreen', (2.04, 10.78, .48), .105, .16,
          beacon_green, n=lod_pick(b, 14, 10, 6))
    b.cyl('Accent_05_BeaconRed', (2.04, 10.94, .48), .105, .12,
          beacon_red, n=lod_pick(b, 14, 10, 6))


def build(b):
    builders = {
        'particulate_filter_g1': g1,
        'particulate_filter_g2': g2,
        'particulate_filter_g3': g3,
        'particulate_filter_g4': g4,
    }
    builders[SPEC['id']](b)


export_candidate(build, port_markers())
