"""Owner-reviewed straight mechanical transmissions, in Godot metres.

Rest-pose articulated machinery. Perforated guards have actual holes; bearings
have open bores. Service space, lubrication routes and brake linkages are built
as physical parts, not render-only annotations. Shared PBR inputs are read-only.
"""
from pathlib import Path
import math
import sys

project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(), 'candidate_kit', 'exec'))
import industrial_finishes

GRADE = SPEC['grade']
FINISHES = {n: paint(n) for n in ('FineConcrete', 'ForgedIron', 'SatinSteel', 'CoatedCabinet')}
AXLE = 1.05


def recoloured_map(material, factor, name):
    """Fresh family PNG from linear source pixels; shared PBR maps stay intact.

    A new image is saved before packing so no original packed file bytes can
    mask the changed pixels. Only color changes; normal and roughness stay
    bound to the shared ForgedIron maps.
    """
    bs = material.node_tree.nodes.get('Principled BSDF')
    link = next(iter(bs.inputs['Base Color'].links))
    source = link.from_node.image
    image = bpy.data.images.new(name, width=source.size[0], height=source.size[1], alpha=True)
    image.colorspace_settings.name = source.colorspace_settings.name
    import numpy as np
    pixels = np.empty(len(image.pixels), dtype=np.float32)
    source.pixels.foreach_get(pixels)
    pixels.reshape(-1, 4)[:, :3] *= factor
    np.clip(pixels, 0, 1, out=pixels)
    image.pixels.foreach_set(pixels)
    target = Path(a.output, 'textures', name+'.png')
    target.parent.mkdir(parents=True, exist_ok=True)
    image.filepath_raw = str(target)
    image.file_format = 'PNG'
    image.save()
    image.pack()
    link.from_node.image = image


OILED_IRON = paint('OiledTransmissionIron')
industrial_finishes.bind(OILED_IRON, project, 'ForgedIron')
recoloured_map(OILED_IRON, .35, 'Transmission_OiledIron')

# Family-local tessellation: the generic annulus defaults are intended for
# large vessels, not dozens of sub-25cm rings. Preserve radial silhouette error
# while scaling small bearings, clips and cylinders to their screen size.
_kit_annulus = annulus
_kit_cylinder = Build.cyl


def annulus(b, name, center, axis, inner, outer, depth, m=None, n=None):
    from curved_shapes import segments
    minimum = lod_pick(b, 28, 18, 10) if outer >= .40 else lod_pick(b, 14, 8, 6)
    if n is not None:
        minimum = min(n, minimum)
    count = segments(outer, b.lod, minimum)
    return _kit_annulus(b, name, center, axis, inner, outer, depth, m, count)


def compact_cylinder(self, name, p, r, h, m=iron, axis='y', n=None):
    minimum = lod_pick(self, 14, 8, 6)
    return _kit_cylinder(self, name, p, r, h, m, axis, min(n, minimum) if n is not None else minimum)


Build.cyl = compact_cylinder


def finish(b):
    roles = {iron.name: 'ForgedIron', concrete.name: 'FineConcrete',
             stainless.name: 'SatinSteel', cabinet_grey.name: 'CoatedCabinet'}
    industrial_finishes.apply(b.col.objects, project, lambda n: FINISHES[n],
                             lambda ob, old: roles.get(old.name), uv_scale=2.5,
                             weathering_retention=.35 if GRADE == 2 else .18)
    for ob in b.col.objects:
        if ob.type == 'MESH':
            for index, material in enumerate(ob.data.materials):
                if material == FINISHES['ForgedIron']:
                    ob.data.materials[index] = OILED_IRON


def bar_mesh(b, name, boxes, material=iron):
    """Batch rectangular guard wires, retaining the holes at every LOD."""
    vertices, faces = [], []
    cube = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
            (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    for p, s in boxes:
        k = len(vertices)
        vertices.extend((p[0]+sx*s[0]/2, p[1]+sy*s[1]/2, p[2]+sz*s[2]/2)
                        for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1))
        faces.extend(tuple(k+i for i in face) for face in cube)
    if vertices:
        return surface(b, name, vertices, faces, material, False)


def grid_side(b, name, x0, x1, y0, y1, z):
    gap = lod_pick(b, .090, .18, .30)
    wire = lod_pick(b, .009, .012, .016)
    nx, ny = max(1, math.ceil((x1-x0)/gap)), max(1, math.ceil((y1-y0)/gap))
    # Bounded actuation slots, with a rigid frame, are reserved before wires.
    holes = []
    if name == 'Guard_G2_05_south':
        holes = [(1.60, 1.74, .54, .77)]
    if name == 'Guard_G2_04_south':
        holes = [(1.10, 1.39, .69, .93)]
    if name == 'Guard_G3_00_north':
        holes = [(-1.94, -1.76, .86, 1.08)]
    if name == 'Guard_G3_04_north':
        holes = [(2.01, 2.15, .88, 1.05)]
    def subtract(start, end, cuts):
        result = [(start, end)]
        for a0, a1 in cuts:
            result = [(l, h) for p0, p1 in result for l, h in
                      ((p0, min(p1, a0)), (max(p0, a1), p1)) if h-l > .001]
        return result
    bars = []
    for i in range(nx+1):
        xx = x0+(x1-x0)*i/nx
        for lo, hi in subtract(y0, y1, [(c,d) for a,b_,c,d in holes if a-wire < xx < b_+wire]):
            bars.append(((xx, (lo+hi)/2, z), (wire, hi-lo, wire)))
    for i in range(ny+1):
        yy = y0+(y1-y0)*i/ny
        for lo, hi in subtract(x0, x1, [(a,b_) for a,b_,c,d in holes if c-wire < yy < d+wire]):
            bars.append((((lo+hi)/2, yy, z), (hi-lo, wire, wire)))
    bar_mesh(b, name+'_mesh', bars)
    for a0, a1, c0, c1 in holes:
        for xx in (a0, a1):
            b.box(name+'_slot_jamb', (xx, (c0+c1)/2, z), (.020, c1-c0+.020, .028), iron, bevel=0)
        for yy in (c0, c1):
            b.box(name+'_slot_edge', ((a0+a1)/2, yy, z), (a1-a0, .020, .028), iron, bevel=0)
    for y in (y0, y1):
        # Match the west brake opening in the structural top rail as well as
        # the mesh; the fitted jambs above support both remaining rail ends.
        cuts = [(a, b_) for a, b_, c, d in holes if c-.013 < y < d+.013] if name == 'Guard_G3_00_north' else []
        for lo, hi in subtract(x0, x1, cuts):
            b.box(name+'_frame', ((lo+hi)/2, y, z), (hi-lo+(.025 if not cuts else 0), .026, .026), iron, bevel=0)
    for x in (x0, x1):
        b.box(name+'_jamb', (x, (y0+y1)/2, z), (.026, y1-y0, .026), iron, bevel=0)


