"""Parts for Tech Level 4 and 5 machines, on top of salvage_kit.py: walls of woven carbon or ceramic composite between ribs, domed roofs,
stainless ducts, bronze-coloured alloy bands, graphite electrodes, fans, cabinets and troughs lined for liquid metal.

The pictures come from advanced_textures.py; glowing parts have materials of their own, so that the game can show them only while hot.
"""
from salvage_kit import *
import salvage_kit as kit

CARBON, CERAMIC, ALLOY, COAT, GLASS, MELT, EMBER, TEAL = ('Advanced_'+x for x in ('Carbon', 'Ceramic', 'Turned', 'Enamel', 'Glass', 'Melt', 'Ember', 'Teal'))
PANE = 'Machine_Pane'                    # glass one can see through
SLATE, WHITE, BRONZE, STEEL, COPPER, ORANGE, SAFETY, BLUEP, REDP, DARK = '5b5e60', 'e2ded5', 'c2ab80', 'bfc4c7', 'c4764c', 'd0621f', 'e0a020', '2f74a8', 'b0392c', '4a5056'


class Pictures:
    """Finds a picture in the folder of the kit it belongs to."""
    def __truediv__(self, name): return g.ROOT/'assets/materials'/('advanced' if name.startswith('advanced') else 'salvage')/name


def advanced_materials():
    materials(g.ROOT/'assets/materials/salvage'); folder = g.ROOT/'assets/materials/advanced'
    for name, stem, metal in ((CARBON, 'carbon', .10), (CERAMIC, 'ceramic', 0.), (ALLOY, 'turned', .60), (COAT, 'enamel', .04)):
        m = bpy.data.materials['Furnace_Iron'].copy(); m.name = name; m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = metal
        for n in m.node_tree.nodes:
            if n.type != 'TEX_IMAGE': continue
            kind = next(k for k in ('color', 'normal', 'roughness') if k in n.image.name); space = n.image.colorspace_settings.name
            n.image = bpy.data.images.load(str(folder/f'advanced_{stem}_{kind}.png'), check_existing=True); n.image.name = f'advanced_{stem}_{kind}'; n.image.colorspace_settings.name = space
    m = drum.material(GLASS, (.045, .075, .09)); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .16
    m = drum.material(PANE, (.09, .17, .19)); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .26; b.inputs['Roughness'].default_value = .10; m.surface_render_method = 'BLENDED'
    drum.material(MELT, (.12, .03, .005), (.90, .19, .015)); drum.material(EMBER, (.10, .02, .005), (.42, .05, .005)); drum.material(TEAL, (.02, .16, .15), (.05, .75, .68))


def lit(m, draw):
    """Draws in one of the glowing materials, whose brightness must not be dimmed near the ground."""
    tint(1.); draw(m)
