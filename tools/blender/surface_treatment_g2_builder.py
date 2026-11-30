"""TL3 electroplating cell, Godot metres. West infeed, south operator face."""
from pathlib import Path
import math
import numpy as np
import sys

project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
exec(compile(Path(project,'tools/blender/surface_treatment_shapes.py').read_text(),'surface_treatment_shapes','exec'))
import industrial_finishes

PIVOTS.clear()
forged=paint('ForgedIron')
steel=paint('SatinSteel')
lining=paint('LabLead')
porcelain=paint('ElectricalPorcelain')
stone=paint('FineConcrete')
for material,texture in [(forged,'ForgedIron'),(steel,'SatinSteel'),(lining,'SheetGrey'),(stone,'FineConcrete')]:
    industrial_finishes.bind(material,project,texture)
slab=paint('PlatingConcrete')
tint_grain(slab,stone,(.88,.84,.76),.08)
stone=slab
fluids=[paint(name) for name in ['PickleBath','RinseBath','ZincBath','CopperBath','NickelBath']]
X=(-2.56,-1.28,0,1.28,2.56)
Z=-.31
DECK=.8
RIM=1.67
HOOK_X=0.


def box(b,name,p,d,m):
    return b.box(name,p,d,m,bevel=.008)


def rod(b,name,p,q,r,m):
    return shaft(b,name,p,q,r,m)


def pipe_run(b,name,points,r,m):
    sides=lod_pick(b,8,6,4) if r<.04 else lod_pick(b,14,8,6)
    return pipe(b,name,points,r,m,bend=max(.052,2*r),sides=sides)


def stud(b,name,p,axis='y',r=.024,mat=None):
    if b.lod=='near':
        b.cyl(name,p,r,.035,mat or forged,axis=axis,n=6)


def bolted_foot(b,name,x,z,w,d,y=.23):
    box(b,name+'_Plate',(x,y+.034,z),(w,.068,d),steel)
    for dx in [-w*.35,w*.35]:
        for dz in [-d*.35,d*.35]:
            stud(b,name+'_AnchorNut',(x+dx,y+.083,z+dz),r=.031)


def deck(b,name,x,w):
    for z in [-.66,.46]:
        box(b,name+'_Channel',(x,.655,z),(w,.16,.092),steel)
        for xx in [x-w*.36,x+w*.36]:
            bolted_foot(b,name,xx,z,.17,.18)
            box(b,name+'_Leg',(xx,.46,z),(.077,.39,.078),forged)
    count=lod_pick(b,12,9,6)
    for i in range(count):
        xx=x+(i+.5-count/2)*w/count
        b.cyl(name+'_TurnedSteelRoll',(xx,.741,-.10),.059,1.17,steel,axis='z',n=lod_pick(b,20,12,8))
        stud(b,name+'_Axle',(xx,.741,.504),'z')
    box(b,name+'_CatchPan',(x,.51,-.10),(w-.12,.042,1.02),lining)
    # Transition from the conveyor edge tile to the hoist's loading cradle.
    for zz in [-.44,.44]:
        box(b,name+'_PortRail',(x+(-1 if x<0 else 1)*(w/2-.17),.72,zz),(.34,.12,.061),steel)


def foundation(b):
    box(b,'CastSlab',(0,.105,0),(9.98,.21,5.98),stone)
    for x in [-3.2,0,3.2]:
        box(b,'SlabJoint',(x,.211,0),(.015,.006,5.84),lining)
    box(b,'BundedPlinth',(0,.34,-.26),(6.85,.26,2.73),stone)
    for z in [-1.58,1.02]:
        box(b,'BundKerb',(0,.515,z),(6.86,.16,.12),stone)
    for x in [-3.36,3.36]:
        box(b,'BundEnd',(x,.515,-.28),(.12,.16,2.58),stone)
    for z in [-1.43,.885]:
        box(b,'EffluentChannel',(0,.483,z),(6.57,.023,.13),forged)
        boxes(b,'GutterGrate',[((-.5*6.5+(i+.5)*6.5/65,.501,z),(.025,.017,.132)) for i in range(65)],steel)
    box(b,'OperatorWalkCurb',(.35,.353,1.30),(5.95,.287,.67),stone)
    boxes(b,'Duckboard_Treads',[((.35-2.97+(i+.5)*5.94/50,.526,1.30),(.108,.065,.655)) for i in range(50)],wood)
    for z,y,w in [(1.82,.305,.38),(1.63,.413,.30)]:
        box(b,'OperatorStep',(-1.68,y,z),(.84,(y-.21)*2,w),stone)
        box(b,'StepNosing',(-1.68,2*y-.21+.006,z+w/2-.025),(.83,.016,.046),steel)
    brickwork=[]
    for row in range(3):
        for j in range(21):
            xx=-2.62+j*.277+(.12 if row%2 else 0)
            brickwork.append(((xx,.285+row*.084,1.637),(.266,.076,.072)))
    boxes(b,'Walk_AcidBrickFacing',brickwork,brick)
    # Rail terminates beyond the stair opening; no obstruction to the operating walk.
    handrail(b,'Accent_Guardrail_Operator',[(-1.19,1.59),(2.98,1.59)],.55,.89,safety_yellow,post_spacing=1.26)
    deck(b,'WestInfeed',-4.12,1.75)
    deck(b,'EastOutfeed',4.12,1.75)
    for port in ['parts_in','parts_out']:
        port_fitting(b,port,own_body=True,width=.82,band_u=.01)


