"""TL5 vacuum coating cell, in metres. Vessel equipment is drawn in axial coordinates."""
from pathlib import Path
import sys
from mathutils import Matrix, Vector

project=Path(sys.argv[sys.argv.index('--project')+1])
exec(compile((project/'tools/blender/surface_treatment_g2_builder.py').read_text(),'surface_treatment_g2_builder','exec'))

AL=stainless
MOUTH=(2.72,0,.16)
Y=2.24
R=1.22
HINGE=(-.14,Y,-1.36)
yaw=math.radians(24)
vessel_space=Matrix.Translation(xyz(MOUTH)) @ Matrix.Rotation(yaw,4,'Z')
WET=[-5.22,-4.16,-3.10,-2.04]
rounded_pipe=pipe_run


def pipe_run(b,name,points,r,m):
    if b.lod=='far':
        return lean_tube(b,name,points,r,5,m)
    return rounded_pipe(b,name,points,r,m)


def world(p):
    x,h,z=p
    return (MOUTH[0]+x*math.cos(yaw)+z*math.sin(yaw),h,MOUTH[2]-x*math.sin(yaw)+z*math.cos(yaw))


def placed(b,transform,fn):
    before=set(b.col.objects)
    fn()
    for ob in set(b.col.objects)-before:
        ob.matrix_basis=transform @ ob.matrix_basis


def plate(b,n,x,y,z,w,h,d,m):
    return box(b,n,(x,y,z),(w,h,d),m)


def frame(b,n,x,z,w,d,top,base=.23):
    for dx in [-w/2,w/2]:
        for dz in [-d/2,d/2]:
            xx,zz=x+dx,z+dz
            bolted_foot(b,n,xx,zz,.17,.17,base)
            plate(b,n+'_Leg',xx,(top+base)/2,zz,.071,top-base,.071,steel)
        plate(b,n+'_Side',x+dx,top,z,.085,.085,d+.085,steel)
    for dz in [-d/2,d/2]:
        plate(b,n+'_Rail',x,top,z+dz,w+.08,.085,.085,steel)


def grate(b,n,x,y,z,w,d):
    count=math.ceil(w/lod_pick(b,.065,.11,.17))
    boxes(b,n+'_Bars',[((x+(j+.5-count/2)*w/count,y,z),(.022,.031,d)) for j in range(count)],steel)
    boxes(b,n+'_Ties',[((x,y-.012,z+f*d),(w,.023,.036)) for f in [-.39,0,.39]],forged)


def panel(b,n,x,y,z,w=.36,h=.33):
    plate(b,n+'_Housing',x,y,z,w,h,.13,cabinet_grey)
    plate(b,n+'_Bezel',x,y+.035,z+.072,w*.79,h*.53,.021,forged)
    plate(b,'Accent_Instruments_Display',x,y+.042,z+.087,w*.65,h*.37,.012,led_teal)
    for j in range(3):
        b.cyl(n+'_Key',(x+(j-1)*w*.20,y-h*.31,z+.077),min(.024,h*.074),.029,forged,axis='z',n=10)


def slab_and_rollers(b):
    plate(b,'PowerFloatedSlab',0,.115,0,13.98,.23,7.98,stone)
    for x in [-4.6,-1.55,1.55,4.60]:
        plate(b,'ExpansionJoint',x,.231,0,.014,.004,7.84,lining)
    plate(b,'CleanBayBund',-3.76,.32,-1.03,4.81,.18,2.29,stone)
    for zz in [-2.15,.09]:
        plate(b,'BundUpstand',-3.76,.463,zz,4.82,.106,.084,steel)
    for xx in [-6.13,-1.39]:
        plate(b,'BundEnd',xx,.46,-1.03,.07,.11,2.28,steel)
    for x,w,z,d in [(-1.48,.20,-2.65,1.56),(2.25,7.64,-3.38,.19)]:
        plate(b,'EffluentTrough',x,.241,z,w,.027,d,forged)
        grate(b,'DrainGrille',x,.262,z,w,d)
    for sign,port in [(-1,'parts_in'),(1,'parts_out')]:
        # Rollers meet the pallet mouths at z=-1 on row 1 of the four-row pad.
        if sign<0:
            placed(b,Matrix.Translation(xyz((0,0,-.90))),lambda:deck(b,port,-6.31,1.35))
        else:
            frame(b,'OutfeedStand',6.81,-1.0,.17,1.07,.67)
            for xx in [6.746,6.848,6.95]:
                b.cyl('OutfeedRoll',(xx,.759,-1),.041,1.12,AL,axis='z',n=lod_pick(b,20,12,8))
            plate(b,'CatchPan',6.831,.57,-1,.306,.040,1.08,steel)
        port_fitting(b,port,own_body=True,width=.82,band_u=.01)


def fixture(b,n,x,base,z,r,level=1):
    """Planetary carrier and three removable tool trees, all inside its diameter."""
    count=lod_pick(b,9,6,3)
    b.cyl(n+'_IndexDisc',(x,base+.065*r,z),r,.13*r,AL,n=lod_pick(b,64,36,20))
    b.cyl(n+'_Hub',(x,base+.31*r,z),r*.20,.55*r,steel)
    for j in range(3):
        a=math.tau*j/3+.35
        cx,cz=x+.57*r*math.cos(a),z+.57*r*math.sin(a)
        for h in [.22,1.12]:
            b.cyl(n+'_SatelliteDisc',(cx,base+h*r,cz),.35*r,.083*r,AL,n=lod_pick(b,32,20,12))
        b.cyl(n+'_Spindle',(cx,base+.74*r,cz),.083*r,1.25*r,steel)
        for k in range(count):
            t=math.tau*k/count
            xx,zz=cx+.246*r*math.cos(t),cz+.246*r*math.sin(t)
            b.cyl(n+'_ToolBlank',(xx,base+.79*r,zz),.038*r,.98*r,steel,n=lod_pick(b,10,8,6))
            b.cyl(n+'_CoatedTip',(xx,base+1.36*r,zz),.044*r,.21*r,AL,n=lod_pick(b,10,8,6))


