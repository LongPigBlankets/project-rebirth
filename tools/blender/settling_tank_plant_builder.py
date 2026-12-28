"""The Settling Tank, grades 1 and 2, on a 20 x 26 m plot: muddy liquid rises into a round well in the middle of a wide basin, the solids sink, a bridge that turns on the rim drags rakes
through them, and clear liquid runs over a toothed weir.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build settling_tank_plant settling_tank_plant_g2 --out assets/buildings/settling_tank_plant

After the mockups docs/plans/settling-tank-g1-mockup.jpg and -g2-mockup.jpg; where they slip, docs/plans/gauntlet/settling_tank/brief.md rules. Places come from docs/plans/settling_tank_draft.py;
heights count from the ground, the slab is 0.15 m. The other builder only names its grade. Tech Levels 2 and 4; nothing of this is in the game yet.

How it works. Dirty liquid comes in at the west edge, a pump sends it over the platform in the west into the mixing tank, where lime and flocculant run in; it goes under the basin and up through the
hollow column into the feed well. What sinks is pushed to the pit in the middle and pumped away: south to the edge, or north into the mud tank and the filter press, whose cakes leave on the belt.
What floats is pushed outwards by slanting boards into the trough at the north rim. The clear liquid falls over the weir into the channel, runs through the drop box in the east into the clear water
tank and through two sand filters to the east edge. Stale fuel and solvents take the closed drum in the south-west, the pipe along the front edge and two clay filters (G2: a plate settler before them).
Spoil and sand climb the bucket lift in the north-west, are rinsed on a shaking screen and carried out of the water by a spiral.
Moving parts: SettlingBridge with all that turns with it, about the upright axis (11, 9); SettlingWheel1 to 4 on the rim's rail; at G1 SettlingPulley; SettlingSpiral about its sloping axis.
scripts/settling_tank_model.gd moves them; TURN, HUB and the wheel's radius are the same there. In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plant_kit import *
import contactor_plant_builder as con, electrolyser_plant_builder as elec, granulator_plant_builder as gran
drumkit = liquid.tunnel.drum
WOOD = con.WOOD                                       # grey boards, made by plant_kit.grey_timber
BLEACH, WATER, FOAM, CLEAR, LIT, LAMP, GLARE, STAINS, WARM = ('Settling_'+k for k in ('Bleached', 'Water', 'Foam', 'Clear', 'Lit', 'Lamp', 'Glare', 'Stains', 'Warm'))
FOLDER = g.ROOT/'assets/buildings/settling_tank_plant'
C = (11., 9.)                                         # the middle of the basin
RB, RI, RW, FL0 = 7.5, 7.32, 6.55, 2.1                # the basin's wall outside and inside, the weir, the floor at the wall
HUB, WHEEL, TOE = 7.35, .93, .2                       # a wheel: how far along the bridge, how far beside its middle, its radius
LIQ, BELT = .65, .80                                  # heights of the openings
SPAN = 7.4                                            # half the side of the picture of the water, in metres
TWO = False
def P2(a, b): return b if TWO else a


def measure(grade):
    """The numbers and colours of a grade."""
    v = globals(); v['TWO'] = grade == 2; rim_ = P2(3.5, 3.9); v['WATER'], v['STAINS'] = (f'Settling_{k}{grade}' for k in ('Water', 'Stains'))      # a name for each grade: the game keeps one material per name, and one grade would wear the other's picture
    v.update(RIM=rim_, WL=rim_-.3, CH=rim_-.55, DK=rim_+.7, SB=P2(6.1, 5.05), RF=P2(1.25, 1.9), XW=P2(17.7, 17.75), DRUM=P2(4.5, 5.7), TOP=P2(6.95, 10.95),
             BLU=P2('85999f', 'a7a9a7'), GRN=P2('879578', 'a7a9a7'), CRM=P2('b6a988', 'b6ad9b'), SLT=P2('657b83', '8f9294'), GRY=P2('959489', 'a4a6a3'), SAND=P2('a79774', 'b6ad9b'),
             PIPE=P2('8f938f', STEELP), DARK=P2('4a433c', '2d3235'), MOT=P2('66796a', '3d4346'), YEL=P2('5b4a3b', 'd49d1f'), HALL=P2('a2a49d', 'aea99c'), WHITE_='f0eadc')
    gran.TWO = False; gran.MOT, gran.DARK, gran.CLEAR, gran.LIT, gran.LAMP, gran.GLARE = MOT, DARK, CLEAR, LIT, LAMP, GLARE; gran.lean()
    for k in ('bar', 'fan', 'bolts', 'fence', 'ladder', 'handwheel', 'collar', 'joints', 'motor_up', 'motor_on', 'relief'): v[k] = vars(gran)[k]
    for m in (gran, liquid, ref, towers): m.RAIL = YEL
    v['RAIL'] = YEL; liquid.BRICKHUE = (.60, .74, .80)
    if not TWO:
        towers.tube = worn_tube; v['collar'] = gran.collar = iron_collar
        for m in (liquid, gas, ref, towers): m.collar = iron_collar
def FLO(r): return FL0-(RI-r)*.135 if r > 1. else .62
def on(r, a, z): return V((C[0]+r*math.cos(math.radians(a)), C[1]+r*math.sin(math.radians(a)), z))      # a place in the basin; the angle in degrees, 0 = east, 90 = north


# ------------------------------------------------------------------ shapes of this file
def worn_tube(m, pts, r, n=12, bend=None, cap=True):
    """plant_kit.old_tube with longer pieces and fewer sides: this plot has some 200 m of pipe."""
    if m != PAINT: return plain_tube(m, pts, r, n, bend)
    line = liquid.fillet([V(p) for p in pts], bend or r*2.2, 4 if near() else 2 if not far() else 1); corners = [V(p) for p in pts]; step = .55 if near() else 1.4 if not far() else 9.; fine = [line[0]]
    for a, b in zip(line, line[1:]): k = max(1, round((b-a).length/step)); fine += [a.lerp(b, i/k) for i in range(1, k+1)]
    n = (12 if r > .13 else 9 if r > .06 else 6) if near() else (7 if r > .13 else 5) if not far() else 4; e = random.Random(round(sum(sum(p) for p in line)*100)); s0, s1 = e.random(), e.random(); d = [(b-a).normalized() for a, b in zip(fine, fine[1:])]; along = [d[0]]+[(a+b).normalized() for a, b in zip(d, d[1:])]+[d[-1]]
    x = (V((0, 0, 1)) if abs(d[0].z) < .9 else V((1, 0, 0))).cross(d[0]).normalized(); P_, K, U, L = [], [], [], 0.; base = TINT[:]; at = PLACE[-1].to_3x3()
    for i, (p, t) in enumerate(zip(fine, along)):
        L += (p-fine[i-1]).length if i else 0; x = (x-t*x.dot(t)).normalized(); y = t.cross(x); joint = min((p-c).length for c in corners); rust = .60*max(0, 1-joint/(r*1.6+.15))
        for j in range(n+1): a = math.tau*j/n; w = x*math.cos(a)+y*math.sin(a); P_.append(p+w*r); up = (at @ w).z; q = blend(base, STAIN, min(.75, (rust+.45*max(0, -up)+.05)*e.uniform(.4, 1.2))); K.append([c*(.70+.30*max(-.6, up)) for c in q]); U.append((a*r*.5+s0, L*.5+s1))
    w = n+1; faces(PAINT, P_, [(i*w+j, i*w+j+1, (i+1)*w+j+1, (i+1)*w+j) for i in range(len(fine)-1) for j in range(n)], True, K, U)
    if cap and not far(): faces(PAINT, P_[:n], [tuple(range(n))[::-1]], False, K[:n]); faces(PAINT, P_[-w:-1], [tuple(range(n))], False, K[-w:-1])
def iron_collar(p, d, r, hue=None, wide=1.42, t=.07):
    if far() or (r < .12 and not near()): return
    keep = TINT[:]
    with spot(p, d): tint(.62); rev(RUST, [(-t, r*.98), (-t, r*wide), (t, r*wide), (t, r*.98)], 14 if r > .12 else 10)
    TINT[:] = keep
iron_collar = liquid.fitting(iron_collar)
def dark(v=.62):
    """Dark iron at G1, dark enamelled steel at G2: sets the tint, returns the material."""
    tint(v) if not TWO else tint(v+.25, DARK); return RUST if not TWO else COAT
def bare(v=.85): tint(v, 'b9b6ab' if not TWO else STEELP); return ZINC                                        # worn or turned steel
def pipe_(pts, r, ends=(True, True), bend=None, hue=None):
    """A pipe with flanges. From far away the kit leaves out the thin ones; here they stay as square runs, for their valves and posts would stand about alone."""
    run(pts, r, hue or PIPE, ends, bend)
    if far() and .055 < r <= .13: tint(P2(.72, .62), hue or PIPE); [bar(PAINT if not TWO else COAT, a, b, r*1.8) for a, b in zip(pts, pts[1:])]
def girder(a, b, w=.2, h=None, v=.85, feet=False):
    """A squared timber at G1, dark steel at G2."""
    if TWO: bar(dark(.55), a, b, w*.9, (h or w)*.9)
    else: con.beam(a, b, w, h, v)
def post(x, y, z0, z1, w=.2, v=.85):
    girder((x, y, z0), (x, y, z1), w, None, v)
    if z0 <= T+.01 and not far(): box(dark(.5), (x, y, T+.03), (w*1.9, w*1.9, .06))
def iron_post(x, y, z1, w=.11, z0=T):
    bar(dark(.58), (x, y, z0), (x, y, z1), w)
    if near() and z0 <= T+.01: box(dark(.5), (x, y, T+.03), (w*2.2, w*2.2, .06))
def block_(x, y, z, w=.32, d=.24):                    # a low block under a pipe
    if z < T+.04: return
    tint(.60); block(x-w/2, x+w/2, y-d/2, y+d/2, T, z, CON)
def arm(a, b, w=.05): far() or bar(dark(.5), a, b, w)
def props(places, r):
    """Posts with a clamp under a pipe of radius `r`; the places are points on its middle line."""
    for x, y, z in places: iron_post(x, y, z-r+.01, .10); far() or box(dark(.5), (x, y, z-r*.55), (r*2.3, r*2.3, .06))
def deck(x0, x1, y0, y1, z, along, n, seed=1, v=.9):
    """A floor of boards at G1, of steel grating at G2."""
    if TWO: return gran.grating(x0, x1, y0, y1, z)
    e = random.Random(seed); n = n if near() else n//2 if not far() else max(2, n//6); lo, hi = (y0, y1) if along == 'x' else (x0, x1)
    for i in range(n): a, b = lo+(hi-lo)*(i+.03)/n, lo+(hi-lo)*(i+.97)/n; q = [e.uniform(-.03, .02) for _ in (0, 1)]; u = e.uniform(-.006, .006); con.plank(*((x0+q[0], x1+q[1], a, b) if along == 'x' else (a, b, y0+q[0], y1+q[1])), z-.09, z+u, along, v*e.uniform(.72, 1.16), e)
def rails(pts):
    """Timber rails at G1, yellow tubes at G2, 1.1 m high."""
    if TWO: return fence(pts)
    pts = [V(p) for p in pts]; out = []; e = random.Random(round(pts[0].x*31+pts[0].y*7))
    for a, b in zip(pts, pts[1:]): n = max(1, round((b-a).length/(1.7 if not far() else 3.4))); out += [a.lerp(b, i/n) for i in range(n)]
    out.append(pts[-1]); w = .075 if not far() else .10; [con.beam(a+UP*h, b+UP*h, w*.8, w, .50, e) for a, b in zip(pts, pts[1:]) for h in ((1.06, .55) if not far() else (1.06,))]; [con.beam(p, p+UP*1.10, w, None, .46, e) for p in out]
def steps_(x, y, z0, z1, out, hold=()):
    """A ladder whose climber stands on the side `out` of it: dark iron or yellow. `hold` lists its brackets: (height, how far back they reach)."""
    u = V((*out, 0)); s = V((-u.y, u.x, 0))*.23; p = V((x, y, 0)); m, h = (RUST, None) if not TWO else (COAT, YEL); hue = lambda v: tint(v) if not h else tint(1., h); hue(.52)
    if far(): return [bar(m, p+s*q+UP*z0, p+s*q+UP*z1, .075) for q in (-1, 1)]
    [bar(m, p+s*q+UP*z0, p+s*q+UP*z1, .055, .045) for q in (-1, 1)]; n = int((z1-z0-.1)/.3); k = 1 if near() else 2; [rod(m, p-s+UP*(z0+.3*(i+.8)), p+s+UP*(z0+.3*(i+.8)), .034) for i in range(0, n, k)]
    dark(.5); [rod(RUST if not TWO else COAT, p+s*q+UP*z, p+s*q-u*b+UP*z, .045) for z, b in hold for q in (-1, 1)]
def wheel_(r, t=.02): handwheel(r, 4, RUST if not TWO else PAINT, t)
def gate(p, d, r, away=UP):
    """A valve in a pipe of radius `r` that runs along `d`: a cast body between two flanges, a stem and a hand wheel."""
    p, d, away = V(p), V(d).normalized(), V(away); q = r*1.75; L = max(.16, r*1.7); w = r*1.2
    if far(): return box(dark(.6), p, (q*1.8, q*1.8, q*1.8))
    with spot(p, d): m = dark(.62); rev(m, [(-L, r), (-L, q), (-L+.05, q), (-L+.05, w), (-L*.35, w*1.4), (L*.35, w*1.4), (L-.05, w), (L-.05, q), (L, q), (L, r)], 12); near() and r > .11 and [bolts(s*(L-.055), q*.84, 10, .035, None, 0., -s) for s in (-1, 1)]
    h = max(.30, w*1.6+.16); m = dark(.55); bar(m, p, p+away*w*1.75, w*1.3); rod(ZINC, p+away*w, p+away*h, .045)
    with spot(p+away*h, away): tint(.50, None if not TWO else '9b9d9c'); wheel_(max(.13, r*1.15))
gate = liquid.fitting(gate)
def check(p, d, r):
    """A non-return valve: a thick round body with a small lid on top."""
    with spot(p, d): rev(dark(.66), [(-.16, r), (-.16, r*1.8), (-.10, r*1.8), (-.08, r*1.5), (.08, r*1.5), (.10, r*1.8), (.16, r*1.8), (.16, r)], 12)
    if not far(): u = V((0, 0, 1)) if abs(V(d).z) < .5 else V((0, -1, 0)); p = V(p); bar(dark(.5), p+u*r, p+u*(r*1.5+.09), r*1.3)
check = liquid.fitting(check)
def pump(p, d, hue=None, L=.34):
    """A pump in the line: a round casing between two flanges, a foot below, the motor upright on top."""
    p, d = V(p), V(d).normalized(); m = dark(.70)
    with here(*p): rev(m, [(-.26, 0), (-.26, .17), (-.20, .25), (.12, .25), (.17, .18), (.36, .18)], 16)
    with spot(p, d): rev(dark(.62), [(-L, .12), (-L, .22), (-L+.06, .22), (-L+.06, .15), (L-.06, .15), (L-.06, .22), (L, .22), (L, .12)], 14)
    motor_up((p.x, p.y), p.z+.36, .185, .62, hue or MOT)
    if not far(): iron_post(p.x, p.y, p.z-.24, .16); tint(.62); block(p.x-.30, p.x+.30, p.y-.26, p.y+.26, T, T+.12, CON)
pump = liquid.fitting(pump)
def motor(p, d, r, L, hue=None):
    """A lying motor whose shaft end is at `p`; it reaches `L` along `d`."""
    with spot(p, d): motor_up((0, 0), 0., r, L, hue or MOT); far() or rod(ZINC, (0, 0, -.14), (0, 0, .02), r*.5)
def stirrer(x, y, z, r=.19, L=.62, w=.34):
    """The drive on a tank's lid: a beam across, a gearbox, an upright motor."""
    far() or bar(dark(.55), (x-w, y, z+.05), (x+w, y, z+.05), .20, .10)
    with here(x, y, z+.10): rev(dark(.65), [(0, r*1.5), (.05, r*1.5), (.05, r*1.15), (.20, r*1.05), (.20, 0)], 12)
    motor_up((x, y), z+.28, r, L-.10, MOT)
def hatch_(x, y, z, r=.24):
    if far(): return
    with here(x, y, z): rev(dark(.52), [(-.04, r), (.05, r), (.07, r*.8), (.07, 0)], 14); near() and (bar(dark(.4), (-r*.6, 0, .10), (r*.6, 0, .10), .03), [rod(RUST if not TWO else COAT, (s*r*.6, 0, .05), (s*r*.6, 0, .10), .03) for s in (-1, 1)])
def lid_on_wall(p, d, r=.24):
    """A bolted manhole in a round wall."""
    if far(): return
    with spot(p, d): rev(dark(.62), [(-.10, r*.86), (.06, r*.86), (.06, r*1.12), (.10, r*1.12), (.13, r*.9), (.13, 0)], 16); near() and bolts(.105, r*1.0, 10, .035)
def ring_(r, z0, z1, out, m, n=48): rev(m, [(z0, r-.01), (z0, r+out), (z1, r+out), (z1, r-.01)], n)


# ------------------------------------------------------------------ G1: old plates bent to a round
def course(r, z0, z1, hues, seed, runs=(), plates_=6, rivets=4, m=None):
    """One course of old plates, each with its own hue, shade and chips, stained along its edges; `plates_` is their number or the angles (radians) at which they meet. Returns the paint at an angle."""
    e = random.Random(seed); A_ = plates_ if isinstance(plates_, (list, tuple)) else [e.uniform(0, 1)+math.tau*i/plates_ for i in range(plates_)]; A_ = list(A_)+[A_[0]+math.tau]; B_ = []; m = m or PAINT; last = None
    for a0, a1 in zip(A_, A_[1:]):
        w = (a1-a0)*r; n = max(3, round(w/.42)) if near() else max(2, round(w/.9)) if not far() else max(1, round((a1-a0)/.45)); X = [0]+[.5/n+(1-1./n)*i/(n-1) for i in range(n)]+[1] if near() else [i/n for i in range(n+1)]; X = [0, .035, *X[2:-2], .965, 1] if near() and len(X) > 4 else X; Z = (0, .07, .35, .65, .93, 1) if near() else (0, .5, 1) if not far() else (0, 1)
        h = e.choice([q for q in hues if q != last] or hues); last = h; base = lin(h, e.uniform(.80, 1.08)); B_.append(base); u, q = e.random(), e.random(); dirty = e.uniform(.55, 1.); P_, K, U = [], [], []
        for j, t in enumerate(Z):
            for i, s in enumerate(X): a, z = a0+(a1-a0)*s, z0+(z1-z0)*t; edge = i in (0, len(X)-1) or j in (0, len(Z)-1); P_.append(polar(r, a, z)); k = e.uniform(.35, .8)*dirty if edge and not far() else e.uniform(0, .16)*dirty; K.append(towers.weather(blend(base, STAIN, k), a, z, r, runs)); U.append(((a-a0)*r*.42+u, 1-q+(z-z0)*.42))
        w = len(X); faces(m, P_, [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(len(Z)-1) for i in range(w-1)], True, K, U)
        if near() and rivets: tint(.42, h); bar(PAINT, polar(r+.004, a0, z0), polar(r+.004, a0, z1), .08, .025); tint(.42); gran.heads([(polar(r+.018, a0, z0+(z1-z0)*(k+.5)/rivets), polar(1, a0), UP) for k in range(rivets)], .05, RUST)
    return lambda a: B_[max(i for i in range(len(B_)) if A_[i] <= A_[0]+(a-A_[0]) % math.tau+1e-9)]
def old_tank(r, zs, hues, seed, hoop_=.09, plates_=5, most=1., n=36):
    """An upright vessel of old plates round the local axis: courses between the heights `zs`, an iron hoop at each of them and rust that runs down from it."""
    runs = con.runs_(r, zs[1:], seed, round(9*r)); out = []
    for i, (a, b) in enumerate(zip(zs, zs[1:])): out.append(course(r, a, b, hues if isinstance(hues[0], str) else hues[i % len(hues)], seed+i, runs, plates_)); elec.drips1(r+.004, b-hoop_*.5, round(15*r), seed+40+i, out[-1], min(most, b-a))
    for i, z in enumerate(zs): dark(.58); ring_(r, z-(hoop_*.5 if 0 < i < len(zs)-1 else hoop_ if i else 0), z+(hoop_*.5 if 0 < i < len(zs)-1 else 0 if i else hoop_), .045, RUST, n)
