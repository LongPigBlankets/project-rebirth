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


def build_g1(b):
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


# ================================================================= G2 (TL3): induced-draught heat main
# Brief process_heat_recovery_g2; concept v2 of record (docs/asset-workflow/concepts/process_heat_recovery_g2/) with the
# build notes in the brief. Same contract and six collar slots as G1; the rake is lagged steel, the fan is
# vertical-shaft on a platform over the manifold hub, the ducts end in the Burner G2's flanged steel outlet.
LAG = paint('Lagging')
PLATE = paint('SteelPlate')           # TL3 mill-finish plate: chamber, ducts, stack, fan platform
G2 = {'slots': (.75, 1.50, 2.25), 'cells': (.33, 1.08, 1.83), 'hz': -1.85, 'hy': 1.35, 'hr': .33, 'tr': .25,
      'r_up': .30, 'r_in': .30, 'r_hub': .33, 'cz': -2.55, 'c_in': .27, 'c_out': .33, 'c_top': .60, 'riser_r': .28,
      'chamber_r': 1.15, 'shell': 3.30, 'cone': 4.10, 'half': .55, 'wall': .22, 'gate_d': 1.75,
      'stack': (2.0, 2.0), 'stack_r': .40, 'stack_top': 8.80, 'stack_orange': (2.5, 6.5)}
# Upright Sirocco fan over the manifold hub (owner, 2026-09-23: the concept's ventilation plant on top): shaft east-west
# at 'fy', eye on the scroll's west face, top discharge due south dropping onto the crown, motor east of the scroll.
FAN = {'x0': .40, 'x1': 1.02, 'fy': 3.50, 'r0': .48, 'r1': .92, 'bend': .35, 'drop': (-.40, .08), 'top': 2.70,
       'table_x': (.32, 2.66), 'table_z': (-2.62, -1.40), 'legs': ((.32, -2.62), (2.66, -2.62), (.32, -1.40), (1.49, -1.40), (2.66, -1.40)),
       'motor': (1.57, 2.17), 'coupling': (1.27, 1.50)}


def heat_orange(ob):
    """Colour a port_band-material part in the heat class's orange: the band material takes its colour from the
    Weathering vertex colours, which the game multiplies in."""
    colour = TOKENS.port_color_linear('heat')
    for corner in ob.data.color_attributes['Weathering'].data:
        corner.color = (*colour, 1)
    return ob


def revolve_y(b, name, cx, cz, profile, material, n=None):
    """Surface of revolution about a vertical axis: profile is [(y, r), ...] bottom to top."""
    n = n or lod_pick(b, 32, 20, 12)
    pts = [(cx + r * math.cos(i * math.tau / n), y, cz + r * math.sin(i * math.tau / n)) for y, r in profile for i in range(n)]
    faces = [tuple(range(n - 1, -1, -1)), tuple((len(profile) - 1) * n + i for i in range(n))]
    faces += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
              for j in range(len(profile) - 1) for i in range(n)]
    return surface(b, name, pts, faces, material, True)


def upright_scroll(b, name, x0, x1, cy, cz, r0, r1, material):
    """A fan's spiral scroll standing upright on an east-west shaft: radius grows from r0 to r1 over one turn, from the
    tongue at the top round by the south, bottom and north back to the top, where the discharge leaves due south.
    Closed both faces as fans from the shaft."""
    n = lod_pick(b, 28, 16, 10)
    outline = [(cy + (r0 + (r1 - r0) * k / n) * math.cos(k / n * math.tau), cz + (r0 + (r1 - r0) * k / n) * math.sin(k / n * math.tau))
               for k in range(n + 1)]
    pts = [(x0, cy, cz), (x1, cy, cz)] + [(x, y, z) for y, z in outline for x in (x0, x1)]
    faces = []
    for k in range(n + 1):
        a0, a1 = 2 + 2 * k, 2 + 2 * ((k + 1) % (n + 1))
        faces += [(0, a1, a0), (1, a0 + 1, a1 + 1), (a0, a1, a1 + 1, a0 + 1)]
    return surface(b, name, pts, faces, material)