def grid_end(b, name, x, radius, bottom, bore=.13, bearing_cutout=False):
    """Closed mesh end face with just the shaft aperture; no solid hidden cap."""
    gap = lod_pick(b, .090, .18, .30)
    wire = lod_pick(b, .009, .012, .016)
    bars = []
    rod_passage = GRADE == 3 and any(abs(x-centre) < .001 for centre in (-1.40, -.65, .65, 1.40))
    def exclude(intervals, lo, hi):
        return [(start, end) for a0, a1 in intervals for start, end in
                ((a0, min(a1, lo)), (max(a0, hi), a1)) if end-start > .001]
    nz = max(2, math.ceil(2*radius/gap))
    for j in range(nz+1):
        z = -radius + 2*radius*j/nz
        top = AXLE + math.sqrt(max(0, radius*radius-z*z))
        intervals = [(bottom, top)]
        if bearing_cutout and abs(z) < .31:
            intervals = [(1.31, top)]
        elif abs(z) < bore:
            d = math.sqrt(bore*bore-z*z)
            intervals = [(bottom, AXLE-d), (AXLE+d, top)]
        if rod_passage and abs(z+.66) < .05+wire/2:
            intervals = exclude(intervals, .73, .83)
        for y0, y1 in intervals:
            if y1 > y0:
                bars.append(((x, (y0+y1)/2, z), (wire, y1-y0, wire)))
    ny = max(2, math.ceil((AXLE+radius-bottom)/gap))
    for j in range(ny+1):
        y = bottom+(AXLE+radius-bottom)*j/ny
        reach = radius if y <= AXLE else math.sqrt(max(0, radius*radius-(y-AXLE)**2))
        intervals = [(-reach, reach)]
        if bearing_cutout and y < 1.31:
            intervals = [(-reach, -.31), (.31, reach)]
        elif abs(y-AXLE) < bore:
            d = math.sqrt(bore*bore-(y-AXLE)**2)
            intervals = [(-reach, -d), (d, reach)]
        if rod_passage and abs(y-.78) < .05+wire/2:
            intervals = exclude(intervals, -.71, -.61)
        for z0, z1 in intervals:
            if z1 > z0:
                bars.append(((x, y, (z0+z1)/2), (wire, wire, z1-z0)))
    bar_mesh(b, name+'_mesh', bars)
    if rod_passage:
        annulus(b, name+'_rod_passage', (x, .78, -.66), 'x', .05, .067, .025, iron)
    if bearing_cutout:
        b.box(name+'_bearing_cutout_top', (x, 1.31, 0), (.024, .024, .64), iron, bevel=0)
        for z in (-.31, .31):
            b.box(name+'_bearing_cutout_jamb', (x, (bottom+1.31)/2, z), (.024, 1.31-bottom, .024), iron, bevel=0)
    elif not (GRADE == 2 and b.lod == 'far'):
        annulus(b, name+'_shaft_aperture', (x, AXLE, 0), 'x', bore, bore+.02, .024, iron)


def roof_strip(b, name, x0, x1, r, t0, t1, material):
    steps = max(2, math.ceil(lod_pick(b, 24, 16, 10)*(t1-t0)/math.pi))
    vs = [(x, AXLE+radius*math.sin(t0+(t1-t0)*i/steps), radius*math.cos(t0+(t1-t0)*i/steps))
          for x in (x0, x1) for radius in (r-.018, r) for i in range(steps+1)]
    stride = steps+1
    fs = []
    for i in range(steps):
        fs += [(i, i+1, 2*stride+i+1, 2*stride+i),
               (stride+i, 3*stride+i, 3*stride+i+1, stride+i+1),
               (i, stride+i, stride+i+1, i+1),
               (2*stride+i, 2*stride+i+1, 3*stride+i+1, 3*stride+i)]
    fs += [(0, 2*stride, 3*stride, stride), (stride-1, 2*stride-1, 4*stride-1, 3*stride-1)]
    surface(b, name, vs, fs, material, True)


def guard_bay(b, name, x0, x1, radius, bottom=.50, painted=False, end_faces=(True, True), silver_crown=False):
    # A continuous sheet crown over real side mesh makes every axial span guarded.
    crown_start = .15 if GRADE == 3 else .34
    crown_end = 1-crown_start
    cuts = ((0, crown_start*math.pi, iron),
            (crown_start*math.pi, crown_end*math.pi, blue if painted else iron),
            (crown_end*math.pi, math.pi, iron))
    for i, (t0, t1, material) in enumerate(cuts):
        if silver_crown:
            material = stainless
        roof_strip(b, name+'_crown_%d'%i, x0, x1, radius, t0, t1, material)
    for side in (-1, 1):
        grid_side(b, name+('_north' if side < 0 else '_south'), x0, x1, bottom, AXLE, side*radius)
        for x in (x0+.035, x1-.035):
            b.box(name+'_seat', (x, bottom-.035, side*radius), (.09, .07, .10), iron)
    for end_index, x in enumerate((x0, x1)):
        segments = lod_pick(b, 12, 7, 4)
        points = [(x, AXLE+(radius+.012)*math.sin(i*math.pi/segments), (radius+.012)*math.cos(i*math.pi/segments)) for i in range(segments+1)]
        lean_tube(b, name+'_arch_frame', points, .017, 6, iron)
        if end_faces[end_index]:
            grid_end(b, name+'_end', x, radius, bottom, bearing_cutout=GRADE == 3 and abs(abs(x)-1.40)<.001)
    if b.lod == 'near':
        for x in (x0+.10, x1-.10):
            b.box(name+'_lift_handle', (x, AXLE+radius+.024, 0), (.11, .018, .035), iron, bevel=0)