def board_lid(r, z, rise, seed, neck=.16, v=.8, k=26):
    """A low cone of boards with an iron cap; every board has a shade of its own."""
    e = random.Random(seed); k = k if near() else k//2 if not far() else 10
    for i in range(k): a0, a1 = math.tau*(i+.02)/k, math.tau*(i+.98)/k; q = r+e.uniform(-.025, .02); con.wood(v*e.uniform(.66, 1.25), e); con.board([polar(s, a, h+up) for up in (0, .05) for s, a, h in ((q, a0, z), (q, a1, z), (neck, a1, z+rise), (neck, a0, z+rise))], polar(1, (a0+a1)/2)-UP*(rise/(r-neck)))
    m = dark(.6); rev(m, [(z+rise-.02, neck+.12), (z+rise+.06, neck+.12), (z+rise+.09, 0)], 14); tint(.1); rev(BLACK, [(z+.005, r-.08), (z+.005, 0)], k)
def gore_lid(r, z, rise, hue, seed, k=8, neck=.02, bow=1., rust=.6, deep=(3, 3)):
    """A round lid of sheets, flat or domed, brown along every joint and in blots. Returns the height of its middle."""
    e = random.Random(seed); H, M = deep if near() else (2, 2) if not far() else (1, 2); prof = [(r+(neck-r)*t/M, z+rise*(math.sin(math.pi/2*t/M) if bow < 1 else t/M)) for t in range(M+1)] if bow == 1 else [(max(neck, r*math.cos(math.pi/2*t/M)), z+rise*math.sin(math.pi/2*t/M)) for t in range(M+1)]
    for q in range(k):
        base = lin(hue, e.uniform(.72, 1.10)); a0 = math.tau*q/k; u, w = e.random(), e.random(); P_, K, U = [], [], []
        for j, (s, h) in enumerate(prof):
            for i in range(H+1): a = a0+math.tau*i/H/k; P_.append(polar(s, a, h)); K.append(blend(base, STAIN, 0 if far() else min(.85, rust*(e.uniform(.5, 1.2) if i in (0, H) or j == 0 else e.random()**2)))); U.append((u+s*math.cos(a-a0)*.42, w+s*math.sin(a-a0)*.42))
        faces(PAINT, P_, [(j*(H+1)+i, j*(H+1)+i+1, (j+1)*(H+1)+i+1, (j+1)*(H+1)+i) for j in range(M) for i in range(H)], bow != 1, K, U)
        if near(): tint(.42, hue); [rod(PAINT, polar(prof[j][0], a0, prof[j][1]+.008), polar(prof[j+1][0], a0, prof[j+1][1]+.008), .05, .02) for j in range(M)]
    if neck < .03 and not far(): t = prof[-1][1]; rev(dark(.5), [(t-.03, .06), (t+.022, .06), (t+.022, 0)], 8)      # the plate over the middle, where the sheets meet
    return prof[-1][1]
def staves_(r, z0, z1, hoops, seed=3, k=30):
    """A wooden tank: upright staves of many shades, damp at the foot, and iron hoops."""
    e = random.Random(seed); k = k if near() else k//2+3 if not far() else 12
    for i in range(k):
        a0, a1 = math.tau*(i+.02)/k, math.tau*(i+.98)/k; o = r+e.uniform(-.012, .012); v = e.uniform(.62, 1.20); w = e.uniform(-.06, .06); q = (.72*(1+w), .72, .84*(1-w)); zs = [z0, z0+(z1-z0)*.3, z1]
        faces(WOOD, [polar(o, a, z) for z in zs for a in (a0, a1)], [(0, 1, 3, 2), (2, 3, 5, 4)], False, [[c*v*s for c in q] for s in (.52, .82, 1.) for _ in (0, 1)], [(b*.17+i*.37, z*.55+i*.21) for z in zs for b in (0, 1)])
    tint(.1); rev(BLACK, [(z0, 0), (z0, r-.03), (z1, r-.03)], k)
    for i in range(hoops): z = z0+.16+(z1-z0-.34)*i/(hoops-1); dark(e.uniform(.45, .62)); ring_(r, z-.045, z+.045, .035, RUST, 30)


# ------------------------------------------------------------------ G2: smooth vessels
def brushed(r, z, v=1., turn=.6, hue=STEEL):
    """A flat round lid of brushed steel: light and dark lie in it like the hands of a clock."""
    n = 40 if near() else 24 if not far() else 12; c = lin(hue, v); f = lambda a: .50+.55*max(0, math.cos(2*(a-turn)))**10+.30*max(0, math.cos(2*(a-turn-1.1)))**14-.14*max(0, math.cos(2*(a-turn+.6)))**6
    P_ = [polar(q, math.tau*i/n, z) for q in (r, r*.03) for i in range(n)]; faces(COAT, P_, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n, 2*n))], False, [[x*f(math.tau*i/n) for x in c] for _ in (0, 1) for i in range(n)])
def smooth_tank(r, z0, z1, hue, n=2, seed=1, band=None, rise=None, hoops=(), foot=True, v=1.):
    """An upright vessel round the local axis: steel or enamel, a flat lid or (with `rise`) a round one, a dark band, thin hoops."""
    shiny = hue == STEELP; wall(r, z0, z1, hue, n, seed, None, None, v); s = 40
    if foot and not far(): tint(.7); rev(CON, [(T, r+.14), (max(T+.06, z0), r+.14), (max(T+.06, z0), r-.1)], 32)
    if rise: top = dome(r, z1, rise, .10, hue, 44, v)
    else:
        if shiny: bright([(z1-.03, r), (z1-.03, r+.04), (z1+.03, r+.04), (z1+.05, r-.02)], None, .9, s); brushed(r-.01, z1+.05)
        else: lid([(z1-.02, r), (z1+.05, r+.0), (z1+.10, r-.05), (z1+.105, 0)], hue, 44, v)
        top = z1+(.05 if shiny else .105)
    if band: stripe(r, *band, DARK, 44)
    for z in hoops if not far() else (): tint(.62, STEELP); ring_(r, z-.03, z+.03, .03, ZINC, s)
    return top


# ------------------------------------------------------------------ the pictures of the water and of the wet slab
def write_rgba(path, a):
    import struct, zlib
    import numpy as np
    a = (np.clip(a, 0, 1)*255+.5).astype(np.uint8); h, w = a.shape[:2]; raw = b''.join(b'\0'+a[i].tobytes() for i in range(h)); part = lambda k, d: struct.pack('>I', len(d))+k+d+struct.pack('>I', zlib.crc32(k+d))
    Path(path).write_bytes(b'\x89PNG\r\n\x1a\n'+part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))+part(b'IDAT', zlib.compress(raw, 9))+part(b'IEND', b''))
def noise(n, m, cells, seed, more=3): return grain(n, m, cells, max(1, round(cells*m/n)), seed, more)
def rgb(h):
    import numpy as np
    return np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
def ramp(t, stops):
    """Colours along `t`: a list of (place, colour), softly joined."""
    import numpy as np
    return np.stack([np.interp(t, [p for p, _ in stops], [rgb(c)[k] for _, c in stops]) for k in range(3)], -1)
def ndwarp(a, dx, dy):
    """The picture `a` with every point fetched from `dx`, `dy` metres beside it."""
    import numpy as np
    n = a.shape[0]; k = n/2/SPAN; j, i = np.mgrid[0:n, 0:n]; return a[np.clip(j+dy*k, 0, n-1).astype(int), np.clip(i+dx*k, 0, n-1).astype(int)]
def paint_water(path, bumps, gleam, two):
    """Mud that wells up in the middle and thins out: its border is torn by slow swirls, so that no ring shows. Outside the weir lies the channel, paler, with foam where the water falls into it.
    The fourth channel says how dense it is: the mud hides the floor, the clear water shows what stands below.
    `gleam` is its roughness: dull as a whole and wet only on the crests, or the whole basin turns white when one looks towards the sun."""
    import numpy as np
    n = 1024; q = (np.arange(n)+.5)/n*2*SPAN-SPAN; x, y = np.meshgrid(q, -q); r = np.hypot(x, y); N = lambda c, s, m=3: (noise(n, n, c, s, m)-.5)*2
    swirl = 1.7*N(3, 11)+.95*N(6, 21)+.35*N(13, 31); reach = r+swirl*np.clip(r/2.2, .25, 1.)*(.62 if two else 1.)
    if two: A = ramp(reach, [(0, '6e5a37'), (1.6, '685534'), (3.0, '5b4c30'), (4.3, '4c442d'), (5.2, '3e3c29'), (6.2, '333627')])
    else: A = ramp(reach, [(0, '6d532c'), (1.6, '674f2b'), (3.0, '564628'), (4.1, '463d25'), (5.1, '363520'), (6.1, '27291a'), (7.2, '1e2217')])
    billow = np.clip(1-np.abs(N(5, 41, 4))*2.6, 0, 1)**2*np.clip(1.25-reach/4.6, 0, 1); A = A+billow[..., None]*np.array([.085, .066, .034]); dull = np.clip(N(4, 51, 4)*1.5, 0, 1)*np.clip(1.3-reach/5.4, 0, 1); A = A*(1-.26*dull[..., None])      # light folds of mud and darker hollows between them
    ring = np.clip((r-(5.0 if two else 6.35))/.12, 0, 1)*np.clip((6.62-r)/.1, 0, 1)
    if two: B = ramp(r+.35*N(9, 61), [(5.0, '232a1b'), (5.6, '192316'), (6.3, '131d14'), (7., '1b261d')]); A = A*(1-ring[..., None])+B*ring[..., None]
    out = np.clip((r-6.56)/.06, 0, 1); D = ramp(r+.10*N(16, 71), [(6.55, '4a564f'), (6.8, '32403b'), (7.1, '2a3834'), (7.35, '1f2a27')] if two else [(6.55, '4b5248'), (6.8, '30382f'), (7.1, '282f27'), (7.35, '1b211c')]); A = A*(1-out[..., None])+D*out[..., None]
    small = np.clip((r-2.5)/3.5, 0, 1); bend = lambda c, seed, m, by: ndwarp(N(c, seed, m), by*N(4, seed+1), by*N(4, seed+2))      # ripples: noise bent by slower noise, larger in the middle, with no wave that repeats
    H = .62*bend(9, 81, 2, .9)+.46*bend(19, 91, 2, .6)+.34*(.4+.6*small)*bend(37, 101, 2, .35)+.20*small*N(66, 171, 2); H = np.clip(H*1.5, -1, 1)*(.7+.45*noise(n, n, 5, 101))
    channel = .55*bend(26, 181, 2, .5)+.5*N(48, 191, 2); H = H*(1-out)+np.clip(channel*1.4, -1, 1)*out
    crest = np.clip((H-.42)/.5, 0, 1)**1.6*(.35+.65*np.clip(N(7, 111)*1.6+.3, 0, 1)); trough_ = np.clip((-H-.35)/.6, 0, 1); light = np.array([.86, .90, .84]); k = (.09+.05*np.clip(r/6, 0, 1))[..., None]; A = A*(1-crest[..., None]*k)+light*crest[..., None]*k; A = A*(1-.16*trough_[..., None])
    vein = lambda c, seed, sharp: np.clip(1-np.abs(ndwarp(noise(n, n, c, seed, 3)-.5, .22*N(4, seed+1), .22*N(4, seed+2)))*sharp, 0, 1)      # thin bright lines where currents meet, long and never closed
    thin = (.6*vein(8, 141, 13)**2+.4*vein(15, 151, 11)**2)*np.clip(N(5, 161)*1.7+.25, 0, 1)*(1-out)*(1-.55*ring); A = A*(1+.20*thin[..., None])+np.array([.026, .024, .018])*thin[..., None]
    foam = out*np.clip((6.82-r+.10*N(40, 121, 2))/.22, 0, 1)*np.clip((noise(n, n, 70, 131, 2)-.44)*4.5, 0, 1); A = A*(1-.55*foam[..., None])+np.array([.66, .69, .65])*.55*foam[..., None]
    thick = np.interp(reach, [0, 3.2, 4.6, 5.8, 7.], [.985, .97, .93, .86, .80] if not two else [.985, .98, .97, .96, .95]); thick = thick*(1-ring)+ring*(.60 if two else .74); thick = thick*(1-out)+.90*out; thick = np.clip(thick+.25*foam+.10*crest, 0, 1)
    write_rgba(path, np.concatenate([np.clip(A, 0, 1), thick[..., None]], -1)); gx, gy = (np.roll(H, -1, 1)-np.roll(H, 1, 1))*n*.0032, (np.roll(H, -1, 0)-np.roll(H, 1, 0))*n*.0032; gx, gy = np.clip(gx, -.5, .5), np.clip(gy, -.5, .5); m = np.stack([-gx, gy, np.ones_like(gx)], -1); write_png(bumps, m/np.linalg.norm(m, axis=-1, keepdims=True)*.5+.5)
    wet = np.clip(np.clip((H-.12)/.6, 0, 1)**1.3*(.30+.70*np.clip(N(6, 191)*1.6+.45, 0, 1))+.55*thin, 0, 1); R = .74-.36*wet; write_png(gleam, np.stack([np.ones_like(R), R, np.zeros_like(R)], -1))
def paint_stains(path, two):
    """What lies on the slab: at G1 wet mud with torn edges round pumps, piers and the washing place, at G2 a few faint damp patches."""
    import numpy as np
    h, w = 1040, 800; x, y = np.meshgrid((np.arange(w)+.5)/w*20, 26-(np.arange(h)+.5)/h*26); f = noise(h, w, 13, 5, 4); fine = noise(h, w, 52, 15, 3); near_ = lambda p, r: np.exp(-((x-p[0])**2+(y-p[1])**2)/r**2)
    much = sum(k*near_(p, r) for p, r, k in (((1.4, 3.2), 1.8, .8), ((4.2, 2.6), 2.2, .7), ((6.4, 1.5), 1.6, .6), ((11., 1.4), 2.2, 1.), ((8.4, 1.3), 1.6, .5), ((14., 2.6), 2.2, .7), ((18.6, 2.4), 2., .8), ((18.8, 6.8), 2.2, .7), ((17.2, 13.8), 2.6, .8), ((18.4, 18.2), 2.4, .9), ((11.2, 17.2), 2.4, 1.), ((7.4, 19.), 2.8, .9),
                                             ((4., 22.), 2.8, 1.), ((9., 23.4), 3., .8), ((16.6, 21.4), 2.6, .7), ((18.2, 24.4), 2.2, .7), ((1.6, 17.6), 2., .6), ((3.6, 12.), 1.6, .7), ((11., 9.), 5., .9))); level = .572-.12*np.clip(much, 0, 1.5) if not two else .665-.09*np.clip(much, 0, 1.5)
    k = f*.72+fine*.28; wet = np.clip((k-level)*(44 if not two else 9), 0, 1); thick = np.clip((k-level-.035)*14, 0, 1); A = ramp(np.clip((k-level)*7, 0, 1), [(0, '6f5437'), (.35, '5f452b'), (.7, '45321f'), (1, '2a2017')] if not two else [(0, '55503f'), (1, '453f35')]); A = A*(.88+.24*fine[..., None])
    alpha = wet*(.66+.30*thick) if not two else wet*.30; b = np.minimum.reduce([x, 20-x, y, 26-y]); write_rgba(path, np.concatenate([A, (alpha*np.clip(b/.10, 0, 1))[..., None]], -1))
