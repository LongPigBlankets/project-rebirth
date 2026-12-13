"""Owner enlarged TL5+ generator packages: paired machines within10x8m.
One west drive dock, enclosed bevel distribution and two coherent service circuits.
"""
from pathlib import Path
import sys, math
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/generator_advanced_builder.py').read_text().split('\nexport_candidate(')[0],'generator_advanced_helpers','exec'))
from mathutils import Matrix
SX=1.25 if G6 else 1.5
ROW=1.55
DECK=.45 if G6 else .30
ROUTE_LOG=[]
BODY_LENGTH=6.8 if G6 else 5.4
BODY_START=-3.45
BODY_END=BODY_START+BODY_LENGTH


def machine_x(x):
    """Extend the actual working casing/rotor, preserving compact end hardware."""
    lo=X0*SX;hi=X1*SX
    if x<lo:return BODY_START+x-lo
    if x<=hi:return BODY_START+(x-lo)*BODY_LENGTH/(hi-lo)
    return BODY_END+(x-hi)*(.485 if G6 else 1.)


original_arc_shell=arc_shell
def arc_shell(b,name,x0,x1,r0,r1,a0,a1,material):
    if name=='PowerRed_CurvedPanel':
        a0,a1=(-.82,.82) if G6 else (-.85,.85)
    return original_arc_shell(b,name,x0,x1,r0,r1,a0,a1,material)


def translated_parts(b,fn,label,offset=(0,0,0),sx=1,sz=1):
    before=set(b.col.objects);prior=dict(PIVOTS);fn()
    matrix=Matrix.Translation(Vector(xyz(offset)))@Matrix.Diagonal((sx,sz,1,1))
    for ob in set(b.col.objects)-before:
        ob.matrix_world=matrix@ob.matrix_world
        if ob.type=='MESH':
            inverse=ob.matrix_world.inverted()
            for vertex in ob.data.vertices:
                world=ob.matrix_world@vertex.co;world.x=machine_x(world.x)
                vertex.co=inverse@world
        ob.name=label+'_'+ob.name
        group=ob.get('assembly')
        if group and group!='Static':ob['assembly']=group+label
    for group,pivot in list(PIVOTS.items()):
        if group not in prior or any(o.get('assembly')==group+label for o in set(b.col.objects)-before):
            PIVOTS[group+label]=(machine_x(pivot[0]*sx+offset[0]),pivot[1]+offset[1],pivot[2]*sz+offset[2]);PIVOTS.pop(group,None)


def routed(b,name,points,r=.035,material=SILVER,bend=.10):
    points=[tuple(p) for p in points]
    pipe(b,name,points,r,material,bend=bend)
    if b.lod=='near':ROUTE_LOG.append({'name':name,'points':points,'radius':r})


def lift_eye(b,name,x,y,z,axis='z'):
    b.box(name+'_boss',(x,y-.075,z),(.16,.12,.12),SILVER)
    annulus(b,name+'_eye',(x,y+.025,z),axis,.055,.095,.045,SILVER,n=lod_pick(b,24,16,10))


def machine_row(b,label,sign):
    z=sign*ROW
    # Mirror all side attachments OUTWARD, leaving the common service aisle clear.
    mirror=sign if G6 else -sign
    translated_parts(b,lambda:main_machine(b),label,(0,0,z),SX,mirror)
    x0=BODY_START;x1=BODY_END
    for x in (x0+.35,x1-.35):
        for side in (-1,1):
            zz=z+side*R*.58;y=AXIS+R*.81
            lift_eye(b,label+'_LiftingPoint',x,y,zz)
    # Maintainable seams and bolted jacket/manifold details, not extra open ventilation.
    for x in (x0+.12,x1-.12):
        annulus(b,label+'_CasingJoint',(x,AXIS,z),'x',R+.020,R+.038,.055,SILVER,n=lod_pick(b,48,32,20))
    for side in (-1,1):
        angle=side*1.35
        yy=AXIS+(R+.025)*math.cos(angle);zz=z+(R+.025)*math.sin(angle)
        b.box(label+'_PanelLatchRail',((x0+x1)/2,yy,zz),(x1-x0-.32,.032,.032),SILVER)
        for x in (x0+.37,x1-.37):
            b.box(label+'_PanelLatch',(x,yy-.025,zz),(.10,.08,.035),DARK)
    # Axial protected line from distribution gearbox to original shaft overlap.
    left=-3.88;right=x0-.10
    shaft_start=-4.10
    moving(b,'Coupling'+label,((shaft_start+right)/2,AXIS,z),lambda:cyl(b,label+'_CouplingShaft',((shaft_start+right)/2,AXIS,z),.10,right-shaft_start+.035,SILVER,'x'))
    bearing=right-.05
    guard_end=bearing-.085
    annulus(b,label+'_NeutralGuard',((left+guard_end)/2,AXIS,z),'x',.18,.22,guard_end-left,SILVER)
    annulus(b,label+'_GuardSplit',(left+.06,AXIS,z),'x',.165,.235,.07,DARK)
    # Bearing housing closes the other end; a second seam ring would hit its pedestal.
    # Bearing pedestal reaches solid end housing, clear of protective tube.
    support_pad(b,label+'_InputBearing',right-.05,z,.32,.54,.12)
    b.box(label+'_InputBearingStem',(right-.05,.50,z),(.12,.72,.24),DARK)
    annulus(b,label+'_InputBearingHousing',(right-.05,AXIS,z),'x',.105,.255,.15,SILVER)
    # Functional local condition monitoring on outboard side.
    noz=z+sign*(R+.06)
    cyl(b,label+'_TemperaturePocket',(x1-.20,1.10,noz),.055,.14,SILVER,'z')
    gauge(b,label+'_JacketTemperature',(x1-.20,1.10,noz+sign*.11),'z' if sign>0 else '-z',r=.065,stem=.10)


def bevel_distribution(b):
    # The long enclosed transverse shaft has three supported bevel stations.
    for zz in (-ROW,-1.0,ROW):
        support_pad(b,'Distribution',-4.25,zz,.90,.74,.16)
        b.box('Distribution_bed',(-4.25,.445,zz),(.62,.55,.55),DARK)
    # Main transverse gearbox is a real enclosure around the shaft; no exposed gears.
    b.box('Distribution_mainCase',(-4.25,1.05,0),(.62,.68,3.70),CASE,bevel=.025)
    b.box('Distribution_upperCover',(-4.25,1.405,0),(.68,.075,3.77),RED)
    moving(b,'DistributionShaft',(-4.25,AXIS,0),lambda:cyl(b,'Distribution_crossShaft',(-4.25,AXIS,0),.115,3.65,SILVER,'z'))
    for zz in (-ROW,ROW):
        annulus(b,'Distribution_outputBearing',(-3.905,AXIS,zz),'x',.11,.29,.13,SILVER)
        b.box('Distribution_outputInspection',(-4.25,1.15,zz),(.66,.35,.42),CASE)
        if b.lod=='near':
            for xx in (-4.49,-4.01):
                for z in (zz-.21,zz+.21):cyl(b,'Distribution_coverBolt',(xx,1.46,z),.022,.028,SILVER)
    start=port_back('mechanical_in')[0];end=-4.60;zz=-1.0
    shaft_end=-4.40
    moving(b,'DriveInput',((start+shaft_end)/2,AXIS,zz),lambda:cyl(b,'DriveInput_shaft',((start+shaft_end)/2,AXIS,zz),.11,shaft_end-start+.04,SILVER,'x'))
    bearing=start+.15
    for ga,gb in ((start,bearing-.08),(bearing+.08,end)):
        if gb<=ga:continue
        annulus(b,'DriveInput_guard',((ga+gb)/2,AXIS,zz),'x',.19,.235,gb-ga,SILVER)
    annulus(b,'DriveInput_caseNeck',(-4.59,AXIS,zz),'x',.115,.28,.15,SILVER)
    support_pad(b,'DriveInput',start+.15,zz,.30,.50,.12)
    b.box('DriveInput_pedestal',(start+.15,.49,zz),(.12,.70,.25),DARK)
    annulus(b,'DriveInput_bearing',(start+.15,AXIS,zz),'x',.12,.26,.16,SILVER)
    # Editable enclosed bevel gear envelopes: three90-degree meshes, no exposed drive.
    # These simplify the gear blanks, not a rated tooth/contact simulation.
    def bevel_blank(name,c,axis,depth,r0,r1):
        n=lod_pick(b,40,24,16);u,v=circle_frame(axis);ax=AXES[axis];cc=Vector(c);verts=[]
        for t,r in ((-depth/2,r0),(depth/2,r1)):
            verts.extend(tuple(cc+ax*t+(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))*r) for i in range(n))
        faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(n+i for i in range(n))]
        surface(b,name,verts,faces,SILVER,True)
    for zstation,direction in ((-1.0,-1),(-ROW,1),(ROW,1)):
        bevel_blank('Internal_DistributorBevel',(-4.25,AXIS,zstation+.13),'z',.14,.22,.15)
        bevel_blank('Internal_AxialBevel',(-4.25+direction*.17,AXIS,zstation),'x',.14,.15,.22)
    # Closed oil reservoir, twin filters, small driven pump and true return/supply runs.
    ox=-2.42;oz=3.12
    support_pad(b,'GearOil',ox,oz,.90,.85,.12)
    b.box('GearOil_reservoir',(ox,.50,oz),(.78,.70,.65),CASE)
    b.box('GearOil_lid',(ox,.88,oz),(.84,.06,.71),RED)
    # A guarded level gauge communicates actual oil level, connected at both ends.
    for y in (.40,.78):
        cyl(b,'Accent_OilLevel_connection',(ox,y,oz+.36),.045,.14,SILVER,'z')
        cyl(b,'Accent_OilLevel_end',(ox,y,oz+.43),.065,.06,SILVER)
    cyl(b,'Accent_OilLevel_glass',(ox,.59,oz+.43),.040,.38,glass)
    cyl(b,'Accent_OilLevel_oil',(ox,.50,oz+.43),.025,.18,RED)
    for dx in (-.085,.085):
        b.box('Accent_OilLevel_guard',(ox+dx,.59,oz+.43),(.025,.44,.05),SILVER)
    for y in (.37,.81):
        b.box('Accent_OilLevel_bridge',(ox,y,oz+.43),(.195,.025,.05),SILVER)
    for xx in (ox-.21,ox+.21):
        cyl(b,'GearOil_filter',(xx,1.12,oz),.10,.43,SILVER)
        cyl(b,'GearOil_filterCap',(xx,1.35,oz),.11,.035,DARK)
    b.box('GearOil_pump',(ox,.99,oz-.27),(.22,.18,.20),DARK)
    routed(b,'GearOil_reservoirSuction',[(ox,.80,oz-.27),(ox,.91,oz-.27)],.025,bend=.06)
    routed(b,'GearOil_pumpToFilterA',[(ox-.11,.99,oz-.27),(ox-.21,.99,oz-.27),(ox-.21,.99,oz)],.025,bend=.06)
    routed(b,'GearOil_filterTransfer',[(ox-.21,1.34,oz),(ox-.21,1.50,oz),(ox+.21,1.50,oz),(ox+.21,1.34,oz)],.025,bend=.07)
    routed(b,'GearOil_supply',[(ox+.21,.93,oz),(ox+.21,.93,2.62),(-4.25,.93,2.62),(-4.25,.93,1.82)],.025,bend=.10)
    routed(b,'GearOil_return',[(-4.44,.85,1.82),(-4.44,.85,2.84),(ox-.35,.85,2.84),(ox-.35,.55,2.84)],.03,bend=.10)
    gauge(b,'GearOil_pressure',(ox+.21,1.43,oz+.32),'z',r=.075,stem=.12)
    routed(b,'GearOil_gaugeSense',[(ox+.21,.93,oz),(ox+.21,.93,oz+.20),(ox+.21,1.43,oz+.20)],.016,bend=.06)
    b.box('GearOil_gaugeBracket',(ox+.21,1.12,oz+.28),(.04,.50,.04),DARK)
    for zz in (2.1,2.6):
        support_pad(b,'GearOil_pipeStand',-4.32,zz,.24,.25,.08)
        b.box('GearOil_pipePost',(-4.32,.50,zz),(.035,.84,.035),DARK)
        for y in (.815,.895):b.box('GearOil_pipeCrossbar',(-4.32,y,zz),(.35,.035,.045),SILVER)


