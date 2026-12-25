"""Stepped chemical works. Facade coordinates refer to the outer skin in metres."""
from envelope import glazing
from equipment import SIDES, fan, rail, vent
from math import pi, sin, cos

EDGE = 15.815
FRONT = 6.337
BACK = 57.187
BAY = (BACK - FRONT) / 12
STEP = 3 * BAY
RISE = 5.2
GRADE = .165
WALL = .3
STAIR = BACK - STEP / 2
HATCH_X = 3.02
HATCH_Y = STAIR - BAY


def light(m, face, axis, center, sill, width, panes):
    # The shared glazing helper faces -Y. Reflect its new pieces for the north face.
    if face != 2:
        glazing(m, face, center, sill, width, 2.39, panes, 3, axis=axis)
        return
    marks = {k: (len(v.vertices), len(v.faces)) for k, v in m.parts.items()}
    glazing(m, 0, center, sill, width, 2.39, panes, 3, axis=axis)
    for k, part in m.parts.items():
        i, j = marks.get(k, (0, 0))
        part.vertices[i:] = [(x, 2*axis-y, z) for x, y, z in part.vertices[i:]]
        part.faces[j:] = [f[::-1] for f in part.faces[j:]]
    axis, _, *dims = m.window_bays[-1]
    m.window_bays[-1] = (axis, 2, *dims)


def facade(m, face, plane, left, right, base, *, landing=True, seam=.39):
    """One exterior storey. No inner wall or glazing behind the feeding panels."""
    side = face in SIDES
    normal = face if side else (1 if face == 2 else -1)
    axis = plane - normal * WALL / 2
    top = base + RISE

    def strip(u, offset, z, width, depth, height, material):
        v = axis + normal * offset
        if side:
            m.box(v, u, z, depth, width, height, material)
        else:
            m.box(u, v, z, width, depth, height, material)

    def sheet(a, b, lo, hi, folded=True):
        if b-a < .001:
            return
        strip((a+b)/2, 0, lo, b-a, WALL, hi-lo, 'ivory')
        if folded:
            n = max(1, round((b-a)/seam))
            for i in range(n):
                strip(a+(i+.5)*(b-a)/n, .158, lo, .037, .037, hi-lo, 'ivory:0.89')

    ground = base == GRADE
    if side:
        openings = [(left+(i+.5)*BAY, BAY-.64, 5) for i in range(3)]
    elif ground:
        # The process sleeves occupy +/-11 m on the two end walls only.
        openings = [(s*u, w, n) for s in SIDES for u, w, n in
                    [(4.34, 3.97, 5), (7.964, 2.32, 3), (13.95, 2.32, 3)]]
    else:
        openings = [(i*4.38, 3.94, 5) for i in range(-3, 4) if i or face == 2 or not landing]
    if not side and (ground or (face == 0 and landing)):
        openings.append((0, 3.51 if ground else 1.96, 0))

    cursor = left
    for center, width, nx in sorted(openings):
        a, b = center-width/2, center+width/2
        if ground and not side and 9.5 < abs((cursor+a)/2) < 12.5:
            sheet(cursor, a, base, base+3.62, False)
            sheet(cursor, a, base+3.62, top)
            for p in (cursor+.09, a-.09):
                strip(p, .166, base, .089, .075, 3.62, 'steel')
            strip((cursor+a)/2, .166, base+3.58, a-cursor, .077, .105, 'steel')
        else:
            sheet(cursor, a, base, top)
        if nx:
            sill = base + 1.39
            sheet(a, b, base, sill-.081)
            sheet(a, b, sill+2.526, top)
            light(m, face, axis, center, sill, width, nx)
            for p in (a-.036, b+.036):
                strip(p, .051, sill, .073, .225, 2.39, 'duck')
            strip(center, .163, sill+2.394, width+.205, .129, .087, 'duck')
        else:
            high = 3.58 if ground else 2.57
            sheet(a, b, base+high, top)
            for s in SIDES:
                strip(s*width/4, -.029, base, width/2-.018, .084, high, 'duck')
                strip(s*.151, .061, base+.91, .056, .106, .411, 'silver')
                strip(s*width/2, .036, base, .137, .315, high, 'graphite')
                strip(s*(width/2+.196), .209, base+high-.41, .124, .162, .338, 'gun')
                strip(s*(width/2+.196), .292, base+high-.37, .099, .024, .244, 'lamp')
            strip(0, .215, base+high, width+.66, .689, .147, 'peacock')
            strip(0, .046, base-.057, width+.09, .494, .069, 'steel')
        cursor = b
    sheet(cursor, right, base, top)
    mid = (left+right)/2
    strip(mid, .153, top-.257, right-left, .123, .113, 'duck')
    if ground:
        if side:
            strip(mid, .136, base, right-left, .129, .397, 'concrete')
        else:
            for s in SIDES:
                strip(s*(right+1.81)/2, .136, base, right-1.81, .129, .397, 'concrete')


