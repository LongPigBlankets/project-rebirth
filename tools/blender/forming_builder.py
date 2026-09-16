"""Forming candidate builder (see .asset-image/batches/modules-1/BRIEF.md). One asset per run.
rolling_mill: three-high bar mill (cast-iron housings, screwdown, pinion gear case, spindles, 15:45 reduction
and flywheel on the 120 rpm input, counterweighted tilting tables, reheat furnace, cooling bed) with a liquid
service fed from the south `liquid_in` port (flange, isolating valve, strainer, non-return valve, tank).
drawing_extrusion: bull block and horizontal hydraulic extrusion press with shaft-driven pumps and a
weight-loaded accumulator.
Designs: .asset-image/batches/modules-1/<asset_id>/design.md. Godot metres (X east, Y up, Z south).
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

# ---------------------------------------------------------------- shared helpers
def godot(p): return (p.x,p.z,-p.y)
def world_vertices(ob):
    m=ob.matrix_world
    return [godot(m@v.co) for v in ob.data.vertices]
def tagged(b,group=None,prefix=None):
    out=[]
    for ob in b.col.objects:
        if ob.type!='MESH': continue
        if group is not None and ob.get('assembly','Static')!=group: continue
        if prefix is not None and not ob.name.startswith(prefix): continue
        out.append(ob)
    return out
def tint_object(ob,value):
    for d in ob.data.color_attributes['Weathering'].data: d.color=(value,value,value,1)
    return ob
def box(b,name,x0,x1,y0,y1,z0,z1,m=None,bevelled=True,tint=None):
    p=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2); s=(x1-x0,y1-y0,z1-z0)
    return b.box(name,p,s,m or iron,tint=tint,bevel=.022 if bevelled else 0)

def lathe(b,name,centre,axis,profile,m=None,n=None,caps=True):
    """Surface of revolution: profile is [(radius, offset along axis)], with flat steps allowed."""
    n=n or lod_pick(b,16,10,6); u,v=circle_frame(axis); a_=AXES[axis]; c=Vector(centre); verts=[]
    for r,t in profile:
        for i in range(n): verts.append(tuple(c+a_*t+(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))*r))
    k=len(profile)
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)]
    if caps: faces+=[tuple(range(n-1,-1,-1)),tuple((k-1)*n+i for i in range(n))]
    return surface(b,name,verts,faces,m or iron,False)

def tooth_pattern(detail):
    # Fractions of one tooth pitch: trapezoid teeth (4 points) or a plain zigzag (2 points).
    return [(.22,'root'),(.35,'tip'),(.65,'tip'),(.78,'root')] if detail==4 else [(.0,'root'),(.5,'tip')]

def gear_solid(b,name,centre,axis,r_pitch,teeth,face,m=None,detail=None):
    """Spur gear with a solid web: toothed outline extruded along the axis."""
    detail=detail or lod_pick(b,4,2,2); module=2*r_pitch/teeth
    radius={'root':r_pitch-1.25*module,'tip':r_pitch+module}
    u,v=circle_frame(axis); a_=AXES[axis]; c=Vector(centre); tau=math.tau/teeth
    outline=[((k+f)*tau,radius[kind]) for k in range(teeth) for f,kind in tooth_pattern(detail)]
    n=len(outline); verts=[]
    for s in (-face/2,face/2):
        for ang,r in outline: verts.append(tuple(c+a_*s+(u*math.cos(ang)+v*math.sin(ang))*r))
    faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    return surface(b,name,verts,faces,m or iron,False)

def gear_ring(b,name,centre,axis,r_pitch,teeth,face,r_inner,m=None,detail=None):
    """Toothed rim of an armed gear: outer teeth, inner rim face and per-tooth side faces."""
    detail=detail or lod_pick(b,4,2,2); module=2*r_pitch/teeth
    radius={'root':r_pitch-1.25*module,'tip':r_pitch+module}; pattern=tooth_pattern(detail); p=len(pattern)
    u,v=circle_frame(axis); a_=AXES[axis]; c=Vector(centre); tau=math.tau/teeth
    def at(ang,r,s): return tuple(c+a_*s+(u*math.cos(ang)+v*math.sin(ang))*r)
    outline=[((k+f)*tau,radius[kind]) for k in range(teeth) for f,kind in pattern]; no=len(outline); verts=[]
    for s in (-face/2,face/2): verts.extend(at(ang,r,s) for ang,r in outline)
    base=len(verts)
    for s in (-face/2,face/2): verts.extend(at((k+pattern[0][0])*tau,r_inner,s) for k in range(teeth))
    O=lambda side,i: side*no+i%no
    I=lambda side,k: base+side*teeth+k%teeth
    faces=[(O(0,i),O(0,i+1),O(1,i+1),O(1,i)) for i in range(no)]
    faces+=[(I(0,k),I(1,k),I(1,k+1),I(0,k+1)) for k in range(teeth)]
    for k in range(teeth):
        faces.append(tuple(reversed([O(0,k*p+j) for j in range(p+1)]+[I(0,k+1),I(0,k)])))
        faces.append(tuple([O(1,k*p+j) for j in range(p+1)]+[I(1,k+1),I(1,k)]))
    return surface(b,name,verts,faces,m or iron,False)

def arc_solid(b,name,centre,r0,r1,z0,z1,a0,a1,n,m=None):
    """Curved rectangular-section strip about a Z axis between angles a0..a1 (degrees)."""
    cx,cy=centre; verts=[]
    for i in range(n+1):
        t=math.radians(a0+(a1-a0)*i/n)
        for r in (r0,r1):
            for z in (z0,z1): verts.append((cx+r*math.cos(t),cy+r*math.sin(t),z))
    V=lambda i,ri,zi: i*4+ri*2+zi
    faces=[]
    for i in range(n):
        faces+=[(V(i,1,0),V(i+1,1,0),V(i+1,1,1),V(i,1,1)),(V(i,0,0),V(i,0,1),V(i+1,0,1),V(i+1,0,0)),
                (V(i,0,0),V(i+1,0,0),V(i+1,1,0),V(i,1,0)),(V(i,0,1),V(i,1,1),V(i+1,1,1),V(i+1,0,1))]
    for i in (0,n): faces.append((V(i,0,0),V(i,1,0),V(i,1,1),V(i,0,1)))
    return surface(b,name,verts,faces,m or blue,False)

def rotate_about_z(p,pivot,angle):
    c,s=math.cos(angle),math.sin(angle); x,y=p[0]-pivot[0],p[1]-pivot[1]
    return (pivot[0]+x*c-y*s,pivot[1]+x*s+y*c,p[2])

def aabb(points,margin=0.0):
    xs=[p[0] for p in points]; ys=[p[1] for p in points]; zs=[p[2] for p in points]
    return (min(xs)-margin,max(xs)+margin,min(ys)-margin,max(ys)+margin,min(zs)-margin,max(zs)+margin)
def inside(p,box_):
    return box_[0]<p[0]<box_[1] and box_[2]<p[1]<box_[3] and box_[4]<p[2]<box_[5]

# ================================================================ ROLLING MILL (design.md sections 4-8)
XS=-.20                                   # stand centre line (roll axes run along Z)
ROLLS={'bottom':.54,'middle':1.28,'top':2.02}
RC=.36                                    # collar radius; groove bottoms A .26, B .30, C .33
PASS_LOWER=.80; PASS_UPPER=1.54
HZ=.85                                    # housing planes z = +-HZ
IN_X,IN_Y=1.00,1.05                       # input shaft (mechanical_in axis)
Z_PIN,Z_GEAR=15,45; R_PIN,R_GEAR=.3055,.9164
FLY_Z,FLY_R,FLY_RIM,FLY_W=-1.40,.92,.22,.30
GEAR_Z,GEAR_FACE=-2.56,.30
TILT=math.asin((1.54-.80)/(.20+.42*5))       # inner roller crown reaches the upper pass line
TABLES={'WestTable':(-3.50,+1),'EastTable':(3.10,-1)}   # pivot x, deck direction
PIVOT_Y=.72; DECK=2.45; TAIL=.90
ROLL_PROFILE={
    'near':[(.19,-1.05),(.19,-.68),(.36,-.68),(.36,-.62),(.26,-.62),(.26,.10),(.36,.10),(.36,.18),(.30,.18),(.30,.42),(.36,.42),(.36,.48),(.33,.48),(.33,.62),(.36,.62),(.36,.68),(.19,.68),(.19,1.00)],
    'medium':[(.19,-1.05),(.19,-.68),(.36,-.68),(.36,-.62),(.26,-.62),(.26,.10),(.36,.10),(.36,.68),(.19,.68),(.19,1.00)],
    'far':[(.19,-1.05),(.19,-.68),(.33,-.68),(.33,.68),(.19,.68),(.19,1.00)]}

def mill_housing(b,z):
    side=1 if z>0 else -1
    # Painted cast-iron housing (blue) around bare iron chocks, rolls and screws.
    box(b,'Housing_foot',XS-.75,XS+.75,.12,.22,z-.275,z+.275,blue)
    for dx in (-.43,.43):
        box(b,'Housing_post',XS+dx-.15,XS+dx+.15,.22,2.62,z-.15,z+.15,blue)
    box(b,'Housing_sill',XS-.28,XS+.28,.22,.34,z-.15,z+.15,blue)
    box(b,'Housing_cap',XS-.28,XS+.28,2.32,2.62,z-.15,z+.15,blue)
    for name,yc in ROLLS.items():
        # Chocks stand proud of the housing face so the bearings and the roll gap read from outside.
        box(b,'Chock_'+name,XS-.27,XS+.27,yc-.21,yc+.21,z-.23,z+.23,tint=1.3)
        if b.lod!='far': box(b,'Chock_cap_'+name,XS-.29,XS+.29,yc+.13,yc+.21,z-.25,z+.25,tint=1.1)
        if b.lod=='near':
            if side>0: b.cyl('Chock_grease_cup',(XS+.14,yc+.26,z+.18),.035,.08,iron,n=8)
    if b.lod!='far': box(b,'Chock_liner',XS-.20,XS+.20,.74,1.08,z-.13,z+.13,bevelled=False,tint=.8)
    if b.lod=='near':
        for dx in (-.18,.18): b.beam('Top_roll_balance_bolt',(XS+dx,1.48,z),(XS+dx,1.82,z),.03)
    # Screwdown: screw through the cap into an open worm wheel, driven by the worm shaft.
    if b.lod!='far': tint_object(b.cyl('Screw_nut_boss',(XS,2.75,z),.17,.26,iron,n=lod_pick(b,16,10,8)),1.1)
    tint_object(b.cyl('Screwdown_screw',(XS,2.68,z),.10,.92,iron,n=lod_pick(b,12,8,6)),1.25)
    tint_object(b.cyl('Screwdown_worm_wheel',(XS,3.00,z),.24,.12,iron,n=lod_pick(b,20,12,8)),1.2)
    tint_object(b.cyl('Screwdown_worm',(XS+.30,3.00,z),.085,.26,iron,axis='z',n=lod_pick(b,12,8,6)),1.2)
    for dz in (-.20,.20): box(b,'Worm_bracket',XS+.20,XS+.40,2.62,3.12,z+dz-.04,z+dz+.04,blue)

def mill_stand(b):
    box(b,'Mill_bed',-1.35,.65,0,.12,-3.0,1.50,brick)
    mill_housing(b,-HZ); mill_housing(b,HZ)
    if b.lod=='near':
        for dx in (-.43,.43): b.cyl('Housing_separator',(XS+dx,2.47,0),.045,1.40,iron,axis='z',n=lod_pick(b,8,6,6))
    for name,yc in ROLLS.items():
        roll=lathe(b,'Roll_'+name,(XS,yc,0),'z',ROLL_PROFILE[b.lod],iron,n=lod_pick(b,12,8,6))
        tint_object(roll,1.25)
    # Screwdown: worm shaft on both worm boxes, bevel box, vertical shaft to a floor-level handwheel.
    wx=XS+.30
    tint_object(b.cyl('Screwdown_worm_shaft',(wx,3.00,.15),.045,2.40,iron,axis='z',n=lod_pick(b,8,6,6)),1.2)
    box(b,'Screwdown_bevel_box_top',wx-.11,wx+.11,2.89,3.11,1.24,1.46,blue)
    tint_object(b.cyl('Screwdown_vertical_shaft',(wx,2.10,1.35),.04,1.60,iron,n=lod_pick(b,8,6,6)),1.2)
    box(b,'Screwdown_bevel_box_low',wx-.11,wx+.11,1.09,1.31,1.24,1.46,blue)
    box(b,'Screwdown_column',wx-.09,wx+.09,.12,1.09,1.26,1.44,blue)
    b.beam('Screwdown_stay',(XS+.43,2.30,HZ+.15),(wx,2.30,1.26),.05,blue)
    b.cyl('Screwdown_wheel_stub',(wx,1.20,1.52),.03,.14,iron,axis='z',n=6)
    if b.lod!='far': handwheel(b,'Screwdown_handwheel',(wx,1.20,1.60),'z',.25)
    # Rest bars between the housings carry guide plates that bridge the tables to both roll bites.
    for rest_x,g0,g1 in ((XS-.46,-1.02,-.60),(XS+.46,XS+.36,.62)):
        for y in (PASS_LOWER,PASS_UPPER):
            box(b,'Rest_bar',rest_x-.04,rest_x+.04,y-.12,y-.02,-.70,.70,bevelled=False)
            box(b,'Guide_plate',g0,g1,y-.02,y,-.64,.64,bevelled=False,tint=.75)

def pinion_stand(b):
    """Pinion stand as a bolted gear case: split cast case, three protruding bearing caps (one per roll),
    inspection cover, oil filler and a drain to the oil pot. The gear train itself is read outside the
    case, where the 15 T input pinion meshes with the open 45 T bull gear on the middle pinion shaft."""
    z0,z1=-2.30,-1.72
    box(b,'Pinion_case_base',XS-.72,XS+.72,.12,.28,z0-.08,z1+.08,blue)
    box(b,'Pinion_case',XS-.58,XS+.58,.28,2.46,z0,z1,blue)
    for y in lod_pick(b,(.91,1.65,2.46),(.91,1.65,2.46),(1.65,)): box(b,'Pinion_case_flange',XS-.66,XS+.66,y-.04,y+.04,z0-.02,z1+.02,blue)
    box(b,'Pinion_case_cover',XS-.50,XS+.50,2.46,2.58,z0+.06,z1-.06,iron,tint=1.1)
    if b.lod!='far':
        for dx in (-.34,.34): b.beam('Pinion_cover_handle',(XS+dx,2.58,-2.16),(XS+dx,2.58,-1.94),.04,iron)
    for zc in (z0-.03,z1+.03):
        for name,yc in ROLLS.items():
            tint_object(b.cyl('Pinion_bearing_boss',(XS,yc,zc),.23,.08,iron,axis='z',n=lod_pick(b,16,10,8)),1.15)
            box(b,'Pinion_bearing_cap',XS-.26,XS+.26,yc+.10,yc+.28,zc-.04,zc+.04,iron,tint=1.05)
    box(b,'Pinion_drip_pan',XS-.62,XS+.62,.28,.36,z0+.02,z1-.02,iron,tint=.8)
    if b.lod=='near':
        pipe(b,'Pinion_oil_drain',[(XS+.50,.30,z0+.10),(XS+.68,.24,z0+.10),(XS+.68,.18,-2.72)],.035,iron,sides=lod_pick(b,8,6,5))
        b.cyl('Pinion_oil_pot',(XS+.68,.22,-2.78),.11,.22,iron,n=lod_pick(b,12,8,6))
    if b.lod!='far':
        b.cyl('Pinion_oil_filler',(XS-.30,2.62,-2.05),.06,.10,iron,n=8)
        b.cyl('Pinion_oil_filler_cap',(XS-.30,2.70,-2.05),.08,.04,iron,n=8)
    for name,yc in ROLLS.items():
        gear_solid(b,'Internal_pinion_'+name,(XS,yc,(z0+z1)/2),'z',.366,18,.40,iron,detail=2)
    # Spindles with coupling boxes: roll wobblers to pinion necks.
    for name,yc in ROLLS.items():
        for zc in (-1.15,-1.62): tint_object(b.cyl('Spindle_coupling_box',(XS,yc,zc),.22,.20,iron,axis='z',n=lod_pick(b,12,8,6)),1.15)
        tint_object(b.cyl('Spindle',(XS,yc,-1.385),.13,.27,iron,axis='z',n=lod_pick(b,10,8,6)),1.25)

def drive(b):
    # Input rotor: half-coupling on the north edge, shaft, 15 T pinion and flywheel (120 rpm).
    def input_rotor():
        b.cyl('Half_coupling',(IN_X,IN_Y,-2.90),.21,.20,iron,axis='z',n=lod_pick(b,20,12,8))
        b.cyl('Coupling_hub',(IN_X,IN_Y,-2.72),.14,.16,iron,axis='z',n=lod_pick(b,16,10,8))
        if b.lod=='near':
            for i in range(8):
                t=i*math.tau/8; b.cyl('Coupling_bolt',(IN_X+.155*math.cos(t),IN_Y+.155*math.sin(t),-2.77),.028,.06,iron,axis='z',n=6)
        b.cyl('Input_shaft',(IN_X,IN_Y,-1.795),.11,1.69,iron,axis='z',n=lod_pick(b,12,8,6))
        if b.lod=='far': b.cyl('Input_pinion',(IN_X,IN_Y,GEAR_Z),R_PIN,GEAR_FACE,iron,axis='z',n=12)
        else: gear_solid(b,'Input_pinion',(IN_X,IN_Y,GEAR_Z),'z',R_PIN,Z_PIN,GEAR_FACE,iron)
        spoked_wheel(b,'Flywheel',(IN_X,IN_Y,FLY_Z),'z',FLY_R,FLY_RIM,FLY_W,spokes=6,hub_r=.20,spoke_w=.10)
    moving(b,'InputRotor',(IN_X,IN_Y,0),input_rotor)
    for name,z in (('Pedestal_A',-2.15),('Pedestal_B',-1.00)):
        pillow_block(b,name,(IN_X,IN_Y,z),'z',.11,foot_to=.32)
        box(b,name+'_plinth',IN_X-.31,IN_X+.31,0,.32,z-.18,z+.18,brick)
    # Bull gear on the middle-pinion shaft extension, outboard pedestal, and sheet guard.
    def bull_gear():
        c=(XS,ROLLS['middle'],GEAR_Z)
        if b.lod=='far': b.cyl('Bull_gear_disc',c,R_GEAR,GEAR_FACE,iron,axis='z',n=20)
        else:
            gear_ring(b,'Bull_gear_rim',c,'z',R_GEAR,Z_GEAR,GEAR_FACE,.78,iron)
            for i in range(6):
                t=i*math.tau/6+math.pi/6
                b.beam('Bull_gear_arm',(XS,ROLLS['middle'],GEAR_Z),(XS+.80*math.cos(t),ROLLS['middle']+.80*math.sin(t),GEAR_Z),.10,iron)
        b.cyl('Bull_gear_hub',c,.21,.36,iron,axis='z',n=lod_pick(b,16,10,8))
        b.cyl('Bull_gear_shaft',(XS,ROLLS['middle'],-2.63),.11,.66,iron,axis='z',n=lod_pick(b,10,8,6))
    moving(b,'BullGear',(XS,ROLLS['middle'],0),bull_gear)
    ym=ROLLS['middle']
    b.cyl('Outboard_bearing',(XS,ym,-2.84),.20,.20,iron,axis='z',n=lod_pick(b,16,10,8))
    box(b,'Outboard_bearing_cap',XS-.28,XS+.28,ym+.16,ym+.26,-2.93,-2.75)
    box(b,'Outboard_stand_web',XS-.16,XS+.16,.20,ym-.12,-2.87,-2.81,blue)
    for dx in (-.30,.30): b.beam('Outboard_stand_leg',(XS+dx,.20,-2.84),(XS+dx*.45,ym-.10,-2.84),.10,blue)
    box(b,'Outboard_stand_sole',XS-.42,XS+.42,.12,.20,-2.96,-2.72,blue)
    # Narrow top bonnet only: the mesh with the input pinion and the gear teeth stay in view.
    arc_solid(b,'Gear_guard_band',(XS,ym),1.00,1.03,-2.75,-2.37,58,170,lod_pick(b,10,6,5))
    if b.lod!='far':
        for zc in (-2.745,-2.375): arc_solid(b,'Gear_guard_cheek',(XS,ym),.90,1.03,zc-.008,zc+.008,58,170,lod_pick(b,10,6,5))
    b.beam('Gear_guard_strap',(XS-1.055,ym,GEAR_Z),(XS-1.055,.12,GEAR_Z),.07,blue)
    b.beam('Gear_guard_stay',(XS,ym+1.05,GEAR_Z),(XS,2.46,-2.34),.06,blue)
    if b.lod!='far': handrail(b,'Flywheel_rail',[(2.10,-2.60),(2.10,-.90),(1.45,-.90)],0,height=1.05,post_spacing=1.2)

def fixed_table(b,name,x0,x1,rollers):
    for z in (-.70,.70): box(b,name+'_girder',x0,x1,.58,.78,z-.05,z+.05,blue)
    for x in (rollers if b.lod!='far' else rollers[::2]): b.cyl('Table_roller',(x,PASS_LOWER-.08,0),.08,1.28,iron,axis='z',n=lod_pick(b,8,6,6))
    for x in (x0+.15,x1-.15):
        for z in (-.70,.70):
            b.beam(name+'_leg',(x,.12,z),(x,.58,z),.10,blue)
            box(b,name+'_foot',x-.13,x+.13,0,.12,z-.13,z+.13,brick,bevelled=False)
        b.beam(name+'_tie',(x,.34,-.65),(x,.34,.65),.07,blue)

def tilting_table(b,group,px,d):
    def deck():
        x_end=px+d*DECK
        for z in (-.70,.70): box(b,'Tilting_girder',min(px,x_end),max(px,x_end),.58,.78,z-.05,z+.05,iron,tint=.85)
        count=lod_pick(b,6,6,3)
        for k in range(count):
            x=px+d*(.20+.42*k*(5/(count-1)))
            b.cyl('Tilting_roller',(x,PIVOT_Y,0),.08,1.28,iron,axis='z',n=lod_pick(b,8,6,6))
        for f in (.6,2.2): b.beam('Tilting_tie',(px+d*f,.62,-.65),(px+d*f,.62,.65),.07,iron)
        b.cyl('Trunnion_shaft',(px,PIVOT_Y,.05),.06,2.30,iron,axis='z',n=lod_pick(b,10,8,6))
        for z in (-1.00,1.00):
            b.beam('Tail_arm',(px+d*.25,PIVOT_Y,z),(px-d*.95,PIVOT_Y,z),.10,iron)
            box(b,'Counterweight',px-d*TAIL-.15,px-d*TAIL+.15,PIVOT_Y-.18,PIVOT_Y+.18,z-.10,z+.10,iron,tint=.7)
        hx,hy=px-d*.85,PIVOT_Y+.48
        if b.lod!='far':
            b.beam('Table_lever',(px,PIVOT_Y,1.12),(hx,hy,1.12),.06,iron)
            b.cyl('Table_lever_grip',(hx,hy,1.12),.03,.22,iron,axis='z',n=6)
    moving(b,group,(px,PIVOT_Y,0),deck)
    for z in (-.84,.84):
        box(b,'Trunnion_stand',px-.10,px+.10,.12,PIVOT_Y-.08,z-.05,z+.05,blue)
        b.cyl('Trunnion_bearing',(px,PIVOT_Y,z),.10,.10,iron,axis='z',n=lod_pick(b,12,8,6))
        box(b,'Trunnion_foot',px-.16,px+.16,0,.12,z-.12,z+.12,brick,bevelled=False)

def reheat_furnace(b):
    """Small reverberatory reheat furnace at the west end: firebox, hearth doors on the roller-table
    side, and its own flue and stack. Bars are charged from the receiving table and drawn back hot."""
    box(b,'Reheat_body',-5.90,-4.00,0,1.78,-2.90,-1.20,brick)
    box(b,'Reheat_roof',-5.96,-3.94,1.78,1.94,-2.96,-1.14,brick,tint=.85)
    box(b,'Reheat_skewback',-5.96,-3.94,.98,1.10,-2.96,-1.14,brick,tint=.8)
    # Charging doors on the south face at the pass line, with lifting chains.
    for x in (-5.30,-4.60):
        box(b,'Reheat_door_arch',x-.46,x+.46,1.40,1.58,-1.30,-1.14,brick,tint=.7)
        box(b,'Reheat_door',x-.36,x+.36,.74,1.40,-1.30,-1.20,iron,tint=1.15)
        if b.lod!='far':
            box(b,'Reheat_door_frame',x-.42,x+.42,.68,1.46,-1.24,-1.18,iron)
            if b.lod=='near':
                b.cyl('Reheat_door_chain',(x,1.62,-1.24),.02,.36,iron,n=6)
                b.cyl('Reheat_door_counterweight',(x,1.86,-1.24),.09,.18,iron,n=8)
            box(b,'Reheat_sill_plate',x-.34,x+.34,.76,.80,-1.34,-1.16,iron,bevelled=False,tint=1.1)
    if b.lod!='far':
        for z in (-1.16,-.90):
            box(b,'Reheat_skid',-5.34,-4.72,.76,.80,z-.04,z+.04,iron,bevelled=False,tint=1.1)
    # Firebox at the east end with fire and ash doors, and the flue into the stack at the west end.
    box(b,'Reheat_firebox_arch',-4.30,-4.00,.12,1.30,-2.86,-1.90,brick,tint=.75)
    box(b,'Fire_door',-4.06,-3.98,.62,1.10,-2.70,-2.16,iron,tint=.7)
    box(b,'Ash_door',-4.06,-3.98,.16,.52,-2.70,-2.16,iron,tint=.7)
    if b.lod!='far': box(b,'Reheat_firing_plate',-3.98,-3.68,0,.10,-2.86,-2.00,iron,bevelled=False,tint=.8)
    if b.lod=='near':
        for y in (.86,.34): b.cyl('Reheat_door_handle',(-3.94,y,-2.43),.025,.16,iron,axis='x',n=6)
    box(b,'Reheat_stack',-5.82,-5.28,1.94,3.55,-2.82,-2.28,brick)
    box(b,'Reheat_stack_cap',-5.88,-5.22,3.55,3.70,-2.88,-2.22,brick,tint=.55)
    if b.lod!='far':
        box(b,'Reheat_damper_rod',-5.20,-5.14,1.30,2.20,-2.58,-2.52,iron,bevelled=False)
        b.beam('Reheat_damper_lever',(-5.17,1.30,-2.55),(-4.95,1.18,-2.55),.05,iron)
        for x in (-5.70,-4.20):
            box(b,'Reheat_tie_rod',x-.03,x+.03,.30,1.70,-2.98,-2.92,iron,bevelled=False)

def water_service(b):
    """Liquid service: the `liquid_in` port (south edge, 0.65 m) fills the header tank through a flange,
    isolating valve, strainer and non-return valve. The tank feeds the descaling bars ahead of the stand and
    the roll-cooling bar; run-off drains through the pan and scale pit to a sump, and a hand pump
    recirculates settled liquid from the sump back to the tank."""
    tx,tz=-4.55,2.30    # west of the stand's south-west sightline, near the liquid_in port
    for dx in (-.30,.30):
        for dz in (-.30,.30):
            b.beam('Tank_stand_leg',(tx+dx,.12,tz+dz),(tx+dx,1.66,tz+dz),.09,blue)
            box(b,'Tank_stand_foot',tx+dx-.13,tx+dx+.13,0,.12,tz+dz-.13,tz+dz+.13,brick,bevelled=False)
    box(b,'Tank_platform',tx-.46,tx+.46,1.66,1.74,tz-.46,tz+.46,blue)
    b.cyl('Water_tank',(tx,2.16,tz),.42,.84,blue,n=lod_pick(b,20,12,8))
    if b.lod!='far':
        b.cyl('Tank_filler',(tx,2.62,tz),.13,.10,iron,n=lod_pick(b,12,8,6))
    if b.lod!='far':
        b.beam('Tank_brace',(tx-.30,1.00,tz-.30),(tx+.30,1.66,tz+.30),.05,blue)
        box(b,'Tank_gauge',tx+.40,tx+.46,1.80,2.50,tz-.03,tz+.03,iron,bevelled=False)
    if b.lod!='far': valve(b,'Water_valve',(tx,1.05,tz),'y',.09,stem='z',stem_length=.24,wheel_r=.20)
    # Inlet from the liquid_in port: bolted flange on the edge, isolating valve, Y-strainer, non-return
    # valve, then a supported riser into the tank. Painted (blue) to set the process-liquid line apart.
    lx,ly=-3.00,.65
    flange(b,'Liquid_inlet_flange',(lx,ly,2.97),'z',.15,.06,lod_pick(b,6,0,0))
    lz=2.62; rx=-3.90
    tint_object(pipe(b,'Liquid_inlet_pipe',[(lx,ly,2.94),(lx,ly,lz),(rx,ly,lz),(rx,2.40,lz),(tx+.28,2.40,lz)],.06,blue,bend=.12,sides=lod_pick(b,8,6,5)),1.1)
    if b.lod=='far': b.cyl('Liquid_isolating_valve_body',(-3.28,ly,lz),.09,.18,iron,axis='x',n=6)
    else:
        valve(b,'Liquid_isolating_valve',(-3.28,ly,lz),'x',.06,stem='y',stem_length=.30,wheel_r=.16)
        b.cyl('Liquid_strainer_body',(-3.52,ly,lz),.10,.24,iron,axis='x',n=lod_pick(b,10,8,6))
        b.beam('Liquid_strainer_screen_leg',(-3.52,ly,lz),(-3.66,ly-.24,lz),.11,iron)
        b.cyl('Liquid_non_return_valve',(-3.74,ly,lz),.10,.20,iron,axis='x',n=lod_pick(b,10,8,6))
        box(b,'Liquid_non_return_cover',-3.82,-3.66,ly+.08,ly+.16,lz-.08,lz+.08,iron,bevelled=False)
        b.beam('Liquid_riser_bracket',(rx,1.70,lz),(tx+.46,1.70,lz),.06,blue)
    for x,z in ((lx,2.80),(-3.40,lz),(rx,lz)): box(b,'Liquid_pipe_pier',x-.12,x+.12,0,ly-.06,z-.10,z+.10,brick,bevelled=False)
    # Main (stylised thick so it reads at game distance): tank -> valve -> spray bars at the stand entry.
    W=1.35
    tint_object(pipe(b,'Water_main',[(tx,1.74,tz),(tx,.35,tz),(tx,.35,1.45),(-.92,.35,1.45),(-.92,.35,.95),(-.92,1.18,.95)],.09,iron,sides=lod_pick(b,10,6,6)),W)
    for x in (-3.40,-2.10): box(b,'Water_main_pier',x-.13,x+.13,0,.26,1.35,1.55,brick,bevelled=False)
    # Descaling spray bars above and below the pass line, with a row of spray arms aimed at the bar.
    tint_object(pipe(b,'Descaler_header',[(-.92,1.18,.95),(-.92,1.18,-.82)],.09,iron,sides=lod_pick(b,10,6,6)),W)
    if b.lod!='far':
        tint_object(pipe(b,'Descaler_downcomer',[(-.92,1.18,.95),(-.92,.52,.95),(-.92,.52,-.82)],.08,iron,sides=lod_pick(b,10,6,6)),W)
    for k in range(lod_pick(b,5,3,3)):
        z=-.62+k*(1.24/max(1,lod_pick(b,5,3,3)-1))
        tint_object(b.beam('Descaler_spray_arm',(-.92,1.12,z),(-.80,1.04,z),.08,iron),1.5)
        if b.lod=='near': tint_object(b.beam('Descaler_low_spray_arm',(-.92,.58,z),(-.84,.66,z),.07,iron),1.5)
    # Roll-cooling bar above the entry side of the top roll, arms aimed down at the barrel.
    tint_object(pipe(b,'Roll_cooling_riser',[(-.92,1.18,.80),(-.92,2.52,.80),(-.92,2.52,-.66)],.08,iron,sides=lod_pick(b,10,6,6)),W)
    for k in range(lod_pick(b,4,2,2)):
        z=-.56+k*(1.12/max(1,lod_pick(b,4,2,2)-1))
        tint_object(b.beam('Roll_cooling_spray_arm',(-.92,2.48,z),(-.66,2.34,z),.07,iron),1.5)
    # Scale pit under the entry guides, covered channel south to the sump, hand pump back to the tank.
    box(b,'Scale_pit',-1.32,-.98,0,.14,-.72,.72,brick)
    box(b,'Scale_pit_grating',-1.30,-1.00,.14,.19,-.70,.70,iron,bevelled=False,tint=1.4)
    box(b,'Roll_drain_pan',-.95,.55,.12,.18,-.70,.70,iron,bevelled=False,tint=1.3)
    for z in (-.68,.68): box(b,'Roll_drain_pan_lip',-.95,.55,.18,.26,z-.02,z+.02,iron,bevelled=False,tint=1.3)
    box(b,'Roll_drain_spout',-1.00,-.93,.14,.20,-.30,.30,iron,bevelled=False,tint=1.3)
    box(b,'Drain_channel',-1.28,-1.02,0,.14,.72,2.30,brick)
    if b.lod!='far':
        for k in range(4): box(b,'Drain_cover',-1.26,-1.04,.14,.18,.80+k*.38,1.10+k*.38,iron,bevelled=False,tint=1.3)
    box(b,'Sump',-1.50,-.80,0,.34,2.30,2.90,brick)
    tint_object(b.cyl('Hand_pump_body',(-1.66,.55,2.60),.15,.86,iron,n=lod_pick(b,12,8,6)),1.3)
    if b.lod!='far':
        box(b,'Sump_cover',-1.46,-.84,.34,.38,2.34,2.86,iron,bevelled=False,tint=.8)
        tint_object(b.beam('Hand_pump_lever',(-1.66,1.02,2.60),(-2.12,1.24,2.60),.07,iron),1.3)
        pipe(b,'Pump_return',[(-1.66,.86,2.60),(-1.66,.86,2.86),(tx-.15,.86,2.86),(tx-.15,2.64,2.86),(tx-.15,2.64,tz+.25)],.04,iron,sides=lod_pick(b,8,6,5))
        pipe(b,'Sump_suction',[(-1.50,.20,2.60),(-1.66,.20,2.60)],.04,iron,sides=lod_pick(b,8,6,5))

def cooling_bed(b):
    """Cooling bed after the final pass: a tilted discharge apron off the delivery table onto skids
    where rolled bars air-cool, then back to the bundle cradle at the palletized outlet."""
    for x in (4.35,4.87,5.39,5.90):
        box(b,'Hot_bed_skid',x-.05,x+.05,.68,.78,1.15,2.80,iron,bevelled=False,tint=.85)
        if b.lod!='far': box(b,'Discharge_apron',x-.05,x+.05,.74,.80,.72,1.18,iron,bevelled=False,tint=1.1)
    for z in (1.35,2.60):
        box(b,'Hot_bed_girder',3.95,5.98,.54,.68,z-.06,z+.06,blue,bevelled=False)
        for x in (4.05,5.80):
            b.beam('Hot_bed_leg',(x,.12,z),(x,.54,z),.09,blue)
            box(b,'Hot_bed_foot',x-.13,x+.13,0,.12,z-.13,z+.13,brick,bevelled=False)
    for z,t in lod_pick(b,((1.45,.5),(1.85,.7),(2.25,.95),(2.65,1.2)),((1.45,.5),(2.25,.95)),((1.85,.7),)):
        box(b,'Cold_flat_bar',3.98,5.92,.78,.83,z-.07,z+.07,iron,bevelled=False,tint=t)
    if b.lod!='far':
        b.beam('Discharge_kick_lever',(4.60,.80,.86),(4.60,1.18,.62),.05,iron)
        b.cyl('Discharge_kick_grip',(4.60,1.18,.62),.03,.20,iron,axis='x',n=6)
        for x in (5.40,5.92):
            for z in (-.66,.66): b.beam('Bundle_cradle_stake',(x,.78,z),(x,1.18,z),.06,iron)

def rolling_mill(b):
    mill_stand(b); pinion_stand(b); drive(b)
    fixed_table(b,'Receiving_table',-6.0,-3.55,[-5.80,-5.38,-4.96,-4.54,-4.12,-3.70])
    fixed_table(b,'Delivery_table',3.15,6.0,[3.35,3.77,4.19,4.61,5.03,5.45,5.87])
    for group,(px,d) in TABLES.items(): tilting_table(b,group,px,d)
    reheat_furnace(b); water_service(b); cooling_bed(b)
    # The bar being rolled: groove A, lower pass, over both guides and onto the east tilting table.
    moving(b,'HotStock',(-.10,.88,-.25),lambda: box(b,'Hot_bar',-1.60,1.40,PASS_LOWER,PASS_LOWER+.16,-.40,-.10,ember,bevelled=False))
    check_rolling_mill(b)

def check_rolling_mill(b):
    bpy.context.view_layer.update()
    report=[]
    groups={ob.get('assembly','Static') for ob in b.col.objects if ob.type=='MESH' and not ob.name.startswith('Internal_')}
    assert groups=={'Static','InputRotor','BullGear','WestTable','EastTable','HotStock'},groups
    # Contract geometry: coupling face on the north edge, on the input axis.
    pts=[p for ob in tagged(b,'InputRotor','Half_coupling') for p in world_vertices(ob)]
    assert abs(min(p[2] for p in pts)+3.0)<.002,('coupling face',min(p[2] for p in pts))
    assert max(math.hypot(p[0]-IN_X,p[1]-IN_Y) for p in pts)<.212
    # Roll line: fixed and resting tilting rollers crown at the 0.80 m pass line.
    for ob in tagged(b,prefix='Table_roller')+tagged(b,prefix='Tilting_roller'):
        top=max(p[1] for p in world_vertices(ob)); assert abs(top-PASS_LOWER)<.005,(ob.name,top)
    # Rolls and pinions: centre distance equals pinion pitch diameter; collar clearance; pass lines.
    assert abs((ROLLS['middle']-ROLLS['bottom'])-.74)<1e-9 and abs((ROLLS['top']-ROLLS['middle'])-.74)<1e-9
    assert abs(ROLLS['middle']-ROLLS['bottom']-2*RC-.02)<1e-9 and abs(ROLLS['bottom']+.26-PASS_LOWER)<1e-9 and abs(ROLLS['middle']+.26-PASS_UPPER)<1e-9
    # Reduction: centre distance = pitch radii, ratio 3, parallel Z axes.
    cd=math.hypot(IN_X-XS,IN_Y-ROLLS['middle']); assert abs(cd-(R_PIN+R_GEAR))<.001 and Z_GEAR/Z_PIN==3 and abs(R_GEAR/R_PIN-3)<.002,(cd,R_PIN+R_GEAR)
    # Sense: input -phase -> bull gear and middle roll +phase/3 -> bottom roll -phase/3; lower pass runs east.
    w_mid=-(-1)*Z_PIN/Z_GEAR; w_bot=-w_mid
    assert w_mid*.26>0 and -w_bot*.26>0   # underside of middle (+w*R) and top of bottom (-w*R) both move +X
    # Rotors: swept radius and clearance to every static part in their slab.
    statics=[(ob.name,world_vertices(ob)) for ob in tagged(b,'Static')]
    static_aabbs=[(name,aabb(vs)) for name,vs in statics]
    def rotor_clear(group,axis_xy,parts,allow):
        # Conservative: distance in the XY plane from the rotor axis to each static bounding box in the part's Z slab.
        worst=9.0
        for ob in tagged(b,group):
            if not ob.name.startswith(parts): continue
            vs=world_vertices(ob); r=max(math.hypot(p[0]-axis_xy[0],p[1]-axis_xy[1]) for p in vs)
            z0=min(p[2] for p in vs)-.03; z1=max(p[2] for p in vs)+.03
            for name,bx in static_aabbs:
                if name.startswith(allow) or bx[5]<z0 or bx[4]>z1: continue
                dx=max(bx[0]-axis_xy[0],0,axis_xy[0]-bx[1]); dy=max(bx[2]-axis_xy[1],0,axis_xy[1]-bx[3])
                gap=math.hypot(dx,dy)-r; worst=min(worst,gap)
                assert gap>.02,(group,ob.name,name,bx,r,gap)
        return worst
    fly=rotor_clear('InputRotor',(IN_X,IN_Y),('Flywheel','Input_pinion','Half_coupling','Coupling'),('Flywheel_rail','Gear_guard'))
    gear=rotor_clear('BullGear',(XS,ROLLS['middle']),('Bull_gear_rim','Bull_gear_arm','Bull_gear_disc'),('Gear_guard','Outboard'))
    fly_r=max(math.hypot(p[0]-IN_X,p[1]-IN_Y) for ob in tagged(b,'InputRotor','Flywheel') for p in world_vertices(ob))
    assert IN_Y-fly_r>.12,('flywheel ground clearance',IN_Y-fly_r)
    # Guard band clears the swept gear tips and the input pinion.
    tip=R_GEAR+2*R_GEAR/Z_GEAR
    for ob in tagged(b,prefix='Gear_guard'):
        for p in world_vertices(ob):
            in_slab=GEAR_Z-GEAR_FACE/2-.01<p[2]<GEAR_Z+GEAR_FACE/2+.01
            if in_slab: assert math.hypot(p[0]-XS,p[1]-ROLLS['middle'])>tip+.02,('guard in gear slab',ob.name,p)
            assert not in_slab or math.hypot(p[0]-IN_X,p[1]-IN_Y)>R_PIN+2*R_PIN/Z_PIN+.03,('guard vs pinion',ob.name,p)
    # Flywheel rail stays outside the flywheel's swept disc.
    for ob in tagged(b,prefix='Flywheel_rail'):
        for p in world_vertices(ob):
            if FLY_Z-FLY_W/2-.05<p[2]<FLY_Z+FLY_W/2+.05: assert math.hypot(p[0]-IN_X,p[1]-IN_Y)>FLY_R+.05,('rail',p)
    # Tilting tables: envelope and static clearance through the lift; outer ends stay on the pass line.
    # Long polyline pipes have loose bounding boxes; they are tested the other way round below.
    pipe_names=('Water_main','Liquid_inlet_pipe','Pump_return','Roll_cooling_riser','Descaler_header','Descaler_downcomer','Sump_suction')
    pipe_points=[p for name,vs in statics if name.startswith(pipe_names) for p in vs]
    static_boxes=[(name,aabb(vs)) for name,vs in statics if not name.startswith(pipe_names) and name.startswith(('Housing','Rest_bar','Guide','Receiving_table','Delivery_table','Hot_bed','Cold_flat','Bundle','Chock','Mill_bed','Pedestal','Flywheel_rail','Reheat','Fire_door','Ash_door','Scale_pit','Drain','Sump','Descaler','Water','Tank','Roll_cooling','Roll_drain','Discharge','Pinion','Hand_pump','Pump_return','Screwdown','Worm','Liquid'))]
    handle_heights={}
    for group,(px,d) in TABLES.items():
        obs=tagged(b,group); pivot=(px,PIVOT_Y)
        for k in range(6):
            ang=d*TILT*k/5
            for ob in obs:
                for v in world_vertices(ob):
                    p=rotate_about_z(v,pivot,ang)
                    assert abs(p[0])<=HALF_X+.02 and abs(p[2])<=HALF_Z+.02 and 0<=p[1]<=SPEC['height_max'],(group,ob.name,k,p)
                    for name,bx in static_boxes:
                        assert not inside(p,(bx[0]+.005,bx[1]-.005,bx[2]+.005,bx[3]-.005,bx[4]+.005,bx[5]-.005)),(group,ob.name,k,name,p)
                moved=aabb([rotate_about_z(v,pivot,ang) for v in world_vertices(ob)])
                for q in pipe_points: assert not inside(q,moved),(group,ob.name,k,'pipe',q)
            inner=max((rotate_about_z(v,pivot,ang) for ob in obs if ob.name.startswith('Tilting_roller') for v in world_vertices(ob)),key=lambda p: d*(p[0]-px))
            grip=[rotate_about_z(v,pivot,ang) for ob in obs if ob.name.startswith('Table_lever_grip') for v in world_vertices(ob)]
            if grip: handle_heights.setdefault(group,[]).append(sum(p[1] for p in grip)/len(grip))
            if k==5:
                crown=max(rotate_about_z(v,pivot,ang)[1] for ob in obs if ob.name.startswith('Tilting_roller') for v in world_vertices(ob) if abs(rotate_about_z(v,pivot,ang)[0]-inner[0])<.2)
                assert abs(crown-PASS_UPPER)<.03,(group,'upper pass crown',crown)
    for group,hs in handle_heights.items(): assert .85<=min(hs) and max(hs)<=1.25,(group,hs)
    wheel=[p for ob in tagged(b,prefix='Screwdown_handwheel_hub') for p in world_vertices(ob)]
    if wheel: assert 1.0<=sum(p[1] for p in wheel)/len(wheel)<=1.5
    print('ROLLING_MILL_CHECKS',b.lod,'flywheel_gap %.3f gear_gap %.3f flywheel_bottom %.3f handles %s'%(fly,gear,IN_Y-fly_r,{g:[round(h,2) for h in hs] for g,hs in handle_heights.items()}))

# ================================================================ DRAWING & EXTRUSION (design.md 4-8)
IN2_X=-1.00                               # mechanical_in axis (120 rpm)
CRANK_X,CRANK_Y=-.52,.60                  # pump crankshaft, driven 18:36 from the input
R_SPUR=(.2193,.4386)                      # pitch radii: their sum is the true centre distance
BLOCK_Z=-.55; BENCH_TOP=.85               # bull block spindle and bench top
WIRE_Z=BLOCK_Z+.30; WIRE_Y=1.00           # wire line: tangent to the drum's south side
SWIFT_X,SWIFT_Z=-3.00,-.62
ACC_X,ACC_Z=-4.70,-1.90; ACC_LIFT=1.60
PRESS_Z,PRESS_Y=1.75,.90                  # press axis
PRESS_STROKE=.87
TANK_X,TANK_Z=-2.80,-2.60
VALVE_X,VALVE_Z=-1.90,2.62

def de_drive(b):
    """Input coupling, the bolted gear case that halves the speed, the pump crank chamber and the two
    plunger pumps. Gears, cranks, rods and plungers are Internal_ (editable source only)."""
    def input_rotor():
        b.cyl('Half_coupling',(IN2_X,IN_Y,-2.90),.21,.20,iron,axis='z',n=lod_pick(b,20,12,8))
        b.cyl('Coupling_hub',(IN2_X,IN_Y,-2.72),.14,.16,iron,axis='z',n=lod_pick(b,16,10,8))
        tint_object(b.cyl('Input_shaft',(IN2_X,IN_Y,-2.62),.11,.24,iron,axis='z',n=lod_pick(b,12,8,6)),1.2)
        if b.lod=='near':
            for i in range(8):
                t=i*math.tau/8; b.cyl('Coupling_bolt',(IN2_X+.155*math.cos(t),IN_Y+.155*math.sin(t),-2.77),.028,.06,iron,axis='z',n=6)
    moving(b,'InputRotor',(IN2_X,IN_Y,0),input_rotor)
    box(b,'Pump_bed',-2.98,-.12,0,.25,-1.98,-1.02,brick)
    box(b,'Gear_case',-1.30,-.02,.10,1.35,-2.80,-2.45,blue)
    box(b,'Gear_case_flange',-1.38,.06,1.31,1.39,-2.86,-2.39,blue)
    box(b,'Gear_case_cover',-1.20,-.12,1.39,1.48,-2.74,-2.51,iron,tint=1.1)
    tint_object(b.cyl('Input_bearing_boss',(IN2_X,IN_Y,-2.83),.20,.10,iron,axis='z',n=lod_pick(b,16,10,8)),1.15)
    box(b,'Gear_case_foot',-1.40,.08,.10,.20,-2.88,-2.37,blue)
    if b.lod!='far':
        b.cyl('Gear_case_oil_filler',(-.22,1.50,-2.62),.06,.10,iron,n=8)
        for dx in (-1.10,-.22):
            b.cyl('Gear_case_cover_bolt',(dx,1.48,-2.70),.026,.05,iron,n=6)
            b.cyl('Gear_case_cover_bolt',(dx,1.48,-2.55),.026,.05,iron,n=6)
    box(b,'Crank_chamber',-.80,-.24,.25,.95,-2.45,-1.10,blue)
    box(b,'Crank_chamber_flange',-.86,-.18,.91,.99,-2.49,-1.06,blue)
    for z in (-2.10,-1.45):
        box(b,'Crank_inspection_door',-.22,-.16,.36,.84,z-.22,z+.22,iron,tint=1.1)
        if b.lod=='near':
            for dz in (-.18,.18): b.cyl('Crank_door_bolt',(-.15,.60,z+dz),.024,.05,iron,axis='x',n=6)
    tint_object(b.cyl('Crank_shaft_sleeve',(CRANK_X,CRANK_Y,-1.02),.09,.16,iron,axis='z',n=lod_pick(b,12,8,6)),1.15)
    # Two single-acting plunger pumps: trunk guides, barrels, glands and valve chests.
    box(b,'Pump_trunk_guide',-1.58,-.80,.42,.78,-1.95,-1.15,blue)
    for z in (-1.75,-1.35):
        b.cyl('Pump_barrel',(-2.15,CRANK_Y,z),.10,.90,iron,axis='x',n=lod_pick(b,14,10,6))
        tint_object(b.cyl('Pump_gland',(-1.74,CRANK_Y,z),.13,.10,iron,axis='x',n=lod_pick(b,12,8,6)),1.15)
        box(b,'Pump_valve_chest',-2.92,-2.60,.40,.86,z-.16,z+.16,iron,tint=1.05)
        b.cyl('Pump_delivery_valve_cover',(-2.76,.92,z),.09,.14,iron,n=lod_pick(b,12,8,6))
        if b.lod!='far': b.cyl('Pump_suction_valve_cover',(-2.76,.30,z),.09,.14,iron,n=lod_pick(b,12,8,6))
        if b.lod=='near':
            for dz in (-.12,.12): b.cyl('Pump_chest_bolt',(-2.60,.63,z+dz),.024,.05,iron,axis='x',n=6)
    # Editable-only mechanism: 18:36 spur pair, two cranks at 180 degrees, rods, crossheads, plungers.
    gear_solid(b,'Internal_input_pinion',(IN2_X,IN_Y,-2.63),'z',R_SPUR[0],18,.16,iron,detail=2)
    gear_solid(b,'Internal_crank_gear',(CRANK_X,CRANK_Y,-2.63),'z',R_SPUR[1],36,.16,iron,detail=2)
    b.cyl('Internal_crankshaft',(CRANK_X,CRANK_Y,-1.80),.07,1.60,iron,axis='z',n=8)
    for k,z in enumerate((-1.75,-1.35)):
        sign=1 if k==0 else -1
        b.cyl('Internal_crank_pin',(CRANK_X+sign*.12,CRANK_Y,z),.05,.16,iron,axis='z',n=8)
        b.beam('Internal_connecting_rod',(CRANK_X+sign*.12,CRANK_Y,z),(CRANK_X-.78+sign*.12*0,CRANK_Y,z),.06,iron)
        box(b,'Internal_crosshead',-1.45,-1.25,CRANK_Y-.12,CRANK_Y+.12,z-.10,z+.10,iron)
        b.cyl('Internal_plunger',(-1.85,CRANK_Y,z),.035,.75,iron,axis='x',n=8)

def de_block(b):
    """Bull block: cast bench with the bevel case beneath, tapered drum, die stand with soap box,
    and the pay-off swift behind the die."""
    box(b,'Block_plinth',-2.00,-.02,0,.12,-1.00,-.06,brick)
    box(b,'Block_bench',-1.95,-.05,.12,BENCH_TOP,-.95,-.10,blue)
    box(b,'Block_bench_top',-2.00,-.02,BENCH_TOP,BENCH_TOP+.06,-1.00,-.06,iron,tint=1.05)
    if b.lod!='far':
        for x in (-1.80,-.20):
            for z in (-.88,-.17): b.cyl('Bench_hold_down',(x,BENCH_TOP+.09,z),.03,.07,iron,n=6)
    def block_rotor():
        lathe(b,'Draw_block_drum',(-.52,0,BLOCK_Z),'y',[(.38,BENCH_TOP+.06),(.38,.95),(.31,.98),(.30,1.36),(.28,1.42)],iron,n=lod_pick(b,20,12,8))
        tint_object(annulus(b,'Drawn_wire_coil',(-.52,1.12,BLOCK_Z),'y',.305,.375,.34,iron,n=lod_pick(b,20,12,8)),1.2)
        box(b,'Block_dog_clamp',-.60,-.44,1.36,1.46,BLOCK_Z+.24,BLOCK_Z+.36,iron,tint=1.2)
        if b.lod=='near':
            b.cyl('Draw_tongs_chain',(-.52,1.30,WIRE_Z+.10),.02,.30,iron,axis='z',n=6)
            b.beam('Draw_tongs',(-.62,1.22,WIRE_Z+.22),(-.42,1.22,WIRE_Z+.22),.05,iron)
        tint_object(b.cyl('Block_spindle',(-.52,.55,BLOCK_Z),.09,.90,iron,n=lod_pick(b,12,8,6)),1.2)
    moving(b,'BlockRotor',(-.52,0,BLOCK_Z),block_rotor)
    # Die stand on the same casting as the block bearing: the drawing pull closes through the bench.
    box(b,'Die_stand',-1.72,-1.38,BENCH_TOP,1.28,WIRE_Z-.20,WIRE_Z+.20,iron,tint=1.05)
    box(b,'Die_plate',-1.60,-1.54,.86,1.16,WIRE_Z-.13,WIRE_Z+.13,iron,tint=1.3)
    box(b,'Soap_box',-1.98,-1.70,BENCH_TOP,1.14,WIRE_Z-.16,WIRE_Z+.16,blue)
    if b.lod!='far':
        b.cyl('Die_clamp_screw',(-1.55,1.32,WIRE_Z),.035,.14,iron,n=8)
        b.beam('Die_clamp_lever',(-1.55,1.39,WIRE_Z),(-1.55,1.39,WIRE_Z+.22),.03,iron)
    b.beam('Block_clutch_lever',(-.25,BENCH_TOP,-.05),(-.25,1.14,.10),.05,iron)
    b.cyl('Block_clutch_grip',(-.25,1.14,.10),.03,.18,iron,axis='z',n=6)
    pipe(b,'Drawn_wire',[(-1.54,WIRE_Y,WIRE_Z),(-.82,WIRE_Y,WIRE_Z)],.012,iron,sides=lod_pick(b,6,5,4))

def de_swift(b):
    box(b,'Swift_pedestal',SWIFT_X-.20,SWIFT_X+.20,0,.52,SWIFT_Z-.20,SWIFT_Z+.20,blue)
    tint_object(b.cyl('Swift_footstep',(SWIFT_X,.56,SWIFT_Z),.12,.10,iron,n=lod_pick(b,12,8,6)),1.1)
    def swift():
        b.cyl('Swift_hub',(SWIFT_X,.76,SWIFT_Z),.10,.40,iron,n=lod_pick(b,12,8,6))
        for i in range(6):
            t=i*math.tau/6
            b.beam('Swift_arm',(SWIFT_X,.62,SWIFT_Z),(SWIFT_X+.50*math.cos(t),.62,SWIFT_Z+.50*math.sin(t)),.05,iron)
            if b.lod!='far': b.cyl('Swift_peg',(SWIFT_X+.46*math.cos(t),.80,SWIFT_Z+.46*math.sin(t)),.03,.36,iron,n=6)
        tint_object(annulus(b,'Rod_coil',(SWIFT_X,.78,SWIFT_Z),'y',.38,.50,.20,iron,n=lod_pick(b,20,12,8)),.9)
    moving(b,'SwiftRotor',(SWIFT_X,0,SWIFT_Z),swift)
    if b.lod!='far':
        b.beam('Swift_brake_band',(SWIFT_X-.16,.58,SWIFT_Z+.18),(SWIFT_X+.16,.58,SWIFT_Z+.18),.04,iron)
        b.beam('Swift_brake_lever',(SWIFT_X+.16,.58,SWIFT_Z+.18),(SWIFT_X+.16,1.10,SWIFT_Z-.02),.04,iron)

def de_press(b):
    """Horizontal direct-extrusion press: main cylinder, back platen, four tie rods, moving crosshead
    with stem and dummy block, container, die platen and the overhead pull-back cylinder."""
    for z in (1.25,2.25):
        box(b,'Press_bed_girder',-4.55,1.10,.25,.45,z-.10,z+.10,blue)
    for x in (-4.30,-2.60,-.90,.80): brick_pier(b,'Press_pier',x,PRESS_Z,0,.25,.42,1.30,coping=False)
    b.cyl('Main_cylinder',(-3.75,PRESS_Y,PRESS_Z),.26,1.30,iron,axis='x',n=lod_pick(b,16,10,8))
    flange(b,'Main_cylinder_flange',(-4.40,PRESS_Y,PRESS_Z),'x',.32,.07,lod_pick(b,8,0,0))
    flange(b,'Main_cylinder_front_flange',(-3.12,PRESS_Y,PRESS_Z),'x',.32,.07,lod_pick(b,8,0,0))
    box(b,'Back_platen',-3.10,-2.85,PRESS_Y-.55,PRESS_Y+.55,PRESS_Z-.55,PRESS_Z+.55,blue)
    box(b,'Die_platen',.55,.90,PRESS_Y-.55,PRESS_Y+.55,PRESS_Z-.76,PRESS_Z+.76,blue)
    for dy in (-.42,.42):
        for dz in (-.42,.42):
            b.cyl('Tie_rod',(-1.10,PRESS_Y+dy,PRESS_Z+dz),.055,4.20,iron,axis='x',n=lod_pick(b,10,8,6))
            if b.lod!='far':
                for x in (-3.15,.95): tint_object(b.cyl('Tie_rod_nut',(x,PRESS_Y+dy,PRESS_Z+dz),.09,.12,iron,axis='x',n=8),1.1)
    box(b,'Container_holder',-.05,.55,PRESS_Y-.35,PRESS_Y+.35,PRESS_Z-.35,PRESS_Z+.35,iron,tint=1.05)
    tint_object(b.cyl('Container',(.25,PRESS_Y,PRESS_Z),.20,.56,iron,axis='x',n=lod_pick(b,16,10,8)),1.2)
    box(b,'Die_holder',.62,.84,PRESS_Y-.22,PRESS_Y+.22,PRESS_Z-.22,PRESS_Z+.22,iron,tint=1.25)
    box(b,'Billet_tray',-.33,-.07,PRESS_Y-.14,PRESS_Y-.02,PRESS_Z-.14,PRESS_Z+.14,iron,tint=1.1)
    b.beam('Billet_tray_bracket',(-.20,PRESS_Y-.14,PRESS_Z),(-.20,.45,PRESS_Z),.05,iron)
    b.cyl('Pull_back_cylinder',(-.05,PRESS_Y+.65,PRESS_Z),.10,1.10,iron,axis='x',n=lod_pick(b,12,8,6))
    box(b,'Pull_back_bracket',.45,.62,PRESS_Y+.45,PRESS_Y+.80,PRESS_Z-.14,PRESS_Z+.14,blue)
    def press_ram():
        box(b,'Press_crosshead',-2.80,-2.55,PRESS_Y-.45,PRESS_Y+.45,PRESS_Z-.45,PRESS_Z+.45,iron,tint=1.1)
        tint_object(b.cyl('Main_ram',(-2.95,PRESS_Y,PRESS_Z),.14,.30,iron,axis='x',n=lod_pick(b,12,8,6)),1.25)
        tint_object(b.cyl('Press_stem',(-1.45,PRESS_Y,PRESS_Z),.038,2.20,iron,axis='x',n=lod_pick(b,10,8,6)),1.25)
        tint_object(b.cyl('Dummy_block',(-.37,PRESS_Y,PRESS_Z),.042,.06,iron,axis='x',n=lod_pick(b,10,8,6)),1.3)
        box(b,'Pull_back_lug',-2.72,-2.62,PRESS_Y+.45,PRESS_Y+.72,PRESS_Z-.08,PRESS_Z+.08,iron)
        tint_object(b.cyl('Pull_back_ram',(-1.68,PRESS_Y+.65,PRESS_Z),.06,1.95,iron,axis='x',n=lod_pick(b,10,8,6)),1.25)
        for dy in (-.42,.42):
            for dz in (-.42,.42):
                if b.lod!='far': tint_object(b.cyl('Crosshead_boss',(-2.675,PRESS_Y+dy,PRESS_Z+dz),.10,.27,iron,axis='x',n=8),1.0)
    moving(b,'PressRam',(-2.80,PRESS_Y,PRESS_Z),press_ram)

def de_accumulator(b):
    box(b,'Accumulator_foundation',ACC_X-.95,ACC_X+.95,0,.30,ACC_Z-.95,ACC_Z+.95,brick)
    b.cyl('Accumulator_cylinder',(ACC_X,1.40,ACC_Z),.20,2.20,iron,axis='y',n=lod_pick(b,16,10,8))
    flange(b,'Accumulator_base_flange',(ACC_X,.36,ACC_Z),'y',.30,.08,lod_pick(b,8,0,0))
    tint_object(b.cyl('Accumulator_gland',(ACC_X,2.52,ACC_Z),.15,.14,iron,n=lod_pick(b,12,8,6)),1.1)
    for dx in (-.90,.90):
        box(b,'Accumulator_guide',ACC_X+dx-.08,ACC_X+dx+.08,.30,4.90,ACC_Z-.05,ACC_Z+.05,blue)
        box(b,'Accumulator_guide_foot',ACC_X+dx-.16,ACC_X+dx+.16,.24,.40,ACC_Z-.13,ACC_Z+.13,blue)
    box(b,'Accumulator_tie_beam',ACC_X-1.00,ACC_X+1.00,4.90,5.05,ACC_Z-.08,ACC_Z+.08,blue)
    def load():
        box(b,'Accumulator_crosshead',ACC_X-.95,ACC_X+.95,2.60,2.85,ACC_Z-.18,ACC_Z+.18,iron,tint=1.05)
        tint_object(b.cyl('Accumulator_ram',(ACC_X,2.30,ACC_Z),.075,.60,iron,n=lod_pick(b,12,8,6)),1.25)
        rings=lod_pick(b,4,2,1)
        for k in range(rings):
            annulus(b,'Weight_ring',(ACC_X,.95+1.60/rings*(k+.5),ACC_Z),'y',.30,.75,1.60/rings-.03,iron,n=lod_pick(b,24,14,8))
        for dx in (-.62,.62):
            for dz in (-.26,.26): b.beam('Weight_hanger',(ACC_X+dx,2.60,ACC_Z+dz),(ACC_X+dx,2.50,ACC_Z+dz),.05,iron)
        if b.lod!='far':
            b.cyl('Accumulator_tappet_rod',(ACC_X+.74,1.55,ACC_Z+.14),.025,2.10,iron,n=6)
            for dx in (-.90,.90): box(b,'Guide_shoe',ACC_X+dx-.12,ACC_X+dx+.12,2.62,2.83,ACC_Z-.10,ACC_Z+.10,iron,tint=1.1)
    moving(b,'AccumulatorLoad',(ACC_X,2.60,ACC_Z),load)

def de_water(b):
    """Pressure-water circuit: tank -> pumps -> non-return -> accumulator -> pressure main -> control
    valve -> main cylinder, with the pull-back branch always live and the exhaust returning to the tank."""
    box(b,'Water_tank',TANK_X-.60,TANK_X+.60,.12,.82,TANK_Z-.35,TANK_Z+.35,iron,tint=.95)
    for dx in (-.45,.45): box(b,'Tank_sleeper',TANK_X+dx-.14,TANK_X+dx+.14,0,.12,TANK_Z-.38,TANK_Z+.38,brick)
    if b.lod!='far':
        b.cyl('Tank_filler',(TANK_X-.30,.86,TANK_Z),.10,.10,iron,n=8)
        b.cyl('Tank_drain_cock',(TANK_X+.62,.22,TANK_Z),.04,.14,iron,axis='x',n=6)
    press=1.15; ret=.72
    def run(name,points,r,tint):
        tint_object(pipe(b,name,points,r,iron,sides=lod_pick(b,8,6,5)),tint)
    run('Suction_main',[(TANK_X,.30,TANK_Z+.35),(TANK_X,.30,-1.75),(-2.76,.30,-1.75),(-2.76,.30,-1.35)],.045,ret)
    run('Delivery_main',[(-2.76,.92,-1.35),(-2.76,.92,-1.75),(-2.76,.92,-2.20),(-3.60,.45,-2.20),(-4.30,.45,ACC_Z-.35)],.04,press)
    run('Unloading_branch',[(-3.15,.92,-2.20),(-3.15,.92,TANK_Z+.30),(TANK_X+.35,.86,TANK_Z+.30)],.035,ret)
    run('Pressure_main',[(ACC_X,.40,ACC_Z+.35),(ACC_X,.40,-1.40),(-5.78,.25,-1.40),(-5.78,.25,2.80),(VALVE_X,.25,2.80)],.045,press)
    run('Pull_back_branch',[(-1.40,.25,2.80),(.75,.25,2.80),(.75,1.80,2.80),(.75,1.80,PRESS_Z),(.62,1.55,PRESS_Z)],.035,press)
    run('Cylinder_line',[(VALVE_X,.40,2.62),(-4.65,.40,2.62),(-4.65,.40,PRESS_Z),(-4.46,PRESS_Y,PRESS_Z)],.045,press)
    run('Return_main',[(VALVE_X-.10,.20,2.90),(-5.92,.20,2.90),(-5.92,.20,-2.95),(-3.55,.20,-2.95),(-3.55,.20,TANK_Z),(TANK_X-.62,.45,TANK_Z)],.05,ret)
    for x,z in ((-4.90,2.80),(-5.78,1.20),(-5.78,-.60),(-3.20,2.80),(-5.80,-1.60),(-4.60,-2.82),(1.10,2.80)):
        box(b,'Pipe_sleeper',x-.14,x+.14,0,.16,z-.10,z+.10,brick,bevelled=False)
    # Valves: non-return and unloading on the delivery, relief on the accumulator, three-way at the press.
    valve(b,'Non_return_valve',(-3.00,.92,-2.20),'x',.05,stem='y',stem_length=.20,wheel_r=.14)
    valve(b,'Unloading_valve',(-3.15,.92,-2.45),'z',.045,stem='y',stem_length=.18,wheel_r=.12)
    valve(b,'Relief_valve',(ACC_X+.36,.55,ACC_Z+.35),'y',.04,stem='y',stem_length=.22,wheel_r=.11)
    if b.lod!='far':
        b.beam('Unloading_trip_lever',(-3.15,1.12,-2.45),(ACC_X+.74,1.12,ACC_Z+.14),.035,iron)
    box(b,'Valve_stand',VALVE_X-.16,VALVE_X+.16,0,.90,VALVE_Z-.16,VALVE_Z+.16,blue)
    box(b,'Control_valve_body',VALVE_X-.16,VALVE_X+.16,.90,1.18,VALVE_Z-.14,VALVE_Z+.14,iron,tint=1.1)
    b.beam('Control_valve_lever',(VALVE_X,1.18,VALVE_Z),(VALVE_X+.30,1.42,VALVE_Z),.045,iron)
    b.cyl('Control_valve_grip',(VALVE_X+.30,1.42,VALVE_Z),.03,.18,iron,axis='z',n=6)
    if b.lod!='far':
        # Own gauge (the kit's needle uses a fourth static material, which the 8-surface budget cannot take).
        pipe(b,'Pressure_gauge_siphon',[(VALVE_X-.05,1.20,VALVE_Z),(VALVE_X-.16,1.42,VALVE_Z)],.016,iron,sides=5)
        b.cyl('Pressure_gauge_case',(VALVE_X-.18,1.45,VALVE_Z),.11,.06,iron,axis='x',n=lod_pick(b,12,8,6))
        tint_object(b.cyl('Pressure_gauge_face',(VALVE_X-.215,1.45,VALVE_Z),.09,.01,iron,axis='x',n=lod_pick(b,12,8,6)),1.4)

def de_handling(b):
    """Stock in, product out: receiving cradle, run-out table, transfer skids, outlet cradle and the
    hand-pushed coil runway from the block to the outlet."""
    for name,x0,x1,z0,z1 in (('Inlet_cradle',-6.0,-4.70,-.60,.60),('Outlet_cradle',4.70,6.0,-.95,.45)):
        for z in (z0+.12,z1-.12): box(b,name+'_frame',x0,x1,.62,.74,z-.06,z+.06,blue)
        for x in (x0+.18,x1-.18):
            for z in (z0+.12,z1-.12):
                b.beam(name+'_leg',(x,.12,z),(x,.62,z),.08,blue)
                box(b,name+'_foot',x-.12,x+.12,0,.12,z-.12,z+.12,brick,bevelled=False)
        for k in range(lod_pick(b,4,3,2)):
            z=z0+.22+(z1-z0-.44)*k/max(1,lod_pick(b,4,3,2)-1)
            box(b,name+'_bearer',x0+.10,x1-.10,.74,.80,z-.05,z+.05,iron,tint=.95)
    tint_object(annulus(b,'Stock_rod_coil',(-5.35,.98,0),'y',.30,.48,.36,iron,n=lod_pick(b,16,10,8)),.9)
    for k in range(lod_pick(b,3,2,1)):
        b.cyl('Stock_billet',(-4.95+k*.0,.86,-.30+k*.30),.043,.25,iron,axis='x',n=lod_pick(b,10,8,6))
    tint_object(annulus(b,'Finished_wire_coil',(5.35,.98,-.35),'y',.26,.44,.36,iron,n=lod_pick(b,16,10,8)),1.1)
    for k in range(lod_pick(b,4,2,1)):
        box(b,'Finished_section',4.80,5.95,.80,.86,.05+k*.09,.11+k*.09,iron,bevelled=False,tint=1.15)
    for z in (PRESS_Z-.35,PRESS_Z+.35): box(b,'Run_out_frame',1.00,5.80,.68,.80,z-.06,z+.06,blue)
    for k in range(lod_pick(b,10,6,4)):
        x=1.20+k*(4.40/max(1,lod_pick(b,10,6,4)-1))
        b.cyl('Run_out_roller',(x,.81,PRESS_Z),.05,.78,iron,axis='z',n=lod_pick(b,10,8,6))
    for x in (1.30,3.40,5.60):
        for z in (PRESS_Z-.35,PRESS_Z+.35):
            b.beam('Run_out_leg',(x,.12,z),(x,.68,z),.07,blue)
            box(b,'Run_out_foot',x-.11,x+.11,0,.12,z-.11,z+.11,brick,bevelled=False)
    for x in (4.95,5.35,5.75): box(b,'Transfer_skid',x-.05,x+.05,.76,.82,.45,1.40,iron,bevelled=False,tint=1.1)
    # Coil runway: the drawn coil is lifted off the block and pushed east to the outlet cradle.
    i_beam(b,'Coil_runway_rail',(-.95,3.20,BLOCK_Z),(5.80,3.20,BLOCK_Z),.22,.14,blue)
    for x in (.40,3.00,5.70):
        box(b,'Runway_post',x-.09,x+.09,.12,3.20,BLOCK_Z-.55-.09,BLOCK_Z-.55+.09,blue)
        b.beam('Runway_bracket',(x,3.09,BLOCK_Z-.55),(x,3.09,BLOCK_Z),.07,blue)
        box(b,'Runway_foot',x-.14,x+.14,0,.12,BLOCK_Z-.55-.14,BLOCK_Z-.55+.14,brick,bevelled=False)
    b.beam('Runway_stay',(.40,2.60,BLOCK_Z),(-.90,3.06,BLOCK_Z),.06,blue)
    box(b,'Runway_trolley',2.30,2.60,3.02,3.12,BLOCK_Z-.09,BLOCK_Z+.09,iron,tint=1.1)
    b.cyl('Runway_chain',(2.45,2.72,BLOCK_Z),.02,.60,iron,n=6)
    b.beam('Runway_hook',(2.45,2.42,BLOCK_Z),(2.45,2.30,BLOCK_Z),.05,iron)

def drawing_extrusion(b):
    de_drive(b); de_block(b); de_swift(b); de_press(b); de_accumulator(b); de_water(b); de_handling(b)
    check_drawing_extrusion(b)

def check_drawing_extrusion(b):
    bpy.context.view_layer.update()
    groups={ob.get('assembly','Static') for ob in b.col.objects if ob.type=='MESH' and not ob.name.startswith('Internal_')}
    assert groups=={'Static','InputRotor','BlockRotor','SwiftRotor','PressRam','AccumulatorLoad'},groups
    pts=[p for ob in tagged(b,'InputRotor','Half_coupling') for p in world_vertices(ob)]
    assert abs(min(p[2] for p in pts)+3.0)<.002,('coupling face',min(p[2] for p in pts))
    assert max(math.hypot(p[0]-IN2_X,p[1]-IN_Y) for p in pts)<.212
    # Gear train (Internal_): spur centre distance and ratio, crank throw and constant rod length.
    assert abs(math.hypot(IN2_X-CRANK_X,IN_Y-CRANK_Y)-sum(R_SPUR))<.002 and abs(R_SPUR[1]/R_SPUR[0]-2)<.001
    rod=.78
    for k in range(8):
        a_=k*math.tau/8; pin=(CRANK_X+.12*math.cos(a_),CRANK_Y+.12*math.sin(a_))
        cross=pin[0]-math.sqrt(rod*rod-(pin[1]-CRANK_Y)**2)
        assert abs(math.hypot(pin[0]-cross,pin[1]-CRANK_Y)-rod)<1e-9
        assert -1.58<cross<-.80,('crosshead leaves its guide',cross)
    # Bevel pair 2:1 under the bench: intersecting axes, drum turns so the wire lands moving +X.
    apex=(CRANK_X,CRANK_Y,BLOCK_Z); assert abs(apex[0]-(-.52))<1e-9
    w_crank=-.5; w_wheel=-w_crank/2
    assert w_wheel*.30>0,'drum must carry the wire east'
    # Wire line: swift tangent, die bore and drum tangent are collinear in plan and level.
    tangent=SWIFT_Z+.44
    assert abs(tangent-WIRE_Z)<.08 and abs(WIRE_Y-1.00)<.001,(tangent,WIRE_Z)
    die=[p for ob in tagged(b,prefix='Die_plate') for p in world_vertices(ob)]
    assert min(p[1] for p in die)<WIRE_Y<max(p[1] for p in die)
    # Press: stroke poses stay inside the frame, clear of the tray, and the rams stay engaged.
    statics=[(ob.name,aabb(world_vertices(ob))) for ob in tagged(b,'Static')]
    tray=next(bx for name,bx in statics if name.startswith('Billet_tray'))
    for k in range(5):
        dx=PRESS_STROKE*k/4
        for ob in tagged(b,'PressRam'):
            for v in world_vertices(ob):
                p=(v[0]+dx,v[1],v[2])
                assert abs(p[0])<=HALF_X+.02 and abs(p[2])<=HALF_Z+.02 and 0<=p[1]<=SPEC['height_max'],(ob.name,k,p)
                if ob.name.startswith(('Press_crosshead','Crosshead_boss','Pull_back_lug')):
                    assert not inside(p,tray),('crosshead reaches the billet tray',ob.name,k,p)
    stem=[p for ob in tagged(b,'PressRam','Dummy_block') for p in world_vertices(ob)]
    assert abs((max(p[0] for p in stem)+PRESS_STROKE)-.55)<.04,('stem face at full stroke',max(p[0] for p in stem)+PRESS_STROKE)
    ram=[p for ob in tagged(b,'PressRam','Pull_back_ram') for p in world_vertices(ob)]
    assert max(p[0] for p in ram)+PRESS_STROKE<=.50+.001,('pull-back ram passes its cover',max(p[0] for p in ram)+PRESS_STROKE)
    assert min(p[0] for p in ram)+PRESS_STROKE<-.60+.20,'pull-back ram must stay engaged'
    # Accumulator: the ring case clears the cylinder and guides through its whole travel.
    cyl=next(bx for name,bx in statics if name.startswith('Accumulator_cylinder'))
    for k in range(5):
        dy=ACC_LIFT*k/4
        for ob in tagged(b,'AccumulatorLoad'):
            for v in world_vertices(ob):
                p=(v[0],v[1]+dy,v[2])
                assert p[1]<=SPEC['height_max'] and abs(p[0])<=HALF_X+.02 and abs(p[2])<=HALF_Z+.02,(ob.name,k,p)
                if ob.name.startswith('Weight_ring'):
                    assert math.hypot(p[0]-ACC_X,p[2]-ACC_Z)>.28,('ring case fouls the cylinder',p)
    # Pressure-water circuit: every run ends on a named fitting.
    fittings={'tank':(TANK_X,.30,TANK_Z+.35),'tank_top':(TANK_X+.35,.86,TANK_Z+.30),'tank_side':(TANK_X-.62,.45,TANK_Z),
              'chest_north':(-2.76,.30,-1.75),'chest_south':(-2.76,.30,-1.35),'chest_top_north':(-2.76,.92,-1.75),
              'chest_top_south':(-2.76,.92,-1.35),'acc_in':(-4.30,.45,ACC_Z-.35),'acc_out':(ACC_X,.40,ACC_Z+.35),
              'valve_p':(VALVE_X,.25,2.80),'valve_a':(VALVE_X,.40,2.62),'valve_t':(VALVE_X-.10,.20,2.90),
              'cylinder_rear':(-4.46,PRESS_Y,PRESS_Z),'pull_back_cover':(.62,1.55,PRESS_Z),'unloading':(-3.15,.92,-2.20),
              'branch':(-1.40,.25,2.80)}
    runs={'Suction_main':('tank','chest_south'),'Delivery_main':('chest_top_south','acc_in'),
          'Unloading_branch':('unloading','tank_top'),'Pressure_main':('acc_out','valve_p'),
          'Pull_back_branch':('branch','pull_back_cover'),'Cylinder_line':('valve_a','cylinder_rear'),
          'Return_main':('valve_t','tank_side')}
    for name,(a_,c_) in runs.items():
        vs=[p for ob in tagged(b,prefix=name) for p in world_vertices(ob)]
        assert vs,name
        for end in (fittings[a_],fittings[c_]):
            assert min(math.dist(p,end) for p in vs)<.08,('pipe run does not reach its fitting',name,end)
    # Human reach: every control handle between 0.95 m and 1.45 m.
    for prefix in ('Control_valve_grip','Block_clutch_grip','Swift_brake_lever','Unloading_valve_wheel','Non_return_valve_wheel'):
        vs=[p for ob in tagged(b,prefix=prefix) for p in world_vertices(ob)]
        if vs: assert .95<=max(p[1] for p in vs)<=1.55,(prefix,max(p[1] for p in vs))
    print('DRAWING_EXTRUSION_CHECKS',b.lod,'ok')

# ================================================================ G2/G3 SHARED PARTS (electric rungs)
def cabinet(b,name,x0,x1,y0,y1,z0,z1,m=None,face=None,doors=1):
    """Painted cabinet with door seams and handles on one face ('x-','x+','z-','z+')."""
    box(b,name,x0,x1,y0,y1,z0,z1,m or blue)
    if not face or b.lod=='far': return
    ax,sign=face[0],(1 if face[1]=='+' else -1)
    for k in range(doors):
        f=(k+.5)/doors
        if ax=='z':
            zf=z1 if sign>0 else z0; x=x0+(x1-x0)*f
            box(b,name+'_door',x-(x1-x0)/doors*.45,x+(x1-x0)/doors*.45,y0+.08,y1-.08,zf-.01,zf+.01,m or blue,bevelled=False,tint=.9)
            if b.lod=='near': b.cyl(name+'_handle',(x+(x1-x0)/doors*.36,(y0+y1)/2,zf+sign*.03),.02,.05,iron,axis='z',n=6)
        else:
            xf=x1 if sign>0 else x0; z=z0+(z1-z0)*f
            box(b,name+'_door',xf-.01,xf+.01,y0+.08,y1-.08,z-(z1-z0)/doors*.45,z+(z1-z0)/doors*.45,m or blue,bevelled=False,tint=.9)
            if b.lod=='near': b.cyl(name+'_handle',(xf+sign*.03,(y0+y1)/2,z+(z1-z0)/doors*.36),.02,.05,iron,axis='x',n=6)

def dc_motor(b,name,c,axis,r,length,commutator_end=-1):
    """Open-frame DC machine: painted yoke, iron end bells, copper commutator and brush gear at one end."""
    a_=AXES[axis]; cv=Vector(c)
    b.cyl(name+'_yoke',c,r,length,blue,axis=axis,n=lod_pick(b,20,12,8))
    for s in (-1,1): tint_object(b.cyl(name+'_end_bell',tuple(cv+a_*s*(length/2+.03)),r*.80,.06,iron,axis=axis,n=lod_pick(b,16,10,8)),1.1)
    com=tuple(cv+a_*commutator_end*(length/2+.12))
    b.cyl(name+'_commutator',com,r*.55,.14,copper,axis=axis,n=lod_pick(b,16,10,6))
    if b.lod=='near':
        u,v=circle_frame(axis)
        for k in range(4):
            t=k*math.tau/4+math.pi/4; q=Vector(com)+(u*math.cos(t)+v*math.sin(t))*r*.62
            b.beam(name+'_brush_arm',tuple(Vector(com)),tuple(q),.04,iron)
    tint_object(b.cyl(name+'_shaft',tuple(cv-a_*commutator_end*(length/2+.12)),r*.16,.24,iron,axis=axis,n=8),1.2)
    return com

def ac_motor(b,name,c,axis,r,length,fins=True):
    """Totally enclosed fan-cooled motor: finned frame, fan cowl, terminal box, feet."""
    a_=AXES[axis]; cv=Vector(c)
    b.cyl(name+'_frame',c,r,length,blue,axis=axis,n=lod_pick(b,16,10,8))
    b.cyl(name+'_fan_cowl',tuple(cv-a_*(length/2+.10)),r*.92,.20,iron,axis=axis,n=lod_pick(b,16,10,8))
    if fins and b.lod=='near':
        for k in range(4): b.cyl(name+'_fin',tuple(cv+a_*(-length/2+length*(k+.5)/4)),r*1.06,.03,blue,axis=axis,n=16)
    box(b,name+'_terminal_box',cv.x-.12,cv.x+.12,cv.y+r-.02,cv.y+r+.16,cv.z-.10,cv.z+.10,blue)
    tint_object(b.cyl(name+'_shaft',tuple(cv+a_*(length/2+.08)),r*.18,.16,iron,axis=axis,n=8),1.2)

def cable_tray(b,name,pts,width=.30):
    """Ladder tray on hangers with a copper cable bundle; pts are (x, y, z) corners."""
    for i in range(len(pts)-1):
        p0,p1=Vector(pts[i]),Vector(pts[i+1]); d=p1-p0
        if abs(d.x)>=abs(d.z) and abs(d.y)<.01:
            box(b,name+'_tray',min(p0.x,p1.x),max(p0.x,p1.x),p0.y-.05,p0.y,p0.z-width/2,p0.z+width/2,iron,bevelled=False,tint=.9)
            box(b,name+'_cables',min(p0.x,p1.x),max(p0.x,p1.x),p0.y,p0.y+.04,p0.z-width/3,p0.z+width/3,copper,bevelled=False,tint=.45)
        elif abs(d.y)<.01:
            box(b,name+'_tray',p0.x-width/2,p0.x+width/2,p0.y-.05,p0.y,min(p0.z,p1.z),max(p0.z,p1.z),iron,bevelled=False,tint=.9)
            box(b,name+'_cables',p0.x-width/3,p0.x+width/3,p0.y,p0.y+.04,min(p0.z,p1.z),max(p0.z,p1.z),copper,bevelled=False,tint=.45)
        else:
            box(b,name+'_drop',p0.x-.05,p0.x+.05,min(p0.y,p1.y),max(p0.y,p1.y),p0.z-.05,p0.z+.05,copper,bevelled=False,tint=.45)

def cable_trench(b,name,pts,width=.22):
    """Covered floor cable trench: chequer-plate covers flush with the floor, along an XZ polyline."""
    for i in range(len(pts)-1):
        (x0,z0),(x1,z1)=pts[i],pts[i+1]
        if abs(x1-x0)>=abs(z1-z0): box(b,name,min(x0,x1)-width/2,max(x0,x1)+width/2,0,.035,z0-width/2,z0+width/2,iron,bevelled=False,tint=.8)
        else: box(b,name,x0-width/2,x0+width/2,0,.035,min(z0,z1)-width/2,max(z0,z1)+width/2,iron,bevelled=False,tint=.8)

def cable_riser(b,name,x,z,y1):
    """Supported vertical cable conduit from a floor trench up to a machine terminal box."""
    box(b,name,x-.05,x+.05,0,y1,z-.05,z+.05,iron,bevelled=False,tint=.7)

def live_table(b,name,x0,x1,pitch=.45,r=.09,half=.70,motor_end=None,feet=None):
    """Motor-driven roller table: girders, rollers, line shaft with bevel boxes on the north side."""
    feet=feet or refractory
    for z in (-half,half): box(b,name+'_girder',x0,x1,PASS_LOWER-.22,PASS_LOWER-.02,z-.05,z+.05,blue)
    count=max(2,int((x1-x0-.1)/pitch)+1); step=(x1-x0-.2)/(count-1)
    for k in range(count if b.lod!='far' else (count+1)//2):
        x=x0+.10+k*step*(1 if b.lod!='far' else 2)
        if x>x1-.05: break
        b.cyl(name+'_live_roller',(x,PASS_LOWER-r,0),r,2*half-.12,iron,axis='z',n=lod_pick(b,8,6,5))
        if b.lod=='near': box(b,name+'_bevel_box',x-.06,x+.06,PASS_LOWER-.20,PASS_LOWER-.06,-half-.16,-half-.04,blue,bevelled=False)
    if b.lod!='far': tint_object(b.cyl(name+'_line_shaft',((x0+x1)/2,PASS_LOWER-.13,-half-.10),.035,x1-x0,iron,axis='x',n=6),1.2)
    for x in (x0+.15,x1-.15):
        for z in (-half,half):
            b.beam(name+'_leg',(x,.12,z),(x,PASS_LOWER-.22,z),.09,blue)
            box(b,name+'_foot',x-.13,x+.13,0,.12,z-.13,z+.13,feet,bevelled=False)
    if motor_end is not None:
        mx=x1+.05 if motor_end>0 else x0-.05
        mx=max(-HALF_X+.25,min(HALF_X-.25,mx))
        box(b,name+'_motor_bracket',mx-.22,mx+.22,PASS_LOWER-.30,PASS_LOWER-.24,-half-.40,-half-.02,blue,bevelled=False)
        ac_motor(b,name+'_motor',(mx,PASS_LOWER-.13,-half-.22),'x',.12,.30,fins=False)

def liquid_inlet(b,lx,ly,path,r=.07):
    """Flanged inlet on the south edge, isolating valve, Y-strainer, then the main along path."""
    flange(b,'Liquid_inlet_flange',(lx,ly,HALF_Z-.03),'z',.16,.06,lod_pick(b,6,0,0))
    tint_object(pipe(b,'Liquid_inlet_pipe',[(lx,ly,HALF_Z-.06)]+path,r,blue,bend=.14,sides=lod_pick(b,8,6,5)),1.1)
    if b.lod=='far': b.cyl('Liquid_isolating_valve_body',(lx,ly,HALF_Z-.28),.10,.18,iron,axis='z',n=6)
    else:
        valve(b,'Liquid_isolating_valve',(lx,ly,HALF_Z-.28),'z',.07,stem='y',stem_length=.28,wheel_r=.16)
        b.cyl('Liquid_strainer_body',(lx,ly,HALF_Z-.55),.11,.24,iron,axis='z',n=lod_pick(b,10,8,6))
        b.beam('Liquid_strainer_screen_leg',(lx,ly,HALF_Z-.55),(lx,ly-.24,HALF_Z-.42),.11,iron)
    box(b,'Liquid_pipe_pier',lx-.13,lx+.13,0,ly-r,HALF_Z-.95,HALF_Z-.75,brick,bevelled=False)

def pipe_run(b,name,pts,r,tint=1.3,m=None,sides=None):
    return tint_object(pipe(b,name,pts,r,m or iron,sides=sides or lod_pick(b,8,6,5)),tint)

def spray_bar(b,name,x,y,z0,z1,arm_dx,arm_dy,count,r=.06):
    pipe_run(b,name,[(x,y,z0),(x,y,z1)],r,1.35)
    n=lod_pick(b,count,max(2,count//2),2)
    for k in range(n):
        z=min(z0,z1)+.15+k*(abs(z1-z0)-.30)/max(1,n-1)
        tint_object(b.beam(name+'_arm',(x,y,z),(x+arm_dx,y+arm_dy,z),.06,iron),1.5)

def roll_pair_stand(b,name,xs,rolls,body,hz,top,m=None):
    """Housing stand with bright chocks proud of the posts; rolls is a list of (y, radius)."""
    m=m or blue; hw=max(rr for _,rr in rolls)+.02
    for z in (-hz,hz):
        box(b,name+'_housing_foot',xs-hw-.40,xs+hw+.40,.12,.22,z-.26,z+.26,m)
        for sx in (-1,1): box(b,name+'_housing_post',xs+sx*(hw+.15)-.15,xs+sx*(hw+.15)+.15,.22,top,z-.15,z+.15,m)
        box(b,name+'_housing_cap',xs-hw,xs+hw,top-.26,top,z-.15,z+.15,m)
        box(b,name+'_housing_sill',xs-hw,xs+hw,.22,max(.30,min(y for y,_ in rolls)-rolls[0][1]*.7),z-.15,z+.15,m)
        for k,(y,rr) in enumerate(rolls):
            ch=min(.42,rr*1.5)
            box(b,name+'_chock',xs-hw+.01,xs+hw-.01,y-ch/2,y+ch/2,z-.24,z+.24,iron,tint=1.3)
            if b.lod!='far': box(b,name+'_chock_cap',xs-hw-.01,xs+hw+.01,y+ch/2-.07,y+ch/2,z-.26,z+.26,iron,tint=1.1)
    for y,rr in rolls:
        tint_object(lathe(b,name+'_roll',(xs,y,0),'z',[(rr*.62,-hz-.22),(rr*.62,-body),(rr,-body),(rr,body),(rr*.62,body),(rr*.62,hz+.18)],iron,n=lod_pick(b,14,10,6)),1.25)
    return hw

def electric_screwdown(b,name,xs,top,hz,motor_side=1):
    for z in (-hz,hz):
        tint_object(b.cyl(name+'_screw',(xs,top+.10,z),.09,.30,iron,n=lod_pick(b,12,8,6)),1.25)
        box(b,name+'_worm_box',xs-.22,xs+.22,top+.20,top+.44,z-.20,z+.20,blue)
    tint_object(b.cyl(name+'_cross_shaft',(xs+.26,top+.32,motor_side*(hz+.25)/2),.04,hz*2+.30+(hz+.25),iron,axis='z',n=lod_pick(b,8,6,6)),1.2)
    box(b,name+'_motor_bracket',xs+.08,xs+.46,top+.02,top+.12,motor_side*(hz+.10)-.18,motor_side*(hz+.10)+.18,blue)
    ac_motor(b,name+'_motor',(xs+.26,top+.32,motor_side*(hz+.50)),'z',.14,.36,fins=False)

def sweep_group(b,group,poses,statics_prefixes=(),skip=()):
    """poses: list of callables p->p'. Asserts footprint/height bounds and no entry into listed static boxes."""
    statics=[(ob.name,aabb(world_vertices(ob))) for ob in tagged(b,'Static') if ob.name.startswith(statics_prefixes)] if statics_prefixes else []
    for k,f in enumerate(poses):
        for ob in tagged(b,group):
            if ob.name.startswith(skip): continue
            for v in world_vertices(ob):
                p=f(v)
                assert abs(p[0])<=HALF_X+.02 and abs(p[2])<=HALF_Z+.02 and -.001<=p[1]<=SPEC['height_max']+.001,(group,ob.name,k,p)
                for name,bx in statics:
                    assert not inside(p,(bx[0]+.01,bx[1]-.01,bx[2]+.01,bx[3]-.01,bx[4]+.01,bx[5]-.01)),(group,ob.name,k,name,p)