def tanks(b):
    for i,x in enumerate(X):
        for sign in [-1,1]:
            for xx,zz,w,d in [(x,Z+sign*.97,1.17,.068),(x+sign*.56,Z,.068,1.94)]:
                box(b,'Hero_WeldedTankWall',(xx,1.025,zz),(w,1.12,d),forged)
                box(b,'Hero_OrangeApron',(xx,1.365,zz),(w+.020,.49,d+.021),blue)
                box(b,'Hero_LinedUpstand',(xx,1.592,zz),(w+.036,.122,d+.034),lining)
                rim_depth=1.796 if w<d else d+.076
                box(b,'Hero_FoldedRim',(xx,RIM,zz),(w+.082,.049,rim_depth),steel)
            for dx in [-.49,.49]:
                xx=x+dx
                box(b,'Tank_CornerAngle',(xx,1.086,Z+sign*1.023),(.049,1.13,.032),steel)
                for yy in [.62,.88,1.19,1.48,1.58]:
                    stud(b,'ApronFixing',(xx,yy,Z+sign*1.048),'z',.018)
        for dx in [-.45,.45]:
            box(b,'Tank_FrontKeeper',(x+dx,1.59,.714),(.085,.155,.045),steel)
            stud(b,'KeeperBolt',(x+dx,1.59,.748),'z',.025)
        wet_surface(b,'Electrolyte_Surface',x,Z,1.523,1.07,1.85,fluids[i])
        if i in [0,4]:
            xx=x+.40
            flange(b,'Heater_RimBoss',(xx,1.70,Z+.84),'y',.095,.038,6,steel)
            box(b,'Heater_TerminalBox',(xx,1.81,Z+.84),(.17,.19,.15),forged)
            pipe_run(b,'ImmersionHeater_CleatedLead',[(xx,1.83,Z+.91),(xx,1.83,.76),(xx,1.07,.76),(xx,.96,.76),(xx,.96,.72)],.028,cable_black)
    for i in [0,4]:
        xx=X[i]+.40
        box(b,'Heater_CastJunctionBox',(xx,.982,.728),(.17,.21,.08),steel)
        box(b,'JunctionBox_Lid',(xx,.982,.773),(.185,.188,.017),lining)
        pipe_run(b,'Heater_LowLevelFeed',[(xx,.959,.72),(xx,.959,.766),(xx,.526,.766),(xx,.526,.87+i*.012),(-3.21,.526,.87+i*.012),(-3.21,.526,1.34)],.018,cable_black)
    for x in [-1.92,3.27]:
        box(b,'Dragout_LaunderBed',(x,1.30,-.30),(.105,.046,1.77),lining)
        for dx in [-.062,.062]:box(b,'Dragout_LaunderLip',(x+dx,1.34,-.30),(.018,.10,1.78),steel)


def insulator(b,name,x,y,z):
    b.cyl(name+'_Stud',(x,y+.105,z),.039,.21,forged)
    for j,r in enumerate([.083,.095,.081,.087]):
        b.cyl(name+'_Porcelain',(x,y+.034+j*.044,z),r,.043,porcelain,n=lod_pick(b,24,14,9))


def work_rack(b,name,x,y,z,material=steel):
    # Top carries insulated lift ears. The immersed parts hang from a separate conductive bar.
    box(b,name+'_CurrentBar',(x,y,z),(.718,.054,.071),copper)
    for dx in [-.28,.28]:
        box(b,name+'_Hanger',(x+dx,y-.155,z),(.030,.30,.033),copper)
    box(b,name+'_RackRail',(x,y-.293,z),(.74,.036,.033),steel)
    for k in range(lod_pick(b,7,5,3)):
        n=lod_pick(b,7,5,3)
        xx=x+(k+.5-n/2)*.70/n
        for dz in ([-.069,.069] if b.lod!='far' else [.069]):
            pipe_run(b,name+'_PartHook',[(xx,y-.29,z),(xx,y-.34,z+dz),(xx,y-.458,z+dz)],.009,copper)
            annulus(b,name+'_MachinedEye',(xx,y-.50,z+dz),'z',.025,.048,.029,material,n=lod_pick(b,18,12,8))
            box(b,name+'_WorkpieceShank',(xx,y-.557,z+dz),(.035,.077,.029),material)


