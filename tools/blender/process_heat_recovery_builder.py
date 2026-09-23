"""Process Heat Recovery G1 (TL2 metallurgy, 3x3): buried-header heat connector.

Authoritative brief: docs/asset-workflow/batches/modules-2/briefs/thermal_chemical.json (process_heat_recovery);
approved concept v4 and the build reviews in docs/asset-workflow/concepts/process_heat_recovery/. A brick mixing
plenum at the pad centre hands heat west, south and east through three brick heat channels in a strict T. Along the
north edge six round brick collars take the buried runs; each connected run rises as a weathered-iron tine and
turns in to a manifold only a bit larger than it, which ends in the outermost connected tines and joins the plenum
through a nozzle in its middle, the rake's handle. The bleeder stack stands in the south-east corner on an
underground flue. Every run is straight and turns square.

The inlet is configurable: every lid, tine, manifold run and hub variant is a switch part (switch_parts in the spec,
tools/asset_contract.py, scripts/module_switch_parts.gd), a separate node the game shows for the runs the player has
connected - any of the 64 combinations of six slots. Godot metres: X east, Y up, Z south (north is -Z). The two
moving groups are animated by the spec's contract (dampers open while heat is relayed, the bleeder cap vents).
"""
from pathlib import Path
import sys
project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(), 'candidate_kit', 'exec'))

RAFT_TOP = .30
H = 1.05                                    # heat port height

DRUM_R, DRUM_TOP, DOME_R, DOME_RISE = 1.20, 2.90, 1.22, .60
# Inlet rake (owner reviews of builds v7 and v9, 2026-09-23). Tines rise from collars at the very north edge and
# turn in toward a manifold only a bit larger than they are; the manifold ends in the outermost connected tines, so
# it has no dead end. Every tine, manifold run and the hub are switch parts (tools/asset_contract.py): the game
# shows the pieces for the runs the player has connected. At TL2 the pipework is weathered iron, not heat orange.
SLOT_X = (.65, 1.45, 2.25)                  # collar slots per side, innermost first (W1..W3, E1..E3)
CELL_B = (.31, 1.11, 1.91)                  # manifold cell boundaries: the hub is [-.31, .31]; cell i is [b(i-1), b(i)]
HDR_Z, HDR_Y, HDR_R = -1.85, 1.35, .28      # manifold axis 1.85 m north of centre at 1.35 m; 0.56 m against 0.40 m tines
NOZZLE_R = .26
BR_R, R_UP, R_IN, R_HUB = .20, .30, .22, .30   # tine radius; bend up-to-south, south-to-centre and the hub elbow
COLLAR_Z = -2.55                            # collars at the very edge (raft edge at -2.9)
COLLAR_IN, COLLAR_OUT, COLLAR_TOP = .22, .28, .60

CH_IN, CH_OUT, SPRING = .64, .81, 1.00      # legacy Heat Source channel section
CASE_D = .45                                # square outlet casing at the edge, as the burners'
DAMPER_D = 2.15                             # 0.4 m behind the outlet casing, clear of the plenum
DAMPER_SIDE = {'w': -1, 's': 1, 'e': 1}     # counterweight side: south of the W/E channels, west of the S one

STACK_X, STACK_Z = 2.0, 2.0
FLUE_COVER = (1.18, 2.0)

FRAMES = {'e': ((1, 0), (0, 1)), 's': ((0, 1), (-1, 0)), 'w': ((-1, 0), (0, -1))}


# ---------------------------------------------------------------- small helpers
def near(b): return b.lod == 'near'
def far(b): return b.lod == 'far'


def box(b, name, p, size, material=iron, bevel=.018):
    return b.box(name, p, size, material, bevel=bevel)


def P(dirn, d, l, y):
    """Point d metres out from the pad centre along a channel, l across it, at height y."""
    (ax, az), (lx, lz) = FRAMES[dirn]
    return (ax * d + lx * l, y, az * d + lz * l)


def dbox(b, name, dirn, d0, d1, l0, l1, y0, y1, material=None, bevel=0.0):
    p = P(dirn, d0, l0, y0); q = P(dirn, d1, l1, y1)
    return box(b, name, ((p[0] + q[0]) / 2, (y0 + y1) / 2, (p[2] + q[2]) / 2),
               (abs(q[0] - p[0]), abs(y1 - y0), abs(q[2] - p[2])), material or iron, bevel)