def door_parts(b):
    # Draw closed relative to the chamber, then rotate the entire leaf about its actual hinge.
    def leaf():
        for v0,v1,m in [(1.158,1.284,AL),(.235,1.159,steel),(.198,.237,AL)]:
            annulus(b,'DoorMachinedPlate',(-.16,Y,0),'x',v0,v1,.14,m,n=lod_pick(b,80,44,24))
        annulus(b,'DoorSealGroove',(-.079,Y,0),'x',1.11,1.14,.023,forged,n=lod_pick(b,80,44,24))
        b.cyl('DoorViewport',(-.16,Y,0),.196,.068,glass,axis='x')
        annulus(b,'ViewportGasket',(-.105,Y,0),'x',.184,.204,.022,forged,n=36)
        for v in [-.24,.24]:
            plate(b,'DoorViewportFrame',-.242,Y,v,.07,.34,.05,AL)
        for j in range(6):
            a=math.tau*j/6+.22
            yy,zz=Y+.81*math.cos(a),.81*math.sin(a)
            flange(b,'CathodeBoltedFace',(-.047,yy,zz),'x',.206,.077,8,AL)
            b.cyl('CathodeTarget',(.004,yy,zz),.154,.037,steel,axis='x')
            annulus(b,'TargetDarkRing',(.021,yy,zz),'x',.149,.164,.021,forged,n=lod_pick(b,28,18,12))
        # Back of the leaf carries a dual coolant manifold and insulated target leads.
        for side in [-1,1]:
            v=side*.29
            pipe_run(b,'LeafCoolantHeader',[(-.267,Y-.86,v),(-.267,Y+.86,v)],.032,AL)
            for j in range(6 if b.lod!='far' else 0):
                a=math.tau*j/6+.22
                yy,zz=Y+.81*math.cos(a),.81*math.sin(a)
                oy=yy+side*.055
                pipe_run(b,'DoorTargetHose',[(-.267,oy,v),(-.30-side*.04,oy,v),(-.30-side*.04,oy,zz),(-.235,oy,zz)],.017,steel)
            pipe_run(b,'HingeWaterCrossfeed',[(-.267,Y+.70,v),(-.31,Y+.70+(side+1)*.0525,v),(-.31,Y+.70+(side+1)*.0525,-1.22),(-.14,Y+.70+(side+1)*.0525,-1.36)],.023,AL)
        for j in range(6 if b.lod!='far' else 0):
            t=math.tau*j/6+.22
            yy,zz=Y+.81*math.cos(t),.81*math.sin(t)
            pipe_run(b,'LeafPowerLoom',[(-.14,Y-.68,-1.36),(-.35,Y-.68,-1.13),(-.35,Y-.68,zz),(-.35,yy,zz),(-.234,yy,zz)],.016,forged)
        for yy in [Y-.43,Y+.43]:
            plate(b,'DoorEar',-.14,yy,-1.20,.18,.16,.38,AL)
            b.cyl('DoorMovingKnuckle',(-.14,yy,-1.36),.105,.17,AL)
    origin=Vector(xyz(HINGE))
    transform=Matrix.Translation(origin) @ Matrix.Rotation(math.radians(-100),4,'Z') @ Matrix.Translation(-origin)
    moving(b,'ChamberDoor',world(HINGE),lambda:placed(b,transform,leaf))