def g2_raft(b):
    box(b, 'Foundation_raft', (0, RAFT_TOP / 2, 0), (5.8, RAFT_TOP, 5.8), concrete, .03)
    box(b, 'Flue_cover', (1.15, RAFT_TOP + .008, 2.0), (.50, .016, .50), iron, .004)
    for x, z in ((2.75, 2.75), (2.75, 1.05), (1.05, 2.75)):
        box(b, 'Guy_anchor', (x, RAFT_TOP + .06, z), (.16, .12, .16), iron, .01)


def g2_chamber(b):
    n = lod_pick(b, 32, 20, 12); r = G2['chamber_r']
    annulus(b, 'Hero_Chamber_base_ring', (0, .35, 0), 'y', r - .02, r + .10, .10, iron, n=n)
    b.cyl('Hero_Chamber_shell', (0, (.30 + 2.30) / 2, 0), r, 2.0, PLATE, n=n)
    b.cyl('Hero_Chamber_paint', (0, (2.30 + G2['shell']) / 2, 0), r, G2['shell'] - 2.30, blue, n=n)
    revolve_y(b, 'Hero_Chamber_cone', 0, 0, [(G2['shell'], r + .02), (G2['cone'], .30)], blue, n)
    b.cyl('Hero_Chamber_vent_collar', (0, G2['cone'] + .06, 0), .30, .12, iron, n=lod_pick(b, 16, 10, 6))
    for y in (2.05, 3.27):
        banded(b, 'Hero_Chamber_seam', (0, y, 0), 'y', r + .012, .07, 16)
    b.cyl('Accent_03_Crown_pocket', (.22, 4.00, 0), .04, .16, brass, n=8)
    # Bolted manhole low on the north-west flank, square to the shell.
    x = -.55; z = -math.sqrt(r * r - x * x); normal = Vector((x, 0, z)).normalized(); tangent = Vector((-normal.z, 0, normal.x))
    obox(b, 'Chamber_manhole', tuple(Vector((x, .80, z)) + normal * .03), tangent, (0, 1, 0), (.50, .55, .06), iron)


def g2_duct(b, dirn, port_id):
    """Steel duct from the chamber to the edge in the Burner G2's outlet language: steel skin, firebrick lining, a
    square flange flush with the edge in the heat-class colour, glowing hot face; a gate frame and actuator over the
    damper section."""
    port_fitting(b, port_id, own_body=True)
    half, wall = G2['half'], G2['wall']; ho = half + wall; hi = ho - .045; hf = ho + .10
    d0, df, de = .90, 2.92, 2.998
    for s in (-1, 1):
        dbox(b, 'Heat_duct_skin', dirn, d0, df, -ho, ho, H + s * hi, H + s * ho, PLATE)
        dbox(b, 'Heat_duct_skin', dirn, d0, df, s * hi, s * ho, H - hi, H + hi, PLATE)
        dbox(b, 'Heat_duct_lining', dirn, d0, de, -hi, hi, H + s * half, H + s * hi, brick)
        dbox(b, 'Heat_duct_lining', dirn, d0, de, s * half, s * hi, H - half, H + half, brick)
    dbox(b, 'Heat_outlet_glow', dirn, 2.76, 2.80, -half, half, H - half, H + half, ember)
    # The square outlet flange in the heat-class colour, as concept v2 rims each duct mouth (owner, 2026-09-23).
    rim = _PortFrame(b, next(p for p in SPEC['ports'] if p['id'] == port_id)); t0, t1 = 3.0 - de, 3.0 - df
    for l0, l1, u0, u1 in ((-hf, hf, hi, hf), (-hf, hf, -hf, -hi), (-hf, -hi, -hi, hi), (hi, hf, -hi, hi)):
        rim.box('rim', t0, t1, l0, l1, u0, u1, port_band, True)
    if not far(b):
        for dj in ((2.52, 2.62) if near(b) else (2.57,)):
            dbox(b, 'Duct_expansion_joint', dirn, dj - .025, dj + .025, -(ho + .04), ho + .04, H + ho, H + ho + .04, iron)
            for s in (-1, 1):
                dbox(b, 'Duct_expansion_joint', dirn, dj - .025, dj + .025, s * ho, s * (ho + .04), H - ho, H + ho, iron)
    # Damper section: two flange rings, a gate frame over the duct top and the grey actuator on its crosshead.
    d = G2['gate_d']
    for dd in (d - .14, d + .14):
        dbox(b, 'Damper_section_flange', dirn, dd - .025, dd + .025, -(ho + .05), ho + .05, H + ho, H + ho + .05, iron)
        for s in (-1, 1):
            dbox(b, 'Damper_section_flange', dirn, dd - .025, dd + .025, s * ho, s * (ho + .05), H - ho, H + ho, iron)
    for s in (-1, 1):
        dbox(b, 'Gate_guide', dirn, d - .05, d + .05, s * .60, s * .68, H + ho, 3.12, iron)
    dbox(b, 'Gate_crosshead', dirn, d - .07, d + .07, -.72, .72, 3.12, 3.20, iron)
    dbox(b, 'Accent_02_Gate_actuator', dirn, d - .15, d + .15, -.175, .175, 3.20, 3.50, cabinet_grey)
    if not far(b):
        dbox(b, 'Gate_pointer_quadrant', dirn, d + .15, d + .16, .05, .20, 3.24, 3.44, iron)

    def gate():
        dbox(b, 'Gate_plate', dirn, d - .025, d + .025, -.60, .60, .45, 1.66, iron)
        dbox(b, 'Gate_head', dirn, d - .05, d + .05, -.64, .64, H + ho + .02, H + ho + .12, iron)
        dbox(b, 'Gate_rod', dirn, d - .02, d + .02, -.02, .02, H + ho + .12, 2.95, iron)
    return gate


