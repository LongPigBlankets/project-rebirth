"""Modern vacuum brazing package. Closed process circuits and a parked open loading pose."""

def dished(b,n,c,axis,r,depth,m):
 N=lod_pick(b,72,40,24);K=lod_pick(b,14,9,5);vs=[];fs=[]
 for j in range(K+1):
  theta=j*(math.pi/2)/K;rr=r*math.cos(theta);dep=depth*math.sin(theta)
  for i in range(N):
   t=i*math.tau/N;u=rr*math.cos(t);v=rr*math.sin(t)
   vs.append((c[0]+dep,c[1]+u,c[2]+v) if axis=='x' else (c[0]+u,c[1]+v,c[2]+dep))
 for j in range(K):
  for i in range(N):fs.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
 return surface(b,n,vs,fs,m,True)

def g4_chamber(b):
 cx=1.40;cy=1.72;cz=-.35;r=1.08
 # Continuous long load-rail / saddle structure is the process hero.
 for zz in [cz-.43,cz+.43]:
  box(b,'Hero_LoadRail',(.02,.66,zz),(7.34,.15,.12),SAT)
  for xx in [-3.4,-2.2,-.8,.8,2.5,3.5]:
   box(b,'LoadRailFoot',(xx,.45,zz),(.25,.30,.30),CAST)
   bolt(b,'LoadRailAnchor',(xx,.61,zz+.1),'y',.025,BLACK)
 for xx in [.30,2.50]:
  box(b,'Hero_ChamberFooting',(xx,.43,cz),(1.0,.28,2.0),STONE,.025)
  for dz in [-.78,.78]:
   taper(b,'Hero_ChamberSaddle',(xx,.57,cz+dz),(.50,.40),(.30,.25),.55,SAT)
   b.beam('SaddleGusset',(xx-.19,.59,cz+dz),(xx,1.12,cz+dz*.72),.07,SAT)
  annulus(b,'SaddleBand',(xx,cy,cz),'x',r+.012,r+.065,.18,SAT,n=lod_pick(b,64,36,20))
 annulus(b,'Hero_VacuumShell',(cx,cy,cz),'x',.985,r,3.0,SAT,n=lod_pick(b,88,48,24))
 # Closed dished rear, open mouth with machined seal groove and clamp ring.
 dished(b,'RearDishedHead',(2.90,cy,cz),'x',r,.36,SAT)
 for x,inner,outer,depth,m in [(-.10,.94,1.18,.13,SAT),(-.18,.96,1.01,.025,BLACK),(-.22,1.03,1.14,.07,SAT)]:
  annulus(b,'ChamberMouthRing',(x,cy,cz),'x',inner,outer,depth,m,n=lod_pick(b,88,48,24))
 for j in range(lod_pick(b,24,12,8)):
  a0=j*math.tau/lod_pick(b,24,12,8);y=cy+1.14*math.cos(a0);z=cz+1.14*math.sin(a0)
  cyl(b,'DoorClampLug',(-.23,y,z),.055,.12,BLACK,'x',8)
  bolt(b,'DoorClampBolt',(-.31,y,z),'x',.028,STEEL)
 # Reflector shields, graphite hot zone and hearth rollers visible through bore.
 for x in [.03,.17,.31]:annulus(b,'ReflectorShield',(x,cy,cz),'x',.83,.95,.025,STEEL,n=lod_pick(b,64,36,20))
 annulus(b,'GraphiteHotZone',(1.3,cy,cz),'x',.82,.85,2.30,BLACK,n=lod_pick(b,64,36,20))
 for y in [cy-.65,cy+.65]:
  for zz in [cz-.36,cz,cz+.36]:
   shaft(b,'HotZoneElement',(.17,y,zz),(2.4,y,zz),.022,STEEL)
   for xx in [.3,1.4,2.35]:cyl(b,'CeramicStandoff',(xx,y,zz),.04,.07,refractory)
 for xx in [.1,.6,1.1,1.6,2.1,2.6]:cyl(b,'FurnaceHearthRoller',(xx,1.03,cz),.07,1.0,STEEL,'z',16)
 # Segmented orange upper jackets, below paint budget.
 for i in range(5):
  x=.20+i*.54
  pts=[];faces=[];N=lod_pick(b,20,12,8)
  for xx in [x,x+.48]:
   for j in range(N+1):
    t=-1.55+j*3.10/N;pts.append((xx,cy+1.105*math.cos(t),cz+1.105*math.sin(t)))
  for j in range(N):faces.append((j,j+1,N+2+j,N+1+j))
  surface(b,'OrangeServiceJacket',pts,faces,blue,True)
  for zz in [cz-.56,cz+.56]:
   for yy in [cy+.91]:bolt(b,'JacketFastener',(x+.24,yy,zz),'y',.022,BLACK)
 # Small circular wall inspection/sensor bosses on the SOUTH wall.
 for xx in [.55,1.45,2.25]:
  cyl(b,'ChamberInstrumentNozzle',(xx,cy,cz+r+.04),.13,.15,SAT,'z')
  flange(b,'ChamberInstrumentFlange',(xx,cy,cz+r+.14),'z',.17,.045,8,SAT)
  cyl(b,'InspectionWindow',(xx,cy,cz+r+.17),.10,.018,BLACK,'z')
  route(b,'ThermocoupleLead',[(xx,cy,cz+r+.18),(xx,cy-.4,cz+r+.27),(xx,.48,cz+r+.27)],.016,cable_black)
 # Door hinge anchored to chamber flange; 90 degree parked door on south side.
 hx=-.15;hz=.85;dcx=-1.35;dcz=.85
 for yy in [.78,2.66]:
  box(b,'DoorHingeSeat',(hx,yy,.72),(.28,.20,.36),SAT)
  cyl(b,'DoorHingePin',(hx,yy,hz),.075,.28,STEEL)
 for yy,seat in [(.78,1.02),(2.66,2.42)]:
  b.beam('DoorHingeGusset',(-.10,seat,.30),(hx,yy,hz),.16,SAT)
 shaft(b,'DoorHingeMast',(hx,.64,hz),(hx,2.84,hz),.06,SAT)
 def door():
  for yy in [.84,2.60]:b.beam('DoorSwingArm',(hx,yy,hz),(dcx+.35,yy,dcz),.10,SAT)
  annulus(b,'Hero_DoorRim',(dcx,cy,dcz),'z',1.01,1.17,.12,SAT,n=lod_pick(b,88,48,24))
  dished(b,'DishedDoorSkin',(dcx,cy,dcz+.10),'z',1.06,.22,SAT)
  annulus(b,'DoorSeal',(dcx,cy,dcz-.075),'z',1.02,1.045,.025,BLACK,n=lod_pick(b,80,40,24))
  for j in range(lod_pick(b,24,12,8)):
   t=math.tau*j/lod_pick(b,24,12,8);bolt(b,'DoorRimBolt',(dcx+1.115*math.sin(t),cy+1.115*math.cos(t),dcz+.10),'z',.028,BLACK)
 moving(b,'ChamberDoor',(hx,cy,hz),door)
 # Fully retracted load car, beyond parked door's west edge.
 def car():
  x=-2.78
  box(b,'LoadCarChassis',(x,.94,cz),(1.10,.14,1.0),CAST)
  for xx in [x-.43,x+.43]:
   for zz in [cz-.43,cz+.43]:cyl(b,'LoadCarWheel',(xx,.80,zz),.10,.09,STEEL,'z',16)
  box(b,'LoadCarHearth',(x,1.05,cz),(1.03,.08,.84),BLACK)
  for yy in [1.10,1.40,1.70]:
   box(b,'FixtureBasketBase',(x,yy,cz),(.98,.035,.78),SAT)
   for zz in [cz-.40,cz+.40]:box(b,'BasketRail',(x,yy+.17,zz),(1.02,.025,.025),SAT)
   for j in range(4):
    for k in range(2):ring(b,'BrazeAssembly',(x-.35+j*.23,yy+.07,cz-.19+k*.38),'y',.065,.10,SAT)
  for xx in [x-.49,x+.49]:
   for zz in [cz-.4,cz+.4]:box(b,'BasketUpright',(xx,1.47,zz),(.03,.82,.03),SAT)
 moving(b,'LoadCar',(-2.78,.94,cz),car)