def vessel(b):
    for u in [.43,2.24]:
        plate(b,'VesselGrout',u,.315,0,.65,.17,2.29,stone)
        for v in [-.82,.82]:
            plate(b,'VesselBasePlate',u,.434,v,.47,.068,.44,steel)
            plate(b,'VesselLeg',u,.81,v,.27,.72,.27,steel)
            plate(b,'Accent_Hazard_LegMark',u,.627,v,.278,.11,.279,safety_yellow)
            b.beam('SaddleWeb',(u,.83,v),(u,1.31,.66*v),.20,steel)
            for du in [-.16,.16]:stud(b,'AnchorNut',(u+du,.486,v+.14),r=.032)
        annulus(b,'SaddleStrap',(u,Y,0),'x',R,R+.042,.16,steel,n=lod_pick(b,72,40,22))
    annulus(b,'Hero_VacuumShell',(1.34,Y,0),'x',1.148,R,2.68,AL,n=lod_pick(b,80,48,24))
    # Separate orange insulation panels above the equator, with narrow stainless seams.
    for j in range(4):
        n=lod_pick(b,32,18,10)
        us=[.094+j*.644,.694+j*.644]
        pts=[(u,Y+1.235*math.cos(-1.47+t*2.94/n),1.235*math.sin(-1.47+t*2.94/n)) for u in us for t in range(n+1)]
        surface(b,'Hero_UpperJacket',pts,[(i,i+1,n+2+i,n+1+i) for i in range(n)],blue,True)
    b.cyl('ChamberBackHead',(2.694,Y,0),R,.093,AL,axis='x',n=lod_pick(b,80,40,24))
    for u,ri,ro,w,m in [(0,1.112,1.313,.102,AL),(-.064,1.128,1.16,.026,forged),(.11,1.094,1.146,.044,steel),(.65,1.11,1.148,.034,AL),(2.15,1.11,1.148,.034,AL)]:
        annulus(b,'ChamberFlange',(u,Y,0),'x',ri,ro,w,m,n=lod_pick(b,80,44,24))
    for j in range(16):
        a=math.tau*(j+.5)/16
        yy,zz=Y+1.26*math.cos(a),1.26*math.sin(a)
        b.cyl('SwingBoltBoss',(.012,yy,zz),.066,.145,steel,axis='x',n=12)
        stud(b,'SwingBolt',(-.08,yy,zz),'x',.045)
    b.cyl('HingePin',(-.14,Y,-1.36),.064,1.37,steel)
    for yy in [Y-.57,Y+.57]:
        b.beam('HingeBracket',(.11,yy,-1.14),(-.14,yy,-1.36),.134,steel)
        b.cyl('FixedHingeKnuckle',(-.14,yy,-1.36),.107,.11,steel)
    b.cyl('HingeCableSlipring',(-.14,Y-.68,-1.36),.095,.127,forged)
    pipe_run(b,'DoorPowerTrunk',[(.41,.84,-.88),(.41,1.06,-.88),(.41,1.18,-1.31),(.41,Y-.68,-1.36),(-.14,Y-.68,-1.36)],.033,cable_black)
    door_parts(b)
    # A retractable hearth aligns the carousel and indexing spindle through the clear bore.
    for v in [-.35,.35]:
        plate(b,'HearthTrack',1.25,1.31,v,2.46,.109,.098,steel)
        for u in [.20,1.32,2.25]:plate(b,'HearthFoot',u,1.215,v,.13,.19,.11,steel)
        plate(b,'TelescopicHearth',.69,1.401,v,1.31,.075,.065,AL)
    plate(b,'HearthCarriage',.73,1.477,0,1.30,.079,.94,steel)
    b.cyl('IndexGear',(.73,1.57,0),.41,.13,steel)
    moving(b,'Carousel',world((.73,1.63,0)),lambda:fixture(b,'Planetary',.73,1.63,0,.61))
    for u in [.57,1.45,2.21]:
        for sign in [-1,1]:
            z=sign*1.20
            b.cyl('CathodeFeedthrough',(u,Y+.215,z),.169,.17,steel,axis='z')
            flange(b,'CathodeWaterBlock',(u,Y+.215,z+sign*.105),'z',.214,.052,8,AL)
            b.cyl('CathodeCover',(u,Y+.215,z+sign*.148),.145,.056,steel,axis='z')
    # Twin header pipes branch to opposite fittings on each water block.
    for i in [0,1]:
        v=.19+i*.22
        header_y=3.56+i*.14
        pipe_run(b,'CoolingHeader',[(.31,header_y,v),(2.86,header_y,v),(2.86,1.06+i*.15,v)],.042,AL)
        for u in [.57,1.45,2.21]:
            for sign in [-1,1]:
                dx=(i-.5)*.135
                rad=1.32+i*.145
                theta0=math.asin(v/rad)
                theta1=sign*1.35
                segments=lod_pick(b,9,6,3)
                ts=[theta0+(theta1-theta0)*j/segments for j in range(segments+1)]
                arc=[(u+dx,Y+rad*math.cos(t),rad*math.sin(t)) for t in ts]
                socket=(u+dx,Y+.28,sign*1.35)
                pipe_run(b,'CathodeCoolingLeg',[(u+dx,header_y,v)]+arc+[socket],.023,AL)
                b.cyl('CoolingUnion',socket,.041,.076,steel,axis='z',n=8)
        # Separate passages in the water rotary union and a rotary electrical feed on the hinge.
        level=Y+.70+i*.105
        pipe_run(b,'FixedHingeFeed',[(.31,header_y,v),(.31,header_y,-1.37-i*.07),(.31,level,-1.37-i*.07),(-.14,level,-1.36)],.025,AL)
        b.cyl('HingeRotaryUnion',(-.14,level,-1.36),.104,.084,steel)
    plate(b,'CoolantServicePack',2.86,.79,.36,.29,.85,.70,steel)


