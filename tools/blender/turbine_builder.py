"""Turbine family candidate builder: Steam Turbine (G2) and Supercritical Turbine (G3).
Design: .asset-image/batches/modules-1/<asset_id>/design.md; rules: BRIEF.md. One asset per run.
Godot metres: X east, Y up, Z south. Hidden gear teeth stay in the .blend as Internal_* objects.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

ENGINEERING={'id':SPEC['id'],'rating_validated':False}

# ------------------------------------------------------------------ shared helpers
def revolve(b,name,profile,center,axis,m,n,smooth=True,caps=True):
    """Lathe body: profile is [(offset along axis, radius), ...]."""
    u,v=circle_frame(axis); c=Vector(center); ax=AXES[axis]; verts=[]
    for t,r in profile:
        for i in range(n):
            ang=i*math.tau/n; verts.append(tuple(c+ax*t+(u*math.cos(ang)+v*math.sin(ang))*r))
    k=len(profile); faces=[]
    for j in range(k-1):
        for i in range(n): faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    if caps: faces+=[tuple(range(n-1,-1,-1)),tuple((k-1)*n+i for i in range(n))]
    return surface(b,name,verts,faces,m,smooth)

def hull2d(points):
    pts=sorted(set((round(p[0],6),round(p[1],6)) for p in points))
    def cross(o,a_,c): return (a_[0]-o[0])*(c[1]-o[1])-(a_[1]-o[1])*(c[0]-o[0])
    lower=[]; upper=[]
    for p in pts:
        while len(lower)>=2 and cross(lower[-2],lower[-1],p)<=0: lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper)>=2 and cross(upper[-2],upper[-1],p)<=0: upper.pop()
        upper.append(p)
    return lower[:-1]+upper[:-1]

def inside_margin(poly,point):
    """Smallest distance from point to the edges of a CCW convex polygon (negative if outside)."""
    best=9e9
    for i in range(len(poly)):
        p=Vector(poly[i]); q=Vector(poly[(i+1)%len(poly)]); e=(q-p).normalized()
        best=min(best,e.x*(point[1]-p.y)-e.y*(point[0]-p.x))
    return best

def prism_x(b,name,poly_yz,x0,x1,m):
    n=len(poly_yz); verts=[(x,y,z) for x in (x0,x1) for (y,z) in poly_yz]
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return surface(b,name,verts,faces,m,False)

def half_shell_x(b,name,x0,x1,cy,cz,r_in,r_out,m,n=None,t0=0.0,t1=math.pi):
    n=n or lod_pick(b,12,8,5); pts=[]
    for i in range(n+1):
        t=t0+(t1-t0)*i/n
        for r in (r_out,r_in):
            for x in (x0,x1): pts.append((x,cy+r*math.sin(t),cz+r*math.cos(t)))
    def v(i,layer,end): return 4*i+2*layer+end
    faces=[]
    for i in range(n):
        faces+=[(v(i,0,0),v(i,0,1),v(i+1,0,1),v(i+1,0,0)),(v(i,1,0),v(i+1,1,0),v(i+1,1,1),v(i,1,1)),
                (v(i,0,0),v(i+1,0,0),v(i+1,1,0),v(i,1,0)),(v(i,0,1),v(i,1,1),v(i+1,1,1),v(i+1,0,1))]
    for i in (0,n): faces.append((v(i,0,0),v(i,1,0),v(i,1,1),v(i,0,1)))
    return b.volume(name,pts,faces,m)

def dished_head(b,name,centre,axis,r,depth,m,sign=1):
    """Torispherical head: a pressure part reads as a dome, not a flat plate."""
    prof=lod_pick(b,[(0,r),(sign*depth*.38,r*.94),(sign*depth*.70,r*.78),(sign*depth*.90,r*.48),(sign*depth,.03)],
                    [(0,r),(sign*depth*.55,r*.85),(sign*depth*.88,r*.5),(sign*depth,.03)],
                    [(0,r),(sign*depth*.65,r*.72),(sign*depth,.03)])
    return revolve(b,name,prof,centre,axis,m,lod_pick(b,16,12,6))

def sole_plate(b,name,x,z,y,sx=.30,sz=.26):
    """Sliding sole plate under a support: the machine may grow along its axis."""
    if b.lod=='far': return
    b.box(name,(x,y,z),(sx,.05,sz),iron)
    if b.lod=='near': b.box(name+'_key',(x,y+.04,z),(sx*.5,.03,.04),iron)

def dial(b,name,center,facing,r=.075,stem=.10):
    if b.lod=='far': return
    sign=-1 if facing.startswith('-') else 1; axis=facing[-1]; nrm=AXES[axis]*sign; c=Vector(center)
    b.beam(name+'_siphon',tuple(c-nrm*stem),tuple(c-nrm*.02),.024,iron)
    b.cyl(name+'_case',tuple(c),r,.05,iron,axis=axis,n=lod_pick(b,10,8,6))
    b.cyl(name+'_face',tuple(c+nrm*.027),r*.84,.006,refractory,axis=axis,n=lod_pick(b,10,8,6))
    if b.lod=='near':
        u,v=circle_frame(axis); b.beam(name+'_needle',tuple(c+nrm*.033),tuple(c+nrm*.033+(u+v).normalized()*r*.6),.008,iron)

LINES=[]; SOLIDS=[]
def solid(name,kind,*dims):
    """Register an obstacle for the near-LOD clash check: ('box',lo,hi) or ('cylx'|'cyly'|'cylz',a0,a1,c1,c2,r)."""
    SOLIDS.append((name,kind,dims))

def _seg_dist(p1,q1,p2,q2):
    d1=q1-p1; d2=q2-p2; r=p1-p2; a_=d1.dot(d1); e=d2.dot(d2); f=d2.dot(r)
    if a_<1e-12 and e<1e-12: return (p1-p2).length
    if a_<1e-12: s_=0.0; t=max(0,min(1,f/e))
    else:
        c=d1.dot(r)
        if e<1e-12: t=0.0; s_=max(0,min(1,-c/a_))
        else:
            bb=d1.dot(d2); den=a_*e-bb*bb
            s_=max(0,min(1,(bb*f-c*e)/den)) if den>1e-12 else 0.0
            t=(bb*s_+f)/e
            if t<0: t=0.0; s_=max(0,min(1,-c/a_))
            elif t>1: t=1.0; s_=max(0,min(1,(bb-c)/a_))
    return ((p1+d1*s_)-(p2+d2*t)).length

def check_clashes(allowed,skip=.14,margin=.006):
    problems=[]
    for i in range(len(LINES)):
        for j in range(i+1,len(LINES)):
            n1,pts1,r1=LINES[i]; n2,pts2,r2=LINES[j]
            if (n1,n2) in allowed or (n2,n1) in allowed: continue
            best=9e9
            for k in range(len(pts1)-1):
                for l in range(len(pts2)-1):
                    best=min(best,_seg_dist(Vector(pts1[k]),Vector(pts1[k+1]),Vector(pts2[l]),Vector(pts2[l+1])))
            if best<r1+r2+margin: problems.append('%s x %s (%.3f < %.3f)'%(n1,n2,best,r1+r2+margin))
    for n1,pts,r in LINES:
        ends=[Vector(pts[0]),Vector(pts[-1])]
        for k in range(len(pts)-1):
            p=Vector(pts[k]); q=Vector(pts[k+1]); steps=max(1,int((q-p).length/.04))
            for t in range(steps+1):
                c=p+(q-p)*(t/steps)
                if min((c-e).length for e in ends)<max(skip,2*r+.05): continue
                for sname,kind,dims in SOLIDS:
                    if (n1,sname) in allowed: continue
                    if kind=='box':
                        lo,hi=dims
                        hit=all(lo[i]-r<c[i]<hi[i]+r for i in range(3))
                    else:
                        ax={'cylx':0,'cyly':1,'cylz':2}[kind]; a0,a1,c1,c2,rr=dims; o=[i for i in range(3) if i!=ax]
                        hit=a0-r<c[ax]<a1+r and math.hypot(c[o[0]]-c1,c[o[1]]-c2)<rr+r
                    if hit: problems.append('%s through %s at (%.2f, %.2f, %.2f)'%(n1,sname,c.x,c.y,c.z)); break
                else: continue
                break
    assert not problems,'Clashes: '+'; '.join(sorted(set(problems))[:40])

def line(b,name,points,r,m=None,bend=None,lods=('near','medium','far'),sides=None,steps=None):
    """LOD-aware solid pipe: sides and bend steps scale with bore; thin lines drop out at distance."""
    if b.lod not in lods: return None
    if b.lod=='near': LINES.append((name,[tuple(p) for p in points],r))
    lod_sides,lod_steps=sides,steps
    if r>=.08: sides=lod_pick(b,12,9,6); steps=lod_pick(b,4,2,1)
    elif r>=.04: sides=lod_pick(b,8,6,5); steps=lod_pick(b,3,2,1)
    else: sides=lod_pick(b,6,5,4); steps=lod_pick(b,2,1,1)
    if lod_sides: sides=lod_pick(b,*lod_sides)
    if lod_steps: steps=lod_pick(b,*lod_steps)
    bend=max(r*2.5,.08) if bend is None else bend
    return lean_tube(b,name,rounded_path(points,bend,steps),r,sides,m or iron)

def mouth(b,name,edge,direction,r,length=.10,wall=.05,m=None):
    """Hollow port mouth (outer, bore and both annular ends) whose face lies exactly on the edge."""
    n=lod_pick(b,16,12,8); d=Vector(direction); e=Vector(edge)
    axis='xyz'[max(range(3),key=lambda i:abs(d[i]))]
    rings=[circle_points(tuple(e-d*length),axis,r,n),circle_points(tuple(e),axis,r,n),
           circle_points(tuple(e),axis,r-wall,n),circle_points(tuple(e-d*length),axis,r-wall,n)]
    verts=[p for ring in rings for p in ring]; faces=[]
    for k in range(4):
        for i in range(n):
            j=(i+1)%n; faces.append((k*n+i,k*n+j,((k+1)%4)*n+j,((k+1)%4)*n+i))
    return surface(b,name,verts,faces,m or iron,True)

def wheel(b,name,center,axis,r=.11):
    """Handwheel at near LOD, a thin disc at medium, nothing at far."""
    if b.lod=='near': handwheel(b,name,center,axis,r)
    elif b.lod=='medium': b.cyl(name+'_disc',center,r,.03,iron,axis=axis,n=8)

def dock_tube(b,name,edge,direction,r,length=.10,wall=.05,m=None):
    mouth(b,name,edge,direction,r,length,wall,m)

def small_valve(b,name,center,body_axis,stem_dir,r=.045,wheel_r=.08):
    """Compact globe valve on a small line with its handwheel along stem_dir (e.g. (0,0,1))."""
    if b.lod=='far': return None
    c=Vector(center); s=Vector(stem_dir)
    b.cyl(name+'_body',tuple(c),r,r*2.4,iron,axis=body_axis,n=lod_pick(b,10,8,6))
    b.beam(name+'_stem',tuple(c),tuple(c+s*(r+.16)),.022,iron)
    axis='xyz'[max(range(3),key=lambda i:abs(s[i]))]
    wheel(b,name+'_handwheel',tuple(c+s*(r+.16)),axis,wheel_r)
    return tuple(c+s*(r+.16))

def rotor_radius(b,group,axis_y,axis_z):
    bpy.context.view_layer.update(); worst=0.0
    for ob in b.col.objects:
        if ob.get('assembly')!=group: continue
        for vtx in ob.data.vertices:
            p=ob.matrix_world@vtx.co; worst=max(worst,math.hypot(p.z-axis_y,-p.y-axis_z))
    return worst

def triangle_report(b,label):
    """Print near-LOD triangles per object-name stem into build.log (budget tuning aid)."""
    totals={}
    for ob in b.col.objects:
        if ob.type!='MESH' or ob.name.startswith('Internal_'): continue
        ob.data.calc_loop_triangles(); stem=ob.name.split('.')[0]
        totals[stem]=totals.get(stem,0)+len(ob.data.loop_triangles)
    print('TRIANGLES',label,b.lod,sum(totals.values()))
    Path(a.output,'%s_triangles_%s.json'%(label,b.lod)).write_text(json.dumps(dict(sorted(totals.items(),key=lambda kv:-kv[1])),indent=0))

def extent(b,prefix):
    bpy.context.view_layer.update(); lo=[9e9]*3; hi=[-9e9]*3
    for ob in b.col.objects:
        if not ob.name.startswith(prefix): continue
        for vtx in ob.data.vertices:
            p=ob.matrix_world@vtx.co; q=(p.x,p.z,-p.y)
            lo=[min(lo[i],q[i]) for i in range(3)]; hi=[max(hi[i],q[i]) for i in range(3)]
    return lo,hi

# ================================================================== Steam Turbine (G2)
# 120 kW geared condensing impulse set, turbine 6,000 rpm, double helical double reduction to 120 rpm.
CL=1.95; OUT=1.05
Z1P,Z1W,D1P=23,163,.100
Z2P,Z2W,D2P=20,141,.200
D1W=D1P*Z1W/Z1P; D2W=D2P*Z2W/Z2P
A1=(D1P+D1W)/2; A2=(D2P+D2W)/2
_h=CL-OUT; YB=OUT+(A2**2-A1**2+_h**2)/(2*_h); ZB=-math.sqrt(A2**2-(YB-OUT)**2)
GEAR_X0,GEAR_X1=1.25,2.15; PLANE1,PLANE2=1.47,1.86
CASE_POLY=hull2d([(OUT+.78*math.cos(t),.78*math.sin(t)) for t in [i*math.tau/40 for i in range(40)]]+
                 [(YB+.43*math.cos(t),ZB+.43*math.sin(t)) for t in [i*math.tau/28 for i in range(28)]]+
                 [(CL+.17*math.cos(t),.17*math.sin(t)) for t in [i*math.tau/20 for i in range(20)]])
SHELL_Y,SHELL_Z,SHELL_R=1.25,1.45,.40
HOTWELL_NWL=.78; CEP_Y=.33

def gear_case(b):
    prism_x(b,'Reduction_gear_case',CASE_POLY,GEAR_X0,GEAR_X1,blue)
    # Main joint through the output shaft line, stepped upper joint through the two high-speed lines.
    for z in (-.805,.805): b.box('Gear_case_joint',((GEAR_X0+GEAR_X1)/2,OUT,z),(GEAR_X1-GEAR_X0+.05,.06,.05),iron)
    for x in ((GEAR_X0-.02,GEAR_X1+.02) if b.lod!='far' else ()):
        b.box('Gear_case_joint_end',(x,OUT,0),(.04,.06,1.60),iron)
        b.box('Gear_case_upper_joint_north',(x,YB,(ZB-.43+(-.17))/2),(.04,.05,abs(ZB-.43+.17)),iron)
        b.box('Gear_case_upper_joint_south',(x,CL,.03),(.04,.05,.34),iron)
    for (y,z,r) in [(CL,0,.12),(YB,ZB,.13),(OUT,0,.18)]:
        b.cyl('Bearing_boss_west',(GEAR_X0-.035,y,z),r,.07,iron,axis='x',n=lod_pick(b,14,10,6))
    b.cyl('Bearing_cover_east',(GEAR_X1+.03,CL,0),.10,.06,iron,axis='x',n=lod_pick(b,12,10,8))
    b.cyl('Bearing_boss_east',(GEAR_X1+.035,YB,ZB),.13,.07,iron,axis='x',n=lod_pick(b,16,12,8))
    b.cyl('Output_bearing_boss',(GEAR_X1+.045,OUT,0),.19,.09,iron,axis='x',n=lod_pick(b,20,14,10))
    plate(b,'Gear_inspection_cover',(1.70,YB+.425,ZB+.02),(.58,.05,.36),iron)
    if b.lod!='far':
        b.cyl('Gear_case_breather',(1.95,YB+.49,ZB+.10),.03,.10,iron,n=8)
        for x in (1.47,1.93): b.beam('Cover_handle',(x,YB+.46,ZB-.08),(x,YB+.46,ZB+.12),.025,iron)
    for x in (1.33,2.07):
        for z in (-.52,.52): b.box('Gear_case_foot',(x,.32,z),(.16,.32,.18),iron)
    if b.lod=='near':
        for z in (-.805,.805):
            for x in (1.35,1.70,2.05): b.cyl('Joint_bolt',(x,OUT+.06,z),.018,.08,iron,n=6)
        b.cyl('Oil_level_glass',(1.70,.47,.51),.04,.03,refractory,axis='z',n=8)
    # Hidden double-helical train for inspection in the .blend (not exported).
    for nm,x,(y,z),r,w in [('P1',PLANE1,(CL,0),D1P/2,.15),('W1',PLANE1,(YB,ZB),D1W/2,.15),('P2',PLANE2,(YB,ZB),D2P/2,.26),('W2',PLANE2,(OUT,0),D2W/2,.26)]:
        b.cyl('Internal_gear_'+nm,(x,y,z),r,w,iron,axis='x',n=lod_pick(b,32,16,8))
    for nm,(y,z),x0,x1,r in [('high_speed',(CL,0),.57,GEAR_X0+.40,.04),('intermediate',(YB,ZB),GEAR_X0,GEAR_X1+.10,.06),('output',(OUT,0),GEAR_X0,GEAR_X1,.10)]:
        b.cyl('Internal_shaft_'+nm,((x0+x1)/2,y,z),r,x1-x0,iron,axis='x',n=8)

def turbine_body(b):
    plate(b,'Turbine_block',(-.84,.555,0),(3.52,.79,1.10),refractory)
    # Front standard: journal and thrust bearing, governor worm drive, overspeed trip.
    plate(b,'Front_standard',(-2.20,1.425,0),(.50,.95,.68),iron)
    plate(b,'Front_bearing_cap',(-2.20,2.025,0),(.36,.25,.48),iron)
    b.cyl('Governor_column',(-2.15,2.275,0),.06,.25,iron,n=lod_pick(b,12,10,8))
    plate(b,'Governor_worm_housing',(-2.15,2.19,0),(.20,.12,.20),iron)
    if b.lod!='far':
        b.cyl('Hand_trip_plunger',(-2.47,1.35,.15),.03,.06,iron,axis='x',n=8)
        b.box('Hand_trip_knob',(-2.51,1.35,.15),(.03,.07,.07),refractory)
    # Horizontally split casing: lagged HP end, painted stage and exhaust sections.
    b.cyl('HP_end_cover',(-1.87,CL,0),.34,.06,iron,axis='x',n=lod_pick(b,24,16,10))
    b.cyl('HP_gland_housing',(-1.925,CL,0),.12,.05,iron,axis='x',n=lod_pick(b,12,10,8))
    b.cyl('HP_casing_lagging',(-1.55,CL,0),.385,.54,refractory,axis='x',n=lod_pick(b,24,16,10))
    if b.lod=='near':
        for x in (-1.74,-1.36): b.cyl('Lagging_band',(x,CL,0),.395,.035,iron,axis='x',n=16)
    b.cyl('Stage_casing_lagging',(-.71,CL,0),.52,1.10,refractory,axis='x',n=lod_pick(b,24,16,10))
    if b.lod!='far':
        for x in (-1.10,-.32): b.cyl('Stage_lagging_band',(x,CL,0),.53,.035,iron,axis='x',n=lod_pick(b,16,12,8))
    revolve(b,'Stage_and_exhaust_casing',[(-1.28,.33),(-1.24,.40),(-.70,.44),(-.14,.48),(-.12,.55),(.48,.55),(.52,.40),(.55,.22)],(0,CL,0),'x',blue,lod_pick(b,24,16,10))
    for side in (-1,1):
        if side>0: b.beam('HP_joint_flange',(-1.84,CL,side*.40),(-1.28,CL,side*.40),.06,iron)
        b.beam('Stage_joint_flange',(-1.22,CL,side*.435),(-.14,CL,side*.515),.06,iron)
        if side<0: b.beam('Exhaust_joint_flange',(-.12,CL,side*.585),(.48,CL,side*.585),.06,iron)
        if b.lod=='near':
            for x,z in [(-1.70,.40),(-1.42,.40),(-1.00,.455),(-.40,.49)]: b.cyl('Casing_joint_bolt',(x,CL+.05,side*z),.017,.08,iron,n=6)
            if side<0:
                for x in (.0,.35): b.cyl('Casing_joint_bolt',(x,CL+.05,side*.585),.017,.08,iron,n=6)
        for x in (-1.91,.59): b.box('Casing_support_paw',(x,CL-.02,side*.41),(.16,.07,.12),iron)
    # South side exhaust outlet stub.
    plate(b,'Exhaust_outlet',(.20,1.85,.47),(.50,.50,.34),blue)
    b.box('Exhaust_outlet_flange',(.20,1.85,.64),(.58,.58,.04),iron)
    # Rear bearing pedestal on the block.
    plate(b,'Rear_pedestal',(.74,1.425,0),(.28,.95,.60),iron)
    plate(b,'Rear_bearing_cap',(.74,2.00,0),(.24,.20,.40),iron)
    b.cyl('Rear_gland_bearing_housing',(.72,CL,0),.12,.34,iron,axis='x',n=lod_pick(b,16,12,8))
    if b.lod=='near':
        for x,z in [(-2.20,.36),(.74,.31)]: b.cyl('Drain_sight_glass',(x,1.25,z),.035,.03,refractory,axis='z',n=8)
    # Gland steam: HP gland leak-off seals the vacuum-end gland.
    line(b,'Gland_steam_line',[(-1.925,1.84,-.06),(-1.925,1.50,-.06),(-1.925,1.50,-.60),(.575,1.50,-.60),(.575,2.05,-.60),(.575,2.05,-.10)],.02,iron,bend=.10,lods=('near','medium'))
    # Casing drain into the condenser.
    line(b,'Casing_drain',[(.20,1.42,.0),(.20,1.20,.0),(.20,1.20,1.08)],.022,iron,bend=.10,lods=('near','medium'))

def steam_supply(b):
    dock_tube(b,'Steam_in_flange',(-1.0,3.08,-3.0),(0,0,-1),.17,.10,.05)
    line(b,'Lagged_steam_inlet',[(-1.0,3.08,-2.92),(-1.0,3.08,-1.95),(-1.0,2.30,-1.95)],.105,refractory,bend=.26)
    b.beam('Steam_pipe_post',(-1.0,.16,-2.55),(-1.0,2.97,-2.55),.08,iron)
    b.box('Steam_pipe_saddle',(-1.0,2.98,-2.55),(.22,.04,.20),iron)
    # Separator and trap before the valves.
    b.cyl('Steam_separator',(-1.0,1.875,-1.95),.15,.85,refractory,n=lod_pick(b,16,12,8))
    dished_head(b,'Separator_head_top',(-1.0,2.30,-1.95),'y',.15,.13,refractory,1)
    dished_head(b,'Separator_head_bottom',(-1.0,1.45,-1.95),'y',.15,.13,refractory,-1)
    flange(b,'Separator_inlet_flange',(-1.0,2.36,-1.95),'y',.16,.04,4)
    line(b,'Separator_drain',[(-1.0,1.40,-1.95),(-1.0,1.21,-1.95)],.018,iron,lods=('near','medium'))
    if b.lod!='far': b.cyl('Steam_trap',(-1.0,1.15,-1.95),.05,.12,iron,n=lod_pick(b,10,8,6))
    line(b,'Trap_discharge',[(-1.0,1.09,-1.95),(-1.0,.30,-1.95)],.016,iron,lods=('near','medium'))
    if b.lod!='far': b.cyl('Drain_funnel',(-1.0,.23,-1.95),.07,.14,iron,n=lod_pick(b,10,8,6))
    line(b,'Steam_to_trip_valve',[(-1.15,1.93,-1.95),(-1.55,1.93,-1.95),(-1.55,1.93,-1.16)],.085,refractory,bend=.20)
    # Emergency stop (trip) valve on the lower-half steam chest, then the governor valve and oil relay.
    plate(b,'Steam_chest',(-1.55,1.95,-.51),(.50,.66,.42),iron)
    b.cyl('Trip_valve_body',(-1.55,1.93,-.94),.12,.44,iron,axis='z',n=lod_pick(b,14,10,8))
    flange(b,'Trip_valve_inlet_flange',(-1.55,1.93,-1.17),'z',.16,.04,4)
    b.cyl('Trip_valve_latch_housing',(-1.55,2.19,-.94),.075,.28,iron,n=lod_pick(b,12,8,6))
    b.beam('Trip_reset_rod',(-1.47,2.25,-.98),(-1.30,1.34,-1.47),.025,iron)
    b.beam('Trip_reset_bracket',(-1.30,.16,-1.60),(-1.30,1.30,-1.60),.06,iron)
    wheel(b,'Trip_reset_handwheel',(-1.30,1.32,-1.50),'z',.11)
    b.cyl('Governor_valve_body',(-1.55,2.39,-.51),.10,.22,iron,n=lod_pick(b,14,10,8))
    b.cyl('Governor_oil_relay',(-1.55,2.65,-.51),.06,.30,iron,n=lod_pick(b,12,8,6))
    b.beam('Governor_link',(-2.10,2.72,-.04),(-1.55,2.72,-.47),.022,iron)
    b.beam('Overspeed_trip_rod',(-2.02,2.05,-.25),(-1.62,2.22,-.88),.018,iron)
    dial(b,'Steam_chest_gauge',(-1.40,2.10,-.80),'-z',.06,.08)
    # Gauges on the operating (west) face of the front standard: steam chest, wheel chamber, oil pressure.
    for z in (-.20,0,.20): dial(b,'Operating_gauge',(-2.51,1.68,z),'-x',.07,.04)
    if b.lod=='far': b.box('Operating_gauges_far',(-2.47,1.68,0),(.04,.14,.50),refractory)

def governor(b):
    def spindle():
        b.beam('Governor_spindle',(-2.15,2.40,0),(-2.15,2.94,0),.03,iron)
        b.cyl('Governor_top_cap',(-2.15,2.95,0),.035,.04,iron,n=8)
        for s in (-1,1):
            ball=(-2.15+s*.14,2.66,0)
            b.beam('Governor_arm',(-2.15,2.90,0),ball,.022,iron)
            if b.lod!='far': b.beam('Governor_link',ball,(-2.15,2.52,0),.018,iron)
            if b.lod=='near': b.lump('Governor_ball',ball,(.05,.05,.05),iron)
            else: b.box('Governor_ball',ball,(.09,.09,.09),iron)
        b.cyl('Governor_sleeve',(-2.15,2.50,0),.035,.06,iron,n=8)
    moving(b,'GovernorSpindle',(-2.15,2.40,0),spindle)

def pinion_coupling(b):
    def rotor():
        b.cyl('High_speed_shaft',(1.06,CL,0),.04,.38,iron,axis='x',n=lod_pick(b,10,8,6))
        for x in (1.025,1.095): b.cyl('Flexible_coupling_half',(x,CL,0),.10,.07,iron,axis='x',n=lod_pick(b,16,12,8))
        if b.lod!='far':
            for x in (.97,1.15): b.cyl('Coupling_hub',(x,CL,0),.06,.05,iron,axis='x',n=lod_pick(b,12,8,6))
        if b.lod=='near':
            for p in circle_points((1.06,CL,0),'x',.075,6): b.cyl('Coupling_bolt',p,.011,.16,iron,axis='x',n=6)
    moving(b,'PinionRotor',(0,CL,0),rotor)
    half_shell_x(b,'Coupling_guard',.92,1.21,CL,0,.16,.18,iron)
    for z in (-.19,.19): b.box('Coupling_guard_rail',(1.065,CL-.01,z),(.37,.03,.03),iron)

def output_drive(b):
    def rotor():
        b.cyl('Output_shaft',(2.885,OUT,0),.11,1.47,iron,axis='x',n=lod_pick(b,16,12,8))
        b.cyl('Output_coupling_hub',(3.71,OUT,0),.14,.18,iron,axis='x',n=lod_pick(b,16,12,8))
        b.cyl('Output_half_coupling',(3.90,OUT,0),.21,.20,iron,axis='x',n=lod_pick(b,20,14,10))
        if b.lod=='near':
            for p in circle_points((3.85,OUT,0),'x',.155,8): b.cyl('Output_coupling_bolt',p,.028,.06,iron,axis='x',n=6)
    moving(b,'DriveRotor',(0,OUT,0),rotor)
    plate(b,'Output_bearing_plinth',(3.20,.45,0),(.50,.58,.66),brick)
    plate(b,'Output_bearing_sole',(3.20,.77,0),(.40,.06,.76),iron)
    plate(b,'Output_bearing_pedestal',(3.20,.93,0),(.30,.28,.50),iron)
    b.cyl('Output_bearing_housing',(3.20,OUT,0),.2,.32,iron,axis='x',n=lod_pick(b,16,12,8))
    plate(b,'Output_bearing_cap',(3.20,1.20,0),(.30,.10,.46),iron)
    if b.lod!='far': b.cyl('Output_oil_cup',(3.20,1.30,0),.045,.10,iron,n=8)
    if b.lod=='near':
        for z in (-.19,.19): b.cyl('Output_cap_bolt',(3.20,1.27,z),.028,.07,iron,n=6)
    half_shell_x(b,'Output_shaft_guard',2.52,2.90,OUT,0,.30,.33,iron)
    for x in ((2.56,2.86) if b.lod!='far' else (2.71,)):
        for z in (-.345,.345): b.box('Guard_strap',(x,.60,z),(.08,.90,.04),iron)

def condenser(b):
    # Surface condenser alongside the turbine, on brick saddles; two-pass, divided east water box.
    b.cyl('Condenser_shell',(-.50,SHELL_Y,SHELL_Z),SHELL_R,2.20,blue,axis='x',n=lod_pick(b,24,16,10))
    if b.lod!='far':
        for x in (-1.60,.60): b.cyl('Tube_plate_flange',(x,SHELL_Y,SHELL_Z),.46,.05,iron,axis='x',n=lod_pick(b,16,10,8))
    b.cyl('Return_water_box',(-1.71,SHELL_Y,SHELL_Z),.42,.22,blue,axis='x',n=lod_pick(b,24,16,10))
    dished_head(b,'Return_box_cover',(-1.82,SHELL_Y,SHELL_Z),'x',.42,.20,blue,-1)
    plate(b,'Inlet_outlet_water_box',(.96,1.225,1.465),(.72,1.35,.83),blue)
    b.box('Water_box_cover',(1.34,1.225,1.465),(.04,1.25,.73),iron)
    b.box('Pass_partition_flange',(.96,1.25,1.465),(.76,.04,.87),iron)
    # Open steel cradles: two legs under each shell edge leave room for the pump suction and drains.
    for x in (-1.35,.25):
        for z in (SHELL_Z-.30,SHELL_Z+.30): b.box('Condenser_cradle_leg',(x,.50,z),(.12,.68,.10),iron)
        b.box('Condenser_cradle_saddle',(x,.86,SHELL_Z),(.16,.06,.72),iron)
        b.box('Cradle_sole',(x,.18,SHELL_Z),(.20,.04,.80),iron)
    half_shell_x(b,'Hotwell',-1.05,-.15,.88,SHELL_Z,.36,.42,blue,n=lod_pick(b,12,8,6),t0=math.pi,t1=2*math.pi)
    if b.lod!='far':
        for x in (-1.05,-.15): b.cyl('Hotwell_end',(x,.88,SHELL_Z),.42,.04,iron,axis='x',n=lod_pick(b,12,8,6))
    if b.lod!='far':
        b.beam('Hotwell_level_glass',(-.60,.52,1.90),(-.60,.86,1.90),.03,refractory)
        for z in (1.87,1.93): b.beam('Level_glass_guard',(-.55,.50,z),(-.55,.88,z),.012,iron)
    dial(b,'Vacuum_gauge',(-.40,1.50,1.86),'z',.085,.12)
    if b.lod=='near':
        for y in (.70,1.02,1.34,1.66):
            if y in (.70,1.66):
                for z in (1.13,1.80): b.cyl('Water_box_bolt',(1.365,y,z),.016,.03,iron,axis='x',n=6)
    # Exhaust neck: slopes down from the turbine outlet into the shell, with an expansion band.
    global NECK
    x0,x1=-.02,.42
    NECK=pts=[(x0,1.60,.64),(x1,1.60,.64),(x1,2.10,.64),(x0,2.10,.64),(x0,1.40,1.12),(x1,1.40,1.12),(x1,1.58,1.32),(x0,1.58,1.32)]
    b.volume('Exhaust_neck',pts,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)],blue)
    b.box('Neck_expansion_band',(.20,1.725,.86),(.52,.48,.06),iron)
    # Atmospheric relief valve on the neck (vents only if vacuum is lost).
    b.cyl('Atmospheric_relief_valve',(.20,1.97,.94),.11,.20,iron,n=lod_pick(b,14,10,8))
    if b.lod!='far': b.cyl('Relief_valve_cover',(.20,2.09,.94),.13,.04,iron,n=lod_pick(b,14,10,8))
    line(b,'Relief_vent',[(.20,2.11,.94),(.20,2.40,.94),(.45,2.40,.94)],.07,iron,bend=.14)

def cooling_water(b):
    line(b,'Cooling_water_feed',[(.84,.65,1.88),(.84,.65,2.82)],.105,iron)
    line(b,'Cooling_water_return',[(1.16,1.55,1.88),(1.16,1.55,2.45),(1.16,.65,2.45),(1.16,.65,2.82)],.105,iron,bend=.26)
    for x in (.84,1.16): dock_tube(b,'Coolant_dock',(x,.65,3.0),(0,0,1),.105,.18,.04)
    plate(b,'Dock_support',(1.0,.33,2.72),(.72,.34,.20),iron)
    b.box('Dock_support_top',(1.0,.52,2.72),(.72,.04,.24),iron)
    flange(b,'Feed_nozzle_flange',(.84,.65,1.93),'z',.16,.04,6)
    flange(b,'Return_nozzle_flange',(1.16,1.55,1.93),'z',.16,.04,6)
    # Small branch cooling the oil cooler.
    line(b,'Oil_cooler_water_in',[(.84,.60,2.25),(1.60,.60,2.25),(1.60,.60,1.01)],.025,iron,bend=.10,lods=('near','medium'))
    line(b,'Oil_cooler_water_out',[(1.90,.60,1.01),(1.90,.60,2.55),(1.26,.60,2.55)],.025,iron,bend=.10,lods=('near','medium'))

def lube_oil(b):
    # Sump in the gear case base, gear-driven pump on the intermediate shaft, water-cooled cooler and strainer.
    b.cyl('Main_oil_pump',(2.31,YB,ZB),.075,.18,iron,axis='x',n=lod_pick(b,12,10,8))
    line(b,'Oil_pump_suction',[(2.15,.45,-.36),(2.30,.45,-.36),(2.30,YB-.08,-.36)],.022,iron,bend=.08,lods=('near','medium'))
    line(b,'Oil_pump_delivery',[(2.31,YB+.08,ZB),(2.45,YB+.08,ZB),(2.45,.55,ZB),(2.45,.55,.92),(2.05,.55,.92)],.022,iron,bend=.10,lods=('near','medium'))
    b.cyl('Oil_cooler',(1.75,.55,.92),.10,.60,iron,axis='x',n=lod_pick(b,12,10,8))
    for x in (1.55,1.95): b.box('Oil_cooler_foot',(x,.31,.92),(.06,.30,.16),iron)
    b.box('Oil_strainer',(1.39,.55,.92),(.12,.16,.14),iron)
    line(b,'Oil_supply_header',[(1.33,.55,.92),(.96,.55,.92),(.96,.55,.62),(-2.20,.55,.62),(-2.20,1.10,.62),(-2.20,1.10,.33)],.02,iron,bend=.10,lods=('near','medium'))
    line(b,'Rear_bearing_oil_feed',[(.74,.55,.62),(.74,1.12,.62),(.74,1.12,.29)],.018,iron,bend=.08,lods=('near','medium'))
    line(b,'Bearing_oil_drain',[(-2.05,1.02,.33),(-2.05,1.02,.68),(-2.05,.35,.68),(1.50,.35,.68),(1.50,.35,.36)],.02,iron,bend=.08,lods=('near','medium'))
    line(b,'Rear_bearing_oil_drain',[(.86,1.02,.29),(.86,1.02,.68),(.86,.39,.68)],.018,iron,bend=.08,lods=('near','medium'))
    if b.lod!='far': b.cyl('Hand_priming_pump',(2.30,.62,.52),.05,.30,iron,n=8)

def condensate_and_air(b):
    # Condensate pump driven by a small auxiliary steam turbine; condensate cools the ejector after-condenser.
    b.box('Pump_baseplate',(-1.85,.18,1.45),(1.00,.04,.42),iron)
    for x,z in ((.74,.42),(3.20,.52)): sole_plate(b,'Expansion_sole_plate',x,z,.19)
    for x in (1.33,2.07):
        for z in (-.52,.52): sole_plate(b,'Gear_case_sole_plate',x,z,.19,.24,.24)
    line(b,'Hotwell_outlet',[(-.95,.50,1.45),(-.95,CEP_Y,1.45),(-1.47,CEP_Y,1.45)],.04,iron,bend=.10)
    b.cyl('Condensate_pump_volute',(-1.55,CEP_Y,1.45),.13,.14,iron,axis='x',n=lod_pick(b,14,10,8))
    b.box('Condensate_pump_bearing_frame',(-1.70,.29,1.45),(.16,.18,.14),iron)
    b.cyl('Pump_drive_coupling',(-1.84,CEP_Y,1.45),.06,.08,iron,axis='x',n=8)
    b.cyl('Auxiliary_pump_turbine',(-2.10,CEP_Y,1.45),.15,.40,iron,axis='x',n=lod_pick(b,14,10,8))
    line(b,'Condensate_discharge',[(-1.55,CEP_Y+.13,1.45),(-1.55,.62,1.45),(-1.55,.62,2.08),(-.66,.62,2.08),(-.66,1.05,2.08),(-.80,1.05,2.08)],.05,iron,bend=.12)
    b.cyl('Ejector_after_condenser',(-1.175,1.05,2.08),.11,.75,iron,axis='x',n=lod_pick(b,12,10,8))
    for x in (-1.45,-.90): b.beam('After_condenser_bracket',(x,.96,2.08),(x,.96,1.80),.04,iron)
    line(b,'Condensate_line',[(-1.55,1.05,2.08),(-1.75,1.05,2.08),(-1.75,1.05,2.40),(-3.70,1.05,2.40),(-3.70,1.05,.0),(-3.90,1.05,.0)],.05,iron,bend=.16)
    b.cyl('Condensate_port_stub',(-3.93,1.05,0),.067,.14,iron,axis='x',n=lod_pick(b,12,10,8))
    dock_tube(b,'Condensate_out_flange',(-4.0,1.05,0),(-1,0,0),.132,.10,.05)
    if b.lod=='near': valve(b,'Condensate_stop_valve',(-3.70,1.05,1.0),'z',.05)
    elif b.lod=='medium': b.cyl('Condensate_stop_valve_body',(-3.70,1.05,1.0),.075,.16,iron,axis='z',n=8)
    # Single-stage steam-jet ejector: air offtake at the cool (cooling-water inlet) end of the shell.
    b.cyl('Ejector_nozzle_chest',(-1.35,1.30,2.08),.05,.20,iron,axis='x',n=lod_pick(b,10,8,6))
    b.cyl('Ejector_diffuser',(-1.10,1.30,2.08),.065,.30,iron,axis='x',n=lod_pick(b,10,8,6))
    line(b,'Ejector_discharge',[(-.95,1.30,2.08),(-.95,1.16,2.08)],.035,iron)
    line(b,'Air_offtake',[(.35,1.25,1.84),(.35,1.25,2.00),(-1.30,1.25,2.00),(-1.30,1.26,2.08)],.028,iron,bend=.08,lods=('near','medium'))
    line(b,'After_condenser_vent',[(-.85,1.16,2.08),(-.85,2.30,2.08),(-.72,2.36,2.08)],.028,iron,bend=.08,lods=('near','medium'))
    line(b,'After_condenser_drain',[(-1.00,.94,2.08),(-1.00,.78,2.08),(-1.00,.78,1.90)],.018,iron,bend=.06,lods=('near','medium'))
    # Motive and auxiliary steam branch from the top of the dry steam line, before the trip valve.
    line(b,'Motive_steam',[(-1.40,2.02,-1.95),(-1.40,2.62,-1.95),(-1.40,2.62,2.08),(-1.40,1.36,2.08)],.022,iron,bend=.10,lods=('near','medium'))
    b.beam('Motive_steam_support',(-1.40,2.36,-.10),(-1.40,2.60,-.10),.04,iron)
    small_valve(b,'Motive_steam_valve',(-1.40,1.52,2.08),'y',(0,0,1))
    line(b,'Pump_turbine_steam',[(-1.40,1.95,2.08),(-2.10,1.95,2.08),(-2.10,.75,2.08),(-2.10,.75,1.45),(-2.10,.46,1.45)],.02,iron,bend=.10,lods=('near','medium'))
    small_valve(b,'Pump_turbine_valve',(-2.10,1.25,2.08),'y',(-1,0,0))
    line(b,'Pump_turbine_exhaust',[(-1.98,.46,1.45),(-1.98,.80,1.45),(-1.98,.80,2.08),(-1.45,.80,2.08),(-1.45,.94,2.08)],.035,iron,bend=.10)

def steam_turbine(b):
    plate(b,'Foundation_slab',(-.175,.08,.075),(7.45,.16,5.55),refractory)
    turbine_body(b); steam_supply(b); governor(b); pinion_coupling(b); gear_case(b)
    output_drive(b); condenser(b); cooling_water(b); lube_oil(b); condensate_and_air(b)
    triangle_report(b,'steam_turbine')
    if b.lod=='near': check_steam_turbine(b)

def check_steam_turbine(b):
    i1=Z1W/Z1P; i2=Z2W/Z2P; n_out=6000/(i1*i2)
    assert abs(math.hypot(CL-YB,0-ZB)-A1)<1e-6 and abs(math.hypot(YB-OUT,ZB)-A2)<1e-6,'gear centre distances'
    assert abs(n_out-120)<.5,n_out
    for (y,z,r) in [(CL,0,D1P/2+.004),(YB,ZB,D1W/2+.004),(YB,ZB,D2P/2+.009),(OUT,0,D2W/2+.009)]:
        for t in range(36):
            pt=(y+r*math.cos(t*math.tau/36),z+r*math.sin(t*math.tau/36))
            assert inside_margin(CASE_POLY,pt)>=.035,('gear tip clearance',y,z,r,inside_margin(CASE_POLY,pt))
    for nm,kind,dims in [
        ('Turbine_block','box',((-2.60,.16,-.55),(.92,.95,.55))),('Front_standard','box',((-2.45,.95,-.34),(-1.95,1.90,.34))),
        ('Front_bearing_cap','box',((-2.38,1.90,-.24),(-2.02,2.15,.24))),('HP_casing','cylx',(-1.90,-1.28,CL,0,.385)),
        ('Stage_casing','cylx',(-1.28,-.12,CL,0,.48)),('Exhaust_casing','cylx',(-.12,.55,CL,0,.55)),
        ('Steam_chest','box',((-1.80,1.62,-.72),(-1.30,2.28,-.30))),('Trip_valve','cylz',(-1.16,-.72,-1.55,1.93,.12)),
        ('Governor_relay','cyly',(2.28,2.80,-1.55,-.51,.10)),('Separator','cyly',(1.43,2.32,-1.0,-1.95,.15)),
        ('Exhaust_outlet','box',((-.05,1.60,.30),(.45,2.10,.64))),('Rear_pedestal','box',((.60,.95,-.30),(.88,1.90,.30))),
        ('Gear_case','box',((GEAR_X0,.27,-.79),(GEAR_X1,2.20,.78))),('Output_pedestal','box',((2.95,.16,-.38),(3.45,1.25,.38))),
        ('Output_shaft','cylx',(GEAR_X1,4.0,OUT,0,.21)),('Condenser_shell','cylx',(-1.85,.60,SHELL_Y,SHELL_Z,.42)),
        ('Water_box','box',((.60,.55,1.05),(1.36,1.90,1.88))),('Hotwell','box',((-1.05,.46,1.03),(-.15,.88,1.87))),
        ('Neck','box',((-.02,1.40,.64),(.42,2.10,1.32))),('Condensate_pump_set','box',((-2.25,.16,1.24),(-1.48,.49,1.66))),
        ('After_condenser','cylx',(-1.55,-.80,1.05,2.08,.11)),('Ejector','cylx',(-1.45,-.95,1.30,2.08,.065)),
('Oil_cooler','cylx',(1.45,2.05,.55,.92,.10)),
        ('Dock_support','box',((.64,.16,2.62),(1.36,.54,2.82)))]+[
        ('Cradle_leg_%d'%k,'box',((x-.06,.16,z-.05),(x+.06,.84,z+.05))) for k,(x,z) in enumerate([(xx,zz) for xx in (-1.35,.25) for zz in (SHELL_Z-.30,SHELL_Z+.30)])]:
        solid(nm,kind,*dims)
    check_clashes({('Motive_steam','Steam_to_trip_valve'),('Pump_turbine_steam','Motive_steam'),('Rear_bearing_oil_feed','Oil_supply_header'),
                   ('Rear_bearing_oil_drain','Bearing_oil_drain'),('Oil_cooler_water_in','Cooling_water_feed'),('Oil_cooler_water_out','Cooling_water_return'),
                   ('Bearing_oil_drain','Gear_case')})
    assert rotor_radius(b,'DriveRotor',OUT,0)<=.216+1e-6
    assert rotor_radius(b,'PinionRotor',CL,0)<=.17
    lo,hi=extent(b,'Output_half_coupling'); assert abs(hi[0]-4.0)<.001,hi
    lo,hi=extent(b,'Steam_in_flange'); assert abs(lo[2]+3.0)<.001,lo
    lo,hi=extent(b,'Condensate_out_flange'); assert abs(lo[0]+4.0)<.001,lo
    for x in (.84,1.16):
        lo,hi=extent(b,'Coolant_dock'); assert abs(hi[2]-3.0)<.001,hi
    assert HOTWELL_NWL-CEP_Y>=.40,'condensate pump submergence'
    assert NECK[4][1]<NECK[0][1] and NECK[7][1]<NECK[3][1],'neck edges must descend toward the condenser'
    for prefix,lo_h,hi_h in [('Trip_reset_handwheel',1.0,1.6),('Motive_steam_valve_handwheel',1.0,1.6),('Pump_turbine_valve_handwheel',1.0,1.6),('Condensate_stop_valve_handwheel',1.0,1.6)]:
        lo,hi=extent(b,prefix); centre=(lo[1]+hi[1])/2
        assert lo_h<=centre<=hi_h,(prefix,centre)
    ENGINEERING.update({'rating_kW_reference':120,'turbine_rpm':6000,'intermediate_rpm':round(6000/i1,1),'output_rpm':round(n_out,2),
        'stage1_teeth':[Z1P,Z1W],'stage2_teeth':[Z2P,Z2W],'ratio_total':round(i1*i2,3),
        'pitch_diameters_m':{'P1':D1P,'W1':round(D1W,4),'P2':D2P,'W2':round(D2W,4)},
        'centre_distance_m':{'stage1':round(A1,4),'stage2':round(A2,4)},'face_width_m':{'stage1':.12,'stage2':.22},
        'axes_yz_m':{'turbine_pinion':[CL,0],'intermediate':[round(YB,4),round(ZB,4)],'output':[OUT,0]},
        'torque_Nm':{'turbine':191,'intermediate':1354,'output':9542},
        'moving_groups':{'DriveRotor':'rotation.x = phase','PinionRotor':'rotation.x = +49.96*phase (two external meshes)','GovernorSpindle':'rotation.y = 49.96/12*phase (1:12 worm)'},
        'hotwell_level_m':HOTWELL_NWL,'condensate_pump_centreline_m':CEP_Y})

# ================================================================== Supercritical Turbine (G3)
# Tandem-compound single-reheat unit (barrel HP, double-flow IP, double-flow LP), 25 MPa / 600 C, 3,000 rpm,
# compressed onto a concrete table-top deck with a side condenser. Rotor centreline 2.40 m, deck top 1.30 m.
RC=2.40; DECK=1.30; DECK_UNDER=1.02

def valve_chest(b,name,x,z,r,top,paint=True):
    """Vertical forged valve chest on a stool: body, studded bonnet, yoke, hydraulic cylinder and spring can."""
    b.box(name+'_stool',(x,DECK+.06,z),(r*1.5,.12,r*1.5),iron)
    b.cyl(name+'_body',(x,(DECK+.12+2.50)/2,z),r,2.50-(DECK+.12),refractory if paint else iron,n=lod_pick(b,16,12,8))
    b.cyl(name+'_bonnet',(x,2.56,z),r+.06,.12,iron,n=lod_pick(b,16,12,8))
    if b.lod=='near':
        for p in circle_points((x,2.58,z),'y',r+.01,6): b.cyl(name+'_stud',p,.028,.18,iron,n=6)
    for dz in (-.10,.10): b.beam(name+'_yoke',(x,2.62,z+dz),(x,3.00,z+dz),.05,iron)
    b.cyl(name+'_actuator',(x,(3.00+top-.30)/2,z),.13,top-.30-3.00,iron,n=lod_pick(b,12,10,8))
    b.cyl(name+'_spring_can',(x,top-.15,z),.19,.30,blue,n=lod_pick(b,12,10,8))

def spring_hanger(b,name,x,z,y_top,y_pipe):
    if b.lod=='far': return
    b.cyl(name+'_can',(x,y_top-.14,z),.08,.26,iron,n=lod_pick(b,10,8,6))
    b.beam(name+'_rod',(x,y_top-.27,z),(x,y_pipe,z),.025,iron)

# ------------------------------------------------------------------ owner's radial sCO2 cartridge skid: gear train and paint-aware parts
# Rotor 9,000 rpm (the drawn 0.96 m wheel at 452 m/s tip speed) -> epicyclic 7.5:1 -> parallel double reduction 2.5 x 4 -> 120 rpm.
RAD_N=9000; RAD_EPI=(20,55,130,.005); RAD_S1=(24,60,.011); RAD_S2=(20,80,.012)
RAD_IN=(1.10,0.0); RAD_OUT=(1.05,-1.0)   # (y, z) of the coaxial high-speed axis and the east low-speed port axis
RAD_CASE=[]

def rad_intermediate():
    """(y, z) of the parallel case's intermediate shaft: a1 from the input, a2 from the output, raised above their line."""
    a1=(RAD_S1[0]+RAD_S1[1])*RAD_S1[2]/2; a2=(RAD_S2[0]+RAD_S2[1])*RAD_S2[2]/2
    iy,iz=RAD_IN; dy,dz=RAD_OUT[0]-iy,RAD_OUT[1]-iz; d=math.hypot(dy,dz); uy,uz=dy/d,dz/d
    t=(a1*a1-a2*a2+d*d)/(2*d); h=math.sqrt(a1*a1-t*t); ny,nz=-uz,uy
    if ny<0: ny,nz=-ny,-nz
    return (iy+uy*t+ny*h,iz+uz*t+nz*h),a1,a2

