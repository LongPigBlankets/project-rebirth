"""The Granulator's new first grade (Tech Level 2) on an 18 x 18 m plot: an old riveted boiler shell turns on railway wheels over a brick fire and dries salt into white grains.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build granulator_salvage --out assets/buildings/granulator_plant

After the mockup docs/plans/granulator-salvage-g1-mockup.jpg; places come from docs/plans/granulator_salvage_draft.py, whose heights count from a slab of 0.25 m. Here the slab is 0.15 m, as in
every other plant of the kit, so everything stands 10 cm lower and the openings lie at the game's heights: 0.65 liquid, 0.80 loose goods, 1.05 heat over the ground. Nothing of this is in the game.

How it works. Brine comes in at the west edge into the vat; a pump lifts it into the open pan, which the smoke of the drum's fire heats from below on its way to the chimney. Wet salt is raked to the
pan's edge and shovelled into the foot of the screw, which lifts it into the feed box and the drum. Dry grains fall out of the drum's low end behind old bus windows onto a tray that hangs with the
shaking screen; what is of the right size goes up the bucket lift into the silo and leaves by an open trough at the east edge, lumps go back into the pan. The damp air of the drum passes the dust bin
and joins the smoke. Beside it stand a shredder for old plastic and a tin bath in which paddles push the floating flakes north, up a slope and along a chute onto the screen.
Moving parts: GranulatorDrum with tyres and gear ring about its sloping axis, GranulatorPinion with shaft and belt wheel against it, GranulatorFall (the grains between lip and tray),
GranulatorFlywheel, GranulatorPaddle1 and GranulatorPaddle2. scripts/granulator_salvage_model.gd moves them; TEETH, PIN, DROP and FALL are the same there.
In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plant_kit import *
import contactor_plant_builder as con, electrolyser_plant_builder as elec, granulator_plant_builder as gran, settling_tank_plant_builder as tank
KIT = sys.modules['plant_kit']; drumkit = liquid.tunnel.drum
FOLDER = g.ROOT/'assets/buildings/granulator_plant'
TIMBER, MASONRY, PEEL, FE, TIN, PAVE, BRINE, SALT, GRAIN, FIRE, CLEARP, GLARE, SKY = ('Saltworks_'+k for k in ('Timber', 'Masonry', 'Peeling', 'Iron', 'Tin', 'Paving', 'Brine', 'Salt', 'Grains', 'Fire', 'Pane', 'Glare', 'Dim'))
A, B, R = V((4.4, 4., 4.05)), V((12.4, 4., 3.55)), 1.15                      # the drum's axis, high end and low end, and its radius
U_, L_ = (B-A).normalized(), (B-A).length
LIQ, BELT, HEAT = .65, .80, 1.05                                            # heights of the openings
S1, S2, SG = .09, .91, .21                                                  # tyres and gear ring, as shares of the drum's length
TEETH, PIN, RG = 44, 9, 1.42                                                # teeth of ring and pinion, the ring's pitch radius
RP = RG*PIN/TEETH; DOWN = math.radians(28)                                   # the pinion's pitch radius; how far below the south side it sits
TOP = 11.0
HUES = dict(cream='cdbaa2', green='7f8d78', blue='667581', white='c2bfb5')     # the four paints of the peeling picture, one strip each


def AX(s): return A.lerp(B, s)
def ring_at(s, a, r):
    """A point at the share `s` of the drum's length, `r` from its axis; the angle 0 looks north, a quarter turn looks up."""
    w = U_.cross(V((0, 1, 0))); w = w if w.z > 0 else -w; return AX(s)+V((0, 1, 0))*(r*math.cos(a))+w*(r*math.sin(a))
def lod(a, b, c): return a if near() else b if not far() else c


# ------------------------------------------------------------------ the pictures of this plant; they lie beside the model and are painted once
def cloud(h, w, ky, kx, seed, more=3):
    """Soft noise from 0 to 1 in several sizes on top of each other; it runs on at all four sides."""
    import numpy as np
    out, whole = 0., 0.; f = lambda t: t*t*(3-2*t)
    for i in range(more+1):
        a, b = ky*2**i, kx*2**i; q = np.random.default_rng(seed+100*i).random((a, b)); y, x = np.arange(h)*a/h, np.arange(w)*b/w; j, k = y.astype(int), x.astype(int); u, v = f(y-j)[:, None], f(x-k)[None]; j1, k1 = (j+1) % a, (k+1) % b
        out = out+.5**i*((q[j][:, k]*(1-v)+q[j][:, k1]*v)*(1-u)+(q[j1][:, k]*(1-v)+q[j1][:, k1]*v)*u); whole += .5**i
    return out/whole
def write_png(path, a):
    """plant_kit's, at half size for a picture over 1024 points: the game never comes close enough to see more. The yard's colours stay large, because one picture covers all of it."""
    import numpy as np
    if a.shape[0] > 1024 and Path(path).stem != 'saltworks_paving_color':
        a = np.clip(a, 0, 1); a = (a[::2, ::2]+a[1::2, ::2]+a[::2, 1::2]+a[1::2, 1::2])/4
        if 'normal' in Path(path).stem: q = a*2-1; a = q/np.linalg.norm(q, axis=-1, keepdims=True)*.5+.5
    KIT.write_png(path, a)
def rgb(h):
    import numpy as np
    return np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
def mix(a, b, t): return a*(1-t[..., None])+b*t[..., None]
def ramp(t, stops):
    import numpy as np
    return np.stack([np.interp(t, [p for p, _ in stops], [rgb(c)[k] for _, c in stops]) for k in range(3)], -1)
def bumps(path, H, k):
    """A picture of slopes from one of heights."""
    import numpy as np
    gx, gy = np.clip((np.roll(H, -1, 1)-np.roll(H, 1, 1))*k, -1.2, 1.2), np.clip((np.roll(H, -1, 0)-np.roll(H, 1, 0))*k, -1.2, 1.2); q = np.stack([-gx, gy, np.ones_like(gx)], -1); write_png(path, q/np.linalg.norm(q, axis=-1, keepdims=True)*.5+.5)
def rough_(path, r):
    import numpy as np
    write_png(path, np.stack([np.ones_like(r), r, np.zeros_like(r)], -1))
def paint_peel(F):
    """Four strips of old paint, one above the other, each 5.6 m long and 1.4 m high: cream, green, blue, off-white. The paint has come off in ragged patches, most of it along the two long edges,
    where the plates were riveted, and shows brown metal with a rim of rust."""
    import numpy as np
    h, w = 512, 2048; out, H = [], []
    for i, (name, share) in enumerate((('cream', .15), ('green', .17), ('blue', .14), ('white', .08))):
        n = .72*cloud(h, w, 4, 14, 30+i, 5)+.28*cloud(h, w, 2, 7, 60+i, 2); d = np.minimum(np.arange(h), h-1-np.arange(h))[:, None]/h; n = n+.075*np.exp(-d/.05); q = np.quantile(n, 1-share); k = np.clip((n-q)*60, 0, 1); rim = np.clip((n-q+.030)*32, 0, 1)
        fine = cloud(h, w, 40, 160, 90+i, 2); wide = cloud(h, w, 3, 10, 120+i, 3); drops = cloud(h, w, 4, 130, 150+i, 2); base = rgb(HUES[name]); a = base*(.86+.26*wide[..., None])*(.95+.10*fine[..., None]); dirt = np.clip((cloud(h, w, 5, 18, 180+i, 4)-.52)*3.2, 0, 1); a = mix(a, base*rgb('b09a80'), .55*dirt)
        a = mix(a, a*rgb('d9b48e'), .75*np.clip((n-q+.085)*13, 0, 1)); a = mix(a, rgb('8f6848')*(.7+.5*fine[..., None]), .50*rim); a = mix(a, rgb('a07850'), .28*np.clip((drops-.60)*7, 0, 1)*np.clip(wide*1.6-.3, 0, 1)); bare = ramp(.6*fine+.4*cloud(h, w, 9, 36, 210+i, 3), [(.25, '2b211c'), (.45, '49342a'), (.62, '6b4a34'), (.8, '84593a')]); a = mix(a, bare, k)
        small = np.clip((cloud(h, w, 14, 60, 270+i, 4)-.645+.10*np.exp(-d/.10)+.05*np.clip((n-q+.12)*8, 0, 1))*26, 0, 1); a = mix(a, bare*1.15, .92*small); chips = np.clip((cloud(h, w, 60, 240, 240+i, 1)-.80)*16, 0, 1); a = mix(a, rgb('523a2c'), .8*chips); out.append(a); H.append(-.5*np.maximum(k, small)+.18*fine)
    write_png(F('peel_color'), np.concatenate(out, 0)); bumps(F('peel_normal'), np.concatenate(H, 0), .8)
def paint_iron(F):
    """Oily plate, brown-black, with rust that has bloomed in patches and dull bright scuffs."""
    import numpy as np
    n = 1024; a = ramp(cloud(n, n, 5, 5, 11, 4), [(.25, '2a2321'), (.5, '3f332f'), (.75, '56453d')]); fine = cloud(n, n, 90, 90, 12, 2); rust = np.clip((cloud(n, n, 6, 6, 13, 5)-.60)*4.5, 0, 1); a = mix(a, ramp(fine, [(.2, '47301f'), (.8, '7a5036')]), .60*rust); worn = np.clip((cloud(n, n, 60, 7, 14, 2)-.60)*5, 0, 1); a = mix(a, rgb('90837a'), .34*worn*(1-rust)); write_png(F('iron_color'), a*(.90+.22*fine[..., None]))
    H = .55*cloud(n, n, 9, 9, 15, 2)+.10*fine+.25*rust*fine; bumps(F('iron_normal'), H, 3.0); rough_(F('iron_gleam'), np.clip(.33+.46*rust+.14*fine, 0, 1))
def picture_of(path, n):
    """An existing picture as an array of n x n."""
    import numpy as np
    q = bpy.data.images.load(str(path), check_existing=True); w, h = q.size; a = np.empty(w*h*4, np.float32); q.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3]; k = w//n; return a.reshape(n, k, n, k, 3).mean((1, 3)) if k > 1 else a
def paint_masonry(F):
    """The salvage kit's brick wall in grey-brown: its red is nearly gone, the mortar stays pale, damp and soot lie over it in clouds."""
    import numpy as np
    n = 2048; a = picture_of(g.ROOT/'assets/materials/salvage/salvage_brick_color.png', n); v = a.mean(-1); chroma = a-v[..., None]; v = np.clip(v/v.mean(), .3, 1.9)**.82; out = v[..., None]*rgb('947f6b')+.08*chroma; soot = np.clip((cloud(n, n, 4, 4, 21, 4)-.50)*3, 0, 1); out = mix(out, out*rgb('8d857c'), .7*soot); pale = np.clip((cloud(n, n, 7, 7, 22, 4)-.60)*4, 0, 1); write_png(F('masonry_color'), mix(out, rgb('b7aa99')*(.6+.5*v[..., None]), .25*pale))