def wash_line(b):
    z=-1.03
    for i,x in enumerate(WET):
        for dx in [-.37,.37]:
            for dz in [-.51,.51]:plate(b,'TankFoot',x+dx,.62,z+dz,.13,.42,.13,steel)
        plate(b,'TankLower',x,1.02,z,1.012,.53,1.40,AL)
        for sign in [-1,1]:
            for xx,zz,w,d in [(x,z+sign*.692,1.012,.047),(x+sign*.482,z,.052,1.38)]:
                plate(b,'WashJacket',xx,1.37,zz,w,.54,d,blue)
                plate(b,'FoldedWashRim',xx,1.662,zz,w+.031,.057,d+.029,AL)
                plate(b,'Accent_CleanStrip_Enamel',xx,1.145,zz,w+.018,.07,d+.019,led_teal)
            for xx in [x-.428,x+.428]:
                plate(b,'TankCorner',xx,1.12,z+sign*.73,.040,.99,.028,steel)
                for yy in [.81,1.09,1.53]:stud(b,'TankFixing',(xx,yy,z+sign*.747),'z',.021)
        wet_surface(b,'RinseSurface',x,z,1.572,.92,1.32,fluids[1])
        plate(b,'TransducerPlate',x,1.29,z,.83,.033,1.19,AL)
        # Retractable lids run in two guides; the currently lifted basket is in the open station.
        slide= .59 if i==2 else 0
        for dx in [-.424,.424]:
            plate(b,'CoverRunner',x+dx,1.69,z,.047,.045,1.48,steel)
            plate(b,'LidSide',x+dx,1.73,z-slide,.042,.047,1.25,AL)
        for dz in [-.61,.61]:
            plate(b,'LidEnd',x,1.73,z-slide+dz,.88,.05,.043,AL)
        plate(b,'InspectionLid',x,1.718,z-slide,.804,.018,1.20,glass)
        for off in [-.514,.514]:plate(b,'PaintedCoverEdge',x,1.751,z-slide+off,.88,.048,.165,blue)
        pipe_run(b,'LidHandle',[(x-.14,1.74,z+.37-slide),(x-.14,1.82,z+.37-slide),(x+.14,1.82,z+.37-slide),(x+.14,1.74,z+.37-slide)],.017,steel)
        flange(b,'HeaterBoss',(x+.25,1.05,z+.725),'z',.086,.05,6,steel)
        pipe_run(b,'HeaterConduit',[(x+.25,1.05,z+.76),(x+.25,1.05,z+.82),(x+.25,.61,z+.82),(x+.25,.61,z+.71)],.025,cable_black)
        if i:
            pipe_run(b,'CascadeWeir',[(x-.44,1.52,z-.53),(x-.61,1.52,z-.53),(x-.61,1.44,z-.53)],.042,AL)
    for x in [-5.89,-1.14]:
        frame(b,'CleanLiftPortal',x,-1.15,.23,1.56,2.78,.40)
    plate(b,'HoodBody',-3.49,2.94,-1.80,4.99,.45,.41,blue)
    plate(b,'HoodUpperCasing',-3.49,3.115,-1.80,5.02,.14,.43,blue)
    plate(b,'IntakeSlot',-3.49,2.80,-1.58,4.8,.081,.032,forged)
    for xx in [-5.62,-4.55,-3.49,-2.43,-1.35]:plate(b,'PanelJoint',xx,2.94,-1.579,.034,.38,.029,AL)
    for zz in [-1.58,-.58]:
        plate(b,'BasketTransferRail',-3.54,2.77,zz,4.99,.12,.11,AL)
    x=WET[2]
    plate(b,'TransferBridge',x,2.86,-1.08,.41,.14,1.18,steel)
    plate(b,'ServoLiftHead',x,2.73,-.82,.31,.29,.31,blue)
    for dx in [-.24,.24]:
        rod(b,'BasketLiftCable',(x+dx,2.78,-.72),(x+dx,1.96,-.72),.014,steel)
        plate(b,'BasketLiftingEar',x+dx,1.92,-.72,.045,.12,.047,steel)
    for zz in [-.885,-.54]:
        plate(b,'CleanBasketRail',x,1.88,zz,.63,.039,.032,AL)
        boxes(b,'BasketMesh',[((x-.28+j*.047,1.76,zz),(.011,.242,.015)) for j in range(13)],AL)
    for dx in [-.295,.295]:plate(b,'BasketCrossRail',x+dx,1.88,-.713,.035,.039,.38,AL)
    plate(b,'BasketBottom',x,1.64,-.713,.63,.031,.38,AL)
    x,z=-1.96,-2.68
    frame(b,'DryerStand',x,z,1.37,1.04,.70)
    plate(b,'VacuumDryer',x,1.48,z,1.45,1.57,1.13,cabinet_grey)
    plate(b,'DryerRoof',x,2.28,z,1.47,.10,1.15,blue)
    plate(b,'DryerDoorRebate',x,1.53,z+.576,1.24,1.29,.047,forged)
    plate(b,'DryerDoor',x,1.54,z+.604,1.15,1.20,.038,blue)
    plate(b,'DryerWindow',x,1.69,z+.629,.83,.54,.019,forged)
    plate(b,'DryerGlass',x,1.69,z+.642,.72,.45,.014,glass)
    for xx in [x-.49,x+.49]:
        for yy in [1.11,1.91]:plate(b,'DryerDog',xx,yy,z+.65,.091,.091,.057,steel)
    # Cross slide aligns with the final cell and enters the dryer. Its return dock faces the arm.
    for xx in [x-.29,x+.29]:
        plate(b,'DryerTransferRail',xx,2.72,-2.00,.061,.075,2.09,steel)
    plate(b,'DryerRoofTransferHatch',x,2.35,z,.92,.055,.75,steel)
    frame(b,'CleanExchangeDock',-.98,-.79,.67,.64,.99)
    plate(b,'CleanExchangeTray',-.98,1.055,-.79,.77,.085,.74,AL)
    for dx in [-.31,.31]:plate(b,'ExchangeLocator',-.98+dx,1.146,-.79,.055,.13,.66,steel)