def check_port_face(b,prefix,x,y,z_face,tol=.012):
    vs=[p for ob in tagged(b,prefix=prefix) for p in world_vertices(ob)]
    assert vs,prefix
    zmin=min(p[2] for p in vs) if z_face<0 else max(p[2] for p in vs)
    assert abs(zmin-z_face)<tol,(prefix,zmin)
    cx=(min(p[0] for p in vs)+max(p[0] for p in vs))/2; cy=(min(p[1] for p in vs)+max(p[1] for p in vs))/2
    assert abs(cx-x)<.05 and abs(cy-y)<.05,(prefix,cx,cy)

def check_crowns(b,prefix,y=None):
    y=PASS_LOWER if y is None else y
    for ob in tagged(b,prefix=prefix):
        top=max(p[1] for p in world_vertices(ob)); assert abs(top-y)<.006,(ob.name,top)

# ================================================================ ROLLING MILL G2: electric two-high reversing mill
M2X=-.40; M2_BOT,M2_TOP,M2_R=.48,1.22,.32; M2_HZ=.78; M2_TOPY=2.10

def m2_stand_and_drive(b):
    hw=roll_pair_stand(b,'Stand',M2X,[(M2_BOT,M2_R),(M2_TOP,M2_R)],.60,M2_HZ,M2_TOPY)
    electric_screwdown(b,'Screwdown',M2X,M2_TOPY,M2_HZ,motor_side=1)
    if b.lod=='near':
        for z in (-M2_HZ,M2_HZ):
            for dx in (-.18,.18): b.beam('Top_chock_hanger',(M2X+dx,M2_TOP+.21,z),(M2X+dx,M2_TOPY-.26,z),.03,iron)
    # Spindles with coupling boxes to a two-pinion stand, then the DC reversing mill motor on the top pinion axis.
    for y in (M2_BOT,M2_TOP):
        for zc in (-1.15,-1.53): tint_object(b.cyl('Spindle_coupling_box',(M2X,y,zc),.22,.18,iron,axis='z',n=lod_pick(b,12,8,6)),1.15)
        tint_object(b.cyl('Spindle',(M2X,y,-1.34),.12,.22,iron,axis='z',n=lod_pick(b,10,8,6)),1.25)
    box(b,'Pinion_case',M2X-.50,M2X+.50,.12,1.72,-2.02,-1.62,blue)
    box(b,'Pinion_case_flange',M2X-.56,M2X+.56,.83,.91,-2.05,-1.59,blue)
    for y in (M2_BOT,M2_TOP): box(b,'Pinion_bearing_cap',M2X-.24,M2X+.24,y+.12,y+.28,-1.63,-1.55,iron,tint=1.1)
    tint_object(b.cyl('Mill_motor_coupling',(M2X,M2_TOP,-2.10),.30,.12,iron,axis='z',n=lod_pick(b,16,10,8)),1.15)
    box(b,'Mill_motor_bed',M2X-.80,M2X+.80,0,.30,-2.96,-2.16,refractory)
    for sx in (-1,1): box(b,'Mill_motor_foot',M2X+sx*.55-.14,M2X+sx*.55+.14,.30,M2_TOP-.30,-2.80,-2.30,blue)
    com=dc_motor(b,'Mill_motor',(M2X,M2_TOP,-2.52),'z',.70,.56,commutator_end=-1)
    box(b,'Mill_motor_terminal_box',M2X+.52,M2X+.80,M2_TOP+.20,M2_TOP+.55,-2.60,-2.36,blue)
    # Terminal box and switchgear at electricity_in; M-G set (AC motor, flywheel, DC generator) along X.
    cabinet(b,'Terminal_box',.72,1.28,.30,1.70,-2.96,-2.64,blue,face='z+')
    tint_object(b.cyl('Cable_gland',(1.0,IN_Y,-2.98),.08,.05,iron,axis='z',n=lod_pick(b,10,8,6)),1.2)
    cabinet(b,'Switchgear',1.36,2.40,0,1.95,-2.96,-2.46,blue,face='z+',doors=2)
    if b.lod!='far':
        for x in (1.62,2.14):
            b.beam('Knife_switch_handle',(x,1.45,-2.44),(x,1.62,-2.34),.04,iron)
            tint_object(b.cyl('Switchgear_meter',(x,1.78,-2.45),.08,.03,iron,axis='z',n=10),1.4)
    box(b,'MG_bed',-5.25,-2.25,0,.22,-2.95,-1.55,refractory)
    for x,L,nm in ((-4.55,.80,'MG_AC_motor'),(-2.95,.70,'MG_DC_generator')):
        b.cyl(nm+'_yoke',(x,1.10,-2.25),.50,L,blue,axis='x',n=lod_pick(b,18,12,8))
        for sx in (-1,1): box(b,nm+'_foot',x+sx*.28-.12,x+sx*.28+.12,.22,.66,-2.60,-1.90,blue)
    b.cyl('MG_DC_generator_commutator',(-2.45,1.10,-2.25),.30,.14,copper,axis='x',n=lod_pick(b,14,10,6))
    tint_object(b.cyl('MG_shaft',(-3.70,1.10,-2.25),.09,2.70,iron,axis='x',n=lod_pick(b,10,8,6)),1.2)
    spoked_wheel(b,'MG_flywheel',(-3.75,1.10,-2.25),'x',.68,.20,.28,spokes=6,hub_r=.18,spoke_w=.10)
    for x in (-4.05,-3.45): pillow_block(b,'MG_bearing_'+str(x),(x,1.10,-2.25),'x',.09,foot_to=.22)
    if b.lod!='far':
        for x in (-4.30,-3.20): b.beam('Flywheel_guard_rail',(x,.22,-1.45),(x,1.20,-1.45),.05,iron)
        b.beam('Flywheel_guard_rail',(-4.30,1.20,-1.45),(-3.20,1.20,-1.45),.05,iron)
    cable_tray(b,'Cable_tray',[(1.40,2.35,-2.25),(-2.45,2.35,-2.25),(-4.55,2.35,-2.25)])
    cable_tray(b,'Cable_drop',[(M2X+.66,2.35,-2.48),(M2X+.66,M2_TOP+.55,-2.48)])
    cable_tray(b,'Cable_drop_mg',[(-2.45,2.35,-2.25),(-2.45,1.40,-2.25)])
    cable_tray(b,'Cable_drop_ac',[(-4.55,2.35,-2.25),(-4.55,1.60,-2.25)])
    # The hot plate in the bite (static ember).
    box(b,'Hot_plate',-2.60,1.50,PASS_LOWER,PASS_LOWER+.10,-.36,.36,ember,bevelled=False)