def fan_on_bank(b,label,x,z,sign,r):
    y=1.25
    annulus(b,label+'_FanShroud',(x,y,z),'z',r,r+.05,.18,CASE,n=lod_pick(b,40,28,18))
    annulus(b,'Accent_AccessNosings_FanRim'+label,(x,y,z+sign*.105),'z',r+.025,r+.075,.04,safety_yellow,n=lod_pick(b,40,28,18))
    def rotors():
        cyl(b,label+'_FanHub',(x,y,z),.08,.08,SILVER,'z')
        for i in range(8):
            t=i*math.tau/8
            b.beam(label+'_FanBlade',(x+.10*math.cos(t),y+.10*math.sin(t),z),(x+r*.85*math.cos(t+.23),y+r*.85*math.sin(t+.23),z),.075,DARK)
    moving(b,'Cooler'+label[0],(0,y,z),rotors)
    front=z+sign*.11
    for rr in (.35,.65,.95):annulus(b,label+'_FanGuard',(x,y,front),'z',r*rr-.009,r*rr+.009,.016,DARK,n=lod_pick(b,40,24,16))
    for i in range(lod_pick(b,14,10,8)):
        t=i*math.tau/lod_pick(b,14,10,8)
        b.beam(label+'_GuardWire',(x,y,front),(x+r*math.cos(t),y+r*math.sin(t),front),.012,DARK)
    for dx in (-(r+.025),r+.025):b.box(label+'_FanMount',(x+dx,y,z-sign*.10),(.04,.12,.16),CASE)