def ring(z, r, w=.12, out=.05, m=ALLOY, hue=BRONZE, n=56, v=1.): tint(v, hue); rev(m, [(z-w/2, r-.03), (z-w/2, r+out), (z+w/2, r+out), (z+w/2, r-.03)], n)
def wall(R, z0, z1, k, rows, m, hue, rib=None, rib_hue=STEEL, v=1., spread=.07, w=.11, out=.10, turn=0., gap=()):
    """A round wall of k panels in each row, every panel cast apart and of its own shade, with ribs over the upright joints."""
    n = 4 if near() else 2 if not far() else 1; H = (z1-z0)/rows
    for j in range(rows):
        for i in range(k):
            if (i, j) in gap: continue
            a, b = turn+math.tau*i/k, turn+math.tau*(i+1)/k; c = lin(hue, v*rnd.uniform(1-spread, 1+spread*.4)); lo, hi = z0+H*j, z0+H*(j+1); ts = [0, .06, .5, 1] if near() else [0, .10, 1] if not far() else [0, 1]; SHIFT[:] = [rnd.random(), rnd.random()]
            for t0, t1 in zip(ts, ts[1:]):
                pts = [(R*math.cos(a+(b-a)*q/n), R*math.sin(a+(b-a)*q/n), lo+(hi-lo)*t) for t in (t0, t1) for q in range(n+1)]; d = [[min(1., x*(.80+.24*t)) for x in blend(c, STAIN, .16 if t == 0 else .02)] for t in (t0, t1)]; e = lambda q: .90 if near() and q in (0, n) else 1.
                faces(m, pts, [(q, q+1, n+2+q, n+1+q) for q in range(n)], True, [[x*e(q) for x in d[0]] for q in range(n+1)]+[[x*e(q) for x in d[1]] for q in range(n+1)], [((a+(b-a)*q/n)*R*.4+SHIFT[0], (lo+(hi-lo)*t)*.4+SHIFT[1]) for t in (t0, t1) for q in range(n+1)])
    SHIFT[:] = [0., 0.]
    for i in range(k if rib and not far() else 0):
        t = turn+math.tau*i/k; c, s = math.cos(t), math.sin(t); tint(rnd.uniform(.88, 1.), rib_hue); q = R+out/2-.02; p = [(c*q-s*x*w/2+c*y*out/2, s*q+c*x*w/2+s*y*out/2, z) for z in (z0, z1) for x, y in SQUARE]; g.hexa(rib, p)
        if near(): tint(.55, rib_hue); [box(rib, (c*(R+out), s*(R+out), z0+(z1-z0)*f), (.05, .05, .06), t) for f in (.06, .5, .94)]
def dome(R, r, z0, rise, k, m, hue, rib=ALLOY, rib_hue=STEEL, v=1., bulge=.18, w=.13, hole=None):
    """A low roof of k tapered panels, a little rounder than a cone, with ribs over the joints. `hole` = (angle, distance, radius) of a duct is only marked by a collar."""
    n, steps = (3, 5) if near() else (2, 3) if not far() else (1, 1); prof = lambda t: (R+(r-R)*t, z0+rise*(t+bulge*math.sin(math.pi*t)))
    for i in range(k):
        a, b = math.tau*i/k, math.tau*(i+1)/k; c = lin(hue, v*rnd.uniform(.92, 1.03)); mid = (a+b)/2; SHIFT[:] = [rnd.random(), rnd.random()]; pts, cols, uv = [], [], []
        for j in range(steps+1):
            q, z = prof(j/steps); soot = .05+.42*max(0, j/steps-.45)/.55
            for h in range(n+1): t = a+(b-a)*h/n; pts.append((q*math.cos(t), q*math.sin(t), z)); cols.append([min(1., x*(1-soot*.75)*(.86+.20*math.sin(math.pi*min(1., .12+j/steps)))*(.92 if near() and h in (0, n) else 1.)) for x in c]); uv.append((q*math.sin(t-mid)*.4+SHIFT[0], q*math.cos(t-mid)*.4+SHIFT[1]))
        faces(m, pts, [(j*(n+1)+h, j*(n+1)+h+1, (j+1)*(n+1)+h+1, (j+1)*(n+1)+h) for j in range(steps) for h in range(n)], True, cols, uv)
    SHIFT[:] = [0., 0.]
    for i in range(k if not far() else 0):
        t = math.tau*i/k; line = [prof(j/(steps if near() else 2)) for j in range((steps if near() else 2)+1)]; tint(rnd.uniform(.85, .98), rib_hue); q = [V((a*math.cos(t), a*math.sin(t), z+.03)) for a, z in line]; [bar(rib, a, b, w, .10) for a, b in zip(q, q[1:])]
    return prof