def bearing_unit(b, index, x, shaft_radius, modern=False):
    pfx = 'Bearing_%02d_'%index
    base = .55 if modern else .50
    b.box(pfx+'grout', (x, base+.025, 0), (.52, .05, .64), concrete)
    b.box(pfx+'sole', (x, base+.075, 0), (.46, .05, .56), iron)
    b.box(pfx+'pedestal', (x, (base+.10+.84)/2, 0), (.25, .84-(base+.10), .39), iron)
    annulus(b, pfx+'Bore', (x, AXLE, 0), 'x', shaft_radius+.009, .23, .27, iron)
    for side in (-1, 1):
        if modern or b.lod != 'far':
            annulus(b, pfx+'labyrinth' if modern else pfx+'seal', (x+side*.145, AXLE, 0), 'x', shaft_radius+.006, .15, .025, iron)
        b.box(pfx+'cap_lug', (x, AXLE, side*.235), (.32, .085, .095), iron)
        if b.lod != 'far':
            b.cyl(pfx+'cap_bolt', (x, AXLE+.065, side*.235), .032, .06, iron, n=6)
            b.cyl(pfx+'hold_down', (x, base+.12, side*.22), .032, .07, iron, n=6)
            b.cyl(pfx+'alignment_screw', (x, base+.08, side*.34), .024, .14, iron, axis='z', n=6)
    if modern:
        # The modeled rolling race is open behind the independent labyrinth seal.
        annulus(b, pfx+'open_roller_race', (x, AXLE, 0), 'x', shaft_radius+.012, .115, .18, stainless)
    else:
        b.cyl('Accent_02_OilSight_%02d_case'%index, (x, .94, .285), .064, .035, brass, axis='z')
        if b.lod != 'far':
            b.cyl('Accent_02_OilSight_%02d_face'%index, (x, .94, .305), .046, .008, refractory, axis='z')
            b.box('Accent_02_OilSight_%02d_level'%index, (x, .925, .311), (.065, .013, .006), iron, bevel=0)


def dial(b, name, p, r=.07, facing='z', case=None):
    # Avoid a new soot material solely for the dial needle.
    x, y, z = p
    axis = facing[-1]
    sign = -1 if facing.startswith('-') else 1
    normal = AXES[axis]*sign
    b.cyl(name+'_case', p, r, .045, case or iron, axis=axis)
    face = Vector(p)+normal*.025
    b.cyl(name+'_face', tuple(face), r*.82, .006, refractory, axis=axis)
    u, v = circle_frame(axis)
    if b.lod != 'far':
        b.beam(name+'_needle', tuple(face+normal*.005), tuple(face+normal*.005+(u+v)*r*.35), .006, iron)


def pipe_support(b, name, x, y, z, foot_y, material=iron):
    b.box(name+'_foot', (x, foot_y+.018, z), (.12, .036, .14), material)
    b.box(name+'_stem', (x, (foot_y+y)/2, z), (.034, y-foot_y, .034), material, bevel=0)
    if GRADE != 2 or b.lod != 'far':
        annulus(b, name+'_clip', (x, y, z), 'x', .025, .038, .035, material, n=12)


def g2_foundation(b):
    # The pocket is a real volume of free space above Y=.35, not a dark decal.
    b.box('Foundation_pocket_floor', (0, .175, 0), (5.6, .35, 1.6), concrete)
    for side in (-1, 1):
        b.box('Foundation_end_bed', (side*1.75, .425, 0), (2.1, .15, 1.6), concrete)
        b.box('Foundation_pocket_edge', (0, .425, side*.60), (1.4, .15, .4), concrete)
        for x in (-2.5, -1., 1., 2.5):
            b.box('Brick_haunch', (x, .22, side*.835), (.55, .44, .13), brick)
    # Shallow, closed return gutter is outside the wheel relief.
    for z in (.72, .84):
        b.box('Oil_return_gutter_side', (0, .55, z), (5.50, .10, .025), iron, bevel=0)
    b.box('Oil_return_gutter_bottom', (0, .505, .78), (5.50, .025, .145), iron, bevel=0)


def g2_drivetrain(b):
    # Fitting bands are hollow. Extend the torque core to the actual solid
    # coupling discs, whose inner faces are .10m inboard of the docking edges.
    west, east = -2.90, 2.90
    def line():
        b.cyl('Torque_ShaftLine', ((west+east)/2, AXLE, 0), .055, east-west, iron, axis='x')
        for x in (-1.75, 1.75):
            for offset in (-.07, .07):
                annulus(b, 'Torque_pin_bush_flange', (x+offset, AXLE, 0), 'x', .055, .15, .075, iron)
            for p in circle_points((x, AXLE, 0), 'x', .105, 6):
                b.cyl('Torque_coupling_pin', p, .023, .23, iron, axis='x', n=8)
        annulus(b, 'Torque_damper', (.25, AXLE, 0), 'x', .055, .20, .16, iron)
        annulus(b, 'Torque_barring_wormwheel', (1.25, AXLE, 0), 'x', .055, .18, .095, iron)
        annulus(b, 'Torque_brake_drum', (1.62, AXLE, 0), 'x', .055, .19, .13, iron)
    moving(b, 'ShaftLine', (0, AXLE, 0), line)
    moving(b, 'Flywheel', (0, AXLE, 0), lambda: spoked_wheel(b, 'Hero_Flywheel', (0, AXLE, 0), 'x', .60, .075, .13, 6, .12, .065, iron))
    def rings():
        for i, x in enumerate((-2.5, -1., 1., 2.5)):
            annulus(b, 'OilRing_%02d'%i, (x, AXLE-.035, 0), 'x', .090, .107, .017, brass)
    moving(b, 'OilRings', (0, AXLE, 0), rings)
    for i, x in enumerate((-2.5, -1., 1., 2.5)):
        bearing_unit(b, i+1, x, .055)


