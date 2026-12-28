"""The pictures on the Press: worn plates, worn paint for everything else, and one slab for each grade. press_plant_builder.py uses them; they lie beside the models and are painted once.

A plate picture holds sixteen plates of 2.4 x 2.4 m, four kinds (rows) by four samples (columns). The outer 0.16 m of a sample keeps its size on every plate, the middle is stretched to fit, so wear and rust sit on the
real edges of the real plate. `press_salvage` has the old paints of grade 1 in their own colours; `press_plates` is colourless and takes the tint of the plate: much worn, worn, little worn, and dark steel rubbed bright at its edges.
"""
import math, random
from pathlib import Path
import numpy as np
SIDE, RIM = 2.4, .16                                          # metres of one sample; how much of it is edge
HUES = ('62707a', '797d6b', 'b09f83', '7a5a3c')               # the rows of press_salvage: blue, green, cream, rusty ochre
WORN, USED, NEAT, DARK = 0, 1, 2, 3                            # the rows of press_plates
LEVEL = (.88, .90, .93, .58)                                   # how light the clean paint of each row is; the tint makes up for it
salt = None                                                    # granulator_salvage_builder, for its noise


def fall(w, reach, bend=1.4):
    """What has run down from the spots `w`: fainter the further it gets. Nothing runs from the foot of a plate to its head."""
    out = np.zeros_like(w)
    for i in range(reach): q = np.zeros_like(w); q[i:] = w[:w.shape[0]-i]; out = np.maximum(out, q*(1-i/reach)**bend)
    return out
def over(n, share): return np.quantile(n, 1-min(.98, share))
def plate(n, seed, chips, dirt, runs, scratch):
    """The wear on one plate as shares from 0 to 1: bare spots, the rust round them, what ran down, dirt, scratches; and how light the paint is."""
    C = salt.cloud; e = np.random.default_rng(seed); y, x = (np.mgrid[0:n, 0:n]+.5)/n; wob = C(n, n, 7, 7, seed+1, 4)-.5; d = np.minimum(np.minimum(x, 1-x), np.minimum(y*1.15, (1-y)*.92)); rim = np.clip(1-(d+.10*wob)/.085, 0, 1); near_ = np.clip(1-(d+.16*wob)/.20, 0, 1)
    big = C(n, n, 5, 5, seed+2, 5)+.20*near_+.12*rim; mid = C(n, n, 22, 22, seed+3, 4)+.16*near_; q1, q2 = over(big, chips*.60), over(mid, chips*.40)
    bare = np.maximum(np.clip((big-q1)*55, 0, 1), np.clip((mid-q2)*48, 0, 1)); halo = np.maximum(np.clip((big-q1+.055)*13, 0, 1), np.clip((mid-q2+.055)*12, 0, 1))
    # Bolts sit 85 mm inside the edge: a little rust round many of them and a thin run below some.
    b = np.zeros((n, n)); at = .085/SIDE*n
    for k in range(4):
        for j in range(9):
            if e.random() > .10+runs*.42: continue
            u = at+(n-2*at)*(j+e.uniform(-.1, .1))/8; v = at if k % 2 == 0 else n-at; p, q = (u, v) if k < 2 else (v, u); r = e.uniform(3., 6.5)*n/384; b = np.maximum(b, e.uniform(.4, 1.)*np.clip(1.6-np.hypot(x*n-p, y*n-q)/r, 0, 1))
    comb = np.clip((C(n, n, 1, 74, seed+4, 1)-.42)*3.2, 0, 1); ran = fall(np.maximum(bare, .8*b), int(n*(.16+.30*runs)))*np.clip((C(n, n, 2, 110, seed+5, 1)-.28)*2.4, 0, 1)
    head = np.clip(1-y/(.18+.75*C(n, n, 1, 26, seed+6, 2)), 0, 1)*comb*runs; foot = np.clip(1-(1-y+.12*wob)/.20, 0, 1); cloud = np.clip((C(n, n, 4, 4, seed+7, 4)-.50)*3.4, 0, 1)
    soil = np.clip(dirt*(.75*foot+.62*cloud+.85*head+.45*near_), 0, 1); line = np.zeros((n, n))
    for _ in range(int(scratch)):
        p, q, a, l = e.random(), e.random(), e.normal(0, .5), e.uniform(.05, .24); t = (x-p)*math.cos(a)+(y-q)*math.sin(a); s = np.abs((y-q)*math.cos(a)-(x-p)*math.sin(a)); line = np.maximum(line, np.clip(1.3-s*n, 0, 1)*(np.abs(t) < l/2)*e.uniform(.3, .9))
    light = 1+.10*(C(n, n, 2, 2, seed+8, 3)-.5)+.07*(C(n, n, 90, 90, seed+9, 1)-.5)+.05*(C(n, n, 3, 46, seed+10, 1)-.5)
    return dict(bare=bare, halo=np.maximum(halo, b), ran=ran, soil=soil, line=line, light=light, rim=rim, fine=C(n, n, 60, 60, seed+11, 2))