def duct(pts, r, bend=None, m=ALLOY, hue=STEEL, v=1., seams=1.6, n=None):
    """Welded stainless pipe with a rolled joint every couple of metres on its straights."""
    n = n or (28 if near() else 16 if not far() else 9); bend = bend or r*1.6; tint(v, hue); tube(m, pts, r, n, bend); pts = [V(p) for p in pts]
    if far(): return
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        L = (b-a).length; lo = bend if i else 0.; hi = L-(bend if i < len(pts)-2 else 0.); k = max(1, round((hi-lo)/seams)) if hi-lo > .3 else 0
        for j in range(k+1 if k else 0):
            with spot(a+(b-a)*((lo+(hi-lo)*j/k)/L), b-a): tint(v*.80, hue); rev(m, [(-.035, r-.02), (-.035, r+.045), (.035, r+.045), (.035, r-.02)], n)
def duct_end(p, axis, r, length, hue=STEEL, m=ALLOY):
    """The last length of a duct, open, with its flange exactly at `length`."""
    with spot(p, axis):
        big = r*1.13; tint(1., hue); rev(m, [(0, r), (length, r)], 28); tint(.8, BRONZE); rev(m, [(length-.10, r), (length-.10, big), (length, big), (length, r*.93)], 28); tint(.16); rev(BLACK, [(length, r*.93), (length-.7, r*.93), (length-.7, 0)], 24); tint(.5); bolts(length-.11, r*1.06, 16, .06)
def plated(p, c=.03, m=None, low=.80, high=.93):
    """A welded body from eight corners, the lower four first and each four in order round. Its edges are rounded and catch the light,
    its sides darken toward the foot and its top is the lightest, so that large plain faces do not look like cut card."""
    m = m or COAT; p = [V(q) for q in p]; mid = sum(p, V((0, 0, 0)))/8; hue = TINT[:]; z0, z1 = min(q.z for q in p), max(q.z for q in p); tone = lambda z: low+(high-low)*(z-z0)/max(.01, z1-z0)
    sides = [(3, 2, 1, 0), (4, 5, 6, 7)]+[(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)]; c = min(c, .22*min((p[a]-p[b]).length for a, b in ((0, 1), (1, 2), (0, 4)))); inner = {}
    def put(q, shade):
        a, b, d = q[0], q[1], q[2]
        if (b-a).cross(d-a).dot(sum(q, V((0, 0, 0)))/len(q)-mid) < 0: q, shade = q[::-1], shade[::-1]
        faces(m, q, [tuple(range(len(q)))], False, [[min(1., x*k) for x in hue] for k in shade])
    for i, f in enumerate(sides):
        q = []
        for j, v in enumerate(f):
            a, b = p[f[j-1]]-p[v], p[f[(j+1) % 4]]-p[v]; u = p[v] if not near() else p[v]+a.normalized()*c+b.normalized()*c; inner[i, v] = u; q.append(u)
        put(q, [high*1.06]*4 if i == 1 else [low*.8]*4 if i == 0 else [tone(u.z) for u in q])
    if not near(): return
    for i in range(6):
        for k in range(i+1, 6):
            e = [v for v in sides[i] if v in sides[k]]
            if len(e) == 2: put([inner[i, e[0]], inner[i, e[1]], inner[k, e[1]], inner[k, e[0]]], [min(1.12, tone(inner[i, v].z)*1.22) for v in (e[0], e[1], e[1], e[0])])
    for v in range(8): put([inner[i, v] for i in range(6) if (i, v) in inner], [min(1.12, tone(p[v].z)*1.22)]*3)
