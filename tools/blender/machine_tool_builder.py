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
    return surface(b,name,pts,faces,material,True)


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



# G2 direct reference build. G1 is frozen at the user-approved g1-08 geometry.
def e_turn(b,name,center,axis,profile,material):
    # Revolved profile gives cast collars and stepped pedestals genuine silhouette.
    c=Vector(center);u,v=circle_frame(axis);a0=AXES[axis];n=lod_pick(b,16,10,6)
    pts=[tuple(c+a0*t+(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))*r)
         for t,r in profile for i in range(n)]
    faces=[tuple(range(n-1,-1,-1)),tuple((len(profile)-1)*n+i for i in range(n))]
    for j in range(len(profile)-1):
        for i in range(n):faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    return surface(b,name,pts,faces,material,True)


def e_arc(b, name, center, axis, inner, outer, width, start, end,
              material=blue):
    """Rectangular-section cylindrical segment used for honest curved guards."""
    count = lod_pick(b, 10, 6, 4)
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


def e_box(b,name,p,size,material=iron,bevel=.018):
    return box(b,name,p,size,material,bevel if bevel>=.020 else 0)


def e_pipe(b,name,points,r,m=None,bend=None,sides=None):
    path=rounded_path(points,max(r*2.5,.10) if bend is None else bend,lod_pick(b,3,1,1))
    return lean_tube(b,name,path,r,min(sides or 6,lod_pick(b,8,6,4)),m or iron)


def e_wheel(b,name,p,axis,r,material=iron):
    annulus(b,name+'_rim',p,axis,r*.82,r,.035,material,n=lod_pick(b,20,12,8))
    b.cyl(name+'_hub',p,r*.24,.07,material,axis=axis,n=lod_pick(b,12,8,6))
    for q in circle_points(p,axis,r*.86,3):shaft(b,name+'_spoke',p,q,.014,material)


def e_pulley(b,name,p,r,width=.18):
    if b.lod=='far':
        b.cyl(name+'_disc',p,r,width,iron,axis='x',n=8);return
    annulus(b,name+'_rim',p,'x',r-.045,r,width,iron,n=lod_pick(b,18,10,8))
    b.cyl(name+'_hub',p,.075,width+.025,iron,axis='x',n=lod_pick(b,14,10,6))
    for q in circle_points(p,'x',r-.025,4):shaft(b,name+'_spoke',p,q,.025,iron)


def e_belt(b,name,top,rt,low,rl,width=.15):
    # Two parallel exposed leather spans; backing plate follows the rear tangent.
    belt(b,name+'_belt',top,rt,low,rl,'x',width,.012,LEATHER,segments=lod_pick(b,12,7,4))
    delta=Vector(low)-Vector(top);length=delta.length
    t=math.atan2(delta.z,delta.y)+math.pi/2-math.asin((rt-rl)/length)
    n=Vector((0,math.cos(t),math.sin(t)));v=(Vector(top)-Vector(low)).normalized()
    p=Vector(low)+n*(rl+.112)+v*.16;q=Vector(top)+n*(rt+.112)-v*.16
    side=Vector((width/2+.05,0,0))
    surface(b,name+'_back_guard',[tuple(p-side),tuple(q-side),tuple(q+side),tuple(p+side)],[(0,1,2,3)],blue)
    # Upper crown and lower return shell each end before the departing tangents.
    base=math.atan2(delta.z,delta.y)
    e_arc(b,name+'_upper_hood',top,'x',rt+.065,rt+.09,width+.13,base+math.pi-.47*math.pi,base+math.pi+.47*math.pi,blue)
    e_arc(b,name+'_lower_hood',low,'x',rl+.065,rl+.09,width+.13,base-.43*math.pi,base+.43*math.pi,blue)


def e_mill(b):
    before=set(b.col.objects)
    x=-.40;z=.30
    e_box(b,'Hero_Mill_plinth',(x,.46,-.24),(1.40,.32,1.70),concrete,.025)
    e_box(b,'Hero_Mill_sole',(x,.64,-.25),(1.18,.08,1.36),iron,.025)
    # Flared cast column, narrow neck and projecting shoulders, with visible front relief.
    d_profile(b,'Hero_Mill_column',x-.46,x+.46,[(.68,-.93),(.68,.13),(.87,.13),(1.24,-.16),(2.47,-.22),(2.60,-.36),(2.60,-.76),(2.42,-.90)],blue)
    e_box(b,'Hero_Column_front_inset',(x,1.83,-.176),(.61,.78,.025),iron,.025)
    for xx in (x-.34,x+.34):e_box(b,'Hero_Column_vertical_way',(xx,1.11,-.02),(.10,.82,.15),iron,.01)
    d_profile(b,'Hero_Knee_cast',x-.35,x+.35,[(.69,-.08),(.69,.26),(.84,.66),(.92,.66),(.92,-.11)],MACHINE)
    b.cyl('Hero_Knee_elevating_screw',(x,.765,.43),.055,.17,iron,n=12)
    e_box(b,'Hero_Saddle',(x,.95,z),(.80,.065,.48),iron,.014)
    for zz in (z-.075,z+.075):e_box(b,'Hero_Table_way',(x,.996,zz),(.76,.025,.055),iron,0)
    shaft(b,'Hero_Table_feed_screw',(x-.60,.969,z+.18),(x+.60,.969,z+.18),.023,iron)
    e_wheel(b,'Hero_Knee_wheel',(x-.42,.90,z+.36),'z',.145)
    def table():
        e_box(b,'Hero_Table_bed',(x,1.028,z),(1.30,.035,.28),iron,.006)
        # Actual slots between rails, not black strips painted onto a solid table.
        for zz in (z-.108,z-.036,z+.036,z+.108):e_box(b,'Hero_Table_Trail',(x,1.058,zz),(1.30,.025,.053),iron,.004)
        # Narrow indexed fixtures leave the complete 0.90 m travel clear of the cutter.
        for xx in (x-.57,x+.57):e_box(b,'Hero_Fixture_foot',(xx,1.086,z),(.14,.03,.27),MACHINE,.005)
        annulus(b,'Hero_Dividing_head',(x-.57,1.215,z),'x',.046,.108,.10,MACHINE,n=lod_pick(b,24,14,8))
        e_box(b,'Hero_Dividing_pedestal',(x-.57,1.143,z),(.11,.09,.18),MACHINE,.012)
        shaft(b,'Hero_Index_spindle',(x-.64,1.215,z),(x-.52,1.215,z),.038,iron)
        annulus(b,'Hero_Index_plate',(x-.637,1.215,z),'x',.04,.102,.015,iron,n=lod_pick(b,24,14,8))
        if b.lod=='near':
            for q in circle_points((x-.647,1.215,z),'x',.075,8):b.cyl('Hero_Index_hole',q,.009,.003,dark,axis='x',n=6)
        e_box(b,'Hero_Tailstock_pedestal',(x+.57,1.15,z),(.12,.105,.16),MACHINE,.015)
        annulus(b,'Hero_Tailstock_bore',(x+.57,1.215,z),'x',.034,.085,.12,MACHINE,n=lod_pick(b,20,12,8))
        shaft(b,'Hero_Tailstock_quill',(x+.52,1.215,z),(x+.66,1.215,z),.029,iron)
        shaft(b,'Hero_Mill_workpiece',(x-.52,1.215,z),(x+.52,1.215,z),.055,iron)
        e_wheel(b,'Hero_Table_wheel',(x-.75,1.035,z),'x',.12)
    moving(b,'MillTable',(x,1.05,z),table)
    # Twin yokes run from the overarm to genuinely bored arbor bearings.
    e_box(b,'Hero_Overarm_bridge',(x,2.24,-.045),(1.12,.20,.79),MACHINE,.035)
    shaft(b,'Hero_Overarm_bar',(x-.58,2.26,z),(x+.58,2.26,z),.08,iron)
    for xx in (x-.48,x+.48):
        e_box(b,'Hero_Arbor_yoke',(xx,1.92,z),(.115,.58,.14),MACHINE,.012)
        annulus(b,'Hero_Arbor_bearing',(xx,1.45,z),'x',.063,.105,.12,iron,n=lod_pick(b,24,14,8))
        e_box(b,'Hero_Yoke_neck',(xx,1.58,z),(.10,.12,.10),MACHINE,.01)
    def arbor():
        shaft(b,'Hero_Arbor_shaft',(x-.59,1.45,z),(x+.60,1.45,z),.05,iron)
        b.cyl('Hero_Cutter_core',(x,1.45,z),.186,.08,iron,axis='x',n=lod_pick(b,24,16,8))
        for i in range(lod_pick(b,18,12,8)):
            t=i*math.tau/lod_pick(b,18,12,8)
            cy=1.45+.189*math.cos(t);cz=z+.189*math.sin(t)
            yz=[(cy+dr*math.cos(t)-dt*math.sin(t),cz+dr*math.sin(t)+dt*math.cos(t)) for dr,dt in ((-.017,-.015),(.017,-.015),(.017,.015),(-.017,.015))]
            d_profile(b,'Hero_Cutter_tooth',x-.043,x+.043,yz,iron)
        for xx in (x-.19,x+.19):b.cyl('Hero_Arbor_spacer',(xx,1.45,z),.067,.22,iron,axis='x',n=lod_pick(b,18,12,8))
    moving(b,'MillArbor',(x,1.45,z),arbor)
    e_arc(b,'Mill_cutter_guard',(x,1.45,z),'x',.245,.273,.31,-.42*math.pi,.43*math.pi,blue)
    for xx in (x-.18,x+.18):e_box(b,'Mill_guard_stay',(xx,1.925,z-.10),(.035,.62,.035),iron,0)
    # Grounded side transmission, axle bored through its casing; primary drive is still mechanical.
    drive=e_box(b,'Mill_drive_case',(-.90,1.55,-.40),(.16,.46,.58),MACHINE,.03)
    bore(b,drive,(-.90,1.55,-.40),.065,.35,'x')
    shaft(b,'Mill_drive_axle',(-1.42,1.55,-.40),(-.78,1.55,-.40),.05,iron)
    for i,r in enumerate((.23,.19,.15)):
        b.cyl('Mill_cone_step',(-1.12-i*.105,1.55,-.40),r,.092,iron,axis='x',n=lod_pick(b,24,14,8))
    e_box(b,'Accent_01_Junction_box',(x-.48,1.35,-.72),(.16,.30,.25),cabinet_grey,.015)
    d_fasteners(b,'Hero_Mill_anchor',[(xx,.69,zz) for xx in (x-.51,x+.51) for zz in (-.80,.30)])

    # G2 review: a visibly heavier mill, 1.82 m table and 3.175 m cast-column top.
    # Scale the complete bored assembly coherently; equal Y/Z scale preserves
    # circular arbor bearings and rotary clearances. Ground datum stays at .30 m.
    from mathutils import Matrix
    transform=Matrix.Translation(Vector((-.65,-.30,.30))) @ Matrix.Diagonal((1.40,1.25,1.25,1.0)) @ Matrix.Translation(Vector((.40,.30,-.30)))
    bpy.context.view_layer.update()
    for ob in set(b.col.objects)-before:
        ob.data.transform(transform @ ob.matrix_world)
        ob.matrix_world=Matrix.Identity(4)
    for group in ('MillTable','MillArbor'):
        p=transform @ Vector(xyz(PIVOTS[group]));PIVOTS[group]=(p.x,p.z,-p.y)


