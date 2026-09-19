"""Fresh machine-tool ladder builder for the Dream comparison trial.

Geometry is authored in Godot metres (X east, Y up, Z south). The authoritative
candidate contract, material tokens, port fittings, LOD/export checks and source
recording come from candidate_kit.py. This file contains no legacy machine-tool
builder geometry.
"""
from pathlib import Path
import math
import sys

project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(),
             'candidate_kit', 'exec'))

MACHINE = paint('MachinePaint')
LEATHER = paint('Leather')
WATER = paint('Water')
CASING = paint('CasingGrey')
AIR = paint('AirBand')


def box(b, name, p, size, material=iron, bevel=.018):
    return b.box(name, p, size, material, bevel=bevel)


def open_tray(b, name, center, size, material=iron, wall=.045):
    """Grounded open-top rectangular tray with a real interior."""
    x, y, z = center
    sx, sy, sz = size
    box(b, name + '_bed', (x, y - sy / 2 + wall / 2, z),
        (sx, wall, sz), material, .008)
    box(b, name + '_north', (x, y, z - sz / 2 + wall / 2),
        (sx, sy, wall), material, .008)
    box(b, name + '_south', (x, y, z + sz / 2 - wall / 2),
        (sx, sy, wall), material, .008)
    box(b, name + '_west', (x - sx / 2 + wall / 2, y, z),
        (wall, sy, sz), material, .008)
    box(b, name + '_east', (x + sx / 2 - wall / 2, y, z),
        (wall, sy, sz), material, .008)


def frustum(b, name, center, lower, upper, height, material=iron, open_top=True):
    """Four-sided hopper/frustum; dimensions are X/Z pairs."""
    x, y, z = center
    lx, lz = lower
    ux, uz = upper
    y0, y1 = y - height / 2, y + height / 2
    points = [
        (x-lx/2, y0, z-lz/2), (x+lx/2, y0, z-lz/2),
        (x+lx/2, y0, z+lz/2), (x-lx/2, y0, z+lz/2),
        (x-ux/2, y1, z-uz/2), (x+ux/2, y1, z-uz/2),
        (x+ux/2, y1, z+uz/2), (x-ux/2, y1, z+uz/2),
    ]
    faces = [(0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7), (3,2,1,0)]
    if not open_top:
        faces.append((4,5,6,7))
    return surface(b, name, points, faces, material)


def arc_shell(b, name, center, axis, inner, outer, width, start, end,
              material=blue):
    """Rectangular-section cylindrical segment used for honest curved guards."""
    count = lod_pick(b, 14, 9, 5)
    c = Vector(center)
    along = AXES[axis]
    u, v = circle_frame(axis)
    points = []
    for side in (-width/2, width/2):
        for radius in (inner, outer):
            for i in range(count + 1):
                angle = start + (end - start) * i / count
                points.append(tuple(c + along*side +
                                    (u*math.cos(angle)+v*math.sin(angle))*radius))
    n = count + 1
    faces = []
    for i in range(count):
        j = i + 1
        faces += [
            (i, j, n+j, n+i),
            (2*n+i, 3*n+i, 3*n+j, 2*n+j),
            (i, 2*n+i, 2*n+j, j),
            (n+i, n+j, 3*n+j, 3*n+i),
        ]
    faces += [(0,n,3*n,2*n), (count,2*n+count,3*n+count,n+count)]
    return surface(b, name, points, faces, material)


def roller_table(b, name, x0, x1, z=0.0, width=.78):
    """Gravity roller bed with trestles; the kit supplies the edge fitting."""
    lo, hi = sorted((x0, x1))
    box(b, name + '_rail_n', ((lo+hi)/2, .76, z-width/2),
        (hi-lo, .14, .10), iron, .01)
    box(b, name + '_rail_s', ((lo+hi)/2, .76, z+width/2),
        (hi-lo, .14, .10), iron, .01)
    count = {'near': 13, 'medium': 8, 'far': 4}[b.lod]
    for i in range(count):
        x = lo + (i+.5)*(hi-lo)/count
        b.cyl(name + '_roller', (x, .81, z), .052, width-.09, iron,
              axis='z', n=lod_pick(b, 12, 8, 6))
    legs = [lo+.18, hi-.18] if hi-lo > 1.1 else [(lo+hi)/2]
    for x in legs:
        for zz in (-width*.38, width*.38):
            column(b, name + '_trestle', x, z+zz, .15, .70, .085, iron)


def cast_machine_foot(b, name, x, z, top=.70, width=.46, depth=.54):
    """Tapered cast leg: broad at floor, narrow below a machine bed."""
    frustum(b, name, (x, (.30+top)/2, z),
            (width, depth), (width*.70, depth*.72), top-.30, iron, False)
    box(b, name + '_sole', (x, .32, z), (width+.16, .10, depth+.16), iron, .018)


def pulley(b, name, center, axis, radius, width, material=iron):
    annulus(b, name + '_rim', center, axis, radius*.78, radius, width, material)
    b.cyl(name + '_hub', center, radius*.22, width*1.12, material,
          axis=axis, n=lod_pick(b, 16, 10, 8))
    for p in circle_points(center, axis, radius*.67, 6):
        b.beam(name + '_spoke', center, p, max(.035, radius*.075), material)


# Direct G1 reference study. Authored by the primary assistant, without worker agents.
# Coordinates: X east, Y up, Z south. Other grades below remain the frozen Sol versions.

def d_profile(b, name, x0, x1, yz, material):
    n=len(yz);pts=[(x,y,z) for x in (x0,x1) for y,z in yz]
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return surface(b,name,pts,faces,material)


def d_turn(b,name,center,axis,profile,material):
    # Revolved profile gives cast collars and stepped pedestals genuine silhouette.
    c=Vector(center);u,v=circle_frame(axis);a0=AXES[axis];n=lod_pick(b,20,12,8)
    pts=[tuple(c+a0*t+(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))*r)
         for t,r in profile for i in range(n)]
    faces=[tuple(range(n-1,-1,-1)),tuple((len(profile)-1)*n+i for i in range(n))]
    for j in range(len(profile)-1):
        for i in range(n):faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    return surface(b,name,pts,faces,material)


def d_fasteners(b,name,points,axis='y',radius=.020):
    if b.lod!='near':return
    for p in points:b.cyl(name,p,radius,.025,iron,axis=axis,n=6)


def d_gear(b,name,p,r,axis='x'):
    # Single toothed annular mesh, with no overlapping tooth cubes.
    c=Vector(p);u,v=circle_frame(axis);aa=AXES[axis]
    teeth=lod_pick(b,14,8,5);n=teeth*4 if b.lod=='near' else teeth*2
    pts=[]
    for depth in (-.032,.032):
        for outer in (False,True):
            for i in range(n):
                rr=(r if (i%4 in (1,2) if b.lod=='near' else i%2) else r*.87) if outer else r*.25
                pts.append(tuple(c+aa*depth+(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))*rr))
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces += [(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),
                  (i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)]
    surface(b,name,pts,faces,iron)
    shaft(b,name+'_pin',tuple(c-aa*.07),tuple(c+aa*.07),r*.20,iron)


def d_roller(b,name,x0,x1):
    for z in (-.4,.4):
        box(b,name+'_angle_rail',((x0+x1)/2,.73,z),(x1-x0,.12,.065),iron,.008)
        for x in (x0+.17,x1-.17):
            box(b,name+'_foot',(x,.325,z),(.20,.05,.17),iron,.009)
            box(b,name+'_leg',(x,.52,z),(.065,.34,.065),iron,.008)
    count=lod_pick(b,14,9,5)
    for i in range(count):
        x=x0+(i+.5)*(x1-x0)/count
        b.cyl(name+'_roller',(x,.775,0),.05,.73,iron,axis='z',n=lod_pick(b,12,8,6))
        if b.lod=='near':
            for z in (-.44,.44):b.cyl(name+'_axle',(x,.775,z),.022,.04,iron,axis='z',n=6)
    box(b,name+'_low_brace',((x0+x1)/2,.43,-.4),(x1-x0-.32,.045,.045),iron,.004)