def paint_timber(F):
    """Weathered boards, the grain upright: grey where the sun got at them, orange-brown where they stayed dry, dark along cracks and knots. A picture covers 1.8 m."""
    import numpy as np
    n = 1024; long = cloud(n, n, 2, 60, 31, 3); fibre = cloud(n, n, 5, 230, 32, 1); wide = cloud(n, n, 3, 7, 33, 4); a = ramp(.50*long+.20*fibre+.30*wide, [(.22, '57493d'), (.40, '7b6a5a'), (.55, '978777'), (.75, 'b4a696')]); warm = np.clip((cloud(n, n, 4, 12, 34, 4)-.52)*4, 0, 1); a = mix(a, a*rgb('f0b47c')*1.12, .55*warm); dark = np.clip((cloud(n, n, 5, 14, 35, 5)-.56)*7, 0, 1); a = mix(a, a*rgb('6a6058'), .48*dark)
    crack = np.clip((cloud(n, n, 3, 90, 36, 1)-.79)*14, 0, 1); a = mix(a, rgb('2c231c'), .8*crack); e = np.random.default_rng(5); y, x = np.mgrid[0:n, 0:n]
    for _ in range(9):
        cx, cy, r = e.integers(0, n), e.integers(0, n), e.uniform(7, 15); dx, dy = (x-cx+n//2) % n-n//2, (y-cy+n//2) % n-n//2; d = np.hypot(dx, dy*.6)/r; a = mix(a, rgb('3a2b20'), .85*np.clip(1.4-d, 0, 1)); a = mix(a, rgb('6b533e'), .30*np.clip(1-abs(d-1.9)*2, 0, 1))
    write_png(F('timber_color'), a); bumps(F('timber_normal'), .5*long+.3*fibre-.6*crack, 1.8)
def paint_tin(F):
    """The salvage kit's zinc, lighter: weathered tin with soft upright streaks."""
    import numpy as np
    n = 1024; a = picture_of(g.ROOT/'assets/materials/salvage/salvage_zinc_color.png', n); streak = cloud(n, n, 2, 80, 41, 2); a = a*1.07+.10*(streak[..., None]-.5); write_png(F('tin_color'), np.clip(a, 0, .84))
def paint_paving(F):
    """The whole yard, 18 x 18 m: worn stone flags in rows, their joints, cracks, and wet mud with torn edges round everything that drips."""
    import numpy as np
    n = 2048; m = 18./n; e = np.random.default_rng(8); y, x = np.mgrid[0:n, 0:n]*m; y = 18-y; wob = .13*(cloud(n, n, 14, 14, 51, 3)-.5); shade, joint = np.zeros((n, n)), np.full((n, n), 9.); warm = np.zeros((n, n)); lo = 0.
    while lo < 18:
        hi = lo+e.uniform(.50, .88); hi = 18. if 18-hi < .45 else hi; row = (y >= lo) & (y < hi); cuts = [0.]
        while cuts[-1] < 18: cuts.append(cuts[-1]+e.uniform(.55, 1.35))
        X = x+wob; k = np.clip(np.searchsorted(cuts, X)-1, 0, len(cuts)-2); s, w_ = e.uniform(.76, 1.10, len(cuts)), e.uniform(0, 1, len(cuts)); c = np.array(cuts); d = np.minimum.reduce([np.abs(X-c[k]), np.abs(c[k+1]-X), np.abs(y+wob-lo), np.abs(hi-y-wob)]); shade = np.where(row, s[k], shade); warm = np.where(row, w_[k], warm); joint = np.where(row, d, joint); lo = hi
    fine, wide, pit = cloud(n, n, 260, 260, 52, 1), cloud(n, n, 14, 14, 53, 4), np.clip((cloud(n, n, 70, 70, 54, 3)-.60)*7, 0, 1); a = mix(np.broadcast_to(rgb('aca093'), (n, n, 3)), rgb('b5a592'), warm)*shade[..., None]*(.80+.26*fine[..., None]+.16*wide[..., None]); a = mix(a, rgb('716558'), .45*pit); a = mix(a, rgb('4f463c'), .88*np.clip(1.25-joint/.016, 0, 1))
    crack = np.clip(1-np.abs(cloud(n, n, 9, 9, 55, 3)-.5)*170, 0, 1)*np.clip((cloud(n, n, 6, 6, 56, 1)-.55)*8, 0, 1); a = mix(a, rgb('4d443a'), .75*crack); near_ = lambda p, r: np.exp(-((x-p[0])**2+(y-p[1])**2)/r**2)
    WET = (((1.6, 3.2), 1.7, .9), ((1.8, 6.2), 2.2, .9), ((2., 9.6), 1.9, .7), ((4.4, 1.6), 2.4, .6), ((9.4, 1.1), 2., 1.), ((6.6, .9), 1.6, .6), ((14.6, 1.7), 2., .7), ((16.8, 4.), 1.9, 1.), ((17.2, 7.2), 1.6, 1.), ((14.4, 8.), 1.9, .9), ((15.6, 10.), 1.6, .8), ((12.6, 12.), 1.9, .5), ((16., 13.6), 2., .5), ((3.4, 12.), 1.8, .8), ((8., 14.), 2.6, .5), ((16.2, 16.4), 1.8, .8), ((3., 16.4), 2., .3), ((17., 1.4), 1.4, .5))
    k = .68*cloud(n, n, 26, 26, 57, 4)+.32*cloud(n, n, 110, 110, 58, 2); level = .625-.115*np.clip(sum(q*near_(p, r) for p, r, q in WET), 0, 1.25); wet = np.clip((k-level)*24, 0, 1); deep = np.clip((k-level-.045)*13, 0, 1); a = mix(a, a*rgb('8f7d6b')*1.02, .75*np.clip((k-level+.035)*22, 0, 1)); a = mix(a, ramp(deep, [(0, '82715f'), (.5, '6d5c4b'), (1, '54473b')])*(.88+.24*fine[..., None]), .74*wet); write_png(F('paving_color'), a)
    H = .10*fine+.5*np.clip(joint/.03, 0, 1)*(1-.5*wet)-.25*crack-.12*pit; bumps(F('paving_normal'), H, 1.1); rough_(F('paving_gleam'), np.clip(.93-.40*deep, 0, 1))
PAN = (4.02, 11.18, 8.62, 13.18)                                            # the brine between the pan's walls
def paint_brine(F):
    """The pan from above: green-grey brine with slow ripples, and crusts of salt that float in it, thick and ragged, most of them towards the east where they are raked together."""
    import numpy as np
    w, h = 1536, 976; x, y = np.meshgrid((np.arange(w)+.5)/w, 1-(np.arange(h)+.5)/h); X, Y = x*7.16, y*4.56; e = np.random.default_rng(3); low = cloud(h, w, 3, 5, 61, 3); a = ramp(low, [(.25, '5a605a'), (.5, '71776f'), (.75, '8b9087')]); rip = cloud(h, w, 26, 34, 62, 2); a = a*(.93+.14*rip[..., None]); torn = cloud(h, w, 15, 24, 63, 5); film = np.clip((cloud(h, w, 9, 14, 64, 5)-.54+.10*(x-.4))*6, 0, 1); a = mix(a, rgb('aeb0a5'), .48*film); H = np.zeros((h, w)); crust = np.zeros((h, w))
    spots = [(e.uniform(.2, 6.9), e.uniform(.2, 4.35)) for _ in range(230)]
    for i, (px, py) in enumerate(spots):
        if e.random() > .50+.30*(px/7.16): continue
        r = .06+.20*e.random()**1.3*(1.2 if px > 4.6 else 1.); q = e.uniform(.55, 1.); t = e.uniform(0, 3.14); dx, dy = X-px, Y-py; u, v = dx*np.cos(t)+dy*np.sin(t), -dx*np.sin(t)+dy*np.cos(t); d = np.hypot(u, v/q)/r+(torn-.5)*3.6; k = np.clip((1-d)*6, 0, 1); crust = np.maximum(crust, k); H = np.maximum(H, np.clip(1.15-d, 0, 1)**.6)
    d = np.minimum.reduce([X, 7.16-X, Y, 4.56-Y])+(torn-.5)*.26; crust = np.maximum(crust, np.clip((.085-d)*30, 0, 1)*.9); grit = cloud(h, w, 160, 250, 65, 1); shade = np.roll(crust, (9, 9), (0, 1)); a = mix(a, rgb('3c4540'), .55*np.clip(shade-crust, 0, 1)); inner = np.clip(np.roll(crust, (7, 7), (0, 1)), 0, 1); a = mix(a, ramp(.40*np.clip(H, 0, 1)+.34*grit+.75*(cloud(h, w, 40, 62, 66, 2)-.22), [(.12, '7e7a70'), (.36, 'a6a297'), (.64, 'cdc8bd')])*(.80+.20*inner[..., None]), crust); write_png(F('brine_color'), a)
    bumps(F('brine_normal'), .10*rip+crust*(.45*np.clip(H, 0, 1)+.22*grit)+.12*film*grit, 3.2); rough_(F('brine_gleam'), np.clip(.44+.10*rip+.42*crust+.18*film, 0, 1))
def paint_salt(F):
    """Damp salt in a heap: white, coarse, a little grey in its hollows."""
    import numpy as np
    n = 512; a, b = cloud(n, n, 48, 48, 71, 2), cloud(n, n, 7, 7, 72, 3); write_png(F('salt_color'), ramp(.62*a+.38*b, [(.2, 'a29d93'), (.45, 'c6c2b8'), (.7, 'dedad1')])); bumps(F('salt_normal'), .6*a+.4*b, 3.5)
def paint_fire(F):
    """Flames over a bed of embers."""
    import numpy as np
    n = 256; t = 1-(np.arange(n)[:, None]+.5)/n; q = cloud(n, n, 3, 9, 81, 4); lick = cloud(n, n, 2, 16, 82, 3); k = t+(q-.5)*1.15+(lick-.5)*.7; a = ramp(k, [(-.05, 'ffe3a0'), (.22, 'ffb545'), (.42, 'f2761c'), (.62, 'a83a10'), (.85, '3c150a'), (1.05, '160a07')]); coal = np.clip((.20-t)/.05, 0, 1)*np.clip((cloud(n, n, 16, 16, 83, 1)-.42)*9, 0, 1); write_png(F('fire_color'), mix(a, rgb('2a120a'), .85*coal))
PAINTERS = {'peel': (paint_peel, 'color normal'), 'iron': (paint_iron, 'color normal gleam'), 'masonry': (paint_masonry, 'color'), 'timber': (paint_timber, 'color normal'), 'tin': (paint_tin, 'color'), 'paving': (paint_paving, 'color normal gleam'), 'brine': (paint_brine, 'color normal gleam'), 'salt': (paint_salt, 'color normal'), 'fire': (paint_fire, 'color')}
def paint_all():
    FOLDER.mkdir(parents=True, exist_ok=True); F = lambda n: FOLDER/f'saltworks_{n}.png'
    for k, (f, kinds) in PAINTERS.items():
        if not all(F(f'{k}_{q}').exists() for q in kinds.split()): f(F)


# ------------------------------------------------------------------ the kit in this plant's timber, tin and iron
TONE = [.56]                                          # the kit's builders give their timbers shades made for a darker picture
def wood_(v=1., e=None): q = v*TONE[0]*(e or rnd).uniform(.78, 1.20); w = (e or rnd).uniform(-.06, .06); TINT[:] = [min(1., q*(1+w)), min(1., q*.98), min(1., q*(.94-w))]
def lined(m, pts, r, n=12, bend=None, cap=True):
    """settling_tank_plant_builder.worn_tube for every material: the picture runs along the pipe."""
    line = liquid.fillet([V(p) for p in pts], bend or r*2.2, lod(5, 2, 1)); corners = [V(p) for p in pts[1:-1]]; step = lod(.55, 1.4, 9.); fine = [line[0]]
    for a, b in zip(line, line[1:]): k = max(1, round((b-a).length/step)); fine += [a.lerp(b, i/k) for i in range(1, k+1)]
    n = lod(18 if r > .19 else 12 if r > .11 else 8 if r > .05 else 6, 9 if r > .19 else 7 if r > .11 else 5, 6 if r > .19 else 4); e = random.Random(round(sum(sum(p) for p in line)*100)); s0, s1 = e.random(), e.random(); d = [(b-a).normalized() for a, b in zip(fine, fine[1:])]; along = [d[0]]+[(a+b).normalized() for a, b in zip(d, d[1:])]+[d[-1]]
    x = (V((0, 0, 1)) if abs(d[0].z) < .9 else V((1, 0, 0))).cross(d[0]).normalized(); P_, K, U, L = [], [], [], 0.; base = TINT[:]; at = PLACE[-1].to_3x3(); much = .6 if m == PAINT else .22 if m == TIN else 0.
    for i, (p, t) in enumerate(zip(fine, along)):
        L += (p-fine[i-1]).length if i else 0; x = (x-t*x.dot(t)).normalized(); y = t.cross(x); joint = min([(p-c).length for c in corners] or [9.]); rust = much*max(0, 1-joint/(r*1.6+.15))
        for j in range(n+1): a = math.tau*j/n; w = x*math.cos(a)+y*math.sin(a); P_.append(p+w*r); up = (at @ w).z; q = blend(base, STAIN, min(.75, (rust+.6*much*max(0, -up)+.05)*e.uniform(.4, 1.2))); K.append([c*(.72+.28*max(-.6, up)) for c in q]); U.append((a*r*.5+s0, L*.5+s1))
    w = n+1; faces(m, P_, [(i*w+j, i*w+j+1, (i+1)*w+j+1, (i+1)*w+j) for i in range(len(fine)-1) for j in range(n)], True, K, U)
    if cap and not far(): faces(m, P_[:n], [tuple(range(n))[::-1]], False, K[:n]); faces(m, P_[-w:-1], [tuple(range(n))], False, K[-w:-1])
def cuff(p, d, r, wide=1.34, t=.06):
    """A rusty bolted collar round a tin pipe."""
    if far(): return
    with spot(p, d): tint(1.35); rev(RUST, [(-t, r*.98), (-t, r*wide), (t, r*wide), (t, r*.98)], 22 if r > .19 else 14); near() and r > .19 and gran.heads([(polar(r*(1+wide)/2, q, s*t), UP*s, polar(1, q)) for q in (math.tau*i/10 for i in range(10)) for s in (-1, 1)], .035, RUST)
cuff = liquid.fitting(cuff)
def tin_pipe(pts, r, bend, at=(), v=.95):
    """A pipe of weathered tin with rusty collars at the given places (point, direction)."""
    pipe(pts, r, None, TIN, bend, v, 99, ends=False); [cuff(p, d, r) for p, d in at]
def iron(v=1.0): tint(v); return FE
def rusty(v=1.2): tint(v); return RUST
def uv_strip(k, u, v): i = list(HUES).index(k); return u/5.6, 1-(i+.012+.976*(1-v))/4
def painted(o, a, b, k, seed, v=1., out=None, edge=.35, m=None):
    """A flat plate from `o` along `a` (on the level) and `b` (up) in one of the four peeling paints, or of another material; a little brown along its rim. It looks towards `out`, or towards a x b."""
    o, a, b = V(o), V(a), V(b); e = random.Random(seed); la, lb = a.length, b.length; q = a.cross(b); s = 1 if out is None or q.dot(V(out)) > 0 else -1; k_ = k if k in HUES else None; m = m or (PEEL if k_ else k)
    if k_ and min(la, lb) > 1.42: h = a if la < lb else b; painted(o, *((h*.5, b) if h is a else (a, h*.5)), k, seed, v, out, edge); return painted(o+h*.5, *((h*.5, b) if h is a else (a, h*.5)), k, seed+1, v, out, edge)
    nx, ny = max(1, round(la/lod(.45, .9, 9))), max(1, round(lb/lod(.45, .9, 9))); u0, w0 = e.random()*5.6, e.random(); swap = k_ and lb > la; X, Y = (lb, la) if swap else (la, lb); lift = e.random()*(1-min(1, Y/1.4)); base = [v]*3; P_, K, U = [], [], []
    for j in range(ny+1):
        for i in range(nx+1): p, t = i/nx, j/ny; P_.append(o+a*p+b*t); rim = p in (0, 1) or t in (0, 1); K.append(blend(base, STAIN, 0 if far() else edge*e.uniform(.2, 1.)*(1 if rim else .15))); x, y = (t*lb, p*la) if swap else (p*la, t*lb); U.append(uv_strip(k_, u0+x, lift+y/1.4) if k_ else (x*.4+u0, y*.4+w0))
    faces(m, P_, [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i)[::s] for j in range(ny) for i in range(nx)], False, K, U)
def painted_box(x0, x1, y0, y1, z0, z1, k, seed, v=1., skip=''):
    """A box of such plates; `skip` leaves out sides: S E N W T B."""
    X, Y, Z = V((x1-x0, 0, 0)), V((0, y1-y0, 0)), V((0, 0, z1-z0))
    for i, (s, o, a, b, n) in enumerate((('S', (x0, y0, z0), X, Z, (0, -1, 0)), ('E', (x1, y0, z0), Y, Z, (1, 0, 0)), ('N', (x0, y1, z0), X, Z, (0, 1, 0)), ('W', (x0, y0, z0), Y, Z, (-1, 0, 0)), ('T', (x0, y0, z1), X, Y, (0, 0, 1)), ('B', (x0, y0, z0), X, Y, (0, 0, -1)))): s in skip or painted(o, a, b, k, seed*7+i, v, n)
def round_plates(r, z0, z1, k, seed, plates=3, sides=48, v=1., r1=None, m=None):
    """One course of a shell bent from old plates, in a peeling paint or in another material; each plate has a shade and a place in the picture of its own."""
    e = random.Random(seed); r1 = r1 or r; h = z1-z0; n = max(2, round(lod(sides, sides*.5, sides*.3)/plates)); nz = lod(4, 2, 1); off = e.uniform(0, 2)
    for i in range(plates):
        a0 = off+math.tau*i/plates; base = [v*e.uniform(.84, 1.06)]*3; u0, w0 = e.random()*5.6, e.random(); P_, K, U = [], [], []
        for j in range(nz+1):
            for q in range(n+1): t = j/nz; a = a0+math.tau/plates*q/n; s = (a-a0)*r; P_.append(polar(r+(r1-r)*t, a, z0+h*t)); K.append(blend(base, STAIN, 0 if far() else (.42 if j in (0, nz) or q in (0, n) else .08)*e.uniform(.2, 1.))); U.append((s*.4+u0, t*h*.4+w0) if k not in HUES else uv_strip(k, u0+s, t*min(1., h/1.4)) if h < 1.45 else uv_strip(k, u0+t*h, min(1., s/1.4)))
        faces(m or (PEEL if k in HUES else k), P_, [(j*(n+1)+q, j*(n+1)+q+1, (j+1)*(n+1)+q+1, (j+1)*(n+1)+q) for j in range(nz) for q in range(n)], True, K, U)
def ribbed(p, along, across, m=None, v=1.1, seed=1, rust=.5, hue=None, out=None, pitch=.15, deep=.020, back=False):
    """A corrugated sheet whose ribs run `along` it, brown in broad soft stripes. `back` closes its hidden side with a dark face."""
    m = m or TIN; p, along, across = V(p), V(along), V(across); W, L = across.length, along.length; n = along.cross(across).normalized(); n = -n if (n.dot(V(out)) if out is not None else n.z) < 0 else n; e = random.Random(seed); k, wave = lod((max(2, round(W/pitch))*4, (0, 1, 0, -1)), (max(2, round(W/pitch/2))*2, (1, -1)), (1, (0,)))
    base = lin(hue, v) if hue else [v]*3; brown = lin('7d5138', v*1.2); S_ = [(e.random(), e.uniform(.03, .10)/max(.3, W), e.uniform(.4, 1.), e.choice((0, 1, 1))) for _ in range(round(rust*5*W))]; T_ = lod((0, .5, 1), (0, 1), (0, 1)); u0, w0 = e.random(), e.random(); P_, K, U = [], [], []
    for t in T_:
        for i in range(k+1): h = deep*wave[i % len(wave)]; x = i/k; q = min(.9, sum(c*math.exp(-((x-a)/w)**2)*(1 if f else 1-t) for a, w, c, f in S_)); P_.append(p+along*t+across*x+n*h); K.append([y*(.62 if h < 0 else 1.) for y in blend(base, brown, q if not far() else .3*rust)]); U.append((x*W*.4+u0, (t if along.z > 0 else 1-t)*L*.4+w0))
    w = k+1; F = [(a*w+i, a*w+i+1, (a+1)*w+i+1, (a+1)*w+i) for a in range(len(T_)-1) for i in range(k)]; up = (P_[1]-P_[0]).cross(P_[w]-P_[0]).dot(n) > 0; faces(m, P_, F if up else [f[::-1] for f in F], True, K, U)
    if back: o = p-n*(deep+.006); q = [o, o+across, o+across+along, o+along]; tint(.34); faces(m, q, [(0, 1, 2, 3)[::-1 if (q[1]-q[0]).cross(q[2]-q[0]).dot(n) > 0 else 1]])
def bricks(x0, x1, y0, y1, z0, z1, seed=1, skip='', soot=(), v=1., damp=.30, hole=None):
    """A block of old brick; the courses run on round its corners. `skip` leaves out sides (S E N W T), `hole` = (side, from, to, foot, head) an opening in one of them."""
    e = random.Random(seed); step = lod(.5, 1.1, 9.); v *= e.uniform(.95, 1.05); f = .21
    def wall(o, a, b, u, out):
        n, m = max(1, round(a.length/step)), max(1, round(b.length/step)); P_ = [o+a*(i/n)+b*(j/m) for j in range(m+1) for i in range(n+1)]; K = [[q*v*(1-liquid.soot_at(p, soot))*(1-damp*max(0, 1-(p.z-T)/.7))*e.uniform(.92, 1.08) for q in (.67, .67, .67)] for p in P_]; s = 1 if a.cross(b).dot(out) > 0 else -1; faces(MASONRY, P_, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i)[::s] for j in range(m) for i in range(n)], False, K, [u(p) for p in P_])
    for s, o, a, out in (('S', (x0, y0), (x1-x0, 0), (0, -1, 0)), ('E', (x1, y0), (0, y1-y0), (1, 0, 0)), ('N', (x0, y1), (x1-x0, 0), (0, 1, 0)), ('W', (x0, y0), (0, y1-y0), (-1, 0, 0))):
        if s in skip: continue
        i = 0 if a[0] else 1; L = a[i]; d = V((*a, 0))/L; O = V((*o, 0)); parts = [(0, L, z0, z1)]
        if hole and hole[0] == s: h0, h1 = hole[1]-o[i], hole[2]-o[i]; parts = [(0, h0, z0, z1), (h1, L, z0, z1), (h0, h1, z0, hole[3]), (h0, h1, hole[4], z1)]
        [wall(O+d*p+UP*lo, d*(q-p), UP*(hi-lo), lambda c, i=i: (c[i]*f, c.z*f), V(out)) for p, q, lo, hi in parts if q-p > .005 and hi-lo > .005]
    if 'T' not in skip: wall(V((x0, y0, z1)), V((x1-x0, 0, 0)), V((0, y1-y0, 0)), lambda c: (c.x*f, c.y*f), UP)
def recess(side, a0, a1, z0, z1, at, deep, m, v=.4, back=None):
    """The space behind an opening in a wall that stands at `at`: four dark sides and a back of the material `back`, or none."""
    i = 0 if side in 'SN' else 1; s = 1 if side in 'SW' else -1; P = lambda q, d, z: V((q, at+s*d, z)) if i == 0 else V((at+s*d, q, z)); F, K = [P(*q) for q in ((a0, 0, z0), (a1, 0, z0), (a1, 0, z1), (a0, 0, z1))], [P(*q) for q in ((a0, deep, z0), (a1, deep, z0), (a1, deep, z1), (a0, deep, z1))]; mid = sum(F+K, V((0, 0, 0)))/8
    for j in range(4): q = [F[j], F[(j+1) % 4], K[(j+1) % 4], K[j]]; n = (q[1]-q[0]).cross(q[2]-q[0]); faces(m, q, [(0, 1, 2, 3)[::1 if n.dot(mid-q[0]) > 0 else -1]], False, [[v]*3, [v]*3, [v*.45]*3, [v*.45]*3], [((c[i]+c[1-i])*.21, (c.z+(c[1-i] if j in (0, 2) else 0))*.21) for c in q])
    n = (K[1]-K[0]).cross(K[2]-K[0]); faces(back or BLACK, K, [(0, 1, 2, 3)[::1 if n.dot(F[0]-K[0]) > 0 else -1]], False, [[1.3 if back == FIRE else .05]*3]*4, [(0, 0), (1, 0), (1, 1), (0, 1)])
