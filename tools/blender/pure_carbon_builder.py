"""Closed G2 carbon preparation: powered lift, mill, filter, weighed silo and receiver.
Godot metres. Static external machinery; no invented visible internal animation.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes
from curved_shapes import segments
from pressure_shapes import dished_vessel
from pipe_shapes import rounded_path as circular_path
from component_clearance import route_contacts

M={n:paint(n) for n in ['FineConcrete','ForgedIron','SatinSteel','CleanEnamel','SheetGrey','DarkAlloy','PolishedMetal','CoatedCabinet']}
ROLES={concrete.name:'FineConcrete',iron.name:'ForgedIron',stainless.name:'SatinSteel',blue.name:'CleanEnamel',cabinet_grey.name:'SheetGrey',dark.name:'ForgedIron'}
steel=stainless
sheet=mat('Source_sheet',(.4,.4,.4),.65,.6);ROLES[sheet.name]='SheetGrey'
alloy=mat('Source_alloy',(.2,.2,.2),.45,.8);ROLES[alloy.name]='DarkAlloy'
polish=mat('Source_polish',(.5,.5,.5),.2,.9);ROLES[polish.name]='PolishedMetal'
ROUTES={};BENDS=[]

def cyl(b,name,p,r,h,m=steel,axis='y'):
    return b.cyl(name,p,r,h,m,axis=axis,n=segments(r,b.lod,10))

def shell(b,name,x,z,rings,m=steel):
    n=segments(max(r for y,r in rings),b.lod,16)
    pts=[(x+r*math.cos(i*math.tau/n),y,z+r*math.sin(i*math.tau/n)) for y,r in rings for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]
    return surface(b,name,pts,faces,m,True)

def ring(b,name,p,r,m=polish):return annulus(b,name,p,'y',r-.015,r+.025,.055,m,n=segments(r,b.lod,12))

def route(b,name,pts,r=.075,m=steel,joins=()):
    bend=max(.18,r*2.6)
    for i in range(1,len(pts)-1):
        u,v,w=map(Vector,pts[i-1:i+2]);angle=(v-u).angle(w-v)
        if angle<1e-5:continue
        actual=min(bend*math.tan(angle/2),(v-u).length*.49,(w-v).length*.49)/math.tan(angle/2)
        assert actual>r*1.05,(name,'collapsed elbow',actual,r)
        BENDS.append(dict(route=name,centre_radius=actual,outer_radius=r))
    path=circular_path(pts,bend,lod_pick(b,7,4,2))
    ROUTES[name]={t:'Designed nozzle, branch, sleeve or support contact' for t in joins}
    return lean_tube(b,name,path,r,10,m)

def socket(b,name,p,axis,r,depth=.14,neck_center=None):
    """Hollow equipment neck and bolted ring; the process bore remains open."""
    annulus(b,name+'_neck',neck_center or p,axis,r-.012,r+.017,depth,steel,n=segments(r,b.lod,16))
    annulus(b,name+'_flange',p,axis,r-.012,r+.061,.045,polish,n=segments(r+.061,b.lod,16))
    bolt_circle(b,name+'_bolt',p,axis,r+.039,8,.012,.065,alloy)


def foot(b,name,x,z,top):
    plate(b,name+'_pad',(x,.36,z),(.34,.12,.34),iron)
    if top>.42:plate(b,name,(x,(top+.42)/2,z),(.11,top-.42,.11),alloy)
    if b.lod=='near':
        for dx in [-.11,.11]:cyl(b,name+'_anchor',(x+dx,.445,z),.024,.05,polish)

def motor(b,name,p,r=.22,length=.50,axis='x'):
    cyl(b,name,p,r,length,alloy,axis)
    direction=AXES[axis];c=Vector(p)
    for f in [-.5,.5]:b.cyl(name+'_end',tuple(c+direction*(length*f)),r*1.05,.055,steel,axis=axis,n=segments(r,b.lod,12))
    if b.lod!='far':
        for i in range(8):
            u,v=circle_frame(axis);offset=(u*math.cos(i*math.tau/8)+v*math.sin(i*math.tau/8))*r
            b.beam(name+'_fin',tuple(c+offset-direction*length*.36),tuple(c+offset+direction*length*.36),.022,alloy)
    plate(b,name+'_terminal',tuple(c+Vector((0,r+.055,0))),(.16,.12,.19),sheet)

def flexible(b,name,x,z,y0,y1,r):
    cyl(b,name,(x,(y0+y1)/2,z),r,y1-y0,cable_black)
    for y in [y0+.015,y1-.015]:ring(b,name+'_clamp',(x,y,z),r,polish)
    if b.lod!='far':
        for i in range(1,5):ring(b,name+'_fold',(x,y0+(y1-y0)*i/5,z),r+.003,alloy)

def foundations_and_mill(b):
    plate(b,'Concrete_slab',(0,.15,0),(5.6,.30,5.6),concrete)
    plate(b,'Mill_plinth',(-1.18,.46,0),(2.08,.32,2.08),concrete)
    for x in [-1.91,-.45]:
        for z in [-.70,.70]:
            plate(b,'Mill_isolator',(x,.67,z),(.32,.10,.30),cable_black)
            plate(b,'Mill_anchor',(x,.76,z),(.28,.10,.24),polish)
    cyl(b,'Mill_base',(-1.18,.97,0),.85,.34,alloy)
    shell(b,'Mill_body',-1.18,0,[(1.13,.84),(1.32,.92),(2.75,.92),(3.06,.74)],steel)
    for y,r in [(1.32,.93),(2.75,.93),(3.07,.75)]:ring(b,'Mill_joint',(-1.18,y,0),r)
    shell(b,'Classifier',-1.18,0,[(3.06,.74),(3.24,.80),(3.70,.80),(4.04,.63),(4.23,.34),(4.30,.26)],blue)
    ring(b,'Classifier_flange',(-1.18,3.23,0),.80)
    cyl(b,'Classifier_shaft_case',(-1.18,4.43,0),.17,.26,alloy)
    motor(b,'Classifier_drive',(-1.18,4.66,0),.21,.33,'y')
    # Actual maintenance door and latch on the front; enclosed rollers need no fake exposed gear.
    plate(b,'Mill_inspection_rim',(-1.18,2.03,.90),(.98,.94,.12),safety_yellow)
    plate(b,'Mill_inspection_door',(-1.18,2.03,.975),(.77,.71,.05),sheet)
    for x in [-1.48,-.88]:
        for y in [1.76,2.30]:cyl(b,'Door_bolt',(x,y,1.022),.025,.06,polish,'z')
    b.beam('Door_handle',(-1.05,1.94,1.05),(-1.05,2.16,1.05),.03,polish)
    # Three external load cylinders sit on their own tangential mill lugs.
    for angle in [math.pi/2,math.pi*7/6,math.pi*11/6]:
        x=-1.18+1.0*math.cos(angle);z=1.0*math.sin(angle)
        cyl(b,'Roller_load_cylinder',(x,1.68,z),.10,.72,alloy)
        cyl(b,'Roller_load_rod',(x,2.16,z),.045,.30,polish)
        plate(b,'Roller_load_lug',(x,2.31,z),(.23,.15,.23),iron)
        # Open-backed half-round yellow shields guard each loading rod.
        n=lod_pick(b,14,8,5);angles=[angle-math.pi/2+j*math.pi/n for j in range(n+1)]
        pts=[(x+.155*math.cos(t),y,z+.155*math.sin(t)) for y in [1.23,2.20] for t in angles]
        surface(b,'Roller_guard',pts,[(j,j+1,n+j+2,n+j+1) for j in range(n)],safety_yellow,True)
    motor(b,'Mill_motor',(-1.17,.91,1.63),.25,.64,'x')
    for x in [-1.38,-.96]:foot(b,'Motor_stand',x,1.63,.67)
    plate(b,'Drive_gearbox',(-1.18,.98,.98),(.54,.45,.62),alloy)
    plate(b,'Coupling_guard',(-1.18,.97,1.37),(.40,.40,.22),safety_yellow)

def receiving_and_lift(b):
    # Open receiving hopper: continuous sloped floor into the elevator boot.
    surface(b,'Intake_floor',[(-.30,.56,-3),(.30,.56,-3),(.30,.48,-2.2),(-.30,.48,-2.2)],[(0,1,2,3)],sheet)
    for x in [-.32,.32]:plate(b,'Intake_cheek',(x,.65,-2.70),(.04,.30,.60),sheet)
    port_fitting(b,'supply',own_body=True,width=.64,band_u=0)
    for x in [-.33,.33]:plate(b,'Elevator_boot',(x,.65,-2.21),(.04,.64,.64),sheet)
    plate(b,'Elevator_boot_floor',(0,.35,-2.21),(.66,.04,.64),sheet)
    plate(b,'Elevator_boot_back',(0,.65,-1.89),(.66,.64,.04),sheet)
    for x in [-.20,.20]:foot(b,'Elevator_foot',x,-2.21,.35)
    for x in [-.18,.18]:plate(b,'Bucket_leg',(x,2.30,-2.21),(.27,2.85,.35),sheet)
    for y in [1.15,2.10,3.15]:plate(b,'Elevator_splice',(0,y,-2.21),(.64,.10,.42),polish)
    plate(b,'Elevator_head',(0,4.00,-2.21),(.65,.66,.63),blue)
    motor(b,'Elevator_motor',(.54,3.88,-2.21),.17,.36,'x')
    plate(b,'Head_drive_mount',(.43,3.67,-2.21),(.53,.08,.43),alloy)
    # Gravity after elevation; raw bin is west of the elevator, behind the mill.
    route(b,'Elevator_discharge',[(-.28,4.05,-2.21),(-.62,4.05,-2.21),(-1.18,3.66,-2.21),(-1.18,3.40,-2.21)],.16,sheet,('Elevator_head','Raw_bin','Lift_discharge_socket','Bin_inlet_socket'))
    socket(b,'Lift_discharge_socket',(-.415,4.05,-2.21),'x',.16,.18)
    socket(b,'Bin_inlet_socket',(-1.18,3.48,-2.21),'y',.16,.18)
    shell(b,'Raw_bin',-1.18,-1.98,[(2.18,.16),(2.68,.48),(3.40,.48),(3.46,.06)],sheet)
    ring(b,'Raw_bin_rim',(-1.18,3.38,-1.98),.48)
    for x in [-1.74,-.62]:foot(b,'Raw_bin_leg',x,-1.98,2.73)
    plate(b,'Raw_bin_cross',(-1.18,2.73,-1.98),(1.28,.09,.15),alloy)
    cyl(b,'Raw_rotary_feeder',(-1.18,2.06,-1.98),.20,.40,alloy,'x')
    motor(b,'Raw_feeder_drive',(-1.57,2.06,-1.98),.12,.24,'x')
    route(b,'Raw_feed',[(-1.18,1.95,-1.98),(-1.18,1.63,-1.98),(-1.18,1.55,-1.55),(-1.18,1.55,-.85)],.135,sheet,('Raw_rotary_feeder','Mill_body','Feeder_outlet_socket','Mill_feed_socket'))
    socket(b,'Feeder_outlet_socket',(-1.18,1.85,-1.98),'y',.135,.22,(-1.18,1.92,-1.98))
    socket(b,'Mill_feed_socket',(-1.18,1.55,-1.03),'z',.135,.37)
    for y in [1.5,2.7]:
        plate(b,'Elevator_service_lid',(0,y,-2.405),(.38,.34,.035),alloy)

def silo_and_filter(b):
    # Product silo is weighed; independent tower carries the filter and fan.
    ob=shell(b,'Product_silo',1.35,.70,[(1.78,.15),(2.78,.83),(3.56,.83),(4.22,.83),(4.25,.83),(4.45,.60),(4.53,.15)],steel)
    ob.data.materials.append(blue)
    for face in ob.data.polygons:
        if 3.56 < sum(ob.data.vertices[i].co.z for i in face.vertices)/len(face.vertices) < 4.22:face.material_index=1
    for y in [2.79,4.25]:ring(b,'Silo_seam',(1.35,y,.70),.835)
    for angle in [math.pi/2,math.pi*7/6,math.pi*11/6]:
        x=1.35+.85*math.cos(angle);z=.70+.85*math.sin(angle)
        foot(b,'Silo_leg',x,z,2.75)
        plate(b,'Weigh_cell',(x,2.73,z),(.24,.13,.24),polish)
        plate(b,'Silo_mount',(x,2.83,z),(.27,.12,.27),alloy)
    flexible(b,'Silo_lower_sleeve',1.35,.70,1.52,1.78,.15)
    dished_vessel(b,surface,'Transmitter',(1.35,.97,.70),.34,.68,'y',steel,polish)
    cyl(b,'Dome_valve',(1.35,1.45,.70),.18,.15,alloy)
    plate(b,'Valve_actuator',(1.66,1.45,.70),(.27,.22,.24),blue)
    for dx,dz in [(-.27,-.18),(.27,-.18),(0,.30)]:foot(b,'Transmitter_leg',1.35+dx,.70+dz,.68)
    for x in [.32,2.45]:
        for z in [-.40,1.80]:foot(b,'Filter_column',x,z,7.2)
    for y in [4.75,7.16]:
        for z in [-.40,1.80]:plate(b,'Filter_cross',(1.385,y,z),(2.27,.14,.14),alloy)
        for x in [.32,2.45]:plate(b,'Filter_side',(x,y,.70),(.14,.14,2.34),alloy)
    # Bracing across east and back tower faces stays outside weighed silo.
    b.beam('Filter_brace',(2.45,.50,-.40),(2.45,4.75,1.80),.07,alloy)
    b.beam('Filter_brace',(2.45,4.75,1.80),(2.45,7.16,-.40),.07,alloy)
    plate(b,'Filter_housing',(1.35,6.42,.70),(1.30,1.44,1.30),sheet)
    shell(b,'Filter_hopper',1.35,.70,[(5.03,.13),(5.70,.64)],steel)
    plate(b,'Filter_top',(1.35,7.18,.70),(1.46,.10,1.46),blue)
    for x in [.89,1.81]:
        plate(b,'Filter_hanger',(x,7.14,.70),(.13,.13,2.20),alloy)
    plate(b,'Filter_access',(1.35,6.43,1.372),(.99,1.11,.05),blue)
    plate(b,'Filter_pressure_warning',(1.35,6.35,1.405),(.60,.34,.015),safety_yellow)
    if b.lod!='far':
        for x in [.87,1.83]:
            for y in [6.03,6.81]:plate(b,'Filter_latch',(x,y,1.41),(.10,.15,.045),polish)
    cyl(b,'Filter_airlock',(1.35,4.95,.70),.16,.37,alloy,'x')
    flexible(b,'Silo_upper_sleeve',1.35,.70,4.53,4.80,.15)
    motor(b,'Airlock_drive',(1.66,4.95,.70),.11,.22,'x')
    # Filter pulse receiver is supported on the lid, with real delivery headers.
    dished_vessel(b,surface,'Pulse_receiver',(1.35,7.66,.70),.25,1.02,'x',steel,polish)
    for x in [1.03,1.67]:plate(b,'Receiver_saddle',(x,7.35,.70),(.16,.27,.28),alloy)
    for x in [1.01,1.35,1.69]:
        route(b,'Pulse_jet_'+str(x),[(x,7.65,.93),(x,7.65,1.10),(x,7.20,1.10)],.024,polish,('Pulse_receiver','Filter_top','Filter_housing'))
    # Fan clean-side inlet leaves the north filter face; motor has a supported bed.
    cyl(b,'System_fan',(1.35,6.40,-.27),.40,.43,alloy,'z')
    cyl(b,'Fan_inlet',(1.35,6.40,-.035),.22,.20,steel,'z')
    motor(b,'Fan_motor',(1.35,6.40,-.75),.21,.42,'z')
    plate(b,'Fan_guard',(1.35,6.40,-.53),(.24,.25,.12),safety_yellow)
    plate(b,'Fan_motor_foot',(1.35,6.14,-.75),(.34,.12,.31),alloy)
    plate(b,'Fan_bed',(1.35,6.03,-.57),(1.16,.14,1.02),alloy)
    for x in [.85,1.85]:b.beam('Fan_bracket',(x,5.40,-.40),(x,6.03,-1.02),.08,alloy)
    # Closed circuit: fines into collector; clean sweep returned to mill below table.
    route(b,'Fines_duct',[(-.66,3.87,0),(.02,3.87,0),(.02,6.35,0),(.02,6.35,.70),(.73,6.35,.70)],.20,steel,('Classifier','Filter_housing','Fines_support','Classifier_socket','Filter_inlet_socket'))
    socket(b,'Classifier_socket',(-.34,3.87,0),'x',.20,.44,(-.54,3.87,0))
    socket(b,'Filter_inlet_socket',(.59,6.35,.70),'x',.20,.31)
    route(b,'Sweep_recycle',[(1.64,6.4,-.27),(2.02,6.4,-.27),(2.02,6.4,-1.12),(2.62,6.4,-1.12),(2.62,1.18,-1.12),(-1.18,1.18,-1.12),(-1.18,1.18,-.78)],.13,steel,('System_fan','Mill_body','Mill_base','Mill_joint','Sweep_heater','Heater_rib','Recycle_support','Sweep_support'))
    plate(b,'Sweep_heater',(.90,1.18,-1.12),(.75,.48,.48),sheet)
    plate(b,'Heater_hot_warning',(.90,1.18,-.862),(.60,.35,.025),safety_yellow)
    if b.lod=='near':
        for x in [.62,.74,.86,.98,1.10]:plate(b,'Heater_rib',(x,1.18,-1.12),(.025,.51,.51),alloy)
    foot(b,'Recycle_support',2.62,-1.12,1.03)

def output_and_controls(b):
    # The pressure conveying circuit terminates inside this plant. A vented receiver
    # isolates it from G1's ambient carbon outlet; an enclosed metering screw feeds the dock.
    dished_vessel(b,surface,'Outlet_receiver',(0,2.16,2.24),.25,.65,'y',steel,polish)
    cyl(b,'Outlet_airlock',(0,1.68,2.24),.15,.32,alloy,'x')
    flexible(b,'Outlet_sleeve',0,2.24,1.34,1.55,.09)
    route(b,'Injection_line',[(1.05,.75,.70),(.52,.75,.70),(.52,.75,1.50),(.52,2.26,1.50),(.52,2.26,2.24),(.23,2.26,2.24)],.055,polish,('Transmitter','Outlet_receiver','Injection_support'))
    route(b,'Receiver_vent',[(0,2.58,2.24),(0,3.03,2.24),(2.66,3.03,2.24),(2.66,5.78,2.24),(1.35,5.78,2.24),(1.35,5.78,1.33)],.055,steel,('Outlet_receiver','Filter_housing','Vent_support'))
    # Covered transition has an open south bore aligned to the 1.2 m chute floor.
    for y in [1.18,1.40]:plate(b,'Outlet_chute',(0,y,2.44),(.25,.04,.52),alloy)
    for x in [-.115,.115]:plate(b,'Outlet_chute',(x,1.29,2.44),(.04,.22,.52),alloy)
    plate(b,'Outlet_drive',(0,1.20,2.06),(.27,.26,.20),alloy)
    motor(b,'Outlet_motor',(.29,1.20,2.06),.11,.24,'x')
    for x in [-.36,.36]:foot(b,'Receiver_support',x,2.24,1.98)
    plate(b,'Receiver_cross',(0,1.77,2.24),(.84,.11,.16),alloy)
    foot(b,'Injection_support',.52,1.50,.51)
    # Nitrogen arrives at an actual gas socket, rather than decorative infinite bottles.
    plate(b,'Nitrogen_panel',(1.91,1.23,-2.43),(.73,1.14,.18),sheet)
    plate(b,'Nitrogen_warning',(1.91,1.70,-2.327),(.51,.16,.025),safety_yellow)
    for x in [1.55,2.30]:foot(b,'Nitrogen_rack',x,-2.43,.71)
    route(b,'Nitrogen_supply',[port_back('nitrogen_in'),(2,.45,-2.23),(2,1.13,-2.23)],.035,polish,('Nitrogen_panel','Regulator'))
    cyl(b,'Regulator',(2,1.20,-2.23),.09,.19,alloy)
    gauge(b,'Nitrogen_gauge',(1.76,1.55,-2.27),'z',.08,.10,polish,polish)
    route(b,'Blanket_header',[(2,1.29,-2.23),(2,1.90,-2.23),(2.87,1.90,-2.23),(2.87,1.90,-.40),(2.87,7.66,-.40),(2.20,7.66,-.40),(2.20,7.66,.70),(1.97,7.66,.70)],.03,polish,('Regulator','Pulse_receiver','Transmitter_gas','Silo_blanket','Nitrogen_support'))
    route(b,'Transmitter_gas',[(2.87,2.25,-.40),(2.87,2.25,2.04),(1.9,1.9,2.04),(1.9,1.1,2.04),(1.9,1.1,1.06),(1.55,1.1,.96)],.024,cable_black,('Blanket_header','Transmitter'))
    route(b,'Silo_blanket',[(2.87,4.3,-.40),(2.87,4.3,-.78),(1.35,4.3,-.78),(1.35,4.3,-.02)],.025,cable_black,('Blanket_header','Product_silo','Silo_seam'))
    # Controls remain reachable from the west-front service aisle.
    plate(b,'Control_cabinet',(-2.18,1.28,2.08),(.68,1.52,.52),cabinet_grey)
    for x in [-2.39,-1.97]:foot(b,'Cabinet_foot',x,2.08,.53)
    plate(b,'Control_screen',(-2.18,1.60,2.352),(.41,.25,.025),cable_black)
    plate(b,'Readout',(-2.18,1.60,2.368),(.29,.08,.008),beacon_green)
    for x in [-2.33,-2.03]:cyl(b,'Control_button',(x,1.30,2.37),.035,.03,polish,'z')
    route(b,'Power_conduit',[port_back('electricity_in'),(-2.59,1.05,2),(-2.51,1.05,2.08)],.03,cable_black,('Control_cabinet',))
    cyl(b,'Beacon_stem',(-2.18,2.18,2.08),.025,.27,alloy)
    for i,m in enumerate([beacon_green,beacon_amber,beacon_red]):cyl(b,'Beacon',(-2.18,2.35+i*.10,2.08),.064,.087,m)

def build(b):
    ROUTES.clear();BENDS.clear()
    foundations_and_mill(b);receiving_and_lift(b);silo_and_filter(b);output_and_controls(b)
    # Pipe hangers are tied to the independent frame, never the weighed silo.
    for y in [2.20,4.20,6.20]:b.beam('Nitrogen_support',(2.45,y,-.40),(2.87,y,-.40),.045,alloy)
    plate(b,'Nitrogen_support_post',(2.45,7.42,-.40),(.065,.56,.065),alloy)
    b.beam('Nitrogen_support',(2.45,7.66,-.40),(2.87,7.66,-.40),.04,alloy)
    for y in [3.0,5.40]:b.beam('Sweep_support',(2.45,y,-.40),(2.62,y,-1.12),.06,alloy)
    b.beam('Fines_support',(.32,5.30,-.40),(.02,5.30,0),.07,alloy)
    for y in [4.0,5.10]:b.beam('Vent_support',(2.45,y,1.80),(2.66,y,2.24),.055,alloy)
    # Explicit accessible removal method: filter cartridges lift vertically through
    # hinged lid using maintenance hoist; no unreachable decorative ladder rails.
    for x in [.81,1.89]:annulus(b,'Filter_lifting_eye',(x,7.40,.25),'z',.07,.12,.065,polish,n=lod_pick(b,20,12,8))
    audit=route_contacts(b.col.objects,ROUTES)
    Path(a.output,'carbon_feeder_g2-contacts-'+b.lod+'.json').write_text(json.dumps(audit,indent=2)+'\n')
    assert not audit['unexpected'],audit['unexpected']
    # Every new neck must actually touch its equipment shell and surround the line.
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    def objects_named(prefix):return [ob for ob in b.col.objects if ob.name.split('.')[0]==prefix]
    def tree(ob):return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[list(p.vertices) for p in ob.data.polygons])
    joints=[]
    for neck,owner,line in [('Lift_discharge_socket','Elevator_head','Elevator_discharge'),('Bin_inlet_socket','Raw_bin','Elevator_discharge'),('Feeder_outlet_socket','Raw_rotary_feeder','Raw_feed'),('Mill_feed_socket','Mill_body','Raw_feed'),('Classifier_socket','Classifier','Fines_duct'),('Filter_inlet_socket','Filter_housing','Fines_duct')]:
        sleeve=objects_named(neck+'_neck')[0];vessel=objects_named(owner)[0]
        attached=bool(tree(sleeve).overlap(tree(vessel)))
        joints.append(dict(neck=neck,equipment=owner,line=line,shell_contact=attached))
        assert attached,(neck,'neck does not meet equipment',b.lod)
    Path(a.output,'carbon_feeder_g2-joints-'+b.lod+'.json').write_text(json.dumps(joints,indent=2)+'\n')

    Path(a.output,'carbon_feeder_g2-bends-'+b.lod+'.json').write_text(json.dumps(BENDS,indent=2)+'\n')
    # Fit before finish pass so the visible chute and utility bodies share material roles.
    for p in SPEC['ports']:port_fitting(b,p)
    from carbon_finishes import _guarded_apply
    def choose(ob,old):return ROLES.get(old.name)
    _guarded_apply(b,project,a.output,SPEC['id'],4,choose)

export_candidate(build,port_markers())