def d_lathe(b):
    z=.35
    # Two small brick plinths, flared cast feet, and genuinely open bed ways.
    for x in (-1.85,.94):
        box(b,'Hero_Plinth',(x,.375,z),(1.02,.15,.92),brick,.012)
        d_profile(b,'Hero_Flared_foot',x-.30,x+.30,
                  [(.45,-.04),(.45,.74),(.54,.70),(.72,.58),(.75,.58),(.75,.12),(.54,.00)],MACHINE)
        box(b,'Hero_Pedestal_sole',(x,.475,z),(.70,.05,.85),iron,.010)
        d_fasteners(b,'Hero_Foot_bolt',[(x+dx,.51,z+dz) for dx in (-.25,.25) for dz in (-.33,.33)])
    for zz in (.115,.585):
        box(b,'Hero_Bed_web',(-.45,.72,zz),(3.40,.16,.08),MACHINE,.012)
        box(b,'Hero_Bed_way',(-.035,.8275,zz),(2.57,.045,.09),iron,.004)
        box(b,'Hero_Headstock_way',(-1.92,.8275,zz),(.46,.045,.09),iron,.004)
    for x in (-1.9,-1.15,-.30,.55,1.18):
        box(b,'Hero_Bed_crossrib',(x,.685,z),(.08,.15,.43),MACHINE,.012)
    # An open bore through the cast headstock; the spindle does not run through solid metal.
    box(b,'Hero_Headstock_foot',(-1.90,.905,z),(.66,.11,.62),MACHINE,.025)
    annulus(b,'Hero_Headstock_casting',(-1.90,1.125,z),'x',.095,.255,.57,MACHINE,n=lod_pick(b,28,18,10))
    for x in (-2.215,-1.585):
        annulus(b,'Hero_Spindle_bearing',(x,1.125,z),'x',.074,.16,.09,iron,n=lod_pick(b,24,14,8))
        b.cyl('Accent_01_Spindle_oiler',(x,1.40,z),.045,.12,brass,n=lod_pick(b,12,8,6))
        b.cyl('Accent_01_Oiler_cap',(x,1.466,z),.055,.025,brass,n=8)
    box(b,'Accent_01_Index_plate',(-1.88,1.13,.61),(.18,.10,.012),brass,.004)
    d_fasteners(b,'Hero_Headstock_cap_bolt',[(x,1.35,zz) for x in (-2.08,-1.73) for zz in (.21,.49)])
    def spindle():
        shaft(b,'Hero_Spindle_shaft',(-2.94,1.125,z),(-1.28,1.125,z),.062,iron)
        b.cyl('Hero_Aux_drive_pulley',(-2.90,1.125,z),.12,.06,iron,axis='x',n=lod_pick(b,16,10,6))
        for i,r in enumerate((.27,.23,.19,.15)):
            x=-2.61+i*.09
            b.cyl('Hero_Cone_step',(x,1.125,z),r,.08,iron,axis='x',n=lod_pick(b,28,16,8))
            if b.lod!='far':annulus(b,'Hero_Cone_lip',(x-.036,1.125,z),'x',r-.02,r+.010,.012,iron,n=lod_pick(b,24,12,8))
        b.cyl('Hero_Faceplate',(-1.465,1.125,z),.19,.07,iron,axis='x',n=lod_pick(b,32,18,10))
        annulus(b,'Hero_Chuck',(-1.385,1.125,z),'x',.069,.17,.09,iron,n=lod_pick(b,28,16,8))
        for i in range(3):
            t=i*math.tau/3
            box(b,'Hero_Chuck_jaw',(-1.325,1.125+.11*math.cos(t),z+.11*math.sin(t)),(.07,.06,.06),iron,.006)
        shaft(b,'Hero_Workpiece',(-1.31,1.125,z),(.63,1.125,z),.063,iron)
        b.cyl('Hero_Work_shoulder',(-1.13,1.125,z),.089,.16,iron,axis='x',n=lod_pick(b,20,12,8))
    moving(b,'LatheSpindle',(-1.90,1.125,z),spindle)
    # Lead screw and change wheels occupy the outside west/front face.
    shaft(b,'Hero_Leadscrew',(-2.20,.635,.74),(1.20,.635,.74),.026,iron)
    shaft(b,'Hero_Feed_rod',(-2.10,.705,.75),(1.20,.705,.75),.018,iron)
    for x in (-2.11,1.16):
        annulus(b,'Hero_Leadscrew_bearing',(x,.635,.74),'x',.029,.070,.08,MACHINE,n=12)
        box(b,'Hero_Lead_bearing_bracket',(x,.69,.68),(.10,.08,.14),MACHINE,.008)
    if b.lod=='near':
        pts=[]
        for i in range(97):
            t=i/96;theta=t*math.tau*25
            pts.append((-1.98+3.05*t,.635+.031*math.sin(theta),.74+.031*math.cos(theta)))
        lean_tube(b,'Hero_Leadscrew_thread',pts,.007,4,iron)
    for y,zz,r in ((.69,.35,.16),(.69,.64,.15),(.93,.73,.12)):
        d_gear(b,'Hero_Change_gear',(-2.30,y,zz),r)
    box(b,'Hero_Change_gear_bracket',(-2.255,.77,.58),(.04,.36,.44),MACHINE,.015)
    # East tailstock with bored barrel and handwheel, never inside the saddle envelope.
    box(b,'Hero_Tailstock_sole',(.96,.895,z),(.53,.09,.51),MACHINE,.018)
    d_profile(b,'Hero_Tailstock_pedestal',.80,1.10,
              [(.94,.11),(.94,.59),(1.14,.47),(1.18,.44),(1.18,.26),(1.14,.23)],MACHINE)
    annulus(b,'Hero_Tailstock_barrel_housing',(.97,1.125,z),'x',.049,.13,.39,MACHINE,n=lod_pick(b,24,14,8))
    shaft(b,'Hero_Tailstock_barrel',(.65,1.125,z),(1.26,1.125,z),.045,iron)
    d_turn(b,'Hero_Live_center',(.635,1.125,z),'x',[(-.07,.001),(.01,.045)],iron)
    handwheel(b,'Hero_Tailstock_wheel',(1.30,1.125,z),'x',.12,iron)
    # Saddle travels from x=-1.00 to+0.20; its complete envelope stays in the open interval.
    def saddle():
        box(b,'Hero_Saddle',(-.40,.899,z),(.51,.09,.59),MACHINE,.018)
        box(b,'Hero_Cross_slide',(-.40,.974,.57),(.36,.06,.50),iron,.008)
        box(b,'Hero_Compound',(-.40,1.025,.68),(.24,.045,.25),MACHINE,.008)
        box(b,'Hero_Toolpost',(-.40,1.102,.66),(.13,.11,.13),iron,.006)
        box(b,'Hero_Cutter',(-.40,1.126,.507),(.045,.035,.24),iron,.003)
        box(b,'Hero_Apron',(-.40,.80,.89),(.50,.22,.105),MACHINE,.026)
        handwheel(b,'Hero_Saddle_feed_wheel',(-.40,.83,1.00),'z',.13,iron)
        handwheel(b,'Hero_Crossfeed_wheel',(-.16,1.00,.94),'z',.075,iron)
        pipe(b,'Hero_Saddle_swan',[(-.63,.97,.94),(-.63,1.33,.89),(-.47,1.36,.57),(-.41,1.22,.47)],.016,iron,sides=lod_pick(b,8,6,4))
        b.cyl('Accent_01_Saddle_cock',(-.63,1.26,.90),.028,.075,brass,axis='x',n=8)
    moving(b,'LatheSaddle',(-.40,.89,.35),saddle)


def d_drill(b):
    x=1.62;z=-.55
    box(b,'Drill_brick_plinth',(x,.50,z),(.89,.40,.85),brick,.012)
    box(b,'Drill_baseplate',(x,.735,z),(.64,.07,.65),iron,.020)
    drill_column=d_turn(b,'Drill_column',(x,0,z),'y',[(.77,.21),(.84,.21),(.91,.13),(2.38,.11),(2.43,.15),(2.57,.15)],MACHINE)
    bore(b,drill_column,(x,2.55,z),.062,.60,'x')
    for y in (.87,1.18,2.36):b.cyl('Drill_cast_collar',(x,y,z),.145,.07,iron,n=lod_pick(b,24,14,8))
    # Table and support are behind/below the cutting zone, not a solid pillar through the bit.
    b.beam('Drill_table_arm',(x,1.10,z),(x,1.10,.11),.12,MACHINE)
    b.cyl('Drill_table',(x,1.18,.11),.30,.075,iron,n=lod_pick(b,28,16,10))
    if b.lod!='far':
        for dx in (-.15,0,.15):box(b,'Drill_table_Tslot',(x+dx,1.220,.11),(.022,.005,.38),dark,.001)
    box(b,'Drill_vice_base',(x,1.252,.11),(.34,.06,.26),MACHINE,.012)
    for dx in (-.135,.135):box(b,'Drill_vice_jaw',(x+dx,1.345,.11),(.075,.125,.24),iron,.008)
    box(b,'Drill_workpiece',(x,1.465,.11),(.17,.15,.20),iron,.006)
    for zz in (.035,.185):box(b,'Drill_vice_parallel',(x,1.335,zz),(.18,.11,.05),iron,0)
    shaft(b,'Drill_vice_screw',(x-.27,1.31,.11),(x+.27,1.31,.11),.022,iron)
    # Quill head has an actual axial hole, with a forward cantilever clear of the support column.
    head=box(b,'Drill_head_bridge',(x,2.45,-.22),(.30,.22,.70),MACHINE,.035)
    bore(b,head,(x,2.45,.11),.052,.60,'y')
    annulus(b,'Drill_quill_housing',(x,2.27,.11),'y',.05,.145,.46,MACHINE,n=lod_pick(b,28,16,8))
    b.cyl('Drill_feed_hub',(x+.19,2.28,.11),.10,.14,iron,axis='x',n=lod_pick(b,20,12,8))
    for angle in (.20,2.30,4.40):
        end=(x+.28,2.28+.26*math.cos(angle),.11+.26*math.sin(angle))
        shaft(b,'Drill_feed_spoke',(x+.28,2.28,.11),end,.018,iron)
        b.cyl('Drill_feed_grip',end,.035,.07,iron,axis='x',n=lod_pick(b,10,8,6))
    def spindle():
        shaft(b,'Drill_quill',(x,1.96,.11),(x,2.48,.11),.033,iron)
        d_turn(b,'Drill_chuck',(x,1.92,.11),'y',[(-.08,.032),(-.04,.066),(.06,.066),(.09,.045)],iron)
        shaft(b,'Drill_bit',(x,1.60,.11),(x,1.84,.11),.017,iron)
    moving(b,'DrillSpindle',(x,2.25,.11),spindle)
    # Separate countershaft/bevel head drives the vertical spindle, parked source geometry.
    shaft(b,'Drill_drive_countershaft',(x-.22,2.55,z),(x+.22,2.55,z),.055,iron)
    b.cyl('Drill_drive_pulley',(x,2.55,z),.16,.15,iron,axis='x',n=lod_pick(b,24,14,8))
    # Cover the lower return arc; the two rising belt spans need open exits above.
    arc_shell(b,'Drill_drive_hood',(x,2.55,z),'x',.21,.235,.25,.65*math.pi,1.45*math.pi,blue)
    box(b,'Drill_bevel_body',(x,2.52,-.21),(.22,.20,.55),MACHINE,.025)
    # The marking-off table uses a real planar surface and a bored angle plate.
    tx,tz=3.24,-1.32
    box(b,'Marking_table_top',(tx,.92,tz),(1.60,.12,.93),iron,.015)
    for xx in (tx-.66,tx+.66):
        for zz in (tz-.34,tz+.34):
            box(b,'Marking_table_foot',(xx,.33,zz),(.16,.06,.16),iron,.007)
            box(b,'Marking_table_leg',(xx,.595,zz),(.07,.47,.07),iron,.007)
    box(b,'Marking_table_brace',(tx,.48,tz+.34),(1.38,.05,.05),iron,.005)
    angle=box(b,'Marking_angle_plate',(tx+.30,1.19,tz),(.075,.42,.34),iron,.010)
    box(b,'Marking_angle_foot',(tx+.44,1.00,tz),(.36,.055,.34),iron,.006)
    if b.lod!='far':
        for yy in (1.09,1.26):bore(b,angle,(tx+.30,yy,tz),.038,.20,'x')
        for xx in (tx-.55,tx-.22):
            d_profile(b,'Marking_V_block',xx-.10,xx+.10,[(.985,tz-.13),(1.10,tz-.13),(1.045,tz),(1.10,tz+.13),(.985,tz+.13)],iron)
        b.cyl('Marking_scriber_foot',(tx-.50,1.02,tz+.30),.075,.08,iron,n=12)
        shaft(b,'Marking_scriber',(tx-.50,1.04,tz+.30),(tx-.50,1.34,tz+.30),.014,iron)