def e_shaper(b):
    x=1.50;z=.62
    e_box(b,'Shaper_plinth',(x,.41,z),(1.80,.22,1.08),concrete,.025)
    e_box(b,'Shaper_sole',(x,.55,z),(1.68,.06,.96),iron,.02)
    d_profile(b,'Shaper_cast_body',x-.74,x+.70,[(.58,z-.43),(.58,z+.43),(.75,z+.40),(1.05,z+.28),(1.11,z+.23),(1.11,z-.28)],MACHINE)
    for zz in (z-.225,z+.225):e_box(b,'Shaper_ram_guide',(x,1.23,zz),(1.35,.24,.08),iron,.008)
    e_box(b,'Shaper_rear_crossway',(x-.60,1.105,z),(.10,.035,.36),iron,.006)
    # Ram slides in an open guide channel; no solid block occupies its stroke.
    def ram():
        e_box(b,'Shaper_ram',(x+.12,1.25,z),(1.74,.21,.30),iron,.022)
        e_box(b,'Shaper_clapper',(x+1.10,1.24,z),(.14,.20,.20),MACHINE,.02)
        b.cyl('Shaper_clapper_pin',(x+1.10,1.25,z),.035,.24,iron,axis='z',n=12)
        e_box(b,'Shaper_tool',(x+1.13,1.087,z),(.028,.095,.03),iron,.002)
    moving(b,'ShaperRam',(x,1.25,z),ram)
    tx=x+1.19
    e_box(b,'Shaper_table_leg',(tx,.60,z),(.22,.60,.28),MACHINE,.018)
    e_box(b,'Shaper_cross_slide',(tx,.90,z),(.62,.10,.60),iron,.015)
    e_box(b,'Shaper_table',(tx,.973,z),(.60,.044,.53),iron,.008)
    e_box(b,'Shaper_vice_base',(tx,1.010,z),(.47,.03,.39),MACHINE,.008)
    for zz in (z-.15,z+.15):e_box(b,'Shaper_vice_jaw',(tx,1.060,zz),(.46,.072,.065),iron,.006)
    e_box(b,'Shaper_workpiece',(tx,1.047,z),(.40,.042,.15),iron,.004)
    e_wheel(b,'Shaper_feed_wheel',(tx, .89,z+.38),'z',.13)
    # Belt pulley on the west side, clear of the moving ram and machine casing.
    annulus(b,'Shaper_drive_bearing',(.745,.85,-.20),'x',.063,.15,.07,iron,n=lod_pick(b,24,14,8))
    annulus(b,'Shaper_rear_transmission',(.875,.85,-.20),'x',.067,.14,.25,MACHINE,n=lod_pick(b,16,10,6))
    e_box(b,'Shaper_rear_bracket',(.97,.68,.04),(.17,.08,.62),MACHINE,0)
    shaft(b,'Shaper_drive_axle',(.45,.85,-.20),(.99,.85,-.20),.05,iron)
    e_pulley(b,'Shaper_drive',(.58,.85,-.20),.23,.18)
    e_box(b,'Shaper_access_cover',(x,.82,z+.41),(.77,.34,.025),iron,.02)
    d_fasteners(b,'Shaper_cover_bolt',[(xx,yy,z+.43) for xx in (x-.32,x+.32) for yy in (.70,.94)],axis='z')
    # Bench stays south of the ram/tool envelope.
    e_box(b,'Vice_bench_top',(.60,.93,1.91),(1.85,.10,.65),iron,.015)
    for xx in (-.23,1.43):
        for zz in (1.66,2.16):e_box(b,'Vice_bench_leg',(xx,.60,zz),(.065,.60,.065),iron,.006)
    e_box(b,'Vice_bench_shelf',(.60,.48,1.91),(1.73,.055,.58),wood,.005)
    for xx in (.05,.93):
        e_box(b,'Bench_vice_base',(xx,1.014,1.91),(.30,.065,.25),MACHINE,.01)
        for zz in (1.83,2.00):e_box(b,'Bench_vice_jaw',(xx,1.108,zz),(.26,.12,.06),iron,.008)
        shaft(b,'Bench_vice_screw',(xx,1.06,1.77),(xx,1.06,2.19),.024,iron)
        shaft(b,'Bench_vice_handle',(xx-.10,1.06,2.18),(xx+.10,1.06,2.18),.012,iron)


def e_line(b):
    z=-2.12;y=3.30
    for x in (-3.40,2.60):
        e_box(b,'Line_post_foot',(x,.345,z),(.46,.09,.46),iron,.02)
        e_turn(b,'Line_cast_post',(x,0,z),'y',[(.39,.18),(.49,.18),(.58,.11),(3.08,.095),(3.18,.14)],iron)
        annulus(b,'Line_bearing',(x,y,z),'x',.066,.145,.23,MACHINE,n=lod_pick(b,24,14,8))
        e_box(b,'Line_bearing_cap',(x,3.44,z),(.27,.05,.23),iron,.008)
    def line():
        shaft(b,'Line_main',(-3.60,y,z),(2.78,y,z),.055,iron)
        for x,r in ((-1.918,.29),(.32,.29)) :e_pulley(b,'Line_drive_pulley',(x,y,z),r)
    moving(b,'LineShaft',(0,y,z),line)
    # Fast and loose pulleys occupy different X planes; their two belts never share a rim.
    for label,x,low in [('Mill',-1.658,(-1.658,1.8625,-.575)),('Shaper',.58,(.58,.85,-.20))]:
        cz=-1.97 if label=='Mill' else -1.50
        top=(x-.26,y,z);counter=(x-.26,2.60,cz);lowercounter=(x,2.60,cz)
        for xx in (x-.49,x+.23):
            e_box(b,label+'_counter_post',(xx,1.40,cz),(.055,2.20,.065),iron,.005)
            annulus(b,label+'_counter_bearing',(xx,2.60,cz),'x',.057,.09,.07,iron,n=lod_pick(b,18,12,8))
        shaft(b,label+'_countershaft',(x-.55,2.60,cz),(x+.29,2.60,cz),.043,iron)
        for xx in (x-.26,x):e_pulley(b,label+'_counter_pulley',(xx,2.60,cz),.22)
        e_belt(b,label+'_upper',top,.29,counter,.22)
        e_belt(b,label+'_lower',lowercounter,.22,low,.2875 if label=='Mill' else .23,width=.080 if label=='Mill' else .15)
        e_pipe(b,label+'_striking_fork',[(x+.16,2.62,cz),(x+.27,2.43,cz-.17),(x+.27,1.30,cz-.17)],.015,iron,sides=6)
        shaft(b,label+'_striking_grip',(x+.27,1.30,cz-.17),(x+.43,1.30,cz-.17),.020,iron)
    # Direct right-angle pair at each end of the vertical line-shaft input.
    shaft(b,'Power_input',port_back('mechanical_in'),(0,1.05,z),.05,iron)
    shaft(b,'Power_vertical',(0,1.05,z),(0,y,z),.042,iron)
    e_box(b,'Power_drive_pedestal',(0,.65,z),(.42,.70,.40),MACHINE,.02)
    for yy in (1.05,y):
        ob=e_box(b,'Power_bevel_case',(0,yy,z),(.29,.29,.29),MACHINE,.022)
        bore(b,ob,(0,yy,z),.062,.50,'y');bore(b,ob,(0,yy,z),.067,.50,'z' if yy<2 else 'x')
    for yy in (1.70,2.50):
        annulus(b,'Power_riser_bearing',(0,yy,z),'y',.048,.087,.08,iron,n=12)
        e_box(b,'Power_riser_bracket',(0,yy,z+.16),(.13,.07,.22),iron,.005)
    e_box(b,'Power_riser_support',(0,1.82,z+.27),(.07,2.91,.07),iron,.005)


def e_lamp(b,label,p,end):
    height=2.88 if label=='Mill' else 2.64
    pts=[p,(p[0],height,p[2]),(end[0],height,end[2]),end]
    e_pipe(b,'Lamp_'+label+'_swan',pts,.020,iron,sides=lod_pick(b,8,6,4))
    e_pipe(b,'Accent_02_'+label+'_cable',[(p[0]+.045,p[1],p[2]),(p[0]+.045,height+.035,p[2]),(end[0]+.035,height+.035,end[2]),(end[0]+.035,end[1],end[2])],.017,cable_black,sides=6)
    e_turn(b,'Lamp_'+label+'_shade',end,'y',[(-.09,.17),(-.07,.17),(.02,.09),(.13,.05),(.19,.05)],MACHINE)
    b.cyl('Lamp_'+label+'_lens',(end[0],end[1]-.096,end[2]),.145,.008,refractory,n=lod_pick(b,20,12,8))


def e_services(b):
    tx,tz=-2.30,-1.25
    open_tray(b,'Coolant_tank',(tx,.61,tz),(1.12,.62,.64),iron,.025)
    e_box(b,'Coolant_tank_lid',(tx,.93,tz),(1.10,.035,.61),iron,.006)
    e_box(b,'Coolant_access_lid',(tx-.26,.959,tz),(.43,.02,.51),iron,.006)
    pump=(tx+.30,1.18,tz)
    e_turn(b,'Pump_motor',pump,'y',[(-.22,.10),(-.16,.105),(.15,.105),(.21,.075)],iron)
    for i in range(lod_pick(b,10,6,4)):
        t=i*math.tau/lod_pick(b,10,6,4)
        e_box(b,'Pump_motor_fin',(pump[0]+.103*math.cos(t),1.19,pump[2]+.103*math.sin(t)),(.026,.28,.026),iron,0)
    b.cyl('Pump_fan_cap',(pump[0],1.405,pump[2]),.115,.04,iron,n=16)
    e_arc(b,'Pump_coupling_guard',(pump[0],1.0,pump[2]),'y',.115,.145,.10,0,math.pi,blue)
    e_pipe(b,'Coolant_inlet',[port_back('coolant_in'),(-2,.65,2.34),(-2.32,.45,1.15),(-2.32,.45,-1.10),(tx-.35,.68,tz)],.038,iron,sides=8)
    e_pipe(b,'Mill_flood_feed',[(tx+.25,1.04,tz),(-1.82,1.07,-1.01),(-1.82,2.15,.01),(-1.03,2.275,.24),(-.86,1.99,.30)],.023,iron,sides=lod_pick(b,8,6,4))
    e_pipe(b,'Shaper_flood_feed',[(tx+.25,1.02,tz),(-1.1,.39,-1.09),(2.92,.39,-1.09),(2.92,1.43,.78),(2.83,1.20,.78)],.022,iron,sides=lod_pick(b,8,6,4))
    open_tray(b,'Mill_chip_tray',(-.65,.44,.53),(2.072,.1875,1.1375),iron,.025)
    open_tray(b,'Shaper_chip_tray',(2.58,.43,.68),(.77,.16,.82),iron,.025)
    e_pipe(b,'Mill_liquid_return',[(-.85,.43,.88),(-1.11,.36,1.03),(-1.12,.36,-1.11),(tx,.42,tz)],.022,iron,sides=6)
    e_pipe(b,'Shaper_liquid_return',[(2.82,.43,.97),(3.05,.35,1.07),(3.05,.35,-1.02),(-1.22,.35,-1.02),(tx,.42,tz)],.022,iron,sides=6)
    # Covered chip transfer feeds a positively driven inclined drag lift.
    b.beam('Mill_chip_transfer',(.10,.44,.70),(1.75,.44,1.34),.19,iron)
    b.beam('Shaper_chip_transfer',(2.62,.43,1.00),(2.15,.44,1.34),.19,iron)
    p=Vector((2.10,.45,1.35));q=Vector((2.10,1.32,2.22));side=Vector((.22,0,0));up=Vector((0,.707,-.707))
    surface(b,'Chip_lift_floor',[tuple(p-side),tuple(q-side),tuple(q+side),tuple(p+side)],[(0,1,2,3)],iron)
    for s in (-1,1):surface(b,'Chip_lift_side',[tuple(p+side*s),tuple(q+side*s),tuple(q+side*s+up*.20),tuple(p+side*s+up*.20)],[(0,1,2,3)],iron)
    for i in range(lod_pick(b,6,4,2)):
        c=p+(q-p)*(i+.4)/lod_pick(b,6,4,2)+up*.04
        b.beam('Chip_drag_flight',tuple(c-side*.85),tuple(c+side*.85),.025,iron)
    for zz,yy in ((1.62,.72),(2.12,1.22)):
        for xx in (1.90,2.30):e_box(b,'Chip_lift_leg',(xx,(yy+.30)/2,zz),(.06,yy-.30,.06),iron,.004)
    # Guarded mechanical drive for the swarf lift.
    # The brief requires shaft power, so take it off the shaper axle via a supported bevel shaft.
    shaft(b,'Chip_drive_input',(.58,.85,-.20),(.58,.85,1.17),.028,iron)
    for zz in (-.20,1.17):e_box(b,'Chip_drive_bevel',(.58,.85,zz),(.16,.16,.16),iron,.015)
    shaft(b,'Chip_drive_cross',(.58,.85,1.17),(2.10,.85,1.17),.028,iron)
    for xx in (1.10,1.78):
        annulus(b,'Chip_drive_bearing',(xx,.85,1.17),'x',.033,.063,.07,iron,n=12)
        e_box(b,'Chip_drive_stand',(xx,.56,1.17),(.07,.52,.10),iron,.005)
    e_box(b,'Chip_lift_drive',(2.10,.94,1.29),(.25,.25,.24),iron,.02)
    # Open-bottom elevated hopper and hollow covered final outlet, matching fixed port height.
    points=[(1.85,1.05,2.08),(2.35,1.05,2.08),(2.35,1.05,2.41),(1.85,1.05,2.41),
            (1.73,1.43,1.93),(2.47,1.43,1.93),(2.47,1.43,2.52),(1.73,1.43,2.52)]
    surface(b,'Chip_hopper',points,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],iron)
    o=Vector(port_back('swarf_out'));end=[(o.x-.22,o.y+.19,o.z),(o.x+.22,o.y+.19,o.z),(o.x+.22,o.y-.19,o.z),(o.x-.22,o.y-.19,o.z)]
    surface(b,'Chip_outlet',points[:4]+end,[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],iron)
    for xx in (1.75,2.43):e_box(b,'Chip_hopper_leg',(xx,.84,2.27),(.065,1.08,.065),iron,.006)
    e_box(b,'Chip_slide_gate',(2.1,1.12,2.51),(.65,.055,.10),iron,.005)
    # Three real cable circuits, bundled along supported trays and cleated drops.
    paths=[('01_Pump',[(tx+.40,1.18,tz),(tx+.50,.53,tz),(-1.46,.53,-1.03),(-1.43,1.6125,-.975)]),
           ('02_Lights',[(-1.43,1.6125,-.975),(-1.46,2.63,-1.03),(-1.55,2.63,-.15),(-1.55,2.10,-.15)]),
           ('02_Shaper_supply',[(1.52,1.02,.10),(1.52,1.74,.10)]),
           ('03_Grinder',[(-1.43,1.6125,-.975),(-1.55,.36,-1.59),(-2.5,.36,-2.50),(-3.90,.36,-2.50),(-3.90,1.15,-1.04)])]
    for label,pts in paths:
        for dx in (-.026,.026):e_pipe(b,'Accent_'+label+'_cable',[(p[0]+dx,p[1],p[2]) for p in pts],.023,cable_black,sides=6)
    e_box(b,'Lamp_Mill_mount',(-1.42,2.10,-.15),(.30,.07,.09),iron,0)
    e_lamp(b,'Mill',(-1.55,2.10,-.15),(-1.55,2.43,.95))
    e_box(b,'Lamp_Shaper_mount',(1.52,1.065,.18),(.12,.07,.22),iron,0)
    e_lamp(b,'Shaper',(1.52,1.10,.11),(2.45,2.22,.87))
    if b.lod!='far':
        for i in range(lod_pick(b,15,8,4)):
            e_box(b,'Drain_grating',(-1.00+i*.16,.314,1.43),(.038,.024,.32),iron,0)


