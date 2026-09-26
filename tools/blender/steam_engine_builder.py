"""Steam engine candidate builder (see .asset-image/batches/modules-1/BRIEF.md). One asset per run.
Single-cylinder, non-condensing slide-valve horizontal mill engine: girder bed, overhung disc crank,
flywheel in a slotted brick foundation, eccentric-driven valve, bevel-driven Porter governor, drop leg
with drain pocket and trap, displacement lubricator, exhaust head. Design and sizing:
.asset-image/batches/modules-1/steam_engine/design.md. Godot metres; rest pose is crank angle phi=0.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

# ---------------------------------------------------------------- mechanism (design.md section 5)
H=1.05                      # crank axis height, standard shaft coupling
XC=-.62; R=.3556/2; L=.90   # cylinder/rod plane, crank radius (14 in stroke), connecting rod
XE=-.165; XV=-.38           # eccentric plane, valve spindle line
E=.035; LE=1.10; LAP=.020; LEAD=.003
DELTA=math.asin((LAP+LEAD)/E); PSI0=math.pi/2+DELTA   # eccentric leads the crank pin
XG=.10; RW=.14; RP=.14; FACE=.05; GOV=1.0             # governor apex, mitre pitch radii, spindle/crank speed
XR=.20                                                 # governor rod and throttle lever line
RPM=120; BRASS_KG=8500; IRON_KG=7800                   # running speed and densities for the governor check
GOV_TOP=2.1525; GOV_BALL_Y=1.966; GOV_COLLAR=1.885     # arm pivot, ball plane, sleeve-collar pivot
GOV_BALL_R=.065; GOV_LOAD_R=.08; GOV_LOAD_H=.076       # 9.8 kg brass balls, 11.9 kg load (see check_governor)
XF=.75                                                 # flywheel plane
BAR=.11                                                # crosshead guide half-gap

def crank(phi):
    yp=H-R*math.sin(phi); zp=R*math.cos(phi)
    return yp,zp,zp-math.sqrt(L*L-(yp-H)**2)
def eccentric(phi):
    ye=H-E*math.sin(phi+PSI0); ze=E*math.cos(phi+PSI0)
    return ye,ze,ze-math.sqrt(LE*LE-(ye-H)**2)
YE0,ZE0,ZV0=eccentric(0)
ZX0=crank(0)[2]
ROD0=math.asin((H-YE0)/LE)
brass=paint('Brass',(.62,.45,.18),.32,.85)
PIV={'DriveRotor':(0,H,0),'PistonSlider':(XC,H,ZX0),'PistonRod':(XC,H,R),
     'EccentricRod':(XE,YE0,ZE0),'ValveSlider':(XV,H,ZV0),'GovernorSpindle':(XG,H,0)}

# ---------------------------------------------------------------- small helpers
def tint(ob,value):
    attr=ob.data.color_attributes.get('Weathering')
    for d in attr.data: d.color=(value,value,value,1)
    return ob
def box(b,name,x0,x1,y0,y1,z0,z1,m=None,bevelled=True):
    p=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2); s=(x1-x0,y1-y0,z1-z0)
    return plate(b,name,p,s,m or iron) if bevelled else b.box(name,p,s,m or iron)
def frustum(b,name,c0,c1,r0,r1,axis='y',m=None,n=None,teeth=0):
    """Closed truncated cone; teeth>0 gives a notched (gear) outline."""
    from curved_shapes import segments
    n=teeth*2 if teeth else (n or lod_pick(b,16,10,6)); u,v=circle_frame(axis); verts=[]
    if not teeth:n=segments(max(r0,r1),b.lod,n)
    for c,r in ((Vector(c0),r0),(Vector(c1),r1)):
        for i in range(n):
            rr=r-(.007 if teeth and i%2 else 0)
            verts.append(tuple(c+(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))*rr))
    faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    return surface(b,name,verts,faces,m or iron,not teeth)
def ball(b,name,c,r,m=None):
    rings=lod_pick(b,5,4,2); segs=lod_pick(b,8,6,4); verts=[(c[0],c[1]-r,c[2])]
    for i in range(1,rings):
        t=math.pi*i/rings; y=-r*math.cos(t); rr=r*math.sin(t)
        for j in range(segs): verts.append((c[0]+rr*math.cos(j*math.tau/segs),c[1]+y,c[2]+rr*math.sin(j*math.tau/segs)))
    verts.append((c[0],c[1]+r,c[2])); top=len(verts)-1; faces=[]
    for j in range(segs): faces.append((0,1+(j+1)%segs,1+j))
    for i in range(rings-2):
        a0=1+i*segs; a1=a0+segs
        for j in range(segs): faces.append((a0+j,a0+(j+1)%segs,a1+(j+1)%segs,a1+j))
    last=1+(rings-2)*segs
    for j in range(segs): faces.append((last+j,last+(j+1)%segs,top))
    return surface(b,name,verts,faces,m or iron,True)
def loft(b,name,sections,m=None):
    """Rectangular sections (z, x0, x1, y0, y1) lofted along z: tapered rods, fish-bellied bars."""
    verts=[]
    for z,x0,x1,y0,y1 in sections: verts+=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]
    k=len(sections); faces=[]
    for i in range(k-1):
        for e in range(4): faces.append((4*i+e,4*i+(e+1)%4,4*(i+1)+(e+1)%4,4*(i+1)+e))
    faces+=[(3,2,1,0),(4*(k-1),4*(k-1)+1,4*(k-1)+2,4*(k-1)+3)]
    return surface(b,name,verts,faces,m or iron)
def sector_x(b,name,x0,x1,r0,r1,a0,a1,steps,m=None):
    """Annular sector about the crank axis between planes x0..x1 (angle 0 = +z, pi/2 = -y)."""
    verts=[]
    for x in (x0,x1):
        for r in (r0,r1):
            for k in range(steps+1):
                t=a0+(a1-a0)*k/steps; verts.append((x,H-r*math.sin(t),r*math.cos(t)))
    s=steps+1
    def i(xi,ri,k): return (xi*2+ri)*s+k
    faces=[]
    for k in range(steps):
        faces+=[(i(0,0,k),i(0,1,k),i(0,1,k+1),i(0,0,k+1)),(i(1,0,k),i(1,0,k+1),i(1,1,k+1),i(1,1,k)),
                (i(0,0,k),i(0,0,k+1),i(1,0,k+1),i(1,0,k)),(i(0,1,k),i(1,1,k),i(1,1,k+1),i(0,1,k+1))]
    faces+=[(i(0,0,0),i(1,0,0),i(1,1,0),i(0,1,0)),(i(0,0,steps),i(0,1,steps),i(1,1,steps),i(1,0,steps))]
    return surface(b,name,verts,faces,m or iron,True)
def near(b): return b.lod=='near'
def lag(b,name,points,r,bands,band_axis):
    """Wood lagging sleeve over a hot pipe run, with iron retaining bands."""
    lean_tube(b,name,rounded_path(points,max(r*2.2,.10),lod_pick(b,3,2,1)),r,lod_pick(b,10,8,6),wood)
    if b.lod=='far': return
    for c in bands: b.cyl(name+'_band',c,r+.006,.03,iron,axis=band_axis,n=lod_pick(b,10,8,6))
PIPES={}
def pip(b,name,points,r,**kw):
    PIPES.setdefault(name,[]).append((points,r))
    return pipe(b,name,points,r,**kw)
def small_pipe(b,name,points,r):
    """Drain and instrument lines: few sides and short fillets keep them cheap."""
    PIPES.setdefault(name,[]).append((points,r))
    return lean_tube(b,name,rounded_path(points,max(r*3,.05),lod_pick(b,2,1,1)),r,lod_pick(b,6,4,4))

# ---------------------------------------------------------------- static structure
def foundations(b):
    # Brick engine bed with stone coping; the flywheel's lower rim turns in a lined slot.
    box(b,'Foundation_A',-1.00,.20,0,.34,-2.00,.45,brick)
    for name,x0,x1,z0,z1 in [('Foundation_B1',.20,.60,-.95,.95),('Foundation_B2',.90,2.10,-.95,.95),
                             ('Foundation_B3',.60,.90,-.95,-.68),('Foundation_B4',.60,.90,.68,.95)]:
        box(b,name,x0,x1,0,.34,z0,z1,brick)
    box(b,'Slot_floor',.60,.90,0,.10,-.68,.68,brick)
    box(b,'Coping_A',-1.03,.20,.34,.40,-2.03,.48,refractory)
    for name,x0,x1,z0,z1 in [('Coping_B1',.20,.60,-.98,.98),('Coping_B2',.90,2.13,-.98,.98),
                             ('Coping_B3',.60,.90,-.98,-.68),('Coping_B4',.60,.90,.68,.98)]:
        box(b,name,x0,x1,.34,.40,z0,z1,refractory)
    brick_pier(b,'Outboard_plinth',1.85,0,.40,.70,.44,.60)
    pillow_block(b,'Outboard_bearing',(1.85,H,0),'x',.07,foot_to=.78)
    brick_pier(b,'Duckfoot_pier',-1.40,-1.565,0,.44,.34,.34)
    # Open condensate trough and gully for trap, drain cocks, bend drain and exhaust-head drip.
    tint(b.box('Drain_trough',(-.625,.01,-2.15),(1.85,.02,.14),refractory),.55)
    for z in [-2.20,-2.10]: b.box('Drain_trough_side',(-.625,.05,z),(1.85,.10,.04),refractory)
    b.box('Drain_trough_end',(-1.53,.05,-2.15),(.04,.10,.14),refractory)
    tint(b.box('Gully_grate',(.40,.012,-2.15),(.20,.024,.18)),.5)

def bed(b):
    # Cast girder bed: box girder under the guides, U end flange for the cylinder, low web and
    # main-bearing block beside the overhung crank.
    box(b,'Bed_top_flange',-.88,-.34,.80,.84,-1.26,-.50)
    for x in [-.84,-.40]: box(b,'Bed_web',x-.02,x+.02,.44,.80,-1.26,-.50)
    box(b,'Bed_sole',-.88,-.34,.40,.44,-1.26,-.50)
    box(b,'Bed_end_cheek',-.82,-.72,.40,1.25,-1.30,-1.26)
    box(b,'Bed_end_cheek',-.52,-.42,.40,1.25,-1.30,-1.26)
    box(b,'Bed_end_sill',-.72,-.52,.40,.86,-1.30,-1.26)
    box(b,'Bed_low_web',-.86,-.22,.40,.74,-.50,-.25)
    box(b,'Bed_bearing_block',-.46,-.22,.40,.90,-.25,.25)
    b.cyl('Main_bearing_housing',(-.34,H,0),.14,.24,iron,axis='x',n=lod_pick(b,16,12,8))
    box(b,'Main_bearing_cap',-.46,-.22,1.19,1.25,-.17,.17)
    if b.lod!='far': b.cyl('Main_bearing_oil_cup',(-.34,1.28,0),.028,.06,iron,n=8)
    if near(b):
        for z in [-.14,.14]: b.cyl('Main_bearing_stud',(-.34,1.24,z),.014,.10,iron,n=6)
    # Fish-bellied guide bars (belly away from the crosshead) and their brackets.
    for sign in [1,-1]:
        inner=H+sign*BAR; ends=inner+sign*.05; belly=inner+sign*.075
        lo,hi=(inner,ends) if sign>0 else (ends,inner); mlo,mhi=(inner,belly) if sign>0 else (belly,inner)
        loft(b,'Guide_bar',[(-1.20,XC-.035,XC+.035,lo,hi),(-.91,XC-.035,XC+.035,mlo,mhi),(-.62,XC-.035,XC+.035,lo,hi)])
    for zc in [-1.22,-.60]:
        box(b,'Guide_bracket_top',XC-.12,XC+.12,1.21,1.25,zc-.02,zc+.02,bevelled=False)
        box(b,'Guide_bracket_sill',XC-.12,XC+.12,.84,.89,zc-.02,zc+.02,bevelled=False)
        if b.lod!='far':
            for dx in [-.10,.10]: box(b,'Guide_bracket_cheek',XC+dx-.02,XC+dx+.02,.84,1.25,zc-.02,zc+.02,bevelled=False)
    # Valve rod guide on the girder flange; ties sit outside the block's travel.
    box(b,'Valve_guide_pedestal',XV-.04,XV+.04,.84,.97,-1.22,-.98)
    box(b,'Valve_guide_slide',XV-.02,XV+.02,.97,1.00,-1.23,-.97,bevelled=False)
    box(b,'Valve_guide_slide',XV-.02,XV+.02,1.10,1.13,-1.23,-.97,bevelled=False)
    if b.lod!='far':
        for z in [-1.215,-.985]:
            b.beam('Valve_guide_post',(-.45,.84,z),(-.45,1.13,z),.03)
            b.beam('Valve_guide_tie',(-.465,1.115,z),(XV,1.115,z),.03)

def cylinder(b):
    ax=(XC,H)
    b.cyl('Cylinder_lagging',(XC,H,-1.565),.175,.46,wood,axis='z',n=lod_pick(b,24,16,10))
    if b.lod!='far':
        for z in [-1.44,-1.69]: b.cyl('Lagging_band',(XC,H,z),.181,.025,iron,axis='z',n=lod_pick(b,16,12,10))
    for z in [-1.3175,-1.8125]: b.cyl('Cylinder_cover',(XC,H,z),.18,.035,iron,axis='z',n=lod_pick(b,24,16,10))
    if b.lod!='far': b.cyl('Cylinder_back_boss',(XC,H,-1.85),.10,.04,iron,axis='z',n=lod_pick(b,16,10,8))
    bolt_circle(b,'Cover_bolt',(XC,H,-1.30),'z',.155,6,.014,.03)
    bolt_circle(b,'Cover_bolt',(XC,H,-1.83),'z',.155,6,.014,.03)
    b.cyl('Stuffing_box',(XC,H,-1.26),.06,.08,iron,axis='z',n=lod_pick(b,12,10,8))
    b.cyl('Gland',(XC,H,-1.205),.075,.03,iron,axis='z',n=lod_pick(b,12,10,8))
    if near(b):
        for dx in [-.06,.06]: b.cyl('Gland_stud',(XC+dx,H,-1.24),.01,.12,iron,axis='z',n=6)
    box(b,'Cylinder_back_foot',XC-.12,XC+.12,.40,.87,-1.87,-1.80)
    b.cyl('Exhaust_outlet_boss',(XC,.855,-1.565),.11,.04,iron,n=lod_pick(b,16,10,8))
    # Slide-valve chest cast on the flywheel side of the barrel.
    box(b,'Valve_chest',-.475,-.28,.86,1.26,-1.78,-1.35)
    box(b,'Valve_chest_cover',-.28,-.25,.84,1.28,-1.80,-1.33)
    box(b,'Chest_lagging',-.49,-.235,.83,1.285,-1.81,-1.32,wood)
    if b.lod!='far':
        for z in [-1.45,-1.68]: box(b,'Chest_lagging_band',-.50,-.225,.82,1.295,z-.02,z+.02,bevelled=False)
    b.cyl('Steam_inlet_boss',(XV,1.28,-1.565),.075,.04,iron,n=lod_pick(b,12,10,8))
    b.cyl('Valve_gland',(XV,H,-1.33),.045,.04,iron,axis='z',n=lod_pick(b,12,8,6))
    # Cylinder drain cocks linked to one handle on the driver's side.
    if b.lod!='far':
        for z in [-1.36,-1.76]:
            b.cyl('Drain_cock',(XC,.845,z),.02,.06,iron,n=8)
            b.beam('Drain_cock_lever',(XC,.80,z),(-.45,.80,z),.025)
        b.beam('Drain_cock_link',(-.45,.80,-1.76),(-.45,.80,-1.36),.025)
        b.beam('Drain_cock_cross',(-.45,.80,-1.36),(-.20,.80,-1.36),.025)
        b.beam('Drain_cock_handle',(-.20,.80,-1.36),(-.20,1.10,-1.36),.03)
        b.cyl('Drain_cock_knob',(-.20,1.11,-1.36),.022,.05,iron,n=8)
        small_pipe(b,'Drain_pipe',[(XC,.815,-1.36),(XC,.46,-1.36),(-.95,.46,-1.36),(-.95,.46,-1.76)],.018)
        small_pipe(b,'Drain_pipe',[(XC,.815,-1.76),(XC,.46,-1.76),(-.95,.46,-1.76),(-.95,.46,-2.06),(-.95,.10,-2.15)],.018)

STEAM_MAIN=[(0,3.08,-2.94),(0,3.08,-2.35),(0,1.00,-2.35)]
BRANCH=[(0,1.45,-2.195),(0,1.45,-1.565),(XV,1.45,-1.565),(XV,1.30,-1.565)]
EXHAUST=[(XC,.835,-1.565),(XC,.62,-1.565),(-1.40,.62,-1.565),(-1.40,3.62,-1.565)]

def steam(b):
    # Overhead main from the north port, drop leg with drain pocket and trap, then the engine
    # branch: stop valve, governor throttle, displacement lubricator, chest inlet.
    if b.lod=='far': b.cyl('Steam_port_mouth',(0,3.08,-2.94),.105,.12,iron,axis='z',n=8)
    else: pip(b,'Steam_port_mouth',[(0,3.08,-3.0),(0,3.08,-2.88)],.105,hollow=True)
    b.cyl('Steam_port_flange',(0,3.08,-2.97),.17,.06,iron,axis='z',n=lod_pick(b,16,12,8))
    bolt_circle(b,'Steam_port_bolt',(0,3.08,-2.93),'z',.135,8,.016,.04)
    pip(b,'Steam_main',STEAM_MAIN,.105)
    b.cyl('Steam_tee',(0,1.45,-2.35),.125,.18,iron,n=lod_pick(b,16,12,8))
    b.cyl('Steam_tee_socket',(0,1.45,-2.225),.085,.06,iron,axis='z',n=lod_pick(b,12,8,6))
    b.cyl('Pocket_blind_flange',(0,.985,-2.35),.15,.03,iron,n=lod_pick(b,16,12,8))
    column(b,'Steam_main_post',0,-2.72,0,2.95,size=.10)
    box(b,'Steam_main_saddle',-.11,.11,2.95,2.975,-2.80,-2.64)
    if b.lod!='far':
        b.beam('Drop_leg_stay',(0,2.20,-2.675),(0,2.20,-2.465),.045)
        b.cyl('Drop_leg_clamp',(0,2.20,-2.35),.152,.05,iron,n=lod_pick(b,16,12,8))
        b.cyl('Blowdown_cock',(0,.945,-2.35),.025,.05,iron,n=8)
        small_pipe(b,'Trap_line',[(.10,1.03,-2.35),(.21,1.03,-2.35)],.016)
        b.cyl('Steam_trap',(.26,1.03,-2.35),.05,.10,iron,axis='x',n=lod_pick(b,12,8,6))
        small_pipe(b,'Trap_discharge',[(.31,1.03,-2.35),(.40,1.03,-2.35),(.40,.10,-2.35),(.40,.10,-2.15)],.016)
    if near(b): b.beam('Blowdown_handle',(0,.935,-2.35),(.10,.935,-2.35),.018)
    pip(b,'Engine_branch',BRANCH,.065)
    # Owner standard: hot surfaces insulated. Wood lagging over felt, iron bands, as on the cylinder.
    lag(b,'Steam_main_lagging',[(0,3.08,-2.86),(0,3.08,-2.35),(0,1.56,-2.35)],.135,[(0,2.62,-2.35),(0,2.10,-2.35),(0,1.72,-2.35)],'y')
    lag(b,'Branch_lagging',[(0,1.45,-1.74),(0,1.45,-1.565),(XV,1.45,-1.565),(XV,1.31,-1.565)],.095,[(-.10,1.45,-1.565),(-.30,1.45,-1.565)],'x')
    # Stop valve with its handwheel toward the driver's floor.
    b.cyl('Stop_valve_body',(0,1.45,-2.06),.095,.14,iron,axis='z',n=lod_pick(b,12,8,6))
    if b.lod!='far':
        for z in [-2.1425,-1.9775]: b.cyl('Stop_valve_flange',(0,1.45,z),.11,.025,iron,axis='z',n=lod_pick(b,12,8,6))
    b.cyl('Stop_valve_bonnet',(.13,1.45,-2.06),.055,.10,iron,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('Stop_valve_stem',(.23,1.45,-2.06),.014,.10,iron,axis='x',n=6)
    if b.lod=='far': b.cyl('Stop_valve_wheel',(.28,1.45,-2.06),.13,.03,iron,axis='x',n=8)
    else: handwheel(b,'Stop_valve_wheel',(.28,1.45,-2.06),'x',.13)
    # Governor throttle valve; its lever is driven by the governor rod, not by hand.
    b.cyl('Throttle_body',(0,1.45,-1.82),.085,.14,iron,axis='z',n=lod_pick(b,12,8,6))
    b.cyl('Throttle_spindle',((XR+.01)/2,1.45,-1.82),.012,XR+.01,iron,axis='x',n=6)
    b.beam('Throttle_lever',(XR,1.45,-1.82),(XR,1.625,-1.82),.025)
    # Displacement lubricator feeding cylinder oil into the live steam.
    b.cyl('Lubricator_neck',(-.22,1.545,-1.565),.018,.06,iron,n=8)
    b.cyl('Lubricator_vessel',(-.22,1.645,-1.565),.06,.14,iron,n=lod_pick(b,12,8,6))
    b.cyl('Lubricator_cap',(-.22,1.73,-1.565),.03,.03,iron,n=8)
    if near(b):
        b.cyl('Lubricator_drain',(-.22,1.59,-1.50),.012,.05,iron,axis='z',n=6)
        small_pipe(b,'Lubricator_condenser',[(-.07,1.515,-1.565),(-.07,1.80,-1.565),(-.22,1.80,-1.565),(-.22,1.745,-1.565)],.012)
    # Main-pressure gauge on a siphon beside the tee, facing the driver.
    if b.lod!='far':
        small_pipe(b,'Gauge_siphon',[(0,1.535,-2.19),(0,1.90,-2.19),(.06,1.90,-2.19)],.012)
        b.cyl('Gauge_case',(.10,1.90,-2.19),.09,.05,iron,axis='x',n=lod_pick(b,16,12,8))
        b.cyl('Gauge_face',(.128,1.90,-2.19),.076,.006,refractory,axis='x',n=lod_pick(b,16,12,8))
    if near(b): b.beam('Gauge_needle',(.133,1.90,-2.19),(.133,1.945,-2.155),.008)

def exhaust(b):
    # Exhaust leaves under the cylinder, runs west to a duckfoot bend and rises to the head.
    pip(b,'Exhaust_pipe',EXHAUST,.075)
    b.cyl('Duckfoot_foot',(-1.40,.58,-1.565),.05,.12,iron,n=lod_pick(b,12,8,6))
    frustum(b,'Exhaust_head_cone',(-1.40,3.60,-1.565),(-1.40,3.72,-1.565),.075,.19)
    b.cyl('Exhaust_head_body',(-1.40,3.89,-1.565),.19,.34,iron,n=lod_pick(b,16,12,8))
    frustum(b,'Exhaust_head_cowl',(-1.40,4.06,-1.565),(-1.40,4.12,-1.565),.19,.16)
    if b.lod=='far': tint(b.cyl('Exhaust_mouth',(-1.40,4.14,-1.565),.15,.12,iron,n=8),.45)
    else: tint(tube(b,'Exhaust_mouth',[(-1.40,4.08,-1.565),(-1.40,4.20,-1.565)],.15,.02),.45)
    column(b,'Exhaust_column',-1.72,-1.565,0,3.80,size=.09)
    for y in [2.0,3.4]:
        b.beam('Exhaust_clamp_arm',(-1.675,y,-1.565),(-1.46,y,-1.565),.04)
        if b.lod!='far': b.cyl('Exhaust_clamp',(-1.40,y,-1.565),.09,.05,iron,n=lod_pick(b,12,8,6))
    if b.lod!='far':
        small_pipe(b,'Bend_drain',[(-1.40,.62,-1.64),(-1.40,.62,-1.82),(-1.40,.10,-1.82),(-1.40,.10,-2.15)],.016)
        b.cyl('Bend_drain_cock',(-1.40,.80,-1.82),.02,.05,iron,n=8)
        small_pipe(b,'Head_drip',[(-1.21,3.74,-1.565),(-1.21,.80,-1.565),(-1.21,.80,-1.88),(-1.21,.10,-1.88),(-1.21,.10,-2.15)],.014)

def governor_static(b):
    # Pillar south of the shaft clears the bevel wheel, strap orbit and rod; two arms carry the
    # spindle bearings. A bell crank turns sleeve lift into rod travel toward the throttle lever.
    column(b,'Governor_pillar',XG,.42,.40,1.70,size=.10)
    for y in [1.30,1.62]:
        box(b,'Governor_arm',XG-.03,XG+.03,y-.03,y+.03,.04,.42)
        if b.lod!='far': b.cyl('Governor_boss',(XG,y,0),.04,.07,iron,n=lod_pick(b,12,8,6))
    b.cyl('Governor_collar_ring',(XG,1.70,0),.06,.02,iron,n=lod_pick(b,12,8,6))
    b.beam('Governor_rod',(XR,1.62,0),(XR,1.62,-1.82),.025)
    if b.lod!='far':
        b.beam('Governor_gusset',(XG,1.40,.40),(XG,1.59,.20),.04)
        box(b,'Bell_crank_bracket',XG+.03,XR+.02,1.59,1.65,.08,.12)
        b.beam('Bell_crank_post',(XR,1.65,.10),(XR,1.71,.10),.02)
        b.cyl('Bell_crank_pivot',(XR,1.70,.05),.012,.10,iron,axis='z',n=6)
        b.beam('Bell_crank_arm',(XG+.065,1.70,0),(XR,1.70,0),.02)
        b.beam('Bell_crank_drop',(XR,1.70,0),(XR,1.62,0),.02)
        b.beam('Governor_rod_stand',(XR,.40,-.95),(XR,1.60,-.95),.04)
        b.cyl('Governor_rod_eye',(XR,1.62,-.95),.02,.03,iron,axis='z',n=8)

def rail_run(b,name,points,height=1.05):
    # Light tubular guard: 35 mm posts at up to 2.4 m, 30 mm top rail, knee rail at near only.
    pts=[Vector((x,0,z)) for x,z in points]; spacing=lod_pick(b,2.4,2.4,3.5)
    for i,(a_,c) in enumerate(zip(pts,pts[1:])):
        n=max(1,math.ceil((c-a_).length/spacing))
        for k in range(0 if i==0 else 1,n+1):
            q=a_+(c-a_)*(k/n); b.beam(name+'_post',tuple(q),tuple(q+Vector((0,height,0))),.035)
        up=Vector((0,height,0)); b.beam(name+'_rail',tuple(a_+up),tuple(c+up),.03)
        if near(b): b.beam(name+'_knee',tuple(a_+up*.5),tuple(c+up*.5),.022)
def rails(b):
    rail_run(b,'Guard_rail',[(-1.08,-1.30),(-1.08,1.05),(2.20,1.05),(2.20,.30)])
    rail_run(b,'Guard_rail',[(.45,-1.05),(2.20,-1.05),(2.20,-.30)])

# ---------------------------------------------------------------- moving groups
def drive_rotor(b):
    def build():
        b.cyl('Crankshaft',((-.52+2.64)/2,H,0),.07,2.64+.52,iron,axis='x',n=lod_pick(b,16,12,8))
        b.cyl('Crank_disc',(-.52,H,0),.27,.08,iron,axis='x',n=lod_pick(b,24,16,10))
        # Cast balance crescent opposite the pin, on the rod side but inside the rod's clearance.
        if b.lod!='far': sector_x(b,'Balance_crescent',-.575,-.56,.17,.26,math.pi-.95,math.pi+.95,lod_pick(b,6,4,2))
        tint(b.cyl('Crank_pin',(-.63,H,R),.035,.14,iron,axis='x',n=lod_pick(b,12,8,6)),1.12)
        if near(b): b.cyl('Crank_pin_washer',(-.69,H,R),.05,.02,iron,axis='x',n=8)
        b.cyl('Eccentric_sheave',(XE,YE0,ZE0),.135,.06,iron,axis='x',n=lod_pick(b,20,12,8))
        # Bevel wheel: back hub, then the toothed cone whose apex lies on the spindle axis.
        b.cyl('Bevel_wheel_hub',(XG-RP-.02,H,0),.10,.04,iron,axis='x',n=lod_pick(b,16,10,6))
        k=(math.hypot(RW,RP)-FACE)/math.hypot(RW,RP)
        frustum(b,'Bevel_wheel',(XG-RP,H,0),(XG-RP*k,H,0),RW+.008,RW*k+.006,axis='x',n=lod_pick(b,0,12,8),teeth=16 if near(b) else 0)
        if b.lod!='far':
            for x,w in [(-.2125,.015),(1.72,.03),(1.98,.03)]: b.cyl('Shaft_collar',(x,H,0),.085,w,iron,axis='x',n=lod_pick(b,12,8,8))
        spoked_wheel(b,'Flywheel',(XF,H,0),'x',.90,.14,.18,6,hub_r=.16,spoke_w=.07)
        b.cyl('Coupling_hub',(2.72,H,0),.14,.16,iron,axis='x',n=lod_pick(b,20,12,8))
        b.cyl('Half_coupling',(2.90,H,0),.21,.20,iron,axis='x',n=lod_pick(b,20,12,8))
        if near(b):
            for i in range(8):
                t=i*math.tau/8; b.cyl('Coupling_bolt',(2.77,H+.155*math.sin(t),.155*math.cos(t)),.028,.06,iron,axis='x',n=6)
    moving(b,'DriveRotor',PIV['DriveRotor'],build)

def piston_slider(b):
    z=ZX0
    def build():
        # Box crosshead: the connecting rod's small end works between the cheeks.
        for dx in [-.06,.06]: box(b,'Crosshead_cheek',XC+dx-.01,XC+dx+.01,H-.088,H+.088,z-.085,z+.085)
        for dy in [-.098,.098]: tint(box(b,'Crosshead_slipper',XC-.07,XC+.07,H+dy-.01,H+dy+.01,z-.085,z+.085),1.1)
        box(b,'Crosshead_end',XC-.07,XC+.07,H-.088,H+.088,z-.085,z-.065)
        tint(b.cyl('Crosshead_pin',(XC,H,z),.025,.14,iron,axis='x',n=lod_pick(b,12,8,4)),1.12)
        rod_from=z-.085; piston=z-.665
        tint(b.cyl('Piston_rod',(XC,H,(rod_from+piston)/2),.022,rod_from-piston,iron,axis='z',n=lod_pick(b,12,8,6)),1.13)
        b.cyl('Internal_Piston',(XC,H,piston),.094,.08,iron,axis='z',n=16)
    moving(b,'PistonSlider',PIV['PistonSlider'],build)

def piston_rod(b):
    def build():
        box(b,'Rod_big_end',XC-.045,XC+.045,H-.075,H+.075,R-.075,R+.075)
        if near(b):
            for dz in [-.055,.055]: b.cyl('Rod_cap_bolt',(XC,H,R+dz),.012,.17,iron,n=6)
            b.cyl('Rod_oil_cup',(XC,H+.10,R),.018,.05,iron,n=8)
        a=R-.075; c=R-L+.045
        loft(b,'Rod_shank',[(a,XC-.0225,XC+.0225,H-.0375,H+.0375),(c,XC-.0225,XC+.0225,H-.0275,H+.0275)])
        b.cyl('Rod_small_end',(XC,H,R-L),.045,.045,iron,axis='x',n=lod_pick(b,12,8,6))
    moving(b,'PistonRod',PIV['PistonRod'],build)

def ecc_rod_point(z):
    t=(z-ZE0)/(ZV0-ZE0); y=YE0+(H-YE0)*t
    x=XE if z>=-.55 else (XV if z<=-.95 else XE+(XV-XE)*(-.55-z)/.40)
    return (x,y,z)

def eccentric_rod(b):
    def build():
        annulus(b,'Eccentric_strap',(XE,YE0,ZE0),'x',.14,.17,.07,n=lod_pick(b,20,12,8))
        lug=ecc_rod_point(ZE0-.21)
        box(b,'Strap_lug',XE-.035,XE+.035,lug[1]-.035,lug[1]+.035,lug[2]-.05,lug[2]+.05)
        if near(b):
            for dy in [-.022,.022]: b.cyl('Strap_bolt',(XE,lug[1]+dy,lug[2]),.011,.09,iron,axis='x',n=6)
            b.cyl('Strap_oil_cup',(XE,YE0+.19,ZE0),.018,.04,iron,n=8)
        stations=[ZE0-.26,-.55,-.95,ZV0+.03]
        for z0,z1 in zip(stations,stations[1:]): b.beam('Eccentric_rod',ecc_rod_point(z0),ecc_rod_point(z1),.035)
        b.cyl('Eccentric_rod_eye',(XV,H,ZV0),.028,.03,iron,axis='x',n=lod_pick(b,12,8,6))
    moving(b,'EccentricRod',PIV['EccentricRod'],build)

def valve_slider(b):
    z=ZV0
    def build():
        for dx in [-.024,.024]: b.box('Valve_block_cheek',(XV+dx,H,z),(.012,.09,.10))
        if b.lod!='far':
            for dy in [-.042,.042]: tint(b.box('Valve_block_shoe',(XV,H+dy,z),(.06,.012,.10)),1.1)
        b.cyl('Valve_block_pin',(XV,H,z),.01,.07,iron,axis='x',n=lod_pick(b,6,6,4))
        tint(b.cyl('Valve_spindle',(XV,H,(z-.05-1.56)/2),.016,1.56+z-.05,iron,axis='z',n=lod_pick(b,8,6,6)),1.13)
        b.box('Internal_Slide_valve',(-.445,H,-1.565+(ZV0+LE)),(.06,.10,.20))
    moving(b,'ValveSlider',PIV['ValveSlider'],build)

def governor_spindle(b):
    # Porter loaded governor at crank speed: 9 kg balls on 0.32 m arms, 11 kg load hung from the
    # sleeve collar; equilibrium arm height 0.19 m at 120 rpm (design.md section 5).
    k=(math.hypot(RW,RP)-FACE)/math.hypot(RW,RP)
    top=GOV_TOP; balls=GOV_BALL_Y; collar=GOV_COLLAR
    def build():
        tint(b.cyl('Governor_spindle',(XG,(1.155+2.22)/2,0),.022,2.22-1.155,iron,n=lod_pick(b,8,6,6)),1.1)
        frustum(b,'Bevel_pinion',(XG,H+RW,0),(XG,H+RW*k,0),RP+.008,RP*k+.005,axis='y',n=lod_pick(b,0,12,8),teeth=12 if near(b) else 0)
        if b.lod!='far': b.cyl('Pinion_hub',(XG,1.21,0),.05,.04,iron,n=lod_pick(b,12,8,6))
        b.cyl('Governor_top_cap',(XG,top+.025,0),.05,.05,brass,n=lod_pick(b,12,8,6))
        if b.lod!='far': b.cyl('Governor_finial',(XG,top+.075,0),.022,.05,brass,n=8)
        for sgn in [-1,1]:
            ballc=(XG+sgn*.30,balls,0)
            b.beam('Governor_arm_link',(XG+sgn*.04,top,0),ballc,.026)
            b.beam('Governor_lower_link',ballc,(XG+sgn*.04,collar,0),.02)
            ball(b,'Governor_ball',ballc,GOV_BALL_R,brass)
        b.cyl('Governor_sleeve_collar',(XG,collar,0),.05,.03,iron,n=lod_pick(b,12,8,6))
        b.cyl('Governor_load',(XG,collar-.021-GOV_LOAD_H/2,0),GOV_LOAD_R,GOV_LOAD_H,iron,n=lod_pick(b,16,12,8))
        b.cyl('Governor_sleeve',(XG,1.785,0),.03,.19,iron,n=lod_pick(b,10,8,6))
        if b.lod!='far': b.cyl('Governor_groove_collar',(XG,1.70,0),.04,.03,iron,n=lod_pick(b,12,8,6))
    moving(b,'GovernorSpindle',PIV['GovernorSpindle'],build)

# ---------------------------------------------------------------- self-checks (design.md section 8)
def godot(v): return (v.x,v.z,-v.y)
def members(b,prefix):
    return [ob for ob in b.col.objects if ob.type=='MESH' and ob.name.split('.')[0]==prefix]
def centre(b,prefix):
    obs=members(b,prefix); assert obs,'missing part '+prefix
    ob=obs[0]; pts=[godot(ob.matrix_world@Vector(c)) for c in ob.bound_box]
    return tuple(sum(p[i] for p in pts)/8 for i in range(3))
def rot_x(p,pivot,angle):
    y=p[1]-pivot[1]; z=p[2]-pivot[2]; c,s=math.cos(angle),math.sin(angle)
    return (p[0],pivot[1]+y*c-z*s,pivot[2]+y*s+z*c)
def rot_y(p,pivot,angle):
    x=p[0]-pivot[0]; z=p[2]-pivot[2]; c,s=math.cos(angle),math.sin(angle)
    return (pivot[0]+x*c+z*s,p[1],pivot[2]-x*s+z*c)
def pose(group,p,phi):
    """Game relations of design.md section 5, applied to a rest-pose Godot point."""
    if group=='DriveRotor': return rot_x(p,PIV[group],phi)
    if group=='PistonSlider': return (p[0],p[1],p[2]+crank(phi)[2]-ZX0)
    if group=='PistonRod':
        yp,zp,_=crank(phi); q=rot_x(p,PIV[group],math.asin((H-yp)/L)); return (q[0],q[1]+yp-H,q[2]+zp-R)
    if group=='EccentricRod':
        ye,ze,_=eccentric(phi); q=rot_x(p,PIV[group],math.asin((H-ye)/LE)-ROD0); return (q[0],q[1]+ye-YE0,q[2]+ze-ZE0)
    if group=='ValveSlider': return (p[0],p[1],p[2]+eccentric(phi)[2]-ZV0)
    if group=='GovernorSpindle': return rot_y(p,PIV[group],GOV*phi)
    return p
def dist_yz(p,q): return math.hypot(p[1]-q[1],p[2]-q[2])

def check(b):
    bpy.context.view_layer.update()
    runtime=[ob for ob in b.col.objects if ob.type=='MESH' and not ob.name.startswith('Internal_')]
    group_of=lambda ob: ob.get('assembly','Static')
    # Contract: flange and coupling faces on the footprint edges, rotor swept radius.
    flange_z=min(godot(ob.matrix_world@v.co)[2] for ob in members(b,'Steam_port_flange')+members(b,'Steam_port_mouth') for v in ob.data.vertices)
    assert abs(flange_z+3.0)<.001,('steam flange face',flange_z)
    coupling_x=max(godot(ob.matrix_world@v.co)[0] for ob in members(b,'Half_coupling') for v in ob.data.vertices)
    assert abs(coupling_x-3.0)<.001,('coupling face',coupling_x)
    for ob in runtime:
        if group_of(ob)=='DriveRotor':
            for v in ob.data.vertices:
                p=godot(ob.matrix_world@v.co); assert math.hypot(p[1]-H,p[2])<.905,('rotor radius',ob.name,p)
    # Kinematic closure at 72 crank angles on the authored geometry.
    pin=centre(b,'Crank_pin'); big=centre(b,'Rod_big_end'); small=centre(b,'Rod_small_end'); xpin=centre(b,'Crosshead_pin')
    sheave=centre(b,'Eccentric_sheave'); strap=centre(b,'Eccentric_strap'); eye=centre(b,'Eccentric_rod_eye'); vpin=centre(b,'Valve_block_pin')
    assert abs(math.hypot(pin[1]-H,pin[2])-R)<.0005 and abs(math.hypot(sheave[1]-H,sheave[2])-E)<.0005
    lead=math.degrees(math.atan2(-(sheave[1]-H),sheave[2])-math.atan2(-(pin[1]-H),pin[2]))%360
    assert abs(lead-math.degrees(PSI0))<.3,('eccentric lead',lead)
    for i in range(72):
        phi=i*math.tau/72
        assert dist_yz(pose('PistonRod',big,phi),pose('DriveRotor',pin,phi))<.001,('big end',i)
        assert dist_yz(pose('PistonRod',small,phi),pose('PistonSlider',xpin,phi))<.001,('small end',i)
        assert dist_yz(pose('EccentricRod',strap,phi),pose('DriveRotor',sheave,phi))<.001,('strap',i)
        assert dist_yz(pose('EccentricRod',eye,phi),pose('ValveSlider',vpin,phi))<.001,('valve pin',i)
        assert abs(pose('PistonSlider',xpin,phi)[1]-H)<1e-4
    # Valve timing from the constants.
    zmid=-LE; cut=[]
    for i in range(1,3601):
        a,bb=math.radians((i-1)/10),math.radians(i/10)
        if -(eccentric(a)[2]-zmid)>=LAP>-(eccentric(bb)[2]-zmid): cut.append((ZX0-crank(bb)[2])/(2*R))
        if (eccentric(a)[2]-zmid)>=LAP>(eccentric(bb)[2]-zmid): cut.append((crank(bb)[2]-crank(math.pi)[2])/(2*R))
    assert len(cut)==2 and .60<=sum(cut)/2<=.66,('cut-off',cut)
    assert abs(-(ZV0-zmid)-(LAP+LEAD))<.0005
    # Bevel pair and neighbours.
    assert abs(XG-RP-(-.04))<1e-9 and abs(RW/RP-GOV)<1e-9
    wheel_back=min(godot(ob.matrix_world@v.co)[0] for ob in members(b,'Bevel_wheel_hub') for v in ob.data.vertices)
    strap_east=max(godot(ob.matrix_world@v.co)[0] for ob in members(b,'Eccentric_strap') for v in ob.data.vertices)
    assert wheel_back-strap_east>=.04,('strap to bevel wheel',wheel_back,strap_east)
    pinion_low=min(godot(ob.matrix_world@v.co)[1] for ob in members(b,'Bevel_pinion') for v in ob.data.vertices)
    assert pinion_low-(H+.07)>=.03,('pinion to shaft',pinion_low)
    # Porter governor: equilibrium height from the modelled masses and link angles must match the
    # modelled arm height. h = (g/w^2)*(m + (M/2)(1+q))/m with q = tan(link)/tan(arm) (Theory of Machines).
    ballob=members(b,'Governor_ball')[0]
    bp=[godot(ballob.matrix_world@Vector(c)) for c in ballob.bound_box]
    r_ball=(max(q_[1] for q_ in bp)-min(q_[1] for q_ in bp))/2
    loadob=members(b,'Governor_load')[0]
    lp=[godot(loadob.matrix_world@Vector(c)) for c in loadob.bound_box]
    r_load=(max(q_[0] for q_ in lp)-min(q_[0] for q_ in lp))/2; h_load=max(q_[1] for q_ in lp)-min(q_[1] for q_ in lp)
    mass_ball=4/3*math.pi*r_ball**3*BRASS_KG; mass_load=math.pi*r_load**2*h_load*IRON_KG
    h_arm=GOV_TOP-GOV_BALL_Y; h_link=GOV_BALL_Y-GOV_COLLAR; q_ratio=h_arm/h_link
    omega=RPM*math.tau/60*GOV
    h_eq=(9.81/omega**2)*(mass_ball+(mass_load/2)*(1+q_ratio))/mass_ball
    assert abs(h_eq-h_arm)<.006,('governor equilibrium',round(h_eq,4),round(h_arm,4),round(mass_ball,2),round(mass_load,2))
    span=.30-.04; lift=(span/h_arm+span/h_link)*(h_arm*.06)
    print('STEAM_ENGINE_GOVERNOR balls %.2f kg, load %.2f kg, q %.2f, h_eq %.4f m vs built %.4f m at %d rpm; sleeve travel +-%.0f mm for +-3%% speed'%(mass_ball,mass_load,q_ratio,h_eq,h_arm,RPM*GOV,1e3*lift))
    ball_x=max(godot(ob.matrix_world@v.co)[0] for ob in members(b,'Governor_ball') for v in ob.data.vertices)
    assert .66-ball_x>=.15,('governor ball to flywheel',ball_x)
    load_top=max(godot(ob.matrix_world@v.co)[1] for ob in members(b,'Governor_load') for v in ob.data.vertices)
    assert 1.885+(.08-.04)/(.30-.04)*(1.966-1.885)-load_top>=.02,('lower link clears load',load_top)
    # Circuits: steam and exhaust stay apart; pocket and trap rules; reach.
    def samples(path,step=.05):
        out=[]
        for p,q in zip(path,path[1:]):
            n=max(1,int((Vector(q)-Vector(p)).length/step))
            out+=[tuple(Vector(p).lerp(Vector(q),t/n)) for t in range(n+1)]
        return out
    gap=min((Vector(p)-Vector(q)).length for p in samples(STEAM_MAIN)+samples(BRANCH) for q in samples(EXHAUST))
    assert gap>=.105+.075+.05,('steam/exhaust separation',gap)
    assert BRANCH[0][1]-STEAM_MAIN[-1][1]>=.10 and 1.03-1.00>=.025
    assert 1.0<=1.45<=1.5 and 1.0<=1.10<=1.5 and 1.745<=1.75
    for i in range(360):
        phi=i*math.tau/360; yp,zp,zx=crank(phi)
        for zc,window in [(-.62,BAR),(-.58,.16)]:
            if zx<zc<zp: assert window-(abs(H-yp)*(zc-zx)/(zp-zx)+.0325)>=.010,('rod clears guide end',zc,i)
        zv=eccentric(phi)[2]; assert -1.20<=zv-.05 and zv+.05<=-1.00,('valve block leaves slides',i)
        assert crank(phi)[2]-.085>=-1.19+.015,('crosshead reaches gland',i)
    # Swept clearances: moving vertices against static part boxes (intended contacts excluded).
    if b.lod!='near': return
    ignore={'DriveRotor':{'Main_bearing_housing','Outboard_bearing_housing','Main_bearing_cap','Outboard_bearing_cap'},
            'PistonSlider':{'Stuffing_box','Gland','Gland_stud','Cylinder_cover','Cylinder_lagging','Lagging_band','Cylinder_back_boss','Cover_bolt','Valve_chest'},
            'PistonRod':set(),'EccentricRod':set(),
            'ValveSlider':{'Valve_gland','Valve_chest','Valve_chest_cover','Chest_lagging','Chest_lagging_band','Valve_guide_slide','Cylinder_lagging','Lagging_band','Cylinder_cover'},
            'GovernorSpindle':{'Governor_boss','Governor_collar_ring'}}
    tests=0
    boxes=[]
    for ob in runtime:
        if group_of(ob)!='Static' or ob.name.split('.')[0] in PIPES: continue
        pts=[godot(ob.matrix_world@Vector(c)) for c in ob.bound_box]
        boxes.append((ob.name.split('.')[0],[min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]))
    margin={'DriveRotor':.008,'PistonSlider':.001,'PistonRod':.008,'EccentricRod':.008,'ValveSlider':.004,'GovernorSpindle':.008}
    for group in ignore:
        verts=[godot(ob.matrix_world@v.co) for ob in runtime if group_of(ob)==group for v in ob.data.vertices]
        lo=[min(p[i] for p in verts)-1.0 for i in range(3)]; hi=[max(p[i] for p in verts)+1.0 for i in range(3)]
        near_boxes=[bx for bx in boxes if bx[0] not in ignore[group] and all(bx[1][i]<=hi[i] and bx[2][i]>=lo[i] for i in range(3))]
        m=margin[group]
        segs=[(name,Vector(p),Vector(q),r) for name,runs in PIPES.items() if name not in ignore[group] for pts,r in runs for p,q in zip(pts,pts[1:])]
        for name,a_,c,r in segs:
            for i in range(36):
                phi=i*math.tau/36
                for p in verts:
                    q=Vector(pose(group,p,phi)); ab=c-a_; t=max(0,min(1,(q-a_).dot(ab)/ab.length_squared))
                    tests+=1
                    if (q-(a_+ab*t)).length<r+m:
                        raise AssertionError('%s touches pipe %s at crank angle %d deg: %s'%(group,name,i*10,tuple(round(v,3) for v in q)))
        for i in range(36):
            phi=i*math.tau/36
            tests+=len(verts)*len(near_boxes)
            for p in verts:
                q=pose(group,p,phi)
                for name,a_,c in near_boxes:
                    if a_[0]-m<q[0]<c[0]+m and a_[1]-m<q[1]<c[1]+m and a_[2]-m<q[2]<c[2]+m:
                        raise AssertionError('%s enters %s at crank angle %d deg: %s'%(group,name,i*10,tuple(round(v,3) for v in q)))
    print('STEAM_ENGINE_CHECKS closure 72 angles x 4 joints; swept vertex tests %d; static boxes %d; pipe runs %d'%(tests,len(boxes),sum(len(v) for v in PIPES.values())))

# ---------------------------------------------------------------- assemble
def steam_engine(b):
    foundations(b); bed(b); cylinder(b); steam(b); exhaust(b); governor_static(b); rails(b)
    drive_rotor(b); piston_slider(b); piston_rod(b); eccentric_rod(b); valve_slider(b); governor_spindle(b)
    check(b)

def finished_engine(b):
    steam_engine(b)
    from power_finishes import steam
    steam(b,project,paint,SPEC)

BUILD={'steam_engine':finished_engine}
export_candidate(BUILD[SPEC['id']],{**port_markers(),'Exhaust_mouth':(-1.40,4.20,-1.565),'Stop_valve_wheel':(.28,1.45,-2.06),
                  'Governor_head':(XG,1.97,0),'Drain_cock_handle':(-.20,1.11,-1.36)},pivots=PIV)
