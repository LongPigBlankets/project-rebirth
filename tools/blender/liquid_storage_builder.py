"""Liquid storage ladder. Coordinates are Godot metres (east, height, south)."""
from pathlib import Path
import sys, math
import numpy as np
from mathutils import Vector
project=Path(sys.argv[sys.argv.index('--project')+1])
exec(compile((project/'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
exec(compile((Path(project)/'tools/blender/surface_treatment_shapes.py').read_text(),'surface_treatment_shapes','exec'))
import industrial_finishes

grade=SPEC['grade']
forged=paint('ForgedIron')
steel=paint('SatinSteel')
stone=paint('FineConcrete')
for m,tex in [(forged,'ForgedIron'),(steel,'SatinSteel'),(stone,'FineConcrete')]:
    industrial_finishes.bind(m,project,tex)
paving=paint('PlatingConcrete')
tint_grain(paving,stone,(.86,.82,.73),.075)
porcelain=paint('ElectricalPorcelain')
if grade==1:
    steel=iron
    tank_plate=paint('RolledIronPlate')
    tint_grain(tank_plate,forged,(.54,.52,.48),.071)


def box(b,n,p,d,m):
    return b.box(n,p,d,m,bevel=.006)


def run(b,n,pts,r,m):
    if b.lod=='far':return lean_tube(b,n,pts,r,6,m)
    return pipe(b,n,pts,r,m,bend=max(2.2*r,.055),sides=lod_pick(b,12,8,6))


def polar(x,z,r,t,h):
    return (x+r*math.cos(t),h,z+r*math.sin(t))


def ring(b,n,x,z,y,r,h,m):
    return annulus(b,n,(x,y,z),'y',r-.027,r,h,m,n=lod_pick(b,100,64,40))


def skin(b,n,x,z,ys,rs,m):
    count=lod_pick(b,100,68,44)
    vs=[polar(x,z,r,math.tau*i/count,y) for y,r in zip(ys,rs) for i in range(count)]
    faces=[(k*count+i,k*count+(i+1)%count,(k+1)*count+(i+1)%count,(k+1)*count+i) for k in range(len(ys)-1) for i in range(count)]
    return surface(b,n,vs,faces,m,True)


def strip(b,n,x,z,r,t0,t1,y,m,rad=.026):
    steps=max(2,round(abs(t1-t0)*r/.30))
    pts=[polar(x,z,r,t0+(t1-t0)*k/steps,y) for k in range(steps+1)]
    return lean_tube(b,n,pts,rad,lod_pick(b,10,7,5),m)


def roof(b,x,z,r,y,rise):
    if grade==1:
        middle=r*.85
        shoulder=y+rise*(r-middle)/(r-.061)
        skin(b,'Hero_PaintedEaves',x,z,[y,shoulder],[r,middle],blue)
        skin(b,'Hero_ConeRoof',x,z,[shoulder,y+rise],[middle,.061],tank_plate)
        ring(b,'RoofSheetLap',x,z,shoulder+.014,middle+.017,.034,forged)
    else:
        skin(b,'Hero_ConeRoof',x,z,[y,y+rise],[r,.061],blue)
    b.cyl('ApexCap',(x,y+rise,z),.082,.047,steel)
    for j in range(lod_pick(b,14,10,7)):
        t=j*math.tau/lod_pick(b,14,10,7)
        shaft(b,'RoofStandingSeam',polar(x,z,r,t,y+.014),polar(x,z,.089,t,y+rise+.008),.014,steel)
    ring(b,'Chime',x,z,y,r+.045,.078,steel)


def tread(b,n,x,z,w,d,y,m=steel):
    box(b,n,(x,y-.026,z),(w,.052,d),m)
    box(b,n+'_Nose',(x,y+.004,z+d*.41),(w,.014,.033),forged)


def rail(b,n,p,q,m=steel,h=.94):
    a,c=Vector(p),Vector(q);count=max(1,math.ceil((c-a).length/1.30))
    for f in [.48,1.0]:
        d=Vector((0,h*f,0));shaft(b,n+'_Rail',a+d,c+d,.028 if f==1 else .020,m)
    for j in range(count+1):
        v=a+(c-a)*j/count;shaft(b,n+'_Post',v,v+Vector((0,h,0)),.024,m)


def sides(b,n,x,z,w,d,top,m):
    box(b,n+'_Slab',(x,top-.075,z),(w,.15,d),m)


def cylinder(b,n,x,z,low,high,r,m):
    return b.cyl(n,(x,(low+high)*.5,z),r,high-low,m,n=lod_pick(b,96,64,40))


def manhole(b,n,centre,axis,r,m):
    flange(b,n+'_Flange',centre,axis,r,.065,10,m)
    sign=Vector({'z':(0,0,1),'y':(0,1,0),'x':(1,0,0)}[axis]);p=Vector(centre)+.052*sign
    b.cyl(n+'_Cover',p,r*.83,.042,m,axis=axis,n=lod_pick(b,34,20,12))
    if axis=='z':run(b,n+'_Handle',[(p.x-.076,p.y,p.z+.02),(p.x-.076,p.y,p.z+.097),(p.x+.076,p.y,p.z+.097),(p.x+.076,p.y,p.z+.02)],.012,forged)


def shell_manhole(b,name,x,z,shell_radius,height,angle,r,m):
    normal=Vector((math.sin(angle),0,math.cos(angle)))
    tangent=Vector((math.cos(angle),0,-math.sin(angle)))
    up=Vector((0,1,0))
    centre=Vector((x,height,z))+shell_radius*normal
    def point(d,h=0,w=0):
        return centre+d*normal+h*up+w*tangent
    shaft(b,name+'Neck',point(-.06),point(.055),r*.83,m)
    shaft(b,name+'Flange',point(.042),point(.109),r,m)
    shaft(b,name+'Door',point(.108),point(.145),r*.86,m)
    for j in range(10):
        phase=math.tau*j/10
        h=r*.89*math.sin(phase);w=r*.89*math.cos(phase)
        shaft(b,name+'Bolt',point(.105,h,w),point(.139,h,w),.019,forged)
    run(b,name+'Handle',[point(.143,0,-.078),point(.228,0,-.078),point(.228,0,.078),point(.143,0,.078)],.014,forged)


def grate(b,n,x,z,w,d,y):
    box(b,n+'_Bed',(x,y-.025,z),(w,.042,d),forged)
    k=max(3,int(w/lod_pick(b,.06,.09,.14)))
    boxes(b,n+'_Grille',[((x+(j+.5-k/2)*w/k,y,z),(.022,.031,d)) for j in range(k)],steel)


def shell_seams(b,x,z,r,y0,y1,courses,rivets=False):
    # Joined rivet mesh is inexpensive even where alternating courses have offset joints.
    pitch=lod_pick(b,.123,.201,.31);verts=[];faces=[]
    def stud(t,y):
        pos=Vector(polar(x,z,r+.015,t,y));u=Vector((-math.sin(t),0,math.cos(t)));up=Vector((0,1,0));v=Vector((math.cos(t),0,math.sin(t)))
        k=len(verts);rr=.026
        for off,rad in [(0,rr),(.017,rr*.81)]:
            for j in range(6):
                ang=j*math.tau/6;verts.append(tuple(pos+v*off+rad*(u*math.cos(ang)+up*math.sin(ang))))
        faces.extend([(k+j,k+(j+1)%6,k+(j+1)%6+6,k+j+6) for j in range(6)])
        faces.append(tuple(k+j for j in range(6,12)))
    for i in range(courses):
        lo=y0+i*(y1-y0)/courses;hi=y0+(i+1)*(y1-y0)/courses
        ring(b,'ShellCourseJoint',x,z,lo+.055,r+.025,.074 if rivets else .031,forged if rivets else steel)
        if rivets:
            k=int(math.tau*r/pitch)
            for j in range(k):
                for dy in [.018,.089]:stud(math.tau*j/k,lo+dy)
        for j in range(8):
            a=(j+.5*(i%2))*math.tau/8
            shaft(b,'PlateVerticalJoint',polar(x,z,r+.003,a,lo+.08),polar(x,z,r+.003,a,hi-.02),.021 if rivets else .012,forged if rivets else steel)
            if rivets:
                for k in range(1,int((hi-lo)/pitch)):
                    for dt in [-.017,.017]:stud(a+dt,lo+k*pitch)
    if verts:surface(b,'SnapheadRivets',verts,faces,forged,False)


def straight_ladder(b,x,z,foot,top,width=.48,m=None):
    m=m or forged
    for dx in [-width/2,width/2]:
        shaft(b,'LadderStile',(x+dx,foot,z),(x+dx,top+.98,z),.030,m)
    for i in range(1,math.ceil((top-foot)/.27)+1):
        y=foot+(top-foot)*i/math.ceil((top-foot)/.27)
        shaft(b,'ClimbRung',(x-width/2,y,z),(x+width/2,y,z),.021,m)


def scale_board(b,x,z,low,high):
    box(b,'GaugeBoard',(x,(low+high)*.5,z),(.345,high-low,.08),paving)
    count=lod_pick(b,38,21,11)
    for j in range(count):
        y=low+.065+j*(high-low-.13)/(count-1)
        box(b,'Graduation',(x-.043,y,z+.047),(.19 if j%5==0 else .088,.015,.014),forged)
    for dx in [-.19,.19]:box(b,'GaugeFrame',(x+dx,(low+high)*.5,z),(.041,high-low+.08,.108),forged)


def g1(b):
    sides(b,'StonePad',0,0,5.98,5.98,.15,paving)
    for s in [-1,1]:
        box(b,'BrickKerb',(0,.232,s*2.74),(5.62,.165,.12),brick)
        box(b,'BrickKerb',(s*2.75,.232,0),(.12,.165,5.42),brick)
    cylinder(b,'BrickRingWall',0,0,.15,1.0,2.4,brick)
    # Slightly recessed joints and staggered faces give the exposed foundation its masonry scale.
    n=lod_pick(b,48,36,24)
    for i in range(4):
        yy=.26+i*.21
        for j in range(n):
            ang=(j+.5*(i%2))*math.tau/n
            ob=box(b,'RingBrick',(0,0,0),(.083,.19,2*math.pi*2.38/n-.018),brick)
            ob.rotation_euler.z=-ang
            u,v,w=polar(0,0,2.375,ang,yy);ob.location=(u,-w,v)
    cylinder(b,'Hero_RivetedShell',0,0,1.0,4.63,2.20,tank_plate)
    cylinder(b,'Hero_GreenTopCourse',0,0,4.63,5.0,2.202,blue)
    shell_seams(b,0,0,2.21,1.0,5.0,3,True)
    roof(b,0,0,2.22,5.0,.25)
    ring(b,'FootAngle',0,0,1.03,2.235,.083,steel)
    x,z=-.78,2.36;top=5.04
    straight_ladder(b,x,z,.15,top)
    sides(b,'StepThroughLanding',x,2.03,.85,.61,top,forged)
    for dx in [-.42,.42]:rail(b,'RimRail',(x+dx,top,2.33),(x+dx,top,1.71),forged,.93)
    for yy in [.94,2.18,3.44,4.72]:
        for dx in [-.24,.24]:
            px=x+dx;shaft(b,'LadderStandOff',(px,yy,z),(px,yy,math.sqrt(2.20**2-px**2)-.02),.023,forged)
    for angle in [-.70,.67]:
        shell_manhole(b,'InspectionDoor',0,0,2.20,2.32,angle,.235,steel)
    x=.51;z=2.21
    scale_board(b,x,z,1.39,4.58)
    box(b,'GaugePulleyArm',(x,5.56,1.98),(.11,.11,.66),forged)
    shaft(b,'GaugePost',(x,4.94,1.69),(x,5.71,1.69),.062,forged)
    b.cyl('GaugePulley',(x,5.55,z+.067),.113,.071,steel,axis='x')
    run(b,'FloatCord',[(x,5.27,1.66),(x,5.60,1.66),(x,5.65,z+.055),(x,5.54,z+.17),(x,3.35,z+.17)],.014,forged)
    moving(b,'FloatCounterweight',(x,3.30,z+.17),lambda:box(b,'Accent_Gauge_Index',(x,3.25,z+.173),(.245,.195,.086),brass))
    mx,mz=-.81,1.11
    moving(b,'Manway',(mx-.29,5.16,mz),lambda:manhole(b,'RoofManway',(mx,5.16,mz),'y',.325,steel))
    flange(b,'DipHatch',(.22,5.23,.43),'y',.133,.051,6,brass)
    run(b,'Breather',[(.41,5.14,-.47),(.41,7.00,-.47),(.41,7.10,-.73),(.41,6.94,-.88)],.074,forged)
    flange(b,'VentScreen',(.41,6.93,-.88),'y',.09,.034,6,steel)
    n=port_back('liquid_in');s=port_back('liquid_out')
    run(b,'FillSpool',[n,(0,.65,-2.50),(-.49,.65,-2.50),(-.49,1.25,-2.50),(-.49,1.25,-2.13)],.078,forged)
    run(b,'OverRoofFill',[(-.49,1.10,-2.50),(-.49,5.49,-2.5),(-.49,5.49,-1.62),(-.49,5.09,-1.62)],.077,steel)
    b.cyl('FillSelector',(-.49,1.12,-2.50),.109,.17,brass)
    b.cyl('DrawStrainer',(0,.97,2.54),.108,.19,forged)
    for yy in [2.02,3.35,4.66]:box(b,'RiserCleat',(-.49,yy,-2.32),(.145,.075,.43),forged)
    run(b,'DrawSpool',[(0,1.29,2.18),(0,1.29,2.54),(0,.65,2.54),s],.077,forged)
    flange(b,'DrawNozzle',(0,1.29,2.24),'z',.138,.056,8,steel)
    b.cyl('PlugCockBody',(0,1.29,2.45),.104,.16,brass)
    moving(b,'DrawCock',(0,1.39,2.45),lambda:box(b,'Accent_Valve_Lever',(.111,1.406,2.45),(.28,.042,.04),brass))
    grate(b,'CatchGully',2.29,2.29,.46,.41,.181)


def spiral(b,x,z,r,width,angle,sweep,base,top,count,guard):
    """Wedge-shaped treads, steel stringers, open landing ends and shell brackets."""
    a=math.radians(angle); delta=math.radians(sweep)/count
    inner,outer=r-width/2,r+width/2
    verts=[];faces=[]
    for j in range(count):
        y=base+(j+1)*(top-base)/count
        # Three separate bars per tread suggest open grating even in the plan view.
        bars=lod_pick(b,3,2,1)
        for k in range(bars):
            t=a+delta*(j+k/bars);e=t+delta*.91/bars
            q=len(verts)
            verts.extend(polar(x,z,rr,tt,yy) for yy in [y-.055,y] for rr,tt in [(inner,t),(outer,t),(outer,e),(inner,e)])
            faces.extend(tuple(q+u for u in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        if j%6==0:
            t=a+delta*(j+.5);shell=r-width/2-.12
            p=polar(x,z,shell,t,y-.1);q=polar(x,z,outer-.06,t,y-.1)
            shaft(b,'StairBracket',p,q,.046,steel)
            if y>base+.58:shaft(b,'StairKnee',polar(x,z,shell,t,y-.55),q,.039,steel)
    surface(b,'GratedStairTreads',verts,faces,steel,False)
    for side in [inner,outer]:
        line=[polar(x,z,side,a+delta*j,base+j*(top-base)/count) for j in range(count+1)]
        for dy,rad,m in [(-.084,.061,steel),(.49,.021,guard),(.97,.029,guard)]:
            pts=[(u,v+dy,w) for u,v,w in line];lean_tube(b,'Accent_Guard_StairRail' if dy>0 else 'StairStringer',pts,rad,lod_pick(b,9,7,5),m)
        if side==outer:
            vs=[(x0,h+offset,z0) for offset in [.027,.165 if grade==2 else .14] for x0,h,z0 in line]
            surface(b,'Accent_Guard_ToePlate',vs,[(i,i+1,count+2+i,count+1+i) for i in range(count)],guard,False)
        for j in list(range(0,count,4))+[count]:
            u,v,w=line[j];shaft(b,'StairBaluster',(u,v,w),(u,v+.97,w),.023,guard)


def flight(b,n,start,end,width,m):
    a,c=Vector(start),Vector(end);v=c-a
    k=math.ceil(abs(v.y)/.18)
    for j in range(k):
        p=a+v*(j+.5)/k;y=a.y+v.y*(j+1)/k
        box(b,n+'_Tread',(p.x,y-.033,p.z),(abs(v.x)/k+.004,.065,width),steel)
    for dz in [-width/2,width/2]:
        p=a+Vector((0,0,dz));q=c+Vector((0,0,dz))
        b.beam(n+'_Stringer',p,q,.084,steel);rail(b,n,p,q,m)


def twin_tank_farm(b):
    z=-.57; top=8.02
    # Above-grade apron borders a continuous buried liner. A raised service floor
    # drains through grilles into the containment pit and stays visible on terrain.
    sides(b,'SouthApron',0,5.21,15.98,1.56,.15,paving)
    sides(b,'NorthApron',0,-5.82,15.98,.34,.15,paving)
    for sx in [-7.55,7.55]:sides(b,'SideApron',sx,-.48,.88,10.2,.15,paving)
    sides(b,'WorkingFloor',0,-.50,14.05,9.95,.145,paving)
    box(b,'PitLinerBottom',(0,-1.495,-.50),(14.40,.09,10.30),stone)
    for s in [-1,1]:
        zz=-.50+s*5.025
        box(b,'PitLinerWall',(0,-.183,zz),(14.40,2.546,.25),stone)
        box(b,'CrestCap',(0,1.122,zz),(14.45,.063,.28),paving)
        xx=s*7.075
        box(b,'PitLinerWall',(xx,-.183,-.50),(.25,2.546,9.80),stone)
        box(b,'CrestCap',(xx,1.122,-.50),(.28,.063,9.82),paving)
        grate(b,'DrainThroughFloor',s*6.37,3.72,.49,.45,.166)
    flight(b,'OuterBundStair',(-4.43,.15,5.19),(-2.88,1.27,5.19),.70,steel)
    flight(b,'InnerBundStair',(-4.43,.15,3.97),(-2.88,1.27,3.97),.70,steel)
    sides(b,'BundCrossing',-2.57,4.58,.66,1.94,1.27,steel)
    rail(b,'CrossingOuter',(-2.25,1.27,3.63),(-2.25,1.27,5.53))
    rail(b,'CrossingMiddle',(-2.88,1.27,4.33),(-2.88,1.27,4.84))
    for zz in [3.63,5.53]:rail(b,'CrossingEnd',(-2.88,1.27,zz),(-2.25,1.27,zz))
    for x in [-3.30,3.30]:
        cylinder(b,'TankFoundation',x,z,.15,.44,2.613,stone)
        cylinder(b,'Hero_WeldedShell',x,z,.44,6.82,2.50,steel)
        cylinder(b,'Hero_GreenCrown',x,z,6.82,top,2.50,blue)
        shell_seams(b,x,z,2.503,.44,top,4)
        for y in [.46,3.16,6.02]:ring(b,'WindGirder',x,z,y,2.544,.071,steel)
        roof(b,x,z,2.525,top,.37)
        shell_manhole(b,'LowerManhole',x,z,2.50,1.35,.51,.287,steel)
        b.cyl('HatchCoaming',(x,8.36,z+1.03),.216,.42,steel)
        manhole(b,'RoofHatch',(x,8.58,z+1.03),'y',.249,steel)
        radar_z=z-1.36
        b.cyl('RadarNozzle',(x+.63,8.23,radar_z),.092,.28,steel)
        flange(b,'RadarSeal',(x+.63,8.36,radar_z),'y',.126,.045,8,steel)
        box(b,'Accent_Radar_Transmitter',(x+.63,8.48,radar_z),(.22,.20,.20),cabinet_grey)
        run(b,'Accent_Cable_Radar',[(x+.73,8.48,radar_z),(x+.93,8.48,radar_z),(x+.93,8.23,radar_z),(x+.93,8.23,z-.46)],.018,cable_black)
        east=x>0;h=9.51 if east else 8.97
        b.cyl('BreatherRiser',(x,(h+8.19)/2,z-.93),.083,h-8.19,steel)
        flange(b,'BreatherFlange',(x,h-.08,z-.93),'y',.135,.056,6,steel)
        b.cyl('FlameArrestor',(x,h+.055,z-.93),.131,.145,forged)
        box(b,'TapeHead',(x+.87,8.31,z+.87),(.245,.21,.22),steel)
        run(b,'GaugeTapeGuide',[(x+.87,8.31,z+.87),(x+.44,8.31,z+2.53),(x+.44,1.63,z+2.53)],.033,steel)
        box(b,'LocalLevelGauge',(x+.44,1.54,z+2.53),(.25,.33,.13),cabinet_grey)
    moving(b,'PVValves',(3.3,9.60,z-.93),lambda:[b.cyl('VentPallet',(x,h,z-.93),.158,.07,steel) for x,h in [(-3.30,9.15),(3.30,9.69)]])
    moving(b,'LevelTapes',(-2.86,1.55,z+2.59),lambda:[box(b,'Accent_Gauge_Tape',(x+.44,1.54,z+2.604),(.16,.18,.018),porcelain) for x in [-3.3,3.3]])
    spiral(b,-3.30,z,2.92,.67,-170,350,.15,8.53,54,safety_yellow)
    sides(b,'RoofBridge',-1.39,z,10.57,.82,8.53,steel)
    for zz in [z-.41,z+.41]:
        start=-6.64 if zz<z else -5.84
        # The stair reaches the south side at the west end; leave the tread width open.
        if zz>z:start=-5.67
        spans=[(start,3.865)] if zz<z else [(start,-3.865),(-2.735,2.735)]
        for left,right in spans:
            rail(b,'BridgeGuard',(left,8.53,zz),(right,8.53,zz),safety_yellow)
            box(b,'Accent_Guard_KickPlate',((left+right)/2,8.62,zz),(right-left,.16,.037),safety_yellow)
        for xx,cy in [(-5.55,8.06),(-3.28,8.36),(-1.03,8.05),(1.03,8.05),(3.26,8.36)]:
            box(b,'RoofBridgeShoe',(xx,(cy+8.45)/2,zz),(.11,8.46-cy,.12),steel)
    for x in [-3.30,3.30]:
        sides(b,'GaugeBay',x,z+.87,1.13,.93,8.53,steel)
        for dx in [-.565,.565]:
            rail(b,'GaugeBaySide',(x+dx,8.53,z+.41),(x+dx,8.53,z+1.335),safety_yellow)
        rail(b,'GaugeBayEnd',(x-.565,8.53,z+1.335),(x+.565,8.53,z+1.335),safety_yellow)
    rail(b,'BridgeEnd',(3.865,8.53,z-.4),(3.865,8.53,z+.4),safety_yellow)
    n=port_back('liquid_in');s=port_back('liquid_out')
    # Fill via rear header; draw via front header and pump outside the bund.
    run(b,'FillHeader',[n,(n[0],.65,-3.53),(3.32,.65,-3.53)],.091,steel)
    run(b,'SuctionHeader',[(-3.30,.69,2.42),(3.30,.69,2.42)],.091,steel)
    run(b,'PumpSuction',[(1.88,.69,2.42),(1.88,.69,5.22),(2.415,.68,5.22)],.091,steel)
    b.cyl('SuctionStrainer',(2.18,.68,5.22),.124,.21,forged,axis='x')
    wheels=[]
    for x in [-3.30,3.30]:
        for zz,target,yy in [(-3.53,z-2.48,.65),(2.42,z+2.48,.69)]:
            run(b,'TankBranch',[(x,yy,zz),(x,yy+.35,zz),(x,yy+.35,target)],.087,steel)
            flange(b,'TankBranchFlange',(x,yy+.35,target),'z',.15,.075,8,steel)
            cz=(zz+target)/2
            b.cyl('ValveCasting',(x,yy+.35,cz),.114,.152,forged,axis='z')
            b.cyl('ValveStem',(x,yy+.47,cz),.024,.265,steel)
            box(b,'Accent_Actuator_Gearbox',(x+.17,yy+.53,cz),(.31,.16,.19),cabinet_grey)
            b.cyl('ActuatorDrive',(x+.34,yy+.53,cz),.079,.19,steel,axis='x')
            wheels.append((x,yy+.60,cz))
    def position_indicators():
        for idx,(x,y,zv) in enumerate(wheels):
            b.cyl('IndicatorSpindle',(x+.21,y+.048,zv),.048,.079,steel)
            size=(.10,.025,.028) if idx%2 else (.028,.025,.10)
            box(b,'Accent_Actuator_Position',(x+.21,y+.093,zv),size,porcelain)
    moving(b,'ValvePositionIndicators',(wheels[0][0]+.21,wheels[0][1]+.048,wheels[0][2]),position_indicators)
    moving(b,'ValveHandwheels',wheels[0],lambda:[handwheel(b,'Accent_Valve_Wheel',p,'y',.155,forged) for p in wheels])
    for x in [-2,-.6,.8,2.1]:
        for zz,yy in [(-3.53,.65),(2.42,.69)]:box(b,'HeaderPedestal',(x,(yy+.15)/2,zz),(.18,yy-.15,.23),stone)
    sides(b,'TransferPumpBed',3.12,5.20,1.69,.80,.32,stone)
    b.cyl('PumpVolute',(2.50,.68,5.22),.214,.21,steel,axis='x')
    box(b,'PumpFoot',(2.50,.416,5.22),(.29,.191,.28),steel)
    for xx in [2.98,3.49]:box(b,'MotorFoot',(xx,.46,5.22),(.18,.28,.34),steel)
    b.cyl('TransferMotor',(3.27,.72,5.22),.225,.73,steel,axis='x')
    for i in range(lod_pick(b,12,8,5)):
        xx=2.95+i*.60/(lod_pick(b,12,8,5)-1);annulus(b,'MotorFin',(xx,.72,5.22),'x',.22,.25,.024,steel,n=22)
    moving(b,'PumpRotor',(2.77,.70,5.22),lambda:b.cyl('PumpCoupling',(2.76,.70,5.22),.084,.34,steel,axis='x'))
    annulus(b,'CouplingGuard',(2.77,.70,5.22),'x',.105,.13,.30,cabinet_grey,n=20)
    run(b,'PumpDischarge',[(2.50,.87,5.22),(2.50,1.07,5.22),(2.50,1.07,5.68),(s[0],1.07,5.68),(s[0],s[1],5.68),s],.076,steel)
    box(b,'StarterStanchion',(3.97,.80,5.22),(.085,1.30,.086),steel)
    box(b,'Accent_Starter_Enclosure',(3.97,1.45,5.22),(.49,.57,.30),cabinet_grey)
    run(b,'Accent_Cable_PumpLead',[(3.97,1.21,5.22),(3.97,.46,5.22),(3.39,.46,5.22),(3.39,.90,5.22)],.042,cable_black)
    gauge(b,'DeliveryPressure',(2.59,1.16,5.56),'z',.104,m=steel,face=porcelain)


    for xx in [.44,.81]:
        flange(b,'MeterFlange',(xx,1.07,5.68),'x',.128,.045,8,steel)
    b.cyl('DischargeMeter',(.625,1.07,5.68),.104,.37,steel,axis='x')
    b.cyl('MeterNeck',(.625,1.22,5.68),.040,.14,steel)
    box(b,'Accent_Control_FlowTransmitter',(.625,1.34,5.68),(.19,.16,.16),cabinet_grey)
    # PLC and drive enclosure on the service apron, accessible from the south.
    sides(b,'ControlPlinth',5.42,5.08,1.90,.69,.32,stone)
    box(b,'Accent_Control_PLC',(5.42,1.20,5.08),(1.63,1.75,.50),cabinet_grey)
    for dx in [-.40,.40]:
        box(b,'ControlDoor',(5.42+dx,1.20,5.34),(.77,1.65,.032),steel)
        box(b,'ControlLatch',(5.42+dx+.24,1.16,5.37),(.036,.22,.046),forged)
    box(b,'ControlDisplayGasket',(5.03,1.57,5.368),(.42,.26,.035),forged)
    box(b,'Accent_Control_Display',(5.03,1.57,5.39),(.34,.17,.02),led_teal)
    for k,m in enumerate([led_teal,forged]):
        b.cyl('Accent_Control_RouteLamp',(4.95+k*.16,1.28,5.375),.032,.037,m,axis='z')
    for k in range(5):
        box(b,'DriveCabinetLouvre',(5.81,.66+k*.055,5.37),(.42,.022,.045),forged)
    run(b,'Accent_Cable_ControlFeed',[(4.61,.56,5.07),(4.44,.56,5.07),(4.44,.28,5.07),(3.97,.28,5.07),(3.97,.28,5.22),(3.97,1.25,5.22)],.043,cable_black)


def floating_roof(b):
    sides(b,'CatchmentApron',0,0,11.98,11.98,.17,paving)
    for s in [-1,1]:
        box(b,'CatchmentCurb',(0,.37,s*5.72),(11.60,.40,.16),stone)
        box(b,'CatchmentCurb',(s*5.72,.37,0),(.16,.40,11.28),stone)
    cylinder(b,'RingFoundation',0,0,.17,1.77,4.68,stone)
    cylinder(b,'BearingPad',0,0,1.77,1.90,4.58,forged)
    skin(b,'Hero_LowerCourses',0,0,[1.90,9.22],[4.50,4.50],steel)
    skin(b,'Hero_PaintedUpperCourse',0,0,[9.22,11.60],[4.50,4.50],blue)
    skin(b,'InnerShell',0,0,[8.75,11.60],[4.47,4.47],steel)
    shell_seams(b,0,0,4.505,1.90,11.60,5)
    ring(b,'WindGirder',0,0,8.0,4.62,.14,steel)
    ring(b,'TopAngle',0,0,11.60,4.54,.063,steel)
    ring(b,'BaseChime',0,0,1.93,4.559,.085,steel)
    spiral(b,0,0,5.01,.81,-24,270,.18,11.68,69,safety_yellow)
    # Landing joins the tangent stair, crosses the curb, then opens onto the hinged ladder.
    theta=math.radians(252)
    def deckpt(r,v,h):
        return (r*math.cos(theta)-v*math.sin(theta),h,r*math.sin(theta)+v*math.cos(theta))
    def oriented(n,r,v,h,w,d,t,m):
        ob=box(b,n,(0,0,0),(w,t,d),m)
        u,y,z=deckpt(r,v,h);ob.location=(u,-z,y)
        ob.rotation_euler.z=-theta
        return ob
    oriented('FixedStairLanding',4.93,0,11.62,1.07,1.18,.115,steel)
    for v in [-.57,.57]:
        r0,r1=(4.39,4.58) if v<0 else (4.39,5.46)
        rail(b,'LandingRail',deckpt(r0,v,11.68),deckpt(r1,v,11.68),safety_yellow)
    rail(b,'LandingOuterRail',deckpt(5.46,-.58,11.68),deckpt(5.46,.58,11.68),safety_yellow)
    for vv in [-.48,.48]:
        b.beam('PlatformGusset',deckpt(4.48,vv,10.68),deckpt(5.39,vv,11.55),.11,steel)
    fy=9.03
    def floatdeck():
        cylinder(b,'FloatingDeck',0,0,fy-.154,fy,4.325,steel)
        ring(b,'PontoonEdge',0,0,fy+.074,4.325,.163,steel)
        annulus(b,'AnnularPontoon',(0,fy+.066,0),'y',3.57,4.308,.126,steel,n=lod_pick(b,100,64,40))
        annulus(b,'FlexibleRimSeal',(0,fy+.136,0),'y',4.309,4.473,.084,forged,n=lod_pick(b,100,64,40))
        for j in range(22):
            t=math.tau*j/22;shaft(b,'PontoonSeam',polar(0,0,3.58,t,fy+.137),polar(0,0,4.29,t,fy+.137),.012,forged)
        for v in [-2.65,-1.36,1.36,2.65]:
            length=math.sqrt(3.55**2-v*v)
            shaft(b,'DeckLapJoint',deckpt(-length,v,fy+.004),deckpt(length,v,fy+.004),.011,steel)
            for r in [-1.0,1.0]:
                b.cyl('LegHousing',deckpt(r,v,fy+.19),.059,.37,steel)
                flange(b,'LegSocket',deckpt(r,v,fy+.035),'y',.093,.047,6,steel)
        for v in [-.32,.32]:
            oriented('WheelTrack',0,v,fy+.172,8.51,.095,.088,steel)
            for r in [-3.75,-2.25,-.75,.75,2.25,3.75]:
                oriented('TrackSleeper',r,v,fy+.087,.19,.235,.16,steel)
        manhole(b,'GaugerHatch',deckpt(-1.82,-1.82,fy+.09),'y',.29,steel)
        for v in [-2.8,2.8]:
            cylinder(b,'VacuumBreaker',*[(deckpt(0,v,0))[i] for i in [0,2]],fy,fy+.30,.087,steel)
            b.cyl('BreatherCap',deckpt(0,v,fy+.33),.143,.07,steel)
    moving(b,'FloatingRoof',(0,fy,0),floatdeck)
    # Wheel centres roll along the deck diameter; the upper end stays pinned to the fixed platform.
    hinge=4.42;hy=11.72;wheel_y=fy+.216+.097
    for roof_height in [3.2,fy,10.8]:
        wheel_r=hinge-math.sqrt(8.6**2-(hy-roof_height-.313)**2)
        assert abs(wheel_r)<8.51/2 and math.hypot(wheel_r,.32)<4.325
    distance=math.sqrt(8.6**2-(hy-wheel_y)**2);bottom=hinge-distance
    def rolling():
        for v in [-.32,.32]:
            p=Vector(deckpt(hinge,v,hy));q=Vector(deckpt(bottom,v,wheel_y))
            b.beam('RollingLadderStringer',p,q,.083,steel)
            for f in [0,.16,.32,.48,.64,.80]:
                r=hinge-f*distance;y=hy+f*(wheel_y-hy)
                shaft(b,'RollingLadderPost',deckpt(r,v,y),deckpt(r,v,y+.83),.022,steel)
            end=.81
            shaft(b,'RollingHandrail',deckpt(hinge,v,hy+.83),deckpt(hinge-end*distance,v,hy+end*(wheel_y-hy)+.83),.031,steel)
            # Wheel axle is transverse to the rolling direction.
            shaft(b,'CarriageWheel',deckpt(bottom,v-.040,wheel_y),deckpt(bottom,v+.040,wheel_y),.097,forged)
        shaft(b,'CarriageAxle',deckpt(bottom,-.43,wheel_y),deckpt(bottom,.43,wheel_y),.035,steel)
        for j in range(1,29):
            t=j/29;r=hinge-distance*t;y=hy+(wheel_y-hy)*t
            oriented('SelfLevellingTread',r,0,y,.215,.61,.047,steel)
    moving(b,'RollingLadder',deckpt(hinge,0,hy),rolling)
    shaft(b,'LadderPivot',deckpt(hinge,-.45,hy),deckpt(hinge,.45,hy),.055,steel)
    for v in [-.39,.39]:oriented('PivotCheek',hinge,v,hy,.17,.06,.18,steel)
    gp=deckpt(4.55,.44,0);x,z=gp[0],gp[2]
    cylinder(b,'GaugePole',x,z,11.68,13.28,.066,steel)
    box(b,'GaugeHead',(x,13.40,z),(.25,.21,.21),cabinet_grey)
    n=port_back('liquid_in');s=port_back('liquid_out')
    for tip,sg in [(n,-1),(s,1)]:
        x=tip[0];zs=sg*math.sqrt(4.50**2-x*x)
        # Bosses sit on radial shell penetrations. Elbows turn to the edge pipe racks.
        u=Vector((x,0,zs)).normalized();a=Vector((x,2.44,zs));c=a+u*.41
        shaft(b,'ShellNozzle',a-u*.046,c,.148,steel)
        shaft(b,'ShellNozzleFlange',a+u*.15,a+u*.23,.227,steel)
        zz=sg*5.28
        run(b,'FillOrDraw',[tuple(c),tuple(c+u*.28),(c.x+u.x*.28,2.44,zz),(x,2.44,zz),(x,.65,zz),tip],.121,steel)
        if sg==1:
            box(b,'Accent_Starter_DrawActuator',(x+.34,1.44,zz),(.34,.24,.26),cabinet_grey)
            shaft(b,'ValveDrive',(x+.07,1.44,zz),(x+.24,1.44,zz),.055,steel)
            b.cyl('DrawStrainer',(x,.99,zz),.15,.23,forged)
        valve(b,'Accent_Valve_Gate',(x,1.44,zz),'y',.089,stem='x',stem_length=.19,wheel_r=.19,m=steel)
        flange(b,'PipeJoint',(x,.65,sg*5.61),'z',.193,.065,8,steel)
    manhole(b,'BaseCleanout',(.10,2.78,4.50),'z',.389,steel)
    mx,mz=2.11,4.14
    u=Vector((mx,0,mz)).normalized();p=Vector((0,2.60,0))+u*4.45
    shaft(b,'MixerSeal',p,p+u*.32,.19,steel)
    moving(b,'MixerShaft',tuple(p+u*.29),lambda:shaft(b,'MixerCoupling',p+u*.23,p+u*.64,.095,forged))
    shaft(b,'Accent_Mixer_Guard',p+u*.36,p+u*.60,.147,safety_yellow)
    shaft(b,'AgitatorMotor',p+u*.62,p+u*1.04,.232,steel)
    for k in range(8):
        v=p+u*(.63+k*.054);shaft(b,'CastMotorFin',v,v+u*.024,.249,steel)
    v=p+u*.86
    box(b,'MotorSupport',(v.x,1.35,v.z),(.24,2.37,.27),steel)
    cx,cz=.74,5.18
    box(b,'CabinetLeg',(cx,.73,cz),(.11,1.09,.12),steel)
    box(b,'Accent_Starter_LocalPanel',(cx,1.53,cz),(.74,.68,.27),cabinet_grey)
    moving(b,'GaugeCounter',(cx,1.55,cz+.15),lambda:box(b,'Accent_Gauge_Register',(cx-.14,1.59,cz+.147),(.303,.16,.023),porcelain))
    gauge(b,'Temperature',(cx+.18,1.63,cz+.15),'z',.094,face=porcelain)
    b.cyl('HighLevelAlarm',(cx+.21,1.97,cz),.073,.18,beacon_amber)
    run(b,'Accent_Cable_Instrument',[(gp[0],13.40,gp[2]),(gp[0],13.40,gp[2]+.18),(gp[0],11.83,gp[2]+.18),deckpt(4.62,.44,11.49),deckpt(4.62,.44,.23),(cx,.23,z),(cx,.23,cz),(cx,1.29,cz)],.028,cable_black)
    grate(b,'Sump',4.72,4.75,.83,.73,.19)
    run(b,'DrainCulvert',[(4.72,.25,4.75),(4.72,.25,5.77)],.098,steel)


def build(b):
    [g1,floating_roof,twin_tank_farm][grade-1](b)
    for ob in b.col.objects:
        if ob.type=='MESH' and (paving in list(ob.data.materials) or stone in list(ob.data.materials)):
            industrial_finishes.concrete_uv(ob)


export_candidate(build,port_markers(),below_ground=SPEC.get('below_ground',[])+([('PitLiner',-1.55,(-7.3,7.3),(-5.75,4.72))] if grade==3 else []))