def electrodes(b):
    # Both DC mains run along the north side, outside the swept volume of a lifting jig.
    for bus_z in [-1.19,-1.45]:
        for xx in [-.60,.68,1.96,3.10]:
            box(b,'BusPost',(xx,1.24,bus_z),(.074,1.52,.073),forged)
            box(b,'BusPost_Shelf',(xx,1.995,bus_z),(.20,.048,.17),steel)
            insulator(b,'Busbar_Insulator',xx,2.025,bus_z)
        box(b,'Hero_CopperDCBus',(1.25,2.268,bus_z),(3.91,.094,.10),copper)
        for xx in [-.6,.68,1.96,3.10]:
            box(b,'Busbar_Saddle',(xx,2.328,bus_z),(.15,.027,.14),copper)
            stud(b,'BusbarClampNut',(xx,2.355,bus_z),r=.029)
    for i,x in enumerate(X[2:]):
        # The positive bar feeds two anode rails. A separate negative contact feeds the rack.
        for dx in [-.45,.45]:
            xx=x+dx
            box(b,'AnodeRail_InsulatedFoot',(xx,1.737,Z+.80),(.11,.085,.12),porcelain)
            box(b,'AnodeRail_Copper',(xx,1.81,Z),(.055,.065,1.91),copper)
            pipe_run(b,'Positive_Feeder',[(xx,2.26,-1.45),(xx,2.26,-1.58),(xx,1.81,-1.58),(xx,1.81,Z-.93)],.028,copper)
            for z in ([-.96,-.59,-.18,.25,.52] if b.lod!='far' else [-.82,-.18,.46]):
                pipe_run(b,'AnodeHook',[(xx,1.78,z),(xx,1.87,z),(xx-dx*.14,1.87,z),(xx-dx*.14,1.60,z)],.012,copper)
                box(b,'SolubleAnodePlate',(xx-dx*.14,1.44,z),(.043,.37,.14),lining if i!=1 else copper)
        # Post and knife switch on rear of the negative saddle. No cable travels with the rack.
        xx=x-.36
        box(b,'KnifeSwitch_Slate',(xx,1.995,-1.11),(.245,.29,.053),forged)
        for yy in [1.91,2.078]:box(b,'Switch_Contacts',(xx,yy,-1.056),(.09,.050,.069),copper)
        box(b,'KnifeSwitch_Blade',(xx,1.99,-1.003),(.038,.19,.041),copper)
        b.cyl('Switch_InsulatedGrip',(xx,2.098,-.998),.026,.12,forged,axis='x')
        pipe_run(b,'CathodeBranch_FromBus',[(xx,2.25,-1.19),(xx,2.08,-1.19),(xx,2.08,-1.05)],.029,copper)
        gauge(b,'Bath_ShuntAmmeter',(x+.15,2.01,-.958),'z',.114,m=forged,face=porcelain)
        box(b,'Ammeter_Mount',(x+.15,2.00,-1.033),(.23,.26,.064),forged)
        pipe_run(b,'Shunt_InstrumentTail',[(xx,1.92,-1.06),(xx,1.87,-1.015),(x+.15,1.87,-1.015),(x+.15,1.98,-1.015)],.010,cable_black)
        # One cathode contact on the left; a nonconductive rest opposite.
        socket_x=x-.32
        for sign in [-1,1]:
            box(b,'Ceramic_CantileverSeat',(x+sign*.446,1.706,Z),(.33,.058,.124),porcelain)
        box(b,'ContactInsulator',(socket_x,1.72,Z),(.10,.12,.19),porcelain)
        box(b,'Rack_NegativeSaddle',(socket_x,1.818,Z),(.085,.061,.13),copper)
        box(b,'Rack_DeadRest',(x+.32,1.818,Z),(.085,.061,.13),porcelain)
        box(b,'Cathode_Strap',(socket_x,1.818,-.70),(.055,.036,.79),copper)
        pipe_run(b,'Switch_LoadLug',[(xx,1.91,-1.05),(socket_x,1.91,-1.05),(socket_x,1.818,-1.05)],.023,copper)
        if x!=HOOK_X:work_rack(b,'ImmersedRack',x,1.873,Z)


def finned_machine(b,name,x,y,z,r,length,axis='x',material=None):
    """Cast motor housing, cooling fins, end bells and bolted feet."""
    mat=material or steel
    vec={'x':(1,0,0),'z':(0,0,1)}[axis]
    b.cyl(name+'_Barrel',(x,y,z),r,length,mat,axis=axis,n=lod_pick(b,36,22,12))
    count=lod_pick(b,11,8,5)
    for i in range(count):
        off=(i+.5-count/2)*(length*.82/count)
        annulus(b,name+'_CastFin',(x+vec[0]*off,y,z+vec[2]*off),axis,r-.007,r+.037,.023,mat,n=lod_pick(b,26,16,12))
    for sign in [-1,1]:
        p=(x+vec[0]*length*.49*sign,y,z+vec[2]*length*.49*sign)
        flange(b,name+'_EndBell',p,axis,r+.022,.074,8,mat)
        off=sign*(length/2+.05)
        b.cyl(name+'_BearingCap',(x+vec[0]*off,y,z+vec[2]*off),r*.51,.075,forged,axis=axis)