def d_overhead(b):
    sz=-.80;sy=3.30
    for x in (-3.40,2.60):
        box(b,'Shaft_post_sole',(x,.34,sz),(.48,.08,.48),iron,.015)
        d_turn(b,'Shaft_cast_post',(x,0,sz),'y',[(.38,.21),(.49,.21),(.58,.125),(3.04,.10),(3.10,.15),(3.24,.15)],iron)
        for y in (.64,1.70,3.02):b.cyl('Shaft_post_collar',(x,y,sz),.132,.065,iron,n=lod_pick(b,20,12,8))
        annulus(b,'Shaft_bearing',(x,sy,sz),'x',.071,.15,.27,MACHINE,n=lod_pick(b,24,14,8))
        box(b,'Shaft_bearing_cap',(x,3.44,sz),(.30,.05,.27),iron,.008)
        b.cyl('Accent_02_Post_oiler',(x,3.55,sz),.045,.16,brass,n=10)
        b.cyl('Accent_02_Oiler_cap',(x,3.64,sz),.058,.025,brass,n=8)
        d_fasteners(b,'Shaft_anchor',[(x+dx,.39,sz+dz) for dx in (-.16,.16) for dz in (-.16,.16)])
    pulleys=[(-2.61,.31,.16),(-.30,.27,.14),(1.62,.30,.16)]
    def line():
        shaft(b,'Line_shaft',(-3.58,sy,sz),(2.78,sy,sz),.057,iron)
        for x,r,w in pulleys:
            annulus(b,'Line_pulley_rim',(x,sy,sz),'x',r-.045,r,w,iron,n=lod_pick(b,28,16,8))
            b.cyl('Line_pulley_hub',(x,sy,sz),.095,w+.02,iron,axis='x',n=lod_pick(b,16,10,6))
            for point in circle_points((x,sy,sz),'x',r-.025,5):b.beam('Line_pulley_spoke',(x,sy,sz),point,.04,iron)
        b.cyl('Line_loose_pulley',(-.51,sy,sz),.25,.12,iron,axis='x',n=lod_pick(b,24,14,8))
    moving(b,'LineShaft',(0,sy,sz),line)
    for x,r,w in pulleys:
        # Shorter crown leaves both departing belt tangents clear, including coarse LODs.
        arc_shell(b,'Shaft_curved_hood',(x,sy,sz),'x',r+.06,r+.09,w+.17,-.32*math.pi,.36*math.pi,blue)
        for dx in (-.13,.13):
            b.beam('Shaft_hood_stay',(x+dx,sy,sz-.40),(x+dx,sy+.26,sz-.27),.025,iron)
        shaft(b,'Shaft_hood_backbone',(x-.22,sy-.07,sz-.40),(x+.22,sy-.07,sz-.40),.028,iron)
    # Both belt loops are real closed ribbons tangent to their pulleys.
    for name,top,rt,low,rl in [('Lathe',(-2.61,sy,sz),.31,(-2.61,1.125,.35),.27),('Drill',(1.62,sy,sz),.30,(1.62,2.55,-.55),.16)]:
        belt(b,name+'_leather_belt',top,rt,low,rl,'x',.065 if name=='Lathe' else .135,.012,LEATHER)
        # Offset from the actual rear external tangent, not the pulley centreline.
        # The old fixed-Z panel cut across the sloping belt at both ends.
        delta=Vector(low)-Vector(top);distance=delta.length
        angle=math.atan2(delta.z,delta.y)+math.pi/2-math.asin((rt-rl)/distance)
        normal=Vector((0,math.cos(angle),math.sin(angle)))
        tangent=(Vector(top)-Vector(low)).normalized();side=Vector((.115,0,0))
        p=Vector(low)+normal*(rl+.112)+tangent*.22
        q=Vector(top)+normal*(rt+.112)-tangent*.22
        surface(b,name+'_belt_guard_back',[tuple(p-side),tuple(q-side),tuple(q+side),tuple(p+side)],[(0,1,2,3)],blue)
    # Fast/loose striking fork, down rod and operator handle.
    pipe(b,'Shaft_striking_rod',[(-.30,3.06,sz),(-.30,2.90,-1.10),(-.30,1.35,-1.10)],.017,iron,sides=6)
    shaft(b,'Shaft_striking_handle',(-.30,1.35,-1.10),(-.08,1.35,-1.10),.024,iron)
    # North coupling -> supported bevel drive -> shaft. Both gearbox axes are bored.
    inlet=port_back('mechanical_in')
    shaft(b,'Mechanical_input',inlet,(0,1.05,sz),.054,iron)
    box(b,'Bevel_pedestal',(0,.65,sz),(.42,.70,.42),MACHINE,.02)
    shaft(b,'Vertical_power_shaft',(0,1.05,sz),(0,sy,sz),.039,iron)
    for y in (1.05,sy):
        body=box(b,'Bevel_housing',(0,y,sz),(.32,.32,.32),MACHINE,.018)
        bore(b,body,(0,y,sz),.065,.60,'y')
        bore(b,body,(0,y,sz),.075,.60,'z' if y<2 else 'x')
    for y in (1.55,2.55):
        annulus(b,'Riser_bearing',(0,y,sz),'y',.045,.088,.10,iron,n=12)
        box(b,'Riser_backstrap',(0,y,sz-.16),(.14,.10,.24),iron,.005)
    box(b,'Riser_static_support',(0,1.80,sz-.30),(.09,2.90,.09),iron,.006)


def d_services(b):
    # The low settling tank is a true tray; water stays below its rim.
    open_tray(b,'Suds_tank',(-.62,.50,1.33),(1.10,.40,.56),iron,.025)
    box(b,'Suds_water',(-.62,.555,1.33),(1.02,.012,.48),WATER,.001)
    for x in (-1.13,-.11):box(b,'Suds_tank_ear',(x,.69,1.33),(.06,.025,.59),iron,.005)
    pump=(-1.31,.78,1.15)
    d_turn(b,'Suds_pump',pump,'y',[(-.48,.105),(-.43,.105),(-.38,.055),(.14,.055),(.18,.075)],iron)
    pipe(b,'Coolant_inlet',[port_back('coolant_in'),(-2,.65,2.12),(-1.30,.65,1.68),(-1.04,.55,1.36)],.042,iron)
    shaft(b,'Suds_pump_lever',(-1.31,.99,1.15),(-1.08,1.10,1.15),.018,iron)
    b.cyl('Accent_02_Pump_cock',(-1.30,.91,1.15),.037,.12,brass,axis='x',n=10)
    pipe(b,'Lathe_coolant_hose',[(-1.25,.87,1.15),(-1.15,.77,1.08),(-.86,.75,1.03),(-.63,.97,.94)],.016,iron,sides=6)
    pipe(b,'Drill_coolant_feed',[(-1.31,.89,1.15),(-1.35,.40,.95),(-1.35,.40,-.98),(1.19,.40,-.98),(1.19,1.83,-.98),(1.19,1.83,.03),(1.56,1.64,.11)],.018,iron,sides=lod_pick(b,8,6,4))
    open_tray(b,'Lathe_chip_tray',(-.36,.55,.43),(1.86,.08,.70),iron,.02)
    open_tray(b,'Drill_chip_tray',(1.62,1.10,.12),(.69,.07,.66),iron,.018)
    pipe(b,'Lathe_liquid_return',[(-.90,.53,.72),(-.90,.50,1.10),(-.80,.52,1.20)],.022,iron,sides=6)
    pipe(b,'Drill_liquid_return',[(1.32,1.07,.37),(1.12,.45,.77),(-.10,.44,1.16),(-.20,.50,1.26)],.022,iron,sides=6)
    # Powered chip lift raises solids to a hopper; only the final outlet falls by gravity.
    p=Vector((.60,.51,.99));q=Vector((1.97,1.50,1.64));dv=(q-p).normalized();side=dv.cross(Vector((0,1,0))).normalized();up=side.cross(dv).normalized()
    for sign in (-1,1):
        surface(b,'Chip_lift_side',[tuple(p+side*.21*sign),tuple(q+side*.21*sign),tuple(q+side*.21*sign+up*.21),tuple(p+side*.21*sign+up*.21)],[(0,1,2,3)],iron)
    surface(b,'Chip_lift_floor',[tuple(p-side*.21),tuple(q-side*.21),tuple(q+side*.21),tuple(p+side*.21)],[(0,1,2,3)],iron)
    for t in ([.05,.19,.33,.47,.61,.75,.89] if b.lod=='near' else [.12,.4,.7]):
        c=p+(q-p)*t+up*.06
        b.beam('Chip_drag_flight',tuple(c-side*.18),tuple(c+side*.18),.035,iron)
    b.beam('Lathe_chip_transfer',(.25,.54,.69),tuple(p),.22,iron)
    b.beam('Drill_chip_downpipe',(1.81,1.07,.27),(.83,.65,1.10),.16,iron)
    for t in (.20,.77):
        c=p+(q-p)*t
        for sign in (-1,1):b.beam('Chip_lift_leg',(c.x+side.x*.2*sign,.30,c.z+side.z*.2*sign),tuple(c+side*.2*sign),.055,iron)
    # Small secondary belt from the lathe countershaft powers the conveyor, not an invented motor.
    shaft(b,'Chip_drive_crossshaft',(-2.90,.65,.86),(.56,.65,.86),.023,iron)
    belt(b,'Chip_drive_belt',(-2.90,1.125,.35),.12,(-2.90,.65,.86),.09,'x',.045,.007,LEATHER,segments=8)
    for x in (-2.90,.56):
        b.cyl('Chip_drive_pulley',(x,.65,.86),.09,.07,iron,axis='x',n=12)
        annulus(b,'Chip_drive_bearing',(x+.10,.65,.86),'x',.027,.06,.06,iron,n=10)
        box(b,'Chip_drive_stand',(x+.10,.47,.86),(.08,.28,.12),iron,.006)
    shaft(b,'Chip_final_drive',(.56,.65,.86),tuple(p+Vector((0,.06,0))),.025,iron)
    # Open hopper, flanged top and supported sloping outlet; all within the fixed boundary.
    hopper=frustum(b,'Chip_hopper',(2,1.29,1.71),(.40,.38),(.88,.70),.44,iron,True)
    # Remove the lower cap: the hopper drains into a genuinely hollow outlet.
    import bmesh
    mesh=bmesh.new();mesh.from_mesh(hopper.data)
    caps=[f for f in mesh.faces if all(abs(v.co.z-1.07)<.001 for v in f.verts)]
    bmesh.ops.delete(mesh,geom=caps,context='FACES');mesh.to_mesh(hopper.data);mesh.free()
    for xx in (1.58,2.42):box(b,'Chip_hopper_rim',(xx,1.51,1.71),(.045,.05,.76),iron,.005)
    for zz in (1.34,2.08):box(b,'Chip_hopper_rim',(2,1.51,zz),(.89,.05,.045),iron,.005)
    for x in (1.69,2.31):
        for z in (1.47,1.95):box(b,'Chip_hopper_leg',(x,.70,z),(.065,.80,.065),iron,.006)
    # Open at both ends, with four walls around the falling material path.
    outlet=Vector(port_back('swarf_out'))
    rings=[[(1.80,1.07,1.52),(2.20,1.07,1.52),(2.20,1.07,1.90),(1.80,1.07,1.90)],
           [(outlet.x-.20,outlet.y+.20,outlet.z),(outlet.x+.20,outlet.y+.20,outlet.z),
            (outlet.x+.20,outlet.y-.20,outlet.z),(outlet.x-.20,outlet.y-.20,outlet.z)]]
    surface(b,'Chip_final_chute',rings[0]+rings[1],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],iron)
    box(b,'Chip_slide_gate',(2,1.12,2.04),(.49,.055,.10),iron,.005)
    # The exposed drain grating and solid routes sit in their own service strip.
    if b.lod!='far':
        for i in range(lod_pick(b,13,7,4)):
            box(b,'Drain_grating',(-.08+i*.08,.325,1.93),(.024,.02,.33),iron,0)