def lay(w, base, k=1.):
    """Paint of the colour `base` with the wear `w` on it."""
    rgb, mix = salt.rgb, salt.mix; a = base*w['light'][..., None]; a = mix(a, a*rgb('6e5f50'), .62*w['soil']*k); a = mix(a, a*rgb('9c6a44'), .74*w['ran']*k); a = mix(a, a*rgb('a8744c'), .72*w['halo']*k); a = mix(a, np.minimum(1, a*1.18), .5*w['line'])
    rust = salt.ramp(w['fine'], [(.22, '3a2a22'), (.48, '53382a'), (.66, '694530'), (.84, '805a40')]); return mix(a, rust, w['bare']*min(1., k*1.1))
def height(w): return .55*(1-w['bare'])+.10*w['fine']+.06*w['light']-.05*w['line']
def sheet(F, stem, tiles):
    """Joins four rows of four samples (colour, height, roughness) to three pictures."""
    J = lambda i: np.concatenate([np.concatenate([t[i] for t in r], 1) for r in tiles], 0); half = lambda a: (a[::2, ::2]+a[1::2, ::2]+a[::2, 1::2]+a[1::2, 1::2])/4
    salt.KIT.write_png(F(stem+'_color'), J(0)); H = half(J(1)); gx, gy = np.clip((np.roll(H, -1, 1)-np.roll(H, 1, 1))*1.3, -1, 1), np.clip((np.roll(H, -1, 0)-np.roll(H, 1, 0))*1.3, -1, 1); q = np.stack([-gx, gy, np.ones_like(gx)], -1); salt.KIT.write_png(F(stem+'_normal'), q/np.linalg.norm(q, axis=-1, keepdims=True)*.5+.5)
    r = half(J(2)); salt.KIT.write_png(F(stem+'_rough'), np.stack([np.ones_like(r), r, np.zeros_like(r)], -1))
def paint_salvage(F, n=384):
    tiles = []
    for j, hue in enumerate(HUES):
        row = []
        for i in range(4): w = plate(n, 1000+100*j+13*i, (.17, .11, .22, .30)[i] if j < 3 else .5, .90, .78, 14); a = lay(w, salt.rgb(hue)*1.06); row.append((a, height(w), np.clip(.66+.24*w['bare']+.12*w['soil']-.1*w['line'], 0, 1)))
        tiles.append(row)
    sheet(F, 'salvage', tiles)
def paint_plates(F, n=384):
    tiles = []
    for j, (chips, dirt, runs, k) in enumerate(((.024, .80, .55, .95), (.011, .58, .46, .85), (.0020, .40, .34, .50))):
        row = []
        for i in range(4): w = plate(n, 3000+100*j+17*i, chips*(.7+.25*i), dirt, runs, (16, 10, 5)[j]); a = lay(w, np.full(3, LEVEL[j]), k); row.append((a, height(w), np.clip((.60, .56, .44)[j]+.26*w['bare']+.20*w['soil'], 0, 1)))
        tiles.append(row)
    row = []
    for i in range(4):                                         # dark steel: rubbed bright along the edges, rust in the corners
        w = plate(n, 3600+19*i, .05, .7, .6, 22); rub = np.clip((w['rim']+.55*w['fine']-.78)*3.2, 0, 1); a = np.full(3, LEVEL[3])*w['light'][..., None]; a = salt.mix(a, a*salt.rgb('8a7a6c'), .6*w['soil']); a = salt.mix(a, .93*salt.rgb('f4f1ea'), .55*rub+.35*w['line']); a = salt.mix(a, salt.rgb('9a6a48'), .50*w['ran']+.45*np.maximum(w['bare'], .5*w['halo'])); row.append((a, height(w), np.clip(.62-.2*rub+.2*w['soil'], 0, 1)))
    sheet(F, 'plates', [*tiles, row])