def g4_pumps(b):
 # Pump-down train on the front-right: chamber -> gate -> diffusion -> roots -> backing.
 stand(b,'VacuumPumpSkid',1.30,1.60,2.30,.70,.58,SAT)
 for x in [.35,2.1]:
  box(b,'PumpSkidFoot',(x,.47,1.6),(.30,.27,.80),SAT)
 cyl(b,'DiffusionMount',(2.05,.64,1.60),.25,.08,SAT)
 cyl(b,'DiffusionPump',(2.05,1.10,1.60),.22,.90,SAT)
 for yy in [.72,.91,1.12,1.36]:ring(b,'DiffusionCoolingFin',(2.05,yy,1.60),'y',.245,.035,SAT)
 route(b,'VacuumHighManifold',[(2.05,1.72,.73),(2.05,1.72,1.60),(2.05,1.55,1.60)],.15,SAT)
 for zz in [.9,1.30]:flange(b,'VacuumGateFlange',(2.05,1.72,zz),'z',.21,.05,8,SAT)
 box(b,'VacuumGateValve',(2.05,1.72,1.14),(.38,.38,.10),SAT)
 box(b,'GateActuator',(2.05,2.05,1.14),(.13,.33,.12),blue)
 for xx in [.85,1.35]:
  for zz in [1.46,1.74]:box(b,'RootsPumpFoot',(xx,.80,zz),(.16,.37,.12),SAT)
 cyl(b,'RootsBooster',(1.10,1.15,1.60),.22,.65,SAT,'x')
 for xx in [.76,1.43]:flange(b,'BoosterEnd',(xx,1.15,1.60),'x',.25,.06,8,SAT)
 route(b,'DiffusionForeline',[(2.05,.88,1.60),(1.7,.88,1.60),(1.7,1.15,1.60),(1.43,1.15,1.60)],.065,SAT)
 def rotor():cyl(b,'PumpStackDrive',(.40,.87,1.60),.20,.60,BLACK,'x')
 moving(b,'PumpStack',(.40,.87,1.60),rotor)
 for xx in [.05,.45]:box(b,'BackingPumpFoot',(xx,.64,1.60),(.13,.09,.42),SAT)
 box(b,'BackingPumpHousing',(.25,.86,1.60),(.55,.42,.45),blue)
 route(b,'BoosterBacking',[(.76,1.15,1.60),(.50,1.15,1.60),(.50,1.08,1.60),(.25,1.08,1.60)],.055,SAT)
 for j in range(lod_pick(b,12,6,3)):ring(b,'BackingMotorFin',(.13+j*.045,.87,1.60),'x',.205,.018,CAST)
 cyl(b,'PumpDischargeSpool',(.22,1.16,1.60),.045,.20,SAT)
 cyl(b,'OilMistFilter',(.22,1.45,1.60),.10,.43,SAT)
 route(b,'MistExhaust',[(.22,1.67,1.60),(.22,2.05,1.60),(.22,2.05,1.95),(.22,3.2,1.95),(.22,3.2,-2.42)],.045,SAT)
 for xx in [.5,.9,1.3]:
  gauge(b,'Accent_Instrumentation_Vacuum',(xx,1.66,1.99),'z',.085,m=STEEL)
  route(b,'GaugeManifoldBranch',[(xx,1.57,1.99),(xx,1.48,1.99),(1.1,1.48,1.99),(1.1,1.15,1.82)],.015,SAT)
 for xx in [.45,1.42]:box(b,'GaugeRailStand',(xx,1.17,1.99),(.035,.84,.035),SAT)
 box(b,'GaugeMountRail',(.94,1.59,1.99),(1.12,.045,.045),SAT)

