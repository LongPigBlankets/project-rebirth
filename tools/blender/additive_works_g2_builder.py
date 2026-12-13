"""TL4 wire-arc deposition cell. Dimensions use east, up, south in metres."""
from pathlib import Path
import math
import sys

project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(), 'candidate_kit', 'exec'))
import industrial_finishes

PIVOTS.clear()
working = paint('WorkingSteel')
arc = glow('ArcGlow')
alloy = paint('DarkAlloy')
satin = paint('SatinSteel')
industrial_finishes.bind(alloy, project, 'DarkAlloy')
industrial_finishes.bind(satin, project, 'SatinSteel')
industrial_finishes.bind(working, project, 'WorkingSteel')
industrial_finishes.bind(iron, project, 'ForgedIron')
industrial_finishes.bind(brown, project, 'SheetGrey')
industrial_finishes.bind(concrete, project, 'FineConcrete')

# Position the blank by external tangency. Both symmetric roller centres are at the same level.
cx, cz = .72, .13
radius, roll, offset, axle = 1.14, .27, .76, .89
rise = math.sqrt((radius + roll)**2 - offset**2)
cy = axle + rise
crown = cy + radius
tilt = math.atan2(rise, offset)
contact_angles = [tilt, math.pi-tilt, math.pi+tilt, math.tau-tilt]

def box(b, n, p, size, m=iron, bevel=.015):
    return b.box(n, p, size, m, bevel=bevel if b.lod == 'near' else 0)