def paint_worn(F, name, seed, chips, dirt, light):
    """Paint for round and small parts, 1024 points for 4 m; it runs on at all four sides. Colourless: the part gives the tint."""
    n = 1024; C = salt.cloud; big, mid = C(n, n, 9, 9, seed, 5), C(n, n, 40, 40, seed+1, 4); q1, q2 = over(big, chips*.6), over(mid, chips*.4); bare = np.maximum(np.clip((big-q1)*60, 0, 1), np.clip((mid-q2)*50, 0, 1)); halo = np.maximum(np.clip((big-q1+.05)*14, 0, 1), np.clip((mid-q2+.05)*12, 0, 1)); run = np.zeros((n, n))
    for i in range(0, 200, 3): run = np.maximum(run, np.roll(bare, i, 0)*(1-i/200)**1.4)
    run *= np.clip((C(n, n, 3, 190, seed+2, 1)-.28)*2.4, 0, 1); comb = np.clip((C(n, n, 2, 120, seed+3, 2)-.50)*4, 0, 1)*C(n, n, 4, 9, seed+4, 2); cloud = np.clip((C(n, n, 6, 6, seed+5, 4)-.52)*3.6, 0, 1); fine = C(n, n, 130, 130, seed+6, 2)
    w = dict(bare=bare, halo=halo, ran=run, soil=np.clip(dirt*(.70*cloud+.42*comb), 0, 1), line=np.zeros((n, n)), light=1+.12*(C(n, n, 5, 5, seed+7, 3)-.5)+.08*(fine-.5), fine=fine); write = salt.KIT.write_png; write(F(name+'_color'), lay(w, np.full(3, light))); r = np.clip(.52+.26*bare+.22*w['soil'], 0, 1)[::2, ::2]; write(F(name+'_rough'), np.stack([np.ones_like(r), r, np.zeros_like(r)], -1))
# The slab of each grade: its concrete, how dirty it is, and ((x, y, reach), strength) of the oil under its machines.
YARDS = {1: ('8a8074', 1.15, (((12.4, 1.9, 1.7), 1.), ((5.3, .8, 3.2), .7), ((14.3, 5.2, 1.6), .9), ((11.6, 7.2, 1.5), .75), ((11.8, 3.2, 1.6), .7), ((15., 1.8, 1.), .7), ((1.4, 5.5, 2.6), .7), ((14.2, 3.5, 1.4), .65), ((2.6, .5, 1.6), .8))),
         2: ('918a7f', .85, (((5.3, .7, 2.8), .7), ((12., 1.2, 1.5), .9), ((14.6, 2.2, 1.6), .7), ((13.8, 5.2, 1.7), .8), ((11.4, 5.4, 1.3), .9), ((1.2, 5., 2.), .5), ((11.8, 8.4, 1.4), .6))),
         3: ('98928a', .62, (((5.3, .6, 2.6), .6), ((13.2, 1.4, 2.0), .9), ((14.2, 4.8, 1.7), .7), ((11.4, 5.7, 1.3), .8), ((1.2, 5., 2.), .4), ((12.0, 8.3, 1.3), .5))),
         4: ('9a958e', .42, (((5.3, .6, 2.4), .5), ((13.2, .8, 1.9), .7), ((14.2, 3.4, 1.7), .7), ((1.2, 5., 1.8), .4), ((12.0, 8.3, 1.3), .5)))}