def d_furniture(b):
    # Open rack, not a solid block in front of the hero.
    x,z=-3.49,1.72
    for xx in (x-.48,x+.48):
        for zz in (z-.18,z+.18):box(b,'Tool_rack_upright',(xx,.99,zz),(.045,1.38,.045),iron,.006)
    for y in (.38,.77,1.13,1.54):
        box(b,'Tool_rack_shelf',(x,y,z),(1.03,.04,.44),wood,.006)
    if b.lod!='far':
        for i in range(lod_pick(b,8,4,2)):
            xx=x-.38+i*.105
            b.cyl('Tool_rack_tool',(xx,1.66,z),.018,.21,iron,n=6)
            b.cyl('Tool_rack_collar',(xx,1.58,z),.033,.055,iron,n=8)
        for xx in (x-.27,x+.21):
            annulus(b,'Tool_rack_chuck',(xx,.86,z),'y',.048,.12,.13,iron,n=lod_pick(b,20,12,8))
        box(b,'Tool_rack_gauge_box',(x,.52,z),(.50,.24,.33),wood,.009)
    # Treadle grindstone has a wet trough, journals and four legs.
    gx,gz=-2.57,1.60
    open_tray(b,'Grindstone_trough',(gx,.67,gz),(.31,.29,.68),iron,.02)
    b.cyl('Grindstone_wheel',(gx,.90,gz),.25,.14,refractory,axis='x',n=lod_pick(b,32,18,10))
    shaft(b,'Grindstone_axle',(gx-.26,.90,gz),(gx+.26,.90,gz),.037,iron)
    for xx in (gx-.21,gx+.21):
        for zz in (gz-.25,gz+.25):b.beam('Grindstone_leg',(xx,.30,zz),(xx,.76,gz),.05,iron)
        annulus(b,'Grindstone_journal',(xx,.90,gz),'x',.040,.075,.07,iron,n=12)
        box(b,'Grindstone_journal_stand',(xx,.77,gz),(.075,.21,.08),iron,.005)
    box(b,'Grindstone_treadle',(gx,.36,gz+.24),(.38,.045,.24),wood,.007)
    shaft(b,'Grindstone_link',(gx+.25,.37,gz+.22),(gx+.25,.88,gz+.10),.012,iron)
    # Timber stillage below the outgoing stock, with sensible stacked rings.
    sx,sz=3.66,.94
    for y in (.36,.58):
        for zz in (sz-.32,sz,sz+.32):box(b,'Stillage_slat',(sx,y,zz),(.95,.065,.16),wood,.006)
    for xx in (sx-.43,sx+.43):
        for zz in (sz-.31,sz+.31):box(b,'Stillage_corner',(xx,.57,zz),(.065,.50,.065),wood,.006)
    if b.lod!='far':
        for i in range(3):annulus(b,'Stillage_finished_ring',(sx-.28+i*.28,.68,sz),'y',.05,.10,.13,iron,n=lod_pick(b,16,10,8))


def build_g1(b):
    if b.lod=='medium':b.n=10
    if b.lod=='far':b.n=6
    box(b,'Pad_concrete',(0,.15,0),(9.60,.30,5.60),concrete,.030)
    d_roller(b,'Stock_in',port_back('stock_in')[0],-2.35)
    d_roller(b,'Product_out',2.43,port_back('product_out')[0])
    d_lathe(b);d_drill(b);d_overhead(b);d_services(b);d_furniture(b)
    # Smaller texture grain keeps cast iron readable at this compact machine scale.
    for ob in b.col.objects:
        if ob.type=='MESH' and ob.data.uv_layers.active and any(m==iron for m in ob.data.materials):
            for uv in ob.data.uv_layers.active.data:uv.uv*=3.0
    # LODs shed subpixel hardware rather than merely lowering cylinder resolution.
    omit=[]
    if b.lod!='near':
        omit += ['Hero_Cone_lip','Shaft_post_collar','Grindstone_journal',
                 'Tool_rack_tool','Tool_rack_collar','Stillage_finished_ring',
                 'Drill_feed_grip','Marking_scriber','Marking_V_block',
                 'Hero_Crossfeed_wheel','Drain_grating']
    if b.lod=='far':
        omit += ['Lathe_liquid_return','Drill_liquid_return','Lathe_coolant_hose',
                 'Drill_coolant_feed','Hero_Saddle_swan','Accent_01_Saddle_cock',
                 'Hero_Leadscrew_bearing','Hero_Feed_rod','Hero_Work_shoulder',
                 'Hero_Tailstock_wheel','Grindstone_link','Grindstone_treadle',
                 'Shaft_hood_stay','Shaft_hood_backbone','Shaft_striking_',
                 'Riser_bearing','Riser_backstrap','Chip_drag_flight',
                 'Chip_drive_bearing','Chip_drive_stand','Drill_cast_collar',
                 'Drill_feed_spoke','Drill_feed_hub','Hero_Change_gear',
                 'Hero_Lead_bearing_bracket','Accent_01_Oiler_cap','Accent_02_Oiler_cap']
    for ob in list(b.col.objects):
        if ob.name.startswith(tuple(omit)):bpy.data.objects.remove(ob,do_unlink=True)



def g2_pad_and_handling(b):
    box(b, 'Pad_concrete', (0,.15,0), (9.60,.30,5.60), concrete, .025)
    roller_table(b, 'StockIn', port_back('stock_in')[0], -2.55, 0)
    roller_table(b, 'ProductOut', 2.55, port_back('product_out')[0], 0)
    for x,z,sx,sz in ((-.40,.02,1.25,1.25),(1.70,.55,1.70,1.05)):
        box(b, 'Machine_grouted_plinth', (x,.38,z), (sx,.46,sz), concrete, .025)
    box(b, 'Steel_stillage', (3.30,.42,.85), (1.05,.14,.68), iron, .012)
    for x in (2.98,3.30,3.62):
        box(b, 'Steel_stillage_part', (x,.57,.85), (.22,.16,.44), iron, .012)


def g2_mill(b):
    x,z = -.40,.02
    # Wide, visibly cast column and a narrower neck avoid a generic cabinet read.
    frustum(b, 'Hero_Mill_column_cast', (x,1.38,z-.46),
            (1.02,.90), (.82,.68), 2.05, MACHINE, False)
    box(b, 'Hero_Mill_column_sole', (x,.62,z-.46), (1.20,.16,1.02), iron, .04)
    box(b, 'Hero_Mill_knee', (x,.87,z+.05), (.80,.52,.62), MACHINE, .06)
    box(b, 'Hero_Mill_saddle', (x,1.02,z+.17), (.98,.16,.52), iron, .035)

    def table():
        box(b, 'Hero_Mill_table', (x,1.10,z+.18), (1.30,.14,.32), MACHINE, .025)
        for zz in (z+.10,z+.18,z+.26):
            box(b, 'Hero_Mill_T_slot', (x,1.18,zz), (1.18,.025,.025), dark, .003)
        # A true dividing-head and tailstock set establishes the job-holding story.
        box(b, 'Hero_Dividing_head', (x-.55,1.28,z+.42), (.18,.30,.24), iron, .04)
        b.cyl('Hero_Dividing_spindle', (x-.65,1.34,z+.34), .075,.12,iron,
              axis='x', n=lod_pick(b,20,14,8))
        b.cyl('Hero_Dividing_plate', (x-.54,1.31,z+.55), .10,.025,brass,
              axis='z', n=lod_pick(b,18,12,8))
        frustum(b, 'Hero_Dividing_tailstock', (x+.50,1.27,z+.42),
                (.20,.24),(.12,.14),.28,iron,False)
        shaft(b,'Hero_Mill_workpiece',(x-.26,1.34,z+.34),(x+.38,1.34,z+.34),.055,iron)
    moving(b, 'MillTable', (x,1.05,z+.18), table)

    box(b, 'Hero_Mill_overarm', (x,2.18,z+.10), (1.12,.18,.24), iron, .045)
    for xx in (x-.34,x+.34):
        annulus(b,'Hero_Arbor_support_bearing',(xx,1.45,z+.10),'x',.075,.14,.12,iron)
        box(b,'Hero_Arbor_support_stem',(xx,1.82,z-.02),(.12,.62,.12),iron,.018)

    def arbor():
        shaft(b, 'Hero_Mill_arbor', (x-.58,1.45,z+.10),(x+.58,1.45,z+.10),.050,iron)
        b.cyl('Hero_Slab_cutter', (x,1.45,z+.10), .20,.10,iron,
              axis='x',n=lod_pick(b,28,18,10))
        for xx in (x-.18,x+.18):
            b.cyl('Hero_Arbor_collar', (xx,1.45,z+.10), .085,.08,brass,
                  axis='x',n=lod_pick(b,16,10,8))
    moving(b, 'MillArbor', (x,1.45,z+.10), arbor)
    arc_shell(b, 'Guard_Mill_cutter', (x,1.45,z+.10), 'x', .24,.29,.48,
              0,math.pi,blue)
    if b.lod!='far':
        handwheel(b, 'Hero_Mill_table_wheel', (x+.73,1.10,z+.18),'x',.16,iron)
        handwheel(b, 'Hero_Mill_knee_wheel', (x-.46,.92,z+.43),'z',.15,iron)
    pulley(b, 'Hero_Mill_cone', (x,1.82,z-.82),'x',.25,.24,iron)
    box(b, 'Accent_01_Mill_junction', (x-.54,1.35,z-.89), (.24,.34,.10),
        cabinet_grey,.015)