def cooling_row(b,label,sign):
    z=sign*3.25;cx=.05;width=2.85 if G6 else 2.05
    support_pad(b,label+'_Radiator',cx,z,width+.15,.75,.12)
    for x in (cx-width/2+.12,cx+width/2-.12):
        for zz in (z-.23,z+.23):b.box(label+'_RadiatorFoot',(x,.245,zz),(.12,.20,.12),DARK)
    for y,h,m in ((.44,.20,CASE),(1.85,.16,RED)):
        b.box(label+'_RadiatorHeader',(cx,y,z),(width,h,.62),m)
    for x in (cx-width/2+.04,cx+width/2-.04):b.box(label+'_RadiatorSide',(x,1.13,z),(.08,1.35,.62),CASE)
    for i in range(lod_pick(b,40,24,14)):
        x=cx-width/2+.08+(width-.16)*i/(lod_pick(b,40,24,14)-1)
        b.box(label+'_RadiatorFin',(x,1.12,z),(.015,1.2,.52),DARK,bevel=0)
    b.box(label+'_FanCrossmember',(cx,1.25,z+sign*.31),(width,.10,.10),SILVER)
    fans=(-.67,.77) if G6 else (.05,)
    for i,x in enumerate(fans):fan_on_bank(b,label+str(i),x,z+sign*.42,sign,.55 if G6 else .61)
    # Three visible service cassette divisions in G6.
    if G6:
        for x in (-.43,.53):b.box(label+'_RadiatorCassetteJoin',(x,1.12,z),(.035,1.39,.65),SILVER)
    px=2.0;pz=sign*3.30;vol=pz-sign*.22
    support_pad(b,label+'_Pump',px,pz,.55,.80,.12)
    cyl(b,label+'_PumpMotor',(px,.40,pz),.18,.35,DARK,'z')
    cyl(b,label+'_PumpVolute',(px,.40,vol),.21,.16,SILVER,'z')
    b.box(label+'_MotorFoot',(px,.205,pz),(.26,.12,.30),DARK)
    b.box(label+'_VoluteFoot',(px,.18,vol),(.22,.08,.18),SILVER)
    sx=px-.35;face=vol-sign*.08;approach=face-sign*.25
    routed(b,label+'_CoolantSuction',[(cx+width/2-.03,.40,z),(sx,.40,z),(sx,.40,approach),(px,.40,approach),(px,.40,face)],.045,bend=.08)
    # Each circuit has explicit case normal nozzles; no pipe goes through the main rotor chamber.
    rowz=sign*ROW;xhot=-.85;xcold=.10
    hotz=rowz+sign*math.sqrt(R*R-.35*.35);coldz=rowz+sign*math.sqrt(R*R-.20*.20)
    for xx,yy,zz in ((xhot,1.40,hotz),(xcold,.85,coldz)):
        cyl(b,label+'_JacketNozzle',(xx,yy,zz+sign*.03),.075,.16,SILVER,'z')
        annulus(b,label+'_JacketUnion',(xx,yy,zz+sign*.11),'z',.04,.10,.05,SILVER)
    headerx=xhot if G6 else -.70
    hotpoints=[(xhot,1.40,hotz+sign*.10),(xhot,1.40,sign*2.70)]
    if headerx!=xhot:hotpoints.append((headerx,1.40,sign*2.70))
    hotpoints.extend([(headerx,1.78,sign*2.70),(headerx,1.78,z)])
    routed(b,label+'_CoolantHot',hotpoints,.045,bend=.12)
    routed(b,label+'_CoolantCold',[(px,.61,vol),(px,.85,vol),(px,.85,sign*2.72),(xcold,.85,sign*2.72),(xcold,.85,coldz+sign*.10)],.045,bend=.10)
    vx=2.70;vz=sign*3.12
    support_pad(b,label+'_Expansion',vx,vz,.36,.36,.10)
    cyl(b,label+'_ExpansionStand',(vx,.31,vz),.04,.42,DARK)
    cyl(b,label+'_ExpansionVessel',(vx,1.0,vz),.18,.98,SILVER)
    cyl(b,label+'_ExpansionCap',(vx,1.51,vz),.07,.04,DARK)
    routed(b,label+'_ExpansionTee',[(vx,.52,vz),(vx,.25,vz),(vx,.25,face),(px,.25,face),(px,.40,face)],.025,bend=.07)
    gauge(b,label+'_CoolantGauge',(px,1.16,pz+sign*.35),'z' if sign>0 else '-z',r=.075,stem=.12)
    support_pad(b,label+'_GaugeBase',px,pz+sign*.30,.18,.18,.10)
    b.box(label+'_GaugeSupport',(px,.66,pz+sign*.30),(.04,1.08,.04),DARK)
    routed(b,label+'_GaugeSense',[(px,.85,vol),(px+.25,.85,vol),(px+.25,.85,pz+sign*.23),(px+.25,1.16,pz+sign*.23),(px,1.16,pz+sign*.23)],.016,bend=.07)
    # Low outboard impact guard protects the fan faces without crossing service aisles.
    rails(b,label+'_CoolerProtection',[(cx-width/2,sign*3.88),(cx,sign*3.88),(cx+width/2,sign*3.88)],0)
    for xx in (cx-width/2,cx,cx+width/2):support_pad(b,label+'_CoolerGuard',xx,sign*3.88,.16,.16,.055)