def generator_set(b):
    x,z=-3.42,2.11
    box(b,'Generator_ConcretePlinth',(x,.315,z),(2.60,.21,1.13),stone)
    box(b,'Generator_CastBed',(x,.462,z),(2.42,.097,.96),forged)
    for xx,length,r in [(x-.57,.80,.33),(x+.56,.78,.38)]:
        for dx in [-.24,.24]:
            for dz in [-.25,.25]:
                box(b,'Generator_MountFoot',(xx+dx,.563,z+dz),(.17,.14,.18),steel)
                stud(b,'MachineFootBolt',(xx+dx,.637,z+dz),r=.036)
        if xx<x:
            finned_machine(b,'AC_Drive',xx,.95,z,r,length)
        else:
            b.cyl('Dynamo_CastYoke',(xx,.95,z),r,length,forged,axis='x')
            for dx in [-.36,.36]:
                flange(b,'Dynamo_EndBell',(xx+dx,.95,z),'x',r+.015,.095,10,steel)
                b.cyl('Dynamo_BearingCover',(xx+dx*1.13,.95,z),r*.56,.10,steel,axis='x')
            for theta in [-.88,0,.88,1.75]:
                yy=.95+r*math.cos(theta);zz=z+r*math.sin(theta)
                box(b,'Dynamo_PoleShoe',(xx,yy,zz),(.42,.093,.115),steel)
                for off in [-.15,.15]:stud(b,'PoleShoeBolt',(xx+off,yy+.05,zz),r=.031)
            box(b,'BrushInspection_Cover',(xx,.97,z+.39),(.45,.25,.047),lining)
            for off in [-.18,.18]:
                for yy in [.895,1.045]:stud(b,'InspectionNut',(xx+off,yy,z+.425),'z')
        box(b,'MachineTerminalBox',(xx,1.24,z-.16),(.28,.20,.29),forged)
    def rotating():
        rod(b,'GeneratorSet_Spindle',(x-1.09,.95,z),(x+1.09,.95,z),.072,steel)
        for xx in [x-.072,x+.072]:
            b.cyl('FlexibleCoupler_Flange',(xx,.95,z),.143,.060,copper,axis='x')
        for i in range(8):
            theta=i*math.tau/8
            rod(b,'CouplingBolt',(x-.099,.95+.102*math.cos(theta),z+.102*math.sin(theta)),(x+.099,.95+.102*math.cos(theta),z+.102*math.sin(theta)),.018,steel)
    moving(b,'GeneratorSet',(x,.95,z),rotating)
    for xx in [x-.14,x+.14]:
        annulus(b,'CouplingSafetyCage_Ring',(xx,.95,z),'x',.162,.185,.028,forged)
    for i in range(lod_pick(b,20,12,8)):
        n=lod_pick(b,20,12,8);t=i*math.tau/n
        rod(b,'CouplingSafetyCage_Rod',(x-.14,.95+.175*math.cos(t),z+.175*math.sin(t)),(x+.14,.95+.175*math.cos(t),z+.175*math.sin(t)),.010,forged)
    for xx in [x-.53,x+.53]:box(b,'Regulator_Post',(xx,1.08,1.48),(.079,1.72,.079),steel)
    box(b,'Accent_Instruments_SlateSwitchboard',(x,1.63,1.49),(1.31,1.23,.09),forged)
    for dx in [-.32,.32]:
        gauge(b,'Accent_Instruments_VoltAmp',(x+dx,1.96,1.571),'z',.162,m=brass,face=porcelain)
        for j in range(lod_pick(b,11,6,3)):
            t=-2.30+j*1.45*math.pi/(lod_pick(b,11,6,3)-1)
            stud(b,'DialGraduation',(x+dx+.109*math.sin(t),1.96+.109*math.cos(t),1.617),'z',.009)
    handwheel(b,'FieldRegulator_Rheostat',(x,1.55,1.61),'z',.18,brass)
    # Keep the two generator output paths and their lugs individually traceable from the panel.
    for i,(target_z,vx) in enumerate([(-1.45,-.67),(-1.19,-.57)]):
        xx=x+.38+i*.19
        insulator(b,'Generator_Terminal',xx,1.21,z-.17)
        pipe_run(b,'Accent_DCLeads_ToRegulator',[(xx,1.424,z-.17),(xx,1.52,z-.17),(xx,1.52,1.70),(x+.37+i*.14,1.52,1.70),(x+.37+i*.14,1.34,1.55)],.038,cable_black)
        route_x=-3.45-i*.13
        approach_y=2.27 if i==0 else 2.54
        pipe_run(b,'Accent_DCLeads_CleatedFeeder',[(x+.37+i*.14,1.34,1.45),(x+.37+i*.14,1.34,1.34),(x+.37+i*.14,.36,1.34),(route_x,.36,1.34),(route_x,.36,-1.65-i*.13),(route_x,approach_y,-1.65-i*.13),(vx,approach_y,-1.65-i*.13),(vx,approach_y,target_z)]+([(vx,2.30,target_z)] if i else []),.044,cable_black)
        box(b,'DC_CopperCableLug',(vx,2.269,target_z),(.135,.116,.13),copper)
        for y in [.60,1.1,1.65,2.11]:box(b,'CableCleat',(route_x,y,-1.65-i*.13),(.145,.035,.11),steel)
        box(b,'FeederSupport',(route_x,.98,-1.77-i*.13),(.076,1.52,.09),steel)