def g2_fan(b):
    """Induced-draught fan of the Sirocco type standing upright on an open steel table over the rake, as concept v2
    (owner review of build v5: a bigger scroll on an open stand). The lagged riser rises from the manifold hub beside
    the table and turns east into the eye on the scroll's west face; the scroll discharges from its top due south as
    a square steel duct that runs over the chamber and drops onto its crown; the motor stands east of the scroll on
    the same shaft behind a bearing and a guarded coupling, which turns while the fan draws. The table's legs stand
    in the gaps between the collars and the rising tines."""
    hz, rr, top = G2['hz'], G2['riser_r'], FAN['top']
    x0, x1, fy, r0, r1 = FAN['x0'], FAN['x1'], FAN['fy'], FAN['r0'], FAN['r1']
    (tx0, tx1), (tz0, tz1) = FAN['table_x'], FAN['table_z']
    for x, z in FAN['legs']:
        box(b, 'Fan_table_leg', (x, (RAFT_TOP + top) / 2, z), (.08, top - RAFT_TOP, .08), iron, .004)
        box(b, 'Fan_table_foot', (x, RAFT_TOP + .02, z), (.20, .04, .20), iron, .004)
    for z in (tz0, tz1):
        box(b, 'Fan_table_rail', ((tx0 + tx1) / 2, top - .06, z), (tx1 - tx0 + .08, .12, .08), PLATE, .004)
    for x in (tx0, x0 + .08, x1 - .08, (x1 + FAN['coupling'][0]) / 2, FAN['motor'][0] + .10, FAN['motor'][1] - .10, tx1):
        box(b, 'Fan_table_bearer', (x, top - .06, (tz0 + tz1) / 2), (.08, .12, tz1 - tz0), PLATE, .004)
    for x, z in FAN['legs']:
        # Knee braces under the top frame, clear above the rake.
        sx = 1 if x < (tx0 + tx1) / 2 else -1; sz = 1 if z < (tz0 + tz1) / 2 else -1
        b.beam('Fan_table_knee', (x, top - .55, z), (x + sx * .45, top - .12, z), .05, iron)
        b.beam('Fan_table_knee', (x, top - .55, z), (x, top - .12, z + sz * .45), .05, iron)
    # Riser: up beside the table from the hub, one bend east into the eye.
    bend = FAN['bend']
    pts = [(0, 1.95, hz), (0, fy - bend, hz)] + arc((bend, fy - bend, hz), (-1, 0, 0), (0, 1, 0), bend, lod_pick(b, 6, 4, 2))[1:] + [(x0 - .03, fy, hz)]
    lean_tube(b, 'Fan_riser', pts, rr, lod_pick(b, 16, 10, 6), LAG)
    flange(b, 'Fan_riser_flange', (0, 1.96, hz), 'y', rr + .06, .03, 8, iron)
    annulus(b, 'Fan_eye_flange', (x0 - .03, fy, hz), 'x', rr - .02, rr + .08, .05, iron, n=lod_pick(b, 16, 10, 6))
    # Scroll on two cradles, discharge run and drop.
    upright_scroll(b, 'Hero_Fan_scroll', x0, x1, fy, hz, r0, r1, blue)
    for dz in (-.35, .35):
        box(b, 'Fan_scroll_cradle', ((x0 + x1) / 2, (top + fy - .66) / 2, hz + dz), (x1 - x0 + .08, fy - .66 - top, .08), iron, .006)
    xc, w = (x0 + x1) / 2, x1 - x0; ya, yb = fy + r0, fy + r1; za, zb = FAN['drop']
    box(b, 'Hero_Fan_outlet', (xc, (ya + yb) / 2, (hz + zb) / 2), (w, yb - ya, zb - hz), PLATE, .01)
    box(b, 'Hero_Fan_drop', (xc, (G2['shell'] + ya) / 2, (za + zb) / 2), (w, ya - G2['shell'], zb - za), PLATE, .01)
    for z in (hz + .55, -.80):
        box(b, 'Fan_duct_flange', (xc, (ya + yb) / 2, z), (w + .08, yb - ya + .08, .05), iron, .004)
    # Bearing, guarded coupling and motor on the shaft.
    (c0, c1), (m0, m1) = FAN['coupling'], FAN['motor']
    box(b, 'Fan_bearing_pedestal', ((x1 + c0) / 2, (top + fy - .10) / 2, hz), (c0 - x1 - .08, fy - .10 - top, .28), iron, .006)
    b.cyl('Fan_bearing', ((x1 + c0) / 2, fy, hz), .14, c0 - x1 - .02, iron, axis='x', n=lod_pick(b, 12, 8, 6))
    b.cyl('Fan_shaft', ((x1 + m0) / 2, fy, hz), .05, m0 - x1, iron, axis='x', n=lod_pick(b, 8, 6, 6))
    if not far(b):
        for dy, dz in ((-.18, -.18), (-.18, .18), (.18, -.18), (.18, .18)):
            box(b, 'Fan_coupling_guard', ((c0 + c1) / 2, fy + dy, hz + dz), (c1 - c0, .03, .03), iron, .003)
        for x in (c0, c1):
            for dy, dz, sy, sz in ((-.18, 0, .03, .39), (.18, 0, .03, .39), (0, -.18, .39, .03), (0, .18, .39, .03)):
                box(b, 'Fan_coupling_guard', (x, fy + dy, hz + dz), (.03, sy, sz), iron, .003)
    mc = (m0 + m1) / 2
    b.cyl('Hero_Fan_motor', (mc, fy, hz), .28, m1 - m0, iron, axis='x', n=lod_pick(b, 20, 12, 8))
    b.cyl('Fan_motor_cowl', (m1 + .05, fy, hz), .24, .10, iron, axis='x', n=lod_pick(b, 16, 10, 6))
    for x in (m0 + .10, m1 - .10):
        box(b, 'Fan_motor_foot', (x, (top + fy - .26) / 2, hz), (.10, fy - .26 - top, .44), iron, .006)
    if not far(b):
        for x in (m0 + .14, mc, m1 - .14):
            annulus(b, 'Fan_motor_fin', (x, fy, hz), 'x', .28, .31, .03, iron, n=lod_pick(b, 20, 12, 8))
        box(b, 'Accent_02_Motor_terminal_box', (mc, fy + .06, hz + .34), (.18, .16, .12), cabinet_grey, .006)

    def coupling():
        for x in (c0 + .06, c1 - .06):
            b.cyl('Fan_coupling_half', (x, fy, hz), .12, .05, iron, axis='x', n=lod_pick(b, 12, 8, 6))
        if not far(b):
            for k in range(4):
                t = k * math.tau / 4
                box(b, 'Fan_coupling_bolt', ((c0 + c1) / 2, fy + .085 * math.cos(t), hz + .085 * math.sin(t)), (c1 - c0 - .10, .035, .035), iron, .003)
    moving(b, 'FanImpeller', ((c0 + c1) / 2, fy, hz), coupling)