def slabs(x0, x1, y0, y1, z0, z1, n, along='x', seed=1, hue='9f9a93'):
    """Loose stone slabs side by side, each a little out of line."""
    e = random.Random(seed); n = n if not far() else 1
    for i in range(n):
        tint(e.uniform(1.05, 1.5), hue); o = [e.uniform(-.018, .018) for _ in range(3)] if n > 1 else [0]*3
        if along == 'x': a, b = x0+(x1-x0)*i/n+.008, x0+(x1-x0)*(i+1)/n-.008; block(a, b, y0+o[0], y1+o[1], z0, z1+o[2]*.6, CON)
        else: a, b = y0+(y1-y0)*i/n+.008, y0+(y1-y0)*(i+1)/n-.008; block(x0+o[0], x1+o[1], a, b, z0, z1+o[2]*.6, CON)
def beam(a, b, w=.14, h=None, v=.75, e=None): con.beam(a, b, w, h, v, e)
def plank(*a, **k): con.plank(*a, **k)
def shoe(x, y, w):
    if near(): box(rusty(.9), (x, y, T+.03), (w*1.7, w*1.7, .06))
def upright(x, y, z0, z1, w=.14, v=.75, e=None): beam((x, y, z0), (x, y, z1), w, None, v, e); z0 <= T+.01 and shoe(x, y, w)
def boards(x0, x1, y0, y1, z, along, n, seed=1, v=1.15, t=.05):
    """A floor of loose boards."""
    e = random.Random(seed); n = lod(n, max(2, n//2), 1); lo, hi = (y0, y1) if along == 'x' else (x0, x1)
    for i in range(n): a, b = lo+(hi-lo)*(i+.04)/n, lo+(hi-lo)*(i+.96)/n; q = [e.uniform(-.03, .03) if n > 1 else 0 for _ in (0, 1)]; plank(*((x0+q[0], x1+q[1], a, b) if along == 'x' else (a, b, y0+q[0], y1+q[1])), z-t, z+e.uniform(-.005, .005), along, v*e.uniform(.75, 1.2), e)
def staves(c, r, z0, z1, hoops, seed, k=30, v=1.15, warm=0.):
    """A tub of upright boards with iron hoops: every board has a shade of its own, dark at its foot and where a hoop has stained it."""
    e = random.Random(seed); k = lod(k, k//2+2, 12); Z = [z0+.18+(z1-z0-.36)*i/(hoops-1) for i in range(hoops)]
    with here(*c):
        for i in range(k):
            a0, a1 = math.tau*(i+.03)/k, math.tau*(i+.97)/k; o = r+e.uniform(-.012, .012); q = v*e.uniform(.66, 1.14); w = e.uniform(-.05, .05)+warm; hue = (q*(1+w), q*.97, q*(.93-w)); u, t = e.random(), e.random(); H = [(z0, .50), (z0+.35, .80), *([(z, .80) for z in Z[1:-1]] if near() else []), (z1, 1.)]; H = sorted({round(a, 3): b for a, b in H}.items())
            faces(TIMBER, [polar(o, a, z) for z, _ in H for a in (a0, a1)], [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(len(H)-1)], False, [[x*s*e.uniform(.92, 1.08) for x in hue] for _, s in H for _ in (0, 1)], [(b*math.tau*r/k*.55+u, z*.55+t) for z, _ in H for b in (0, 1)])
        tint(.10); rev(BLACK, [(z0, 0), (z0, r-.035), (z1, r-.035)], k); n = 40 if r > 1.2 else 32
        for z in Z:
            tint(e.uniform(1.0, 1.45)); rev(RUST, [(z-.05, r-.01), (z-.05, r+.032), (z+.05, r+.032), (z+.05, r-.01)], n)
            if near(): m = round(r*9); q = e.uniform(0, 1); gran.heads([(polar(r+.032, q+math.tau*i/m, z), polar(1, q+math.tau*i/m), UP) for i in range(m)], .045, RUST); a = e.uniform(-2.4, .3); tint(.8); [box(RUST, polar(r+.05, a+s*.07, z), (.05, .035, .13), a+s*.07) for s in (-1, 1)]; rod(IRON, polar(r+.055, a-.13, z), polar(r+.055, a+.13, z), .022)
def cap_of_boards(c, r, z, rise, seed, v=1.12, k=30):
    """The cone over such a tub: a wide ring of boards, over it a small one, an iron ring between them and a knob."""
    with here(*c):
        e = random.Random(seed); k = lod(k, k//2, 10); neck = r*.30; mid = z+rise*.74
        for r0, r1, a, b, n in ((r, neck, z, mid, k), (neck+.05, .05, mid+.02, z+rise, max(8, k//2))):
            for i in range(n): p, q = math.tau*(i+.03)/n, math.tau*(i+.97)/n; s = r0+(e.uniform(-.025, .02) if r0 == r else 0); wood_(v*e.uniform(.70, 1.22), e); con.board([polar(x, t, h+up) for up in (0, .045) for x, t, h in ((s, p, a), (s, q, a), (r1, q, b), (r1, p, b))], polar(1, (p+q)/2)-UP*((b-a)/(r0-r1)))
        tint(.10); rev(BLACK, [(z+.005, r-.09), (z+.005, 0)], k); tint(1.1); far() or rev(RUST, [(mid+.02, neck+.07), (mid+.055, neck+.07), (mid+.06, neck+.02)], 20); rev(RUST, [(z+rise-.02, .10), (z+rise+.05, .10), (z+rise+.08, .0)], 8)
def ladder_(x, y, z0, z1, out, hold=()):
    """A ladder of poles; a climber stands on its side `out`. `hold` lists (height, how far its iron stays reach back)."""
    u = V((*EDGES[out], 0)); s = V((-u.y, u.x, 0))*.24; p = V((x, y, 0)); [beam(p+q*s+UP*z0, p+q*s+UP*z1, .07, .09, 1.25) for q in (-1, 1)]; far() or [beam(p-s+UP*z, p+s+UP*z, .045, None, 1.45) for z in (z0+.3*(i+1) for i in range(0, int((z1-z0-.12)/.3), lod(1, 2, 2)))]
    if not far(): rusty(.9); [bar(RUST, p+q*s+UP*z, p+q*s-u*back+UP*z, .04) for z, back in hold for q in (-1, 1)]
def rails_(pts, v=.95):
    pts = [V(p) for p in pts]; e = random.Random(round(pts[0].x*31+pts[0].y*7)); [beam(a+UP*h, b+UP*h, .055, .075, v, e) for a, b in zip(pts, pts[1:]) for h in lod((1.05, .55), (1.05, .55), (1.05,))]; [beam(p, p+UP*1.10, .075, None, v, e) for p in pts]
def motor(p, d, r, L, hue): gran.motor_on(p, d, r, L, hue)
def sheave(r, w, spokes=0, m=None, v=1.2, hub=.24):
    """A cast belt wheel round the local z axis."""
    m = m or FE; tint(v)
    if not spokes or far(): return rev(m, [(-w/2, 0), (-w/2, r), (w/2, r), (w/2, 0)], 24)
    rev(m, [(-w/2, r*.80), (-w/2, r-.01), (0, r+.004), (w/2, r-.01), (w/2, r*.80), (-w/2, r*.80)], 30); rev(m, [(-w*.6, 0), (-w*.6, r*hub), (w*.6, r*hub), (w*.6, 0)], 14); [bar(m, polar(r*hub*.7, a), polar(r*.85, a), r*.15, w*.5) for a in (math.tau*i/spokes for i in range(spokes))]
def strap_belt(a, ra, b, rb, x, w, hue='2f2a26'):
    """A flat belt in the plane x round two wheels: `a` and `b` are (y, z)."""
    a, b = V((x, *a)), V((x, *b)); d = b-a; L = d.length; u = d/L; n = V((0, -u.z, u.y)); q = math.asin(max(-1, min(1, (ra-rb)/L))); k = lod(9, 5, 3); tint(.9, hue); P_ = [a+(n*math.cos(t)+u*math.sin(t))*(ra+.008) for t in (q+(-math.pi-2*q)*i/k for i in range(k+1))]
    P_ = [a+(n*math.cos(t)-u*math.sin(t))*(ra+.008) for t in (-q+(math.pi+2*q)*i/k for i in range(k+1))]+[b+(-n*math.cos(t)+u*math.sin(t))*(rb+.008) for t in (q+(math.pi-2*q)*i/k for i in range(k+1))]
    for p, r in zip(P_, P_[1:]+P_[:1]): m = (r-p).normalized(); s = V((1, 0, 0)); o = s.cross(m)*.009; g.hexa(PAINT, [v+t for t in (-o, o) for v in (p-s*w/2, r-s*w/2, r+s*w/2, p+s*w/2)])
def see_(q): tint(1.); faces(CLEARP, q, [tuple(range(len(q)))])
def finishes_():
    """Every picture of this plant hangs on a material of its own name, so that no other plant can take it over in the game."""
    paint_all()
    def make(name, colour=(1, 1, 1), metal=0., rough=.8, light=None, alpha=None): m = drumkit.material(name, colour, light); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; b.inputs['Alpha'].default_value = alpha or 1.; m.surface_render_method = 'BLENDED' if alpha else 'DITHERED'; return m.node_tree, b
    def hang(t, b, stem, kinds, prefix='saltworks_', deep=1.):
        for k in kinds.split():
            q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(FOLDER, f'{prefix}{stem}_{k}', 'sRGB' if k == 'color' else 'Non-Color')
            if k == 'color': t.links.new(q.outputs['Color'], b.inputs['Base Color'])
            elif k == 'normal': n = t.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = deep; t.links.new(q.outputs['Color'], n.inputs['Color']); t.links.new(n.outputs['Normal'], b.inputs['Normal'])
            else: n = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(q.outputs['Color'], n.inputs['Color']); t.links.new(n.outputs['Green'], b.inputs['Roughness'])
    for name, stem, kinds, metal, rough in ((TIMBER, 'timber', 'color normal', 0., .88), (PEEL, 'peel', 'color normal', .05, .62), (FE, 'iron', 'color normal gleam', .30, .5), (TIN, 'tin', 'color', .35, .50), (PAVE, 'paving', 'color normal gleam', 0., .9), (BRINE, 'brine', 'color normal gleam', 0., .5), (SALT, 'salt', 'color normal', 0., .85)): hang(*make(name, (1, 1, 1), metal, rough), stem, kinds)
    m = bpy.data.materials[BRICKS].copy(); m.name = MASONRY
    for q in m.node_tree.nodes:
        if q.type == 'TEX_IMAGE' and 'color' in q.image.name: q.image = plant_picture(FOLDER, 'saltworks_masonry_color')
    hang(*make(GRAIN, (1, 1, 1), 0., .62, (.018, .017, .015)), 'granules', 'color normal', 'plant_'); t, b = make(FIRE, (0, 0, 0), 0., 1., (1, 1, 1)); q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(FOLDER, 'saltworks_fire_color'); t.links.new(q.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.25
    make(CLEARP, (.15, .18, .18), 0., .06, None, .12); make(GLARE, (.92, .96, .97), 0., .5, (.10, .11, .11), .06); make(SKY, (.30, .29, .27), 0., .9, (.020, .020, .019))


# ------------------------------------------------------------------ the yard
def yard():
    z = T; c = [[.68]*3]; faces(PAVE, [(.004, .004, z), (17.996, .004, z), (17.996, 17.996, z), (.004, 17.996, z)], [(0, 1, 2, 3)], False, c*4, [(p/18, q/18) for p, q in ((.004, .004), (17.996, .004), (17.996, 17.996), (.004, 17.996))])
    q = [V((.004, .004, 0)), V((17.996, .004, 0)), V((17.996, 17.996, 0)), V((.004, 17.996, 0))]      # the sides show the ends of the outer flags
    for a, b, f in zip(q, q[1:]+q[:1], (lambda p, h: (p.x/18, (.30-h)/18), lambda p, h: (1-(.45-h)/18, p.y/18), lambda p, h: (p.x/18, 1-(.45-h)/18), lambda p, h: ((.30-h)/18, p.y/18))): faces(PAVE, [a, b, b+UP*z, a+UP*z], [(0, 1, 2, 3)], False, [[.50]*3]*2+[[.80]*3]*2, [f(a, 0), f(b, 0), f(b, z), f(a, z)])


# ------------------------------------------------------------------ the drum and what carries it
CUTS = (0, .12, .30, .47, .64, .82, 1.)
def drum():
    """The boiler shell, drawn along its own axis from the high end: plates of many origins between riveted seams, two railway tyres, a gear ring from a mill. The angle 0 looks north, a quarter turn up."""
    for i, (a, b, k) in enumerate(zip(CUTS, CUTS[1:], ('blue', FE, 'cream', 'green', FE, 'cream'))):
        a, b = L_*a, L_*b; round_plates(R, a, b, k, 11+i, 3, 48, 1.0 if k == FE else .87)
        if far(): continue
        for j in range(3):       # a lap along each course where its plates meet, with its rivets
            t = random.Random(11+i).uniform(0, 2)+math.tau*j/3; tint(.95); gran.lath(FE, t, a+.06, b-.06, R-.005, R+.018, .11); near() and gran.heads([(polar(R+.018, t+s*.030, a+.16+(b-a-.32)*q/6), polar(1, t+s*.03), UP) for q in range(7) for s in (-1, 1)], .034, RUST)
    for s in CUTS:
        a, b = max(0, L_*s-.085), min(L_, L_*s+.085); tint(1.15); rev(FE, [(a, R-.004), (a, R+.028), (b, R+.028), (b, R-.004)], 48)
        if near(): m = 34; tint(1.); gran.heads([(polar(R+.028, math.tau*(i+.5*j)/m, a+(b-a)*(.26+.48*j)), polar(1, math.tau*(i+.5*j)/m), UP) for i in range(m) for j in (0, 1)], .036, RUST)
    for s in (S1, S2):       # railway tyres: a broad tread and a flange on its east side, held by wedges
        z = L_*s; tint(1.); rev(IRON, [(z-.17, R), (z-.17, R+.18), (z-.15, R+.20), (z+.10, R+.20), (z+.115, R+.265), (z+.15, R+.28), (z+.18, R+.265), (z+.18, R)], 64)
        if near(): [gran.lath(iron(1.1), math.tau*i/12, z+q*.17, z+q*.29, R, R+.075, .09) for i in range(12) for q in (-1, 1)]
    z = L_*SG; turn = math.pi+DOWN; gear(RG-.065, RG+.05, R+.01, TEETH, z-.12, z+.12, turn, '41342c', '6f5f52', PAINT); near() and gran.heads([(polar(R+.10, math.tau*i/16, z+q*.12), UP*q, polar(1, math.tau*i/16)) for i in range(16) for q in (-1, 1)], .05, RUST)
    tint(.34); rev(FE, [(L_, R-.055), (L_*.55, R-.055), (L_*.55, 0)], 40, [[.55]*3, [.05]*3, [.03]*3]); tint(.9); rev(FE, [(L_, R-.008), (L_, R-.055)], 48); tint(.5); rev(FE, [(0, .62), (0, R-.008)], 40); tint(.05); rev(BLACK, [(.02, 0), (.02, .62)], 24)
PQ = ring_at(SG, math.pi+DOWN, RG+RP)                # the pinion's middle
def pinion():
    """The small toothed wheel on its shaft, with the belt wheel at the other end; about its own axis, which runs like the drum's."""
    gear(RP-.065, RP+.05, .06, PIN, -.14, .14, DOWN+math.pi/PIN, '4c3f36', '7a6858'); tint(.9); far() or rev(IRON, [(-.36, 0), (-.36, .052), (1.02, .052), (1.02, 0)], 12); tint(1.1); far() or rev(FE, [(.14, .11), (.20, .11), (.20, .06)], 12)
    with placed(Matrix.Translation((0, 0, .88))): sheave(.40, .13, 6, FE, 1.35)
def cradle():
    for i, s in enumerate((S1, S2)):
        d = R+.20+.333; p = ring_at(s, math.radians(-55), d); y, z = p.y-4., p.z; bricks(p.x-.305, p.x+.305, 2.55, 5.45, T, z-.45, 21+i); [plank(p.x-.31+.209*j, p.x-.108+.209*j, 2.50, 5.50, z-.45, z-.34, 'y', .85) for j in range(3)]
        for t in (-1, 1):
            q = V((p.x, 4.+t*y, z))
            with spot(q-U_*.03, U_): tint(1.05); rev(IRON, [(-.10, .07), (-.10, .25), (-.115, .28), (-.10, .33), (.10, .33), (.115, .28), (.10, .25), (.10, .07)], 28); tint(.75); far() or rev(IRON, [(-.31, 0), (-.31, .065), (.37, .065), (.37, 0)], 12)
            for k in (-.225, .225): m = iron(1.1); c = q+U_*k; g.hexa(m, [V((c.x+x*w, c.y+e, h)) for h, w in ((z-.34, .075), (c.z+.02, .055)) for x, e in ((-1, -(.24 if h < z else .12)), (1, -(.24 if h < z else .12)), (1, .24 if h < z else .12), (-1, .24 if h < z else .12))]); far() or box(m, (c.x, c.y, c.z+.07), (.12, .22, .10)); near() and [box(IRON, (c.x, c.y+e, z-.30), (.05, .05, .09)) for e in (-.19, .19)]
def drive():
    """The motor and the belt stand on a brick block and turn the small wheel that drives the gear ring."""
    q = PQ; x0, x1, y0, y1, z = q.x-.38, q.x+1.42, 1.52, 2.90, q.z-.95; bricks(x0, x1, y0, y1, T, z, 31); slabs(x0-.05, x1+.05, y0-.05, y1+.04, z, z+.12, 4, 'x', 5, '94897c'); top = z+.12
    for k in (-.26, .58): c = q+U_*k; m = COAT; tint(1., '58686a'); g.hexa(m, [V((c.x+x*.07, c.y+e*w, h)) for h, w in ((top, .24), (c.z+.05, .12)) for x, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); far() or (tint(.9, '58686a'), box(m, (c.x, c.y, c.z+.09), (.15, .26, .10)), tint(.8, '58686a'), box(m, (c.x, c.y, top+.025), (.22, .60, .05))); near() and [box(IRON, (c.x, c.y+e, top+.06), (.05, .05, .05)) for e in (-.26, .26)]
    c = q+U_*.88; ym, zm = 1.92, q.z-.50; strap_belt((c.y, c.z), .40, (ym, zm), .15, c.x, .09); xm = c.x-.12; motor((xm, ym, zm), (-1, 0, 0), .25, .56, '667d7f'); tint(.8); far() or rod(IRON, (xm, ym, zm), (c.x+.08, ym, zm), .10)
    with spot((c.x, ym, zm), 'X'): sheave(.15, .13)
    tint(.75, '58686a'); far() or [block(xm-.50+.30*i, xm-.38+.30*i, ym-.24, ym+.24, top, zm-.21, COAT) for i in (0, 1)]
def cheek(x, z0, y0, y1, zt, t=.03):
    """An iron plate that closes the end of the fire chamber round the drum: its upper edge follows the shell and leaves 6 cm of air to the rivets."""
    c = AX((x-A.x)/(B.x-A.x)); r = R+.105; n = lod(16, 8, 4); a0 = -math.asin(min(1, (c.z-zt)/r)); P_ = []; w = (y1-y0)/2; Y0 = max(-w, -math.sqrt(max(0, r*r-(c.z-zt)**2))) if c.z-zt < r else 0
    arc = [(c.y+Y0+(-2*Y0)*i/n) for i in range(n+1)]; top = [(y, c.z-math.sqrt(max(0, r*r-(y-c.y)**2))) for y in arc]; line = [(y0, zt)]*(top[0][0] > y0+.01)+top+[(y1, zt)]*(top[-1][0] < y1-.01); m = iron(1.0)
    for (a, h), (b, k) in zip(line, line[1:]): g.hexa(m, [V((x+s*t/2, y, z)) for s in (-1, 1) for y, z in ((a, z0), (b, z0), (b, k), (a, h))])
FX0, FX1, FZ = 7.65, 11.22, 3.20
def fire():
    """The fire chamber: brick cheeks on both sides of the drum, iron at both ends, three doors, ash holes under them. The smoke goes north under the pan."""
    x0, x1, zt = FX0, FX1, FZ; soot = [((9.43, 2.4, 2.2), 1.3, .62), ((8.27, 2.4, 2.2), .9, .45), ((10.6, 2.4, 2.2), .9, .45), ((9.4, 2.4, 3.2), 1.6, .4)]
    bricks(x0, x1, 2.40, 2.75, T, zt, 41, '', soot, .84, hole=('S', 9.09, 9.77, 1.22, 1.92)); bricks(x0, x1, 5.25, 5.60, T, zt, 42, '', [((9.4, 5.6, 1.4), 1.4, .5)], .84); bricks(x0+.01, x0+.38, 2.75, 5.25, T, 2.25, 43, 'SN'); bricks(x1-.38, x1-.01, 2.75, 5.25, T, 2.10, 44, 'SN'); cheek(x0+.20, 2.2, 2.75, 5.25, zt); cheek(x1-.20, 2.05, 2.75, 5.25, zt)
    recess('S', 9.09, 9.77, 1.22, 1.92, 2.40, .33, MASONRY, .8, FIRE); e = random.Random(2); [kit.stone(V((9.43+e.uniform(-.28, .28), 2.40+e.uniform(.08, .26), 1.25)), .11, e, BLACK, 1.3) for k in range(lod(14, 6, 0))]
    for y0, y1 in ((2.33, 2.755), (5.245, 5.67)): block(x0-.05, x1+.05, y0, y1, zt, zt+.05, iron(1.2)); far() or [block(x0-.05, x1+.05, y, y+.03, zt-.12, zt, iron(1.1)) for y in ((y0,) if y0 < 4 else (y1-.03,))]
    for x in (x0+.10, 8.84, 10.02, x1-.10): bar(iron(1.15), (x, 2.355, T), (x, 2.355, zt), .12, .09); near() and gran.heads([(V((x, 2.31, T+.25+.42*k)), V((0, -1, 0)), UP) for k in range(7)], .045, RUST); bar(iron(1.), (x, 5.64, 1.17 if 8.6 < x < 10.2 else T), (x, 5.64, zt), .11, .08)
    for i, x in enumerate((8.27, 9.43, 10.6)):
        fr = iron(1.0); [block(*q, 2.32, 2.40, z0, z1, fr) for q, z0, z1 in (((x-.45, x-.34), 1.12, 2.02), ((x+.34, x+.45), 1.12, 2.02), ((x-.34, x+.34), 1.12, 1.22), ((x-.34, x+.34), 1.92, 2.02))]
        if i != 1:       # shut: a pale enamelled plate with upright slots through which the fire shows
            m = x-.36, x+.36, 1.19, 1.95; painted_box(m[0], m[1], 2.265, 2.335, m[2], m[3], 'white', 50+i, .95, 'N'); [(tint(.10), block(x-.225+.105*k, x-.155+.105*k, 2.258, 2.27, 1.32, 1.58, BLACK), faces(FIRE, [(x-.215+.105*k, 2.247, 1.33), (x-.165+.105*k, 2.247, 1.33), (x-.165+.105*k, 2.247, 1.57), (x-.215+.105*k, 2.247, 1.57)], [(0, 1, 2, 3)], False, None, [(.1+.2*k, .02), (.18+.2*k, .02), (.18+.2*k, .36), (.1+.2*k, .36)])) for k in range(5)] if not far() else faces(FIRE, [(x-.2, 2.247, 1.34), (x+.2, 2.247, 1.34), (x+.2, 2.247, 1.52), (x-.2, 2.247, 1.52)], [(0, 1, 2, 3)], False, None, [(.1, .04), (.6, .04), (.6, .3), (.1, .3)])
            if not far(): rusty(.9); [box(RUST, (m[0]-.01, 2.285, z), (.10, .10, .09)) for z in (1.32, 1.82)]; [bar(RUST, (m[0], 2.255, z), (m[0]+.26, 2.255, z), .055, .02) for z in (1.32-.05, 1.82)]; bar(IRON, (x+.27, 2.20, 1.62), (x+.27, 2.20, 1.86), .035); [bar(IRON, (x+.27, 2.265, z), (x+.27, 2.20, z), .03) for z in (1.64, 1.84)]
        else:
            with here(x-.36, 2.315, 0, math.radians(-83)): painted((0, 0, 1.19), (.70, 0, 0), (0, 0, .76), FE, 52, 1.5, (0, -1, 0)); painted((0, .05, 1.19), (.70, 0, 0), (0, 0, .76), FE, 53, 1.0, (0, 1, 0)); tint(1.); [block(*q, FE) for q in ((0, .70, 0, .05, 1.185, 1.19), (0, .70, 0, .05, 1.95, 1.955), (.70, .705, 0, .05, 1.19, 1.95))]; near() and [bar(rusty(1.), (.02, -.012, z), (.55, -.012, z), .06, .02) for z in (1.32, 1.82)]
            far() or [box(rusty(.9), (x-.37, 2.30, z), (.09, .09, .09)) for z in (1.32, 1.82)]
        z0, z1 = .42, .74; far() or [block(*q, 2.33, 2.40, a, b, fr) for q, a, b in (((x-.34, x-.26), z0-.06, z1+.06), ((x+.26, x+.34), z0-.06, z1+.06), ((x-.26, x+.26), z0-.06, z0), ((x-.26, x+.26), z1, z1+.06))]; tint(.06); block(x-.26, x+.26, 2.385, 2.398, z0, z1, BLACK); faces(FIRE, [(x-.24, 2.38, z0+.01), (x+.24, 2.38, z0+.01), (x+.24, 2.38, z0+.12), (x-.24, 2.38, z0+.12)], [(0, 1, 2, 3)], False, None, [(.2, .20), (.8, .20), (.8, .40), (.2, .40)])
        if near() and i != 1: g.hexa(iron(1.1), [(x+a, y, z) for z, k in ((z1-.02, 0), (z1+.01, 0)) for a, y in ((-.27, 2.20), (.27, 2.20), (.27, 2.34), (-.27, 2.34))])
def fuel():
    """Split logs between stakes, coal in a heap, a shovel that leans on the chamber."""
    e = random.Random(3); x0, x1 = 6.55, 7.60
    for j in range(5):
        for i in range(5-(j > 2)):
            y, z, r = .61+.165*i+(j % 2)*.082, T+.078+.128*j, e.uniform(.074, .092); k = lod(7, 5, 3); a0 = e.uniform(0, 6); o = [e.uniform(-.05, .05) for _ in (0, 1)]; q = [(r*e.uniform(.78, 1.08)*math.cos(a0+math.tau*t/k), r*e.uniform(.78, 1.08)*math.sin(a0+math.tau*t/k)) for t in range(k)]; c = e.uniform(.30, .55); u = e.random()
            faces(TIMBER, [(x, y+a, z+b) for x in (x0+o[0], x1+o[1]) for a, b in q], [(t, (t+1) % k, k+(t+1) % k, k+t)[::-1] for t in range(k)], False, [[c, c*.88, c*.74]]*(2*k), [(t*.05+u, s*.55+u) for s in (0, 1.05) for t in range(k)]); c = e.uniform(1.0, 1.45)
            for x, s in ((x0+o[0], -1), (x1+o[1], 1)): far() or faces(TIMBER, [(x, y+a, z+b) for a, b in q], [tuple(range(k))[::-s]], False, [[c, c*.86, c*.62]]*k, [(a*.3+u, b*.3+u) for a, b in q])
    [upright(x, y, T, .95, .07) for x in (6.80, 7.36) for y in (.47, 1.445)]
    coal((9.75, 1.02), .64, .60, 5); x = 10.02; beam((x, 1.60, .20), (x, 2.27, 1.52), .038, None, 1.5); m = iron(1.3); g.hexa(m, [V((x+a, y, z)) for d in (0, .02) for a, y, z in ((-.13, 1.24, T+.02+d), (.13, 1.24, T+.02+d), (.11, 1.62, .24+d), (-.11, 1.62, .24+d))]); far() or bar(rusty(), (x-.07, 2.275, 1.53), (x+.07, 2.275, 1.53), .035)
def coal(c, r, h, seed):
    e = random.Random(seed); n, m = lod((22, 6), (14, 4), (8, 2)); P_ = [V((c[0], c[1], T+h))]; K = [[.10]*3]
    for j in range(1, m+1):
        for i in range(n): t = j/m; a = math.tau*i/n; q = r*t*e.uniform(.90, 1.10)*(1.15 if math.cos(a) > 0 else 1.); P_.append(V((c[0]+q*math.cos(a), c[1]+q*math.sin(a)*.86, T+h*(1-t)**.85*e.uniform(.85, 1.12)+.004))); K.append([e.uniform(.05, .16)]*3)
    faces(BLACK, P_, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], False, K)
    for _ in range(lod(150, 40, 0)): a = e.uniform(0, 6.3); t = e.random()**.6; q = r*t*1.12; kit.stone(V((c[0]+q*math.cos(a), c[1]+q*math.sin(a)*.86, T+h*max(0, 1-t)**.85+.012)), e.uniform(.035, .075), e, BLACK, 1.)


# ------------------------------------------------------------------ the feed box, its screw and the way of the damp air
def with_hole(x, y0, y1, z0, z1, c, r, k, seed, out, v=1., rim=True):
    """An upright wall across the drum's axis with a round hole for it."""
    n = lod(48, 24, 12); e = random.Random(seed); H, E, K, U = [], [], [], []
    for i in range(n): a = math.tau*(i+.5)/n; p, q = math.cos(a), math.sin(a); f = min(((y1-c.y) if p > 0 else (y0-c.y))/p, ((z1 if q > 0 else z0)-c.z)/q); H.append(V((x, c.y+r*p, c.z+r*q))); E.append(V((x, c.y+f*p, c.z+f*q)))
    for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1)): i = min(range(n), key=lambda j: (E[j]-V((x, y, z))).length); E[i] = V((x, y, z))
    for p in H+E: q = e.uniform(.85, 1.); K.append([v*q*(1. if p in E else .75)]*3); U.append((p.y*.4, p.z*.4))
    s = 1 if out > 0 else -1; faces(k, H+E, [(i, n+i, n+(i+1) % n, (i+1) % n)[::s] for i in range(n)], False, K, U)
    if not rim: return
    with spot((x, c.y, c.z), U_): tint(1.2); rev(RUST, [(-.03, r), (-.03, r+.07), (.03, r+.07), (.03, r)], 48)
WX0, WX1, WY0, WY1, WZ0, WZ1 = 3.15, 4.65, 2.60, 5.40, 2.45, 5.62
def roof_z(y): return 6.17-.40*abs(y-4.)
def feed_box():
    """The high end: a box of recovered sheet on timber legs round the drum's mouth, with a small window and a tin roof."""
    x0, x1, y0, y1, z0, z1 = WX0, WX1, WY0, WY1, WZ0, WZ1; X, Y, Z = V((x1-x0, 0, 0)), V((0, y1-y0, 0)), V((0, 0, z1-z0)); e = random.Random(5)
    for i, x in enumerate((x0+.02, x1-.02)):
        for j, y in enumerate((y0+.02, y1-.02)): upright(x, y, T, z1-.07, .15, .62, e); near() and bar(rusty(1.1), (x+(.085 if i else -.085), y+(.085 if j else -.085), z0), (x+(.085 if i else -.085), y+(.085 if j else -.085), z1-.09), .035)
    a, b, lo, hi = x0+.42, x0+1.10, 3.86, 4.36; W = (a-x0, b-x0, lo-z0, hi-z0); out = (0, -1, 0)      # the south wall with its window
    for p, q, u, w, s in ((0, W[0], 0, z1-z0, 1), (W[1], x1-x0, 0, z1-z0, 2), (W[0], W[1], 0, W[2], 3), (W[0], W[1], W[3], z1-z0, 4)): ribbed((x0+p, y0, z0+u), (0, 0, w-u), (q-p, 0, 0), TIN, 1.18, 60+s, .55, None, out)
    recess('S', a, b, lo, hi, y0-.005, .16, TIN, .30, BLACK); see_([(a, y0-.02, lo), (b, y0-.02, lo), (b, y0-.02, hi), (a, y0-.02, hi)]); far() or [beam(p, q, .075, .06, 1.1, e) for p, q in (((a-.09, y0-.035, lo-.02), (b+.09, y0-.035, lo-.02)), ((a-.09, y0-.035, hi+.02), (b+.09, y0-.035, hi+.02)), ((a-.03, y0-.035, lo), (a-.03, y0-.035, hi)), ((b+.03, y0-.035, lo), (b+.03, y0-.035, hi)))]
    far() or painted((a-.10, y0-.032, 2.95), (.86, 0, 0), (0, 0, .62), 'cream', 7, 1.2, out); near() and gran.heads([(V((a-.06+.78*i, y0-.032, 2.99+.54*j)), V(out), UP) for i in (0, 1) for j in (0, 1)], .04, RUST)
    ribbed((x0, y0, z0), Z, Y, TIN, 1.05, 65, .4, '9fb0b8', (-1, 0, 0)); ribbed((x0, y1, z0), Z, X, TIN, 1.0, 66, .7, None, (0, 1, 0)); with_hole(x1, y0, y1, z0, z1, AX((x1-A.x)/(B.x-A.x)), R+.10, TIN, 67, 1, 1.1); painted((x0, y0, z0), X, Y, TIN, 68, .5, (0, 0, -1))
    for z in (z0+.04, 4.72):       # iron belts round the box
        o = .035; rusty(1.15); [bar(RUST, p, q, .05, .09) for p, q in (((x0-o, y0-o, z), (x1+o, y0-o, z)), ((x0-o, y0-o, z), (x0-o, y1+o, z)), ((x0-o, y1+o, z), (x1+o, y1+o, z)))]; near() and gran.heads([(V((x0+.1+.32*i, y0-o-.025, z)), V(out), UP) for i in range(5)], .04, RUST)
    zr = roof_z(4.)
    for s, y in ((1, y0), (-1, y1)):
        for x, n, side in ((x0, (-1, 0, 0), 0), (x1, (1, 0, 0), 1)):       # the gables
            P_ = [V((x, y, z1)), V((x, 4., z1)), V((x, 4., zr-.05)), V((x, y, roof_z(y)-.03))]; w = (P_[1]-P_[0]).cross(P_[2]-P_[0]).dot(V(n)) > 0; faces(TIN, P_, [(0, 1, 2, 3)[::1 if w else -1]], False, [[.95]*3]*4, [(p.y*.4, p.z*.4) for p in P_])
        ye = 4.-s*1.56; q = V((0, 4.-ye, zr-roof_z(ye))); [ribbed(V((x0-.12+.62*i, ye, roof_z(ye)+.018*(i % 2))), q, V((.64, 0, 0)), TIN, 1.15 if i != 1 else 1.0, 70+i+4*(s < 0), (.35, .9, .45)[i], None, None, back=True) for i in range(3)]
    tint(1.2); bar(RUST, (x0-.14, 4., zr+.035), (x1+.14, 4., zr+.035), .20, .03)
def screw():
    """The grain screw: out of a tub in the pan's corner it climbs over the box's eaves and drops the wet salt through the roof into the drum's high end. Its motor sits at the top."""
    x = 4.25; a, b = V((x, 8.93, 1.78)), V((x, 4.80, 6.90)); u = (b-a).normalized(); tint(1.15, 'a89668'); old = [a, b]; pipe(old, .17, '9b9072', PAINT, .2, .92, 99, ends=False); [cuff(a.lerp(b, t), u, .17, 1.28, .05) for t in (.06, .30, .53, .76, .97)]
    ze = roof_z(4.80); pipe([b-UP*.0, V((x, 4.80, ze-.30))], .14, '9b9072', PAINT, .2, .90, 99, ends=False); cuff(V((x, 4.80, ze+.10)), UP, .14, 1.45, .05); cuff(b-UP*.30, UP, .14, 1.4, .05); motor(b+u*.20, tuple(u), .16, .40, '667d7f')
    with spot(b+u*.10, u): tint(1.1); rev(FE, [(-.12, .19), (.10, .19), (.10, .10), (.20, .10)], 14)
    y = 6.95; z = a.z+(a.y-y)*u.z/-u.y; [beam((x+s*.40, y, T), (x+s*.09, y, z-.20), .09, None, .7) for s in (-1, 1)]; beam((x-.27, y, 1.95), (x+.27, y, 1.95), .06, .08, .7); far() or [shoe(x+s*.40, y, .09) for s in (-1, 1)]; far() or beam((x-.17, y, z-.24), (x+.17, y, z-.24), .10, .08, .8)
    x0, x1, y0, y1, z0, z1 = 4.04, 4.50, 8.70, 9.22, 1.32, 1.86; tub(x0, x1, y0, y1, z0, z1, .035, 90, TIN, 1.1); q = random.Random(4); wet_heap(((x0+x1)/2, (y0+y1)/2+.06), .20, z1-.16, .10, 6, .9)
def tub(x0, x1, y0, y1, z0, z1, t, seed, k=None, v=1.1, floor=True):
    """An open box of thin sheet, with a folded iron rim."""
    k = k or TIN; X, Y, Z = V((x1-x0, 0, 0)), V((0, y1-y0, 0)), V((0, 0, z1-z0))
    for i, (o, a, n) in enumerate((((x0, y0, z0), X, (0, -1, 0)), ((x1, y0, z0), Y, (1, 0, 0)), ((x0, y1, z0), X, (0, 1, 0)), ((x0, y0, z0), Y, (-1, 0, 0)))):
        painted(o, a, Z, k, seed+i, v, n); n = V(n); far() or painted(V(o)-n*t, a, Z, k, seed+i+5, v*.62, tuple(-n))
    if floor: painted((x0, y0, z0+.02), X, Y, k, seed+4, v*.5, (0, 0, 1)); painted((x0, y0, z0), X, Y, k, seed+9, v*.5, (0, 0, -1))
    m = rusty(1.15); w = max(.05, t*1.6); [bar(m, p, q, w, .045) for p, q in (((x0-.012, y0+t/2, z1), (x1+.012, y0+t/2, z1)), ((x0-.012, y1-t/2, z1), (x1+.012, y1-t/2, z1)), ((x0+t/2, y0, z1), (x0+t/2, y1, z1)), ((x1-t/2, y0, z1), (x1-t/2, y1, z1)))]
def wet_heap(c, r, z, h, seed, v=1.):
    """A cone of damp salt with a soft outline."""
    e = random.Random(seed); n, m = lod((20, 5), (12, 3), (7, 2)); P_ = [V((*c, z+h))]; K = [[v*1.02]*3]
    for j in range(1, m+1):
        for i in range(n): t = j/m; a = math.tau*i/n; q = r*t*e.uniform(.90, 1.10); P_.append(V((c[0]+q*math.cos(a), c[1]+q*math.sin(a), z+h*(1-t)**1.12*e.uniform(.94, 1.06)-.01*(j == m)))); K.append([v*e.uniform(.88, 1.)]*3)
    faces(SALT, P_, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m) for i in range(n)], True, K, [(p.x*1.4, p.y*1.4) for p in P_])
def crust(c, r, z, h, seed, v):
    """A floating cake of salt: flat, torn at its edge."""
    e = random.Random(seed); n = lod(11, 7, 5); a0 = e.uniform(0, 6); q = e.uniform(.6, 1.); P_ = []
    for f, z_ in ((1., -.012), (.86, h*.75), (.45, h)):
        for i in range(n): a = a0+math.tau*i/n; k = r*f*e.uniform(.74, 1.2); P_.append(V((c[0]+k*math.cos(a), c[1]+k*q*math.sin(a), z+z_*e.uniform(.7, 1.15)))); 
    faces(SALT, P_, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in (0, 1) for i in range(n)]+[tuple(2*n+i for i in range(n))], False, [[v*k*e.uniform(.9, 1.05)]*3 for k in (.72, .95, 1.) for _ in range(n)], [(p.x*1.4, p.y*1.4) for p in P_])
BIN, CH = (1.75, 10.7), (2.1, 13.8)
def damp_air():
    """Out of the feed box's roof straight over to the dust bin, and from there into the chimney."""
    r, z = .25, 7.0; x, y = 3.60, 3.70; ze = roof_z(y); tin_pipe([(x, y, ze-.10), (x, y, z), (BIN[0], y, z), (*BIN, z), (*BIN, 6.38)], r, .46, [((x, y, 6.42), UP), ((2.68, y, z), (1, 0, 0)), ((BIN[0], 4.55, z), (0, 1, 0)), ((BIN[0], 7.15, z), (0, 1, 0)), ((BIN[0], 9.65, z), (0, 1, 0)), ((*BIN, 6.47), UP)])
    with here(x, y): tint(1.2); rev(RUST, [(ze-.10, r+.13), (ze+.10, r+.10), (ze+.22, r+.02)], 20)
    x, y = 1.34, 8.42; upright(x, y, T, z-.30, .13, .62); beam((x-.10, y, z-.30), (x+.62, y, z-.30), .11, .09, .7); far() or beam((x+.02, y, z-1.0), (x+.55, y, z-.34), .07, None, .7)      # a mast half way along the pipe
def dust_bin():
    r = .72; t = 4.5; e = random.Random(9)
    with here(*BIN):
        round_plates(.13, 3.02, t, TIN, 81, 3, 30, .92, r); round_plates(r, t, 6.10, TIN, 82, 3, 36, 1.0)
        n = 10; prof = ((6.10, r+.03), (6.36, .30)); K = [[.95*e.uniform(.8, 1.1)]*3 for _ in range(n)]; [faces(TIN, [polar(q, a, z) for z, q in prof for a in (math.tau*i/n, math.tau*(i+1)/n)], [(0, 1, 3, 2)], False, [K[i]]*4, [(u*.35+i*.21, s*.3) for s in (0, 1) for u in (0, 1)]) for i in range(n)]; far() or [rod(rusty(1.2), polar(r+.03, math.tau*i/n, 6.105), polar(.30, math.tau*i/n, 6.365), .04, .025) for i in range(n)]
        for z in (t, 5.30, 6.09): tint(1.25); rev(RUST, [(z-.04, r-.01), (z-.04, r+.035), (z+.04, r+.035), (z+.04, r-.01)], 36)
        far() or [bar(rusty(1.1), polar(r+.008, a, t), polar(r+.008, a, 6.1), .05, .018) for a in (random.Random(82).uniform(0, 2)+math.tau*i/3 for i in range(3))]; tint(.10); rev(BLACK, [(6.12, 0), (6.12, r)], 20)
        tint(1.2); rev(RUST, [(2.42, .14), (3.05, .14)], 14); [upright(a, b, T, 5.0, .11, .60, e) for a in (-.62, .62) for b in (-.62, .62)]; far() or [bar(rusty(1.), (a*.80, b*.80, z), (a, b, z), .05, .07) for a in (-.62, .62) for b in (-.62, .62) for z in (t+.02,)]; far() or [beam(p, q, .06, .09, .7, e) for p, q in (((-.62, -.62, 1.44), (.62, -.62, 1.44)), ((-.62, .62, 1.44), (.62, .62, 1.44)), ((.62, -.62, 2.9), (.62, .62, 2.9)), ((-.62, -.62, 2.9), (-.62, .62, 2.9)))]
        boards(-.74, .74, -.74, .74, 1.53, 'x', 6, 3, .8); round_plates(.33, 1.53, 2.36, TIN, 83, 1, 20, 1.15, .37); tint(1.); rev(TIN, [(2.36, .39), (2.40, .39), (2.46, .16), (2.46, .0)], 20); far() or [rev(rusty(1.), [(z, .35), (z, .385), (z+.04, .385), (z+.04, .35)], 20) for z in (1.62, 2.18)]
def chimney():
    """Three lengths of old pipe on a brick foot, held by three wires; the flue from under the pan enters below, the damp air half way up."""
    x0, x1, y0, y1 = 1.3, 2.9, 13., 14.6; bricks(x0, x1, y0, y1, T, 2.10, 91, '', [((2.1, 13., 2.2), 1.3, .35)]); slabs(x0-.08, x1+.08, y0-.08, y1+.08, 2.10, 2.22, 2, 'x', 4)
    with here(*CH):
        Z = (2.22, 5.22, 8.12, TOP-.05); Q = (.50, .47, .44, .42)
        for i, k in enumerate((RUST, 'white', RUST)):
            for j in range(2): a, b = Z[i]+(Z[i+1]-Z[i])*j/2, Z[i]+(Z[i+1]-Z[i])*(j+1)/2; q, w = Q[i]+(Q[i+1]-Q[i])*j/2, Q[i]+(Q[i+1]-Q[i])*(j+1)/2; round_plates(q, a, b, k, 95+3*i+j, 2, 28, (.80, .86, .95)[i], w)
        for z, q in zip((Z[0]+.05, Z[1], Z[2], Z[3]-.16), Q):
            tint(1.1); rev(RUST, [(z-.05, q-.02), (z-.05, q+.09), (z+.05, q+.09), (z+.05, q-.02)], 28); near() and gran.heads([(polar(q+.05, math.tau*i/14, z+.05), UP, polar(1, math.tau*i/14)) for i in range(14)], .045, RUST)
        tint(1.3); rev(RUST, [(Z[3]-.07, Q[3]), (Z[3], Q[3]+.05), (TOP, Q[3]+.05), (TOP, Q[3]-.05), (TOP-.6, Q[3]-.05)], 28); tint(.03); rev(BLACK, [(TOP-.6, Q[3]-.04), (TOP-.6, 0)], 20)
    for q in ((.30, 17.6), (5.2, 17.6), (.30, 9.72)):
        d = (V((*q, 0))-V((*CH, 0))).normalized(); p = V((*CH, 8.06))+d*.52; wire([p, V((*q, T+.24))], .014, '2c2a28', .8); box(iron(1.), p-d*.03, (.06, .06, .10)); far() or (tint(1.1, '8d8478'), block(q[0]-.16, q[0]+.16, q[1]-.16, q[1]+.16, T, T+.16, CON)); g.torus(rusty(1.), q, T+.20, .05, .014, 10, 5) if near() else None
    bricks(2.92, 3.95, 12.2, 13.2, T, 1.15, 92, 'E'); bricks(2.4, 2.92, 12.2, 13.0, T, 1.15, 93, 'EN'); slabs(2.36, 3.94, 12.15, 13.0, 1.15, 1.25, 3, 'x', 6); slabs(2.98, 3.94, 13.0, 13.25, 1.15, 1.25, 2, 'x', 7)
    r = .20; z = 5.60; tin_pipe([(BIN[0]+.68, BIN[1], z), (3.05, BIN[1], z), (3.05, CH[1], z), (CH[0]+.42, CH[1], z)], r, .38, [((2.55, BIN[1], z), (1, 0, 0)), ((3.05, 11.95, z), (0, 1, 0)), ((CH[0]+.55, CH[1], z), (1, 0, 0))])


# ------------------------------------------------------------------ the brine: vat, pump, pan and the heat below it
VAT = (1.75, 5.9)
def brine_in():
    r = .13; port_at('W', 3., r, tank.PIPE, LIQ, .5); tank.pipe_([(.5, 3., LIQ), (VAT[0], 3., LIQ), (VAT[0], VAT[1]-1.27, LIQ)], r, (False, True), .30); tank.gate((.80, 3., LIQ), (1, 0, 0), r); tank.stripes((.24, 3., LIQ), (1, 0, 0), r); joint_ = ((VAT[0], 3.75, LIQ), (0, 1, 0)); tank.joints([joint_], r); far() or [block_(x, y, LIQ-r) for x, y in ((1.25, 3.), (VAT[0], 4.05))]
    far() and (tint(.8, tank.PIPE), tube(PAINT, [V(p) for p in ((.06, 3., LIQ), (VAT[0], 3., LIQ), (VAT[0], VAT[1]-1.3, LIQ))], r, 5, .3))
    with here(*VAT):
        n = lod(36, 18, 12); m = 1.345; K = [[.55]*3, [.69]*3]; P_ = [polar(m, math.tau*i/n, z) for z in (T, .50) for i in range(n+1)]; faces(MASONRY, P_, [(i, i+1, n+2+i, n+1+i) for i in range(n)], False, [K[j] for j in (0, 1) for _ in range(n+1)], [(math.tau*i/n*m*.21, z*.21) for z in (T, .50) for i in range(n+1)]); tint(1.05, 'a89d8f'); rev(CON, [(.50, m+.02), (.54, m+.02), (.54, 1.0)], n)
    staves(VAT, 1.30, .54, 3.10, 5, 3, 28, .95, .10); cap_of_boards(VAT, 1.40, 3.10, .55, 4, 1.6, 28); ladder_(3.20, 6.62, T, 3.15, 'E', ((1.1, .25), (2.6, .25)))
    motor_z = 3.68; tint(1.); far() or box(iron(1.), (*VAT, motor_z-.02), (.42, .42, .08)); gran.motor_up(VAT, motor_z, .17, .40, '8c8a5e')
def block_(x, y, z, w=.30): tint(1.05, 'a09587'); block(x-w/2, x+w/2, y-w/2, y+w/2, T, z, CON)
def brine_up():
    """The pump that lifts the brine out of the vat's foot over the walk into the pan."""
    x, r = VAT[0], .10; tank.pipe_([(x, VAT[1]+1.27, LIQ), (x, 7.52, LIQ)], r, (True, False)); tank.pump((x, 7.85, LIQ), (0, 1, 0), '7c9079'); zt = 3.20; xe, y = 4.30, 9.62; tank.pipe_([(x, 8.18, LIQ), (x, y-.02, LIQ), (x, y-.02, zt), (xe, y-.02, zt), (xe, y-.02, 1.80)], r, (False, True), .24); tank.gate((x, 8.66, LIQ), (0, 1, 0), r)
    x = 2.92; upright(x, y-.02, T, zt-r-.03, .11, .7); far() or box(rusty(1.), (x, y-.02, zt-r-.01), (.24, .16, .05)); tank.joints([((x+.45, y-.02, zt), (1, 0, 0))], r)
X0, X1, Y0, Y1 = 3.95, 11.25, 8.55, 13.25
def pan():
    """The open iron pan on brick walls, with crusts of salt that float in the brine and heaps raked together at its east side."""
    bricks(X0+.05, X1-.05, Y0+.05, Y1-.05, T, 1.25, 101, 'T', [((9.4, Y0, .9), 1.4, .3)]); e = random.Random(7)
    X, Y, Z = V((X1-X0, 0, 0)), V((0, Y1-Y0, 0)), V((0, 0, .50))
    for i, (o, a, n) in enumerate((((X0, Y0, 1.25), X, (0, -1, 0)), ((X1, Y0, 1.25), Y, (1, 0, 0)), ((X0, Y1, 1.25), X, (0, 1, 0)), ((X0, Y0, 1.25), Y, (-1, 0, 0)))): painted(o, a, Z, RUST, 110+i, 1.75, n, .1); n = V(n); painted(V(o)-n*.05, a, Z, RUST, 116+i, 1.35, tuple(-n), .1)
    painted((X0, Y0, 1.25), X, Y, RUST, 120, .6, (0, 0, -1)); m = rusty(1.5); [bar(m, p, q, .09, .06) for p, q in (((X0-.03, Y0+.02, 1.75), (X1+.03, Y0+.02, 1.75)), ((X0-.03, Y1-.02, 1.75), (X1+.03, Y1-.02, 1.75)), ((X0+.02, Y0, 1.75), (X0+.02, Y1, 1.75)), ((X1-.02, Y0, 1.75), (X1-.02, Y1, 1.75)))]
    if not far():
        for x in (4.7, 6.0, 7.3, 10.6): bar(rusty(1.2), (x, Y0-.03, 1.22), (x, Y0-.03, 1.74), .07, .06)
        for x in (4.7, 6.0, 7.3, 8.6, 9.9, 10.9): bar(rusty(1.2), (x, Y1+.03, T), (x, Y1+.03, 1.74), .09, .07)
    a, b, c, d = PAN; z = 1.62; faces(BRINE, [(a, c, z), (b, c, z), (b, d, z), (a, d, z)], [(0, 1, 2, 3)], False, [[.75]*3]*4, [(0, 0), (1, 0), (1, 1), (0, 1)])
    [wet_heap(p, r, 1.60, h, 130+i, .76) for i, (p, r, h) in enumerate((((10.35, 9.55), .62, .50), ((10.55, 10.75), .40, .26), ((10.45, 11.75), .46, .30), ((9.55, 9.05), .34, .16), ((10.6, 12.6), .36, .22)))]
    e = random.Random(66)
    for i in range(lod(44, 16, 0)): r = e.uniform(.10, .27); p = (e.uniform(4.4, 10.8), e.uniform(8.95, 12.85)); crust((p[0], p[1]), r, 1.618, r*e.uniform(.22, .36), i, .68)
    for x, k in ((6.65, 'cream'), (9.25, 'green')):       # doors for the soot
        painted_box(x-.30, x+.30, Y1-.05, Y1+.02, .42, 1.0, k, 140, .95, 'S'); far() or [bar(rusty(1.), p, q, .06) for p, q in (((x-.33, Y1, .39), (x+.33, Y1, .39)), ((x-.33, Y1, 1.03), (x+.33, Y1, 1.03)), ((x-.33, Y1, .39), (x-.33, Y1, 1.03)), ((x+.33, Y1, .39), (x+.33, Y1, 1.03)))]; near() and bar(IRON, (x+.18, Y1+.045, .62), (x+.18, Y1+.045, .82), .06, .06)
    x, y = 8.75, 9.75; beam((x+.02, y+.06, 1.72), (x+.55, Y1+.02, 2.66), .036, None, 1.5); g.hexa(iron(1.4), [V((x+s, y+a, h)) for a in (0, .025) for s, h in ((-.26, 1.62), (.26, 1.62), (.26, 1.80), (-.26, 1.80))])       # the rake leans on the far rim
    x, y = 9.75, 9.95; beam((x, y, 1.80), (x-.60, Y1+.02, 2.55), .036, None, 1.45); shovel_blade(x, y)
    x0, x1 = 3.18, 3.86; boards(x0, x1, 9.80, 12.05, 1.10, 'y', 3, 8, 1.1); [upright(a, b, T, 1.05, .09, .7) for a in (x0+.06, x1-.06) for b in (9.90, 11.0, 11.95)]; far() or [beam((x0, b, 1.01), (x1, b, 1.01), .08, .08, .7) for b in (9.90, 11.0, 11.95)]; [boards(x0+.02, x1-.02, 9.80-.28*(i+1), 9.80-.28*i, 1.10-.24*(i+1), 'x', 1, 9+i, 1.) for i in range(3)]; far() or [bar(rusty(.9), (a, 9.80, 1.02), (a, 8.94, .28), .05, .16) for a in (x0+.05, x1-.05)]
def shovel_blade(x, y): g.hexa(iron(1.5), [V((x+s*w, y+a, h)) for u in (0, .02) for s, w, a, h in ((-1, .15, -.36, 1.665+u), (1, .15, -.36, 1.665+u), (1, .12, .03, 1.80+u), (-1, .12, .03, 1.80+u))])
def flues():
    """From the fire under the pan; and the covered channel that brings heat from the east edge into a chamber beside the pan."""
    bricks(8.7, 10.1, 5.60, 8.60, T, 1.05, 151, 'SN'); slabs(8.65, 10.15, 5.62, 8.54, 1.05, 1.15, 6, 'y', 8)
    y0, y1 = 10.66, 11.34; e0, e1, h0, h1 = 10.80, 11.20, .80, 1.32; bricks(12.0, 17.94, y0, y1, T, 1.50, 152, 'WE'); slabs(12.02, 17.96, y0-.07, y1+.07, 1.50, 1.62, 12, 'x', 9); bricks(17.90, 17.985, y0, y1, T, 1.50, 153, 'WSN', hole=('E', e0, e1, h0, h1)); recess('E', e0-.006, e1+.006, h0-.006, h1+.006, 17.985, .55, MASONRY, .5)
    bricks(17.94, 17.985, y0, y1, T, 1.50, 154, 'WET'); m = iron(1.15); [block(17.93, 17.999, *q, m) for q in ((e0-.07, e0, h0-.07, h1+.07), (e1, e1+.07, h0-.07, h1+.07), (e0, e1, h0-.07, h0), (e0, e1, h1, h1+.07))]
    bricks(11.26, 12.0, 10.4, 11.6, T, 1.65, 155, ''); slabs(11.31, 12.05, 10.35, 11.65, 1.65, 1.77, 2, 'y', 10); far() or [bar(iron(1.1), (x, y0-.02, T), (x, y0-.02, 1.50), .07, .05) for x in (13.6, 15.2, 16.8)]


# ------------------------------------------------------------------ the low end: the drum's mouth behind old bus windows, the tray, the screen
HX0, HX1, HY0, HY1, HZ0, HZ1 = 12.15, 13.95, 2.60, 5.40, 1.95, 5.05
SX0, SX1 = 12.25, 13.78                                                     # tray and screen, one body that hangs on rods
def tray(y): return 2.40-(y-2.75)*.18                                       # the floor under the mouth
def sieve(y): return 1.75-(y-5.9)*.20                                       # the floor of the screen
DROP, FALL = .30, (.24, 0, -.97)                                            # the way after which every falling grain stands where the next one was, and its direction
HEAP = (12.92, 4.25, .60, .40)
def heap_z(x, y): d = math.hypot((x-HEAP[0])*.95, (y-HEAP[1])*.85)/HEAP[2]; return tray(y)+.05+HEAP[3]*max(0, 1-d)**1.1
GREEN = '7b8270'
def house_roof(y): return 5.12+(y-HY0)/(HY1-HY0)*.50
def grain_house():
    """The low end: a frame of green angle iron and timber with recovered windows on two sides, a blue skirt, a rusty tin roof that rises to the north."""
    x0, x1, y0, y1, z0, z1 = HX0, HX1, HY0, HY1, HZ0, HZ1; e = random.Random(6); lo, hi, mid = 2.56, 4.40, 3.62
    for i, x in enumerate((x0, x1)):
        tint(.78, GREEN); w = .13; bar(PAINT, (x, y0, T), (x, y0, z1+.03), w, w); shoe(x, y0, w); upright(x, y1, T, house_roof(y1)-.05, .14, .62, e)
    m = PAINT
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1))):
        for z, h in ((z0+.03, .09), (lo, .08), (mid, .05), (hi, .08)): tint(e.uniform(.74, .84), GREEN); bar(m, (*a, z), (*b, z), .07 if h > .06 else .045, h)
    def window(o, a, n, out):
        o, a, out = V(o), V(a), V(out); L = a.length; d = a/L
        for i in range(1, n): tint(.78, GREEN); bar(m, o+a*i/n+UP*lo, o+a*i/n+UP*hi, .05, .05)
        for i in range(n):
            for p, q in ((lo+.03, mid-.02), (mid+.02, hi-.03)):
                u, w = o+a*i/n+d*.03, o+a*(i+1)/n-d*.03; f = (0, 1, 2, 3) if d.cross(UP).dot(out) > 0 else (3, 2, 1, 0); tint(1.); faces(CLEARP, [u+UP*p, w+UP*p, w+UP*q, u+UP*q], [f])
                if not far(): L_w = (w-u).length; k = e.uniform(.10, .30); s = e.uniform(.12, .24); faces(GLARE, [u+(w-u)*t+UP*h+out*.012 for t, h in ((k, p+.02), (k+s, p+.02), (min(1, k+s+.30), q-.02), (k+.30, q-.02))], [f])
    window((x0+.065, y0, 0), (x1-x0-.13, 0, 0), 2, (0, -1, 0)); window((x1, y0+.065, 0), (0, y1-y0-.14, 0), 3, (1, 0, 0))
    painted((x0+.06, y0-.02, z0+.07), (x1-x0-.12, 0, 0), (0, 0, lo-z0-.11), 'blue', 200, 1.15, (0, -1, 0)); painted((x1+.02, y0+.06, z0+.07), (0, y1-y0-.13, 0), (0, 0, lo-z0-.11), 'blue', 201, 1.05, (1, 0, 0)); painted((x0+.06, y0+.02, z0+.07), (x1-x0-.12, 0, 0), (0, 0, lo-z0-.11), RUST, 202, .7, (0, 1, 0)); painted((x1-.02, y0+.06, z0+.07), (0, y1-y0-.13, 0), (0, 0, lo-z0-.11), RUST, 203, .7, (-1, 0, 0))
    ribbed((x0+.06, y0, hi+.04), (0, 0, house_roof(y0)-hi-.06), (x1-x0-.12, 0, 0), TIN, 1.05, 204, .35, 'c6baa6', (0, -1, 0), back=True)
    for i in range(4): a, b = y0+.06+(y1-y0-.13)*i/4, y0+.06+(y1-y0-.13)*(i+1)/4; ribbed((x1, a, hi+.04), (0, 0, house_roof((a+b)/2)-hi-.06), (0, b-a, 0), TIN, 1.0, 205+i, .4, 'c2b49d', (1, 0, 0), back=True)
    ribbed((x0+.07, y1, 2.52), (0, 0, house_roof(y1)-2.56), (x1-x0-.14, 0, 0), TIN, 1.05, 210, .6, None, (0, 1, 0), back=True); beam((x0, y1, 2.46), (x1, y1, 2.46), .10, .12, .7, e)
    c = AX((x0-A.x)/(B.x-A.x)); with_hole(x0, y0+.06, y1-.07, z0, 5.12, c, R+.10, TIN, 211, -1, 1.); with_hole(x0+.02, y0+.06, y1-.07, z0, 5.12, c, R+.10, TIN, 212, 1, .5, False); P_ = [V((x0+s, y, z)) for s in (0,) for y, z in ((y0+.06, 5.115), (y1-.07, 5.115), (y1-.07, house_roof(y1)-.05))]; faces(TIN, P_, [(2, 1, 0), (0, 1, 2)], False, [[.9]*3]*3)
    ya, yb = y0-.16, y1+.16; q = V((0, yb-ya, house_roof(yb)-house_roof(ya))); [ribbed((x0-.13+.68*i, ya, house_roof(ya)+.02+.012*(i % 2)), q, (.71, 0, 0), TIN, (.98, 1.05, .94)[i], 215+i, (1.1, .9, 1.2)[i], ('b9aa9e', None, 'b0a59d')[i], None, back=True) for i in range(3)]
    far() or beam((x0+.02, 2.80, 4.92), (x1-.05, 2.80, 4.92), .08, .10, .6, e)