def e_furniture(b):
    # Open steel cabinet/rack instead of a closed featureless box.
    x,z=-2.92,-1.92
    for xx in (x-.65,x+.65):
        for zz in (z-.24,z+.24):e_box(b,'Arbor_rack_post',(xx,1.15,zz),(.055,1.70,.055),iron,.004)
    for y in (.39,.82,1.26,1.79):e_box(b,'Arbor_rack_shelf',(x,y,z),(1.35,.045,.51),iron,.004)
    e_box(b,'Arbor_rack_back',(x,1.10,z-.255),(1.36,1.47,.028),iron,.004)
    if b.lod!='far':
        for i in range(lod_pick(b,6,4,2)):
            xx=x-.51+i*1.02/(lod_pick(b,6,4,2)-1)
            shaft(b,'Rack_arbor',(xx,1.29,z),(xx,1.70,z),.023,iron)
            b.cyl('Rack_arbor_collar',(xx,1.38,z),.055,.09,iron,n=12)
            annulus(b,'Rack_cutter',(xx,.90,z),'y',.028,.075,.10,iron,n=lod_pick(b,14,10,6))
    gx,gz=-3.90,-1.03
    e_box(b,'Grinder_foot',(gx,.34,gz),(.68,.08,.55),iron,.018)
    d_profile(b,'Grinder_pedestal',gx-.24,gx+.24,[(.38,gz-.23),(.38,gz+.23),(1.16,gz+.18),(1.23,gz+.11),(1.23,gz-.15)],MACHINE)
    shaft(b,'Grinder_axle',(gx-.33,1.28,gz),(gx+.33,1.28,gz),.045,iron)
    b.cyl('Grinder_motor',(gx,1.28,gz),.145,.40,iron,axis='x',n=lod_pick(b,24,14,8))
    b.cyl('Grinder_stone',(gx+.28,1.28,gz),.15,.07,refractory,axis='x',n=lod_pick(b,24,14,6))
    e_arc(b,'Grinder_guard',(gx+.28,1.28,gz),'x',.18,.205,.13,-.48*math.pi,.30*math.pi,blue)
    e_box(b,'Grinder_tooth_rest',(gx+.28,1.15,gz+.17),(.21,.035,.14),iron,.005)
    # Fabricated stillage with mesh-like open sides and tray parts.
    sx,sz=3.61,.92
    e_box(b,'Stillage_floor',(sx,.39,sz),(1.08,.07,.74),iron,.006)
    for xx in (sx-.52,sx+.52):
        for zz in (sz-.35,sz+.35):e_box(b,'Stillage_post',(xx,.70,zz),(.045,.72,.045),iron,.004)
    for yy in (.57,.84,1.02):
        for zz in (sz-.35,sz+.35):e_box(b,'Stillage_rail',(sx,yy,zz),(1.08,.025,.025),iron,0)
    for xx in (sx-.3,sx,sx+.3):annulus(b,'Stillage_gear_blank',(xx,.48,sz),'y',.04,.10,.10,iron,n=lod_pick(b,16,10,6))


def e_jib(b):
    x,z=.25,-1.62
    e_box(b,'Jib_grouted_base',(x,.40,z),(.73,.20,.73),concrete,.02)
    e_box(b,'Jib_footplate',(x,.53,z),(.64,.07,.64),iron,.018)
    e_turn(b,'Jib_post',(x,0,z),'y',[(.57,.23),(.70,.23),(.86,.13),(4.32,.115),(4.42,.15)],iron)
    d_fasteners(b,'Jib_anchor',[(dx,.585,z+dz) for dx in (-.23,.23) for dz in (-.23,.23)],radius=.025)
    for yy in (3.78,4.25):annulus(b,'Jib_collar',(x,yy,z),'y',.125,.19,.15,iron,n=lod_pick(b,24,14,8))
    def arm():
        # I-section arm rests east-south-east, above the machines; trolley and hoist remain independent source pieces.
        origin=Vector((x,4.05,z));v=Vector((.84,0,.543)).normalized();a=origin+v*.23;end=origin+v*3.50;side=Vector((-v.z,0,v.x))
        annulus(b,'Jib_rotating_hub',(x,4.02,z),'y',.155,.235,.22,iron,n=lod_pick(b,20,12,8))
        annulus(b,'Jib_stay_hub',(x,4.39,z),'y',.165,.205,.08,iron,n=lod_pick(b,20,12,8))
        web=[tuple(p+side*w+Vector((0,h,0))) for p in (a,end) for h,w in ((-.10,-.02),(-.10,.02),(.10,.02),(.10,-.02))]
        surface(b,'Jib_I_web',web,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],iron)
        for yy in (-.10,.10):
            surface(b,'Jib_I_flange',[tuple(a+side*.12+Vector((0,yy,0))),tuple(end+side*.12+Vector((0,yy,0))),tuple(end-side*.12+Vector((0,yy,0))),tuple(a-side*.12+Vector((0,yy,0)))],[(0,1,2,3)],iron)
        b.beam('Jib_stay',tuple(origin+v*.195+Vector((0,.32,0))),tuple(origin+v*2.55),.048,iron)
        def track_box(name,c,length,height,width):
            pts=[tuple(c+v*along+side*across+Vector((0,yy,0))) for along in (-length/2,length/2) for yy,across in ((-height/2,-width/2),(-height/2,width/2),(height/2,width/2),(height/2,-width/2))]
            return surface(b,name,pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],iron)
        for t in (.33,3.48):track_box('Jib_stop',origin+v*t,.04,.30,.30)
        c=origin+v*2.64
        track_box('Jib_trolley',c-Vector((0,.23,0)),.18,.16,.28)
        for dx in (-.10,.10):
            centre=c+side*dx-Vector((0,.17,0))
            shaft(b,'Jib_trolley_wheel',tuple(centre-side*.0225),tuple(centre+side*.0225),.07,iron)
        hc=c-Vector((0,.38,0))
        b.cyl('Jib_chain_block',tuple(hc),.14,.14,iron,axis='z',n=lod_pick(b,20,12,8))
        # Compact raised hook in the parked pose; operating hoist height is a separate future animation channel.
        for dx in (-.045,.045):shaft(b,'Jib_load_chain',tuple(hc+side*dx),tuple(hc+side*dx-Vector((0,.62,0))),.010,iron)
        hook=hc-Vector((0,.73,0));e_arc(b,'Jib_hook',tuple(hook),'z',.055,.085,.032,-.9*math.pi,.65*math.pi,iron)
    moving(b,'JibArm',(x,4.05,z),arm)


def build_g2(b):
    b.n=lod_pick(b,12,8,6)
    e_box(b,'Pad_concrete',(0,.15,0),(9.6,.30,5.60),concrete,.03)
    d_roller(b,'Stock_in',port_back('stock_in')[0],-2.55)
    d_roller(b,'Product_out',3.06,port_back('product_out')[0])
    e_mill(b);e_shaper(b);e_line(b);e_services(b);e_furniture(b);e_jib(b)
    omitted=[]
    if b.lod!='near':omitted+=['Hero_Index_hole','Hero_Mill_anchor','Shaper_cover_bolt','Rack_cutter','Stillage_gear_blank','Pump_motor_fin','Jib_anchor','Mill_liquid_return','Shaper_liquid_return','Rack_arbor','Hero_Index_plate','Hero_Table_wheel','Hero_Knee_wheel','Shaper_feed_wheel','Grinder_axle','Chip_drive_bearing','Hero_Arbor_spacer','Mill_striking','Shaper_striking','Jib_trolley_wheel']
    if b.lod=='far':omitted+=['Accent_02_Shaper_supply','Hero_Knee_wheel','Hero_Table_wheel','Shaper_feed_wheel','Bench_vice_handle','Drain_grating','Rack_arbor','Mill_liquid_return','Shaper_liquid_return','Chip_drag_flight','Jib_trolley_wheel','Chip_drive_bearing','Chip_drive_stand','Hero_Index_plate','Grinder_tooth_rest','Bench_vice_screw','Lamp_Mill_lens','Lamp_Shaper_lens','Mill_striking','Shaper_striking','Stillage_rail','Hero_Table_feed_screw','Hero_Arbor_spacer','Mill_cone_step.002','Mill_flood_feed','Shaper_flood_feed','Chip_drive_cross','Chip_drive_input','Chip_drive_bevel','Grinder_axle','Hero_Tailstock_quill','Hero_Index_spindle','Coolant_access_lid','Hero_Table_Trail','Power_riser_bearing','Power_riser_bracket','Pump_fan_cap','Bench_vice_jaw','Mill_guard_stay']
    for ob in list(b.col.objects):
        if ob.name.startswith(tuple(omitted)):bpy.data.objects.remove(ob,do_unlink=True);continue
        if ob.type=='MESH' and ob.data.uv_layers.active and any(m==iron for m in ob.data.materials):
            for uv in ob.data.uv_layers.active.data:uv.uv*=3.0


# Direct G3: fresh geometry from the scoped precision-grinding brief and OpenAI target.
# Frozen G1/G2 helpers are reused; no G1/G2 assembly is edited.
def f_motor(b,name,p,axis='x',r=.13,length=.36):
    e_turn(b,name,p,axis,[(-length/2,r*.8),(-length*.38,r),(length*.36,r),(length/2,r*.75)],iron)
    if b.lod=='near':
        c=Vector(p);u,v=circle_frame(axis);a=AXES[axis]
        for i in range(8):
            q=c+(u*math.cos(i*math.tau/8)+v*math.sin(i*math.tau/8))*r
            shaft(b,name+'_fin',tuple(q-a*length*.3),tuple(q+a*length*.3),.012,iron)


def f_panel(b,name,p,size,material=stainless):
    e_box(b,name,p,size,material,.025)
    x,y,z=p;sx,sy,sz=size
    if b.lod=='near':
        for xx in (x-sx*.40,x+sx*.40):
            for yy in (y-sy*.40,y+sy*.40):b.cyl(name+'_screw',(xx,yy,z+sz*.5+.008),.012,.012,iron,axis='z',n=6)