def coating_services(b):
    # A large gate and short chamber takeoff feed the turbo; the smaller pipe is its foreline.
    take=world((1.67,Y-.23,1.18))
    tx,tz=4.94,1.40
    pipe(b,'HighVacuumTakeoff',[take,(take[0]+.14,take[1],take[2]+.31),(tx,take[1],tz),(tx,1.74,tz)],.163,AL,bend=.23)
    for yy in [1.72,1.57]:
        flange(b,'GateCoupling',(tx,yy,tz),'y',.226,.054,8,AL)
    plate(b,'HighVacGate',tx,1.645,tz,.48,.135,.405,steel)
    plate(b,'GateActuator',tx+.30,1.645,tz,.27,.115,.21,forged)
    b.cyl('TurboHousing',(tx,1.30,tz),.219,.51,steel)
    for yy in [1.11,1.22,1.35,1.46]:annulus(b,'TurboCoolingFins',(tx,yy,tz),'y',.205,.243,.040,AL,n=lod_pick(b,38,24,12))
    moving(b,'TurboPump',(tx,1.43,tz),lambda:b.cyl('TurboRotor',(tx,1.43,tz),.164,.16,AL))
    frame(b,'TurboStand',tx,tz,.54,.49,1.046)
    x,z=4.32,2.46
    plate(b,'VacuumPumpPad',x,.315,z,1.65,.17,.83,stone)
    plate(b,'PumpBed',x,.465,z,1.53,.11,.72,steel)
    for dx in [-.45,.36]:
        for dz in [-.24,.24]:plate(b,'AntiVibrationPad',x+dx,.55,z+dz,.18,.12,.13,forged)
    plate(b,'RotaryVaneCase',x+.31,.83,z,.68,.50,.54,steel)
    finned_machine(b,'BackingMotor',x-.38,.83,z,.201,.60,material=steel)
    b.cyl('CouplingGuard',(x-.006,.83,z),.139,.20,forged,axis='x')
    pipe_run(b,'TurboForeline',[(tx,1.18,tz+.17),(tx,1.18,tz+.46),(x+.47,1.18,tz+.46),(x+.47,1.18,z),(x+.47,1.06,z)],.066,AL)
    b.cyl('ForelineTrap',(tx,1.22,tz+.44),.095,.27,steel)
    b.cyl('MistFilter',(x+.19,1.33,z),.111,.52,AL)
    pipe_run(b,'MistFilterDischarge',[(x+.19,1.58,z),(x+.19,1.82,z),(5.50,1.82,z),(5.50,.42,z),(5.50,.42,-3.02),(-.44,.42,-3.02),(-.44,.98,-3.02)],.044,steel)
    # Four chained bottles, their regulators and independent metering tubes.
    gx,gz=6.00,-2.22
    frame(b,'GasBottleRack',gx,gz,1.40,.68,1.59)
    plate(b,'BottlePan',gx,.30,gz,1.55,.12,.82,steel)
    for j in range(4):
        xx=gx+(j-1.5)*.313
        b.cyl('ProcessGasCylinder',(xx,1.12,gz),.142,1.55,AL)
        b.cyl('BottleShoulder',(xx,1.93,gz),.119,.13,steel)
        b.cyl('BottleNeck',(xx,2.048,gz),.053,.13,steel)
        for yy in [1.42,1.74]:b.cyl('BottleIdentityBand',(xx,yy,gz),.144,.051,[forged,blue,led_teal,lining][j])
        valve(b,'CylinderValve',(xx,2.16,gz),'y',.034,wheel_r=.06,m=steel)
        pipe_run(b,'RegulatorPigtail',[(xx,2.18,gz),(xx,2.27,gz),(xx,2.27,gz-.24),(xx,2.44,gz-.24)],.021,AL)
        # Each pair of like bottles feeds one regulator block; the two gases stay separate.
        outlet_x=gx+(-.32 if j<2 else .32)
        pipe_run(b,'RegulatorRail',[(xx,2.44,gz-.24),(xx,2.52,gz-.24),(outlet_x,2.52,gz-.24)],.023,AL)
        plate(b,'BottleRegulator',xx,2.45,gz-.234,.088,.117,.075,steel)
        gauge(b,'GasGauge',(xx,2.47,gz-.17),'z',.072,m=steel,face=porcelain)
    for yy in [.94,1.55]:
        pts=[(gx-.71+j*.142,yy-.056*math.sin(math.pi*j/10),gz+.158) for j in range(11)]
        lean_tube(b,'BottleRestraint',pts,.022,8,forged)
    for dx in [-.68,.68]:plate(b,'GasPanelUpright',gx+dx,1.56,gz-.30,.061,2.60,.063,steel)
    plate(b,'RegulatorPanel',gx,2.51,gz-.30,1.44,.52,.068,steel)
    for j in range(2):
        xx=gx+(-.32 if j==0 else .32)
        plate(b,'GasMeterBlock',xx,2.54,gz-.23,.15,.15,.095,steel)
        h=2.55+j*.20
        v=-.28+j*.22
        tip=world((2.73,h,v))
        elbow=world((3.17+j*.12,h,v))
        pipe_run(b,'MeteredChamberGas',[(xx,2.60,gz-.24),(xx,2.77+j*.12,gz-.24),(xx,2.77+j*.12,gz+.45),(elbow[0],2.77+j*.12,gz+.45),(elbow[0],h,gz+.45),elbow,tip],.024,AL)
        rod(b,'GasPenetration',tip,world((2.81,h,v)),.060,steel)
    panel(b,'MassFlow',gx+.38,2.59,gz-.21,.42,.25)


def recovery(b):
    x,z=-.45,-2.78
    plate(b,'RecoveryPad',x,.32,z,1.31,.18,1.32,stone)
    flange(b,'ColumnBase',(x,.479,z),'y',.525,.108,12,steel)
    for cy,r,h,m in [(1.16,.435,1.29,steel),(2.70,.475,1.82,AL),(4.13,.475,1.04,blue),(4.98,.48,.70,blue)]:
        b.cyl('RecoveryStage',(x,cy,z),r,h,m,n=lod_pick(b,64,40,24))
    for yy,r in [(.62,.47),(1.78,.50),(3.61,.51),(4.65,.51),(5.35,.51)]:
        flange(b,'RecoverySeam',(x,yy,z),'y',r,.065,10,AL)
    for yy in [2.37,3.93]:
        flange(b,'FilterAccess',(x,yy,z+.463),'z',.236,.065,10,steel)
        pipe_run(b,'LidHandle',[(x-.09,yy,z+.51),(x-.09,yy,z+.59),(x+.09,yy,z+.59),(x+.09,yy,z+.51)],.018,AL)
    panel(b,'DifferentialPressure',x,1.64,z+.456,.37,.29)
    for j in [0,1]:
        dx=(j-.5)*.19
        pipe_run(b,'PressureImpulseTube',[(x+dx,1.62,z+.475),(x+dx,1.62,z+.585),(x+.37+j*.057,1.62,z+.585),(x+.37+j*.057,2.05+j*.93,z+.585),(x+.37+j*.057,2.05+j*.93,z+.21)],.014,steel)
    fx=x-.43
    pipe(b,'CleaningHoodDuct',[(-3.6,3.18,-1.8),(-3.6,3.64,-1.8),(-2.65,3.64,-1.8),(fx,3.64,-1.8),(fx,3.64,z),(fx,1.11,z)],.155,AL,bend=.27)
    for xx in [-3.07,-2.47,-1.87,-1.27]:
        annulus(b,'DuctJoint',(xx,3.64,-1.8),'x',.152,.174,.045,steel,n=lod_pick(b,28,18,12))
    b.cyl('FanVolute',(fx,1.02,z),.288,.39,steel,axis='x')
    flange(b,'FanOutlet',(x-.30,1.02,z),'x',.247,.085,8,AL)
    b.cyl('ExtractMotor',(fx-.29,1.02,z),.17,.28,forged,axis='x')
    for dx in [-.38,-.32,-.26]:annulus(b,'FanMotorFin',(fx+dx,1.02,z),'x',.16,.194,.033,steel,n=16)
    moving(b,'ExtractFan',(fx,1.02,z),lambda:b.cyl('ExtractImpeller',(fx,1.02,z),.239,.103,AL,axis='x'))
    plate(b,'FanPedestal',fx,.66,z,.46,.60,.46,steel)
    # Separate clean-side riser and boundary outlet downstream of the media.
    b.cyl('ExhaustRiser',(x,6.60,z),.169,2.49,AL,n=lod_pick(b,48,28,16))
    for yy in [5.44,6.15,7.17,7.77]:flange(b,'StackJoint',(x,yy,z),'y',.198,.043,6,steel)
    for dx in [-.135,.135]:plate(b,'CowlBracket',x+dx,7.91,z,.031,.21,.053,steel)
    n=lod_pick(b,42,26,14)
    pts=[(x+.293*math.cos(i*math.tau/n),7.995,z+.293*math.sin(i*math.tau/n)) for i in range(n)]+[(x,8.17,z)]
    surface(b,'RainCowl',pts,[(i,(i+1)%n,n) for i in range(n)],AL,True)
    end=port_back('fume_out')
    pipe(b,'CleanExhaustBranch',[(x,5.63,z),(x,5.63,-3.53),(0,5.63,-3.53),(0,3.20,-3.53),end],.163,AL,bend=.23)
    flange(b,'CleanTee',(x,5.63,z-.21),'z',.196,.054,8,AL)