def cylinder(b, n, p, r, depth, axis, m, sides=32):
    return b.cyl(n, p, r, depth, m, axis=axis, n=lod_pick(b, sides, max(12, sides//2), 10))

def drum_profile(b, name, x, y, z, profile, m):
    # Extra vertices at the exact two tangencies prevent a faceted LOD opening a daylight gap.
    count = lod_pick(b, 96, 56, 32)
    angles = sorted(set([i*math.tau/count for i in range(count)] + contact_angles))
    vertices = [(x+r*math.cos(t), y+r*math.sin(t), z+dz) for dz, r in profile for t in angles]
    n = len(angles)
    faces = []
    for j in range(len(profile)):
        k = (j+1) % len(profile)
        for i in range(n):
            h = (i+1) % n
            faces.append((j*n+i, j*n+h, k*n+h, k*n+i))
    return surface(b, name, vertices, faces, m, False)

def flange_bolts(b, label, x, y, z, r, count=8):
    if b.lod != 'far':
        for i in range(count):
            a = math.tau*i/count
            cylinder(b,label,(x+r*math.cos(a),y+r*math.sin(a),z),.031,.034,'z',working,6)

def conveyor(b, name, x0, x1):
    for z in (-.41,.41):
        box(b,name+'_channel',((x0+x1)/2,.69,z),(x1-x0,.15,.075),brown)
        for x in (x0+.10,x1-.10):
            box(b,name+'_upright',(x,.42,z),(.09,.40,.09))
            box(b,name+'_foot',(x,.23,z),(.24,.06,.17))
    count=lod_pick(b,9,7,5)
    for i in range(count):
        x=x0+(i+.5)*(x1-x0)/count
        cylinder(b,name+'_roller',(x,.742,0),.058,.78,'z',working)
        if b.lod=='near': cylinder(b,name+'_bearing',(x,.742,.445),.042,.036,'z',iron,6)

def bed(b):
    box(b,'Foundation',(0,.095,0),(7.98,.19,5.98),concrete,.035)
    for x in range(4):
        for z in range(3):
            box(b,'Concrete_panel',(2*x-3,.197,2*z-2),(1.991,.014,1.990),concrete,.002)
    for port in SPEC['ports']:
        if port['transport_class']=='palletized':
            port_fitting(b,port,own_body=True)
        else:
            port_fitting(b,port)
    conveyor(b,'West_feed',-3.96,-2.65)
    conveyor(b,'East_discharge',2.45,3.96)
    for z in (-1.12,-.06):
        box(b,'Traverse_rail_sole',(-1.70,.25,z),(3.64,.09,.18))
        box(b,'Traverse_rail_web',(-1.70,.34,z),(3.60,.12,.062),brown)
        box(b,'Traverse_rail_head',(-1.70,.417,z),(3.64,.055,.11),working)
        for x in (-3.43,.03):
            box(b,'Accent_Travel_end_stop',(x,.47,z),(.16,.36,.24),iron if x < -3 and z > -.5 else safety_yellow)
        if b.lod=='near':
            for i in range(11):
                for side in (-1,1):
                    box(b,'Rail_clip',(-3.30+i*.32,.29,z+side*.105),(.07,.045,.07))
    for n in range(3):
        xx=-1.40+n*1.35
        box(b,'Floor_trench',(xx,.213,1.24),(1.28,.021,.26),alloy,.004)
        for i in range(lod_pick(b,18,10,5)):
            px=xx-.59+i*1.18/(lod_pick(b,18,10,5)-1)
            box(b,'Grating_bar',(px,.23,1.24),(.024,.012,.242),working,.002)
    # Diagonal markings sit on the two visible rail-stop faces, clear of the transfer ports.
    for z in (-1.12,-.06):
        for j in range(2):
            xx=-.041+j*.073
            surface(b,'Buffer_hazard_stripe',[(xx,.389,z+.121),(xx+.035,.389,z+.121),(xx+.096,.553,z+.121),(xx+.061,.553,z+.121)],[(0,1,2,3)],dark,False)
    for z in (cz-.47,cz+.47):
        box(b,'Roller_bed_spine',(cx,.37,z),(2.56,.25,.22),brown)
    for x in (cx-offset,cx+offset):
        box(b,'Drive_cradle',(x,.45,cz),(.68,.22,1.42))
        for z in (cz-.48,cz+.48):
            box(b,'Pedestal_plinth',(x,.63,z),(.49,.25,.22),blue)
            cylinder(b,'Bearing_housing',(x,axle,z),.223,.20,'z',blue)
            cylinder(b,'Bearing_face',(x,axle,z+.105),.16,.025,'z',working)
            flange_bolts(b,'Bearing_stud',x,axle,z+.13,.128,6)
        cylinder(b,'Axle',(x,axle,cz),.093,1.40,'z',working)
        for z in (cz-.19,cz+.19):
            drum_profile(b,'Contact_roller',x,axle,z,[(-.098,.08),(-.098,.249),(-.083,roll),(.083,roll),(.098,.249),(.098,.08)],working)
        cylinder(b,'Drive_reducer',(x,axle,cz-.74),.23,.33,'z',blue)
        cylinder(b,'Drive_motor',(x,axle,cz-1.09),.156,.38,'z',brown)
        for i in range(lod_pick(b,8,5,3)):
            cylinder(b,'Motor_cooling_fin',(x,axle,cz-.95-i*.039),.177,.016,'z',iron)
        box(b,'Motor_junction',(x,axle+.173,cz-1.07),(.18,.095,.22),cabinet_grey)
    # The weld rings stop short of the two smooth tracks the rollers bear on.
    for x in (cx-offset,cx+offset):
        for zz in (cz-.57,cz+.55):
            box(b,'Anchor_plate',(x,.24,zz),(.66,.07,.41),iron)
            if b.lod=='near':
                for dx in (-.23,.23):
                    cylinder(b,'Anchor_nut',(x+dx,.30,zz),.046,.07,'y',working,6)

def blank(b):
    r=radius
    drum_profile(b,'Upright_blank',cx,cy,cz,[(-.34,r-.16),(-.34,r-.012),(-.324,r),(.324,r),(.34,r-.012),(.34,r-.16),(.32,r-.18),(-.32,r-.18)],alloy)
    count=lod_pick(b,13,9,5)
    for i in range(count):
        z=-.102+.204*i/(count-1)
        drum_profile(b,'Deposited_bead',cx,cy,cz+z,[(-.008,r-.001),(-.007,r+.005),(0,r+.012),(.007,r+.005),(.008,r-.001)],satin if i%3 else alloy)
    for s in (-1,1):
        drum_profile(b,'Machined_face_land',cx,cy,cz+s*.34,[(-.003,r-.152),(-.003,r-.045),(.003,r-.045),(.003,r-.152)],satin)
        if b.lod!='far':
            for delta in (.066,.086,.116):
                drum_profile(b,'Facing_tool_line',cx,cy,cz+s*.344,[(-.001,r-delta),(-.001,r-delta+.003),(.001,r-delta+.003),(.001,r-delta)],working)

def carriage(b):
    x,z=-1.77,-.59
    for dx in (-.48,.48):
        for railz in (-1.12,-.06):
            cylinder(b,'Travel_wheel',(x+dx,.555,railz),.12,.13,'z',working)
    box(b,'Hero_Truck',(x,.74,z),(1.54,.36,1.40),iron)
    box(b,'Hero_Column_foot',(x,.99,z),(1.05,.18,1.05),blue)
    box(b,'Hero_Column_casting',(x,3.03,z),(.73,4.05,.78),blue,.053)
    box(b,'Hero_Lower_column_jacket',(x,2.0,z),(.76,1.76,.80),alloy,.042)
    box(b,'Hero_Headstock',(x,5.12,z),(.84,.26,.88),blue,.035)
    for dx in (-.31,.31):
        box(b,'Hero_Vertical_way',(x+dx,3.01,z+.412),(.088,3.85,.065),working)
    box(b,'Lift_rack',(x,3.01,z+.424),(.13,3.8,.075))
    if b.lod!='far':
        for j in range(lod_pick(b,50,26,1)):
            box(b,'Rack_tooth',(x,1.17+j*3.62/(lod_pick(b,50,26,1)-1),z+.474),(.118,.033,.047),brown,.002)
    for sign in (-1,1):
        for side in (-1,1):
            xx=x+sign*.40; zz=z+side*.32
            b.beam('Truck_knee',(xx,1.70,zz),(x+sign*.66,.96,zz),.115,alloy)
            cylinder(b,'Truck_hold_down',(x+sign*.63,.956,zz),.046,.07,'y',working,6)
    box(b,'Inspection_cover',(x-.405,2.03,z),(.07,.60,.51),satin)
    for sy in (-1,1):
        for sz in (-1,1):
            cylinder(b,'Cover_stud',(x-.45,2.03+sy*.24,z+sz*.20),.024,.035,'x',working,6)
    for dx in (-.24,.24):
        xx=x+dx
        for yy in (1.20,2.37):
            box(b,'Oiler_union',(xx,yy,z-.455),(.105,.092,.12),alloy)
        pipe(b,'Carriage_oil_line',[(xx,1.20,z-.48),(xx,1.20,z-.56),(xx,2.37,z-.56),(xx,2.37,z-.48)],.019,working,bend=.035)
    box(b,'Hoist_motor_base',(x,5.35,z),(.48,.16,.56))
    cylinder(b,'Hoist_motor',(x,5.54,z),.21,.45,'z',brown)
    for j in range(7): cylinder(b,'Hoist_fin',(x,5.54,z-.18+j*.059),.228,.019,'z',iron)
    # A clear opening in the deck rail faces the ladder, with handholds above the landing.
    platform(b,'Wire_service',-3.09,-1.35,-1.41,-.36,2.60,brown)
    handrail(b,'Accent_Service_balustrade',[(-3.08,-.36),(-3.08,-1.41),(-1.38,-1.41)],2.60,.74,safety_yellow)
    handrail(b,'Accent_Service_return',[(-2.42,-.36),(-2.12,-.36)],2.60,.74,safety_yellow)
    for xx in (-3.00,-2.44):
        shaft(b,'Accent_Service_ladder_stile',(xx,.24,-.30),(xx,3.34,-.30),.029,safety_yellow)
        for yy in (.48,1.44,2.43):
            shaft(b,'Ladder_bracket',(xx,yy,-.30),(xx,yy,-.46),.023,iron)
    for i in range(9):
        shaft(b,'Ladder_rung',(-3.00,.40+i*.265,-.30),(-2.44,.40+i*.265,-.30),.022,working)
    for xx in (-2.96,-2.26):
        b.beam('Outrigger',(xx,2.56,-.96),(x,1.67,-.96),.11,iron)

# The two drums, their feeder and the torch share the lift, preserving payout geometry at every lift height.
reel_x,reel_y=-2.59,3.58
coil_radius=.306
wire_radius=.0045
reel_lanes=(-1.13,-.73)

def drums(b):
    cylinder(b,'Reel_spindle',(reel_x,reel_y,-.93),.069,1.03,'z',working)
    for z in reel_lanes:
        cylinder(b,'Wire_coil',(reel_x,reel_y,z),.298,.30,'z',satin)
        count=lod_pick(b,21,11,5)
        for j in range(count):
            b.cyl('Wire_winding',(reel_x,reel_y,z-.142+j*.284/(count-1)),coil_radius,.013,working,axis='z',n=lod_pick(b,48,32,24))
        for side in (-1,1):
            spoked_wheel(b,'Spool_cheek',(reel_x,reel_y,z+side*.164),'z',.35,.031,.043,6,.077,.036,iron)

def wire_feed(b):
    strand_radius=coil_radius+wire_radius-.0006
    exit_x=reel_x-strand_radius
    # A yoke outside the reel cheeks carries both the axle bearings and the independent feed heads.
    box(b,'Feeder_saddle_arm',(-2.45,4.02,-.09),(.68,.14,.13),alloy)
    box(b,'Feeder_yoke',(reel_x,4.02,-.75),(.11,.12,1.42),alloy)
    for zz in (-1.375,-.475):
        box(b,'Axle_hanger',(reel_x,3.83,zz),(.095,.45,.078),alloy)
        cylinder(b,'Axle_journal',(reel_x,reel_y,zz),.108,.080,'z',brown)
    for lane,z in enumerate(reel_lanes):
        top=4.98-.29*lane
        tray_z=.32+.37*lane
        head_x=cx+(-.065 if lane==0 else .065)
        inlet_z=.52+.16*lane
        path_tag=('A','B')[lane]
        # Wire leaves the left-hand generator of the wound pack in its circular tangent direction.
        # The last partial wrap blends into the outside turn before the straight tangent span.
        angles=[math.pi+.52*(1-step/12) for step in range(13)]
        wrap=[(reel_x+strand_radius*math.cos(t),reel_y+strand_radius*math.sin(t),z) for t in angles]
        lean_tube(b,'Payout_'+path_tag,wrap+[(exit_x,4.392,z)],wire_radius,lod_pick(b,12,10,8),working)
        zz=z-.109
        box(b,'Feed_head_bracket',((exit_x+reel_x)/2,4.07,zz),(reel_x-exit_x+.08,.082,.082),alloy)
        box(b,'Feed_head_backplate',(exit_x,4.174,zz),(.43,.353,.040),blue)
        for side in (-1,1):
            xx=exit_x+side*(.083+wire_radius)
            cylinder(b,'Pinch_axle',(xx,4.17,z-.05),.033,.147,'z',working)
            cylinder(b,'Pinch_roll',(xx,4.17,z),.083,.085,'z',alloy)
            cylinder(b,'Pinch_boss',(xx,4.17,z+.055),.039,.021,'z',working)
        for yy in (3.99,4.367):
            annulus(b,'Feed_eye',(exit_x,yy,z),'y',.014,.040,.060,working)
            box(b,'Eyelet_stay',(exit_x,yy,z-.062),(.040,.035,.080),alloy)
        pipe(b,'Wire_liner_'+path_tag,[(exit_x,4.39,z),(exit_x,top,z),(exit_x,top,tray_z),(head_x,top,tray_z),(head_x,top,inlet_z),(head_x,3.89,inlet_z)],.026,cable_black,bend=.18)
        cyl_top=3.84
        cylinder(b,'Liner_socket',(head_x,cyl_top+.030,inlet_z),.047,.073,'y',working,8)
        box(b,'Head_inlet',(head_x,cyl_top-.080,inlet_z),(.107,.156,.106),alloy)
        # Two parallel swan necks keep their axes separated down to the individual torch tips.
        pipe(b,'Torch_wire_neck_'+path_tag,[(head_x,3.69,inlet_z),(head_x,3.566,inlet_z),(head_x,3.566,.256)],.037,copper,bend=.070)
        cylinder(b,'Torch_front_ferrule',(head_x,3.566,.254),.049,.059,'z',satin,8)
        for xx in (-1.93,-.81,.19):
            box(b,'Liner_stanchion',(xx,(4.42+top-.047)/2,tray_z+.065),(.038,top-.047-4.42,.038),iron)
            box(b,'Liner_stanchion_foot',(xx,4.401,(.26+tray_z+.065)/2),(.088,.050,tray_z+.13-.26),alloy)
            box(b,'Liner_cradle',(xx,top-.037,tray_z+.019),(.055,.025,.133),alloy)
    box(b,'Torch_service_bridge',(cx,3.76,.402),(.32,.078,.35),alloy)
    box(b,'Offset_inlet_bracket',(cx+.065,3.76,.61),(.062,.060,.116),alloy)

def boom(b):
    box(b,'Hero_Climbing_saddle',(-1.77,4.05,-.094),(.96,.68,.42),blue,.038)
    box(b,'Hero_Boom_spine',(-.73,4.18,.124),(2.88,.48,.43),blue,.035)
    for yy in (3.976,4.38):
        box(b,'Boom_machined_way',(-.63,yy,.365),(2.94,.044,.048),working)
    # The fabricated lower haunch carries load back into the lift saddle.
    outline=[(-1.68,3.53),(-1.14,3.74),(.48,3.93),(.54,4.02),(-1.68,4.02)]
    vertices=[(xx,yy,zz) for zz in (-.077,.314) for xx,yy in outline]
    faces=[(4,3,2,1,0),(5,6,7,8,9)]+[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]
    surface(b,'Boom_structural_haunch',vertices,faces,alloy,False)
    box(b,'Boom_extension',(.64,4.17,.13),(.73,.32,.35),brown)
    box(b,'Torch_slide',(cx,3.91,.13),(.31,.46,.39),blue)
    box(b,'Torch_insulator',(cx,3.62,.13),(.23,.17,.22),dark)
    for dx in (-.065,.065):
        tip_y=cy+math.sqrt((radius+.012)**2-dx**2)+.014
        shaft(b,'Torch_copper_neck',(cx+dx,3.455,cz),(cx+dx,tip_y+.115,cz),.046,copper)
        cylinder(b,'Torch_tip',(cx+dx,tip_y+.06,cz),.032,.12,'y',working)
        cylinder(b,'Pilot_arc',(cx+dx,tip_y-.006,cz),.009,.012,'y',arc)
    if b.lod=='near':
        for i in range(14):
            cylinder(b,'Boom_inspection_bolt',(-1.97+i*.199,4.19,.36),.025,.024,'z',working,6)
    wire_feed(b)
    # External distribution box on the rear face of the boom. Output hoses use two side-by-side channels.
    box(b,'Service_distributor',(-1.00,4.14,-.223),(.45,.27,.25),alloy)
    for i in range(2):
        zz=-.291+i*.110
        xx=.356+i*.165
        yy=3.645-i*.086
        pipe(b,'Torch_umbilical_'+str(i),[(-.780,4.18,zz),(xx,4.18,zz),(xx,3.79,zz),(xx,yy,-.085),(xx,yy,.13),(.590,yy,.13)],.024 if i==0 else .019,cable_black,bend=.090)
        cylinder(b,'Distributor_outlet',(-.771,4.18,zz),.039,.071,'x',working,8)
        cylinder(b,'Torch_service_gland',(.594,yy,.13),.037,.045,'x',working,8)
    for xx in (-.50,.07):
        box(b,'Service_comb',(xx,4.12,-.166),(.063,.047,.35),alloy)
    for dx in (-.065,.065):
        cylinder(b,'Torch_coupling',(cx+dx,3.461,cz),.055,.052,'y',satin,6)

def overhead(b):
    for x in (-1.77,2.99):
        z=-.59 if x<0 else -1.52
        if x>0:
            box(b,'Extractor_mast_sole',(x,.26,z),(.80,.12,.82),iron)
            box(b,'Extractor_mast',(x,2.96,z),(.29,5.36,.29),alloy)
        box(b,'Festoon_post',(x,5.84,z),(.115,1.42,.12),iron)
        if x>0:
            b.beam('Festoon_knee',(x,5.68,z),(x,6.46,-.86),.08,brown)
    i_beam(b,'Festoon_track',(-1.93,6.50,-.61),(3.13,6.50,-.61),.13,.12,brown)
    shaft(b,'Festoon_mast_crossbar',(2.99,6.50,-1.56),(2.99,6.50,-.57),.066,brown)
    xs=[-1.35,-.71,.10,.98,1.83,2.82]
    for x in xs:
        box(b,'Travelling_cable_trolley',(x,6.405,-.61),(.145,.115,.20),iron)
        cylinder(b,'Trolley_wheel',(x,6.48,-.49),.059,.026,'z',working)
    for k in range(2):
        zz=-.657+.095*k
        # One mesh per cable, with a horizontal length across each trolley saddle.
        pts=[]
        for j,(left,right) in enumerate(zip(xs,xs[1:])):
            for step in range(13):
                t=step/12
                pts.append((left+.048+(right-left-.096)*t,6.345-(.49+j*.065+k*.038)*4*t*(1-t),zz))
        # Separate keystone sockets at the travelling end and fixed supply end terminate both lines.
        pts=[(xs[0]-.048,6.345,zz)]+pts+[(xs[-1]+.048,6.345,zz)]
        pipe(b,'Accent_Festoon_loop_'+str(k),pts,.023,cable_black,bend=.024)
        for xx in (xs[0]-.077,xs[-1]+.079):
            box(b,'Festoon_terminal',(xx,6.345,zz),(.077,.065,.071),alloy)
        # Route down the open side of the mast in separate lanes, with a small service loop for lift motion.
        target_x=-1.116+k*.145
        pipe(b,'Power_drop_'+str(k),[(xs[0]-.11,6.345,zz),(-1.55,6.345,zz),(-1.55,6.10,zz),(-1.33,5.86,zz),(-1.17+k*.14,5.54,zz),(-1.115+k*.145,4.78,zz), (target_x,4.58,-.49),(target_x,4.45,-.50),(target_x,4.135,-.50),(target_x,4.135,-.366)],.029,cable_black,bend=.095)
        cylinder(b,'Distributor_gland',(target_x,4.135,-.355),.041,.064,'z',working,8)
        # The fixed end feeds into a floor junction. Both tails have separate glands.
        tail_x=3.16+k*.15
        tail_z=-.86+k*.12
        pipe(b,'Festoon_tail_'+str(k),[(xs[-1]+.108,6.345,zz),(tail_x,6.345,zz),(tail_x,6.11,zz),(tail_x,5.87,tail_z),(tail_x,.68,tail_z)],.024,cable_black,bend=.095)
        cylinder(b,'Floor_cable_gland',(tail_x,.675,tail_z),.043,.062,'y',working,8)
    box(b,'Floor_power_junction',(3.23,.45,-.80),(.39,.41,.33),alloy)
    for yy in (1.55,3.04,4.68,5.73):
        b.beam('Mast_cable_bracket',(3.02,yy,-1.44),(3.21,yy,-.915),.046,alloy)
        box(b,'Cable_clip_rail',(3.24,yy,-.946),(.28,.046,.049),iron)
        for k in range(2):
            xx,zz=3.16+k*.15,-.86+k*.12
            annulus(b,'Cable_retainer',(xx,yy,zz),'y',.029,.042,.035,alloy)
            box(b,'Retainer_stud',(xx,yy,(zz-.04-.94)/2),(.022,.022,zz-.04+.94),iron)

def extraction(b):
    joint=[(2.99,5.29,-1.52),(2.26,5.66,-1.13),(1.60,4.45,-.52),(1.12,3.71,-.10)]
    for i,(p,q) in enumerate(zip(joint,joint[1:])):
        shaft(b,'Extractor_duct',p,q,.142,satin)
        for t in (.14,.80):
            a1=Vector(p).lerp(Vector(q),t);a2=Vector(p).lerp(Vector(q),t+.035)
            shaft(b,'Duct_seam',a1,a2,.16,working)
        for s in (-1,1):
            shift=Vector((0,0,s*.174))
            b.beam('Extractor_balancing_link',tuple(Vector(p)+shift),tuple(Vector(q)+shift),.058,iron)
    for a1,a2 in zip(joint[1:],joint[2:]):
        pt,qt=Vector(a1),Vector(a2)
        axis=(qt-pt).normalized()
        for n in range(lod_pick(b,9,6,3)):
            center=pt+axis*(.145+n*.032)
            shaft(b,'Pleated_suction_cuff',center-.009*axis,center+.009*axis,.163,alloy)
    for p in joint:
        cylinder(b,'Arm_pivot',p,.163,.38,'z',alloy)
        cylinder(b,'Pivot_pin',(p[0],p[1],p[2]+.20),.095,.07,'z',blue)
    mouth=Vector((1.10,crown+.17,.025))
    stem=Vector(joint[-1])
    direction=(mouth-stem).normalized()
    # A tapered open bell with rolled lip; the underside is visibly hollow.
    u=direction.cross(Vector((1,0,0))).normalized();v=direction.cross(u)
    loops=[(stem,.136),(stem.lerp(mouth,.58),.184),(mouth,.292),(mouth+.012*direction,.285),(stem+.017*direction,.121)]
    n=lod_pick(b,48,28,16)
    verts=[tuple(c+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*v)) for c,r in loops for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,((j+1)%len(loops))*n+(i+1)%n,((j+1)%len(loops))*n+i) for j in range(len(loops)) for i in range(n)]
    surface(b,'Extraction_bell',verts,faces,brown,False)

def screens(b):
    smoked=paint('WeldScreenGlass')
    def panel(p,q):
        p,q=Vector((p[0],0,p[1])),Vector((q[0],0,q[1]))
        run=(q-p).normalized()
        for point in (p,q):
            x,_,z=point
            shaft(b,'Screen_upright',(x,.28,z),(x,2.75,z),.035,iron)
            cylinder(b,'Screen_castor',(x,.256,z),.059,.064,'z',dark)
        for yy in (.43,2.71):
            lift=Vector((0,yy,0))
            b.beam('Screen_transom',tuple(p+lift),tuple(q+lift),.056,iron)
        a1,a2=p+.043*run,q-.043*run
        pts=[tuple(pt+Vector((0,yy,0))) for pt,yy in ((a1,.47),(a2,.47),(a2,2.67),(a1,2.67))]
        surface(b,'Smoked_screen',pts,[(0,1,2,3)],smoked,False)
        for t in (.08,.32,.68,.92):
            pt=p.lerp(q,t)
            box(b,'Curtain_hanger',(pt.x,2.665,pt.z),(.044,.13,.047),working)
    for j in range(4):
        x=-1.11+1.16*j
        panel((x,-2.27),(x+1.145,-2.27))
    panel((3.52,-2.27),(3.48,-1.40))
    panel((3.48,-1.38),(3.60,-.67))

def services(b):
    # A cooler, three stacked power sources and the enclosed cartridge filter share the back aisle.
    for x,z,w,d,h in [(-3.25,-1.97,.93,.80,1.64),(2.67,-1.67,.82,.78,1.6)]:
        box(b,'Cabinet_plinth',(x,.27,z),(w+.10,.13,d+.08))
        box(b,'Service_enclosure',(x,.34+h/2,z),(w,h,d),brown,.034)
        face=z+d/2+.012
        count=3 if x<0 else 1
        for j in range(count):
            yy=.37+(j+.5)*h/count
            box(b,'Access_door',(x,yy,face),(w-.08,h/count-.048,.035),cabinet_grey)
            box(b,'Recessed_pull',(x+w*.33,yy+.08,face+.028),(.035,.15,.034),iron)
            for k in range(lod_pick(b,7,4,2)):
                box(b,'Vent_louvre',(x-.07,yy-.14+k*.044,face+.024),(w*.57,.021,.036),dark,.002)
        cylinder(b,'Fan_grille',(x,.36+h,z),.29,.046,'y',iron)
        if b.lod!='far':
            for k in range(7):
                off=(k-3)*.067
                box(b,'Fan_guard',(x,.40+h,z+off),(2*math.sqrt(.27**2-off**2),.012,.015),brown,.002)
    pipe(b,'Filter_downpipe',[(2.99,5.29,-1.52),(3.22,5.29,-1.52),(3.22,2.13,-1.55),(3.14,1.72,-1.60),(3.02,1.72,-1.67)],.116,brown,bend=.135)
    for y in (2.36,3.26,4.16,5.06):
        cylinder(b,'Filter_duct_clamp',(3.22,y,-1.55),.132,.055,'y',working)
    # Three exposed lines climb from the power rack, with individual unions and bridge clamps.
    for j in range(3):
        z=-2.10+j*.105
        y=2.29+j*.11
        start=(-3.58,1.99,z)
        cyl_at=(start[0],2.00,z)
        cylinder(b,'Gland_nut',cyl_at,.051,.069,'y',working,6)
        pipe(b,'Service_hardline',[start,(start[0],y,z),(-2.28+j*.17,y,z),(-2.28+j*.17,y,-1.77),(-2.28+j*.17,1.84,-1.77)],.031,satin,bend=.088)
        for xx in (-3.08,-2.43):
            cylinder(b,'Hardline_union',(xx,y,z),.051,.085,'x',working,6)
    box(b,'Cooler_distribution_block',(-2.11,1.78,-1.77),(.56,.13,.18),alloy)
    box(b,'Manifold_bracket',(-2.11,1.76,-1.93),(.48,.062,.24),iron)
    for xx in (-3.08,-2.43):
        base_y=1.99 if xx < -3 else .24
        box(b,'Pipe_bridge_column',(xx,(base_y+2.42)/2,-2.217),(.058,2.42-base_y,.060),alloy)
        box(b,'Pipe_bridge_foot',(xx,base_y,-2.217),(.18,.065,.19),iron)
        box(b,'Pipe_comb_base',(xx,2.154,-2.01),(.067,.043,.455),alloy)
        for j in range(3):
            zz=-2.10+j*.105
            yy=2.29+j*.11
            box(b,'Pipe_comb_finger',(xx,(2.174+yy-.073)/2,zz),(.047,yy-.073-2.174,.040),iron)
            box(b,'Union_seat',(xx,yy-.061,zz),(.064,.030,.079),alloy)
    gas_x=-1.93
    box(b,'Gas_console',(gas_x,1.09,-2.13),(1.32,1.40,.17),alloy)
    for x in (gas_x-.53,gas_x+.53):
        box(b,'Manifold_stand',(x,.42,-2.13),(.067,.44,.09))
    gases=[p for p in SPEC['ports'] if p['transport_class']=='gas']
    for i,p in enumerate(gases):
        start=port_back(p)
        gx=gas_x-.33+i*.64
        track_z=-2.87+.16*i
        # Service entries are on the front of the panel. Cross below it, then rise into the regulator.
        pipe(b,'Shield_supply_'+p['id'],[start,(start[0],start[1],track_z),(gx,start[1],track_z),(gx,.294,track_z),(gx,.294,-1.877),(gx,1.20,-1.877)],.036,satin,bend=.060)
        cylinder(b,'Regulator',(gx,1.25,-1.89),.091,.16,'z',working)
        gauge(b,'Cylinder_gauge',(gx,1.50,-1.90),'z',.109,m=iron,face=cabinet_grey)
        side=1 if i==0 else -1
        pipe(b,'Regulator_outlet',[(gx+side*.072,1.25,-1.88),(gx+side*.162,1.25,-1.88),(gx+side*.162,.99,-1.88),(gas_x-side*.070,.99,-1.88)],.021,working,bend=.039)
    box(b,'Gas_mixer',(gas_x,.99,-1.88),(.16,.165,.155),alloy)
    pipe(b,'Shield_mixed_hose',[(gas_x,.91,-1.87),(gas_x,.73,-1.87),(gas_x,.59,-1.65),(-1.04,.59,-1.65),(-.82,.80,-1.74),(-.82,3.55,-1.53),(-.82,3.85,-1.02),(-.86,3.96,-.51),(-.86,4.10,-.36)],.033,cable_black,bend=.16)
    cylinder(b,'Shield_inlet',(-.86,4.10,-.359),.047,.066,'z',working,8)
    # Cut blanks arrive on pallets. A finished smaller ring on the east table gives a scale comparison.
    for x,r in ((-3.29,.21),(3.14,.28)):
        for zz in (-.22,.22):
            box(b,'Stillaging_runner',(x,.85,zz),(.70,.095,.095),iron)
        box(b,'Substrate_carrier',(x,.931,0),(.76,.067,.66),brown)
        annulus(b,'Transfer_blank',(x,1.07,0),'y',r-.061,r,.21,working,n=lod_pick(b,48,28,16))

def controls(b):
    platform(b,'Pulpit',-.95,1.57,1.69,2.59,.68,brown,.088)
    for x in (-.83,1.44):
        for z in (1.80,2.48):
            box(b,'Pulpit_leg',(x,.43,z),(.094,.46,.094))
            box(b,'Pulpit_foot',(x,.233,z),(.23,.06,.22))
    handrail(b,'Accent_Control_front',[(-.92,2.58),(1.55,2.58),(1.55,1.71)],.68,.82,safety_yellow)
    handrail(b,'Accent_Control_back',[(-.92,1.70),(.10,1.70)],.68,.82,safety_yellow)
    for i in range(3):
        x=-1.62+i*.25
        top=.32+i*.122
        box(b,'Pulpit_step',(x,top-.045,2.14),(.275,.09,.87),brown)
        box(b,'Step_nosing',(x-.130,top+.003,2.14),(.028,.013,.86),working)
        for z in (1.72,2.56):
            b.beam('Step_stringer',(x-.134,top-.10,z),(x+.135,top+.027,z),.076,iron)
    for z in (1.72,2.56):
        for x,top in ((-1.73,.32),(-.96,.68)):
            shaft(b,'Accent_Control_stair_post',(x,top,z),(x,top+.82,z),.027,safety_yellow)
        shaft(b,'Accent_Control_stair_rail',(-1.73,1.14,z),(-.96,1.50,z),.027,safety_yellow)
    start_console=set(b.col.objects)
    box(b,'Operator_pedestal',(.36,1.02,1.76),(.29,.67,.27),iron)
    box(b,'Operator_box',(.36,1.44,1.76),(.64,.38,.31),cabinet_grey)
    box(b,'Monitor_bezel',(.30,1.51,1.926),(.40,.19,.025),iron)
    box(b,'Monitor_glass',(.30,1.51,1.944),(.33,.133,.014),dark)
    for j in range(6):
        cylinder(b,'Pendant_key',(.135+j*.082,1.335,1.94),.022,.027,'z',signal_red if j==5 else working,12)
    stack_light(b,'Machine_status',(.69,1.56,1.74),('amber','green'),.24)
    for j,w in enumerate((.182,.108,.152)):
        box(b,'Pendant_display_trace',(.249-(.182-w)/2,1.548-j*.029,1.953),(w,.009,.004),working,0)
    for x in (.504,.562):
        cylinder(b,'Selector_bezel',(x,1.51,1.931),.029,.041,'z',iron)
        box(b,'Selector_tab',(x,1.51,1.958),(.012,.041,.010),working)
    for ob in set(b.col.objects)-start_console:
        ob.location.x -= .99
    if b.lod=='near':
        for i in range(21):
            box(b,'Grip_strip',(-.87+i*.114,.685,2.14),(.015,.009,.79),iron,0)

def build(b):
    bed(b)
    moving(b,'ColumnCarriage',(-1.77,.69,-.59),lambda:carriage(b))
    moving(b,'BoomLift',(-1.77,4.06,-.12),lambda:boom(b))
    moving(b,'WireDrums',(reel_x,reel_y,-.93),lambda:drums(b))
    moving(b,'Positioner',(cx,cy,cz),lambda:blank(b))
    moving(b,'ExtractArm',(2.99,5.29,-1.52),lambda:extraction(b))
    overhead(b)
    screens(b)
    services(b)
    controls(b)

export_candidate(build,port_markers(),parents={'BoomLift':'ColumnCarriage','WireDrums':'BoomLift'})