def f_cyl(b):
    x,z=-.70,.62
    e_box(b,'Hero_Grout',(x,.475,.28),(3.10,.25,1.30),concrete,.02)
    for xx in (x-1.08,x+1.08):e_box(b,'Hero_Isolation',(xx,.615,.34),(.45,.03,.90),dark,0)
    d_profile(b,'Hero_Cast_bed',x-1.40,x+1.40,[(.63,-.26),(.63,1.05),(.76,1.05),(.88,.99),(.96,.88),(.96,.18),(.82,.08),(.82,-.26)],MACHINE)
    for xx in (x-.86,x+.86):f_panel(b,'Hero_Service_cover',(xx,.765,1.051),(.70,.22,.024),iron)
    for zz in (z-.115,z+.115):e_box(b,'Hero_Bed_way',(x,.967,zz),(2.80,.03,.075),stainless,0)
    # Thin table and wide-set centres leave both full +/-0.60 m endpoints clear.
    def table():
        e_box(b,'Hero_Grinder_table',(x,.999,z),(1.80,.034,.35),stainless,0)
        for xx in (x-.81,x+.81):
            e_box(b,'Hero_Centre_foot',(xx,1.047,z),(.19,.062,.29),MACHINE,.012)
            e_box(b,'Hero_Centre_pedestal',(xx,1.125,z),(.16,.10,.19),MACHINE,.018)
            annulus(b,'Hero_Centre_bore',(xx,1.25,z),'x',.043,.095,.18,MACHINE,n=lod_pick(b,22,14,8))
        shaft(b,'Hero_Head_quill',(x-.93,1.25,z),(x-.68,1.25,z),.036,iron)
        shaft(b,'Hero_Tail_quill',(x+.68,1.25,z),(x+.94,1.25,z),.036,iron)
        b.cyl('Hero_Drive_plate',(x-.705,1.25,z),.092,.04,iron,axis='x',n=lod_pick(b,22,14,8))
        shaft(b,'Hero_Workpiece',(x-.68,1.25,z),(x+.68,1.25,z),.075,stainless)
        e_box(b,'Hero_Drive_dog',(x-.68,1.307,z),(.022,.035,.055),iron,0)
        # Dresser is parked on the tailstock side, outside the rotating disc.
        e_box(b,'Hero_Dresser_foot',(x+.81,1.078,z-.11),(.13,.04,.07),iron,0)
        shaft(b,'Hero_Diamond_dresser',(x+.81,1.10,z-.11),(x+.81,1.16,z-.11),.015,stainless)
        for xx in (x-.63,x+.63):e_box(b,'Hero_Travel_dog',(xx,1.03,z+.185),(.07,.04,.025),iron,0)
    moving(b,'GrinderTable',(x,1.0,z),table)
    # Wheel and work axes are parallel. The 0.50 m wheel meets the near flank of the work.
    wy,wz=1.25,.299
    e_box(b,'Hero_Wheelhead_foot',(x+.38,.705,-.15),(.88,.21,.75),MACHINE,.025)
    b.cyl('Hero_Swivel_slide',(x+.38,.852,-.12),.35,.084,iron,n=lod_pick(b,28,16,8))
    e_box(b,'Hero_Wheelhead_slide',(x+.38,.94,-.07),(.73,.09,.59),iron,.02)
    case=e_box(b,'Hero_Wheelhead_upper',(x+.39,1.39,.01),(.56,.80,.70),blue,.035)
    bore(b,case,(x+.39,wy,wz),.065,.80,'x')
    annulus(b,'Hero_Wheel_bearing',(x+.17,wy,wz),'x',.057,.105,.08,iron,n=lod_pick(b,22,14,8))
    def wheel():
        shaft(b,'Hero_Wheel_spindle',(x-.05,wy,wz),(x+.71,wy,wz),.045,iron)
        b.cyl('Hero_Grinding_wheel',(x,wy,wz),.25,.06,refractory,axis='x',n=lod_pick(b,40,24,12))
        for xx in (x-.045,x+.045):b.cyl('Hero_Wheel_flange',(xx,wy,wz),.11,.025,iron,axis='x',n=lod_pick(b,24,14,8))
    moving(b,'GrinderWheel',(x,wy,wz),wheel)
    # Front quadrant is open. Guard annulus stays behind the travelling stock.
    e_arc(b,'Hero_Wheel_guard',(x,wy,wz),'x',.277,.34,.19,-math.pi*.96,math.pi*.13,MACHINE)
    e_arc(b,'Accent_01_Cyl_guard_band',(x-.11,wy,wz),'x',.282,.344,.030,-math.pi*.85,math.pi*.12,safety_yellow)
    e_box(b,'Hero_Guard_back_stay',(x,1.19,-.06),(.10,.36,.065),iron,0)
    e_box(b,'Hero_Inspection_flap',(x,1.586,.27),(.15,.025,.13),MACHINE,.01)
    b.cyl('Hero_Flap_hinge',(x,1.59,.20),.018,.20,iron,axis='x',n=8)
    f_motor(b,'Hero_Wheel_motor',(x+.54,1.29,-.29),'x',.15,.50)
    e_box(b,'Hero_Motor_belt_case',(x+.83,1.28,.00),(.13,.50,.83),blue,.025)
    # Upper splash panel is behind the stock and wheel, not inside their stroke.
    e_box(b,'Hero_Upper_splash',(x,1.42,-.43),(2.80,.76,.055),blue,.02)
    e_box(b,'Hero_Upper_splash_lip',(x,1.785,-.20),(2.80,.03,.75),blue,.012)
    for xx in (x-1.36,x+1.36):e_box(b,'Hero_Splash_support',(xx,1.05,-.43),(.05,.62,.055),iron,0)
    for xx in (x-.93,x+.60):
        e_wheel(b,'Hero_Feed_handwheel',(xx,.80,1.13),'z',.14)
        b.cyl('Hero_Feed_dial',(xx,.80,1.09),.072,.05,cabinet_grey,axis='z',n=lod_pick(b,20,12,8))
    e_box(b,'Hero_Hydraulic_unit',(.72,.70,-.08),(.90,.70,.60),cabinet_grey,.025)
    e_box(b,'Hero_Hydraulic_gauge',(.72,.82,.226),(.10,.23,.016),dark,0)
    e_box(b,'Hero_Hydraulic_gauge_glass',(.72,.84,.237),(.05,.13,.008),glass,0)
    e_pipe(b,'Hero_Hydraulic_feed',[(.40,.89,-.11),(.17,.88,-.53),(-1.9,.83,-.53),(-1.9,.87,.15)],.025,cable_black)
    for xx in (x-1.34,x+1.34):e_box(b,'Accent_01_Table_end',(xx,.97,.93),(.12,.035,.15),safety_yellow,0)


def f_surface(b):
    x,z=1.35,-.83
    e_box(b,'Surface_grout',(x,.475,z-.17),(1.65,.25,1.43),concrete,.02)
    e_box(b,'Surface_isolation',(x,.613,z-.14),(1.32,.026,1.10),dark,0)
    d_profile(b,'Surface_cast_column',x-.38,x+.38,[(.627,z-.72),(.627,z+.28),(.76,z+.28),(.82,z-.28),(1.75,z-.35),(1.92,z-.44),(1.92,z-.68)],MACHINE)
    e_box(b,'Surface_knee',(x,.803,z),(.90,.20,.64),MACHINE,.025)
    for zz in (z-.17,z+.17):e_box(b,'Surface_slide_way',(x,.918,zz),(.90,.03,.055),stainless,0)
    def table():
        e_box(b,'Surface_table',(x,.957,z),(1.22,.05,.50),stainless,.012)
        e_box(b,'Surface_magnetic_chuck',(x,1.00,z),(.60,.036,.25),MACHINE,0)
        e_box(b,'Surface_workpiece',(x,1.044,z),(.36,.048,.18),iron,0)
        if b.lod!='far':
            for i in range(6):e_box(b,'Surface_chuck_pole',(x-.25+i*.10,1.020,z),(.018,.005,.235),stainless,0)
    moving(b,'SurfaceTable',(x,.95,z),table)
    # Transverse spindle: wheel is in XY, underside tangential to the flat work.
    case=e_box(b,'Surface_wheelhead_upper',(x,1.52,z-.46),(.92,.66,.49),blue,.035)
    bore(b,case,(x,1.22,z-.46),.055,.62,'z')
    shaft(b,'Surface_spindle',(x,1.22,z-.68),(x,1.22,z+.03),.043,iron)
    b.cyl('Surface_wheel',(x,1.22,z),.15,.06,refractory,axis='z',n=lod_pick(b,32,20,10))
    annulus(b,'Surface_spindle_bearing',(x,1.22,z-.14),'z',.05,.095,.09,iron,n=lod_pick(b,20,12,8))
    e_arc(b,'Surface_wheel_guard',(x,1.22,z),'z',.174,.225,.135,-math.pi*.05,math.pi*1.05,MACHINE)
    e_arc(b,'Accent_01_Surface_guard_band',(x,1.22,z+.079),'z',.177,.229,.024,-math.pi*.04,math.pi*1.04,safety_yellow)
    e_box(b,'Surface_inspection_flap',(x,1.442,z),(.23,.025,.12),MACHINE,.01)
    f_motor(b,'Surface_motor',(x,1.22,z-.88),'z',.13,.37)
    for xx in (x-.43,x+.43):
        e_box(b,'Surface_bellows',(xx,.932,z),(.20,.025,.42),dark,0)
        if b.lod=='near':
            for i in range(5):e_box(b,'Surface_bellows_fold',(xx-.08+i*.04,.948,z),(.013,.016,.40),iron,0)
    e_wheel(b,'Surface_feed_wheel',(x+.50,.82,z+.33),'z',.12)
    e_box(b,'Surface_feed_bracket',(x+.44,.83,z+.20),(.20,.12,.20),MACHINE,.015)


def f_filter(b):
    x,z=3.30,-1.60
    e_box(b,'Filter_plinth',(x,.395,z),(1.75,.09,1.16),concrete,.02)
    # Real framed sight opening, with internal darkness behind the glass.
    for xx in (x-.765,x+.765):e_box(b,'Filter_side',(xx,1.30,z),(.07,1.72,1.0),stainless,.02)
    e_box(b,'Filter_rear',(x,1.30,z-.465),(1.46,1.72,.07),stainless,.02)
    e_box(b,'Filter_floor',(x,.48,z),(1.46,.08,.86),iron,0)
    f_panel(b,'Filter_front_left',(x-.44,1.30,z+.485),(.58,1.72,.06))
    f_panel(b,'Filter_front_right',(x+.61,1.30,z+.485),(.26,1.72,.06))
    for yy,h in ((.88,.88),(1.91,.50)):e_box(b,'Filter_window_rail',(x+.16,yy,z+.485),(.62,h,.06),stainless,.015)
    e_box(b,'Filter_sight_glass',(x+.16,1.49,z+.467),(.58,.32,.018),glass,0)
    e_box(b,'Filter_window_inner',(x+.16,1.49,z+.40),(.58,.32,.012),dark,0)
    e_box(b,'Filter_top_panel',(x,1.97,z),(1.60,.54,1.0),blue,.025)
    for xx in (x-.33,x+.33):
        e_box(b,'Separator_bearing_stand',(xx,2.34,z),(.12,.20,.22),MACHINE,.012)
        annulus(b,'Separator_bearing',(xx,2.48,z),'x',.046,.08,.12,iron,n=lod_pick(b,18,12,8))
    def drum():
        b.cyl('Separator_drum',(x,2.48,z),.225,.50,stainless,axis='x',n=lod_pick(b,32,20,12))
        shaft(b,'Separator_shaft',(x-.45,2.48,z),(x+.46,2.48,z),.036,iron)
        e_arc(b,'Separator_fines',(x,2.48,z),'x',.226,.235,.47,-math.pi*.4,math.pi*.15,dark)
    moving(b,'SeparatorDrum',(x,2.48,z),drum)
    f_motor(b,'Separator_motor',(x+.61,2.48,z),'x',.10,.28)
    e_box(b,'Separator_motor_mount',(x+.58,2.32,z),(.28,.16,.22),iron,0)
    e_box(b,'Separator_scraper',(x,2.40,z+.246),(.50,.025,.11),stainless,0)
    # Paper band over a filter trough; filtered liquid drops into the cabinet below.
    open_tray(b,'Paper_filter_trough',(x,2.19,z+.58),(1.00,.16,.44),stainless,.025)
    e_box(b,'Paper_filter_band',(x,2.242,z+.58),(.74,.015,.40),refractory,0)
    for xx in (x-.42,x+.42):b.cyl('Paper_roll',(xx,2.29,z+.58),.085,.43,refractory,axis='z',n=lod_pick(b,20,12,8))
    # Solids are positively conveyed around the outfeed, then fall to the fixed mouth.
    frustum(b,'Sludge_hopper',(4.25,2.17,-.84),(.30,.24),(.70,.56),.52,stainless,True)
    e_box(b,'Sludge_dewatering_box',(4.25,1.87,-.84),(.60,.15,.37),stainless,.015)
    e_pipe(b,'Sludge_scraper_transfer',[(3.61,2.35,-1.33),(4.25,2.28,-1.12),(4.25,2.27,-1.07)],.115,stainless,sides=6)
    e_pipe(b,'Sludge_powered_feed',[(4.25,1.92,-.84),(4.25,1.85,1.66)],.15,stainless,sides=6)
    for xx,zz,top in [(4.25,-.84,1.77),(4.25,1.66,1.70),(2.0,1.66,1.26)]:
        for dx in (-.23,.23):e_box(b,'Sludge_support',(xx+dx,(top+.35)/2,zz),(.065,top-.35,.065),iron,0)
    # Separate straight screw sections meet in a supported corner gearbox.
    e_box(b,'Sludge_corner_gearbox',(4.25,1.85,1.66),(.42,.36,.42),iron,.02)
    f_motor(b,'Sludge_corner_drive',(4.25,2.15,1.66),'y',.095,.25)
    e_box(b,'Sludge_corner_motor_foot',(4.25,2.038,1.66),(.25,.035,.25),iron,0)
    f_motor(b,'Sludge_screw_drive',(4.25,1.91,-1.18),'z',.10,.26)
    # One continuous hollow fabricated tunnel: no capped pipe stabbed into a chute.
    # Shared corner rings join the powered cross-run to the downhill outlet.
    q=Vector(port_back('swarf_out'))
    path=rounded_path([(4.25,1.85,1.66),(2.0,1.45,1.66),tuple(q)],.48,lod_pick(b,5,3,2))
    verts=[]
    for i,p in enumerate(path):
        c=Vector(p);t=(Vector(path[min(i+1,len(path)-1)])-Vector(path[max(0,i-1)])).normalized()
        side=Vector((t.z,0,-t.x)).normalized();up=t.cross(side).normalized()
        if i==len(path)-1:side=Vector((1,0,0));up=Vector((0,1,0))
        for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1)):
            verts.append(tuple(c+side*(sx*.24)+up*(sy*.15)))
    faces=[(j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k) for j in range(len(path)-1) for k in range(4)]
    surface(b,'Sludge_chute_tunnel',verts,faces,stainless)
    # Open rectangular collar at the fitting; its bore is the chute's exact outlet.
    for xx in (q.x-.2575,q.x+.2575):e_box(b,'Sludge_outlet_collar',(xx,q.y,q.z-.015),(.035,.37,.055),iron,0)
    for yy in (q.y-.1675,q.y+.1675):e_box(b,'Sludge_outlet_collar',(q.x,yy,q.z-.015),(.48,.035,.055),iron,0)
    e_box(b,'Sludge_slide_gate',(2,.99,q.z-.10),(.56,.055,.10),iron,0)
    # Stack has a supported vertical barrel and an open rain cowl.
    e_box(b,'Mist_stack_foot',(4.04,.42,-2.16),(.48,.14,.48),iron,.02)
    b.cyl('Mist_stack_lower',(4.04,1.65,-2.16),.20,2.32,stainless,n=lod_pick(b,24,16,10))
    b.cyl('Mist_stack_upper',(4.04,3.585,-2.16),.20,1.55,stainless,n=lod_pick(b,24,16,10))
    b.cyl('Mist_stack_shroud',(4.04,2.75,-2.16),.26,.42,blue,n=lod_pick(b,24,14,8))
    annulus(b,'Mist_cowl_rim',(4.04,4.36,-2.16),'y',.17,.245,.05,stainless,n=lod_pick(b,24,16,10))
    for dx,dz in ((.18,0),(-.18,0),(0,.18),(0,-.18)):shaft(b,'Mist_cowl_stay',(4.04+dx,4.36,-2.16+dz),(4.04+dx,4.52,-2.16+dz),.012,iron)
    e_turn(b,'Mist_rain_cap',(4.04,4.56,-2.16),'y',[(-.04,.30),(.04,.05)],stainless)
    e_box(b,'Accent_03_Light_bracket',(3.75,4.31,-2.16),(.65,.06,.09),iron,0)
    shaft(b,'Accent_03_Light_mast',(3.50,4.31,-2.16),(3.50,4.68,-2.16),.022,iron)
    for i,mat in enumerate((beacon_green,beacon_amber,beacon_red)):
        b.cyl('Accent_03_Stack_lens',(3.5,4.715+i*.095,-2.16),.09,.075,mat,n=lod_pick(b,16,10,8))
        b.cyl('Accent_03_Stack_divider',(3.5,4.757+i*.095,-2.16),.095,.012,iron,n=lod_pick(b,16,10,8))
    b.cyl('Accent_03_Stack_cap',(3.5,4.966,-2.16),.10,.032,iron,n=lod_pick(b,16,10,8))
    # Common overhead duct, with separately supported flexible wheelhead pickups.
    e_pipe(b,'Mist_main',[(-1.09,2.94,-1.98),(3.50,2.94,-1.98),(4.04,3.08,-2.16)],.20,stainless,sides=lod_pick(b,12,8,6))
    for xx in (-.30,2.45):
        e_box(b,'Mist_support_foot',(xx,.39,-1.98),(.38,.08,.38),iron,0)
        shaft(b,'Mist_support_post',(xx,.43,-1.98),(xx,2.695,-1.98),.065,iron)
        # Curved cradle follows the 0.40 m duct; small clearance avoids shell overlap.
        e_arc(b,'Mist_support_saddle',(xx,2.94,-1.98),'x',.205,.265,.26,2*math.pi/3,4*math.pi/3,iron)
    for label,pts in [('Cyl',[(-.31,1.82,.01),(-.31,2.22,.01),(-.31,2.64,-1.32),(-.31,2.94,-1.98)]),('Surface',[(1.35,1.88,-1.29),(1.35,2.27,-1.29),(1.35,2.94,-1.98)])]:
        e_pipe(b,'Mist_'+label+'_hose',pts,.11,cable_black,sides=lod_pick(b,10,8,6))
        annulus(b,'Mist_'+label+'_collar',pts[0],'y',.105,.145,.08,stainless,n=lod_pick(b,20,12,8))
        if b.lod=='near':
            for i in range(5):annulus(b,'Mist_'+label+'_flex_rib',(pts[0][0],pts[0][1]+.10+i*.045,pts[0][2]),'y',.108,.122,.017,iron,n=12)