def g2_guard(b):
    end = abs(port_back('shaft_east')[0])
    spans = [(-end, -2.10, .32, False), (-2.10, -1.40, .43, True),
             (-1.40, -.47, .34, False), (-.47, .47, .75, True),
             (.47, 1.40, .34, False), (1.40, 2.10, .43, True), (2.10, end, .32, False)]
    for i, (x0, x1, r, painted) in enumerate(spans):
        # One real transition panel at each seam, owned by the larger bay.
        # The previous version doubled coplanar mesh and aperture rings.
        ends = (i == 0 or r >= spans[i-1][2], i == len(spans)-1 or r > spans[i+1][2])
        guard_bay(b, 'Guard_G2_%02d'%i, x0, x1, r, .38 if i == 3 else .50, painted, ends)


def g2_lubrication(b):
    tx, tz = 2., -1.2
    b.box('Lube_station_pad', (tx, .055, tz), (.82, .11, .80), concrete)
    for dx in (-.28, .28):
        for dz in (-.28, .28):
            b.box('Reservoir_stand_leg', (tx+dx, 1.04, tz+dz), (.055, 1.86, .055), iron)
        b.beam('Reservoir_stand_brace', (tx+dx, .30, tz-.28), (tx+dx, 1.88, tz+.28), .038, iron)
    for dz in (-.28, .28):
        b.beam('Reservoir_stand_crossbrace', (tx-.28, .30, tz+dz), (tx+.28, 1.88, tz+dz), .038, iron)
    b.box('Reservoir_stand_shelf', (tx, 1.94, tz), (.66, .07, .66), iron)
    b.cyl('Lube_elevated_reservoir', (tx, 2.22, tz), .225, .50, iron)
    b.cyl('Lube_reservoir_lid', (tx, 2.49, tz), .24, .04, iron)
    b.cyl('Lube_reservoir_breather', (tx, 2.555, tz), .055, .09, iron)
    b.box('Lube_sump', (tx, .30, tz), (.50, .37, .48), iron)
    b.cyl('Lube_pump_motor', (tx-.10, .58, tz), .115, .32, iron, axis='x')
    b.box('Lube_gear_pump', (tx+.16, .58, tz), (.20, .20, .22), iron)
    if b.lod != 'far':
        for x in (tx-.22, tx-.15, tx-.08, tx-.01):
            annulus(b, 'Lube_motor_fin', (x, .58, tz), 'x', .108, .127, .018, iron)
    pipe(b, 'Lube_sump_suction', [(tx+.16, .45, tz), (tx+.16, .58, tz)], .028, copper)
    pipe(b, 'Lube_pumped_riser', [(tx+.26, .58, tz), (tx+.38, .58, tz), (tx+.38, 2.31, tz), (tx+.20, 2.31, tz)], .025, copper)
    # Low filling is a closed suction connection plus transfer pump, never an
    # open low funnel apparently gravity-feeding an elevated tank.
    b.cyl('Fill_transfer_pump', (tx, 1.12, tz-.39), .075, .26, iron)
    b.box('Fill_transfer_bracket', (tx, .97, tz-.31), (.23, .08, .25), iron)
    b.cyl('Fill_sealed_connection', (tx, 1.10, tz-.50), .045, .16, brass, axis='z')
    b.cyl('Fill_connection_cap', (tx, 1.10, tz-.59), .054, .035, brass, axis='z')
    b.beam('Fill_pump_handle', (tx, 1.24, tz-.39), (tx, 1.24, tz-.62), .035, iron)
    pipe(b, 'Fill_transfer_discharge', [(tx+.06, 1.15, tz-.39), (tx+.33, 1.15, tz-.39), (tx+.33, 2.30, tz-.39), (tx+.12, 2.30, tz-.19)], .021, copper)
    pipe(b, 'Lube_header_supply', [(tx-.15, 2.01, tz), (tx-.38, 2.01, tz), (tx-.38, .75, tz), (tx-.38, .75, -.58)], .025, copper)
    # Two orthogonal, separate supply/return manifolds with supported elbows.
    pipe(b, 'Lube_feed_manifold', [(-2.5, .75, -.58), (2.50, .75, -.58)], .025, copper)
    pipe(b, 'Lube_return_manifold', [(-2.5, .62, .79), (2.55, .56, .79), (2.65, .56, -.90), (2.15, .45, -1.2)], .031, copper)
    for i, x in enumerate((-2.5, -1., 1., 2.5)):
        pipe(b, 'Lube_feed_%02d'%i, [(x, .75, -.58), (x, 1.31, -.58), (x, 1.31, 0), (x, 1.25, 0)], .018, copper)
        pipe(b, 'Lube_drain_%02d'%i, [(x, .86, .12), (x, .80, .41), (x, .62-(x+2.5)*.012, .79)], .022, copper)
        pipe_support(b, 'Lube_feed_support_%02d'%i, x, .75, -.58, .50)
    b.box('Lube_junction_box', (tx-.24, 1.18, tz-.36), (.20, .28, .12), iron)
    pipe(b, 'Accent_01_LubricationCable', [(tx-.24, 1.05, tz-.43), (tx-.24, .73, tz-.43), (tx-.10, .73, tz), (tx-.10, .67, tz)], .026, cable_black)
    for y in (.80, .96):
        b.box('Cable_cleat', (tx-.24, y, tz-.43), (.065, .045, .065), iron)
    dial(b, 'Lube_low_level', (tx+.22, 1.30, tz-.40), .065, '-z', brass)
    pipe(b, 'Lube_level_service_line', [(tx+.22, 1.30, tz-.37), (tx+.22, 2.05, tz-.37), (tx+.22, 2.05, tz)], .014, copper)


