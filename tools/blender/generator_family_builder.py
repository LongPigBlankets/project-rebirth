"""Generator family candidate builder: G2 belt-driven DC dynamo, G3 geared salient-pole alternator,
G4 hydrogen-cooled turbogenerator. Design: .asset-image/batches/modules-1/generator_gN/design.md.
One asset per run. Godot metres: X east, Y up, Z south. Hidden gear bodies stay in the .blend as Internal_*.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

import generator_finishes
import category_bands
from curved_shapes import smooth as smooth_curve
from generator_supports import casing_saddle
# G2 retains geometry, but its steel fittings share the new working finish.
if SPEC['id'] in ('generator_g2','generator_g3'):
    iron=generator_finishes.industrial_finishes.bind(generator_finishes.industrial_finishes.material(project,'WorkingSteel','power','generators',3),project,'WorkingSteel')
    pale_dielectric=paint('PaleDielectric')

ENGINEERING={'id':SPEC['id'],'rating_validated':False}
H=1.05
F=.15   # slab top

# ------------------------------------------------------------------ shared helpers
FACES6=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]

def obox(b,name,centre,axes,size,m):
    """Box with arbitrary orthogonal axes (u, v, w) and extents along them."""
    c=Vector(centre); u,v,w=[Vector(x).normalized() for x in axes]
    pts=[tuple(c+u*i+v*j+w*k) for i in (-size[0]/2,size[0]/2) for j in (-size[1]/2,size[1]/2) for k in (-size[2]/2,size[2]/2)]
    return b.volume(name,pts,FACES6,m)

def radial_box(b,name,axis_point,angle,r0,r1,tangential,axial,m):
    """Box on a radius of an x-axis machine: from r0 to r1 at angle (0 = straight up, +90 deg = south)."""
    d=Vector((0,math.cos(angle),math.sin(angle))); t=Vector((0,-math.sin(angle),math.cos(angle)))
    c=Vector(axis_point)+d*(r0+r1)/2
    return obox(b,name,c,(d,t,(1,0,0)),(r1-r0,tangential,axial),m)

def radial_point(axis_point,angle,r,dx=0):
    return tuple(Vector(axis_point)+Vector((dx,math.cos(angle)*r,math.sin(angle)*r)))

def segs(b,near,medium,far): return lod_pick(b,near,medium,far)

def near(b): return b.lod=='near'

def not_far(b): return b.lod!='far'

def extent(b,prefix):
    lo=Vector((9e9,9e9,9e9)); hi=Vector((-9e9,-9e9,-9e9))
    for ob in b.col.objects:
        if ob.type!='MESH' or not ob.name.startswith(prefix): continue
        for v in ob.data.vertices:
            p=ob.matrix_world@v.co; g=Vector((p.x,p.z,-p.y))
            lo=Vector(map(min,lo,g)); hi=Vector(map(max,hi,g))
    assert lo.x<9e8,'No objects named '+prefix
    return lo,hi

def cleat(b,name,centre,along,span=.26,m=None):
    """Porcelain cable cleat: split block across the cables with an iron foot post down to the slab."""
    x,y,z=centre
    size=(.08,.09,span) if along=='x' else (span,.09,.08)
    b.box(name,(x,y,z),size,m or cabinet_grey,bevel=0)
    if y-.05>F+.01: b.box(name+'_post',(x,(F+y-.05)/2,z),(.04,y-.05-F,.04),iron,bevel=0)

# ================================================================== G2: belt-driven DC dynamo
ZD=1.95      # dynamo shaft z
XP=.85       # belt plane x
R_DRIVER=.85
R_DYNAMO=.18
R_ARM=.40
R_SHOE_IN=.415

XP_S,XP_N=.62,1.12   # belt planes: south and north dynamo

def dynamo_set(b,sz,xp,group):
    """One belt-driven 4-pole dynamo on its own bedplate; sz=+1 south, -1 north (mirror about the E-W axis)."""
    zc=sz*ZD; centre=(-.55,H,zc)
    # cast-iron bedplate, slide rails (along z, the belt-tension direction) and tension screws on the outer side
    plate(b,'Dynamo_bedplate',(-.45,.225,zc),(3.1,.15,1.2),iron)
    for x in (-1.85,.80):
        b.box('Slide_rail',(x,.33,zc),(.14,.06,1.16),iron,bevel=0)
        if near(b):
            b.cyl('Tension_screw',(x,.36,sz*2.66),.022,.26,iron,axis='z',n=8)
            b.box('Tension_screw_head',(x,.36,sz*2.80),(.06,.06,.04),iron,bevel=0)
            b.box('Tension_lug',(x,.36,sz*2.55),(.12,.10,.05),iron,bevel=0)
    # field: black iron yoke, mustard end lips and feet, 4 poles, shoes, copper-taped coils
    shell=annulus(b,'Field_yoke',centre,'x',.60,.74,.82,iron,n=segs(b,28,16,8))
    category_bands.centred_half(shell,blue,.74,-zc,H)
    if not_far(b):
        for x in (-.95,-.15):annulus(b,'Yoke_end_lip',(x,H,zc),'x',.70,.765,.05,iron,n=segs(b,20,12,8))
    for k in range(4):
        ang=math.radians(45+90*k)
        radial_box(b,'Pole_core',centre,ang,R_SHOE_IN+.04,.62,.22,.56,iron)
        if not_far(b): radial_box(b,'Pole_shoe',centre,ang,R_SHOE_IN,R_SHOE_IN+.05,.36,.66,iron)
        radial_box(b,'Field_coil',centre,ang,.47,.59,.36,.64,copper)
    for x in (-.85,-.25):
        for dz in (-.56,.56): b.box('Yoke_foot',(x,.47,zc+dz),(.20,.34,.20),blue,bevel=0)
    if near(b): b.cyl('Yoke_lifting_eye',(-.55,H+.78,zc),.05,.08,iron,axis='x',n=10)
    for x in (-1.65,.30): pillow_block(b,'Dynamo_bearing',(x,H,zc),'x',.065,foot_to=.30)
    outboard=xp>.9
    if outboard: pillow_block(b,'Dynamo_outboard_bearing',(xp+.28,H,zc),'x',.065,foot_to=.30)
    shaft_end=xp+.40 if outboard else xp+.16
    def armature():
        shaft(b,'Armature_shaft',(-1.80,H,zc),(shaft_end,H,zc),.065,iron)
        b.cyl('Armature_core',centre,R_ARM,.70,iron,axis='x',n=segs(b,24,16,8))
        for x in (-.95,-.15):
            if near(b):
                annulus(b,'Armature_end_winding',(x,H,zc),'x',.20,.37,.10,copper,n=16)
                b.cyl('Armature_spider_hub',(x,H,zc),.20,.10,iron,axis='x',n=10)
            elif b.lod=='medium': b.cyl('Armature_end_winding',(x,H,zc),.37,.10,copper,axis='x',n=12)
        bars=segs(b,12,0,0)
        for i in range(bars):
            radial_box(b,'Armature_slot_bar',centre,i*math.tau/bars,R_ARM-.01,R_ARM+.006,.035,.70,copper)
        if not_far(b): b.cyl('Commutator_risers',(-1.03,H,zc),.30,.04,copper,axis='x',n=segs(b,24,16,10))
        b.cyl('Commutator',(-1.20,H,zc),.23,.30,copper,axis='x',n=segs(b,24,16,10))
        b.cyl('Commutator_clamp_ring',(-1.375,H,zc),.19,.05,iron,axis='x',n=segs(b,16,12,8))
        b.cyl('Dynamo_pulley',(xp,H,zc),R_DYNAMO,.20,iron,axis='x',n=segs(b,20,14,10))
        if not_far(b): b.cyl('Dynamo_pulley_hub',(xp,H,zc),.09,.28,iron,axis='x',n=segs(b,12,8,6))
    moving(b,group,(0,H,zc),armature)
    # brush gear on a rocker
    rocker_x=-1.47
    if not_far(b): annulus(b,'Brush_rocker',(rocker_x,H,zc),'x',.30,.36,.05,iron,n=segs(b,16,12,6))
    b.beam('Rocker_bracket',(-1.60,H+.12,zc),(rocker_x,H+.33,zc),.05,iron)
    hang=math.radians(-60*sz)   # handle leans toward the outside edge on both machines
    b.beam('Rocker_handle',radial_point((rocker_x,H,zc),hang,.36),radial_point((rocker_x,H,zc),hang,.60),.035,iron)
    for k in range(4):
        ang=math.radians(90*k)
        if near(b): b.cyl('Brush_spindle',radial_point((-1.28,H,zc),ang,.33),.015,.40,iron,axis='x',n=6)
        if not_far(b):
            for dx in ((-.08,.06) if near(b) else (0,)):
                radial_box(b,'Brush_holder',(-1.20+dx,H,zc),ang,.232,.33,.05,.05,iron)
    if near(b):
        annulus(b,'Brush_collector_ring',(-1.55,H,zc),'x',.375,.39,.03,copper,n=14)
    # belt from its driving pulley on the shared line shaft
    belt(b,'Flat_leather_belt',(xp,H,0),R_DRIVER+.004,(xp,H,zc),R_DYNAMO+.004,'x',width=.16,thickness=.012,m=cable_black,segments=segs(b,16,10,5))
    # terminal box on the inner bedplate edge; brush lead to it; mains down into a covered floor trench to the panel
    zt=sz*1.12
    b.box('Dynamo_terminal_box',(-.20,.55,zt),(.36,.34,.26),blue,bevel=.02)
    b.cyl('Terminal_box_conduit',(-.20,(F+.015+.38)/2,zt),.05,.38-F-.015,iron,n=segs(b,10,8,6))
    pipe(b,'Brush_lead',[(-1.55,H,zc-sz*.39),(-1.55,.60,sz*1.30),(-1.55,.60,zt),(-.38,.60,zt)],.022,cable_black,bend=.08,sides=segs(b,6,6,4))
    b.box('Cable_trench_cover',(.95,F+.012,zt),(2.60,.024,.30),iron,bevel=0)
    if near(b):
        for x in (-.10,.55,1.20,1.85): b.box('Trench_cover_joint',(x,F+.025,zt),(.012,.004,.30),cable_black,bevel=0)
    for dz in (0,.08):
        z=sz*(1.00+dz)
        pipe(b,'Panel_riser_cable',[(2.14,F+.02,z),(2.14,1.10,z),(2.025,1.10,z)],.024,cable_black,bend=.10,sides=segs(b,6,6,4))
    cleat(b,'Riser_cleat',(2.14,.80,sz*1.04),'z',.20,pale_dielectric)
    # this machine's half of the shared panel: DP knife switch, ammeter, voltmeter, field rheostat
    zp=sz*.575
    for z in (zp-.20,zp-.02):
        b.box('Knife_switch_hinge',(1.955,1.02,z),(.04,.07,.07),copper,bevel=0)
        b.box('Knife_switch_jaw',(1.955,1.46,z),(.04,.07,.07),copper,bevel=0)
        b.box('Knife_switch_blade',(1.93,1.24,z),(.015,.46,.035),copper,bevel=0)
    b.box('Knife_switch_handle_bar',(1.91,1.40,zp-.11),(.03,.03,.32),cable_black,bevel=0)
    if not_far(b): b.cyl('Knife_switch_grip',(1.85,1.40,zp-.11),.022,.10,cable_black,axis='x',n=8)
    for z,nm in ((zp-.25,'Ammeter'),(zp+.25,'Voltmeter')):
        b.cyl(nm+'_case',(1.95,1.68,z),.09,.05,iron,axis='x',n=segs(b,16,12,6))
        b.cyl(nm+'_face',(1.922,1.68,z),.076,.008,pale_dielectric,axis='x',n=segs(b,16,12,6))
        if near(b): b.beam(nm+'_needle',(1.916,1.68,z),(1.916,1.72,z+.035),.008,cable_black)
    zr=zp+.30
    b.cyl('Field_rheostat_plate',(1.955,.86,zr),.15,.04,cable_black,axis='x',n=segs(b,16,12,8))
    if near(b):
        for i in range(5):
            t=math.radians(-40+20*i)
            b.cyl('Rheostat_stud',(1.93,.86+.11*math.cos(t),zr+.11*math.sin(t)),.014,.02,copper,axis='x',n=6)
    b.beam('Rheostat_arm',(1.92,.86,zr),(1.92,.97,zr+.05),.02,iron)
    if near(b): handwheel(b,'Rheostat_handwheel',(1.88,.86,zr),'x',.08,iron)

def generator_g2(b):
    # Shared foundation; instrument faces and cleats have separate dielectric surfaces.
    b.box('Foundation_slab',(0,F/2,0),(5.9,F,5.9),concrete,bevel=0)

    # ---- 120 rpm input: coupling, shared line shaft with two driving pulleys (one per dynamo belt)
    def input_shaft():
        coupling(b,-2.9)
        shaft(b,'Line_shaft',(-2.8,H,0),(1.55,H,0),.075,iron)
        for xp in (XP_S,XP_N):
            spoked_wheel(b,'Driving_pulley',(xp,H,0),'x',R_DRIVER,.07,.20,6,hub_r=.13,spoke_w=.07)
        if near(b):
            for x in (-2.18,.14,1.24): b.cyl('Shaft_collar',(x,H,0),.10,.06,iron,axis='x',n=12)
    moving(b,'InputShaft',(0,H,0),input_shaft)
    for x in (-2.35,.30,1.40):
        pillow_block(b,'Line_bearing',(x,H,0),'x',.075,foot_to=F)
        b.box('Line_bearing_sole',(x,F+.02,0),(.30,.04,.52),iron,bevel=0)
        if near(b):
            for dz in (-.20,.20): b.cyl('Sole_bolt',(x,F+.05,dz),.022,.04,iron,n=6)
    if not_far(b):
        # posts stand clear of the line shaft; the top rail passes 0.26 m above it
        handrail(b,'Belt_guard_rail',[(.05,-.85),(.05,.85)],F,1.25,iron,post_spacing=2.5)
        handrail(b,'Belt_guard_rail',[(1.63,-.85),(1.63,.85)],F,1.25,iron,post_spacing=2.5)

    dynamo_set(b,1,XP_S,'DriveRotor')
    dynamo_set(b,-1,XP_N,'DriveRotorNorth')

    # ---- shared slate switch panel facing west, 0.65 m inside the east edge
    b.box('Slate_panel',(2,1.20,0),(.05,1.30,2.30),cable_black,bevel=0)
    b.box('Panel_centre_rib',(1.97,1.20,0),(.02,1.30,.04),iron,bevel=0)
    for z in (-1.17,0,1.17):
        b.box('Panel_leg',(2.06,(F+1.86)/2,z),(.06,1.86-F,.06),iron,bevel=0)
        if z: b.beam('Panel_stay',(2.06,.90,z),(2.35,F,z),.04,iron)
    if near(b):
        for y in (.62,1.78):
            for z in (-1.10,-.05,.05,1.10): b.cyl('Panel_bolt',(1.97,y,z),.014,.02,iron,axis='x',n=6)

def check_g2(b):
    ratio=R_DRIVER/R_DYNAMO
    wrap=180-2*math.degrees(math.asin((R_DRIVER-R_DYNAMO)/ZD))
    assert 4.5<ratio<5.2 and wrap>120,(ratio,wrap)
    assert R_SHOE_IN-R_ARM>=.010,'air gap'
    # each driving pulley is coplanar with its own dynamo pulley (belt planes x .62 south, 1.12 north)
    for xp in (XP_S,XP_N):
        rims=[ob for ob in b.col.objects if ob.name.startswith('Driving_pulley_rim')]
        assert any(abs(sum((ob.matrix_world@v.co).x for v in ob.data.vertices)/len(ob.data.vertices)-xp)<.01 for ob in rims),'driver at '+str(xp)
        pulleys=[ob for ob in b.col.objects if ob.name.startswith('Dynamo_pulley') and not 'hub' in ob.name]
        assert any(abs(sum((ob.matrix_world@v.co).x for v in ob.data.vertices)/len(ob.data.vertices)-xp)<.01 for ob in pulleys),'dynamo pulley at '+str(xp)
    assert XP_N-XP_S>=.25,'belt planes separate'
    lo,hi=extent(b,'Brush_holder'); assert lo.x<-1.15,'brushes on commutator'
    ENGINEERING.update({'type':'twin 4-pole shunt-wound belt-driven DC dynamos, mirrored, c.1895-1915','tech_level':3,
        'rating_kw':150,'rating_kw_each':75,'voltage':'230 V DC','armature_rpm':600,'input_rpm':120,'belt_ratio':round(ratio,2),'belt_wrap_deg':round(wrap,1),
        'belt_speed_m_s':round(math.tau*R_DRIVER*120/60,1),'air_gap_m':round(R_SHOE_IN-R_ARM,3),
        'efficiency':{'dynamo':.91,'belt':.97,'overall':.88}})

# ================================================================== G3: geared salient-pole alternator
R_WHEEL=.60
RATIO3=6.25
R_PINION=R_WHEEL/RATIO3
ZA=R_WHEEL+R_PINION   # alternator axis z (horizontal centre distance)
GX=-1.70              # gearbox centre x
R_ROTOR_SHOE=.45
R_CORE_IN=.46

def generator_g3(b):
    b.box('Foundation_slab',(0,F/2,0),(5.9,F,5.9),concrete,bevel=0)
    plate(b,'Base_frame',(-.05,.225,.35),(4.1,.15,1.9),iron)
    A=(0,H,ZA)

    # ---- 120 rpm low-speed input
    def input_shaft():
        coupling(b,-2.9)
        shaft(b,'Low_speed_shaft',(-2.80,H,0),(-1.60,H,0),.09,iron)
        if near(b): b.cyl('LS_shaft_collar',(-2.55,H,0),.12,.05,iron,axis='x',n=12)
    moving(b,'InputShaft',(0,H,0),input_shaft)
    pillow_block(b,'LS_bearing',(-2.35,H,0),'x',.09,foot_to=F)
    # yellow inverted-U guard over the low-speed shaft and bearing
    b.box('LS_guard_top',(-2.36,1.42,0),(.78,.03,.58),iron,bevel=0)
    for dz in (-.29,.29):
        b.box('LS_guard_side',(-2.36,1.25,dz),(.78,.34,.03),iron,bevel=0)
        for x in (-2.72,-2.00): b.box('LS_guard_leg',(x,(F+1.08)/2,dz),(.04,1.08-F,.04),iron,bevel=0)

    # ---- single-stage helical step-up gearbox, split at the shaft line
    b.cyl('Gearcase_wheel_boss',(GX,H,0),.70,.50,iron,axis='x',n=segs(b,32,20,12))
    b.cyl('Gearcase_pinion_boss',(GX,H,ZA),.22,.50,iron,axis='x',n=segs(b,20,14,10))
    b.cyl('Gearcase_pinion_bearing_cover',(GX+.22,H,ZA),.17,.08,iron,axis='x',n=segs(b,16,12,8))
    if not_far(b):
        for k in range(6):
            ang=math.radians(30+60*k)
            if math.sin(ang)>.3: continue   # ribs clear of the pinion boss side
            radial_box(b,'Gearcase_wheel_rib',(GX,H,0),ang,.66,.74,.05,.50,iron)
    b.box('Gearcase_web',(GX,H,.42),(.46,.44,.56),iron,bevel=0)
    b.box('Gearcase_split_flange',(GX,H,.10),(.60,.05,1.68),iron,bevel=0)
    b.box('Gearcase_foot',(GX,.38,0),(.64,.16,1.10),iron,bevel=0)
    b.box('Gearcase_pinion_foot',(GX,.57,ZA),(.30,.54,.22),iron,bevel=0)
    b.box('Gearcase_inspection_cover',(GX,1.765,0),(.34,.04,.40),iron,bevel=0)
    b.cyl('Gearcase_breather',(GX+.10,1.84,.08),.035,.12,iron,n=8)
    b.cyl('LS_shaft_seal_cap',(GX-.28,H,0),.15,.06,iron,axis='x',n=segs(b,16,12,8))
    b.cyl('HS_shaft_seal_cap',(GX+.28,H,ZA),.12,.06,iron,axis='x',n=segs(b,16,12,8))
    if not_far(b):
        b.cyl('Gearcase_dipstick',(GX-.15,1.05+.60,.45),.015,.20,iron,n=6)
        b.cyl('Oil_sight_glass',(GX-.255,.62,-.30),.05,.02,cable_black,axis='x',n=10)
        b.cyl('Oil_drain_plug',(GX-.20,.46,-.45),.03,.06,iron,axis='z',n=8)
    if near(b):
        for dz in (-.62,-.30,.40,.62,.84):
            for dx in (-.24,.24): b.cyl('Split_flange_bolt',(GX+dx,H+.04,dz),.018,.07,iron,n=6)
        b.cyl('Internal_gear_wheel',(GX,H,0),R_WHEEL,.22,iron,axis='x',n=48)
        b.cyl('Internal_gear_pinion',(GX,H,ZA),R_PINION,.22,iron,axis='x',n=16)

    # ---- alternator rotor train (750 rpm)
    def rotor():
        shaft(b,'HS_shaft',(GX+.10,H,ZA),(2.08,H,ZA),.075,iron)
        for x in (-1.26,-1.14): b.cyl('Flexible_coupling_hub',(x,H,ZA),.15,.08,iron,axis='x',n=segs(b,20,14,10))
        if near(b):
            for p in circle_points((-1.20,H,ZA),'x',.11,6): b.cyl('Coupling_pin',p,.014,.20,iron,axis='x',n=6)
        b.cyl('Rotor_spider',(-.12,H,ZA),.22,1.20,iron,axis='x',n=segs(b,16,12,8))
        for k in range(8):
            ang=math.radians(22.5+45*k)
            radial_box(b,'Salient_pole_body',(-.12,H,ZA),ang,.20,.42,.10,1.10,iron)
            radial_box(b,'Pole_shoe',(-.12,H,ZA),ang,.42,R_ROTOR_SHOE,.26,1.15,iron)
            radial_box(b,'Field_coil',(-.12,H,ZA),ang,.26,.40,.18,1.16,copper)
        for x in (.88,.96): b.cyl('Slip_ring',(x,H,ZA),.15,.05,copper,axis='x',n=segs(b,20,14,10))
        b.cyl('Slip_ring_hub',(.92,H,ZA),.11,.20,iron,axis='x',n=segs(b,12,10,8))
        b.cyl('Exciter_commutator',(1.66,H,ZA),.14,.14,copper,axis='x',n=segs(b,20,14,10))
    moving(b,'DriveRotor',A,rotor)

    # ---- stator: painted frame, laminated core, windowed end brackets, sleeve bearings
    shell=annulus(b,'Stator_frame',(-.12,H,ZA),'x',.66,.74,1.40,iron,n=segs(b,36,24,14))
    category_bands.centred_half(shell,blue,.74,-ZA,H)
    annulus(b,'Stator_core',(-.12,H,ZA),'x',R_CORE_IN,.66,1.20,iron,n=segs(b,36,24,14))
    for x in (-.86,.62):
        spoked_wheel(b,'End_bracket',(x,H,ZA),'x',.74,.08,.08,4,hub_r=.18,spoke_w=.10,m=blue)   # the only mustard on G3
    for x in (-1.00,.76):
        b.cyl('Sleeve_bearing',(x,H,ZA),.16,.20,iron,axis='x',n=segs(b,16,12,8))
        if not_far(b): b.cyl('Bearing_oil_sight',(x,H-.06,ZA+.165),.045,.02,cable_black,axis='z',n=10)
    for x in (-.55,.30):
        for dz in (-.60,.60): b.box('Stator_foot',(x,.46,ZA+dz),(.30,.32,.22),iron,bevel=0)
    for side in (-1,1):
        z=ZA+side*.745
        b.box('Vent_louvre_frame',(-.12,H,z),(.80,.46,.03),iron,bevel=0)
        if not_far(b):
            for i in range(segs(b,5,3,0)):
                b.box('Vent_louvre_slat',(-.12,H-.16+i*.32/max(1,segs(b,5,3,0)-1),z+side*.02),(.74,.03,.03),iron,bevel=0)
    if near(b):
        for x in (-.72,.48): b.cyl('Frame_lifting_lug',(x,H+.76,ZA),.05,.06,iron,axis='z',n=10)

    # ---- slip-ring brush gear and overhung DC exciter
    b.beam('Slip_ring_brush_bar',(.66,H+.25,ZA),(1.02,H+.25,ZA),.035,iron)
    for x in (.88,.96): b.box('Slip_ring_brush_holder',(x,H+.19,ZA),(.04,.10,.06),iron,bevel=0)
    b.cyl('Exciter_frame',(1.325,H,ZA),.36,.45,iron,axis='x',n=segs(b,24,16,10))
    b.cyl('Exciter_end_ring',(1.555,H,ZA),.33,.02,iron,axis='x',n=segs(b,24,16,10))
    b.box('Exciter_foot',(1.325,.51,ZA),(.35,.42,.50),iron,bevel=0)
    annulus(b,'Exciter_brush_rocker',(1.76,H,ZA),'x',.17,.21,.04,iron,n=segs(b,20,14,8))
    for k in range(4):
        ang=math.radians(45+90*k)
        if not_far(b): radial_box(b,'Exciter_brush_holder',(1.66,H,ZA),ang,.142,.20,.05,.06,iron)
        b.cyl('Exciter_brush_arm',radial_point((1.71,H,ZA),ang,.19),.012,.10,iron,axis='x',n=6)
    pillow_block(b,'NDE_bearing',(1.97,H,ZA),'x',.075,foot_to=.30)
    if near(b):
        for ang in (0,90,180,270): b.box('Exciter_rib',radial_point((1.325,H,ZA),math.radians(ang),.37),(.40,.03,.03) if ang in (0,180) else (.40,.03,.03),iron,bevel=0)

    # ---- electrical switchroom on the slab: two rows of mid-grey cubicles, one each side of the machine's long axis,
    # with clear gaps; fed through flush cable-trench covers (owner rule: electricity never drawn as a connection;
    # nothing electrical within 0.6 m of the edge)
    mid_grey=paint('CubicleGrey',(.11,.12,.12),.5,.25)
    b.box('Stator_terminal_box',(-.10,1.93,ZA),(.45,.30,.45),iron,bevel=.02)
    XS=(-1.98,-.99,0.0,.99,1.98)
    NORTH=(('Station_auxiliary_supply_cubicle',.70,1.30,'louvre'),('Metering_cubicle',.70,1.30,'window'),
           ('Main_breaker_cubicle',.80,1.45,'breaker'),('Surge_capacitor_cubicle',.70,1.30,'plate'),
           ('Neutral_earthing_resistor_cubicle',.70,1.10,'mesh'))
    SOUTH=(('Lighting_distribution_cubicle',.70,1.20,'plate'),('Protection_relay_cubicle',.70,1.30,'window'),
           ('Field_breaker_cubicle',.70,1.30,'breaker_small'),('AVR_excitation_cubicle',.70,1.30,'louvre'),
           ('Governor_interface_cubicle',.70,1.20,'plate'))
    ROW={-1:(-2.38,-1.93),1:(1.93,2.38)}   # z extents; fronts face the machine
    for side,row in ((-1,NORTH),(1,SOUTH)):
        z0,z1=ROW[side]; zc=(z0+z1)/2; front=z1 if side<0 else z0; out=1 if side<0 else -1
        for x,(name,w,h,kind) in zip(XS,row):
            b.box(name,(x,(F+.06+h)/2+.0,zc),(w,h-F-.06,z1-z0),mid_grey,bevel=.015)
            b.box(name+'_plinth',(x,F+.03,zc),(w+.04,.06,z1-z0+.04),iron,bevel=0)
            if not_far(b):
                b.box(name+'_door_seam',(x,(F+h)/2+.03,front+out*.004),(.01,h-F-.20,.006),cable_black,bevel=0)
                b.box(name+'_handle',(x+.09,.95,front+out*.018),(.03,.14,.03),cable_black,bevel=0)
            back=z0 if side<0 else z1
            if not_far(b):
                b.box(name+'_rear_panel_seam',(x,(F+h)/2+.03,back-out*.004),(w-.16,.01,.006),cable_black,bevel=0)
                b.box(name+'_rear_nameplate',(x+.15,h-.22,back-out*.005),(.14,.06,.008),cable_black if kind!='breaker' else safety_yellow,bevel=0)
            # small yellow warning plate on some cubicles (live parts / high voltage)
            if kind in ('breaker','plate') and not_far(b):
                b.box(name+'_warning_plate',(x-.18,h-.18,front+out*.006),(.12,.09,.008),safety_yellow,bevel=0)
            if kind=='louvre' and not_far(b):
                for k in range(segs(b,5,3,0)): b.box(name+'_louvre',(x-.12,.45+k*.08,front+out*.006),(.24,.03,.01),cable_black,bevel=0)
            if kind=='mesh' and not_far(b):
                b.box(name+'_vent_hood',(x,h+.04,zc),(w-.10,.08,z1-z0-.10),iron,bevel=0)
                for k in range(segs(b,4,2,0)): b.box(name+'_mesh_bar',(x,.40+k*.14,front+out*.006),(w-.16,.02,.01),cable_black,bevel=0)
            if kind=='window':
                b.box(name+'_instrument_panel',(x-.08,h-.40,front+out*.008),(.34,.26,.01),cable_black,bevel=0)
                if near(b):
                    for k in range(3): b.cyl(name+'_indicator',(x-.20+k*.12,h-.40,front+out*.018),.025,.02,iron,axis='z',n=8)
            if kind in ('breaker','breaker_small'):
                b.cyl(name+'_closed_lamp',(x-.18,h-.30,front+out*.015),.03,.03,beacon_green,axis='z',n=10)
                b.cyl(name+'_control_switch',(x-.18,h-.48,front+out*.02),.045,.04,cable_black,axis='z',n=10)
        # flush trench cover along the row front, carrying the cubicle cables underground
        cover_z=front+(.16 if side<0 else -.16)
        b.box('Row_trench_cover',(0,F+.012,cover_z),(4.80,.024,.24),iron,bevel=0)
        if near(b):
            for x in (-1.5,-.5,.5,1.5): b.box('Row_trench_cover_joint',(x,F+.025,cover_z),(.012,.004,.24),cable_black,bevel=0)
    # stack light on the main breaker cubicle, off the port axis
    sx,sz=-.28,-2.28
    b.cyl('Stack_light_pole',(sx,1.45+.20,sz),.025,.40,iron,n=8)
    b.cyl('Stack_light_green',(sx,1.45+.47,sz),.075,.14,beacon_green,n=segs(b,16,10,6))
    b.cyl('Stack_light_amber_lens',(sx,1.45+.61,sz),.075,.14,safety_yellow,n=segs(b,16,10,6))
    b.cyl('Stack_light_cap',(sx,1.45+.70,sz),.06,.04,cable_black,n=10)

    # phase cables: stator terminal box -> short galvanised tray north -> drop into the main breaker cubicle top
    tray_y=1.965; tz0,tz1=ZA-.225,-2.00
    b.box('Cable_tray_floor',(0,tray_y,(tz0+tz1)/2),(.32,.02,tz0-tz1),iron,bevel=0)
    for dx in (-.16,.16): b.box('Cable_tray_lip',(dx,tray_y+.05,(tz0+tz1)/2),(.02,.10,tz0-tz1),iron,bevel=0)
    for i,dx in enumerate((-.09,0,.09)):
        striped_cable(b,'Phase_cable_%d'%i,[(dx,2.01,ZA-.22),(dx,2.01,-2.05),(dx,1.45,-2.05)],.032)
        if near(b): b.cyl('Cable_gland',(dx,1.47,-2.05),.05,.04,iron,n=8)
    b.box('Tray_post',(0,(F+1.93)/2,-.45),(.08,1.93-F,.08),iron,bevel=0)
    b.box('Tray_stanchion',(.25,(1.45+1.955)/2,-1.98),(.06,1.955-1.45,.06),iron,bevel=0)
    b.box('Tray_stanchion_arm',(.10,1.935,-1.98),(.36,.04,.06),iron,bevel=0)

    # excitation cables: exciter terminal and slip-ring brush bar drop to a short trench branch to the AVR cubicle row
    pipe(b,'Exciter_field_riser',[(1.325,1.05,ZA+.35),(1.325,1.05,1.40),(1.325,F+.02,1.40)],.022,cable_black,bend=.08,sides=6)
    pipe(b,'Rotor_field_riser',[(.92,H+.29,ZA),(.92,1.34,ZA+.10),(.92,1.34,1.40),(.92,F+.02,1.40)],.022,cable_black,bend=.08,sides=6)
    b.box('Excitation_trench_cover',(1.12,F+.012,1.62),(.50,.024,.52),iron,bevel=0)

    # ---- black iron guard rails and kick plates along the machine, clear of the cubicle aisles
    handrail(b,'Guard_rail_south',[(-2.80,1.55),(.75,1.55)],F,1.0,iron,post_spacing=1.2)
    handrail(b,'Guard_rail_north',[(-2.80,-.95),(1.90,-.95)],F,1.0,iron,post_spacing=1.2)
    if not_far(b):
        b.box('Kick_plate',(-1.025,F+.075,1.55),(3.55,.15,.02),iron,bevel=0)
        b.box('Kick_plate',(-.45,F+.075,-.95),(4.7,.15,.02),iron,bevel=0)
    # one hazard band: striped sleeve guard over the high-speed flexible coupling
    hazard_band(b,'HS_coupling_guard_hazard_band',(-1.20,H,ZA),'x',.21,.24,count=6)


def check_g3(b):
    assert abs(ZA-(R_WHEEL+R_PINION))<1e-9 and abs(R_WHEEL/R_PINION-RATIO3)<1e-9
    assert R_CORE_IN-R_ROTOR_SHOE>=.008,'rotor air gap'
    # adjacent field coils (8 poles) clear at their inner corners
    half=.09; assert math.degrees(math.atan2(half,.26))<22.5,'field coils overlap'
    lo,hi=extent(b,'Slip_ring_brush_holder'); assert lo.y<=H+.151,'slip-ring brushes reach rings'
    ENGINEERING.update({'type':'8-pole salient-pole 3-phase alternator with overhung DC exciter and slip rings, geared, c.1950-65','tech_level':4,
        'rating_kw':320,'rating_kva':400,'power_factor':.8,'voltage':'415 V 3-phase 50 Hz','alternator_rpm':750,'input_rpm':120,
        'gear':{'type':'single-stage helical step-up','wheel_pitch_r_m':R_WHEEL,'pinion_pitch_r_m':round(R_PINION,4),'centre_distance_m':round(ZA,4),'ratio':RATIO3},
        'air_gap_m':round(R_CORE_IN-R_ROTOR_SHOE,3),'efficiency':{'alternator':.945,'gearbox':.98,'overall':.926}})

# ================================================================== G4: hydrogen-cooled turbogenerator
RC=2.40
CAS_X0,CAS_X1,CAS_R=-2.75,1.55,1.05

def small_isolation_valve(b,name,centre,pipe_axis,stem):
    """Kit valve at near LOD; a plain body and stem stub further out."""
    if near(b): return valve(b,name,centre,pipe_axis,.035,stem=stem,stem_length=.18,wheel_r=.10,m=iron)
    b.cyl(name+'_body',centre,.05,.12,iron,axis=pipe_axis,n=segs(b,12,8,6))
    if b.lod=='medium': b.cyl(name+'_bonnet',tuple(Vector(centre)+AXES[stem]*.10),.03,.12,iron,axis=stem,n=6)

def generator_g4(b):
    casing_grey=paint('CasingGrey',(.26,.28,.29),.42,.45)   # TL5 machine grey, darker than RAL 7035 cabinets
    b.box('Foundation_slab',(0,F/2,0),(7.9,F,5.9),concrete,bevel=0)

    # ---- rotor train, 1:1 with the steam turbine (3000 rpm)
    def rotor():
        b.cyl('HS_half_coupling',(-3.90,RC,0),.32,.20,stainless,axis='x',n=segs(b,28,18,12))
        if near(b):
            for p in circle_points((-3.90,RC,0),'x',.26,10): b.cyl('Coupling_fitted_bolt',(p[0]+.02,p[1],p[2]),.028,.20,stainless,axis='x',n=6)
        b.cyl('Coupling_hub',(-3.72,RC,0),.20,.16,stainless,axis='x',n=segs(b,20,14,10))
        shaft(b,'Rotor_shaft',(-3.64,RC,0),(3.45,RC,0),.16,stainless)
        b.cyl('Speed_probe_wheel',(3.40,RC,0),.20,.06,stainless,axis='x',n=segs(b,20,14,10))
        if not_far(b):
            b.cyl('Journal_collar',(-3.22,RC,0),.19,.06,stainless,axis='x',n=segs(b,16,12,8))
            b.cyl('Journal_collar',(2.23,RC,0),.19,.05,stainless,axis='x',n=segs(b,16,12,8))
    moving(b,'DriveRotor',(0,RC,0),rotor)

    # ---- glass coupling guard in a stainless frame
    gx0,gx1,gy0,gy1,gz=-3.965,-3.815,2.0,2.8,.42   # stays inside the west edge; the turbine half is beyond it
    b.box('Coupling_guard_glass_top',((gx0+gx1)/2,gy1,0),(gx1-gx0,.012,2*gz),glass,bevel=0)
    for s in (-1,1): b.box('Coupling_guard_glass_side',((gx0+gx1)/2,(gy0+gy1)/2,s*gz),(gx1-gx0,gy1-gy0,.012),glass,bevel=0)
    for x in (gx0,gx1):
        for s in (-1,1): b.beam('Coupling_guard_post',(x,gy0,s*gz),(x,gy1,s*gz),.03,stainless)
        b.beam('Coupling_guard_top_rail',(x,gy1,-gz),(x,gy1,gz),.03,stainless)
    for s in (-1,1):
        b.beam('Coupling_guard_foot',(gx0,gy0,s*gz),(gx1,gy0,s*gz),.03,stainless)
        b.beam('Coupling_guard_support',(gx1,gy0,s*gz),(-3.70,gy0,s*gz),.04,stainless)

    # ---- west bearing pedestal
    b.box('West_bearing_pier',(-3.55,(F+2.05)/2,0),(.50,2.05-F,1.10),concrete,bevel=0)
    b.box('West_bearing_housing',(-3.55,2.30,0),(.42,.50,.90),iron,bevel=0)
    b.box('West_bearing_cap',(-3.55,2.66,0),(.46,.22,.84),blue,bevel=.02)
    pipe(b,'West_bearing_oil_drain',[(-3.55,2.15,-.44),(-3.55,2.15,-.70),(-3.55,F,-.70)],.035,stainless,bend=.10)
    b.box('Oil_drain_gully',(-3.55,F+.01,-.70),(.24,.02,.24),iron,bevel=0)
    if not_far(b):
        for dz in (-.22,.22): b.cyl('Vibration_probe',(-3.55,2.82,dz),.025,.10,stainless,n=8)
    if near(b):
        for dz in (-.36,.36):
            for dx in (-.16,.16): b.cyl('Cap_bolt',(-3.55+dx,2.78,dz),.02,.04,iron,n=6)

    # ---- gas-tight stator casing on concrete piers
    L=CAS_X1-CAS_X0; cx=(CAS_X0+CAS_X1)/2
    casing_segments=segs(b,48,32,16)
    shell=annulus(b,'Stator_casing',(cx,RC,0),'x',.86,CAS_R,L,casing_grey,n=casing_segments)
    category_bands.centred_half(shell,blue,CAS_R,0,RC)
    smooth_curve(shell)
    for x,s in ((CAS_X0,-1),(CAS_X1,1)):
        smooth_curve(annulus(b,'End_shield',(x+s*.10,RC,0),'x',.18,.95,.20,casing_grey,n=segs(b,40,24,16)))
        smooth_curve(annulus(b,'End_shield_boss',(x+s*.215,RC,0),'x',.18,.52,.03,casing_grey,n=segs(b,28,16,12)))
        smooth_curve(annulus(b,'Shaft_seal_housing',(x+s*.275,RC,0),'x',.166,.30,.15,stainless,n=segs(b,24,16,12)))
        smooth_curve(annulus(b,'Casing_joint_ring',(x+s*.03,RC,0),'x',.96,CAS_R+.05,.10,blue,n=casing_segments))
        if near(b):
            for p in circle_points((x+s*.03,RC,0),'x',CAS_R+.035,8): b.cyl('Joint_bolt',p,.018,.14,iron,axis='x',n=6)
    for x in (-1.75,-.60,.55):
        if not_far(b): smooth_curve(annulus(b,'Casing_stiffener_band',(x,RC,0),'x',CAS_R-.008,CAS_R+.025,.08,casing_grey,n=casing_segments))
    for s in (-1,1):
        b.cyl('Casing_manhole_cover',(-1.15,RC,s*(CAS_R+.02)),.26,.06,stainless,axis='z',n=segs(b,20,14,8))
        if near(b):
            for p in circle_points((-1.15,RC,s*(CAS_R+.05)),'z',.22,6): b.cyl('Manhole_bolt',p,.016,.03,iron,axis='z',n=6)
    for x in (-2.20,.20):
        b.box('Casing_pier',(x,(F+1.18)/2,0),(.70,1.18-F,2.30),concrete,bevel=.025)
        casing_saddle(b,surface,'Casing_saddle',x,RC,0,CAS_R,1.18,.60,casing_segments,iron)
        for side in (-1,1):
            b.box('Saddle_anchor_pad',(x,1.20,side*.98),(.60,.04,.25),iron,bevel=0)
            if near(b):b.cyl('Saddle_anchor_bolt',(x,1.245,side*.98),.035,.05,stainless,n=6)
    for s in (-1,1):
        b.box('RTD_junction_box',(-1.60,RC-.10,s*(CAS_R+.05)),(.26,.30,.12),cabinet_grey,bevel=.01)
        if not_far(b): b.box('RTD_status_led',(-1.60,RC+.02,s*(CAS_R+.115)),(.18,.025,.01),led_teal,bevel=0)
    # casing hydrogen pressure gauge (south, facing the sw camera)
    pipe(b,'Casing_gauge_tap',[(-2.00,2.40,1.04),(-2.00,2.40,1.16)],.015,stainless)
    b.cyl('Casing_pressure_gauge',(-2.00,2.40,1.18),.10,.05,iron,axis='z',n=segs(b,16,12,8))
    b.cyl('Casing_pressure_gauge_face',(-2.00,2.40,1.206),.085,.006,paint('PaleDielectric'),axis='z',n=segs(b,16,12,8))
    if near(b): b.beam('Casing_pressure_gauge_needle',(-2.00,2.40,1.212),(-1.95,2.45,1.212),.01,iron)

    # ---- hydrogen coolers on the top shoulders with painted water boxes
    for s in (-1,1):
        z=s*.62
        b.cyl('Hydrogen_cooler_shell',(-.70,3.20,z),.30,3.40,cabinet_grey,axis='x',n=segs(b,24,16,10))
        for x in (-2.51,1.11):
            b.cyl('Cooler_water_box',(x,3.20,z),.34,.22,blue,axis='x',n=segs(b,24,16,10))
        if not_far(b):
            for x in ((-1.60,.20) if near(b) else ()): b.cyl('Cooler_band',(x,3.20,z),.315,.05,iron,axis='x',n=segs(b,16,12,10))

    # ---- cooling water: supply (west risers) and return (east), both at the south port tile
    r=.08
    pipe(b,'Cooling_water_supply',[(-1.18,.65,2.99),(-1.18,.65,1.60),(-2.51,.65,1.60),(-2.51,3.66,1.60),(-2.51,3.66,-.62),(-2.51,3.53,-.62)],r,stainless,bend=.25)
    pipe(b,'Supply_tee_south_box',[(-2.51,3.66,.62),(-2.51,3.53,.62)],.06,stainless)
    for x in (-2.51,1.11):
        for z in (-.62,.62):
            if near(b): flange(b,'Water_box_nozzle_flange',(x,3.555,z),'y',.10,.03,0,iron)
    pipe(b,'Cooling_water_return',[(1.11,3.53,-.62),(1.11,3.66,-.62),(1.11,3.66,1.35),(1.11,.65,1.35),(-.82,.65,1.35),(-.82,.65,2.99)],r,stainless,bend=.25)
    pipe(b,'Return_tee_south_box',[(1.11,3.66,.62),(1.11,3.53,.62)],.06,stainless)
    valve(b,'Supply_isolation_valve',(-1.18,.65,2.45),'z',.08,stem='y',wheel_r=.14,m=iron)
    valve(b,'Return_isolation_valve',(-.82,.65,2.10),'z',.08,stem='y',wheel_r=.14,m=iron)
    for x in (-1.18,-.82): flange(b,'Coolant_port_flange',(x,.65,2.965),'z',.15,.05,0,stainless)
    if not_far(b):
        for x,z in ((-1.18,1.95),(-1.85,1.60),(-.82,2.70),(.45,1.35)):
            b.box('Pipe_support',(x,(F+.57)/2,z),(.06,.57-F,.06),stainless,bevel=0)
            b.box('Pipe_support_shoe',(x,.57,z),(.16,.02,.16),stainless,bevel=0)
        for x,end in ((-2.51,1.60),(1.11,1.35)):
            for y in (1.6,2.6):
                skin=math.sqrt(CAS_R**2-(y-RC)**2)
                b.box('Riser_bracket',(x,y,(skin-.015+end)/2),(.05,.05,end-skin+.015),stainless,bevel=0)

    # ---- NDE bearing, brushless exciter on a stainless frame
    for x in (2.05,2.45,3.05):
        for s in (-1,1): b.box('Exciter_frame_column',(x,(F+1.80)/2,s*.30),(.10,1.80-F,.10),stainless,bevel=0)
        b.box('Exciter_frame_crossbeam',(x,1.83,0),(.10,.06,.72),stainless,bevel=0)
    for s in (-1,1): b.box('Exciter_frame_beam',(2.55,1.83,s*.30),(1.10,.06,.12),stainless,bevel=0)
    b.box('NDE_bearing_housing',(2.05,2.26,0),(.30,.80,.70),iron,bevel=0)
    b.box('NDE_bearing_cap',(2.05,2.76,0),(.34,.20,.64),blue,bevel=.02)
    if not_far(b): b.cyl('NDE_vibration_probe',(2.05,2.90,.2),.025,.10,stainless,n=8)
    b.cyl('Brushless_exciter_housing',(2.75,RC,0),.55,1.00,blue,axis='x',n=segs(b,28,20,12))
    b.cyl('Exciter_end_cover',(3.30,RC,0),.45,.10,cabinet_grey,axis='x',n=segs(b,24,16,10))
    if not_far(b):
        for x in (2.40,3.10): b.cyl('Exciter_rib',(x,RC,0),.57,.04,iron,axis='x',n=segs(b,28,20,12))

    # ---- terminal box under the casing; three short isolated-phase busducts north to a terminal cubicle well inboard
    # (owner rule: electricity is never drawn as a connection; nothing electrical within 0.6 m of the edge)
    b.box('Line_terminal_box',(1.00,1.225,0),(.56,.45,1.60),cabinet_grey,bevel=.02)
    b.box('Terminal_box_neck',(1.00,1.55,0),(.40,.30,.80),cabinet_grey,bevel=0)
    TZ0,TZ1=-2.15,-1.40
    for i,x in enumerate((.78,1.00,1.22)):
        pipe(b,'Isolated_phase_busduct_%d'%i,[(x,1.02,-.40),(x,.72,-.40),(x,.72,TZ1-.02)],.09,cabinet_grey,bend=.18)
        if near(b): b.cyl('Busduct_flange',(x,.72,-.95),.105,.04,stainless,axis='z',n=12)
        if not_far(b):
            b.box('Busduct_support',(x,(F+.63)/2,-1.15),(.06,.63-F,.06),stainless,bevel=0)
    b.box('Busduct_saddle_beam',(1.00,.64,-1.15),(.62,.03,.10),stainless,bevel=0)
    b.box('Generator_terminal_cubicle',(1.00,.75,(TZ0+TZ1)/2),(.90,1.20,TZ1-TZ0),cabinet_grey,bevel=.02)
    b.box('Cubicle_status_led',(1.455,1.22,(TZ0+TZ1)/2),(.01,.03,.60),led_teal,bevel=0)
    b.box('Cubicle_status_led',(1.00,1.22,TZ0-.005),(.70,.03,.01),led_teal,bevel=0)
    if near(b):
        b.box('Cubicle_door_seam',(1.00,.75,TZ0-.004),(.01,1.10,.004),iron,bevel=0)
        for x in (.90,1.10): b.box('Cubicle_handle',(x,.80,TZ0-.012),(.03,.12,.02),stainless,bevel=0)

    # ---- hydrogen control and CO2 purge skid (north)
    b.box('Gas_control_cabinet',(-1.10,.90,-2.55),(1.00,1.50,.50),cabinet_grey,bevel=.02)
    b.box('HMI_bezel',(-.595,1.25,-2.55),(.02,.28,.36),iron,bevel=0)
    b.box('HMI_screen',(-.582,1.25,-2.55),(.008,.22,.30),led_teal,bevel=0)
    b.box('Gas_cabinet_led',(-1.10,1.62,-2.296),(.80,.025,.008),led_teal,bevel=0)
    xs=(-3.55,-3.25,-2.95,-2.65,-2.35,-2.05)
    for i,x in enumerate(xs):
        m=stainless if i<3 else cabinet_grey   # three H2, three CO2 bottles
        b.cyl('Gas_bottle',(x,F+.725,-2.62),.11,1.45,m,n=segs(b,14,10,6))
        if not_far(b): b.cyl('Gas_bottle_valve',(x,F+1.49,-2.62),.05,.08,stainless,n=segs(b,8,6,6))
        if near(b): pipe(b,'Bottle_pigtail',[(x,F+1.53,-2.62),(x,1.85,-2.62)],.012,stainless,sides=6)
    for y in (.95,1.40): b.box('Bottle_rack_rail',(-2.80,y,-2.45),(1.80,.04,.04),stainless,bevel=0)
    for x in (-3.75,-1.85): b.box('Bottle_rack_post',(x,(F+1.45)/2,-2.45),(.05,1.45-F,.05),stainless,bevel=0)
    pipe(b,'Gas_bottle_manifold',[(-3.62,1.85,-2.62),(-1.75,1.85,-2.62),(-1.75,1.40,-2.62),(-1.60,1.40,-2.62)],.025,stainless,bend=.10,sides=segs(b,8,6,6))
    b.cyl('Hydrogen_dryer',(-.25,.75,-2.55),.14,1.00,stainless,n=segs(b,16,12,8))
    b.cyl('Hydrogen_dryer_skirt',(-.25,(F+.26)/2,-2.55),.10,.26-F,stainless,n=segs(b,12,8,6))
    b.cyl('Manifold_end_cap',(-3.635,1.85,-2.62),.035,.03,stainless,axis='x',n=8)
    pipe(b,'Dryer_loop',[(-1.00,1.64,-2.62),(-1.00,1.80,-2.62),(-.25,1.80,-2.62),(-.25,1.24,-2.62)],.025,stainless,bend=.10,sides=segs(b,8,6,6))
    pipe(b,'Hydrogen_fill_line',[(-.75,1.64,-2.35),(-.75,1.95,-2.35),(-.75,1.95,-1.35),(-.75,3.78,-1.35),(-.75,3.78,-.20),(-.75,3.60,-.20)],.035,stainless,bend=.12,sides=segs(b,8,6,6))
    # flanged casing nozzles (pad welded on the casing skin, flange pair) and isolation valves
    b.cyl('H2_fill_nozzle',(-.75,3.48 if not_far(b) else 3.505,-.20),.06,.14 if not_far(b) else .19,stainless,n=segs(b,12,8,6))
    if not_far(b): flange(b,'H2_fill_nozzle_flange',(-.75,3.56,-.20),'y',.10,.04,6 if near(b) else 0,iron)
    if not_far(b): flange(b,'H2_fill_line_flange',(-.75,3.595,-.20),'y',.10,.03,0,iron)
    small_isolation_valve(b,'H2_fill_isolation_valve',(-.75,2.55,-1.35),'y','z')
    pipe(b,'CO2_purge_line',[(-1.35,.45,-2.30),(-1.35,.45,-.35),(-1.35,1.21,-.35)],.035,stainless,bend=.12,sides=segs(b,8,6,6))
    b.cyl('CO2_purge_nozzle',(-1.35,1.34 if not_far(b) else 1.30,-.35),.06,.16 if not_far(b) else .24,stainless,n=segs(b,12,8,6))
    if not_far(b): flange(b,'CO2_purge_nozzle_flange',(-1.35,1.24,-.35),'y',.10,.04,6 if near(b) else 0,iron)
    if not_far(b): flange(b,'CO2_line_flange',(-1.35,1.205,-.35),'y',.10,.03,0,iron)
    small_isolation_valve(b,'CO2_purge_isolation_valve',(-1.35,.45,-1.20),'z','y')
    pipe(b,'Hydrogen_vent_stack',[(-1.45,1.64,-2.70),(-1.45,4.36,-2.70)],.04,stainless)
    # casing hydrogen relief valve on a top nozzle; its discharge ties into the vent stack
    b.cyl('Relief_valve_nozzle',(-1.45,3.49,0),.07,.12,stainless,n=segs(b,12,8,6))
    flange(b,'Relief_valve_inlet_flange',(-1.45,3.57,0),'y',.12,.04,6 if near(b) else 0,iron)
    b.cyl('Relief_valve_body',(-1.45,3.67,0),.09,.16,iron,n=segs(b,14,10,6))
    b.cyl('Relief_valve_spring_bonnet',(-1.45,3.86,0),.05,.22,iron,n=segs(b,10,8,6))
    b.cyl('Relief_valve_cap',(-1.45,3.99,0),.035,.05,iron,n=8)
    if not_far(b): b.box('Relief_valve_lever',(-1.45,3.93,.08),(.03,.03,.16),iron,bevel=0)
    if not_far(b): flange(b,'Relief_valve_outlet_flange',(-1.45,3.68,-.11),'z',.075,.03,0,iron)
    pipe(b,'Relief_vent_line',[(-1.45,3.68,-.12),(-1.45,3.68,-2.66)],.04,stainless)
    b.cyl('Vent_stack_tee',(-1.45,3.68,-2.70),.06,.14,stainless,n=segs(b,12,8,6))
    if not_far(b): b.box('Relief_vent_support',(-1.45,3.58,-.62),(.05,.16,.05),stainless,bevel=0)   # stands on the north cooler shell
    b.cyl('Vent_rain_hood',(-1.45,4.385,-2.70),.10,.05,stainless,n=segs(b,12,10,6))
    if not_far(b):
        b.box('Vent_stay',(-1.45,2.9,-2.75),(.04,.04,.10),stainless,bevel=0)
        b.box('Line_support',(-1.35,(F+.41)/2,-1.8),(.05,.41-F,.05),stainless,bevel=0)
        skin=math.sqrt(CAS_R**2-(2.60-RC)**2)
        b.box('H2_riser_bracket',(-.75,2.60,-(skin-.015+1.35)/2),(.05,.05,1.35-skin+.015),stainless,bevel=0)

    # ---- seal oil unit (south-east): tank, twin pumps, air-oil cooler, local panel
    b.box('Seal_oil_skid',(1.60,.20,2.375),(2.00,.10,.95),iron,bevel=0)
    b.cyl('Seal_oil_tank',(1.00,.80,2.40),.32,1.10,stainless,n=segs(b,20,14,10))
    b.cyl('Seal_oil_tank_head',(1.00,1.37,2.40),.24,.05,stainless,n=segs(b,16,12,8))
    for z in (2.15,2.60):
        b.cyl('Seal_oil_pump_motor',(1.90,.45,z),.13,.34,cabinet_grey,axis='x',n=segs(b,16,12,8))
        b.cyl('Seal_oil_pump',(1.65,.45,z),.10,.16,iron,axis='x',n=segs(b,12,10,6))
        if not_far(b): pipe(b,'Pump_suction',[(1.57,.45,z),(1.30,.45,z),(1.30,.45,2.40+(z-2.40)*.3)],.025,stainless,bend=.06,sides=6)
    b.box('Air_oil_cooler',(2.35,.95,2.40),(.35,.80,.70),iron,bevel=0)
    b.cyl('Cooler_fan_ring',(2.54,.95,2.40),.28,.05,stainless,axis='x',n=segs(b,20,14,8))
    pipe(b,'Cooler_oil_loop',[(1.65,.54,2.60),(1.65,.68,2.60),(2.20,.68,2.60)],.025,stainless,bend=.06)
    pipe(b,'Cooler_oil_return',[(2.18,.95,2.40),(2.10,.95,2.40),(2.10,.95,2.02),(1.10,.95,2.02),(1.10,.95,2.10)],.025,stainless,bend=.06)
    b.box('Seal_oil_panel',(1.50,.95,2.33),(.30,.80,.10),cabinet_grey,bevel=.01)   # local panel kept 0.65 m inside the south edge
    b.box('Seal_oil_panel_led',(1.50,1.30,2.383),(.22,.025,.008),led_teal,bevel=0)
    b.box('Seal_oil_panel_post',(1.50,(.25+.55)/2,2.33),(.06,.30,.06),stainless,bevel=0)
    for x in ((-3.025,1.825) if not_far(b) else ()): flange(b,'Seal_oil_inlet_boss',(x,2.40,-.32 if x>0 else .32),'z',.06,.04,0,iron)
    pipe(b,'Seal_oil_feed_west',[(.73,.45,2.25),(-3.025,.45,2.25),(-3.025,.45,.85),(-3.025,2.40,.85),(-3.025,2.40,.28)],.03,stainless,bend=.12,sides=segs(b,8,6,6))
    pipe(b,'Seal_oil_feed_east',[(1.10,.45,2.10),(1.10,.45,1.95),(1.825,.45,1.95),(1.825,.45,-.85),(1.825,2.40,-.85),(1.825,2.40,-.28)],.03,stainless,bend=.12,sides=segs(b,8,6,6))


def check_g4(b):
    lo,hi=extent(b,'HS_half_coupling')
    assert abs(lo.x+4.0)<.002 and abs(hi.y-RC-.32)<.002,'turbine mating face'
    lo,hi=extent(b,'Coupling_guard'); assert lo.x>=-4.0,'guard inside footprint'
    ENGINEERING.update({'type':'2-pole hydrogen-cooled cylindrical-rotor turbogenerator, brushless exciter (SGen5-2000H class)','tech_level':5,
        'real_class_rating':'~400 MVA / 340 MW at pf .85','voltage':'20 kV 3-phase 50 Hz','rpm':3000,'coupling':'direct to steam turbine, 1:1',
        'hydrogen_pressure_bar_g':4,'efficiency':.988,'geometry_compressed':True,
        'shaft_nominal_radial_clearance_m':.006,'near_seal_bore_min_radial_clearance_m':round(.166*math.cos(math.pi/24)-.16,6),'housing_band_fraction':.5,'curved_saddles':2,
        'review_scope':'Illustrative geometry and materials; sealed housing is not a complete internal electromagnetic model'})

# ------------------------------------------------------------------ dispatch and export
BUILD={'generator_g2':generator_g2,'generator_g3':generator_g3,'generator_g4':generator_g4}
CHECKS={'generator_g2':check_g2,'generator_g3':check_g3,'generator_g4':check_g4}

def triangle_report(b):
    counts={}
    for ob in b.col.objects:
        if ob.type!='MESH' or ob.name.startswith('Internal_'): continue
        key=ob.name.split('.')[0]; counts[key]=counts.get(key,0)+sum(len(p.vertices)-2 for p in ob.data.polygons)
    top=sorted(counts.items(),key=lambda kv:-kv[1])[:25]
    print('TRIANGLES',b.lod,sum(counts.values()),top)

def build(b):
    BUILD[SPEC['id']](b)
    if SPEC['id']=='generator_g2':
        generator_finishes.dynamo_g2(b,project,a.output)
        # The authored shaft coupling already occupies this interface; keep only the kit's band.
        port_fitting(b,'mechanical_in',own_body=True)
    if SPEC['id']=='generator_g3':
        generator_finishes.alternator_g3(b,project,a.output)
        port_fitting(b,'mechanical_in',own_body=True)
    if SPEC['id']=='generator_g4':
        generator_finishes.turbo_g4(b,project,a.output)
        port_fitting(b,'mechanical_in',own_body=True)
    bpy.context.view_layer.update(); triangle_report(b)
    if b.lod=='near':
        bpy.context.view_layer.update(); CHECKS[SPEC['id']](b)

export_candidate(build,port_markers())
Path(a.output,SPEC['id']+'_engineering.json').write_text(json.dumps(ENGINEERING,indent=2))