def f_furniture(b):
    # Open wheel store: every wheel stands on its shelf, with a bored centre.
    x,z=-2.58,-1.99
    for xx in (x-.68,x+.68):
        for zz in (z-.23,z+.23):e_box(b,'Wheel_store_post',(xx,1.29,zz),(.05,1.88,.05),stainless,0)
    e_box(b,'Wheel_store_back',(x,1.29,z-.255),(1.40,1.88,.025),iron,0)
    for y in (.40,.91,1.42,2.23):e_box(b,'Wheel_store_shelf',(x,y,z),(1.40,.04,.53),stainless,0)
    for y in (.635,1.145,1.655):
        for i in range(lod_pick(b,5,3,2)):
            xx=x-.50+i*1.0/(lod_pick(b,5,3,2)-1)
            annulus(b,'Stored_wheel',(xx,y,z),'x',.065,.215,.12,refractory,n=lod_pick(b,20,12,6))
    e_box(b,'Wheel_dresser_drawer',(x,1.995,z+.02),(1.25,.28,.40),MACHINE,.015)
    shaft(b,'Wheel_drawer_handle',(x-.18,2.0,z+.25),(x+.18,2.0,z+.25),.018,iron)
    x,z=-1.26,-1.98
    e_box(b,'Balance_bench_top',(x,.95,z),(.93,.09,.60),stainless,0)
    for xx in (x-.38,x+.38):
        for zz in (z-.23,z+.23):e_box(b,'Balance_bench_leg',(xx,.64,zz),(.045,.58,.045),iron,0)
    for xx in (x-.26,x+.26):
        e_box(b,'Balance_stand',(xx,1.12,z),(.08,.25,.16),MACHINE,0)
        b.cyl('Balance_roller',(xx,1.27,z),.055,.16,iron,axis='x',n=lod_pick(b,16,10,6))
    shaft(b,'Balance_arbor',(x-.4,1.325,z),(x+.4,1.325,z),.020,stainless)
    annulus(b,'Balance_test_wheel',(x,1.325,z),'x',.021,.18,.05,refractory,n=lod_pick(b,22,12,6))
    shaft(b,'Ring_test_post',(x+.34,1.0,z-.18),(x+.34,1.50,z-.18),.021,iron)
    shaft(b,'Ring_test_arm',(x+.34,1.50,z-.18),(x+.1,1.50,z-.18),.021,iron)
    # Washer is a hollow cabinet with a framed glazed door and interior basket.
    x,z=2.78,.89
    for xx in (x-.49,x+.49):e_box(b,'Washer_side',(xx,1.06,z),(.04,1.40,.80),stainless,.015)
    e_box(b,'Washer_rear',(x,1.06,z-.38),(.94,1.40,.04),stainless,.015)
    for yy in (.38,1.74):e_box(b,'Washer_horizontal',(x,yy,z),(.94,.04,.80),stainless,.015)
    for xx in (x-.43,x+.43):e_box(b,'Washer_door_stile',(xx,1.07,z+.42),(.10,1.30,.05),stainless,.01)
    for yy in (.60,1.53):e_box(b,'Washer_door_rail',(x,yy,z+.42),(.76,.37,.05),stainless,.01)
    e_box(b,'Washer_glazing',(x,1.067,z+.42),(.74,.53,.018),glass,0)
    open_tray(b,'Washer_basket',(x,.90,z),(.73,.18,.58),iron,.025)
    shaft(b,'Washer_handle',(x+.30,.94,z+.49),(x+.30,1.22,z+.49),.018,iron)
    # Open gauge cabinet and granite metrology bench.
    x,z=.13,2.05
    e_box(b,'Inspection_surface_plate',(x,.94,z),(1.0,.09,.63),dark,.02)
    for xx in (x-.42,x+.42):
        for zz in (z-.25,z+.25):e_box(b,'Inspection_leg',(xx,.64,zz),(.05,.58,.05),iron,0)
    e_box(b,'Inspection_shelf',(x,.55,z),(.90,.045,.54),iron,0)
    for xx in (x-.27,x+.22):
        e_box(b,'Inspection_bench_centre',(xx,1.025,z),(.09,.08,.16),stainless,0)
        b.cyl('Inspection_centre_point',(xx,1.10,z),.023,.10,iron,axis='x',n=8)
    shaft(b,'Inspection_test_bar',(x-.23,1.10,z),(x+.18,1.10,z),.020,stainless)
    shaft(b,'Inspection_dial_post',(x,1.0,z-.20),(x,1.43,z-.20),.018,iron)
    b.cyl('Inspection_dial',(x,1.39,z-.15),.07,.028,cabinet_grey,axis='z',n=lod_pick(b,20,12,8))
    shaft(b,'Inspection_probe',(x,1.38,z-.15),(x,1.12,z),.012,iron)
    e_box(b,'Inspection_air_gauge',(x+.37,1.18,z-.15),(.09,.39,.10),cabinet_grey,.01)
    x,z=-.79,2.03
    for xx in (x-.42,x+.42):e_box(b,'Gauge_cabinet_side',(xx,1.26,z),(.04,1.80,.48),cabinet_grey,0)
    e_box(b,'Gauge_cabinet_back',(x,1.26,z-.23),(.80,1.80,.04),cabinet_grey,0)
    for yy in (.39,.84,1.25,1.68,2.15):e_box(b,'Gauge_cabinet_shelf',(x,yy,z),(.80,.025,.44),cabinet_grey,0)
    f_panel(b,'Gauge_cabinet_lower',(x,.62,z+.22),(.80,.44,.03),cabinet_grey)
    for yy in (.91,1.32,1.75):
        for xx in (x-.25,x,x+.25):
            if b.lod!='far':
                b.cyl('Gauge_plug',(xx,yy,z),.038,.12,stainless,n=lod_pick(b,12,8,6))
                annulus(b,'Gauge_ring',(xx,yy+.08,z),'y',.045,.069,.035,iron,n=lod_pick(b,14,8,6))
    # Lamp anchored to back corner of bench, outside gauges and reach path.
    e_pipe(b,'Inspection_lamp',[(-.24,.94,1.78),(-.24,1.72,1.78),(.22,1.72,1.94),(.22,1.54,1.94)],.018,iron)
    e_turn(b,'Inspection_lamp_shade',(.22,1.54,1.94),'y',[(-.055,.11),(-.04,.11),(.08,.04)],MACHINE)
    # Tray stillage, outside both conveyors and solids transfer.
    x,z=3.63,2.19
    e_box(b,'Stillage_floor',(x,.43,z),(1.12,.08,.72),stainless,0)
    for xx in (x-.53,x+.53):
        for zz in (z-.33,z+.33):e_box(b,'Stillage_post',(xx,.68,zz),(.035,.60,.035),iron,0)
    for zz in (z-.33,z+.33):e_box(b,'Stillage_toprail',(x,.97,zz),(1.12,.035,.035),iron,0)
    if b.lod!='far':
        for i in range(4):shaft(b,'Stillage_finished_part',(x-.4+i*.25,.52,z-.23),(x-.4+i*.25,.52,z+.23),.04,stainless)


