"""Retort family candidate builder: Retort (Brick) G2 and Retort (Alloy) G3.

G2 is a coal-gas bench of fireclay retorts; G3 is an electrically heated, water-cooled inert-atmosphere retort
(hard carbon at 1000-1500 C and the pitch-binder bake) with locks at both ends.

Designs: .asset-image/batches/modules-1/<id>/design.md (see BRIEF.md there). One asset per run (--kind).
Godot metres: X east, Y up, Z south. Static models only (the retort factory has no animation).
Both rungs keep the Copper Retort contract: gas outlet east at (4, 0.45, 0) mating the Condenser.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

# Family look: the Copper Retort's dim ember glow.
_ember=ember.node_tree.nodes.get('Principled BSDF')
_ember.inputs['Base Color'].default_value=(.16,.016,.002,1)
_ember.inputs['Emission Color'].default_value=(.30,.025,.002,1)
_ember.inputs['Emission Strength'].default_value=.5

# ---------------------------------------------------------------- shared helpers
def oriented(b,name,polygons,m,tint=1.0):
    """Mesh from Godot-space polygons, each given with its outward normal (no normal guessing)."""
    verts=[]; faces=[]
    for poly,normal in polygons:
        pts=[Vector(xyz(p)) for p in poly]
        if (pts[1]-pts[0]).cross(pts[2]-pts[1]).dot(Vector(xyz(normal)))<0: pts.reverse()
        start=len(verts); verts.extend(tuple(p) for p in pts); faces.append(tuple(range(start,start+len(pts))))
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(verts,[],faces); mesh.update()
    ob=b.k.obj(name,mesh,m); decorate(ob,b.lod,tint)
    return ob

def weather(ob,fn):
    """Multiply the Weathering vertex colour by fn(x, y, z) in Godot coordinates (soot, heat tint)."""
    mesh=ob.data; attr=mesh.color_attributes['Weathering']; mw=ob.matrix_world
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            p=mw@mesh.vertices[mesh.loops[li].vertex_index].co; k=max(.05,min(1.0,fn(p.x,p.z,-p.y)))
            c=attr.data[li].color; attr.data[li].color=(c[0]*k,c[1]*k,c[2]*k,1)
    return ob

def d_outline(width,straight,segments):
    """D section: flat bottom, straight sides, semicircular crown. (u, v) with v=0 at the flat."""
    r=width/2
    return [(-r,0),(r,0)]+[(r*math.cos(math.pi*i/segments),straight+r*math.sin(math.pi*i/segments)) for i in range(segments+1)]

def prism(b,name,outline,to3d,m):
    """Closed prism between two copies of an outline; to3d(u, v, side) gives the Godot point."""
    n=len(outline); pts=[to3d(u,v,0) for u,v in outline]+[to3d(u,v,1) for u,v in outline]
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    from curved_shapes import smooth
    return smooth(b.volume(name,pts,faces,m))

def aabb(ob):
    """World-space Godot-axis bounds, straight from the mesh (bound_box can be stale mid-build)."""
    mw=ob.matrix_world; pts=[mw@v.co for v in ob.data.vertices]
    xs=[p.x for p in pts]; ys=[p.z for p in pts]; zs=[-p.y for p in pts]
    return (min(xs),min(ys),min(zs)),(max(xs),max(ys),max(zs))

def gap(a,b_):
    """Separation between two AABBs (negative when they overlap)."""
    (alo,ahi),(blo,bhi)=a,b_
    return max(max(blo[i]-ahi[i],alo[i]-bhi[i]) for i in range(3))

def named(b,prefix):
    return [ob for ob in b.col.objects if ob.name.split('.')[0].startswith(prefix)]

def port_connector(b,x_body):
    """Copper Retort connector: hollow stub from the body, bolted flange face exactly on the east edge."""
    tube(b,'Port_connector_stub',[(x_body,.45,0),(3.86,.45,0)],.255,.03,iron)
    tube(b,'Port_connector_flange',[(3.84,.45,0),(4.0,.45,0)],.43,.175,iron)
    b.cyl('Port_connector_bore',(x_body+.06,.45,0),.235,.02,dark,axis='x',n=lod_pick(b,16,12,8))
    if b.lod=='near':
        for p in circle_points((3.955,.45,0),'x',.36,8,math.pi/8): b.cyl('Port_connector_bolt',p,.034,.07,iron,axis='x',n=6)

def arc_band(b,name,cx,cz,r,y0,y1,a0,a1,n,m,outward=True):
    """Cylindrical band between two heights over an arc (degrees), normals out or in."""
    from curved_shapes import segments,smooth
    n=segments(r,b.lod,n,math.radians(a1-a0))
    polys=[]
    for i in range(n):
        p=math.radians(a0+(a1-a0)*i/n); q=math.radians(a0+(a1-a0)*(i+1)/n)
        mid=(p+q)/2; normal=(math.cos(mid)*(1 if outward else -1),0,math.sin(mid)*(1 if outward else -1))
        polys.append(([(cx+r*math.cos(p),y0,cz+r*math.sin(p)),(cx+r*math.cos(q),y0,cz+r*math.sin(q)),
                       (cx+r*math.cos(q),y1,cz+r*math.sin(q)),(cx+r*math.cos(p),y1,cz+r*math.sin(p))],normal))
    return smooth(oriented(b,name,polys,m))

def arc_plate(b,name,cx,cz,r0,r1,y,a0,a1,n,m,up=True):
    """Flat annular sector at one height (jacket roof, floor, ember bed)."""
    polys=[]
    for i in range(n):
        p=math.radians(a0+(a1-a0)*i/n); q=math.radians(a0+(a1-a0)*(i+1)/n)
        polys.append(([(cx+r0*math.cos(p),y,cz+r0*math.sin(p)),(cx+r1*math.cos(p),y,cz+r1*math.sin(p)),
                       (cx+r1*math.cos(q),y,cz+r1*math.sin(q)),(cx+r0*math.cos(q),y,cz+r0*math.sin(q))],(0,1 if up else -1,0)))
    return oriented(b,name,polys,m)

def shell_of_revolution(b,name,cx,cz,profile,m,n):
    """Loft (y, r) rings into a closed vessel shell: dished heads plus straight barrel."""
    from curved_shapes import segments
    n=segments(max(r for _,r in profile),b.lod,n)
    verts=[]
    for y,r in profile:
        for i in range(n): verts.append((cx+r*math.cos(i*math.tau/n),y,cz+r*math.sin(i*math.tau/n)))
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
    faces.append(tuple(range(n-1,-1,-1))); faces.append(tuple((len(profile)-1)*n+i for i in range(n)))
    return surface(b,name,verts,faces,m,True)

def dished_head(y_tangent,r,depth,steps,up=True):
    """2:1 ellipsoidal head profile, tangent line outward."""
    out=[]
    for i in range(steps+1):
        t=math.pi/2*i/steps
        out.append((y_tangent+(depth*math.cos(t))*(1 if up else -1),r*math.sin(t)))
    return list(reversed(out)) if up else out

# ================================================================ Retort (Brick) G2
FOOT_TOP=.10; BENCH_TOP=3.55; COPE_TOP=3.62
BX0,BX1,BZ0,BZ1=-3.45,1.15,-1.75,1.85
DECK=.55                                   # raised charging stage (BR-2)
MP_W,MP_STRAIGHT=.60,.20                   # mouthpiece D: 0.60 wide, 0.50 high
LOWER_YB,UPPER_YB=1.28,1.83                # mouthpiece flat bottoms; lid centres +0.24
LOWER_X=(-1.95,-1.15,-.35); UPPER_X=(-1.60,-.70)
PIPES=[(-2.15,-1.95,LOWER_YB),(-1.15,-1.15,LOWER_YB),(-.15,-.35,LOWER_YB),(-1.80,-1.60,UPPER_YB),(-.50,-.70,UPPER_YB)]
PIPE_Z=1.985; BRIDGE_Y=4.62
MAIN_Z=1.55; MAIN_X0,MAIN_X1=-2.45,1.05; MAIN_FLAT=3.66; MAIN_W=.56; MAIN_STRAIGHT=.24
MAIN_CROWN=MAIN_FLAT+MAIN_STRAIGHT+MAIN_W/2; MAIN_LIQUOR=3.86; DIP_END=3.80
FOUL_R=.13; FOUL_START=(MAIN_X1,4.03,MAIN_Z); ORIFICE_BOTTOM=FOUL_START[1]-FOUL_R
POT=(3.20,0.0); POT_R=.40; POT_BASE=.06; POT_TOP=1.02; POT_LIQUOR=.16; TAR_END=.10
TAR_DROP=(2.92,-.18)
VALVE_Y=1.33
BUCKSTAY_X=(-3.30,-2.63,.33,1.00)
BAY=(-2.50,.10,1.05,2.50); BAY_Z=1.73      # recessed mouth bay; the tube ends project from its back wall
OPEN_RETORT_X=-1.15                        # the retort being charged stands open over the stoke hole
CHIMNEY=(.60,-1.05); CHIMNEY_TOP=5.85

def front_soot(x,y,z):
    """Soot plumes above each mouthpiece and the producer door; darker coping edge."""
    k=1.0
    for xs,yt,s in [(x_,LOWER_YB+.50,.42) for x_ in LOWER_X]+[(x_,UPPER_YB+.50,.48) for x_ in UPPER_X]+[(-1.15,1.18,.50)]:
        d=y-yt
        if d>-.08:
            k-=s*math.exp(-((x-xs)/.30)**2)*min(1,(d+.08)/.22)*math.exp(-max(0,d-.15)/.9)
    if y>3.25: k*=1-.25*(y-3.25)/.30
    return max(.55,k)

def bench(b):
    y0,y1=FOOT_TOP,BENCH_TOP
    oriented(b,'Bench_brickwork',[
        ([(BX0,y0,BZ0),(BX1,y0,BZ0),(BX1,y1,BZ0),(BX0,y1,BZ0)],(0,0,-1)),
        ([(BX0,y0,BZ0),(BX0,y1,BZ0),(BX0,y1,BZ1),(BX0,y0,BZ1)],(-1,0,0)),
        ([(BX1,y0,BZ0),(BX1,y1,BZ0),(BX1,y1,BZ1),(BX1,y0,BZ1)],(1,0,0))],brick)
    # Front wall built as four bands around the recessed mouth bay, so no gap opens round it.
    bx0,bx1,by0,by1=BAY; cells=[]
    def band(xa,xb,ya,yb):
        if xb-xa<.01 or yb-ya<.01: return
        nx=max(1,int(round((xb-xa)/lod_pick(b,.24,.46,.80)))); ny=max(1,int(round((yb-ya)/lod_pick(b,.30,.55,.90))))
        for i in range(nx):
            for j in range(ny):
                xl=xa+(xb-xa)*i/nx; xr=xa+(xb-xa)*(i+1)/nx; yl=ya+(yb-ya)*j/ny; yu=ya+(yb-ya)*(j+1)/ny
                cells.append(([(xl,yl,BZ1),(xr,yl,BZ1),(xr,yu,BZ1),(xl,yu,BZ1)],(0,0,1)))
    band(BX0,BX1,y0,by0); band(BX0,BX1,by1,y1); band(BX0,bx0,by0,by1); band(bx1,BX1,by0,by1)
    weather(oriented(b,'Bench_front_brickwork',cells,brick),front_soot)
    weather(oriented(b,'Mouth_bay_recess',[
        ([(bx0,by0,BAY_Z),(bx1,by0,BAY_Z),(bx1,by1,BAY_Z),(bx0,by1,BAY_Z)],(0,0,1)),
        ([(bx0,by0,BAY_Z),(bx0,by1,BAY_Z),(bx0,by1,BZ1),(bx0,by0,BZ1)],(1,0,0)),
        ([(bx1,by0,BAY_Z),(bx1,by1,BAY_Z),(bx1,by1,BZ1),(bx1,by0,BZ1)],(-1,0,0)),
        ([(bx0,by0,BAY_Z),(bx1,by0,BAY_Z),(bx1,by0,BZ1),(bx0,by0,BZ1)],(0,1,0)),
        ([(bx0,by1,BAY_Z),(bx1,by1,BAY_Z),(bx1,by1,BZ1),(bx0,by1,BZ1)],(0,-1,0))],brick),front_soot)
    plate(b,'Bench_top_skim',((BX0+BX1)/2,(BENCH_TOP+COPE_TOP)/2,(BZ0+BZ1)/2),(BX1-BX0+.10,COPE_TOP-BENCH_TOP,BZ1-BZ0+.10),refractory)
    plate(b,'Footing_slab',(-1.15,FOOT_TOP/2,.40),(5.40,FOOT_TOP,5.10),refractory)
    # Hidden setting: five fireclay D retorts running back under the arch (editable file only).
    for x,yb in [(x_,LOWER_YB+.03) for x_ in LOWER_X]+[(x_,UPPER_YB+.03) for x_ in UPPER_X]:
        prism(b,'Internal_fireclay_retort',d_outline(.56,.12,4),lambda u,v,s,x=x,yb=yb:(x+u,yb+v,(-.95,BAY_Z)[s]),refractory)

def buckstays(b):
    for x in BUCKSTAY_X:
        for zf,zo in [(BZ1+.10,BZ1+.215),(BZ0-.10,BZ0-.215)]:
            if b.lod=='far': b.beam('Buckstay',(x,FOOT_TOP,zf),(x,COPE_TOP+.10,zf),.14,iron)
            else: i_beam(b,'Buckstay',(x,FOOT_TOP,zf),(x,COPE_TOP+.10,zf),.20,.12,iron)
            if b.lod=='near':
                # Tie rods run through the top course; only the nuts show on the outer flanges.
                b.cyl('Tie_rod_nut',(x,3.38,zo),.045,.05,iron,axis='z',n=6)
    if b.lod!='far':
        # Bracing rail over the upper mouthpieces, in cast brackets on the pier buckstays (Meade ch. VIII).
        for x in (-2.63,.33): b.box('Bracing_bracket',(x,2.40,2.105),(.10,.12,.12),iron)
        b.beam('Mouthpiece_bracing_rail',(-2.63,2.40,2.18),(.33,2.40,2.18),.07,iron)

def mouthpiece(b,x,yb,open_mouth=False):
    """Fireclay tube end (cream) -> bolted cast-iron mouthpiece -> luted lid: the vessel, not the brick."""
    seg=lod_pick(b,6,4,2)
    prism(b,'Fireclay_retort_end',d_outline(MP_W+.03,MP_STRAIGHT+.02,seg),lambda u,v,s:(x+u,yb-.015+v,(BAY_Z-.02,1.93)[s]),refractory)
    prism(b,'Mouthpiece_flange',d_outline(MP_W+.10,MP_STRAIGHT+.06,seg),lambda u,v,s:(x+u,yb-.03+v,(1.93,2.00)[s]),iron)
    prism(b,'Mouthpiece_body',d_outline(MP_W,MP_STRAIGHT,seg),lambda u,v,s:(x+u,yb+v,(2.00,2.12)[s]),iron)
    cy=yb+.24
    if open_mouth:
        # Charging: the lid is off, the bore and the glowing charge are visible, the lid rests on the stage.
        prism(b,'Open_retort_bore',d_outline(MP_W-.08,MP_STRAIGHT-.03,seg),lambda u,v,s:(x+u,yb+.04+v,(1.93,2.06)[s]),dark)
        b.box('Glowing_charge',(x,yb+.12,2.03),(MP_W-.14,.10,.26),ember)
        prism(b,'Removed_lid',d_outline(MP_W-.06,MP_STRAIGHT-.02,seg),lambda u,v,s:(x+.85+u,DECK+(.0,.07)[s],2.46+v*.92),iron)
        if b.lod=='near': b.beam('Removed_lid_cross_bar',(x+.51,DECK+.09,2.62),(x+1.19,DECK+.09,2.62),.05,iron)
        return
    if b.lod!='far':
        prism(b,'Mouthpiece_luting',d_outline(MP_W-.01,MP_STRAIGHT+.005,seg),lambda u,v,s:(x+u,yb+.005+v,(2.10,2.14)[s]),refractory)
        prism(b,'Mouthpiece_lid',d_outline(MP_W-.06,MP_STRAIGHT-.02,seg),lambda u,v,s:(x+u,yb+.02+v,(2.12,2.18)[s]),iron)
    else:
        prism(b,'Mouthpiece_luting',d_outline(MP_W-.01,MP_STRAIGHT+.005,seg),lambda u,v,s:(x+u,yb+.005+v,(2.10,2.14)[s]),refractory)
    b.beam('Lid_cross_bar',(x-.34,cy,2.235),(x+.34,cy,2.235),.05,iron)
    if b.lod=='near':
        for s_ in (-1,1): b.box('Lid_ear',(x+s_*.335,cy,2.17),(.05,.09,.10),iron)
        b.cyl('Lid_screw',(x,cy,2.23),.022,.13,iron,axis='z',n=6)
        b.beam('Lid_screw_handle',(x-.09,cy,2.30),(x+.09,cy,2.30),.024,iron)

def socket_top(x_pipe,x_mp,yb):
    dx=x_pipe-x_mp
    return yb+MP_STRAIGHT+math.sqrt(max(0.0,(MP_W/2)**2-dx*dx))

def gas_offtakes(b):
    for x_pipe,x_mp,yb in PIPES:
        top=socket_top(x_pipe,x_mp,yb)
        b.cyl('Standpipe_socket',(x_pipe,top+.02,PIPE_Z),.085,.14,iron,n=lod_pick(b,10,8,6))
        # Stand pipe, cast bridge piece (tight elbows) and dip pipe into the hydraulic main.
        # Far LOD keeps the pipe rack readable (BR-1): slightly thicker, same centreline.
        pipe(b,'Standpipe_bridge',[(x_pipe,top+.08,PIPE_Z),(x_pipe,BRIDGE_Y,PIPE_Z),(x_pipe,BRIDGE_Y,MAIN_Z),(x_pipe,MAIN_CROWN,MAIN_Z)],lod_pick(b,.065,.07,.09),iron,bend=.07)
        b.cyl('Internal_dip_pipe',(x_pipe,(MAIN_CROWN+DIP_END)/2,MAIN_Z),.05,MAIN_CROWN-DIP_END,iron,n=8)
        if b.lod!='far': b.cyl('Dip_pipe_flange',(x_pipe,MAIN_CROWN,MAIN_Z),.10,.04,iron,n=lod_pick(b,10,8,6))
        if b.lod=='near':
            for zc in (PIPE_Z,MAIN_Z): b.cyl('Bridge_cleaning_bonnet',(x_pipe,BRIDGE_Y+.075,zc),.07,.05,iron,n=8)
            b.cyl('Standpipe_socket_band',(x_pipe,top+.35,PIPE_Z),.08,.06,iron,n=8)

def hydraulic_main(b):
    seg=lod_pick(b,8,6,4)
    prism(b,'Hydraulic_main',d_outline(MAIN_W,MAIN_STRAIGHT,seg),lambda u,v,s:((MAIN_X0,MAIN_X1)[s],MAIN_FLAT+v,MAIN_Z+u),iron)
    b.box('Internal_main_liquor',((MAIN_X0+MAIN_X1)/2,MAIN_LIQUOR-.01,MAIN_Z),(MAIN_X1-MAIN_X0-.04,.02,MAIN_W-.04),dark)
    if b.lod!='far':
        for x in (MAIN_X0-.02,MAIN_X1+.02):
            prism(b,'Hydraulic_main_end_plate',d_outline(MAIN_W+.08,MAIN_STRAIGHT+.02,seg),lambda u,v,s,x=x:(x+(-.02,.02)[s],MAIN_FLAT-.02+v,MAIN_Z+u),iron)
    for x in (-2.15,-.70,.75): b.box('Main_stool',(x,(COPE_TOP+MAIN_FLAT)/2,MAIN_Z),(.12,MAIN_FLAT-COPE_TOP,.46),iron)
    b.box('Tar_weir_box',(.95,3.74,1.20),(.20,.16,.14),iron)

def foul_main(b):
    pipe(b,'Foul_main',[FOUL_START,(POT[0],3.99,MAIN_Z),(POT[0],3.97,POT[1]),(POT[0],VALVE_Y+.23,POT[1])],lod_pick(b,FOUL_R,FOUL_R,FOUL_R+.03),iron,bend=.35)
    valve(b,'Seal_pot_slide_valve',(POT[0],VALVE_Y,POT[1]),'y',FOUL_R,stem='z',stem_length=.30)
    pipe(b,'Foul_main_drop',[(POT[0],VALVE_Y-.20,POT[1]),(POT[0],POT_TOP-.02,POT[1])],FOUL_R,iron)
    if b.lod!='far': flange(b,'Foul_main_joint',(2.05,4.01,MAIN_Z),'x',FOUL_R+.05,.05,6)
    # Column under the high run, stone pad on the ground.
    b.beam('Foul_main_column',(2.30,.08,MAIN_Z),(2.30,3.83,MAIN_Z),.14,iron)
    b.box('Foul_main_saddle',(2.30,3.86,MAIN_Z),(.30,.06,.30),iron)
    plate(b,'Column_pad',(2.30,.04,MAIN_Z),(.40,.08,.40),refractory)
    # High-point bleeder: vents raw gas to atmosphere when isolated; chain pull at hand height.
    if b.lod!='far':
        pipe(b,'Bleeder_pipe',[(2.60,4.10,MAIN_Z),(2.60,4.55,MAIN_Z)],.04,iron)
        b.cyl('Bleeder_cap',(2.60,4.58,MAIN_Z),.06,.05,iron,n=8)
        b.box('Bleeder_cock',(2.60,4.33,MAIN_Z),(.10,.10,.10),iron)
        b.beam('Bleeder_lever',(2.60,4.33,MAIN_Z),(2.90,4.33,MAIN_Z),.03,iron)
        if b.lod=='near': b.beam('Bleeder_pull_chain',(2.90,4.31,MAIN_Z),(2.90,1.35,MAIN_Z),.015,iron)

def seal_pot(b):
    plate(b,'Seal_pot_pad',(POT[0],POT_BASE/2,POT[1]),(1.00,POT_BASE,1.00),refractory)
    b.cyl('Seal_pot',(POT[0],(POT_BASE+POT_TOP)/2,POT[1]),POT_R,POT_TOP-POT_BASE,iron,n=lod_pick(b,20,14,8))
    flange(b,'Seal_pot_cover',(POT[0],POT_TOP+.03,POT[1]),'y',POT_R+.04,.06,12 if b.lod=='near' else 0)
    if b.lod=='near':
        for y in (.30,.80): b.cyl('Seal_pot_band',(POT[0],y,POT[1]),POT_R+.015,.04,iron,n=20)
    b.box('Internal_pot_liquor',(POT[0],POT_LIQUOR-.01,POT[1]),(.70,.02,.70),dark)
    # Tar drain cock and blanked tar outlet on the south side (future tar port).
    pipe(b,'Tar_drain',[(POT[0],.12,POT[1]+.36),(POT[0],.12,POT[1]+.66)],.035,iron)
    if b.lod!='far':
        b.cyl('Tar_drain_cock',(POT[0],.12,POT[1]+.52),.06,.10,iron,axis='z',n=8)
        b.beam('Tar_drain_cock_handle',(POT[0],.19,POT[1]+.52),(POT[0]+.16,.21,POT[1]+.52),.025,iron)
    flange(b,'Tar_outlet_blank',(POT[0],.12,POT[1]+.68),'z',.08,.04,4)
    port_connector(b,POT[0]+.32)

def producer_front(b):
    # Generator (producer) furnace: deep coke bed, primary air through the clinker doors,
    # secondary air by slides above the bed; charged with hot coke through the upper door.
    plate(b,'Producer_front_plate',(-1.15,.64,BZ1+.03),(.84,1.08,.06),iron)
    b.box('Producer_charging_door_frame',(-1.15,1.00,BZ1+.075),(.62,.30,.05),iron)
    plate(b,'Producer_charging_door',(-1.15,1.00,BZ1+.12),(.52,.22,.05),iron)
    plate(b,'Producer_clinker_door',(-1.36,.36,BZ1+.085),(.36,.40,.05),iron)
    if b.lod!='far':
        b.box('Primary_air_slide',(-1.36,.24,BZ1+.12),(.18,.06,.02),iron)
        b.cyl('Clinker_door_peep_glow',(-1.36,.46,BZ1+.115),.028,.012,ember,axis='z',n=8)
    # The second clinkering door stands open: the producer fire bed is the visible heat source.
    b.box('Open_clinker_doorway',(-.94,.36,BZ1+.03),(.36,.40,.06),dark)
    b.box('Producer_fire_bed',(-.94,.27,BZ1+.01),(.34,.17,.10),ember)
    b.box('Producer_fire_bed',(-.94,.20,BZ1+.10),(.30,.06,.06),ember)
    b.box('Open_clinker_door_leaf',(-.72,.36,BZ1+.26),(.05,.40,.36),iron)
    if b.lod!='far':
        for y in (.22,.50): b.box('Clinker_door_hinge',(-.76,y,BZ1+.10),(.10,.06,.05),iron)
    if b.lod!='far':
        b.beam('Charging_door_handle',(-.98,.94,BZ1+.16),(-.98,1.06,BZ1+.16),.03,iron)
        b.beam('Clinker_door_latch',(-1.52,.36,BZ1+.125),(-.78,.36,BZ1+.125),.03,iron)
        for x in (-1.72,-.58):
            b.box('Secondary_air_slide',(x,1.10,BZ1+.02),(.18,.10,.03),iron)
            b.beam('Secondary_air_knob',(x+.07,1.10,BZ1+.03),(x+.07,1.10,BZ1+.09),.025,iron)
    if b.lod=='near':
        for x in (-1.42,-.88): b.box('Charging_door_hinge',(x,1.00,BZ1+.12),(.05,.12,.06),iron)
        for p,s in [((-1.35,.16,2.45),(.10,.07,.09)),((-1.02,.15,2.62),(.09,.06,.08)),((-.84,.16,2.36),(.11,.07,.09))]:
            b.lump('Hot_coke_for_producer',p,s,dark)

def charging_stage(b):
    """Raised charging floor on the south face; the stoke hole in front of the producer stays at ground."""
    for xa,xb,side in [(-3.40,-1.75,-1),(-.55,1.10,1)]:
        platform(b,'Charging_stage',xa,xb,2.07,2.95,DECK)
        for zc in (2.12,2.90): b.beam('Stage_stringer',(xa,DECK-.11,zc),(xb,DECK-.11,zc),.10,iron)
        for x in (xa+.06,(xa+xb)/2,xb-.06):
            for zc in (2.12,2.90): b.beam('Stage_post',(x,FOOT_TOP,zc),(x,DECK-.06,zc),.07,iron)
        edge=xa if side<0 else xb
        for off,top in [(.34,.25),(.12,.40)]:
            plate(b,'Stage_step',(edge+side*off,top-.02,2.51),(.24,.04,.76),iron)
        for zc in (2.15,2.87): b.beam('Stage_step_stringer',(edge+side*.48,FOOT_TOP,zc),(edge,DECK-.03,zc),.06,iron)
    # The deck is only 0.55 m up, so the south edge is left open for charging; the stoke-hole sides are railed.
    handrail(b,'Stoke_hole_rail',[(-1.77,2.93),(-1.77,2.09)],DECK)
    handrail(b,'Stoke_hole_rail',[(-.53,2.09),(-.53,2.93)],DECK)

def back_ends(b):
    """Through retorts: the same fireclay tubes end on the north face under bolted back covers,
    where the coke is drawn onto an iron apron."""
    seg=lod_pick(b,6,4,2)
    for x,yb in [(x_,LOWER_YB) for x_ in LOWER_X]+[(x_,UPPER_YB) for x_ in UPPER_X]:
        prism(b,'Fireclay_retort_back_end',d_outline(MP_W+.03,MP_STRAIGHT+.02,seg),lambda u,v,s_,x=x,yb=yb:(x+u,yb-.015+v,(BZ0+.02,-1.86)[s_]),refractory)
        prism(b,'Back_cover_flange',d_outline(MP_W+.10,MP_STRAIGHT+.06,seg),lambda u,v,s_,x=x,yb=yb:(x+u,yb-.03+v,(-1.86,-1.93)[s_]),iron)
        if b.lod!='far': prism(b,'Back_cover',d_outline(MP_W-.04,MP_STRAIGHT-.01,seg),lambda u,v,s_,x=x,yb=yb:(x+u,yb+.01+v,(-1.93,-1.99)[s_]),iron)
        if b.lod=='near': b.beam('Back_cover_cross_bar',(x-.32,yb+.24,-2.03),(x+.32,yb+.24,-2.03),.045,iron)
    plate(b,'Coke_drawing_apron',(-1.15,.13,-2.12),(2.90,.06,.56),iron)
    if b.lod=='near':
        for p in ((-1.70,.22,-2.10),(-1.20,.20,-2.20),(-.70,.23,-2.05)): b.lump('Drawn_coke',p,(.13,.09,.11),dark)

def flue_path(b):
    """Waste gas leaves the arches by branch flues along the bench top (Meade) into the chimney."""
    plate(b,'Branch_flue',(-1.55,3.85,-1.05),(3.50,.46,.70),brick)
    plate(b,'Branch_flue_coping',(-1.55,4.12,-1.05),(3.56,.08,.76),refractory)
    for xd in (-2.85,.10):
        b.box('Flue_damper_housing',(xd,4.24,-1.05),(.40,.20,.52),iron)
        b.beam('Flue_damper_spindle',(xd,4.24,-1.31),(xd,4.24,-1.62),.04,iron)
        b.beam('Flue_damper_rod',(xd,4.24,-1.62),(xd,1.30,-1.85),.03,iron)
        b.beam('Flue_damper_grip',(xd-.12,1.30,-1.90),(xd+.12,1.30,-1.90),.035,iron)
    if b.lod=='near': b.box('Flue_cleaning_door',(-3.32,3.85,-1.05),(.05,.30,.42),iron)
    # Flue-cleaning doors in the end walls show the flues wrapping the retorts.
    if b.lod!='far':
        for x,face in ((BX0-.02,-1),(BX1+.02,1)):
            for y in (1.55,2.65): b.box('Setting_flue_door',(x,y,-.40),(.05,.44,.40),iron)

def chimney(b):
    cx,cz=CHIMNEY; half=.40; flue=.18; y0=COPE_TOP; y1=5.70
    if b.lod=='far':
        b.box('Chimney',(cx,(y0+CHIMNEY_TOP)/2,cz),(.80,CHIMNEY_TOP-y0,.80),brick)
    else:
        for dx,dz,sx,sz in [(0,-(half+flue)/2,.80,half-flue),(0,(half+flue)/2,.80,half-flue),(-(half+flue)/2,0,half-flue,2*flue),((half+flue)/2,0,half-flue,2*flue)]:
            b.box('Chimney_wall',(cx+dx,(y0+y1)/2,cz+dz),(sx,y1-y0,sz),brick,bevel=.02)
        b.box('Chimney_flue_soot',(cx,y1-.45,cz),(2*flue,.04,2*flue),dark)
        for dx,dz,sx,sz in [(0,-.36,.92,.20),(0,.36,.92,.20),(-.36,0,.20,.52),(.36,0,.20,.52)]:
            b.box('Chimney_cap',(cx+dx,y1+.075,cz+dz),(sx,.15,sz),refractory,tint=.7,bevel=.02)
        if b.lod=='near':
            for y in (4.40,5.30):
                for dx,dz,sx,sz in [(0,-.41,.84,.03),(0,.41,.84,.03),(-.41,0,.03,.84),(.41,0,.03,.84)]:
                    b.box('Chimney_strap',(cx+dx,y,cz+dz),(sx,.06,sz),iron)


def access_and_details(b):
    ladder(b,'Bench_ladder',BX0-.17,0.0,FOOT_TOP,COPE_TOP,facing='x')
    handrail(b,'Bench_top_rail',[(BX0+.05,-.35),(BX0+.05,BZ0+.05),(BX1-.05,BZ0+.05),(BX1-.05,1.00)],COPE_TOP)
    handrail(b,'Bench_top_rail',[(BX0+.05,.35),(BX0+.05,BZ1-.15)],COPE_TOP)

def instruments_and_drains(b):
    # Pyrometer: thermocouple pocket into the combustion chamber, dial at hand height (Meade ch. VII).
    b.cyl('Thermocouple_pocket',(.55,2.10,BZ1+.07),.05,.14,iron,axis='z',n=8)
    b.box('Pyrometer_indicator',(.55,1.42,BZ1+.09),(.26,.30,.12),iron)
    if b.lod=='near':
        b.beam('Thermocouple_conduit',(.55,2.10,BZ1+.10),(.55,1.60,BZ1+.10),.025,iron)
        b.cyl('Pyrometer_dial',(.55,1.44,BZ1+.16),.09,.02,refractory,axis='z',n=12)
        # Liquor-level gauge on the hydraulic main: the seal depth is the bench's relief device.
        b.cyl('Liquor_gauge_glass',(1.12,3.88,1.42),.035,.36,refractory,n=8)
        for y in (3.70,4.06): b.box('Liquor_gauge_cock',(1.12,y,1.42),(.09,.08,.09),iron)
    # Weighted relief valve on the foul main, above the slide valve.
    pipe(b,'Relief_branch',[(POT[0],2.05,POT[1]),(POT[0]+.26,2.05,POT[1])],.055,iron)
    b.cyl('Relief_valve_body',(POT[0]+.26,2.18,POT[1]),.09,.24,iron,n=lod_pick(b,12,8,6))
    if b.lod!='far':
        b.beam('Relief_valve_lever',(POT[0]+.26,2.32,POT[1]),(POT[0]+.26,2.32,POT[1]+.42),.03,iron)
        b.box('Relief_valve_weight',(POT[0]+.26,2.32,POT[1]+.44),(.10,.10,.10),iron)
    # Tar and liquor: main weir box -> down the east face -> catch pot with a drain cock at hand height.
    pipe(b,'Tar_overflow_pipe',[(1.05,3.72,1.20),(1.30,3.70,1.20),(1.30,.78,1.20)],.06,iron)
    b.cyl('Tar_catch_pot',(1.30,.62,1.20),.22,.56,iron,n=lod_pick(b,14,10,8))
    flange(b,'Tar_catch_pot_cover',(1.30,.93,1.20),'y',.25,.05,8 if b.lod=='near' else 0)
    if b.lod=='near':
        pipe(b,'Tar_draw_off',[(1.30,.50,1.42),(1.30,.50,1.66)],.035,iron)
        b.cyl('Tar_draw_off_cock',(1.30,.50,1.56),.06,.10,iron,axis='z',n=8)
        b.beam('Tar_cock_handle',(1.30,.57,1.56),(1.46,.59,1.56),.025,iron)
        flange(b,'Tar_outlet_blank_bench',(1.30,.50,1.68),'z',.08,.04,4)

def brick_checks(b):
    bpy.context.view_layer.update()
    # Seal logic and reach, from the design (section 8).
    assert DIP_END<MAIN_LIQUOR<ORIFICE_BOTTOM,(DIP_END,MAIN_LIQUOR,ORIFICE_BOTTOM)
    assert POT_BASE<POT_LIQUOR<.45-.255-.02,(POT_BASE,POT_LIQUOR)   # drip pot seals without flooding the outlet
    assert .9<=LOWER_YB+.24-DECK<=1.1 and 1.35<=UPPER_YB+.24-DECK<=1.6,'lid reach from the charging stage'
    assert .8<=1.00<=1.2 and 1.0<=VALVE_Y<=1.5,'producer door and valve reach'
    # Mouthpiece rows: the upper D bottoms clear the lower crowns where they overlap.
    for xu in UPPER_X:
        for xl in LOWER_X:
            for t in range(21):
                x=xu-MP_W/2+MP_W*t/20
                if abs(x-xl)<MP_W/2: assert UPPER_YB-socket_top(x,xl,LOWER_YB)>=.05,('tier clearance',xu,xl,x)
    # Stand pipes clear every mouthpiece they do not rise from, the buckstays and the bracing rail.
    pipes=named(b,'Standpipe_bridge')
    others=named(b,'Mouthpiece_body')+named(b,'Mouthpiece_lid')+named(b,'Mouthpiece_flange')+named(b,'Fireclay_retort_end')+named(b,'Buckstay')+named(b,'Mouthpiece_bracing_rail')
    for p in pipes:
        box=aabb(p); cx=(box[0][0]+box[1][0])/2
        for o in others:
            ob=aabb(o)
            if o.name.startswith(('Mouthpiece','Fireclay')) and ob[0][0]<=cx<=ob[1][0] and box[0][1]>=ob[1][1]-.35: continue
            assert gap(box,ob)>=.03 or box[0][1]>=ob[1][1],('pipe clearance',p.name,o.name,gap(box,ob))
    # Containment and safety fittings the owner asked to see, with their reach.
    assert BAY[0]<min(LOWER_X)-MP_W/2 and max(LOWER_X)+MP_W/2<BAY[1] and BAY[2]<LOWER_YB and UPPER_YB+.50<BAY[3],'mouth bay frames every tube end'
    for name,y in (('pyrometer dial',1.42),('tar cock',.50),('flue damper grips',1.30)):
        assert .3<=y<=1.5,(name,y)
    for fitting in ('Relief_valve_body','Tar_catch_pot','Pyrometer_indicator','Open_retort_bore','Producer_fire_bed','Branch_flue','Fireclay_retort_back_end'):
        assert named(b,fitting),'missing '+fitting
    tar=named(b,'Tar_overflow_pipe')[0]; pot=named(b,'Tar_catch_pot')[0]
    assert aabb(tar)[0][1]<aabb(pot)[1][1],'tar pipe enters the catch pot'
    # Nothing but the connector reaches the Condenser docking zone beyond x = 3.84.
    for ob in b.col.objects:
        if ob.type!='MESH' or ob.name.startswith('Internal_'): continue
        if aabb(ob)[1][0]>3.84+.002: assert ob.name.startswith('Port_connector'),('docking zone',ob.name)
    # The stoke hole in front of the producer stays open: no stage deck between x -1.75 and -0.55.
    for ob in named(b,'Charging_stage_deck'):
        lo,hi=aabb(ob); assert hi[0]<=-1.75+.01 or lo[0]>=-.55-.01,('stoke hole',lo,hi)

def brick_retort(b):
    bench(b); buckstays(b)
    for x in LOWER_X: mouthpiece(b,x,LOWER_YB,open_mouth=(x==OPEN_RETORT_X))
    for x in UPPER_X: mouthpiece(b,x,UPPER_YB)
    gas_offtakes(b); hydraulic_main(b); foul_main(b); seal_pot(b)
    producer_front(b); charging_stage(b); back_ends(b); flue_path(b); chimney(b); access_and_details(b); instruments_and_drains(b)
    if b.lod=='near': brick_checks(b)

# ================================================================ Retort (Alloy) G3: electric inert-atmosphere retort
shell_steel=paint('Shell',(.30,.315,.32),.36,.80)       # water-cooled double-wall stainless shell and coolant lines
SLAB=.20
AX,AZ=-.40,0.0                                          # vessel axis
RS,RIN=.78,.70                                          # outer shell and inner wall radii; cooling water between
FELT_IN,ELEM_R,MUFFLE_R,MUFFLE_IN=.44,.36,.28,.24       # graphite-felt bore, heater-bar circle, graphite muffle tube
BOT_TAN,TOP_TAN=3.17,5.27; HEAD=RS/2                    # 2:1 dished heads; apexes 2.78 and 5.66
CUT,MUFFLE_CUT=(55.,135.),(78.,128.)                    # cut-away sectors (degrees from +X toward +Z), south face between columns
SHELL_WIN,FELT_WIN,MUFFLE_WIN=(3.30,4.70),(3.36,4.64),(3.52,4.52)
ELECTRODES=((160.,3.75,.27),(180.,4.20,0.),(200.,4.65,-.27))   # angle, height, bus-bar z for the three phases
BUS_X,BUS_END,BUS_POST_X=-2.30,-1.62,-1.95
EW_SUPPLY,EW_RETURN=(-1.87,.62),(-1.75,.76)            # electrode cooling-water risers (x, z)
COOL=(1.78,2.53); COOL_R=.36                            # water-jacketed cooling zone
DLOCK=(1.08,1.20,1.60,1.72)                             # discharge lock: lower gate, chamber, upper gate
CLOCK=(5.80,5.94,6.34,6.48); HOPPER_RIM=6.92            # charging lock: lower gate, chamber, upper gate, hopper
DECK_Y,GIRDER_Y,GUIDE_Y=5.00,4.86,2.20
COL=[(AX-1.0,-1.0),(AX+1.0,-1.0),(AX+1.0,1.0),(AX-1.0,1.0)]
PLATFORM=(-2.00,1.20,-1.62,1.62); OPENING=1.02
LADDER=(1.42,-.70)
OFF_Y,OFF_R=4.50,.14; DOWN_X=1.60; RUN_END=(2.84,.62)
APOT=(3.20,0.0); APOT_R=.36; APOT_TOP=.95; APOT_LIQUOR=.15
SUPPLY_X,RETURN_X,WATER_Z=.84,1.16,1.50
RISER=(AX,-1.40)                                        # inert-gas riser, north of the vessel
RELIEF=(135.,.50)

def at(theta,r,y):
    a=math.radians(theta); return (AX+r*math.cos(a),y,AZ+r*math.sin(a))

def head_y(r):
    return TOP_TAN+HEAD*math.sqrt(max(0.,1-(r/RS)**2))

def relief_xz():
    p=at(RELIEF[0],RELIEF[1],0); return p[0],p[2]

def frustum(b,name,cx,cz,y0,y1,s0,s1,m):
    pts=[(cx+sx*s0/2,y0,cz+sz*s0/2) for sx,sz in [(-1,-1),(1,-1),(1,1),(-1,1)]]+[(cx+sx*s1/2,y1,cz+sz*s1/2) for sx,sz in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    return b.volume(name,pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)

def line(b,name,points,r,m,bend=.10):
    """Small-bore line (cooling water, purge gas): few sides, short fillets."""
    return lean_tube(b,name,rounded_path(points,bend,lod_pick(b,3,1,1)),r,lod_pick(b,8,5,4),m)

def slide_gate(b,name,y,direction):
    """Gas-tight slide-gate valve on the vertical axis with its pneumatic actuator (direction +1 east, -1 west)."""
    b.box(name+'_body',(AX,y,AZ),(.60,.12,.36),iron)
    b.cyl(name+'_actuator',(AX+direction*.50,y,AZ),.06,.40,iron,axis='x',n=lod_pick(b,10,8,6))

def flow_indicator(b,name,center,axis,r=.055):
    if b.lod=='far': return
    b.cyl(name,center,r,.14,shell_steel,axis=axis,n=lod_pick(b,10,8,6))
    if b.lod!='near': return
    side='z' if axis=='x' else 'x'
    p=list(center); p['xyz'.index(side)]+=r+.004 if side=='z' else -(r+.004)
    b.cyl(name+'_window',tuple(p),r*.62,.01,refractory,axis=side,n=6)

def radial_face(b,name,strips,y0,y1,angle,facing):
    """Cut face in the plane at angle (degrees), facing +1 toward increasing angle; strips are (r0, r1, material)."""
    e=math.radians(angle); ux,uz=math.cos(e),math.sin(e); normal=(-uz*facing,0,ux*facing)
    for r0,r1,m in strips:
        oriented(b,name,[([(AX+r0*ux,y0,AZ+r0*uz),(AX+r1*ux,y0,AZ+r1*uz),(AX+r1*ux,y1,AZ+r1*uz),(AX+r0*ux,y1,AZ+r0*uz)],normal)],m)

def vessel(b):
    """Cold-wall vessel: double stainless shell with 2:1 dished heads and bolted, water-cooled body flanges."""
    n=lod_pick(b,24,14,10); steps=lod_pick(b,4,2,2); a0,a1=CUT; y0,y1=SHELL_WIN
    shell_of_revolution(b,'Vessel_shell_lower',AX,AZ,dished_head(BOT_TAN,RS,HEAD,steps,up=False)+[(y0,RS)],shell_steel,n)
    shell_of_revolution(b,'Vessel_shell_upper',AX,AZ,[(y1,RS)]+dished_head(TOP_TAN,RS,HEAD,steps,up=True),shell_steel,n)
    arc_band(b,'Vessel_shell',AX,AZ,RS,y0,y1,a1,a0+360,lod_pick(b,20,14,8),shell_steel)
    for y,ring_y in ((BOT_TAN,BOT_TAN-.10),(TOP_TAN,TOP_TAN+.10)):
        b.cyl('Body_flange',(AX,y,AZ),RS+.10,.12,shell_steel,n=lod_pick(b,24,12,10))
        if b.lod!='far': annulus(b,'Flange_seal_cooling_ring',(AX,ring_y,AZ),'y',RS,RS+.06,.06,shell_steel,n=lod_pick(b,20,8,8))
        if b.lod=='near': bolt_circle(b,'Body_flange_bolt',(AX,y,AZ),'y',RS+.055,8,.02,.16)
    b.cyl('Charging_nozzle',(AX,5.72,AZ),.17,.16,shell_steel,n=lod_pick(b,16,12,8))
    b.cyl('Bottom_nozzle',(AX,2.76,AZ),.20,.14,shell_steel,n=lod_pick(b,16,12,8))
    if b.lod!='far':
        for th in (30.,330.):   # top seal ring fed from the jacket, through the deck opening
            pts=[at(th,RS,4.90),at(th,RS+.16,4.90),at(th,RS+.16,TOP_TAN+.10),at(th,RS+.05,TOP_TAN+.10)]
            for p,q in zip(pts,pts[1:]): b.beam('Top_ring_jumper',p,q,.05,shell_steel)

def hot_zone(b):
    """Stepped cut-away through the south-west shell: water gap, graphite felt, heater bars, graphite muffle, glowing charge."""
    a0,a1=CUT; k=lod_pick(b,8,4,3)
    shell=[(RIN,RIN+.02,shell_steel),(RIN+.02,RS-.02,blue),(RS-.02,RS,shell_steel)]
    felt=[(MUFFLE_R,RIN,dark)]; muffle=[(MUFFLE_IN,MUFFLE_R,iron)]; m0,m1=MUFFLE_CUT; kk=max(2,k//2)
    for name,strips,(lo,hi),(c0,c1),kn in (('Cut_shell',shell,SHELL_WIN,CUT,k),('Cut_felt',felt,FELT_WIN,CUT,k),('Cut_muffle',muffle,MUFFLE_WIN,MUFFLE_CUT,kk)):
        for angle,facing in ((c0,1),(c1,-1)): radial_face(b,name+'_face',strips,lo,hi,angle,facing)
        for r0,r1,m in strips:
            arc_plate(b,name+'_step',AX,AZ,r0,r1,lo,c0,c1,kn,m,up=True)
            arc_plate(b,name+'_step',AX,AZ,r0,r1,hi,c0,c1,kn,m,up=False)
    for lo,hi in ((SHELL_WIN[0],FELT_WIN[0]),(FELT_WIN[1],SHELL_WIN[1])): arc_band(b,'Felt_face',AX,AZ,RIN,lo,hi,a0,a1,k,dark)
    for lo,hi in ((FELT_WIN[0],MUFFLE_WIN[0]),(MUFFLE_WIN[1],FELT_WIN[1])): arc_band(b,'Muffle_face',AX,AZ,MUFFLE_R,lo,hi,a0,a1,k,iron)
    for c0,c1 in ((a0,m0),(m1,a1)): arc_band(b,'Muffle_face',AX,AZ,MUFFLE_R,MUFFLE_WIN[0],MUFFLE_WIN[1],c0,c1,kk,iron)
    arc_band(b,'Glowing_charge',AX,AZ,MUFFLE_IN,MUFFLE_WIN[0],MUFFLE_WIN[1],m0,m1,kk,ember)
    # One heater bar on the far side of the charge window, so it never hides the charge from the south-west.
    th=(a0+m0)/2
    b.beam('Graphite_heater_bar',at(th,ELEM_R,FELT_WIN[0]+.05),at(th,ELEM_R,FELT_WIN[1]-.02),.07,ember)
    if b.lod!='far':
        for y in (FELT_WIN[0]+.05,FELT_WIN[1]-.05): b.beam('Heater_bar_terminal',at(a0+1.,ELEM_R,y),at(th,ELEM_R,y),.06,ember)

def power_supply(b):
    """West: electrical dock, incoming cabinet (isolator, thyristor controller), furnace transformer, copper bus bars."""
    plate(b,'Electrical_dock',(-3.80,1.05,0),(.30,.49,.53),blue)
    for z in (-.12,.12): pipe(b,'Incoming_cable',[(-4.0,1.05,z),(-3.62,1.05,z)],.035,copper,sides=lod_pick(b,8,6,4))
    plate(b,'Power_cabinet',(-3.35,1.20,0),(.60,2.00,1.80),blue)
    if b.lod=='near':
        for y in (1.72,1.84,1.96): b.box('Cabinet_louvre',(-3.655,y,-.55),(.012,.05,.40),dark)
    if b.lod!='far':
        b.box('Cabinet_door',(-3.35,1.15,.905),(.52,1.70,.012),blue)
        b.box('Cabinet_door_handle',(-3.15,1.20,.92),(.03,.18,.03),iron)
        for x in (-3.50,-3.40): b.cyl('Cabinet_lamp',(x,1.80,.915),.025,.02,ember,axis='z',n=8)
        for z in (-.30,.30): b.beam('Primary_cable',(-3.05,1.60,z),(-2.90,1.60,z),.07,dark)
    plate(b,'Transformer_plinth',(-2.50,.30,0),(1.00,.20,1.30),brick)
    plate(b,'Furnace_transformer',(-2.50,1.10,0),(.80,1.40,1.10),blue)
    for side in (-1,1):
        for i in range(lod_pick(b,5,3,2)):
            b.box('Radiator_fin',(-2.80+i*.6/max(1,lod_pick(b,4,2,1)),1.05,side*.70),(.03,1.10,.30),iron)
    b.cyl('Transformer_conservator',(-2.72,2.12,0),.16,.80,blue,axis='z',n=lod_pick(b,12,10,8))
    if b.lod!='far': b.beam('Conservator_pipe',(-2.72,1.80,0),(-2.72,1.97,0),.05,iron)
    for th,y,z in ELECTRODES:
        b.cyl('LV_bushing',(BUS_X,1.96,z),.07,.32,refractory,n=lod_pick(b,10,8,6))
        b.box('Copper_bus_bar',(BUS_X,(2.12+y+.08)/2,z),(.16,y+.08-2.12,.04),copper)
        b.box('Copper_bus_bar',((BUS_X-.08+BUS_END)/2,y,z),(BUS_END-BUS_X+.08,.16,.04),copper)
        b.beam('Bus_support_arm',(BUS_POST_X,y-.16,-.45),(BUS_POST_X,y-.16,.45),.06,iron)
        if b.lod!='far': b.cyl('Bus_standoff_insulator',(BUS_POST_X,y-.105,z),.04,.05,refractory,n=lod_pick(b,8,6,6))
    for z in (-.45,.45): b.beam('Bus_support_post',(BUS_POST_X,SLAB,z),(BUS_POST_X,4.72,z),.08,iron)
    plate(b,'Control_cabinet',(-2.60,1.15,1.85),(.80,1.90,.50),blue)
    if b.lod!='far':
        b.box('Temperature_controller_panel',(-2.60,1.55,2.105),(.50,.36,.012),refractory)
        for x in (-2.80,-2.68,-2.56): b.cyl('Indicator_lamp',(x,1.22,2.11),.025,.02,ember,axis='z',n=8)

def feedthroughs(b):
    """Water-cooled electrode feedthroughs: insulated gland in the shell, copper clamp, flexible link to the bus bar."""
    for th,y,z in ELECTRODES:
        pipe(b,'Electrode_feedthrough',[at(th,RS-.02,y),at(th,RS+.22,y)],.08,shell_steel,sides=lod_pick(b,12,8,6))
        if b.lod!='far': pipe(b,'Feedthrough_insulator',[at(th,RS+.07,y),at(th,RS+.12,y)],.12,refractory,sides=lod_pick(b,12,8,6))
        c=at(th,RS+.30,y)
        b.box('Water_cooled_electrode_clamp',c,(.16,.18,.16),copper)
        b.beam('Flexible_copper_link',(BUS_END,y,z),c,.10,copper)
        if b.lod=='near':
            for dy,(rx,rz) in ((.11,EW_SUPPLY),(-.11,EW_RETURN)):
                b.beam('Electrode_water_hose',(rx,y+dy,rz),(c[0],y+dy,c[2]),.05,shell_steel)
    if b.lod=='far': return
    top=ELECTRODES[-1][1]+.15
    line(b,'Electrode_water_supply',[(SUPPLY_X,2.95,WATER_Z),(EW_SUPPLY[0],2.95,WATER_Z),(EW_SUPPLY[0],2.95,EW_SUPPLY[1]),(EW_SUPPLY[0],top,EW_SUPPLY[1])],.035,shell_steel)
    line(b,'Electrode_water_return',[(EW_RETURN[0],top,EW_RETURN[1]),(EW_RETURN[0],3.05,EW_RETURN[1]),(EW_RETURN[0],3.05,1.30),(RETURN_X,3.05,1.30),(RETURN_X,3.05,WATER_Z)],.035,shell_steel)
    flow_indicator(b,'Flow_indicator',(1.00,3.05,1.30),'x')

def cooling_water(b):
    """Closed circuit from the south dock: supply and return risers, a branch pair per consumer, flow indicators on the returns."""
    for x in (SUPPLY_X,RETURN_X):
        if b.lod=='near': tube(b,'Coolant_dock',[(x,.65,2.82),(x,.65,3.0)],.105,.040,shell_steel)
        else: pipe(b,'Coolant_dock',[(x,.65,2.82),(x,.65,3.0)],.105,shell_steel,sides=lod_pick(b,16,10,6))
    plate(b,'Coolant_dock_support',(1.0,.25,2.82),(.72,.50,.26),iron)
    pipe(b,'Coolant_supply_riser',[(SUPPLY_X,.65,2.84),(SUPPLY_X,.65,WATER_Z),(SUPPLY_X,3.10,WATER_Z)],.06,shell_steel,bend=.15)
    pipe(b,'Coolant_return_riser',[(RETURN_X,.65,2.84),(RETURN_X,.65,WATER_Z),(RETURN_X,OFF_Y+.02,WATER_Z)],.06,shell_steel,bend=.15)
    flow_indicator(b,'Main_flow_indicator',(SUPPLY_X,1.10,WATER_Z),'y',r=.09)
    if b.lod!='far':
        gauge(b,'Coolant_pressure_gauge',(SUPPLY_X,1.55,WATER_Z+.14),'z',.07,.08)
        b.cyl('Return_thermometer',(RETURN_X,1.40,WATER_Z+.12),.03,.14,iron,axis='z',n=6)
    # Cooling zone: in at the bottom of its jacket, out at the top.
    line(b,'Cooling_zone_water_in',[(SUPPLY_X,1.86,WATER_Z),(SUPPLY_X,1.86,.38),at(60.,COOL_R-.02,1.86)],.035,shell_steel)
    line(b,'Cooling_zone_water_out',[at(60.,COOL_R-.02,2.44),(RETURN_X,2.44,.38),(RETURN_X,2.44,WATER_Z)],.035,shell_steel)
    flow_indicator(b,'Flow_indicator',(RETURN_X,2.44,1.12),'z')
    # Vessel: bottom seal ring, shell jacket bottom to top, offgas cooler jacket, return.
    ring=RS+.16
    line(b,'Shell_jacket_water_in',[(SUPPLY_X,BOT_TAN-.10,WATER_Z),(SUPPLY_X,BOT_TAN-.10,.64),at(45.,RS+.08,BOT_TAN-.10)],.035,shell_steel)
    line(b,'Jacket_inlet_jumper',[at(45.,RS+.06,BOT_TAN-.10),at(45.,ring,BOT_TAN-.10),at(45.,ring,BOT_TAN+.17),at(45.,RS-.02,BOT_TAN+.17)],.03,shell_steel)
    line(b,'Shell_jacket_water_out',[at(45.,RS-.02,4.62),at(45.,RS+.14,4.62),(.80,4.62,.64),(.80,4.62,.26),(.80,OFF_Y+.10,.17)],.035,shell_steel)
    line(b,'Offgas_cooler_water_out',[(1.10,OFF_Y,.17),(RETURN_X,OFF_Y,.30),(RETURN_X,OFF_Y,WATER_Z)],.035,shell_steel)
    flow_indicator(b,'Flow_indicator',(RETURN_X,OFF_Y,1.10),'z')

def inert_gas(b):
    """North duct -> purge-gas panel (flow meters, oxygen analyser) -> riser -> cooling-zone base and both lock chambers."""
    ex,ez=-1.0,-3.0; w,d,h,cz=.90,.70,1.05,-2.70
    for y in (h-d/2,h+d/2): b.box('Inert_duct_skin',(ex,y,cz),(w,.065,.60),iron)
    for s in (-1,1): b.box('Inert_duct_wall',(ex+s*w/2,h,cz),(.065,d,.60),iron)
    for s in (-1,1): b.box('Inert_duct_flange_side',(ex+s*(w/2+.05),h,ez+.055),(.10,d+.22,.11),iron)
    for s in (-1,1): b.box('Inert_duct_flange_lip',(ex,h+s*(d/2+.06),ez+.055),(w+.2,.10,.11),iron)
    if b.lod=='near':
        for s in (-1,1):
            for up in (-1,1): b.cyl('Inert_duct_bolt',(ex+s*(w/2+.05),h+up*d*.32,ez+.015),.035,.03,iron,axis='z',n=6)
    plate(b,'Purge_gas_panel',(ex,1.10,-2.15),(.90,1.80,.50),blue)
    for x in (-1.25,-1.0,-.75):
        if b.lod=='far': continue
        b.cyl('Purge_flow_meter',(x,1.74,-2.43),.03,.30,refractory,n=lod_pick(b,8,6,6))
        if b.lod=='near':
            for y in (1.58,1.90): b.box('Flow_meter_cap',(x,y,-2.43),(.07,.04,.07),iron)
    plate(b,'Oxygen_analyser',(-.37,1.28,-2.15),(.34,.56,.40),blue)
    if b.lod!='far':
        b.box('Analyser_display',(-.195,1.38,-2.15),(.01,.14,.22),refractory)
        b.cyl('Analyser_alarm_lamp',(-.195,1.14,-2.05),.025,.02,ember,axis='x',n=8)
    if b.lod=='near':
        line(b,'Analyser_sample_line',[(RISER[0],1.66,RISER[1]),(RISER[0],1.66,-1.92),(-.37,1.62,-2.00),(-.37,1.57,-2.05)],.015,refractory,bend=.05)
    line(b,'Inert_gas_header',[(-.80,2.00,-2.15),(-.80,2.14,-2.15),(RISER[0],2.14,-2.15),(RISER[0],2.14,RISER[1])],.045,refractory)
    line(b,'Inert_gas_riser',[(RISER[0],DLOCK[1]+.20,RISER[1]),(RISER[0],CLOCK[1]+.20,RISER[1])],.045,refractory)
    for y,r_end,name in ((DLOCK[1]+.20,.24,'Discharge_lock_purge'),(COOL[0]+.12,COOL_R,'Cooling_zone_purge'),(CLOCK[1]+.20,.30,'Charging_lock_purge')):
        line(b,name,[(RISER[0],y,RISER[1]),(AX,y,AZ-r_end+.02)],.035,refractory)
    if b.lod!='far': gauge(b,'Purge_pressure_gauge',(RISER[0],2.50,RISER[1]-.10),'-z',.07,.06)

def offgas(b):
    """Offgas: upper-barrel nozzle -> water-jacketed cooler -> bellows -> downcomer -> falling run -> tar pot -> gas port."""
    pipe(b,'Offgas_nozzle',[(AX+RS-.06,OFF_Y,AZ),(.46,OFF_Y,AZ)],.12,shell_steel)
    b.cyl('Offgas_water_jacket',(.83,OFF_Y,AZ),.20,.78,shell_steel,axis='x',n=lod_pick(b,16,12,8))
    if b.lod=='near':
        for i in range(3): b.cyl('Offgas_bellows',(1.28+i*.06,OFF_Y,AZ),.18,.035,iron,axis='x',n=12)
    elif b.lod=='medium': b.cyl('Offgas_bellows',(1.34,OFF_Y,AZ),.18,.16,iron,axis='x',n=10)
    pipe(b,'Gas_downcomer',[(1.22,OFF_Y,AZ),(DOWN_X,OFF_Y,AZ),(DOWN_X,.80,AZ),(RUN_END[0],RUN_END[1],AZ)],OFF_R,iron,bend=.25)
    if b.lod=='far': b.cyl('Gas_isolating_valve_body',(DOWN_X,3.10,AZ),.17,.36,iron,n=8)
    else: valve(b,'Gas_isolating_valve',(DOWN_X,3.10,AZ),'y',.12,stem='x',stem_length=.34,wheel_r=.17)
    for x in (2.10,2.55):
        top=.80+(RUN_END[1]-.80)*(x-DOWN_X)/(RUN_END[0]-DOWN_X)-OFF_R
        b.box('Low_run_saddle',(x,(.08+top)/2,AZ),(.22,top-.08,.34),iron)
        if b.lod=='near': plate(b,'Low_run_pad',(x,.04,AZ),(.36,.08,.44),refractory)
    if b.lod!='far': gauge(b,'Gas_pressure_gauge',(DOWN_X,1.45,OFF_R+.12),'z',.08)
    plate(b,'Tar_pot_pad',(APOT[0],.03,APOT[1]),(.90,.06,.90),refractory)
    b.cyl('Drip_pot',(APOT[0],(.06+APOT_TOP)/2,APOT[1]),APOT_R,APOT_TOP-.06,iron,n=lod_pick(b,20,14,8))
    flange(b,'Drip_pot_cover',(APOT[0],APOT_TOP+.03,APOT[1]),'y',APOT_R+.04,.06,6 if b.lod=='near' else 0)
    b.box('Internal_drip_pot_liquor',(APOT[0],APOT_LIQUOR-.01,APOT[1]),(.60,.02,.60),dark)
    pipe(b,'Tar_drain',[(APOT[0],.12,.32),(APOT[0],.12,.62)],.035,iron)
    if b.lod!='far':
        b.cyl('Tar_drain_cock',(APOT[0],.12,.48),.06,.10,iron,axis='z',n=8)
        b.beam('Tar_drain_cock_handle',(APOT[0],.19,.48),(APOT[0]+.16,.21,.48),.025,iron)
    flange(b,'Tar_outlet_blank',(APOT[0],.12,.64),'z',.08,.04,4)
    port_connector(b,APOT[0]+.30)

def cooling_and_discharge(b):
    """Bellows under the hot vessel, water-jacketed cooling zone under inert gas, two-gate discharge lock, sealed product drum."""
    y0,y1=COOL; n=lod_pick(b,20,12,10)
    if b.lod=='near':
        b.cyl('Bellows_core',(AX,2.62,AZ),.20,.14,shell_steel,n=12)
        for y in (2.585,2.625,2.665): b.cyl('Expansion_bellows',(AX,y,AZ),.25,.025,shell_steel,n=16)
    else: b.cyl('Expansion_bellows',(AX,2.62,AZ),.23,.14,shell_steel,n=lod_pick(b,16,12,8))
    if b.lod!='far':
        for y in (y0,y1): b.cyl('Cooling_zone_flange',(AX,y,AZ),COOL_R+.08,.06,shell_steel,n=n)
    b.cyl('Cooling_zone_jacket',(AX,(y0+y1)/2,AZ),COOL_R,y1-y0,shell_steel,n=n)
    lo,c0,c1,up=DLOCK
    slide_gate(b,'Upper_discharge_gate',(c1+up)/2,-1)
    b.cyl('Discharge_lock_chamber',(AX,(c0+c1)/2,AZ),.24,c1-c0,shell_steel,n=lod_pick(b,16,12,8))
    slide_gate(b,'Lower_discharge_gate',(lo+c0)/2,1)
    if b.lod!='far': gauge(b,'Discharge_lock_gauge',at(90.,.30,(c0+c1)/2+.08),'z',.06,.06)
    b.cyl('Drum_inlet_spout',(AX,1.03,AZ),.09,.10,shell_steel,n=lod_pick(b,10,8,6))
    b.cyl('Sealed_product_drum',(AX,.645,AZ),.30,.61,iron,n=n)
    b.cyl('Drum_lid_clamp',(AX,.965,AZ),.32,.03,iron,n=n)
    plate(b,'Drum_trolley',(AX,.30,AZ),(.76,.08,.76),iron)
    if b.lod=='near':
        b.beam('Trolley_handle',(AX,.34,.38),(AX,.95,.62),.04,iron)
        for x in (AX-.30,AX+.30):
            for z in (-.30,.30): b.cyl('Trolley_wheel',(x,.25,z),.05,.04,iron,axis='x',n=8)

def frame_and_platform(b):
    """Columns on brick plinths; a collar carrying the cooling zone; deck girders carrying the vessel on sliding lugs."""
    for x,z in COL:
        b.box('Column_plinth',(x,.35,z),(.46,.30,.46),brick)
        if b.lod=='far': b.box('Frame_column',(x,(.50+DECK_Y-.06)/2,z),(.16,DECK_Y-.56,.26),iron)
        else: i_beam(b,'Frame_column',(x,.50,z),(x,DECK_Y-.06,z),.26,.16,iron)
    for y,size,name in ((GUIDE_Y,.14,'Collar_ring_beam'),(GIRDER_Y,.16,'Deck_girder')):
        for p,q in zip(COL,COL[1:]+COL[:1]): b.beam(name,(p[0],y,p[1]),(q[0],y,q[1]),size,iron)
    annulus(b,'Cooling_zone_collar',(AX,GUIDE_Y,AZ),'y',COOL_R+.02,COOL_R+.08,.12,iron,n=lod_pick(b,20,10,8))
    for th in (0.,90.,180.,270.):
        b.beam('Collar_strut',at(th,COOL_R+.08,GUIDE_Y),at(th,1.0,GUIDE_Y),.08,iron)
        size=(.24,.16,.14) if th in (0.,180.) else (.14,.16,.24)
        b.box('Vessel_support_lug',at(th,RS+.12,DECK_Y-.06+.08),size,iron)
        if b.lod=='near': b.box('Lug_slide_plate',at(th,RS+.16,DECK_Y-.054),(.22,.012,.22),refractory)
    if b.lod!='far':
        for th in (45.,135.,225.,315.): b.box('Cooling_zone_lug',at(th,COOL_R+.05,GUIDE_Y+.10),(.10,.08,.10),iron)
    x0,x1,z0,z1=PLATFORM; o=OPENING
    for name,xa,xb,za,zb in (('Deck_west',x0,AX-o,z0,z1),('Deck_east',AX+o,x1,z0,z1),('Deck_north',AX-o,AX+o,z0,-o),('Deck_south',AX-o,AX+o,o,z1)):
        plate(b,name,((xa+xb)/2,DECK_Y-.03,(za+zb)/2),(xb-xa,.06,zb-za),iron)
    handrail(b,'Platform_rail',[(x1-.02,-.45),(x1-.02,z1-.02),(x0+.02,z1-.02),(x0+.02,z0+.02),(x1-.02,z0+.02),(x1-.02,-.95)],DECK_Y,post_spacing=lod_pick(b,1.6,2.4,3.4))
    lx,lz=LADDER
    if b.lod=='medium':
        for s in (-.23,.23): b.beam('Platform_ladder_stile',(lx,SLAB,lz+s),(lx,DECK_Y+1.0,lz+s),.05,iron)
        y=SLAB+.56
        while y<DECK_Y+.9: b.beam('Platform_ladder_rung',(lx,y,lz-.23),(lx,y,lz+.23),.028,iron); y+=.56
    else: ladder(b,'Platform_ladder',lx,lz,SLAB,DECK_Y,facing='x')
    if b.lod=='near':
        for yy in (2.80,4.00,5.20):
            pts=[(lx+.38*math.sin(t),yy,lz+.34*math.cos(t)) for t in [i*math.pi/4 for i in range(5)]]
            for p,q in zip(pts,pts[1:]): b.beam('Ladder_cage_hoop',p,q,.03,iron)
        for t in (math.pi/4,math.pi/2,3*math.pi/4): b.beam('Ladder_cage_bar',(lx+.38*math.sin(t),2.50,lz+.34*math.cos(t)),(lx+.38*math.sin(t),5.90,lz+.34*math.cos(t)),.025,iron)
    dx,dz=.95,-1.40
    b.beam('Feed_hoist_post',(dx,DECK_Y,dz),(dx,7.38,dz),.10,iron)
    b.beam('Feed_hoist_arm',(dx,7.30,dz),(AX,7.30,AZ),.08,iron)
    if b.lod=='near':
        b.beam('Hoist_chain',(AX,7.26,AZ),(AX,7.14,AZ),.02,iron)
        b.box('Hoist_hook_block',(AX,7.08,AZ),(.10,.12,.08),iron)

def charging_lock(b):
    """Feed path: hopper -> upper slide gate -> purged lock chamber -> lower slide gate -> nozzle -> vessel."""
    lv,c0,c1,uv=CLOCK
    slide_gate(b,'Lower_lock_gate',(lv+c0)/2,1)
    b.cyl('Charging_lock_chamber',(AX,(c0+c1)/2,AZ),.30,c1-c0,shell_steel,n=lod_pick(b,16,12,8))
    if b.lod!='far':
        for y in (c0+.03,c1-.03): b.cyl('Lock_chamber_flange',(AX,y,AZ),.36,.06,shell_steel,n=lod_pick(b,16,12,8))
        gauge(b,'Lock_pressure_gauge',at(90.,.40,(c0+c1)/2),'z',.07,.10)
    slide_gate(b,'Upper_lock_gate',(c1+uv)/2,-1)
    frustum(b,'Feed_hopper',AX,AZ,uv,HOPPER_RIM,.40,.84,iron)

def relief_and_instruments(b):
    """Bursting disc under a relief valve on the top head; thermocouples, optical pyrometer sight port, vessel gauge."""
    rx,rz=relief_xz(); y=head_y(RELIEF[1]); top=y+.18
    b.cyl('Relief_nozzle',(rx,y+.08,rz),.08,.20,shell_steel,n=lod_pick(b,12,8,6))
    flange(b,'Bursting_disc_holder',(rx,top+.04,rz),'y',.13,.08,6 if b.lod=='near' else 0)
    b.cyl('Relief_valve_body',(rx,top+.22,rz),.10,.28,iron,n=lod_pick(b,12,8,6))
    if b.lod!='far': b.cyl('Relief_valve_bonnet',(rx,top+.46,rz),.05,.20,iron,n=8)
    pipe(b,'Relief_vent',[(rx,top+.22,rz),(rx-.24,top+.22,rz),(rx-.24,7.24,rz)],.05,iron,bend=.12)
    b.box('Relief_vent_cap',(rx-.24,7.27,rz),(.16,.04,.16),iron)
    for yy in (3.75,4.20,4.65):
        pipe(b,'Thermocouple_sheath',[at(20.,RS-.02,yy),at(20.,RS+.20,yy)],.03,shell_steel,sides=lod_pick(b,8,6,4))
        if b.lod!='far': b.box('Thermocouple_head',at(20.,RS+.24,yy),(.09,.09,.09),blue)
    p=at(225.,.45,head_y(.45))
    b.cyl('Thermocouple_sheath',(p[0],p[1]+.15,p[2]),.03,.34,shell_steel,n=lod_pick(b,8,6,4))
    if b.lod!='far': b.box('Thermocouple_head',(p[0],p[1]+.36,p[2]),(.09,.09,.09),blue)
    pipe(b,'Sight_port_tube',[at(290.,RS-.02,4.30),at(290.,RS+.26,4.30)],.06,shell_steel,sides=lod_pick(b,10,8,6))
    pipe(b,'Sight_port_window',[at(290.,RS+.26,4.30),at(290.,RS+.28,4.30)],.045,ember,sides=8)
    b.box('Optical_pyrometer',at(290.,RS+.44,4.30),(.13,.14,.22),blue)
    if b.lod!='far': b.beam('Pyrometer_bracket',at(290.,RS+.44,4.23),at(290.,RS+.10,4.23),.03,iron)
    g=at(315.,.45,head_y(.45))
    b.cyl('Gauge_standpipe',(g[0],g[1]+.12,g[2]),.02,.28,iron,n=6)
    if b.lod!='far': gauge(b,'Vessel_pressure_gauge',(g[0],g[1]+.26,g[2]-.10),'-z',.08,.08)

def heat_balance():
    """Steady wall loss (W) from a 1400 C hot zone through the graphite felt to the water jacket, and jacket flow (L/min) for a 10 K rise."""
    k,t_hot,t_wall=.30,1400.,40.                        # rigid graphite felt in argon, mean ~700 C (assumed conductivity)
    length=SHELL_WIN[1]-SHELL_WIN[0]+.30                # heated length plus end effects
    side=2*math.pi*k*length*(t_hot-t_wall)/math.log(RIN/FELT_IN)
    ends=2*k*(t_hot-t_wall)/.26*math.pi*FELT_IN**2      # 0.26 m felt packs under both heads
    q=side+ends
    return q,q/(4186*10)*60

def alloy_checks(b):
    bpy.context.view_layer.update()
    q,flow=heat_balance(); assert q<20000,('wall loss',q)
    assert MUFFLE_IN<MUFFLE_R<ELEM_R-.04 and ELEM_R+.04<FELT_IN<RIN<RS,'hot-zone layers nest with clearance round the heater bars'
    assert RIN-FELT_IN>=.20,'felt thickness'
    assert SHELL_WIN[0]<FELT_WIN[0]<MUFFLE_WIN[0]<MUFFLE_WIN[1]<FELT_WIN[1]<SHELL_WIN[1] and CUT[0]<MUFFLE_CUT[0]<MUFFLE_CUT[1]<CUT[1],'stepped cut-away'
    assert BOT_TAN<SHELL_WIN[0] and SHELL_WIN[1]<TOP_TAN,'cut-away within the barrel'
    assert CLOCK[2]-CLOCK[1]>=.30 and DLOCK[2]-DLOCK[1]>=.30,'lock chambers between two gates'
    assert APOT_LIQUOR<.45-.255-.02,'tar pot seal below the outlet bore'
    for fitting in ('Vessel_shell','Cut_felt_face','Graphite_heater_bar','Glowing_charge','Electrode_feedthrough','Copper_bus_bar',
                    'Furnace_transformer','Power_cabinet','Control_cabinet','Flange_seal_cooling_ring','Flow_indicator','Main_flow_indicator',
                    'Vessel_support_lug','Expansion_bellows','Offgas_bellows','Charging_lock_chamber','Discharge_lock_chamber',
                    'Purge_gas_panel','Oxygen_analyser','Relief_valve_body','Bursting_disc_holder','Thermocouple_sheath','Optical_pyrometer',
                    'Cooling_zone_jacket','Feed_hopper','Sealed_product_drum','Gas_downcomer','Drip_pot'):
        assert named(b,fitting),'missing '+fitting
    feed=named(b,'Feed_hopper')+named(b,'Charging_lock_chamber')
    gas=named(b,'Gas_downcomer')+named(b,'Drip_pot')+named(b,'Offgas_water_jacket')
    solids=named(b,'Sealed_product_drum')+named(b,'Discharge_lock_chamber')+named(b,'Drum_trolley')
    inert=named(b,'Inert_gas_riser')+named(b,'Inert_gas_header')+named(b,'Purge_gas_panel')
    power=named(b,'Copper_bus_bar')+named(b,'Water_cooled_electrode_clamp')+named(b,'Flexible_copper_link')+named(b,'LV_bushing')
    water=[ob for ob in b.col.objects if ob.name.split('.')[0].startswith(('Coolant_supply','Coolant_return','Cooling_zone_water','Shell_jacket_water','Offgas_cooler_water','Electrode_water_supply','Electrode_water_return'))]
    for one,two,clear in ((feed,gas,.05),(feed,solids,.05),(gas,solids,.05),(inert,power,.10),(water,power,.10),(gas,power,.10)):
        for p in one:
            for q_ in two: assert gap(aabb(p),aabb(q_))>=clear,('paths touch',p.name,q_.name)
    for ob in b.col.objects:
        if ob.type!='MESH' or ob.name.startswith('Internal_'): continue
        (lx,ly,lz),(hx,hy,hz)=aabb(ob); base=ob.name.split('.')[0]
        if hx>3.84+.002: assert base.startswith('Port_connector'),('east dock',base)
        if lx<-3.68: assert base.startswith(('Electrical_dock','Incoming_cable')),('west dock',base)
        if lz<-2.95: assert base.startswith('Inert_duct'),('north dock',base)
        if hz>2.70: assert base.startswith('Coolant_'),('south dock',base)
    print('ALLOY_WALL_LOSS_KW %.1f JACKET_FLOW_LPM %.1f'%(q/1000,flow))

def alloy_retort(b):
    plate(b,'Foundation_slab',(-1.07,SLAB/2,0.0),(5.14,SLAB,4.80),refractory)
    vessel(b); hot_zone(b); power_supply(b); feedthroughs(b); cooling_water(b); inert_gas(b); offgas(b)
    cooling_and_discharge(b); frame_and_platform(b); charging_lock(b); relief_and_instruments(b)
    if b.lod=='near': alloy_checks(b)

BUILD={'brick_retort':brick_retort,'alloy_retort':alloy_retort}
MARKERS={
    'brick_retort':{'Retort_charge_upper':(-1.60,UPPER_YB+.24,2.18),'Retort_charge_lower':(-1.15,LOWER_YB+.24,2.18),
                    'Producer_charging_door':(-1.15,1.00,BZ1+.15),'Hydraulic_main':(-.70,MAIN_CROWN,MAIN_Z),
                    'Seal_pot':(POT[0],POT_TOP+.06,POT[1]),'Chimney_mouth':(CHIMNEY[0],CHIMNEY_TOP,CHIMNEY[1])},
    'alloy_retort':{'Feed_hopper':(AX,HOPPER_RIM,AZ),'Product_drum':(AX,.98,AZ),'Relief_vent':(relief_xz()[0]-.24,7.29,relief_xz()[1]),
                    'Tar_pot':(APOT[0],APOT_TOP+.06,APOT[1]),'Pyrometer_sight_port':at(290.,RS+.28,4.30),'Furnace_transformer':(-2.50,2.12,0.0)},
}
def finished_retort(b):
    BUILD[SPEC['id']](b)
    import retort_finishes
    retort_finishes.apply(b,project,paint,SPEC['grade'])

export_candidate(finished_retort,{**port_markers(),**MARKERS[SPEC['id']]})