def g4_quench(b):
 # Closed externally recirculated inert gas loop. Two separate wall nozzles.
 x=2.57;z=-2.12
 stand(b,'QuenchSkid',x,z,1.15,1.20,.65,SAT)
 box(b,'BlowerFoot',(x,.76,z),(.42,.18,.45),SAT)
 cyl(b,'BlowerCase',(x,1.16,z),.36,.42,SAT,'z')
 def blower():cyl(b,'BlowerMotor',(x,1.16,z-.32),.21,.34,BLACK,'z')
 moving(b,'QuenchBlower',(x,1.16,z),blower)
 for j in range(lod_pick(b,12,6,3)):ring(b,'QuenchMotorFin',(x,1.16,z-.45+j*.025),'z',.22,.015,CAST)
 box(b,'HeatExchanger',(x,2.0,z),(1.10,.80,.60),blue,.015)
 if b.lod!='far':
  batch(b,'HeatExchangerFins',[((x-.48+i*.035,2.0,z+.31),(.012,.67,.04)) for i in range(lod_pick(b,28,14,7))],BLACK)
 for xx in [x-.50,x+.50]:box(b,'ExchangerStand',(xx,1.36,z),(.07,1.37,.07),SAT)
 route(b,'QuenchHotReturn',[(2.30,2.33,-1.23),(2.30,2.33,-1.55),(2.57,2.33,-1.55),(2.57,2.10,-1.82)],.14,SAT)
 route(b,'ExchangerToBlower',[(2.57,1.60,-2.12),(2.57,1.50,-2.12)],.14,SAT)
 # Blower outlet rises above rack, returns down to the chamber's upper wall.
 route(b,'QuenchColdReturn',[(2.93,1.16,-2.12),(3.40,1.16,-2.12),(3.40,1.16,-1.50),(3.40,5.25,-1.50),(1.65,5.25,-1.50),(1.65,2.95,-1.50),(1.65,2.95,-.35),(1.65,2.80,-.35)],.19,SAT)
 for xx in [1.65,3.40]:
  foot(b,'RiserFrame',xx,-1.77,.27,.30)
  box(b,'RiserSupport',(xx,2.83,-1.77),(.07,5.06,.07),SAT)
  for yy in ([3.55,4.8] if xx==1.65 else [1.55,3.55,4.8]):
   b.beam('RiserStandOff',(xx,yy,-1.77),(xx,yy,-1.50),.035,SAT)
   annulus(b,'RiserClamp',(xx,yy,-1.50),'y',.195,.22,.05,BLACK)
 for p,axis in [((2.3,2.33,-1.35),'z'),((2.57,2.2,-1.78),'z'),((1.65,2.86,-.35),'y'),((3.4,3.55,-1.50),'y')]:flange(b,'QuenchFlange',p,axis,.24,.055,10,SAT)
 # Reachable service cocks and discrete single-state stack indicator.
 for xx in [2.1,2.9]:
  valve(b,'Accent_Service_CoolingCock',(xx,1.6,-1.74),'y',.03,stem='z',stem_length=.11,wheel_r=.10,m=SAT)
  route(b,'CoolingWaterClosed',[(xx,1.85,-1.82),(xx,1.6,-1.74),(xx,.50,-1.74),(2.5,.50,-1.74)],.025,SAT)
 box(b,'ClosedCoolingPackage',(2.50,.62,-1.74),(.48,.28,.32),SAT)
 # Supported mast next to rack, green only lit; other lenses opaque.
 box(b,'StatusMast',(3.60,3.00,-2.56),(.07,5.4,.07),SAT)
 for i,m in enumerate([led_teal,BLACK,BLACK]):
  cyl(b,'Accent_Status_Lens',(3.60,5.47+i*.12,-2.56),.07,.10,m)
 for yy in [5.40,5.82]:cyl(b,'StatusCap',(3.60,yy,-2.56),.085,.035,BLACK)
 box(b,'Accent_Status_LED',(3.60,4.65,-2.51),(.04,.75,.025),led_teal)