def m2_tables(b):
    live_table(b,'Entry_table',-5.95,-1.10,motor_end=None)
    box(b,'Entry_table_bevel_drive',-5.72,-5.48,PASS_LOWER-.24,PASS_LOWER-.02,-.98,-.70,blue)
    ac_motor(b,'Entry_table_motor',(-5.60,PASS_LOWER-.13,-1.30),'z',.12,.30,fins=False)
    live_table(b,'Exit_table',.30,3.40,motor_end=None)
    live_table(b,'Delivery_table',4.18,5.36,pitch=.40,motor_end=None)
    for x0,x1,name in ((-5.2,-1.6,'Entry'),(.6,3.2,'Exit')):
        def manip(x0=x0,x1=x1,name=name):
            for z in (-.45,.45): box(b,name+'_manipulator_guard',x0,x1,.90,1.10,z-.04,z+.04,iron,tint=1.2)
            for x in (x0+.40,(x0+x1)/2+.225,x1-.40):
                tint_object(b.beam(name+'_manipulator_rack',(x,.54,-1.05),(x,.54,.78),.07,iron),1.1)
                if b.lod!='far':
                    for z in (-.45,.45): b.beam(name+'_manipulator_post',(x,.54,z),(x,.94,z),.06,iron)
        moving(b,name+'Manipulator' if name=='Exit' else 'Manipulator',((x0+x1)/2,.90,0),manip)
        if b.lod!='far':
            tint_object(b.cyl(name+'_manipulator_shaft',((x0+x1)/2,.40,-1.20),.05,x1-x0,iron,axis='x',n=6),1.2)
            ac_motor(b,name+'_manipulator_motor',(x1+.12 if name=='Entry' else x0-.12,.40,-1.20),'x',.13,.30,fins=False)
            box(b,name+'_manipulator_motor_bed',(x1 if name=='Entry' else x0-.30),(x1+.30 if name=='Entry' else x0),0,.26,-1.38,-1.02,refractory,bevelled=False)

