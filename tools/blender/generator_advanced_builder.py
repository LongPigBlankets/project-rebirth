"""Approved TL5+ G5/G6: exact low shaft, compact closed machine, real service routes.
Articulated rest-pose source only; no thermal/electrical simulation or installation.
"""
from pathlib import Path
import math, sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes
G6=SPEC['id']=='generator_g6'
AXIS=1.05
R=.95 if G6 else .75
L=2.2 if G6 else 1.6
CX=-.35
X0=CX-L/2; X1=CX+L/2
CASE=paint('GeneratorPrecisionCasing')
RED=paint('CleanEnamel')
SILVER=paint('SatinSteel')
DARK=paint('GeneratorCharcoal')
CONCRETE=paint('FineConcrete')
for m,n in ((RED,'CleanEnamel'),(SILVER,'SatinSteel'),(CONCRETE,'FineConcrete')):
    industrial_finishes.bind(m,project,n)


def cyl(b,name,p,r,h,material=SILVER,axis='y'):
    return b.cyl(name,p,r,h,material,axis=axis,n=lod_pick(b,24,16,10))


def arc_shell(b,name,x0,x1,r0,r1,a0,a1,material):
    """Closed annular sector, angle zero upward. Curved panels have real thickness."""
    n=max(3,round(lod_pick(b,48,32,20)*(a1-a0)/math.tau));vs=[]
    for x,r in ((x0,r0),(x1,r0),(x0,r1),(x1,r1)):
        vs += [(x,AXIS+r*math.cos(a0+(a1-a0)*i/n),r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
    k=n+1;fs=[]
    for i in range(n):
        j=i+1;fs.extend([(i,k+i,k+j,j),(2*k+i,2*k+j,3*k+j,3*k+i),(i,j,2*k+j,2*k+i),(k+i,3*k+i,3*k+j,k+j)])
    fs += [(0,2*k,3*k,k),(n,k+n,3*k+n,2*k+n)]
    return surface(b,name,vs,fs,material,True)


def support_pad(b,name,x,z,sx,sz,top):
    b.box(name+'_pad',(x,top/2,z),(sx,top,sz),CONCRETE,bevel=.012)
    b.box(name+'_sole',(x,top+.018,z),(sx*.85,.036,sz*.85),DARK)
    if b.lod=='near':
        for dx in (-sx*.30,sx*.30):
            for dz in (-sz*.30,sz*.30):cyl(b,name+'_anchor',(x+dx,top+.048,z+dz),.023,.025,SILVER)


def rails(b,name,points,floor):
    for x,z in points:
        b.box(name+'_post',(x,floor+.53,z),(.035,1.06,.035),DARK)
        b.box(name+'_shoe',(x,floor+.018,z),(.09,.036,.09),DARK)
    for (x,z),(xx,zz) in zip(points,points[1:]):
        for h,m,w in ((.50,safety_yellow if G6 else DARK,.028),(1.06,safety_yellow,.035)):
            b.beam(name+'_rail',(x,floor+h,z),(xx,floor+h,zz),w,m)
        b.beam('Accent_AccessNosings_toe',(x,floor+.06,z),(xx,floor+.06,zz),.075,safety_yellow)


def deck(b,name,x0,x1,z0,z1,y):
    b.box(name+'_deck',((x0+x1)/2,y-.035,(z0+z1)/2),(x1-x0,.07,z1-z0),DARK)
    for x in (x0+.08,x1-.08):
        for z in (z0+.08,z1-.08):
            support_pad(b,name,x,z,.22,.22,.08)
            b.box(name+'_leg',(x,(y+.08)/2,z),(.06,y-.08,.06),DARK)
    # Tread ribs are low relief, never separate white surfaces.
    if b.lod!='far':
        count=int((x1-x0)/.12)
        for i in range(count):b.box(name+'_grating', (x0+.07+i*.12,y+.003,(z0+z1)/2),(.014,.006,z1-z0-.04),DARK,bevel=0)


def service_access(b):
    if G6:
        deck(b,'SouthWalkway',-1.55,.95,1.18,2.10,.45)
        rails(b,'SouthGuard',[(-1.55,1.20),(-1.55,2.08),(-.30,2.08),(.95,2.08)],.45)
        # Clear open end at x=.95. Three 150 mm risers, 300 mm going.
        for i in range(3):
            x=1.10+i*.30;h=.45-i*.15
            b.box('EastStair_tread',(x,h-.025,1.64),(.30,.05,.92),DARK)
            for z in (1.20,2.08):
                # Independent tread seats contact both underside and inclined stringer.
                low=.39+(x-.96)*(.02-.39)/(.88)
                b.box('EastStair_treadSeat',(x,(low+h-.05)/2,z),(.12,h-.05-low+.02,.08),DARK)
            b.box('Accent_AccessNosings_step',(x+.135,h+.002,1.64),(.03,.008,.90),safety_yellow,bevel=0)
        for z in (1.20,2.08):
            b.beam('EastStair_stringer',(.96,.39,z),(1.84,.02,z),.075,DARK)
            b.beam('EastStair_handhold',(.95,1.51,z),(1.85,1.06,z),.035,safety_yellow)
            for x,y in ((.95,.45),(1.85,0)):
                b.box('EastStair_post',(x,y+.53,z),(.035,1.06,.035),DARK)
        # Bottom landing is terrain at Y=0: no extra raised slab/fourth riser.
    else:
        # Ground approach to cabinet is east; two shallow steps at the south end.
        deck(b,'ControlLanding',1.92,2.82,-1.90,-.80,.30)
        rails(b,'ControlGuard',[(1.92,-1.90),(2.82,-1.90),(2.82,-.80)],.30)
        for i in range(2):
            z=-.65+i*.30;h=.30-i*.15
            b.box('ControlStep',(2.37,h-.025,z),(.86,.05,.30),DARK)
            for x in (1.95,2.79):
                low=.25+(z+.79)*(.025-.25)/.59
                b.box('ControlStep_seat',(x,(low+h-.05)/2,z),(.08,h-.05-low+.02,.12),DARK)
            b.box('Accent_AccessNosings_step',(2.37,h+.002,z+.135),(.84,.008,.03),safety_yellow,bevel=0)
        for x in (1.95,2.79):b.beam('ControlStep_stringer',(x,.25,-.79),(x,.025,-.20),.07,DARK)


def main_machine(b):
    floor=.05 if G6 else .25
    b.box('RecessedMachinePocket',(CX,floor/2,0),(L+.20,floor,2*R+.08),CONCRETE)
    for x in (X0+.25,X1-.25):
        for z in (-R*.82,R*.82):
            top=.25 if G6 else .35
            support_pad(b,'MachineFoot',x,z,.40,.38,top)
            b.box('MachineFoot_rib',(x,(top+.57)/2,z),(.20,.57-top,.16),DARK)
            b.box('MachineFoot_castLug',(x,.58,z),(.36,.12,.25),SILVER)
    # Entire working shell closed, including lower bowl. Panel splits are shallow seams.
    arc_shell(b,'Hero_MainShell',X0,X1,R-.055,R,-math.pi,math.pi,CASE)
    # Upper 140-degree removable panels. Separate short arc segments, no shell vents.
    n=3 if G6 else 2
    for i in range(n):
        xx=X0+.10+i*(L-.20)/n
        arc_shell(b,'PowerRed_CurvedPanel',xx,xx+(L-.20)/n-.015,R+.002,R+.018,-1.22,1.22,RED)
        if b.lod=='near':
            for sign in (-1,1):
                angle=sign*1.10
                cyl(b,'Panel_quarterTurn',(xx+.10,AXIS+(R+.025)*math.cos(angle),(R+.025)*math.sin(angle)),.017,.025,SILVER,'z')
    for x in (X0,X1):
        annulus(b,'EndShield',(x,AXIS,0),'x',.12,R+.025,.10,SILVER,n=lod_pick(b,48,32,20))
        annulus(b,'EndSeal',(x+(-.065 if x==X0 else .065),AXIS,0),'x',.105,.24,.08,DARK)
        bolt_circle(b,'Shield_bolt',(x+(-.055 if x==X0 else .055),AXIS,0),'x',R*.89,lod_pick(b,12,8,4),.022,.032,SILVER)
    # Compact terminal box and insulated, contained bus connection.
    z=.91 if G6 else -.76
    b.box('TerminalChamber',(CX,1.05,z),(.62,.44,.18),CASE)
    b.box('TerminalChamber_lid',(CX,1.05,z+(.105 if G6 else -.105)),(.57,.39,.03),RED)
    def rotor():cyl(b,'Rotor_shaft',(CX-.035,AXIS,0),.09,L+.17,SILVER,'x')
    moving(b,'Rotor',(CX,AXIS,0),rotor)
    # No separately functioning PM pilot exciter.
    if G6:
        ex0=.80;ex1=1.70;ex=(ex0+ex1)/2
        annulus(b,'Exciter_sealedTransition',(.775,AXIS,0),'x',.12,.29,.15,SILVER)
        arc_shell(b,'Exciter_closedHousing',ex0,ex1,.35,.40,-math.pi,math.pi,CASE)
        for x in (ex0,ex1):
            annulus(b,'Exciter_end',(x,AXIS,0),'x',.095,.415,.06,SILVER)
            bolt_circle(b,'Exciter_bolt',(x,AXIS,0),'x',.35,lod_pick(b,8,6,4),.018,.07,SILVER)
        cyl(b,'Exciter_sealedEndCap',(ex1+.04,AXIS,0),.12,.08,SILVER,'x')
        arc_shell(b,'Exciter_redCover',.96,1.51,.402,.418,-.9,.9,RED)
        for x in (.95,1.55):
            support_pad(b,'ExciterSupport',x,0,.28,.55,.12)
            b.box('ExciterSupport_column',(x,.39,0),(.16,.50,.25),DARK)
            b.box('ExciterSupport_saddle',(x,.655,0),(.20,.08,.40),SILVER)
        moving(b,'ExciterArmature',(ex,AXIS,0),lambda:cyl(b,'ExciterArmature_shaft',(ex,AXIS,0),.085,.92,SILVER,'x'))
    else:
        cyl(b,'SealedEncoderHousing',(X1+.11,AXIS,0),.17,.16,CASE,'x')
        cyl(b,'InspectionCover',(X1+.20,AXIS,0),.19,.025,SILVER,'x')


def guarded_input(b):
    back=port_back('mechanical_in');end=X0-.10;start=back[0]
    moving(b,'Coupling',((start+end)/2,AXIS,0),lambda:cyl(b,'Coupling_shaft',((start+end)/2,AXIS,0),.10,end-start,SILVER,'x'))
    stations=(start+.16,end-.15)
    for x in stations:
        support_pad(b,'InputBearing',x,0,.28,.52,.12)
        b.box('InputBearing_pedestal',(x,.49,0),(.12,.70,.28),DARK)
        annulus(b,'InputBearing_closedHousing',(x,AXIS,0),'x',.11,.235,.14,SILVER)
    # Guards stop at bearing housings. No pedestal penetrates a guard skin.
    ends=[(start,stations[0]-.07),(stations[0]+.07,stations[1]-.07),(stations[1]+.07,end)]
    for left,right in ends:
        annulus(b,'InputGuard',((left+right)/2,AXIS,0),'x',.25,.28,right-left,SILVER,n=lod_pick(b,32,24,16))
        for xx in (left,right):annulus(b,'InputGuard_shoulder',(xx,AXIS,0),'x',.225,.28,.02,SILVER)
    for x in (start+.05,end-.05):annulus(b,'InputGuard_end',(x,AXIS,0),'x',.12,.28,.05,DARK)


def cooler_fan(b,name,x,y,z,r,group):
    # Hollow shroud, rear radiator fins and physical wire guard.
    annulus(b,name+'_shroud',(x,y,z),'z',r,r+.045,.16,CASE,n=lod_pick(b,36,24,16))
    for dx in (-(r+.025),r+.025):
        b.box(name+'_mountingEar',(x+dx,y,z+(.085 if G6 else -.085)),(.04,.10,.12),CASE)
    def fan():
        cyl(b,name+'_hub',(x,y,z),.085,.07,SILVER,'z')
        for i in range(7):
            t=i*math.tau/7
            b.beam(name+'_blade',(x+.09*math.cos(t),y+.09*math.sin(t),z),(x+r*.86*math.cos(t+.22),y+r*.86*math.sin(t+.22),z),.075,DARK)
    # G6 fans share a rest-pose group; no claim of correct dual-axis animation.
    moving(b,group,(0,y,z) if G6 else (x,y,z),fan)
    for rr in (.38,.70,.96):annulus(b,name+'_guardRing',(x,y,z-.095 if G6 else z+.095),'z',r*rr-.008,r*rr+.008,.014,DARK,n=lod_pick(b,36,24,16))
    for i in range(lod_pick(b,12,8,6)):
        t=i*math.tau/lod_pick(b,12,8,6)
        b.beam(name+'_guardWire',(x,y,z-.10 if G6 else z+.10),(x+r*math.cos(t),y+r*math.sin(t),z-.10 if G6 else z+.10),.012,DARK)


def cooling(b):
    north=G6;z=-1.91 if north else 1.70;x=-.40;w=2.24 if north else 1.25
    support_pad(b,'Radiator',x,z,w+.12,.65,.12)
    for xx in (x-w/2+.10,x+w/2-.10):
        for zz in (z-.19,z+.19):b.box('Radiator_groundedFoot',(xx,.233,zz),(.10,.16,.10),DARK)
    b.box('Radiator_lowerHeader',(x,.40,z),(w,.18,.50),CASE)
    b.box('Radiator_upperHeader',(x,1.69,z),(w,.14,.50),RED)
    for xx in (x-w/2+.04,x+w/2-.04):b.box('Radiator_side',(xx,1.02,z),(.08,1.24,.50),CASE)
    b.box('Radiator_fanCrossmember',(x,1.20,z+(-.25 if G6 else .25)),(w,.08,.08),SILVER)
    # Fin bank is open to ambient, independent from sealed generator casing.
    for i in range(lod_pick(b,30,20,12)):
        xx=x-w/2+.08+(w-.16)*i/(lod_pick(b,30,20,12)-1)
        b.box('Radiator_fin',(xx,1.02,z),(.014,1.10,.40),DARK,bevel=0)
    if north:
        for xx in (-1.11,-.37,.37):b.box('Radiator_segmentFrame',(xx,1.02,z),(.025,1.24,.54),SILVER)
        for xx in (-.99,.19):cooler_fan(b,'NorthCoolerFan',xx,1.20,z-.34,.43,'CoolerFans')
    else:cooler_fan(b,'SouthCoolerFan',x,1.20,z+.34,.45,'CoolerFan')
    # Pump/vessel beside radiator, outside all operator passages.
    px=1.0 if G6 else .58;pz=-1.55 if G6 else 1.65
    support_pad(b,'CoolingPump',px,pz,.43,.65,.10)
    cyl(b,'CoolingPump_motor',(px,.31,pz),.14,.29,DARK,'z')
    cyl(b,'CoolingPump_volute',(px,.31,pz+(.20 if G6 else -.20)),.17,.14,SILVER,'z')
    b.box('CoolingPump_motorFoot',(px,.163,pz),(.22,.06,.24),DARK)
    b.box('CoolingPump_voluteFoot',(px,.148,pz+(.20 if G6 else -.20)),(.18,.03,.14),SILVER)
    sign=-1 if G6 else 1
    noz=sign*(R+.01)
    # Jacket/exchanger nozzles on the facing flank, both physically joined to headers.
    for xx,yy in ((-.85,1.40),(.10,.75)):
        b.box('CoolingNozzle_manifold',(xx,yy,sign*math.sqrt(max(.01,R*R-(yy-AXIS)**2))),(.16,.14,.18),SILVER)
    outz=sign*math.sqrt(R*R-(1.40-AXIS)**2)
    inz=sign*math.sqrt(R*R-(.75-AXIS)**2)
    pipe(b,'Cooling_hotFlow',[(-.85,1.40,outz),(-.85,1.40,sign*1.28),(-.85,1.62,sign*1.28),(-.85,1.62,z)],.035,SILVER,bend=.10)
    vzpump=pz+(.20 if G6 else -.20)
    suction=vzpump+(.07 if G6 else -.07)
    # Suction lands normal to the axial volute face; discharge leaves its crown.
    approach=suction+(.20 if G6 else -.20)
    bypass=px-.22
    pipe(b,'Cooling_radiatorReturn',[(x+w/2-.04,.40,z),(bypass,.40,z),(bypass,.31,z),(bypass,.31,approach),(px,.31,approach),(px,.31,suction)],.035,SILVER,bend=.04)
    pipe(b,'Cooling_pumpToJacket',[(px,.48,vzpump),(px,.62,vzpump),(px,.62,sign*1.23),(.10,.62,sign*1.23),(.10,.75,sign*1.23),(.10,.75,inz)],.035,SILVER,bend=.045)
    vx=1.35 if G6 else 1.02;vz=pz
    support_pad(b,'ExpansionVessel',vx,vz,.30,.30,.10)
    cyl(b,'ExpansionVessel_leg',(vx,.28,vz),.035,.36,DARK)
    cyl(b,'ExpansionVessel_closed',(vx,.83,vz),.14,.75,SILVER)
    cyl(b,'ExpansionVessel_cap',(vx,1.22,vz),.065,.045,DARK)
    pipe(b,'ExpansionVessel_tee',[(vx,.47,vz),(vx,.22,vz),(vx,.22,suction),(px,.22,suction),(px,.31,suction)],.022,SILVER,bend=.045)
    # Closed internal exchanger is retained in editable source, omitted from GLB.
    if G6:b.box('Internal_AirWaterExchanger',(CX,1.65,-.20),(1.4,.28,.35),SILVER)


def cabinet(b):
    x=1.35 if G6 else 1.50;z=-2.30 if G6 else -1.40;w=.90 if G6 else .80;h=3.0 if G6 else 2.8
    support_pad(b,'ControlCabinet',x,z,w+.08,.68,.10)
    b.box('ControlCabinet_body',(x,.10+h/2,z),(w,h,.60),CASE)
    face=x+w/2+.018
    b.box('ControlCabinet_door',(face,.10+h/2,z),(.025,h-.10,.54),CASE)
    for zz in (z-.25,z+.25):b.box('ControlCabinet_seam',(face+.015,.10+h/2,zz),(.008,h-.13,.008),DARK,bevel=0)
    b.box('Accent_LocalStatus',(face+.025,h-.15,z),(.022,.045,.48),led_teal)
    b.box('LocalControls_plate',(face+.03,1.40,z),(.035,.34,.25),DARK)
    for zz in (z-.07,z+.07):cyl(b,'LocalControl_button',(face+.06,1.42,zz),.026,.025,led_teal if zz>z else safety_yellow,'x')
    b.box('DoorHandle',(face+.055,1.14,z-.20),(.05,.18,.025),DARK)
    for i in range(lod_pick(b,10,7,4)):b.box('Cabinet_lowerLouvre',(face+.024,.37+i*.035,z),(.035,.012,.40),DARK,bevel=0)
    if not G6:
        cyl(b,'Beacon_pole',(x,3.02,z),.025,.24,DARK)
        cyl(b,'Accent_LocalStatus_beacon',(x,3.20,z),.065,.18,led_teal)
        cyl(b,'Beacon_cap',(x,3.30,z),.07,.025,DARK)
    # Routed covered trunk: internal terminals to controls. Not an edge connection.
    if G6:
        pipe(b,'CoveredFieldTrunk',[(1.35,1.05,-.40),(1.35,1.05,-.80),(1.35,1.48,-.80),(1.35,1.48,-2.0)],.055,DARK,bend=.12)
    else:
        pipe(b,'CoveredConverterBus',[(CX,1.05,-.84),(CX,1.05,-1.10),(1.10,1.05,-1.10),(1.10,1.05,-1.40)],.075,DARK,bend=.12)
    pipe(b,'Accent_ControlCable',[(face+.035,1.15,z+.21),(face+.035,.25,z+.21),(x,.25,z+.21)],.022,cable_black,bend=.06)


def maintenance_gantry(b):
    # Two narrow portal stations straddle the axis; no post in shaft or east ground bypass.
    for x in (-2.10,1.85):
        for z in (-1.10,1.10):
            support_pad(b,'Gantry',x,z,.28,.26,.12)
            i_beam(b,'Gantry_column',(x,.15,z),(x,3.75,z),.13,.10,DARK)
        i_beam(b,'Gantry_crosshead',(x,3.76,-1.15),(x,3.76,1.15),.18,.11,DARK)
        b.box('Gantry_beamSeat',(x,3.855,0),(.18,.03,.18),SILVER)
        for z in (-1.10,1.10):b.beam('Gantry_knee',(x,3.16,z),(x,3.67,z*.50),.055,DARK)
    i_beam(b,'MaintenanceBeam',(-2.20,3.99,0),(1.98,3.99,0),.26,.14,DARK)
    def trolley():
        b.box('Trolley_frame',(.10,3.79,0),(.32,.15,.30),SILVER)
        for x in (-.01,.21):
            for z in (-.055,.055):
                cyl(b,'Trolley_wheel',(x,3.939,z),.055,.035,DARK,'z')
                b.box('Trolley_hanger',(x,3.855,z*1.6),(.035,.20,.025),SILVER)
        b.box('Hoist_body',(.10,3.60,0),(.27,.25,.24),CASE)
        b.box('Accent_HoistControls',(.10,3.60,.126),(.16,.13,.025),safety_yellow)
        for x in (.06,.14):pipe(b,'Hoist_chain',[(x,3.49,0),(x,2.65,0)],.010,DARK)
        # Open hook with load opening and latch.
        pts=[(.10+.07*math.cos(t),2.60+.09*math.sin(t),0) for t in [(-.1-i*1.6*math.pi/16) for i in range(17)]]
        lean_tube(b,'Hoist_hook',pts,.018,lod_pick(b,8,6,5),SILVER)
    moving(b,'LiftingTrolley',(.10,3.79,0),trolley)


def audit(b):
    assert abs((AXIS-R)-(.10 if G6 else .30))<1e-6
    assert abs((AXIS-R)-(.05 if G6 else .25)-.05)<1e-6
    # Check reserved ground bypass and clear walkway volume against actual transformed vertices.
    bpy.context.view_layer.update()
    checks=[]
    regions=[('east_cabinet_approach',(2.10,.12,-2.72),(2.95,2.15,1.15))] if G6 else []
    for name,lo,hi in regions:
        for ob in b.col.objects:
            if ob.type!='MESH' or ob.name.startswith('Internal_'):continue
            pts=[ob.matrix_world@v.co for v in ob.data.vertices]
            mins=[min(p.x for p in pts),min(p.z for p in pts),min(-p.y for p in pts)]
            maxs=[max(p.x for p in pts),max(p.z for p in pts),max(-p.y for p in pts)]
            assert not all(maxs[i]>lo[i]+.005 and mins[i]<hi[i]-.005 for i in range(3)),(name,ob.name,mins,maxs)
            checks.append(ob.name)
    Path(a.output,SPEC['id']+'-layout-'+b.lod+'.json').write_text(json.dumps({'axis_m':AXIS,'shell_diameter_m':R*2,'shell_length_m':L,'under_shell_clearance_m':.05,'reserved_regions':regions,'checked_objects':len(checks),'stair_rise_m':.15,'stair_going_m':.30,'cooling':'closed jacket' if not G6 else 'sealed internal air-water exchanger with external closed water loop','motion':'articulated rest pose; no operational animation'},indent=2))


def build(b):
    main_machine(b);guarded_input(b);cooling(b);cabinet(b);service_access(b)
    if G6:maintenance_gantry(b)
    audit(b)

export_candidate(build,port_markers())