def f_services(b):
    # Pad channels are actual shallow open troughs with removable gratings.
    for label,x,z,sx,sz in [('Rear',1.38,-2.47,4.10,.25),('Return',2.27,-.82,.25,2.95)]:
        open_tray(b,'Coolant_'+label+'_channel',(x,.386,z),(sx,.07,sz),stainless,.018)
        if b.lod!='far':
            count=lod_pick(b,20,10,5)
            for i in range(count):
                if sx>sz:e_box(b,'Coolant_grating',(x-sx*.47+i*sx*.94/(count-1),.431,z),(.035,.02,sz),iron,0)
                else:e_box(b,'Coolant_grating',(x,.431,z-sz*.47+i*sz*.94/(count-1)),(sx,.02,.035),iron,0)
    e_pipe(b,'Coolant_inlet',[port_back('coolant_in'),(-2,.65,2.42),(-2.37,.46,1.63),(-2.37,.46,-.90),(2.72,.46,-.90),(2.72,.62,-1.3)],.038,stainless,sides=8)
    e_box(b,'Chiller_case',(2.49,.88,-1.30),(.40,1.03,.44),cabinet_grey,.02)
    if b.lod!='far':
        for i in range(7):e_box(b,'Chiller_louvre',(2.49,.62+i*.085,-1.071),(.30,.025,.012),iron,0)
    f_motor(b,'Coolant_pump',(3.75,.76,-.82),'y',.12,.44)
    e_box(b,'Coolant_pump_mount',(3.75,.45,-.82),(.38,.20,.34),iron,0)
    e_pipe(b,'Cyl_flood',[(3.75,.78,-.80),(4.48,.70,-.80),(4.48,.70,-2.53),(-2.18,.70,-2.53),(-2.18,1.95,-.48),(-.53,1.95,-.48),(-.53,1.95,.36),(-.53,1.50,.55),(-.65,1.36,.56)],.023,stainless)
    e_pipe(b,'Surface_flood',[(3.75,.78,-.80),(2.29,.70,-.80),(2.29,1.36,-1.2),(1.73,1.36,-.63),(1.58,1.12,-.73)],.023,stainless)
    open_tray(b,'Cyl_splash_tray',(-.70,.81,.51),(3.03,.13,1.13),stainless,.02)
    e_pipe(b,'Cyl_return',[(-.70,.76,.99),(-.70,.42,1.24),(2.27,.42,1.24)],.025,stainless)
    e_pipe(b,'Surface_return',[(1.35,.68,-.58),(2.27,.42,-.58)],.025,stainless)
    e_pipe(b,'Washer_drain',[(2.78,.40,.89),(2.27,.42,.65)],.025,stainless)
    # Electrical distribution along northern tray, with dedicated motor isolators.
    e_box(b,'Accent_04_Cable_tray',(.2,.63,-2.65),(7.5,.07,.16),iron,0)
    for dz in (-.035,.035):shaft(b,'Accent_04_North_cable',(-3.50,.67,-2.65+dz),(3.9,.67,-2.65+dz),.025,cable_black)
    for label,pts,iso in [('Cyl',[(-1.52,.67,-2.65),(-1.52,.50,-1.26),(-1.65,.50,-.58),(-1.65,1.16,-.58)],(-1.65,1.15,-.48)),('Surface',[(1.35,.67,-2.65),(1.35,.63,-1.82),(1.35,1.43,-1.82)],(1.35,1.45,-1.71)),('Filter',[(3.3,.67,-2.65),(3.3,1.43,-2.15)],(3.3,1.45,-2.11)),('Pump',[(3.91,1.45,-1.08),(3.95,1.45,-.82),(3.75,1.0,-.82)],(3.91,1.45,-1.08)),('Hydraulic',[(.72,.67,-2.65),(.45,.42,-2.20),(.30,.42,-.80),(.72,.42,-.48),(.72,.82,-.415)],(.72,.82,-.415)),('Inspection',[(-.8,.67,-2.65),(-.8,.37,-2.35),(-2.3,.37,-.6),(-2.3,.37,1.60),(-.24,.37,1.60),(-.24,1.65,1.60),(-.24,1.72,1.78),(.22,1.72,1.94),(.22,1.56,1.94)],None)]:
        e_pipe(b,'Accent_04_'+label+'_cable',pts,.025,cable_black,sides=6)
        if iso:
            e_box(b,'Accent_04_'+label+'_isolator',iso,(.18,.22,.12),cabinet_grey,.012)
            e_box(b,'Accent_04_'+label+'_switch',(iso[0],iso[1],iso[2]+.067),(.045,.09,.025),cable_black,0)
    # Plain guard rails, hazard marking only on wheel guards and the access gate.
    for xx in (-3.50,-1.8,.15,2.10):e_box(b,'Guard_north_post',(xx,.91,-2.38),(.045,1.12,.045),iron,0)
    for yy in (.91,1.45):shaft(b,'Guard_north_rail',(-3.5,yy,-2.38),(2.1,yy,-2.38),.020,iron)
    for zz in (-2.38,-.72):e_box(b,'Guard_west_post',(-3.50,.91,zz),(.055,1.12,.055),iron,0)
    for yy in (.91,1.45):shaft(b,'Guard_west_rail',(-3.5,yy,-2.38),(-3.5,yy,-.72),.020,iron)
    e_box(b,'Accent_01_Gate_post',(-2.89,.95,-.62),(.12,1.20,.12),safety_yellow,0)
    for yy in (.96,1.45):shaft(b,'Guard_gate',(-3.5,yy,-.62),(-2.89,yy,-.62),.022,iron)
    e_box(b,'Guard_gate_switch',(-2.79,1.35,-.62),(.08,.12,.08),cable_black,0)
    e_box(b,'Accent_02_Pullwire_post',(-3.50,1.1,-.73),(.09,.65,.09),signal_red,0)
    shaft(b,'Accent_02_Pullwire',(-3.50,1.35,-2.31),(-3.50,1.35,-.73),.012,signal_red)


def build_g3(b):
    e_box(b,'Pad_concrete',(0,.175,0),(9.6,.35,5.6),concrete,.025)
    d_roller(b,'Stock_in',port_back('stock_in')[0],-2.55)
    # Longer outfeed passes behind the washer; trestles clear the grinder plinth and drain.
    d_roller(b,'Product_out',1.60,port_back('product_out')[0])
    for ob in b.col.objects:
        if ob.type=='MESH' and ob.name.startswith(('Product_out_foot','Product_out_leg')):
            cx=sum(v.co.x for v in ob.data.vertices)/len(ob.data.vertices)
            if cx<2.0:
                for vertex in ob.data.vertices:vertex.co.x+=.83
    for ob in b.col.objects:
        if ob.type=='MESH' and ob.name.startswith('Product_out_low_brace'):
            for vertex in ob.data.vertices:vertex.co.x=max(vertex.co.x,2.60)
    for zz in (-.40,.40):shaft(b,'Product_out_brace',(2.60,.55,zz),(1.80,.72,zz),.018,iron)
    f_cyl(b);f_surface(b);f_filter(b);f_furniture(b);f_services(b)
    if b.lod!='near':
        drop=('Hero_Feed_handwheel','Surface_feed_wheel','Hero_Dresser','Hero_Diamond','Hero_Drive_dog','Hero_Flap_hinge','Mist_cowl_stay','Ring_test_arm','Gauge_ring','Gauge_plug','Stillage_finished_part')
        for ob in list(b.col.objects):
            if ob.name.startswith(drop) or '_screw' in ob.name and ob.name.startswith(('Hero_Service','Filter_front','Gauge_cabinet')):bpy.data.objects.remove(ob,do_unlink=True)
    if b.lod=='far':
        drop=('Hero_Feed_dial','Hero_Hydraulic_gauge','Hero_Wheel_flange','Surface_bellows','Surface_chuck_pole','Separator_motor','Balance_roller','Balance_test_wheel','Inspection_centre_point','Inspection_test_bar','Inspection_probe','Inspection_dial','Inspection_air_gauge','Washer_handle','Wheel_drawer_handle','Cyl_flood','Surface_flood','Cyl_return','Surface_return','Washer_drain','Accent_04_Inspection','Paper_roll')
        for ob in list(b.col.objects):
            if ob.name.startswith(drop):bpy.data.objects.remove(ob,do_unlink=True)
    for ob in b.col.objects:
        if ob.type=='MESH' and ob.get('assembly') in ('GrinderTable','SurfaceTable'):
            for i,mat in enumerate(ob.data.materials):
                if mat==MACHINE or ob.get('assembly')=='SurfaceTable':ob.data.materials[i]=iron
        if ob.type=='MESH' and ob.data.uv_layers.active and any(m==iron for m in ob.data.materials):
            for uv in ob.data.uv_layers.active.data:uv.uv*=3.0



# G4 direct build: real openings, separate service circuits, visible robot and supported transfers.
def h_box(b,name,p,size,m=stainless,bevel=0):
    return box(b,name,p,size,m,bevel if b.lod=='near' else 0)


def h_frame(b,name,x,y,z,w,h,m=stainless,glass_panel=False):
    for xx in (x-w/2+.025,x+w/2-.025):h_box(b,name+'_jamb',(xx,y,z),(.05,h,.06),m)
    for yy in (y-h/2+.025,y+h/2-.025):h_box(b,name+'_rail',(x,yy,z),(w-.10,.05,.06),m)
    if glass_panel:h_box(b,name+'_glass',(x,y,z),(w-.10,h-.10,.016),glass)


def h_run(b,name,points,width,height,m=stainless,cap=False,roof_open=False):
    path=[Vector(p) for p in points];verts=[]
    for i,c in enumerate(path):
        t=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        side=Vector((t.z,0,-t.x)).normalized();up=t.cross(side).normalized()
        for a,k in ((-1,-1),(1,-1),(1,1),(-1,1)):verts.append(tuple(c+side*a*width/2+up*k*height/2))
    faces=[(j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k) for j in range(len(path)-1) for k in range(4) if not (roof_open and k==2 and 2.94 < (path[j].x+path[j+1].x)/2 < 3.40 and path[j].z>2)]
    if cap:faces += [(3,2,1,0),tuple(range(len(verts)-4,len(verts)))]
    return surface(b,name,verts,faces,m)


def h_pad(b):
    h_box(b,'Pad_concrete',(0,.175,0),(9.6,.35,5.6),concrete,.025)
    d_roller(b,'Stock_in',port_back('stock_in')[0],-2.0)
    d_roller(b,'Product_out',2.70,port_back('product_out')[0])
    # Short transfers provide reachable pallet handoffs; no remote robot reach claim.
    h_box(b,'West_handoff',(-1.90,.84,.94),(.48,.10,.50),stainless,.025)
    for x in (-2.07,-1.73):h_box(b,'West_handoff_leg',(x,.60,.94),(.065,.50,.34),iron)
    h_box(b,'East_handoff',(.66,.94,.10),(.44,.10,.46),stainless,.025)
    h_box(b,'East_handoff_leg',(.66,.62,.10),(.12,.54,.22),iron)
    h_box(b,'West_transfer',(-2.1,.78,.56),(.75,.10,.34),stainless)
    h_run(b,'East_transfer',[(.66,.89,.10),(.66,.89,-.43),(2.95,.89,-.43),(2.95,.86,0)],.30,.035,stainless,True)
    for x in (1.02,2.23):h_box(b,'East_transfer_leg',(x,.60,-.43),(.075,.50,.24),iron)
    for x,z,w,d in ((-1.2,-.85,3.1,2.50),(1.65,.80,1.88,1.68)):
        h_box(b,'Grout', (x,.425,z),(w,.15,d),concrete)
    # Rack and its eight pallets sit outside the robot pedestal, feed via west handoff.
    for xx in (-4.15,-1.85):
        for zz in (1.45,2.13):h_box(b,'Pallet_rack_post',(xx,1.17,zz),(.065,1.64,.065),stainless)
    for y in (.72,1.48):
        h_box(b,'Pallet_rack_shelf',(-3.0,y,1.79),(2.38,.07,.80),iron)
        for i in range(4):
            x=-3.88+i*.59
            h_box(b,'Pallet_fixture',(x,y+.09,1.79),(.42,.11,.42),stainless,.015)
            if b.lod!='far':
                for dx in (-.12,.12):b.cyl('Pallet_locator',(x+dx,y+.17,1.79),.025,.05,iron,n=6)
    # Rack shuttle indexes all eight fixtures to the reachable west handoff.
    # Its forks are parked retracted, clear of the loaded upper shelf.
    for z in (1.17,1.31):h_box(b,'Pallet_shuttle_rail',(-2.90,.47,z),(2.70,.10,.055),iron)
    for x in (-4.08,-2.70,-1.61):h_box(b,'Pallet_shuttle_foot',(x,.385,1.24),(.16,.07,.32),stainless)
    h_box(b,'Pallet_shuttle_carriage',(-3.29,.555,1.24),(.48,.07,.30),stainless,.015)
    b.cyl('Pallet_shuttle_yaw_bearing',(-3.29,.625,1.24),.14,.07,iron,n=lod_pick(b,20,12,8))
    for x in (-3.46,-3.12):h_box(b,'Pallet_shuttle_mast',(x,1.24,1.13),(.065,1.20,.085),iron)
    h_box(b,'Pallet_shuttle_lift',(-3.29,1.54,1.14),(.45,.18,.18),stainless,.015)
    for x in (-3.42,-3.16):h_box(b,'Pallet_shuttle_fork',(x,1.55,1.38),(.045,.03,.32),stainless)
    shaft(b,'Pallet_shuttle_screw',(-3.29,.64,1.08),(-3.29,1.84,1.08),.027,stainless)
    f_motor(b,'Pallet_shuttle_lift_drive',(-3.29,.72,1.02),'y',.075,.15)
    f_motor(b,'Pallet_shuttle_travel_drive',(-3.29,.60,1.44),'z',.065,.16)
    # Long work pieces are absent from the cell: reference fixture blanks fit the pallets.
    for x in (-4.10,-3.25,4.12):
        h_box(b,'Transfer_pallet',(x,.87,0),(.44,.08,.44),stainless)
        h_box(b,'Transfer_blank',(x,.98,0),(.25,.14,.26),iron,.02)