def g2_shaper_and_bench(b):
    x,z = 1.72,.52
    frustum(b, 'Shaper_cast_body', (x,.93,z), (1.50,.84),(1.22,.70),1.18,
            MACHINE,False)
    box(b, 'Shaper_column_cap', (x,1.48,z), (1.20,.18,.68), iron, .045)
    b.cyl('Shaper_rocker_boss', (x-.52,.88,z-.38), .19,.12,iron,
          axis='z',n=lod_pick(b,20,14,8))
    def ram():
        box(b, 'Shaper_ram', (x-.57,1.58,z), (1.30,.26,.30), iron, .055)
        box(b, 'Shaper_clapper', (x+.10,1.52,z), (.18,.28,.22), MACHINE, .025)
        b.cyl('Shaper_tool', (x+.13,1.35,z), .026,.18,iron,axis='y',n=8)
    moving(b, 'ShaperRam', (x-.52,.85,z), ram)
    box(b, 'Shaper_cross_slide', (x+.65,1.01,z), (.56,.18,.62), iron, .025)
    box(b, 'Shaper_table', (x+.65,1.12,z), (.52,.12,.58), MACHINE, .018)
    box(b, 'Shaper_vice_base', (x+.65,1.17,z), (.42,.10,.42), iron, .018)
    for zz in (z-.18,z+.18):
        box(b,'Shaper_vice_jaw',(x+.65,1.31,zz),(.38,.18,.06),iron,.010)
    box(b,'Shaper_workpiece',(x+.58,1.34,z),(.12,.18,.18),iron,.008)
    if b.lod!='far':
        handwheel(b, 'Shaper_feed_wheel', (x+.86,1.00,z+.34),'z',.14,iron)
    pulley(b, 'Shaper_drive_pulley', (x-.35,1.55,z-.46),'x',.24,.22,iron)

    box(b, 'Vice_bench_top', (.52,.92,1.83), (1.78,.14,.62), iron, .018)
    for xx in (-.22,1.26):
        for zz in (1.58,2.08):
            column(b, 'Vice_bench_leg', xx,zz,.15,.84,.07,iron)
    for xx in (.12,.92):
        box(b, 'Vice_bench_vice', (xx,1.08,1.83), (.34,.20,.30), iron, .018)


def g2_line_drive(b):
    z=-1.95
    for x in (-3.40,2.60):
        box(b,'LineShaft_post_foot',(x,.36,z),(.58,.22,.58),iron,.025)
        b.cyl('LineShaft_post',(x,1.82,z),.10,2.92,iron,axis='y',
              n=lod_pick(b,16,12,8))
        box(b,'LineShaft_bearing',(x,3.20,z),(.44,.40,.40),iron,.045)
    mech=port_back('mechanical_in')
    shaft(b,'Mechanical_input_shaft',mech,(0,1.05,-2.48),.085,iron)
    box(b,'Mechanical_bevel_box_low',(0,1.05,-2.38),(.48,.46,.48),iron,.045)
    shaft(b,'Mechanical_vertical_shaft',(0,1.20,-2.38),(0,3.02,-2.38),.065,iron)
    box(b,'Mechanical_bevel_box_high',(0,3.20,-2.38),(.44,.44,.44),iron,.045)
    shaft(b,'Mechanical_top_link',(0,3.20,-2.20),(0,3.20,z),.075,iron)
    def line():
        shaft(b,'LineShaft_main',(-3.40,3.20,z),(2.60,3.20,z),.072,iron)
        pulley(b,'LineShaft_mill_pulley',(-.40,3.20,z),'x',.30,.22,iron)
        pulley(b,'LineShaft_shaper_pulley',(1.72,3.20,z),'x',.28,.22,iron)
        pulley(b,'LineShaft_lift_pulley',(2.25,3.20,z),'x',.20,.16,iron)
    moving(b,'LineShaft',(-.40,3.20,z),line)
    # Countershafts lower the belt angle and retain visible fast-and-loose drive logic.
    for label,x,target_z in (('Mill',-.40,-.82),('Shaper',1.72,.06)):
        pulley(b,label+'_counter_pulley',(x,2.60,z),'x',.25,.24,iron)
        shaft(b,label+'_countershaft',(x-.34,2.60,z),(x+.34,2.60,z),.055,iron)
        belt(b,label+'_upper_belt',(x,3.20,z),.29,(x,2.60,z),.25,'x',.14,.014,LEATHER)
        belt(b,label+'_machine_belt',(x,2.60,z),.25,(x,1.60,target_z),.24,
             'x',.14,.014,LEATHER)
        arc_shell(b,'Guard_'+label+'_shaft_hood',(x,3.20,z),'x',.35,.44,.46,
                  0,math.pi,blue)
        arc_shell(b,'Guard_'+label+'_counter_hood',(x,2.60,z),'x',.30,.38,.42,
                  0,math.pi,blue)
        b.beam('Guard_'+label+'_belt_west',(x-.12,1.60,target_z),(x-.12,2.60,z),.075,blue)
        b.beam('Guard_'+label+'_belt_east',(x+.12,1.60,target_z),(x+.12,2.60,z),.075,blue)


def g2_coolant_swarf_and_tools(b):
    coolant=port_back('coolant_in')
    pipe(b,'Coolant_feed',[coolant,(-2,.65,2.43),(-1.70,.65,1.48),(-1.10,.65,-1.35)],.055,iron)
    open_tray(b,'Coolant_tank',(-1.10,.45,-1.35),(1.40,.58,.70),iron)
    box(b,'Coolant_baffle',(-1.10,.63,-1.35),(.035,.28,.60),iron,.005)
    b.cyl('Accent_01_Coolant_pump',(-.68,.87,-1.35),.17,.38,iron,axis='y',
          n=lod_pick(b,18,12,8))
    box(b,'Guard_Pump_coupling',(-.68,.88,-1.05),(.34,.30,.32),blue,.04)
    pipe(b,'Coolant_mill_nozzle',[(-.68,1.03,-1.35),(-.55,1.72,-.45),(-.35,1.58,.10)],.025,iron)
    pipe(b,'Coolant_shaper_nozzle',[(-.68,1.03,-1.35),(.85,1.48,-.50),(1.70,1.40,.32)],.025,iron)
    pipe(b,'Coolant_mill_return',[(-.35,.54,.64),(-.82,.47,.72),(-1.10,.48,-.98)],.035,iron)
    pipe(b,'Coolant_shaper_return',[(1.72,.54,1.16),(2.52,.42,.92),(2.52,.42,-1.60),
                                     (-1.10,.48,-1.60)],.035,iron)
    b.beam('Accent_01_Pump_cable',(-.68,.84,-1.05),(-.52,1.30,-.92),.035,cable_black)

    open_tray(b,'Mill_swarf_tray',(-.35,.59,.22),(1.35,.16,.90),iron)
    open_tray(b,'Shaper_swarf_tray',(1.72,.59,.72),(1.42,.16,.86),iron)
    frustum(b,'Swarf_low_hopper',(1.55,.47,1.30),(.32,.30),(.92,.76),.52,iron,True)
    b.beam('Mill_swarf_closed_transfer',(.30,.54,.55),(1.30,.52,1.18),.24,iron)
    lift_lo=(1.68,.52,1.47); lift_hi=(2.02,1.42,2.18)
    b.beam('Swarf_positive_lift_housing',lift_lo,lift_hi,.38,iron)
    shaft(b,'Secondary_Swarf_dragshaft',lift_lo,lift_hi,.055,iron)
    for p in (lift_lo,lift_hi):
        box(b,'Swarf_lift_support',(p[0],p[1]/2,p[2]),(.18,p[1],.22),iron,.008)
    frustum(b,'Swarf_elevated_hopper',(2.03,1.33,2.28),(.34,.30),(.72,.62),.48,iron,True)
    pulley(b,'Secondary_Swarf_drive',(2.25,1.52,-1.95),'x',.20,.16,iron)
    belt(b,'Swarf_lift_line_belt',(2.25,3.20,-1.95),.20,(2.25,1.52,-1.95),.20,
         'x',.11,.012,LEATHER)
    shaft(b,'Secondary_Swarf_countershaft',(2.25,1.52,-1.95),(2.25,1.52,2.05),.05,iron)
    box(b,'Swarf_lift_bevel_box',(2.25,1.52,2.07),(.32,.32,.32),iron,.035)
    swarf=port_back('swarf_out')
    b.beam('Swarf_downhill_final_chute',(2.03,1.22,2.30),swarf,.44,iron)
    box(b,'Swarf_rack_gate',(swarf[0],swarf[1]+.16,swarf[2]-.10),(.55,.11,.18),iron,.012)
    if b.lod!='far':
        handwheel(b,'Swarf_gate_wheel',(2.33,1.08,2.78),'x',.10,iron)

    # North-west tools remain outside the port corridors.
    box(b,'Arbor_rack_frame',(-2.72,1.00,-1.92),(1.35,.10,.42),iron,.012)
    for y in (.56,1.05,1.50):
        box(b,'Arbor_rack_shelf',(-2.72,y,-1.92),(1.35,.07,.42),iron,.008)
    if b.lod!='far':
        for i in range(6 if b.lod=='near' else 4):
            b.cyl('Arbor_rack_arbor',(-3.20+i*.19,1.18,-1.92),.035,.34,iron,axis='z',n=8)
    frustum(b,'Cutter_grinder_body',(-3.72,.83,-1.15),(.72,.58),(.54,.46),1.05,MACHINE,False)
    b.cyl('Cutter_grinder_wheel',(-3.72,1.42,-.85),.15,.08,refractory,axis='z',
          n=lod_pick(b,24,16,10))
    b.beam('Accent_03_Grinder_cable',(-3.72,.62,-1.45),(-3.00,.35,-2.15),.035,cable_black)
    for label,p0,p1 in (
        ('Mill',(-.65,2.18,-.15),(-.35,1.62,.12)),
        ('Shaper',(1.35,2.18,.18),(1.72,1.58,.46))):
        pipe(b,'Accent_02_'+label+'_lamp_neck',[p0,(p0[0],2.35,p0[2]),p1],.025,iron)
        b.cyl('Accent_02_'+label+'_drop_light',p1,.12,.20,brass,axis='y',n=12)


def g2_jib(b):
    x,z=0.0,-1.62
    box(b,'Jib_grouted_base',(x,.38,z),(.78,.46,.78),concrete,.025)
    b.cyl('Jib_post',(x,2.25,z),.12,3.80,iron,axis='y',n=lod_pick(b,20,14,8))
    for y in (1.00,4.20):
        annulus(b,'Jib_collar',(x,y,z),'y',.13,.22,.22,iron)
    def arm():
        # Approved limited south-facing sector: rest pose reaches the infeed,
        # mill and shaper pick radii without entering the north shaft hoods.
        b.beam('Jib_slewing_arm',(x,4.18,z),(x,4.18,z+3.30),.16,iron)
        b.beam('Jib_backstay',(x,4.35,z),(x,4.18,z+2.15),.085,iron)
        box(b,'Jib_end_stop',(x,4.18,z+3.18),(.32,.30,.12),iron,.02)
        box(b,'Jib_trolley',(x,4.02,z+2.55),(.42,.26,.34),iron,.03)
        b.cyl('Jib_chain_block',(x,3.70,z+2.55),.18,.22,iron,axis='y',n=16)
        for dx in (-.07,.07):
            shaft(b,'Jib_hand_chain',(x+dx,3.62,z+2.55),(x+dx,2.28,z+2.55),.012,iron)
        b.beam('Jib_hook',(x,2.28,z+2.55),(x,2.14,z+2.62),.025,iron)
    moving(b,'JibArm',(x,4.20,z),arm)
    if b.lod=='near':
        # Review-only pick markers prove: infeed 3.01 m, mill 1.84 m,
        # shaper 2.76 m from this post; all remain under the 3.30 m arm.
        for label,p in (('Infeed',(-2.55,.82,0)),('Mill',(-.40,1.10,.18)),
                        ('Shaper',(1.72,1.25,.52))):
            box(b,'Envelope_Jib_pick_'+label,p,(.08,.08,.08),safety_yellow,.004)