def bleach(path):
    """The stores' timber, sun-bleached: the same grain, much lighter and nearly grey."""
    import numpy as np
    q = bpy.data.images.load(str(g.ROOT/'assets/buildings/storage/timber_storage_Storage_Timber_Color.png'), check_existing=True); w, h = q.size; a = np.empty(w*h*4, np.float32); q.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3]; a = a[:h//2*2, :w//2*2]; a = (a[::2, ::2]+a[1::2, ::2]+a[::2, 1::2]+a[1::2, 1::2])/4
    v = a.mean(-1); v = np.clip(v/v.mean(), .3, 1.6)**.85; write_png(path, np.clip(v[..., None]*np.array([.70, .655, .585]), 0, .95))
def finishes_():
    """Water, wet slab and bleached timber have pictures of their own, which lie beside the models; clear glass and what is lit behind it."""
    FOLDER.mkdir(parents=True, exist_ok=True); grey_timber(WOOD); k = f'g{P2(1, 2)}'; W_ = [f'settling_water_{k}', f'settling_ripples_{k}', f'settling_gleam_{k}']; S_ = f'settling_slab_{k}'; F = lambda n: FOLDER/(n+'.png')
    all(F(n).exists() for n in W_) or paint_water(*map(F, W_), TWO); F(S_).exists() or paint_stains(F(S_), TWO)
    def make(name, colour, metal=0., rough=.5, light=None, alpha=None): m = drumkit.material(name, colour, light); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; b.inputs['Alpha'].default_value = alpha or 1.; m.surface_render_method = 'BLENDED' if alpha else 'DITHERED'; return m, m.node_tree, b
    def picture(t, b, name): q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(FOLDER, name); t.links.new(q.outputs['Color'], b.inputs['Base Color']); t.links.new(q.outputs['Alpha'], b.inputs['Alpha'])
    m, t, b = make(WATER, (1, 1, 1), 0., .50, None, .9); picture(t, b, W_[0]); q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(FOLDER, W_[1], 'Non-Color'); n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(q.outputs['Color'], n.inputs['Color']); t.links.new(n.outputs['Normal'], b.inputs['Normal'])
    q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(FOLDER, W_[2], 'Non-Color'); n = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(q.outputs['Color'], n.inputs['Color']); t.links.new(n.outputs['Green'], b.inputs['Roughness'])
    m, t, b = make(STAINS, (1, 1, 1), 0., P2(.60, .5), None, .9); picture(t, b, S_); make(FOAM, (1, 1, 1), 0., .45)
    make(CLEAR, (.13, .16, .165), 0., .06, None, .10); make(GLARE, (.92, .96, .97), 0., .5, (.10, .11, .11), .05); make(LIT, (.62, .64, .60), 0., .8, (.17, .17, .145)); make(LAMP, (1, 1, 1), 0., .6, (1., .97, .82)); make(WARM, (.80, .77, .66), 0., .8, (.30, .27, .17))
    if not TWO:
        n = 'settling_bleached_timber'; F(n).exists() or bleach(F(n)); m = bpy.data.materials[WOOD].copy(); m.name = BLEACH
        for q in m.node_tree.nodes:
            if q.type == 'TEX_IMAGE' and 'Color' in q.image.name: q.image = plant_picture(FOLDER, n)


# ------------------------------------------------------------------ the basin: what stands still
def slab():
    ground([((11., 9.), 6.5, .5), ((1.4, 3.), 2., .5), ((11., 1.4), 2., .6), ((4., 22.), 3.5, .5), ((9., 21.), 4., .45), ((18.6, 2.), 2., .5), ((17., 15.), 3., .35), ((7., 18.), 2.4, .5)]); tint(1.); z = T+.012
    faces(STAINS, [(.02, .02, z), (19.98, .02, z), (19.98, 25.98, z), (.02, 25.98, z)], [(0, 1, 2, 3)], False, [[1.]*3]*4, [(0, 0), (1, 0), (1, 1), (0, 1)])
def piers():
    """Twelve outer and eight inner piers under the raised basin: old brick or concrete."""
    for k in range(12):
        a = math.radians(15+30*k); p = polar(7.08, a)
        with here(C[0]+p.x, C[1]+p.y, 0, a): brickwork(-.32, .32, -.42, .42, T, 1.96, 30+k, (), .5, 'T') if not TWO else gran.plinth(-.50, .16, -.5, .5, 1.96, .62)
        if not TWO and not far():
            with here(C[0]+p.x, C[1]+p.y, 0, a): tint(.5); block(-.36, .33, -.46, .46, 1.90, 1.975, CON)
    for k in range(8):
        p = on(3.6, 45*(k+.5), 0)
        if TWO: tint(.55); block(p.x-.22, p.x+.22, p.y-.22, p.y+.22, T, FLO(3.6)-.06, CON)
        else: brickwork(p.x-.22, p.x+.22, p.y-.22, p.y+.22, T, FLO(3.6)-.06, 50+k, (), .5, 'T')
def basin():
    """The bowl: its wall, the sloping floor with the pit in the middle, the rail for the bridge's wheels, the channel behind the weir."""
    with here(*C):
        m = dark(.40) if not TWO else (tint(.5), CON)[1]; rev(m, [(.5, 0), (.5, 1.), (.58, 1.), (FLO(1.05)-.12, 1.08), (FL0-.12, RB-.01)], 40); mud_ = [lin(h, .9) for h in ('3f3626', '45392a', '3a3428', '3a3428')]
        rev(COAT, [(FL0, RI), (FLO(3.5), 3.5), (FLO(1.001), 1.), (.62, .92), (.62, 0)], 40, [lin('39443c', .8)]+mud_); S_ = 72
        if TWO: panel_wall(); tint(.62); ring_(RB, FL0-.16, FL0+.02, .16, CON, S_); tint(.62, 'b9bdb8'); rev(CON, [(RIM-.02, RI), (FL0, RI)], S_); bright([(RIM-.32, RB), (RIM-.32, RB+.13), (RIM-.05, RB+.13), (RIM-.02, RB+.10), (RIM, RI+.02), (RIM-.10, RI-.01)], None, .95, S_)
        else:
            Z = (FL0-.10, FL0+.69, RIM-.04); hues = (BLU, GRN, CRM, CRM, BLU, GRN, SLT); runs = [con.runs_(RB, tops, 3+i, 46) for i, tops in enumerate(((Z[1],), (Z[2],)))]
            for j in (0, 1):
                e = random.Random(5+j); A_, a = [], 7.*j
                while a < 360+7*j-9: A_.append(math.radians(a)); a += e.choice((15, 20, 20, 25))
                own = course(RB, Z[j], Z[j+1], hues, 11+j, runs[j], A_, 5); elec.drips1(RB+.004, Z[j+1]-.05, 130, 60+j, own, .75)
            dark(.60); ring_(RB, Z[0]-.10, Z[0]+.02, .07, RUST, S_); dark(.62); ring_(RB, Z[1]-.045, Z[1]+.045, .055, RUST, S_); dark(.70); rev(RUST, [(RIM-.16, RB-.01), (RIM-.16, RB+.04), (RIM-.05, RB+.04), (RIM-.05, RB+.09), (RIM, RB+.09), (RIM, RI)], S_); rev(dark(.52), [(RIM, RI), (FL0, RI)], S_)
            near() and gran.heads([(polar(RB+.045, math.tau*(i+.5)/90, z), polar(1, math.tau*(i+.5)/90), UP) for i in range(90) for z in (RIM-.105,)], .05, RUST)
        tint(.75, 'c3c0b8'); rev(ZINC, [(RIM-.005, 7.36), (RIM+.06, 7.36), (RIM+.06, 7.46), (RIM-.005, 7.46)][::-1], S_)
        if far(): return
        a = math.radians(4); faces(COAT, [polar(RI-.012, s*a, z) for z in (CH-.16, CH+.17) for s in (1, -1)], [(0, 1, 3, 2)], False, [lin('161a19')]*4); dark(.5); [bar(RUST if not TWO else COAT, polar(RI-.02, -a, z), polar(RI-.02, a, z), .05) for z in (CH+.17,)]      # the way out into the drop box
def panel_wall():
    """G2: concrete cast in bays, every bay a shade of its own, with ribs outside."""
    e = random.Random(4); k = 24; Z = [FL0-.12, FL0+.35, RIM-.30]
    for i in range(k):
        a0, a1 = math.tau*(i+.5)/k, math.tau*(i+1.5)/k; v = e.uniform(.84, .98); n = 4 if near() else 2 if not far() else 1; faces(CON, [polar(RB, a0+(a1-a0)*q/n, z) for z in Z for q in range(n+1)], [(j*(n+1)+q, j*(n+1)+q+1, (j+1)*(n+1)+q+1, (j+1)*(n+1)+q) for j in (0, 1) for q in range(n)], True, [[v*t*e.uniform(.93, 1.05)*c for c in (1., .985, .95)] for t in (.80, .98, 1.02) for _ in range(n+1)], [(a0*RB*.3+(a1-a0)*RB*.3*q/n, z*.3) for z in Z for q in range(n+1)])
        w = .030; tint(e.uniform(1.08, 1.20)); far() or g.hexa(CON, [polar(q, a0+s*w, z) for z, r in ((FL0-.02, RB+.13), (RIM-.33, RB+.09)) for q, s in ((RB-.03, -1), (r, -1), (r, 1), (RB-.03, 1))])
def weir():
    """The toothed weir, the ring before it that holds back what floats, its brackets, and the water that falls through every notch."""
    n = 150 if not far() else 50; hue = P2('b7b3a5', STEELP); lip = lin(hue, .95); foot = lin(hue, .55); keep = lambda a, w=3.4: abs((a-90+180) % 360-180) > w
    with here(*C):
        A_ = [math.radians(93.2+353.6*i/72) for i in range(73)]; zs = (WL-.62, WL-.05)
        for r, s in ((RW, 1), (RW-.03, -1)): faces(ZINC, [polar(r, a, z) for z in zs for a in A_], [(i, i+1, 74+i, 73+i)[::s] for i in range(72)], True, [foot]*73+[lip]*73)
        P_, F, K = [], [], []; hi, lo = WL+.095, WL-.025
        for i in range(n):
            if not keep((i+.5)*360/n): continue
            a, b = math.tau*i/n, math.tau*(i+1)/n; m = (a+b)/2; w = (b-a)*.13
            for r, s in ((RW+.008, 1), (RW-.038, -1)): q = len(P_); P_ += [polar(r, t, z) for t, z in ((a, zs[1]-.03), (a, hi), (a+w, hi), (m, lo), (b-w, hi), (b, hi), (b, zs[1]-.03))]; F += [(q+i_ for i_ in f) for f in ((0, 3, 2, 1), (0, 6, 3), (6, 5, 4, 3))] if s < 0 else [(q+i_ for i_ in f) for f in ((0, 1, 2, 3)[::-1], (0, 3, 6)[::-1], (3, 4, 5, 6)[::-1])]; K += [lip]*7
        faces(ZINC, P_, [tuple(f) for f in F], False, K)
        # Water over the teeth: thin at the notch, broken white at its foot.
        e = random.Random(9); P_, F, K = [], [], []; white, grey = [.60, .66, .62], lin('4d625c'); m_ = 1 if near() else 2 if not far() else 1
        for i in range(0, n, m_):
            a = math.tau*(i+.5)/n
            if not keep((i+.5)*360/n, 4.): continue
            if e.random() < .14 and not far(): continue
            w = e.uniform(.007, .026)*m_**.5*(1 if not far() else 2.2); q = len(P_); t = polar(1, a+math.pi/2); o = 0.; L = [(RW-.05, WL+.004, .8), (RW+.03, WL-.008, 1.), (RW+.06, WL-.07, e.uniform(.5, 1.)), (RW+.085+e.uniform(-.015, .015), (WL+CH)/2-.03, e.uniform(.5, 1.3)), (RW+.10+e.uniform(-.02, .03), CH-.01, e.uniform(.8, 1.6))]; L = L if not far() else L[1::3]
            for r, z, k in L: P_ += [polar(r, a, z)+t*(o-w*k), polar(r, a, z)+t*(o+w*k)]; o += e.uniform(-.014, .014)
            F += [(q+2*j, q+2*j+1, q+2*j+3, q+2*j+2) for j in range(len(L)-1)]; c = [blend(grey, white, e.uniform(*s)) for s in ((0, .1), (0, .2), (.05, .35), (.05, .45), (.15, .6))]; c = c if not far() else c[1::3]; K += [x for x in c for _ in (0, 1)]
        faces(FOAM, P_, F, True, K)
        # The ring that holds back the scum.
        gap = math.asin(.35/SB); hue = P2('9a8d74', STEELP); k = 66 if near() else 40 if not far() else 24; A_ = [math.pi/2+gap+(math.tau-2*gap)*i/k for i in range(k+1)]; z0, z1 = WL-P2(.28, .98), WL+.22; e = random.Random(6); o = .05; w = k+1
        tone = [e.uniform(.72, 1.) if not TWO else .72+.24*math.cos(2*(a-.9))+.10*math.cos(5*a) for a in A_]; rust = [0. if TWO or far() else e.uniform(.05, .55)*(e.random() < .7) for a in A_]
        for r, s in ((SB, -1), (SB+o, 1)): faces(PAINT if not TWO else COAT, [polar(r, a, z) for z in (z0, WL+.05, z1) for a in A_], [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i)[::s] for j in (0, 1) for i in range(k)], True, [blend(lin(hue, t*v), STAIN, min(.8, q*u)) for v, u in ((.45, 1.4), (.8, 1.3), (1., .5)) for t, q in zip(tone, rust)])
        cap = lin(P2('94866c', 'aeaca6')); S_ = ((SB-.025, z1-.01), (SB-.025, z1+.03), (SB+o+.025, z1+.03), (SB+o+.025, z1-.01)); P_, F, K = [], [], []
        for a, b in zip(A_, A_[1:]):
            t = [e.uniform(.80, 1.04)*x for x in cap] if not TWO else cap; q = len(P_); P_ += [polar(r, u, z) for u in (a, b) for r, z in S_]; F += [(q+j, q+4+j, q+5+j, q+1+j) for j in range(3)]; K += [[.62*x for x in t], t, t, [.62*x for x in t]]*2
        faces(PAINT if not TWO else COAT, P_, F, False, K); [faces(COAT, [polar(r, u, z) for r, z in S_], [(0, 1, 2, 3)[::d]], False, [cap]*4) for u, d in ((A_[0], 1), (A_[-1], -1))]
        for i in range(12): a = math.radians(15+30*i); bar(dark(.58), polar(SB+.03, a, WL+.13), polar(RW-.01, a, WL+.13), .08, .09); far() or [box(RUST if not TWO else COAT, polar(r, a, WL+.12), (.05, .20, .16), a) for r in (SB+o+.02, RW-.05)]
def plates():
    """G2: 240 plates that lean between the ring and the weir. The mud lands on them and slides down; the water rises between them."""
    n = 240 if not far() else 80; P_, F, K = [], [], []; lean = .075; a_, b_ = lin('a9b8ae', .85), lin('4d5f58', .8)
    with here(*C):
        for k in range(n):
            a = math.tau*k/n; d = math.degrees(a)
            if 85.2-math.degrees(lean) < d < 94.8: continue
            q = len(P_); P_ += [polar(SB+.1, a, WL-.95), polar(RW-.1, a, WL-.95), polar(RW-.1, a+lean, WL-.13), polar(SB+.1, a+lean, WL-.13)]; F += [(q, q+1, q+2, q+3), (q+3, q+2, q+1, q)]; K += [b_, b_, a_, a_]
        faces(COAT, P_, F, False, K); dark(.5); [ring_(q, WL-1.01, WL-.945, .10, COAT, 48) for q in (SB+.05, RW-.13)]; far() or [(bar(dark(.5), polar(SB+.03, a, WL-.98), polar(RW-.02, a, WL-.98), .06), bar(dark(.5), polar(RW-.045, a, WL-1.0), polar(RW-.045, a, WL-.58), .05)) for a in (math.radians(15+30*i) for i in range(12))]
        if not far(): A_ = [math.radians(84.6+10.8*i/3) for i in range(4)]; tint(.5, STEELP); faces(ZINC, [polar(r, a, WL-.96) for a in A_ for r in (SB+.06, RW-.05)], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(3)])
def water():
    """The surface: one picture for basin and channel, laid flat, so that nothing in it follows the bridge."""
    def sheet(R_, z, n, gap=None):
        A_ = lambda r: [math.tau*i/n for i in range(n+1)] if not gap else [math.pi/2+math.asin(gap/r)+(math.tau-2*math.asin(gap/r))*i/n for i in range(n+1)]
        P_ = [polar(r, a, z) for r in R_ for a in A_(r)]; faces(WATER, P_, [(j*(n+1)+i, (j+1)*(n+1)+i, (j+1)*(n+1)+i+1, j*(n+1)+i+1) for j in range(len(R_)-1) for i in range(n)], True, [[1.]*3]*len(P_), [(.5+p.x/2/SPAN, .5+p.y/2/SPAN) for p in P_])
    n = 72 if near() else 48 if not far() else 32
    with here(*C): tint(1.); sheet((.001, RF, SB-.0), WL, n); sheet((SB, RW-.02), WL, n, .38); sheet((RW+.0, RI-.005), CH, n)
def well():
    """The hollow column with its windows, the round well in which the muddy liquid slows down, the slip rings and the plate the bridge turns on."""
    s = 28
    with here(*C):
        rev(dark(.55), [(.62, .30), (WL+.20, .30), (WL+.20, .16), (RIM-.02, .16), (RIM-.02, .36), (RIM+.10, .36), (RIM+.10, .30), (RIM+.16, .30), (RIM+.16, 0)], s); m = PAINT if not TWO else ZINC
        near() and [(tint(.8, 'b98a5c'), rev(PAINT if not TWO else COAT, [(z, .16), (z, .195), (z+.03, .195), (z+.03, .16)], 14)) for z in (WL+.26, WL+.31)]
        if TWO: bright([(WL-1., RF), (WL+.22, RF), (WL+.24, RF-.02), (WL+.24, RF-.07), (WL-.02, RF-.07)], None, .95, 48); tint(.62, STEELP); ring_(RF, WL+.04, WL+.12, .04, ZINC, 48)
        else: rev(dark(.66), [(WL-1., RF), (WL+.22, RF), (WL+.22, RF-.07), (WL-.02, RF-.07)], 40); dark(.5); ring_(RF, WL+.03, WL+.12, .05, RUST, 40); ring_(RF, WL+.16, WL+.23, .03, RUST, 40)
        for a in (40, 130, 220, 310): bar(dark(.55), polar(.22, math.radians(a), WL+.13), polar(RF-.03, math.radians(a), WL+.13), .11, .11)
        tint(.08); far() or [box(BLACK, polar(.30, a, WL-.42), (.03, .26, .5), a) for a in (0, math.pi/2, math.pi, 3*math.pi/2)]
def scum_trough():
    """Where the boards push what floats: a lip under the water with a flap, a floor that falls to the north, a pipe to the mud tank."""
    y0, y1 = C[1]+SB+.02, C[1]+RI+.02; xa, xb = C[0]-.35, C[0]+.35; hue = P2('8d7c66', STEELP); m = PAINT if not TWO else ZINC; tint(.75, hue); block(xa, xb, y0, y1, WL-.21, WL-.15, m)
    for x in (xa, xb): tint(.9, hue); block(x-.03, x+.03, y0, y1, WL-.21, WL+.13, m)
    q = lin('594a34'); faces(COAT, [(x, y, WL-z) for y, z in ((y0+.05, .045), (y1, .075)) for x in (xa+.03, xb-.03)], [(0, 1, 3, 2)], False, [q, q, [c*.7 for c in q], [c*.7 for c in q]])
    if far(): return
    ga = math.asin(.35/SB); A_ = [math.pi/2-ga+2*ga*i/4 for i in range(5)]; P_ = [polar(r, a, z)+V((*C, 0)) for r in (SB, SB+.05) for z in (WL-P2(.28, .98), WL-.03) for a in A_]; tint(.8, hue); faces(m, P_, [(i, i+1, 6+i, 5+i)[::s] for s in (-1,) for i in range(4)]+[(10+i, 11+i, 16+i, 15+i) for i in range(4)])
    bar(dark(.5), (C[0]-.33, y0+.06, WL-.03), (C[0]+.33, y0+.06, WL-.03), .05); e = random.Random(3)
    for _ in range(44 if near() else 0):                 # what floats: flat, uneven clots, dull as the slurry they lie on
        x, y = e.uniform(xa+.12, xb-.12), e.uniform(y0+.17, y1-.12); z = WL-.045-.030*(y-y0-.05)/(y1-y0-.05); w = e.uniform(.03, .10); u, l = e.uniform(0, math.pi), e.uniform(.45, 1.); k = e.choice((7, 8, 9)); R_ = [w*e.uniform(.72, 1.12) for _ in range(k)]
        A_ = [(R_[i]*math.cos(math.tau*i/k), R_[i]*l*math.sin(math.tau*i/k)) for i in range(k)]; c = lin(e.choice(('4a3f2c', '54493a', '4c4534', '5b4f38')), e.uniform(.75, 1.05)); faces(COAT, [(x+p*math.cos(u)-v*math.sin(u), y+p*math.sin(u)+v*math.cos(u), z+.001) for p, v in A_]+[(x, y, z+.006+w*.05)], [(i, (i+1) % k, k) for i in range(k)], True, [[.85*t for t in c]]*k+[c])
def drop_box():
    """Channel and pipe meet in a box on the east rim; through its pane one sees how high the water stands."""
    y = C[1]; x0, x1, z1 = RB+C[0]-.03, 18.98, RIM-.14
    if TWO: steel_box(x0, x1, y-.5, y+.5, 1.35, z1, STEELP)
    else: con.chest(x0, x1, y-.5, y+.5, 1.35, z1, (GRN, GRN, SLT), 24, (1, 2), 2); 
    m = dark(.55); block(x0, x1+.04, y-.54, y+.54, z1, z1+.05, m); block(x0+.12, x1+.02, y-.52, y+.52, 1.31, 1.37, m)
    if far(): return
    glass_pane((x1, y-.28), (x1, y+.28), 2.25, z1-.22, '24302f'); [iron_post(x, y+j, 1.36, .10) for x in (18.60, 18.88) for j in (-.40, .40)]
def steel_box(x0, x1, y0, y1, z0, z1, hue, cut=.05, v=1., seed=2): gran.housing(x0, x1, y0, y1, cut, [(z0, 0), (z1, 0)], None if hue == STEELP else hue, v, seed, (), True, True)
def glass_pane(p, q, z0, z1, back='202728', bars=0):
    """A small framed window on an upright wall from `p` to `q`, seen from outside from left to right: a dark back with a slanting light on it."""
    p, q = V((*p, 0)), V((*q, 0)); d = (q-p).normalized(); o = V((d.y, -d.x, 0)); F = [p+UP*z0, q+UP*z0, q+UP*z1, p+UP*z1]; c = lin(back); faces(COAT, [f+o*.010 for f in F], [(0, 1, 2, 3)], False, [[x*k for x in c] for k in (.7, .9, 1.8, 1.4)]); gran.glare([f+o*.014 for f in F], .25, .22, .25)
    dark(.62); [bar(RUST if not TWO else COAT, a+o*.02, b+o*.02, .05, .05) for a, b in zip(F, F[1:]+F[:1])]


# ------------------------------------------------------------------ the bridge: what turns
PATH = Matrix.Rotation(math.radians(-13), 4, 'Z')     # where it stands at rest: with its west end at the platform's gate
def pale(v=1., e=None):
    """The lightest thing on the plot: bleached timber at G1, white lattice steel at G2."""
    if TWO: tint(.80*v, WHITE_); return COAT
    q = v*(e or rnd).uniform(.80, 1.04); w = (e or rnd).uniform(-.03, .03); TINT[:] = [min(1., q*(1+w)), q, q*(1-w)]; return BLEACH
def stick(a, b, w, h=None, v=1., e=None):
    """A piece of the bridge from `a` to `b`: a sawn beam or a steel bar."""
    h = h or w
    if TWO: return bar(pale(v), a, b, w, h)
    con.WOOD, keep = BLEACH, con.WOOD; pale(v, e); a, b = V(a), V(b); x, y, z = g.frame(a, b); con.board([a+x*i*w/2+z*j*h/2 if k == 0 else b+x*i*w/2+z*j*h/2 for j in (-1, 1) for k, i in ((0, -1), (0, 1), (1, 1), (1, -1))], b-a); con.WOOD = keep
def slab_(s0, s1, t0, t1, z0, z1, along='x', v=1., e=None):
    """The same between two corners: `s` runs along the bridge, `t` across it."""
    if along == 'x': stick((s0, (t0+t1)/2, (z0+z1)/2), (s1, (t0+t1)/2, (z0+z1)/2), t1-t0, z1-z0, v, e)
    elif along == 'y': stick(((s0+s1)/2, t0, (z0+z1)/2), ((s0+s1)/2, t1, (z0+z1)/2), s1-s0, z1-z0, v, e)
    else: stick(((s0+s1)/2, (t0+t1)/2, z0), ((s0+s1)/2, (t0+t1)/2, z1), t1-t0, s1-s0, v, e)
def bridge():
    with placed(PATH): beams(); walkway_(); gateway(); ties(); carriages(); drive2() if TWO else drive1(); comb(); boards(); wake()