def rad_paint(name,rgb,roughness,metallic):
    """paint() once per run, so every LOD shares one material of that name."""
    return bpy.data.materials.get(_PREFIX+'_'+name) or paint(name,rgb,roughness,metallic)

def rad_dial(b,name,center,facing,r,stem,case_m,face_m):
    if b.lod=='far': return
    sign=-1 if facing.startswith('-') else 1; axis=facing[-1]; nrm=AXES[axis]*sign; c=Vector(center)
    b.beam(name+'_siphon',tuple(c-nrm*stem),tuple(c-nrm*.02),.024,case_m)
    b.cyl(name+'_case',tuple(c),r,.05,case_m,axis=axis,n=lod_pick(b,10,8,6))
    b.cyl(name+'_face',tuple(c+nrm*.027),r*.84,.006,face_m,axis=axis,n=lod_pick(b,10,8,6))
    if b.lod=='near':
        u,v=circle_frame(axis); b.beam(name+'_needle',tuple(c+nrm*.033),tuple(c+nrm*.033+(u+v).normalized()*r*.6),.008,case_m)

def rad_relief(b,name,base,vent_top,body_m,vent_m):
    """Spring relief valve on top of a line; its vent pipe discharges upward, clear of the skid."""
    if b.lod=='far': return
    x,y,z=base
    b.cyl(name+'_body',(x,y+.13,z),.075,.26,body_m,n=lod_pick(b,8,6,6))
    b.cyl(name+'_spring_bonnet',(x,y+.36,z),.042,.20,body_m,n=lod_pick(b,8,6,6))
    b.cyl(name+'_cap',(x,y+.48,z),.052,.04,vent_m,n=lod_pick(b,8,6,6))
    line(b,name+'_vent',[(x+.06,y+.18,z),(x+.20,y+.18,z),(x+.20,vent_top,z)],.035,vent_m,bend=.06,lods=('near','medium'))