def controls_row(b,label,sign):
    x=3.50;z=sign*2.98;w=.84;h=3.0 if G6 else 2.8
    support_pad(b,label+'_Cabinet',x,z,.94,.85,.10)
    b.box(label+'_CabinetBody',(x,.10+h/2,z),(w,h,.72),CASE)
    face=x+w/2+.025
    # Divided flush doors with service hinges, closed lower power electronics ventilation.
    for y,hh in ((.57,.74),(1.68,1.34),(h-.10,.25)):
        b.box(label+'_CabinetDoor',(face,y,z),(.03,hh,.65),CASE)
        for zz in (z-.30,z+.30):b.box(label+'_CabinetDoorSeam',(face+.018,y,zz),(.008,hh,.008),DARK,bevel=0)
    b.box('Accent_LocalStatus_'+label,(face+.025,h-.08,z),(.025,.045,.60),led_teal)
    b.box(label+'_LocalControls',(face+.028,1.43,z),(.035,.40,.40),DARK)
    for zz in (z-.12,z,z+.12):cyl(b,label+'_ControlButton',(face+.055,1.45,zz),.025,.03,led_teal if zz==z else safety_yellow,'x')
    b.box(label+'_ControlHandle',(face+.05,1.10,z-.25),(.06,.20,.03),DARK)
    for i in range(lod_pick(b,13,8,5)):b.box(label+'_PowerCoolingLouvre',(face+.025,.30+i*.035,z),(.035,.013,.56),DARK,bevel=0)
    for y in (.80,2.30):b.box(label+'_DoorHinge',(face+.012,y,z+.33),(.06,.12,.035),SILVER)
    if not G6:
        cyl(b,label+'_BeaconPole',(x,3.02,z),.025,.24,DARK)
        cyl(b,'Accent_LocalStatus_Beacon'+label,(x,3.20,z),.065,.18,led_teal)
        cyl(b,label+'_BeaconCap',(x,3.30,z),.07,.025,DARK)
    rowz=sign*ROW
    # Terminal box is on the OUTBOARD side. Route outside shell, then round its east end.
    tx=machine_x(CX*SX);tz=rowz+sign*(.91 if G6 else .76)
    outz=sign*2.59 if G6 else rowz+sign*.98
    routed(b,label+'_ContainedPowerBus',[(tx,1.05,tz+sign*.11),(tx,1.05,outz),(3.05,1.05,outz),(3.05,1.05,z),(3.08,1.05,z)],.065,DARK,bend=.08)
    if G6:
        # Separate low-power field lead reaches the stationary exciter, above the fill circuit.
        ex=machine_x(1.35*SX)
        routed(b,label+'_ExciterField',[(ex,1.05,rowz+sign*.40),(ex,1.05,rowz+sign*.51),(3.98,1.05,rowz+sign*.51),(3.98,1.05,z),(3.90,1.05,z)],.035,DARK,bend=.05)
    routed(b,'Accent_ControlCable_'+label,[(face+.03,1.19,z+.28),(face+.03,.25,z+.28),(x,.25,z+.28)],.024,cable_black,bend=.07)