def fence(b,n,p,q):
    a,c=Vector(p),Vector(q)
    span=(c-a).length
    for point in [a,c]:
        xx,zz=point
        bolted_foot(b,n,xx,zz,.144,.144)
        plate(b,n+'_Post',xx,1.205,zz,.061,1.91,.061,steel)
    along=(c-a).normalized()
    for yy in [.47,1.24,2.10]:
        b.beam(n+'_Rail',(a.x,yy,a.y),(c.x,yy,c.y),.041,steel)
    divisions=max(1,round(span/lod_pick(b,.105,.164,.40)))
    for i in range(1,divisions) if b.lod!='far' else ():
        t=i/divisions
        xx,zz=a+along*t*span
        plate(b,n+'_MeshWire',xx,1.282,zz,.012,1.62,.012,steel)
    for i in range(lod_pick(b,13,9,3)):
        yy=.56+i*1.44/lod_pick(b,13,9,3)
        b.beam(n+'_MeshWire',(a.x,yy,a.y),(c.x,yy,c.y),.012,steel)


def link_casting(b,n,p,q,r1,r2):
    p,q=Vector(p),Vector(q)
    ax=(q-p).normalized()
    side=ax.cross(Vector((1,0,0))).normalized()
    cross=ax.cross(side).normalized()
    vs=[]
    for ctr,r in [(p,r1*.78),(p+(q-p)*.14,r1),(q-(q-p)*.13,r2),(q,r2*.78)]:
        for i in range(8):
            ang=(i+.5)*math.tau/8
            vs.append(tuple(ctr+r*(side*math.cos(ang)+cross*math.sin(ang)*.85)))
    fs=[(j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i) for j in range(3) for i in range(8)]
    surface(b,n,vs,fs+[tuple(range(7,-1,-1)),tuple(range(24,32))],robot_orange,False)


def transfer_cell(b):
    z=1.83
    for zz in [z-.27,z+.27]:
        plate(b,'RobotSlideBed',.06,.365,zz,4.11,.25,.156,steel)
        plate(b,'RobotGuide',.06,.518,zz,4.09,.062,.083,AL)
        for xx in [-1.89,-.87,.06,.98,1.99]:
            plate(b,'RobotBedFoot',xx,.275,zz,.23,.091,.32,steel)
    x=-.96
    plate(b,'LinearCarriage',x,.603,z,.76,.14,.72,steel)
    b.cyl('RobotPedestal',(x,.841,z),.288,.40,forged)
    flange(b,'PedestalFlange',(x,1.039,z),'y',.347,.074,10,steel)
    tx,tz=-.22,2.98
    frame(b,'IndexerFrame',tx,tz,1.01,.89,.72)
    b.cyl('IndexTurntable',(tx,.855,tz),.672,.24,steel,n=lod_pick(b,56,32,18))
    annulus(b,'IndexTableRim',(tx,.99,tz),'y',.63,.686,.047,AL,n=lod_pick(b,56,32,18))
    for dx in [-.324,.324]:
        fixture(b,'ToolMagazine',tx+dx,1.003,tz,.31)
    def arm():
        shoulder=(x,1.42,z)
        elbow=(-1.18,2.21,2.01)
        wrist=(-.52,1.81,2.89)
        b.cyl('Accent_Robot_Turret',(x,1.17,z),.256,.207,robot_orange)
        link_casting(b,'RobotShoulderCasting',(x,1.23,z),shoulder,.23,.205)
        for n,p,q,ra,rb in [('UpperArm',shoulder,elbow,.181,.152),('Forearm',elbow,wrist,.145,.097)]:
            link_casting(b,n,p,q,ra,rb)
        for j,(p,r) in enumerate([(shoulder,.184),(elbow,.17),(wrist,.105)]):
            b.cyl('ServoHousing',p,r,.295 if j!=2 else .18,robot_orange,axis='x')
            px,yy,zz=p
            for sign in [-1,1]:
                b.cyl('ServoReducer',(px+sign*(.153 if j!=2 else .096),yy,zz),r*.79,.044,forged,axis='x')
                if b.lod=='near':
                    for k in range(6):
                        a=math.tau*k/6
                        b.cyl('ReducerFastener',(px+sign*(.18 if j!=2 else .123),yy+r*.62*math.cos(a),zz+r*.62*math.sin(a)),.012,.026,steel,axis='x',n=6)
                b.cyl('ServoCover',(px+sign*(.178 if j!=2 else .120),yy,zz),r*.55,.021,steel,axis='x')
        b.cyl('GripperRoll',(-.52,1.695,2.89),.080,.17,steel)
        plate(b,'ToolGripper',-.52,1.593,2.928,.185,.094,.153,forged)
        for dx in [-.064,.064]:
            plate(b,'GripperJaw',-.52+dx,1.493,2.955,.026,.148,.052,steel)
        lean_tube(b,'Accent_DressPack_Main',[(x-.22,1.19,z-.07),(x-.23,1.52,z-.11),(-1.38,2.28,1.94),(-1.25,2.40,2.08),(-1.04,2.26,2.31),(-.61,1.99,2.83),(-.57,1.80,2.89)],.043,10,cable_black)
    moving(b,'LoadRobot',(x,1.08,z),arm)
    # The telescoping clean dock lets the rail-mounted robot collect only dry jigs.
    for xx in [-1.22,-.74]:
        plate(b,'ExchangeSlide',xx,1.013,-.31,.051,.054,1.03,AL)
    plate(b,'DryJigNest',-.98,1.07,.13,.67,.067,.32,steel)
    # Carrier exchange is interlocked with the chamber door. The arm parks outside its arc.
    for pp,qq in [((-1.94,.31),(-1.94,1.51)),((-1.94,1.51),(-1.94,3.71)),((-1.94,3.71),(-.91,3.71)),((1.01,3.71),(2.87,3.71)),((2.87,3.71),(2.87,3.53)),((2.87,2.92),(2.87,2.32)),((2.87,2.32),(3.54,1.17)),((-1.94,.31),(-1.34,.31)),((-1.34,.31),(-1.34,-.31)),((-1.34,-1.29),(-1.34,-1.79)),((-1.34,-1.79),(3.04,-1.79)),((3.04,-1.79),(3.04,-1.27))]:
        fence(b,'RobotGuard',pp,qq)
    # A short interlocked transfer hatch joins the cleaning rail to the dry dock.
    for zz in [-1.29,-.31]:plate(b,'DockJamb',-1.34,1.26,zz,.12,1.92,.12,safety_yellow)
    plate(b,'DockLintel',-1.34,1.93,-.80,.14,.57,.98,steel)
    plate(b,'DockGuardUnderTray',-1.34,.67,-.80,.13,.84,.93,steel)
    for xx in [-.88,1.00]:
        plate(b,'CurtainFoot',xx,.306,3.70,.157,.147,.187,steel)
        plate(b,'Accent_LightCurtain_Post',xx,1.14,3.70,.073,1.60,.080,safety_yellow)
        plate(b,'CurtainOptics',xx,1.19,3.744,.040,1.35,.010,forged)
        for j in range(7):plate(b,'CurtainLens',xx,.65+j*.17,3.754,.023,.025,.011,led_teal)
    # External controls face the clear east service aisle.
    px,pz=3.34,1.98
    bolted_foot(b,'ControlStation',px,pz,.32,.34)
    plate(b,'ControlStationPost',px,1.09,pz,.121,1.66,.14,steel)
    panel(b,'CellHMI',px,1.78,pz,.57,.69)
    b.cyl('EmergencyStop',(px+.16,1.56,pz+.101),.041,.051,signal_red,axis='z')
    b.cyl('TowerBeaconPost',(px,2.76,pz),.038,1.36,steel)
    for j,m in enumerate([beacon_green,beacon_amber,signal_red]):
        yy=3.40+j*.129
        b.cyl('Accent_Signal_Lamp',(px,yy,pz),.072,.109,m)
        b.cyl('SignalSeparator',(px,yy+.057,pz),.077,.022,forged)