def beams():
    z0, z1 = RIM+.42, RIM+.64; w = P2(.09, .10); [slab_(-7.5, 7.5, t-w, t+w, z0, z1, 'x', .92) for t in (-.6, .6)]
    [bar(dark(.5), (s, -.55, (z0+z1)/2+.05), (s, .55, (z0+z1)/2+.05), .16, .14) for s in ((-5.8, -3.9, -1.95, 1.95, 3.9, 5.8) if not far() else ())]; block(-.5, .5, -.6, .6, z0-.10, z0+.03, dark(.55)); rev(dark(.62), [(RIM+.21, 0), (RIM+.21, .30), (RIM+.25, .33), (z0-.12, .33), (z0-.09, .24)], 24)
    far() or [box(dark(.45), (s, t*(.6+w), (z0+z1)/2), (.10, .02, .12)) for s in (-6.6, -5.2, -4.0, -2.8, -1.4, 1.4, 2.8, 4.0, 5.2, 6.6) for t in (-1, 1)]
    if not far(): tint(.30, '3a3d3f'); tube(PAINT if not TWO else COAT, [(.0, -.47, z0+.02), (1.2, -.47, z0+.06), (P2(5.2, 6.6), -.47, z0+.06)], .022, 6); [bar(dark(.45), (s, -.60, z0+.09), (s, -.44, z0+.09), .04) for s in (1.3, 2.6, 3.5, 4.6)]      # the drive's cable on small brackets
def walkway_():
    z1 = RIM+.64; e = random.Random(8)
    if not TWO:
        n = 52 if near() else 26 if not far() else 9; L = 15.6/n
        for k in range(n): s = -7.8+L*k; o = [e.uniform(-.03, .025) for _ in (0, 1)]; slab_(s+.010*52/n, s+L-.010*52/n, -.66+o[0], .66+o[1], z1, DK+e.uniform(-.007, .005), 'y', e.uniform(.80, 1.02), e)
        for t in (-.62, .62):
            far() or [slab_(s-.045, s+.045, t-.045, t+.045, DK-.10, DK+1.10, 'z', e.uniform(.90, 1.04), e) for s in [-7.7+1.54*k for k in range(11)]]
            for h in (.50, 1.02) if not far() else (1.02,): [slab_(a, b, t-.032, t+.032, DK+h, DK+h+.095, 'x', e.uniform(.92, 1.05), e) for a, b in ((-7.75, -1.56), (-1.55, 3.05), (3.06, 7.75))] if not far() else slab_(-7.75, 7.75, t-.04, t+.04, DK+h, DK+h+.10, 'x')
    else:
        tint(.95, '7e8281'); block(-7.8, 7.8, -.55, .55, z1+.02, DK, COAT); n = 39
        if near(): tint(.60, '7e8281'); [faces(COAT, [(s, -.50, DK+.004), (s+.05, -.50, DK+.004), (s+.05, .50, DK+.004), (s, .50, DK+.004)], [(0, 1, 2, 3)]) for s in (-7.75+15.5*i/n for i in range(n+1))]
        S_ = [-7.7+15.4*k/14 for k in range(15)]
        for t in (-.62, .62):
            slab_(-7.75, 7.75, t-.05, t+.05, DK+1.02, DK+1.12, 'x'); slab_(-7.8, 7.8, t-.055, t+.055, z1-.01, DK+.05, 'x'); [slab_(s-.04, s+.04, t-.035, t+.035, DK, DK+1.05, 'z') for s in (S_ if not far() else S_[::2])]
            far() or [rod(pale(.96), (a, t, DK+(.05 if (i+(a > -.01)) % 2 else 1.02)), (b, t, DK+(1.02 if (i+(a > -.01)) % 2 else .05)), .06) for i, (a, b) in enumerate(zip(S_, S_[1:]))]
    if not far(): tint(.42) if not TWO else tint(1., YEL); [tube(RUST if not TWO else COAT, sag((s, -.6, DK+.96), (s, .6, DK+.96), .20, 5), .020, 5) for s in (-7.7, 7.7)]
def gateway():
    """The two posts and the crossbeam in the middle, through which one walks; the tie rods hang from them."""
    z0, z1 = RIM+.42, RIM+.64; zt = DK+P2(2.15, 2.5); w = P2(.105, .11)
    for t in (-.84, .84): slab_(-w, w, t-w, t+w, z0+.04, zt, 'z', 1.); block(-.30, .30, *sorted((t*.79, t*1.13)), z0-.02, z0+.08, dark(.55)); far() or [box(dark(.42), (0, t+s*(w+.012), z), (.07, .03, .07)) for s in (-1, 1) for z in (z1+.14, zt-.16)]
    slab_(-w-.03, w+.03, -1.10, 1.10, zt-.02, zt+.21, 'y', 1.03); far() or [stick((0, t*.80, zt-.52), (0, t*.32, zt), .11, .11, .95) for t in (-1, 1)]
    if TWO and not far(): near() and [box(pale(.8), (s*(w+.015), t, zt+.09), (.03, .12, .12)) for s in (-1, 1) for t in (-.84, .84)]
def ties():
    zt = DK+P2(2.15, 2.5); z1 = RIM+.64
    for t in (-1, 1):
        for s in P2((-4.6, -2.3, 2.3, 4.6), (-6.1, -3.3, 3.3, 6.1)):
            m = dark(.40) if not TWO else pale(.9); (bar if near() else rod)(m, (0, t*.84, zt-.05-.12*(abs(s) < 4)), (s, t*.84, z1+.03), .042 if not far() else .06); far() or (block(s-.10, s+.10, *sorted((t*.62, t*.92)), z1-.09, z1-.02, dark(.5)), block(s-.05, s+.05, *sorted((t*.79, t*.89)), z1-.01, z1+.08, dark(.45)))
def carriages():
    """Under each end two upright plates between which the wheels stand, joined by cross pieces."""
    z0, z1 = RIM+.14, RIM+.43
    for e in (-1, 1):
        q = lambda a, b: sorted((a*e, b*e)); m = dark(.55) if not TWO else pale(.80)
        if far(): block(*q(7.17, 7.57), -1.27, 1.27, z0+.02, z1, m); continue
        [block(*q(a, a+.06), -1.27, 1.27, z0+.03, z1, m) for a in (7.17, 7.51)]; [block(*q(7.225, 7.515), t-.05, t+.05, z0+.05, z1-.01, dark(.5)) for t in (-1.22, 1.22, -.60, .60, 0.)]
        for t in (-WHEEL, WHEEL): bar(dark(.4), (e*(7.0 if t < 0 and (e > 0 or TWO) else 7.13), t, RIM+.064+TOE), (e*7.61, t, RIM+.064+TOE), .06); [box(dark(.42), (e*s_, t, RIM+.064+TOE), (.03, .16, .16)) for s_ in (7.155, 7.585)]
def wheel():
    """One of the four wheels on the rail, round its own axle."""
    r = TOE; rev(dark(.62), [(-.06, .05), (-.06, r-.02), (-.05, r), (.05, r), (.06, r-.02), (.06, .05)], 20); far() or [box(ZINC, polar(r*.55, a, s*.062), (.07, .07, .012), a) for a in (0, 2.1, 4.2) for s in (-1, 1)]
def drive1():
    """G1: an old teal motor, a flat belt, a large pulley, a gearbox and a chain down to the wheel, on a platform of their own beside the walkway."""
    z0, z1 = RIM+.42, RIM+.64; e = random.Random(5)
    for k in range(9 if not far() else 1): L = 2.4/(9 if not far() else 1); s = 4.9+L*k; (6.96 < s+L/2 < 7.14 and slab_(s+.01, s+L-.01, -1.5, -1.16, z1-.02, DK, 'y', .7, e)) or slab_(s+.01, s+L-.01, -1.5+e.uniform(-.03, .02), -.665, z1-.02, DK+e.uniform(-.006, .004), 'y', e.uniform(.62, .82), e)
    [slab_(s-.06, s+.06, -1.45, -.5, z0+.105, z1-.02, 'y', .8) for s in (5.1, 6.85)]; far() or bar(dark(.5), (5.1, -1.40, z0+.13), (5.1, -.69, z0+.02), .06); zp = DK+.52
    block(5.0, 5.66, -1.28, -.76, DK-.005, DK+.09, dark(.5)); motor((5.32, -1.20, DK+.33), (0, 1, 0), .215, .34, '2f8c86'); rev_y(5.32, DK+.33, dark(.5), [(-1.45, 0), (-1.45, .10), (-1.32, .10), (-1.32, .04), (-1.18, .04)], 14)
    con.chest(6.45, 6.95, -1.20, -.78, DK, DK+.70, (BLU,), 5, (1, 1), 1); far() or [box(dark(.5), (x, y, DK+.03), (.10, .10, .06)) for x in (6.42, 6.98) for y in (-1.14, -.84)]
    con.engine_belt((6.70, zp), .455, (5.32, DK+.33), .10, -1.38, .085); bar(dark(.55), (6.90, -1.0, DK+.30), (7.10, -1.0, DK+.30), .10)
    with spot((7.05, -1.0, DK+.30), 'X'): rev(dark(.55), [(-.02, 0), (-.02, .11), (.02, .11), (.02, 0)], 12)
    with spot((7.05, -WHEEL, RIM+.064+TOE), 'X'): rev(dark(.5), [(-.02, 0), (-.02, .18), (.02, .18), (.02, 0)], 14)
    if not far(): tint(.35); [rod(RUST, (7.05, -1.0+k*.105, DK+.30), (7.05, -WHEEL+k*.175, RIM+.064+TOE), .045, .03) for k in (-1, 1)]; tint(.3, '3a3d3f'); tube(PAINT, [(5.2, -.47, z0+.06), (5.25, -.70, z0+.20), (5.25, -.70, DK+.2), (5.32, -.80, DK+.33)], .022, 5)
def rev_y(x, z, m, prof, n):
    """Turned round an axle that lies across the bridge at x, z; the profile gives (place across, radius)."""
    with spot((x, 0, z), 'Y'): rev(m, prof, n)
def pulley1():
    """The large pulley on the gearbox: a dark rim, a cream disc with four holes and a hub, so that one sees it turn."""
    r = .45; rev(dark(.55), [(-.05, r-.05), (-.05, r), (.05, r), (.05, r-.05)], 28); tint(.95, 'cbbf9f'); rev(PAINT, [(.028, r-.05), (.028, .09)], 28); rev(dark(.5), [(-.03, .09), (-.03, r-.05)], 28); rev(dark(.5), [(.02, .10), (.07, .10), (.07, 0)], 12); rod(ZINC, (0, 0, -.24), (0, 0, .03), .09)
    if not far(): tint(.10); [faces(BLACK, [polar(.255, a, .032)+polar(.075, math.tau*i/10) for i in range(10)], [tuple(range(10))]) for a in (.4, .4+math.pi/2, .4+math.pi, .4+3*math.pi/2)]; near() and (tint(.6), [box(RUST, polar(.36, a, .035), (.04, .04, .02), a) for a in (.4+math.pi/4+math.pi/2*i for i in range(4))])
def drive2():
    """G2: both ends driven, each drive in a cream case with a dark band and a yellow lamp."""
    for e in (-1, 1):
        q = lambda a, b: sorted((a*e, b*e)); a, b = q(6.35, 7.6); t0, t1 = -1.50, -.715; z = DK-.18
        with here(0, 0, 0):
            gran.housing(a, b, t0, t1, .07, [(z, .04), (z+.05, 0), (DK+.56, 0), (DK+.62, .05)], CRM, 1.04, 3, (), True, True); gran.belt(gran.outline(a, b, t0, t1, .07, DK), DK+.10, DK+.28, .012, DARK, 1.); gran.housing(*q(6.47, 7.48), t0+.10, t1-.09, .05, [(DK+.61, 0), (DK+.71, 0), (DK+.73, .02)], CRM, 1.02, 4)
        if far(): continue
        block(*q(6.93, 7.09), -1.03, -.83, RIM+.16, DK-.17, dark(.5)); block(*q(6.45, 7.3), -.75, -.52, RIM+.49, RIM+.60, dark(.5)); tint(1., 'e0a51c')
        with here(e*7.0, -1.16, DK+.72): rev(COAT, [(0, .09), (.05, .09), (.05, .065), (.20, .065), (.235, .03), (.235, 0)], 12)
def comb():
    """Behind each arm hang rods with slanting blades at the floor. Both arms are the same arm, one turned by half a circle: the outer end of every blade goes ahead, so that it pushes inwards."""
    z0 = RIM+.42; a0, a1 = RF+.35, SB-.3; f = lambda s: FLO(math.hypot(s, .8))+.34
    for turn in (0., math.pi):
        with placed(Matrix.Rotation(turn, 4, 'Z')):
            t = -.8; S_ = [a0+(a1-a0)*k/P2(4, 3) for k in range(P2(5, 4))]
            for s in S_: stick((s, t, f(s)-.05), (s, t, z0+.07), .115, None, .82); far() or bar(dark(.5), (s, t, z0+.05), (s, -.52, z0+.05), .09, .07)
            slab_(a0-.1, a1+.1, t-.055, t+.055, z0-.05, z0+.09, 'x', .9); rod(dark(.45), (1.05, t, f(1.05)), (7.0, t, f(7.0)), .12)
            for k in range(1, int((a1-a0)/.31)+1): s = a0+.31*k; min(abs(s-q) for q in S_) > .10 and (not far() or k % 3 == 0) and rod(dark(.42) if not TWO else bare(.8), (s, t, f(s)), (s, t, z0-.02), .052 if not far() else .08)
            for k in range(11): s = 1.3+.55*k; m = dark(.5); q = [V((s-.24, t-.14, f(s)-.20)), V((s+.24, t+.14, f(s)-.20)), V((s+.24, t+.14, f(s)+.08)), V((s-.24, t-.14, f(s)+.08))]; far() or faces(m, q, [(0, 1, 2, 3), (3, 2, 1, 0)])
            far() or [rod(dark(.45), (s, t, WL-.60), (s, .70, z0+.05), .06) for s in (S_[0], S_[-1])]
def boards():
    """Before each arm a board stands aslant in the surface: its inner end goes ahead, its outer end trails, so that it pushes what floats outwards."""
    z0 = RIM+.42; sA, sB = RF+.1, math.sqrt((SB-.12)**2-.62**2); tq = lambda s: 1.45-.83*(s-sA)/(sB-sA); sC = math.sqrt((SB-.07)**2-tq(sB+.1)**2)
    for turn in (0., math.pi):
        with placed(Matrix.Rotation(turn, 4, 'Z')):
            m = PAINT if not TWO else COAT; tint(.72, '8f7a62') if not TWO else tint(.95, 'c9c7c0'); bar(m, (sA, tq(sA), WL+.03), (sB, tq(sB), WL+.03), .06, .34)
            if far(): continue
            tint(.30, '3a3a38'); bar(m, (sB-.08, tq(sB-.08)+.04, WL+.02), (sC, tq(sC), WL+.02), .02, .28)
            for s in (sA+.35, (sA+sB)/2, sB-.35): bar(dark(.5), (s, tq(s), WL+.10), (s, tq(s), z0+.08), .07); bar(dark(.5), (s, tq(s)+.03, z0+.03), (s, .52, z0+.03), .07, .08)
def wake():
    """Thin light streaks behind the rods, half a centimetre over the water; their hue follows the water below them. They turn with the bridge, for it draws them."""
    if far(): return
    e = random.Random(12); a0 = RF+.35
    for turn in (0., math.pi):
        for k in range(1, int((SB-RF-1.)/.31)+1):
            r = math.hypot(a0+.31*k, .8); at = math.atan2(-.8, a0+.31*k); L = e.uniform(.16, .50)*(1 if k % 2 else .45); n = 9 if near() else 4; h = r/SB; c = blend(lin('b39c6c'), lin('8d9a84'), min(1, max(0, (h-.45)/.45)))
            with placed(Matrix.Rotation(turn, 4, 'Z')): faces(FOAM, [polar(r+.05*math.sin(9*q/n+k)*q/n+s*.013*(1-(q/n)**2)+s*.001, at-.012-L*q/n, WL+.005) for q in range(n+1) for s in (-1, 1)], [(2*q, 2*q+1, 2*q+3, 2*q+2) for q in range(n)], False, [[min(1., x*(1.25-.3*q/n)) for x in c] for q in range(n+1) for _ in (0, 1)])


# ------------------------------------------------------------------ vessels of both grades
def plaza(r):                                         # the low round block a tank stands on
    tint(.60); rev(CON, [(T, r+.12), (.27, r+.12), (.27, 0)], 32 if near() else 18)
def vessel(x, y, r, z0, z1, hues, seed, hue='c', band=None, rise=None, courses=3, hoops=(), base=True, lid='8d7a63', most=1.):
    """A tank on the slab or on legs: old plates with an iron lid at G1; stainless or cream enamel at G2. Returns the height of its lid's middle."""
    with here(x, y):
        base and plaza(r)
        if TWO: return smooth_tank(r, z0, z1, STEELP if hue == 'c' else hue, courses, seed, band, rise, hoops, False)
        old_tank(r, [z0+(z1-z0)*k/courses for k in range(courses+1)], hues, seed, .09, max(3, round(r*4)), most)
        if rise: return gore_lid(r+.02, z1, rise, lid, seed+5, 10, .02, .5, .75)
        z = gore_lid(r+.05, z1+.07, .05, lid, seed+5, 8, .02, 1, .9); dark(.55); ring_(r, z1-.02, z1+.075, .06, RUST, 36); return z
def bowl(r, z, drop, neck, hue=None):                 # the round bottom of a vessel on legs, at the local axis
    prof = [(z-drop, 0), (z-drop, neck), (z-drop*.62, r*.72), (z-drop*.26, r*.94), (z, r)]
    if TWO: bright(prof, hue, .8, 32)
    else: rev(dark(.62), prof, 28)
def legs_(x, y, r, z, w=.13, turn=45.):
    for k in range(4): a = math.radians(turn+90*k); iron_post(x+r*math.cos(a), y+r*math.sin(a), z, w)
def spring_valve(x, y, z, turn=0., k=.8):
    with here(x, y, z), placed(Matrix.Scale(k, 4)): relief((0, 0, 0), turn)


# ------------------------------------------------------------------ the feed, the closed way, the two clay filters
def feed():
    """From the west edge through the pump; a three-way valve sends it north to the mixing tank or into the closed drum."""
    r = .14; port_at('W', 3., r, PIPE, LIQ, .60); pump((.94, 3., LIQ), (1, 0, 0)); check((1.42, 3., LIQ), (1, 0, 0), r); pipe_([(1.27, 3., LIQ), (1.62, 3., LIQ)], r, (False, False)); three_way()
    pipe_([(1.75, 3.2, .52), (1.75, 6.55, .52), (1.75, 6.55, DK+.30), (1.75, 8.32, DK+.30), (1.75, 8.32, DK-.42)], r, (True, False), .30); block_(1.75, 5.0, .52-r); arm((1.75, 7.15, DK-.36), (1.75, 6.52, DK-.36), .07); joints([((1.75, 6.55, 1.5), UP), ((1.75, 6.55, 3.6), UP), ((1.75, 7.4, DK+.30), (0, 1, 0)), ((1.75, 8.32, DK+.03), UP)], r)
    pipe_([(1.95, 3., .72), (2.27, 3., .72), (2.27, 3., 2.3), (2.68, 3., 2.3)], .12, (True, True), .20); stripes((.46, 3., LIQ), (1, 0, 0), r)
def three_way():
    m = dark(.62); block(1.56, 1.94, 2.82, 3.18, .34, .92, m); far() or [box(dark(.5), (1.75, 3., z), (.46, .44, .06)) for z in (.90,)]; rod(ZINC, (1.75, 3, .9), (1.75, 3, 1.22), .05)
    with spot((1.75, 3., 1.22), 'Z'): dark(.5); wheel_(.19)
def stripes(p, d, r):                                 # dark green rings that mark a liquid near an opening
    if far(): return
    with spot(p, d): tint(1., '3d5a48' if not TWO else '2f5a47'); rev(PAINT if not TWO else COAT, [(-.07, r), (-.07, r+.012), (.07, r+.012), (.07, r)], 12)