def gantry(b):
    # Crossheads bear ABOVE the wheel path. West/east landings are between the wheel stops.
    track_z=Z
    for x in [-4.48,4.48]:
        for zz in [-1.16,.90]:
            bolted_foot(b,'PortalFoot',x,zz,.38,.42)
            i_beam(b,'HoistPortal_Channel',(x,.28,zz),(x,5.76,zz),.19,.19,steel)
            for yy in [.62,2.33,3.69,5.47]:
                box(b,'Portal_SplicePlate',(x,yy,zz+.115),(.18,.32,.025),forged)
                for dx in [-.059,.059]:
                    for dy in [-.105,.105]:stud(b,'PortalSpliceBolt',(x+dx,yy+dy,zz+.139),'z')
        i_beam(b,'Portal_Head',(x,5.78,-1.32),(x,5.78,1.07),.22,.20,steel)
        # X bracing is above the loading envelope; no diagonal across the roller decks.
        for za,zb in [(-1.16,.90),(.90,-1.16)]:
            b.beam('Portal_XBrace',(x,3.10,za),(x,5.56,zb),.075,steel)
        for zz in [-1.15,.90]:
            b.beam('Portal_LongitudinalKnee',(x,4.83,zz),(x+(.66 if x<0 else -.66),5.76,zz),.10,steel)
            box(b,'Portal_KneeSeat',(x+(.31 if x<0 else -.31),5.76,zz),(.84,.14,.15),steel)
    box(b,'CraneRunway_Web',(0,5.55,track_z),(9.28,.38,.052),blue)
    for y in [5.345,5.755]:
        box(b,'CraneRunway_Flange',(0,y,track_z),(9.30,.060,.235),blue)
    for x in [-4.33,4.33]:
        box(b,'Crane_EndBuffer',(x,5.44,track_z),(.07,.16,.26),forged)
    x=HOOK_X
    def hoist():
        for zz in [track_z-.135,track_z+.135]:
            box(b,'Trolley_SideCheek',(x,5.262,zz),(.53,.35,.053),forged)
            for dx in [-.175,.175]:
                b.cyl('Trolley_Wheel',(x+dx,5.461,zz),.083,.097,steel,axis='z')
                stud(b,'Trolley_Bearing',(x+dx,5.46,zz+.06),'z',.034)
        finned_machine(b,'TravellingHoist_Motor',x,5.05,track_z+.05,.181,.49)
        b.cyl('Hoist_ReductionHousing',(x-.29,5.012,track_z+.05),.217,.13,forged,axis='x')
        box(b,'Hoist_ChainBag',(x+.31,4.73,track_z-.08),(.23,.45,.22),forged)
        for dx in [-.058,.058]:
            hoist_chain(b,'Hoist_LoadChain',(x+dx,4.98,track_z),(x+dx,3.19,track_z))
        b.cyl('HookBlock_Sheave',(x,3.15,track_z),.103,.112,steel,axis='z')
        pipe_run(b,'HookBlock_Hook',[(x,3.13,track_z),(x,2.96,track_z),(x+.09,2.96,track_z),(x+.09,3.035,track_z)],.024,forged)
        for dx in [-.32,.32]:
            rod(b,'InsulatedLiftSling',(x+.045,2.995,track_z),(x+dx,2.61,track_z),.016,forged)
            box(b,'Lift_IsolatingLink',(x+dx,2.57,track_z),(.073,.095,.073),porcelain)
        work_rack(b,'LiftedJig',x,2.504,track_z)
        # Pendant on the aisle side; its slack drops clear of both the bath and rack.
        box(b,'Pendant_CarriageArm',(x,5.11,.43),(.088,.088,1.40),steel)
        pipe_run(b,'Hoist_PendantLead',[(x,5.10,1.11),(x+.11,4.57,1.17),(x+.02,1.79,1.18)],.021,cable_black)
        box(b,'Hoist_PendantControl',(x+.02,1.69,1.18),(.078,.205,.065),forged)
        for y in [1.64,1.73]:stud(b,'Pendant_Button',(x+.02,y,1.225),'z',.015,mat=porcelain)
    moving(b,'TravellingHoist',(x,5.456,track_z),hoist)
    # Wire trolley rollers ride a distinct rear messenger, not the load wheel flange.
    high=5.88; hi_z=track_z+.38
    for xx in [-4.42,-2.20,0,2.20,4.42]:
        box(b,'Festoon_AnchorBracket',(xx,5.79,track_z+.19),(.09,.10,.48),steel)
    rod(b,'Festoon_Messenger',(-4.45,high,hi_z),(4.45,high,hi_z),.028,steel)
    for j in range(7):
        lo=j*.63
        loop=[(lo+.63*i/12,high-.89*math.sin(math.pi*i/12),hi_z) for i in range(13)]
        pipe_run(b,'Accent_Festoon_Loop',loop,.042,cable_black)
        b.cyl('Festoon_Roller',(lo,high+.047,hi_z),.05,.088,forged,axis='z')
    pipe_run(b,'Accent_Festoon_CarriageFeed',[(0,high,hi_z),(-.10,high-.11,hi_z),(-.30,5.12,hi_z),(-.30,5.12,track_z)],.037,cable_black)
    pipe_run(b,'Accent_Festoon_FixedSupply',[(4.41,high,hi_z),(4.44,high,-1.18),(4.44,3.55,-1.18),(4.44,1.15,-1.18)],.044,cable_black)
    box(b,'HoistFeed_Isolator',(4.44,1.13,-1.19),(.24,.30,.12),forged)