def common_service(b):
    # A continuous clear .90m aisle between machine shells; outer rails are outside it.
    x0=-1.95;x1=2.20;z0=-.56;z1=.56
    deck(b,'CentralService',x0,x1,z0,z1,DECK)
    for zz in (-.53,.53):
        rails(b,'CentralServiceRail',[(x0,zz),(-.50,zz),(1.0,zz),(x1,zz)],DECK)
    rails(b,'CentralServiceWestEnd',[(x0,-.53),(x0,.53)],DECK)
    n=3 if G6 else 2
    for i in range(n):
        x=x1+.15+i*.30;y=DECK-i*.15
        b.box('CentralStep',(x,y-.025,0),(.30,.05,1.10),DARK)
        b.box('Accent_AccessNosings_step',(x+.135,y+.003,0),(.03,.012,1.08),safety_yellow,bevel=0)
        # Supported horizontal seats anchored to sloping stringer at every tread.
        for zz in (-.53,.53):
            low=(DECK-.06)+(x-x1)*(.03-(DECK-.06))/(n*.30)
            b.box('CentralStepSeat',(x,(low+y-.05)/2,zz),(.12,max(.025,y-.05-low+.02),.08),DARK)
    for zz in (-.53,.53):
        b.beam('CentralStairStringer',(x1,DECK-.06,zz),(x1+n*.30,.03,zz),.08,DARK)
        b.beam('CentralStairHandrail',(x1,DECK+1.06,zz),(x1+n*.30,1.06,zz),.035,safety_yellow)
        b.box('CentralStairEndPost',(x1+n*.30,.53,zz),(.035,1.06,.035),DARK)
    # All landings meet terrainY0; east approachX4.05..4.95 remains unobstructed.