def g2_tine(b, x, end):
    s = 1 if x > 0 else -1; steps = lod_pick(b, 6, 3, 2); hz, hy = G2['hz'], G2['hy']; ru, ri = G2['r_up'], G2['r_in']
    pts = [(x, G2['c_top'] - .15, G2['cz'])] + arc((x, hy - ru, G2['cz'] + ru), (0, 0, -1), (0, 1, 0), ru, steps)
    if not end:
        return pts + [(x, hy, hz)]
    pts += arc((x - s * ri, hy, hz - ri), (s, 0, 0), (0, 0, 1), ri, steps)
    return pts + [(x - s * .32, hy, hz)]


def g2_hub(b):
    hz, hy, b0, rr = G2['hz'], G2['hy'], G2['cells'][0], G2['riser_r']

    def tee():
        b.cyl('Hub_manifold', (0, hy, hz), G2['hr'], 2 * b0, LAG, axis='x', n=lod_pick(b, 24, 16, 10))
        b.cyl('Hub_riser_stub', (0, (hy + 1.95) / 2, hz), rr, 1.95 - hy, LAG, n=lod_pick(b, 16, 10, 6))
    switch(b, 'Switch_Hub_T', tee)
    for side, s in (('E', 1), ('W', -1)):
        def elbow(s=s):
            pts = [(s * b0, hy, hz)] + arc((s * G2['r_hub'], hy + G2['r_hub'], hz), (0, -1, 0), (-s, 0, 0), G2['r_hub'], lod_pick(b, 6, 4, 2)) + [(0, 1.95, hz)]
            lean_tube(b, 'Hub_elbow', pts, rr, lod_pick(b, 16, 10, 6), LAG)
        switch(b, 'Switch_Hub_' + side, elbow)

    def blank():
        b.cyl('Hub_blind_flange', (0, 1.92, hz), rr + .06, .05, iron, n=lod_pick(b, 16, 10, 6))
        b.cyl('Hub_blind_boss', (0, 1.87, hz), .12, .05, iron, n=lod_pick(b, 12, 8, 6))
    switch(b, 'Switch_Hub_0', blank)


