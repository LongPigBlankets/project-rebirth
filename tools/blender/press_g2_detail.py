"""G2 board-drop hammer: fitted castings and TL3 workshop machinery detail.
Loaded only for G2. Retains approved board/roll geometry and open worker routes.
"""
G2_IRON=paint('ForgedIron');G2_WORK=paint('WorkingSteel');G2_STONE=paint('FineConcrete')
for m,n in [(G2_IRON,'ForgedIron'),(G2_WORK,'WorkingSteel'),(G2_STONE,'FineConcrete')]:industrial_finishes.bind(m,project,n)

def g2_bolted_panel(b,n,p,size,m=BLACK):
 box(b,n,p,size,m,.008)
 fixings(b,n+'_Stud',p,size,'z',.025)

def g2_detail(b):
 # Paired column castings: recessed webs, machined guide seats and fitted bridge cheeks.
 for xx in [-2.03,-.37]:
  for zz in [-.51,.21]:
   for yy in [1.15,2.35,3.20,4.50]:
    box(b,'Column_RecessWeb',(xx,yy,zz),(.20,.48,.025),BLACK,.035)
   for yy in [.92,2.85,4.70]:
    for dx in [-.18,.18]:cyl(b,'ColumnCrossBolt',(xx+dx,yy,zz+.08),.037,.08,BLACK,'z',6)
  # Split head bearing supports and flange bolts beside board, not across its slot.
  gx=xx+(.20 if xx<-1.2 else -.20)
  for zz in [-.85,.55]:
   box(b,'HeadGuard_Flange',(gx,3.18,zz),(.52,.08,.19),BLACK)
   for yy in [3.27,3.62,4.04]:
    for dx in [-.14,.14]:bolt(b,'HeadGuardRivet',(gx+dx,yy,zz+.06),'z',.027)
  for zz in [-.39,.09]:
   for dx in [-.17,.17]:bolt(b,'BridgeCapBolt',(xx+dx,5.31,zz),'y',.04)
  # Lifting eyes belong to the fixed upper bridge, safely outside rising timber.
  box(b,'LiftingEyeFoot',(xx,5.31,-.15),(.24,.06,.25),BLACK)
  ring(b,'LiftingEye',(xx,5.45,-.15),'z',.11,.06,BLACK)
 for zz in [-.54,.24]:
  for xx in [-2.15,-1.85,-1.55,-.85,-.55,-.25]:bolt(b,'UpperBridgeFace',(xx,5.1,zz),'z',.03)
 # Adjustment bosses and actual contact strips; no decorative beam through the board.
 for xx in [-1.83,-.57]:
  for zz in [-.51,.21]:
   cyl(b,'RollAdjustBoss',(xx,3.6,zz),.13,.14,BLACK,'x')
   cyl(b,'RollAdjustHex',(xx+.085,3.6,zz),.065,.05,BLACK,'x',6)
   oil(b,'FrictionRoll',(xx,3.84,zz))
 # Lower die pack: replaceable dovetail saddle and withdrawal wedges.
 box(b,'BottomDie_Saddle',(-1.2,1.13,-.15),(1.08,.10,.83),BLACK)
 for xx in [-1.68,-.72]:
  box(b,'DieLocatingShoulder',(xx,1.18,-.15),(.09,.12,.75),BLACK)
  cyl(b,'DieWedgeStud',(xx,1.14,.29),.04,.12,BLACK,'z',6)
 def tup_detail():
  box(b,'Tup_Faceplate',(-1.2,1.55,.145),(.90,.39,.045),BLACK)
  for xx in [-1.56,-.84]:
   for yy in [1.42,1.68]:bolt(b,'TupFaceStud',(xx,yy,.19),'z',.032)
  for xx in [-1.71,-.69]:box(b,'TupGuideShoe',(xx,1.55,-.15),(.09,.40,.60),STEEL)
 moving(b,'Tup',(-1.2,1.53,-.15),tup_detail)
 # Bolted gearbox covers, shaft collars, cap bearings and strong pedestals.
 for xx in [.1,3.0]:
  box(b,'DriveStand_Base',(xx,.48,-1.95),(.70,.40,.70),STONE)
  box(b,'DriveStand_Footplate',(xx,.71,-1.95),(.65,.08,.65),BLACK)
  box(b,'DriveStand_Column',(xx,2.02,-1.95),(.28,2.58,.28),BLACK)
  box(b,'DriveStand_Capital',(xx,3.34,-1.95),(.68,.13,.65),BLACK)
  for zz in [-2.14,-1.76]:b.beam('DriveStand_Gusset',(xx,3.0,-1.95),(xx,3.3,zz),.08,BLACK)
  pillow_block(b,'CrossDriveBearing',(xx,3.6,-1.95),'x',.08,BLACK,foot_to=3.405)
  for dx in [-.23,.23]:
   for zz in [-2.18,-1.72]:bolt(b,'DriveStandAnchor',(xx+dx,.77,zz),'y',.038)
  oil(b,'CrossDrive',(xx,3.83,-1.95))
 for xx in [-1.85,3]:
  g2_bolted_panel(b,'GearboxInspection',(xx,3.6,-1.67),(.38,.36,.065))
  box(b,'GearboxSplitFlange',(xx,3.58,-1.95),(.55,.06,.55),BLACK)
  cyl(b,'GearboxDrain',(xx,3.31,-1.95),.04,.06,BLACK,seg=6)
 # Left gearbox anchored back to hammer casting.
 for yy in [3.35,3.82]:b.beam('RollGearcaseBrace',(-1.85,yy,-1.75),(-2.03,yy,-.48),.09,BLACK)
 for xx in [-1.15,1.50]:flange(b,'CrossDriveCoupling',(xx,3.6,-1.95),'x',.15,.13,8,BLACK)
 for zz in [-2.17,-1.73]:
  for yy in [1.2,2.0,2.8,3.6]:box(b,'BeltGuardCrossbar',(3,yy,zz),(1.09,.035,.025),BLACK)
 g2_bolted_panel(b,'BeltGuardServiceDoor',(3,1.45,-1.70),(.48,.60,.04),blue)
 shaft(b,'BeltGuardDoorPull',(3.16,1.33,-1.665),(3.16,1.55,-1.665),.018,BLACK)
 # Low mechanical clutch control at operator level, routed beside (not across) stair.
 box(b,'ClutchLeverPedestal',(.78,.97,.42),(.12,.24,.12),BLACK)
 shaft(b,'OperatorClutchLever',(.78,1.1,.42),(.78,1.65,.42),.024,BLACK)
 cyl(b,'ClutchHandGrip',(.78,1.67,.42),.045,.16,wood)
 pipe(b,'ClutchLinkage',[(.78,1.13,.42),(.95,1.13,.42),(.95,1.13,.18),(-.25,1.13,.18),(-.25,3.15,.18),(-.37,3.15,.18)],.018,BLACK)
 for yy in [1.3,2.25,3.08]:box(b,'ClutchLinkStandOff',(-.25,yy,.20),(.11,.07,.10),BLACK)
 # Deck grating, stair tread ribs and proper short toe plates on guarded sides.
 batch(b,'LandingGrip',[((.12+i*.09,.884,.60),(.025,.015,.70)) for i in range(lod_pick(b,9,6,4))],BLACK)
 for yy,zz in [(.40,2.00),(.55,1.72),(.70,1.44),(.85,1.16)]:
  box(b,'StairTreadNosing',(.5,yy+.005,zz),(.78,.018,.035),BLACK)
 box(b,'LandingToeplate',(.95,.91,.62),(.025,.12,.78),BLACK)
 # Furnace casing flange seams, rivets, vent louvres and mounted door balance.
 for yy in [1.90,2.38]:
  for xx in [-5.20,-3.50]:
   for zz in [-2.20,-1.70,-1.20,-.72]:bolt(b,'FurnaceCasingStud',(xx,yy,zz),'x',.028)
 for xx in [-5.20,-3.50]:box(b,'FurnaceCornerAngle',(xx,2.12,-.58),(.08,.52,.045),BLACK)
 box(b,'FurnaceServicePlate',(-5.31,2.10,-1.45),(.025,.31,.60),BLACK)
 for j in range(6):box(b,'FurnaceServiceLouvre',(-5.335,1.99+j*.04,-1.45),(.02,.015,.48),BLACK)
 for xx in [-4.97,-3.73]:
  for yy in [1.35,2.00]:box(b,'DoorSlideGuide',(xx,yy,-.53),(.13,.17,.15),BLACK)
  pillow_block(b,'DoorShaftBearing',(xx,2.93,-.57),'x',.055,BLACK,foot_to=2.78)
  cyl(b,'DoorChainWheel',(xx,2.93,-.57),.12,.075,BLACK,'x')
 # External balance weight slides in its own guide behind furnace, not in the hot mouth.
 for xx in [-4.60,-4.10]:box(b,'CounterweightGuide',(xx,1.76,-2.40),(.045,1.6,.045),BLACK)
 for j in range(6):box(b,'DoorCounterweight',(-4.35,1.64+j*.07,-2.40),(.43,.06,.17),BLACK)
 for xx in [-4.53,-4.17]:pipe(b,'CounterweightChain',[(xx,2.06,-2.40),(xx,2.93,-2.40),(xx,2.93,-.57),(xx,2.49,-.57)],.016,BLACK)
 for xx in [-5.04,-3.66]:
  b.beam('DoorBalanceRearBracket',(xx,2.36,-2.18),(xx,2.93,-2.40),.055,BLACK)
  pillow_block(b,'DoorBalanceRearBearing',(xx,2.93,-2.40),'x',.04,BLACK,foot_to=2.80)
 for zz in [-2.40,-.57]:shaft(b,'DoorBalanceCrossShaft',(-5.04,2.93,zz),(-3.66,2.93,zz),.04,BLACK)
 for xx in [-4.53,-4.17]:
  for zz in [-2.40,-.57]:cyl(b,'DoorBalanceIdler',(xx,2.93,zz),.09,.06,BLACK,'x')
 for zz in [-2.4,-.6]:b.beam('FlueBrace',(-4.35,3.75,-1.8),(-5.06,2.4,zz),.025,BLACK)
 # Finishing press inspection plates and cooling table plain bearings.
 for zz in [.68,1.42]:
  g2_bolted_panel(b,'TrimBearingCover',(2.55,2.18,zz),(.31,.26,.05))
  g2_bolted_panel(b,'TrimCastingPlate',(2.02,1.75,zz),(.26,.35,.045))
 for yy in [.70,1.82]:
  for xx in [1.92,2.34]:bolt(b,'TrimFrameStud',(xx,yy,1.46),'z',.033)
 for xx in [3.35,3.9,4.5,5.1,5.65]:
  for zz in [-.45,.45]:
   box(b,'CoolingTableBearing',(xx,.73,zz),(.16,.14,.075),BLACK)
   cyl(b,'CoolingBearingCap',(xx,.73,zz+.045),.045,.04,BLACK,'z',6)
 # Rear electrical access panels and louvres give the existing control cabinet a service face.
 for xx in [4.22,4.88]:
  g2_bolted_panel(b,'ControlRearAccess',(xx,1.45,-2.145),(.57,1.15,.04))
  for j in range(lod_pick(b,8,5,3)):box(b,'ControlRearLouvre',(xx,.55+j*.065,-2.17),(.47,.024,.025),BLACK)
 for xx in [4.0,5.10]:box(b,'ControlCabinetPlinth',(xx,.33,-1.75),(.15,.14,.66),BLACK)
 pipe(b,'TrimMotorSupply',[(4.55,.36,-1.75),(4.55,.20,-1.75),(3.3,.20,-1.75),(3.3,.20,.75),(3.3,.80,.75)],.02,cable_black)
 # Fitting bench occupies the previously empty front-right bay, clear of scrap x2.65..3.35.
 for xx in [4.13,5.47]:
  for zz in [1.65,2.30]:
   box(b,'DieBench_Leg',(xx,.58,zz),(.085,.62,.085),BLACK)
   box(b,'DieBench_Foot',(xx,.29,zz),(.17,.04,.17),BLACK)
  b.beam('DieBench_Tie',(xx,.46,1.65),(xx,.46,2.3),.05,BLACK)
 box(b,'DieBench_OrangeCabinet',(4.8,.65,1.96),(1.34,.58,.62),blue,.025)
 box(b,'DieBench_Worktop',(4.8,.99,1.96),(1.65,.12,.85),BLACK)
 for xx in [4.47,5.12]:
  g2_bolted_panel(b,'DieCabinetDoor',(xx,.65,2.285),(.61,.48,.025),blue)
  shaft(b,'DieCabinetPull',(xx+.18,.57,2.32),(xx+.18,.74,2.32),.018,BLACK)
 for xx in [4.35,4.80,5.25]:
  box(b,'DieFittingBlank',(xx,1.13,1.92),(.32,.16,.38),BLACK)
  annulus(b,'DieFittingRing',(xx,1.24,1.92),'y',.052,.105,.06,STEEL,n=lod_pick(b,24,16,8))
 # Small travelling tool trolley at front left: iron wheels, shelf, vice and spare tongs.
 for xx in [-4.93,-4.08]:
  for zz in [1.62,2.16]:
   cyl(b,'ToolCartWheel',(xx,.39,zz),.12,.07,BLACK,'z',20)
   box(b,'ToolCartLeg',(xx,.64,zz),(.055,.57,.055),BLACK)
 for yy in [.55,.96]:box(b,'ToolCartShelf',(-4.5,yy,1.89),(1.08,.06,.65),BLACK)
 for xx in [-5.0,-4.0]:box(b,'ToolCartLip',(xx,1.03,1.89),(.035,.10,.65),BLACK)
 pipe(b,'ToolCartHandle',[(-5.0,.98,1.67),(-5.12,1.25,1.67),(-5.12,1.25,2.10),(-5.0,.98,2.10)],.023,BLACK)
 for xx in [-4.66,-4.42]:box(b,'ToolViceJaw',(xx,1.12,1.88),(.08,.22,.29),BLACK)
 box(b,'ToolViceFoot',(-4.54,1.02,1.88),(.40,.06,.36),BLACK)
 shaft(b,'ToolViceScrew',(-4.83,1.11,1.88),(-4.25,1.11,1.88),.025,STEEL)
 shaft(b,'ToolViceHandle',(-4.25,.98,1.88),(-4.25,1.25,1.88),.018,BLACK)
 for j in range(4):box(b,'ToolCartTool',(-4.80+j*.17,.65,1.90),(.10,.15,.26),BLACK)
 # Riveted scrap throat, foundation joints and small oil drain channels.
 for zz in [1.55,1.85,2.15,2.45]:
  for xx in [2.64,3.36]:bolt(b,'ScrapChuteRivet',(xx,1.3-(zz-1.4)*.35/1.33,zz),'x',.021)
 for yy in [.38,.58]:
  for zz in [-1.01,.71]:box(b,'HammerBaseJoint',(-1.2,yy,zz),(2.35,.014,.012),BLACK,0)
 for xx in [-2.32,-.08]:box(b,'HammerSoleEdge',(xx,.72,-.15),(.07,.04,1.66),BLACK)


def g2_finishes(b):
 working=('Axle','CrossDrive','MechanicalInput','RollFeed','WearingStrip','MachinedPlate','GuideShoe','FrictionRoll','BottomDie','Tup_Die','TrimDie','Screw','Ring','StockBillets')
 for ob in list(b.col.objects):
  if ob.type!='MESH':continue
  for slot in ob.material_slots:
   old=slot.material
   if old in [BLACK,iron,FLOOR]:slot.material=G2_IRON
   elif old==STEEL:slot.material=G2_WORK if any(k in ob.name for k in working) else G2_IRON
   elif old==STONE:slot.material=G2_STONE
  if any(m==G2_STONE for m in ob.data.materials):industrial_finishes.concrete_uv(ob)
  elif any(m in [G2_IRON,G2_WORK] for m in ob.data.materials):
   uv=ob.data.uv_layers.active
   if uv:
    for p in uv.data:p.uv*=3