def twin_maintenance(b):
    xs=(-2.0,2.35);zposts=(-2.78,2.78)
    for x in xs:
        for z in zposts:
            support_pad(b,'MaintenancePortal',x,z,.28,.28,.12)
            i_beam(b,'MaintenancePortal_column',(x,.15,z),(x,4.22,z),.16,.13,CASE)
            b.beam('MaintenancePortal_knee',(x,3.60,z),(x,4.15,z-math.copysign(.55,z)),.07,CASE)
        i_beam(b,'MaintenancePortal_crosshead',(x,4.25,-2.90),(x,4.25,2.90),.24,.15,CASE)
    for label,sign in (('A',-1),('B',1)):
        z=sign*ROW
        for x in xs:b.box('MaintenanceBeamSeat',(x,4.395,z),(.22,.07,.22),SILVER)
        i_beam(b,label+'_MaintenanceBeam',(-2.15,4.52,z),(2.50,4.52,z),.30,.17,CASE)
        for side in (-1,1):b.box('Accent_HoistControls_BeamMark'+label,(.175,4.49,z+side*.022),(4.55,.10,.012),safety_yellow,bevel=0)
        def trolley():
            x=.3
            b.box(label+'_HoistFrame',(x,4.28,z),(.35,.14,.34),SILVER)
            for xx in (x-.11,x+.11):
                for zz in (z-.07,z+.07):
                    cyl(b,label+'_TrolleyWheel',(xx,4.455,zz),.06,.035,DARK,'z')
                    b.box(label+'_TrolleyHanger',(xx,4.36,zz),(.04,.23,.028),SILVER)
            b.box(label+'_HoistMotor',(x,4.05,z),(.34,.30,.28),CASE)
            b.box('Accent_HoistControls_'+label,(x,4.05,z+sign*.15),(.20,.18,.025),safety_yellow)
            for xx in (x-.045,x+.045):routed(b,label+'_HoistChain',[(xx,3.90,z),(xx,2.80,z)],.011,DARK)
            pts=[(x+.08*math.cos(-i*math.pi*1.65/18),2.73+.10*math.sin(-i*math.pi*1.65/18),z) for i in range(19)]
            lean_tube(b,label+'_Hook',pts,.020,lod_pick(b,8,6,5),SILVER)
        moving(b,'LiftingTrolley'+label,(.3,4.28,z),trolley)


