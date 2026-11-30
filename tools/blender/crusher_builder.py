"""Dimensioned crusher family. Build coordinates are X east, Y up and Z south."""
from pathlib import Path
import math
import sys

project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(), 'candidate_kit', 'exec'))
import industrial_finishes

G = SPEC['grade']
PIVOTS.clear()
for metal, finish in [(iron, 'ForgedIron'), (concrete, 'FineConcrete')]:
    industrial_finishes.bind(metal, project, finish)

def box(b,n,p,d,m):
    return b.box(n,p,d,m,bevel=.009 if b.lod=='near' else 0)

def cyl(b,n,p,r,h,m,axis='y',sides=32):
    return b.cyl(n,p,r,h,m,axis=axis,n=lod_pick(b,sides,max(12,sides//2),8))

def post(b,n,x,z,top,w=.20,m=iron):
    box(b,n+'_Foot',(x,.22,z),(w*2.4,.16,w*2.4),concrete)
    box(b,n+'_Sole',(x,.34,z),(w*2,.09,w*2),iron)
    box(b,n,(x,(top+.37)/2,z),(w,top-.37,w),m)

def batch(b,n,items,m):
    vertices=[]; faces=[]
    for (x,y,z),(w,h,d) in items:
        k=len(vertices)
        vertices.extend((x+i*w/2,y+j*h/2,z+t*d/2) for i,j,t in [(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1),(-1,1,-1),(1,1,-1),(1,1,1),(-1,1,1)])
        faces.extend(tuple(k+i for i in row) for row in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
    if items:return surface(b,n,vertices,faces,m,False)

def rail(b,n,points,y):
    handrail(b,n,points,y,height=.92,m=iron,post_spacing=1.55)

def stairs(b,n,x,z,y,w,mat,from_west=False):
    count=math.ceil((y-.20)/.18)
    run=count*.27
    def point(across,height,down):
        if from_west:
            return (x-down,height,z+across)
        return (x+across,height,z+down)
    tread=(.283,.092,w) if from_west else (w,.092,.283)
    for j in range(count):
        ht=.2+(j+1)*(y-.2)/count
        box(b,n+'_Tread',point(0,ht-.046,run-(j+.5)*.27),tread,mat)
    for side in (-w/2,w/2):
        b.beam(n+'_Stringer',point(side,.17,run),point(side,y-.13,0),.12,mat)
        for j in range(4):
            fraction=j/3
            ht=.2+(y-.2)*fraction
            down=run*(1-fraction)
            b.beam(n+'_Newel',point(side,ht,down),point(side,ht+.92,down),.051,iron)
        b.beam(n+'_Handrail',point(side,1.12,run),point(side,y+.92,0),.050,iron)

def climb(b,n,x,z,y0,y1):
    # Deck starts immediately beyond the ladder. Only the two stiles continue past it.
    for dx in (-.29,.29):
        b.beam(n+'_Stile',(x+dx,y0+.04,z),(x+dx,y1+.92,z),.043,iron)
    for i in range(1,math.ceil((y1-y0)/.28)+1):
        h=min(y1,y0+i*.28)
        shaft(b,n+'_Rung',(x-.29,h,z),(x+.29,h,z),.019,iron)

def deckpan(b,n,x1,x2,z1,z2,y,mat):
    box(b,n+'_Underframe',((x1+x2)/2,y-.13,(z1+z2)/2),(x2-x1,.22,z2-z1),iron)
    count=math.ceil((x2-x1)/(.24 if G==1 else .40))
    w=(x2-x1)/count
    batch(b,n+'_Decking',[((x1+(i+.5)*w,y-.018,(z1+z2)/2),(w-.012,.064,z2-z1)) for i in range(count)],mat)

def ring(b,n,p,axis,r,depth,mat,thick=.045):
    return annulus(b,n,p,axis,r-thick,r,depth,mat,n=lod_pick(b,64,36,20))

def channel(b,n,p,q,width,depth,mat=iron,lid=False):
    # Open square-ended trough, with a separate closed cover where specified.
    p,q=Vector(p),Vector(q); direct=(q-p).normalized()
    side=Vector((direct.z,0,-direct.x)).normalized()
    if side.length<.1:side=Vector((1,0,0))
    up=direct.cross(side).normalized()
    if up.y<0:up=-up
    def pt(a,x,y):return tuple(a+side*x+up*y)
    for a,d in [((-width/2,0),(width/2,0)),((-width/2,depth),(-width/2,0)),((width/2,0),(width/2,depth))]+([((width/2,depth),(-width/2,depth))] if lid else []):
        surface(b,n,[pt(p,*a),pt(p,*d),pt(q,*d),pt(q,*a)],[(0,1,2,3)],mat,False)
    for s in (-1,1):
        b.beam(n+'_Angle',pt(p,s*width/2,depth),pt(q,s*width/2,depth),.055,mat)
    if lid and b.lod!='far':
        count=max(1,round((q-p).length/1.12))
        for j in range(count+1):
            mid=p.lerp(q,j/count)
            b.beam(n+'_Cover_strap',pt(mid,-width/2,depth+.012),pt(mid,width/2,depth+.012),.045,dark)

def hopper(b,n,x,z,bottom,top,lo,hi,m):
    levels=[[(x+i*w/2,y,z+j*d/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for y,(w,d) in [(bottom,lo),(top,hi)]]
    low,high=levels
    for i in range(4):
        j=(i+1)%4
        surface(b,n,[low[i],low[j],high[j],high[i]],[(0,1,2,3)],m,False)
        b.beam(n+'_Rim',high[i],high[j],.075,m)
        b.beam(n+'_Edge',low[i],high[i],.045,iron)

def base(b):
    w,d=SPEC['body_size_m']
    origin_x=-.5 if G==1 else 0.0
    box(b,'Foundation',(origin_x,.075,0),(w,.15,d),concrete)
    nx=round(w/(1.18 if G==1 else 2.50));nz=round(d/(.9 if G==1 else 2.05))
    flags=[]
    service_plates=[]
    for j in range(nz):
        edges=[-w/2]+[-w/2+(i+(.5 if j%2 else 1))*w/nx for i in range(nx) if (i+(.5 if j%2 else 1))<nx]+[w/2]
        for left,right in zip(edges,edges[1:]):
            row=service_plates if G==2 and 2<=j<nz-2 else flags
            row.append(((origin_x+(left+right)/2,.173,-d/2+(j+.5)*d/nz),(right-left-.018,.046,d/nz-.019)))
    batch(b,'Bonded_floor_flags',flags,concrete)
    if service_plates:
        batch(b,'Mill_service_apron_plates',service_plates,iron)
    for p in SPEC['ports']:port_fitting(b,p)

def elevator(b,n,x,z,h,timber=False):
    w=1.13 if timber else 1.52; d=w*.93
    mat=wood if timber else iron
    box(b,n+'_Boot',(x,.63,z),(w+.16,.89,d+.15),iron)
    box(b,n+'_Leg',(x,(h+.65)/2,z),(w,h-.65,d),mat)
    for dx in (-w/2,w/2):
        for dz in (-d/2,d/2):box(b,n+'_Corner_iron',(x+dx,(h+.65)/2,z+dz),(.068,h-.65,.068),iron)
    for j in range(1,6):
        yy=.55+j*(h-.55)/6
        for sg in (-1,1):
            box(b,n+'_Strap',(x,yy,z+sg*d/2),(w+.10,.10,.052),iron if timber else dark)
            box(b,n+'_Strap',(x+sg*w/2,yy,z),(.052,.10,d+.06),iron if timber else dark)
            if b.lod=='near':
                for dx in (-.4,.4):cyl(b,n+'_Strap_bolt',(x+dx*w,yy,z+sg*(d/2+.042)),.035,.048,iron,'z',6)
    cyl(b,n+'_Head_hood',(x,h,z),d*.52,w+.08,iron,'x')
    def rotor():
        cyl(b,n+'_Head_axle',(x,h,z),.12,w+.52,iron,'x')
        spoked_wheel(b,n+'_Head_wheel',(x+w/2+.15,h,z),'x',d*.38,.055,.10,6,m=iron)
    moving(b,'ElevatorChain',(x,h,z),rotor)
    for yy in (1.04,h-.68):
        box(b,n+'_Access_door',(x,yy,z+d/2+.045),(w*.68,.59,.065),dark)
        box(b,n+'_Access_pull',(x+w*.19,yy,z+d/2+.10),(.05,.19,.06),iron)


def jaw_crusher(b):
    base(b)
    # Brick walls leave an actual discharge passage below the V.
    for x in (-2.97,.97):
        box(b,'Jaw_foundation',(x,.34,.15),(1.20,.27,3.90),concrete)
        box(b,'Jaw_brickwork',(x,.83,.15),(1.13,.82,3.72),brick)
        box(b,'Jaw_soleplate',(x,1.29,.15),(1.25,.15,3.82),iron)
        for zz in (-1.46,1.76):
            cyl(b,'Foundation_anchor',(x,1.42,zz),.079,.16,iron,'y',6)
    cx=-1.0; pivot=(cx,3.24,-.18); ecc=(cx,3.16,-.85)
    for xx in (-2.30,.30):
        # Cast cheek contour and raised ribs.
        outline=[(-1.63,1.33),(1.60,1.33),(1.76,1.59),(1.51,2.65),(1.29,3.22),(.98,3.45),(-.56,3.49),(-1.27,3.26),(-1.57,2.45)]
        pts=[(xx+dx,y,z) for dx in (-.125,.125) for z,y in outline];N=len(outline)
        b.volume('Hero_Cast_cheek',pts,[tuple(range(N)),tuple(reversed(range(N,2*N)))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)],iron)
        for zz in (-1.15,-.35,.56,1.22):
            b.beam('Hero_Cast_web',(xx,1.44,zz+.16),(xx,3.09,zz),.16,iron)
        box(b,'Frame_foot',(xx,1.44,.10),(.60,.17,3.51),iron)
    for zz in (-1.39,1.37):
        box(b,'Frame_cross_tie',(cx,1.64,zz),(2.60,.32,.26),iron)
    def teeth(n,topz,lowz):
        for i in range(lod_pick(b,16,12,9)):
            ct=lod_pick(b,16,12,9)
            xx=-2.16+(i+.5)*2.32/ct
            b.beam(n+'_Flute',(xx,1.72,lowz),(xx,3.26,topz),2.08/ct,iron)
    teeth('Hero_Fixed_jaw',1.22,.53)
    moving(b,'SwingJaw',pivot,lambda:teeth('Hero_Swing_jaw',-.18,.33))
    for xx in (-2.31,.31):
        cyl(b,'Jaw_pivot_boss',(xx,3.24,-.18),.29,.37,iron,'x')
    def flywheels():
        cyl(b,'Eccentric_shaft',ecc,.18,4.68,iron,'x')
        for xx in (-2.86,.86):
            spoked_wheel(b,'Hero_Flywheel',(xx,3.16,-.85),'x',1.29,.14,.27,8,hub_r=.27,spoke_w=.11,m=iron)
            ring(b,'Turned_flywheel_rim',(xx,3.16,-.85),'x',1.30,.245,dark,.032)
        cyl(b,'Driven_pulley',(-3.35,3.16,-.85),.3375,.245,iron,'x')
    moving(b,'Flywheels',ecc,flywheels)
    def linkage():
        for xx in (-1.93,-.07):
            b.beam('Pitman_forging',(xx,3.16,-.85),(xx,1.89,-.74),.22,iron)
            b.beam('Front_toggle',(xx,1.89,-.74),(xx,1.72,.28),.13,dark)
            b.beam('Rear_toggle',(xx,1.89,-.74),(xx,1.77,-1.40),.13,dark)
    moving(b,'Pitman',ecc,linkage)
    for xx in (-2.46,.46):
        for yy,zz in [(1.62,-1.27),(1.65,1.30),(2.50,1.40),(2.88,-1.32),(3.24,.98)]:
            cyl(b,'Cheek_cast_washer',(xx,yy,zz),.122,.083,dark,'x')
            cyl(b,'Cheek_retaining_nut',(xx+(-.055 if xx<0 else .055),yy,zz),.077,.074,iron,'x',6)
    # A handful of coarse stones in the bite leaves the shape of both jaw plates visible.
    if b.lod!='far':
        for i in range(10):
            x=-1.91+random.random()*1.55
            b.lump('Ore_at_jaw',(x,3.13+random.uniform(-.07,.09),.37+random.uniform(-.15,.16)),(.17,.13,.15),refractory)
    hopper(b,'Hero_Blue_feed_box',cx,.43,3.30,3.96,(2.28,1.43),(2.60,1.80),blue)
    for a0 in (-2.19,.19):
        for zz in (-.30,1.18):b.beam('Feed_box_stay',(a0,3.16,zz),(a0,3.82,zz),.08,iron)
    shaft(b,'Line_shaft',(-7.68,1.05,0),(-3.03,1.05,0),.115)
    for xx in (-7.0,-4.19):
        box(b,'Drive_stone',(xx,.49,0),(.63,.59,.83),brick)
        pillow_block(b,'Split_drive_bearing',(xx,1.05,0),'x',.13,iron,foot_to=.74)
    cyl(b,'Crowned_driver',(-3.35,1.05,0),.825,.24,iron,'x')
    belt(b,'Leather_drive',(-3.35,1.05,0),.825,(-3.35,3.16,-.85),.3375,'x',.22,.026,brown)
    for xx in (-2.35,.35):
        pillow_block(b,'Eccentric_bearing',(xx,3.16,-.85),'x',.17,iron,foot_to=2.83)
    box(b,'Oil_board',(cx,2.03,1.55),(1.78,.53,.10),iron)
    for i in range(4):
        xx=cx-.66+.44*i
        cyl(b,'Accent_Oil_glass',(xx,2.29,1.65),.07,.17,brass)
        cyl(b,'Accent_Drip_lid',(xx,2.40,1.65),.091,.043,brass)
        pipe(b,'Metered_oil_line',[(xx,2.18,1.65),(xx,1.88,1.65),(xx,1.88,1.38)],.018,copper,bend=.05)
    handwheel(b,'Jaw_gap_adjustment',(cx,1.89,1.79),'z',.24,iron)
    elevator(b,'Timber_bucket_elevator',3.2,-1.40,5.91,True)
    # Surface power transfer stays on the landward side of the elevator leg.
    for xx in (-3.74,2.55,3.99):
        post(b,'Countershaft_trestle',xx,-2.12,3.05,.18,wood)
        pillow_block(b,'Countershaft_cap',(xx,3.21,-2.12),'x',.092,iron,foot_to=3.03)
    shaft(b,'Countershaft',(-4.03,3.21,-2.12),(4.12,3.21,-2.12),.085)
    for xx,cy,cz,r in [(-3.93,1.05,0,.29),(-3.93,3.21,-2.12,.23),(3.95,3.21,-2.12,.33),(3.95,5.91,-1.40,.32)]:
        cyl(b,'Secondary_pulley',(xx,cy,cz),r,.135,iron,'x')
    belt(b,'Countershaft_drive',(-3.93,1.05,0),.29,(-3.93,3.21,-2.12),.23,'x',.12,.018,brown)
    belt(b,'Elevator_head_drive',(3.95,3.21,-2.12),.33,(3.95,5.91,-1.40),.32,'x',.12,.018,brown)
    channel(b,'Timber_head_spout',(2.94,5.73,-1.38),(-.62,3.79,.42),.71,.47,wood,True)
    channel(b,'North_feed',(3,.76,-4.65),(3.17,.40,-1.86),.91,.32)
    hopper(b,'Receiving_hopper',3.09,-2.77,.40,.77,(.72,.70),(1.43,1.55),iron)
    for xx in (2.80,2.96,3.12,3.28,3.44):
        b.beam('Iron_grizzly',(xx,.75,-3.42),(xx,.69,-2.15),.065,iron)
    def screen():
        channel(b,'Suspended_screen',(-1,1.43,.45),(-1,1.06,2.46),1.60,.15,iron)
        for i in range(lod_pick(b,17,9,5)):
            z=.65+i*1.70/lod_pick(b,17,9,5)
            y=1.43-(z-.45)*.37/2.01
            box(b,'Screen_rods',(-1,y+.07,z),(1.54,.065,.046),dark)
    moving(b,'ScreenDeck',(-1,1.42,.48),screen)
    channel(b,'Product_chute',(-1,1.06,2.42),(-1,.76,4.71),.89,.22)
    for i in range(lod_pick(b,12,7,3)):
        z=2.75+i*.125
        b.lump('Sized_product',(-1+random.uniform(-.27,.27),1.07-(z-2.42)*.13+.055,z),(.080,.072,.065),refractory)
    channel(b,'Oversize_return',(-.23,1.12,2.30),(3.16,.48,-1.08),.28,.15,iron)
    channel(b,'Grizzly_bypass',(2.82,5.75,-1.18),(-.45,1.44,.75),.25,.16,iron,True)
    # Spaced planks and corner straps give the elevator a boxed timber construction.
    for xx in [2.77,3.02,3.27,3.52,3.70]:
        box(b,'Elevator_board_seam',(xx,3.17,-.853),(.016,4.78,.012),brown)
    for zz in [-1.81,-1.56,-1.31,-1.06]:
        box(b,'Elevator_board_seam',(2.62,3.17,zz),(.012,4.78,.015),brown)
    for xx in (-3.45,-2.99):
        for zz in (.78,1.15):post(b,'Belt_guard_foot',xx,zz,.87,.060)
    for j in range(15):
        xx=-3.49+j*.039
        b.beam('Belt_guard_grille',(xx,.88,1.11),(xx,1.76,.78),.016,iron)
    for yy,zz in [(.88,1.11),(1.76,.78)]:
        b.beam('Belt_guard_hoop',(-3.53,yy,zz),(-2.91,yy,zz),.051,iron)
    for xx in (4.10,6.08):
        for zz in (-2.25,-.15):post(b,'Gantry_post',xx,zz,3.19,.22,wood)
        b.beam('Gantry_sway_brace',(xx,.41,-2.25),(xx,3.05,-.15),.13,wood)
    deckpan(b,'Timber_gantry',3.89,6.25,-2.48,-.10,3.19,wood)
    stairs(b,'Gantry_stair',5.46,-.10,3.19,1.04,wood)
    rail(b,'Timber_gantry_guard',[(4.87,-.10),(3.94,-.10),(3.94,-2.42),(6.19,-2.42),(6.19,-.10),(6.04,-.10)],3.19)
    deckpan(b,'Head_service',3.91,5.16,-2.28,-1.16,5.40,wood)
    for xx in (3.99,5.06):
        for zz in (-2.20,-1.25):box(b,'Head_platform_post',(xx,4.29,zz),(.14,2.20,.14),wood)
    rail(b,'Head_guard',[(4.17,-1.18),(3.96,-1.18),(3.96,-2.20),(5.10,-2.20),(5.10,-1.18),(4.94,-1.18)],5.40)
    climb(b,'Head_service_ladder',4.55,-1.13,3.19,5.40)


def gear(b,n,x,y,z,r,width,count,phase_offset=0):
    # Each tooth shares both pitch-circle flanks with the rim. Centre distance sets the mesh.
    inner=r*.947; outer=r*1.018
    ring(b,n+'_Root',(x,y,z),'x',inner+.02,width,iron,.17 if r>1 else .07)
    verts=[];faces=[]
    for i in range(count):
        phase=math.tau*i/count+phase_offset
        pol=[(y+rad*math.cos(phase+a*math.tau/count),z+rad*math.sin(phase+a*math.tau/count)) for a,rad in [(-.43,inner),(-.23,outer),(.23,outer),(.43,inner)]]
        k=len(verts)
        verts.extend((xx,yy,zz) for xx in (x-width/2,x+width/2) for yy,zz in pol)
        faces.extend(tuple(k+j for j in f) for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
    surface(b,n+'_Tooth_ring',verts,faces,iron,False)

def screw(b,n,p,q,r):
    p=Vector(p);q=Vector(q);dir=(q-p).normalized()
    shaft(b,n+'_Casing',p,q,r,iron)
    ct=max(2,round((q-p).length/2.25))
    for i in range(ct+1):
        mid=p.lerp(q,i/ct)
        shaft(b,n+'_Flange',mid-dir*.042,mid+dir*.042,r+.065,dark)
        if i not in (0,ct) and i%2:
            post(b,n+'_Support',mid.x,mid.z,mid.y-r*.89,.16)
    shaft(b,n+'_Service_cap',p-dir*.16,p+dir*.02,r*1.07,iron)

# The 104-tooth girth and 18-tooth pinion share a 50 mm module.
MILL_AXIS_HEIGHT = 1.05 + math.sqrt((2.60 + .45)**2 - 1.25**2)
MESH_ANGLE = math.atan2(-1.25, MILL_AXIS_HEIGHT - 1.05)

def shell(b):
    y=MILL_AXIS_HEIGHT;z=-.25;segments=lod_pick(b,80,52,32)
    # Two half-courses of steel share the real trunnion axis, including the manhole.
    for half,m in [(0,blue),(1,iron)]:
        verts=[];faces=[]
        for i in range(segments//2+1):
            t=(half*math.pi)+i*math.tau/segments
            verts.extend([(x,y+2.34*math.sin(t),z+2.34*math.cos(t)) for x in (-4.94,4.94)])
            if i:faces.append((2*i-2,2*i-1,2*i+1,2*i))
        surface(b,'Hero_Riveted_shell',verts,faces,m,True)
    for xx in [-4.94,-3.30,-1.65,0,1.65,3.30,4.94]:
        ring(b,'Hero_Shell_seam',(xx,y,z),'x',2.372,.105,iron,.042)
        if b.lod!='far':
            for yy,zz in [(p[1],p[2]) for p in circle_points((xx,y,z),'x',2.375,lod_pick(b,36,18,8))]:
                norm=Vector((0,yy-y,zz-z)).normalized()
                mid=Vector((xx,yy,zz))
                shaft(b,'Shell_rivet',mid,mid+norm*.042,.047,iron)
    for sg in (-1,1):
        cyl(b,'Hero_Bolted_end_cover',(sg*4.95,y,z),2.32,.16,iron,'x',64)
        ring(b,'End_face_stiffener',(sg*5.05,y,z),'x',1.90,.09,dark,.10)
        cyl(b,'Trunnion_shoulder',(sg*5.20,y,z),.79,.56,iron,'x')
        ring(b,'Bearing_seal',(sg*5.50,y,z),'x',.67,.15,iron,.14)
        for pt in circle_points((sg*5.06,y,z),'x',2.18,lod_pick(b,28,14,8)):
            cyl(b,'End_cover_bolt',pt,.07,.095,dark,'x',6)
        cyl(b,'Trunnion_journal',(sg*6.05,y,z),.52,1.65,iron,'x')
    gear(b,'Hero_Girth_gear',-5.12,y,z,2.60,.28,104,MESH_ANGLE+math.pi)
    for xx in (-5.22,-5.02):ring(b,'Girth_gear_web',(xx,y,z),'x',2.49,.085,iron,.36)
    # Manhole lies on the front shell, with bolted rim and raised lifting handles.
    for xx,tag,w,h in [(.30,'Access_manhole',1.23,.86),(3.51,'Charging_door',.64,.56)]:
        box(b,tag+'_Flange',(xx,y+.34,2.06),(w+.15,h+.12,.17),iron)
        box(b,tag+'_Cover',(xx,y+.34,2.18),(w,h,.13),blue)
        for dx in (-w*.43,0,w*.43):
            for yy in (y+.34-h*.41,y+.34+h*.41):
                cyl(b,tag+'_Hex',(xx+dx,yy,2.267),.042,.055,iron,'z',6)
        for dx in (-w*.20,w*.20):
            pipe(b,tag+'_Handles',[(xx+dx,y+.23,2.24),(xx+dx,y+.23,2.35),(xx+dx,y+.43,2.35),(xx+dx,y+.43,2.24)],.021,iron,bend=.03)

def grinder(b):
    base(b)
    for xx in (-6.14,6.14):
        box(b,'Grouted_pier',(xx,1.62,-.25),(1.45,2.86,2.02),concrete)
        box(b,'Pier_cap',(xx,3.06,-.25),(1.57,.24,2.82),iron)
        # Horizontal split, with both cylindrical halves coaxial with the hollow trunnion.
        cyl(b,'Bearing_cast_cap',(xx,MILL_AXIS_HEIGHT,-.25),.72,.91,cabinet_grey,'x')
        for sg in (-1,1):
            ring(b,'Trunnion_seal_plate',(xx+sg*.475,MILL_AXIS_HEIGHT,-.25),'x',.68,.08,iron,.16)
            box(b,'Bearing_split_lug',(xx,MILL_AXIS_HEIGHT-.04,-.25+sg*.64),(1.04,.17,.42),iron)
            for off in (-.34,.34):
                cyl(b,'Bearing_lug_bolt',(xx+off,MILL_AXIS_HEIGHT+.08,-.25+sg*.66),.075,.13,iron,'y',6)
        box(b,'Bearing_pedestal',(xx,3.30,-.25),(1.19,.34,1.47),iron)
        cyl(b,'Bearing_oil_chamber',(xx,MILL_AXIS_HEIGHT+.77,-.25),.105,.17,iron)
        for zz in (-1.36,.86):
            for dx in (-.52,.52):cyl(b,'Holding_down_nuts',(xx+dx,3.24,zz),.085,.14,iron,'y',6)
    moving(b,'MillDrum',(0,MILL_AXIS_HEIGHT,-.25),lambda:shell(b))
    def pinion():
        shaft(b,'Input_shaft',(-14.72,1.05,1),(-4.70,1.05,1),.16,iron)
        gear(b,'Pinion_gear',-5.12,1.05,1,.45,.28,18,MESH_ANGLE+math.pi/18)
        cyl(b,'Pinion_hub',(-5.12,1.05,1),.404,.31,iron,'x')
        for xx in (-12.10,-8.35):
            flange(b,'Shaft_flange',(xx,1.05,1),'x',.28,.12,8)
    moving(b,'PinionAndGear',(-5.12,1.05,1),pinion)
    for xx in (-13.60,-10.00,-7.10,-5.68):
        box(b,'Drive_pedestal',(xx,.50,1),(.72,.60,.80),concrete)
        pillow_block(b,'Plummer_block',(xx,1.05,1),'x',.16,iron,foot_to=.78)
    # Fixed perforated inspection guard faces the aisle and clears the gear teeth.
    for xx in (-5.50,-4.76):
        for zz in (2.06,2.51):post(b,'Gear_guard_leg',xx,zz,2.05,.07)
        box(b,'Accent_Gear_guard_top',(xx,2.09,2.27),(.07,.075,.56),safety_yellow)
    box(b,'Accent_Guard_frame',(-5.13,2.09,2.51),(.80,.075,.064),safety_yellow)
    for xx in [-5.44+i*.092 for i in range(8)]:
        box(b,'Guard_mesh',(xx,1.38,2.51),(.012,1.31,.014),iron)
    for i in range(9):box(b,'Guard_mesh',(-5.13,.77+i*.15,2.51),(.77,.014,.015),iron)
    # Lift-off formed guards protect the long rotating shaft along the service aisle. Open bottom, arched top.
    for left,right in [(-13.30,-12.24),(-11.90,-10.38),(-9.62,-8.55),(-8.15,-7.49),(-6.71,-6.02)]:
        yc=1.05;zc=1.;rad=.39
        vs=[(xx,yc+rad*math.sin(j*math.pi/12),zc+rad*math.cos(j*math.pi/12)) for xx in (left,right) for j in range(13)]
        surface(b,'Accent_Removable_drive_guard',vs,[(j,j+13,j+14,j+1) for j in range(12)],cabinet_grey,True)
        for side in (-1,1):
            box(b,'Drive_guard_side',((left+right)/2,.93,zc+side*rad),(right-left,.24,.042),cabinet_grey)
            for xx in (left+.065,right-.065):
                b.beam('Guard_clip',(xx,.82,zc+side*rad),(xx,.67,zc+side*.48),.035,iron)
    # Two removable media skips and spare liner plates sit in the ball-charge handling bay.
    for cx in (-10.1,-7.82):
        zz=5.24
        for xx in (cx-.57,cx+.57):box(b,'Charge_skip_skid',(xx,.32,zz),(.12,.19,1.31),iron)
        box(b,'Charge_skip_floor',(cx,.47,zz),(1.65,.10,1.31),iron)
        for sign in (-1,1):
            box(b,'Charge_skip_wall',(cx,.80,zz+sign*.65),(1.66,.61,.072),iron)
            box(b,'Charge_skip_end',(cx+sign*.82,.80,zz),(.072,.61,1.34),iron)
            for xx in (cx-.72,cx+.72):ring(b,'Lift_lug',(xx,1.13,zz+sign*.64),'z',.093,.055,iron,.041)
        for j in range(3):
            for h in range(5):
                b.lump('Grinding_media',(cx-.61+h*.29,.94,zz-.42+j*.36),(.145,.145,.145),iron)
    for zz in (5.35,6.48):box(b,'Liner_stock_dunnage',(-4.88,.32,zz),(2.21,.23,.19),wood)
    for i in range(4):
        box(b,'Replacement_liner',(-5.70+i*.54,.55,5.90),(.51,.23,1.44),iron)
        b.beam('Liner_lifter_bar',(-5.70+i*.54,.70,5.22),(-5.70+i*.54,.70,6.59),.13,iron)
    # North feed and the supported screw rising to the trunnion scoop.
    hopper(b,'North_receiving_hopper',-6,-7.95,.36,1.00,(.84,.85),(2.65,2.00),iron)
    channel(b,'North_feed',(-6,.77,-9.67),(-6,.66,-8.74),.92,.20)
    screw(b,'Inclined_feed_screw',(-6,.44,-7.92),(-7.14,4.12,-.74),.36)
    hopper(b,'Scoop_box',-7.14,-.32,3.58,4.28,(.86,.85),(1.43,1.20),iron)
    cyl(b,'Feed_throat',(-6.90,MILL_AXIS_HEIGHT,-.25),.43,.68,iron,'x')
    def scoop():
        for angle in (0,math.pi):
            dy=.29*math.sin(angle);dz=.29*math.cos(angle)
            b.beam('Scoop_blade',(-7.15,MILL_AXIS_HEIGHT+dy,-.25+dz),(-6.89,MILL_AXIS_HEIGHT-dz,-.25+dy),.14,iron)
    moving(b,'ScoopFeeder',(-6.99,MILL_AXIS_HEIGHT,-.25),scoop)
    for xx in (-7.69,-6.97):post(b,'Scoop_frame',xx,-.65,3.69,.15)
    for xx in (6.98,8.75):
        ring(b,'Trommel_hoop',(xx,MILL_AXIS_HEIGHT,-.25),'x',.71,.13,iron,.09)
    for i in range(lod_pick(b,32,22,12)):
        ang=math.tau*i/lod_pick(b,32,22,12)
        yy=MILL_AXIS_HEIGHT+.67*math.sin(ang);zz=-.25+.67*math.cos(ang)
        b.beam('Trommel_screen_bar',(6.84,yy,zz),(8.79,yy,zz),.04,iron)
    for i in range(lod_pick(b,16,8,4)):
        ring(b,'Trommel_screen_band',(6.92+i*1.81/lod_pick(b,16,8,4),MILL_AXIS_HEIGHT,-.25),'x',.695,.027,iron,.027)
    hopper(b,'Trommel_catch',7.93,-.25,2.31,3.11,(.60,.61),(2.04,1.66),iron)
    channel(b,'Elevator_feed',(7.93,2.30,-.25),(9.32,.50,-1.68),.57,.32,iron,True)
    elevator(b,'Steel_elevator',9.65,-1.87,6.17)
    x=7.2;z=-3.0
    for xx in (5.65,8.75):
        for zz in (-4.45,-1.54):post(b,'Classifier_standard',xx,zz,5.36,.24)
        b.beam('Classifier_X_brace',(xx,.55,-4.45),(xx,5.21,-1.54),.11,iron)
        b.beam('Classifier_X_brace',(xx,.55,-1.54),(xx,5.21,-4.45),.11,iron)
    for zz in (-4.45,-1.54):box(b,'Classifier_girder',(x,5.31,zz),(3.39,.20,.18),iron)
    levels=[(3.13,.36),(3.44,.45),(5.43,1.42),(6.33,1.42),(6.61,1.16)]
    for (ya,ra),(yb,rb) in zip(levels,levels[1:]):
        count=lod_pick(b,52,36,20);v=[(x+r*math.cos(i*math.tau/count),y,z+r*math.sin(i*math.tau/count)) for y,r in [(ya,ra),(yb,rb)] for i in range(count)]
        surface(b,'Air_classifier_cone',v,[(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)],blue if ya==5.43 else iron,True)
        ring(b,'Classifier_seam',(x,ya,z),'y',ra+.045,.085,iron,.067)
    cyl(b,'Classifier_lid',(x,6.64,z),1.18,.10,iron)
    def spinner():
        cyl(b,'Classifier_spin_hub',(x,6.79,z),.24,.28,iron)
        for i in range(8):
            t=i*math.tau/8
            b.beam('Spinner_vane',(x,6.15,z),(x+1.11*math.cos(t),6.05,z+1.11*math.sin(t)),.10,iron)
    moving(b,'ClassifierSpinner',(x,6.1,z),spinner)
    channel(b,'Elevator_head_spout',(9.43,6.14,-2.01),(8.40,5.92,-2.72),.57,.32,iron,True)
    # Inspection bands, bolted joints and tapered panel stiffeners on the classifier shell.
    for i in range(lod_pick(b,12,8,6)):
        a0=i*math.tau/lod_pick(b,12,8,6);cs=math.cos(a0);sn=math.sin(a0)
        b.beam('Cone_panel_stiffeners',(x+.46*cs,3.46,z+.46*sn),(x+1.426*cs,5.45,z+1.426*sn),.04,iron)
    bolt_circle(b,'Classifier_lid_studs',(x,6.72,z),'y',1.07,20,.035,.075,dark)
    # Coarse reject is carried west behind the drum; fines take the separate southern line.
    channel(b,'Coarse_reject',(6.85,4.85,-3.95),(6.35,4.49,-4.82),.46,.28,iron,True)
    screw(b,'Powered_coarse_return',(6.35,4.52,-4.83),(-6.04,3.91,-4.83),.25)
    channel(b,'Coarse_drop',(-6.04,3.87,-4.83),(-6.61,2.42,-4.06),.47,.25,iron,True)
    channel(b,'Fines_downcomer',(7.20,3.12,-3),(6.98,1.40,1.47),.69,.38,iron,True)
    screw(b,'Fines_takeaway',(6.98,1.36,1.47),(4,.91,8.96),.30)
    channel(b,'Product_flap',(4,.86,8.96),(4,.76,9.71),.88,.20)
    box(b,'Filter_housing',(10.50,4.25,-4.50),(1.47,1.85,1.14),cabinet_grey)
    for xx in (9.98,11.02):
        for zz in (-4.88,-4.12):post(b,'Filter_stand',xx,zz,3.36,.10)
    for xx in [10.04,10.49,10.94]:cyl(b,'Filter_sleeve',(xx,4.28,-3.88),.178,1.33,concrete)
    pipe(b,'Classifier_vent',[(8.23,6.40,-3.73),(9.17,6.40,-4.49),(10.50,6.40,-4.49),(10.50,5.12,-4.49)],.205,iron,bend=.38)
    channel(b,'Recovered_dust',(10.48,3.39,-4.46),(7.15,1.46,1.31),.31,.24,iron,True)
    # An unobstructed access spine is behind the shell; wing platforms end at the relevant openings.
    deckpan(b,'Mill_service_gallery',-10.02,7.05,-4.22,-3.12,3.42,iron)
    for xx in (-9.80,-5.52,.02,4.79,6.83):
        for zz in (-4.06,-3.23):post(b,'Gallery_leg',xx,zz,3.27,.14)
    rail(b,'Gallery_guard',[(-9.97,-4.17),(6.99,-4.17)],3.42)
    rail(b,'Gallery_guard',[(-9.97,-3.16),(5.12,-3.16)],3.42)
    box(b,'Accent_Gallery_kickplate',(-1.78,3.50,-3.14),(13.8,.14,.037),safety_yellow)
    stairs(b,'Mill_service_stair',-10.02,-3.67,3.42,1.04,iron,from_west=True)
    deckpan(b,'Ladder_approach',5.17,6.02,-3.12,-2.40,3.42,iron)
    deckpan(b,'Vane_inspection',5.17,6.02,-3.80,-2.54,5.43,iron)
    for xx in (5.28,5.91):post(b,'Vane_deck_legs',xx,-3.67,5.32,.10)
    rail(b,'Vane_guard',[(5.21,-2.57),(5.21,-3.76),(5.98,-3.76),(5.98,-2.57)],5.43)
    climb(b,'Classifier_ladder',5.59,-2.50,3.42,5.43)
    hopper(b,'Ball_charge_bin',3.51,-3.64,5.65,6.55,(.37,.38),(1.06,.90),iron)
    for xx in (3.06,3.96):
        for zz in (-4.16,-3.18):box(b,'Charge_bin_legs',(xx,4.56,zz),(.075,2.27,.075),iron)
        box(b,'Charge_bin_crossbeam',(xx,5.70,-3.67),(.10,.12,1.06),iron)
    channel(b,'Stowed_charge_chute',(3.52,5.66,-3.64),(4.46,5.50,-3.64),.32,.15)
    box(b,'Lube_skid',(-7.20,.34,3.48),(2.19,.23,1.32),iron)
    box(b,'Oil_reservoir',(-7.78,.82,3.51),(.81,.76,.84),cabinet_grey)
    cyl(b,'Lube_motor',(-6.85,.78,3.55),.26,.63,iron,'x')
    for i in range(7):ring(b,'Motor_cooling_fin',(-7.09+i*.071,.78,3.55),'x',.29,.028,iron,.04)
    pipe(b,'Bearing_oil_feed',[(-7.75,1.23,3.52),(-7.75,1.42,3.52),(-6.44,1.42,3.52),(-6.44,2.85,3.52),(-6.44,2.85,.86),(-6.44,3.23,.86)],.035,copper)
    striped_cable(b,'Pump_lead',[(-7.71,.82,3.09),(-7.70,.47,3.04),(-6.85,.46,3.04),(-6.82,.78,3.27)],.031,tracer=False)

def build(b):
    if G==1:
        jaw_crusher(b)
    else:
        grinder(b)
        for ob in b.col.objects:
            if ob.name.startswith(('Trommel_hoop','Trommel_screen_')):
                ob['assembly']='MillDrum'

export_candidate(build,port_markers())

# The editable sources play their operating cycle on the timeline. Game exports retain named pivots.
fps=30
scene.render.fps=fps
scene.frame_start=1
scene.frame_end=360
for lod in ('near','medium','far'):
    collection=bpy.data.collections[a.kind+'_'+lod+'_editable']
    for group,pivot in PIVOTS.items():
        members=[ob for ob in collection.objects if ob.get('assembly')==group]
        if not members:continue
        root=bpy.data.objects.new(group+'_preview_'+lod,None)
        collection.objects.link(root);root.location=xyz(pivot)
        bpy.context.view_layer.update()
        for ob in members:
            ob.parent=root;ob.matrix_parent_inverse=root.matrix_world.inverted()
        if group in ('SwingJaw','ScreenDeck','Pitman'):
            freq=120*1.65/.675/60*math.tau/fps
            prop,index,amplitude={'SwingJaw':('rotation_euler',0,.016),'Pitman':('location',2,.012),'ScreenDeck':('location',2,.011)}[group]
            neutral=getattr(root,prop)[index]
            root.driver_add(prop,index).driver.expression=f'{neutral}+{amplitude}*sin((frame-1)*{freq})'
        else:
            rpm={'Flywheels':120*1.65/.675,'MillDrum':-80*18/104,'PinionAndGear':80,
                 'ScoopFeeder':-80*18/104,'ClassifierSpinner':125,'ElevatorChain':60 if G==1 else 28}[group]
            index=2 if group=='ClassifierSpinner' else 0
            root.driver_add('rotation_euler',index).driver.expression=f'(frame-1)*{rpm*math.tau/(60*fps)}'
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.output,a.kind+'.blend')),compress=True)