def g4_robot(b):
 # One compact loading station; clean/bake operations are operator tended.
 x=-3.02;z=1.80
 cyl(b,'RobotPedestal',(x,.59,z),.34,.58,SAT)
 cyl(b,'Accent_Robot_Base',(x,.95,z),.29,.18,robot_orange)
 joints=[(x,1.05,z),(x,1.55,z),(-3.02,2.25,.75),(-2.78,1.92,-.18),(-2.78,1.80,-.35)]
 def robot():
  for i,(p,q) in enumerate(zip(joints,joints[1:])):
   b.beam('Accent_Robot_Link',p,q,.16 if i<2 else .11,robot_orange)
   cyl(b,'RobotJoint',p,.15 if i<2 else .10,.24,BLACK,'x')
   cyl(b,'RobotJointCap',(p[0]-.13,p[1],p[2]),.12 if i<2 else .08,.035,robot_orange,'x')
  for dx in [-.085,.085]:box(b,'RobotGripper',(-2.78+dx,1.75,-.35),(.035,.18,.08),SAT)
  route(b,'RobotDressPack',[(-3.15,1.07,1.80),(-3.15,1.58,1.80),(-3.15,2.33,.75),(-2.91,2.0,-.18),(-2.91,1.80,-.35)],.035,cable_black)
 moving(b,'RobotArm',(x,.95,z),robot)
 # Defined protected robot corner, open loading corridor at x>-2.3.
 for xx,zz in [(-3.72,.65),(-3.72,2.53),(-2.22,2.53)]:
  box(b,'Accent_Guard_Post',(xx,1.25,zz),(.055,1.90,.055),SAT if zz<1 else safety_yellow)
  box(b,'Accent_Guard_Foot',(xx,.34,zz),(.22,.08,.22),BLACK)
 for p,q in [((-3.72,.65),(-3.72,2.53)),((-3.72,2.53),(-2.22,2.53))]:
  for yy in [.48,2.15]:b.beam('GuardFrame',(p[0],yy,p[1]),(q[0],yy,q[1]),.045,SAT)
  b.beam('Accent_Guard_LED',(p[0],2.12,p[1]),(q[0],2.12,q[1]),.025,led_teal)
 # Narrow opaque wire mesh bars preserve silhouette without transparent sorting.
 for j in range(lod_pick(b,20,10,5)):
  zz=.70+j*1.78/(lod_pick(b,20,10,5)-1);box(b,'RobotGuardWire',(-3.72,1.3,zz),(.012,1.6,.012),BLACK)
 for xx in [-3.43,-2.12]:
  box(b,'Accent_LightCurtain_Post',(xx,1.22,.35),(.055,1.75,.07),SAT)
  box(b,'Accent_LightCurtain_Sensor',(xx,1.24,.40),(.023,1.48,.025),led_teal)
 # Reachable small preform rack immediately beside robot; no separate distant claim.
 stand(b,'PreformTable',-2.12,1.90,.65,.85,.90,SAT)
 for yy in [.96,1.14,1.32]:
  box(b,'PreformTray',(-2.12,yy,1.90),(.61,.025,.76),SAT)
  for j in range(4):ring(b,'PreformRing',(-2.30+j*.12,yy+.035,1.80),'y',.04,.018,STEEL)
 assert math.hypot(-2.78-x,-.35-z)<2.5
 # Load car stays beyond door sweep x<=-2.52; robot approaches along west side.
 assert -2.78+.55 < -1.35-1.17+.30