def g2_barring(b):
    b.box('Barring_grounded_pedestal', (1.28, .38, .92), (.32, .76, .28), iron)
    b.cyl('Barring_hinge_pin', (1.28, .78, .92), .065, .28, iron, axis='y')
    def worm():
        b.box('Barring_locked_hinge_yoke', (1.28, .80, .92), (.14, .10, .20), iron)
        b.beam('Barring_slide_carriage', (1.25, .78, .92), (1.25, .78, .55), .075, iron)
        # Slide Z=-.55 to mesh beneath the wheel at X1.25/Y1.05. The worm
        # and crank are coaxial Z, perpendicular to the driven X shaft.
        b.cyl('Barring_disengaged_worm', (1.25, .815, .55), .065, .24, iron, axis='z')
        if b.lod != 'far':
            for z in (.45, .49, .53, .57, .61, .65):
                annulus(b, 'Barring_worm_thread', (1.25, .815, z), 'z', .055, .078, .018, iron, n=12)
        b.cyl('Barring_crank_shaft', (1.25, .815, .84), .0275, .58, iron, axis='z')
        b.beam('Barring_crank_arm', (1.25, .815, 1.03), (1.25, 1.10, 1.03), .035, iron)
        b.cyl('Barring_crank_grip', (1.25, 1.10, 1.10), .035, .15, iron, axis='z')
    moving(b, 'BarringGear', (1.28, .78, .92), worm)
    b.box('Barring_positive_latch', (1.30, .82, .97), (.09, .11, .12), iron)
    for x in (1.16, 1.34):
        b.box('Barring_fixed_slide_rail', (x, .735, .44), (.035, .04, 1.10), iron, bevel=0)
    for x in (1.10, 1.40):
        b.box('Barring_slide_guard_side', (x, .815, .55), (.020, .25, .42), iron, bevel=0)
    b.box('Barring_slide_guard_top', (1.25, .94, .55), (.32, .020, .42), iron, bevel=0)
    b.box('Brake_static_shoe', (1.62, .86, .13), (.16, .10, .12), iron)
    b.beam('Brake_foot_linkage', (1.62, .85, .15), (1.72, .28, .96), .035, iron)
    b.box('Brake_foot_pedal', (1.72, .26, 1.02), (.23, .055, .24), iron)
    b.box('Brake_pedal_pivot', (1.72, .16, .93), (.15, .28, .13), iron)
    # Rear rail leaves the entire south ground aisle clear.
    for x0, x1 in ((-1.80, -.50), (.50, .90)):
        for y in (.55, 1.10):
            b.box('North_plain_rail', ((x0+x1)/2, y, -1.68), (x1-x0, .04, .04), iron)
        for x in (x0, x1):
            b.box('North_plain_post', (x, .55, -1.68), (.05, 1.10, .05), iron)
    b.box('Accent_03_WarningBoard', (-1.10, 1.27, -1.68), (.30, .24, .025), safety_yellow)
    b.box('Warning_board_post', (-1.10, .62, -1.68), (.045, 1.24, .045), iron)


def transmission_g2(b):
    g2_foundation(b)
    g2_drivetrain(b)
    g2_guard(b)
    g2_lubrication(b)
    g2_barring(b)


def g3_foundation(b):
    for x in (-2.25, -.75, .75, 2.25):
        b.box('Foundation_concrete_pad', (x, .10, 0), (.65, .20, 1.28), concrete)
    b.box('Plinth_top_plate', (0, .52, 0), (5.20, .06, 1.20), iron)
    for z in (-.52, .52):
        b.box('Plinth_longitudinal_web', (0, .34, z), (5.20, .30, .07), iron)
        b.box('Plinth_lower_flange', (0, .20, z), (5.20, .05, .17), iron)
    for x in (-2.55, -1.40, 0., 1.40, 2.55):
        b.box('Plinth_crossmember', (x, .34, 0), (.075, .30, 1.10), iron)
    for z in (.57, .67):
        b.box('Condensate_gutter_side', (0, .60, z), (5.15, .10, .018), stainless, bevel=0)
    b.box('Condensate_gutter_bottom', (0, .555, .62), (5.15, .02, .12), stainless, bevel=0)


def g3_drivetrain(b):
    west, east = -2.90, 2.90
    def spindle():
        b.cyl('Torque_WestStub', ((west-1.15)/2, AXLE, 0), .08, -1.15-west, stainless, axis='x')
        b.cyl('Torque_EastStub', ((east+1.15)/2, AXLE, 0), .08, east-1.15, stainless, axis='x')
        b.cyl('Hero_Spindle_main', (0, AXLE, 0), .085, 1.60, stainless, axis='x')
        annulus(b, 'Hero_Spindle_telescoping_sleeve', (.25, AXLE, 0), 'x', .086, .12, .65, stainless)
        for theta in range(8):
            t = theta*math.tau/8
            b.box('Hero_Spindle_spline', (-.27, AXLE+.086*math.cos(t), .086*math.sin(t)), (.45, .022, .022), stainless, bevel=0)
        for x in (-.975, .975):
            b.cyl('Torque_GearCoupling', (x, AXLE, 0), .185, .35, stainless, axis='x')
            for dx in (-.145, .145):
                annulus(b, 'Torque_CouplingFlange', (x+dx, AXLE, 0), 'x', .08, .205, .045, stainless)
                bolt_circle(b, 'Coupling_cover_bolt', (x+dx, AXLE, 0), 'x', .165, 8, .021, .055, stainless)
            if b.lod == 'near':
                for p in circle_points((x, AXLE, 0), 'x', .186, 12):
                    b.cyl('Crowned_gear_sleeve_rib', p, .012, .22, stainless, axis='x', n=6)
        annulus(b, 'Torque_BrakeDisc', (-1.85, AXLE, 0), 'x', .08, .25, .045, stainless)
    moving(b, 'Spindle', (0, AXLE, 0), spindle)
    def resilient():
        for x in (1.73, 1.91):
            annulus(b, 'ResilientCoupling_flange', (x, AXLE, 0), 'x', .08, .23, .06, iron)
        for p in circle_points((1.82, AXLE, 0), 'x', .16, 6):
            b.cyl('ResilientCoupling_rubber_block', p, .055, .14, cable_black, axis='x')
    moving(b, 'ResilientCoupling', (1.82, AXLE, 0), resilient)
    def weights():
        annulus(b, 'Trip_rotor_hub', (2.08, AXLE, 0), 'x', .08, .115, .09, iron)
        for sign in (-1, 1):
            b.box('Trip_flyweight', (2.08, AXLE, sign*.12), (.07, .075, .06), iron)
            b.beam('Trip_weight_link', (2.08, AXLE, sign*.09), (2.08, AXLE, sign*.12), .025, iron)
    moving(b, 'OverspeedFlyweights', (2.08, AXLE, 0), weights)
    def caliper():
        for x in (-1.90, -1.80):
            b.box('BrakeCaliper_jaw', (x, AXLE, -.235), (.055, .18, .13), iron)
        b.box('BrakeCaliper_bridge', (-1.85, AXLE, -.32), (.18, .18, .075), iron)
    moving(b, 'BrakeCaliper', (-1.85, AXLE, -.31), caliper)
    for i, x in enumerate((-2.3, -1.4, 1.4, 2.3)):
        bearing_unit(b, i+1, x, .08, True)