def closed_drum():
    x, y, r, zt = 3.85, 3., 1.2, DRUM
    with here(x, y):
        if TWO: bowl(r, 1.55, .55, .18); wall(r, 1.55, zt, STEELP, 3, 3); top = dome(r, zt, .50, .10, STEELP); stripe(r, zt-1.40, zt-.95, DARK, 44); tint(.62, STEELP); far() or [ring_(r, z-.035, z+.035, .035, ZINC, 44) for z in (1.6, 3.0, zt-.03)]
        else: bowl(r, 1.55, .55, .18); old_tank(r, [1.55+(zt-1.55)*k/4 for k in range(5)], [(GRY, CRM), (GRN,), (SLT,), (BLU, BLU, GRY)], 3, .10, 5); top = gore_lid(r+.03, zt+.02, .50, 'a59376', 7, 10, .08, .5, .8, (3, 4))
        far() or rev(dark(.6), [(top-.06, .14), (top+.05, .14), (top+.05, .20), (top+.11, .20), (top+.11, 0)], 14)
    legs_(x, y, r*.90, 1.72, .15); a = math.radians(-40); lid_on_wall((x+r*math.cos(a), y+r*math.sin(a), 2.15), (math.cos(a), math.sin(a), 0), .27); spring_valve(x-.52, y+.34, zt+.55 if TWO else zt+.53, 150)
    steps_(x, y+r+.15, T, zt+1.05, (0, 1), [(z, .19) for z in (2.0, zt-.35)]); z = zt-.6
    if not TWO: gas_patch((x, y), r, -1.75, 2.35)
    # Vapour: up from the lid, along, and down into the foot of the charcoal; what is clean leaves above.
    q, rq, zq = (6.35, 1.6), P2(.5, .6), P2(2.3, 2.7); xv = q[0]-rq-.32; pipe_([(x, y, top+.05), (x, y, zt+.98), (x, q[1], zt+.98), (xv, q[1], zt+.98), (xv, q[1], 1.12), (q[0]-rq+.03, q[1], 1.12)], .08, (True, True), .2); arm((q[0]-rq+.05, q[1], zq-.35), (xv, q[1], zq-.35), .05)
    iron_post(xv, q[1]+.36, zq+1.35, .09); arm((xv, q[1]+.36, zq+1.3), (xv, q[1]-.06, zq+1.3), .06)
    legs_(*q, rq*.72, .95, .09)
    with here(*q):
        if TWO: smooth_tank(rq, .82, zq, STEELP, 2, 4, None, None, (1.0, zq-.1), False)
        else: old_tank(rq, [.82, 1.55, zq], [(GRN, GRY), (BLU, CRM)], 14, .07, 3); gore_lid(rq+.03, zq+.03, .10, 'a59376', 9, 6, .02)
        rev(dark(.5), [(.80, 0), (.80, rq-.02)], 20)
    zc = P2(zq+.12, zq+.04); pipe_([(*q, zc-.02), (*q, zc+.42)], .08, (True, False))
    with here(*q, zc+.42): tint(.75, 'b9b6ab' if not TWO else STEELP); rev(ZINC, [(.10, .19), (.12, .19), (.21, .03), (.21, 0)], 14); rev(ZINC, [(.10, 0), (.10, .19)], 14); far() or [rod(ZINC, polar(.075, a, -.08), polar(.12, a, .11), .022) for a in (0, 2.1, 4.2)]
def gas_patch(c, r, a, z):
    if near(): gas.patch(c, r+.006, a, z, .62, .55, 'a58f6d')
def closed_way():
    """The clean liquid leaves the closed drum high up, runs along the front edge (at G2 through the plate settler) and down through the clay."""
    x, y, z = 3.85, 3., DRUM-.6; r = .10; zl = .34; xe, ze = P2((16.85, 3.22), (14.30, 2.15)); pts = [(x, 1.83, z), (x, 1.40, z), (x, 1.40, zl), (x, .50, zl), (xe, .50, zl), (xe, .50, ze), (xe, 1.40, ze)]; pipe_(pts+([(19.2, 1.40, ze), (19.2, 1.40, 2.82)] if not TWO else [(14.80, 1.40, ze)]), r, (True, True), .22)
    gate((5.35, .50, zl), (1, 0, 0), r); joints([((q, .50, zl), (1, 0, 0)) for q in (8.4, 13.4)]+[((x, 1.40, 2.2), UP)], r); [arm((x, 1.86, h), (x, 1.36, h), .06) for h in P2((2.2,), (1.95, 3.5))]; far() or [box(dark(.5), (q, .50, zl-r-.03), (.12, .26, .07)) for q in (7.0, 9.7, 12.2, 14.0)]; stripes((x, 1.40, 1.3), UP, r)
    if not TWO: pipe_([(XW, 1.40, ze-.05), (XW, 1.40, 2.82)], r, (False, True)); iron_post(16.85, .86, 2.5, .09); arm((16.85, .86, 2.45), (16.85, .47, 2.45), .06); collar((XW, 1.4, ze), (1, 0, 0), r)
def plate_settler():
    """G2: a closed box with slanting plates behind glass, for liquids that must not see the open air."""
    x0, x1, y0, y1 = 14.78, 16.92, .78, 2.02; K = .05; hole = (.26, 1.88, 2.0, 3.12); mid = (15.85, 1.4); gran.housing(x0, x1, y0, y1, K, [(1.72, 0), (3.35, 0)], None, .95, 4, skip=((0, 0),), top=False); gran.walled((x0+K, y0), (x1-K, y0), 1.72, 3.35, hole, mid, None, .95, 4)
    gran.niche((x0+K, y0), (x1-K, y0), hole, .55, '4c5552', 1., '20292a'); gran.sash((x0+K, y0), (x1-K, y0), hole, .07, DARK); a = x0+K
    for k in range(11 if near() else 6 if not far() else 0): u = a+.34+.125*(k*(1 if near() else 2)); faces(COAT, [(u, y0+.10, 2.0), (u, y0+.545, 2.0), (u+.47, y0+.545, 3.06), (u+.47, y0+.10, 3.06)], [(0, 1, 2, 3), (3, 2, 1, 0)], False, [lin('b9c0ba', q) for q in (.55, .4, .75, 1.05)])
    far() or (tint(1.), box(LAMP, (15.85, y0+.30, 3.09), (1.3, .10, .03))); gran.glare([(a+.30, y0-.035, 2.04), (a+1.84, y0-.035, 2.04), (a+1.84, y0-.035, 3.08), (a+.30, y0-.035, 3.08)], .12, .22, .22)
    pillow(x0-.03, x1+.03, y0-.03, y1+.03, 3.34, 3.58, .16, CRM); q = [(15.70, 1.25), (16.04, 1.25), (16.04, 1.55), (15.70, 1.55)]; w = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; [gran.plate([(*w[i], 1.72), (*w[(i+1) % 4], 1.72), (*q[(i+1) % 4], .92), (*q[i], .92)], (15.87, 1.4, 2.2), .8, 5+i) for i in range(4)]; box(dark(.6), (15.87, 1.4, .93), (.40, .36, .08)); [iron_post(x, y, 1.76, .10) for x in (x0+.07, x1-.07) for y in (y0+.07, y1-.07)]
    spring_valve(15.35, 1.62, 3.70, 90, .6); pipe_([(16.90, 1.4, 3.05), (19.2, 1.4, 3.05), (19.2, 1.4, 2.80)], .10, (True, True), .18); pipe_([(XW, 1.4, 3.0), (XW, 1.4, 2.80)], .10, (False, True)); collar((XW, 1.4, 3.05), (1, 0, 0), .10)
    pipe_([(15.87, 1.4, .92), (15.87, 1.4, .58), (15.87, 3., .58), (11.7, 3., .58), (11.7, 1.7, .58), (11.13, 1.7, .58)], .10, (False, True), .2); gate((15.87, 2.35, .58), (0, 1, 0), .10); block_(13.4, 3., .48)
def clay_filters():
    """Two small closed vessels filled with clay; the east one leads into the pipe of the west one, so that one valve shuts both."""
    for i, x in enumerate((XW, 19.2)):
        with here(x, 1.4):
            if TWO: bowl(.62, 1.60, .27, .14); wall(.62, 1.60, 2.45, STEELP, 1, 8+i); top = dome(.62, 2.45, .34, .10, STEELP); stripe(.62, 1.88, 2.12, DARK, 36); tint(.6, STEELP); far() or [ring_(.62, z-.03, z+.03, .035, ZINC, 32) for z in (1.63, 2.42)]
            else: bowl(.60, 1.55, .25, .14); old_tank(.60, [1.55, 2.02, 2.46], [((GRN,), (GRN, CRM)), ((BLU,), (BLU,))][i], 21+i, .07, 3, .5, 24); top = gore_lid(.62, 2.46, .34, ('a3b096', 'a9bcc2')[i], 23+i, 7, .06, .5, .45, (2, 3))
        legs_(x, 1.4, .56, 1.70, .10); lid_on_wall((x, .82, 2.04), (0, -1, 0), .19); spring_valve(x-.24, 1.66, 2.80, 90, .55)
        pipe_([(x, 1.4, 1.36), (x, 1.4, LIQ)]+([(XW, 2.90, LIQ)] if i == 0 else [(19.2, 2.3, LIQ), (XW, 2.3, LIQ)]), .10, (True, i == 1), .18)
def clear_outlet():
    pipe_([(XW-.16, 3., LIQ), (19.45, 3., LIQ)], .13, (False, False)); port_at('E', 3., .13, PIPE, LIQ, .60); gate((18.45, 3., LIQ), (1, 0, 0), .13); collar((XW, 2.84, LIQ), (0, 1, 0), .10); stripes((19.62, 3., LIQ), (1, 0, 0), .13); block_(18.02, 3., LIQ-.13)
    with spot((XW-.16, 3., LIQ), 'X'): rev(dark(.6), [(-.03, 0), (-.03, .20), (.03, .20), (.03, 0)], 14)
def clay_store():
    """Clay in sacks on a pallet, to be filled into the two filters by hand."""
    pallet(14.72, 16.36, .92, 2.02); e = random.Random(4); sacks(14.80, 1.02, 2, 2, 5, e, .78, .50)
def pallet(x0, x1, y0, y1):
    e = random.Random(round(x0*7+y0)); n = 7 if near() else 3 if not far() else 1; [con.plank(x0+(x1-x0)*(i+.06)/n, x0+(x1-x0)*(i+.94)/n, y0, y1, T+.12, T+.16, 'y', e.uniform(.6, .9), e) for i in range(n)]; far() or [con.plank(x0+.02, x1-.02, y-.05, y+.05, T, T+.12, 'x', .55, e) for y in (y0+.08, (y0+y1)/2, y1-.08)]
def sacks(x, y, nx, ny, nz, e, dx=.78, dy=.50, hue='b7a88a'):
    """Sacks in layers; each has its own shade and lies a little askew."""
    if far(): tint(.52, hue); return block(x, x+nx*dx, y, y+ny*dy, T+.16, T+.16+.19*nz, COAT)
    for k in range(nz):
        for i in range(nx):
            for j in range(ny):
                if k == nz-1 and i == nx-1 and j == 0: continue
                p = V((x+dx*(i+.5)+e.uniform(-.03, .03), y+dy*(j+.5)+e.uniform(-.02, .02), T+.16+.185*k)); tint(e.uniform(.40, .62), hue); a, b = dx*.48, dy*.49; P_ = [(u*q*a, v_*q*b, z) for z, q in ((0, .86), (.09, 1.), (.17, .93), (.205, .70)) for u, v_ in ((-1, -1), (0, -1.06), (1, -1), (1.03, 0), (1, 1), (0, 1.06), (-1, 1), (-1.03, 0))]
                with here(*p, e.uniform(-.06, .06)): faces(COAT, P_, [(c*8+d, c*8+(d+1) % 8, (c+1)*8+(d+1) % 8, (c+1)*8+d) for c in range(3) for d in range(8)]+[tuple(24+d for d in range(8))], True)


# ------------------------------------------------------------------ the platform in the west with mixing and dosing
PX0, PX1, PY0, PY1 = .5, 3.04, 7., 15.55
def platform():
    z = DK; X = (.62, 2.92); Y = (7.15, 10.75, 13.35, 15.40); w = .20
    for x in X:
        for y in Y: post(x, y, T, z-.30, w, .60)
        girder((x, PY0+.02, z-.20), (x, PY1-.02, z-.20), .20, .20, .62)
    for y in Y: far() or girder((PX0+.02, y, z-.35 if TWO else z-.36), (PX1-.02, y, z-.36), .16, .12, .55)
    deck(PX0, PX1, PY0, PY1, z, 'x', 30, 3, .62); far() or [bar(dark(.42), (.503, a, .45), (.503, b, z-.42), .05) for a, b in ((7.25, 10.65), (13.25, 10.85))]
    rails([(.55, 7.05, z), (.55, 15.50, z), (2.99, 15.50, z), (2.99, 11.60, z)]); rails([(2.99, 9.90, z), (2.99, 7.05, z)]); rails([(2.20, 7.05, z), (.55, 7.05, z)])
    if not far(): dark(.4); tube(RUST if not TWO else COAT, sag((2.99, 9.90, z+.96), (2.99, 11.60, z+.96), .16, 6), .02, 5)
    # The hinged plate that closes the gap to the bridge, folded up, and the button that stops the bridge.
    [box(dark(.5), (3.055, y, z-.02), (.04, .22, .07)) for y in (10.4, 11.1)]; tint(.72, 'a08c74' if not TWO else '9b9e9c'); block(3.045, 3.085, 10.12, 11.38, z, z+.55, PAINT if not TWO else COAT); far() or [box(dark(.45), (3.09, y, z+.27), (.02, .07, .52)) for y in (10.4, 11.1)]
    far() or (tint(1., GRY if not TWO else YEL), box(PAINT if not TWO else COAT, (2.90, 9.91, z+.95), (.10, .15, .28)), tint(.9, 'a83226'), rod(PAINT if not TWO else COAT, (2.85, 9.91, z+1.0), (2.81, 9.91, z+1.0), .08))
    steps_(2.6, 6.93, T, z+1.1, (0, -1), [(z-.20, .14)])
def mixing():
    """The tank that hangs under the platform: lime and flocculant are stirred into the dirty water. It empties by its own weight, under the basin and up into the column."""
    x, y, r, z0, z1 = 1.77, 9., 1.0, 2.07, DK-.34
    for q in (8.35, 9.65): girder((.52, q, 1.96), (3.02, q, 1.96), .20, .20, .5)
    for q in (.62, 2.92): girder((q, 7.15, 1.76), (q, 10.75, 1.76), .18, .20, .5)
    with here(x, y):
        if TWO: smooth_tank(r, z0, z1, STEELP, 2, 12, None, None, (2.2, z1-.1), False)
        else: old_tank(r, [z0, z0+.62, z0+1.22, z1], [(SLT, BLU), (CRM, GRY), (GRN,)], 12, .09, 4); gore_lid(r+.03, z1+.02, .02, '76715f', 5, 6)
        rev(dark(.5), [(z0-.01, 0), (z0-.01, r)], 30)
    stirrer(x, 9.25, DK+.0, .21, .84); rod(bare(.7), (x, 9.25, z1), (x, 9.25, DK+.06), .09)
    r = .22; pipe_([(x, 9., 2.08), (x, 9., LIQ), (10.03, 9., LIQ)], r, (True, True), .40); gate((3.05, 9., LIQ), (1, 0, 0), r); [block_(q, 9., LIQ-r, .34, .5) for q in (4.35, 6.2, 8.1)]; joints([(q, (1, 0, 0)) for q in ((5.3, 9., LIQ), (7.4, 9., LIQ))], r)
def dosing():
    """Two stirred tanks on the platform, flocculant and lime; both run by their own weight into the mixing tank."""
    z = DK; h = P2(1., 1.5)
    for i, (y, hues) in enumerate(((12.3, [(CRM, GRY), (GRN,)]), (14.4, [(BLU,), (GRY, BLU)]))):
        top = vessel(1.5, y, .84, z+.03, z+.03+h, hues, 30+i, CRM, None, P2(None, .22), 2, (z+.45, z+1.05), False, '747060', .30); stirrer(1.5, y-.05, top-.02, .165, .66); hatch_(1.05, y+.38, top-(.04 if not TWO else .10), .17)
    pipe_([(1.77, 11.53, z+.20), (1.77, 9.78, z+.20), (1.77, 9.78, z-.36)], .055, (True, False), .12); pipe_([(1.77, 14.15, z+.06), (1.77, 14.15, z-.58), (1.77, 9.96, z-.58)], .055, (False, True), .12); collar((1.77, 9.78, z+.015), UP, .055); arm((1.77, 12.0, z-.10), (1.77, 12.0, z-.55), .04)
    # Clear water for both: a small pump lifts it from the channel.
    x, zp, zt, zl = 3.27, WL-.44, z+2.12, z+.05+h+(0 if not TWO else .16); r = .055; pipe_([(3.46, 9., zp), (x, 9., zp), (x, 11.9, zp), (x, 11.9, .50), (x, 12.42, .50)], r, (True, False), .12); pipe_([(x, 12.78, .50), (x, 13.3, .50), (x, 13.3, zt), (1.95, 13.3, zt)], r, (False, False), .12); pipe_([(1.95, 12.74, zl), (1.95, 12.74, zt), (1.95, 13.96, zt), (1.95, 13.96, zl)], r, (True, True), .12); small_pump(x, 12.6, .50)
    far() or (arm((3.018, 13.3, 2.2), (x, 13.3, 2.2)), arm((3.018, 13.3, z-.25), (x, 13.3, z-.25)), arm((3.018, 10.75, zp), (x, 10.75, zp)))
def small_pump(x, y, z):
    tint(.62); block(x-.17, x+.17, y-.20, y+.20, T, z-.14, CON); block(x-.11, x+.11, y-.18, y+.18, z-.14, z+.13, dark(.6)); motor_up((x, y), z+.13, .10, .42, MOT)
small_pump = liquid.fitting(small_pump)
def under_platform():
    """What dry stuff the platform shelters: sacks of lime and two barrels at G1, the cased station that dissolves the flocculant at G2."""
    if TWO:
        L = [(T, .03), (.45, .03), (.46, 0), (2.0, 0), (2.3, .14)]; gran.housing(.88, 2.66, 11.02, 13.12, .10, L, CRM, .98, 5); gran.belt(gran.outline(.88, 2.66, 11.02, 13.12, .10, 1.2), 1.12, 1.50, .015, DARK); gran.louvres((2.66, 11.45), (2.66, 12.65), .62, 1.0, 4, DARK); pipe_([(1.12, 12.05, 2.27), (1.12, 12.05, DK+.06)], .055, (True, False))
        gran.housing(1.0, 2.55, 13.55, 15.15, .10, L[:3]+[(1.5, 0), (1.72, .12)], HALL, .98, 6); gran.belt(gran.outline(1.0, 2.55, 13.55, 15.15, .10, 1.), .95, 1.2, .015, DARK); return
    e = random.Random(6); pallet(.94, 2.60, 11.16, 12.24); sacks(1.0, 11.2, 2, 2, 5, e, .78, .50, 'aba38f'); pallet(.94, 2.60, 12.36, 13.2); sacks(1.0, 12.40, 2, 1, 3, e, .78, .56, 'b3a68b'); barrel(1.28, 14.3, '7d929b', T); barrel(2.02, 14.35, '7f8f74', T)