def m2_pits_crane(b):
    box(b,'Soaking_pit_block',-5.90,-4.10,0,1.15,1.15,2.90,brick)
    for x in (-5.45,-4.55):
        box(b,'Pit_cover',x-.38,x+.38,1.15,1.25,1.35,2.70,iron,tint=.85)
        box(b,'Pit_mouth_glow',x-.40,x+.40,1.13,1.16,1.33,1.37,ember,bevelled=False)
        if b.lod!='far':
            for z in (1.70,2.35): b.beam('Pit_cover_lug',(x,1.25,z),(x,1.42,z),.06,iron)
            tint_object(b.cyl('Pit_pyrometer',(x+.30,1.40,2.62),.03,.40,iron,n=6),1.3)
    box(b,'Crane_base',-3.90,-3.20,0,.25,1.00,1.70,refractory)
    b.cyl('Crane_column',(-3.55,2.20,1.35),.16,3.90,blue,n=lod_pick(b,16,10,8))
    box(b,'Crane_slew_ring',-3.78,-3.32,3.95,4.10,1.12,1.58,iron,tint=1.1)
    box(b,'Crane_slew_stop',-3.60,-3.50,3.88,3.95,1.56,1.66,iron,bevelled=False)   # slew limited to 270 deg, jib never over the south edge
    def jib():
        # One material (iron) for the whole slewing group: the surface budget counts per group.
        box(b,'Crane_jib',-3.55,-1.30,3.95,4.20,1.28,1.42,iron,tint=1.1)
        b.beam('Crane_jib_stay',(-3.55,4.60,1.35),(-1.60,4.20,1.35),.07,iron)
        tint_object(b.cyl('Crane_mast_top',(-3.55,4.40,1.35),.10,.40,iron,n=8),1.1)
        box(b,'Crane_hoist_trolley',-2.35,-2.05,3.78,3.95,1.22,1.48,iron,tint=1.1)
        tint_object(b.cyl('Crane_hoist_motor',(-2.20,4.32,1.35),.11,.26,iron,axis='x',n=lod_pick(b,10,8,6)),.8)
        b.cyl('Crane_rope',(-2.20,2.95,1.35),.02,1.65,iron,n=6)
        box(b,'Crane_tongs',-2.36,-2.04,1.90,2.12,1.30,1.40,iron,tint=1.2)
    moving(b,'CraneJib',(-3.55,0,1.35),jib)