def g3_guards(b):
    end = abs(port_back('shaft_east')[0])
    spans = [(-end, -1.40, .40, False), (-1.40, -.65, .75, True),
             (-.65, .65, .37, True), (.65, 1.40, .75, True), (1.40, end, .40, False)]
    for i, (x0, x1, radius, painted) in enumerate(spans):
        ends = (i == 0 or radius >= spans[i-1][2], i == len(spans)-1 or radius > spans[i+1][2])
        guard_bay(b, 'Guard_G3_%02d'%i, x0, x1, radius, .55, painted, ends, silver_crown=i == 2)
    # Four raised reinforcing bands make the satin centre legible at TL4.
    # They sit on the fixed guard, clear of the rotating spindle underneath.
    for index, x in enumerate((-.48, -.16, .16, .48)):
        annulus(b, 'Guard_G3_02_reinforcing_ring_%02d'%index,
                (x, AXLE, 0), 'x', .365, .415, .045, blue)


def g3_trip_brake(b):
    # A trip cam/fork, supported pull rod, two bellcranks and brake release form
    # one visible, mechanically connected chain. No stopping rating is implied.
    b.box('Trip_station_foot', (2.08, .60, -.51), (.25, .10, .18), iron)
    b.box('Trip_station_support', (2.08, .87, -.45), (.08, .48, .08), iron)
    b.box('Trip_latch_fork', (2.08, 1.05, -.28), (.09, .07, .10), iron)
    b.beam('Trip_pickup_lever', (2.08, 1.05, -.28), (2.08, .78, -.58), .035, iron)
    b.cyl('Trip_east_pivot', (2.08, .78, -.58), .047, .10, iron, axis='z')
    b.beam('Trip_east_bellcrank', (2.08, .78, -.58), (1.96, .78, -.66), .045, iron)
    b.beam('Trip_pull_rod', (1.96, .78, -.66), (-1.85, .78, -.66), .026, iron)
    for x in (-1.25, 0., 1.25):
        b.box('Trip_rod_support_foot', (x, .57, -.57), (.12, .04, .17), iron)
        b.box('Trip_rod_support', (x, .67, -.66), (.028, .20, .028), iron, bevel=0)
        annulus(b, 'Trip_rod_guide', (x, .78, -.66), 'x', .019, .036, .055, iron, n=12)
    b.cyl('Trip_west_pivot', (-1.85, .78, -.66), .047, .10, iron, axis='z')
    b.beam('Trip_west_bellcrank', (-1.85, .78, -.66), (-1.85, .95, -.54), .045, iron)
    b.beam('Brake_release_link', (-1.85, .95, -.54), (-1.85, 1.05, -.32), .035, iron)
    b.box('Brake_caliper_support', (-1.85, .80, -.335), (.18, .48, .10), iron)
    b.cyl('Brake_spring_canister', (-1.85, .91, -.47), .075, .26, iron, axis='y')
    # Both handles sit outside the guard, with rods through small round glands.
    b.beam('Brake_manual_release_stem', (-1.85, .95, -.54), (-1.85, 1.12, -.78), .028, iron)
    b.cyl('Brake_manual_release_handle', (-1.85, 1.12, -.80), .035, .17, iron, axis='x')
    pipe(b, 'Trip_reset_stem', [(2.08, 1.05, -.235), (2.08, .98, -.30), (2.08, .98, -.76), (2.08, 1.20, -.76)], .0125, iron)
    b.cyl('Trip_reset_knob', (2.08, 1.20, -.80), .045, .065, iron, axis='z')