def h_cnc(b):
    x,z=-1.2,-.85
    h_box(b,'Hero_CNC_base',(x,.64,z),(2.96,.28,2.35),iron,.045)
    # Raised bottom sill and distinct side panels frame a real front opening.
    h_box(b,'Hero_CNC_rear_lower',(x,1.48,-1.99),(3.0,1.40,.12),stainless,.025)
    h_box(b,'Hero_CNC_rear_upper',(x,2.68,-1.99),(3.0,1.00,.12),blue,.025)
    h_box(b,'Hero_CNC_left_lower',(-2.64,1.48,z),(.12,1.40,2.28),stainless,.025)
    # Right-hand low chip hatch: split around the conveyor instead of burying its entry.
    h_box(b,'Hero_CNC_right_upper',(.24,1.67,z),(.12,1.02,2.28),stainless,.025)
    for zz,depth in ((-1.66,.64),(-.18,1.00)):
        h_box(b,'Hero_CNC_chip_jamb',(.24,.96,zz),(.12,.40,depth),stainless)
    for xx in (-2.64,.24):h_box(b,'Hero_CNC_side_band',(xx,2.68,z),(.12,1.00,2.28),blue,.025)
    h_box(b,'Hero_CNC_roof',(x,3.24,z),(3.0,.12,2.40),stainless,.025)
    h_box(b,'Hero_CNC_front_band',(x,2.85,.30),(3.0,.66,.13),blue,.025)
    h_box(b,'Hero_CNC_threshold',(x,.83,.30),(2.75,.12,.16),stainless)
    for xx in (-2.57,.17):h_box(b,'Hero_CNC_front_jamb',(xx,1.70,.30),(.14,1.70,.14),stainless)
    for xx in (-2.38,-.02):
        h_box(b,'CNC_door_lower',(xx,1.17,.46),(1.12,.58,.07),stainless,.02)
        h_frame(b,'CNC_door_window',xx,1.99,.46,1.12,1.05,stainless,True)
        shaft(b,'CNC_door_handle',(xx+.40,1.46,.52),(xx+.40,1.95,.52),.023,iron)
    for y in (.87,2.54):h_box(b,'CNC_door_track',(-1.2,y,.42),(3.60,.055,.06),iron)
    # Interior is exported, not hidden by the old Internal_ omission convention.
    h_box(b,'CNC_cast_bed',(x,.91,-.85),(2.28,.24,1.75),iron,.04)
    for xx in (-1.79,-.61):
        h_box(b,'CNC_trunnion_pedestal',(xx,1.13,-.30),(.22,.22,.42),stainless,.035)
        annulus(b,'CNC_trunnion_bearing',(xx,1.36,-.30),'x',.085,.18,.20,stainless,n=lod_pick(b,20,12,8))
    def table():
        shaft(b,'Trunnion_axle',(-1.91,1.36,-.30),(-.49,1.36,-.30),.078,iron)
        for xx in (-1.62,-.78):h_box(b,'Trunnion_cheek',(xx,1.36,-.30),(.11,.27,.35),iron,.025)
        h_box(b,'Trunnion_bridge',(-1.2,1.28,-.30),(.89,.10,.42),iron)
        b.cyl('Trunnion_rotary_base',(-1.2,1.41,-.30),.23,.17,iron,n=lod_pick(b,28,16,10))
        b.cyl('Trunnion_table',(-1.2,1.53,-.30),.25,.07,stainless,n=lod_pick(b,28,16,10))
        h_box(b,'Trunnion_fixture',(-1.2,1.62,-.30),(.26,.12,.22),iron,.02)
        if b.lod=='near':
            for dx in (-.13,0,.13):h_box(b,'Trunnion_Tslot',(-1.2+dx,1.5705,-.30),(.013,.003,.28),iron)
    moving(b,'Trunnion',(-1.2,1.36,-.30),table)
    h_box(b,'CNC_column',(x,1.66,-1.58),(.88,1.30,.38),iron,.03)
    for xx in (-1.46,-.94):h_box(b,'CNC_vertical_way',(xx,2.03,-1.34),(.065,1.36,.07),stainless)
    h_box(b,'CNC_head_slide',(x,2.38,-1.17),(.74,.57,.30),iron,.025)
    h_box(b,'CNC_spindle_ram',(x,2.52,-.80),(.54,.35,.90),stainless,.03)
    e_turn(b,'CNC_spindle_head',(x,2.30,-.30),'y',[(-.21,.13),(-.12,.19),(.15,.19),(.22,.15)],stainless)
    e_turn(b,'CNC_tool_holder',(x,2.04,-.30),'y',[(-.14,.04),(-.05,.07),(.07,.095)],iron)
    shaft(b,'CNC_tool',(x,1.86,-.30),(x,1.94,-.30),.017,iron)
    # Magazine uses a real annular cover, a visible inner carrier and distinct tools.
    e_turn(b,'Hero_Magazine_rear',(-2.92,2.00,-1.03),'x',[(-.26,.51),(-.21,.60),(.22,.60),(.29,.50)],iron)
    annulus(b,'Hero_Magazine_face',(-3.23,2.00,-1.03),'x',.43,.59,.06,stainless,n=lod_pick(b,32,20,12))
    for p in circle_points((-3.21,2.0,-1.03),'x',.36,lod_pick(b,12,8,6)):
        e_turn(b,'Magazine_tool',p,'x',[(-.16,.027),(-.08,.044),(.04,.044)],stainless)
    h_box(b,'Magazine_mount',(-2.73,1.63,-1.03),(.40,.38,.80),iron)
    def changer():
        # Parked side bay; its 180-degree rotation remains clear of spindle and housing.
        shaft(b,'Changer_hub',(-2.22,2.03,-.86),(-2.22,2.03,-.67),.07,iron)
        h_box(b,'Changer_arm',(-2.22,2.03,-.64),(.60,.07,.07),iron)
        for xx in (-2.49,-1.95):annulus(b,'Changer_gripper',(xx,2.03,-.64),'z',.035,.063,.10,iron,n=lod_pick(b,12,8,6))
    moving(b,'ToolChanger',(-2.22,2.03,-.64),changer)
    shaft(b,'CNC_pendant_arm',(.20,2.43,.25),(.56,2.43,.55),.045,stainless)
    shaft(b,'CNC_pendant_drop',(.56,2.43,.55),(.56,1.98,.55),.045,stainless)
    h_box(b,'CNC_pendant',(.56,1.72,.55),(.40,.56,.15),stainless,.03)
    h_box(b,'CNC_pendant_display',(.56,1.82,.635),(.29,.20,.02),iron)
    if b.lod=='near':
        for xx in (.46,.56,.66):
            for yy in (1.53,1.61):b.cyl('CNC_pendant_key',(xx,yy,.64),.017,.02,iron,axis='z',n=6)


def h_edm(b):
    h_box(b,'EDM_base',(1.65,.65,.80),(1.80,.30,1.60),iron,.04)
    h_box(b,'EDM_column',(2.28,1.65,.62),(.40,1.70,1.05),stainless,.04)
    h_box(b,'EDM_upper_bridge',(1.70,2.50,.55),(1.56,.42,.78),blue,.04)
    h_box(b,'EDM_roof',(1.70,2.77,.55),(1.62,.12,.86),stainless,.02)
    h_box(b,'EDM_knee',(1.49,.91,.85),(1.10,.22,.95),stainless,.025)
    # Three steel sides, true west window and a submerged-fixture tray.
    open_tray(b,'EDM_work_tank',(1.43,1.24,.85),(1.04,.48,.92),stainless,.035)
    for ob in list(b.col.objects):
        if ob.name.split('.')[0]=='EDM_work_tank_west':bpy.data.objects.remove(ob,do_unlink=True)
    # Window in the west tank wall, built in the X-normal plane.
    for zz in (.405,1.295):h_box(b,'EDM_window_post',(.927,1.24,zz),(.04,.48,.03),stainless)
    for yy in (1.015,1.465):h_box(b,'EDM_window_rail',(.927,yy,.85),(.04,.03,.88),stainless)
    h_box(b,'EDM_window',(.927,1.24,.85),(.015,.42,.84),glass)
    h_box(b,'EDM_work_blank',(1.35,1.28,.85),(.22,.14,.23),iron)
    # Wire guides are outboard of the bridge; no wire tunnels through solid casting.
    def wire():
        h_box(b,'Wire_upper_slide',(1.35,2.14,1.01),(.24,.28,.23),stainless,.02)
        e_turn(b,'Wire_upper_nozzle',(1.35,1.88,.85),'y',[(-.16,.032),(-.09,.06),(.16,.065)],stainless)
        e_turn(b,'Wire_lower_nozzle',(1.35,1.12,.85),'y',[(-.045,.06),(.035,.06),(.075,.025)],stainless)
        shaft(b,'Wire_cutting_wire',(1.35,1.14,.85),(1.35,1.75,.85),.004,iron)
    moving(b,'WireHead',(1.35,1.65,.85),wire)
    h_box(b,'EDM_head_mount',(1.68,2.14,.85),(.48,.18,.22),stainless)
    for y in (1.88,1.28):
        b.cyl('EDM_wire_spool',(2.52,y,.65),.125,.09,iron,axis='x',n=lod_pick(b,20,12,8))
        b.cyl('EDM_spool_flange',(2.57,y,.65),.15,.016,stainless,axis='x',n=lod_pick(b,20,12,8))
    e_pipe(b,'EDM_wire_feed',[(2.57,1.88,.65),(2.57,2.11,1.30),(1.35,2.11,1.30),(1.35,2.14,1.12)],.006,iron,bend=.04)
    e_pipe(b,'EDM_wire_return',[(1.35,1.05,.85),(1.35,.91,1.22),(2.57,.91,1.30),(2.57,1.28,.65)],.006,iron,bend=.04)
    # Closed dielectric supply/return and resin filters remain separate from CNC coolant.
    h_box(b,'EDM_DI_tank',(3.27,.83,1.44),(1.20,.94,.80),stainless,.025)
    for x in (2.98,3.30):
        e_turn(b,'EDM_DI_filter',(x,1.55,1.44),'y',[(-.25,.11),(-.20,.13),(.20,.13),(.25,.10)],stainless)
    b.cyl('EDM_resin_bottle',(3.62,1.52,1.44),.115,.43,stainless,n=lod_pick(b,16,10,6))
    e_pipe(b,'EDM_DI_supply',[(3.00,1.30,1.44),(2.77,1.52,1.56),(2.02,1.52,1.56),(1.82,1.35,1.26)],.034,stainless)
    e_pipe(b,'EDM_DI_return',[(1.90,1.09,1.15),(2.52,.86,1.60),(3.55,.86,1.60)],.035,stainless)


def h_robot(b):
    h_box(b,'Robot_sole',(-.4,.39,1.05),(.74,.08,.74),iron,.02)
    e_turn(b,'Robot_pedestal',(-.4,.68,1.05),'y',[(-.25,.30),(-.19,.28),(.23,.23),(.30,.23)],stainless)
    def arm():
        p=[(-.4,1.08,1.05),(-.4,1.40,1.05),(-.68,2.13,1.18),(-1.31,1.92,1.25),(-1.51,1.70,1.25)]
        h_box(b,'Accent_03_Robot_shoulder',(-.4,1.26,1.05),(.24,.24,.20),robot_orange,.02)
        b.cyl('Accent_03_Robot_base',p[0],.235,.20,robot_orange,n=lod_pick(b,24,14,8))
        for i,(a,c) in enumerate(zip(p[1:-1],p[2:])):
            aa,cc=Vector(a),Vector(c);t=(cc-aa).normalized()
            b.beam('Accent_03_Robot_link_'+str(i),tuple(aa+t*.10),tuple(cc-t*.07),(.13,.11,.075)[i],robot_orange)
        for i,q in enumerate(p[1:]):
            rr=(.205,.16,.12,.08)[i]
            b.cyl('Robot_joint_'+str(i),q,rr,.20,iron,axis='z',n=lod_pick(b,24,14,8))
            b.cyl('Accent_03_Robot_joint_cover',tuple(Vector(q)+Vector((0,0,.11))),rr*.80,.035,robot_orange,axis='z',n=lod_pick(b,20,12,8))
        h_box(b,'Robot_gripper',(-1.51,1.65,1.25),(.22,.12,.18),iron,.02)
        for x in (-1.59,-1.43):h_box(b,'Robot_finger',(x,1.52,1.25),(.035,.16,.12),iron)
    moving(b,'RobotArm',(-.4,.98,1.05),arm)
    e_pipe(b,'Accent_06_Robot_umbilical',[(-.4,.62,1.18),(-.15,1.11,1.24),(-.25,1.56,1.23),(-.60,2.24,1.36),(-1.25,2.01,1.43)],.027,cable_black,bend=.12)