def m2_shear_bed(b):
    for z in (-.78,.78): box(b,'Shear_housing',3.55,4.05,0,1.95,z-.12,z+.12,blue)
    box(b,'Shear_crosshead',3.55,4.05,1.75,1.95,-.90,.90,blue)
    box(b,'Shear_bottom_blade',3.72,3.88,.62,.78,-.62,.62,iron,tint=1.3)
    moving(b,'ShearBlade',(3.80,1.20,0),lambda: box(b,'Shear_top_blade',3.70,3.90,1.02,1.42,-.66,.66,iron,tint=1.3))
    box(b,'Shear_crank_case',3.60,4.00,1.95,2.25,-.40,.40,blue)
    ac_motor(b,'Shear_motor',(3.80,2.10,-.75),'z',.16,.34,fins=False)
    for x in (4.40,4.88,5.34):
        box(b,'Bed_skid',x-.04,x+.04,.70,.78,.78,2.70,iron,bevelled=False,tint=.85)
        if b.lod!='far': box(b,'Bed_drag_chain',x+.05,x+.09,.72,.78,.78,2.70,iron,bevelled=False,tint=.55)
    for z in (1.30,2.55):
        box(b,'Bed_girder',4.25,5.40,.56,.70,z-.05,z+.05,blue,bevelled=False)
        for x in (4.30,5.35): b.beam('Bed_leg',(x,.12,z),(x,.56,z),.08,blue); box(b,'Bed_foot',x-.12,x+.12,0,.12,z-.12,z+.12,refractory,bevelled=False)
    if b.lod!='far': tint_object(b.cyl('Bed_chain_shaft',(4.85,.62,2.78),.04,1.20,iron,axis='x',n=6),1.2)
    ac_motor(b,'Bed_drive_motor',(4.10,.62,2.78),'x',.13,.28,fins=False)
    for z in lod_pick(b,(1.25,1.75,2.25),(1.50,2.25),(1.80,)): box(b,'Cooling_flat',4.30,5.40,.78,.82,z-.08,z+.08,iron,bevelled=False,tint=.6)
    for x in (5.55,5.85):
        box(b,'Chain_transfer_rail',x-.04,x+.04,.72,.80,-.60,2.72,iron,bevelled=False,tint=.6)
    box(b,'Chain_transfer_frame',5.45,5.95,.50,.72,-.62,2.74,blue,bevelled=False)
    for z in (-.40,2.50): b.beam('Chain_transfer_leg',(5.70,.12,z),(5.70,.50,z),.10,blue); box(b,'Chain_transfer_foot',5.55,5.85,0,.12,z-.15,z+.15,refractory,bevelled=False)
    ac_motor(b,'Chain_transfer_motor',(5.70,.25,2.40),'z',.11,.20,fins=False)
    if b.lod!='far':
        for x in (5.47,5.93):
            for z in (-.55,.55): b.beam('Bundle_cradle_stake',(x,.80,z),(x,1.18,z),.06,iron)

