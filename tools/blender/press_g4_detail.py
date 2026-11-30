"""TL5 HIP cell: clean alloy, integrated service equipment and robotic handling.
Retains the approved pressure reaction frame and open bottom-loading corridor.
"""
G4_ALLOY=paint('DarkAlloy');G4_WORK=paint('WorkingSteel')
industrial_finishes.bind(G4_ALLOY,project,'DarkAlloy');industrial_finishes.bind(G4_WORK,project,'WorkingSteel')

def g4_panel(b,n,p,size,m=BLACK):
 box(b,n,p,size,m,.007)
 back=p[2]<-1.0 or n.startswith('ControlRear')
 q=(p[0],p[1],p[2]+(-1 if back else 1)*(size[2]/2+.015))
 fixings(b,n+'Stud',q,size,'z',.024)

def g4_detail(b):
 # Clean bolted yoke face plates, fixed-frame seats and distinct machined load interfaces.
 for xx in [-1.93,.63]:
  for zz in [-1.155,.45]:
   for yy in [.82,2.28,4.85,5.32]:
    g4_panel(b,'YokeInterfacePlate',(xx,yy,zz),(.39,.36,.055),SATIN)
   for yy in [1.52,3.55]:g4_panel(b,'YokeServicePanel',(xx,yy,zz),(.32,.50,.035),BLACK)
  for zz in [-1.05,.35]:
   for dx in [-.29,.29]:cyl(b,'YokeFoundationNut',(xx+dx,.53,zz),.052,.13,BLACK,seg=6)
  box(b,'YokeAnchorSole',(xx,.46,-.35),(.76,.07,1.92),BLACK)
 for yy in [2.48,5.08]:
  ring(b,'BarrelMachinedSeat',(-.65,yy,-.35),'y',.845,.07,STEEL)
  bolt_circle(b,'BarrelSeatStud',(-.65,yy,-.35),'y',.74,16,.026,.13,BLACK)
 # Wedge actuators bridge to the already-retracted reaction wedges.
 for xx in [-1.64,.34]:
  annulus(b,'WedgeRodGland',(xx,2.43,-.405),'z',.039,.09,.055,BLACK)
  shaft(b,'WedgeExposedRod',(xx,2.43,-.405),(xx,2.43,-.11),.04,SATIN)
  for dx in [-.23,.23]:box(b,'WedgeGuideRail',(xx+dx,2.36,.0),(.05,.12,1.08),BLACK)
  box(b,'WedgePositionSensor',(xx+.25,2.46,.32),(.08,.08,.20),CAB)
 # Shroud seams and quarter-turn service fittings; fitted lower edge follows original taper.
 for xx in [-1.75,-.65,.45]:
  for zz in [-1.34,.64]:
   for yy in [5.64,5.98]:
    face=.70-(yy-5.57)*(.20/.56)
    pos=face+.025 if zz>-.35 else -.70-face-.025
    bolt(b,'ShroudSkinFastener',(xx,yy,pos),'z',.023)
 for xx in [-1.15,-.15]:
  for zz in [-.88]:
   box(b,'RoofHatchHinge',(xx,6.265,zz),(.16,.06,.07),BLACK)
 for xx in [-1.15,-.15]:
  pipe(b,'RoofServiceHandle',[(xx,6.27,-.10),(xx,6.37,-.10),(xx,6.37,.15),(xx,6.27,.15)],.019,BLACK)
 # Sensor conduit mount seats connect the fixed column face to its external cable route.
 for xx in [-1.93,.63]:
  for yy in [1.2,2.8,4.5]:box(b,'SensorMountStandOff',(xx,yy,.49),(.13,.09,.14),BLACK)
 # Fixed-frame gas line clips: no supports through pipe bores or vessel winding.
 for yy in [3.25,4.20,4.85]:
  box(b,'DeliveryPipeSeat',(.63,yy,-1.15),(.20,.12,.07),BLACK)
  b.beam('DeliveryPipeBracket',(.63,yy,-1.15),(1.15,yy,-1.4),.035,BLACK)
  ring(b,'DeliveryPipeClamp',(1.15,yy,-1.4),'y',.05,.04,BLACK)
 for yy in [1.2,2.75]:
  box(b,'ReturnPipeSeat',(.63,yy,.48),(.18,.12,.07),BLACK)
  b.beam('ReturnPipeBracket',(.63,yy,.48),(1.15,yy,.82),.035,BLACK)
  ring(b,'ReturnPipeClamp',(1.15,yy,.82),'y',.055,.04,BLACK)
 # Load-car wheel bearings, guided scissor joints and the distinct pressure-closure seal.
 def car_detail():
  for zz in [1.05,1.82]:
   shaft(b,'LoadCarAxle',(-1.17,.43,zz),(-.13,.43,zz),.045,BLACK)
   for xx in [-1.1,-.2]:
    box(b,'LoadCarBearing',(xx,.50,zz),(.18,.16,.22),BLACK)
    ring(b,'LoadCarWheelLip',(xx,.43,zz),'x',.14,.035,BLACK)
  for xx in [-1.05,-.25]:
   for yy,zz in [(.63,1.03),(.63,1.83),(.85,1.03),(.85,1.83),(.74,1.43)]:
    flange(b,'ScissorPivot',(xx,yy,zz),'x',.065,.05,6,BLACK)
  shaft(b,'ScissorLiftBarrel',(-.65,.64,1.08),(-.65,.70,1.32),.065,BLACK)
  shaft(b,'ScissorLiftRod',(-.65,.70,1.32),(-.65,.74,1.43),.035,SATIN)
  for xx in [-1.15,-.15]:box(b,'CarriageGuideBlock',(xx,.60,1.43),(.07,.14,.75),BLACK)
 moving(b,'LoadCar',(-.65,.54,1.43),car_detail)
 def closure_detail():
  cyl(b,'ClosureHandlingPlate',(-.65,.85,1.43),.36,.045,BLACK)
  for yy in [.91,1.025]:ring(b,'ClosureSealLand',(-.65,yy,1.43),'y',.34,.025,SATIN)
  annulus(b,'ClosureSealRing',(-.65,1.055,1.43),'y',.28,.304,.018,cable_black)
  bolt_circle(b,'ClosureRetainerStud',(-.65,.855,1.43),'y',.34,12,.018,.07,BLACK)
  for yy in [1.18,1.53,1.93]:
   for k in range(lod_pick(b,12,8,6)):
    aa=k*math.tau/lod_pick(b,12,8,6)
    cyl(b,'BasketRivet',(-.65+.24*math.cos(aa),yy,1.43+.24*math.sin(aa)),.012,.025,BLACK)
 moving(b,'ClosureLift',(-.65,.96,1.43),closure_detail)
 for xx in [-1.1,-.2]:
  for zz in [-.80,0,.8,1.6,2.38]:bolt(b,'LoadingRailAnchor',(xx,.39,zz),'y',.022)
  box(b,'LoadingRailStop',(xx,.40,2.43),(.17,.13,.07),BLACK)
 # Robot servo housings, joint encoders, held cable dress and an actual wrist gripper block.
 flange(b,'RobotBaseFlange',(-3.35,.30,.65),'y',.47,.08,12,BLACK)
 def robot_detail_tl5():
  for px,py,pz,r in [(-3.35,.95,.65,.25),(-3.65,2.24,.65,.22),(-1.55,2.30,1.43,.16)]:
   cyl(b,'RobotServoHousing',(px,py,pz-.18),r,.18,BLACK,'z')
   flange(b,'RobotEncoderCover',(px,py,pz-.285),'z',r*.72,.05,8,SATIN)
   for yy in [-.045,.045]:box(b,'RobotServoVent',(px,py+yy,pz-.318),(r*1.05,.018,.02),BLACK)
  for p in [(-3.55,1.90,.91),(-2.70,2.27,1.24),(-1.70,2.30,1.64)]:box(b,'RobotCableClip',p,(.11,.09,.09),BLACK)
  box(b,'RobotWristDrive',(-.65,2.10,1.43),(.27,.20,.20),robot_orange,.025)
  box(b,'RobotGripperSlide',(-.65,1.99,1.43),(.30,.07,.15),BLACK)
  for dx in [-.09,.09]:
   for yy in [1.94,2.04]:bolt(b,'GripperJawStud',(-.65+dx,yy,1.49),'z',.015)
  box(b,'RobotToolSensor',(-.65,2.12,1.56),(.10,.08,.07),CAB)
 moving(b,'RobotArm',(-3.35,.95,.65),robot_detail_tl5)
 # Glazing clamps and seated interlock units retain open feed/oven/basket transfer faces.
 for xx in [-4.25,-2.35]:
  for zz in [-.1,1.8]:
   box(b,'GuardPostFoot',(xx,.30,zz),(.18,.06,.18),BLACK)
   for yy in [.50,1.85]:box(b,'GuardGlassClamp',(xx,yy,zz),(.10,.09,.045),BLACK)
  box(b,'GuardInterlockReader',(xx,1.67,1.89),(.08,.15,.04),CAB)
  box(b,'Accent_Status_Guard',(xx,1.70,1.916),(.025,.04,.01),led_teal)
 # Recovery motor and compressor aligned at y1.05 with mounted coupling and seated feet.
 shaft(b,'RecoveryCouplingShaft',(3.01,1.05,-1.65),(3.225,1.05,-1.65),.065,SATIN)
 annulus(b,'RecoveryCouplingGuard',(3.12,1.05,-1.65),'x',.075,.115,.23,BLACK)
 for xx in [2.434,2.866]:
  box(b,'RecoveryMotorRiser',(xx,.585,-1.65),(.22,.15,.48),BLACK)
  for zz in [-1.82,-1.48]:cyl(b,'RecoveryMotorBolt',(xx,.77,zz),.028,.10,STEEL,seg=6)
 for xx in [3.32,3.68]:
  for zz in [-1.86,-1.44]:
   box(b,'CompressorMount',(xx,.63,zz),(.17,.24,.19),BLACK)
   cyl(b,'CompressorMountBolt',(xx,.78,zz),.03,.09,STEEL,seg=6)
 def compressor_detail():
  flange(b,'CompressorCrankCover',(3.79,1.05,-1.65),'x',.28,.055,12,BLACK)
  for zz in [-1.90,-1.40]:
   flange(b,'CompressorCylinderCap',(3.55,1.91,zz),'y',.16,.06,8,BLACK)
   for yy in [1.22,1.84]:ring(b,'CompressorCylinderSeat',(3.55,yy,zz),'y',.14,.055,BLACK)
 moving(b,'CompressorHead',(3.5,1.05,-1.65),compressor_detail)
 # Heat exchanger supported from fixed skid uprights above the motor envelope.
 b.beam('RecoveryShelfRail',(2.0,1.31,-2.40),(2.0,1.31,-1.0),.07,BLACK)
 box(b,'RecoveryHXShelf',(2.12,1.31,-1.35),(.28,.08,.76),BLACK)
 box(b,'RecoveryHXFrontSeat',(2.25,1.31,-1.08),(.58,.08,.14),BLACK)
 ring(b,'RecoveryFanGuard',(2.25,1.8,-.89),'z',.32,.05,BLACK)
 if b.lod!='far':
  for j in range(-5,6):
   off=j*.05;half=math.sqrt(max(0,.30**2-off**2))
   b.beam('RecoveryFanGrille',(2.25-half,1.8+off,-.855),(2.25+half,1.8+off,-.855),.012,BLACK)
 flange(b,'HXReturnInlet',(2.25,1.55,-1.69),'z',.075,.05,8,STEEL)
 # Distinct recovery inlet from HX to front compressor head, away from rear bottle inlet.
 route(b,'HXRecoveredGas',[(2.44,1.8,-1.35),(2.90,1.8,-1.35),(2.90,1.8,-.95),(3.55,1.8,-.95),(3.55,1.65,-.95),(3.55,1.65,-1.26)],.025,STEEL)
 flange(b,'HXOutletSeat',(2.44,1.8,-1.35),'x',.055,.05,6,STEEL)
 flange(b,'CompressorRecoveryInlet',(3.55,1.65,-1.26),'z',.055,.05,6,STEEL)
 pipe(b,'RecoveryGaugeTap',[(3.55,1.8,-.95),(3.6,1.8,-.95),(3.6,2.08,-.95),(3.6,2.08,-.90)],.012,STEEL)
 valve(b,'BottleIsolation',(4.0,2.20,-2.40),'y',.025,'x',.09,.065,BLACK)
 # Bottle rack: every bottle rests on its own tray with full retaining bands/back frame.
 box(b,'BottleRackTray',(4.84,.40,-2.10),(1.36,.23,.65),BLACK)
 for xx in [4.19,5.49]:
  box(b,'BottleRackPost',(xx,1.55,-2.55),(.065,2.50,.065),BLACK)
  box(b,'BottleRackFoot',(xx,.30,-2.55),(.20,.06,.24),BLACK)
 for yy in [.85,1.8]:
  box(b,'BottleRackBack',(4.84,yy,-2.55),(1.36,.065,.065),BLACK)
  for i in range(4):
   xx=4.35+i*.32
   ring(b,'BottleClamp',(xx,yy,-2.10),'y',.13,.06,BLACK)
   box(b,'BottleClampSeat',(xx,yy,-2.39),(.16,.07,.35),BLACK)
 for i in range(4):
  xx=4.35+i*.32
  flange(b,'BottleValveUnion',(xx,2.57,-2.28),'z',.037,.045,6,BLACK)
 for xx,target in [(4.19,4.39),(5.49,5.27)]:
  b.beam('BottleHeaderStand',(xx,2.76,-2.55),(target,2.76,-2.4),.025,BLACK)
  ring(b,'BottleHeaderClamp',(target,2.76,-2.4),'x',.035,.035,BLACK)
 # Control cabinets: modular rear filters, door fittings, terminals and modest status displays.
 for xx in [3.15,3.80,4.45]:
  box(b,'ControlCabinetPlinth',(xx,.31,.75),(.58,.07,.44),BLACK)
  g4_panel(b,'ControlRearService',(xx,1.15,.51),(.50,1.12,.025),CAB)
  for yy in [.52,.61,.70]:box(b,'ControlFilterSlot',(xx,yy,.489),(.39,.025,.02),BLACK)
  for yy in [.6,1.5]:box(b,'ControlDoorHinge',(xx-.24,yy,1.035),(.035,.13,.035),BLACK)
  box(b,'ControlDisplayBezel',(xx,1.38,1.035),(.24,.18,.025),BLACK)
  box(b,'ControlDisplayGlass',(xx,1.38,1.051),(.20,.14,.012),glass)
  for dx in [-.07,.07]:cyl(b,'ControlSelector',(xx+dx,1.15,1.045),.024,.035,BLACK,'z')
 # Oven interior and thermal shelves are visible through the actual door opening.
 for yy in [.85,1.25,1.65]:
  box(b,'OvenShelf',(-4.25,yy,-1.60),(1.40,.035,.85),SATIN)
  for xx in [-4.70,-4.25,-3.80]:cyl(b,'OvenFixture',(xx,yy+.09,-1.48),.085,.14,STEEL)
 for yy in [1.02,1.80]:
  box(b,'OvenHingeBody',(-4.88,yy,-.88),(.10,.14,.10),BLACK)
  cyl(b,'OvenHingePin',(-4.88,yy,-.88),.025,.20,STEEL)
 pipe(b,'OvenDoorHandle',[(-3.62,1.18,-.89),(-3.62,1.18,-.79),(-3.62,1.65,-.79),(-3.62,1.65,-.89)],.023,BLACK)
 for yy in [1.10,1.75]:box(b,'OvenLatch',(-3.63,yy,-.89),(.10,.08,.10),BLACK)
 g4_panel(b,'OvenSideService',(-4.25,1.6,-2.295),(.95,.66,.035),CAB)
 for j in range(8):box(b,'OvenRearLouvre',(-4.25,.77+j*.05,-2.32),(.78,.025,.025),BLACK)
 ring(b,'OvenVentCollar',(-4.25,2.28,-1.65),'y',.14,.06,BLACK)
 # Output scanner and inspection bench are distinct TL5 equipment, leaving scrap edge open.
 for zz in [-.52,.52]:
  box(b,'InspectionGantryPost',(4.98,.90,zz),(.065,1.25,.065),BLACK)
  box(b,'InspectionGantryFoot',(4.98,.30,zz),(.20,.06,.18),BLACK)
 box(b,'InspectionGantryBeam',(4.98,1.53,0),(.12,.10,1.10),BLACK)
 box(b,'InspectionSensor',(4.98,1.40,0),(.22,.18,.22),CAB)
 cyl(b,'InspectionLens',(4.98,1.30,0),.06,.025,glass)
 box(b,'Accent_Status_Inspection',(4.98,1.44,.122),(.10,.02,.01),led_teal)
 for xx in [4.12,5.48]:
  for zz in [1.65,2.30]:
   box(b,'InspectionBenchLeg',(xx,.65,zz),(.065,.75,.065),SATIN)
   box(b,'InspectionBenchFoot',(xx,.29,zz),(.17,.04,.17),BLACK)
 box(b,'InspectionBenchTop',(4.8,1.05,1.97),(1.55,.08,.82),SATIN)
 box(b,'InspectionTray',(4.8,1.11,1.97),(1.35,.035,.63),BLACK)
 for zz in [1.64,2.30]:box(b,'InspectionTrayLip',(4.8,1.16,zz),(1.42,.10,.025),SATIN)
 for xx in [4.30,4.63,4.96,5.29]:cyl(b,'FinishedCup',(xx,1.22,1.97),.09,.19,STEEL)
 box(b,'InspectionDrawer',(4.8,.84,1.97),(1.30,.24,.55),CAB)
 pipe(b,'InspectionDrawerPull',[(4.65,.84,2.26),(4.65,.84,2.30),(4.95,.84,2.30),(4.95,.84,2.26)],.018,BLACK)


def g4_finishes(b):
 for ob in list(b.col.objects):
  if ob.type!='MESH':continue
  # Fit the existing vent/seam hardware onto the sloping front shroud face.
  if ob.name.startswith(('ShroudPanel','ShroudVent')):
   for v in ob.data.vertices:
    yy=v.co.z-G4_CHAMBER_EXTENSION;face=.70-max(0,min(1,(yy-5.57)/.56))*.20
    zz=-v.co.y;v.co.y=-(zz-.67+face+.025)
  for slot in ob.material_slots:
   old=slot.material
   if old in [BLACK,iron]:slot.material=G4_ALLOY
   elif old==STEEL:slot.material=G4_WORK
  if any(m in [G4_ALLOY,G4_WORK] for m in ob.data.materials):
   uv=ob.data.uv_layers.active
   if uv:
    for p in uv.data:p.uv*=3