def discharge(b):
    # Guarded small-part conveyor receives coated tools from the robot, turns twice
    # on pop-up transfer wheels, and feeds the east edge rollers at the same height.
    x0,x1=1.16,6.48
    z0,z1=3.22,-1.00
    for x,z,w,d in [((x0+x1)/2,z0,x1-x0,.43),(x1,(z0+z1)/2,.43,z0-z1)]:
        plate(b,'DischargeDriveBed',x,.69,z,w,.17,d,steel)
    for xx in [1.36,2.59,3.86,5.15,6.44]:
        plate(b,'PalletLanePedestal',xx,.455,z0,.093,.45,.26,steel)
    for zz in [-.89,.24,1.46,2.58]:
        plate(b,'PalletLanePedestal',x1,.455,zz,.26,.45,.090,steel)
    for axis,count in [('z',lod_pick(b,40,26,14)),('x',lod_pick(b,30,20,10))]:
        for j in range(count):
            t=(j+.5)/count
            xx=x0+t*(x1-x0-.24) if axis=='z' else x1
            zz=z0 if axis=='z' else z1+.23+t*(z0-z1-.46)
            b.cyl('FinishTransferRoll',(xx,.768,zz),.031,.39,AL,axis=axis,n=lod_pick(b,12,8,5))
    for zz in [z0,z1]:
        plate(b,'RightAngleDeck',x1,.762,zz,.43,.051,.43,steel)
        for dx in [-.13,0,.13]:
            for dz in [-.13,0,.13]:b.cyl('RightAngleWheel',(x1+dx,.779,zz+dz),.027,.065,AL,axis='z',n=10)
    for dz in [-.27,.27]:plate(b,'ExchangeTunnelSide',2.98,.96,z0,1.40,.46,.040,steel)
    plate(b,'TunnelCover',2.98,1.197,z0,1.40,.044,.57,steel)
    plate(b,'TunnelGuardAbove',2.87,1.68,z0,.044,.93,.59,cabinet_grey)
    for dz in [-.288,.288]:plate(b,'TunnelSafetyTrim',2.98,1.19,z0+dz,1.40,.054,.032,safety_yellow)
    plate(b,'TunnelGuardBelow',2.87,.47,z0,.049,.48,.60,steel)
    plate(b,'CoatedPartPallet',1.46,.825,z0,.47,.048,.33,steel)
    for j in range(4):b.cyl('FinishedCutter',(1.30+j*.092,.909,z0),.032,.127,AL)