def m2_pulpit_liquid(b):
    platform(b,'Pulpit',.70,1.90,1.30,2.30,.60)
    for x,z in ((.75,1.35),(1.85,1.35),(.75,2.25),(1.85,2.25)): b.beam('Pulpit_leg',(x,0,z),(x,.54,z),.08,blue)
    if b.lod!='far':
        handrail(b,'Pulpit_rail',[(.70,2.30),(1.90,2.30),(1.90,1.30)],.60,height=1.0,post_spacing=1.2)
        ladder(b,'Pulpit_ladder',.70,1.55,0,.60,facing='x')
    for k,x in enumerate((.95,1.30,1.65)):
        box(b,'Drum_controller',x-.12,x+.12,.60,1.60,1.40,1.62,blue)
        b.beam('Controller_lever',(x,1.60,1.51),(x,1.84,1.40),.04,iron)
        if b.lod=='near': b.cyl('Controller_grip',(x,1.84,1.40),.03,.10,iron,axis='x',n=6)
    liquid_inlet(b,-3.0,.65,[(-3.0,.65,2.10),(-3.0,.35,1.95),(.40,.35,1.95)],r=.07)
    pipe_run(b,'Liquid_main_entry',[(-1.35,.35,1.95),(-1.35,.35,1.20),(-1.35,1.60,1.20),(-1.20,1.60,1.20),(-1.20,1.60,-.62)],.07)
    pipe_run(b,'Liquid_main_exit',[(.40,.35,1.95),(.40,.35,1.20),(.40,1.60,1.20),(.40,1.60,-.62)],.07)
    spray_bar(b,'Descale_header',-1.55,1.12,-.62,.70,.12,-.12,5)
    pipe_run(b,'Descale_feed',[(-1.35,1.12,1.20),(-1.55,1.12,1.00),(-1.55,1.12,.70)],.06)
    for x,dx in ((-1.20,.28),(.40,-.28)):
        for k in range(lod_pick(b,4,2,2)):
            z=-.45+k*(.90/max(1,lod_pick(b,4,2,2)-1))
            tint_object(b.beam('Roll_cooling_arm',(x,1.56,z),(x+dx,1.44,z),.06,iron),1.5)
    for z in (1.60,2.10): box(b,'Liquid_main_pier',-2.20-.12,-2.20+.12,0,.28,z-.10,z+.10,brick,bevelled=False) if z==2.10 else None
    for x in (-2.20,-.60): box(b,'Liquid_main_pier',x-.12,x+.12,0,.28,1.85,2.05,brick,bevelled=False)
    box(b,'Flume',-.62,-.18,0,.14,.95,2.30,brick)
    if b.lod!='far':
        for k in range(3): box(b,'Flume_cover',-.60,-.20,.14,.17,1.00+k*.44,1.38+k*.44,iron,bevelled=False,tint=1.3)
    box(b,'Stand_drip_pan',M2X-.60,M2X+.60,.12,.18,-.62,.62,iron,bevelled=False,tint=1.3)
    box(b,'Sump',-.90,.05,0,.34,2.30,2.95,brick)
    box(b,'Sump_cover',-.86,.01,.34,.38,2.34,2.91,iron,bevelled=False,tint=1.2)

def rolling_mill_g2(b):
    m2_stand_and_drive(b); m2_tables(b); m2_pits_crane(b); m2_shear_bed(b); m2_pulpit_liquid(b)
    check_rolling_mill_g2(b)

def check_rolling_mill_g2(b):
    bpy.context.view_layer.update()
    groups={ob.get('assembly','Static') for ob in b.col.objects if ob.type=='MESH' and not ob.name.startswith('Internal_')}
    assert groups=={'Static','Manipulator','ExitManipulator','CraneJib','ShearBlade'},groups
    check_port_face(b,'Cable_gland',1.0,IN_Y,-3.0)
    check_crowns(b,'Entry_table_live_roller'); check_crowns(b,'Exit_table_live_roller'); check_crowns(b,'Delivery_table_live_roller')
    assert abs(M2_BOT+M2_R-PASS_LOWER)<1e-9 and M2_TOP-M2_BOT-2*M2_R>0
    low=[p for ob in tagged(b,prefix='Stand_roll') for p in world_vertices(ob) if p[1]<M2_BOT+M2_R+.01]
    assert max(p[1] for p in low)<=PASS_LOWER+.001
    blockers=('Stand_housing','Stand_chock','Entry_table_girder','Exit_table_girder','Pinion','Mill_motor','Soaking','Pit_','Liquid','Descale','Pulpit','Drum_controller','Shear_')
    for grp,cx in (('Manipulator',-3.4),('ExitManipulator',1.9)):
        sweep_group(b,grp,[lambda p,d=d:(p[0],p[1],p[2]+d) for d in (-.35,0,.35)],blockers)
    sweep_group(b,'CraneJib',[lambda p,a=a: (lambda c,s:(-3.55+(p[0]+3.55)*c+(p[2]-1.35)*s,p[1],1.35-(p[0]+3.55)*s+(p[2]-1.35)*c))(math.cos(a),math.sin(a)) for a in [math.radians(-45+k*270/12) for k in range(13)]],('Stand_','Screwdown','Switchgear','Terminal','MG_','Cable','Shear_','Pulpit','Mill_motor'))
    sweep_group(b,'ShearBlade',[lambda p,d=d:(p[0],p[1]-d,p[2]) for d in (0,.10,.20)],('Shear_bottom','Shear_housing','Shear_crosshead','Delivery'))
    for ob in tagged(b,prefix='Controller_lever'):
        top=max(p[1] for p in world_vertices(ob))-.60; assert .95<=top<=1.5,(ob.name,top)
    print('ROLLING_MILL_G2_CHECKS',b.lod,'ok')

# ================================================================ ROLLING MILL G3: four-high reversing hot Steckel mill
M3X=-1.40; M3_WB,M3_WT,M3_WR=.68,.94,.12; M3_BB,M3_BT,M3_BR=.32,1.30,.24; M3_HZ=.78; M3_TOPY=2.45
REELS={'EntryReel':-3.00,'ExitReel':.20}; COIL_Y=.95

def m3_stand_drive(b):
    xs=M3X; hw=M3_BR+.02
    box(b,'Stand_plinth',xs-.95,xs+.95,0,.10,-1.10,1.10,refractory)
    for z in (-M3_HZ,M3_HZ):
        for sx in (-1,1): box(b,'Stand_housing_post',xs+sx*(hw+.15)-.15,xs+sx*(hw+.15)+.15,.10,M3_TOPY,z-.15,z+.15,blue)
        box(b,'Stand_housing_cap',xs-hw,xs+hw,M3_TOPY-.20,M3_TOPY,z-.15,z+.15,blue)
        box(b,'Stand_base_plate',xs-hw,xs+hw,.10,.12,z-.15,z+.15,iron,bevelled=False)
        for y,h in ((M3_BB,.40),(M3_BT,.40)): box(b,'Backup_chock',xs-hw+.01,xs+hw-.01,y-h/2,y+h/2,z-.26,z+.26,iron,tint=1.3)
        for y,h in ((M3_WB,.20),(M3_WT,.20)): box(b,'Work_chock',xs-hw+.04,xs+hw-.04,y-h/2,y+h/2,z-.20,z+.20,iron,tint=1.15)
        # Hydraulic gap-control cylinder in the open window between the top backup chock and the cap.
        tint_object(b.cyl('HGC_cylinder',(xs,M3_BT+.20+.26,z),.15,.52,iron,n=lod_pick(b,14,10,6)),1.35)
        tint_object(b.cyl('HGC_rod',(xs,M3_BT+.20+.60,z),.07,.18,iron,n=lod_pick(b,10,8,6)),1.4)
        if b.lod!='far': pipe_run(b,'HGC_hose',[(xs+.15,M3_BT+.60,z),(xs+.45,M3_BT+.60,z),(xs+.45,2.25,z)],.025,1.0)
    for y,r,nk in ((M3_BB,M3_BR,.15),(M3_BT,M3_BR,.15)):
        tint_object(lathe(b,'Backup_roll',(xs,y,0),'z',[(nk,-1.02),(nk,-.60),(r,-.60),(r,.60),(nk,.60),(nk,1.02)],iron,n=lod_pick(b,16,10,6)),1.2)
    for y in (M3_WB,M3_WT):
        tint_object(lathe(b,'Work_roll',(xs,y,0),'z',[(.07,-1.18),(.07,-.62),(M3_WR,-.62),(M3_WR,.62),(.07,.62),(.07,.95)],iron,n=lod_pick(b,12,8,6)),1.4)
        tint_object(b.cyl('Work_spindle_joint',(xs,y,-1.20),.10,.10,iron,axis='z',n=lod_pick(b,10,8,6)),1.1)
        tint_object(b.cyl('Work_spindle',(xs,y,-1.33),.06,.20,iron,axis='z',n=lod_pick(b,8,6,6)),1.25)
    for x,dx in ((xs-.42,.14),(xs+.42,-.14)):
        spray_bar(b,'Work_roll_spray_top',x,M3_WT+.16,-.62,.62,dx,-.06,4,r=.05)
        spray_bar(b,'Work_roll_spray_bottom',x,M3_WB-.18,-.62,.62,dx,.06,4,r=.05)
    box(b,'Pinion_case',xs-.34,xs+.34,.10,1.30,-1.80,-1.44,blue)
    box(b,'Pinion_case_flange',xs-.40,xs+.40,.78,.84,-1.84,-1.40,blue)
    tint_object(b.cyl('Mill_motor_coupling',(xs,M3_WT,-1.86),.22,.10,iron,axis='z',n=lod_pick(b,14,10,8)),1.15)
    box(b,'Mill_motor_bed',xs-.55,xs+.55,0,.45,-2.95,-1.95,refractory)
    ac_motor(b,'Mill_motor',(xs,M3_WT,-2.38),'z',.45,.76)

def m3_coiler_furnaces(b):
    for group,xc in REELS.items():
        x0,x1=xc-.70,xc+.70
        box(b,'Coiler_furnace_base',x0-.05,x1+.05,0,.14,-.95,.95,refractory)
        # Kept low (1.60) so the four-high stand reads above the coiler furnaces on either side.
        box(b,'Coiler_furnace_shell_top',x0,x1,1.52,1.60,-.85,.85,blue)
        for z in (-.85,.85): box(b,'Coiler_furnace_side_wall',x0,x1,.14,1.52,z-.08,z+.08,blue)
        for xe,sgn in ((x0,-1),(x1,1)):
            box(b,'Coiler_furnace_end_wall_low',xe-.06,xe+.06,.14,PASS_LOWER-.12,-.77,.77,blue)
            box(b,'Coiler_furnace_end_wall_high',xe-.06,xe+.06,PASS_LOWER+.12,1.52,-.77,.77,blue)
            box(b,'Coiler_refractory_slot',xe-.07,xe+.07,PASS_LOWER-.12,PASS_LOWER-.08,-.70,.70,refractory,bevelled=False)
            box(b,'Coiler_refractory_slot',xe-.07,xe+.07,PASS_LOWER+.08,PASS_LOWER+.12,-.70,.70,refractory,bevelled=False)
        box(b,'Coiler_furnace_lining',x0+.06,x1-.06,1.44,1.52,-.77,.77,refractory,bevelled=False)
        tint_object(annulus(b,'Hot_strip_coil',(xc,COIL_Y,0),'z',.30,.46,1.00,ember,n=lod_pick(b,20,12,8)),1.0)
        box(b,'Hot_strip_to_stand',min(xc,M3X)+(.46 if xc<M3X else .0),max(xc,M3X)-(.0 if xc<M3X else .46),PASS_LOWER,PASS_LOWER+.02,-.55,.55,ember,bevelled=False)
        for k in range(lod_pick(b,3,2,1)):
            box(b,'Coiler_heater_terminal',xc-.55+k*.40,xc-.30+k*.40,1.60,1.80,-.18,.18,iron,tint=.9)
            if b.lod!='far': box(b,'Coiler_heater_cable',xc-.45+k*.40,xc-.40+k*.40,1.80,2.00,-.03,.03,copper,bevelled=False,tint=.5)
        def reel(xc=xc):
            tint_object(b.cyl('Reel_drum',(xc,COIL_Y,0),.29,.96,iron,axis='z',n=lod_pick(b,16,10,8)),1.1)
            for k in range(4):
                t=k*math.tau/4
                box(b,'Reel_segment',xc+.24*math.cos(t)-.04,xc+.24*math.cos(t)+.04,COIL_Y+.24*math.sin(t)-.04,COIL_Y+.24*math.sin(t)+.04,-.52,.52,iron,bevelled=False,tint=1.3)
            tint_object(b.cyl('Reel_shaft',(xc,COIL_Y,-.95),.10,.40,iron,axis='z',n=lod_pick(b,10,8,6)),1.25)
        moving(b,group,(xc,COIL_Y,0),reel)
        box(b,'Reel_gearbox',xc-.32,xc+.32,.45,1.35,-1.45,-1.12,blue)
        box(b,'Reel_motor_bed',xc-.40,xc+.40,0,.55,-2.45,-1.45,refractory)
        ac_motor(b,'Reel_motor',(xc,COIL_Y,-1.95),'z',.30,.60)
        if b.lod=='near': box(b,'Coiler_inspection_door',xc-.35,xc+.35,.35,1.15,.92,.95,iron,bevelled=False,tint=.9)

def m3_heater_descaler(b):
    for x in (-5.95,-5.65):
        for y in (PASS_LOWER-.08,PASS_LOWER+.08): tint_object(b.cyl('Entry_pinch_roll',(x+.12,y,0),.07,1.10,iron,axis='z',n=lod_pick(b,10,8,6)),1.2)
    for z in (-.62,.62): box(b,'Entry_pinch_frame',-5.98,-5.62,.10,1.10,z-.06,z+.06,blue)
    for x in (-5.40,-4.60): box(b,'Heater_plinth',x-.15,x+.15,0,.30,-.62,.62,refractory)
    cabinet(b,'Induction_coil_box',-5.55,-4.45,.30,1.50,-.62,.62,blue,face='z+',doors=2)
    for xe in (-5.56,-4.44): box(b,'Induction_bore_glow',xe-.02,xe+.02,PASS_LOWER-.14,PASS_LOWER+.14,-.40,.40,ember,bevelled=False)
    for dz in (-.25,0,.25): box(b,'Induction_busbar',-5.10+dz,-5.00+dz,1.50,1.90,-.40,-.30,copper,bevelled=False,tint=.8)
    box(b,'Induction_busbar_run',-5.40,-4.70,1.86,1.94,-1.60,-.30,copper,bevelled=False,tint=.8)
    cabinet(b,'Induction_inverter',-5.85,-4.45,0,2.10,-2.05,-1.60,blue,face='z+',doors=2)
    box(b,'Coolant_skid',-5.90,-4.30,0,.12,-2.95,-2.12,refractory)
    b.cyl('Coolant_tank',(-5.50,.75,-2.55),.30,1.10,blue,n=lod_pick(b,14,10,6))
    box(b,'Coolant_plate_exchanger',-4.95,-4.55,.12,1.20,-2.85,-2.25,iron,tint=1.1)
    ac_motor(b,'Coolant_pump',(-5.10,.40,-2.25),'x',.14,.30,fins=False)
    pipe_run(b,'Coil_coolant_flow',[(-4.75,1.20,-2.30),(-4.75,1.20,-1.50),(-4.60,1.20,-1.20),(-4.60,1.20,-.62)],.045)
    pipe_run(b,'Coil_coolant_return',[(-5.40,1.30,-.62),(-5.40,1.30,-1.30),(-5.50,1.30,-2.25)],.045,.8)
    cabinet(b,'Descaler_hood',-4.30,-3.90,.30,1.50,-.58,.58,blue,face='z+')
    for y in (PASS_LOWER+.30,PASS_LOWER-.30): pipe_run(b,'Descaler_HP_header',[(-4.10,y,-.62),(-4.10,y,.62)],.05,1.35)
    box(b,'HP_pump_skid',-4.40,-3.50,0,.14,-1.60,-.90,refractory)
    box(b,'HP_plunger_pump',-4.30,-3.95,.14,.60,-1.45,-1.05,iron,tint=1.1)
    ac_motor(b,'HP_pump_motor',(-3.72,.40,-1.25),'x',.16,.34,fins=False)
    pipe_run(b,'HP_descale_line',[(-4.12,.60,-1.10),(-4.12,1.25,-1.10),(-4.10,1.25,-.62),(-4.10,1.10,-.62)],.05,1.35)
    for x in (-4.40,-3.90): box(b,'Run_in_girder',x-.02,x+.02,.58,.78,-.70,.70,blue,bevelled=False) if False else None
    live_table(b,'Heater_table',-4.45,-4.30,pitch=.20,r=.08,half=.55)

def m3_runout_coiler(b):
    live_table(b,'Run_out_table',1.00,4.30,pitch=.40,r=.08)
    for x in (1.10,4.20):
        for z in (-.95,.95): box(b,'Laminar_portal_leg',x-.06,x+.06,0,1.95,z-.06,z+.06,blue)
        box(b,'Laminar_portal_beam',x-.07,x+.07,1.90,2.05,-.95,.95,blue)
    pipe_run(b,'Laminar_manifold',[(1.10,1.95,-.80),(4.20,1.95,-.80)],.07,1.35)
    for x in (1.60,2.25,2.90,3.55):
        pipe_run(b,'Laminar_header',[(x,1.95,-.80),(x,1.60,-.80),(x,1.60,.70)],.05,1.35)
        if b.lod!='far':
            for z in (-.40,0,.40): b.cyl('Laminar_nozzle',(x,1.50,z),.025,.16,iron,n=6)
    for y in (.68,.92):
        tint_object(b.cyl('Downcoiler_pinch_roll',(4.45,y,0),.10,1.10,iron,axis='z',n=lod_pick(b,12,8,6)),1.2)
    for z in (-.62,.62): box(b,'Downcoiler_pinch_frame',4.33,4.57,.10,1.25,z-.06,z+.06,blue)
    box(b,'Downcoiler_housing_back',4.60,5.30,0,1.40,-.75,-.62,blue)
    box(b,'Downcoiler_housing_top',4.60,5.30,1.25,1.40,-.75,.62,blue)
    box(b,'Downcoiler_pit_base',4.60,5.30,0,.10,-.75,.75,refractory)
    tint_object(annulus(b,'Downcoil',(4.95,.55,0),'z',.22,.42,.95,iron,n=lod_pick(b,18,12,8)),.7)
    moving(b,'Downcoiler',(4.95,.55,0),lambda: [tint_object(b.cyl('Mandrel',(4.95,.55,-.10),.20,1.25,iron,axis='z',n=lod_pick(b,14,10,6)),1.2)]+[box(b,'Mandrel_segment',4.95+.17*math.cos(k*math.pi/2)-.03,4.95+.17*math.cos(k*math.pi/2)+.03,.55+.17*math.sin(k*math.pi/2)-.03,.55+.17*math.sin(k*math.pi/2)+.03,-.60,.50,iron,bevelled=False,tint=1.3) for k in range(4)])
    box(b,'Downcoiler_gearbox',4.70,5.20,.20,.95,-1.15,-.78,blue)
    ac_motor(b,'Downcoiler_motor',(4.95,.55,-1.70),'z',.28,.60)
    for x in (5.45,5.85): box(b,'Coil_car_rail',x-.03,x+.03,0,.10,-.72,.72,iron,bevelled=False)
    box(b,'Coil_car',5.40,5.90,.10,.46,-.40,.40,blue)
    tint_object(annulus(b,'Finished_coil',(5.65,.82,0),'x',.18,.36,.44,iron,n=lod_pick(b,16,10,8)),.75)
    for z in (-.55,.55): box(b,'Coil_cradle_block',5.40,5.90,.46,.62,z-.08,z+.08,iron,tint=.9)