def build_g2(b):
    g2_pad_and_handling(b)
    g2_mill(b)
    g2_shaper_and_bench(b)
    g2_line_drive(b)
    g2_coolant_swarf_and_tools(b)
    g2_jib(b)


def g3_pad_and_handling(b):
    box(b,'Pad_concrete',(0,.175,0),(9.60,.35,5.60),concrete,.025)
    roller_table(b,'StockIn',port_back('stock_in')[0],-2.55,0)
    roller_table(b,'ProductOut',3.38,port_back('product_out')[0],0)
    box(b,'Cyl_grinder_grouted_base',(-.55,.43,.62),(3.05,.50,1.16),concrete,.025)
    box(b,'Surface_grinder_grouted_base',(1.42,.43,-.88),(1.85,.50,1.40),concrete,.025)
    box(b,'Coolant_channel',(1.25,.38,-1.72),(4.35,.20,.25),stainless,.008)


def g3_cyl_grinder(b):
    x,z=-.55,.62
    box(b,'Hero_Cyl_base',(x,.67,z),(2.86,.52,.90),iron,.055)
    for xx in (x-1.05,x+1.05):
        box(b,'Hero_Cyl_isolation_pad',(xx,.39,z),(.48,.10,.72),dark,.012)
    box(b,'Hero_Cyl_bed',(x,.92,z),(2.80,.20,.80),iron,.045)
    for zz in (z-.24,z+.24):
        box(b,'Hero_Cyl_way',(x,1.035,zz),(2.62,.07,.10),iron,.012)
    def table():
        box(b,'Hero_Grinder_table',(x,1.08,z),(1.80,.14,.38),MACHINE,.025)
        box(b,'Hero_Headstock',(x-.72,1.31,z),(.42,.46,.48),iron,.055)
        b.cyl('Hero_Driving_plate',(x-.47,1.31,z),.19,.12,iron,axis='x',n=lod_pick(b,24,16,10))
        frustum(b,'Hero_Tailstock',(x+.70,1.28,z),(.40,.46),(.26,.30),.42,MACHINE,False)
        shaft(b,'Hero_Work_between_centres',(x-.42,1.31,z),(x+.50,1.31,z),.075,iron)
        b.cyl('Hero_Table_dog',(x-.27,1.31,z),.12,.08,iron,axis='x',n=12)
    moving(b,'GrinderTable',(x,1.00,z),table)

    box(b,'Hero_Wheelhead_slide',(x-.05,1.10,z-.44),(.94,.18,.42),iron,.035)
    box(b,'Hero_Wheelhead_casing',(x-.05,1.48,z-.53),(.88,.68,.54),blue,.07)
    def wheel():
        b.cyl('Hero_Grinding_wheel',(x-.05,1.31,z-.62),.25,.06,refractory,
              axis='x',n=lod_pick(b,32,20,12))
        b.cyl('Hero_Wheel_spindle',(x-.05,1.31,z-.85),.055,.52,iron,axis='x',n=12)
    moving(b,'GrinderWheel',(x-.05,1.31,z-.62),wheel)
    arc_shell(b,'Hero_Wheel_guard',(x-.05,1.31,z-.62),'x',.27,.35,.18,
              0,math.pi,blue)
    arc_shell(b,'Accent_01_Wheel_hazard_band',(x-.05,1.31,z-.62),'x',.35,.38,.185,
              .10*math.pi,.40*math.pi,safety_yellow)
    box(b,'Hero_Inspection_flap',(x-.05,1.54,z-.32),(.34,.20,.055),iron,.018)
    box(b,'Hero_Cyl_upper_splash',(x,1.60,z-.58),(2.46,.70,.10),blue,.025)
    box(b,'Hero_Motor_belt_housing',(x-.05,1.55,z-.92),(.84,.52,.36),blue,.07)
    box(b,'Hero_Hydraulic_power_case',(x+.92,.67,z-.55),(.90,.64,.60),cabinet_grey,.035)
    box(b,'Hero_Hydraulic_sight',(x+1.39,.77,z-.55),(.02,.28,.12),glass,.004)
    handwheel(b,'Hero_Grinder_feed_dial',(x+.08,1.02,z+.47),'z',.15,iron)
    b.cyl('Hero_Diamond_dresser',(x+.62,1.50,z-.02),.035,.28,iron,axis='y',n=10)


def g3_surface_grinder(b):
    x,z=1.42,-.88
    frustum(b,'Surface_column',(x,1.22,z-.88),(1.12,.52),(.82,.42),1.65,iron,False)
    box(b,'Surface_knee',(x,.86,z+.02),(1.20,.40,.74),iron,.055)
    box(b,'Surface_bellows',(x,.99,z+.05),(1.18,.16,.62),dark,.018)
    def table():
        box(b,'Surface_table',(x,1.08,z+.10),(1.22,.14,.50),MACHINE,.025)
        box(b,'Surface_magnetic_chuck',(x,1.19,z+.10),(.60,.10,.25),iron,.012)
        box(b,'Surface_workpiece',(x,1.315,z+.10),(.30,.22,.16),iron,.008)
    moving(b,'SurfaceTable',(x,.95,z+.10),table)
    box(b,'Surface_upper_casing',(x,1.70,z-.12),(1.06,.70,.72),blue,.065)
    b.cyl('Surface_wheel',(x,1.58,z+.14),.15,.06,refractory,axis='x',
          n=lod_pick(b,28,18,10))
    arc_shell(b,'Surface_wheel_guard',(x,1.58,z+.14),'x',.17,.23,.18,
              0,math.pi,blue)
    arc_shell(b,'Accent_02_Surface_hazard_band',(x,1.58,z+.14),'x',.23,.26,.185,
              .05*math.pi,.45*math.pi,safety_yellow)
    handwheel(b,'Surface_feed_wheel',(x+.66,1.03,z+.37),'z',.14,iron)


def g3_filter_and_stack(b):
    x,z=3.12,-1.58
    box(b,'Filter_cabinet_lower',(x,1.05,z),(1.48,1.72,.92),stainless,.045)
    box(b,'Filter_cabinet_upper',(x,2.13,z),(1.48,.44,.92),blue,.035)
    box(b,'Filter_sight_window',(x-.76,1.40,z+.15),(.025,.54,.42),glass,.006)
    box(b,'Paper_band_filter',(x-.22,.58,z+.55),(.82,.54,.48),iron,.025)
    def drum():
        b.cyl('Separator_drum',(x,2.48,z),.225,.72,iron,axis='x',n=lod_pick(b,28,18,10))
        for t in range(0,360,60):
            a=math.radians(t)
            box(b,'Separator_magnet_bar',(x,2.48+.17*math.sin(a),z+.17*math.cos(a)),
                (.74,.035,.035),dark,.004)
    moving(b,'SeparatorDrum',(x,2.45,z),drum)
    box(b,'Separator_scraper',(x,2.57,z+.28),(.78,.08,.24),stainless,.012)
    frustum(b,'Separator_sludge_hopper',(x,1.86,z+.47),(.34,.28),(.74,.62),.58,stainless,True)
    box(b,'Dewatering_screw_box',(x,1.40,z+.64),(.76,.36,.46),stainless,.025)
    shaft(b,'Dewatering_screw',(x-.28,1.40,z+.64),(x+.28,1.40,z+.64),.055,iron)
    box(b,'Chiller',(x-.55,.73,z-.58),(.52,.92,.46),cabinet_grey,.035)
    b.cyl('Pump_set',(x+.45,.72,z-.56),.16,.46,iron,axis='y',n=lod_pick(b,18,12,8))

    # Dewatered solids cross above the outfeed in a supported closed transfer,
    # then fall continuously to the fixed mouth without mixing into coolant.
    transfer=(2.28,1.55,1.82)
    b.beam('Sludge_closed_transfer',(x,1.50,z+.62),transfer,.34,stainless)
    for px,pz,py in ((2.72,.10,1.52),(2.28,1.82,1.55)):
        box(b,'Sludge_transfer_support',(px,py/2,pz),(.16,py,.18),iron,.008)
    swarf=port_back('swarf_out')
    b.beam('Sludge_downhill_chute',transfer,swarf,.46,stainless)
    box(b,'Sludge_slide_gate',(swarf[0],swarf[1]+.16,swarf[2]-.10),(.56,.11,.18),iron,.012)

    # Twin local hoods join a supported stainless stack at the north-east.
    pipe(b,'Mist_duct_cyl',[(-.20,1.88,.05),(-.20,2.55,-1.75),(3.15,2.75,-1.75)],.16,stainless)
    pipe(b,'Mist_duct_surface',[(1.42,1.98,-.80),(1.42,2.55,-1.75),(3.15,2.75,-1.75)],.14,stainless)
    b.cyl('Mist_stack',(3.15,3.70,-1.75),.20,1.90,stainless,axis='y',n=lod_pick(b,24,16,10))
    b.cyl('Mist_stack_painted_shroud',(3.15,2.80,-1.75),.31,.42,blue,axis='y',n=lod_pick(b,20,14,8))
    b.cyl('Mist_cowl',(3.15,4.62,-1.75),.32,.18,stainless,axis='y',n=lod_pick(b,24,16,10))
    stack_light(b,'Accent_04_Stack_light',(3.15,4.2975,-1.75))