def g4_stations(b):
 oven(b,-2.70,-1.94,1.10,1.0,1.52)
 # Ultrasonic clean tank, framed basket and small overhead lift at NW.
 stand(b,'CleanStation',-1.25,-2.12,1.10,.95,.89,SAT)
 for zz in [-2.54,-1.70]:box(b,'CleanTankSide',(-1.25,1.12,zz),(1.10,.48,.06),SAT)
 for xx in [-1.78,-.72]:box(b,'CleanTankEnd',(xx,1.12,-2.12),(.06,.48,.85),SAT)
 box(b,'CleanTankBottom',(-1.25,.93,-2.12),(1.02,.06,.85),BLACK)
 for xx in [-1.80,-.70]:box(b,'BasketLiftPost',(xx,1.63,-2.48),(.055,1.72,.055),SAT)
 box(b,'BasketLiftBeam',(-1.25,2.46,-2.48),(1.25,.07,.07),SAT)
 cyl(b,'HoistMotor',(-1.25,2.36,-2.48),.10,.22,BLACK,'x')
 shaft(b,'BasketLiftCable',(-1.25,2.32,-2.48),(-1.25,1.57,-2.12),.012,cable_black)
 for zz in [-2.4,-1.84]:box(b,'CleanBasketRail',(-1.25,1.55,zz),(.82,.03,.03),SAT)
 for zz in [-2.40,-1.84]:box(b,'CleanBasketBottomRail',(-1.25,1.27,zz),(.85,.03,.03),SAT)
 for xx in [-1.66,-.84]:
  for zz in [-2.4,-1.84]:box(b,'BasketUprightTie',(xx,1.41,zz),(.025,.30,.025),SAT)
 b.beam('BasketLiftCrossbar',(-1.25,1.57,-2.40),(-1.25,1.57,-1.84),.035,SAT)
 for j in range(lod_pick(b,12,6,3)):box(b,'CleanBasketGrid',(-1.62+j*.067,1.27,-2.12),(.012,.02,.58),SAT)
 # Low cabinets in foreground preserve view of chamber/door/loading arm.
 for i in range(2):
  xx=-1.18+i*.79
  box(b,'ControlCabinet',(xx,.90,2.35),(.72,1.18,.53),CAB,.025)
  panel(b,'CabinetDoor',(xx,.92,2.63),(.66,1.07,.035),blue)
  handle(b,'CabinetLatch',(xx+.22,.89,2.67),(xx+.22,1.13,2.67),BLACK)
  for j in range(lod_pick(b,10,5,2)):box(b,'CabinetLouvre',(xx,.56+j*.043,2.66),(.45,.015,.015),BLACK)
  box(b,'Accent_Status_CabinetLED',(xx,1.40,2.67),(.25,.035,.022),led_teal)
  box(b,'Accent_Service_CabinetBadge',(xx,1.20,2.67),(.20,.08,.015),safety_yellow)
 # Analog-like recipe panel approved in modern concept; no invented readable labels.
 panel(b,'RecipePanel',(.05,1.25,2.63),(.42,.48,.045),CAB)
 box(b,'RecipeDisplay',(.05,1.32,2.66),(.27,.18,.02),BLACK)
 box(b,'Accent_Status_Display',(.05,1.32,2.675),(.20,.09,.01),led_teal)
 for dx in [-.12,0,.12]:cyl(b,'PanelControl',(dx+.05,1.1,2.68),.025,.03,BLACK,'z',12)
 stand(b,'LeakTest',1.35,2.30,1.05,.62,.96,SAT)
 for xx in [1.06,1.4,1.65]:
  cyl(b,'LeakTestCap',(xx,1.04,2.30),.07,.10,SAT)
  route(b,'SnifferTube',[(xx,1.08,2.30),(xx,1.25,2.30),(1.35,1.25,2.48)],.014,cable_black)
 box(b,'LeakTestInstrument',(1.35,1.17,2.53),(.32,.30,.18),CAB)
 gauge(b,'Accent_Instrumentation_Leak',(1.35,1.23,2.64),'z',.08,m=STEEL)
 # Pipe/gas tube rack tightly at rear centre; pressure fittings remain separate from vacuum.
 for xx in [.1,.38,.66,.94]:
  cyl(b,'GasTube',(xx,1.03,-2.65),.10,1.34,SAT)
  cyl(b,'GasTubeShoulder',(xx,1.72,-2.65),.08,.09,SAT)
  cyl(b,'GasTubeValve',(xx,1.82,-2.65),.025,.12,BLACK)
  ring(b,'GasTubeBand',(xx,1.42,-2.65),'y',.105,.12,safety_yellow)
  route(b,'GasTubeBranch',[(xx,1.85,-2.65),(xx,1.96,-2.65),(1.10,1.96,-2.65)],.014,SAT)
 for yy in [.57,1.37]:box(b,'GasBottleRestraint',(.52,yy,-2.52),(1.15,.055,.045),BLACK)
 for xx in [-.07,1.10]:box(b,'GasRackPost',(xx,1.03,-2.52),(.045,1.52,.045),SAT)
 route(b,'GasChargeLine',[(1.10,1.96,-2.65),(1.10,2.25,-2.65),(.55,2.25,-2.65),(.55,2.25,-1.30)],.025,SAT)
 flange(b,'GasChargeNozzle',(.55,2.25,-1.30),'z',.07,.04,6,SAT)

def g4(b):
 modern_base(b);transfers(b);g4_chamber(b);g4_pumps(b);g4_quench(b);g4_robot(b);g4_stations(b);exhaust(b);modern_details(b);finish(b)

export_candidate(g4,port_markers())
Path(a.output,'joining_engineering.json').write_text(json.dumps({'asset':SPEC['id'],'pose':'open chamber, fully retracted loadcar and robot loading; isolated pump/quench loops','door_hinge':[-.15,1.72,.85],'door_parked_center':[-1.35,1.72,.85],'loadcar_center':[-2.78,.94,-.35],'robot_base':[-3.02,.95,1.8],'robot_reach_m':2.5,'routes':ROUTES,'motion':'articulated rest pose, no complete cycle or pressure certification'},indent=2))