def extractor(b):
    # A continuous rear slot feeds the trunk. The blower has axial suction and tangential delivery.
    for xx in [-2.96,-1.00,1.00,2.96]:
        box(b,'Hood_Post',(xx,1.22,-1.83),(.084,1.98,.088),steel)
        box(b,'Hood_Foot',(xx,.25,-1.83),(.22,.055,.22),steel)
    box(b,'Hood_CollectionPlenum',(0,2.12,-1.89),(6.38,.65,.41),lining)
    box(b,'Hood_LateralIntake',(0,1.926,-1.655),(6.28,.13,.057),forged)
    for xx in [-2.84,-1.91,-.96,0,.96,1.91,2.84]:
        box(b,'Hood_AccessDoor',(xx,2.18,-1.665),(.87,.31,.032),steel)
        for dx in [-.36,.36]:
            for yy in [2.08,2.28]:stud(b,'Hood_CaptiveBolt',(xx+dx,yy,-1.636),'z')
    for x_seam in [-2.41,-1.49,-.57,.35,1.27,2.19]:
        box(b,'Plenum_FoldedTopJoint',(x_seam,2.454,-1.89),(.045,.036,.48),steel)
    for j in range(7):
        xx=-2.76+j*.92
        box(b,'Plenum_BackCover',(xx,2.125,-2.105),(.897,.535,.027),lining)
        for dx in [-.37,.37]:
            for yy in [1.925,2.34]:stud(b,'PlenumDoorScrew',(xx+dx,yy,-2.141),'z')
        box(b,'Plenum_Clasp',(xx+.33,2.12,-2.151),(.052,.124,.034),forged)
    fx,fy,fz=1.65,3.50,-2.15
    for xx in [fx-.40,fx+.80]:
        for zz in [-2.65,-1.90]:
            bolted_foot(b,'FanTower',xx,zz,.20,.20)
            box(b,'FanTower_Post',(xx,1.54,zz),(.083,2.57,.083),steel)
        b.beam('FanTower_Brace',(xx,.35,-2.64),(xx,2.73,-1.91),.063,steel)
    box(b,'Fan_Bedplate',(fx+.20,2.81,-2.27),(1.45,.12,1.00),forged)
    pipe_run(b,'Hood_SuctionNeck',[(fx,2.42,-1.92),(fx,2.60,-1.92),(fx,2.60,-1.60),(fx,fy,-1.60),(fx,fy,fz+.22)],.19,lining)
    flange(b,'SuctionNeck_Cleanout',(fx,3.02,-1.60),'y',.225,.050,8,steel)
    flange(b,'Fan_InletFlange',(fx,fy,fz+.23),'z',.246,.052,8,steel)
    b.cyl('Fan_Scroll',(fx,fy,fz),.425,.43,lining,axis='z',n=lod_pick(b,48,26,14))
    for zz in [fz-.21,fz+.21]:annulus(b,'Fan_ScrollSeam',(fx,fy,zz),'z',.401,.439,.043,steel)
    # The outlet leaves the top tangent before dropping to the north edge port.
    pts=[(fx,fy+.356,fz),(0,fy+.356,fz),(0,3.20,fz),(0,3.20,port_back('fume_out')[2])]
    pipe_run(b,'Fan_TangentialDischarge',pts,.175,lining)
    for xx in [.46,1.19]:
        flange(b,'DeliverySpool_Joint',(xx,fy+.356,fz),'x',.21,.046,6,steel)
        if xx<1:
            post_top=fy+.09
            box(b,'DischargePipe_Stanchion',(xx,(post_top+.21)/2,fz),(.077,post_top-.21,.08),steel)
            box(b,'DischargePipe_Saddle',(xx,fy+.137,fz),(.14,.095,.38),steel)
    for off in [-.29,.29]:
        box(b,'Scroll_CastMount',(fx+off,2.97,fz),(.15,.29,.31),steel)
        b.beam('ScrollMount_Web',(fx+off,2.96,fz),(fx+off*.71,3.21,fz),.087,steel)
    for xx in [fx+.52,fx+.89]:
        box(b,'FanMotor_Shoe',(xx,2.958,-2.28),(.15,.24,.29),steel)
    finned_machine(b,'FanDrive',fx+.74,3.095,-2.27,.173,.40,axis='z')
    pulley_z=-2.58
    def wheelset():
        for xx,yy,r in [(fx,fy,.148),(fx+.74,3.095,.092)]:
            b.cyl('ExtractFan_Pulley',(xx,yy,pulley_z),r,.094,forged,axis='z')
            rod(b,'ExtractFan_Shaft',(xx,yy,pulley_z-.05),(xx,yy,-2.34),.045,steel)
        for angle in range(10):
            t=angle*math.tau/10
            b.beam('Impeller_Vane',(fx+.14*math.cos(t),fy+.14*math.sin(t),fz),(fx+.34*math.cos(t+.32),fy+.34*math.sin(t+.32),fz),.041,steel)
    moving(b,'ExtractFan',(fx,fy,fz),wheelset)
    belt(b,'Fan_DriveBelt',(fx,fy,pulley_z),.15,(fx+.74,3.095,pulley_z),.094,'z',width=.065,m=forged)
    for i in range(14):
        xx=fx-.14+i*.077
        y=fy+(3.095-fy)*min(1,max(0,(xx-fx)/.74))
        box(b,'Fan_GuardMesh',(xx,y,pulley_z-.074),(.012,.35,.015),steel)
    for h in [-.18,-.065,.065,.18]:
        b.beam('Fan_GuardFrame',(fx-.18,fy+h,pulley_z-.074),(fx+.88,3.09+h,pulley_z-.074),.026,steel)
    pipe_run(b,'Fan_MotorFeed',[(fx+.75,3.17,-2.15),(fx+.97,3.17,-2.15),(fx+.97,2.80,-2.15),(fx+.80,2.80,-2.15),(fx+.80,.45,-2.15)],.028,cable_black)


def liquid_drive(b,name,x,y,z):
    """Pump and motor mount to a common bed; suction enters the west face."""
    box(b,name+'_Base',(x+.19,.252,z),(.72,.079,.32),steel)
    for dx in [0,.36]:
        box(b,name+'_Pedestal',(x+dx,(y+.19)/2,z),(.16,y-.19,.18),forged)
    b.cyl(name+'_Volute',(x,y,z),.118,.125,lining,axis='x')
    rod(b,name+'_Coupling',(x+.058,y,z),(x+.25,y,z),.041,steel)
    annulus(b,name+'_CouplingGuard',(x+.15,y,z),'x',.052,.073,.14,forged,n=12)
    b.cyl(name+'_Motor',(x+.37,y,z),.102,.26,steel,axis='x')
    for dx in [.27,.33,.39,.45]:
        annulus(b,name+'_MotorFin',(x+dx,y,z),'x',.101,.118,.023,steel,n=14)
    box(b,name+'_TerminalBox',(x+.385,y+.095,z),(.12,.075,.10),forged)
    pipe_run(b,name+'_PowerCord',[(x+.385,y+.095,z+.05),(x+.385,y+.095,z+.13),(x+.385,.30,z+.13)],.017,cable_black)
    box(b,name+'_SealedGland',(x+.385,.26,z+.13),(.07,.09,.07),forged)