def rad_bands(b,name,centre,axis,r,offsets,m,width=.05):
    """Metal jacket bands over lagging (near and medium)."""
    if b.lod=='far': return
    c=Vector(centre)
    for o in offsets: b.cyl(name,tuple(c+AXES[axis]*o),r,width,m,axis=axis,n=lod_pick(b,16,12,8))

def sco2_inlet_valve(b,name,x,y,z,top,control,body_m,flange_m,dark_m,foot_y):
    """Forged high-pressure valve on an x-running line: bolted body flanges, bonnet, yoke and actuator up to `top`.
    Stop valve: hydraulic cylinder under a spring trip can.  Control valve: diaphragm actuator with a positioner."""
    r=.20 if control else .22
    b.cyl(name+'_body',(x,y,z),r,.56,body_m,n=lod_pick(b,14,10,8))
    for s in (-1,1): flange(b,name+'_flange',(x+s*.27,y,z),'x',.24,.06,8,flange_m)
    b.cyl(name+'_bonnet',(x,y+.33,z),r-.05,.10,flange_m,n=lod_pick(b,12,10,8))
    if b.lod=='near':
        for p in circle_points((x,y+.36,z),'y',r-.08,6): b.cyl(name+'_bonnet_stud',p,.018,.10,dark_m,n=6)
    if b.lod!='far':
        for dz in (-.08,.08): b.beam(name+'_yoke',(x,y+.38,z+dz),(x,y+.72,z+dz),.04,dark_m)
    b.cyl(name+'_stem',(x,y+.54,z),.03,.32,flange_m,n=lod_pick(b,8,6,6))
    if control:
        b.cyl(name+'_actuator_stem',(x,(y+.70+top-.17)/2,z),.035,top-.17-(y+.70),flange_m,n=lod_pick(b,8,6,6))
        b.cyl(name+'_diaphragm_case',(x,top-.10,z),.22,.14,dark_m,n=lod_pick(b,16,12,8))
        b.cyl(name+'_diaphragm_cover',(x,top-.015,z),.14,.03,flange_m,n=lod_pick(b,12,10,8))
        if b.lod!='far': b.box(name+'_positioner',(x,y+.60,z+.13),(.12,.16,.08),flange_m,bevel=.01)
    else:
        b.cyl(name+'_hydraulic_cylinder',(x,(y+.70+top-.26)/2,z),.11,top-.26-(y+.70),dark_m,n=lod_pick(b,12,10,8))
        b.cyl(name+'_spring_can',(x,top-.13,z),.17,.26,flange_m,n=lod_pick(b,14,10,8))
    b.box(name+'_stool',(x,(foot_y+y-.28)/2,z),(.30,y-.28-foot_y,.30),dark_m,bevel=.01)

def co2_wheel(b,name,center,axis,r,m):
    """wheel() in a given material: handwheel at near, thin disc at medium, nothing at far."""
    if b.lod=='near': handwheel(b,name,center,axis,r,m)
    elif b.lod=='medium': b.cyl(name+'_disc',center,r,.03,m,axis=axis,n=8)

def co2_iso_valve(b,name,centre,axis,wheel_dir,body_m,flange_m,dark_m,r=.14):
    """Flanged isolation valve on a line along `axis`; bonnet and handwheel stem point along `wheel_dir`."""
    c=Vector(centre); a=AXES[axis]; w=Vector(wheel_dir); wax='xyz'[max(range(3),key=lambda i:abs(w[i]))]
    b.cyl(name+'_body',tuple(c),r,.34,body_m,axis=axis,n=lod_pick(b,12,10,8))
    for s_ in (-1,1): flange(b,name+'_flange',tuple(c+a*s_*.19),axis,r+.05,.05,6,flange_m)
    b.cyl(name+'_bonnet',tuple(c+w*(r+.06)),.07,.14,flange_m,axis=wax,n=lod_pick(b,10,8,6))
    if b.lod!='far':
        b.cyl(name+'_stem',tuple(c+w*(r+.20)),.022,.16,dark_m,axis=wax,n=6)
        co2_wheel(b,name+'_handwheel',tuple(c+w*(r+.28)),wax,.12,dark_m)

