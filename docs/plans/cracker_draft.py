"""Free drafts at true scale: the Cracker in three grades on 20 x 26 m. Two drums take turns: one fills with hot oil, the other is drilled empty and drops its coke
into the pit. blender -b --factory-startup --python docs/plans/cracker_draft.py -- g1|g2|g3 OUTPUT.png"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
exec((HERE/"reformer_draft.py").read_text().split('\nif WHAT == "g1"')[0])          # the shapes and paints of the Reformer's drafts
AIM = (10., 12., 18.2); SCALE = 53
COKE = mat("coke", "1d1d1f", .85); INOX = mat("stainless", "c6cbcd", .24, .95); BRUSH = mat("brushed", "a9afb2", .38, .95); SMOOTH = mat("enamel", "a4573f", .5, .05); LILA = mat("purple enamel", "46305a", .28, .05); PANE = mat("pane", "1b2a30", .08, .3)
def drum_up(c, r, z0, z1, z2, m, n=64):
    """A coke drum: a cone below with its opening, a round head above."""
    revolve(c, [(z0, .75), (z1, r), (z2, r)]+[(z2+r*.55*math.sin(t*math.pi/16), max(.55, r*math.cos(t*math.pi/16))) for t in range(1, 9)]+[(z2+r*.55+.7, .55)], m, n); ring(c, .7, 1.15, z0-.1, STEEL, .3); ring(c, .5, .85, z2+r*.55+.6, STEEL, .25)
def lattice(c, z0, z1, w0, w1, n, m, t=.13):
    """A derrick: four legs drawing together, crossed on every side."""
    P = lambda k, i: V((c[0]+[-1, 1, 1, -1][k % 4]*(w0+(w1-w0)*i/n), c[1]+[-1, -1, 1, 1][k % 4]*(w0+(w1-w0)*i/n), z0+(z1-z0)*i/n))
    for k in range(4):
        tube([P(k, 0), P(k, n)], t, m)
        for i in range(n): tube([P(k, i), P(k+1, i+1)], t*.55, m); tube([P(k+1, i), P(k, i+1)], t*.55, m); tube([P(k, i+1), P(k+1, i+1)], t*.7, m)
def heap(x, y, r, h, seed=1): e = random.Random(seed); revolve((x, y), [(.3, r), (.3+h*.45, r*.62), (.3+h*.85, r*.22), (.3+h, 0)], COKE, 18, False); [(bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=e.uniform(.12, .34), location=(x+e.uniform(-r, r), y+e.uniform(-r, r)*.8, .42)), add(bpy.context.object, COKE)) for _ in range(26)]
def pit(x0, x1, y0, y1, h, m=CONC): box(x0, x1, y0, y1, .25, .30, COKE); [box(*q, .25, h, m) for q in ((x0-.35, x0, y0, y1), (x1, x1+.35, y0, y1), (x0-.35, x1+.35, y1, y1+.35))]
def loft(x0, x1, y0, y1, c, levels, m):
    vs = []
    for z, q in levels: a, b, e, f = x0+q, x1-q, y0+q, y1-q; k = max(.05, c-q*.35); vs += [(a+k, e, z), (b-k, e, z), (b, e+k, z), (b, f-k, z), (b-k, f, z), (a+k, f, z), (a, f-k, z), (a, e+k, z)]
    fs = [(8*r+t, 8*r+(t+1) % 8, 8*r+8+(t+1) % 8, 8*r+8+t) for r in range(len(levels)-1) for t in range(8)]+[tuple(range(7, -1, -1)), tuple(range(8*len(levels)-8, 8*len(levels)))]
    me = bpy.data.meshes.new("loft"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("loft", me); bpy.context.collection.objects.link(o); add(o, m); b = o.modifiers.new("edge", "BEVEL"); b.width = .06; b.segments = 2; return o
def column(c, r, h, m, bands_, trim, plates=3):
    revolve(c, [(.25, r+.35), (.8, r+.35), (1., r), (h-r*.6, r)]+[(h-r*.6+r*.6*math.sin(t*math.pi/16), r*math.cos(t*math.pi/16)) for t in range(1, 9)], m, 64); [revolve(c, [(z, r+.01), (z, r+.05), (z+1.2, r+.05), (z+1.2, r+.01)], trim, 64) for z in bands_]
    for i in range(plates): z = h*(.32+.27*i); ring(c, r, r+.85, z, GRATE); rail(c, r+.8, z+.1)
    tube([(c[0]+r+.35, c[1]-.3, .3), (c[0]+r+.35, c[1]-.3, h*.88)], .05, YEL); tube([(c[0]+r+.35, c[1]+.2, .3), (c[0]+r+.35, c[1]+.2, h*.88)], .05, YEL)

ground(20, 26); D = ((4.6, 17.), (10.6, 17.))
if WHAT == "g1":       # Two boiler shells stood on end in a frame of old girders, under derricks from an oil field. A hand-worked grab empties the pit.
    Z = 7.6
    legs(1.6, 13.6, 13.6, 20.4, Z, 3, 2, RUST, .28); box(1.6, 13.6, 13.6, 20.4, Z, Z+.45, RUST); [tube([(x, 13.9, .4), (x+5.6, 13.9, Z)], .12, RUST) for x in (2., 7.6)]; [tube([(13.3, 14., .4), (13.3, 20., Z)], .12, RUST)]
    for i, c in enumerate(D):
        m = (PATCH[0], WORN)[i]; drum_up(c, 2.2, 5.6, 8.2, 18., m); [ring(c, 2.18, 2.36, z, RUST, .22) for z in (9.4, 11.7, 14., 16.3)]; lattice(c, 20., 28.4, 1.9, .55, 4, (TIMBER, RUST)[i], .13); box(c[0]-.75, c[0]+.75, c[1]-.75, c[1]+.75, 28.3, 28.7, DARK)
        tube([(*c, 19.6 if i else 24.), (*c, 28.3)], .1, STEEL); tube([(*c, 24. if not i else 21.), (*c, 24.7 if not i else 21.7)], .32, DARK)
        e = random.Random(i); [box(c[0]+2.1*math.cos(a)-.45, c[0]+2.1*math.cos(a)+.45, c[1]-2.32, c[1]-2.1, z, z+1.1, e.choice(PATCH[3:5])) for a, z in ((1.75, 10.), (1.2, 12.4), (1.9, 14.6))]
    deck(1.4, 13.8, 13.6, 20.4, 19.6, "WESN", TIMBER); [tube([(x, y, Z), (x, y, 19.5)], .16, RUST) for x in (1.7, 7.6, 13.5) for y in (13.9, 20.1)]
    [tube([(14.3, 13.9+q, .25), (14.3, 13.9+q, 20.6)], .05, YEL) for q in (0, .5)]; [tube([(14.3, 13.9, z*.45), (14.3, 14.4, z*.45)], .03, YEL) for z in range(1, 45)]
    # The coke comes down a chute into the pit.
    tube([(10.6, 17., 5.5), (10.6, 16., 4.4), (9.8, 11.2, 2.4)], .8, RUST, .8); [tube([(4.6, 17., 5.5), (4.6, 16., 4.4), (5.2, 12.6, 3.1)], .8, RUST, .8)]; pit(1., 12.6, 3., 12.4, 2.6, PATCH[5]); heap(8.8, 9., 3., 2.6, 3); heap(3.8, 7.4, 2., 1.2, 4)
    box(12.9, 13.9, 6.4, 7.4, .25, 4.6, TIMBER); tube([(13.4, 6.9, 4.4), (6.4, 7.6, 9.4)], .16, TIMBER); tube([(13.4, 6.9, 4.4), (13.4, 6.9, 9.6)], .16, TIMBER); tube([(13.4, 6.9, 9.6), (6.4, 7.6, 9.4)], .05, DARK); tube([(6.5, 7.6, 9.3), (6.5, 7.6, 4.6)], .04, DARK); drum((5.9, 7.6, 4.2), (7.1, 7.6, 4.2), .6, DARK, ())
    # The oil heater, a small patched box, with its chimney; the column that sorts what leaves the drums.
    legs(14.6, 19.4, 15., 20.4, 2., 2, 2, RUST); box(14.6, 19.4, 15., 20.4, 2., 8.4, PATCH[1]); e = random.Random(8); [box(19.4, 19.48, 15.1+1.3*a, 16.3+1.3*a, 2.2+1.5*b, 3.6+1.5*b, e.choice(PATCH)) for a in range(4) for b in range(4)]; [box(14.7+1.55*a, 16.15+1.55*a, 14.92, 15., 2.2+1.5*b, 3.6+1.5*b, e.choice(PATCH)) for a in range(3) for b in range(4)]; bands(14.55, 19.45, 14.95, 20.45, (7.4,), .8, WORN); flames(14.5, 19.5, 15., 20.4, 2.9, 3)
    revolve((13., 23.8), [(.25, 1.2), (9., 1.05), (21., .85), (21., .7)], PATCH[2], 40); [ring((13., 23.8), .9, 1.25, z, RUST, .25) for z in (8.8, 15.)]; box(13., 16., 20.4, 23.6, 6., 7.6, PATCH[4]); [tube([(13., 23.8, 17.), q], .045, DARK) for q in ((.8, 25.4, .25), (19.4, 25.6, .25))]
    column((17.6, 23.4), 1.35, 20., PATCH[4], (5., 13.5), WORN, 2)
    tube([(*D[0], 19.2), (*D[0], 19.9), (4.6, 21.4, 19.9), (16., 21.4, 19.9), (17.6, 23., 18.4)], .28, RUST, .8); tube([(10.6, 17., 19.2), (10.6, 21.4, 19.9)], .28, RUST); tube([(14.6, 17.6, 7.4), (12., 17.6, 7.2)], .3, RUST)
    tube([(0, 1.2, 1.), (13.6, 1.2, 1.), (13.6, 1.2, 1.4), (15.6, 12., 1.4), (15.6, 15., 3.)], .26, DARK, .7); tube([(17.6, 22., 10.4), (17.6, 21.4, 10.4), (18.9, 21.4, 10.4), (18.9, 13.4, 10.4), (18.9, 13.4, 1.2), (18.9, 1., 1.2), (20., 1., 1.2)], .3, YEL, .8)
    shell((14.8, 5., 1.5), (14.8, 10.6, 1.5), .95, PATCH[3]); [pump(17., y) for y in (4., 8.)]; people((13.4, 2.6), (16.6, 11.6)); MARKS = dict(drums=(2.6, 15.2, 13.), derrick=(11.4, 16., 24.6), pit=(8.8, 7.6, 1.8), heater=(19.4, 17.8, 6.), column=(18.9, 23., 16.))
elif WHAT == "g2":     # New welded drums, taller, in a steel frame with a lift; steel derricks to 38 m; a travelling grab crane over a concrete pit.
    Z = 9.
    legs(1.2, 14., 13.2, 20.8, Z, 3, 2, DARK, .3); box(1.2, 14., 13.2, 20.8, Z, Z+.5, DARK); [tube([a, b], .13, DARK) for a, b in (((1.6, 13.5, .4), (7.4, 13.5, Z)), ((7.6, 13.5, Z), (13.6, 13.5, .4)), ((13.7, 13.6, .4), (13.7, 20.4, Z)))]
    for i, c in enumerate(D):
        drum_up(c, 2.6, 6.8, 9.8, 23., WHITE); [revolve(c, [(z, 2.62), (z, 2.66), (z+1.4, 2.66), (z+1.4, 2.62)], PURPLE, 64) for z in (11., 20.6)]; [ring(c, 2.6, 2.72, z, STEEL, .12) for z in (13.6, 16.2, 18.8)]
        lattice(c, 25.4, 37.6, 2., .6, 5, DARK, .15); box(c[0]-.9, c[0]+.9, c[1]-.9, c[1]+.9, 37.5, 38., YEL); tube([(*c, 25. if i else 31.), (*c, 37.5)], .12, STEEL); box(c[0]-.5, c[0]+.5, c[1]-.5, c[1]+.5, *((31., 32.2) if not i else (26.4, 27.6)), RED)
    for z in (17.4, 25.2): deck(.9, 14.4, 13., 21., z, "WESN")
    [tube([(x, y, Z), (x, y, 25.1)], .2, DARK) for x in (1.3, 7.6, 13.9) for y in (13.4, 20.6)]; frame(14.4, 16.4, 13., 14.8, 26.4, DARK, 5.2); box(14.7, 16.1, 13.3, 14.5, 12., 14.4, YEL)
    [tube([(x, 17., 6.6), (x, 16., 5.6), (u, 12.6, 3.6)], .95, DARK, .8) for x, u in ((4.6, 4.6), (10.6, 9.8))]; pit(1., 12.6, 2.6, 12.6, 3.4); heap(9.4, 9.4, 3., 3., 3); heap(3.9, 7.4, 2.6, 1.8, 4); box(.65, 12.95, 2.6, 2.95, .25, 1.2, CONC)
    for x in (1.0, 12.6): [box(x-.2, x+.2, y-.2, y+.2, .25, 9.6, DARK) for y in (2.4, 7.4, 12.4)]; box(x-.25, x+.25, 2., 12.8, 9.4, 9.9, DARK)
    box(.9, 12.7, 6.2, 6.7, 9.9, 10.8, YEL); box(.9, 12.7, 7.6, 8.1, 9.9, 10.8, YEL); box(5.4, 7.6, 6., 8.3, 10.8, 12., PURPLE); [tube([(6.5+q, 7.15, 10.8), (6.5+q, 7.15, 5.9)], .05, DARK) for q in (-.3, .3)]; drum((5.6, 7.15, 5.3), (7.4, 7.15, 5.3), .85, DARK, ())
    legs(14.9, 19.7, 15.4, 21., 2.4, 2, 2); box(14.9, 19.7, 15.4, 21., 2.4, 10.4, OX); ribs(14.9, 19.7, 15.4, 21., 2.4, 10.4, 3, 3, (2.4, 5., 7.7, 10.4)); bands(14.84, 19.76, 15.34, 21.06, (2.6, 9.4), .8, PURPLE); flames(14.8, 19.8, 15.4, 21., 3.7, 3); tubes((16.2, 18.4), 15.8, 20.6, 10.4, 1.5, 6)
    revolve((13., 23.9), [(.25, 1.5), (3., 1.2), (27., 1.), (27., .82)], WHITE, 48); revolve((13., 23.9), [(23.8, 1.07), (26.2, 1.05)], PURPLE, 48); box(13., 16., 21., 23.6, 7.4, 9.2, PALE); column((17.5, 23.5), 1.6, 28., WHITE, (6., 14., 24.), PURPLE, 3)
    [tube([(*c, 25.), (c[0], c[1], 24.8), (c[0], 21.6, 24.8), (13.4, 21.6, 24.8), (17.7, 22.4, 22.4)], .34, LAG, .8) for c in D]; tube([(14.9, 18., 9.), (12.4, 18., 8.6)], .34, LAG)
    tube([(0, 1.2, 1.), (13.7, 1.2, 1.), (13.7, 11.6, 1.), (16., 13., 1.), (16., 15.4, 3.6)], .28, DARK, .7); tube([(17.7, 22.1, 13.), (17.7, 21.6, 13.), (19.4, 21.6, 13.), (19.4, 12.8, 13.), (19.4, 12.8, 1.2), (19.4, 1., 1.2), (20., 1., 1.2)], .34, YEL, .8)
    shell((15.4, 3., 1.7), (15.4, 10.4, 1.7), 1.15, PURPLE); shell((15.4, 3.4, 4.4), (15.4, 10., 4.4), .95, PALE, 2.9); [pump(17.9, y, PURPLE if y > 5 else RED) for y in (3.4, 6., 8.6)]; people((14.4, 1.8), (18.2, 11.6)); MARKS = dict(drums=(2.1, 16., 15.), derrick=(11.4, 16., 32.4), pit=(9.4, 7.9, 2.), crane=(6.5, 6., 11.4), heater=(19.8, 18.4, 7.), column=(19.2, 23.2, 19.))
else:                  # Four drums, everything closed: a sharp-edged head house holds the drills, the coke falls straight into a covered hall.
    D = ((4.6, 11.4), (10.6, 11.4), (4.6, 17.6), (10.6, 17.6)); Z = 10.
    for x in (1.7, 7.6, 13.5):
        for y in (8.6, 14.5, 20.4): loft(x-.4, x+.4, y-.4, y+.4, .15, [(.25, 0), (28., 0)], BRUSH)
    for c in D:
        drum_up(c, 2.55, 8., 10.8, 25.6, INOX); [revolve(c, [(z, 2.57), (z, 2.62), (z+1.6, 2.62), (z+1.6, 2.57)], LILA, 64) for z in (12.4, 22.4)]
    deck(1., 14.2, 7.9, 21.1, 19., "WES", BRUSH)
    # Coke hall below: covered, with a long window on the heap, and a closed belt out at the east edge.
    loft(.9, 14.3, 2.4, 21.4, 1.3, [(.25, .4), (.9, 0), (6.6, 0), (8.4, 1.8)], SMOOTH); [loft(.84, 14.36, 2.34, 21.46, 1.3, [(z, 0), (z+h, 0)], m) for z, h, m in ((.9, .9, LILA), (5.6, 1., LILA), (6.55, .16, INOX))]
    box(3., 12.2, 2.33, 2.46, 2.2, 5.1, PANE); [box(x-.09, x+.09, 2.28, 2.4, 2.2, 5.1, INOX) for x in (3., 5.3, 7.6, 9.9, 12.2)]; [revolve((x, 2.9), [(2.2, 1.7), (3.4, .8), (4.2, 0)], COKE, 18, False) for x in (5., 9.4)]
    box(14.26, 14.4, 6., 18., 2.2, 5.1, PANE); [box(14.24, 14.46, y-.09, y+.09, 2.2, 5.1, INOX) for y in (6., 9., 12., 15., 18.)]; loft(14.2, 19.98, 3.2, 5.4, .3, [(.9, 0), (3., 0), (3.5, .5)], BRUSH); loft(16.6, 17., 3.14, 5.46, .1, [(.9, 0), (3.1, 0)], LILA)
    # Head house: sloping glass front, two drill masts that draw into it.
    loft(.9, 14.3, 7.8, 21.2, 1.6, [(27.2, 1.2), (28.4, 0), (33.6, 0), (36.4, 2.6)], SMOOTH); [loft(.84, 14.36, 7.74, 21.26, 1.6, [(z, 0), (z+h, 0)], m) for z, h, m in ((28.4, 1., LILA), (32.5, 1., LILA), (33.5, .18, INOX), (28.25, .16, INOX))]
    box(3.2, 12., 7.7, 7.86, 29.8, 32.1, PANE); [box(x-.09, x+.09, 7.64, 7.8, 29.8, 32.1, INOX) for x in (3.2, 5.4, 7.6, 9.8, 12.)]; box(14.24, 14.4, 10., 19., 29.8, 32.1, PANE); [box(14.2, 14.48, y-.09, y+.09, 29.8, 32.1, INOX) for y in (10., 13., 16., 19.)]
    [tube([(x, 7.72, 29.9), (x, 7.72, 32.)], .22, YEL) for x in (4.6, 10.6)]; [loft(x-.9, x+.9, y-.9, y+.9, .3, [(36.2, 0), (41., 0), (42., .5)], INOX) for x, y in ((4.6, 14.5), (10.6, 14.5))]; [loft(x-.94, x+.94, y-.94, y+.94, .3, [(39.4, 0), (40.4, 0)], LILA) for x, y in ((4.6, 14.5), (10.6, 14.5))]
    # Heater in the Reformer's shape, slim chimney, column 32 m.
    loft(14.7, 19.7, 8.4, 19.6, .9, [(.25, .6), (1.6, .6), (2.4, 0), (10., 0), (12.2, 1.7)], SMOOTH); [loft(14.64, 19.76, 8.34, 19.66, .9, [(z, 0), (z+h, 0)], m) for z, h, m in ((2.4, .9, LILA), (8.6, 1., LILA), (9.6, .4, INOX))]; loft(15.9, 18.5, 10.2, 17.8, .5, [(12., 0), (13.6, .5)], INOX); box(19.68, 19.8, 11., 17., 4.6, 5.6, PANE); [box(19.76, 19.83, y, y+.4, 4.8, 5.4, GLOW) for y in (11.4, 12.6, 13.8, 15., 16.2)]
    revolve((12.6, 23.8), [(.25, 1.4), (2., 1.1), (31., .95), (31., .8)], INOX, 64); revolve((12.6, 23.8), [(27., 1.04), (30., 1.02)], LILA, 64); tube([(16.8, 19.6, 8.), (16.8, 21.8, 8.), (13., 23.6, 8.)], .7, INOX, 1.); column((17.4, 23.4), 1.7, 34., INOX, (7., 17., 29.), LILA, 3)
    [tube([(x, 17.6, 27.), (x, 21.9, 27.), (15., 21.9, 27.), (17.6, 23., 26.)], .36, INOX, .8) for x in (4.6, 10.6)]; tube([(17.6, 21.9, 15.), (17.6, 20.4, 15.), (19.2, 20.4, 15.), (19.2, 7., 15.), (19.2, 7., 5.2), (19.2, 1., 5.2), (19.2, 1., 1.2), (20., 1., 1.2)], .36, YEL, .9)
    tube([(0, 1.2, 1.), (15.4, 1.2, 1.), (15.4, 1.2, 5.2), (15.4, 8.4, 5.2)], .3, INOX, .7); people((16.4, 2.2), (17.4, 6.8)); MARKS = dict(drums=(2., 11., 22.), house=(4., 7.8, 34.4), hall=(5., 2.4, 3.), belt=(18.8, 3.2, 2.4), heater=(19.7, 14., 7.2), column=(19.2, 23.2, 20.))
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = [o.matrix_world @ V(v) for o in bpy.data.objects if o.type in ("MESH", "CURVE") and max(o.dimensions) < 100 for v in [w.co for w in o.evaluated_get(dg).to_mesh().vertices]]
print("ON THE PLOT", [round(f(p[i] for p in P), 2) for i in range(3) for f in (min, max)]); PLAIN = "plain" in sys.argv; PLAIN or pickup(5, -4.4); Q = 1600 if PLAIN else 1300; shoot(OUT, AIM, SCALE, Q, Q, MARKS, samples=28, **VIEW)