def utilities(b):
    board_z=2.50
    for xx in [-1.15,.26]:
        box(b,'DosingBoard_Leg',(xx,.79,board_z),(.08,1.12,.10),steel)
        bolted_foot(b,'DosingBoard',xx,board_z,.21,.21)
    box(b,'Dosing_ValveBoard',(-.445,1.09,board_z),(1.55,.76,.075),forged)
    # Independent chemical rails discharge into the mixing pot. Water never enters either rail.
    for i,key in enumerate(['acid_in','salts_in']):
        tip=port_back('liquor_area__'+key)
        vx=-1.07+i*.30
        upper=.88+i*.32
        pipe_run(b,'ChemicalStand_Inlet',[tip,(tip[0],tip[1],board_z+.15+i*.07),(vx,tip[1],board_z+.15+i*.07),(vx,upper,board_z+.15+i*.07),(.31,upper,board_z+.15+i*.07),(.46,upper,board_z+.15+i*.07),(.46,upper,2.32)],.036,lining)
        for j in range(2):
            valve(b,'Dosing_GateValve',(vx+.18+j*.37,upper,board_z+.15+i*.07),'x',.033,stem='z',stem_length=.105,wheel_r=.076,m=brass)
    for xx in [-1.10,.21]:
        for yy in [.78,1.40]:stud(b,'ValveBoard_Bolt',(xx,yy,board_z+.056),'z',.032)
    pot_x,pot_z=.63,2.23
    for dx in [-.22,.22]:box(b,'MixPot_Leg',(pot_x+dx,.46,pot_z),(.075,.46,.12),forged)
    annulus(b,'MixPot_OpenVessel',(pot_x,.815,pot_z),'y',.295,.326,.49,steel,n=lod_pick(b,36,22,12))
    b.cyl('MixPot_BaseFlange',(pot_x,.581,pot_z),.322,.053,steel)
    box(b,'MixPot_PaddleSupport',(pot_x,1.092,pot_z-.096),(.64,.043,.067),forged)
    rod(b,'MixPot_PaddleShaft',(pot_x, .65,pot_z-.096),(pot_x,1.19,pot_z-.096),.019,steel)
    box(b,'MixPot_PaddleCrank',(pot_x+.065,1.19,pot_z-.096),(.16,.029,.03),steel)
    b.cyl('MixPot_HandGrip',(pot_x+.143,1.23,pot_z-.096),.025,.093,wood)
    b.cyl('MixPot_Liquor',(pot_x,.834,pot_z),.295,.023,fluids[3])
    for yy in [.59,1.058]:annulus(b,'MixPot_Stiffener',(pot_x,yy,pot_z),'y',.32,.345,.041,forged)
    pipe_run(b,'SaltOutlet_Spout',[(.46,1.2,2.32),(.51,1.2,2.28),(.51,1.10,2.28)],.032,lining)
    # Drops are routed under the walk, then vertically over the protected far rim.
    liquid_drive(b,'DosingPump',.62,.48,1.90)
    pipe_run(b,'DosingPump_Suction',[(pot_x,.68,pot_z),(.52,.68,pot_z),(.52,.48,pot_z),(.52,.48,1.90),(.565,.48,1.90)],.039,lining)
    pipe_run(b,'DosingPump_PressureMain',[(.62,.55,1.90),(.62,.60,1.90),(.62,.60,1.76),(.62,.31,1.76),(.35,.31,1.76),(.35,.31,-1.48),(2.91,.31,-1.48)],.035,lining)
    for x in X[2:]:
        dx=x+.35
        valve(b,'DosingBranch_Isolation',(dx,1.76,-1.48),'y',.028,stem='z',stem_length=.072,wheel_r=.056,m=steel)
        pipe_run(b,'Bath_DosingSpout',[(dx,.31,-1.48),(dx,1.99,-1.48),(dx,1.99,-.95),(dx,1.74,-.95)],.023,lining)
    water_end=port_back('liquor_area__water_in')
    bx,bz=1.61,2.28
    pipe_run(b,'Rinse_DedicatedFeed',[water_end,(water_end[0],water_end[1],2.73),(water_end[0],.15,2.73),(bx+.38,.15,2.73),(bx+.38,.15,bz),(bx+.38,1.62,bz),(bx,1.62,bz),(bx,1.52,bz)],.034,steel)
    for xx in [bx-.32,bx+.32]:
        for zz in [bz-.21,bz+.21]:box(b,'BreakTank_Stand',(xx,.72,zz),(.048,1.02,.048),steel)
        box(b,'BreakTank_Side',(xx,1.22,bz),(.035,.41,.46),lining)
    for dz in [-.22,.22]:box(b,'BreakTank_End',(bx,1.22,bz+dz),(.66,.41,.037),lining)
    box(b,'BreakTank_Floor',(bx,1.02,bz),(.66,.035,.47),lining)
    wet_surface(b,'CleanWater',bx,bz,1.29,.60,.389,fluids[1])
    # Dedicated pump after the air gap delivers clean rinse water to the higher bath rim.
    liquid_drive(b,'RinsePump',bx,.63,bz)
    pipe_run(b,'RinsePump_Suction',[(bx,1.01,bz),(bx,.86,bz),(bx-.13,.86,bz),(bx-.13,.63,bz),(bx-.055,.63,bz)],.035,steel)
    pipe_run(b,'CleanRinse_Delivery',[(bx,.69,bz-.082),(bx,.65,bz-.31),(bx,.16,bz-.31),(-1.57,.16,bz-.31),(-1.57,.16,.74),(-1.57,1.79,.74),(-1.57,1.79,.46),(-1.57,1.71,.46)],.035,steel)
    gauge(b,'Accent_Instruments_MixPressure',(-.28,1.43,2.60),'z',.084,m=brass,face=porcelain)
    pipe_run(b,'PressureTakeoff',[(-.28,1.2,2.72),(-.28,1.43,2.72),(-.28,1.43,2.59)],.015,brass)
    # Channel turns at the east end of the bund and terminates against the open sump wall.
    bx,bz=3.82,-2.13
    box(b,'Sump_Rim',(bx,.38,bz),(1.42,.34,1.07),stone)
    box(b,'Sump_Opening',(bx,.553,bz),(1.24,.022,.92),forged)
    boxes(b,'Sump_GrateBars',[((bx-.59+i*.065,.576,bz),(.025,.033,.92)) for i in range(19)],steel)
    box(b,'EastGutter_Invert',(3.43,.506,-.34),(.17,.025,2.50),forged)
    boxes(b,'EastGutter_Grating',[((3.43,.526,.84-i*.115),(.17,.024,.028)) for i in range(22)],steel)
    xx=bx+.09
    b.cyl('SumpPump_CastColumn',(xx,1.095,bz),.11,1.05,forged)
    flange(b,'SumpPump_Foot',(xx,.625,bz),'y',.195,.074,8,steel)
    box(b,'SumpPump_MotorBracket',(xx-.19,1.57,bz),(.67,.075,.30),steel)
    b.cyl('SumpPump_VerticalMotor',(xx-.38,1.77,bz),.125,.34,steel)
    def sump_drive():
        for sx,r in [(xx,.112),(xx-.38,.078)]:
            b.cyl('SumpPump_DriveWheel',(sx,1.995,bz),r,.053,forged)
            b.cyl('SumpPump_DriveShaft',(sx,1.79,bz),.039,.40,steel)
    moving(b,'SumpPump',(xx,1.995,bz),sump_drive)
    belt(b,'SumpBelt',(xx,1.995,bz),.112,(xx-.38,1.995,bz),.078,'y',width=.044,m=forged)
    box(b,'SumpDrive_GuardTop',(xx-.17,2.048,bz),(.66,.029,.29),steel)
    pipe_run(b,'Sump_Cable',[(xx-.38,1.80,bz),(xx-.56,1.80,bz),(xx-.56,.63,bz),(xx-.56,.63,-1.66),(4.44,.63,-1.66),(4.44,1.02,-1.19)],.026,cable_black)
    target=port_back('spent_out')
    pipe_run(b,'SpentLiquor_Spool',[(xx,.82,bz),(target[0],.82,bz),(target[0],target[1],bz-.17),(target[0],target[1],target[2])],.056,lining)
    box(b,'FloatSwitch_Board',(bx+.43,.96,bz+.35),(.15,.77,.046),steel)
    rod(b,'FloatRod',(bx+.43,.55,bz+.40),(bx+.43,1.27,bz+.40),.016,forged)
    box(b,'FloatSwitch',(bx+.43,1.27,bz+.40),(.19,.13,.075),forged)


