"""TL4 hydraulic forging cell: detailed pressure equipment and tool handling.
Preserves the open die-car channel and the existing pressure/return separation.
"""
G3_IRON=paint('ForgedIron');G3_WORK=paint('WorkingSteel')
industrial_finishes.bind(G3_IRON,project,'ForgedIron');industrial_finishes.bind(G3_WORK,project,'WorkingSteel')

def g3_panel(b,n,p,size,m=BLACK):
 box(b,n,p,size,m,.008);fixings(b,n+'Bolt',p,size,'z',.025)

def g3_detail(b):
 # Crown web gussets, stud rows, proper load-bearing ram gland and tie-column nuts.
 for zz in [-1.43,.93]:
  for xx in [-1.65,-.60,.45]:
   for yy in [4.40,4.92]:bolt(b,'CrownFlangeStud',(xx,yy,zz),'z',.036)
  for xx in [-1.80,.60]:
   b.beam('CrownDiagonalWeb',(xx,4.38,zz),(xx+(.38 if xx<-.6 else -.38),4.92,zz),.09,blue)
 for xx in [-1.76,.56]:
  for zz in [-.97,.47]:
   annulus(b,'ColumnNutWasher',(xx,5.10,zz),'y',.18,.33,.045,STEEL)
   cyl(b,'ColumnThreadEnd',(xx,5.27,zz),.17,.20,SATIN)
   for yy in [5.21,5.25,5.29,5.33]:ring(b,'ColumnThread',(xx,yy,zz),'y',.17,.012,BLACK)
   cyl(b,'ColumnLockNut',(xx,5.36,zz),.23,.09,BLACK,seg=6)
   for yy in [.94,4.57]:bolt_circle(b,'ColumnCollarStud',(xx,yy,zz),'y',.21,lod_pick(b,8,6,4),.023,.08,BLACK)
 annulus(b,'RamCylinderLowerFlange',(-.6,3.70,-.25),'y',.405,.61,.12,BLACK,n=48)
 bolt_circle(b,'RamGlandTieStud',(-.6,3.64,-.25),'y',.53,16,.034,.15,STEEL)
 annulus(b,'RamWiperSeal',(-.6,3.635,-.25),'y',.399,.445,.035,cable_black,n=48)
 annulus(b,'RamUpperCylinderFlange',(-.6,4.36,-.25),'y',.40,.62,.10,BLACK,n=48)
 # Crosshead-mounted bearing caps and tool attachment move with the existing assembly.
 def crosshead_detail():
  for xx in [-1.76,.56]:
   for zz in [-.97,.47]:
    annulus(b,'CrossheadGuideCap',(xx,2.93,zz),'y',.185,.29,.095,STEEL)
    annulus(b,'GuideDustSeal',(xx,2.99,zz),'y',.181,.223,.025,cable_black)
    bolt_circle(b,'CrossheadCapStud',(xx,2.995,zz),'y',.25,8,.022,.09,BLACK)
  for zz in [-1.25,.75]:
   for xx in [-1.60,-1.10,-.60,-.10,.40]:bolt(b,'CrossheadWebStud',(xx,2.67,zz),'z',.036)
  box(b,'UpperToolHolder',(-.6,2.25,-.25),(1.08,.07,.85),BLACK)
  box(b,'UpperToolNose',(-.6,2.16,-.25),(.56,.13,.53),STEEL)
  for xx in [-1.02,-.18]:
   for zz in [-.55,.05]:cyl(b,'UpperToolClamp',(xx,2.245,zz),.034,.10,BLACK,seg=6)
 moving(b,'Crosshead',(-.6,2.65,-.25),crosshead_detail)
 # Lower tooling keeps the approved 1.45m bridge across the clear bed channel.
 for xx in [-1.06,-.14]:box(b,'LowerToolShoulder',(xx,1.27,-.25),(.20,.16,.75),STEEL)
 for xx in [-1.20,0.0]:
  for zz in [-.57,.07]:cyl(b,'DieLocatingStud',(xx,1.22,zz),.035,.12,BLACK,seg=6)
 for xx in [-1.58,.38]:
  g3_panel(b,'BedServiceCover',(xx,.62,.815),(.54,.34,.045))
  for yy in [.37,.83]:bolt(b,'BedMainAnchor',(xx,yy,.84),'z',.045)
 # Crown tank seams, bolted end plates, strap shoes and a breather on its own nozzle.
 for xx in [-1.65,.45]:
  ring(b,'PrefillEndSeam',(xx,5.62,-.25),'x',.49,.045,BLACK)
  bolt_circle(b,'TankEndStud',(xx,5.62,-.25),'x',.41,12,.022,.12,BLACK)
 for xx in [-1.35,.15]:
  for zz in [-.70,.20]:
   box(b,'TankStrapShoe',(xx,5.13,zz),(.20,.08,.20),BLACK)
   cyl(b,'TankStrapNut',(xx,5.20,zz),.035,.10,STEEL,seg=6)
 cyl(b,'TankBreatherNeck',(.05,6.17,-.25),.045,.18,STEEL)
 cyl(b,'TankBreatherCap',(.05,6.29,-.25),.10,.075,BLACK)
 for xx in [-1.50,.30]:
  box(b,'CrownLiftLugBase',(xx,5.07,.63),(.22,.10,.20),blue)
  annulus(b,'CrownLiftLug',(xx,5.20,.63),'z',.06,.115,.09,blue)
 # Pump/motor mounting feet, coupling sleeves, flanges and valve manifold blocks.
 for i,xx in enumerate([2.35,3.25,4.15]):
  for dx in [-.16,.16]:
   for zz in [-1.85,-1.45]:
    box(b,'MotorFoot',(xx+dx,1.52,zz),(.13,.08,.16),BLACK)
    cyl(b,'MotorFootBolt',(xx+dx,1.58,zz),.025,.07,STEEL,seg=6)
  annulus(b,'PumpCouplingGuard',(xx+.275,1.72,-1.65),'x',.095,.13,.14,BLACK)
  for zz in [-1.83,-1.47]:box(b,'PumpFoot',(xx+.43,1.53,zz),(.18,.07,.13),BLACK)
  flange(b,'PumpEndCover',(xx+.58,1.72,-1.65),'x',.155,.04,8,BLACK)
  flange(b,'PumpDischargeUnion',(xx+.43,1.89,-1.65),'y',.065,.06,6,STEEL)
  box(b,'PumpTerminalBox',(xx,1.89,-1.65),(.17,.12,.15),BLACK)
  pipe(b,'PumpCable'+str(i),[(xx,1.91,-1.74),(xx,1.91,-1.97),(xx,1.52,-1.97)],.014,cable_black)
 for xx in [2.65,3.65,4.55]:
  box(b,'PressureHeaderStand',(xx,1.81,-1.15),(.065,.62,.065),BLACK)
  b.beam('HeaderClampBracket',(xx,2.04,-1.15),(xx,2.04,-1.65),.045,BLACK)
  ring(b,'PressureHeaderClamp',(xx,2.15,-1.65),'x',.075,.04,BLACK)
 # Previously free-ended accumulator header now joins the existing pressure line.
 route(b,'AccumulatorPressureFeed',[(2.2,.6,-2.70),(1.80,.6,-2.70),(1.80,2.15,-2.70),(1.80,2.15,-2.05)],.045,STEEL)
 valve(b,'AccumulatorIsolation',(1.80,1.07,-2.70),'y',.045,'x',.11,.08,BLACK)
 for xx in [2.2,2.75,3.3,3.85]:
  cyl(b,'AccumulatorGasNeck',(xx,3.48,-2.42),.045,.16,STEEL)
  cyl(b,'AccumulatorGasCap',(xx,3.58,-2.42),.065,.07,BLACK,seg=6)
  for yy in [1.16,2.75]:
   ring(b,'AccumulatorRetainingBand',(xx,yy,-2.42),'y',.175,.07,BLACK)
   box(b,'AccumulatorBandBracket',(xx,yy,-2.72),(.22,.09,.30),BLACK)
 for xx in [2.05,4.03]:
  box(b,'AccumulatorRackPost',(xx,1.73,-2.84),(.07,2.78,.07),BLACK)
  box(b,'AccumulatorRackFoot',(xx,.30,-2.84),(.25,.08,.26),BLACK)
 for yy in [1.16,2.75]:box(b,'AccumulatorRackTie',(3.025,yy,-2.84),(2.05,.07,.07),BLACK)
 # Reservoir fittings: split access cover, breather, level glass, drain and filtered return.
 for xx in [2.65,3.45,4.25]:
  for zz in [-2.16,-1.14]:cyl(b,'ReservoirTopStud',(xx,1.515,zz),.025,.05,BLACK,seg=6)
 cyl(b,'ReservoirFillNeck',(2.45,1.58,-1.20),.055,.16,STEEL)
 cyl(b,'ReservoirFillCap',(2.45,1.69,-1.20),.085,.07,BLACK)
 for xx in [4.4,4.75]:
  ring(b,'ReturnFilterBand',(xx,1.32,-.75),'y',.135,.07,BLACK)
  b.beam('FilterSupport',(xx,1.30,-.77),(xx,1.30,-1.13),.05,BLACK)
  cyl(b,'FilterDrain',(xx,.94,-.75),.035,.07,BLACK,seg=6)
  gauge(b,'Accent_Instruments_Filter',(xx,1.79,-.75),'z',.055,stem=.11,m=STEEL)
 cyl(b,'ReservoirDrain',(2.35,.62,-1.035),.035,.12,BLACK,'z',6)
 # Cooler fan and cable tray have visible supports, not floating fins.
 ring(b,'CoolerFanRing',(5.06,1.43,-1.65),'x',.28,.055,BLACK)
 if b.lod!='far':
  for j in range(-4,5):
   off=j*.055;length=2*math.sqrt(max(0,.27**2-off**2))
   b.beam('CoolerFanGrille',(5.10,1.43+off,-1.65-length/2),(5.10,1.43+off,-1.65+length/2),.013,BLACK)
 for xx in [2.5,3.5,4.5]:box(b,'MotorCableTraySupport',(xx,1.37,-2.0),(.06,.30,.06),BLACK)
 box(b,'MotorCableTray',(3.35,1.525,-2.0),(2.3,.05,.12),BLACK)
 # Main line clamps on the frame and independent return bridge (outside accumulators).
 box(b,'PressureSupportStanchion',(.94,2.30,-1.45),(.07,4.04,.07),BLACK)
 box(b,'PressureSupportFoot',(.94,.30,-1.45),(.24,.05,.24),BLACK)
 for yy in [2.3,3.1,3.9]:
  ring(b,'PressureRiserClamp',(.78,yy,-2.05),'y',.075,.06,BLACK)
  b.beam('PressureRiserBracket',(.78,yy,-2.05),(.94,yy,-1.45),.04,BLACK)
 for xx in [2.1,4.4]:
  box(b,'ReturnBridgePost',(xx,2.02,-2.88),(.045,3.48,.045),BLACK)
  b.beam('ReturnClampStandoff',(xx,3.65,-2.88),(xx,3.65,-2.75),.035,BLACK)
  ring(b,'ReturnBridgeClamp',(xx,3.65,-2.75),'x',.095,.06,BLACK)
  box(b,'ReturnBridgeFoot',(xx,.30,-2.88),(.18,.05,.18),BLACK)
 # Die-car axle boxes, retention stops and removable split tooling, inside existing travel envelope.
 def carriage_detail():
  for zz in [1.55,2.29]:
   shaft(b,'DieCarAxle',(-1.10,.44,zz),(-.10,.44,zz),.05,BLACK)
   for xx in [-1.06,-.14]:
    box(b,'DieCarAxleBox',(xx,.48,zz),(.17,.15,.22),BLACK)
    ring(b,'DieCarWheelFlange',(xx,.44,zz),'x',.145,.045,BLACK)
  for xx in [-.92,-.28]:box(b,'ExchangeDieShoulder',(xx,.97,1.92),(.12,.10,.72),STEEL)
  for xx in [-1.06,-.14]:box(b,'DieCarRetainer',(xx,.69,1.92),(.055,.10,.95),BLACK)
 moving(b,'DieCar',(-.6,.55,1.92),carriage_detail)
 for xx in [-1.06,-.14]:
  box(b,'DieRailEndStop',(xx,.43,2.63),(.16,.12,.08),BLACK)
  for zz in [-.20,.5,1.2,1.9,2.5]:bolt(b,'DieRailAnchor',(xx,.40,zz),'y',.025)
 # Manipulator now has rail wheels, pin covers, cylinder glands and routed hoses.
 def manipulator_detail():
  for xx in [-3.5,-2.65]:
   for zz in [.85,1.55]:
    cyl(b,'ManipulatorTrackWheel',(xx,.42,zz),.14,.12,BLACK,'x')
    box(b,'ManipulatorAxleBox',(xx,.54,zz),(.22,.16,.23),BLACK)
  for zz in [.98,1.42]:
   for px,py in [(-3.1,.95),(-2.45,1.78),(-1.75,1.65)]:
    flange(b,'ManipulatorPinCover',(px,py,zz),'z',.12,.06,8,BLACK)
   shaft(b,'ManipulatorCylinderGland',(-2.95,1.177,zz),(-2.89,1.233,zz),.085,BLACK)
   shaft(b,'ManipulatorRamRod',(-2.92,1.205,zz),(-2.55,1.55,zz),.045,SATIN)
   pipe(b,'ManipulatorHose', [(-3.50,1.15,zz),(-3.28,1.35,zz),(-3.05,1.42,zz),(-2.92,1.205,zz)],.018,cable_black)
  g3_panel(b,'ManipulatorServiceHatch',(-3.55,1.00,1.63),(.38,.30,.035))
  for xx in [-3.40,-2.9]:
   for zz in [.82,1.58]:bolt(b,'ManipulatorBaseBolt',(xx,.82,zz),'y',.027)
  for xx in [-1.25,-1.05]:
   for yy in [1.60,1.70]:box(b,'ManipulatorJawTooth',(xx,yy,.48),(.06,.025,.04),BLACK)
 moving(b,'Manipulator',(-3.05,.6,1.2),manipulator_detail)
 # Hydraulic trim cylinder gland, pressure/return hoses routed from power pack below equipment.
 annulus(b,'TrimRamGland',(2.60,1.91,1.18),'y',.065,.18,.08,BLACK)
 bolt_circle(b,'TrimGlandStud',(2.60,1.89,1.18),'y',.14,8,.022,.10,STEEL)
 for yy in [1.96,2.35]:ring(b,'TrimCylinderBand',(2.60,yy,1.18),'y',.16,.045,BLACK)
 shaft(b,'TrimExposedRam',(2.60,1.67,1.18),(2.60,1.91,1.18),.065,SATIN)
 # Dedicated valve block beside the trim, supply enters pressure manifold, return reservoir.
 box(b,'TrimValveSupportFoot',(3.35,.30,.87),(.24,.08,.22),BLACK)
 box(b,'TrimValveSupportPost',(3.35,.785,.87),(.07,.89,.07),BLACK)
 box(b,'TrimValveSupportHead',(3.35,1.20,.75),(.18,.06,.30),BLACK)
 box(b,'TrimValveBlock',(3.35,1.38,.63),(.28,.30,.25),BLACK)
 route(b,'TrimPressureFeed',[(4.58,2.15,-1.65),(4.95,2.15,-1.65),(5.25,2.15,-1.65),(5.25,.38,-1.65),(5.25,.38,.63),(3.35,.38,.63),(3.35,1.38,.63)],.025,STEEL)
 pipe(b,'TrimValveToCylinder',[(3.35,1.50,.63),(3.20,2.36,.63),(2.60,2.36,.63),(2.60,2.36,1.18)],.022,cable_black)
 pipe(b,'TrimCylinderReturn',[(2.60,2.00,1.18),(2.60,2.00,.70),(3.55,2.00,.70),(3.55,.38,.70),(3.55,.38,-.90),(3.55,.63,-.90),(3.55,.63,-1.075)],.022,cable_black)
 # Console switches, door hinge/latch, protected indicator stack and readable gauge seats.
 g3_panel(b,'ConsoleDoor',(1.25,.93,1.555),(.40,.65,.025),CAB)
 for yy in [.70,1.15]:box(b,'ConsoleHinge',(1.04,yy,1.57),(.035,.10,.035),BLACK)
 shaft(b,'ConsoleLatch',(1.41,.86,1.59),(1.41,1.04,1.59),.016,BLACK)
 for xx in [1.11,1.25,1.39]:cyl(b,'ConsolePushbutton',(xx,1.21,1.585),.025,.03,BLACK,'z')
 cyl(b,'ConsoleEmergencyStop',(1.25,1.08,1.59),.04,.045,blue,'z')
 # Crown platform tied to the press, with black ladder and open top landing.
 for zz in [-.78,.78]:b.beam('PlatformCantilever',(1.0,4.20,zz),(1.93,4.20,zz),.09,BLACK)
 for zz in [-.78,.78]:
  box(b,'PlatformRootSeat',(.90,4.34,zz),(.15,.18,.24),BLACK)
  b.beam('PlatformKneeBrace',(.90,4.33,zz),(1.82,4.14,zz),.065,BLACK)
 box(b,'PlatformToeplate',(1.95,4.37,0),(.025,.14,1.97),BLACK)
 box(b,'PlatformEndToeplate',(1.52,4.37,1.0),(.82,.14,.025),BLACK)
 for xx in [1.16,1.88]:
  box(b,'LadderSole',(xx,.28,-1.25),(.18,.06,.22),BLACK)
  for dx in [-.055,.055]:bolt(b,'LadderAnchor',(xx+dx,.32,-1.25),'y',.02)
 # Furnace insulated panel seams, lift drums and door fittings stay attached to moving door.
 for xx in [-5.14,-3.56]:
  for yy in [1.0,1.6,2.18]:g3_panel(b,'FurnaceSideAccess',(xx,yy,-.59),(.20,.40,.035),BLACK)
 for zz in [-2.05,-1.45,-.85]:
  for yy in [1.05,1.65]:box(b,'FurnaceInsulationJoint',(-5.29,yy,zz),(.025,.016,.54),BLACK)
 for xx in [-4.97,-3.73]:
  pillow_block(b,'FurnaceLiftBearing',(xx,2.93,-.57),'x',.055,BLACK,foot_to=2.78)
  cyl(b,'FurnaceLiftDrum',(xx,2.93,-.57),.12,.12,BLACK,'x')
 for xx in [-4.97,-3.73]:
  pipe(b,'FurnaceBalanceChain',[(xx,2.93,-1.05),(xx,2.93,-2.4),(xx,1.95,-2.4)],.018,BLACK)
  for dx in [-.13,.13]:box(b,'FurnaceWeightGuide',(xx+dx,1.76,-2.40),(.035,1.60,.035),BLACK)
  for j in range(5):box(b,'FurnaceBalanceWeight',(xx,1.63+j*.065,-2.40),(.22,.055,.16),BLACK)
  cyl(b,'FurnaceBalanceSheave',(xx,2.93,-2.4),.10,.07,BLACK,'x')
 shaft(b,'FurnaceBalanceShaft',(-5.14,2.93,-2.4),(-3.56,2.93,-2.4),.045,BLACK)
 for xx in [-5.14,-3.56]:
  b.beam('FurnaceBalanceBracket',(xx,2.38,-2.18),(xx,2.86,-2.4),.06,BLACK)
  pillow_block(b,'FurnaceBalanceBearing',(xx,2.93,-2.4),'x',.045,BLACK,foot_to=2.80)
 def furnace_door_detail():
  for xx in [-4.78,-3.92]:
   for yy in [1.91,2.32]:bolt(b,'FurnaceDoorStud',(xx,yy,-.47),'z',.03)
  box(b,'FurnaceDoorBottomSeal',(-4.35,1.745,-.56),(1.12,.055,.13),BLACK)
 moving(b,'FurnaceDoor',(-4.35,2.12,-.57),furnace_door_detail)
 # Right-front maintenance cabinet fills the empty work bay without blocking scrap or die rails.
 box(b,'MaintenanceCabinet',(4.75,.75,1.94),(1.35,.90,.62),CAB,.025)
 box(b,'MaintenanceWorktop',(4.75,1.23,1.94),(1.50,.08,.78),BLACK)
 for xx in [4.42,5.08]:
  g3_panel(b,'MaintenanceDoor',(xx,.75,2.265),(.61,.77,.03),blue)
  shaft(b,'MaintenanceLatch',(xx+.18,.65,2.30),(xx+.18,.88,2.30),.018,BLACK)
 for xx in [4.35,5.15]:
  box(b,'MaintenancePlinth',(xx,.30,1.94),(.18,.10,.63),BLACK)
  box(b,'SpareToolingBlock',(xx,1.34,1.94),(.43,.14,.46),STEEL)
  for zz in [1.82,2.06]:cyl(b,'SpareToolingPin',(xx,1.43,zz),.035,.10,BLACK)


def g3_finishes(b):
 for ob in list(b.col.objects):
  if ob.type!='MESH':continue
  for slot in ob.material_slots:
   old=slot.material
   if old in [BLACK,iron,FLOOR]:slot.material=G3_IRON
   elif old==STEEL and not ob.name.startswith('OilReservoir'):slot.material=G3_WORK
  if any(m in [G3_IRON,G3_WORK] for m in ob.data.materials):
   uv=ob.data.uv_layers.active
   if uv:
    for p in uv.data:p.uv*=3