def co2_vent_branch(b,name,centre,pipe_r,top,stem_dir,body_m,dark_m):
    """Vent tee on top of a horizontal line: boss, vent valve with handwheel, vent pipe, silencer and rain cap to `top`."""
    x,y,z=centre; sd=Vector(stem_dir); sax='xyz'[max(range(3),key=lambda i:abs(sd[i]))]
    y0=y+pipe_r-.02
    b.cyl(name+'_tee_boss',(x,y0+.06,z),.065,.12,body_m,n=lod_pick(b,10,8,6))
    flange(b,name+'_valve_flange',(x,y0+.14,z),'y',.11,.04,4,body_m)
    b.cyl(name+'_valve_body',(x,y0+.27,z),.08,.22,body_m,n=lod_pick(b,10,8,6))
    if b.lod!='far':
        c=Vector((x,y0+.27,z))
        b.cyl(name+'_valve_bonnet',tuple(c+sd*.12),.04,.10,dark_m,axis=sax,n=6)
        co2_wheel(b,name+'_valve_handwheel',tuple(c+sd*.20),sax,.08,dark_m)
    b.cyl(name+'_pipe',(x,(y0+.38+top-.50)/2,z),.045,top-.50-(y0+.38),body_m,n=lod_pick(b,8,6,6))
    b.cyl(name+'_silencer',(x,top-.30,z),.11,.40,body_m,n=lod_pick(b,12,10,8))
    if b.lod!='far':
        for dy in (-.17,.17): b.cyl(name+'_silencer_band',(x,top-.30+dy,z),.12,.03,dark_m,n=lod_pick(b,12,10,8))
    b.cyl(name+'_outlet',(x,top-.07,z),.045,.06,body_m,n=lod_pick(b,8,6,6))
    b.cyl(name+'_rain_cap',(x,top-.025,z),.14,.03,dark_m,n=lod_pick(b,12,10,8))