def g2_rake(b):
    hz, hy, hr, tr = G2['hz'], G2['hy'], G2['hr'], G2['tr']
    for i, v in enumerate(G2['slots']):
        for side, s in (('W', -1), ('E', 1)):
            x = s * v; slot = '%s%d' % (side, i + 1)
            annulus(b, 'Ground_collar', (x, (RAFT_TOP + G2['c_top']) / 2, G2['cz']), 'y', G2['c_in'], G2['c_out'],
                    G2['c_top'] - RAFT_TOP, brick, n=lod_pick(b, 14, 10, 8))
            b.cyl('Ground_collar_throat', (x, G2['c_top'] - .12, G2['cz']), G2['c_in'], .02, brick, n=lod_pick(b, 14, 10, 6))

            def lid(x=x):
                b.cyl('Ground_collar_lid', (x, G2['c_top'] + .03, G2['cz']), G2['c_out'], .03, iron, n=lod_pick(b, 14, 10, 6))
                if near(b):
                    annulus(b, 'Collar_lid_ring', (x, G2['c_top'] + .07, G2['cz']), 'z', .03, .045, .015, iron, n=8)
            switch(b, 'Switch_Lid_' + slot, lid)

            def end(x=x, s=s, i=i):
                lean_tube(b, 'Tine', g2_tine(b, x, True), tr, lod_pick(b, 16, 10, 6), LAG)
                x0 = x - s * .33
                revolve_x(b, 'Tine_reducer', [(x0, tr), (x0 - s * .02, tr), (s * G2['cells'][i], hr)], hy, hz, LAG)
            switch(b, 'Switch_End_' + slot, end)
            if i == len(G2['slots']) - 1:
                continue

            def tee(x=x):
                lean_tube(b, 'Tine', g2_tine(b, x, False), tr, lod_pick(b, 16, 10, 6), LAG)
            switch(b, 'Switch_Tee_' + slot, tee)

            def run(s=s, i=i):
                lo, hi = G2['cells'][i], G2['cells'][i + 1]
                b.cyl('Manifold_run', (s * (lo + hi) / 2, hy, hz), hr, hi - lo, LAG, axis='x', n=lod_pick(b, 24, 16, 10))
                annulus(b, 'Manifold_band', (s * (lo + hi) / 2, hy, hz), 'x', hr - .01, hr + .02, .06, iron, n=lod_pick(b, 24, 16, 10))
                flange(b, 'Manifold_joint', (s * hi, hy, hz), 'x', hr + .05, .04, 8, iron)
                px = s * (hi - .20)
                box(b, 'Manifold_stool_foot', (px, RAFT_TOP + .03, hz), (.40, .06, .56), iron, .008)
                box(b, 'Manifold_stool_web', (px, (RAFT_TOP + hy - hr) / 2, hz), (.10, hy - hr - RAFT_TOP, .40), iron, .008)
                box(b, 'Manifold_stool_saddle', (px, hy - hr - .02, hz), (.26, .04, .56), iron, .006)
            switch(b, 'Switch_Run_' + slot, run)