def g3_service_unit(b):
    x, z = -1.90, -2.20
    b.box('Mist_unit_concrete_pad', (x, .05, z), (.90, .10, .80), concrete)
    b.box('Mist_unit_skid', (x, .135, z), (.82, .07, .71), iron)
    b.box('Mist_compressor_enclosure', (x-.13, .39, z), (.45, .44, .56), cabinet_grey)
    b.cyl('Mist_compressor_intake_filter', (x-.13, .65, z), .095, .10, iron)
    b.cyl('Mist_local_oil_reservoir', (x+.22, .59, z-.16), .13, .75, stainless)
    b.cyl('Mist_oil_fill_cap', (x+.22, .985, z-.16), .06, .04, iron)
    b.box('Mist_controls_backplate', (x+.26, 1.11, z), (.07, .44, .60), cabinet_grey)
    b.box('Mist_controls_support', (x+.18, .70, z+.20), (.055, 1.12, .055), iron)
    b.cyl('Mist_regulator', (x+.31, 1.10, z+.12), .073, .17, iron, axis='y')
    b.cyl('Mist_regulator_handle', (x+.40, 1.16, z+.12), .050, .12, iron, axis='x')
    dial(b, 'Mist_pressure_gauge', (x+.35, 1.29, z-.12), .075, 'x')
    b.box('Mist_metering_manifold', (x+.30, .90, z+.10), (.14, .10, .32), stainless)
    pipe(b, 'Mist_local_compressed_air', [(x+.08, .50, z+.20), (x+.32, .50, z+.20), (x+.32, 1.04, z+.12)], .025, stainless)
    pipe(b, 'Mist_local_oil_pickup', [(x+.22, .80, z-.16), (x+.22, .90, z-.16), (x+.30, .90, z+.03)], .018, stainless)
    pipe(b, 'Mist_regulator_to_manifold', [(x+.31, 1.02, z+.12), (x+.31, .94, z+.12)], .022, stainless)
    b.cyl('Mist_collection_vessel', (x+.22, .42, z+.22), .14, .48, stainless)
    b.cyl('Mist_collection_lid', (x+.22, .67, z+.22), .15, .035, iron)
    b.cyl('Mist_separator', (x-.22, .90, z+.20), .105, .38, stainless)
    b.cyl('Mist_clean_breather', (x-.22, 1.13, z+.20), .08, .08, iron)
    b.box('Mist_separator_bracket', (x-.22, .70, z+.10), (.25, .06, .25), iron)
    pipe(b, 'Mist_separator_drain', [(x-.22, .72, z+.20), (x-.22, .60, z+.20), (x+.08, .60, z+.22)], .019, stainless)
    # Below-aisle buried-in-skid service conduits are protected by a broad flush
    # cover, with vertical risers only at the machinery and supply unit edges.
    # Cover top Y=.035 leaves a shallow threshold, outside service-body volumes.
    b.box('Mist_service_trench_cover', (-1.90, .0175, -1.30), (.24, .035, 1.22), iron, bevel=0)
    pipe(b, 'Mist_feed_station_riser', [(x+.30, .90, z+.10), (-1.90, .90, z+.10), (-1.90, .90, -1.97), (-1.90, .025, -1.97), (-1.90, .025, -.72), (-1.90, .82, -.72)], .018, stainless)
    pipe(b, 'Mist_supply_manifold', [(-2.3, .82, -.72), (2.3, .82, -.72)], .021, stainless)
    # Gravity collection ends in a low pot. Its explicit scavenge pump lifts
    # condensate through the protected ground route into the service vessel.
    b.box('Mist_scavenge_pad', (-2.55, .05, .43), (.48, .10, .76), concrete)
    b.cyl('Mist_scavenge_pot', (-2.55, .29, .62), .14, .36, stainless)
    b.cyl('Mist_scavenge_pot_lid', (-2.55, .48, .62), .15, .025, iron)
    b.box('Mist_scavenge_pump', (-2.55, .32, .36), (.18, .16, .18), iron)
    b.cyl('Mist_scavenge_motor', (-2.55, .32, .17), .085, .22, iron, axis='z')
    pipe(b, 'Mist_collection_return', [(2.3, .65, .62), (-2.55, .57, .62), (-2.55, .44, .62)], .024, stainless)
    pipe(b, 'Mist_scavenge_suction', [(-2.55, .22, .62), (-2.55, .22, .36), (-2.55, .32, .36)], .024, stainless)
    pipe(b, 'Mist_scavenge_discharge', [(-2.63, .35, .36), (-2.72, .35, .36), (-2.72, .025, .36), (-2.72, .025, -1.98), (-1.68, .025, -1.98), (-1.68, .61, -1.98)], .024, stainless)
    b.box('Mist_drain_trench_cover', (-2.72, .0175, -1.0), (.16, .035, 2.75), iron, bevel=0)
    pipe(b, 'Mist_vent_header', [(-2.3, 1.36, -.48), (2.3, 1.36, -.48)], .016, stainless)
    pipe(b, 'Mist_separator_inlet', [(-2.3, 1.36, -.48), (-2.75, 1.36, -.48), (-2.75, 1.36, -2.40), (-2.12, 1.36, -2.40), (-2.12, .90, -2.40), (-2.12, .90, -2.00)], .016, stainless)
    for zz in (-.48, -1.45, -2.40):
        b.box('Mist_perimeter_vent_post', (-2.75, .66, zz), (.035, 1.32, .035), iron, bevel=0)
        b.box('Mist_perimeter_vent_foot', (-2.75, .025, zz), (.15, .05, .15), iron)
        b.box('Mist_perimeter_vent_clip', (-2.75, 1.36, zz), (.065, .05, .065), iron)
    for i, xx in enumerate((-2.3, -1.4, 1.4, 2.3)):
        pipe(b, 'Mist_bearing_feed_%02d'%i, [(xx, .82, -.72), (xx, 1.29, -.72), (xx, 1.29, -.08), (xx, 1.26, -.08)], .015, stainless)
        pipe(b, 'Mist_bearing_drain_%02d'%i, [(xx, .84, .08), (xx, .78, .40), (xx, .57+(xx+2.55)*.08/4.85, .62)], .020, stainless)
        pipe(b, 'Mist_bearing_vent_%02d'%i, [(xx, 1.26, .08), (xx, 1.36, .08), (xx, 1.36, -.48)], .013, stainless)
        pipe_support(b, 'Mist_manifold_support_%02d'%i, xx, .82, -.72, .55)
        b.box('Mist_vent_support_%02d'%i, (xx, 1.04, -.48), (.026, .64, .026), iron, bevel=0)
        b.box('Mist_vent_clip_%02d'%i, (xx, 1.36, -.48), (.065, .05, .055), iron)