def g3_services_and_furniture(b):
    coolant=port_back('coolant_in')
    pipe(b,'Coolant_supply',[coolant,(-2,.65,2.45),(-1.65,.55,1.85),
                             (2.85,.55,1.85),(3.12,.62,-1.10)],.055,stainless)
    pipe(b,'Coolant_return_cyl',[(-.55,.52,.95),(-.55,.44,-1.72),(3.12,.44,-1.72)],.050,stainless)
    pipe(b,'Coolant_return_surface',[(1.42,.52,-.55),(1.42,.44,-1.72),(3.12,.44,-1.72)],.050,stainless)

    # Washer feeds the east out table but stays north of the south service mouths.
    box(b,'Part_washer',(2.62,.88,.70),(.90,1.36,.76),stainless,.035)
    box(b,'Part_washer_door',(2.62,1.02,1.09),(.66,.62,.035),glass,.008)
    pipe(b,'Washer_drain',[(2.62,.42,.70),(2.62,.38,-1.72)],.035,stainless)
    box(b,'Out_stillage',(3.74,.44,.78),(.92,.16,.62),stainless,.012)

    # Inspection remains south-west of the solids mouth with a clear front aisle.
    box(b,'Inspection_bench_top',(.22,.94,2.05),(1.02,.14,.62),iron,.018)
    for xx in (-.20,.64):
        for zz in (1.82,2.28):
            column(b,'Inspection_bench_leg',xx,zz,.15,.86,.06,iron)
    box(b,'Inspection_granite_plate',(.22,1.04,2.05),(.90,.08,.52),refractory,.006)
    b.beam('Inspection_comparator_post',(.20,1.08,2.05),(.20,1.58,2.05),.035,iron)
    handwheel(b,'Accent_03_Comparator_dial',(.20,1.50,2.22),'z',.10,cabinet_grey)
    box(b,'Gauge_cabinet',(-.72,1.08,2.08),(.74,1.62,.46),cabinet_grey,.035)
    box(b,'Gauge_cabinet_door',(-.72,1.10,2.32),(.58,1.36,.035),iron,.008)

    # Wheel store and ring-test station sit on the north-west service bay.
    box(b,'Wheel_store',(-2.55,1.08,-1.92),(1.28,1.76,.46),cabinet_grey,.035)
    if b.lod!='far':
        for row in range(3):
            for col in range(3 if b.lod=='near' else 2):
                annulus(b,'Wheel_store_wheel',(-2.92+col*.36,.62+row*.46,-1.66),'z',.08,.17,.055,refractory)
    box(b,'Balance_bench',(-1.35,.82,-1.95),(.92,.12,.48),iron,.015)
    for xx in (-1.65,-1.05):
        b.beam('Balance_stand', (xx,.88,-1.95),(xx,1.26,-1.95),.035,iron)
    shaft(b,'Balance_arbor',(-1.65,1.22,-1.95),(-1.05,1.22,-1.95),.025,iron)
    b.beam('Ring_test_post',(-.75,.32,-2.08),(-.75,1.45,-2.08),.04,iron)

    # Restrained guarding: plain steel rails, yellow only at gate/ends.
    for xx in (-3.65,-1.65,.35,2.35):
        column(b,'Guardrail_north_post',xx,-2.38,.15,1.10,.045,iron)
    for y in (.62,1.08):
        shaft(b,'Guardrail_north_rail',(-3.65,y,-2.38),(2.35,y,-2.38),.025,iron)
    for zz in (-2.38,-1.50,-.65):
        column(b,'Guardrail_west_post',-3.65,zz,.15,1.10,.045,iron)
    for y in (.62,1.08):
        shaft(b,'Guardrail_west_rail',(-3.65,y,-2.38),(-3.65,y,-.65),.025,iron)
    box(b,'Accent_03_Gate_post',(-3.65,.78,-.62),(.12,1.18,.12),safety_yellow,.008)
    b.beam('Accent_03_Pull_wire',(-3.65,1.02,-2.30),(-3.65,1.02,-.72),.012,cable_black)


def build_g3(b):
    g3_pad_and_handling(b)
    g3_cyl_grinder(b)
    g3_surface_grinder(b)
    g3_filter_and_stack(b)
    g3_services_and_furniture(b)


def g4_pad_and_transfers(b):
    box(b,'Pad_concrete',(0,.175,0),(9.60,.35,5.60),concrete,.025)
    roller_table(b,'StockIn',port_back('stock_in')[0],-3.38,0)
    roller_table(b,'ProductOut',3.38,port_back('product_out')[0],0)
    for x,z,sx,sz in ((-1.0,-.78,3.15,2.55),(1.62,1.08,1.95,1.75)):
        box(b,'Machine_grouted_base',(x,.43,z),(sx,.50,sz),concrete,.025)
    # Supported handoff circuit: remote rack/infeed and metrology never require
    # the 1.8 m robot to reach through a wall or across the whole pad.
    box(b,'West_shuttle_rail',(-2.54,.72,.38),(1.78,.16,.26),stainless,.015)
    box(b,'West_handoff_pallet',(-1.65,.86,.38),(.44,.12,.44),stainless,.012)
    box(b,'East_shuttle_rail',(1.78,.72,.48),(1.58,.16,.26),stainless,.015)
    box(b,'East_handoff_pallet',(1.00,.86,.48),(.44,.12,.44),stainless,.012)
    for x,z in ((-2.95,.38),(-2.10,.38),(1.18,.48),(2.35,.48)):
        column(b,'Shuttle_support',x,z,.18,.66,.055,iron)
    box(b,'Metrology_plate',(2.62,.86,.18),(.80,.14,.62),stainless,.015)
    box(b,'Metrology_out_bridge',(3.20,.80,.18),(.40,.12,.62),stainless,.012)
    for z0 in (-.04,.40):
        column(b,'Metrology_bridge_support',3.20,z0,.18,.76,.045,iron)
    box(b,'Metrology_column',(2.82,1.46,.04),(.22,1.12,.22),stainless,.025)
    b.beam('Metrology_arm',(2.82,1.90,.04),(2.48,1.90,.18),.055,stainless)
    b.cyl('Metrology_probe',(2.48,1.64,.18),.022,.45,iron,axis='y',n=8)


def g4_cnc(b):
    x,z=-1.0,-.78
    # Rear, side and roof panels leave a true south opening with two glazed doors.
    box(b,'Hero_CNC_rear_lower',(x,1.35,z-1.14),(3.00,2.00,.12),stainless,.025)
    box(b,'Hero_CNC_rear_upper',(x,2.62,z-1.14),(3.00,.54,.12),blue,.025)
    for xx in (x-1.44,x+1.44):
        box(b,'Hero_CNC_side_lower',(xx,1.35,z),(.12,2.00,2.28),stainless,.025)
        box(b,'Hero_CNC_side_upper',(xx,2.62,z),(.12,.54,2.28),blue,.025)
    box(b,'Hero_CNC_roof',(x,2.86,z),(3.00,.16,2.40),blue,.025)
    box(b,'Hero_CNC_base',(x,.64,z),(2.78,.58,2.18),CASING,.05)
    box(b,'Hero_CNC_upper_band',(x,2.61,z+1.08),(2.96,.28,.16),blue,.025)
    for xx in (x-1.35,x,x+1.35):
        box(b,'Hero_CNC_front_post',(xx,1.62,z+1.14),(.12,2.52,.12),stainless,.018)
    # Doors are parked open against the jambs; center opening is 1.2 m.
    for xx in (x-.96,x+.96):
        box(b,'Hero_CNC_door_frame',(xx,1.66,z+1.09),(.62,2.18,.08),stainless,.018)
        box(b,'Hero_CNC_door_glass',(xx,1.66,z+1.045),(.48,1.90,.025),glass,.006)
    box(b,'Internal_CNC_bed',(x,.92,z),(1.90,.34,1.42),iron,.045)
    box(b,'Internal_CNC_column',(x,1.72,z-.66),(.72,1.44,.68),iron,.055)
    box(b,'Internal_CNC_spindle_head',(x,2.08,z-.18),(.58,.62,.62),CASING,.05)
    b.cyl('Internal_CNC_spindle',(x,1.68,z-.18),.07,.42,iron,axis='y',n=14)
    def trunnion():
        for xx in (x-.38,x+.38):
            box(b,'Hero_Trunnion_cheek',(xx,1.22,z+.16),(.18,.48,.46),iron,.035)
        b.cyl('Hero_Trunnion_cradle',(x,1.25,z+.16),.25,.72,iron,axis='x',n=lod_pick(b,24,16,10))
        b.cyl('Hero_Trunnion_table',(x,1.42,z+.16),.25,.10,stainless,axis='y',n=lod_pick(b,24,16,10))
    moving(b,'Trunnion',(x,1.25,z+.16),trunnion)
    # Magazine is outside the west wall and the changer stays in its own bay.
    b.cyl('Hero_Tool_magazine_drum',(x-1.62,1.90,z-.32),.60,.72,CASING,axis='x',n=lod_pick(b,28,18,10))
    annulus(b,'Hero_Magazine_window',(x-1.99,1.90,z-.32),'x',.36,.48,.035,glass)
    def changer():
        b.beam('Hero_Changer_arm',(x-1.18,1.90,z-.02),(x-.58,1.90,z-.02),.09,robot_orange)
        for xx in (x-1.18,x-.58):
            box(b,'Hero_Changer_gripper',(xx,1.90,z-.02),(.12,.22,.22),iron,.018)
    moving(b,'ToolChanger',(x-.88,1.90,z-.02),changer)
    box(b,'CNC_pendant',(x+1.58,1.70,z+.88),(.18,.72,.42),cabinet_grey,.025)
    b.beam('CNC_pendant_arm',(x+1.40,2.05,z+.80),(x+1.58,2.05,z+.88),.045,stainless)


def g4_edm(b):
    x,z=1.62,1.08
    # Open west-facing C-frame: plain lower base/column, painted upper bridge.
    box(b,'EDM_lower_base',(x, .67,z-.08),(1.56,.62,1.22),CASING,.055)
    box(b,'EDM_rear_column',(x+.56,1.42,z-.38),(.44,1.78,.78),CASING,.06)
    box(b,'EDM_upper_bridge',(x,2.18,z-.34),(1.56,.44,.86),blue,.055)
    box(b,'EDM_upper_band',(x,2.38,z-.34),(1.62,.12,.92),blue,.025)
    open_tray(b,'EDM_work_tank',(x,1.08,z+.26),(.82,.56,.62),stainless,.05)
    box(b,'EDM_tank_glass',(x-.42,1.10,z+.26),(.025,.40,.48),glass,.006)
    box(b,'EDM_dielectric_water',(x,1.24,z+.26),(.68,.025,.48),glass,.004)
    def wire_head():
        box(b,'EDM_upper_head',(x,1.74,z+.40),(.28,.34,.30),stainless,.025)
        box(b,'EDM_lower_head',(x,1.02,z+.40),(.24,.20,.26),stainless,.02)
        shaft(b,'EDM_wire',(x,1.05,z+.40),(x,1.72,z+.40),.006,iron)
        b.cyl('EDM_wire_spool',(x+.46,1.48,z-.90),.125,.12,iron,axis='z',n=18)
        b.cyl('EDM_takeup_drum',(x+.46,1.16,z-.90),.11,.12,iron,axis='z',n=16)
        pipe(b,'EDM_wire_guide',[(x+.46,1.48,z-.90),(x+.86,1.62,z-.90),
                                 (x+.86,1.68,z+.40),(x,1.72,z+.40)],.008,iron)
    moving(b,'WireHead',(x,1.65,z+.22),wire_head)


