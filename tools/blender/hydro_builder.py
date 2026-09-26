"""Hydro candidate builder (see .asset-image/batches/modules-1/BRIEF.md). One asset per run.

hydro_turbine: grade 2 of the hydro ladder. A vertical-shaft American mixed-flow (Francis) turbine of the Leffel
double-turbine pattern, 26.75 in runner, in a cast-iron globe casing bolted to the bulkhead of a timber forebay
flume. Gross head 1.52 m (pond +1.40 behind an off-site crib weir, tailwater -0.12), draft tube to +Z, 38T/32T
bevel pair stepping 101 rpm up to the 120 rpm shaft network. Design: .asset-image/batches/modules-1/hydro_turbine/design.md
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

# ---------------------------------------------------------------- site and machine constants (Godot metres)
TAILWATER=-.12; POND=1.40; BED_LIMIT=-.99
XV=-2.0                                  # turbine axis (x, z=0)
WALL_W,WALL_E=-2.90,-1.10                # forebay side-wall centres (0.10 thick)
Z_NORTH,Z_BULK=-2.98,-.95                # forebay mouth, bulkhead centre (0.10 thick)
FLUME_TOP=1.60; DECK_TOP=1.66; DECK_NORTH=-2.05
GATE_Z=-2.20
CASE_BOTTOM,CASE_TOP=.40,.80
CASE_PROFILE=[(CASE_BOTTOM,.30),(CASE_BOTTOM,.46),(.46,.58),(.54,.66),(.60,.68),(.66,.64),(.74,.46),(CASE_TOP,.22)]
INLET_Y,INLET_R=.48,.18
BEARER_X=(-2.45,-1.55)
# Bevel pair: turbine 101 rpm (Leffel 1885 table, 26.75 in wheel at 5 ft) -> 38T wheel : 32T pinion -> 119.9 rpm.
TURBINE_RPM=101; Z_WHEEL,Z_PINION=38,32; MODULE=.011; FACE=.08
R_WHEEL=Z_WHEEL*MODULE/2; R_PINION=Z_PINION*MODULE/2
OUT_Y=1.05; APEX=(XV,OUT_Y,0.0)
PINION_PLANE_X=XV+R_WHEEL                # pinion pitch circle lies in this plane
WHEEL_PLANE_Y=OUT_Y+R_PINION             # wheel pitch circle lies in this plane (wheel above the output axis)
SHAFT_R=.10
DRAFT_PATH=[(XV,CASE_BOTTOM,0.0),(XV,.02,0.0),(XV,-.38,1.00),(XV,-.56,2.55)]
DRAFT_R0,DRAFT_R1=.30,.38
GATE_ROD=(-1.62,.40)                     # wicket-gate rod (x, z)
GATE_SHAFT_Y=1.25
STAND_X=-.40
FRAME_Z=.55
HOIST_SHAFT_Y=2.75; HOIST_WHEEL=(-1.28,2.91,-1.78)
ENGINEERING={}

# ---------------------------------------------------------------- lean primitives (no bevel modifier)
def lbox(b,name,p,size,m=None):
    x,y,z=p; sx,sy,sz=[s/2 for s in size]
    verts=[(x+i*sx,y+j*sy,z+k*sz) for i in (-1,1) for j in (-1,1) for k in (-1,1)]
    faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    return surface(b,name,verts,faces,m or iron)

def lbar(b,name,p,q,w,d=None,m=None,side=(1,0,0)):
    """Rectangular bar from p to q: width w along `side`, depth d at right angles to both."""
    p=Vector(p); q=Vector(q); t=(q-p).normalized(); s=Vector(side); s=(s-t*s.dot(t)).normalized(); n=t.cross(s)
    d=w if d is None else d; verts=[]
    for e in (p,q):
        for i in (-1,1):
            for j in (-1,1): verts.append(tuple(e+s*i*w/2+n*j*d/2))
    faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    return surface(b,name,verts,faces,m or iron)

def revolve(b,name,profile,center,axis,m,n,smooth=True):
    """Lathe body: profile [(offset along axis, radius), ...] with both end rings capped."""
    u,v=circle_frame(axis); c=Vector(center); ax=AXES[axis]; verts=[]
    for t,r in profile:
        for i in range(n):
            ang=i*math.tau/n; verts.append(tuple(c+ax*t+(u*math.cos(ang)+v*math.sin(ang))*r))
    k=len(profile)
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)]
    faces+=[tuple(range(n-1,-1,-1)),tuple((k-1)*n+i for i in range(n))]
    return surface(b,name,verts,faces,m,smooth)

def flared_tube(b,name,points,r0,r1,sides,bend,steps):
    """Solid tube along a filleted polyline whose radius grows linearly with arc length (a diffuser)."""
    path=rounded_path(points,bend,steps)
    lengths=[0.0]
    for i in range(1,len(path)): lengths.append(lengths[-1]+(Vector(path[i])-Vector(path[i-1])).length)
    total=lengths[-1]; verts=[]; previous_u=None
    for j,point in enumerate(path):
        p=Vector(point); tangent=(Vector(path[min(j+1,len(path)-1)])-Vector(path[max(0,j-1)])).normalized()
        u=previous_u-tangent*previous_u.dot(tangent) if previous_u is not None else tangent.cross(Vector((1,0,0)))
        if u.length<.01: u=tangent.cross(Vector((0,0,1)))
        u.normalize(); w=tangent.cross(u).normalized(); previous_u=u.copy()
        r=r0+(r1-r0)*lengths[j]/total
        for i in range(sides): verts.append(tuple(p+(u*math.cos(i*math.tau/sides)+w*math.sin(i*math.tau/sides))*r))
    faces=[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i) for j in range(len(path)-1) for i in range(sides)]
    faces+=[tuple(range(sides-1,-1,-1)),tuple((len(path)-1)*sides+i for i in range(sides))]
    surface(b,name,verts,faces,iron,True)
    return path,lengths

def lean_handwheel(b,name,center,axis,r,m=None):
    m=m or iron
    annulus(b,name+'_rim',center,axis,r-.028,r,.03,m,n=lod_pick(b,14,10,8))
    if b.lod!='far':
        for p in circle_points(center,axis,r-.02,3): lbar(b,name+'_spoke',center,p,.024,m=m,side=tuple(AXES[axis]))
    b.cyl(name+'_hub',center,.045,.07,m,axis=axis,n=8)

def rail(b,name,points,y,height=1.05,spacing=1.2,m=None):
    """Guard rail: posts, top rail and (not at far) a knee rail."""
    m=m or iron; pts=[Vector((p[0],y,p[1])) for p in points]
    for i in range(len(pts)-1):
        a_,c=pts[i],pts[i+1]; count=max(1,math.ceil((c-a_).length/spacing))
        for k in range(count+(1 if i==len(pts)-2 else 0)):
            p=a_+(c-a_)*(k/count); lbox(b,name+'_post',tuple(p+Vector((0,height/2,0))),(.045,height,.045),m)
        for h in ([height,height*.5] if b.lod!='far' else [height]):
            lbar(b,name+'_rail',tuple(a_+Vector((0,h,0))),tuple(c+Vector((0,h,0))),.04,m=m,side=(0,1,0))

def bevel_gear(b,name,axis,d,R,teeth,phase,m=None):
    """Straight bevel gear whose pitch cone apex is APEX; axis 'x' or 'y' points from the apex to the heel.

    d: axial distance from apex to the heel pitch circle; R: heel pitch radius. Teeth run along the cone
    generatrix and shrink toward the apex. A plain frustum at far LOD."""
    m=m or iron; A=Vector(APEX); u=AXES[axis]; e1,e2=circle_frame(axis); L=math.hypot(d,R); mod=2*R/teeth
    k_toe=(L-FACE)/L; back=.035
    def e(theta): return e1*math.cos(theta)+e2*math.sin(theta)
    root=-1.25*mod; tip=mod
    ax_root=d-root*R/L; r_root=R+root*d/L          # heel root circle (N has axial part -R/L)
    n=lod_pick(b,teeth,24,16)
    if b.lod=='far':
        profile=[(d*k_toe,.03),(d*k_toe,R*k_toe),(d,R),(d+back,R),(d+back,.03)]
    else:
        profile=[(ax_root*k_toe,.03),(ax_root*k_toe,r_root*k_toe),(ax_root,r_root),(ax_root+back,r_root),(ax_root+back,.03)]
    revolve(b,name+'_body',profile,APEX,axis,m,n,smooth=False)
    if b.lod=='far': return
    pitch=math.tau/teeth; half={root:.31*pitch,tip:.15*pitch}
    for k in range(teeth):
        theta=phase+k*pitch; verts=[]
        for ks in (k_toe,1.0):
            for rho in (root,tip):
                for side in (-1,1):
                    th=theta+side*half[rho]; N=e(th)*(d/L)-u*(R/L)
                    verts.append(tuple(A+u*d*ks+e(th)*R*ks+N*rho*ks))
        faces=[(0,1,3,2),(4,6,7,5),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        surface(b,name+'_tooth',verts,faces,m)

def extent(b,prefix):
    lo=Vector((9e9,9e9,9e9)); hi=Vector((-9e9,-9e9,-9e9)); found=False
    bpy.context.view_layer.update()
    for ob in b.col.objects:
        if ob.type!='MESH' or not ob.name.startswith(prefix): continue
        found=True
        for v in ob.data.vertices:
            p=ob.matrix_world@v.co; g=Vector((p.x,p.z,-p.y))
            lo=Vector([min(lo[i],g[i]) for i in range(3)]); hi=Vector([max(hi[i],g[i]) for i in range(3)])
    assert found,'no objects named '+prefix
    return lo,hi

# ---------------------------------------------------------------- assemblies
def forebay(b):
    """Timber forebay flume in the wet strip: side walls, bulkhead, wales, deck, rails and ladder."""
    y0=-.90; mid=(y0+FLUME_TOP)/2; h=FLUME_TOP-y0
    zl=Z_BULK-.05-Z_NORTH; zc=(Z_NORTH+Z_BULK-.05)/2
    for x in (WALL_W,WALL_E): plate(b,'Wet_forebay_wall',(x,mid,zc),(.10,h,zl),wood)
    plate(b,'Wet_forebay_bulkhead',(XV,mid,Z_BULK),(1.90,h,.10),wood)
    # Horizontal wales outside the planking, the flume's crib ties.
    for y in (.55,1.35):
        for x in (-2.975,-1.025): lbox(b,'Forebay_wale',(x,y,(Z_NORTH+Z_BULK+.05)/2),(.05,.14,Z_BULK+.05-Z_NORTH),wood)
    for y in (1.00,1.45): lbox(b,'Forebay_wale',(XV,y,Z_BULK+.075),(1.90,.14,.05),wood)
    if b.lod=='near':
        for x in (-2.75,-2.40,-1.60,-1.25): lbox(b,'Forebay_batten',(x,.78,Z_BULK+.06),(.07,1.56,.02),wood)
    # Deck over the forebay behind the headgate; the rack slot stays open.
    plate(b,'Forebay_deck',(XV,DECK_TOP-.03,(DECK_NORTH+Z_BULK+.05)/2),(1.90,.06,Z_BULK+.05-DECK_NORTH),wood)
    lbox(b,'Deck_edge_beam',(XV,FLUME_TOP-.07,DECK_NORTH+.07),(1.90,.14,.14),wood)
    if b.lod=='near':
        z=DECK_NORTH+.20
        while z<Z_BULK:
            lbox(b,'Deck_seam',(XV,DECK_TOP+.002,z),(1.86,.006,.012),dark); z+=.22
    # Pond water seen in the slot between the rack and the deck (the one place the +1.40 pond shows).
    surface(b,'Pond_water_in_slot',[(-2.85,POND,-2.56),(-1.15,POND,-2.56),(-1.15,POND,DECK_NORTH),(-2.85,POND,DECK_NORTH)],[(0,1,2,3)],dark)
    y=DECK_TOP
    rail(b,'Deck_rail',[(-1.08,DECK_NORTH+.03),(-2.92,DECK_NORTH+.03),(-2.92,Z_BULK+.02),(-1.08,Z_BULK+.02),(-1.08,-1.20)],y,m=iron)
    rail(b,'Deck_rail',[(-1.08,-1.72),(-1.08,DECK_NORTH+.03)],y,m=iron)
    # Fixed ladder from the bank up the east face.
    lz=-1.46
    for s in (-.23,.23): lbar(b,'Ladder_stile',(-.96,0.0,lz+s),(-.96,DECK_TOP+1.0,lz+s),.05,m=iron)
    if b.lod!='far':
        yy=.28
        while yy<DECK_TOP+.9:
            lbar(b,'Ladder_rung',(-.96,yy,lz-.23),(-.96,yy,lz+.23),.028,m=iron,side=(0,1,0)); yy+=.28

def intake(b):
    """Inclined trash rack at the mouth, headgate in iron guides, rack-and-pinion hoist with worm and handwheel."""
    y_lo,z_lo,y_hi,z_hi=-.55,-2.93,FLUME_TOP,-2.55
    count=lod_pick(b,24,12,6); x0,x1=-2.80,-1.20
    for i in range(count):
        x=x0+(x1-x0)*i/(count-1)
        lbar(b,'Wet_rack_bar',(x,y_lo,z_lo),(x,y_hi,z_hi),.014,.07,iron)
    for y in ([.25,.95] if b.lod!='far' else [.95]):
        z=z_lo+(z_hi-z_lo)*(y-y_lo)/(y_hi-y_lo)+.04
        b.cyl('Rack_spacer',(XV,y,z),.02,1.70,iron,axis='x',n=6)
    lbox(b,'Rack_top_angle',(XV,y_hi-.03,z_hi+.03),(1.80,.06,.10),iron)
    # Headgate: guide channels on both walls, timber leaf raised to run the turbine.
    for x in (-2.82,-1.18): lbox(b,'Wet_gate_guide',(x,.50,GATE_Z),(.06,2.20,.16),iron)
    plate(b,'Headgate_leaf',(XV,1.02,GATE_Z),(1.58,1.55,.10),wood)
    for y in (.45,1.05,1.65): lbox(b,'Headgate_strap',(XV,y,GATE_Z+.055),(1.56,.07,.012),iron)
    top=3.10
    for x in (-2.45,-1.55): lbox(b,'Headgate_stem',(x,(1.78+3.30)/2,GATE_Z),(.05,3.30-1.78,.08),iron)
    for x in (WALL_W,WALL_E): plate(b,'Hoist_post',(x,(FLUME_TOP+top)/2,GATE_Z),(.16,top-FLUME_TOP,.16),wood)
    plate(b,'Hoist_cap',(XV,top+.06,GATE_Z),(1.96,.12,.16),wood)
    zs=-2.08
    b.cyl('Hoist_pinion_shaft',(XV,HOIST_SHAFT_Y,zs),.03,1.64,iron,axis='x',n=lod_pick(b,8,6,6))
    for x in (-2.45,-1.55): b.cyl('Hoist_pinion',(x,HOIST_SHAFT_Y,zs),.085,.09,iron,axis='x',n=lod_pick(b,12,8,6))
    lbox(b,'Hoist_bearing_bracket',(-2.76,HOIST_SHAFT_Y,zs-.02),(.12,.12,.16),iron)
    wx,wy,wz=HOIST_WHEEL
    plate(b,'Hoist_worm_case',(wx,2.83,zs),(.16,.30,.20),iron)
    b.cyl('Hoist_worm_shaft',(wx,wy,(zs+.10+wz)/2),.025,wz-zs-.10,iron,axis='z',n=6)
    lean_handwheel(b,'Hoist_handwheel',(wx,wy,wz),'z',.22)

def casing(b):
    """Globe casing bolted to the bulkhead, bearers and piles, wicket-gate rod, head gauge."""
    n=lod_pick(b,24,16,10)
    revolve(b,'Globe_casing',CASE_PROFILE,(XV,0,0),'y',blue,n)
    annulus(b,'Casing_split_flange',(XV,.70,0),'y',.52,.60,.05,blue,n=n)
    bolt_circle(b,'Casing_split_bolt',(XV,.70,0),'y',.565,16,.016,.07)
    annulus(b,'Casing_foot_ring',(XV,CASE_BOTTOM+.02,0),'y',.30,.50,.04,blue,n=n)
    flange(b,'Casing_cover',(XV,CASE_TOP+.015,0),'y',.24,.03,8,blue)
    b.cyl('Turbine_stuffing_box',(XV,CASE_TOP+.06,0),.09,.07,iron,n=lod_pick(b,12,8,6))
    b.cyl('Turbine_gland',(XV,CASE_TOP+.10,0),.11,.02,iron,n=lod_pick(b,12,8,6))
    # Inlet neck cast into the lower half; its flange bolts straight onto the bulkhead planking (Leffel 1885).
    z0=Z_BULK+.05
    b.cyl('Casing_inlet',(XV,INLET_Y,(z0-.50)/2),INLET_R,-.50-z0,blue,axis='z',n=lod_pick(b,16,10,8))
    flange(b,'Casing_inlet_flange',(XV,INLET_Y,z0+.02),'z',.27,.04,8,blue)
    # Bearers on the bulkhead (north) and on piles (south) carry the casing foot ring.
    for x in BEARER_X:
        lbox(b,'Turbine_bearer',(x,.31,(z0+.84)/2),(.16,.18,.84-z0),wood)
        lbox(b,'Wet_bearer_pile',(x,(-.90+.22)/2,.76),(.16,1.12,.16),wood)
    if b.lod=='near':
        for x in BEARER_X:
            for z in (-.45,.45): b.cyl('Bearer_bolt',(x,.41,z),.018,.03,iron,n=6)
    # Wicket gates: gate rod through its own stuffing box to a bevel box, then a gate shaft to the bank stand.
    gx,gz=GATE_ROD
    b.cyl('Gate_rod_gland',(gx,.76,gz),.05,.08,iron,n=8)
    b.cyl('Gate_rod',(gx,(.80+GATE_SHAFT_Y-.06)/2,gz),.025,GATE_SHAFT_Y-.06-.80,iron,n=6)
    plate(b,'Gate_bevel_box',(gx,GATE_SHAFT_Y,gz),(.13,.13,.13),iron)
    b.cyl('Gate_shaft',((gx+.065+STAND_X+.10)/2,GATE_SHAFT_Y,gz),.025,STAND_X+.10-gx-.065,iron,axis='x',n=6)
    if b.lod!='far': gauge(b,'Casing_head_gauge',(XV+.20,.60,.70),'z',.07,.06)

def draft_tube(b):
    sides=lod_pick(b,16,12,8)
    path,lengths=flared_tube(b,'Wet_draft_tube',DRAFT_PATH,DRAFT_R0,DRAFT_R1,sides,.45,lod_pick(b,6,4,2))
    if b.lod=='near':
        # Under the bearers (z <= 0.84) the tube and its bands must pass between the bearer faces and piles.
        inner=min(x for x in BEARER_X)+.08-XV
        for j,point in enumerate(path):
            r=DRAFT_R0+(DRAFT_R1-DRAFT_R0)*lengths[j]/lengths[-1]
            if point[2]<=.84: assert -inner-(r+.016)>=.02,('draft tube vs bearers',point,r)
    flange(b,'Draft_tube_flange',(XV,CASE_BOTTOM-.03,0),'y',.36,.05,lod_pick(b,12,0,0))
    if b.lod=='far': return
    total=lengths[-1]
    for frac in ((.18,.42,.66) if b.lod=='near' else (.42,)):
        s=frac*total; j=max(i for i in range(len(lengths)) if lengths[i]<=s)
        j=min(j,len(path)-2); p=Vector(path[j]); q=Vector(path[j+1]); t=(q-p).normalized()
        c=p+t*(s-lengths[j]); r=DRAFT_R0+(DRAFT_R1-DRAFT_R0)*frac+.016
        lean_tube(b,'Wet_draft_tube_band',[tuple(c-t*.04),tuple(c+t*.04)],r,sides,iron)
    ENGINEERING['draft_tube_length_m']=round(total,3)

def gearing(b):
    """Gear frame on the casing cover, 38T bevel wheel on the turbine shaft, 32T pinion on the output shaft."""
    d_w=WHEEL_PLANE_Y-OUT_Y; d_p=PINION_PLANE_X-XV
    def turbine_rotor():
        shaft(b,'Turbine_shaft',(XV,CASE_TOP+.02,0),(XV,1.46,0),.065,iron)
        bevel_gear(b,'Bevel_wheel_38T','y',d_w,R_WHEEL,Z_WHEEL,0.0)
        b.cyl('Bevel_wheel_hub',(XV,WHEEL_PLANE_Y+.06,0),.075,.10,iron,n=lod_pick(b,12,8,6))
    moving(b,'TurbineRotor',(XV,OUT_Y,0),turbine_rotor)
    # Cast-iron gear frame: legs on the cover dome, crown beam with the top journal, arms to the pinion bearing saddle.
    for z in (-FRAME_Z,FRAME_Z):
        lbox(b,'Gear_frame_leg',(XV,(.70+1.50)/2,z),(.08,.80,.08),iron)
        lbox(b,'Gear_frame_foot',(XV,.71,z),(.20,.03,.16),iron)
        lbox(b,'Gear_frame_arm',((XV+(-1.45))/2,.86,z),(-1.45-XV+.08,.06,.07),iron)
    lbox(b,'Gear_frame_crown',(XV,1.53,0),(.14,.08,2*FRAME_Z+.12),iron)
    b.cyl('Top_journal_bearing',(XV,1.44,0),.10,.12,iron,n=lod_pick(b,12,8,6))
    lbox(b,'Pinion_bearing_saddle',(-1.45,.86,0),(.10,.06,2*FRAME_Z+.08),iron)
    pillow_block(b,'Pinion_pillow_block',(-1.45,OUT_Y,0),'x',SHAFT_R*.9,iron,foot_to=.89)
    def drive_rotor():
        bevel_gear(b,'Bevel_pinion_32T','x',d_p,R_PINION,Z_PINION,math.pi/Z_PINION)
        b.cyl('Pinion_hub',(PINION_PLANE_X+.09,OUT_Y,0),.08,.12,iron,axis='x',n=lod_pick(b,12,8,6))
        shaft(b,'Output_shaft',(PINION_PLANE_X+.03,OUT_Y,0),(2.90,OUT_Y,0),SHAFT_R,iron)
        coupling(b,2.90)
    moving(b,'DriveRotor',(0,OUT_Y,0),drive_rotor)

def bank(b):
    """Output bearings on brick plinths (as on the Water Wheel and shaft pieces), gate stand, guard rails."""
    for x in (.10,2.00): bearing(b,x,OUT_Y,0)
    gz=GATE_ROD[1]
    plate(b,'Gate_stand_base',(STAND_X,.03,gz),(.36,.06,.36),iron)
    plate(b,'Gate_stand_column',(STAND_X,.62,gz),(.20,1.12,.20),blue)
    b.cyl('Gate_stand_head',(STAND_X,GATE_SHAFT_Y,gz),.07,.20,blue,axis='x',n=lod_pick(b,12,8,6))
    lean_handwheel(b,'Gate_stand_handwheel',(STAND_X+.16,GATE_SHAFT_Y,gz),'x',.22)
    if b.lod!='far': gauge(b,'Gate_opening_indicator',(STAND_X,.95,gz+.13),'z',.075,.03)
    for z in (-.80,.80):
        for x in (.60,1.50,2.45): lbox(b,'Guard_post',(x,.55,z),(.08,1.10,.08),wood)
        lbar(b,'Guard_rail',(.60,1.08,z),(2.45,1.08,z),.06,m=wood,side=(0,1,0))
        if b.lod!='far': lbar(b,'Guard_rail',(.60,.60,z),(2.45,.60,z),.05,m=wood,side=(0,1,0))

def hydro_turbine(b):
    from hydro_g2_geometry import build
    build(b,globals())

def check_hydro_turbine(b):
    n_out=TURBINE_RPM*Z_WHEEL/Z_PINION
    assert abs(n_out-120)<.5,n_out
    # Bevel pair: pitch cones share the apex on the output axis above the turbine axis and touch along one generatrix.
    assert abs((WHEEL_PLANE_Y-OUT_Y)-R_PINION)<1e-9 and abs((PINION_PLANE_X-XV)-R_WHEEL)<1e-9
    assert abs(math.atan2(R_WHEEL,R_PINION)+math.atan2(R_PINION,R_WHEEL)-math.pi/2)<1e-9
    lo_p,hi_p=extent(b,'Bevel_pinion_32T'); lo_c,hi_c=extent(b,'Casing_cover')
    gap=lo_p.y-hi_c.y; assert gap>=.02,('pinion over casing cover',gap)
    lo_g,hi_g=extent(b,'Turbine_gland'); assert lo_p.y-hi_g.y>=.0 or lo_p.x-hi_g.x>=.02,('pinion vs gland',lo_p,hi_g)
    lo_w,hi_w=extent(b,'Bevel_wheel_38T'); lo_j,hi_j=extent(b,'Top_journal_bearing')
    assert lo_j.y>=hi_w.y-.10,('journal above wheel hub region',lo_j.y,hi_w.y)
    lo_s,hi_s=extent(b,'Pinion_pillow_block'); assert lo_s.x-hi_p.x>=.05,('pinion clear of its bearing',lo_s.x,hi_p.x)
    # Casing inlet flange face sits on the bulkhead's south face.
    lo_f,hi_f=extent(b,'Casing_inlet_flange'); assert abs(lo_f.z-(Z_BULK+.05))<.02,lo_f.z
    # Draft tube: runs between the bearers, outlet submerged and above the bed, points downstream.
    lo_t,hi_t=extent(b,'Wet_draft_tube'); assert lo_t.y>=BED_LIMIT,lo_t
    out=DRAFT_PATH[-1]; assert out[1]+DRAFT_R1<=TAILWATER-.05 and out[1]-DRAFT_R1>=BED_LIMIT,(out,DRAFT_R1)
    assert out[2]>DRAFT_PATH[0][2]+2.0,'draft tube discharges downstream (+Z)'
    # Wicket-gate rod clear of the gear frame and the pinion bearing; handwheels at hand height.
    assert math.hypot(GATE_ROD[0]-XV,GATE_ROD[1])<.64,'gate rod lands on the casing dome'
    assert abs(GATE_ROD[1]-FRAME_Z)>=.10 and abs(GATE_ROD[0]-(-1.45))>=.12
    assert 1.0<=GATE_SHAFT_Y-0.0<=1.5 and 1.0<=HOIST_WHEEL[1]-DECK_TOP<=1.5
    # Pond covers the casing inlet (no air drawn in) and the casing crown stays below the pond.
    assert POND-(INLET_Y+INLET_R)>=.5 and POND>CASE_TOP+.4
    # Head and rating record.
    H=POND-TAILWATER; Q=737*0.3048**3/60
    ENGINEERING.update({'gross_head_m':round(H,3),'catalogue_flow_m3s':round(Q,4),'catalogue_power_kW':round(6.3*.7457,2),
        'shaft_power_at_80pct_kW':round(.80*9.81*Q*(H-.07),2),'undershot_30pct_same_water_kW':round(.30*9.81*Q*H,2),
        'turbine_rpm':TURBINE_RPM,'bevel_teeth':[Z_WHEEL,Z_PINION],'output_rpm':round(n_out,2),'module_m':MODULE,
        'pitch_radii_m':[round(R_WHEEL,4),round(R_PINION,4)],'cone_distance_m':round(math.hypot(R_WHEEL,R_PINION),4),
        'pinion_over_cover_gap_m':round(gap,3),'draft_tube_outlet_top_m':round(out[1]+DRAFT_R1,3),
        'moving_groups':{'DriveRotor':'rotation.x = phase','TurbineRotor':'rotation.y = -(32/38)*phase (bevel pair; sign by mesh)'}})
    print('HYDRO_TURBINE_ENGINEERING',json.dumps(ENGINEERING))

# ================================================================ hydro capstone: curved Dam + High Power Hydro Turbine
# Shared fit constants. Turbine-local coordinates; the turbine sits in the dam at tile offset (1,0),
# so its origin is dam (-N+4, 0, 0) (see chamber_origin).
TAILWATER=-.12
CH_X=(-1.95,1.95); CH_Y=(BED_LIMIT,4.20); CH_Z=(-1.20,2.0)   # chamber void the turbine must fit inside
CH_GALLERY=((1.95,2.0),(.80,1.30),(.75,1.25))                # coupling window in the chamber's east wall
CH_SOFFIT=4.25; CREST_Y=4.70; DAM_POND=3.30                  # chamber roof underside, crest road, implied pond = spillway crest
RUN_X,RUN_Y,RUN_Z=-.95,1.05,1.00                             # runner centre (shaft along X on the downstream row)
PITCH_R=.50; BUCKET_R0,BUCKET_R1=.44,.62; BUCKET_W=.22; BUCKETS=20
JET_ANGLE=math.radians(45); JET_R=.045                        # jet descends southward at 45 deg, tangent to the pitch circle
JET_P=(RUN_Y-PITCH_R*math.cos(JET_ANGLE),RUN_Z-PITCH_R*math.sin(JET_ANGLE))   # tangent point (y, z)
JET_DIR=Vector((0,-math.sin(JET_ANGLE),math.cos(JET_ANGLE)))               # direction of the jet
NOZZLE_T=(1.00,.50)                                            # nozzle body from t=1.00 back along the axis to the tip at t=0.50
PEN_Y,PEN_R=1.60,.16; VALVE_Z=-.80
PLAT_TOP=.80; SLOT_X=(RUN_X-.35,RUN_X+.35); SLOT_Z=(.20,1.75); PIT_Z0=.20
def jet_point(t): return (RUN_X,JET_P[0]+math.sin(JET_ANGLE)*t,JET_P[1]-math.cos(JET_ANGLE)*t)
HSW_HEAD=80.0; JET_D=.09; RUNNER_D=2*PITCH_R; REDUCER=2.84
OUT_Z=1.00
def chamber_origin(N): return (-N+4.0,0.0,0.0)

water=paint('Water',(.80,.90,.94),.15,0)
lamp=mat('Power_Lamp',(1.0,.88,.66),.45,0)
_ls=lamp.node_tree.nodes.get('Principled BSDF'); _ls.inputs['Emission Color'].default_value=(1.0,.84,.58,1); _ls.inputs['Emission Strength'].default_value=1.0

def obox(b,name,c,u,v,w,su,sv,sw,m):
    """Oriented box: centre c, unit axes u,v,w, full sizes su,sv,sw."""
    c=Vector(c); u=Vector(u); v=Vector(v); w=Vector(w); verts=[]
    for i in (-1,1):
        for j in (-1,1):
            for k in (-1,1): verts.append(tuple(c+u*i*su/2+v*j*sv/2+w*k*sw/2))
    faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    return surface(b,name,verts,faces,m)

def blk(b,name,x0,x1,y0,y1,z0,z1,m,bevel=True):
    size=(x1-x0,y1-y0,z1-z0); c=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)
    return plate(b,name,c,size,m) if bevel else lbox(b,name,c,size,m)

def inside_box(p,box,shrink=.001):
    return all(box[i][0]+shrink<p[i]<box[i][1]-shrink for i in range(3))

def all_vertices(b):
    bpy.context.view_layer.update()
    for ob in b.col.objects:
        if ob.type!='MESH': continue
        for v in ob.data.vertices:
            q=ob.matrix_world@v.co; yield ob.name,(q.x,q.z,-q.y)

def pelton_speed():
    c=.98*math.sqrt(2*9.81*HSW_HEAD); u=.46*c; n=60*u/(math.pi*RUNNER_D)
    Q=math.pi*(JET_D/2)**2*c; P=9.81*Q*HSW_HEAD*.89
    return c,u,n,Q,P

# ---------------------------------------------------------------- High Power Hydro Turbine (Pelton)
def hsw_platform(b):
    y0=-.95; sx0,sx1=SLOT_X
    blk(b,'Platform_west',-1.90,sx0,y0,PLAT_TOP,-1.15,1.95,refractory)
    blk(b,'Platform_east',sx1,1.90,y0,PLAT_TOP,-1.15,1.95,refractory)
    blk(b,'Platform_north',sx0,sx1,y0,PLAT_TOP,-1.15,SLOT_Z[0],refractory)
    blk(b,'Tailrace_lintel',sx0,sx1,.45,PLAT_TOP,SLOT_Z[1],1.95,refractory)
    lbox(b,'Tailrace_floor',(RUN_X,-.92,(PIT_Z0+1.95)/2),(sx1-sx0,.06,1.95-PIT_Z0),refractory)
    for x in (sx0+.006,sx1-.006): lbox(b,'Pit_liner',(x,(TAILWATER+PLAT_TOP)/2,(PIT_Z0+SLOT_Z[1])/2),(.01,PLAT_TOP-TAILWATER,SLOT_Z[1]-PIT_Z0),dark)
    if b.lod!='far':
        for x in (sx0,sx1): lbar(b,'Slot_edge_angle',(x,PLAT_TOP+.01,SLOT_Z[0]),(x,PLAT_TOP+.01,SLOT_Z[1]),.05,.02,iron,side=(1,0,0))

def revolve_vec(b,name,profile,start,axis,m,n):
    """Lathe body along an arbitrary axis in the YZ plane: profile [(distance from start, radius), ...]."""
    ax=Vector(axis).normalized(); u=Vector((1,0,0)); v=ax.cross(u).normalized(); s0=Vector(start); verts=[]
    for t,r in profile:
        for i in range(n):
            ang=i*math.tau/n; verts.append(tuple(s0+ax*t+(u*math.cos(ang)+v*math.sin(ang))*r))
    k=len(profile); faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)]
    faces+=[tuple(range(n-1,-1,-1)),tuple((k-1)*n+i for i in range(n))]
    return surface(b,name,verts,faces,m,True)

def hsw_water_path(b):
    x=RUN_X; wall=CH_Z[0]
    flange(b,'Penstock_wall_flange',(x,PEN_Y,wall+.045),'z',.27,.05,lod_pick(b,8,0,0),blue)
    pipe(b,'Penstock',[(x,PEN_Y,wall),(x,PEN_Y,VALVE_Z-.28)],PEN_R,blue)
    if b.lod!='far': gauge(b,'Penstock_pressure_gauge',(x,PEN_Y+.30,-1.12),'y',.07,.12)
    # Spherical main inlet valve on trunnion plinths either side of the runner line.
    n=lod_pick(b,16,12,8)
    revolve(b,'Spherical_valve',[(-.28,.19),(-.20,.27),(0,.31),(.20,.27),(.28,.19)],(x,PEN_Y,VALVE_Z),'z',blue,n)
    for dz in (-.28,.28): flange(b,'Valve_flange',(x,PEN_Y,VALVE_Z+dz),'z',.26,.04,lod_pick(b,8,0,0),blue)
    b.cyl('Valve_trunnion',(x,PEN_Y,VALVE_Z),.07,.92,iron,axis='x',n=8)
    for px in (x-.45,x+.45): blk(b,'Valve_plinth',px-.10,px+.10,PLAT_TOP,PEN_Y-.07,VALVE_Z-.12,VALVE_Z+.12,refractory)
    lx=x+.49
    lbar(b,'Valve_lever',(lx,PEN_Y,VALVE_Z),(lx,PEN_Y+.36,VALVE_Z-.26),.06,m=iron,side=(1,0,0))
    lbox(b,'Valve_counterweight',(lx,PEN_Y+.40,VALVE_Z-.30),(.08,.16,.16),iron)
    lbar(b,'Valve_actuator',(lx+.06,PLAT_TOP,VALVE_Z-.24),(lx+.06,PEN_Y+.18,VALVE_Z-.12),.08,m=blue,side=(1,0,0))
    # Dismantling joint, then one bend down onto the inclined jet axis; nozzle with internal spear servomotor.
    b.cyl('Dismantling_joint',(x,PEN_Y,VALVE_Z+.34),PEN_R+.03,.08,iron,axis='z',n=lod_pick(b,12,8,6))
    t_bend=(PEN_Y-JET_P[0])/math.sin(JET_ANGLE); bend=jet_point(t_bend)
    pipe(b,'Nozzle_bend',[(x,PEN_Y,VALVE_Z+.28),bend,jet_point(NOZZLE_T[0])],PEN_R,blue,bend=.16)
    if b.lod!='far': gauge(b,'Nozzle_pressure_gauge',(x,PEN_Y+.26,(VALVE_Z+.34+bend[2])/2),'y',.07,.10)
    L=NOZZLE_T[0]-NOZZLE_T[1]; start=jet_point(NOZZLE_T[0])
    revolve_vec(b,'Nozzle',[(0,.17),(.04,.21),(.08,.21),(.10,.17),(.26,.16),(.38,.11),(.46,.07),(L,.055)],start,JET_DIR,blue,lod_pick(b,14,10,6))
    revolve_vec(b,'Spear_tip',[(L-.04,.035),(L+.06,.0)],start,JET_DIR,iron,8)
    nrm=Vector((0,math.cos(JET_ANGLE),math.sin(JET_ANGLE)))
    boss=Vector(jet_point(NOZZLE_T[0]-.18))+nrm*.17
    b.cyl('Spear_servo_port',tuple(boss),.045,.10,iron,n=8)
    # The jet itself, from the spear tip into the bucket circle.
    shaft(b,'Water_jet',jet_point(NOZZLE_T[1]),jet_point(.08),JET_R,water)
    # Deflector lying open over the nozzle tip, pivot behind it, arm to its servomotor on the platform.
    t=Vector(jet_point(NOZZLE_T[1]))
    d0=t+nrm*.12-JET_DIR*.22; d1=t+nrm*.12-JET_DIR*.03
    lbar(b,'Deflector_plate',tuple(d0),tuple(d1),.16,.02,iron,side=(1,0,0))
    b.cyl('Deflector_pivot',(x+.14,d0.y,d0.z),.025,.36,iron,axis='x',n=6)
    lbar(b,'Deflector_arm',(x+.30,d0.y,d0.z),(x+.55,1.20,d0.z),.04,m=iron,side=(0,0,1))
    b.cyl('Deflector_servo',(x+.75,1.20,d0.z),.05,.36,iron,axis='x',n=8)
    lbox(b,'Deflector_servo_bracket',(x+.88,(PLAT_TOP+1.15)/2,d0.z),(.06,1.15-PLAT_TOP,.12),iron)

def hsw_runner(b):
    def rotor():
        shaft(b,'Runner_shaft',(-1.75,RUN_Y,RUN_Z),(.05,RUN_Y,RUN_Z),.10,iron)
        b.cyl('Runner_disc',(RUN_X,RUN_Y,RUN_Z),.37,.08,iron,axis='x',n=lod_pick(b,24,16,10))
        b.cyl('Runner_hub',(RUN_X,RUN_Y,RUN_Z),.14,.30,iron,axis='x',n=lod_pick(b,12,8,6))
        if b.lod=='far':
            annulus(b,'Runner_buckets',(RUN_X,RUN_Y,RUN_Z),'x',BUCKET_R0,BUCKET_R1,BUCKET_W,iron,n=10)
            return
        X=Vector((1,0,0)); rm=(BUCKET_R0+BUCKET_R1)/2; L=BUCKET_R1-BUCKET_R0
        for k in range(BUCKETS):
            phi=k*math.tau/BUCKETS
            er=Vector((0,math.cos(phi),math.sin(phi))); et=Vector((0,-math.sin(phi),math.cos(phi)))
            c=Vector((RUN_X,RUN_Y,RUN_Z))+er*rm
            if b.lod=='near':
                # Split cup: two lobes either side of the central splitter, open toward the oncoming jet, and a back plate.
                for s in (-1,1): obox(b,'Bucket_lobe',c+X*s*.058+et*.012,X,er,et,.10,L,.07,iron)
                obox(b,'Bucket_back',c-et*.03,X,er,et,BUCKET_W,L,.02,iron)
            else:
                obox(b,'Bucket',c,X,er,et,BUCKET_W,L,.07,iron)
    moving(b,'RunnerRotor',(RUN_X,RUN_Y,RUN_Z),rotor)
    # Spray hood: a band over the top of the runner only. The flanks and the jet side stay open so the buckets and jet read
    # from the game cameras (in service a bolted casing closes them).
    steps=lod_pick(b,8,5,3); a0,a1=math.radians(25),math.radians(105); R0,R1=.72,.76; verts=[]
    hx0,hx1=SLOT_X[0]+.03,SLOT_X[1]-.03
    for i in range(steps+1):
        ang=a0+(a1-a0)*i/steps
        for r in (R0,R1):
            for hx in (hx0,hx1): verts.append((hx,RUN_Y+r*math.sin(ang),RUN_Z+r*math.cos(ang)))
    faces=[]
    for i in range(steps):
        q=i*4; t=(i+1)*4
        faces+=[(q+2,q+3,t+3,t+2),(q,t,t+1,q+1),(q,q+2,t+2,t),(q+1,t+1,t+3,q+3)]
    faces+=[(0,1,3,2),(steps*4,steps*4+2,steps*4+3,steps*4+1)]
    surface(b,'Spray_hood',verts,faces,blue)
    for ang in (a0,a1):
        for hx in (hx0,hx1):
            lbar(b,'Hood_stay',(hx,RUN_Y+R0*math.sin(ang),RUN_Z+R0*math.cos(ang)),(hx,PLAT_TOP,RUN_Z+R0*math.cos(ang)),.05,m=iron,side=(1,0,0))

def hsw_drive(b):
    for x in (-1.55,-.35): pillow_block(b,'Runner_bearing',(x,RUN_Y,OUT_Z),'x',.10,iron,foot_to=PLAT_TOP)
    revolve(b,'Planetary_reducer',[(0,.14),(0,.22),(.05,.24),(.55,.24),(.60,.22),(.60,.14)],(.05,RUN_Y,OUT_Z),'x',iron,lod_pick(b,20,14,8))
    blk(b,'Reducer_feet',.10,.60,PLAT_TOP,PLAT_TOP+.06,OUT_Z-.26,OUT_Z+.26,iron)
    if b.lod=='near':
        bolt_circle(b,'Reducer_bolt',(.075,RUN_Y,OUT_Z),'x',.20,10,.016,.05)
        bolt_circle(b,'Reducer_bolt',(.625,RUN_Y,OUT_Z),'x',.20,10,.016,.05)
    if b.lod!='far':
        lbox(b,'Reducer_oil_cooler',(.35,RUN_Y+.29,OUT_Z-.08),(.30,.10,.12),blue)
        b.cyl('Reducer_breather',(.20,RUN_Y+.27,OUT_Z+.08),.025,.08,iron,n=6)
        gauge(b,'Reducer_tacho',(.35,RUN_Y,OUT_Z+.30),'z',.06,.05)
    pillow_block(b,'Output_bearing',(1.35,RUN_Y,OUT_Z),'x',.10,iron,foot_to=PLAT_TOP)
    def rotor():
        shaft(b,'Output_shaft',(.60,RUN_Y,OUT_Z),(1.82,RUN_Y,OUT_Z),.10,iron)
        b.cyl('Output_coupling',(1.90,RUN_Y,OUT_Z),.21,.20,iron,axis='x',n=lod_pick(b,16,12,8))
        if b.lod=='near': bolt_circle(b,'Coupling_bolt',(1.89,RUN_Y,OUT_Z),'x',.15,8,.03,.22)
    moving(b,'DriveRotor',(1.30,RUN_Y,OUT_Z),rotor)

def hsw_controls(b):
    # Hydraulic power unit (governor oil) and the governor/instrument cabinet on the platform's north-east.
    blk(b,'HPU_tank',.30,1.10,PLAT_TOP,1.25,-1.05,-.55,blue)
    b.cyl('HPU_motor_pump',(.62,1.37,-.80),.10,.40,iron,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('HPU_accumulator',(.98,PLAT_TOP+.40,-.40),.09,.80,iron,n=lod_pick(b,12,8,6))
    blk(b,'Governor_cabinet',1.20,1.80,PLAT_TOP,1.90,-1.05,-.75,blue)
    if b.lod!='far':
        for gx,gy in ((1.36,1.62),(1.64,1.62),(1.50,1.30)): gauge(b,'Governor_dial',(gx,gy,-.72),'z',.08,.02)
        lbox(b,'Governor_panel_strip',(1.50,1.05,-.745),(.36,.06,.01),dark)
    if b.lod=='near':
        oil=[[(.30,1.00,-.60),(-.55,1.00,-.60),(-.55,1.43,-.60),(-.55,1.43,.12),(RUN_X+.05,1.43,.16)],
             [(.30,1.10,-.60),(-.10,1.10,-.60),(-.10,1.20,.10),(-.02,1.20,.20)],
             [(.30,.95,-1.00),(RUN_X+.62,.95,-1.00),(RUN_X+.62,.90,VALVE_Z-.24)]]
        for path in oil: pipe(b,'Oil_line',path,.018,copper,bend=.06,sides=6)

def hydro_hsw(b):
    hsw_platform(b); hsw_water_path(b); hsw_runner(b); hsw_drive(b); hsw_controls(b)
    if b.lod=='near': check_hsw(b)

def check_hsw(b):
    c,u,n,Q,P=pelton_speed(); out=n/REDUCER
    assert abs(out-120)<.5,('output rpm',out)
    centre=Vector((0,RUN_Y,RUN_Z)); Pv=Vector((0,)+JET_P)
    assert abs((Pv-centre).length-PITCH_R)<1e-5 and abs((Pv-centre).dot(JET_DIR))<1e-5,'jet tangent to the pitch circle'
    tip=Vector(jet_point(NOZZLE_T[1])); tip.x=0; tip_gap=(tip-centre).length-BUCKET_R1; assert tip_gap>=.08,('nozzle tip inside bucket circle',tip_gap)
    defl=min(math.hypot(p[1]-RUN_Y,p[2]-RUN_Z) for nm,p in all_vertices(b) if nm.startswith('Deflector_plate'))
    assert defl>=BUCKET_R1+.01,('deflector inside bucket circle',defl)
    assert SLOT_X[0]+.05<=RUN_X-BUCKET_W/2 and RUN_X+BUCKET_W/2<=SLOT_X[1]-.05,'runner width in slot'
    assert PIT_Z0+.05<=RUN_Z-BUCKET_R1 and RUN_Z+BUCKET_R1<=SLOT_Z[1]-.05,'runner length in slot'
    assert RUN_Y-BUCKET_R1-TAILWATER>=.40,'runner above tailwater (ESHA)'
    lo,hi=extent(b,'Nozzle'); assert lo.y>=PLAT_TOP,('nozzle above the platform',lo.y)
    lo,hi=extent(b,'Spray_hood'); assert lo.y>=PLAT_TOP,('hood above platform',lo.y)
    # Every vertex inside the dam chamber void (turbine-local); the jet line enters from the dam's penstock.
    box=(CH_X,CH_Y,CH_Z); inb=lambda p,bx: all(bx[i][0]-1e-4<=p[i]<=bx[i][1]+1e-4 for i in range(3))
    bad=[(nm,p) for nm,p in all_vertices(b) if not (inb(p,box) or inb(p,CH_GALLERY))]
    assert not bad,('outside chamber void',bad[:4])
    lo,hi=extent(b,'Penstock_wall_flange'); assert abs(lo.z-CH_Z[0])<.02,lo
    ENGINEERING.update({'scheme_head_m':HSW_HEAD,'jet_velocity_ms':round(c,2),'jet_diameter_m':JET_D,'flow_m3s':round(Q,4),
        'bucket_speed_ms':round(u,2),'runner_rpm':round(n,1),'reducer_ratio':REDUCER,'output_rpm':round(out,2),'runner_power_kW':round(P,1),
        'coupling_power_kW':round(P*.97,1),'runner_clearance_above_tailwater_m':round(RUN_Y-BUCKET_R1-TAILWATER,3),'nozzle_tip_gap_m':round(tip_gap,3),'deflector_clearance_m':round(defl-BUCKET_R1,3),'jet_angle_deg':45,
        'moving_groups':{'DriveRotor':'rotation.x = phase','RunnerRotor':'rotation.x = %.2f*phase'%REDUCER}})
    print('HSW_ENGINEERING',json.dumps(ENGINEERING))

# ---------------------------------------------------------------- curved Dam (arch-gravity, after Hoover Dam)
S_ARC=.90; CREST_W=2.70; ABUT_W=.80
def dam_n(): return int(SPEC['footprint'][0])
def zu(x): N=dam_n(); return -2.0+S_ARC*(x/N)**2
def stations(x0,x1,step):
    n=max(1,math.ceil((x1-x0)/step-1e-9)); return [x0+(x1-x0)*i/n for i in range(n+1)]
def dam_section(x,top=CREST_Y,steps=5,spill=False):
    u=zu(x); d=u+CREST_W; toe=2.0; y_top=top-.45
    if spill:
        pts=[(u,BED_LIMIT+.04),(u,DAM_POND-.30),(u+.20,DAM_POND-.04),(u+.55,DAM_POND),(u+.95,DAM_POND-.12),(u+1.35,DAM_POND-.45)]
        z0,y0=u+1.35,DAM_POND-.45
    else:
        pts=[(u,BED_LIMIT+.04),(u,top),(d,top),(d,y_top)]; z0,y0=d,y_top
    span=y0-(BED_LIMIT+.04)
    for i in range(1,steps+1):
        t=i/steps; pts.append((z0+(toe-z0)*t**1.5,y0-span*t))
    return pts
def loft(b,name,x0,x1,step,secfn,m):
    xs=stations(x0,x1,step); rings=[[(x,y,z) for z,y in secfn(x)] for x in xs]; n=len(rings[0])
    verts=[v for r in rings for v in r]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]
    faces+=[tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+i for i in range(n))]
    return surface(b,name,verts,faces,m)
def strip(b,name,x0,x1,step,zf0,zf1,y0,y1,m):
    """Rectangular-section strip following the arc: z from zu(x)+zf0 to zu(x)+zf1."""
    return loft(b,name,x0,x1,step,lambda x:[(zu(x)+zf0,y0),(zu(x)+zf0,y1),(zu(x)+zf1,y1),(zu(x)+zf1,y0)],m)

def spill_layout():
    N=dam_n()
    if N<5: return None
    x0,x1=-N+7.2,N-1.6; length=x1-x0; count=max(1,round((length+.4)/1.8)); width=(length-.4*(count-1))/count
    bays=[(x0+i*(width+.4),x0+i*(width+.4)+width) for i in range(count)]
    return x0,x1,bays

def dam(b):
    N=dam_n(); cx=chamber_origin(N)[0]; cx0,cx1=cx-2.0,cx+2.0
    step=lod_pick(b,.5,1.0,2.0); csteps=lod_pick(b,6,4,3)
    sec=lambda x: dam_section(x,steps=csteps)
    # Abutment thrust blocks with pylons.
    for side in (-1,1):
        xa,xb=(-N,-N+ABUT_W) if side<0 else (N-ABUT_W,N)
        blk(b,'Abutment',xa,xb,BED_LIMIT+.04,CREST_Y,-1.60,2.0,refractory)
        for z0,z1 in ((-1.60,-1.20),(1.60,2.0)):
            blk(b,'Abutment_pylon',xa,xb,CREST_Y,5.55,z0,z1,refractory)
            blk(b,'Pylon_cap',max(-N,xa-.04),min(N,xb+.04),5.55,5.65,max(-2.0,z0-.04),min(2.0,z1+.04),refractory)
            b.cyl('Pylon_lamp',((xa+xb)/2,5.80,(z0+z1)/2),.13,.26,lamp,n=lod_pick(b,10,8,6))
    # Arch body west of the chamber, east of it, spillway bays and piers.
    loft(b,'Arch_body',-N+ABUT_W,cx0,step,sec,refractory)
    spill=spill_layout()
    east_start=cx1
    if spill:
        x0,x1,bays=spill
        loft(b,'Arch_body',cx1,x0,step,sec,refractory)
        edges=[x0]
        for i,(a_,c_) in enumerate(bays):
            loft(b,'Spillway_crest',a_,c_,step,lambda x: dam_section(x,steps=csteps,spill=True),refractory)
            if i<len(bays)-1: loft(b,'Spillway_pier',c_,bays[i+1][0],.4,lambda x: dam_section(x,top=CH_SOFFIT,steps=csteps),refractory)
        loft(b,'Road_bridge_deck',x0,x1,step,lambda x:[(zu(x),CH_SOFFIT),(zu(x),CREST_Y),(zu(x)+CREST_W,CREST_Y),(zu(x)+CREST_W,CH_SOFFIT)],refractory)
        east_start=x1
    loft(b,'Arch_body',east_start,N-ABUT_W,step,sec,refractory)
    dam_chamber(b,N,cx,cx0,cx1)
    dam_crest(b,N,step)
    if b.lod=='near': check_dam(b,N,cx)

def dam_chamber(b,N,cx,cx0,cx1):
    px=cx+RUN_X
    # Intake block protruding upstream (grid-aligned) with the trash-rack recess, gate slot and penstock thimble.
    rx0,rx1,ry0,ry1,rz=px-.60,px+.60,.85,2.35,-1.75
    blk(b,'Intake_block',cx0,rx0,BED_LIMIT+.04,CREST_Y,-2.0,CH_Z[0],refractory)
    blk(b,'Intake_block',rx1,cx1,BED_LIMIT+.04,CREST_Y,-2.0,CH_Z[0],refractory)
    blk(b,'Intake_block',rx0,rx1,BED_LIMIT+.04,ry0,-2.0,CH_Z[0],refractory)
    blk(b,'Intake_block',rx0,rx1,ry1,CREST_Y,-2.0,CH_Z[0],refractory)
    blk(b,'Intake_block',rx0,rx1,ry0,ry1,rz,CH_Z[0],refractory)
    b.cyl('Penstock_mouth',(px,PEN_Y,rz-.005),.20,.01,dark,axis='z',n=lod_pick(b,16,10,8))
    annulus(b,'Penstock_bellmouth',(px,PEN_Y,rz-.03),'z',.20,.30,.06,iron,n=lod_pick(b,16,10,8))
    annulus(b,'Penstock_wall_thimble',(px,PEN_Y,CH_Z[0]-.02),'z',.17,.34,.04,iron,n=lod_pick(b,16,10,8))
    count=lod_pick(b,13,7,4)
    for i in range(count):
        x=rx0+.06+(rx1-rx0-.12)*i/(count-1)
        lbar(b,'Trash_rack_bar',(x,ry0,-1.97),(x,ry1,-1.97),.014,.06,iron,side=(1,0,0))
    for y in (ry0+.03,ry1-.03): lbox(b,'Trash_rack_frame',(px,y,-1.97),(1.20,.06,.08),iron)
    for gx in (rx0+.04,rx1-.04): lbox(b,'Intake_gate_guide',(gx,(ry0+CREST_Y)/2,-1.86),(.08,CREST_Y-ry0,.10),iron)
    lbox(b,'Intake_gate_leaf_edge',(px,ry1-.06,-1.86),(1.10,.12,.08),blue)   # open gate's bottom edge in its slot
    blk(b,'Intake_hoist',px-.40,px+.40,CREST_Y+.30,CREST_Y+.85,-1.98,-1.62,blue)
    lbar(b,'Intake_gate_stem',(px,CREST_Y+.20,-1.86),(px,CREST_Y+1.05,-1.86),.06,m=iron)
    b.cyl('Intake_hoist_handwheel',(px+.43,CREST_Y+.60,-1.80),.16,.03,iron,axis='x',n=lod_pick(b,12,8,6))
    # Crest roof over the chamber, downstream portal pilasters, roof fascia; gallery door at the coupling.
    blk(b,'Chamber_roof',cx0-.35,cx1+.35,CH_SOFFIT,CREST_Y,CH_Z[0],2.0,refractory)
    for xa,xb in ((cx0-.35,cx0),(cx1,cx1+.35)): blk(b,'Portal_pilaster',xa,xb,BED_LIMIT+.04,CH_SOFFIT,1.60,2.0,refractory)
    blk(b,'Portal_fascia',cx0-.35,cx1+.35,CREST_Y-.02,CREST_Y+.30,1.80,2.0,refractory)
    lbox(b,'Gallery_door',(cx1-.006,1.05,.975),(.012,.60,.55),dark)
    for lx in (cx-1.0,cx+1.0): lbox(b,'Chamber_light',(lx,CH_SOFFIT-.02,.40),(.60,.035,.12),lamp)

def dam_crest(b,N,step):
    x0,x1=-N+.02,N-.02
    # Road with kerbs, parapet upstands on both sides, railings, lamps, contraction joints.
    strip(b,'Road_surface',x0,x1,step,.60,CREST_W-.62,CREST_Y,CREST_Y+.03,concrete)
    for zf in (.55,CREST_W-.67): strip(b,'Kerb',x0,x1,step,zf,zf+.12,CREST_Y,CREST_Y+.14,refractory)
    for zf in (.02,CREST_W-.27): strip(b,'Parapet',x0,x1,step,zf,zf+.25,CREST_Y,CREST_Y+.32,refractory)
    ptop=CREST_Y+.32; railstep=lod_pick(b,1.5,3.0,4.0)
    for zf in (.145,CREST_W-.145):
        xs=stations(x0+.1,x1-.1,railstep)
        if b.lod!='far':
            for x in xs: lbox(b,'Rail_post',(x,ptop+.39,zu(x)+zf),(.05,.78,.05),iron)
        heights=[ptop+.78,ptop+.40] if b.lod=='near' else [ptop+.78]
        fine=stations(x0+.1,x1-.1,step)
        for h in heights:
            for i in range(len(fine)-1):
                lbar(b,'Rail',(fine[i],h,zu(fine[i])+zf),(fine[i+1],h,zu(fine[i+1])+zf),.04,m=iron,side=(0,1,0))
    # Lamp standards: Art Deco-inspired square pole and globe, every 3 m downstream and every 6 m upstream, offset.
    xs=[]; x=-N+1.5
    while x<=N-1.5+1e-6: xs.append(x); x+=3.0
    spots=[(x,CREST_W-.145) for x in xs]+[(x+1.5,.145) for x in xs[::2] if x+1.5<=N-1.2]
    for xx,zf in spots:
            z=zu(xx)+zf
            lbox(b,'Lamp_pole',(xx,ptop+1.25,z),(.09,2.50,.09),iron)
            if b.lod!='far': lbox(b,'Lamp_collar',(xx,ptop+2.45,z),(.16,.08,.16),iron)
            b.cyl('Lamp_globe',(xx,ptop+2.66,z),.15,.34,lamp,n=lod_pick(b,10,8,6))
            b.cyl('Lamp_cap',(xx,ptop+2.86,z),.10,.06,iron,n=lod_pick(b,10,8,6))
    if b.lod=='near':
        spill=spill_layout(); cx=chamber_origin(N)[0]
        for k in range(1,2*N):
            x=-N+k
            if k%2: continue
            if cx-2.0-.01<x<cx+2.0+.01: continue
            if spill and spill[0]-.01<x<spill[1]+.01: continue
            u=zu(x)
            lbox(b,'Joint_upstream',(x,(TAILWATER+CREST_Y)/2,u-.008),(.04,CREST_Y-TAILWATER,.02),dark)
            lbar(b,'Joint_crest',(x,CREST_Y+.035,u+.30),(x,CREST_Y+.035,u+CREST_W-.30),.04,.004,dark,side=(1,0,0))
            pts=dam_section(x,steps=6)[3:]
            for i in range(len(pts)-1):
                (za,ya),(zb,yb)=pts[i],pts[i+1]
                if yb<TAILWATER: break
                lbar(b,'Joint_downstream',(x,ya,za+.012),(x,yb,zb+.012),.04,.02,dark,side=(1,0,0))

def check_dam(b,N,cx):
    assert zu(0)<zu(N)-.5 and zu(0)<=-1.99,'crest must bow upstream'
    assert CH_SOFFIT-0.0>=4.2,'chamber clear height'
    for x in stations(-N,N,.25):
        sec=dam_section(x); toe=sec[-1][0]; assert toe<=2.0+1e-9 and toe-(zu(x)+CREST_W)>.05,('batter',x)
    box=((cx+CH_X[0],cx+CH_X[1]),CH_Y,CH_Z)
    bad=[(nm,p) for nm,p in all_vertices(b) if inside_box(p,box)]
    assert not bad,('dam geometry inside the turbine chamber void',bad[:4])
    lo,hi=extent(b,'Penstock_wall_thimble'); assert abs((lo.x+hi.x)/2-(cx+RUN_X))<.01 and abs((lo.y+hi.y)/2-PEN_Y)<.01,(lo,hi)
    spill=spill_layout()
    ENGINEERING.update({'N':N,'arc_sagitta_m':S_ARC,'arc_radius_m':round(((N**2)+S_ARC**2)/(2*S_ARC),2),'crest_width_m':CREST_W,
        'chamber_void_dam_x':[round(cx+CH_X[0],3),round(cx+CH_X[1],3)],'chamber_clear_height_m':CH_SOFFIT,'pond_m':DAM_POND,
        'penstock_centre_dam':[round(cx+RUN_X,3),PEN_Y],'spillway_bays':[[round(a_,3),round(c_,3)] for a_,c_ in spill[2]] if spill else []})
    print('DAM_ENGINEERING',json.dumps(ENGINEERING))

# ---------------------------------------------------------------- dispatch
KIND=SPEC['id']
if KIND=='hydro_turbine':
    export_candidate(hydro_turbine,port_markers(),below_ground=[('Wet_',BED_LIMIT,(-3.0,-1.0),(-3.0,3.0))])
elif KIND=='kaplan_turbine':
    import hydro_g3_geometry
    export_candidate(lambda b: hydro_g3_geometry.build(b,globals()),port_markers(),below_ground=[('Wet_',BED_LIMIT,(-3.0,-1.0),(-3.0,3.0)),('Static',BED_LIMIT,(-3.0,-1.0),(-3.0,3.0))])
elif KIND=='hsw_turbine':
    export_candidate(hydro_hsw,port_markers(),below_ground=[('',BED_LIMIT,(-2.0,2.0),(-2.0,2.0))])
else:
    export_candidate(dam,port_markers(),below_ground=[('',BED_LIMIT,(-dam_n(),dam_n()),(-2.0,2.0))])
Path(a.output,SPEC['id']+'_engineering.json').write_text(json.dumps(ENGINEERING,indent=2))