def panel_box(c, s, m, hue, v=1., along=3, rows=1, frame_hue=STEEL, frame=ALLOY, bev=.0):
    """A box whose sides are fitted panels with fine joints between them."""
    x, y, z = c; sx, sy, sz = s; tint(min(1.08, v*1.06), hue); plated([(x+a*sx/2, y+b*sy/2, z+q*sz/2) for q in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .035, m, .78, .94)
    if far(): return
    for i in range(1, along):
        p = -sx/2+sx*i/along; tint(.42, hue); [box(m, (x+p, y+k*(sy/2+.002), z), (.022, .012, sz*.985)) for k in (-1, 1)]
    q = max(1, round(along*sy/sx))
    for i in range(1, q): p = -sy/2+sy*i/q; tint(.42, hue); [box(m, (x+k*(sx/2+.002), y+p, z), (.012, .022, sz*.985)) for k in (-1, 1)]
    for i in range(1, rows): h = z-sz/2+sz*i/rows; tint(.42, hue); [box(m, (x, y+k*(sy/2+.002), h), (sx*.99, .012, .022)) for k in (-1, 1)]; [box(m, (x+k*(sx/2+.002), y, h), (.012, sy*.99, .022)) for k in (-1, 1)]
    tint(.92, frame_hue); [bar(frame, (x+a*sx/2, y+b*sy/2, z-sz/2), (x+a*sx/2, y+b*sy/2, z+sz/2), .07) for a, b in SQUARE]
def cap_box(c, s, r, m, hue, v=1.):
    """A box with well rounded upper edges and corners."""
    x, y, z = c; hx, hy, hz = s[0]/2, s[1]/2, s[2]/2; k = 4 if near() else 2 if not far() else 1; rows = [(-hz, 0.), (hz-r, 0.)]+[(hz-r+r*math.sin(math.pi/2*i/k), r*(1-math.cos(math.pi/2*i/k))) for i in range(1, k+1)]; ring_ = []
    for h, inset in rows:
        q = r*.8; line = []
        for sx, sy, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)):
            for i in range(k+1): t = math.pi/2*(a0+i/k); line.append((x+sx*(hx-q)+(q-min(q, inset))*math.cos(t)-sx*max(0, inset-q), y+sy*(hy-q)+(q-min(q, inset))*math.sin(t)-sy*max(0, inset-q), z+h))
        ring_.append(line)
    n = len(ring_[0]); tint(v, hue); pts = [p for line in ring_ for p in line]; faces(m, pts, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(ring_)-1) for i in range(n)], True); faces(m, ring_[-1], [tuple(range(n))])
def slim_rail(pts, h=1.0, hue=SAFETY, m=COAT, posts=True):
    pts = [V(p) for p in pts]; tint(.95, hue)
    if posts: [bar(m, p, p+UP*h, .045) for p in pts]
    for a, b in zip(pts, pts[1:]): bar(m, a+UP*h, b+UP*h, .05); far() or bar(m, a+UP*h*.5, b+UP*h*.5, .035)
def arc_rail(R, z, a0, a1, h=1.0, hue=SAFETY):
    k = max(2, round(abs(a1-a0)*R/(1.15 if near() else 1.9 if not far() else 3.4))); slim_rail([(R*math.cos(a0+(a1-a0)*i/k), R*math.sin(a0+(a1-a0)*i/k), z) for i in range(k+1)], h, hue)
def ladder(a, b, z0, z1, hue=STEEL, m=ALLOY, cage=None):
    a, b = V(a), V(b); tint(.9, hue); [bar(m, p+UP*z0, p+UP*z1, .055, .04) for p in (a, b)]
    for i in range(0 if far() else int((z1-z0)/(.30 if near() else .6))): z = z0+(.30 if near() else .6)*(i+.6); bar(m, a+UP*z, b+UP*z, .03)
    if cage and near():
        o = V(cage).normalized(); c = (a+b)/2+o*.34; s = (b-a).normalized(); T_ = [math.radians(q) for q in (-100, -50, 0, 50, 100)]; hoopy = lambda z: [c+o*.36*math.cos(t)+s*.36*math.sin(t)+UP*z for t in T_]
        for i in range(max(2, int((z1-z0-2.2)/.95))): z = z0+2.2+.95*i; q = hoopy(z); tint(.95, hue); [bar(m, u, v_, .045, .02) for u, v_ in zip(q, q[1:])]
        lo, hi = hoopy(z0+2.2), hoopy(z1); [bar(m, u, v_, .025) for u, v_ in zip(lo, hi)]