def trough_y(y0, y1, f0, f1, low, side, k, seed, ends=''):
    """A sheet trough along y whose floor falls from f0 to f1; `low` and `side` are the heights of its west and east side."""
    for i, (x, s, h) in enumerate(((SX0, -1, low), (SX1, 1, side))):
        for d, v in ((0, 1.1), (-.025*s, .6)):
            q = [V((x+d, y, z)) for y, z in ((y0, f0-.10), (y1, f1-.10), (y1, f1+h), (y0, f0+h))]; f = (0, 1, 2, 3) if (s > 0) == (d == 0) else (3, 2, 1, 0); L = y1-y0; u = seed*.7+i; faces(PEEL if not d else FE, q, [f], False, [[v]*3]*4, [uv_strip(k, u+a*L, b) for a, b in ((0, 0), (1, 0), (1, (h+.1)/1.4), (0, (h+.1)/1.4))] if not d else None)
        tint(1.05); far() or bar(RUST, (x-.012*s, y0, f0+h), (x-.012*s, y1, f1+h), .055, .035)
    for d, v, f in ((0, .5, (0, 1, 2, 3)), (-.10, .5, (3, 2, 1, 0))): faces(FE, [(SX0, y0, f0+d), (SX1, y0, f0+d), (SX1, y1, f1+d), (SX0, y1, f1+d)], [f], False, [[v]*3]*4)
    for y, f, s in ((y0, f0, -1), (y1, f1, 1)): q = [(SX0, y, f-.10), (SX1, y, f-.10), (SX1, y, f+(.14 if (y == y0 and 'a' in ends) else 0)), (SX0, y, f+(.14 if (y == y0 and 'a' in ends) else 0))]; faces(FE, q, [(0, 1, 2, 3), (3, 2, 1, 0)], False, [[.8]*3]*4)