def h_chip_services(b):
    a=(.25,.78,-1.00);c=(2.42,1.94,-1.00)
    # Slat chain lies in an open trough; it has thickness, not a square beam pretending to be a belt.
    h_run(b,'Chip_trough',[a,c],.48,.20,stainless)
    def belt():
        h_run(b,'Chip_belt',[(.25,.82,-1.0),(2.42,1.98,-1.0)],.40,.025,iron,True)
        for i in range(lod_pick(b,16,9,5)):
            q=Vector(a).lerp(Vector(c),(i+.5)/lod_pick(b,16,9,5));q.y+=.073
            h_box(b,'Chip_cleat',tuple(q),(.028,.04,.38),iron)
        b.cyl('Chip_sprocket',(2.42,1.94,-1.0),.13,.38,iron,axis='z',n=lod_pick(b,20,12,8))
    moving(b,'ChipConveyor',(2.42,1.94,-1.0),belt)
    for x in (.72,2.20):
        y=.78+(1.94-.78)*(x-.25)/(2.42-.25)-.085
        for z in (-1.20,-.80):h_box(b,'Chip_trestle',(x,(y+.35)/2,z),(.065,y-.35,.065),iron)
    h_box(b,'Briquetter_frame',(2.86,.90,-1.0),(.78,1.10,.65),iron,.035)
    h_box(b,'Briquetter_service',(2.86,1.06,-.655),(.61,.80,.045),stainless,.015)
    frustum(b,'Briquetter_hopper',(2.68,1.55,-1.0),(.30,.26),(.66,.54),.32,stainless,True)
    h_box(b,'Briquetter_motor_bracket',(3.27,.90,-1.0),(.64,.09,.30),iron)
    f_motor(b,'Briquetter_motor',(3.40,1.07,-1.0),'x',.13,.38)
    # A covered powered cross-run has supported corners; only the final port drop is gravity-fed.
    points=[(3.23,1.35,-1.0),(4.15,1.35,-1.0),(4.15,1.35,2.13),(2.0,1.25,2.13),tuple(port_back('swarf_out'))]
    path=rounded_path(points,.20,lod_pick(b,4,2,1))
    # Preserve exact opening boundaries on the straight section at every LOD.
    for x in (3.40,2.94):
        for i in range(len(path)-1):
            if path[i][2]>2 and path[i+1][2]>2 and path[i][0]>x>path[i+1][0]:
                t=(x-path[i][0])/(path[i+1][0]-path[i][0])
                path.insert(i+1,tuple(Vector(path[i]).lerp(Vector(path[i+1]),t)));break
    h_run(b,'Solids_tunnel',path,.38,.24,stainless,roof_open=True)
    for x,z in ((4.15,-1.0),(4.15,1.0),(4.15,2.13),(2.0,2.13)):
        for dx in (-.23,.23):h_box(b,'Solids_leg',(x+dx,.78,z),(.055,.86,.055),iron)
    for z in (-1.0,2.13):
        h_box(b,'Solids_corner_drive',(4.15,1.37,z),(.34,.32,.34),iron,.02)
        f_motor(b,'Solids_motor',(4.15,1.70,z),'y',.075,.24)
    h_box(b,'EDM_residue_press',(3.17,.76,2.52),(.64,.82,.34),stainless,.025)
    e_pipe(b,'EDM_filter_residue',[(3.30,1.30,1.72),(3.30,1.65,1.72),(3.30,1.65,2.52),(3.17,1.17,2.52)],.075,stainless)
    h_run(b,'EDM_pressed_solids',[(3.17,1.17,2.70),(3.17,2.10,2.13)],.13,.13,stainless)
    f_motor(b,'EDM_residue_lift_motor',(3.17,1.10,2.66),'z',.065,.14)
    # Open four-wall receiving boot aligns with the omitted main-tunnel roof panel.
    v=[(x,y,z) for y in (0,1) for x,z in ((3.40,1.94),(2.94,1.94),(2.94,2.32),(3.40,2.32))]
    v=[(x-.005575,1.70 if y else 1.25+(x-2.0)*.1/2.15+.11987,z) for x,y,z in v]
    surface(b,'EDM_residue_boot',v,[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],stainless)
    # CNC coolant plant is below the north rear, with a distinct supply and return.
    h_box(b,'Coolant_tank',(.35,.78,-2.45),(1.55,.84,.55),stainless,.025)
    h_box(b,'Coolant_paper_filter',(.15,1.28,-2.45),(.82,.16,.50),stainless,.015)
    b.cyl('Coolant_paper_roll',(-.10,1.45,-2.45),.12,.45,iron,axis='z',n=lod_pick(b,20,12,8))
    f_motor(b,'Coolant_pump',(.90,1.45,-2.45),'y',.11,.35)
    e_pipe(b,'Coolant_external_feed',[port_back('coolant_in'),(-2,.65,2.45),(-1.55,.42,2.26),(-1.55,.42,-2.43),(-.38,.65,-2.43)],.037,stainless)
    e_pipe(b,'Coolant_pressure_feed',[(.90,1.28,-2.45),(.90,2.02,-2.42),(-1.2,2.02,-2.42),(-1.2,2.55,-1.94),(-1.2,2.60,-.30)],.031,stainless)
    e_pipe(b,'Coolant_return',[(-1.15,.62,-1.80),(-1.15,.49,-2.42),(.35,.49,-2.42)],.039,stainless)
    for z in (-2.35,-2.22):b.cyl('Accent_07_Coolant_band',(-1.2,2.12,z),.044,.10,AIR,axis='z',n=8)
    h_box(b,'Chiller',(2.2,1.07,-2.22),(.85,1.44,.72),stainless,.03)
    for y in (0.70,.83,.96,1.09,1.22,1.35):h_box(b,'Chiller_louvre',(2.2,y,-1.85),(.62,.045,.028),iron)
    b.cyl('Chiller_fan',(2.2,1.81,-2.22),.28,.03,iron,n=lod_pick(b,24,14,8))
    e_pipe(b,'CNC_chiller_heat',[(.55,.92,-2.48),(1.4,.92,-2.48),(1.78,.92,-2.22)],.025,stainless)
    e_pipe(b,'EDM_chiller_heat',[(3.55,.99,1.44),(3.73,.99,.73),(3.73,.99,-2.22),(2.60,.99,-2.22)],.025,stainless)


def h_mist(b):
    h_box(b,'CNC_roof_filter',(-1.20,3.56,-.85),(.76,.52,.68),stainless,.025)
    e_pipe(b,'Mist_CNC',[(-1.2,3.81,-.85),(-1.2,4.08,-.85),(-.65,4.08,-1.85),(3.5,4.08,-1.85)],.175,stainless,sides=12,bend=.30)
    e_pipe(b,'Mist_EDM',[(1.70,2.84,.55),(1.70,3.30,.55),(3.50,3.30,-1.85),(3.50,4.08,-1.85)],.15,stainless,sides=10,bend=.28)
    h_box(b,'Mist_foot',(3.5,.40,-1.85),(.50,.10,.50),iron,.02)
    b.cyl('Mist_stack',(3.5,2.83,-1.85),.175,4.76,stainless,n=lod_pick(b,28,16,10))
    b.cyl('Mist_painted_shroud',(3.5,3.44,-1.85),.25,.70,blue,n=lod_pick(b,24,14,8))
    for x in (-.45,2.85):
        shaft(b,'Mist_cross_support',(x,3.30 if x<0 else .35,-1.85),(x,3.89,-1.85),.055,iron)
        e_arc(b,'Mist_saddle',(x,4.08,-1.85),'x',.18,.225,.20,math.radians(210),math.radians(330),iron)
    annulus(b,'Mist_open_cowl',(3.5,5.18,-1.85),'y',.18,.27,.055,stainless,n=lod_pick(b,28,16,10))
    b.cyl('Mist_rain_cap',(3.5,5.30,-1.85),.30,.045,stainless,n=lod_pick(b,28,16,10))
    for dx in (-.21,.21):shaft(b,'Mist_cowl_stay',(3.5+dx,5.16,-1.85),(3.5+dx,5.28,-1.85),.012,iron)
    h_box(b,'Accent_01_LED_backing',(3.705,3.65,-1.85),(.05,2.40,.09),iron)
    h_box(b,'Accent_01_LED_strip',(3.736,3.65,-1.85),(.012,2.36,.035),led_teal)
    stack_light(b,'Accent_05_Beacon',(3.5,5.28,-1.85),pole=.45)


def h_guard_and_controls(b):
    # Steel kick panels plus genuinely glazed upper windows: no solid box behind glass.
    for i,x in enumerate((-3.63,-2.42,-.52)):
        w=1.12 if i<2 else 1.60
        h_box(b,'Guard_kick',(x,.82,2.51),(w,.82,.045),stainless)
        h_frame(b,'Guard_window',x,1.77,2.51,w,1.05,stainless,True)
        for xx in (x-w/2,x+w/2):h_box(b,'Guard_post',(xx,1.37,2.51),(.06,2.04,.06),iron)
        h_box(b,'Accent_02_Guard_LED',(x,2.32,2.54),(w,.018,.018),led_teal)
    for x,z in ((-3.65,-.50),(-3.65,.50),(-.85,2.50),(.65,2.50)):
        h_box(b,'Accent_04_Light_curtain',(x,1.24,z),(.065,1.78,.065),safety_yellow)
        h_box(b,'Light_curtain_sole',(x,.385,z),(.18,.07,.18),iron)
    # Cabinets face the aisle; their side walls leave the magazine and stock conveyor clear.
    for x in (-4.23,-3.39):
        h_box(b,'Control_cabinet',(x,1.37,-2.23),(.76,2.04,.55),stainless,.025)
        f_panel(b,'Control_door',(x,1.37,-1.94),(.67,1.91,.035),stainless)
        if b.lod!='far':
            for y in (.76,.86,.96,1.06):h_box(b,'Control_louvre',(x,y,-1.912),(.46,.022,.015),iron)
        for dx in (-.12,0,.12):b.cyl('Control_selector',(x+dx,1.55,-1.89),.025,.025,iron,axis='z',n=8)
    h_box(b,'Control_aux_cabinet',(-4.23,1.37,-1.62),(.76,2.04,.55),stainless,.025)
    h_box(b,'Control_aux_panel',(-4.23,1.55,-1.33),(.40,.35,.035),cabinet_grey)
    # Metrology bridge spans the conveyor, with probe parked above a fixture.
    for z in (-.58,.58):h_box(b,'Metrology_post',(3.44,1.16,z),(.10,1.62,.10),stainless,.02)
    h_box(b,'Metrology_bridge',(3.44,1.94,0),(.28,.16,1.26),stainless,.02)
    h_box(b,'Accent_02_Metrology_LED',(3.28,1.95,0),(.02,.04,.90),led_teal)
    shaft(b,'Metrology_probe',(3.44,1.20,0),(3.44,1.87,0),.025,stainless)
    b.cyl('Metrology_dial',(3.27,1.55,.22),.07,.045,stainless,axis='x',n=lod_pick(b,20,12,8))
    h_box(b,'Accent_06_Cable_tray',(-.15,.58,-2.71),(8.28,.055,.09),iron)
    for name,end in [('CNC',(-2.45,.78,-1.8)),('EDM',(2.3,.60,.60)),('Pump',(.90,1.24,-2.45)),('Robot',(-.4,.63,1.05))]:
        x=end[0]
        e_pipe(b,'Accent_06_'+name+'_cable',[(-3.40,.60,-2.69),(x,.60,-2.69),(x,.43,-2.1),(x,.43,end[2]),end],.022,cable_black,bend=.08)



def h_finish_materials(b):
    """G4 component map; surface edits use the shared guarded helper."""
    import industrial_finishes
    def choose(ob, material):
        token=material.get('token');name=ob.name.split('.')[0];assembly=ob.get('assembly','Static')
        if token=='Shared_Concrete':return 'FineConcrete'
        if token=='Shared_BlueShell':return 'CleanEnamel'
        if token not in ('Shared_Stainless','Shared_Iron'):return None
        if assembly in ('Trunnion','WireHead'):return 'PolishedMetal'
        if assembly in ('RobotArm','ToolChanger'):return 'DarkAlloy'
        if name.startswith(('Control_','Hero_CNC_rear','Hero_CNC_left','Hero_CNC_right','Hero_CNC_side','Hero_CNC_roof','CNC_door_lower','EDM_roof','Guard_kick','CNC_roof_filter','Chiller','EDM_residue_press','Solids_tunnel','EDM_residue_boot','EDM_pressed_solids','Briquetter_service')):return 'SheetGrey'
        if name.startswith(('Mist_CNC','Mist_EDM','Mist_stack','Mist_open_cowl','Mist_rain_cap','Magazine_tool','CNC_spindle','CNC_vertical_way','Metrology_probe','Metrology_dial')) or '_roller' in name:return 'PolishedMetal'
        if name.startswith(('Hero_CNC_base','CNC_cast','EDM_base','EDM_column','EDM_knee','CNC_trunnion','Hero_Magazine','Chip_sprocket')):return 'DarkAlloy'
        return 'SatinSteel'
    industrial_finishes.apply(b.col.objects,project,paint,choose,
        uv_scale=lambda ob,old,name:1.0 if name=='FineConcrete' else 4.0,weathering_retention=.15)


def machining_finishes(b,grade):
    """Technology-appropriate finish assignments, preserving glass/abrasives/ports."""
    import industrial_finishes
    def choose(ob, material):
        token=material.get('token');name=ob.name.split('.')[0];assembly=ob.get('assembly','Static')
        if token=='Shared_Concrete':return 'FineConcrete'
        if grade==1:
            return 'ForgedIron' if token=='Shared_Iron' else None
        if token=='Shared_BlueShell':return 'CleanEnamel'
        if token=='Accent_CabinetGrey':return 'CoatedCabinet'
        if token not in ('Shared_Iron','Shared_Stainless','Local_MachinePaint'):return None
        # One functional finish per moving group prevents multiplying articulated draw surfaces.
        if assembly!='Static':
            return 'PolishedMetal' if assembly in ('GrinderTable','SurfaceTable','MillSpindle','ShaperRam') else 'DarkAlloy'
        if token=='Local_MachinePaint':return 'DarkAlloy'
        if any(word in name.lower() for word in ('roller','workpiece','spindle','quill','arbor','slide','shaft','crossbar','gantry_bar')):return 'PolishedMetal'
        if token=='Shared_Stainless':return 'SatinSteel'
        return 'DarkAlloy'
    # Earlier builders have already tripled iron UVs. Resolve from that existing scale.
    def scale(ob,old,name):
        if name=='FineConcrete':return 1.0
        return 4.0/3.0 if old.get('token')=='Shared_Iron' else 4.0
    industrial_finishes.apply(b.col.objects,project,paint,choose,uv_scale=scale,
        weathering_retention={1:.7,2:.35,3:.2}[grade])


def build_g4(b):
    h_pad(b);h_cnc(b);h_edm(b);h_robot(b);h_chip_services(b);h_mist(b);h_guard_and_controls(b);h_finish_materials(b)

def build(b):
    if SPEC['id'] == 'machine_tool_g1':
        build_g1(b)
        machining_finishes(b,1)
        return
    if SPEC['id'] == 'machine_tool_g2':
        build_g2(b)
        machining_finishes(b,2)
        return
    if SPEC['id'] == 'machine_tool_g3':
        build_g3(b)
        machining_finishes(b,3)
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
    for col in bpy.data.collections:
        if col.name.endswith('near_editable'):
            sizes=[]
            for ob in col.objects:
                if ob.type=='MESH':ob.data.calc_loop_triangles();sizes.append((len(ob.data.loop_triangles),ob.name))
            print('TOP_COMPONENT_COSTS',sorted(sizes,reverse=True)[:25])
    raise