def silo():
    """The lime silo with its filling pipe, a screw at its foot and an upright screw that lifts the lime into the lime tank."""
    x, y, r, z1 = 1.5, 18., P2(1.08, 1.22), P2(5.9, 9.55); zc = 2.9
    with here(x, y):
        if TWO:
            tint(.62, STEELP); bright([(1.62, .20), (zc, r)], None, .85, 40); wall(r, zc, z1, CRM, 4, 5); lid([(z1, r), (z1+.05, r+.04), (z1+.10, r+.04), (z1+.13, r-.02), (z1+.40, .5), (z1+.40, 0)], CRM, 44); stripe(r, z1-1.15, z1-.65, DARK, 44); tint(.62, STEELP); far() or [ring_(r, z-.035, z+.035, .035, ZINC, 44) for z in (zc+.03, 5.0, 7.2)]
            gran.housing(-.40, .40, -.40, .40, .06, [(z1+.36, 0), (z1+.98, 0), (z1+1.06, .06)], None, 1., 3); far() or gran.louvres((.40, -.28), (.40, .28), z1+.55, z1+.90, 3, DARK)
        else: rev(dark(.60), [(1.62, .20), (zc, r-.01)], 32); old_tank(r, [zc+(z1-zc)*k/3 for k in range(4)], [(GRY, CRM), (GRN,), (BLU, BLU, SLT)], 41, .09, 4); gore_lid(r+.10, z1+.01, .60, '8f7a62', 44, 14, .10, 1, .8, (2, 4)); rev(dark(.55), [(z1+.55, .20), (z1+.68, .20), (z1+.68, 0)], 14)
    legs_(x, y, r*.92, 3.05, .15); far() or [bar(dark(.45), (x+a[0]*r*.65, y+a[1]*r*.65, .5), (x+b[0]*r*.65, y+b[1]*r*.65, 2.6), .05) for a, b in (((-1, -1), (-1, 1)), ((1, 1), (1, -1)))]
    steps_(x+r+.15, y, T, z1+P2(.45, 1.2), (1, 0), [(z, .20) for z in P2((3.2, 5.5), (3.2, 6.0, 9.2))])
    if TWO: A_ = [math.radians(24+312*k/(14 if near() else 7)) for k in range((14 if near() else 7)+1)]; Q = [V((x, y, z1+.10))+polar(r-.03, a) for a in A_]; tint(.95, YEL); [bar(COAT, a+UP*1.1, b+UP*1.1, .05) for a, b in zip(Q, Q[1:])]; far() or [rod(COAT, a+UP*.57, b+UP*.57, .045) for a, b in zip(Q, Q[1:])]; [rod(COAT, q, q+UP*1.1, .05) for q in Q]
    yf = y+r+.34; zf = z1+P2(.92, .62); pipe_([(x, yf, 1.0), (x, yf, zf)]+P2([(x, y, zf), (x, y, z1+.66)], [(x, y+.39, zf)]), .07, (False, True), P2(.14, .2)); [arm((x, y+r-.03, q), (x, yf, q), .055) for q in P2((3.4, 5.4), (4., 6.6, 9.1))]
    with here(x, yf, 1.0): rev(dark(.6), [(-.10, 0), (-.10, .11), (.02, .11), (.02, .07)], 12)
def lime_screw():
    x, ys, y1 = 1.5, 16.2, 14.95; zl = DK+.08+P2(1., 1.5+.22); zs = min(zl+1.55, TOP-.02); hue = P2('98937f', STEELP); r = .16
    with here(x, 18.): rev(dark(.6), [(1.38, .17), (1.70, .17), (1.70, .24), (1.62, .24)], 14)
    tint(.85, hue); m = PAINT if not TWO else STAINLESS; tube_(m, (x, 18.40, 1.25), (x, ys-.17, 1.25), .17, 16); motor_on((x, 18.42, 1.25), (0, 1, 0), .15, .36, MOT); iron_post(x, 17.25, 1.10, .14); block_(x, ys, 1.05, .40, .40)
    tube_(m, (x, ys, 1.06), (x, ys, zs), r, 16); far() or [collar((x, ys, q), UP, r) for q in (1.52, 3.3, 5.0, zs-.62)]; far() or arm((x, 15.42, DK-.36), (x, ys-.1, DK-.36), .08); motor_on((x+r, ys, zs-.16), (1, 0, 0), .13, .34, MOT)
    [arm((x+k, ys+.1, q), (x+k, 18.-P2(1.08, 1.22)+.05, q), .05) for q in P2((4.6,), (4.6, 6.4)) for k in (-.11, .11)]
    d = ys-y1; z = zs-.36; tube_(m, (x, ys, z), (x, y1, z-d), .14, 14); tube_(m, (x, y1, z-d+.12), (x, y1, zl-.06), .15, 14); collar((x, y1, zl+.02), UP, .14)
def tube_(m, a, b, r, n=14):
    """A straight closed tube of plate."""
    if m == PAINT: return worn_tube(m, [a, b], r, n)
    gran.steel_tube([V(a), V(b)], r, .1, .95); L = (V(b)-V(a)).length
    with spot(a, V(b)-V(a)): dark(.7); far() or (cover(L, r*.98, DARK), cover(0., r*.98, DARK, None, 0, -1))


# ------------------------------------------------------------------ clear water: tank, sand filters, the raised tank
def clear():
    """The clear water runs from the drop box into its tank; a pump presses it down through two sand filters and up into the raised tank for washing."""
    r = .18; pipe_([(18.72, 9.48, 1.70), (18.72, 15.75, 1.70), (15.2, 15.75, 1.70), (15.2, 17.24, 1.70)], r, (True, True), .36); props([(18.72, 11.6, 1.70), (18.72, 14.2, 1.70), (16.6, 15.75, 1.70)], r); gate((17.55, 15.75, 1.70), (1, 0, 0), r); joints([((18.72, 12.9, 1.70), (0, 1, 0))], r)
    x, y, R, zt = 15.2, 18.7, 1.5, P2(3.1, 3.45); vessel(x, y, R, .27, zt, [(SLT, BLU), (GRN,), (BLU, BLU, GRY)], 51, CRM, (2.55, 2.95) if TWO else None, P2(.30, .20), 3, (.8, 1.7), True, 'b1a084', .8); zl = zt+P2(.28, .18)
    with here(x, y): rev(dark(.62), [(zl-.10, .20), (zl+.22, .20), (zl+.24, .15), (zl+.24, 0)], 14)
    xl = x-R-P2(.16, .16); steps_(xl, y, T, zt+P2(.55, 1.1), (-1, 0), [(q, .22) for q in (1.2, 2.6)])
    pipe_([(16.66, y, LIQ), (17.05, y, LIQ)], .13, (True, False)); pump((17.36, y, LIQ), (1, 0, 0)); q = .12; pipe_([(17.66, y, LIQ), (18.02, y, LIQ), (18.02, y, 3.10)], q, (False, False), .24); zh = P2(4.52, 6.22); pipe_([(18.02, 17.90, 3.10), (18.02, 23.35, 3.10), (18.02, 23.35, zh)], .11, (False, True), .24)
    with spot((18.02, 17.90, 3.10), 'Y'): rev(dark(.6), [(-.05, 0), (-.05, .17), (.02, .17), (.02, .11)], 12)
    check((18.02, 23.35, P2(3.72, 4.5)), UP, .11); props([(18.02, 22.15, 3.10)], .11)
def sand_filters():
    for i, y in enumerate((17.90, 19.45)):
        x, r, z1 = 19.2, .70, P2(2.95, 3.40)
        with here(x, y):
            if TWO: bowl(r, 1.62, .30, .14); wall(r, 1.62, z1, STEELP, 2, 61+i); top = dome(r, z1, .42, .10, STEELP); stripe(r, 2.15, 2.48, DARK, 36); tint(.6, STEELP); far() or [ring_(r, z-.03, z+.03, .035, ZINC, 32) for z in (1.65, z1-.03)]
            else: bowl(r, 1.60, .30, .14); old_tank(r, [1.60, 2.28, z1], [((BLU, GRY), (BLU,)), ((GRN,), (CRM, GRN))][i], 61+i, .07, 3, .7, 26); top = gore_lid(r+.02, z1, .40, ('aebfc4', '9fae95')[i], 63+i, 8, .06, .5, .45, (2, 3))
            rev(dark(.6), [(top-.05, .11), (top+.03, .11), (top+.03, .15), (top+.08, .15), (top+.08, 0)], 14 if not far() else 7); near() and bolts(top+.09, .12, 6, .025)
        legs_(x, y, .63, 1.78, .11); lid_on_wall((x-.64, y-.28, 2.30), (-.916, -.40, 0), .19); spring_valve(x+.24, y+.10, z1+.44, 90, .6)
        zb = z1-.28
        if TWO: pipe_([(18.02, y, 3.10), (18.52, y, 3.10)], .10, (False, True))
        else: pipe_([(18.02, y, 3.10), (18.02, y, zb), (18.52, y, zb)], .10, (False, True), .14)
        pipe_([(x, y, 1.34), (x, y, .58)], .10, (True, False), .12)
    r = .12; pipe_([(19.2, 19.60, .58), (19.2, 3.10, .58)], r, (False, True)); [block_(19.2, y, .58-r) for y in (5.4, 8.0, 12.6, 15.2)]; gate((19.2, 4.1, .58), (0, 1, 0), r); joints([((19.2, y, .58), (0, 1, 0)) for y in (6.9, 10.4, 14.0)], r); stripes((19.2, 6.2, .58), (0, 1, 0), r); stripes((19.2, 13.4, .58), (0, 1, 0), r)
    with spot((19.2, 19.60, .58), 'Y'): rev(dark(.6), [(-.02, r), (-.02, .19), (.04, .19), (.04, 0)], 12)
def head_tank():
    """The raised tank for washing: staves with iron hoops, or light grey steel, on braced legs; its pipe runs west to the screen."""
    x, y = 18.02, 23.9; r, z0, z1 = P2((1.55, 4.5, 6.15), (1.7, 6.2, 8.7)); q = 1.12; w = .22
    for a in (-1, 1):
        for b in (-1, 1): post(x+a*q, y+b*q, T, z0-.42, w, .62)
        girder((x+a*q, y-1.32, z0-.34), (x+a*q, y+1.32, z0-.34), .20, .20, .60)
    for b in (-1, 0, 1): girder((x-1.36, y+b*q, z0-.13), (x+1.36, y+b*q, z0-.13), .20, .22, .58)
    B = lambda s, t: girder(s, t, .12, .10, .50); Z = [(.45, z0-.55)] if not TWO else [(.45, (z0-.5)/2), ((z0-.5)/2+.1, z0-.55)]
    for lo, hi in Z if not far() else [(.45, z0-.55)]:
        for a in (-1, 1): B((x+a*(q+.04), y-q, lo), (x+a*(q+.04), y+q, hi)); far() or B((x+a*(q-.09), y+q, lo), (x+a*(q-.09), y-q, hi))
        for b in (-1, 1): B((x-q, y+b*(q+.04), lo), (x+q, y+b*(q+.04), hi)); far() or B((x+q, y+b*(q-.09), lo), (x-q, y+b*(q-.09), hi))
    if TWO: far() or [girder((x+a*q, y-q, (z0-.4)/2), (x+a*q, y+q, (z0-.4)/2), .12) for a in (-1, 1)]; far() or [girder((x-q, y+b*q, (z0-.4)/2), (x+q, y+b*q, (z0-.4)/2), .12) for b in (-1, 1)]
    with here(x, y):
        if TWO: rev(dark(.7), [(z0-.02, 0), (z0-.02, r)], 44); wall(r, z0-.02, z1, HALL, 2, 71); dome(r, z1, .62, .10, HALL, 44); stripe(r+(.05 if far() else 0), z1-.85, z1-.42, DARK, 44); tint(.62, STEELP); far() or [ring_(r, z-.03, z+.03, .03, ZINC, 44) for z in (z0+.06, z0+1.2, z1-.02)]
        else: staves_(r, z0-.02, z1, 5, 7, 34); board_lid(r+.10, z1-.02, .52, 8, .16, .80, 30)
    TWO and (spring_valve(x, y, z1+.74, 200))
    xl = x-r-.15; steps_(xl, y, T, z1+P2(.35, .75), (-1, 0), [(z, h) for z, h in ((2.4, .15+r-q), (z0+.45, .20), (z1-.3, .20))]); girder((x-q, y-q, 2.4), (x-q, y+q, 2.4), .10, .10, .55)
    zw = 4.2; xw = 16.69; yw = 24.45; rw = .07; pipe_([(xw, yw, z0-.01), (xw, yw, zw), (3.10, yw, zw)], rw, (True, False), .16); [iron_post(a, yw, zw-rw+.01, .10) for a in (6.6, 9.4, 12.0, 14.95)]; gate((15.8, yw, zw), (1, 0, 0), rw)
    with spot((3.10, yw, zw), 'X'): rev(dark(.6), [(-.03, 0), (-.03, .12), (.03, .12), (.03, rw)], 10)
    far() or [rod(bare(.8), (a, yw, zw), (a, yw, zw-.17), .05) for a in (3.25, 3.60, 3.95, 4.30)]


# ------------------------------------------------------------------ mud: pumps, tank, press, belt
def mud():
    """From the pit two ways: south to the edge, or north into the mud tank, from which the press pump draws."""
    r = .16; pipe_([(11., 8.02, LIQ), (11., 1.30, LIQ)], r, (True, False)); pump((11., 1.0, LIQ), (0, -1, 0)); pipe_([(11., .70, LIQ), (11., .56, LIQ)], .15, (False, False)); port_at('S', 11., .15, PIPE, LIQ, .58); gate((11., 2.60, LIQ), (0, 1, 0), r); [block_(11., y, LIQ-r) for y in (3.9, 6.4)]; joints([((11., 5.1, LIQ), (0, 1, 0))], r); stripes((11., .28, LIQ), (0, 1, 0), .15)
    pipe_([(3.85, 3., 1.03), (3.85, 3., .58), (10.3, 3., .58), (10.3, 1.7, .58), (10.87, 1.7, .58)], .10, (True, True), .20); gate((5.5, 3., .58), (1, 0, 0), .10); [block_(x, 3., .48) for x in (7.0, 8.9)]
    r = .15; pipe_([(11., 9.98, LIQ), (11., 16.70, LIQ)], r, (True, False)); gate((11., 15.6, LIQ), (0, 1, 0), r); [block_(11., y, LIQ-r) for y in (11.6, 14.4)]; joints([((11., 13., LIQ), (0, 1, 0))], r); pump((11., 17., LIQ), (0, 1, 0)); pipe_([(11., 17.30, LIQ), (11., 17.80, LIQ), (8.47, 17.80, LIQ)], r, (False, True), .30)
    zs = WL-.29; pipe_([(11., 16.30, zs), (11., 17.80, zs-.02), (8.47, 17.80, zs-.06)], .10, (True, True), .22); joints([((11., 16.68, zs), (0, 1, 0))], .10); iron_post(9.75, 18.12, zs-.17, .10); arm((9.75, 18.16, zs-.17), (9.75, 17.74, zs-.17), .07)
    zt = P2(3.12, 3.62); top = vessel(7.2, 17.8, 1.3, .27, zt, [(SLT, GRN), (GRN, GRY), (CRM, BLU)], 81, 'c', None, None, 3, (.75, 1.9), True, '68685a', .55); stirrer(7.2, 17.8, top-.01, .22, .88, .42); hatch_(7.86, 17.14, top-.01, .24)
    # The press pump: two plungers side by side, driven from the side.
    pipe_([(5.92, 17.8, LIQ), (5.30, 17.8, LIQ)], .13, (True, False)); tint(.60); block(4.50, 5.44, 17.40, 18.20, T, .36, CON); m = dark(.6); block(4.58, 5.36, 17.55, 18.02, .36, .95, m)
    for x in (4.78, 5.16):
        with here(x, 17.78): tint(.9, BLU if not TWO else STEELP); rev(PAINT if not TWO else ZINC, [(.95, .15), (1.32, .15), (1.32, .17), (1.38, .17), (1.38, 0)], 16)
    motor_on((4.97, 18.02, .68), (0, 1, 0), .17, .34, MOT, .20); H = P2(3.72, 3.85); pipe_([(4.60, 17.8, LIQ), (4.10, 17.8, LIQ), (4.10, 19.62, LIQ), (4.10, 19.62, H), (4.10, 21., H), (4.76, 21., H)], .11, (True, True), .24); gate((4.10, 18.75, LIQ), (0, 1, 0), .11); joints([((4.10, 19.62, 2.2), UP)], .11); far() or arm((4.96, 19.62, PZ-.225), (4.18, 19.62, PZ-.225), .07)
PZ = 2.95                                             # the floor of the press
def press_stand():
    zb = PZ; X = (5.0, 7.45, 9.9, 12.1); ys, yn = 20.2, 21.86
    for y in (ys, yn): [post(x, y, T, zb-.24, .20, .55) for x in X]; girder((4.86, y, zb-.13), (12.24, y, zb-.13), .20, .22, .55)
    for x in (4.96, 12.14): girder((x, 20.05, zb-.34), (x, 22.0, zb-.34), .18, .18, .5)
    far() or [bar(dark(.42), (a, yn+.02, .45), (b, yn+.02, zb-.30), .07) for a, b in ((5.05, 7.4), (7.5, 9.85), (12.05, 9.95))]; w0 = P2(19.28, 19.22); w1 = P2(20.08, 19.97)
    deck(4.92, 12.22, w0, w1, zb, 'y', 30, 9, .62); [girder((x, w0+.03, zb-.17), (x, 20.12, zb-.17), .12, .14, .5) for x in X]; far() or [bar(dark(.45), (x, w0+.12, zb-.22), (x, 20.14, zb-1.0), .07) for x in X]
    rails([(4.97, w1-.05, zb), (4.97, w0+.05, zb), (12.17, w0+.05, zb)]); steps_(12.40, 19.62, T, zb+1.1, (1, 0), [(zb-.07, .20)])
def hopper():
    zb = PZ; a = [(5.08, 20.40), (10.2, 20.40), (10.2, 21.64), (5.08, 21.64)]; b = [(5.08, 20.74), (10.2, 20.74), (10.2, 21.26), (5.08, 21.26)]; mid = V((7.6, 21., 2.6)); m = PAINT if not TWO else COAT; e = random.Random(5)
    for i in range(4):
        j = (i+1) % 4; n = 6 if i % 2 == 0 and near() else 1
        for k in range(n): u, w = k/n, (k+1)/n; q = [V((*a[i], zb-.09)).lerp(V((*a[j], zb-.09)), t) for t in (u, w)]; s = [V((*b[i], 1.62)).lerp(V((*b[j], 1.62)), t) for t in (w, u)]; q += s; q = q if (q[1]-q[0]).cross(q[2]-q[0]).dot((q[0]+q[2])/2-mid) > 0 else q[::-1]; c = lin(e.choice((GRY, SLT, CRM)) if not TWO else STEELP, e.uniform(.62, .85)); faces(m, q, [(0, 1, 2, 3)], False, [blend(c, STAIN, .35 if not TWO else 0) if p.z < 2 else c for p in q]); faces(COAT, [V((min(max(p.x, 5.105), 10.175), p.y+math.copysign(.028, 21.-p.y), p.z)) for p in q], [(3, 2, 1, 0)], False, [lin('2c2a26')]*4)
    far() or [bar(dark(.5), V((*a[i], zb-.09)), V((*a[(i+1) % 4], zb-.09)), .07) for i in range(4)]; far() or [bar(dark(.5), V((*b[i], 1.64)), V((*b[(i+1) % 4], 1.64)), .05) for i in range(4)]
def press():
    """Many plates in their frames, each with its cloth, pushed together between a fixed head and a moving one: by a screw with a hand wheel and a motor at G1, by an oil-driven ram at G2."""
    zb, h, zc, w, n = PZ, P2(1.2, 1.4), P2(3.72, 3.85), P2(.60, .68), P2(26, 40); x0, x1 = 5.2, 10.1; e = random.Random(17); s = w+.10; pw = PAINT if not TWO else WARM
    for t in (-1, 1): far() or bar(dark(.50) if not TWO else bare(.75), (4.75, 21+t*s, zc), (12.05, 21+t*s, zc), .12, .24)
    old_block(4.72, 5.10, 21-w-.10, 21+w+.10, zb-.03, zc+h/2+.10, P2(BLU, '4a5256'), 3); old_block(10.16, 10.52, 21-w, 21+w, zc-h/2, zc+h/2+.05, P2(BLU, '4a5256'), 4); [far() or box(dark(.5), (10.34, 21+t*s, zc+.17), (.22, .16, .12)) for t in (-1, 1)]
    hues = ((CRM, BLU, GRN, CRM, SLT) if not TWO else ('d8d5cb', 'cfccc2', 'd3d3cd')); d = (x1-x0)/n
    if far(): n_ = 9; D = (x1-x0)/n_; [(tint(.80, hues[i % len(hues)]), block(x0+D*i+.02, x0+D*(i+.62), 21-w, 21+w, zc-h/2, zc+h/2, pw)) for i in range(n_)]; tint(.5, '8c8371'); block(x0, x1, 21-w+.05, 21+w-.05, zc-h/2+.04, zc+h/2-.05, COAT)
    else:
        for i in range(n):
            x = x0+d*i; v = e.uniform(.52, .78) if not TWO else e.uniform(.90, 1.02); press_plate(x+.012, x+d*.66, 21-w, 21+w, zc-h/2, zc+h/2, lin(hues[(i*2+(i % 5 == 0)) % len(hues)], v), pw, e); tint(e.uniform(.40, .62), '9c8a6e' if not TWO else 'c3c2ba'); o = e.uniform(-.015, .02); block(x+d*.70, x+d*.96, 21-w+.03, 21+w-.03, zc-h/2+.03, zc+h/2-.01+o, COAT)
            if near(): dark(.45); [box(RUST if not TWO else COAT, (x+d*.38, 21+t*s, zc+.145), (d*.42, .20, .07)) for t in ((-1, 1) if not TWO else (-1,))]
            if near() and not TWO and e.random() < .6: elec.run1(V((x+d*.4, 21-w-.001, zc+h/2-.05)), (1, 0, 0), (0, -1, 0), .05, e.uniform(.2, .7), lin('8a7660', .9), e)
    old_block(11.72, 12.10, 21-s-.09, 21+s+.09, zb-.03, zc+.52, P2('6a5240', HALL), 6)
    if TWO:
        bright_rod((10.52, 21, zc), (11.74, 21, zc), .125); bright_rod((12.08, 21, zc), (12.80, 21, zc), .24); 
        with spot((12.80, 21, zc), 'X'): rev(dark(.7), [(-.06, .24), (-.06, .28), (.05, .28), (.05, .22), (.05, 0)], 22)
        for k, x in enumerate((12.22, 12.62)): tint(.85, DARK); tube(COAT, [(x, 21, zc+.22), (x, 21., zc+.42), (x, 21.5+.0*k, zc+.42), (x, 22.36, zc+.2), (x, 22.36, 2.62), (x, 22.52, 2.62)], .035, 7, .16)
    else:
        rod(bare(.8), (10.5, 21, zc), (12.42, 21, zc), .17); near() and (dark(.6), [box(RUST, (10.62+.12*i, 21, zc), (.03, .20, .20), 0) for i in range(9)])
        with spot((12.46, 21, zc), 'X'): dark(.55); wheel_(.50, .035); rev(dark(.5), [(-.10, 0), (-.10, .13), (.06, .13), (.06, 0)], 14)
        block(12.10, 12.44, 20.74, 21.26, zc-.98, zc-.60, dark(.55)); motor_on((12.27, 21.26, zc-.78), (0, 1, 0), .16, .28, MOT); con_chain(zc)
    gutter = zc-h/2-.03; far() or [rod(bare(.75), (x0+.1+(x1-x0)*i/12, 21-w-.01, zc-h/2+.10), (x0+.1+(x1-x0)*i/12, P2(20.23, 20.16), gutter+.05), .05) for i in range(12 if near() else 6)]