def fan_case(x, y, z, r, h=.75, hue=STEEL, m=ALLOY):
    """The round housing of a roof fan with its guard; the blades are a node of their own."""
    with spot((x, y, z)):
        n = 32; tint(.95, hue); rev(m, [(0, r+.10), (.10, r+.04), (h-.06, r), (h, r+.06), (h+.03, r)], n); tint(.45, hue); rev(m, [(h+.03, r), (h+.03, r-.05), (.04, r-.05)], n); tint(.12); rev(BLACK, [(.05, r-.04), (.05, 0)], n)
        if near(): tint(.7, hue); [g.torus(m, (0, 0), h, q*r, .012, 28, 5) for q in (.35, .68)]; [bar(m, (r*math.cos(t), r*math.sin(t), h), (.1*r*math.cos(t), .1*r*math.sin(t), h), .022) for t in (math.tau*i/8 for i in range(8))]
def blades(r, k=7, hue=DARK):
    tint(.9, hue); rev(COAT, [(-.12, r*.20), (.08, r*.20), (.12, 0)], 14)
    for i in range(k): t = math.tau*i/k; c, s = math.cos(t), math.sin(t); e = V((-s, c, 0)); q = [V((c*d*r, s*d*r, 0))+e*u*w*r+UP*(u*h*r) for d, w, h in ((.18, .13, .10), (.92, .24, .07)) for u in (-1, 1)]; tint(.95, hue); faces(COAT, q, [(0, 1, 3, 2)]); faces(COAT, [v-UP*.012 for v in q], [(2, 3, 1, 0)])
def electrode(z0, z1, r=.36):
    """Screwed lengths of graphite, grey with oxide and burnt thinner toward the arc."""
    n = 24; k = max(1, round((z1-z0)/1.9)); L = (z1-z0)/k
    for i in range(k): v = .62 if i % 2 else .74; rev(BLACK, [(z0+L*i, r*(.88 if i == 0 else 1)), (z0+L*(i+1)-.02, r)], n, [[v*(.55 if i == 0 else 1)]*3, [v]*3])
    tint(1.); [rev(BLACK, [(z0+L*i-.03, r*.95), (z0+L*i-.03, r+.012), (z0+L*i+.03, r+.012), (z0+L*i+.03, r*.95)], n) for i in range(1, k) if not far()]; rev(BLACK, [(z1-.02, r), (z1, r*.93), (z1, 0)], n)
def cable(pts, r=.12, v=.55): tint(v); tube(BLACK, pts, r, 10 if near() else 6, .7)
def sag(a, b, drop, k=7): a, b = V(a), V(b); return [a.lerp(b, i/k)-UP*drop*4*(i/k)*(1-i/k) for i in range(k+1)]
def trough(x0, x1, y, z=.86, w=.92, hue=DARK, m=COAT, lining=WHITE, frames=1.6):
    """A steel launder lined with pale refractory, on concrete feet; it runs along X and is open at x1. Metal lies at height z."""
    L, c = x1-x0, (x0+x1)/2; tint(.95, hue); box(m, (c, y, .47), (L, w+.56, .10)); [box(m, (c, y+s*(w/2+.24), .80), (L, .07, .62)) for s in (-1, 1)]; [box(CERAMIC, (c, y+s*(w/2+.10), .82), (L, .20, .58)) for s in (-1, 1) if not tint(1., lining)]
    tint(.55, 'b8a48c'); box(CERAMIC, (c, y, .56), (L, w, .10)); tint(1., lining); box(CERAMIC, (x0+.11, y, .82), (.22, w+.4, .58)); tint(.95, hue); box(m, (x0-.02, y, .80), (.06, w+.56, .62))
    for i in range(0 if far() else round(L/frames)+1): x = x0+.12+(L-.24)*i/round(L/frames); tint(.80, hue); [box(m, (x, y+s*(w/2+.30), .80), (.09, .07, .66)) for s in (-1, 1)]
    k = round(L/2.4)
    for i in range(k+1): x = x0+.35+(L-.7)*i/k; tint(.8); box(CON, (x, y, .29), (.42, w+.5, .28))