def frame(m, level, front, base):
    """Floor plates stop at the stair well. The return flights share a half landing."""
    top = base + RISE
    width = 2*(EDGE-WALL)
    rear = BACK-WALL
    for j in range(3*level, 13):
        y = max(front+.48, min(rear-.18, FRONT+j*BAY))
        for x in (-15.36, -6.57, 6.57, 15.36):
            m.box(x, y, base, .29, .26, RISE-.21, 'graphite')
            m.box(x, y, top-.79, .49, .38, .48, 'gun')
        # Continuous transverse girders except where flights pass the floor.
        if level < 3 and STAIR-2 < y < STAIR+3.28:
            for s in SIDES:
                m.box(s*8.61, y, top-.613, 13.77, .224, .356, 'gun')
        else:
            m.box(0, y, top-.613, width, .224, .356, 'gun')
    for s in SIDES:
        for x in (1.69, 6.57, 15.36):
            m.box(s*x, (front+rear)/2, top-.49, .174, rear-front, .261, 'steel')
    if level == 3:
        a, b = HATCH_Y-BAY/4, HATCH_Y+BAY/4
        for lo, hi in ((front, a), (b, rear)):
            m.box(0, (lo+hi)/2, top-.27, width, hi-lo, .27, 'concrete')
        for l, r in ((-width/2, HATCH_X-.68), (HATCH_X+.68, width/2)):
            m.box((l+r)/2, HATCH_Y, top-.27, r-l, b-a, .27, 'concrete')
        for s in SIDES:
            x = HATCH_X+s*.383
            m.box(x, b-.12, base, .075, .081, RISE+.231, 'gun')
            m.box(x, b-.12, base, .19, .21, .091, 'steel')
            m.box(x, b-.018, top-.243, .081, .298, .112, 'steel')
        for i in range(17):
            m.box(HATCH_X, b-.12, base+.28+i*.301, .766, .051, .049, 'galv')
        return
    a, b = STAIR-2, STAIR+2
    end = b+1.28
    for u, v in [(front, a), (end, rear)]:
        m.box(0, (u+v)/2, top-.27, width, v-u, .27, 'concrete')
    for s in SIDES:
        m.box(s*(width/2+1.52)/2, (a+end)/2, top-.27, width/2-1.52, end-a, .27, 'concrete')
        rail(m, (s*1.52, a, top), (s*1.52, end, top))
        m.box(s*1.39, end-.091, base, .128, .158, RISE, 'gun')
    rail(m, (-1.52, end, top), (1.52, end, top))
    m.box(0, b+.64, base+RISE/2-.153, 3.04, 1.28, .153, 'steel')
    rail(m, (-1.39, end-.09, base+RISE/2), (1.39, end-.09, base+RISE/2))
    for s in SIDES:
        start, stop = (a, b) if s == 1 else (b, a)
        low = base + (0 if s == 1 else RISE/2)
        for u in (s*.084, s*1.393):
            m.beam((u, start, low-.034), (u, stop, low+RISE/2-.075), .118, .15, 'gun')
            rail(m, (u, start, low+.096), (u, stop, low+RISE/2))
        for j in range(15):
            m.box(s*.74, start+s*(j+.5)*4/15, low+(j+1)*RISE/30-.072, 1.424, .267, .072, 'galv')
    if level == 2:
        rail(m, (0, a, top), (1.52, a, top))