def g2_stack(b):
    x, z = G2['stack']; r, top = G2['stack_r'], G2['stack_top']
    box(b, 'Stack_base', (x, .50, z), (1.10, .40, 1.10), PLATE, .02)
    n = lod_pick(b, 20, 12, 8); o0, o1 = G2['stack_orange']
    for y0, y1 in ((.70, o0), (o1, top)):
        b.cyl('Stack_shell', (x, (y0 + y1) / 2, z), r, y1 - y0, PLATE, n=n)
    heat_orange(b.cyl('Stack_orange_section', (x, (o0 + o1) / 2, z), r, o1 - o0, port_band, n=n))
    for y in (o0, o1):
        annulus(b, 'Stack_band', (x, y, z), 'y', r - .01, r + .04, .08, iron, n=lod_pick(b, 20, 12, 8))
    annulus(b, 'Stack_damper_collar', (x, 1.50, z), 'y', r - .01, r + .08, .20, iron, n=lod_pick(b, 20, 12, 8))
    if not far(b):
        b.beam('Stack_damper_lever', (x - r - .08, 1.50, z), (x - r - .50, 1.62, z), .04, iron)
    for ax, az in ((2.75, 2.75), (2.75, 1.05), (1.05, 2.75)):
        d = Vector((ax - x, 0, az - z)).normalized()
        b.beam('Stack_guy_wire', (x + d.x * (r + .04), 6.5, z + d.z * (r + .04)), (ax, RAFT_TOP + .12, az), .02, iron)
    for dx in (-.28, .28):
        box(b, 'Stack_cap_hinge_bracket', (x + dx, top + .06, z - .46), (.06, .12, .10), iron, .006)

    def cap():
        pts = [(x + sx * s / 2, y, z + sz * s / 2) for y, s in ((top + .02, .86), (top + .25, .34))
               for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        surface(b, 'Stack_cap_hood', pts, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], iron)
        b.cyl('Stack_cap_hinge_pin', (x, top + .05, z - .46), .025, .62, iron, axis='x', n=6)
        b.beam('Stack_cap_arm', (x, top + .07, z - .43), (x, top + .20, z - .88), .045, iron)
        b.cyl('Stack_cap_counterweight', (x, top + .20, z - .92), .09, .16, iron, axis='x', n=lod_pick(b, 12, 8, 6))
    moving(b, 'BleederCap', (x, top + .05, z - .46), cap)