FEET = ((1.6, 2.4, 1.6), (9., 2.4, 1.6), (1.6, 8.2, 2.), (9., 8.2, 2.))      # the four columns: x, y, half their depth
def paint_yard(F, grade):
    """The slab of 16 x 10 m: concrete cast in bays, patches and pits, oil below the machines, wheel marks along the front, rust that ran out from under the columns."""
    hue, much, oils = YARDS[grade]; w, h = 1536, 960; y, x = np.mgrid[0:h, 0:w]; x, y = (x+.5)/w*16, 10-(y+.5)/h*10; e = np.random.default_rng(57+grade); s = 60*grade; N = lambda ky, kx, k, m=3: salt.cloud(h, w, ky, kx, s+k, m); spot = lambda px, py, r: np.exp(-((x-px)**2+(y-py)**2)/r**2); mk = min(1, much)
    bay = e.uniform(.88, 1.08, (5, 6))[np.clip((y/2.5).astype(int), 0, 4), np.clip((x/3.2).astype(int), 0, 5)]; fine = N(110, 170, 2, 1); a = salt.rgb(hue)*(1.02+.34*(.6*N(6, 10, 3, 4)+.4*fine-.5))[..., None]*bay[..., None]; a = salt.mix(a, a*salt.rgb('b5ab9d')*1.25, .5*np.clip((N(9, 14, 13, 4)-.55)*7, 0, 1))
    pits = np.clip((N(60, 96, 4, 2)-.62)*8, 0, 1); a = salt.mix(a, a*.62, .55*pits*mk); wob = (N(20, 30, 5, 2)-.5)*.03; dj = np.minimum(np.abs(((x+1.6) % 3.2)-1.6), np.abs(((y+1.25) % 2.5)-1.25))+wob; a = salt.mix(a, a*.72, .5*np.clip(1-dj/.16, 0, 1)*mk); a = salt.mix(a, salt.rgb('3a3631'), .85*np.clip(1.3-dj/.024, 0, 1))
    if grade < 3: crack = np.clip(1-np.abs(N(5, 8, 6, 3)-.5)*200, 0, 1)*np.clip((N(3, 5, 7, 1)-.48)*7, 0, 1); a = salt.mix(a, salt.rgb('413c36'), .8*crack)
    oil = np.clip(sum(k*spot(*p) for p, k in oils), 0, 1.25); k = .62*N(12, 19, 8, 4)+.38*N(70, 112, 9, 2); grime = np.clip((k-(.76-.30*oil*min(1, .55+much*.5)))*7, 0, 1); a = salt.mix(a, a*salt.rgb('54493f'), .86*grime*min(1, .45+.6*much)); a = salt.mix(a, a*salt.rgb('b5865e'), .55*mk*np.clip((N(8, 12, 10, 4)-.52)*5, 0, 1))
    track = np.exp(-((y-.45+.10*np.sin(x*.7))/.10)**2)+np.exp(-((y-1.0+.10*np.sin(x*.7))/.08)**2); a = salt.mix(a, a*.70, .5*mk*track*np.clip((N(4, 60, 11, 2)-.35)*2.6, 0, 1)); foot = sum(np.clip(1.15-np.maximum(np.abs(x-p)/1.45, np.abs(y-q)/r), 0, 1)*5 for p, q, r in FEET)
    a = salt.mix(a, a*salt.rgb('8b6a50'), .55*mk*np.clip(foot, 0, 1)*np.clip((N(16, 26, 12, 3)-.40)*4, 0, 1)); salt.KIT.write_png(F(f'yard_g{grade}_color'), a)
def paint_all(folder, grade):
    """Paints what is missing."""
    F = lambda n: Path(folder)/f'press_{n}.png'; Path(folder).mkdir(parents=True, exist_ok=True); n = ('old', 'g2', 'g3', 'g4')[grade-1]
    if grade == 1: F('salvage_color').exists() or paint_salvage(F)
    else: F('plates_color').exists() or paint_plates(F)
    F(f'worn_{n}_color').exists() or paint_worn(F, f'worn_{n}', 5000+40*grade, (.045, .012, .005, .0006)[grade-1], (1., .72, .52, .28)[grade-1], (.90, .88, .90, .93)[grade-1]); F(f'yard_g{grade}_color').exists() or paint_yard(F, grade)


# ------------------------------------------------------------------ a plate of the picture on a flat wall
def slices(L):
    """Where a wall of `L` metres is cut and where that lies in a sample: its two edges keep their size."""
    r = min(RIM, .28*L); s = r/SIDE; return [0, r/L, 1-r/L, 1], [0, s, 1-s, 1]
def across(L):
    """The same for the width, where a wall over 4 m shows the middle more than once, every other time as in a mirror."""
    if L < 4.: return slices(L)
    r = RIM; n = max(2, round((L-2*r)/2.6)); s = r/SIDE; S = [0]+[(r+(L-2*r)*i/n)/L for i in range(n+1)]+[1]; U = [0]+[s if i % 2 == 0 else 1-s for i in range(n+1)]; return S, U+[0 if n % 2 == 0 else 1]
def mapped(la, lb, row, seed, whole=False):
    """Shares of width and height, and the picture's coordinates for them, for one sample of the row `row`."""
    e = random.Random(seed*31+7); col, flip, q = e.randrange(4), e.random() < .5, lambda u: .004+.992*u; (S, U), (T_, W) = (([0, 1], [0, 1]), ([0, 1], [0, 1])) if whole else (across(la), slices(lb))
    return S, T_, [(col+q(1-u if flip else u))/4 for u in U], [1-(row+1-q(w))/4 for w in W]