def g3_walkway(b):
    # Fixed south service deck: .45m above ground, .9m unobstructed width.
    # Stair treads are .30m deep with three equal .15m rises.
    b.box('Walkway_deck', (0, .425, 1.30), (3.60, .05, .96), iron, bevel=0)
    for zz in (.86, 1.70):
        b.box('Walkway_longitudinal_beam', (0, .345, zz), (3.60, .11, .07), iron, bevel=0)
        for xx in (-1.70, 0, 1.70):
            b.box('Walkway_support_foot', (xx, .035, zz), (.20, .07, .18), iron)
            b.box('Walkway_support_leg', (xx, .19, zz), (.07, .31, .07), iron, bevel=0)
    for xx in (-1.70, 0, 1.70):
        b.box('Walkway_crossmember', (xx, .345, 1.28), (.07, .11, .84), iron, bevel=0)
    # The machine-side barrier and both end barriers close every exposed edge.
    for yy in (.50, 1.00, 1.55):
        b.box('Walkway_inner_rail', (0, yy, .80), (3.60, .10 if yy == .50 else .04, .035), iron, bevel=0)
    for xx in (-1.78, 0, 1.78):
        b.box('Walkway_inner_post', (xx, 1.0, .80), (.045, 1.10, .045), iron, bevel=0)
    for xx in (-1.78, 1.78):
        for yy in (.50, 1.0, 1.55):
            b.box('Walkway_end_rail', (xx, yy, 1.27), (.035, .10 if yy == .50 else .04, .94), safety_yellow if yy > 1.5 else iron, bevel=0)
    # Three solid, thin treads on sloping stringers; top tread joins deck flush.
    for index, (zz, top) in enumerate(((2.50, .15), (2.20, .30), (1.90, .45))):
        b.box('Walkway_stair_tread_%02d'%index, (0, top-.025, zz), (1.0, .05, .30), iron, bevel=0)
        b.box('Walkway_stair_nosing_%02d'%index, (0, top-.009, zz+.142), (1.0, .018, .016), stainless, bevel=0)
    for xx in (-.55, .55):
        sx = math.copysign(.46, xx)
        b.beam('Walkway_stair_stringer', (sx, .025, 2.61), (sx, .31, 1.78), .04, iron)
        for index, (zz, top) in enumerate(((2.50, .15), (2.20, .30), (1.90, .45))):
            base = .025 + (2.61-zz)*(.31-.025)/(2.61-1.78)
            underside = top-.05
            b.box('Walkway_stair_tread_seat_%02d'%index,
                  (sx, (base+underside)/2, zz), (.07, underside-base+.008, .10), iron, bevel=0)
        b.box('Walkway_stair_foot', (xx, .035, 2.61), (.18, .07, .20), iron)
        for yy, zz in ((.15, 2.61), (.45, 1.78)):
            bottom = .07 if zz > 2.5 else yy
            top = yy+1.10
            b.box('Walkway_stair_rail_post', (xx, (bottom+top)/2, zz), (.045, top-bottom, .045), iron, bevel=0)
        for rise in (.55, 1.10):
            b.beam('Walkway_stair_handrail', (xx, .15+rise, 2.61), (xx, .45+rise, 1.78), .04, safety_yellow if rise > 1 else iron)


def g3_rails_controls(b):
    # North remains a ground service route; south is a raised deck with stairs.
    for sign in (-1, 1):
        z = sign*1.74
        floor = .45 if sign == 1 else 0
        for x0, x1 in ((-1.78, -.55), (.55, 1.78)):
            for y in (.55, 1.10):
                b.box('Accent_01_SafetyRail', ((x0+x1)/2, floor+y, z), (x1-x0, .045, .045), safety_yellow if y > 1 else iron)
            b.box('Accent_01_ToeBoard', ((x0+x1)/2, floor+.05, z), (x1-x0, .10, .035), iron)
            for xx in (x0, x1):
                b.box('Accent_01_RailPost', (xx, floor+.55, z), (.05, 1.10, .05), iron)
                b.box('Rail_ground_foot', (xx, floor+.03, z), (.14, .06, .14), iron)
        if sign == -1:
            for y in (.55, 1.10):
                b.box('Accent_01_OpenGate', (.55, y, z+sign*.47), (.045, .045, .94), safety_yellow if y > 1 else iron)
            b.box('Accent_01_GateStile', (.55, .55, z+sign*.94), (.045, 1.10, .045), safety_yellow)
            b.cyl('Gate_hinge', (.55, .55, z), .042, .25, iron)
            b.box('Gate_parked_latch', (.55, 1.03, z+sign*.94), (.09, .07, .06), iron)
    g3_walkway(b)
    # Low tray and clamped cable remain within the machine footprint; below-
    # grade route to the instrument leaves the south aisle unobstructed.
    b.box('Controls_cable_tray', (0, .72, .73), (4.90, .06, .11), iron)
    pipe(b, 'Accent_02_ControlCable_trunk', [(-2.3, .77, .73), (2.45, .77, .73)], .025, cable_black)
    for i, x in enumerate((-2.3, -1.4, 1.4, 2.3)):
        pipe(b, 'Accent_02_ControlCable_sensor_%02d'%i, [(x, .77, .73), (x, 1.20, .73), (x, 1.20, .21)], .015, cable_black)
        b.box('Bearing_temperature_sensor', (x, 1.20, .20), (.065, .065, .06), stainless)
        b.box('Controls_cable_cleat', (x, .77, .73), (.065, .08, .065), iron)
    mx, mz = 2., 1.90
    b.box('Instrument_mast_concrete_foot', (mx, .045, mz), (.47, .09, .43), concrete)
    b.box('Instrument_mast_base', (mx, .10, mz), (.30, .04, .28), iron)
    b.box('Instrument_mast', (mx, 1.47, mz), (.075, 2.78, .075), iron)
    b.box('Accent_03_Instrument_cabinet', (mx, 1.37, mz+.075), (.48, .57, .23), cabinet_grey)
    b.box('Accent_03_Instrument_glazed_face', (mx, 1.40, mz+.196), (.39, .37, .012), glass, bevel=0)
    for dx in (-.105, .105):
        dial(b, 'Accent_03_Instrument_dial', (mx+dx, 1.42, mz+.205), .072, 'z')
    b.cyl('Instrument_acknowledge_button', (mx, 1.16, mz+.209), .028, .032, iron, axis='z')
    b.cyl('Instrument_service_latch', (mx+.20, 1.35, mz+.20), .020, .045, iron, axis='z')
    pipe(b, 'Accent_02_ControlCable_instrument', [(2.45, .77, .73), (2.65, .77, .73), (2.65, .026, .73), (2.65, .026, mz), (mx, .026, mz), (mx, 1.10, mz)], .022, cable_black)
    b.box('Instrument_cable_trench_cover', (2.65, .0175, 1.31), (.16, .035, 1.30), iron, bevel=0)
    b.cyl('Accent_04_StackLight_base', (mx, 2.87, mz), .105, .06, iron)
    for yy, material in ((2.935, beacon_green), (3.025, beacon_amber), (3.115, beacon_red)):
        b.cyl('Accent_04_StackLight_lens', (mx, yy, mz), .09, .075, material)
        b.cyl('Accent_04_StackLight_separator', (mx, yy+.041, mz), .098, .012, iron)
    b.cyl('Accent_04_StackLight_cap', (mx, 3.18, mz), .106, .04, iron)


def transmission_g3(b):
    g3_foundation(b)
    g3_drivetrain(b)
    g3_guards(b)
    g3_trip_brake(b)
    g3_service_unit(b)
    g3_rails_controls(b)


def build(b):
    (transmission_g2 if GRADE == 2 else transmission_g3)(b)
    finish(b)


export_candidate(build, port_markers())