def g2_cabinet(b):
    x, z = -1.90, 1.90
    box(b, 'Cabinet_plinth', (x, RAFT_TOP + .05, z), (1.00, .10, .50), concrete, .01)
    box(b, 'Accent_02_Starter_cabinet', (x, .40 + .80, z), (.90, 1.60, .40), cabinet_grey, .02)
    b.beam('Accent_03_Starter_lever', (x + .30, 1.30, z + .22), (x + .30, 1.55, z + .30), .035, brass)
    for dx, y, rr in ((-.20, 1.60, .10), (-.20, 1.05, .16)):
        b.cyl('Accent_03_Cabinet_bezel', (x + dx, y, z + .21), rr, .03, brass, axis='z', n=lod_pick(b, 14, 10, 6))
    if near(b):
        for dy in (.55, 1.85):
            box(b, 'Cabinet_hinge', (x - .46, dy, z + .20), (.03, .10, .04), iron, .004)
    # Cables on cleats, square runs over the duct tops: fan motor and west gate, south gate, east gate.
    mc = sum(FAN['motor']) / 2
    runs = [[(x, 2.0, z), (x, 2.3, z), (x, 2.3, -1.25), (mc, 2.3, -1.25), (mc, FAN['fy'] + .06, -1.25), (mc, FAN['fy'] + .06, -1.45)],
            [(x, 2.3, .30), (x, 3.35, .30)],
            [(x + .30, 2.3, z), (-.40, 2.3, z), (-.40, 3.35, z), (-.19, 3.35, z)],
            [(-.40, 2.3, z), (1.30, 2.3, z), (1.30, 2.3, .30), (1.30, 3.35, .30), (1.56, 3.35, .30)]]
    for pts in runs:
        lean_tube(b, 'Accent_01_Cable', rounded_path(pts, .08, lod_pick(b, 2, 1, 1)), .025, lod_pick(b, 6, 4, 4), cable_black)
    if near(b):
        for p in ((x, 2.3, 1.0), (x, 2.3, -.8), (-1.0, 2.3, -1.25), (1.0, 2.3, -1.25), (.40, 2.3, z), (1.30, 2.3, 1.1)):
            box(b, 'Cable_cleat', p, (.07, .05, .07), iron, .004)


G2_SMALL = ('Collar_lid_ring', 'Cabinet_hinge', 'Cable_cleat', 'Gate_pointer_quadrant', 'Fan_coupling_bolt')
G2_FAR = ('Stack_damper_lever', 'Stack_cap_hinge_bracket', 'Fan_motor_fin', 'Accent_02_Motor_terminal_box', 'Duct_expansion_joint',
          'Damper_section_flange', 'Manifold_band', 'Fan_table_foot', 'Accent_03_Crown_pocket', 'Fan_riser_flange',
          'Fan_duct_flange', 'Fan_eye_flange', 'Fan_table_knee', 'Fan_motor_cowl')


def build_g2(b):
    g2_raft(b)
    g2_chamber(b)
    g2_fan(b)
    g2_hub(b)
    g2_rake(b)
    gates = [g2_duct(b, dirn, PORT_OF[dirn]) for dirn in ('w', 's', 'e')]
    moving(b, 'OutletDampers', (0, H, 0), lambda: [fn() for fn in gates])
    g2_stack(b)
    g2_cabinet(b)
    omit = [] if near(b) else list(G2_SMALL)
    if far(b):
        omit += list(G2_FAR)
    for ob in list(b.col.objects):
        if omit and ob.name.startswith(tuple(omit)):
            bpy.data.objects.remove(ob, do_unlink=True)


def build(b):
    (build_g2 if SPEC['id'] == 'process_heat_recovery_g2' else build_g1)(b)


export_candidate(build, port_markers())