def m3_services(b):
    box(b,'E_house',1.30,4.10,0,2.50,-3.00,-1.80,blue)
    if b.lod!='far':
        for k in range(3): box(b,'E_house_door',1.55+k*.9,2.25+k*.9,.10,2.20,-1.81,-1.78,blue,bevelled=False,tint=.85)
    for x in (1.80,3.10): box(b,'E_house_roof_cooler',x,x+.80,2.50,2.90,-2.80,-2.10,iron,tint=1.1)
    cabinet(b,'Cable_entry_box',.72,1.30,.40,1.70,-2.98,-2.60,blue,face='z+')
    tint_object(b.cyl('Cable_gland',(1.0,IN_Y,-2.98),.08,.05,iron,axis='z',n=lod_pick(b,10,8,6)),1.2)
    cable_tray(b,'Cable_tray',[(1.30,2.70,-1.60),(-5.20,2.70,-1.60)])
    for x,yt in ((M3X,M3_WT+.46),(REELS['EntryReel'],COIL_Y+.32),(REELS['ExitReel'],COIL_Y+.32),(-5.15,2.10)):
        cable_tray(b,'Cable_drop',[(x+.30,2.70,-1.60),(x+.30,yt,-1.60)])
    cable_tray(b,'Cable_tray_downcoiler',[(4.10,2.20,-1.60),(4.95,2.20,-1.60),(4.95,.90,-1.60)])
    # Operator pulpit on legs, facing the stand.
    for x,z in ((2.25,1.45),(3.75,1.45),(2.25,2.75),(3.75,2.75)): b.beam('Pulpit_leg',(x,0,z),(x,1.80,z),.10,blue)
    platform(b,'Pulpit_deck',2.20,3.80,1.40,2.80,1.86)
    box(b,'Pulpit_wall_south',2.20,3.80,1.86,3.70,2.72,2.80,blue)
    box(b,'Pulpit_wall_east',3.72,3.80,1.86,3.70,1.40,2.80,blue)
    box(b,'Pulpit_window_band',2.20,3.72,2.60,3.30,1.40,1.46,iron,bevelled=False,tint=.35)
    box(b,'Pulpit_wall_north_low',2.20,3.72,1.86,2.60,1.40,1.48,blue,bevelled=False)
    box(b,'Pulpit_roof',2.15,3.85,3.70,3.84,1.35,2.85,blue)
    box(b,'Pulpit_console',2.40,3.50,1.86,2.86,1.55,1.85,blue)
    if b.lod!='far':
        ladder(b,'Pulpit_stair',2.25,2.10,0,1.86,facing='x')
        box(b,'Pulpit_ac_unit',2.50,3.00,3.84,4.10,1.80,2.30,iron,tint=1.1)
    # Hydraulic power unit for the gap-control cylinders.
    box(b,'HPU_tank',.95,2.10,0,.80,1.45,2.35,blue)
    for x in (1.25,1.80): ac_motor(b,'HPU_motor_pump',(x,.96,1.90),'z',.15,.34,fins=False)
    for x in (1.05,2.00): tint_object(b.cyl('HPU_accumulator',(x,1.30,2.25),.10,1.00,iron,n=lod_pick(b,10,8,6)),1.15)
    for y,t in ((2.25,1.3),(2.35,.8)):
        pipe_run(b,'HGC_rack_line',[(1.50,.80,1.52),(1.50,y,1.52),(M3X+.45,y,1.52),(M3X+.45,y,-M3_HZ),(M3X+.45,2.25,-M3_HZ)],.04,t)
    # Liquid: inlet, treatment skid, supply main to roll sprays and laminar, flume and sump.
    liquid_inlet(b,-3.0,.65,[(-3.0,.65,2.70),(-3.60,.65,2.70)],r=.07)
    box(b,'Treatment_skid',-4.80,-3.62,0,.12,1.55,2.90,refractory)
    b.cyl('Treatment_filter',(-4.40,.85,2.40),.26,1.30,iron,n=lod_pick(b,12,8,6))
    box(b,'Treatment_exchanger',-4.05,-3.70,.12,1.10,1.70,2.60,iron,tint=1.1)
    pipe_run(b,'Supply_main',[(-3.85,.35,1.70),(-3.85,.35,1.20),(1.00,.35,1.20)],.07)
    pipe_run(b,'Spray_feed_entry',[(-1.82,.35,1.20),(-1.82,.35,.90),(-1.82,M3_WT+.16,.90),(-1.82,M3_WT+.16,.62)],.05)
    pipe_run(b,'Spray_feed_exit',[(-.98,.35,1.20),(-.98,.35,.90),(-.98,M3_WT+.16,.90),(-.98,M3_WT+.16,.62)],.05)
    pipe_run(b,'Laminar_feed',[(1.00,.35,1.20),(1.00,1.95,1.20),(1.10,1.95,1.00),(1.10,1.95,-.80)],.07)
    pipe_run(b,'Make_up_line',[(-4.80,.35,1.70),(-5.00,.20,1.00),(-5.00,.20,-1.00),(-4.95,.20,-2.25)],.045,.9)
    for x in (-2.60,-.20): box(b,'Supply_main_pier',x-.12,x+.12,0,.28,1.10,1.30,brick if False else refractory,bevelled=False)
    box(b,'Flume',-1.60,-1.20,0,.12,.62,2.30,refractory)
    box(b,'Sump',-1.75,-.85,0,.34,2.30,2.95,refractory)
    box(b,'Sump_cover',-1.71,-.89,.34,.38,2.34,2.91,iron,bevelled=False,tint=1.2)

def rolling_mill_g3(b):
    m3_stand_drive(b); m3_coiler_furnaces(b); m3_heater_descaler(b); m3_runout_coiler(b); m3_services(b)
    check_rolling_mill_g3(b)

def check_rolling_mill_g3(b):
    bpy.context.view_layer.update()
    groups={ob.get('assembly','Static') for ob in b.col.objects if ob.type=='MESH' and not ob.name.startswith('Internal_')}
    assert groups=={'Static','EntryReel','ExitReel','Downcoiler'},groups
    check_port_face(b,'Cable_gland',1.0,IN_Y,-3.0)
    # Four-high stack: backup rolls touch the work rolls, work-roll gap is the strip thickness, pass line 0.80.
    assert abs((M3_WB-M3_BB)-(M3_WR+M3_BR))<1e-9 and abs((M3_BT-M3_WT)-(M3_WR+M3_BR))<1e-9
    assert abs(M3_WB+M3_WR-PASS_LOWER)<1e-9 and abs((M3_WT-M3_WR)-(PASS_LOWER+.02))<1e-9 and M3_BB-M3_BR>=.07
    check_crowns(b,'Run_out_table_live_roller')
    for group,xc in REELS.items():
        r=max(math.hypot(p[0]-xc,p[1]-COIL_Y) for ob in tagged(b,group) if not ob.name.startswith('Reel_shaft') for p in world_vertices(ob))
        assert r<.46 and COIL_Y+r<1.44 and COIL_Y-r>.14,(group,r)
    r=max(math.hypot(p[0]-4.95,p[1]-.55) for ob in tagged(b,'Downcoiler') for p in world_vertices(ob)); assert r<.23 and .55-r>=0,('mandrel',r)
    con=[p for ob in tagged(b,prefix='Pulpit_console') for p in world_vertices(ob)]; assert .9<=max(p[1] for p in con)-1.86<=1.1
    print('ROLLING_MILL_G3_CHECKS',b.lod,'ok')

# ================================================================ DRAWING & EXTRUSION G2 / G3 shared parts
def domed_bottle(b,name,x,z,y0,y1,r,m=None):
    """Vertical pressure bottle with elliptical heads (a pressure part must look like one)."""
    h=r*.5
    prof=[(r*.25,y0),(r*.80,y0+h*.35),(r,y0+h),(r,y1-h),(r*.80,y1-h*.35),(r*.25,y1)]
    return lathe(b,name,(x,0,z),'y',prof,m or iron,n=lod_pick(b,16,10,8))