def wet_services(b):
    # One valve pair per common service. The polished-water circuit has its own pump and return.
    x,z=-4.23,2.34
    frame(b,'DosingStand',x,z,1.86,.34,1.57)
    plate(b,'ValveBackplate',x,1.18,z,1.92,.92,.064,steel)
    for j,(key,mat) in enumerate([('alkali_in',steel),('solvent_in',signal_red),('water_in',AL)]):
        sx=x-.74+j*.32
        mouth=port_back('liquor_area__'+key)
        lane=3.46+j*.106
        yy=.52+j*.14
        pipe_run(b,'ProcessSupply',[mouth,(mouth[0],mouth[1],lane),(mouth[0],yy,lane),(sx,yy,lane),(sx,yy,z+.155),(sx,1.50,z+.155)],.032,AL)
        for yv in [.93,1.28]:valve(b,'DiaphragmValve',(sx,yv,z+.155),'y',.031,stem='z',stem_length=.063,wheel_r=.062,m=mat)
        plate(b,'TagPlate',sx,1.47,z+.073,.15,.071,.015,AL)
        dest=WET[j]+.10
        if j<2:
            px=x+.31+j*.37
            plate(b,'MeterPumpBody',px,.75,z+.09,.24,.29,.19,blue)
            b.cyl('DiaphragmHead',(px,.75,z+.224),.096,.09,AL,axis='z')
            pipe_run(b,'DosingPumpSuction',[(sx,1.50,z+.155),(sx,1.61,z+.155),(sx,1.61,z+.03-j*.06),(px,1.61,z+.03-j*.06),(px,.85,z+.03-j*.06),(px,.85,z+.21)],.024,AL)
            feed=(px,.68,z+.22)
        else:feed=(sx,1.50,z+.155)
        elevation=.38+j*.084
        target_z=-.276-j*.05
        pipe_run(b,'IndividualBathFeed',[feed,(feed[0],feed[1],z+.31+j*.055),(feed[0],elevation,z+.31+j*.055),(dest,elevation,z+.31+j*.055),(dest,elevation,target_z),(dest,1.77,target_z),(dest,1.77,-.44),(dest,1.68,-.44)],.027,AL)
    panel(b,'ValvePLC',x+.42,1.33,z+.082,.45,.31)
    px,pz=-2.81,2.36
    frame(b,'PolisherStand',px,pz,.64,.61,.52)
    b.cyl('PolishingCartridge',(px,1.12,pz),.135,1.09,AL)
    for yy in [.59,1.59]:flange(b,'CartridgeCap',(px,yy,pz),'y',.158,.068,8,steel)
    inlet=port_back('liquor_area__ultrapure_water_in')
    pipe_run(b,'DedicatedUPW',[inlet,(inlet[0],inlet[1],3.24),(px,inlet[1],3.24),(px,.70,3.24),(px,.70,pz+.12)],.028,AL)
    liquid_drive(b,'UPWRecirc',px-.26,.67,pz-.42)
    pipe_run(b,'PolisherOutlet',[(px,1.65,pz),(px,1.78,pz),(px-.44,1.78,pz),(px-.44,.67,pz),(px-.44,.67,pz-.42),(px-.31,.67,pz-.42)],.030,AL)
    dx=WET[-1]-.21
    pipe_run(b,'PolishedWaterLoop',[(px-.26,.76,pz-.42),(px-.26,.85,pz-.42),(dx,.85,pz-.42),(dx,.85,-.26),(dx,1.82,-.26),(dx+.26,1.82,-.26),(dx+.26,.77,-.26),(dx+.26,.77,pz),(px+.13,.77,pz)],.029,AL)
    pipe_run(b,'FinalRinseOnly',[(dx+.12,1.82,-.26),(dx+.12,1.82,-.51),(dx+.12,1.694,-.51)],.023,AL)
    panel(b,'Resistivity',px,1.38,pz+.154,.25,.22)
    x,z=5.88,-3.23
    plate(b,'SkimmerSumpCurb',x,.409,z,1.57,.35,1.13,stone)
    plate(b,'SumpOpening',x,.593,z,1.43,.024,1.01,forged)
    grate(b,'SumpGrate',x,.622,z,1.44,1.0)
    plate(b,'SkimmerWeir',x-.49,.653,z,.06,.07,.93,AL)
    b.cyl('SumpSpindle',(x,.97,z),.099,.69,AL)
    flange(b,'SumpFoot',(x,.66,z),'y',.184,.064,8,steel)
    b.cyl('DrainMotor',(x,1.41,z),.154,.32,steel)
    for j in range(4):annulus(b,'SumpMotorFin',(x,1.31+j*.067,z),'y',.15,.179,.025,AL,n=18)
    tip=port_back('spent_out')
    pipe_run(b,'SpentDischarge',[(x+.06,.85,z),(tip[0],.85,z),(tip[0],tip[1],z-.15),tip],.054,AL)
    plate(b,'SumpMeterStand',x+.55,1.05,z+.42,.07,1.64,.063,steel)
    panel(b,'LevelPH',x+.55,1.75,z+.42,.34,.31)


def cooling_racks(b):
    for x,z in [(-5.93,1.45),(-5.94,2.80),(5.64,.12)]:
        frame(b,'CoolingRack',x,z,1.12,.61,1.52)
        for yy in [.51,.94,1.50]:
            grate(b,'RackTray',x,yy,z,1.11,.60)
            for j in range(lod_pick(b,7,5,2)):
                xx=x+(j+.5-lod_pick(b,7,5,2)/2)*.94/lod_pick(b,7,5,2)
                for dz in ([-.14,.14] if b.lod!='far' else [0]):
                    b.cyl('StoredToolShank',(xx,yy+.125,z+dz),.030,.21,AL,n=lod_pick(b,12,8,5))
                    b.cyl('StoredCutterHead',(xx,yy+.261,z+dz),.047,.107,steel,n=lod_pick(b,12,8,5))


def build_g4(b):
    slab_and_rollers(b)
    wash_line(b)
    placed(b,vessel_space,lambda:vessel(b))
    coating_services(b)
    recovery(b)
    transfer_cell(b)
    discharge(b)
    wet_services(b)
    cooling_racks(b)
    for ob in b.col.objects:
        if ob.type=='MESH' and stone in list(ob.data.materials):
            industrial_finishes.concrete_uv(ob)


export_candidate(build_g4,port_markers())