def terrace(m, front, z, last):
    rear = front + STEP
    mid = (front+rear)/2
    for j in range(12):
        v = front + (j+.5)*STEP/12
        if last and j in (1, 2):
            for l, r in ((-EDGE+.17, HATCH_X-.68), (HATCH_X+.68, EDGE-.17)):
                m.box((l+r)/2, v, z, r-l, STEP/12, .054, 'duck')
                m.box((l+r)/2, v-STEP/24, z+.051, r-l, .058, .022, 'peacock')
            continue
        m.box(0, v, z, 2*EDGE-.34, STEP/12, .054, 'duck' if j%4 else 'duck:0.94')
        m.box(0, v-STEP/24, z+.051, 2*EDGE-.34, .058, .022, 'peacock')
    # Capped upstands, guards and rainwater collectors on solid side jambs.
    for s in SIDES:
        u = s*(EDGE-.083)
        m.box(u, mid, z-.176, .205, STEP, .56, 'peacock')
        m.box(u, mid, z+.384, .263, STEP, .069, 'duck')
        rail(m, (u, front+.09, z+.437), (u, rear-.09, z+.437), .76, 'galv')
        v = front+BAY
        x = s*(EDGE+.208)
        m.box(x, v, z-.391, .412, .577, .487, 'steel', .063)
        m.box(x, v, z+.088, .446, .591, .07, 'gun')
        m.box(s*(EDGE-.01), v, z-.104, .522, .304, .252, 'gun')
        m.cyl(x, v, .11, .103, z-.476, 'galv', 14)
        m.cyl(x, v, .106, .139, .711, 'iron', 16)
        for i in range(1, int(z), 2):
            m.box(s*(EDGE+.094), v, i, .253, .09, .091, 'gun')
            m.cyl(x, v, i, .128, .108, 'gun', 16)
    for v in ([front+.09, rear-.09] if last else [front+.09]):
        m.box(0, v, z-.183, 2*EDGE, .219, .572, 'peacock')
        m.box(0, v, z+.387, 2*EDGE+.109, .268, .069, 'duck')
        rail(m, (-EDGE+.083, v, z+.437), (EDGE-.083, v, z+.437), .76, 'galv')
    for j in range(10):
        m.box(0, front+1.182+j*1.131, z+.061, 1.96, 1.095, .047, 'paving')


def coolant(m, y, z):
    # Four twin-cell dry coolers with louvred coil faces, isolated on sleepers.
    for x in (-10.95, -4.63, 4.63, 10.95):
        m.group('Terrace 1 / cooler frames and coils')
        for s in SIDES:
            u = x+s*1.52
            m.box(u, y, z+.052, .448, 7.698, .208, 'concrete')
            m.box(u, y, z+.26, .267, 7.637, .189, 'graphite')
            for t in (-3.54, 0, 3.54):
                m.box(u, y+t, z+.449, .143, .155, 1.662, 'steel')
            m.box(x+s*1.59, y, z+.819, .127, 7.334, 1.292, 'graphite')
            for j in range(10):
                m.rot(x+s*1.71, y, z+.87+j*.124, .181, 7.369, .043, 'galv', (0, s*.45, 0))
            m.box(x, y+s*3.65, z+.61, 3.368, .156, 1.598, 'duck')
            for t in SIDES:
                m.beam((x+t*1.53, y+s*3.747, z+.649), (x, y+s*3.747, z+2.107), .101, .092, 'steel')
        m.box(x, y, z+.067, 1.03, 1.713, 2.047, 'gun')
        for s in SIDES:
            fan(m, x, y+s*1.82, z+2.68)


def electrical(m, y, z):
    m.group('Terrace 2 / transformers and switchgear')
    for s in SIDES:
        x = s*9.36
        m.box(x, y, z+.053, 6.2, 4.61, .271, 'concrete', .067)
        m.box(x, y, z+.324, 5.875, 4.298, .157, 'gun')
        m.box(x, y, z+.481, 4.114, 2.538, 2.192, 'sage', .133)
        m.box(x, y, z+2.656, 4.251, 2.687, .115, 'steel', .08)
        for t in SIDES:
            for j in range(22):
                m.box(x+(j-10.5)*.173, y+t*1.611, z+.687, .078, .791, 1.763, 'sage:0.89')
            for h in (.749, 2.284):
                m.box(x, y+t*1.623, z+h, 3.882, .15, .124, 'gun')
        # Insulating sheds under screened cable terminations.
        for j in (-1, 0, 1):
            v = y+j*.745
            m.cyl(x, v, z+2.769, .121, .736, 'cream')
            for k in range(5):
                m.cyl(x, v, z+2.831+.101*k, .214, .072, 'cream', 16, .135)
            m.cyl(x, v, z+3.456, .152, .152, 'iron')
            m.roundpipe([(x,v,z+3.56),(x,v,z+3.787),(x+s*2.586,v,z+3.787),
                         (x+s*2.586,v,z+2.175)], .059, 'black')
        m.box(x+s*2.586, y, z+.481, .781, 2.34, 1.765, 'steel')
        # Enclosed cable trough terminating under each cabinet.
        m.box(x-s*3.921, y, z+.093, 5.689, .679, .304, 'gun')
        for j in range(6):
            v = y+(j-2.5)*1.221
            u = 3.881*s
            m.box(u, v, z+.053, 1.617, 1.221, .345, 'concrete')
            m.box(u, v, z+.398, 1.418, 1.208, 2.216, 'galv')
            m.box(u, v, z+2.614, 1.561, 1.22, .133, 'steel')
            m.box(u-s*.721, v, z+.498, .058, 1.112, 2.041, 'ivory')
            m.box(u-s*.763, v+.342, z+1.325, .088, .081, .388, 'iron')
            m.box(u-s*.758, v, z+1.823, .062, .582, .251, 'graphite')
            for k in range(4):
                m.box(u-s*.762, v, z+.69+.083*k, .058, .699, .041, 'gun')