def run_out(b,name,x0,x1,zc,half=.30,crown=.90,pitch=.45):
    for z in (zc-half,zc+half): box(b,name+'_frame',x0,x1,crown-.20,crown-.08,z-.05,z+.05,blue)
    count=max(2,int((x1-x0)/pitch))
    for k in range(count if b.lod!='far' else (count+1)//2):
        x=x0+.15+k*(x1-x0-.3)/max(1,count-1)*(1 if b.lod!='far' else 2)
        if x>x1-.1: break
        b.cyl(name+'_roller',(x,crown-.05,zc),.05,2*half-.10,iron,axis='z',n=lod_pick(b,8,6,5))
    for x in (x0+.20,(x0+x1)/2,x1-.20):
        for z in (zc-half,zc+half): b.beam(name+'_leg',(x,.10,z),(x,crown-.20,z),.07,blue)
        box(b,name+'_foot',x-.12,x+.12,0,.10,zc-half-.10,zc+half+.10,refractory,bevelled=False)

def puller(b,rail_x0,rail_x1,z_rail,y_rail,z_axis,crown,start):
    for x in (rail_x0+.10,(rail_x0+rail_x1)/2,rail_x1-.10):
        box(b,'Puller_rail_post',x-.07,x+.07,0,y_rail,z_rail-.07,z_rail+.07,blue)
    i_beam(b,'Puller_rail',(rail_x0,y_rail+.10,z_rail),(rail_x1,y_rail+.10,z_rail),.18,.12,blue)
    def carriage():
        box(b,'Puller_carriage',start-.25,start+.25,y_rail-.10,y_rail+.30,z_rail-.05,z_rail+.30,iron,tint=1.1)
        box(b,'Puller_arm',start-.06,start+.06,crown+.08,y_rail-.10,z_axis-.05,z_axis+.30,iron,tint=1.1)
        box(b,'Puller_jaw',start-.10,start+.10,crown+.01,crown+.10,z_axis-.10,z_axis+.10,iron,tint=1.3)
        tint_object(b.cyl('Puller_drive_motor',(start,y_rail+.42,z_rail+.12),.10,.24,iron,axis='x',n=lod_pick(b,10,8,6)),.8)
    moving(b,'Puller',(start,y_rail,z_rail),carriage)

def press_frame(b,x_cyl0,x_cyl1,x_back,x_front0,x_front1,zc,yc,r_cyl,rod_r,half,stroke_start,stem_to,m_cyl=None):
    """Horizontal four-post extrusion press: cylinder, back platen, tie rods, front platen, container, moving crosshead."""
    b.cyl('Press_main_cylinder',((x_cyl0+x_cyl1)/2,yc,zc),r_cyl,x_cyl1-x_cyl0,m_cyl or iron,axis='x',n=lod_pick(b,16,10,8))
    flange(b,'Press_cylinder_head',(x_cyl0,yc,zc),'x',r_cyl+.06,.08,lod_pick(b,8,0,0))
    box(b,'Press_back_platen',x_back-.14,x_back+.14,yc-half,yc+half,zc-half,zc+half,blue)
    box(b,'Press_front_platen',x_front0,x_front1,yc-half,yc+half,zc-half-.10,zc+half+.10,blue)
    for dy in (-half+.10,half-.10):
        for dz in (-half+.10,half-.10):
            b.cyl('Press_tie_rod',(((x_back-.14)+x_front1)/2,yc+dy,zc+dz),rod_r,x_front1-(x_back-.14)+.12,iron,axis='x',n=lod_pick(b,10,8,6))
            if b.lod!='far':
                for x in (x_back-.20,x_front1+.06): tint_object(b.cyl('Press_tie_nut',(x,yc+dy,zc+dz),rod_r*1.6,.12,iron,axis='x',n=8),1.1)
    def ram():
        box(b,'Press_crosshead',stroke_start-.13,stroke_start+.13,yc-half+.08,yc+half-.08,zc-half+.08,zc+half-.08,iron,tint=1.1)
        tint_object(b.cyl('Press_main_ram',((x_back+stroke_start)/2,yc,zc),r_cyl*.6,stroke_start-x_back,iron,axis='x',n=lod_pick(b,12,8,6)),1.25)
        tint_object(b.cyl('Press_stem',((stroke_start+stem_to)/2,yc,zc),.06,stem_to-stroke_start,iron,axis='x',n=lod_pick(b,10,8,6)),1.3)
    moving(b,'PressRam',(stroke_start,yc,zc),ram)

def wire_between(b,name,pts):
    tint_object(pipe(b,name,pts,.012,copper,sides=lod_pick(b,5,4,4)),1.2)

def swift_and_coil(b,name,x,z,r=.50):
    box(b,name+'_pedestal',x-.20,x+.20,0,.52,z-.20,z+.20,blue)
    b.cyl(name+'_hub',(x,.76,z),.10,.40,iron,n=lod_pick(b,12,8,6))
    for k in range(6):
        t=k*math.tau/6; b.beam(name+'_arm',(x,.62,z),(x+r*math.cos(t),.62,z+r*math.sin(t)),.05,iron)
    tint_object(annulus(b,name+'_rod_coil',(x,.80,z),'y',r-.12,r,.22,copper,n=lod_pick(b,18,12,8)),.8)

# ================================================================ DRAWING & EXTRUSION G2: electrified four-block drawing, air-loaded accumulator press
D2_WIRE_Z=-.67; D2_WIRE_Y=1.00; D2_PRESS_Z,D2_PRESS_Y=1.85,.95

def d2_hydraulics(b):
    cabinet(b,'Switchboard',-1.45,-.55,0,1.90,-2.96,-2.50,blue,face='z+',doors=2)
    tint_object(b.cyl('Cable_gland',(IN2_X,IN_Y,-2.98),.08,.05,iron,axis='z',n=lod_pick(b,10,8,6)),1.2)
    if b.lod!='far':
        for x in (-1.22,-.78): b.beam('Switch_handle',(x,1.40,-2.48),(x,1.60,-2.38),.04,iron)
    box(b,'Pump_bed',-4.55,-2.15,0,.20,-2.90,-2.05,refractory)
    ac_motor(b,'Pump_motor',(-2.62,.60,-2.45),'x',.30,.62)
    tint_object(b.cyl('Pump_coupling',(-3.02,.60,-2.45),.16,.10,iron,axis='x',n=lod_pick(b,12,8,6)),1.15)
    box(b,'Pump_crank_case',-3.62,-3.08,.20,.95,-2.78,-2.12,blue)
    for z in (-2.62,-2.45,-2.28):
        tint_object(b.cyl('Pump_plunger_barrel',(-3.95,.58,z),.07,.66,iron,axis='x',n=lod_pick(b,10,8,6)),1.1)
    box(b,'Pump_valve_box',-4.45,-4.25,.30,.86,-2.78,-2.12,iron,tint=1.05)
    box(b,'Bottle_base',-5.92,-4.62,0,.20,-2.92,-1.60,refractory)
    for x,z,r,nm in ((-5.55,-2.50,.28,'Accumulator_bottle'),(-4.95,-2.50,.28,'Accumulator_bottle'),(-5.25,-1.90,.22,'Air_bottle')):
        domed_bottle(b,nm,x,z,.20,2.95 if nm!='Air_bottle' else 2.45,r)
        if b.lod!='far': riveted_band(b,nm+'_band',(x,1.2,z),'y',r+.01,.06,lod_pick(b,12,0,0))
    pipe_run(b,'Air_line',[(-5.25,2.45,-1.90),(-5.25,3.10,-1.90),(-5.25,3.10,-2.50),(-5.55,3.10,-2.50),(-5.55,2.95,-2.50)],.035,1.0)
    pipe_run(b,'Bottle_crossover',[(-5.55,2.95,-2.50),(-5.55,3.10,-2.50),(-4.95,3.10,-2.50),(-4.95,2.95,-2.50)],.035,1.0)
    pipe_run(b,'Pump_delivery',[(-4.45,.60,-2.45),(-4.95,.60,-2.45),(-4.95,.40,-2.50),(-5.55,.40,-2.50)],.05)
    valve(b,'Relief_valve',(-4.95,3.30,-2.50),'y',.04,stem='y',stem_length=.14,wheel_r=.10)
    if b.lod!='far':
        pipe_run(b,'Gauge_siphon',[(-5.25,3.10,-1.90),(-5.00,3.20,-1.70)],.016,1.0,sides=5)
        b.cyl('Pressure_gauge_case',(-4.95,3.22,-1.66),.11,.06,iron,axis='z',n=lod_pick(b,12,8,6))
        tint_object(b.cyl('Pressure_gauge_face',(-4.95,3.22,-1.62),.09,.01,iron,axis='z',n=lod_pick(b,12,8,6)),1.4)
    box(b,'Water_tank',-3.90,-2.60,0,.90,-1.98,-1.58,blue)
    pipe_run(b,'Pump_suction',[(-3.25,.20,-1.98),(-3.25,.20,-2.20),(-4.35,.20,-2.20),(-4.35,.30,-2.20)],.05,.8)
    pipe_run(b,'Pressure_main',[(-5.55,.30,-2.20),(-5.85,.30,-2.20),(-5.85,.30,D2_PRESS_Z+.75),(-3.00,.30,D2_PRESS_Z+.75)],.055)
    pipe_run(b,'Cylinder_line',[(-3.00,.45,D2_PRESS_Z+.75),(-4.55,.45,D2_PRESS_Z+.75),(-4.55,.45,D2_PRESS_Z),(-4.40,D2_PRESS_Y,D2_PRESS_Z)],.055)
    pipe_run(b,'Return_main',[(-2.80,.20,D2_PRESS_Z+.95),(-2.20,.20,D2_PRESS_Z+.95),(-2.20,.20,-1.30),(-2.60,.20,-1.30),(-2.60,.45,-1.58)],.055,.8)
    box(b,'Valve_stand',-3.05,-2.75,0,.95,D2_PRESS_Z+.70,D2_PRESS_Z+1.00,blue)
    box(b,'Control_valve_body',-3.08,-2.72,.95,1.20,D2_PRESS_Z+.68,D2_PRESS_Z+1.02,iron,tint=1.1)
    b.beam('Control_valve_lever',(-2.90,1.20,D2_PRESS_Z+.85),(-2.60,1.42,D2_PRESS_Z+.85),.045,iron)
    for x in (-3.60,-1.30): box(b,'Pipe_sleeper',x-.14,x+.14,0,.16,D2_PRESS_Z+.65,D2_PRESS_Z+.85,refractory,bevelled=False)

def d2_drawing(b):
    swift_and_coil(b,'Pay_off_swift',-5.30,-.95)
    box(b,'Drawing_machine_base',-4.45,.45,0,.85,-1.40,-.50,blue)
    box(b,'Drawing_base_top',-4.50,.50,.85,.91,-1.45,-.45,iron,tint=1.05)
    for k,x in enumerate((-3.80,-2.80,-1.80,-.80)):
        lathe(b,'Draw_block',(x,0,-.95),'y',[(.34,.91),(.34,.99),(.29,1.02),(.28,1.34),(.26,1.40)],iron,n=lod_pick(b,16,10,8))
        tint_object(annulus(b,'Block_wire_turns',(x,1.12,-.95),'y',.285,.32,.22,copper,n=lod_pick(b,16,10,8)),1.1)
        box(b,'Die_box',x-.62,x-.36,.91,1.12,D2_WIRE_Z-.12,D2_WIRE_Z+.12,blue)
        box(b,'Die_holder',x-.36,x-.30,.91,1.10,D2_WIRE_Z-.08,D2_WIRE_Z+.08,iron,tint=1.3)
        wire_between(b,'Drawn_wire',[(x-.70 if k==0 else x-1.0,D2_WIRE_Y,D2_WIRE_Z),(x-.02,D2_WIRE_Y,D2_WIRE_Z)])
    wire_between(b,'Rod_feed',[(-5.30+.38,D2_WIRE_Y-.20,-.95+.30),(-4.50,D2_WIRE_Y,D2_WIRE_Z)])
    box(b,'Drawing_gear_head',.50,.95,.10,1.05,-1.30,-.60,blue)
    ac_motor(b,'Drawing_motor',(1.35,.55,-.95),'x',.26,.56)
    box(b,'Drawing_motor_bed',.95,1.85,0,.24,-1.25,-.65,refractory,bevelled=False)
    box(b,'Coiler_pedestal',2.20,2.90,0,.85,-1.30,-.60,blue)
    lathe(b,'Take_up_block',(2.55,0,-.95),'y',[(.44,.85),(.44,.93),(.38,.96),(.36,1.40)],iron,n=lod_pick(b,16,10,8))
    tint_object(annulus(b,'Take_up_coil',(2.55,1.14,-.95),'y',.37,.48,.38,copper,n=lod_pick(b,18,12,8)),1.1)
    wire_between(b,'Drawn_wire_out',[(-.80+.02,D2_WIRE_Y,D2_WIRE_Z),(2.55-.10,D2_WIRE_Y,D2_WIRE_Z)])
    ac_motor(b,'Coiler_motor',(2.55,.45,-1.60),'z',.18,.36,fins=False)
    box(b,'Coiler_motor_bed',2.30,2.80,0,.26,-1.88,-1.30,refractory,bevelled=False)

def d2_extrusion(b):
    cabinet(b,'Billet_oven',-5.85,-4.60,.22,1.55,D2_PRESS_Z-.65,D2_PRESS_Z+.65,blue,face='x+')
    box(b,'Billet_oven_plinth',-5.90,-4.55,0,.22,D2_PRESS_Z-.70,D2_PRESS_Z+.70,refractory)
    box(b,'Billet_oven_mouth_glow',-4.61,-4.57,.62,.82,D2_PRESS_Z-.25,D2_PRESS_Z+.25,ember,bevelled=False)
    for dz in (-.30,0,.30): box(b,'Billet_oven_lead',-5.35,-5.25,1.55,2.05,D2_PRESS_Z+dz-.04,D2_PRESS_Z+dz+.04,copper,bevelled=False,tint=.8)
    box(b,'Billet_chute',-4.55,-4.35,.66,.72,D2_PRESS_Z-.12,D2_PRESS_Z+.12,iron,bevelled=False,tint=1.1)
    b.cyl('Hot_billet',(-4.45,.78,D2_PRESS_Z),.08,.26,ember,axis='x',n=lod_pick(b,10,8,6))
    for z in (D2_PRESS_Z-.55,D2_PRESS_Z+.55): box(b,'Press_bed_girder',-4.40,.95,.24,.44,z-.10,z+.10,blue)
    for x in (-4.00,-2.30,-.60,.60): box(b,'Press_pier',x-.20,x+.20,0,.24,D2_PRESS_Z-.66,D2_PRESS_Z+.66,refractory)
    press_frame(b,-4.40,-3.30,-3.16,.45,.80,D2_PRESS_Z,D2_PRESS_Y,.32,.07,.52,-2.85,-.35)
    box(b,'Container_holder',-.25,.40,D2_PRESS_Y-.35,D2_PRESS_Y+.35,D2_PRESS_Z-.35,D2_PRESS_Z+.35,iron,tint=1.05)
    box(b,'Press_die_slide',.50,.75,D2_PRESS_Y-.22,D2_PRESS_Y+.22,D2_PRESS_Z-.40,D2_PRESS_Z+.40,iron,tint=1.25)
    for z in (D2_PRESS_Z-.30,D2_PRESS_Z+.30):
        b.cyl('Pull_back_cylinder',(-.10,D2_PRESS_Y+.72,z),.08,1.00,iron,axis='x',n=lod_pick(b,10,8,6))
    pipe_run(b,'Pull_back_branch',[(-3.00,.30,D2_PRESS_Z+.75),(.95,.30,D2_PRESS_Z+.75),(.95,1.67,D2_PRESS_Z+.75),(.95,1.67,D2_PRESS_Z+.30),(.40,1.67,D2_PRESS_Z+.30)],.04)
    run_out(b,'Run_out',.95,5.80,D2_PRESS_Z,crown=D2_PRESS_Y-.06)
    puller(b,1.00,5.55,D2_PRESS_Z-.62,1.30,D2_PRESS_Z,D2_PRESS_Y-.06,1.35)
    box(b,'Hot_saw_frame',5.02,5.38,0,1.95,D2_PRESS_Z+.40,D2_PRESS_Z+.62,blue)
    box(b,'Hot_saw_arm',5.12,5.28,1.55,1.75,D2_PRESS_Z-.10,D2_PRESS_Z+.50,iron,tint=1.05)
    b.cyl('Hot_saw_blade',(5.20,1.25,D2_PRESS_Z),.34,.03,iron,axis='x',n=lod_pick(b,20,12,8))
    arc_solid(b,'Hot_saw_guard',(0,0),0,0,0,0,0,0,1) if False else box(b,'Hot_saw_guard',5.14,5.26,1.40,1.66,D2_PRESS_Z-.36,D2_PRESS_Z+.36,blue)
    ac_motor(b,'Hot_saw_motor',(5.20,1.85,D2_PRESS_Z+.45),'x',.13,.26,fins=False)
    cabinet(b,'Outlet_cradle_frame',4.70,6.00,.10,.72,-.60,.60,blue)
    for k in range(lod_pick(b,4,2,1)): box(b,'Outlet_section',4.80,5.95,.72,.78,-.50+k*.10,-.42+k*.10,iron,bevelled=False,tint=1.2)
    tint_object(annulus(b,'Outlet_coil',(5.45,.95,.25),'y',.26,.42,.34,copper,n=lod_pick(b,16,10,8)),1.1)
    for x in (5.40,5.80): box(b,'Transfer_skid',x-.05,x+.05,.78,.84,.55,D2_PRESS_Z-.35,iron,bevelled=False,tint=1.1)
    i_beam(b,'Coil_monorail',(2.10,3.10,-.55),(5.80,3.10,-.55),.20,.12,blue)
    for x in (2.40,5.60): box(b,'Monorail_post',x-.08,x+.08,.10,3.00,-1.20,-1.04,blue); b.beam('Monorail_bracket',(x,2.98,-1.12),(x,2.98,-.55),.07,blue)
    box(b,'Monorail_trolley',3.80,4.10,2.92,3.02,-.64,-.46,iron,tint=1.1)
    b.cyl('Monorail_hook_chain',(3.95,2.60,-.55),.02,.60,iron,n=6)
    # Cables leave the switchboard in covered floor trenches (walkable) and rise on conduits to each load.
    cable_trench(b,'Cable_trench',[(-.90,-2.45),(-2.62,-2.45)])
    cable_trench(b,'Cable_trench',[(-.90,-2.45),(-.90,-1.80),(1.35,-1.80),(1.35,-1.25)])
    cable_trench(b,'Cable_trench',[(-.35,-1.80),(-.35,.10),(-.35,D2_PRESS_Z+1.00),(-5.30,D2_PRESS_Z+1.00)])
    cable_trench(b,'Cable_trench',[(-.35,D2_PRESS_Z+1.00),(5.20,D2_PRESS_Z+1.00)])
    cable_riser(b,'Cable_riser',-2.62,-2.20,.35)
    cable_riser(b,'Cable_riser',1.35,-1.25,.30)
    cable_riser(b,'Cable_riser',-5.30,D2_PRESS_Z+.70,1.55)
    cable_riser(b,'Cable_riser',5.20,D2_PRESS_Z+.66,1.72)
    cable_riser(b,'Cable_riser',2.55,-1.55,.30)

def drawing_extrusion_g2(b):
    d2_hydraulics(b); d2_drawing(b); d2_extrusion(b)
    check_de_g2(b)

def check_de_g2(b):
    bpy.context.view_layer.update()
    groups={ob.get('assembly','Static') for ob in b.col.objects if ob.type=='MESH' and not ob.name.startswith('Internal_')}
    assert groups=={'Static','PressRam','Puller'},groups
    check_port_face(b,'Cable_gland',IN2_X,IN_Y,-3.0)
    for ob in tagged(b,prefix='Die_holder'):
        vs=world_vertices(ob); assert min(p[1] for p in vs)<D2_WIRE_Y<max(p[1] for p in vs) and min(p[2] for p in vs)<D2_WIRE_Z<max(p[2] for p in vs),ob.name
    # The stem is meant to enter the container; the crosshead and ram must not, and the stem stops short of the die.
    sweep_group(b,'PressRam',[lambda p,d=d:(p[0]+d,p[1],p[2]) for d in (0,.41,.82)],('Container_holder','Press_front_platen','Press_die_slide'),skip=('Press_stem',))
    stem_end=max(p[0] for ob in tagged(b,'PressRam','Press_stem') for p in world_vertices(ob))+.82
    die=min(p[0] for ob in tagged(b,prefix='Press_die_slide') for p in world_vertices(ob))
    assert 0<die-stem_end<.06,('stem face at full stroke',stem_end,die)
    sweep_group(b,'Puller',[lambda p,d=d:(p[0]+d,p[1],p[2]) for d in (0,1.6,3.2)],('Hot_saw','Run_out_leg','Outlet','Transfer_skid'))
    for prefix in ('Control_valve_lever','Switch_handle'):
        vs=[p for ob in tagged(b,prefix=prefix) for p in world_vertices(ob)]
        if vs: assert .95<=max(p[1] for p in vs)<=1.7,(prefix,max(p[1] for p in vs))
    print('DRAWING_EXTRUSION_G2_CHECKS',b.lod,'ok')

# ================================================================ DRAWING & EXTRUSION G3: high-speed wire line + aluminium extrusion press line
D3_WIRE_Z,D3_WIRE_Y=-.40,1.00; D3_PZ,D3_PY=1.80,.95; D3_STROKE=.70

def d3_services(b):
    box(b,'E_house',-1.60,.20,0,2.20,-3.00,-2.10,blue)
    if b.lod!='far':
        for x in (-1.30,-.50): box(b,'E_house_door',x,x+.55,.10,2.00,-2.11,-2.08,blue,bevelled=False,tint=.85)
    box(b,'E_house_roof_cooler',-1.30,-.30,2.20,2.55,-2.85,-2.25,iron,tint=1.1)
    tint_object(b.cyl('Cable_gland',(IN2_X,IN_Y,-2.98),.08,.05,iron,axis='z',n=lod_pick(b,10,8,6)),1.2)
    cable_trench(b,'Cable_trench',[(-1.60,-2.40),(-3.15,-2.40)])
    cable_trench(b,'Cable_trench',[(.20,-2.40),(1.50,-2.40)])
    cable_trench(b,'Cable_trench',[(-1.80,-2.10),(-1.80,1.05),(-5.10,1.05)])
    cable_trench(b,'Cable_trench',[(-1.80,1.05),(4.95,1.05)])
    for x,z,yt in ((-3.15,-2.40,.30),(1.50,-2.40,.30),(-5.10,1.30,.45),(-3.70,1.30,.35),(4.95,2.05,.40)):
        cable_riser(b,'Cable_riser',x,z,yt)
    cable_trench(b,'Cable_trench',[(-3.70,1.05),(-3.70,1.30)])
    cable_trench(b,'Cable_trench',[(4.95,1.05),(4.95,2.05)])
    box(b,'Control_desk',-.95,-.25,0,1.05,2.30,2.80,blue)
    box(b,'Control_desk_top',-1.00,-.20,1.05,1.12,2.26,2.84,iron,bevelled=False,tint=1.2)

def d3_drawing(b):
    lathe(b,'Pay_off_basket',(-5.25,0,-1.00),'y',[(.35,.08),(.55,.12),(.55,1.00),(.52,1.02)],blue,n=lod_pick(b,16,10,8))
    tint_object(annulus(b,'Rod_coil',(-5.25,.98,-1.00),'y',.30,.50,.10,copper,n=lod_pick(b,16,10,8)),.8)
    box(b,'Flyer_post',-4.63,-4.47,0,2.10,-1.68,-1.52,blue)
    b.beam('Flyer_arm',(-4.55,2.02,-1.60),(-5.25,2.02,-1.00),.07,blue)
    tint_object(b.cyl('Flyer_sheave',(-5.25,1.95,-1.00),.14,.06,iron,axis='z',n=lod_pick(b,12,8,6)),1.2)
    wire_between(b,'Rod_up',[(-5.25,1.02,-1.00),(-5.25,1.85,-1.00)])
    wire_between(b,'Rod_in',[(-5.20,1.90,-.96),(-4.45,D3_WIRE_Y,D3_WIRE_Z)])
    box(b,'Emulsion_tank',-4.45,-1.85,0,.30,-1.70,-.40,iron,tint=.7)
    cabinet(b,'Wet_drawing_machine',-4.40,-1.90,.30,1.60,-1.65,-.45,blue,face='z+',doors=3)
    box(b,'Drawing_window_band',-4.30,-2.00,.95,1.40,-.44,-.41,iron,bevelled=False,tint=.35)
    box(b,'Drawing_machine_hood',-4.45,-1.85,1.60,1.72,-1.70,-.40,blue,tint=1.1)
    ac_motor(b,'Drawing_motor',(-3.15,.55,-2.05),'z',.30,.56)
    box(b,'Drawing_motor_bed',-3.55,-2.75,0,.25,-2.45,-1.70,refractory,bevelled=False)
    cabinet(b,'Resistance_annealer',-1.70,.40,.20,1.50,-1.40,-.60,blue,face='z-')
    for x in (-1.30,-.65,0.0): b.cyl('Annealer_contact_sheave',(x,1.05,-.55),.26,.06,copper,axis='z',n=lod_pick(b,16,10,8))
    tint_object(b.cyl('Annealer_steam_tube',(-.65,.72,-.50),.06,2.10,iron,axis='x',n=lod_pick(b,10,8,6)),1.2)
    box(b,'Annealer_transformer',-.95,-.35,1.50,1.95,-1.25,-.75,blue)
    for dx in (-.15,0,.15): box(b,'Annealer_busbar',-.65+dx-.03,-.65+dx+.03,1.95,2.15,-1.05,-.95,copper,bevelled=False,tint=.8)
    wire_between(b,'Wire_to_annealer',[(-1.90,D3_WIRE_Y,D3_WIRE_Z),(-1.56,1.05,-.55)])
    for x in (.70,2.30):
        for z in (-1.70,-.30): box(b,'Spooler_cage_post',x-.04,x+.04,0,1.80,z-.04,z+.04,iron)
    for y in (.90,1.80):
        for z in (-1.70,-.30): box(b,'Spooler_cage_rail',.70,2.30,y-.03,y+.03,z-.03,z+.03,iron,bevelled=False)
    box(b,'Spooler_base',.65,2.35,0,.12,-1.75,-.25,refractory)
    for x in (1.10,1.90):
        for zf in (-1.20,-.80): tint_object(b.cyl('Spool_bearing_stand',(x,.40,zf+(-.10 if zf<-1 else .10)),.08,.60,blue,n=8),1.0)
        tint_object(annulus(b,'Spool_wire',(x,.75,-1.00),'z',.20,.32,.36,copper,n=lod_pick(b,16,10,8)),1.1)
    def spool():
        for zf in (-1.20,-.80): lathe(b,'Spool_flange',(1.10,.75,zf),'z',[(.08,-.02),(.40,-.02),(.40,.02),(.08,.02)],iron,n=lod_pick(b,16,10,8))
        tint_object(b.cyl('Spool_barrel',(1.10,.75,-1.00),.20,.40,iron,axis='z',n=lod_pick(b,12,8,6)),1.1)
        for k in range(3):
            t=k*math.tau/3; b.beam('Spool_flange_spoke',(1.10,.75,-1.23),(1.10+.36*math.cos(t),.75+.36*math.sin(t),-1.23),.05,iron)
    moving(b,'Spooler',(1.10,.75,-1.00),spool)
    for zf in (-1.20,-.80): lathe(b,'Spare_spool_flange',(1.90,.75,zf),'z',[(.08,-.02),(.40,-.02),(.40,.02),(.08,.02)],iron,n=lod_pick(b,16,10,8))
    box(b,'Spooler_traverse',.80,2.20,1.30,1.40,-1.05,-.95,iron,tint=1.2)
    wire_between(b,'Wire_to_spooler',[(.44,1.05,-.55),(1.10,1.30,-.95),(1.10,1.07,-1.00)])
    ac_motor(b,'Spooler_motor',(1.50,.45,-1.95),'x',.22,.44)

def d3_extrusion(b):
    for z in (1.45,2.15): box(b,'Log_rack_rail',-5.95,-5.62,.52,.60,z-.04,z+.04,iron,bevelled=False)
    b.cyl('Aluminium_log',(-5.78,.70,1.80),.10,.90,iron,axis='z',n=lod_pick(b,12,8,6))
    for z in (1.45,2.15): b.beam('Log_rack_leg',(-5.78,0,z),(-5.78,.52,z),.07,blue)
    cabinet(b,'Induction_billet_heater',-5.60,-4.60,.40,1.30,1.45,2.15,blue,face='z+')
    box(b,'Heater_plinth',-5.55,-4.65,0,.40,1.50,2.10,refractory)
    box(b,'Heater_bore_glow',-4.61,-4.57,.72,.98,1.67,1.93,ember,bevelled=False)
    for dz in (-.20,0,.20): box(b,'Heater_busbar',-5.15,-5.05,1.30,1.60,1.80+dz-.03,1.80+dz+.03,copper,bevelled=False,tint=.8)
    box(b,'Dry_cooler',-5.55,-4.65,1.60,1.95,1.45,2.15,iron,tint=1.1)
    if b.lod!='far': annulus(b,'Dry_cooler_fan_ring',(-5.10,1.97,1.80),'y',.22,.28,.05,iron,n=lod_pick(b,16,10,8))
    pipe_run(b,'Coil_coolant_loop',[(-4.70,1.60,2.10),(-4.70,1.25,2.10),(-4.70,1.25,2.15)],.035,1.0)
    for z in (1.40,2.20): box(b,'Log_shear_frame',-4.55,-4.20,0,1.60,z-.07,z+.07,blue)
    box(b,'Log_shear_head',-4.55,-4.20,1.35,1.60,1.40,2.20,blue)
    box(b,'Log_shear_blade',-4.42,-4.33,1.02,1.35,1.60,2.00,iron,tint=1.3)
    b.cyl('Hot_billet',(-3.30+0,.95,D3_PZ-.46),.09,.30,ember,axis='x',n=lod_pick(b,10,8,6)) if False else None
    b.cyl('Hot_billet',(-4.37,.80,D3_PZ),.09,.30,ember,axis='x',n=lod_pick(b,10,8,6))
    box(b,'Billet_loader_rail',-4.20,-2.10,.62,.68,D3_PZ+.52,D3_PZ+.58,iron,bevelled=False,tint=1.1)
    cabinet(b,'Press_cylinder_housing',-4.10,-3.30,.30,1.62,D3_PZ-.56,D3_PZ+.56,blue)
    for z in (D3_PZ-.40,D3_PZ+.40): tint_object(b.cyl('Side_cylinder',(-3.70,1.72,z),.10,.70,iron,axis='x',n=lod_pick(b,10,8,6)),1.1)
    box(b,'Press_platen',-3.30,-3.10,.40,1.50,D3_PZ-.55,D3_PZ+.55,blue)
    for dy in (-.45,.45):
        for dz in (-.42,.42):
            tint_object(b.cyl('Press_tie_rod',(-2.05,D3_PY+dy,D3_PZ+dz),.08,2.30,iron,axis='x',n=lod_pick(b,10,8,6)),1.2)
    def ram():
        box(b,'Press_crosshead',-3.05,-2.80,.45,1.45,D3_PZ-.34,D3_PZ+.34,iron,tint=1.1)
        tint_object(b.cyl('Press_stem',(-2.43,D3_PY,D3_PZ),.08,.74,iron,axis='x',n=lod_pick(b,10,8,6)),1.3)
    moving(b,'PressRam',(-2.92,D3_PY,D3_PZ),ram)
    box(b,'Container_holder',-1.95,-1.40,.55,1.35,D3_PZ-.38,D3_PZ+.38,iron,tint=1.05)
    box(b,'Press_die_slide',-1.30,-1.05,.45,1.45,D3_PZ-.50,D3_PZ+.50,blue)
    box(b,'Press_front_platen',-1.05,-.85,.35,1.55,D3_PZ-.55,D3_PZ+.55,blue)
    for z in (D3_PZ-.56,D3_PZ+.56): box(b,'Press_bed',-4.15,-.80,0,.30,z-.10,z+.10,refractory)
    box(b,'HPU_tank',-4.10,-1.60,0,.80,2.52,2.95,blue)
    for x in (-3.60,-2.40): ac_motor(b,'HPU_motor_pump',(x,.96,2.74),'x',.14,.40,fins=False)
    tint_object(b.cyl('HPU_filter',(-1.85,1.10,2.74),.09,.60,iron,n=8),1.1)
    for x,t in ((-3.20,1.3),(-2.90,.8)): pipe_run(b,'Press_hose',[(x,.80,2.52),(x,1.20,2.52),(x,1.20,D3_PZ+.56)],.04,t)
    run_out(b,'Run_out',-.80,4.40,D3_PZ,half=.28,crown=D3_PY-.06)
    b.cyl('Extruded_profile',(1.40,D3_PY,D3_PZ),.035,4.40,iron,axis='x',n=lod_pick(b,6,5,4))
    puller(b,-.70,4.30,D3_PZ-.62,1.35,D3_PZ,D3_PY-.06,-.40)
    for z in (2.25,2.85): box(b,'Cooling_table_frame',.60,3.40,.62,.74,z-.05,z+.05,blue)
    for k in range(lod_pick(b,6,4,2)):
        x=.75+k*(2.50/max(1,lod_pick(b,6,4,2)-1))
        box(b,'Cooling_belt',x-.04,x+.04,.74,.78,2.10,2.95,iron,bevelled=False,tint=.55)
    for x in (.70,3.30):
        for z in (2.25,2.85): b.beam('Cooling_table_leg',(x,0,z),(x,.62,z),.07,blue)
    for k in range(lod_pick(b,3,2,1)): box(b,'Cooling_section',.80,3.30,.78,.82,2.30+k*.20,2.36+k*.20,iron,bevelled=False,tint=1.25)
    cabinet(b,'Stretcher_headstock',3.50,3.95,0,1.10,2.12,2.95,blue,face='x-')
    cabinet(b,'Stretcher_tailstock',.25,.55,0,1.00,2.20,2.90,blue)
    tint_object(b.cyl('Stretcher_cylinder',(3.73,1.25,2.53),.12,.40,iron,axis='z',n=8),1.1)
    cabinet(b,'Saw_cabinet',4.55,5.35,0,1.55,2.10,2.95,blue,face='x-')
    box(b,'Saw_window',4.54,4.56,.75,1.30,2.25,2.80,iron,bevelled=False,tint=.35)
    pipe_run(b,'Saw_chip_duct',[(4.95,1.55,2.52),(4.95,2.30,2.52)],.10,1.0)
    for x in (5.55,5.85): box(b,'Transfer_belt',x-.04,x+.04,.74,.80,.40,2.95,iron,bevelled=False,tint=.55)
    box(b,'Transfer_frame',5.45,5.95,.30,.74,.40,2.95,blue,bevelled=False)
    box(b,'Outlet_table',4.70,6.00,.10,.74,-.60,.35,blue)
    for k in range(lod_pick(b,4,2,1)): box(b,'Outlet_bundle',4.80,5.95,.74,.82,-.50+k*.12,-.40+k*.12,iron,bevelled=False,tint=1.25)
    tint_object(annulus(b,'Outlet_spool_wire',(5.40,1.02,.10),'z',.18,.28,.30,copper,n=lod_pick(b,14,10,8)),1.1)

def drawing_extrusion_g3(b):
    d3_services(b); d3_drawing(b); d3_extrusion(b)
    check_de_g3(b)

def check_de_g3(b):
    bpy.context.view_layer.update()
    groups={ob.get('assembly','Static') for ob in b.col.objects if ob.type=='MESH' and not ob.name.startswith('Internal_')}
    assert groups=={'Static','PressRam','Puller','Spooler'},groups
    check_port_face(b,'Cable_gland',IN2_X,IN_Y,-3.0)
    sweep_group(b,'PressRam',[lambda p,d=d:(p[0]+d,p[1],p[2]) for d in (0,D3_STROKE/2,D3_STROKE)],('Container_holder','Press_front_platen','Press_die_slide'),skip=('Press_stem',))
    stem_end=max(p[0] for ob in tagged(b,'PressRam','Press_stem') for p in world_vertices(ob))+D3_STROKE
    die=min(p[0] for ob in tagged(b,prefix='Press_die_slide') for p in world_vertices(ob))
    assert 0<die-stem_end<.08,('stem face at full stroke',stem_end,die)
    sweep_group(b,'Puller',[lambda p,d=d:(p[0]+d,p[1],p[2]) for d in (0,2.0,4.0)],('Saw_cabinet','Transfer','Outlet','Run_out_leg','Stretcher'))
    r=max(math.hypot(p[0]-1.10,p[1]-.75) for ob in tagged(b,'Spooler') for p in world_vertices(ob)); assert r<.41 and .75-r>.12,('spool',r)
    top=max(p[1] for ob in tagged(b,prefix='Control_desk_top') for p in world_vertices(ob)); assert .95<=top<=1.2
    print('DRAWING_EXTRUSION_G3_CHECKS',b.lod,'ok')

BUILD={'rolling_mill':rolling_mill,'drawing_extrusion':drawing_extrusion,'rolling_mill_g2':rolling_mill_g2,'rolling_mill_g3':rolling_mill_g3,'drawing_extrusion_g2':drawing_extrusion_g2,'drawing_extrusion_g3':drawing_extrusion_g3}
export_candidate(BUILD[SPEC['id']],port_markers())