def press_plate(x0, x1, y0, y1, z0, z1, c, m, e):
    """One plate: at G1 its paint is brown with mud from below and along its edges."""
    mud_ = lin('4d3d2c'); k = [e.uniform(.45, .85), e.uniform(.12, .40), e.uniform(.15, .50)] if not TWO else [.10, 0., 0.]; Z = [z0, z0+(z1-z0)*e.uniform(.25, .5), z1]; P_ = [(x, y, z) for z in Z for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; K = [blend(c, mud_, q) for q in k for _ in range(4)]; u, w = e.random(), e.random()
    faces(m, P_, [(4*j+i, 4*j+(i+1) % 4, 4*j+4+(i+1) % 4, 4*j+4+i) for j in (0, 1) for i in range(4)]+[(8, 9, 10, 11), (3, 2, 1, 0)], False, K, [(u+(p[0]+p[1])*.5, w+p[2]*.5) for p in P_])
def con_chain(zc):
    if far(): return
    with spot((12.38, 21, zc-.78), 'X'): rev(dark(.5), [(-.02, 0), (-.02, .11), (.03, .11), (.03, 0)], 12)
    tint(.3); [rod(RUST, (12.40, 21+k*.12, zc), (12.40, 21+k*.10, zc-.78), .035) for k in (-1, 1)]
def bright_rod(a, b, r): gran.steel_tube([V(a), V(b)], r, .1, 1.05)
def old_block(x0, x1, y0, y1, z0, z1, hue, seed):
    """A heavy cast head: chipped plate at G1, a cased block with cut corners at G2."""
    if TWO: gran.housing(x0, x1, y0, y1, .04, [(z0, 0), (z1, 0)], None if hue == STEELP else hue, 1., seed, (), True, True)
    else: con.chest(x0, x1, y0, y1, z0, z1, (hue,), seed, (1, 1), 1)
def press_house():
    """G2: a cover over the plates, with four panes towards the front and lamps behind them."""
    zb, zc, h = PZ, 3.85, 1.4; zr = zc+h/2+.55; x0, x1, y0, y1 = 4.60, 12.30, 20.02, 22.04; hole = (.22, 7.48, 3.18, zr-.20); K = .10; mid = (8.4, 21.); foot = zb-.02
    gran.walled((x0+K, y0), (x1-K, y0), foot, zr, hole, mid, HALL, .98, 2); far() or gran.inside(V((x0+.06, y1-.10, 0)), V((x1-.06, y1-.10, 0)), foot, zr, (.25, .5, .75)); q = gran.outline(x0, x1, y0, y1, K, 0.)
    for i in (1, 2, 3, 4, 5, 6, 7): a, b = q[i], q[(i+1) % 8]; gran.plate([(*a.xy, foot), (*b.xy, foot), (*b.xy, zr), (*a.xy, zr)], (*mid, 4.), .98, 3+i, HALL); near() and i in (2, 6) and gran.plate([(b.x*.997+mid[0]*.003, b.y, foot), (a.x*.997+mid[0]*.003, a.y, foot), (a.x*.997+mid[0]*.003, a.y, zr), (b.x*.997+mid[0]*.003, b.y, zr)], (a.x+(1 if i == 2 else -1), 21., 4.), .5, 3, HALL)
    a, b = x0+K, x1-K; L = b-a; k = 4; [gran.sash((a, y0), (b, y0), (hole[0]+(hole[1]-hole[0])*i/k+(.05 if i else 0), hole[0]+(hole[1]-hole[0])*(i+1)/k-(.05 if i < k-1 else 0), hole[2], hole[3]), .08, 'a9aba7', None, 0, .03, .92) for i in range(k)]
    [gran.glare([(a+hole[0]+(hole[1]-hole[0])*i/k+.06, y0-.035, hole[2]+.03), (a+hole[0]+(hole[1]-hole[0])*(i+1)/k-.06, y0-.035, hole[2]+.03), (a+hole[0]+(hole[1]-hole[0])*(i+1)/k-.06, y0-.035, hole[3]-.03), (a+hole[0]+(hole[1]-hole[0])*i/k+.06, y0-.035, hole[3]-.03)], .10+.13*(i % 2), .20, .22) for i in range(k)]
    gran.housing(x0-.05, x1+.05, y0-.05, y1+.05, .14, [(zr-.03, 0), (zr+.16, 0), (zr+.42, .42)], HALL, 1.02, 5, (), True, True); far() or (tint(1.), [box(LAMP, (x0+1.1+1.84*i, 20.42, zr-.06), (1.3, .12, .04)) for i in range(k)], [box(LAMP, (x0+1.1+1.84*i, 21.915, 4.88), (1.3, .05, .07)) for i in range(k)])
    # The rear and the ends: a dark band, joints and two louvres, for the owner looks at them as much as at the front.
    rear = [V((p.x, p.y, 0)) for p in gran.outline(x0, x1, y0, y1, K, 0.)]; gran.belt([rear[4], rear[5]], zr-.62, zr-.30, .012, DARK); near() and [gran.belt([V((x+.012, rear[4].y, 0)), V((x-.012, rear[4].y, 0))], foot+.08, zr-.04, .016, '6f7476') for x in (6.14, 7.68, 9.22, 10.76)]; far() or [gran.louvres((x+.55, y1), (x-.55, y1), 3.42, 4.02, 5, DARK) for x in (6.91, 9.99)]
    for x in (6.6, 10.2):
        with here(x, 21.0, zr+.40): tint(.9, STEELP); rev(ZINC, [(0, .26), (.05, .26), (.05, .20), (.26, .20), (.26, .27), (.33, .27), (.37, .20), (.37, 0)], 20)
def filtrate():
    """What the press squeezes out runs along a gutter into the return tank."""
    h = P2(1.2, 1.4); zc = P2(3.72, 3.85); z = zc-h/2-.03; m = PAINT if not TWO else ZINC; tint(.75, GRY); y = P2(20.21, 20.135)
    P_ = [(x, y+dy, z+dz-.004*(10.3-x)) for x in (10.3, 4.55) for dy, dz in ((-.065, .10), (-.055, -.02), (.055, -.02), (.065, .10))]; faces(m, P_, [f for i in range(3) for f in ((i, i+1, 5+i, 4+i), (4+i, 5+i, i+1, i))])
    far() or [block(x-.04, x+.04, y-.05, y+.05, PZ-.03, z-.015, dark(.5)) for x in (5.4, 7.45, 9.9)]; pipe_([(4.60, y, z-.01), (1.62, y, z-.03), (1.62, 21.0, z-.03), (1.62, 21.0, 2.47)], .07, (True, True), .18); far() or iron_post(3.35, y, z-.09, .09)
def cakes():
    """The belt under the hopper carries the cakes, the sand and the clods to the east edge."""
    z = BELT; x0, x1 = 2.85, 19.98; y = 21.; tint(.34, '3b3d3c'); block(x0, x1, y-.47, y+.47, z-.07, z, COAT); hue = P2('7c6c57', '9a9c99')
    for t in (-1, 1):
        if TWO: tint(.85, '7d8180'); block(x0-.03, x1-.10, y+t*.55-.035, y+t*.55+.035, z-.18, z+.20, COAT)
        else: e = random.Random(5+t); n = 6 if not far() else 1; [con.plank(x0+(x1-.1-x0)*i/n+.01, x0+(x1-.1-x0)*(i+1)/n-.01, y+t*.55-.04, y+t*.55+.04, z-.18, z+.20, 'x', e.uniform(.62, .95), e) for i in range(n)]
        block(x1-.12, 20., *sorted((y+t*.50, y+t*.69)), z-.32, z+.42, dark(.55))
    for q in (z-.36, z+.38): block(x1-.12, 20., y-.69, y+.69, q, q+.09, dark(.55))
    for x in (3.15, 6.2, 8.7, 11.1, 13.6, 16.1, 18.6):
        for t in (-1, 1): iron_post(x, y+t*.44, z-.08, .09)
        far() or bar(dark(.5), (x, y-.5, z-.12), (x, y+.5, z-.12), .08)
    far() or [rod(bare(.7), (x, y-.46, z-.09), (x, y+.46, z-.09), .11) for x in (4.6, 7.4, 9.9, 12.3, 14.8, 17.3)]; rod(bare(.7), (x0+.10, y-.60, z-.10), (x0+.10, y+.60, z-.10), .20); motor_on((x0+.10, y-.62, z-.10), (0, -1, 0), .14, .34, MOT)
    e = random.Random(13); near_n = 46 if near() else 26 if not far() else 8; [lump(e.uniform(5.4, 19.5), y+e.uniform(-.24, .24), z, e.uniform(.12, .24)*(1 if not far() else 1.7), e, '4f3f2e' if not TWO else '4e4337', .50) for _ in range(near_n)]
def lump(x, y, z, s, e, hue, flat=.7):
    """An irregular clod or broken cake lying at x, y on the height z (or on a slope: z is a function): no two faces alike, dark at its foot."""
    z = z(x, y) if callable(z) else z; c = lin(hue, e.uniform(.60, 1.10)); a0 = e.uniform(0, 6); k = 6 if near() else 4; R_ = ((-.02, 1., .55), (s*flat*.55, e.uniform(.80, 1.), .85), (s*flat, e.uniform(.35, .6), 1.12)) if near() else ((-.02, 1., .6), (s*flat, .6, 1.)); q = e.uniform(.55, 1.); t = e.uniform(0, 3); P_, K = [], []
    for h, w, v in R_:
        for i in range(k): p = polar(s*w*e.uniform(.72, 1.14), a0+math.tau*(i+e.uniform(-.2, .2))/k); u = V((math.cos(t), math.sin(t), 0)); p = p-u*p.dot(u)*(1-q); P_.append(V((x, y, z+h*e.uniform(.8, 1.15)))+p); K.append([g_*v*e.uniform(.82, 1.12) for g_ in c])
    n = len(R_); faces(COAT, P_, [(j*k+i, j*k+(i+1) % k, (j+1)*k+(i+1) % k, (j+1)*k+i) for j in range(n-1) for i in range(k)]+[tuple(range((n-1)*k, n*k))], False, K)


# ------------------------------------------------------------------ washing: spoil and sand
SCREEN = (3.0, 4.5)
def S(y): return 3.15+(y-22.25)*.23
def bulk_inlet():
    z = BELT; y = 25.; tint(.34, '3b3d3c'); block(.02, 1.12, y-.45, y+.45, z-.07, z, COAT)
    for t in (-1, 1): tint(.75, '7c6c57' if not TWO else '7d8180'); block(.12, 1.10, y+t*.50-.04, y+t*.50+.04, z-.16, z+.24, PAINT if not TWO else COAT); block(0, .12, *sorted((y+t*.50, y+t*.69)), z-.32, z+.42, dark(.55)); iron_post(.55, y+t*.40, z-.07, .09)
    for q in (z-.36, z+.38): block(0, .12, y-.69, y+.69, q, q+.09, dark(.55))
    e = random.Random(3); [lump(e.uniform(.22, .95), y+e.uniform(-.25, .25), z, e.uniform(.12, .20), e, '54402c') for _ in range(9 if not far() else 3)]
def lift():
    """The bucket lift: a tall case of plates with a slot in which one sees the buckets, a head with its motor, a round chute at 45 degrees to the screen."""
    x0, x1, y0, y1 = 1.08, 1.98, 24.5, 25.5; zt = P2(6.72, 6.95); zh = zt-.92; hues = [(GRN, GRY), (BLU, GRY), (BLU, SLT)]; ym = 24.40
    if TWO: gran.housing(x0-.04, x1+.04, y0-.04, y1+.04, .06, [(T, 0), (1.55, 0)], '4a5256', .95, 2); gran.housing(x0, x1, y0, y1, .05, [(1.55, 0), (zh, 0)], HALL, .98, 7, (), False); gran.housing(x0-.09, x1+.09, y0-.08, y1+.08, .10, [(zh-.04, .07), (zh+.12, 0), (zt-.20, 0), (zt, .20)], None, 1., 5, (), True, True); far() or [gran.belt(gran.outline(x0, x1, y0, y1, .05, z), z-.035, z+.035, .02, '6d7374') for z in (2.9, 4.3)]
    else:
        block(x0-.05, x1+.05, y0-.05, y1+.05, T, 1.55, dark(.55)); zs = [1.55+(zh-1.55)*k/3 for k in range(4)]; [con.chest(x0, x1, y0, y1, a, b, hues[k], 90+k, (1, 1), 1) for k, (a, b) in enumerate(zip(zs, zs[1:]))]; [far() or gran.belt(gran.outline(x0, x1, y0, y1, .01, z), z-.045, z+.045, .03, '5b4a3d', .8, (), RUST) for z in zs[1:]]
        hood([(x0-.10, x1+.10, y0-.08, y1+.08, zh-.02), (x0-.10, x1+.10, y0-.08, y1+.08, zt-.24), (x0+.12, x1-.12, y0+.14, y1-.14, zt)], CRM, 95)
    if not far():
        dark(.32) if not TWO else tint(.6, '2b3032'); block(1.34, 1.72, y0-.025, y0+.01, 2.15, zh-.35, RUST if not TWO else COAT); m = dark(.5); [box(m, (x, y0-.04, (2.15+zh-.35)/2), (.05, .05, zh-.35-2.15+.05)) for x in (1.32, 1.74)]
        for z in [2.30+.40*k for k in range(int((zh-.45-2.30)/.40)+1)]: tint(.62, '8d8c83' if not TWO else STEELP); g.hexa(ZINC, [V((x, y, z+q)) for q, d in ((0, .08), (.17, .13)) for x, y in ((1.38, y0-d), (1.68, y0-d), (1.68, y0-.02), (1.38, y0-.02))])
    motor_on((1.53, y0-.10, zt-.52), (0, -1, 0), .17, .40, MOT); far() or (block(1.36, 1.70, 23.98, y0-.05, zt-.78, zt-.71, dark(.5)), bar(dark(.5), (1.53, 24.02, zt-.76), (1.53, y0-.03, zt-1.12), .07))
    a, b = V((1.93, 25., 6.05)), V((3.42, 25., 4.56)); r = .23; m = dark(.52) if not TWO else None
    if TWO: gran.steel_tube([a, b], r, .1, .95); gran.steel_tube([V((3.42, 25., 4.78)), V((3.42, 25., 4.18))], .27, .1, .8); [collar(a.lerp(b, t), b-a, r) for t in (.10, .92)]
    else: worn_dark([a, b], r); worn_dark([V((3.42, 25., 4.80)), V((3.42, 25., 4.18))], .27); [collar(a.lerp(b, t), b-a, r) for t in (.10, .5, .90)]
    with here(3.42, 25., 4.80): rev(dark(.5), [(-.01, .27), (.03, .25), (.03, 0)], 16)
    far() or (iron_post(2.42, 25.25, 5.30, .09, T), arm((2.42, 25.27, 5.26), (2.42, 24.95, 5.26), .07))
def worn_dark(pts, r):
    """A tube of dark rusty sheet."""
    tint(.62); plain_tube(RUST, pts, r, 14, .1)
def hood(levels, hue, seed):
    """A small roof of old plate from (x0, x1, y0, y1, z) levels."""
    e = random.Random(seed); R_ = [[(a, c), (b, c), (b, d), (a, d)] for a, b, c, d, _ in levels]; Z = [q[-1] for q in levels]
    for j in range(len(levels)-1):
        for i in range(4): k = (i+1) % 4; base = lin(hue, e.uniform(.85, 1.05)); s = e.random(); q = [(*R_[j][i], Z[j]), (*R_[j][k], Z[j]), (*R_[j+1][k], Z[j+1]), (*R_[j+1][i], Z[j+1])]; faces(PAINT, q, [(0, 1, 2, 3)], False, [blend(base, STAIN, e.uniform(.05, .5)) for _ in range(4)], [(s, s), (s+.4, s), (s+.4, s+.4), (s, s+.4)])
    faces(PAINT, [(*p, Z[-1]) for p in R_[-1]], [(0, 1, 2, 3)], False, [blend(lin(hue), STAIN, .3)]*4); near() and [bar(dark(.45), V((*R_[j][i], Z[j])), V((*R_[j+1][i], Z[j+1])), .04) for j in range(len(levels)-1) for i in range(4)]
def screen():
    """The shaking screen: a sloping box on springs with a grid on which the clods stay, a pan below that leads sand and water into the trough, a steep chute for the clods down to the belt."""
    x0, x1 = SCREEN; m = PAINT if not TWO else COAT; hue = P2(GRN, HALL); e = random.Random(21)
    def sl(q0, q1, y0, y1, a, b, mat): g.hexa(mat, [V((x, y, S(y)+z)) for z in (a, b) for x, y in ((q0, y0), (q1, y0), (q1, y1), (q0, y1))])
    for a, b in ((x0-.06, x0+.01), (x1-.01, x1+.06)):
        for k in range(3 if not TWO and near() else 1): n = 3 if not TWO and near() else 1; tint(e.uniform(.72, 1.), hue); sl(a, b, 22.30+3.12*k/n, 22.30+3.12*(k+1)/n-.005, 0, .42, m)
        far() or (dark(.55), sl(a-.01, b+.01, 22.29, 25.43, .40, .46, RUST if not TWO else COAT))
    tint(.85, hue); sl(x0, x1, 25.36, 25.42, 0, .42, m); tint(.30, '4d4033'); sl(x0, x1, 22.32, 25.36, .06, .10, COAT)
    if not far(): m_ = bare(.55); [sl(x0, x1, y, y+.045, .10, .135, m_) for y in [22.42+.20*k for k in range(15)]]; [sl(x, x+.05, 22.32, 25.36, .11, .15, m_) for x in (3.5, 4.0)]
    top = lambda x, y: S(y)+.12; [lump(e.uniform(x0+.14, x1-.14), 22.5+2.75*e.random()**.8, top, e.uniform(.08, .20)*(1 if not far() else 1.6), e, '523b27' if not TWO else '4b3a2b', .75) for _ in range(58 if near() else 30 if not far() else 10)]
    yb, za, zq = 23.62, S(25.36)-.05, 2.80; q = lin('6b655a', .7); faces(COAT, [(x, y, z) for y, z in ((25.36, za), (yb, zq)) for x in (x0+.02, x1-.02)], [(0, 1, 3, 2), (2, 3, 1, 0)], False, [q]*4); far() or [faces(COAT, [(x, 25.36, za), (x, yb, zq), (x, yb, zq+.12), (x, 25.36, S(25.36))], [(0, 1, 2, 3), (3, 2, 1, 0)], False, [q]*4) for x in (x0+.02, x1-.02)]
    for x, d in ((x0-.20, 1), (x1+.20, -1)):
        for y in (22.33, 25.22):
            post(x, y, T, S(y)-.16, .16, .55); far() or (box(dark(.5), (x+d*.05, y, S(y)+.12), (.20, .14, .10)), tint(.7, '8d8c83'), rev_at_(ZINC, (x, y, S(y)-.17), [(0, .05), (0, .085), (.06, .06), (.10, .085), (.14, .06), (.18, .085), (.24, .06), (.24, 0)], 10))
    motor_on((x1+.07, 23.9, S(23.9)+.22), (1, 0, 0), .15, .36, MOT); far() or box(dark(.5), (x1+.20, 23.9, S(23.9)+.03), (.30, .30, .05))
    xa, xb = x0+.05, x1-.05; A_, B_ = (22.34, S(22.34)-.02), (21.50, 1.42); tint(.68, GRY); q = [(x, y, z) for y, z in (A_, B_) for x in (xa, xb)]; faces(m, q, [(0, 1, 3, 2), (2, 3, 1, 0)]); [faces(m, [(x, *A_), (x, *B_), (x, B_[0], B_[1]+.26), (x, A_[0], A_[1]+.30)], [(0, 1, 2, 3), (3, 2, 1, 0)]) for x in (xa, xb)]; far() or [bar(dark(.5), (x, B_[0]+.17, B_[1]+.36), (x, B_[0]+.17, T), .07) for x in (xa-.04, xb+.04)]; far() or bar(dark(.5), (xa-.07, B_[0]+.17, B_[1]+.30), (xb+.07, B_[0]+.17, B_[1]+.30), .07)
def rev_at_(m, p, prof, n):
    with here(*p): rev(m, prof, n)
XA, XB, Y0, Y1 = 2.4, 10.7, 22.5, 23.7
def Zb(x): return 1.5+(x-XA)*.272
AXIS = (V((XA+.32, 23.1, Zb(XA+.32)+.60)), V((XB+.06, 23.1, Zb(XB+.06)+.60)))
def trough():
    """The trough of the sand spiral: water stands in its low end, wet sand lies on its floor, its upper end stands out of the water."""
    m = PAINT if not TWO else COAT; hue = P2(GRY, HALL); e = random.Random(31); top = lambda x: 2.73 if x < 4.6 else Zb(x)+.95; X_ = [XA, 3.5, 4.6, 6.5, 8.6, XB]
    for y, out in ((Y0, -1), (Y1, 1)):
        for a, b in zip(X_, X_[1:]):
            t1 = top(b) if b > 4.6 else 2.73; t0 = 2.73 if a <= 4.6 else top(a); c = lin(e.choice((GRY, GRY, CRM)) if not TWO else HALL, e.uniform(.78, .98)); q = [(a, y, Zb(a)), (b, y, Zb(b)), (b, y, t1), (a, y, t0)]; s = e.random(); K = [blend(c, STAIN, (e.uniform(.1, .5) if not TWO else 0)*k) for k in (1.2, 1.2, .7, .7)]; faces(m, q, [(0, 1, 2, 3)[::-out]], False, K, [(s+p[0]*.35, s+p[2]*.35) for p in q]); faces(COAT, [(p[0], p[1]-out*.03, p[2]) for p in q], [(0, 1, 2, 3)[::out]], False, [[v*.55 for v in c]]*4); far() or bar(dark(.55), q[3], q[2], .09, .09)
            far() or a == XA or bar(dark(.55), (a, y+out*.03, Zb(a)-.02), (a, y+out*.03, t0+.03), .08)
        far() or bar(dark(.5), (XA, y, Zb(XA)), (XB, y, Zb(XB)), .08)
    faces(COAT, [(x, y, Zb(x)) for x in (XA, XB) for y in (Y0, Y1)], [(0, 1, 3, 2), (2, 3, 1, 0)], False, [lin('5d574c')]*4); tint(.8, hue); block(XA-.02, XA+.03, Y0, Y1, Zb(XA), 2.50, m); lv = 2.55; xw = XA+(lv-Zb(XA))/.272
    n = 6; c0, c1 = lin('54432a'), lin('3f3725'); faces(COAT, [(XA+.03+(xw-XA-.03)*i/n, y, lv) for i in range(n+1) for y in (Y0+.03, Y1-.03)], [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)], True, [[v*e.uniform(.85, 1.15) for v in (c0 if i % 2 else c1)] for i in range(n+1) for _ in (0, 1)])
    n = 14; s0 = lin('7d6a48'); far() or faces(COAT, [(xw-.7+(XB-xw+.7)*i/n, y, Zb(xw-.7+(XB-xw+.7)*i/n)+.05+(.07 if k == 1 else .02)*(1+.5*math.sin(i*2.3+k))) for i in range(n+1) for k, y in enumerate((Y0+.03, 22.85, 23.35, Y1-.03))], [(4*i+j, 4*i+4+j, 4*i+5+j, 4*i+1+j) for i in range(n) for j in range(3)], True, [[v*e.uniform(.75, 1.05) for v in s0] for _ in range(4*n+4)])
    for x in (2.50, 5.4, 8.0, 10.35):
        [post(x, y, T, Zb(x)-.16, .16, .55) for y in (Y0+.12, Y1-.12)]; girder((x, Y0-.04, Zb(x)-.10), (x, Y1+.04, Zb(x)-.10), .16, .14, .5)
    a, b = AXIS; bar(dark(.5), (a.x-.06, Y0, 2.79), (a.x-.06, Y1, 2.79), .12, .10); bar(dark(.5), (a.x-.06, 23.1, 2.79), (a.x-.06, 23.1, a.z-.02), .10); u = (b-a).normalized()
    with spot(b, b-a): rev(dark(.6), [(-.05, .09), (-.05, .24), (.10, .24), (.10, .16), (.34, .16), (.34, 0)], 18); motor_up((0, 0), .34, .20, .42, P2('7f97a2', MOT))
    bar(dark(.55), (XB+.04, Y0-.03, Zb(XB)+1.0), (XB+.04, Y1+.03, Zb(XB)+1.0), .10, .10); far() or [bar(dark(.55), (XB+.04, y, Zb(XB)), (XB+.04, y, Zb(XB)+1.0), .08) for y in (Y0, Y1)]; bar(dark(.55), (XB+.04, Y0-.02, b.z-.26), (XB+.04, Y1+.02, b.z-.26), .10); p = b+u*.55; far() or [bar(dark(.5), (XB+.04, 23.1+t*.16, b.z-.26), (p.x+.2, 23.1+t*.16, p.z-.22), .06) for t in (-1, 1)]; far() or bar(dark(.5), (p.x, 22.90, p.z-.24), (p.x, 23.30, p.z-.24), .07)
    if TWO: x0 = 6.5; c = lin(STEELP, .95); P_ = [(x, y, top(x)+z) for x in (x0, XB+.02) for y, z in ((Y0-.05, .05), (23.1, .28), (Y1+.05, .05))]; faces(ZINC, P_, [(0, 3, 4, 1), (1, 4, 5, 2), (1, 4, 3, 0), (2, 5, 4, 1)], False, [[v*k for v in c] for k in (.95, 1.05, .95)]*2); far() or [bar(dark(.6), P_[i], P_[j], .06) for i, j in ((0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (2, 5))]; far() or [bar(dark(.5), (x0, y, top(x0)), (x0, y, top(x0)+.06), .06) for y in (Y0, Y1)]; far() or [bar(dark(.62), (x, y, top(x)+.055), (x, 23.1, top(x)+.285), .05, .03) for x in (7.7, 8.9, 10.1) for y in (Y0-.05, Y1+.05)]
def spiral():
    """The screw in the trough, round its own axis."""
    L = (AXIS[1]-AXIS[0]).length; r = .43; turns = 15; n = turns*(12 if near() else 8 if not far() else 5); m = bare(.80); plain_tube(dark(.5), [(0, 0, 0), (0, 0, L)], .065, 8 if not far() else 5); bare(.85); c = lin('b0aca0' if not TWO else STEELP, .95); z0 = .12; H = (L-.30)/n
    P_, K = [], []
    for i in range(n+1): a = -math.tau*turns*i/n; z = z0+H*i; P_ += [polar(r-.15, a, z), polar(r, a, z)]; k = .85+.25*math.sin(a); K += [[v*k*.7 for v in c], [v*k for v in c]]
    faces(m, P_, [f for i in range(n) for f in ((2*i, 2*i+1, 2*i+3, 2*i+2), (2*i+2, 2*i+3, 2*i+1, 2*i))], True, K); dark(.5)
    far() or [rod(RUST if not TWO else COAT, (0, 0, z0+H*i), polar(r-.10, -math.tau*turns*i/n, z0+H*i), .05) for i in range(0, n+1, max(1, n//(turns*2)))]
def weir_box():
    """At the low end the dirty water runs over into a box and down into the return tank."""
    hue = P2(SLT, STEELP); steel_box(1.24, XA-.045, 22.62, 23.58, 1.75, 2.70, hue) if TWO else con.chest(1.24, XA-.045, 22.62, 23.58, 1.75, 2.70, (SLT, BLU), 33, (1, 1), 1); [bar(dark(.55), a, b, .08) for a, b in (((1.24, 22.62, 2.72), (XA-.05, 22.62, 2.72)), ((1.24, 23.58, 2.72), (XA-.05, 23.58, 2.72)), ((1.24, 22.62, 2.72), (1.24, 23.58, 2.72)))]; tint(1., '4d4029'); block(1.28, XA-.06, 22.66, 23.54, 2.705, 2.715, COAT)
    block(1.22, XA-.045, 22.60, 23.60, 1.71, 1.77, dark(.5)); [iron_post(x, y, 1.72, .10) for x in (1.34, 2.16) for y in (22.74, 23.46)]; pipe_([(1.62, 22.64, 2.0), (1.62, 22.22, 2.0)], .15, (False, False)); joints([((1.62, 22.44, 2.0), (0, 1, 0))], .15)
def sand_chute():
    x0, x1 = XB+.10, XB+.74; F = lambda y: y-19.98; ya, yb = 21.34, 23.66; m = PAINT if not TWO else ZINC; tint(.72, GRY); D = lambda q: faces(m, q, [(0, 1, 2, 3), (3, 2, 1, 0)]); D([(x0, ya, F(ya)), (x1, ya, F(ya)), (x1, yb, F(yb)), (x0, yb, F(yb))]); D([(x1, ya, F(ya)), (x1, yb, F(yb)), (x1, yb, F(yb)+.42), (x1, ya, F(ya)+.42)]); D([(x0, ya, F(ya)), (x0, 22.42, F(22.42)), (x0, 22.42, F(22.42)+.42), (x0, ya, F(ya)+.42)]); D([(x0, yb, F(yb)), (x1, yb, F(yb)), (x1, yb, F(yb)+.42), (x0, yb, F(yb)+.42)])
    c = lin('7d6a48', .9); far() or faces(COAT, [(x, y, F(y)+.05) for y in (ya, yb-.05) for x in (x0+.05, x1-.05)], [(0, 1, 3, 2)], False, [c]*4); [iron_post(x, y, F(y)-.02, .09) for x in (x0+.03, x1-.03) for y in (22.15, 23.55)]; far() or [bar(dark(.5), (x0-.03, y, F(y)-.04), (x1+.03, y, F(y)-.04), .08) for y in (22.15, 23.55)]
def return_tank():
    """What the washing and the press give back is stirred here and joins the feed again."""
    zt = P2(2.40, 2.50); top = vessel(1.62, 21.25, .98, .27, zt, [(GRY, SLT), (SLT, BLU), (BLU,)], 101, 'c', None, None, 3, (.7, 1.6), True, '706e60', .45); stirrer(1.95, 21.55, top-.01, .15, .60, .30); far() or box(dark(.5), (1.62, 21.0, top+.02), (.34, .34, .05))
    r = .09; z = .61; pipe_([(1.62, 20.29, z), (1.62, 19.85, z), (.30, 19.85, z), (.30, 3.12, z)], r, (True, True), .20); [block_(.30, y, z-r) for y in (5.4, 9., 12.4, 16.)]; gate((.30, 4.1, z), (0, 1, 0), r); joints([((.30, y, z), (0, 1, 0)) for y in (7.2, 10.8, 14.4)], r)


# ------------------------------------------------------------------ power
def power():
    if TWO:
        x0, x1, y0, y1 = 12.2, 15.3, 22.52, 24.2; gran.housing(x0, x1, y0, y1, .16, [(T, .03), (.42, .03), (.43, 0), (2.95, 0), (3.25, .20)], CRM, .97, 8); gran.belt(gran.outline(x0, x1, y0, y1, .16, 2.), 2.0, 2.42, .015, DARK); gran.louvres((12.55, y0), (13.65, y0), .75, 1.6, 6, DARK); gran.louvres((x1, 22.95), (x1, 23.8), .75, 1.6, 6, DARK); near() and gran.belt([V((14.0, y0-.006, 0)), V((14.02, y0-.006, 0))], .5, 1.95, .01, DARK)
        for x in (13.0, 14.2):
            with here(x, 23.36, 3.23): gran_fan(.50)
        steps_(14.75, 22.34, T, 4.3, (0, -1), [(1.2, .20), (2.7, .20)])
    else:
        con.plank(12.9, 14.9, 24.95, 25.55, T, T+.14, 'x', .7, random.Random(1)); m = dark(.80); block(13.0, 14.8, 25.08, 25.38, T+.14, 2.30, m); far() or [bar(dark(.55), a, b, .06, .04) for a, b in (((13.02, 25.385, .5), (13.02, 25.385, 2.25)), ((14.78, 25.385, .5), (14.78, 25.385, 2.25)), ((13.9, 25.385, .5), (13.9, 25.385, 2.25)), ((13.0, 25.385, 1.3), (14.8, 25.385, 1.3)))]; tint(.75, GRY); far() or block(13.15, 13.75, 25.38, 25.41, 1.42, 2.12, PAINT); dark(.42); block(12.97, 14.83, 25.05, 25.41, 2.28, 2.36, RUST)
        if not far():
            for k in range(3):
                xk = 13.30+.60*k; tint(.75, (CRM, GRY, GRN)[k]); block(xk-.20, xk+.20, 25.03, 25.09, 1.00, 1.42, PAINT)
                with spot((xk, 25.07, 1.86), (0, -1, 0)): rev(dark(.35), [(0, .19), (.05, .19), (.05, .155), (.03, .155)], 18); tint(1., 'd8d2bf'); rev(COAT, [(.03, .155), (.03, 0)], 18); near() and (tint(.3), bar(RUST, (0, 0, .036), polar(.12, .8+k, .036), .015))
                near() and bar(dark(.4), (xk, 24.99, 1.18), (xk, 24.99, 1.33), .05)
        with here(15.52, 25.02): rev(dark(.5), [(T, .40), (.32, .40), (.32, .30)], 20); course(.42, .32, 1.66, (GRY, GRN), 5, (), 3); gore_lid(.44, 1.68, .05, '7b6b57', 3, 6); [insulator(polar(.24, a)) for a in (1.2, 3.3, 5.4)]
        tint(.25, '3a3d3f'); near() and [tube(PAINT, sag((15.52+q.x, 25.02+q.y, 2.0), (14.6, 25.22, 2.33), .06, 6), .018, 5) for q in (polar(.24, a) for a in (1.2, 3.3, 5.4))]
        spare_plates()
    # The bridge's current: in an iron conduit on the slab to the middle, up inside the column to the slip rings.
    m = dark(.55); xc = 11.40; W_ = P2([(13.4, 25.06), (13.4, 24.72), (11.70, 24.72), (11.70, 20.0), (xc, 20.0), (xc, 9.0), (11.06, 9.0)], [(13.9, 24.18), (13.9, 24.72), (11.70, 24.72), (11.70, 20.0), (xc, 20.0), (xc, 9.0), (11.06, 9.0)])
    far() or [box(m, ((a[0]+b[0])/2, (a[1]+b[1])/2, T+.04), (max(.08, abs(a[0]-b[0])+.08), max(.08, abs(a[1]-b[1])+.08), .08)) for a, b in zip(W_, W_[1:])]; far() or bar(m, (11.06, 9.0, T), (11.06, 9.0, .52), .08)
def insulator(q):
    with here(q.x, q.y): tint(.9, 'b49a80'); rev(COAT, [(1.70, .075), (1.76, .045), (1.80, .075), (1.85, .045), (1.89, .07), (1.95, .035), (2.0, .035), (2.0, 0)], 9)
def gran_fan(r):
    """A fan in a round hood on a flat roof."""
    tint(.9, 'a3a6a5'); rev(ZINC, [(0, r+.10), (.10, r+.08), (.30, r+.03), (.32, r-.02), (.05, r-.02)], 24); tint(.10); rev(BLACK, [(.06, r), (.06, 0)], 20); tint(.7, DARK); rev(COAT, [(.10, .13), (.26, .13), (.30, .08), (.30, 0)], 12)
    if far(): return
    for i in range(5): a = math.tau*i/5; u, s = polar(1, a), polar(1, a+math.pi/2); tint(.75, STEELP); g.hexa(ZINC, [u*q+s*w+UP*(.18+w*.3+d) for d in (0, .02) for q, w in ((.12, -.09), (r-.05, -.16), (r-.05, .16), (.12, .09))])
    near() and (dark(.6), [bar(COAT, polar(r, a, .315), polar(r, a+math.pi, .315), .025) for a in (0, math.pi/3, 2*math.pi/3)])
def spare_plates():
    """Spare press plates on a pallet."""
    pallet(12.72, 15.62, 22.62, 23.48); e = random.Random(8); n = 16 if near() else 8 if not far() else 4
    for k in range(n): tint(e.uniform(.62, .92), (CRM, BLU, GRN, CRM, SLT)[k % 5]); x = 12.86+2.6*k/n; block(x, x+2.6/n*.62, 22.68, 23.42, T+.17, 1.42+e.uniform(-.02, .02), PAINT)
    far() or [bar(dark(.5), (12.80, y, 1.0), (15.56, y, 1.0), .05) for y in (22.66, 23.44)]; far() or [bar(dark(.5), (x, y, T+.16), (x, y, 1.05), .05) for x in (12.80, 15.56) for y in (22.66, 23.44)]


# ------------------------------------------------------------------ all of it
def main(grade=1):
    for m in (con, elec, gran): m.plot(vars(m), P2_(grade), 20., 26.)
    plot(globals(), P2_(grade), 20., 26.); measure(grade); draws = [slab, piers, basin, weir, water, well, scum_trough, drop_box]+([plates] if TWO else [])+[feed, closed_drum, closed_way]+([plate_settler] if TWO else [clay_store])+[clay_filters, clear_outlet, platform, mixing, dosing, under_platform, silo, lime_screw, clear, sand_filters, head_tank, mud, press_stand, hopper, press]+([press_house] if TWO else [])+[filtrate, cakes, bulk_inlet, lift, screen, trough, weir_box, sand_chute, return_tank, power]
    marks = {'Port_feed_in': (0, 3., LIQ), 'Port_clear_out': (20., 3., LIQ), 'Port_sludge_out': (11., 0, LIQ), 'Port_solids_in': (0, 25., BELT), 'Port_solids_out': (20., 21., BELT)}
    place = lambda s, t, z: tuple(V((*C, 0)) + (PATH @ V((s, t, z))))
    moving = [('SettlingBridge', (*C, 0.), None, bridge)]
    for i, (s, t) in enumerate(((HUB, WHEEL), (-HUB, WHEEL), (-HUB, -WHEEL), (HUB, -WHEEL))): p = V(place(s, t, RIM+.064+TOE)); moving.append((f'SettlingWheel{i+1}', tuple(p), (p.x-C[0], p.y-C[1], 0.), wheel))
    moving.append(('SettlingSpiral', tuple(AXIS[0]), tuple((AXIS[1]-AXIS[0]).normalized()), spiral))
    if not TWO: moving.append(('SettlingPulley', place(6.70, -1.38, DK+.52), tuple(PATH.to_3x3() @ V((0, -1, 0))), pulley1))
    finish('settling_tank', grade, draws, marks, TOP-.29, moving, finishes_)
def P2_(grade): return {1: 1, 2: 3}[grade]            # the kit's style: recovered metal, or a full modern plant
if __name__ == '__main__': main(1)