def rack_stand(b):
    # Storage on the west loading side. The side rails stay within the concrete edge.
    x,z=-4.03,-2.09
    for dx in [-.62,.62]:
        for dz in [-.30,.30]:
            bolted_foot(b,'JigStand',x+dx,z+dz,.15,.17)
            box(b,'JigStand_Post',(x+dx,1.04,z+dz),(.058,1.58,.059),steel)
        b.beam('JigStand_Gusset',(x+dx,.33,z-.30),(x+dx,.86,z+.30),.041,steel)
        box(b,'JigStand_Cap',(x+dx,1.86,z),(.076,.076,.68),steel)
    for dz in [-.30,.30]:
        box(b,'JigStand_Beam',(x,1.84,z+dz),(1.34,.074,.064),steel)
        for i in range(lod_pick(b,7,5,3)):
            xx=x-.52+i*.15
            pipe_run(b,'JigStand_SpareHook',[(xx,1.84,z+dz),(xx,1.64,z+dz),(xx+.05,1.62,z+dz),(xx+.05,1.71,z+dz)],.014,copper)
    work_rack(b,'SpareWorkRack',x,1.62,z+.30)


def finished_load(b):
    x,z=3.96,Z
    for dx in [-.41,.41]:
        box(b,'DeliveryCradle_Shoe',(x+dx,.843,z),(.10,.085,.58),forged)
        for dz in [-.22,.22]:
            box(b,'DeliveryCradle_Upright',(x+dx,1.18,z+dz),(.045,.68,.053),steel)
        box(b,'DeliveryCradle_Crossbar',(x+dx,1.52,z),(.094,.066,.53),steel)
    for dz in [-.22,.22]:
        box(b,'DeliveryCradle_Tie',(x,.91,z+dz),(.81,.048,.041),forged)
    for dx in [-.335,.335]:
        box(b,'Cradle_Saddle',(x+dx,1.53,z),(.089,.045,.15),porcelain)
        box(b,'Cradle_Bracket',(x+dx*1.11,1.48,z),(.12,.056,.11),steel)
    work_rack(b,'Delivery_PlatedRack',x,1.565,z,steel)


def build(b):
    foundation(b)
    tanks(b)
    electrodes(b)
    generator_set(b)
    gantry(b)
    extractor(b)
    utilities(b)
    rack_stand(b)
    finished_load(b)
    for obj in b.col.objects:
        if obj.type=='MESH' and stone in list(obj.data.materials):
            industrial_finishes.concrete_uv(obj)


if SPEC['id'] == 'surface_treatment_g2':
    export_candidate(build,port_markers())