def obox(b, name, c, u, v, size, material=iron):
    """Box on local axes u, v (w = u x v); size along (u, v, w)."""
    c = Vector(c); u = Vector(u).normalized(); v = Vector(v).normalized(); w = u.cross(v).normalized()
    pts = [tuple(c + u * size[0] * (sx - .5) + v * size[1] * (sy - .5) + w * size[2] * (sz - .5))
           for sx in (0, 1) for sy in (0, 1) for sz in (0, 1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return surface(b, name, pts, faces, material)


def banded(b, name, center, axis, r, width=.08, rivets=16, m=None):
    """Riveted iron band (the kit's band) with light box rivet heads: the kit's icosphere rivets cost 80
    triangles each, and this model carries some three hundred of them."""
    riveted_band(b, name, center, axis, r, width, 0, m or iron)
    if near(b):
        c = Vector(center); a_ = AXES[axis]
        for p in circle_points(center, axis, r + .02, rivets):
            radial = (Vector(p) - c); radial -= a_ * radial.dot(a_); radial.normalize()
            obox(b, name + '_rivet', p, a_, radial, (.03, .025, .03), m or iron)



def dome_ring(b, name, center, radius, rise, t0, t1, material, rows=None, lift=.012):
    """Band of a shallow crown between elevation parameters t0 and t1 (radians)."""
    x, y, z = center
    segments = lod_pick(b, 32, 20, 12); rows = rows or lod_pick(b, 3, 2, 1)
    points = []
    for j in range(rows + 1):
        t = t0 + (t1 - t0) * j / rows
        rr = radius * math.cos(t); yy = y + rise * math.sin(t) + lift
        points.extend((x + rr * math.cos(i * math.tau / segments), yy, z + rr * math.sin(i * math.tau / segments))
                      for i in range(segments))
    faces = [(j * segments + i, j * segments + (i + 1) % segments, (j + 1) * segments + (i + 1) % segments,
              (j + 1) * segments + i) for j in range(rows) for i in range(segments)]
    return surface(b, name, points, faces, material, True)


# ---------------------------------------------------------------- foundation
def raft(b):
    box(b, 'Foundation_raft', (0, RAFT_TOP / 2, 0), (5.8, RAFT_TOP, 5.8), concrete, .03)
    # One flush cover marks the underground stack flue where it runs clear of the south channel.
    x, z = FLUE_COVER
    box(b, 'Flue_cover', (x, RAFT_TOP + .008, z), (.60, .016, .60), iron, .004)
    if near(b):
        for dx in (-.24, .24):
            for dz in (-.24, .24):
                b.cyl('Flue_cover_bolt', (x + dx, RAFT_TOP + .02, z + dz), .022, .02, iron, n=6)
        b.box('Flue_cover_lifting_slot', (x, RAFT_TOP + .017, z), (.16, .004, .04), dark, bevel=0)


# ---------------------------------------------------------------- hero: brick mixing plenum
def plenum(b):
    n = lod_pick(b, 32, 20, 12)
    b.cyl('Hero_Plenum_plinth', (0, .375, 0), DRUM_R + .10, .15, brick, n=n)
    b.cyl('Hero_Plenum_drum', (0, (.45 + 2.78) / 2, 0), DRUM_R, 2.78 - .45, brick, n=n)
    b.cyl('Hero_Plenum_corbel', (0, 2.84, 0), DRUM_R + .06, .12, refractory, n=n)
    # A riveted sheet-iron cap over the brick crown; only its upper panel carries the metallurgy paint.
    # Split, not layered: an iron brim and the painted crown share one row structure, so no facet shows through.
    dome_ring(b, 'Hero_Plenum_cap', (0, DRUM_TOP, 0), DOME_R, DOME_RISE, 0.0, .30, iron, rows=lod_pick(b, 2, 1, 1), lift=0)
    dome_ring(b, 'Hero_Plenum_cap_panel', (0, DRUM_TOP, 0), DOME_R, DOME_RISE, .30, math.pi / 2 - .02, blue,
              rows=lod_pick(b, 6, 4, 2), lift=0)
    # The painted sheet band under the cap, over the top brick courses.
    b.cyl('Hero_Plenum_paint_band', (0, 2.60, 0), DRUM_R + .015, .32, blue, n=n)
    annulus(b, 'Hero_Plenum_cap_curb', (0, DRUM_TOP + .03, 0), 'y', DOME_R - .02, DOME_R + .06, .10, iron, n=n)
    b.cyl('Hero_Plenum_crown_boss', (0, DRUM_TOP + DOME_RISE + .05, 0), .18, .14, iron, n=lod_pick(b, 16, 10, 6))
    # Thermocouple pocket in the crown, read against the header's on the pyrometer board.
    crown_y = DRUM_TOP + DOME_RISE * math.sin(math.acos(.32 / DOME_R))
    b.cyl('Accent_01_Crown_pocket', (-.32, crown_y + .05, .0), .045, .14, brass, n=8)
    for y in (1.92, 2.30):
        banded(b, 'Hero_Plenum_hoop', (0, y, 0), 'y', DRUM_R + .012, .09, 16)
    if near(b):
        for i in range(8):
            t = i * math.tau / 8
            r = DOME_R * math.cos(.55) + .01
            box(b, 'Plenum_cap_seam_rivet', (r * math.cos(t), DRUM_TOP + DOME_RISE * math.sin(.55) + .02, r * math.sin(t)),
                (.03, .03, .03), iron, .004)
    # Two bolted clean-out doors low on the north flank, either side of the nozzle, square to the drum.
    for x in (-.62, .62):
        z = -math.sqrt(DRUM_R ** 2 - x ** 2)
        normal = Vector((x, 0, z)).normalized(); tangent = Vector((-normal.z, 0, normal.x))
        c = Vector((x, .62, z)) + normal * .03
        obox(b, 'Cleanout_door', tuple(c), tangent, (0, 1, 0), (.50, .50, .06), iron)
        obox(b, 'Cleanout_door_frame', tuple(c - normal * .015), tangent, (0, 1, 0), (.60, .60, .04), refractory)
        if near(b):
            for s in (-1, 1):
                obox(b, 'Cleanout_door_dog', tuple(c + normal * .04 + tangent * s * .18), tangent, (0, 1, 0),
                     (.06, .14, .04), iron)
    # Cast nozzle thimble on the north flank, its back buried in the brick, where the header's handle lands.
    box(b, 'Plenum_nozzle_thimble', (0, HDR_Y, -1.15), (1.10, 1.10, .26), iron, .02)
    if near(b):
        for x in (-.46, .46):
            for y in (HDR_Y - .46, HDR_Y + .46):
                b.cyl('Nozzle_thimble_bolt', (x, y, -1.29), .026, .03, iron, axis='z', n=6)


# ---------------------------------------------------------------- inlet: header, rake of branches, collars
def revolve_x(b, name, profile, y, z, material):
    """Surface of revolution about a line parallel to x: profile is [(x, r), ...] (reducers, cast collars)."""
    n = lod_pick(b, 16, 10, 6)
    pts = [(x, y + r * math.cos(i * math.tau / n), z + r * math.sin(i * math.tau / n)) for x, r in profile for i in range(n)]
    faces = [tuple(range(n - 1, -1, -1)), tuple((len(profile) - 1) * n + i for i in range(n))]
    faces += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
              for j in range(len(profile) - 1) for i in range(n)]
    return surface(b, name, pts, faces, material, True)


def arc(center, start, end, radius, steps):
    """Points on a true circular arc from direction start to direction end (unit vectors) about center."""
    c = Vector(center); u = Vector(start); v = Vector(end)
    return [tuple(c + (u * math.cos(k / steps * math.pi / 2) + v * math.sin(k / steps * math.pi / 2)) * radius)
            for k in range(steps + 1)]


def tine_path(b, x, end):
    """A tine's centreline: up out of its collar, one bend toward the manifold, and for the outermost connected
    tine a second bend toward the centre that makes it the manifold's end. Arcs are exact, not filleted."""
    s = 1 if x > 0 else -1; steps = lod_pick(b, 6, 3, 2)
    pts = [(x, COLLAR_TOP - .15, COLLAR_Z)]
    pts += arc((x, HDR_Y - R_UP, COLLAR_Z + R_UP), (0, 0, -1), (0, 1, 0), R_UP, steps)
    if not end:
        return pts + [(x, HDR_Y, HDR_Z)]
    pts += arc((x - s * R_IN, HDR_Y, HDR_Z - R_IN), (s, 0, 0), (0, 0, 1), R_IN, steps)
    return pts + [(x - s * .27, HDR_Y, HDR_Z)]


def weathered(b, name, points, r):
    return lean_tube(b, name, points, r, lod_pick(b, 16, 10, 6), iron)


def nozzle(b):
    """The rake's handle, always present: cast thimble on the drum, short nozzle, ribbed expansion collar and a
    flange; the hub piece beyond it is a switch part."""
    box(b, 'Plenum_nozzle_thimble', (0, HDR_Y, -1.19), (.80, .80, .20), iron, .02)
    if near(b):
        for x in (-.32, .32):
            for y in (HDR_Y - .32, HDR_Y + .32):
                b.cyl('Nozzle_thimble_bolt', (x, y, -1.30), .024, .03, iron, axis='z', n=6)
    b.cyl('Nozzle_pipe', (0, HDR_Y, -1.325), NOZZLE_R, .07, iron, axis='z', n=lod_pick(b, 20, 12, 8))
    for k in range(lod_pick(b, 3, 2, 0)):
        annulus(b, 'Nozzle_expansion_rib', (0, HDR_Y, -1.375 - k * .04), 'z', .22, .31, .025, iron, n=lod_pick(b, 18, 12, 8))
    b.cyl('Nozzle_bellows_core', (0, HDR_Y, -1.41), .27, .12, iron, axis='z', n=lod_pick(b, 18, 12, 8))
    flange(b, 'Nozzle_flange', (0, HDR_Y, -1.485), 'z', .33, .04, 8, iron)
    # Thermocouple pocket on the nozzle crown (read on the pyrometer board).
    b.cyl('Accent_01_Header_pocket', (0, HDR_Y + NOZZLE_R + .05, -1.33), .04, .12, brass, n=8)


def hub(b):
    """Where the handle meets the bar: a tee when both sides are connected, an elbow toward the only connected
    side, and a blind flange on the nozzle when nothing is connected yet."""
    n = lod_pick(b, 24, 16, 10); b0 = CELL_B[0]

    def tee():
        b.cyl('Hub_manifold', (0, HDR_Y, HDR_Z), HDR_R, 2 * b0, iron, axis='x', n=n)
        b.cyl('Hub_stub', (0, HDR_Y, -1.64), NOZZLE_R, .27, iron, axis='z', n=lod_pick(b, 20, 12, 8))
        for x in (-b0, b0):
            flange(b, 'Hub_end_flange', (x, HDR_Y, HDR_Z), 'x', HDR_R + .05, .04, 8, iron)
    switch(b, 'Switch_Hub_T', tee)
    for side, s in (('E', 1), ('W', -1)):
        def elbow(s=s):
            steps = lod_pick(b, 6, 4, 2)
            pts = [(0, HDR_Y, -1.505)] + arc((s * R_HUB, HDR_Y, HDR_Z + R_HUB), (-s, 0, 0), (0, 0, -1), R_HUB, steps) + [(s * b0, HDR_Y, HDR_Z)]
            weathered(b, 'Hub_elbow', pts, NOZZLE_R)
            flange(b, 'Hub_end_flange', (s * b0, HDR_Y, HDR_Z), 'x', HDR_R + .05, .04, 8, iron)
        switch(b, 'Switch_Hub_' + side, elbow)

    def blank():
        flange(b, 'Hub_blind_flange', (0, HDR_Y, -1.53), 'z', .33, .05, 8, iron)
        b.cyl('Hub_blind_boss', (0, HDR_Y, -1.57), .12, .04, iron, axis='z', n=lod_pick(b, 12, 8, 6))
    switch(b, 'Switch_Hub_0', blank)


def rake(b):
    """Six collar slots along the north edge. For each: a lid while unused; a tee tine when a slot further out on
    its side is connected; an end tine (two bends and a reducer) when it is the outermost connected slot; and the
    manifold run across its cell whenever the manifold passes it, with its own saddle on a cast-iron pipe stool."""
    for i, v in enumerate(SLOT_X):
        for side, s in (('W', -1), ('E', 1)):
            x = s * v; slot = '%s%d' % (side, i + 1)
            annulus(b, 'Ground_collar', (x, (RAFT_TOP + COLLAR_TOP) / 2, COLLAR_Z), 'y', COLLAR_IN, COLLAR_OUT,
                    COLLAR_TOP - RAFT_TOP, brick, n=lod_pick(b, 14, 10, 8))
            b.cyl('Ground_collar_throat', (x, COLLAR_TOP - .12, COLLAR_Z), COLLAR_IN, .02, dark, n=lod_pick(b, 14, 10, 6))

            def lid(x=x):
                b.cyl('Ground_collar_lid', (x, COLLAR_TOP + .03, COLLAR_Z), COLLAR_OUT, .03, iron, n=lod_pick(b, 14, 10, 6))
                if near(b):
                    annulus(b, 'Collar_lid_ring', (x, COLLAR_TOP + .07, COLLAR_Z), 'z', .03, .045, .015, iron, n=8)
            switch(b, 'Switch_Lid_' + slot, lid)

            def sleeve(x=x):
                annulus(b, 'Tine_sleeve_collar', (x, COLLAR_TOP + .05, COLLAR_Z), 'y', BR_R, BR_R + .04, .10, iron,
                        n=lod_pick(b, 14, 10, 6))

            def end(x=x, s=s, i=i):
                sleeve()
                weathered(b, 'Tine', tine_path(b, x, True), BR_R)
                flange(b, 'Tine_flange', (x - s * .245, HDR_Y, HDR_Z), 'x', .27, .035, 6, iron)
                # Concentric reducer: the manifold ends here, in the tine, not in a cap.
                inner = s * CELL_B[i]            # the inner boundary of this slot's cell: x - 0.34
                x0 = x - s * .265
                revolve_x(b, 'Tine_reducer', [(x0, BR_R), (x0 - s * .02, BR_R), (inner, HDR_R)], HDR_Y, HDR_Z, iron)
            switch(b, 'Switch_End_' + slot, end)
            if i == len(SLOT_X) - 1:
                continue

            def tee(x=x):
                sleeve()
                weathered(b, 'Tine', tine_path(b, x, False), BR_R)
                flange(b, 'Tine_flange', (x, HDR_Y, HDR_Z - HDR_R - .045), 'z', .27, .035, 6, iron)
            switch(b, 'Switch_Tee_' + slot, tee)

            def run(s=s, i=i):
                lo, hi = CELL_B[i], CELL_B[i + 1]
                b.cyl('Manifold_run', (s * (lo + hi) / 2, HDR_Y, HDR_Z), HDR_R, hi - lo, iron, axis='x', n=lod_pick(b, 24, 16, 10))
                flange(b, 'Manifold_joint', (s * hi, HDR_Y, HDR_Z), 'x', HDR_R + .05, .04, 8, iron)
                px = s * (hi - .20)
                # Cast-iron pipe stool: one iron surface per run keeps every connection state inside the surface budget.
                box(b, 'Manifold_stool_foot', (px, RAFT_TOP + .03, HDR_Z), (.44, .06, .62), iron, .008)
                box(b, 'Manifold_stool_web', (px, .66, HDR_Z), (.10, .66, .42), iron, .008)
                box(b, 'Manifold_stool_flange', (px, .66, HDR_Z), (.26, .60, .06), iron, .006)
                box(b, 'Manifold_saddle_base', (px, 1.02, HDR_Z), (.30, .04, .60), iron, .006)
                for k in (-1, 1):
                    box(b, 'Manifold_saddle_cheek', (px + k * .12, 1.075, HDR_Z), (.03, .09, .56), iron, .004)
                    b.cyl('Manifold_saddle_roller', (px, 1.079, HDR_Z + k * .189), .05, .21, iron, axis='x', n=lod_pick(b, 10, 8, 6))
            switch(b, 'Switch_Run_' + slot, run)


# ---------------------------------------------------------------- outlets: brick heat channels in a T
def channel(b, dirn):
    """Brick barrel-vaulted heat channel from the plenum to the outlet casing: two side walls on the raft
    and a semicircular fireclay-lined vault (the legacy Heat Source section). No metal on the channel.
    Buff firebrick was tried for legibility (preview v6): it renders grey in the game and gained 0.02."""
    d0, d1 = .80, 3.0 - CASE_D
    for s in (-1, 1):
        dbox(b, 'Heat_channel_wall_' + dirn, dirn, d0, d1, s * CH_IN, s * CH_OUT, RAFT_TOP, SPRING, brick)
    n = lod_pick(b, 14, 9, 6); verts = []
    for d in (d0, d1):
        for r in (CH_IN, CH_OUT):
            for i in range(n + 1):
                t = i * math.pi / n; verts.append(P(dirn, d, r * math.cos(t), SPRING + r * math.sin(t)))
    k = n + 1; faces = []
    for i in range(n):
        faces += [(i, i + 1, 2 * k + i + 1, 2 * k + i), (k + i, 3 * k + i, 3 * k + i + 1, k + i + 1),
                  (i, k + i, k + i + 1, i + 1), (2 * k + i, 2 * k + i + 1, 3 * k + i + 1, 3 * k + i)]
    faces += [(0, 2 * k, 3 * k, k), (n, k + n, 3 * k + n, 2 * k + n)]
    surface(b, 'Heat_channel_vault_' + dirn, verts, faces, brick)
    if not far(b):
        # A refractory string course marks the springing line along both flanks.
        for s in (-1, 1):
            dbox(b, 'Heat_channel_springer_' + dirn, dirn, d0 + .3, d1, s * (CH_OUT - .01), s * (CH_OUT + .03),
                 SPRING - .06, SPRING, refractory)


def outlet_casing(b, dirn, port_id):
    """Square firebrick-lined heat outlet at the edge, the burners' outlet language: brick casing, cast-iron
    face frame, glowing throat. The kit adds the heat band and chevrons (own body)."""
    port_fitting(b, port_id, own_body=True)
    half, lin, brk, fr = .55, .65, .85, .93
    d0, df, de = 3.0 - CASE_D, 2.93, 2.998
    lo = RAFT_TOP
    for s in (-1, 1):
        dbox(b, 'Heat_outlet_brick', dirn, d0, df, -brk, brk, H + s * lin, H + s * brk if s > 0 else lo, brick, .01)
        dbox(b, 'Heat_outlet_brick', dirn, d0, df, s * lin, s * brk, max(lo, H - lin), H + lin, brick, .01)
        dbox(b, 'Heat_outlet_lining', dirn, d0, de, -lin, lin, H + s * half, H + s * lin, refractory)
        dbox(b, 'Heat_outlet_lining', dirn, d0, de, s * half, s * lin, H - half, H + half, refractory)
        dbox(b, 'Heat_outlet_frame', dirn, df, de, -fr, fr, H + s * lin, H + s * fr if s > 0 else lo, iron)
        dbox(b, 'Heat_outlet_frame', dirn, df, de, s * lin, s * fr, max(lo, H - lin), H + lin, iron)
    dbox(b, 'Heat_outlet_glow', dirn, 2.76, 2.80, -half, half, H - half, H + half, ember)
    if near(b):
        mid = (lin + fr) / 2
        for k in range(3):
            u = -fr + .14 + (2 * fr - .28) * k / 2
            for l, y in ((u, H + mid), (mid, H + u * .8), (-mid, H + u * .8)):
                if y > lo + .03:
                    b.cyl('Heat_frame_bolt', P(dirn, df - .015, l, y), .024, .03, iron,
                          axis='x' if dirn in ('e', 'w') else 'z', n=6)
    if not far(b):
        # Cast-iron tie strap round the brick casing.
        dbox(b, 'Outlet_tie_band', dirn, 2.62, 2.70, -(brk + .03), brk + .03, H + brk, H + brk + .03, iron)
        for s in (-1, 1):
            dbox(b, 'Outlet_tie_band', dirn, 2.62, 2.70, s * brk, s * (brk + .03), lo, H + brk, iron)


def damper(b, dirn):
    """Sliding cast-iron damper through a slot in the channel crown, hung from a chain over a small gallows,
    balanced by a counterweight and worked by a hand winch at the channel's side."""
    d = DAMPER_D; side = DAMPER_SIDE[dirn]; top = 3.30   # an open plate rises 1.26 m: head to 3.21, lifting eye to 3.29
    guide_y0 = SPRING + math.sqrt(CH_OUT ** 2 - .72 ** 2) - .04
    for s in (-1, 1):
        dbox(b, 'Damper_guide', dirn, d - .06, d + .06, s * .68, s * .76, guide_y0, top, iron, .006)
    dbox(b, 'Damper_slot_frame', dirn, d - .10, d + .10, -.70, .70, SPRING + CH_OUT - .02, SPRING + CH_OUT + .04, iron, .006)
    dbox(b, 'Damper_crosshead', dirn, d - .07, d + .07, -.82 if side > 0 else -1.05, 1.05 if side > 0 else .82,
         top, top + .10, iron, .008)
    axis = 'x' if dirn in ('e', 'w') else 'z'
    for l in (0.0, side * .95):
        b.cyl('Damper_pulley', P(dirn, d, l, top + .19), .08, .07, iron, axis=axis, n=lod_pick(b, 12, 8, 6))
    if not far(b):
        b.beam('Damper_chain', P(dirn, d, 0, SPRING + CH_OUT + .16), P(dirn, d, 0, top + .19), .022, iron)
        b.beam('Damper_chain', P(dirn, d, 0, top + .27), P(dirn, d, side * .95, top + .27), .022, iron)
        b.beam('Damper_chain', P(dirn, d, side * .95, top + .19), P(dirn, d, side * .95, 2.30), .022, iron)
        b.beam('Damper_winch_chain', P(dirn, d, side * .95, 1.88), P(dirn, d, side * 1.02, 1.30), .018, iron)
    # Hand winch on its own post beside the channel, reachable from the ground, with the brass index plate.
    post = P(dirn, d, side * 1.06, 0)
    b.box('Damper_winch_post', (post[0], (RAFT_TOP + 1.30) / 2, post[2]), (.10, 1.30 - RAFT_TOP, .10), iron, bevel=.006)
    b.box('Damper_winch_foot', (post[0], RAFT_TOP + .02, post[2]), (.24, .04, .24), iron, bevel=.004)
    b.cyl('Damper_winch_drum', P(dirn, d, side * 1.06, 1.24), .06, .18, iron, axis=axis, n=lod_pick(b, 12, 8, 6))
    if near(b):
        b.cyl('Damper_winch_wheel', P(dirn, d + .12, side * 1.06, 1.24), .13, .03, iron, axis=axis, n=10)
    dbox(b, 'Accent_02_Damper_index', dirn, d - .14, d - .12, side * 1.00, side * 1.12, 1.02, 1.14, brass)

    def moving_parts():
        dbox(b, 'Damper_plate', dirn, d - .03, d + .03, -.675, .675, RAFT_TOP + .08, SPRING + CH_OUT - .02, iron, .006)
        dbox(b, 'Damper_plate_head', dirn, d - .05, d + .05, -.70, .70, SPRING + CH_OUT + .04, SPRING + CH_OUT + .14, iron, .008)
        b.cyl('Damper_lifting_eye', P(dirn, d, 0, SPRING + CH_OUT + .17), .045, .03, iron, axis=axis, n=8)
        b.cyl('Damper_counterweight', P(dirn, d, side * .95, 2.08), .10, .36, iron, n=lod_pick(b, 12, 8, 6))
    return moving_parts


# ---------------------------------------------------------------- bleeder stack and pyrometer board
def stack(b):
    x, z = STACK_X, STACK_Z
    box(b, 'Stack_plinth', (x, .60, z), (1.10, .60, 1.10), brick, .012)
    box(b, 'Stack_plinth_coping', (x, .94, z), (1.18, .08, 1.18), refractory, .012)
    pts = [(x + sx * s / 2, y, z + sz * s / 2) for y, s in ((.98, .90), (6.85, .82))
           for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    surface(b, 'Stack_shaft', pts, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], brick)
    # Soot where the vented gas leaves, not over the whole stack.
    s0, s1 = .90 - .08 * (6.30 - .98) / 5.87, .82
    pts = [(x + sx * s / 2, y, z + sz * s / 2) for y, s in ((6.30, s0 + .012), (6.85, s1 + .012))
           for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    surface(b, 'Stack_soot', pts, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], dark)
    box(b, 'Stack_oversailing', (x, 6.93, z), (1.00, .16, 1.00), refractory, .01)
    box(b, 'Stack_mouth', (x, 7.012, z), (.56, .004, .56), dark, 0)
    for y in (2.0, 3.2, 4.4, 5.6):
        s = .90 - .08 * (y - .98) / 5.87 + .03
        for sx, sz, w, dd in ((0, -1, s, .03), (0, 1, s, .03), (-1, 0, .03, s), (1, 0, .03, s)):
            box(b, 'Stack_band', (x + sx * s / 2, y, z + sz * s / 2), (w, .07, dd), iron, .004)
    # Cast clean-out door at the foot, facing south.
    box(b, 'Stack_cleanout_door', (x, .62, z + .565), (.42, .46, .04), iron, .008)
    if near(b):
        for dx in (-.16, .16):
            b.cyl('Stack_door_dog', (x + dx, .62, z + .59), .025, .03, iron, axis='z', n=6)
    # Hinge brackets for the cap on the north lip.
    for dx in (-.30, .30):
        box(b, 'Stack_cap_hinge_bracket', (x + dx, 7.06, z - .47), (.06, .12, .10), iron, .006)

    def cap():
        pts = [(x + sx * s / 2, y, z + sz * s / 2) for y, s in ((7.05, .74), (7.28, .30))
               for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        surface(b, 'Stack_cap_hood', pts, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], iron)
        b.cyl('Stack_cap_hinge_pin', (x, 7.08, z - .47), .025, .66, iron, axis='x', n=6)
        b.beam('Stack_cap_arm', (x, 7.10, z - .44), (x, 7.24, z - .92), .045, iron)
        b.cyl('Stack_cap_counterweight', (x, 7.24, z - .96), .09, .16, iron, axis='x', n=lod_pick(b, 12, 8, 6))
    moving(b, 'BleederCap', (x, 7.08, z - .47), cap)


def pyrometer(b):
    x, z = -2.0, 1.95
    b.cyl('Pyrometer_post_foot', (x, RAFT_TOP + .03, z), .12, .06, iron, n=lod_pick(b, 12, 8, 6))
    b.cyl('Pyrometer_post', (x, (RAFT_TOP + 1.12) / 2, z), .045, 1.12 - RAFT_TOP, iron, n=lod_pick(b, 10, 8, 6))
    box(b, 'Pyrometer_board', (x, 1.35, z), (.70, .50, .05), iron, .012)
    for dx in (-.17, .17):
        gauge(b, 'Accent_01_Pyrometer_dial', (x + dx, 1.38, z + .06), 'z', .12, .05, brass)
    if near(b):
        box(b, 'Pyrometer_board_rail', (x, 1.63, z), (.74, .04, .07), iron, .004)
        # Impulse leads clipped along square runs to the plenum flank, clear of the channels and dampers.
        small(b, 'Pyrometer_lead', [(x - .05, 1.62, z - .02), (x - .05, 2.05, z - .02), (-.90, 2.05, z - .02),
                                    (-.90, 2.05, .82)], .012, iron)
        small(b, 'Pyrometer_lead', [(x + .05, 1.62, z - .02), (x + .05, 2.12, z - .02), (-.86, 2.12, z - .02),
                                    (-.86, 2.12, .84)], .012, iron)


def small(b, name, points, r=.018, m=None):
    return lean_tube(b, name, rounded_path(points, max(r * 3, .05), lod_pick(b, 2, 1, 1)), r, lod_pick(b, 6, 4, 4), m or iron)


# ---------------------------------------------------------------- assembly
PORT_OF = {'w': 'heat_w', 's': 'heat_s', 'e': 'heat_e'}
SMALL_PARTS = ('Header_door_hinge', 'Header_door_handle', 'Cleanout_door_dog', 'Pyrometer_lead', 'Pyrometer_board_rail',
               'Damper_winch_wheel', 'Collar_lid_ring', 'Flue_cover_lifting_slot', 'Stack_door_dog')
FAR_OMIT = ('Damper_chain', 'Damper_winch_chain', 'Damper_lifting_eye', 'Heat_channel_springer', 'Outlet_tie_band',
            'Stack_cap_hinge_bracket', 'Accent_01_Header_pocket', 'Tine_flange', 'Manifold_joint', 'Hub_end_flange', 'Tine_sleeve_collar',
            'Branch_sleeve_collar', 'Damper_winch_foot', 'Pyrometer_post_foot')


def build(b):
    raft(b)
    plenum(b)
    nozzle(b)
    hub(b)
    rake(b)
    parts = []
    for dirn in ('w', 's', 'e'):
        channel(b, dirn)
        outlet_casing(b, dirn, PORT_OF[dirn])
        parts.append(damper(b, dirn))
    moving(b, 'OutletDampers', (0, H, 0), lambda: [fn() for fn in parts])
    stack(b)
    pyrometer(b)
    # LODs shed small hardware rather than only lowering cylinder resolution.
    omit = [] if near(b) else list(SMALL_PARTS)
    if far(b):
        omit += list(FAR_OMIT)
    for ob in list(b.col.objects):
        if omit and ob.name.startswith(tuple(omit)):
            bpy.data.objects.remove(ob, do_unlink=True)


export_candidate(build, port_markers())