def layer(x0, x1, y0, y1, h, seed, n, more=None):
    """A bed of white grains with an uneven top."""
    e = random.Random(seed); a, b = lod(n, (n[0]//2, n[1]//2), (2, 4)); P_ = []
    for j in range(b+1):
        for i in range(a+1): x, y = x0+(x1-x0)*i/a, y0+(y1-y0)*j/b; edge = i in (0, a) or j in (0, b); P_.append(V((x, y, (more or h)(x, y) if more and not edge else h(x, y)-(.03 if edge else 0)+(0 if edge else e.uniform(-.012, .024)))))
    faces(GRAIN, P_, [(j*(a+1)+i, j*(a+1)+i+1, (j+1)*(a+1)+i+1, (j+1)*(a+1)+i) for j in range(b) for i in range(a)], True, [[e.uniform(.60, .74)]*3 for _ in P_], [(p.x/gran.TILE, p.y/gran.TILE) for p in P_])
def scatter(n, place, r=(.028, .050), seed=1): e = random.Random(seed); grains([V(place(e)) for _ in range(n)], r, seed, .74, GRAIN)
def shaker():
    """The tray under the drum's mouth and the screen behind it: one body on eight rods, shaken by a crank. White grains lie in it; what falls through the sieve ends in a tub on rollers."""
    trough_y(2.75, 5.98, tray(2.75), tray(5.98), .09, .20, 'blue', 1, 'a'); trough_y(5.90, 9.55, sieve(5.9), sieve(9.55), .28, .28, 'blue', 3)
    a, b = SX0+.03, SX1-.03; layer(a, b, 2.80, 5.96, lambda x, y: tray(y)+.06, 4, (16, 34), lambda x, y: max(tray(y)+.06, heap_z(x, y))); layer(a, b, 6.0, 9.52, lambda x, y: sieve(y)+.10, 5, (9, 22))
    if not far():
        scatter(lod(150, 50, 0), lambda e: (lambda x, y: (x, y, max(tray(y)+.07, heap_z(x, y))+.012))(e.uniform(a+.05, b-.05), e.uniform(2.9, 5.3)), seed=3); scatter(lod(230, 70, 0), lambda e: (lambda x, y: (x, y, sieve(y)+.125))(e.uniform(a+.05, b-.05), e.uniform(6.05, 9.5)), seed=4)
    e = random.Random(12)
    for x in (12.10, 14.0): [upright(x, y, T, 2.90, .13, .72, e) for y in (6.20, 9.62)]; beam((x, 6.05, 2.96), (x, 9.77, 2.96), .12, .13, .80, e)
    [beam((11.98, y, 3.08), (14.12, y, 3.08), .11, .11, .85, e) for y in (6.20, 9.62)]
    if far(): return
    [beam((x, 6.26, 2.35), (x, 6.86, 2.92), .07, None, .75, e) for x in (12.10, 14.0)]
    for y in (6.6, 8.72):
        for x, s in ((12.10, -1), (14.0, 1)): q = V(((SX0 if s < 0 else SX1)+s*.03, y, sieve(y)+.16)); rod(rusty(1.1), q, (x, y, 2.92), .028, .028); near() and (box(RUST, q-V((s*.01, 0, 0)), (.05, .10, .09)), box(RUST, (x, y, 2.885), (.10, .08, .03)))
    for x in (12.62, 13.66): rod(rusty(1.1), (x, 2.70, tray(2.75)+.05), (x, 2.80, 4.90), .028, .028); near() and box(RUST, (x, 2.72, tray(2.75)+.05), (.09, .06, .08))
    x, y, z = 14.62, 6.72, 1.36; plank(14.36, 14.90, 6.58, 7.30, T, 1.02, 'z', .8, e); plank(14.32, 14.94, 6.55, 7.33, 1.02, 1.09, 'y', 1., e); motor((x, y+.10, z), (0, 1, 0), .15, .34, '667d7f'); tint(.7, '4f6062'); box(PAINT, (x, y+.28, 1.16), (.22, .24, .15))
    with spot((x, y+.03, z), 'Y'): tint(1.1); rev(FE, [(-.035, 0), (-.035, .14), (.035, .14), (.035, 0)], 18)
    p, q = V((x-.07, y-.03, z+.06)), V((SX1+.05, y-.03, sieve(y)+.04)); bar(rusty(1.2), p, q, .035, .05); box(RUST, q, (.10, .10, .12)); rod(IRON, p-V((0, .03, 0)), p+V((0, .04, 0)), .05)
    x0, x1, y0, y1 = 12.42, 13.62, 6.42, 8.60; tub(x0, x1, y0, y1, .32, .84, .035, 220, 'cream', 1.0); layer(x0+.04, x1-.04, y0+.04, y1-.04, lambda x, y: .66, 7, (5, 7)); near() and [rod(IRON, (x, y-.04, T+.075), (x, y+.04, T+.075), .15) for x in (x0+.14, x1-.14) for y in (y0+.25, y1-.25)]; [block(x0+.02, x1-.02, y-.05, y+.05, T+.10, .32, rusty(.9)) for y in (y0+.25, y1-.25)]
def falling():
    """The grains on their way from the drum's lip onto the heap; moved by DROP along FALL each one stands where the next one was."""
    e = random.Random(21); d = V(FALL).normalized(); P_ = []
    for i in range(92):
        a = math.radians(-112+60*e.random()**1.1); q = ring_at(1., a, R-.10-e.random()*.06)+U_*.05; u = DROP*((i*.618) % 1-.25)
        while (q+d*u).z > heap_z(*(q+d*u).xy)+.02: P_.append(q+d*u-B); u += DROP
    grains(P_, (.028, .046), 5, .74, GRAIN)


# ------------------------------------------------------------------ the bucket lift and the silo
def board_wall(o, a, b, n, seed, v=1., out=None):
    """A wall of upright boards, each with a shade of its own."""
    o, a, b = V(o), V(a), V(b); e = random.Random(seed); n = lod(n, max(1, n//2), 1); s = 1 if a.cross(b).dot(V(out)) > 0 else -1
    for i in range(n): c = v*e.uniform(.72, 1.18); w = e.uniform(-.05, .05); u, t = e.random(), e.random(); p, q = o+a*(i+.025)/n, o+a*(i+.975)/n; k = a.length/n*.55; faces(TIMBER, [p, q, q+b, p+b], [(0, 1, 2, 3)[::s]], False, [[c*(1+w)*f, c*f, c*(.96-w)*f] for f in (.86, .86, 1., 1.)], [(u, t), (u+k, t), (u+k, t+b.length*.55), (u, t+b.length*.55)])
    q = V(out)*-.012; faces(BLACK, [o+q, o+a+q, o+a+b+q, o+b+q], [(0, 1, 2, 3)[::s]], False, [[.10]*3]*4)
LX0, LX1, LY0, LY1, LZ = 12.65, 13.45, 9.85, 10.55, 8.85
SILO = (15., 13.)
def lift():
    """The bucket lift: a tall timber case, open in front so that its tin buckets show; at its head a motor, and a pipe that drops the grains into the silo."""
    x0, x1, y0, y1, zt = LX0, LX1, LY0, LY1, LZ; e = random.Random(14); w = .14
    [beam((x, y, T), (x, y, zt), w, None, .70, e) for x in (x0+w/2, x1-w/2) for y in (y0+w/2, y1-w/2)]
    board_wall((x0+.02, y0+w, T), (0, y1-y0-2*w, 0), (0, 0, zt-T), 2, 230, .78, (-1, 0, 0)); board_wall((x1-.02, y0+w, T), (0, y1-y0-2*w, 0), (0, 0, zt-T), 2, 231, .85, (1, 0, 0)); board_wall((x0+w, y1-.02, T), (x1-x0-2*w, 0, 0), (0, 0, zt-T), 2, 232, .72, (0, 1, 0)); f = x0+w, y0+.03, x1-x0-2*w
    board_wall((f[0], f[1], .92), (f[2], 0, 0), (0, 0, .80), 2, 233, .8, (0, -1, 0)); board_wall((f[0], f[1], 8.05), (f[2], 0, 0), (0, 0, zt-8.05), 2, 234, .8, (0, -1, 0)); tint(.16); block(x0+.025, x1-.025, y0+.30, y0+.32, 1.6, 8.1, BLACK)
    a, b = f[0]+.045, f[0]+f[2]-.045
    for i in range(lod(11, 11, 11)):       # the buckets, one above the other on their belt
        z = 1.86+.565*i; v = e.uniform(1.15, 1.35)
        if far(): tint(.9, 'aeb0ac'); block(a, b, y0-.02, y0+.28, z, z+.26, PAINT); continue
        q = [V((x, y, h)) for h, s in ((z, .10), (z+.27, 0)) for x, y in ((a+s*.3, y0-.035+s*.9), (b-s*.3, y0-.035+s*.9), (b-s*.3, y0+.295), (a+s*.3, y0+.295))]; tint(e.uniform(.86, 1.), 'aeb0ac'); faces(PAINT, q, [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (3, 2, 1, 0)]); tint(.42); faces(FE, [p+V((0, 0, -.05)) if j > 3 else p for j, p in enumerate(q)], [(4, 5, 6, 7)]); near() and bar(rusty(1.2), q[4]+UP*.0, q[5], .02, .035)
    if not far():
        for z in (1.50, 3.10, 4.70, 6.30, 7.90): o = .012; m = rusty(1.15); [bar(m, p, q, .028, .07) for p, q in (((x0-o, y0-o, z), (x0+.15, y0-o, z)), ((x1-.15, y0-o, z), (x1+o, y0-o, z)), ((x1+o, y0-o, z), (x1+o, y1+o, z)), ((x1+o, y1+o, z), (x0-o, y1+o, z)), ((x0-o, y1+o, z), (x0-o, y0-o, z)))]; near() and gran.heads([(V((x, y0-.026, z)), V((0, -1, 0)), UP) for x in (x0+.07, x1-.07)]+[(V((x1+.026, y, z)), V((1, 0, 0)), UP) for y in (y0+.08, y1-.08)], .045, RUST)
    xm = (x0+x1)/2; zr = zt+.40; g_ = [((y0-.0), (0, -1, 0)), ((y1+.0), (0, 1, 0))]
    for y, n in g_: P_ = [V((x0, y, zt)), V((x1, y, zt)), V((xm, y, zr-.04))]; faces(TIN, P_, [(0, 1, 2) if n[1] < 0 else (2, 1, 0)], False, [[.9]*3]*3)
    for s in (-1, 1): xe = xm+s*.54; ribbed((xe, y0-.12, zr-.54*.99), (-s*.54, 0, .54*.99), (0, y1-y0+.24, 0), TIN, 1.2, 240+s, .5, None, None, back=True)
    tint(1.1); bar(RUST, (xm, y0-.13, zr+.02), (xm, y1+.13, zr+.02), .14, .03)
    ym = (y0+y1)/2; z = 8.42; plank(x0-.62, x0, ym-.20, ym+.20, z-.27, z-.21, 'x', 1., e); motor((x0-.10, ym, z), (-1, 0, 0), .15, .34, '667d7f'); tint(.7, '4f6062'); box(PAINT, (x0-.29, ym, z-.18), (.24, .22, .08)); far() or [beam((x0-.55, ym+s*.15, z-.29), (x0-.02, ym+s*.15, z-.78), .05, None, .8, e) for s in (-1, 1)]
    xp = 13.95; ye = 11.93; z0 = 8.42; k = xp-(x1-.03); r = .15; tin_pipe([(x1-.16, ym, z0+.13), (xp, ym, z0-k), (xp, ye, z0-k-(ye-ym))], r, .16, [((x1+.10, ym, z0-.13), (.707, 0, -.707)), ((xp, ym+.55, z0-k-.55), (0, .707, -.707)), ((xp, ye-.16, z0-k-(ye-ym)+.16), (0, .707, -.707))])
    a = [(12.40, 9.60), (13.70, 9.60), (13.70, 9.83), (12.40, 9.83)]; b = [(12.84, 9.72), (13.26, 9.72), (13.26, 9.83), (12.84, 9.83)]; hop = [V((*p, .90)) for p in a]+[V((*p, .42)) for p in b]; tint(1.15); faces(TIN, hop, [(4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3), (7, 6, 5, 4)]); tint(.9); faces(GRAIN, [p-UP*.07 for p in hop[:4]], [(0, 1, 2, 3)], False, [[.85]*3]*4, [(p.x/1.25, p.y/1.25) for p in hop[:4]]); far() or [bar(rusty(1.1), p, q, .04) for p, q in zip(hop[:4], hop[1:4]+hop[:1])]
    far() or board_wall((f[0], f[1], T), (f[2], 0, 0), (0, 0, .27), 2, 235, .7, (0, -1, 0)); [beam((x, 9.70, T), (x, 9.70, .62), .07, None, .7, e) for x in (12.74, 13.36)] if near() else None
def crossed(a, b, z0, z1, w=.09, e=None):
    """Two crossed braces between two posts."""
    a, b = V((*a, 0)), V((*b, 0)); n = (b-a).normalized().cross(UP)*.05; beam(a+UP*z0+n, b+UP*z1+n, w, w*.7, .72, e); beam(b+UP*z0-n, a+UP*z1-n, w, w*.7, .80, e)
def stand(c, d, z, w, seed, sides='SNW', lo=.45):
    """Four timber legs with a frame on top and crossed braces."""
    e = random.Random(seed); P = [(c[0]+s*d, c[1]+t*d) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [upright(*p, T, z-.22, w, .66, e) for p in P]; o = w*.9
    for t in (-1, 1): beam((c[0]-d-o, c[1]+t*d, z-.11), (c[0]+d+o, c[1]+t*d, z-.11), w*.95, .22, .78, e); far() or beam((c[0]+t*d*.52, c[1]-d-o, z-.10), (c[0]+t*d*.52, c[1]+d+o, z-.10), w*.8, .18, .7, e)
    for s, (i, j) in zip('SENW', ((0, 1), (1, 2), (2, 3), (3, 0))): s in sides and crossed(P[i], P[j], lo, z-.40, w*.42, e)
def silo():
    """The timber silo on its legs; a tin funnel lets the grains down into the open trough at the east edge."""
    c = SILO; stand(c, 1.15, 2.60, .23, 16, 'SNW'); staves(c, 1.65, 2.60, 6.10, 6, 17, 36, 1.0); cap_of_boards(c, 1.74, 6.10, .55, 18, 1.08, 36); ladder_(13.16, 13., T, 6.25, 'W', ((3.0, .20), (5.7, .20)))
    with here(*c): tint(.55); rev(TIMBER, [(2.605, 1.62), (2.605, 0)][::-1], 24)
    q = [V((c[0]+s*k, c[1]+t*k, z)) for z, k in ((2.59, .62), (1.30, .15)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; tint(1.0); faces(RUST, q, [(4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)]); far() or [bar(rusty(1.3), p, r_, .04) for p, r_ in zip(q[4:], q[5:]+q[4:5])]; far() or box(iron(1.2), (c[0]+.05, c[1], 1.40), (.62, .36, .03))
    x0, x1, y0, y1 = 14.62, 17.992, 12.74, 13.26; f = lambda x: .92-(x-x0)/(x1-x0)*.24
    for i, (y, s) in enumerate(((y0, -1), (y1, 1))): plank_ = [V((x, y+t, f(x)+h)) for t in (-.025, .025) for x, h in ((x0, -.05), (x1, -.05), (x1, .26), (x0, .26))]; wood_(1.9 if i else 1.7, rnd); con.board([plank_[j] for j in (0, 1, 5, 4, 3, 2, 6, 7)], (1, 0, 0))
    tint(1.); g.hexa(TIN, [V((x, y, f(x)+h)) for h in (-.05, 0) for x, y in ((x0, y0+.03), (x1, y0+.03), (x1, y1-.03), (x0, y1-.03))]); layer(x0+.02, x1-.004, y0+.03, y1-.03, lambda x, y: f(x)+.12, 9, (22, 4), lambda x, y: f(x)+.12+.13*math.exp(-((x-c[0])/.34)**2)+.05*random.Random(int(x*91+y*37)).random()); scatter(lod(110, 30, 0), lambda e: (lambda x: (x, e.uniform(y0+.08, y1-.08), f(x)+.15+.12*math.exp(-((x-c[0])/.34)**2)))(e.uniform(x0+.1, x1-.06)), seed=8)
    for x in (14.80, 16.60, 17.66): [beam((x, y, T), (x, y, f(x)-.05), .09, None, .75) for y in (y0+.05, y1-.05)]; far() or beam((x, y0-.06, f(x)-.10), (x, y1+.06, f(x)-.10), .08, .09, .8)


# ------------------------------------------------------------------ plastic: heap, shredder, wash
PLASTIC = ('c4c2b8', 'bcbcb4', 'b0b8ba', '94a4af', '687f94', '485c73', '748676', 'a0ab98', '3e4f61')
def jug(p, s, hue, e):
    """A canister, a bottle or a box, lying as it fell."""
    q = Matrix.Rotation(e.uniform(0, 6.3), 4, 'Z') @ Matrix.Rotation(e.choice((0, .3, 1.45, 1.6, -1.5))+e.uniform(-.25, .25), 4, 'X'); kind = e.random(); tint(e.uniform(.56, .82), hue); a, b, h = ((.50, .32, .73) if kind < .45 else (.30, .30, .62) if kind < .75 else (.45, .33, .26)); low = min((q @ V((x*a*s, y*b*s, z*h*s))).z for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)); p = V(p); p.z = max(p.z, T+.004-low); q = Matrix.Translation(p) @ q
    with placed(q):
        if kind < .45:
            a, b, h = s*.50, s*.32, s*.62; k = .22; ring_ = lambda f: [(u*a*f, v_*b*f) for u, v_ in ((-1, -1+k), (-1+k, -1), (1-k, -1), (1, -1+k), (1, 1-k), (1-k, 1), (-1+k, 1), (-1, 1-k))]; P_ = [V((x, y, z)) for z, f in ((-h, .92), (-h*.8, 1.), (h*.55, 1.), (h*.95, .45)) for x, y in ring_(f)]; faces(COAT, P_, [(8*j+i, 8*j+(i+1) % 8, 8*j+8+(i+1) % 8, 8*j+8+i) for j in range(3) for i in range(8)]+[tuple(range(8))[::-1], tuple(range(24, 32))], False); near() and rev(COAT, [(h*.95, s*.11), (h*1.18, s*.11), (h*1.18, 0)], 8)
        elif kind < .75: r = s*.30; rev(COAT, [(-s*.6, 0), (-s*.6, r), (s*.25, r), (s*.48, r*.42), (s*.62, r*.42), (s*.62, 0)], 10)
        else: box(COAT, (0, 0, 0), (s*.9, s*.66, s*.5)); near() and (tint(.5, hue), box(COAT, (0, 0, s*.26), (s*.78, s*.54, .012)))
def crate(p, turn, hue, tilt=0.):
    with placed(Matrix.Translation(V(p)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')):
        a, b, h, t = .27, .19, .24, .025; tint(1., hue); [box(COAT, c, s) for c, s in (((0, -b, h/2), (2*a, t, h)), ((0, b, h/2), (2*a, t, h)), ((-a, 0, h/2), (t, 2*b, h)), ((a, 0, h/2), (t, 2*b, h)), ((0, 0, .02), (2*a, 2*b, .03)))]
        if near(): tint(.42, hue); [box(COAT, (-a+.09+.12*i, s*(b+.014), z), (.07, .006, .06)) for i in range(4) for s in (-1, 1) for z in (.08, .17)]
def plastics():
    """Old canisters, bottles and crates, tipped off in front."""
    e = random.Random(23); c = (12.55, 1.20); n = lod(38, 24, 9)
    for i in range(n):
        t = ((i+.5)/n)**.62; a = i*2.4+e.uniform(-.3, .3); s = e.uniform(.26, .40)*lod(1, 1.15, 1.7); h = .52*(1-t)**.9; jug((c[0]+.98*t*math.cos(a), c[1]+.74*t*math.sin(a), T+s*.20+h), s, e.choice(PLASTIC), e)
    if not far(): crate((11.24, .72, T), .35, '45576d'); crate((13.52, .50, T), -.5, '6d7f5e', 0.); near() and [jug((x, y, T+.09), .22, h, e) for x, y, h in ((11.52, 1.66, 'b0b8ba'), (13.66, 1.22, 'c4c2b8'), (13.40, 1.80, '687f94'), (12.10, .30, '94a4af'))]
SH = (16.1, 2.6)
def slant(q0, q1, z0, z1, k, seed, v=1., inner=.55):
    """Four sloping sheets between a rim and a throat, both given as (x0, x1, y0, y1); seen from outside and from inside."""
    P = lambda q, z: [V((q[0], q[2], z)), V((q[1], q[2], z)), V((q[1], q[3], z)), V((q[0], q[3], z))]; a, b = P(q0, z0), P(q1, z1); mid = sum(a+b, V((0, 0, 0)))/8; e = random.Random(seed)
    for i in range(4):
        j = (i+1) % 4; n = lod(4, 2, 1); m_ = lod(3, 1, 1); L = [(b[i].lerp(b[j], s/n), a[i].lerp(a[j], s/n)) for s in range(n+1)]; P_ = [p.lerp(q, t/m_) for t in range(m_+1) for p, q in L]; w = (a[j]-a[i]).length; H = (a[i]-b[i]).length; c = e.uniform(.88, 1.1); U = [(s/n*w*.4+i*.37, t/m_*H*.4+.2) for t in range(m_+1) for s in range(n+1)]; F = [(t*(n+1)+s, t*(n+1)+s+1, (t+1)*(n+1)+s+1, (t+1)*(n+1)+s) for t in range(m_) for s in range(n)]; o = (P_[1]-P_[0]).cross(P_[n+1]-P_[0]).dot(P_[0]-mid) > 0
        faces(k, P_, F if o else [f[::-1] for f in F], False, [blend([v*c]*3, STAIN, .45*e.random()**2) for _ in P_], U); d = (mid-(a[i]+a[j]+b[i]+b[j])/4); d.z = 0; d = d.normalized()*.02; faces(k, [p+d for p in P_], [f[::-1] for f in F] if o else F, False, [[inner*c]*3]*len(P_), U)
        if near(): bar(rusty(1.1), b[i], a[i], .05)
    far() or [bar(rusty(1.2), p, q, .05, .05) for p, q in zip(a, a[1:]+a[:1])]
FLY = V((17.24, 2.32, 2.10))
def shredder():
    """The shredder: a rusty hopper over a green iron box on four legs, a heavy flywheel at its side, driven by a belt from a motor on a wooden sled; a platform to tip the plastic in."""
    x, y = SH; e = random.Random(24); [(bar(iron(1.05), (x+s*.74, y+t*.58, T), (x+s*.74, y+t*.58, 1.66), .13, .13), near() and box(rusty(.9), (x+s*.74, y+t*.58, T+.025), (.24, .24, .05))) for s in (-1, 1) for t in (-1, 1)]
    painted_box(x-.85, x+.85, y-.70, y+.70, 1.65, 2.40, 'green', 250, 1.15); far() or [bar(rusty(1.1), p, q, .06, .06) for z in (1.65, 2.40) for p, q in (((x-.87, y-.72, z), (x+.87, y-.72, z)), ((x+.87, y-.72, z), (x+.87, y+.72, z)), ((x+.87, y+.72, z), (x-.87, y+.72, z)), ((x-.87, y+.72, z), (x-.87, y-.72, z)))]; near() and gran.heads([(V((x-.75+.25*i, y-.706, z)), V((0, -1, 0)), UP) for i in range(7) for z in (1.75, 2.30)], .045, RUST)
    slant((x-1.20, x+1.20, y-1.10, y+1.05), (x-.80, x+.80, y-.65, y+.65), 3.50, 2.42, TIN, 251, .55, .42); tint(.10); block(x-.88, x+.88, y-.74, y+.72, 2.80, 2.82, BLACK)
    n = lod(38, 24, 10); [jug((x+.80*math.sin(i*2.4)*(i/n)**.4, y+.66*math.cos(i*2.4)*(i/n)**.4, 3.26-.22*(i/n)+e.uniform(-.03, .05)), e.uniform(.28, .40)*lod(1, 1.1, 1.6), e.choice(PLASTIC), e) for i in range(n)]
    f = FLY; far() or [(box(iron(1.1), (17.02, yy, 2.10), (.12, .26, .24)), near() and rod(IRON, (16.95, yy, 2.10), (17.10, yy, 2.10), .10)) for yy in (2.32, 2.88)]
    strap_belt((f.y, f.z), .30, (3.55, .66), .12, 17.45, .08, '2a2522'); motor((17.36, 3.55, .66), (-1, 0, 0), .20, .46, '6b7f55'); tint(.9); rod(IRON, (17.32, 3.55, .66), (17.52, 3.55, .66), .08)
    with spot((17.45, 3.55, .66), 'X'): sheave(.12, .11)
    [plank(16.62, 17.66, yy-.08, yy+.08, T, .30, 'x', .8, e) for yy in (3.30, 3.80)]; boards(16.72, 17.40, 3.20, 3.90, .36, 'x', 3, 25, .95, .06); tint(.7, '56684a'); far() or [block(xx-.05, xx+.05, 3.38, 3.72, .36, .50, PAINT) for xx in (16.95, 17.22)]
    q0 = V((0, 3.31, 1.98)); a, b = 15.62, 16.58       # the flakes slide out of the box's north side down into the bath
    for s, (xx, o) in enumerate(((a, -1), (b, 1))): P_ = [V((xx, yy, z)) for yy, z in ((3.30, 1.70), (4.16, 1.24), (4.16, 1.38), (3.30, 2.12))]; faces(TIN, P_, [(0, 1, 2, 3), (3, 2, 1, 0)], False, [[1.05]*3]*4)
    for d, v, fl in ((0, .95, (0, 1, 2, 3)), (-.012, .7, (3, 2, 1, 0))): faces(TIN, [(a, 3.30, 1.94+d), (b, 3.30, 1.94+d), (b, 4.16, 1.22+d), (a, 4.16, 1.22+d)], [fl[::-1]], False, [[v]*3]*4)
    tint(.08); far() or block(a+.02, b-.02, 3.29, 3.306, 1.93, 2.12, BLACK)
    flakes(lod(80, 24, 0), lambda e: (lambda t: (e.uniform(a+.06, b-.06), 3.32+.8*t, 1.94-.72*(.02+.8*t)/.86+.015))(e.random()), 26, (.025, .055))
def flakes(n, place, seed, s=(.05, .11)):
    """Torn bits of plastic, flat."""
    if not n: return
    e = random.Random(seed); P_, F, K = [], [], []
    for _ in range(n):
        p = V(place(e)); a = e.uniform(0, 6.3); r = e.uniform(*s); k = len(P_); P_ += [p+polar(r*q, a+w, e.uniform(-.004, .012)) for q, w in ((1, 0), (.8, 1.5), (.9, 3.0), (.7, 4.5))]; F.append((k, k+1, k+2, k+3)); K += [lin(e.choice(PLASTIC), e.uniform(.6, .85))]*4
    faces(COAT, P_, F, False, K)
def flywheel():
    """The heavy wheel, its shaft and the belt wheel; about the shaft."""
    sheave(.68, .13, 6, FE, .95, .22); tint(.9); far() or rev(IRON, [(-.32, 0), (-.32, .05), (.28, .05), (.28, 0)], 12); tint(1.2)
    with placed(Matrix.Translation((0, 0, .21))): sheave(.30, .10, 0, FE, 1.3)
def platform():
    x0, x1, y0, y1, z = 14.06, 14.86, 2.30, 3.60, 2.25; e = random.Random(27); boards(x0, x1, y0, y1, z, 'y', 4, 28, 1.15); [upright(x, y, T, z-.17, .10, .7, e) for x in (x0+.06, x1-.06) for y in (y0+.10, y1-.08)]; [beam((x, y0, z-.11), (x, y1, z-.11), .08, .12, .75, e) for x in (x0+.06, x1-.06)]; rails_([(x1-.05, y1-.05, z), (x0+.05, y1-.05, z), (x0+.05, y0+.08, z)], .9); ladder_(14.46, 2.20, T, z+.95, 'S', ((z-.10, .12),)); far() or beam((x0+.06, y0+.10, .5), (x0+.06, y1-.08, 1.9), .06, None, .7, e)
BX0, BX1, BY0, BY1 = 15.35, 16.85, 4.08, 8.00
PAD = ((16.1, 5.60, 1.46), (16.1, 7.00, 1.46))
def bath():
    """The tin bath in which the plastic floats: two paddles push the flakes north, up a slope and into a wooden chute that shakes with the screen."""
    x0, x1, y0, y1, z0, z1 = BX0, BX1, BY0, BY1, .42, 1.20; e = random.Random(30); X, Y, Z = V((x1-x0, 0, 0)), V((0, y1-y0, 0)), V((0, 0, z1-z0)); t = .03
    for i, (o, a, n) in enumerate((((x0, y0, z0), X, (0, -1, 0)), ((x1, y0, z0), Y, (1, 0, 0)), ((x0, y0, z0), Y, (-1, 0, 0)))): painted(o, a, Z, TIN, 260+i, 1.1, n, .6); painted(V(o)-V(n)*t, a, Z, TIN, 264+i, .65, tuple(-V(n)), .6)
    painted((x0, y1, z0), X, (0, 0, .50), TIN, 268, .7, (0, 1, 0)); painted((x0, y0, z0), X, Y, TIN, 269, .5, (0, 0, -1)); yt, zt = 8.90, 1.72; S = V((0, yt-y1, zt-.92)); painted((x0, y1, .92), X, S, TIN, 270, .72, (0, -1, 1)); painted((x0, y1, .905), X, S, TIN, 271, .7, (0, 1, -1))
    for x, s in ((x0, -1), (x1, 1)):
        P_ = [V((x, y, z)) for y, z in ((y1, .92), (yt, zt), (yt, zt+.16), (y1, z1))]; faces(TIN, P_, [(0, 1, 2, 3), (3, 2, 1, 0)], False, [[1.05]*3]*4); m = rusty(1.15); bar(m, (x, y0, z1), (x, y1, z1), .055, .05); bar(m, (x, y1, z1), (x, yt, zt+.16), .055, .05); far() or [bar(m, (x+s*.02, y, z0), (x+s*.02, y, z1), .05, .05) for y in (y0+.03, 5.4, 6.7, 7.97)]
    bar(rusty(1.15), (x0, y0, z1), (x1, y0, z1), .055, .05); [plank(x0-.12, x1+.12, y-.09, y+.09, T, z0, 'x', .7, e) for y in (4.5, 6.2, 7.8)]
    z = 1.06; yw = y1+(z-.92)/(zt-.92)*(yt-y1); tint(1.); faces(BRINE, [(x0+t, y0+t, z), (x1-t, y0+t, z), (x1-t, yw, z), (x0+t, yw, z)], [(0, 1, 2, 3)], False, [[.62, .80, .86]]*4, [(.03, .33), (.03, .52), (.12, .52), (.12, .33)])
    dry = lambda e: (lambda y: (e.uniform(x0+.1, x1-.1), y, z+.012 if y < yw else .92+(y-y1)*(zt-.92)/(yt-y1)+.02))(y0+.1+(yt-y0-.15)*e.random()**.75); flakes(lod(260, 90, 0), dry, 31, (.035, .085))
    for i, y in enumerate((5.60, 7.00)):
        for x in (x0-.14, x1+.14): upright(x, y, T, 1.36, .11, .72, e); tint(1.1); far() or (box(iron(1.1), (x, y, 1.46), (.10, .20, .20)), box(rusty(), (x, y, 1.375), (.13, .28, .03)))
        far() or beam((x1+.14, y, .55), (x1+.02, y, .9), .05, None, .7, e)
    far() or [beam((x0-.05, y, z1+.055), (x1+.05, y, z1+.055), .09, .07, .85, e) for y in (4.62, 6.30, 7.86)]
    xb = x1+.29; strap_belt((5.60, 1.46), .20, (7.00, 1.46), .20, xb, .07, '2a2522'); m = V((xb+.10, 7.0, 1.46)); motor(tuple(m), (1, 0, 0), .15, .30, '6b7f55'); plank(xb+.08, xb+.48, 6.80, 7.20, T, 1.22, 'z', .75, e); plank(xb+.065, xb+.51, 6.77, 7.23, 1.22, 1.28, 'x', 1., e); tint(.6, '56684a'); far() or box(PAINT, (m.x+.17, 7.0, 1.30), (.22, .20, .07))
def paddle():
    """A shaft with four boards, drawn about the shaft, which points east."""
    tint(.95); rev(IRON, [(-.97, 0), (-.97, .04), (1.10, .04), (1.10, 0)], 10)
    for i in range(4):
        with placed(Matrix.Rotation(math.pi/2*i+.35, 4, 'Z')): plank(.30, .47, -.018, .018, -.62, .62, 'z', 1.25, random.Random(i)); far() or [bar(rusty(1.1), (0, .028, z), (.44, .028, z), .05, .02) for z in (-.42, .42)]
    with placed(Matrix.Translation((0, 0, 1.04))): sheave(.20, .09, 0, FE, 1.2)
CHZ = lambda x: 1.42+(x-13.82)*.055
def flake_chute():
    """The wooden chute from the bath's slope to the screen; it hangs on rods, is bolted to the screen and shakes with it."""
    x0, x1, y0, y1 = 13.82, 16.92, 8.95, 9.43; e = random.Random(33); f = CHZ
    def lay(xa, xb, ya, yb, a, b): wood_(1.75, e); con.board([V((x, y, f(x)+h)) for h in (a, b) for x, y in ((xa, ya), (xb, ya), (xb, yb), (xa, yb))], (1, 0, 0))
    lay(x0, x1, y0, y1, -.05, 0); lay(x0, x1, y1-.02, y1+.03, -.06, .24); lay(x0, BX0-.03, y0-.03, y0+.02, -.06, .24)
    far() or lay(x1-.04, x1, y0+.02, y1-.02, 0, .22); flakes(lod(90, 30, 0), lambda e: (lambda x: (x, e.uniform(y0+.08, y1-.08), f(x)+.02))(e.uniform(x0+.05, x1-.1)), 34)
    for x in (14.60, 17.02):
        [upright(x, y, T, 2.12, .10, .72, e) for y in (y0-.16, y1+.16)]; beam((x, y0-.26, 2.17), (x, y1+.26, 2.17), .10, .10, .85, e)
        if not far(): xx = min(x, x1-.05); [rod(rusty(1.1), (xx, y, f(xx)-.07), (x, y, 2.13), .028, .028) for y in (y0-.05, y1+.05)]; bar(rusty(1.1), (xx, y0-.08, f(xx)-.075), (xx, y1+.08, f(xx)-.075), .05, .03)
    far() or [bar(rusty(1.2), (SX1+.01, y, sieve(y)+.20), (x0+.22, y, f(x0+.22)-.07), .04, .03) for y in (y0+.08, y1-.08)]


# ------------------------------------------------------------------ the store for sacks, and the rainwater
def sack(p, a, b, turn, e, v=1.):
    """A full sack of coarse cloth: soft, thickest in the middle, its four corners drawn out, tied at one end."""
    k = lod(((0, .80, .46), (.040, .97, .74), (.095, 1.02, .92), (.150, .93, 1.), (.186, .66, 1.05), (.198, .34, 1.02)), ((0, .86, .46), (.08, 1., .9), (.190, .62, 1.04)), ((0, 1., .5), (.17, .9, 1.))); c = v*e.uniform(.80, 1.12); base = lin('b1a595', c*1.12); n = lod(12, 8, 4); P_, K, U = [], [], []; q0 = [e.uniform(.94, 1.05) for _ in range(n)]; u = e.random()
    for z, f, w in k:
        for i in range(n): t = math.tau*(i+.5)/n; x, y = math.cos(t), math.sin(t); x, y = math.copysign(abs(x)**.45, x), math.copysign(abs(y)**.45, y); g_ = f*q0[i]*(1.05 if abs(x*y) > .6 and .03 < z < .12 else 1.); P_.append(V((x*a*g_, y*b*g_, z-(.012*abs(x*y) if z > .12 else 0)))); K.append([o*w for o in base]); U.append((x*a*f*3+u, (y*b*f+z)*3+u))
    m = len(k)
    with here(*p, turn): faces(SALT, P_, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m-1) for i in range(n)]+[tuple((m-1)*n+i for i in range(n))], n > 4, K, U); near() and (tint(.9, '7d6a50'), box(COAT, (0, b*1.02, .10), (.10, .07, .05)))
SHED = (5.6, 12.1, 14.6, 17.6)
def shed():
    """A tin roof on timber posts over sacks on pallets; its back is closed with pale sheets."""
    x0, x1, y0, y1 = SHED; e = random.Random(35); za, zb = 3.82, 2.88; ya, yb = y0-.28, y1+.22; zr = lambda y: za+(zb-za)*(y-ya)/(yb-ya); X = (x0+.10, (x0+x1)/2, x1-.10)
    for x in X:
        [upright(x, y, T, zr(y)-.22, .14, .72, e) for y in (y0+.10, y1-.10)]; beam((x, ya+.06, zr(ya+.06)-.14), (x, yb-.06, zr(yb-.06)-.14), .10, .14, .8, e)
        if not far(): beam((x, y0+.10, 2.75), (x, y0+.72, zr(y0+.72)-.24), .08, None, .8, e); [beam((x, y0+.10, 2.72), (x+s*.62, y0+.10, zr(y0+.1)-.13), .08, None, .85, e) for s in (-1, 1) if x0 < x+s*.62 < x1]
    for y in (y0+.10, (y0+y1)/2, y1-.10): beam((x0-.05, y, zr(y)-.055), (x1+.05, y, zr(y)-.055), .09, .10, .8, e)
    H = (('8b99a6', '788a9c', 'b4ad9f', None, '8c9a86', '9a8470', None, '98a492', '8797a0'), (None, '7d8f9f', '93a2ad', 'bcb29d', None, '889885', '93a08d', None, 'a08873')); w = (x1-x0+.36)/9; mid = ya+(yb-ya)*.52
    for j, (a, b, up) in enumerate(((ya, mid+.10, .022), (mid, yb, 0))): [ribbed((x0-.18+w*i, a, zr(a)+.012+up+.010*(i % 2)), (0, b-a, zr(b)-zr(a)), (w+.05, 0, 0), TIN, 1.2 if H[j][i] else 1.08, 280+10*j+i, e.choice((.3, .5, 1.3)), H[j][i], None, .17, .020, True) for i in range(9)]
    for i in range(4): a = X[1]+.07+(X[2]-X[1]-.14)*i/4; ribbed((a, y1-.02, .30), (0, 0, zr(y1)-.45), ((X[2]-X[1]-.14)/4+.02, 0, 0), TIN, 1.12, 300+i, .5, ('d8d3c6', None, 'c9ccc9', 'd8d3c6', None, 'c4cbd0', 'd0c7b4')[i], (0, -1, 0)); ribbed((a, y1+.005, .30), (0, 0, zr(y1)-.45), ((X[2]-X[1]-.14)/4+.02, 0, 0), TIN, 1.0, 310+i, .7, None, (0, 1, 0))
    for i, (a, b) in enumerate(((x0+.35, x0+1.85), (x0+1.95, x0+3.0), (x0+3.38, x0+4.9), (x0+4.98, x0+6.2))): boards(a, b, y0+.42, y0+2.55, .33, 'y', 7, 40+i, 1., .035); [plank(a, b, y-.05, y+.05, T, .295, 'x', .75, e) for y in (y0+.50, y0+1.48, y0+2.46)]
    XS = (x0+.72, x0+1.46, x0+2.10, x0+2.70, x0+3.76, x0+4.50, x0+5.28, x0+5.90); N = ((5, 6), (5, 5), (4, 5), (4, 6), (3, 5), (4, 4), (4, 5), (2, 4))
    for x, (n0, n1) in zip(XS, N):
        for y, n in ((y0+.95, n0), (y0+1.98, n1)): [sack((x+e.uniform(-.03, .03), y+e.uniform(-.04, .04), .33+.183*k), .345 if x > x0+1.8 else .36, .47, e.uniform(-.05, .05)+(math.pi if k % 2 else 0), e, .76) for k in (range(n) if not far() else ())]; far() and (tint(.76, '968b7c'), block(x-.33, x+.33, y-.46, y+.46, .33, .33+.183*n, COAT))
RAIN = (16.3, 16.2)
def rainwater():
    """The rain barrel on its stand and the thin pipe that takes its water south to the bath."""
    c = RAIN; stand(c, .82, 2.95, .17, 50, 'SENW', .55); staves(c, 1.05, 2.95, 5.0, 4, 51, 26, .90); cap_of_boards(c, 1.13, 5.0, .42, 52, 1.10, 26)
    r = .07; x, z = 17.52, 2.10; y = 7.62; tint(1.25); lined(RUST, [(c[0]+1.02, c[1], 3.30), (x, c[1], 3.30), (x, c[1], z), (x, y, z), (16.50, y, z), (16.50, y, 1.16)], r, 12, .16); [cuff(p, d, r, 1.6, .035) for p, d in (((c[0]+1.08, c[1], 3.30), (1, 0, 0)), ((x, 15.7, z), (0, 1, 0)), ((x, 12.2, z), (0, 1, 0)), ((x, 8.0, z), (0, 1, 0)), ((16.50, y, 1.80), UP))]
    e = random.Random(53); [(upright(x, yy, T, z-r-.05, .10, .72, e), far() or box(rusty(1.1), (x, yy, z-r-.025), (.20, .12, .05))) for yy in (8.6, 11.72, 14.6)]


def main(grade=1):
    for m in (con, elec, gran, tank): m.plot(vars(m), 1, 18., 18.)
    plot(globals(), 1, 18., 18.); tank.measure(1); con.WOOD = tank.WOOD = TIMBER; con.wood = wood_; real = KIT.export
    def export(parts, marks, path, *a, **k): return real(parts, marks, path.with_name('granulator_salvage.glb'), *a, **k)      # one grade only, so the file carries no number
    KIT.export = export
    draws = [yard, cradle, drive, fire, fuel, feed_box, screw, damp_air, dust_bin, chimney, brine_in, brine_up, pan, flues, grain_house, shaker, lift, silo, plastics, shredder, platform, bath, flake_chute, shed, rainwater]
    marks = {'Port_slurry_in': (0, 3., LIQ), 'Port_powder_out': (18., 13., BELT), 'Port_heat_in': (18., 11., HEAT), 'Port_solids_in': (13., 0, BELT)}
    moving = [('GranulatorDrum', tuple(A), tuple(U_), drum), ('GranulatorPinion', tuple(PQ), tuple(U_), pinion), ('GranulatorFall', tuple(B), None, falling), ('GranulatorFlywheel', tuple(FLY), (1, 0, 0), flywheel), ('GranulatorPaddle1', PAD[0], (1, 0, 0), paddle), ('GranulatorPaddle2', PAD[1], (1, 0, 0), paddle)]
    finish('granulator_salvage', 1, draws, marks, TOP, moving, finishes_)
if __name__ == '__main__': (paint_all(), print('PAINTED')) if '--paint' in sys.argv else main()