def g4_robot_and_guarding(b):
    base=(-.20,.90,.82)
    b.cyl('Robot_pedestal',(-.20,.58,.82),.34,.80,stainless,axis='y',n=lod_pick(b,24,16,10))
    box(b,'Robot_pedestal_sole',(-.20,.21,.82),(.86,.12,.86),iron,.035)
    def arm():
        # Folded parked pose sits south of the open CNC threshold. Link sum is
        # 1.55 m, leaving gripper/pallet allowance inside the 1.8 m rating.
        p0=Vector((-.20,.98,.82)); p1=Vector((-.20,1.62,1.02)); p2=Vector((.18,2.05,.76)); p3=Vector((.42,1.76,.58))
        for i,(a,c,r) in enumerate(((p0,p1,.13),(p1,p2,.11),(p2,p3,.085))):
            b.beam('Robot_link_%d'%i,tuple(a),tuple(c),r,robot_orange)
        for p,r in ((p0,.22),(p1,.18),(p2,.15),(p3,.11)):
            b.cyl('Robot_joint',tuple(p),r,.18,iron,axis='y',n=lod_pick(b,20,14,8))
        box(b,'Robot_two_jaw_gripper',tuple(p3),(.30,.16,.22),iron,.018)
        for dx in (-.16,.16):
            box(b,'Robot_gripper_jaw',(p3.x+dx,p3.y-.10,p3.z),(.06,.28,.08),iron,.008)
    moving(b,'RobotArm',base,arm)
    # Rack moved into the west bay; a shuttle exposes only the reachable handoff.
    box(b,'Pallet_rack_frame',(-3.02,1.04,1.30),(2.15,.14,.72),stainless,.015)
    for xx in (-3.95,-2.10):
        column(b,'Pallet_rack_post',xx,1.30,.18,1.58,.065,stainless)
    for y in (.70,1.42):
        box(b,'Pallet_rack_shelf',(-3.02,y,1.30),(2.15,.08,.72),stainless,.008)
    if b.lod!='far':
        for row,y in enumerate((.78,1.50)):
            for col in range(4 if b.lod=='near' else 2):
                xx=-3.76+col*.48*(2 if b.lod=='medium' else 1)
                box(b,'Pallet_fixture',(xx,y,1.30),(.38,.10,.38),iron,.01)
    # Glazing stops short of every port mouth; two wide transfer gaps remain.
    for x,z,sx,sz in ((-3.55,.72,.08,1.45),(-2.10,1.76,2.85,.08),(.20,1.76,1.20,.08)):
        if sx < sz:
            for zz in (z-sz/2,z+sz/2):
                box(b,'Guard_frame_post',(x,1.28,zz),(.08,2.05,.08),stainless,.012)
            for yy in (.295,2.265):
                box(b,'Guard_frame_rail',(x,yy,z),(.08,.08,sz),stainless,.012)
        else:
            for xx in (x-sx/2,x+sx/2):
                box(b,'Guard_frame_post',(xx,1.28,z),(.08,2.05,.08),stainless,.012)
            for yy in (.295,2.265):
                box(b,'Guard_frame_rail',(x,yy,z),(sx,.08,.08),stainless,.012)
        box(b,'Guard_glass',(x,1.28,z),(max(.025,sx-.035),1.78,max(.025,sz-.035)),glass,.004)
    for x,z in ((-3.55,-.10),(-3.55,1.55),(-1.62,1.76),(.82,1.76)):
        column(b,'Accent_06_Light_curtain',x,z,.18,2.05,.045,safety_yellow)
        b.cyl('Accent_06_Light_emitter',(x,1.25,z),.025,1.55,led_teal,axis='y',n=6)


def g4_fluids_chips_and_stack(b):
    # CNC soluble-coolant circuit from the only liquid port.
    coolant=port_back('coolant_in')
    pipe(b,'CNC_coolant_supply',[coolant,(-2,.65,2.45),(-1.15,.60,1.92),
                                 (.55,.60,-1.98),(-.25,.85,-1.55)],.055,stainless)
    open_tray(b,'CNC_coolant_tank',(.62,.62,-2.10),(1.55,.84,.82),stainless)
    box(b,'CNC_paper_filter',(.35,1.08,-2.10),(.66,.28,.62),stainless,.02)
    b.cyl('CNC_high_pressure_pump',(.92,1.22,-2.10),.18,.50,iron,axis='y',n=16)
    pipe(b,'CNC_pump_discharge',[(.92,1.22,-2.10),(.58,1.22,-1.86),
                                  (-.25,.85,-1.55)],.045,stainless)
    pipe(b,'CNC_coolant_return',[(-1.0,.45,-.15),(-.10,.42,-1.92),(.62,.42,-1.92)],.05,stainless)
    # EDM DI-water remains a visibly closed resin/filter loop.
    open_tray(b,'EDM_DI_tank',(3.25,.66,1.66),(1.12,.86,.78),stainless)
    for x in (3.02,3.34):
        b.cyl('EDM_resin_filter',(x,1.42,1.66),.13,.72,stainless,axis='y',n=16)
    pipe(b,'EDM_DI_supply',[(3.02,1.18,1.66),(2.72,1.05,1.20),(2.00,1.10,1.18)],.045,stainless)
    pipe(b,'EDM_DI_return',[(1.95,.72,1.52),(2.70,.55,1.95),(3.34,.72,1.66)],.045,stainless)
    box(b,'Shared_chiller',(2.62,1.00,-1.78),(.82,1.30,.72),cabinet_grey,.035)
    pipe(b,'CNC_chiller_heat_only',[(.62,.82,-2.10),(2.18,.88,-1.88)],.035,stainless)
    pipe(b,'EDM_chiller_heat_only',[(3.25,.82,1.66),(3.65,.86,-.85),(3.02,.88,-1.78)],.035,stainless)

    # CNC chip conveyor plus EDM residue press converge only after dewatering.
    def conveyor():
        b.beam('Chip_hinged_belt',(-.15,.48,-.05),(2.10,1.30,1.16),.34,stainless)
        b.cyl('Chip_drive_sprocket',(2.10,1.30,1.16),.16,.30,iron,axis='z',n=16)
    moving(b,'ChipConveyor',(2.10,1.30,1.16),conveyor)
    box(b,'Chip_briquetter',(2.52,.84,1.28),(.76,1.30,.66),stainless,.035)
    box(b,'EDM_residue_press',(3.45,.74,2.18),(.62,1.08,.52),stainless,.03)
    pipe(b,'EDM_contained_residue',[(3.25,1.20,1.72),(3.45,1.22,2.18),(2.64,1.24,2.34)],.11,stainless)
    frustum(b,'Solids_final_hopper',(2.34,1.34,2.26),(.34,.30),(.78,.64),.54,stainless,True)
    b.beam('CNC_briquette_closed_transfer',(2.48,1.28,1.56),(2.40,1.34,2.00),.22,stainless)
    b.beam('EDM_residue_final_transfer',(3.12,1.24,2.18),(2.66,1.34,2.26),.20,stainless)
    swarf=port_back('swarf_out')
    b.beam('Solids_downhill_chute',(2.34,1.18,2.34),swarf,.46,stainless)
    box(b,'Solids_slide_gate',(swarf[0],swarf[1]+.16,swarf[2]-.10),(.56,.11,.18),iron,.012)

    # Supported joined mist duct, 5.2 m cowl, 6.0 m light top; LED is 2.4 m.
    pipe(b,'Mist_CNC_branch',[(-.2,2.94,-1.55),(.80,3.18,-1.82),(3.00,3.18,-1.82)],.15,stainless)
    pipe(b,'Mist_EDM_branch',[(1.62,2.46,.72),(2.65,3.05,-.55),(3.00,3.18,-1.82)],.13,stainless)
    b.cyl('Mist_stack',(3.00,4.20,-1.82),.18,2.05,stainless,axis='y',n=lod_pick(b,24,16,10))
    b.cyl('Mist_stack_painted_shroud',(3.00,3.12,-1.82),.30,.46,blue,axis='y',n=lod_pick(b,20,14,8))
    b.cyl('Mist_cowl',(3.00,5.20,-1.82),.30,.18,stainless,axis='y',n=lod_pick(b,24,16,10))
    box(b,'Accent_07_LED_strip',(3.19,4.00,-1.82),(.035,2.40,.035),led_teal,.003)
    stack_light(b,'Accent_05_Stack_light',(3.00,5.2975,-1.82))


def g4_cabinets_and_cables(b):
    for i,x in enumerate((-3.72,-2.84,-1.96)):
        box(b,'Cabinet_row',(x,1.20,-2.28),(.74,2.00,.56),cabinet_grey,.035)
        for y in (.82,1.08,1.34):
            box(b,'Cabinet_louvre',(x,y,-1.99),(.48,.035,.025),iron,.002)
    striped_cable(b,'Accent_01_Robot_power',[(-3.40,.35,-2.48),(-1.20,.30,-2.25),(-.20,.40,.82)],.028)
    striped_cable(b,'Accent_02_CNC_power',[(-2.84,.40,-2.00),(-2.45,.60,-1.55)],.028)
    striped_cable(b,'Accent_03_EDM_power',[(-1.96,.40,-2.00),(.55,.32,-2.35),(1.62,.55,.20)],.028)
    striped_cable(b,'Accent_04_Transfer_power',[(-3.72,.40,-2.00),(-3.72,.32,.38),(-2.54,.52,.38)],.024)


def build_g4(b):
    g4_pad_and_transfers(b)
    g4_cnc(b)
    g4_edm(b)
    g4_robot_and_guarding(b)
    g4_fluids_chips_and_stack(b)
    g4_cabinets_and_cables(b)


def build(b):
    if SPEC['id'] == 'machine_tool_g1':
        build_g1(b)
        return
    if SPEC['id'] == 'machine_tool_g2':
        build_g2(b)
        return
    if SPEC['id'] == 'machine_tool_g3':
        build_g3(b)
        return
    if SPEC['id'] == 'machine_tool_g4':
        build_g4(b)
        return
    raise AssertionError('Fresh Dream geometry is not authored yet for ' + SPEC['id'])


PIVOTS.clear()
try:
    export_candidate(build, port_markers(), omit_prefixes=('Internal_', 'Envelope_'))
except AssertionError:
    for lod in ('near','medium','far'):
        count=0
        for ob in scene.objects:
            if ob.type=='MESH' and ob.name.endswith('_'+lod):
                ob.data.calc_loop_triangles();count+=len(ob.data.loop_triangles)
        print('FAILED_BUILD_LOD_TRIANGLES',lod,count)
    raise