def paired_audit(b):
    bpy.context.view_layer.update();checks=[]
    regions=[('east_ground_corridor',(4.05,.10,-3.70),(4.95,2.10,3.70)),('centre_walkway',(-1.85,DECK+.03,-.45),(2.12,DECK+1.90,.45)),('east_stair_stepoff',(3.25,.10,-.45),(4.90,2.10,.45))]
    for name,lo,hi in regions:
        for ob in b.col.objects:
            if ob.type!='MESH' or ob.name.startswith('Internal_'):continue
            pts=[ob.matrix_world@v.co for v in ob.data.vertices]
            mi=[min(p.x for p in pts),min(p.z for p in pts),min(-p.y for p in pts)];ma=[max(p.x for p in pts),max(p.z for p in pts),max(-p.y for p in pts)]
            assert not all(ma[i]>lo[i]+.005 and mi[i]<hi[i]-.005 for i in range(3)),(name,ob.name,mi,ma)
            checks.append(ob.name)
    Path(a.output,SPEC['id']+'-paired-layout-'+b.lod+'.json').write_text(json.dumps({'footprint_m':[10,8],'row_axes':[[(BODY_START+BODY_END)/2,1.05,-ROW],[(BODY_START+BODY_END)/2,1.05,ROW]],'body_length_m':BODY_LENGTH,'body_diameter_m':R*2,'reserved_regions':regions,'checks':len(checks),'routes':ROUTE_LOG if b.lod=='near' else [],'motion':'articulated rest pose only'},indent=2))


def build(b):
    for label,sign in (('A',-1),('B',1)):
        machine_row(b,label,sign);cooling_row(b,label,sign);controls_row(b,label,sign)
    bevel_distribution(b);common_service(b)
    if G6:twin_maintenance(b)
    paired_audit(b)

export_candidate(build,port_markers())