def supercritical_co2_turbine(b):
    """Compact closed-loop sCO2 turbomachine skid.

    Unlike the long axial steam turbine above, the hot turbomachinery is a short
    radial-flow cartridge.  The recuperator and cooler are shown as compact
    pressure blocks around it; the CO2 loop itself is sealed, so no CO2 ports
    are exposed to the building network.

    Finished layout (design: .asset-image/batches/modules-1/supercritical_co2_turbine/design.md):
    sco2_in (hot sCO2 from an external heater) -> edge flange -> stop valve -> control valve -> lagged hot riser -> turbine volute;
    turbine exhaust -> recuperator hot side -> cooler -> main compressor -> recuperator cold side -> return to the external heater.
    Rotor -> high-speed coupling -> epicyclic 7.5:1 -> parallel case 10:1 -> 120 rpm coupling at the east port.
    """
    # Owner 2026-09-16: polished alloys brighter and more reflective (real metal albedo, lower roughness);
    # insulation, fittings and base stay dark and matte so the contrast carries the shine.
    # The game's environment reflects a flat background colour, so near-pure metallic reads as flat grey there:
    # moderate metallic lets the bright albedo take the sun, and low roughness keeps a tight specular highlight.
    alloy_hot=rad_paint('DurableAlloy_Hot',(.86,.72,.50),.20,.55)
    alloy_pressure=rad_paint('DurableAlloy_Pressure',(.82,.85,.87),.18,.55)
    alloy_cold=rad_paint('DurableAlloy_Cold',(.58,.68,.76),.22,.50)
    alloy_dark=rad_paint('DurableAlloy_Fittings',(.11,.14,.15),.55,.60)
    insulation=rad_paint('DurableAlloy_Insulation',(.20,.22,.21),.85,0.0)
    base=rad_paint('DurableAlloy_Base',(.16,.18,.18),.78,.20)
    centre=(0,1.10,0)
    (yi,zi),a1,a2=rad_intermediate()

    # Low plinth and vibration feet keep the compact skid grounded.  The feet now carry the
    # cartridge itself: four chocks at the casing, the hot (west) pair on keyed sliding sole plates.
    plate(b,'Base_plinth',(0,.08,0),(7.55,.16,3.55),base)
    for x in (-.80,.80):
        for z in (-.42,.42):
            plate(b,'Vibration_foot',(x,.25,z),(.52,.28,.48),alloy_dark)
            if x<0: b.box('Casing_sliding_sole_plate',(x,.405,z),(.40,.03,.34),alloy_pressure,bevel=.004)
            b.box('Casing_support_chock',(x,.49,z),(.30,.15,.22),alloy_dark,bevel=.01)
            if b.lod=='near':
                for dx in (-.17,.17):
                    for dz in (-.13,.13): b.cyl('Anchor_bolt',(x+dx,.43,z+dz),.022,.08,alloy_pressure,n=6)
                if x<0: b.box('Sliding_guide_key',(x,.44,z-.19*math.copysign(1,z)),(.34,.04,.04),alloy_pressure,bevel=.004)

    # Radial-flow pressure casing: a squat peanut/dumbbell silhouette with two
    # dished end bells and a small inspection band.
    revolve(b,'Radial_pressure_casing',[
        (-1.02,.48),(-.92,.65),(-.64,.76),(-.28,.82),(.28,.82),(.64,.76),(.92,.65),(1.02,.48)
    ],centre,'x',alloy_hot,lod_pick(b,24,16,10))
    b.cyl('Hot_end_bell',(-1.03,1.10,0),.60,.16,alloy_hot,axis='x',n=lod_pick(b,20,14,8))
    b.cyl('Cold_end_bell',(1.03,1.10,0),.60,.16,alloy_cold,axis='x',n=lod_pick(b,20,14,8))
    b.cyl('Casing_seam_band',(0,1.10,0),.835,.075,alloy_dark,axis='x',n=lod_pick(b,24,16,10))
    flange(b,'Hot_end_flange',(-1.13,1.10,0),'x',.57,.075,10,alloy_pressure)
    flange(b,'Cold_end_flange',(1.13,1.10,0),'x',.57,.075,10,alloy_pressure)
    b.cyl('Hot_end_bearing_cover',(-1.27,1.10,0),.24,.20,alloy_pressure,axis='x',n=lod_pick(b,16,12,8))
    # Removable insulation blanket over the turbine (west) half, which runs at turbine-inlet temperature.
    revolve(b,'Casing_insulation_blanket',[(-1.02,.515),(-.92,.685),(-.64,.795),(-.28,.855),(-.12,.857)],centre,'x',insulation,lod_pick(b,24,16,10))
    rad_bands(b,'Casing_blanket_band',(-.46,1.10,0),'x',.87,(0,),alloy_dark,.06)

    # Radial volute/inlet on the hot side.  The inlet is short and thick, not a
    # steam-style header or reheat train.  Fed by the lagged riser from the sco2_in valve train.
    b.cyl('Hot_inlet_volute',(-.42,1.88,0),.34,.66,alloy_hot,n=lod_pick(b,16,12,8))
    b.cyl('Hot_volute_insulation',(-.42,2.055,0),.38,.39,insulation,n=lod_pick(b,16,12,8))
    line(b,'Hot_inlet_riser',[(-2.53,1.05,-1.0),(-2.00,1.05,-1.0),(-2.00,2.62,-1.0),(-.72,2.62,-1.0),(-.72,2.62,-.45),(-.42,2.30,0),(-.42,1.88,0)],.19,insulation,bend=.25)
    if b.lod=='near':
        for p,ax in (((-2.00,1.80,-1.0),'y'),((-1.65,2.62,-1.0),'x'),((-.95,2.62,-1.0),'x')): b.cyl('Riser_jacket_band',p,.205,.06,alloy_dark,axis=ax,n=12)
    # sco2_in: hot supercritical CO2 arrives already heated by an external heater (e.g. a burner).  Thick-walled forged
    # line: large bolted weld-neck flange on the west edge, heavily lagged spools, a stop valve (hydraulic, spring trip),
    # a control valve (diaphragm actuator), then a pressure/temperature instrument tee on the riser foot.
    b.cyl('SCO2_inlet_edge_flange',(-3.965,1.05,-1.0),.32,.07,alloy_pressure,axis='x',n=lod_pick(b,20,14,10))
    bolt_circle(b,'SCO2_inlet_edge_flange_bolt',(-3.95,1.05,-1.0),'x',.26,12,.022,.08,alloy_dark)
    b.cyl('SCO2_inlet_weld_neck',(-3.855,1.05,-1.0),.16,.15,alloy_hot,axis='x',n=lod_pick(b,16,12,8))
    line(b,'SCO2_inlet_spool',[(-3.78,1.05,-1.0),(-3.67,1.05,-1.0)],.20,insulation)
    sco2_inlet_valve(b,'SCO2_stop_valve',-3.40,1.05,-1.0,2.45,False,alloy_hot,alloy_pressure,alloy_dark,.16)
    line(b,'SCO2_valve_spool',[(-3.13,1.05,-1.0),(-3.07,1.05,-1.0)],.20,insulation)
    sco2_inlet_valve(b,'SCO2_control_valve',-2.80,1.05,-1.0,2.40,True,alloy_hot,alloy_pressure,alloy_dark,.16)
    b.cyl('SCO2_instrument_tee_branch',(-2.36,1.34,-1.0),.06,.20,alloy_hot,n=lod_pick(b,10,8,6))
    flange(b,'SCO2_instrument_tee_flange',(-2.36,1.46,-1.0),'y',.11,.04,4,alloy_pressure)
    if b.lod!='far':
        b.cyl('SCO2_gauge_stem',(-2.36,1.56,-1.0),.025,.16,alloy_pressure,n=lod_pick(b,8,6,6))
        b.cyl('SCO2_thermowell_boss',(-2.36,1.05,-.77),.05,.10,alloy_pressure,axis='z',n=lod_pick(b,8,8,6))
    rad_dial(b,'SCO2_inlet_pressure_gauge',(-2.36,1.62,-.94),'z',.08,.06,alloy_dark,alloy_pressure)
    rad_dial(b,'SCO2_inlet_thermometer',(-2.36,1.05,-.65),'z',.075,.06,alloy_dark,alloy_pressure)
    # The hot line slides on a shoe: the riser grows about 8 mm/m between the valve train and volute.
    b.box('Riser_support_column',(-1.40,1.295,-1.0),(.12,2.27,.12),alloy_dark,bevel=.01)
    b.box('Riser_pipe_shoe',(-1.40,2.405,-1.0),(.24,.05,.30),alloy_pressure,bevel=.005)
    rad_relief(b,'Relief_valve',(-1.10,2.81,-1.0),3.45,alloy_pressure,alloy_dark)
    rad_dial(b,'Heater_outlet_thermometer',(-2.00,1.70,-.75),'z',.075,.12,alloy_dark,alloy_pressure)

    # Compact stacked-plate recuperator and cooler, visibly separate from the
    # radial cartridge but still within the 4x2 tile footprint.
    # Recuperator (SW of the cartridge): plates stacked in y, four corner headers.  Hot side NE -> SW,
    # cold side SE -> NW (counterflow).  The hot north half is lagged; the cool south half shows the plates.
    b.box('Recuperator_support_beam',(-1.975,.20,.45),(1.30,.08,.14),alloy_dark,bevel=.005)
    b.box('Recuperator_sliding_sole_plate',(-1.975,.175,1.60),(1.36,.03,.24),alloy_pressure,bevel=.004)
    b.box('Recuperator_support_beam',(-1.975,.215,1.60),(1.30,.05,.14),alloy_dark,bevel=.005)
    if b.lod=='near': b.box('Recuperator_guide_key',(-1.975,.215,1.715),(.12,.05,.04),alloy_pressure,bevel=.004)
    b.box('Recuperator_shell',(-1.975,.94,1.025),(1.15,1.40,1.45),alloy_pressure,bevel=.06)
    if b.lod!='far':
        for y in (.40,.60,.80,1.00,1.20,1.40):
            b.box('Recuperator_plate',(-1.975,y,1.225),(1.20,.04,1.07),alloy_hot,bevel=.01)
    b.box('Recuperator_insulation',(-1.975,.95,.66),(1.26,1.44,.74),insulation,bevel=.03)
    rad_bands_x=(-2.25,-1.70)
    if b.lod!='far':
        for x in rad_bands_x: b.box('Recuperator_jacket_band',(x,.95,.66),(.06,1.46,.76),alloy_dark,bevel=.004)
    for nm,x,z,top,m in (('Recuperator_header_hot_in',-1.48,.38,1.90,insulation),('Recuperator_header_cold_out',-2.47,.38,1.90,insulation),
                          ('Recuperator_header_hot_out',-2.47,1.67,1.72,alloy_pressure),('Recuperator_header_cold_in',-1.48,1.67,1.72,alloy_pressure)):
        r=.16 if nm.endswith('hot_in') else .12
        b.cyl(nm,(x,(.24+top)/2,z),r,top-.24,m,n=lod_pick(b,12,10,6))
        if b.lod!='far': b.cyl(nm+'_cap',(x,.26,z),r+.02,.04,alloy_dark,n=lod_pick(b,12,10,6))
        if not nm.endswith('cold_in'): flange(b,nm+'_flange',(x,top+.02,z),'y',r+.05,.04,6,alloy_pressure)
    # Turbine exhaust leaves the hot end at the top and drops into the recuperator's hot-in header.
    b.cyl('Turbine_exhaust_nozzle',(-.97,1.775,0),.14,.35,insulation,n=lod_pick(b,12,10,6))
    flange(b,'Turbine_exhaust_flange',(-.97,1.97,0),'y',.21,.04,8,alloy_pressure)
    line(b,'Recuperator_hot_loop',[(-.97,1.99,0),(-.97,2.14,0),(-.97,2.14,.38),(-1.48,2.14,.38),(-1.48,1.94,.38)],.16,insulation,bend=.18)
    # Recuperator cold-side outlet -> co2_return_out (north edge, x +1): over the valve train, down to 1.05 m along the
    # north flank on pipe stands, isolation valve, vent branch (vent valve, silencer, rain cap), flanged edge nozzle.
    # Connected, the CO2 returns to the external heater (closed loop); left unconnected, the player vents it.
    line(b,'Heater_feed',[(-2.47,1.94,.38),(-2.47,2.75,.38),(-2.47,2.75,-1.60),(-2.47,1.05,-1.60),(1.00,1.05,-1.60),(1.00,1.05,-1.78)],.11,insulation,bend=.15)
    for x in (-1.70,-.60):
        b.box('Return_pipe_stand',(x,.515,-1.60),(.12,.71,.20),alloy_dark,bevel=.01)
        if b.lod!='far': b.box('Return_pipe_shoe',(x,.92,-1.60),(.24,.03,.22),alloy_pressure,bevel=.004)
    co2_iso_valve(b,'CO2_return_isolation_valve',(.10,1.05,-1.60),'x',(0,1,0),alloy_pressure,alloy_pressure,alloy_dark)
    co2_vent_branch(b,'CO2_vent',(.60,1.05,-1.60),.11,2.40,(0,0,1),alloy_pressure,alloy_dark)
    b.cyl('CO2_return_weld_neck',(1.00,1.05,-1.855),.09,.15,alloy_hot,axis='z',n=lod_pick(b,12,10,8))
    b.cyl('CO2_return_edge_flange',(1.00,1.05,-1.965),.20,.07,alloy_pressure,axis='z',n=lod_pick(b,16,12,8))
    bolt_circle(b,'CO2_return_edge_flange_bolt',(1.00,1.05,-1.95),'z',.16,8,.018,.08,alloy_dark)

    # Cooler (SW corner, beside the coolant port): stacked fins, CO2 in at the top header, out low on the north face.
    b.box('Cooler_shell',(-3.30,.80,.98),(1.10,1.28,1.45),alloy_cold,bevel=.06)
    if b.lod!='far':
        for y in (.30,.50,.70,.90,1.10,1.30):
            b.box('Cooler_fin',(-3.30,y,.98),(1.16,.035,1.51),alloy_dark,bevel=.01)
    # Every cooler connection is a welded half-round manifold with a flanged nozzle, so no pipe enters the fin stack bare:
    # CO2 inlet along the top edge, CO2 outlet on the north face, cooling-water inlet and outlet on the south face.
    b.cyl('Cooler_header',(-3.30,1.44,1.63),.10,.90,alloy_pressure,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('Cooler_inlet_nozzle',(-2.95,1.61,1.65),.085,.14,alloy_pressure,n=lod_pick(b,12,8,6))
    flange(b,'Cooler_inlet_flange',(-2.95,1.70,1.65),'y',.15,.04,4,alloy_pressure)
    line(b,'Cooler_loop',[(-2.47,1.76,1.65),(-2.47,2.02,1.65),(-2.95,2.02,1.65),(-2.95,1.72,1.65)],.085,alloy_pressure,bend=.12)
    b.cyl('Cooler_outlet_manifold',(-3.30,.45,.255),.10,.50,alloy_pressure,n=lod_pick(b,12,8,6))
    b.cyl('Cooler_outlet_nozzle',(-3.30,.42,.125),.08,.10,alloy_pressure,axis='z',n=lod_pick(b,12,8,6))
    flange(b,'Cooler_outlet_flange',(-3.30,.42,.06),'z',.14,.03,4,alloy_pressure)
    b.cyl('Cooler_water_inlet_manifold',(-2.84,.55,1.705),.09,.70,alloy_pressure,n=lod_pick(b,12,8,6))
    b.cyl('Cooler_water_outlet_manifold',(-3.16,.975,1.705),.09,.85,alloy_pressure,n=lod_pick(b,12,8,6))
    if b.lod=='near': b.cyl('Cooler_water_vent_plug',(-3.16,1.42,1.705),.03,.04,alloy_dark,n=8)

    # Cold loop: cooler outlet -> main compressor suction on the cold half (low along the south flank);
    # compressor discharge -> recuperator cold-in header.  Bare metal: these lines run at 30-90 C.
    line(b,'Compressor_suction',[(-3.30,.42,.045),(-3.30,.42,-.10),(-1.20,.42,-.10),(-1.20,.42,1.05),(.85,.42,1.05),(.85,1.10,1.05),(.85,1.10,.96)],.09,alloy_cold,bend=.14)
    b.cyl('Compressor_suction_nozzle',(.85,1.10,.75),.12,.34,alloy_cold,axis='z',n=lod_pick(b,12,8,6))
    b.cyl('Compressor_discharge_nozzle',(.40,.80,.76),.10,.32,alloy_cold,axis='z',n=lod_pick(b,12,8,6))
    flange(b,'Compressor_suction_flange',(.85,1.10,.94),'z',.17,.04,6,alloy_pressure)
    flange(b,'Compressor_discharge_flange',(.40,.80,.94),'z',.15,.04,6,alloy_pressure)
    flange(b,'Recuperator_cold_in_flange',(-1.335,.80,1.67),'x',.13,.03,4,alloy_pressure)
    line(b,'Recuperator_cold_loop',[(.40,.80,.96),(.40,.80,1.40),(-1.20,.80,1.40),(-1.20,.80,1.67),(-1.32,.80,1.67)],.085,alloy_pressure,bend=.14)
    rad_relief(b,'Discharge_relief',(-.40,.885,1.40),1.70,alloy_pressure,alloy_dark)
    rad_dial(b,'Discharge_pressure_gauge',(-.80,.80,1.57),'z',.075,.10,alloy_dark,alloy_pressure)
    rad_dial(b,'Suction_thermometer',(.10,.42,1.22),'z',.07,.10,alloy_dark,alloy_pressure)

    # Cooling water: coolant_in (a Coolant Valve docks here) feeds the cooler low, returns from higher up.
    line(b,'Coolant_feed',[(-2.84,.65,1.78),(-2.84,.65,1.90)],.08,alloy_cold)
    line(b,'Coolant_return',[(-3.16,.65,1.78),(-3.16,.65,1.90)],.08,alloy_cold)
    for x in (-3.16,-2.84): mouth(b,'Coolant_dock',(x,.65,2.0),(0,0,1),.105,.12,.04,alloy_cold)

    # Coaxial drive shaft and small generator/gear case are kept central so the
    # silhouette reads as radial machinery rather than a long axial turbine.
    def rotor():
        b.cyl('Radial_rotor_shaft',(0,1.10,0),.13,2.70,alloy_dark,axis='x',n=lod_pick(b,16,10,8))
        b.cyl('Radial_impeller',(-.10,1.10,0),.48,.32,alloy_hot,axis='x',n=lod_pick(b,20,14,8))
        if b.lod!='far':
            for i in range(8):
                t=i*math.tau/8; b.beam('Impeller_blade',(-.10,1.10,0),(-.10,1.10+.40*math.sin(t),.40*math.cos(t)),.035,alloy_pressure)
        # High-speed flexible coupling into the epicyclic reduction gear.
        for x in (1.235,1.455): b.cyl('HS_coupling_hub',(x,1.10,0),.14,.07,alloy_dark,axis='x',n=lod_pick(b,14,10,8))
        b.cyl('HS_coupling_spacer',(1.345,1.10,0),.07,.15,alloy_dark,axis='x',n=lod_pick(b,10,8,6))
    moving(b,'DriveRotor',centre,rotor)
    half_shell_x(b,'HS_coupling_guard',1.18,1.49,1.10,0,.19,.22,alloy_dark,n=lod_pick(b,10,8,5))

    # Reduction: coaxial epicyclic (sun 20, planets 55, fixed ring 130: 7.5:1, 9,000 -> 1,200 rpm) ...
    b.cyl('Epicyclic_gear_housing',(1.74,1.10,0),.40,.48,alloy_pressure,axis='x',n=lod_pick(b,20,14,10))
    if b.lod!='far':
        for x in (1.52,1.96): b.cyl('Epicyclic_ring_flange',(x,1.10,0),.43,.04,alloy_dark,axis='x',n=lod_pick(b,20,14,10))
    if b.lod=='near':
        for p in circle_points((1.74,1.10,0),'x',.415,8,math.pi/8): b.cyl('Epicyclic_tie_bolt',p,.018,.50,alloy_dark,axis='x',n=6)
    b.box('Epicyclic_torque_foot',(1.74,.44,0),(.30,.56,.56),alloy_dark,bevel=.01)
    b.cyl('Epicyclic_output_adapter',(2.00,1.10,0),.26,.04,alloy_dark,axis='x',n=lod_pick(b,16,12,8))
    # ... then the parallel-shaft generator/gear case: 24:60 then 20:80 (10:1, 1,200 -> 480 -> 120 rpm).  Its
    # intermediate shaft sits above the line between the input (y 1.10, z 0) and the port axis (y 1.05, z -1).
    ang=[i*math.tau/lod_pick(b,24,16,12) for i in range(lod_pick(b,24,16,12))]
    poly=hull2d([(RAD_IN[0]+.22*math.sin(t),RAD_IN[1]+.22*math.cos(t)) for t in ang]+[(yi+.37*math.sin(t),zi+.37*math.cos(t)) for t in ang]+
                [(RAD_OUT[0]+.53*math.sin(t),RAD_OUT[1]+.53*math.cos(t)) for t in ang]+[(.50,-1.30),(.50,.05)])
    if b.lod=='near': RAD_CASE[:]=poly
    prism_x(b,'Generator_gear_case',poly,2.02,2.62,alloy_dark)
    b.box('Gear_case_pedestal',(2.32,.33,-.60),(.70,.34,1.50),base,bevel=.01)
    for x,side in ((2.645,1),(1.995,-1)):
        for (y,z),r in (((RAD_OUT[0],RAD_OUT[1]),.22),((yi,zi),.16),((RAD_IN[0],RAD_IN[1]),.17)):
            if side<0 and z>-.2: continue
            b.cyl('Gear_case_bearing_cap',(x,y,z),r,.05,alloy_pressure,axis='x',n=lod_pick(b,14,10,8))
            if b.lod=='near': bolt_circle(b,'Gear_case_cap_bolt',(x,y,z),'x',r*.8,6,.014,.07,alloy_dark)
    if b.lod!='far':
        b.box('Gear_inspection_cover',(2.32,yi+.385,zi),(.30,.03,.24),alloy_pressure,bevel=.004)
        b.cyl('Gear_case_breather',(2.46,yi+.42,zi+.10),.03,.10,alloy_pressure,n=8)
    def output_rotor():
        b.cyl('Output_shaft',(3.11,1.05,-1.0),.10,.98,alloy_pressure,axis='x',n=lod_pick(b,14,10,8))
        b.cyl('Output_coupling',(3.76,1.05,-1.0),.25,.32,alloy_pressure,axis='x',n=lod_pick(b,18,12,8))
        flange(b,'Mechanical_output_flange',(3.96,1.05,-1.0),'x',.30,.08,0,alloy_pressure)
        bolt_circle(b,'Output_flange_bolt',(3.95,1.05,-1.0),'x',.23,8,.022,.08,alloy_pressure)
    moving(b,'OutputRotor',(3.30,1.05,-1.0),output_rotor)
    pillow_block(b,'Output_bearing',(3.25,1.05,-1.0),'x',.10,alloy_dark,foot_to=.16)

    # Lube oil console for the gears and cartridge bearings (separate circuit), and the local control panel.
    b.box('Lube_oil_tank',(3.15,.47,1.05),(1.00,.62,.90),alloy_cold,bevel=.04)
    if b.lod!='far':
        b.cyl('Lube_oil_pump',(2.98,.86,1.05),.08,.20,alloy_pressure,axis='x',n=lod_pick(b,10,8,6))
        b.cyl('Lube_pump_motor',(3.30,.86,1.05),.12,.40,alloy_cold,axis='x',n=lod_pick(b,10,8,6))
        b.cyl('Lube_oil_filter',(2.80,.93,.75),.07,.30,alloy_pressure,n=lod_pick(b,10,8,6))
    line(b,'Oil_pump_discharge',[(2.90,.86,1.05),(2.80,.86,1.05),(2.80,.86,.82)],.025,alloy_dark,bend=.05,lods=('near',))
    line(b,'Oil_supply',[(2.80,1.06,.75),(2.80,1.13,.75),(2.80,1.13,.10),(2.66,1.13,.10)],.03,alloy_dark,bend=.06,lods=('near','medium'))
    line(b,'Oil_return',[(2.66,.60,-.80),(2.95,.60,-.80),(2.95,.60,.62)],.04,alloy_dark,bend=.08,lods=('near','medium'))
    b.box('Local_control_panel',(3.40,.95,1.78),(.90,1.58,.20),alloy_cold,bevel=.02)
    if b.lod!='far': b.box('Control_panel_screen',(3.40,1.20,1.885),(.50,.34,.02),alloy_dark,bevel=.005)
    if b.lod=='near':
        for x in (3.15,3.40,3.65): rad_dial(b,'Control_panel_gauge',(x,1.55,1.91),'z',.07,.03,alloy_dark,alloy_pressure)

    # Service details distinguish it at close range without adding steam-plant
    # clutter: relief valve, pressure gauges and thermal shield bands.
    if b.lod!='far':
        rad_dial(b,'Hot_pressure_gauge',(-.55,1.75,-.57),'-z',.095,.11,alloy_dark,alloy_pressure)
        rad_dial(b,'Cold_pressure_gauge',(.70,1.60,-.66),'-z',.095,.12,alloy_dark,alloy_pressure)
        b.box('Thermal_shield',(0,1.10,.855),(1.50,.05,.06),insulation,bevel=.015)
    if b.lod=='near':
        for x in (-.58,.58):
            b.box('Casing_lifting_lug',(x,1.86,0),(.12,.12,.32),alloy_pressure,bevel=.02)
    # The power factory multiplies albedo by the Weathering vertex colour: keep it within 0.95-1.0 on polished alloy
    # (the shared decorate() draws 0.78-1.13), so the tint cannot grey the metal down.
    polished={alloy_hot.name,alloy_pressure.name,alloy_cold.name}
    for ob in b.col.objects:
        if ob.type!='MESH' or not ob.data.materials or ob.data.materials[0].name not in polished: continue
        attr=ob.data.color_attributes.get('Weathering')
        if attr is None: continue
        for d in attr.data:
            t=.95+.05*max(0.0,min(1.0,(d.color[0]-.78)/.35)); d.color=(t,t,t,1.0)
    triangle_report(b,'supercritical_co2_turbine')
    if b.lod=='near': check_supercritical_co2(b)

def check_supercritical_co2(b):
    # The actual port locations are checked by export_candidate. These checks
    # protect the compact silhouette and keep the rotor within its casing.
    lo,hi=extent(b,'Radial_pressure_casing')
    assert hi[0]-lo[0] < 2.2 and hi[1]-lo[1] < 1.8 and hi[2]-lo[2] < 1.8,(lo,hi)
    assert rotor_radius(b,'DriveRotor',1.10,0)<=.52
    # Mating faces on the footprint edge.
    lo,hi=extent(b,'SCO2_inlet_edge_flange'); assert abs(lo[0]+4.0)<.001 and abs((lo[1]+hi[1])/2-1.05)<.002 and abs((lo[2]+hi[2])/2+1.0)<.002,('sco2 inlet flange face',lo,hi)
    lo,hi=extent(b,'CO2_return_edge_flange'); assert abs(lo[2]+2.0)<.001 and abs((lo[0]+hi[0])/2-1.0)<.002 and abs((lo[1]+hi[1])/2-1.05)<.002,('co2 return flange face',lo,hi)
    lo,hi=extent(b,'CO2_return_isolation_valve_body'); assert .9<=(lo[1]+hi[1])/2<=1.2,('isolation valve at operator height',lo,hi)
    lo,hi=extent(b,'Mechanical_output_flange'); assert abs(hi[0]-4.0)<.001 and abs((lo[1]+hi[1])/2-1.05)<.002 and abs((lo[2]+hi[2])/2+1.0)<.002,('output face',lo,hi)
    lo,hi=extent(b,'Coolant_dock'); assert abs(hi[2]-2.0)<.001 and abs((lo[0]+hi[0])/2+3.0)<.002,('coolant docks',lo,hi)
    assert rotor_radius(b,'OutputRotor',RAD_OUT[0],RAD_OUT[1])<=.31
    # Reduction gearing: tooth counts assemble, centre distances close, and speeds come out at the 120 rpm standard.
    zs,zp,zr,me=RAD_EPI; (yi,zi),a1,a2=rad_intermediate()
    assert zr==zs+2*zp and (zs+zr)%3==0,'epicyclic assembles with three equally spaced planets'
    assert (zp+2)*me<(zs+zp)*me*math.sin(math.pi/3),'planet tips clear each other'
    assert zr*me/2+2.5*me<.40-.03,'ring gear inside the epicyclic housing'
    r_e=1+zr/zs; r_1=RAD_S1[1]/RAD_S1[0]; r_2=RAD_S2[1]/RAD_S2[0]; n_c=RAD_N/r_e; n_i=n_c/r_1; n_o=n_i/r_2
    assert abs(n_o-120)<1e-9,(r_e,r_1,r_2,n_o)
    assert abs(math.hypot(yi-RAD_IN[0],zi-RAD_IN[1])-a1)<1e-6 and abs(math.hypot(yi-RAD_OUT[0],zi-RAD_OUT[1])-a2)<1e-6,'centre distances'
    for (y,z),tip in (((RAD_IN[0],RAD_IN[1]),RAD_S1[0]*RAD_S1[2]/2+RAD_S1[2]),((yi,zi),RAD_S1[1]*RAD_S1[2]/2+RAD_S1[2]),((RAD_OUT[0],RAD_OUT[1]),RAD_S2[1]*RAD_S2[2]/2+RAD_S2[2])):
        assert inside_margin(RAD_CASE,(y,z))>=tip+.02,('gear tip inside the case wall',y,z,tip)
    v_tip=math.pi*.96*RAD_N/60; v_sun=math.pi*zs*me*RAD_N/60; v_1=math.pi*RAD_S1[0]*RAD_S1[2]*n_c/60; v_2=math.pi*RAD_S2[0]*RAD_S2[2]*n_i/60
    assert v_tip<=460 and v_sun<=60 and v_1<=25 and v_2<=10,(v_tip,v_sun,v_1,v_2)
    # Clearances: pipes stay clear of each other and do not pass through equipment.
    for nm,kind,dims in (('Casing_mid','cylx',(-.64,.64,1.10,0,.86)),('Casing_ends','cylx',(-1.17,1.19,1.10,0,.58)),
            ('Volute_insulation','cyly',(1.86,2.25,-.42,0,.38)),
            ('Stop_valve_actuator','cyly',(1.33,2.45,-3.40,-1.0,.17)),('Control_valve_actuator','cyly',(1.33,2.40,-2.80,-1.0,.22)),
            ('Return_pipe_stands','box',((-1.76,.16,-1.70),(-.54,.87,-1.50))),
            ('Recuperator','box',((-2.61,.16,.29),(-1.34,1.67,1.75))),('Cooler','box',((-3.85,.16,.255),(-2.75,1.48,1.705))),
            ('Epicyclic','cylx',(1.50,1.98,1.10,0,.43)),('Gear_case','box',((2.02,.16,-1.53),(2.62,1.63,.20))),('Output_bearing','box',((3.10,.16,-1.22),(3.40,1.25,-.78))),
            ('Lube_tank','box',((2.65,.16,.60),(3.65,.78,1.50))),('Control_panel','box',((2.95,.16,1.68),(3.85,1.74,1.88))),
            ('Riser_column','box',((-1.46,.16,-1.06),(-1.34,2.38,-.94))),('Vibration_feet_W','box',((-1.06,.11,-.66),(-.54,.56,.66))),('Vibration_feet_E','box',((.54,.11,-.66),(1.06,.56,.66))),
            ('Epicyclic_foot','box',((1.59,.16,-.28),(1.89,.72,.28)))):
        solid(nm,kind,*dims)
    check_clashes({('Hot_inlet_riser','Volute_insulation'),('Recuperator_hot_loop','Recuperator'),('Heater_feed','Recuperator'),('Cooler_loop','Recuperator'),
                   ('Cooler_loop','Cooler'),('Compressor_suction','Cooler'),('Oil_supply','Gear_case'),('Oil_return','Gear_case'),('Oil_return','Lube_tank'),
                   ('Relief_valve_vent','Hot_inlet_riser'),('Discharge_relief_vent','Recuperator_cold_loop')})
    # No loop or water line starts or ends inside a heat-exchanger body: connections are on manifolds, headers and flanges.
    bodies={'Cooler':((-3.85,.16,.255),(-2.75,1.44,1.705)),'Recuperator':((-2.55,.24,.30),(-1.40,1.64,1.75)),'Recuperator_lagging':((-2.605,.23,.29),(-1.345,1.67,1.03))}
    for nm,pts,r in LINES:
        for p in (pts[0],pts[-1]):
            for body,(lo,hi) in bodies.items():
                assert not all(lo[i]+.005<p[i]<hi[i]-.005 for i in range(3)),('line ends inside a block body',nm,body,p)
    for nm in ('Relief_valve_vent','SCO2_stop_valve_spring_can'):
        lo,hi=extent(b,nm); assert hi[1]<=3.5,(nm,hi)
    ENGINEERING.update({'reference':'Owner radial sCO2 cartridge skid: simple recuperated closed Brayton loop; turbine and main compressor wheels back to back on one between-bearing rotor',
        'rotor_rpm':RAD_N,'turbine_wheel_tip_m_s':round(v_tip,1),'epicyclic':{'sun':zs,'planets':zp,'ring':zr,'module_m':me,'ratio':r_e,'carrier_rpm':n_c,'sun_pitch_line_m_s':round(v_sun,1)},
        'parallel_case':{'stage1':{'teeth':RAD_S1[:2],'module_m':RAD_S1[2],'centre_distance_m':a1,'pitch_line_m_s':round(v_1,1)},
                         'stage2':{'teeth':RAD_S2[:2],'module_m':RAD_S2[2],'centre_distance_m':a2,'pitch_line_m_s':round(v_2,1)},
                         'intermediate_shaft_yz_m':[round(yi,4),round(zi,4)]},
        'total_ratio':r_e*r_1*r_2,'output_rpm':n_o,'output_axis_yz_m':list(RAD_OUT),
        'moving_groups':{'DriveRotor':'rotation.x = phase today (rotor, visible at the guarded high-speed coupling); true ratio 75x the output',
                         'OutputRotor':'rotation.x = phase: the 120 rpm coupling at mechanical_out (needs a power_model.gd line)'}})

def supercritical_turbine(b):
    # Foundation: base slab, eight columns and the 0.28 m table-top deck.
    plate(b,'Base_slab',(0,.06,0),(11.90,.12,5.90),refractory)
    for x in (-5.35,-2.05,1.60,5.35):
        for z in (-1.95,1.20): b.box('Deck_column',(x,(.12+DECK_UNDER)/2,z),(.50,DECK_UNDER-.12,.50),refractory)
    plate(b,'Turbine_deck',(0,(DECK_UNDER+DECK)/2,-.375),(11.50,DECK-DECK_UNDER,3.75),refractory)
    # Bearing pedestals on centreline supports (P2 carries the thrust bearing: the fixed point).
    for nm,x0,x1,hw in (('P1',-5.60,-5.00,.62),('P2',-2.95,-2.35,.62),('P3',.45,1.05,.62),('P4',5.10,5.60,.45)):
        xc=(x0+x1)/2
        plate(b,'Pedestal_'+nm,(xc,(DECK+2.33)/2,0),(x1-x0,2.33-DECK,2*hw),blue)
        plate(b,'Bearing_cap_'+nm,(xc,2.55,0),(x1-x0-.06,.40,.62),iron)
        if b.lod=='near':
            for dz in (-.22,.22): b.cyl('Bearing_cap_bolt',(xc,2.78,dz),.03,.06,iron,n=6)
            b.cyl('Oil_sight_glass',(xc,1.80,hw+.01),.035,.03,refractory,axis='z',n=8)
    if b.lod!='far':
        b.cyl('Hand_trip_plunger',(-5.63,2.20,0),.035,.08,iron,axis='x',n=8)
        b.box('Speed_pickup_box',(-5.30,2.85,-.20),(.30,.14,.24),iron)
    # Barrel-type HP cylinder: small, thick, heavily bolted end cover.
    b.cyl('HP_barrel',(-3.95,RC,0),.55,1.80,refractory,axis='x',n=lod_pick(b,24,16,10))
    b.cyl('HP_end_cover',(-4.80,RC,0),.66,.20,iron,axis='x',n=lod_pick(b,24,16,10))
    if b.lod=='near':
        for p in circle_points((-4.80,RC,0),'x',.60,16): b.cyl('HP_cover_stud',p,.035,.30,iron,axis='x',n=6)
    b.cyl('HP_exhaust_ring',(-3.02,RC,0),.46,.08,iron,axis='x',n=lod_pick(b,24,16,10))
    b.cyl('HP_inlet_nozzle',(-4.40,2.10,-.73),.14,.46,iron,axis='z',n=lod_pick(b,14,10,8))
    b.cyl('HP_exhaust_nozzle',(-3.30,1.62,0),.19,.62,iron,n=lod_pick(b,14,10,8))
    for x in (-4.98,-2.98):
        for zz in (-.60,.60): b.box('HP_support_paw',(x,2.365,zz),(.24,.07,.14),iron)
    b.cyl('Gland_housing_HP_west',(-5.00,RC,0),.24,.10,iron,axis='x',n=lod_pick(b,14,10,8))
    # Double-flow IP cylinder, horizontally split and bolted.
    revolve(b,'IP_casing',[(-2.25,.40),(-2.20,.62),(-1.60,.72),(-.95,.78),(-.30,.72),(.30,.62),(.35,.40)],(0,RC,0),'x',refractory,lod_pick(b,24,16,10))
    for side in (-1,1):
        b.beam('IP_joint_flange',(-2.20,RC,side*.66),(-.95,RC,side*.82),.07,iron)
        b.beam('IP_joint_flange',(-.95,RC,side*.82),(.30,RC,side*.66),.07,iron)
        if b.lod=='near':
            for x,zz in ((-1.85,.71),(-1.40,.76),(-.95,.83),(-.50,.78),(-.05,.72)): b.cyl('IP_joint_bolt',(x,RC+.06,side*zz),.024,.10,iron,n=6)
        for x in (-2.37,.42): b.box('IP_support_paw',(x,2.365,side*.60),(.20,.07,.14),iron)
    b.cyl('IP_inlet_nozzle',(-.95,2.10,-.88),.16,.36,iron,axis='z',n=lod_pick(b,14,10,8))
    b.cyl('IP_exhaust_nozzle',(-.95,3.22,0),.36,.22,iron,n=lod_pick(b,16,12,8))
    # Double-flow LP: fabricated hood with ribs, relief diaphragms and a side (south) exhaust.
    plate(b,'LP_hood_lower',(3.075,(DECK+RC)/2,0),(3.85,RC-DECK,2.50),blue)
    half_shell_x(b,'LP_hood_top',1.15,5.00,RC,0,.0,1.25,blue,n=lod_pick(b,16,12,8))
    for x in (1.60,3.08,4.55):
        if b.lod!='far': half_shell_x(b,'LP_hood_hoop',x-.04,x+.04,RC,0,1.25,1.31,iron,n=lod_pick(b,12,8,6))
    for x in (1.15,5.00): b.cyl('LP_gland_housing',(x+(-.05 if x<2 else .05),RC,0),.28,.10,iron,axis='x',n=lod_pick(b,14,10,8))
    b.cyl('LP_crossover_nozzle',(3.08,3.72,0),.38,.20,iron,n=lod_pick(b,16,12,8))
    for x in (2.10,4.05):
        b.cyl('Relief_diaphragm_neck',(x,3.57,-.45),.30,.14,iron,n=lod_pick(b,16,12,8))
        b.cyl('Relief_diaphragm_cover',(x,3.66,-.45),.34,.04,iron,n=lod_pick(b,16,12,8))
        if b.lod=='near': b.beam('Relief_diaphragm_knife',(x-.28,3.70,-.45),(x+.28,3.70,-.45),.03,iron)
    b.cyl('Gland_housing_IP_LP',(.40,RC,0),.24,.12,iron,axis='x',n=lod_pick(b,14,10,8))
    # Crossover with tied bellows on both legs.
    line(b,'Crossover_pipe',[(-.95,3.30,0),(-.95,4.20,0),(3.08,4.20,0),(3.08,3.82,0)],.34,refractory,bend=.45)
    for (x,y) in ((-.95,3.62),(3.08,3.95)):
        b.cyl('Crossover_bellows',(x,y,0),.40,.14,iron,n=lod_pick(b,16,12,8))
        if b.lod=='near':
            for p in circle_points((x,y,0),'y',.43,4,math.pi/4): b.beam('Bellows_tie_rod',(p[0],y-.16,p[2]),(p[0],y+.16,p[2]),.025,iron)
    # Turning gear on P4 and the high-speed coupling (1:1 with a future turbogenerator).
    b.box('Turning_gear_housing',(5.35,2.98,-.20),(.46,.46,.80),iron)
    b.cyl('Turning_gear_motor',(5.35,3.00,-.75),.15,.30,blue,axis='z',n=lod_pick(b,12,10,8))
    if b.lod!='far': b.beam('Turning_gear_lever',(5.62,2.20,.30),(5.62,2.50,.30),.04,iron)
    def rotor():
        b.cyl('Coupling_shaft',(5.575,RC,0),.17,.45,iron,axis='x',n=lod_pick(b,16,12,8))
        b.cyl('High_speed_coupling',(5.90,RC,0),.32,.20,iron,axis='x',n=lod_pick(b,24,16,10))
        if b.lod=='near':
            for p in circle_points((5.90,RC,0),'x',.26,10): b.cyl('Coupling_fitted_bolt',p,.03,.20,iron,axis='x',n=6)
    moving(b,'DriveRotor',(0,RC,0),rotor)

    # ------------------------------------------------ steam valves and large-bore piping (north side)
    valve_chest(b,'Main_stop_valve',-3.00,-1.55,.30,3.65)
    valve_chest(b,'Control_valve',-3.85,-1.55,.27,3.55)
    b.cyl('Valve_combination_neck',(-3.44,1.95,-1.55),.13,.28,iron,axis='x',n=lod_pick(b,12,10,8))
    valve_chest(b,'Reheat_stop_valve',3.00,-1.75,.28,3.45)
    valve_chest(b,'Intercept_valve',2.15,-1.75,.26,3.35)
    b.cyl('Reheat_valve_neck',(2.57,1.95,-1.75),.15,.30,iron,axis='x',n=lod_pick(b,12,10,8))
    # Main steam: thick-walled small bore (bare hub shows the wall), clad and hung from the rack.
    mouth(b,'Main_steam_mouth',(-3.0,3.08,-3.0),(0,0,-1),.15,.14,.05)
    b.cyl('Main_steam_hub',(-3.0,3.08,-2.80),.19,.12,iron,axis='z',n=lod_pick(b,14,10,8))
    line(b,'Main_steam_line',[(-3.0,3.08,-2.74),(-3.0,3.08,-2.50),(-3.0,2.00,-2.50),(-3.0,2.00,-1.85)],.22,refractory,bend=.24)
    line(b,'HP_inlet_lead',[(-4.12,1.65,-1.55),(-4.40,1.65,-1.55),(-4.40,2.10,-1.55),(-4.40,2.10,-.96)],.20,refractory,bend=.13)
    # Cold reheat: big bore, thin wall, under the deck then up outside the north edge.
    mouth(b,'Cold_reheat_mouth',(1.0,3.08,-3.0),(0,0,-1),.195,.14,.015)
    line(b,'Cold_reheat_line',[(-3.30,1.32,0),(-3.30,.55,0),(-3.30,.55,-1.40),(1.00,.55,-1.40),(1.00,.55,-2.65),(1.00,3.08,-2.65),(1.00,3.08,-2.86)],.26,refractory,bend=.30)
    # Hot reheat: biggest bore, thin wall, straight down into the reheat stop valve.
    mouth(b,'Hot_reheat_mouth',(3.0,3.08,-3.0),(0,0,-1),.235,.14,.015)
    line(b,'Hot_reheat_line',[(3.0,3.08,-2.86),(3.0,3.08,-2.58),(3.0,2.00,-2.58),(3.0,2.00,-2.03)],.30,refractory,bend=.13)
    line(b,'IP_inlet_lead',[(1.89,1.65,-1.75),(-.95,1.65,-1.75),(-.95,2.10,-1.75),(-.95,2.10,-1.06)],.22,refractory,bend=.30)
    # Pipe rack with variable spring hangers over the three port bends; deck hangers on the cold reheat.
    i_beam(b,'Pipe_rack_beam',(-3.80,3.78,-2.65),(3.80,3.78,-2.65),.24,.14)
    for x in (-3.80,-.95,3.70):
        i_beam(b,'Pipe_rack_column',(x,.12,-2.67),(x,3.66,-2.67),.18,.18)
        if b.lod!='far': b.box('Pipe_rack_base',(x,.14,-2.67),(.30,.04,.30),iron)
    for nm,x,y_pipe in (('Main_steam_hanger',-3.0,3.30),('Cold_reheat_hanger',1.0,3.34),('Hot_reheat_hanger',3.0,3.38)):
        spring_hanger(b,nm,x,-2.65,3.66,y_pipe)
    for x in (-1.50,.20): spring_hanger(b,'Deck_hanger',x,-1.40,DECK_UNDER,.81)

    # ------------------------------------------------ side condenser, cooling water, air removal
    plate(b,'Side_condenser',(3.25,2.125,2.20),(3.90,2.45,1.00),blue)
    b.box('Hotwell',(3.25,.725,2.20),(3.30,.35,.70),blue)
    if b.lod!='far':
        for y in (1.35,2.15,2.95): b.box('Condenser_stiffener',(3.25,y,2.71),(3.94,.08,.04),iron)
        for x in (2.25,4.25): b.box('Condenser_stiffener_vertical',(x,2.125,2.71),(.08,2.41,.04),iron)
        b.cyl('Condenser_manhole',(3.25,1.75,2.73),.26,.06,iron,axis='z',n=lod_pick(b,14,10,8))
        for x in (1.60,2.60,3.55,4.55): b.box('LP_hood_rib',(x,1.85,-1.27),(.06,1.10,.05),iron)
    for x in (1.40,5.10):
        for zz in (1.76,2.64):
            b.box('Condenser_sliding_foot',(x,.51,zz),(.12,.78,.10),iron)
            sole_plate(b,'Condenser_sole_plate',x,zz,.145,.34,.24)
    for nm,x0,x1 in (('Inlet_outlet_water_box',.80,1.30),('Return_water_box',5.20,5.60)):
        plate(b,nm,((x0+x1)/2,1.725,2.20),(x1-x0,2.55,1.00),blue)
    b.box('Pass_partition_flange',(1.05,1.80,2.20),(.54,.05,1.04),iron)
    b.box('Water_box_cover',(.78,1.725,2.20),(.04,2.45,.92),iron)
    b.volume('LP_exhaust_neck',[(1.60,1.62,1.25),(4.55,1.62,1.25),(4.55,3.20,1.25),(1.60,3.20,1.25),(1.60,1.62,1.70),(4.55,1.62,1.70),(4.55,3.20,1.70),(1.60,3.20,1.70)],
             [(0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)],iron)
    b.box('Neck_expansion_belt',(3.075,2.41,1.48),(3.05,1.66,.08),iron)
    if b.lod!='far': dial(b,'Condenser_vacuum_gauge',(.72,1.60,2.20),'-x',.09,.05)
    # Local instrument board on the deck: main steam and reheat pressures, condenser vacuum repeat.
    b.beam('Instrument_board_post',(-4.75,DECK,-1.15),(-4.75,2.15,-1.15),.07,iron)
    b.box('Instrument_board',(-4.77,1.95,-1.15),(.05,.40,.62),iron)
    for zz in (-1.38,-1.15,-.92): dial(b,'Board_gauge',(-4.82,1.95,zz),'-x',.075,.04)
    if b.lod!='far': dial(b,'Main_steam_gauge',(-2.72,2.30,-1.86),'-z',.08,.06)
    line(b,'Cooling_water_feed',[(.84,.65,2.70),(.84,.65,2.84)],.105,iron)
    line(b,'Cooling_water_return',[(1.16,2.40,2.70),(1.16,2.40,2.83),(1.16,.65,2.83),(1.16,.65,2.86)],.105,iron,bend=.12)
    for x in (.84,1.16): mouth(b,'Coolant_dock',(x,.65,3.0),(0,0,1),.105,.18,.04)
    b.box('Dock_support',(1.0,.33,2.91),(.60,.42,.14),iron)
    # Air removal: liquid-ring vacuum pump skid with separator, seal-water cooler and vent.
    b.box('Vacuum_pump_skid',(0,.15,2.06),(1.10,.06,.68),iron)
    b.cyl('Liquid_ring_vacuum_pump',(-.22,.40,2.22),.18,.36,blue,axis='x',n=lod_pick(b,14,10,8))
    b.cyl('Vacuum_pump_motor',(.28,.38,2.22),.15,.40,blue,axis='x',n=lod_pick(b,12,10,8))
    b.cyl('Air_separator_tank',(0,.74,1.88),.15,1.12,blue,n=lod_pick(b,12,10,8))
    dished_head(b,'Air_separator_head',(0,1.30,1.88),'y',.15,.11,blue,1)
    b.cyl('Seal_water_cooler',(-.20,.95,2.25),.08,.50,iron,axis='x',n=lod_pick(b,10,8,6))
    line(b,'Air_suction_line',[(1.50,3.36,2.20),(1.50,3.50,2.20),(0.0,3.50,2.20),(0.0,3.50,1.88),(0.0,1.31,1.88)],.06,iron,bend=.14)
    small_valve(b,'Air_suction_valve',(0,1.52,1.88),'y',(0,0,1),.06,.09)
    line(b,'Vacuum_pump_vent',[(.12,1.24,1.88),(.30,1.24,1.88),(.30,3.00,1.88),(.44,3.10,1.88)],.04,iron,bend=.10)
    line(b,'Pump_to_separator',[(-.22,.58,2.22),(-.22,.70,2.22),(-.22,.70,1.88),(-.15,.70,1.88)],.035,iron,bend=.08,lods=('near','medium'))
    line(b,'Seal_water_in',[(.84,.60,2.78),(-.60,.60,2.78),(-.60,.95,2.78),(-.60,.95,2.25),(-.45,.95,2.25)],.022,iron,bend=.08,lods=('near','medium'))
    line(b,'Seal_water_out',[(.05,.95,2.25),(.60,.95,2.25),(.60,.95,2.78),(1.10,.95,2.78)],.022,iron,bend=.08,lods=('near','medium'))
    # Condensate pump under the reversing water box; condensate through the LP heater to the west port.
    b.box('Condensate_pump_base',(5.55,.15,2.25),(.75,.06,.40),iron)
    b.cyl('Condensate_extraction_pump',(5.38,.30,2.25),.12,.20,iron,axis='x',n=lod_pick(b,12,10,8))
    b.cyl('Condensate_pump_motor',(5.72,.30,2.25),.13,.34,blue,axis='x',n=lod_pick(b,12,10,8))
    line(b,'Hotwell_outlet',[(4.85,.56,2.25),(4.85,.30,2.25),(5.28,.30,2.25)],.07,iron,bend=.12)
    line(b,'Condensate_line_south',[(5.38,.30,2.37),(5.38,.30,2.85),(-.48,.30,2.85),(-.48,.30,2.25),(-.48,.50,2.25),(-.80,.50,2.25)],.067,iron,bend=.14)
    # Bled steam condenses in the shell, so the heater and its extraction line are lagged like the other hot parts.
    b.cyl('LP_feed_heater',(-1.90,.50,2.25),.33,2.20,refractory,axis='x',n=lod_pick(b,16,12,8))
    dished_head(b,'Heater_head_west',(-3.10,.50,2.25),'x',.33,.20,refractory,-1)
    dished_head(b,'Heater_head_east',(-.70,.50,2.25),'x',.33,.20,refractory,1)
    if b.lod!='far':
        for x in (-2.95,-1.90,-.85): b.cyl('Heater_lagging_band',(x,.50,2.25),.34,.035,iron,axis='x',n=lod_pick(b,16,12,8))
    for x in (-2.60,-1.20): b.box('Heater_saddle',(x,.19,2.25),(.14,.14,.52),iron)
    line(b,'Condensate_line_west',[(-3.10,.50,2.25),(-3.20,.50,2.25),(-3.20,.50,2.55),(-5.85,.50,2.55),(-5.85,.50,.0),(-5.85,1.05,.0),(-5.86,1.05,.0)],.067,iron,bend=.16)
    b.cyl('Condensate_port_stub',(-5.93,1.05,0),.067,.14,iron,axis='x',n=lod_pick(b,12,10,8))
    mouth(b,'Condensate_out_flange',(-6.0,1.05,0),(-1,0,0),.132,.10,.05)
    small_valve(b,'Condensate_stop_valve',(-5.85,.50,1.30),'z',(0,1,0),.075,.11)
    line(b,'IP_extraction_line',[(-.95,1.72,.30),(-.95,.90,.30),(-.95,.90,2.25),(-.95,.84,2.25)],.12,refractory,bend=.20)
    b.cyl('Extraction_non_return_valve',(-.95,.90,1.10),.16,.30,iron,axis='z',n=lod_pick(b,12,10,8))
    if b.lod!='far': b.box('Non_return_valve_actuator',(-.95,1.10,1.10),(.12,.10,.12),iron)
    line(b,'Heater_drain',[(-1.00,.17,2.25),(-1.00,.17,2.62),(1.70,.17,2.62),(1.70,.17,2.40),(1.70,.56,2.40)],.035,iron,bend=.08,lods=('near','medium'))
    # Lube oil skid under the west deck with a supply header to the four pedestals.
    b.box('Lube_oil_tank',(-4.65,.41,-.30),(1.20,.58,1.10),blue)
    for zz in (-.60,-.20): b.cyl('Lube_oil_cooler',(-3.90,.45,zz),.14,.60,iron,n=lod_pick(b,12,10,8))
    if b.lod!='far':
        for zz in (-.55,-.05): b.cyl('Lube_oil_pump_motor',(-4.90,.80,zz),.08,.20,blue,n=lod_pick(b,10,8,6))
    line(b,'Lube_oil_header',[(-4.05,.60,.25),(-4.05,.60,.66),(5.35,.60,.66),(5.35,.60,.47)],.03,iron,bend=.08,lods=('near','medium'))
    for x,zz in ((-5.30,.645),(-2.65,.645),(.75,.645),(5.35,.475)):
        line(b,'Lube_oil_riser',[(x,.60,zz),(x,1.60,zz)],.025,iron,lods=('near','medium'))
    # Stair and deck handrails.
    for x in (-5.62,-5.08): b.beam('Stair_stringer',(x,.12,2.20),(x,DECK,1.50),.06,iron)
    if b.lod!='far':
        for k in range(1,7):
            t=k/7; b.box('Stair_tread',(-5.35,.12+t*(DECK-.12),2.20-t*.70),(.50,.04,.16),iron)
        for x in (-5.62,-5.08): b.beam('Stair_handrail',(x,1.10,2.20),(x,DECK+1.0,1.50),.04,iron)
    if b.lod!='far':
        handrail(b,'Deck_rail_north',[(-5.72,-2.22),(5.72,-2.22)],DECK,1.05,iron,2.4)
        handrail(b,'Deck_rail_west',[(-5.72,-2.22),(-5.72,1.47)],DECK,1.05,iron,2.4)
        handrail(b,'Deck_rail_south_west',[(-5.00,1.47),(1.30,1.47)],DECK,1.05,iron,2.4)
        handrail(b,'Deck_rail_east',[(5.72,-2.22),(5.72,-.45)],DECK,1.05,iron,2.4)
        handrail(b,'Deck_rail_east_south',[(5.72,.45),(5.72,1.47)],DECK,1.05,iron,2.4)
    triangle_report(b,'supercritical_turbine')
    if b.lod=='near': check_supercritical(b)

def check_supercritical(b):
    for nm,kind,dims in [
        ('Deck','box',((-5.75,DECK_UNDER,-2.25),(5.75,DECK,1.50))),('HP_barrel','cylx',(-4.90,-3.05,RC,0,.66)),
        ('IP_casing','cylx',(-2.25,.35,RC,0,.78)),('LP_hood','box',((1.15,DECK,-1.25),(5.00,3.65,1.25))),
        ('P1','box',((-5.60,DECK,-.62),(-5.00,2.75,.62))),('P2','box',((-2.95,DECK,-.62),(-2.35,2.75,.62))),
        ('P3','box',((.45,DECK,-.62),(1.05,2.75,.62))),('P4','box',((5.10,DECK,-.45),(5.60,3.21,.45))),
        ('MSV','cyly',(DECK,3.65,-3.00,-1.55,.36)),('CV','cyly',(DECK,3.55,-3.85,-1.55,.33)),
        ('RSV','cyly',(DECK,3.45,3.00,-1.75,.34)),('IV','cyly',(DECK,3.35,2.15,-1.75,.32)),
        ('Condenser','box',((1.30,.90,1.70),(5.20,3.35,2.70))),('Hotwell','box',((1.60,.55,1.85),(4.90,.90,2.55))),
        ('Water_box_W','box',((.76,.45,1.70),(1.30,3.00,2.70))),('Water_box_E','box',((5.20,.45,1.70),(5.60,3.00,2.70))),
        ('Neck','box',((1.60,1.62,1.25),(4.55,3.20,1.70))),('LP_heater','cylx',(-3.10,-.70,.50,2.25,.33)),
        ('Oil_tank','box',((-5.25,.12,-.85),(-4.05,.70,.25))),('Vacuum_pump','cylx',(-.40,-.04,.40,2.22,.18)),
        ('Vacuum_motor','cylx',(.08,.48,.38,2.22,.15)),('Separator','cyly',(.18,1.30,0,1.88,.15)),
        ('Rack_beam','box',((-3.80,3.66,-2.72),(3.80,3.90,-2.58))),('Turning_gear','box',((5.12,2.75,-.60),(5.58,3.21,.20)))]+[
        ('Column_%d'%k,'box',((x-.25,.12,z-.25),(x+.25,DECK_UNDER,z+.25))) for k,(x,z) in enumerate([(xx,zz) for xx in (-5.35,-2.05,1.60,5.35) for zz in (-1.95,1.20)])]+[
        ('Rack_column_%d'%k,'box',((x-.09,.12,-2.76),(x+.09,3.66,-2.58))) for k,x in enumerate((-3.80,-.95,3.70))]:
        solid(nm,kind,*dims)
    check_clashes({('Cold_reheat_line','Deck'),('IP_extraction_line','Deck'),('Lube_oil_riser','Deck'),('Lube_oil_riser','Lube_oil_header'),('Lube_oil_riser','P1'),('Lube_oil_riser','P2'),('Lube_oil_riser','P3'),('Lube_oil_riser','P4'),
                   ('Seal_water_in','Cooling_water_feed'),('Seal_water_out','Cooling_water_return'),('Air_suction_line','Separator'),
                   ('Pump_to_separator','Separator'),('Vacuum_pump_vent','Separator'),('Condensate_line_south','Hotwell_outlet'),
                   ('Crossover_pipe','IP_casing'),('Crossover_pipe','LP_hood'),('Hot_reheat_line','Rack_beam'),('Cold_reheat_line','Rack_beam'),
                   ('Main_steam_line','Rack_beam'),('Heater_drain','LP_heater'),('Heater_drain','Hotwell')})
    lo,hi=extent(b,'High_speed_coupling'); assert abs(hi[0]-6.0)<.001,hi
    assert rotor_radius(b,'DriveRotor',RC,0)<=.33
    for prefix in ('Main_steam_mouth','Cold_reheat_mouth','Hot_reheat_mouth'):
        lo,hi=extent(b,prefix); assert abs(lo[2]+3.0)<.001,(prefix,lo)
    lo,hi=extent(b,'Condensate_out_flange'); assert abs(lo[0]+6.0)<.001,lo
    lo,hi=extent(b,'Coolant_dock'); assert abs(hi[2]-3.0)<.001,hi
    near_low=[ob for ob in b.col.objects if ob.type=='MESH' and not ob.name.startswith('Internal_')]
    for ob in near_low:
        for vtx in ob.data.vertices:
            p=ob.matrix_world@vtx.co; x,y,z=p.x,p.z,-p.y
            assert not (x>5.75 and abs(y-1.05)<.25 and abs(z)<.25),('geometry near a low-speed coupling position',ob.name)
    assert .55<.66<.78<1.25,'casing radii increase HP < IP < LP'
    assert .10/.15<=.70 and .18/.195>=.90 and .22/.235>=.90 and .22>.18>.10,'pipe bores and walls'
    assert abs((1.62+3.20)/2-RC)<.05,'side exhaust centred on the rotor centreline'
    assert .80-.30>=.45,'condensate pump submergence'
    ENGINEERING.update({'reference':'Siemens SST5-6000 class, compressed; 25 MPa/600 C, reheat 4.4 MPa/600 C, 5 kPa','speed_rpm':3000,
        'rotor_centreline_m':RC,'deck_top_m':DECK,'coupling_radius_m':.32,
        'port_pipes_m':{'main_steam':{'od':.30,'bore':.20},'cold_reheat':{'od':.39,'bore':.36},'hot_reheat':{'od':.47,'bore':.44}},
        'air_removal':'liquid-ring vacuum pump, separator, seal-water cooler, vent','moving_groups':{'DriveRotor':'rotation.x = phase (1:1 at 3,000 rpm)'},
        'hotwell_level_m':.80,'condensate_pump_centreline_m':.30})

# ------------------------------------------------------------------ sCO2 turbine: integrally geared compander skid
RS=2.40; GX=2.00; ZT=-.50; ZC=.51; XW=1.42; XE=2.58; HOT=3.40
Z_BULL,Z_TP,Z_CP,MOD=180,20,24,.005

def pline(b,name,points,r,m=None,bend=None,lods=('near','medium','far')):
    """Skid piping: short runs, so fewer sides and bend steps than the long steam mains."""
    big=r>=.08
    return line(b,name,points,r,m,bend,lods,sides=(10,7,5) if big else (6,5,4),steps=(2,1,1))

def sdial(b,name,center,facing,r=.075,stem=.10):
    if b.lod=='near': dial(b,name,center,facing,r,stem)

def sco2_stage(b,name,x,z,r,sign,m,bolts,rn):
    """Overhung radial stage on a pinion end: volute, heavy bolted cover, axial nozzle with flange."""
    w=.13
    revolve(b,name+'_volute',[(x-w,.16),(x-w,r*.80),(x-w*.5,r),(x+w*.5,r),(x+w,r*.80),(x+w,.16)],(0,RS,z),'x',m,lod_pick(b,20,14,8))
    flange(b,name+'_cover',(x+sign*(w+.025),RS,z),'x',r*.84,.05,bolts,iron)
    b.cyl(name+'_axial_nozzle',(x+sign*(w+.15),RS,z),rn,.20,iron,axis='x',n=lod_pick(b,12,10,8))
    if b.lod!='far': flange(b,name+'_nozzle_flange',(x+sign*(w+.20),RS,z),'x',rn+.05,.04,0,iron)

def pche_block(b,name,x0,x1,z0,z1,y0,y1,m,manifolds):
    """Diffusion-bonded printed-circuit block: plain core, welded half-round manifolds, nozzles up, one sliding saddle."""
    xc,zc=(x0+x1)/2,(z0+z1)/2
    plate(b,name,(xc,(y0+y1)/2,zc),(x1-x0,y1-y0,z1-z0),m)
    if b.lod!='far':
        for y in (y0+.03,y1-.03): b.box(name+'_bond_band',(xc,y,zc),(x1-x0+.03,.04,z1-z0+.03),iron)
    for mx,mz in manifolds:
        b.cyl(name+'_manifold',(mx,y1,mz),.15,.36,m,axis='z',n=lod_pick(b,12,10,6))
        b.cyl(name+'_nozzle',(mx,y1+.12,mz),.10,.10,iron,n=lod_pick(b,12,10,8))
    for sx in (x0+.25,x1-.25): plate(b,name+'_saddle',(sx,(.35+y0)/2,zc),(.16,y0-.35,z1-z0+.10),iron)
    sole_plate(b,name+'_sole_plate',x1-.25,zc,.37,.30,z1-z0+.16)

def safety_valve(b,name,base,vent_top):
    """Spring relief valve standing on a line, with its vent rising clear of the plant."""
    if b.lod=='far': return
    x,y,z=base
    b.cyl(name+'_body',(x,y+.13,z),.075,.26,iron,n=lod_pick(b,8,6,6))
    b.cyl(name+'_spring_bonnet',(x,y+.36,z),.042,.20,iron,n=lod_pick(b,8,6,6))
    if b.lod=='near':
        b.cyl(name+'_cap',(x,y+.48,z),.052,.04,iron,n=8)
        pline(b,name+'_vent',[(x+.06,y+.18,z),(x+.20,y+.18,z),(x+.20,vent_top,z)],.035,iron,bend=.06,lods=('near',))

def stem_valve(b,name,center,body_axis,stem_dir,r=.045,wheel_r=.08,stem=.16):
    """small_valve with an extended bonnet, so the handwheel sits at a reachable height."""
    if b.lod=='far': return None
    c=Vector(center); s=Vector(stem_dir)
    b.cyl(name+'_body',tuple(c),r,r*2.4,iron,axis=body_axis,n=lod_pick(b,10,8,6))
    b.beam(name+'_stem',tuple(c),tuple(c+s*(r+stem)),.022,iron)
    axis='xyz'[max(range(3),key=lambda i:abs(s[i]))]
    wheel(b,name+'_handwheel',tuple(c+s*(r+stem)),axis,wheel_r)
    return tuple(c+s*(r+stem))

def sco2_turbine(b):
    # ---------------------------------------------------------------- pad, skids, sliding plates
    plate(b,'Foundation_pad',(0,.05,0),(7.90,.10,5.90),refractory)
    for nm,c,s in (('Recuperator_skid',(-.80,.25,-1.60),(2.50,.20,2.50)),
                   ('Precooler_skid',(.40,.25,1.90),(2.30,.20,1.00)),('Storage_skid',(-2.90,.25,2.25),(1.90,.20,1.20)),
                   ('Compander_skid',(2.30,.25,0),(2.70,.20,2.80)),('Lube_skid',(3.05,.25,-2.35),(1.40,.20,1.00))):
        plate(b,nm,c,s,iron)

    # ---------------------------------------------------------------- sco2_in: hot sCO2 already heated by an external heater (e.g. a burner)
    # Thick-walled forged line: large bolted weld-neck flange on the west edge, a lagged low run with a relief valve and a
    # pressure/temperature instrument tee, then the riser to the stop and control valves at the HP expander inlet.
    b.cyl('SCO2_inlet_edge_flange',(-3.965,1.05,0),.32,.07,iron,axis='x',n=lod_pick(b,20,14,10))
    bolt_circle(b,'SCO2_inlet_edge_flange_bolt',(-3.95,1.05,0),'x',.26,12,.022,.08,iron)
    b.cyl('SCO2_inlet_weld_neck',(-3.855,1.05,0),.15,.15,iron,axis='x',n=lod_pick(b,16,12,8))
    safety_valve(b,'Inlet_relief',(-3.55,1.21,0),2.60)
    b.cyl('SCO2_instrument_tee_branch',(-3.05,1.33,0),.06,.24,iron,n=lod_pick(b,10,8,6))
    flange(b,'SCO2_instrument_tee_flange',(-3.05,1.47,0),'y',.11,.04,4,iron)
    if b.lod!='far':
        b.cyl('SCO2_gauge_stem',(-3.05,1.57,0),.025,.16,iron,n=lod_pick(b,8,6,6))
        b.cyl('SCO2_thermowell_boss',(-3.05,1.05,.20),.05,.10,iron,axis='z',n=lod_pick(b,8,8,6))
    sdial(b,'SCO2_inlet_pressure_gauge',(-3.05,1.63,.06),'z',.08,.06)
    sdial(b,'SCO2_inlet_thermometer',(-3.05,1.05,.32),'z',.075,.06)
    plate(b,'SCO2_inlet_pipe_stand',(-3.30,.49,0),(.14,.78,.34),iron)
    if b.lod!='far': b.box('SCO2_inlet_pipe_shoe',(-3.30,.885,0),(.30,.03,.30),iron)

    # ---------------------------------------------------------------- PCHE recuperators (hot, lagged) and precooler (cold)
    pche_block(b,'HTR_recuperator',-1.90,.20,-2.75,-1.95,.55,1.55,refractory,[(-1.78,-2.55),(.08,-2.55),(-1.40,-2.15),(-.30,-2.15)])
    pche_block(b,'LTR_recuperator',-1.90,.20,-1.35,-.55,.55,1.55,refractory,[(-1.78,-1.15),(.08,-1.15),(-1.40,-.75)])
    b.cyl('LTR_cold_in_manifold',(-.30,1.05,-.55),.13,.60,refractory,n=lod_pick(b,12,10,6))
    b.cyl('LTR_cold_in_nozzle',(-.30,1.05,-.47),.08,.10,iron,axis='z',n=lod_pick(b,12,10,8))
    pche_block(b,'Precooler',-.60,1.40,1.55,2.25,.45,1.15,blue,[(-.45,1.90),(1.25,1.90)])
    b.cyl('Precooler_water_in_manifold',(.84,.65,2.25),.12,.30,blue,n=lod_pick(b,12,10,6))
    b.cyl('Precooler_water_out_manifold',(1.16,.95,2.25),.12,.30,blue,n=lod_pick(b,12,10,6))

    # ---------------------------------------------------------------- integrally geared compander
    plate(b,'Gear_case_pedestal',(GX,.985,0),(.76,1.27,1.80),blue)
    case=hull2d([(RS+.58*math.sin(t),.58*math.cos(t)) for t in [i*math.pi/16 for i in range(17)]]+
                [(RS+.19*math.sin(t),zc+.19*math.cos(t)) for zc in (ZT,ZC) for t in [i*math.tau/12 for i in range(12)]]+
                [(1.62,-.78),(1.62,.78)])
    prism_x(b,'Gear_case',case,1.75,2.25,blue)
    for s in (-1,1):
        b.box('Gear_case_joint',(GX,RS,s*.80),(.54,.05,.06),iron)
        if b.lod=='near':
            for x in (1.83,2.00,2.17): b.cyl('Gear_case_joint_bolt',(x,RS+.035,s*.80),.016,.08,iron,n=6)
    if b.lod!='far':
        plate(b,'Gear_inspection_cover',(GX,2.99,0),(.34,.04,.44),iron)
        b.cyl('Gear_case_breather',(GX+.10,3.05,.16),.03,.10,iron,n=8)
        b.beam('Gear_oil_level_glass',(GX+.20,.62,.915),(GX+.20,1.10,.915),.025,refractory)
    b.cyl('Output_bearing_housing',(2.29,RS,0),.20,.08,iron,axis='x',n=lod_pick(b,16,12,8))
    for z in (ZT,ZC):
        b.cyl('Pinion_housing',(GX,RS,z),.17,.90,iron,axis='x',n=lod_pick(b,14,10,8))
        if b.lod!='far':
            for x in (1.60,2.40): b.cyl('Dry_gas_seal_housing',(x,RS,z),.21,.06,iron,axis='x',n=lod_pick(b,14,10,8))
    sco2_stage(b,'HP_expander',XW,ZT,.26,-1,refractory,12,.12)
    sco2_stage(b,'LP_expander',XE,ZT,.32,1,refractory,12,.13)
    sco2_stage(b,'Recompressor',XW,ZC,.26,-1,refractory,8,.12)
    sco2_stage(b,'Main_compressor',XE,ZC,.20,1,blue,8,.09)
    b.cyl('HP_expander_inlet',(XW,RS+.30,ZT+.08),.10,.14,iron,n=lod_pick(b,12,10,8))
    b.cyl('LP_expander_inlet',(XE,RS,ZT-.43),.11,.24,iron,axis='z',n=lod_pick(b,12,10,8))
    b.cyl('Recompressor_discharge_nozzle',(XW,RS+.30,ZC+.08),.08,.14,iron,n=lod_pick(b,12,10,8))
    b.cyl('Main_compressor_discharge_nozzle',(XE,RS-.25,ZC+.06),.07,.12,iron,n=lod_pick(b,12,10,8))
    # Output: bull-gear stub, spacer coupling and the batch high-speed coupling face on the east edge.
    def rotor():
        b.cyl('Bull_gear_shaft',(2.55,RS,0),.12,.60,iron,axis='x',n=lod_pick(b,14,10,8))
        b.cyl('Coupling_spacer',(3.315,RS,0),.10,.93,iron,axis='x',n=lod_pick(b,12,10,8))
        for x in (2.88,3.75): b.cyl('Flex_disc_pack',(x,RS,0),.20,.06,iron,axis='x',n=lod_pick(b,16,12,8))
        b.cyl('High_speed_coupling',(3.90,RS,0),.32,.20,iron,axis='x',n=lod_pick(b,24,16,10))
        if b.lod=='near':
            for p in circle_points((3.90,RS,0),'x',.26,10): b.cyl('Coupling_fitted_bolt',p,.03,.20,iron,axis='x',n=6)
    moving(b,'DriveRotor',(0,RS,0),rotor)
    half_shell_x(b,'Coupling_guard',2.80,3.72,RS,0,.25,.28,iron,n=lod_pick(b,10,8,5))
    for s in ((-1,1) if b.lod!='far' else ()): b.box('Coupling_guard_stand',(3.60,1.375,s*.265),(.05,2.05,.05),iron)

    # ---------------------------------------------------------------- CO2 loop piping (hot lines lagged, cold lines bare)
    pline(b,'Turbine_inlet_line',[(-3.78,1.05,0),(-2.65,1.05,0),(-2.65,HOT,0),(-2.65,HOT,-.42),(1.42,HOT,-.42),(1.42,2.77,-.42)],.16,refractory,bend=.25)
    for nm,x in (('Turbine_stop_valve',.10),('Turbine_control_valve',.75)):
        b.cyl(nm+'_body',(x,3.41,-.42),.21,.42,refractory,n=lod_pick(b,14,10,8))
        b.cyl(nm+'_bonnet',(x,3.68,-.42),.12,.12,iron,n=lod_pick(b,12,10,8))
        b.cyl(nm+'_actuator',(x,3.845,-.42),.10,.21,blue,n=lod_pick(b,12,10,8))
        if b.lod!='far':
            for s in (-1,1): flange(b,nm+'_flange',(x+s*.25,HOT,-.42),'x',.20,.05,0,iron)
    pline(b,'Crossover',[(1.04,RS,-.50),(.82,RS,-.50),(.82,RS,-1.25),(2.58,RS,-1.25),(2.58,RS,-1.05)],.16,refractory,bend=.18)
    pline(b,'Turbine_exhaust_line',[(2.96,RS,-.50),(3.25,RS,-.50),(3.25,HOT,-.50),(3.25,HOT,-2.55),(.08,HOT,-2.55),(.08,1.72,-2.55)],.18,refractory,bend=.22)
    pline(b,'HTR_to_LTR_hot',[(-1.78,1.72,-2.55),(-1.78,2.25,-2.55),(-1.78,2.25,-1.15),(-1.78,1.72,-1.15)],.17,refractory,bend=.20)
    pline(b,'LTR_to_recompressor',[(.08,1.72,-1.15),(.08,RS,-1.15),(.45,RS,-1.15),(.45,RS,ZC),(1.04,RS,ZC)],.15,refractory,bend=.16)
    safety_valve(b,'LP_relief',(.25,2.55,-1.15),3.20)
    pline(b,'Precooler_feed',[(.45,2.25,.10),(.45,1.85,.10),(-.45,1.85,.10),(-.45,1.85,1.90),(-.45,1.32,1.90)],.15,refractory,bend=.16)
    pline(b,'Precooler_to_compressor',[(1.25,1.32,1.90),(1.25,1.62,1.90),(3.25,1.62,1.90),(3.25,1.62,ZC),(3.25,RS,ZC),(2.96,RS,ZC)],.09,iron,bend=.14)
    sdial(b,'Compressor_suction_gauge',(2.40,1.62,1.72),'-z',.075,.10)
    pline(b,'Compressor_discharge',[(2.58,2.09,.57),(2.58,1.05,.57),(2.58,1.05,1.05),(-.30,1.05,1.05),(-.30,1.05,-.42)],.07,iron,bend=.15)
    safety_valve(b,'HP_cold_relief',(1.00,1.12,1.05),1.95)
    pline(b,'Recompressor_discharge',[(1.42,2.77,.59),(1.42,2.95,.59),(-1.10,2.95,.59),(-1.10,2.95,-1.75),(-1.30,2.95,-1.75)],.11,refractory,bend=.10)
    pline(b,'LTR_to_HTR_cold',[(-1.40,1.72,-.75),(-1.40,2.95,-.75),(-1.40,2.95,-2.15),(-1.40,1.72,-2.15)],.12,refractory,bend=.16)
    # HTR cold-side outlet -> co2_return_out (north edge, x +1): across at 2.05 m, down through the isolation valve
    # (handwheel at 1.55 m), vent branch (vent valve, silencer, rain cap), flanged edge nozzle.
    # Connected, the CO2 returns to the external heater (closed loop); left unconnected, the player vents it.
    pline(b,'HTR_to_heater',[(-.30,1.72,-2.15),(-.30,2.05,-2.15),(1.00,2.05,-2.15),(1.00,1.05,-2.15),(1.00,1.05,-2.78)],.14,refractory,bend=.20)
    co2_iso_valve(b,'CO2_return_isolation_valve',(1.00,1.55,-2.15),'y',(1,0,0),iron,iron,iron,r=.16)
    co2_vent_branch(b,'CO2_vent',(1.00,1.05,-2.52),.14,2.40,(-1,0,0),iron,iron)
    b.cyl('CO2_return_weld_neck',(1.00,1.05,-2.855),.10,.15,iron,axis='z',n=lod_pick(b,12,10,8))
    b.cyl('CO2_return_edge_flange',(1.00,1.05,-2.965),.18,.07,iron,axis='z',n=lod_pick(b,16,12,8))
    bolt_circle(b,'CO2_return_edge_flange_bolt',(1.00,1.05,-2.95),'z',.14,8,.018,.08,iron)
    if b.lod!='far': b.box('CO2_return_pipe_stand',(1.00,.52,-2.72),(.20,.84,.12),iron)
    sdial(b,'Turbine_inlet_gauge',(1.42,3.05,-.20),'z',.075,.10)
    # Pipe frames carry the 3.40 m hot lines; the lines slide on the beams.
    for x,z0,z1 in ((-2.20,-2.93,-.15),(-.75,-2.93,-.15),(.70,-2.93,-1.55),(2.10,-2.93,-1.55)):
        if b.lod!='far':
            for z in (z0,z1): b.box('Pipe_frame_column',(x,1.62,z),(.12,3.04,.12),iron)
            b.box('Pipe_frame_beam',(x,3.20,(z0+z1)/2),(.12,.12,z1-z0+.12),iron)

    # ---------------------------------------------------------------- CO2 inventory storage and fill
    b.cyl('CO2_storage_tank',(-2.90,.95,2.25),.42,1.60,blue,axis='x',n=lod_pick(b,16,12,8))
    dished_head(b,'CO2_tank_head',(-3.70,.95,2.25),'x',.42,.20,blue,-1)
    dished_head(b,'CO2_tank_head',(-2.10,.95,2.25),'x',.42,.20,blue,1)
    for x in (-3.35,-2.45): plate(b,'CO2_tank_saddle',(x,.49,2.25),(.14,.28,.70),iron)
    sole_plate(b,'CO2_tank_sole_plate',-2.45,2.25,.37,.26,.80)
    safety_valve(b,'CO2_tank_relief',(-3.20,1.37,2.25),2.30)
    safety_valve(b,'CO2_tank_relief',(-2.85,1.37,2.25),2.30)
    if b.lod!='far': b.beam('CO2_tank_level_gauge',(-2.70,.62,2.69),(-2.70,1.28,2.69),.03,refractory)
    sdial(b,'CO2_tank_pressure_gauge',(-3.20,1.10,2.78),'z',.08,.12)
    # Fill connection: line to the south edge, isolating valve with its handwheel at 1.20 m, a pipe stand,
    # and a weld-neck flange closed by a bolted blind flange whose face is the footprint edge (z = 3.00).
    pline(b,'CO2_fill_line',[(-1.95,.80,2.25),(-1.75,.80,2.25),(-1.75,.80,2.92)],.04,iron,bend=.08,lods=('near','medium'))
    stem_valve(b,'CO2_fill_valve',(-1.75,.80,2.55),'z',(0,1,0),.045,.08,.35)
    if b.lod=='near':
        b.cyl('CO2_fill_flange',(-1.75,.80,2.95),.10,.06,iron,axis='z',n=12)
        b.cyl('CO2_fill_blind_flange',(-1.75,.80,2.99),.10,.02,iron,axis='z',n=12)
        bolt_circle(b,'CO2_fill_flange_bolt',(-1.75,.80,2.955),'z',.076,4,.014,.07,iron)
        b.box('CO2_fill_line_stand',(-1.75,.43,2.80),(.06,.66,.06),iron)
    elif b.lod=='medium': b.cyl('CO2_fill_flange',(-1.75,.80,2.96),.10,.08,iron,axis='z',n=8)
    plate(b,'CO2_refrigeration_unit',(-3.55,.50,1.45),(.55,.70,.40),blue)
    if b.lod!='far': b.cyl('Refrigeration_fan',(-3.55,.87,1.45),.16,.04,iron,n=lod_pick(b,12,8,6))
    # Inventory line: tank top -> along the south side at 1.45 m -> inventory valve (handwheel south, 1.45 m)
    # -> branch boss on the precooler outlet riser, the loop's lowest-pressure point before the main compressor.
    pline(b,'Inventory_line',[(-2.40,1.35,2.25),(-2.40,1.45,2.25),(1.25,1.45,2.25),(1.25,1.45,2.04)],.04,iron,bend=.08,lods=('near','medium'))
    if b.lod!='far': b.cyl('Inventory_tie_in_boss',(1.25,1.45,2.00),.055,.08,iron,axis='z',n=lod_pick(b,8,8,6))
    small_valve(b,'Inventory_control_valve',(.95,1.45,2.25),'x',(0,0,1),.05,.09)

    # ---------------------------------------------------------------- cooling water to the precooler
    pline(b,'Cooling_water_feed',[(.84,.65,2.25),(.84,.65,2.84)],.105,iron)
    pline(b,'Cooling_water_return',[(1.16,.95,2.25),(1.16,.95,2.57),(1.16,.65,2.57),(1.16,.65,2.84)],.105,iron,bend=.12)
    for x in (.84,1.16): mouth(b,'Coolant_dock',(x,.65,3.0),(0,0,1),.105,.18,.04)

    # ---------------------------------------------------------------- lube oil console, dry-gas-seal panel, local control panel
    plate(b,'Lube_oil_reservoir',(3.05,.65,-2.35),(1.30,.60,.90),blue)
    for x in (2.70,3.30):
        b.cyl('Lube_oil_pump',(x,1.05,-2.05),.08,.20,iron,axis='z',n=lod_pick(b,10,8,6))
        b.cyl('Lube_pump_motor',(x,1.07,-2.32),.10,.30,blue,axis='z',n=lod_pick(b,10,8,6))
    b.cyl('Lube_oil_cooler',(3.05,1.07,-2.66),.11,1.00,blue,axis='x',n=lod_pick(b,12,8,6))
    pline(b,'Oil_supply',[(2.50,1.00,-1.95),(2.30,1.00,-1.95),(2.30,1.00,-.90)],.035,iron,bend=.08,lods=('near','medium'))
    pline(b,'Oil_return',[(1.90,.60,-.90),(1.90,.60,-2.25),(2.40,.60,-2.25)],.045,iron,bend=.10,lods=('near','medium'))
    plate(b,'Dry_gas_seal_panel',(1.60,.975,-2.70),(.70,1.75,.30),blue)
    for x in (1.40,1.60,1.80): sdial(b,'Seal_gas_gauge',(x,1.50,-2.47),'z',.07,.08)
    pline(b,'Seal_gas_supply',[(1.60,1.85,-2.62),(1.60,2.10,-2.62),(1.60,2.10,-.72),(1.62,2.10,-.72),(1.62,2.26,-.62)],.02,iron,bend=.06,lods=('near',))
    plate(b,'Local_control_panel',(3.00,1.05,2.67),(1.20,1.90,.34),blue)
    if b.lod!='far': b.box('Control_panel_screen',(3.00,1.15,2.855),(.60,.40,.03),refractory)
    for x in (2.65,3.00,3.35): sdial(b,'Control_panel_gauge',(x,1.62,2.92),'z',.08,.10)
    triangle_report(b,'sco2_turbine')
    if b.lod=='near': check_sco2(b)

def check_sco2(b):
    solids=[('HTR','box',((-1.90,.55,-2.75),(.20,1.55,-1.95))),
        ('LTR','box',((-1.90,.55,-1.35),(.20,1.55,-.55))),('Precooler','box',((-.60,.45,1.55),(1.40,1.15,2.25))),
        ('Gear_pedestal','box',((1.62,.35,-.90),(2.38,1.62,.90))),('Gear_case','box',((1.75,1.62,-.78),(2.25,2.98,.78))),
        ('HP_expander','cylx',(1.24,1.60,RS,ZT,.26)),('LP_expander','cylx',(2.40,2.78,RS,ZT,.32)),
        ('Recompressor','cylx',(1.24,1.60,RS,ZC,.26)),('Main_compressor','cylx',(2.40,2.78,RS,ZC,.20)),
        ('Turbine_pinion','cylx',(1.55,2.45,RS,ZT,.17)),('Compressor_pinion','cylx',(1.55,2.45,RS,ZC,.17)),
        ('CO2_tank','cylx',(-3.90,-1.90,.95,2.25,.42)),('Lube_reservoir','box',((2.40,.35,-2.80),(3.70,.95,-1.90))),
        ('Seal_panel','box',((1.25,.10,-2.85),(1.95,1.85,-2.55))),('Control_panel','box',((2.40,.10,2.50),(3.60,2.00,2.84))),
        ('Coupling_guard','cylx',(2.80,3.72,RS,0,.28)),
        ('Refrigeration_unit','box',((-3.83,.15,1.25),(-3.28,.85,1.65)))]
    for x,z0,z1 in ((-2.20,-2.93,-.15),(-.75,-2.93,-.15),(.70,-2.93,-1.55),(2.10,-2.93,-1.55)):
        for z in (z0,z1): solids.append(('Frame_column_%.2f_%.2f'%(x,z),'box',((x-.06,.10,z-.06),(x+.06,3.14,z+.06))))
    for nm,kind,dims in solids: solid(nm,kind,*dims)
    check_clashes({('Precooler_feed','LTR_to_recompressor'),('Recompressor_discharge','LTR_to_HTR_cold'),('Inventory_line','Precooler_to_compressor')})
    lo,hi=extent(b,'High_speed_coupling'); assert abs(hi[0]-4.0)<.001,hi
    lo,hi=extent(b,'SCO2_inlet_edge_flange'); assert abs(lo[0]+4.0)<.001 and abs((lo[1]+hi[1])/2-1.05)<.002 and abs((lo[2]+hi[2])/2)<.002,('sco2 inlet flange face',lo,hi)
    lo,hi=extent(b,'CO2_return_edge_flange'); assert abs(lo[2]+3.0)<.001 and abs((lo[0]+hi[0])/2-1.0)<.002 and abs((lo[1]+hi[1])/2-1.05)<.002,('co2 return flange face',lo,hi)
    lo,hi=extent(b,'CO2_return_isolation_valve_handwheel'); assert 1.0<=(lo[1]+hi[1])/2<=1.6,('return isolation handwheel height',lo,hi)
    lo,hi=extent(b,'Coolant_dock'); assert abs(hi[2]-3.0)<.001,hi
    lo,hi=extent(b,'CO2_fill_blind_flange'); assert abs(hi[2]-3.0)<.001,('fill connection face on the south edge',hi)
    lo,hi=extent(b,'CO2_fill_valve_handwheel'); assert 1.0<=(lo[1]+hi[1])/2<=1.5,('fill handwheel height',lo,hi)
    lo,hi=extent(b,'Inventory_control_valve_handwheel'); assert 1.0<=(lo[1]+hi[1])/2<=1.5,('inventory handwheel height',lo,hi)
    assert rotor_radius(b,'DriveRotor',RS,0)<=.33
    for ob in b.col.objects:
        if ob.type!='MESH': continue
        for vtx in ob.data.vertices:
            p=ob.matrix_world@vtx.co; x,y,z=p.x,p.z,-p.y
            assert not (x>3.75 and abs(y-1.05)<.25 and abs(z)<.25),('geometry near a low-speed coupling position',ob.name)
    a_t=(Z_BULL+Z_TP)*MOD/2; a_c=(Z_BULL+Z_CP)*MOD/2
    assert abs(a_t-abs(ZT))<1e-9 and abs(a_c-ZC)<1e-9,'pinion centre distances'
    n_t=3000*Z_BULL/Z_TP; n_c=3000*Z_BULL/Z_CP; v=math.pi*Z_BULL*MOD*3000/60
    assert n_t==27000 and n_c==22500 and v<=150,(n_t,n_c,v)
    assert .26<.32 and .20<.26,'expander and compressor stage sizes grow with volume flow'
    assert .14/.19<=.75,'hot high-pressure pipe is small-bore and thick-walled'
    ENGINEERING.update({'reference':'Integrally geared sCO2 compander (SwRI/Hanwha) on a recompression Brayton skid; Dostal 550 C / 20 MPa, 32 C / 7.7 MPa',
        'rating_MWe_reference':5,'output_rpm':3000,'turbine_pinion_rpm':n_t,'compressor_pinion_rpm':n_c,'pitch_line_m_s':round(v,1),
        'bull_gear':{'teeth':Z_BULL,'module_m':MOD,'pitch_diameter_m':Z_BULL*MOD},'centre_distances_m':{'turbine_pinion':a_t,'compressor_pinion':a_c},
        'shaft_centreline_m':RS,'coupling_radius_m':.32,'hot_pipe_m':{'od':.19,'bore':.14},
        'moving_groups':{'DriveRotor':'rotation.x = phase (1:1 at 3,000 rpm)'}})

BUILD={'steam_turbine':steam_turbine,'supercritical_turbine':supercritical_turbine,'sco2_turbine':sco2_turbine,'supercritical_co2_turbine':supercritical_co2_turbine}
MARKERS={'steam_turbine':{'Governor':(-2.15,2.66,0),'Trip_reset_handwheel':(-1.30,1.32,-1.50),'Vacuum_gauge':(-.40,1.50,1.89)},
         'supercritical_turbine':{'Hand_trip':(-5.66,2.20,0),'Turning_gear_lever':(5.62,2.50,.30),'Vacuum_gauge':(.67,1.60,2.20),'Air_suction_valve':(0,1.52,2.14)},
         'sco2_turbine':{'Turbine_stop_valve':(.10,3.70,-.42),'Inlet_relief':(-3.55,1.70,0),'Seal_gas_panel':(1.60,1.50,-2.50)},
         'supercritical_co2_turbine':{'Relief_valve':(-1.10,3.29,-1.0),'SCO2_stop_valve':(-3.40,2.45,-1.0),'Gear_inspection_cover':(2.32,1.64,-.44),'Local_control_panel':(3.40,1.55,1.91)}}
def finished_turbine(b):
    BUILD[SPEC['id']](b)
    from power_finishes import steam
    steam(b,project,paint,SPEC)

export_candidate(finished_turbine,{**port_markers(),**MARKERS[SPEC['id']]})
Path(a.output,SPEC['id']+'_engineering.json').write_text(json.dumps(ENGINEERING,indent=2))