def offices(m, y, z, last):
    m.group('Terrace %d / office ventilation' % (4 if last else 3))
    for s in SIDES:
        x = s*(7.61 if last else 9.13)
        v = y+s*1.54
        m.box(x, v, z+.051, 5.646, 2.946, .148, 'steel')
        m.box(x, v, z+.199, 5.329, 2.724, .248, 'gun')
        m.box(x, v, z+.447, 5.46, 2.763, 1.354, 'galv', .081)
        m.box(x, v, z+1.801, 5.51, 2.819, .091, 'bright')
        for j in (-1, 1):
            u = x+j*1.229
            m.box(u, v-1.391, z+.599, 2.147, .053, 1.042, 'graphite')
            for k in range(9):
                m.rot(u, v-1.44, z+.657+.109*k, 2.14, .132, .052, 'steel', (-.441,0,0))
            m.cyl(u, v, z+1.887, .942, .092, 'gun', 40)
            for k in range(7):
                angle = k*2*pi/7
                m.rot(u+.518*cos(angle), v+.518*sin(angle), z+2.031,
                      .702, .196, .042, 'silver', (.294,0,angle))
            m.cyl(u, v, z+1.976, .196, .131, 'steel')
            for k in range(1, 5):
                m.ring(u, v, z+2.131, .219*k, .015, 'iron', 'Z', 24)
            for t in SIDES:
                m.beam((u-.696,v+t*.696,z+2.103),(u+.696,v-t*.696,z+2.103),.046,.045,'steel')
            m.ring(u, v, z+2.036, .942, .083, 'galv', 'Z', 36)
        # Insulated rectangular return duct and flashed roof curb.
        u = x-s*4.41
        m.box(x-s*3.88, v, z+.694, 2.407, 1.357, .981, 'steel')
        m.box(u, v, z+.056, 1.654, 1.715, .206, 'gun')
        m.box(u, v, z+.262, 1.326, 1.357, .502, 'steel')
        for k in range(3):
            m.box(x-s*(2.982+k*.911), v, z+.662, .062, 1.429, 1.051, 'galv')
        for t in (-1, 1):
            vent(m, s*12.51, y-s*2.24+t*1.19, z+.069, .497)
    if last:
        for s in SIDES:
            m.box(HATCH_X+s*.74, HATCH_Y, z+.051, .12, BAY/2, .322, 'gun')
            m.box(HATCH_X, HATCH_Y+s*(BAY/4+.06), z+.051, 1.6, .12, .322, 'gun')
            m.box(HATCH_X+s*.486, HATCH_Y+BAY/4+.16, z+.324, .193, .167, .136, 'steel')
        m.box(HATCH_X, HATCH_Y, z+.373, 1.704, BAY/2+.311, .134, 'galv')
        m.box(HATCH_X, HATCH_Y-.981, z+.507, .515, .084, .092, 'iron')


def halls(m):
    m.group('Process building / slab')
    m.box(0, (FRONT+BACK)/2, .106, 2*EDGE, BACK-FRONT, GRADE-.106, 'concrete')
    for level in range(4):
        front = FRONT+level*STEP
        base = GRADE+level*RISE
        z = base+RISE
        m.group('Storey %d / skin' % (level+1))
        facade(m, 0, front, -EDGE, EDGE, base)
        facade(m, 2, BACK, -EDGE, EDGE, base)
        for s in SIDES:
            for j in range(level, 4):
                a = FRONT+j*STEP
                facade(m, s, s*EDGE, a, a+STEP, base)
                m.box(s*EDGE, a+.064, base, .151, .161, RISE, 'duck')
            m.box(s*EDGE, BACK-.064, base, .151, .161, RISE, 'duck')
        m.group('Storey %d / frame and stair' % (level+1))
        frame(m, level, front, base)
        m.group('Terrace %d / deck and rainwater' % (level+1))
        terrace(m, front, z, level == 3)
        center = front+STEP/2
        if level == 0:
            coolant(m, center, z)
        elif level == 1:
            electrical(m, center, z)
        else:
            offices(m, center, z, level == 3)
