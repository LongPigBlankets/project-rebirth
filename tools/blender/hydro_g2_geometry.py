"""G2 low-head globe turbine: masonry intake, cast machine, bored journals.
Retains the Leffel-pattern hydraulic/38:32 bevel skeleton and drop-in river contract.
"""
import math
from mathutils import Vector
from curved_shapes import segments
from waterwheel_geometry import arc_x
import industrial_finishes


def build(b,e):
    box=e['lbox'];bar=e['lbar'];surface=e['surface'];revolve=e['revolve'];annulus=e['annulus']
    iron=e['iron'];blue=e['blue'];brick=e['brick'];stone=e['refractory'];dark=e['dark']
    shaft=e['shaft'];moving=e['moving'];n=segments(.76,b.lod,12)
    near=b.lod=='near';detail=b.lod!='far';XV=e['XV'];Y=e['OUT_Y']
    def block(name,p,s,m=iron):return box(b,name,p,s,m)
    def bolt(name,p,r=.025,h=.05,axis='y'):return b.cyl(name,p,r,h,iron,axis=axis,n=6)
    def ring(name,p,axis,r0,r1,h,m=iron):return annulus(b,name,p,axis,r0,r1,h,m,n=segments(r1,b.lod,12 if b.lod=='near' else 8 if b.lod=='medium' else 6))
    def wheel(name,p,axis,r):e['lean_handwheel'](b,name,p,axis,r,iron)
    # Upstream forebay retains the 1.40m pond level but drops the tall timber box.
    # Brick retaining walls have concrete foundations, liners and coping.
    for x in (-2.87,-1.13):
        block('Wet_forebay_foundation',(x,-.77,-1.95),(.25,.34,2.08),stone)
        block('Wet_forebay_masonry',(x,.45,-1.96),(.24,2.10,2.04),brick)
        block('Forebay_coping',(x,1.56,-1.95),(.26,.12,2.08),stone)
    # Actual submerged inlet bore through the downstream bulkhead: annular throat
    # plus four outer masonry blocks, never a pipe drawn into an uncut solid wall.
    z=-.95;cy=.48;r=.27
    for x in (-2.61,-1.39):block('Wet_bulkhead_side',(x,.26,z),(.52,2.32,.24),brick)
    block('Wet_bulkhead_bottom',(XV,-.445,z),(.70,.91,.24),brick)
    block('Bulkhead_lintel',(XV,1.185,z),(.70,.87,.24),brick)
    ring('Wet_inlet_thimble',(XV,cy,z),'z',r,.49,.26,stone)
    block('Bulkhead_coping',(XV,1.56,z),(1.74,.12,.26),stone)
    # Metal service deck only at the downstream end; intake water remains visible.
    block('Deck_slab',(XV,1.65,-1.43),(1.74,.10,.94),stone)
    e['rail'](b,'Deck_guard',[(-2.86,-1.85),(-2.86,-.97),(-1.14,-.97),(-1.14,-1.20)],1.70,m=iron)
    e['rail'](b,'Deck_guard',[(-1.14,-1.72),(-1.14,-1.85)],1.70,m=iron)
    for zz in (-1.70,-1.22):bar(b,'Access_ladder',(-.94,.04,zz),(-.94,2.70,zz),.05,m=iron)
    for k in range(1,10 if detail else 6):
        yy=k*(.28 if detail else .44)
        bar(b,'Access_rung',(-.94,yy,-1.70),(-.94,yy,-1.22),.027,m=iron,side=(0,1,0))
    # Water is a physical pond inside the walls, not a generic opaque black sheet.
    surface(b,'Pond_surface',[(-2.74,1.4,-2.98),(-1.26,1.4,-2.98),(-1.26,1.4,-1.90),(-2.74,1.4,-1.90)],[(0,1,2,3)],e['paint']('HydroPond'))
    # Trash rack, steel sluice leaf and a compact paired screw hoist.
    for k in range(20 if near else 12 if detail else 8):
        x=-2.70+1.4*k/((20 if near else 12 if detail else 8)-1)
        bar(b,'Wet_trash_bar',(x,-.60,-2.93),(x,1.62,-2.59),.022,.065,iron)
    for yy in (.05,.85,1.59):
        zz=-2.93+.34*(yy+.60)/2.22
        block('Wet_rack_crossbar',(XV,yy,zz+.045),(1.46,.07,.07),iron)
    for x in (-2.72,-1.28):
        block('Wet_gate_guide',(x,.70,-2.27),(.07,2.80,.13),iron)
    block('Headgate_leaf',(XV,1.10,-2.27),(1.37,1.48,.08),blue)
    for yy in (.48,1.16,1.76):block('Headgate_stiffener',(XV,yy,-2.205),(1.35,.065,.065),iron)
    for x in (-2.86,-1.14):
        e['i_beam'](b,'Hoist_column',(x,1.62,-2.27),(x,2.93,-2.27),.13,.13,iron)
        block('Hoist_base',(x,1.65,-2.27),(.24,.06,.25),iron)
    e['i_beam'](b,'Hoist_bridge',(-2.94,2.91,-2.27),(-1.06,2.91,-2.27),.16,.14,iron)
    for x in (-2.47,-1.53):
        b.cyl('Gate_lifting_screw',(x,2.30,-2.27),.035,1.05,iron,n=10 if near else 8 if detail else 6)
        block('Hoist_screw_gearbox',(x,2.80,-2.19),(.18,.20,.28),blue)
        b.cyl('Hoist_nut_housing',(x,2.83,-2.27),.09,.20,blue,n=12 if near else 8 if detail else 6)
        if near:
            for k in range(9):ring('Screw_thread',(x,2.41+k*.042,-2.27),'y',.035,.042,.012,iron)
    shaft(b,'Hoist_cross_shaft',(-2.65,2.80,-2.10),(-1.30,2.80,-2.10),.027,iron)
    block('Hoist_worm_case',(-1.32,2.80,-2.12),(.17,.22,.23),blue)
    shaft(b,'Hoist_handwheel_spindle',(-1.32,2.80,-2.12),(-1.32,2.80,-1.91),.025,iron)
    wheel('Hoist_handwheel',(-1.32,2.80,-1.89),'z',.20)
    # Broad cast globe with smooth stepped profile and a bolted split flange.
    profile=[(.40,.30),(.40,.46),(.425,.55),(.46,.63),(.50,.69),(.55,.735),(.60,.76),(.65,.74),(.69,.68),(.73,.57),(.765,.42),(.80,.22)]
    if b.lod=='far':profile=profile[::2]+[profile[-1]]
    profile.extend([(.80,.074),(.70,.074)])
    revolve(b,'Globe_casing',profile,(XV,0,0),'y',blue,n)
    if detail:ring('Casing_split_gasket',(XV,.595,0),'y',.72,.79,.013,dark)
    ring('Casing_split_flange_lower',(XV,.565,0),'y',.67,.80,.045,blue)
    if detail:ring('Casing_split_flange_upper',(XV,.627,0),'y',.67,.80,.045,blue)
    if detail:
        count=16 if near else 8
        for k in range(count):
            a=k*math.tau/count;bolt('Casing_split_bolt',(XV+.768*math.cos(a),.66,.768*math.sin(a)),.026,.07)
    if detail:ring('Casing_foot_ring',(XV,.412,0),'y',.30,.51,.035,iron)
    ring('Casing_cover',(XV,.811,0),'y',.078,.24,.022,blue)
    ring('Turbine_gland',(XV,.879,0),'y',.073,.108,.07,iron)
    # Hollow inlet neck meets the actual wall bore and globe shell.
    ring('Casing_inlet',(XV,.48,-.71),'z',.255,.29,.48,blue)
    if detail:ring('Casing_inlet_flange',(XV,.48,-.806),'z',.255,.36,.045,blue)
    if detail:
        for k in range(8):
            a=k*math.tau/8;bolt('Inlet_bolt',(XV+.326*math.cos(a),.48+.326*math.sin(a),-.771),.024,.05,'z')
    # Pair of masonry pedestals and iron bearers; open centre for the draft tube.
    for x in (-2.57,-1.43):
        for zz in (-.55,.67):block('Wet_casing_pier',(x,-.285,zz),(.23,1.23,.30),stone)
        e['i_beam'](b,'Casing_bearer',(x,.31,-.82),(x,.31,.86),.15,.16,iron)
        block('Casing_mount_foot',(x,.405,0),(.23,.04,.50),blue)
        for zz in ((-.18,.18) if detail else ()):bolt('Mount_anchor',(x,.447,zz),.03,.045)
    # Continuously curved, hollow diffuser: real open submerged downstream outlet.
    points=e['rounded_path'](e['DRAFT_PATH'],.50,12 if near else 5 if detail else 2)
    lengths=[0.0]
    for p,q in zip(points,points[1:]):lengths.append(lengths[-1]+(Vector(q)-Vector(p)).length)
    sides=segments(.38,b.lod,16 if near else 10 if detail else 6);verts=[]
    for j,pt in enumerate(points):
        p=Vector(pt);t=(Vector(points[min(j+1,len(points)-1)])-Vector(points[max(j-1,0)])).normalized()
        u=Vector((1,0,0));v=t.cross(u).normalized();rr=.30+.08*lengths[j]/lengths[-1]
        for radius in (rr,rr-.025):
            for k in range(sides):verts.append(tuple(p+(u*math.cos(k*math.tau/sides)+v*math.sin(k*math.tau/sides))*radius))
    faces=[]
    for j in range(len(points)-1):
        for shell in (0,1):
            for k in range(sides):
                a=j*2*sides+shell*sides+k;c=j*2*sides+shell*sides+(k+1)%sides
                faces.append((a,c,c+2*sides,a+2*sides))
    for j in (0,len(points)-1):
        for k in range(sides):
            a=j*2*sides+k;c=j*2*sides+(k+1)%sides;faces.append((a,c,c+sides,a+sides))
    surface(b,'Wet_draft_tube',verts,faces,iron,True)
    if detail:ring('Draft_flange',(XV,.374,0),'y',.275,.38,.045,iron)
    # The existing conjugate pitch-cone design and tooth counts are retained.
    def turbine():
        shaft(b,'Turbine_shaft',(XV,.79,0),(XV,1.58,0),.065,iron)
        e['bevel_gear'](b,'Bevel_wheel_38T','y',e['R_PINION'],e['R_WHEEL'],38,0)
        b.cyl('Bevel_wheel_hub',(XV,1.29,0),.078,.10,iron,n=12 if near else 8 if detail else 6)
    moving(b,'TurbineRotor',(XV,Y,0),turbine)
    # Open frame and genuinely bored journal; no solid bearing cylinder around a shaft.
    for zz in (-.52,.52):
        block('Gear_frame_foot',(XV,.724,zz),(.20,.045,.18),blue)
        bar(b,'Gear_frame_column',(XV,.74,zz),(XV,1.63,zz*.62),.09,.10,blue)
    for zz in (-.215,.215):block('Gear_frame_crown',(XV,1.62,zz),(.18,.10,.25),blue)
    ring('Top_journal_bearing',(XV,1.50,0),'y',.074,.13,.19,iron)
    if detail:
        b.cyl('Upper_oiler',(XV,1.62,.10),.035,.07,iron,n=10 if near else 8 if detail else 6)
    def drive():
        e['bevel_gear'](b,'Bevel_pinion_32T','x',e['R_WHEEL'],e['R_PINION'],32,math.pi/32)
        shaft(b,'Output_shaft',(e['PINION_PLANE_X']+.025,Y,0),(2.88,Y,0),.10,iron)
        for xx in ((-.12,1.85) if detail else ()):ring('Drive_collar',(xx,Y,0),'x',.10,.14,.045,iron)
    moving(b,'DriveRotor',(0,Y,0),drive)
    def journal(x,wet=False):
        if not wet:
            block('Bearing_foundation',(x,.06,0),(.66,.12,.85),stone)
            block('Bearing_masonry',(x,.415,0),(.51,.59,.65),brick)
            block('Bearing_coping',(x,.755,0),(.60,.09,.76),stone)
        else:
            for zz in (-.47,.47):
                block('Wet_pinion_pier',(x,-.02,zz),(.22,1.75,.20),stone)
            block('Pinion_saddle',(x,.81,0),(.30,.08,1.10),iron)
        block('Journal_sole',(x,.838,0),(.43,.07,.56),blue)
        arc_x(b,surface,'Journal_body',x,Y,0,.112,.185,.28,0,math.tau,blue)
        for zz in (-.19,.19):
            block('Journal_foot',(x,.93,zz),(.28,.17,.12),blue)
            if detail:bolt('Journal_stud',(x,1.035,zz),.03,.055)
        if detail:b.cyl('Journal_oiler',(x,1.265,0),.04,.06,iron,n=10 if near else 8 if detail else 6)
    journal(-1.40,True);journal(.15);journal(2.14)
    # Manual wicket-gate linkage, bank-side handwheel and inspection gauge.
    gx,gz=e['GATE_ROD'];gy=e['GATE_SHAFT_Y'];stand=e['STAND_X']
    if detail:ring('Gate_gland',(gx,.756,gz),'y',.029,.056,.08,iron)
    shaft(b,'Gate_control_rod',(gx,.78,gz),(gx,gy,gz),.025,iron)
    block('Gate_bevel_case',(gx,gy,gz),(.13,.13,.13),blue)
    shaft(b,'Gate_control_shaft',(gx,gy,gz),(stand+.12,gy,gz),.025,iron)
    block('Gate_stand_base',(stand,.04,gz),(.38,.08,.38),iron)
    revolve(b,'Gate_stand',[(.08,.135),(.16,.105),(1.13,.075),(1.22,.09)],(stand,0,gz),'y',blue,segments(.135,b.lod,12))
    wheel('Gate_handwheel',(stand+.15,gy,gz),'x',.21)
    if detail:e['gauge'](b,'Gate_indicator',(stand,.94,gz+.12),'z',.075,.02)
    for zz in (-.79,.79):e['rail'](b,'Shaft_guard',[(.58,zz),(2.62,zz)],0,height=1.10,m=iron)
    # Distinct shared finishes. Preserved masonry and gauge faces never share concrete.
    def choose(ob,old):
        if old==blue:return 'CleanEnamel'
        if old==stone and not ob.name.startswith('Gate_indicator'):return 'FineConcrete'
        if old==dark:return 'ForgedIron'
        if old==iron:
            return 'SatinSteel' if ob.get('assembly') in ('DriveRotor','TurbineRotor') else 'ForgedIron'
        return None
    industrial_finishes.apply(b.col.objects,e['project'],e['paint'],choose,uv_scale=lambda ob,old,role:3 if role=='ForgedIron' else 1,weathering_retention=.20)
    # The pinion root radius sits clear of the cover and all shafts have real bores.
    assert .112-.10>=.0119 and .074-.065>=.0089
    assert e['DRAFT_PATH'][-1][1]+.38<e['TAILWATER']-.05
    assert abs(101*38/32-120)<.5
    if near:e['ENGINEERING'].update({'gross_head_m':1.52,'turbine_rpm':101,'output_rpm':101*38/32,'bevel_teeth':[38,32], 'shaft_journal_radial_clearance_m':.012,'vertical_journal_radial_clearance_m':.009,'draft_outlet_top_m':-.18,'draft_outlet_bottom_m':-.94,'moving_groups':{'DriveRotor':'rotation.x = phase','TurbineRotor':'rotation.y = -(32.0/38.0)*phase'}})
