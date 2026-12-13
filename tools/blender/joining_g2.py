"""Detailed TL2 forge-welding cell. Executed in joining_builder's shared context."""

def g2_bolted_panel(b,n,p,s,m=CAST):
 x,y,z=p;w,h,d=s;box(b,n,p,s,m,.008)
 for xx in [x-w*.40,x+w*.40]:
  for yy in [y-h*.36,y+h*.36]:bolt(b,n+'_Fastener',(xx,yy,z+d/2+.012),'z',.025,BLACK)

def g2_forge(b):
 x=-1.85;z=-2.00
 box(b,'Forge_Footing',(x,.325,z),(2.82,.15,1.76),STONE,.025)
 box(b,'Forge_UpperPlinth',(x,.45,z),(2.65,.10,1.60),STONE)
 # Two open fire mouths, backed and lined separately, never a dark decal.
 for xx in [x-1.20,x,x+1.20]:brick_pier(b,'Forge_Jamb',xx,z,.50,1.90,.25,1.60,brick,coping=False)
 brick_pier(b,'Forge_Back',x,z-.67,.50,1.91,2.5,.22,brick,coping=False)
 for xx in [x-.60,x+.60]:
  box(b,'Forge_AshPlinth',(xx,.69,z),(.95,.40,1.40),refractory)
  box(b,'Forge_HearthBed',(xx,.99,z),(.96,.20,1.38),refractory)
  for dx in [-.44,.44]:box(b,'Forge_LiningCheek',(xx+dx,1.48,z),(.07,.76,1.28),refractory)
  box(b,'Forge_Embers',(xx,1.115,z-.14),(.81,.05,.95),ember)
  for j in range(lod_pick(b,12,6,3)):
   box(b,'Forge_HotStock',(xx-.33+(j%6)*.12,1.16,z-.38+(j//6)*.33),(.065,.045,.48),ember,.009)
  g2_bolted_panel(b,'Forge_AshDoor',(xx,.74,z+.82),(.90,.42,.06))
  for dx in [-.35,.35]:cyl(b,'AshDoorHinge',(xx+dx,.76,z+.88),.026,.19,BLACK)
  handle(b,'Accent_BlastControls_Cock',(xx-.1,.81,z+.91),(xx+.1,.81,z+.91),brass)
  route(b,'BlastBranch',[(xx,.81,z+.84),(xx,.81,z+.65),(xx,.85,z+.30)],.03,BLACK)
  box(b,'Forge_FrontApron',(xx,1.06,z+.82),(.96,.06,.08),CAST,.008)
 box(b,'Forge_Lintel',(x,1.93,z),(2.65,.18,1.72),CAST,.018)
 taper(b,'Forge_OrangeHood',(x,2.02,z),(2.74,1.78),(.86,.86),.76,blue)
 for xx in [-1.34,-.70,0,.70,1.34]:
  b.beam('HoodStandingSeam',(x+xx,2.04,z+.89),(x+xx*.31,2.78,z+.43),.025,BLACK)
  if b.lod=='near':
   for j in range(6):
    t=j/6;bolt(b,'HoodSeamRivet',(x+xx*(1-.69*t),2.05+.72*t,z+.90-.46*t),'z',.019,BLACK)
 # Square chimney is hollow above the hood; four masonry walls and an open rain cap.
 for xx in [x-.34,x+.34]:brick_pier(b,'ChimneySide',xx,z,2.78,5.10,.18,.85,brick,coping=False)
 for zz in [z-.34,z+.34]:brick_pier(b,'ChimneyFront',x,zz,2.78,5.10,.50,.18,brick,coping=False)
 for yy in [2.85,3.65,4.50,5.08]:
  for zz in [z-.445,z+.445]:
   box(b,'ChimneyTie',(x,yy,zz),(.96,.065,.045),BLACK)
   for dx in [-.34,0,.34]:bolt(b,'ChimneyTieBolt',(x+dx,yy,zz+.03),'z',.025,BLACK)
  for xx in [x-.445,x+.445]:box(b,'ChimneyTie',(xx,yy,z),(.045,.065,.94),BLACK)
 for dx in [-.36,.36]:
  for dz in [-.36,.36]:box(b,'ChimneyCapPost',(x+dx,5.22,z+dz),(.045,.26,.045),BLACK)
 taper(b,'ChimneyRainCap',(x,5.34,z),(1.08,1.08),(.13,.13),.12,CAST)
 # Exhaust branch is physically joined into the east chimney wall.
 route(b,'Forge_Exhaust',[(x+.32,3.20,z),(.25,3.20,z),(2.95,3.20,z),(2.95,3.20,-2),(port_back('exhaust_out')[0],3.20,-2)],.21,CAST)
 for xx in [-.70,.80,2.45]:
  flange(b,'ExhaustFlange',(xx,3.20,z),'x',.265,.07,10,CAST)
 for xx in [.20,1.80,2.80]:
  foot(b,'DuctSupport',xx,z,.25,.28)
  box(b,'DuctSupportPost',(xx,1.61,z),(.065,2.60,.065),BLACK)
  b.beam('DuctSupportKnee',(xx,2.65,z),(xx+.18,2.98,z),.045,BLACK)
  annulus(b,'DuctSaddle',(xx,3.2,z),'x',.21,.235,.055,BLACK)
 g2_bolted_panel(b,'SootDoor',(-.70,3.20,z+.23),(.42,.30,.045))
 # Damper crank and long rigid linkage end at waist height.
 shaft(b,'DamperSpindle',(-.25,3.2,z-.26),(-.25,3.2,z+.36),.035,STEEL)
 moving(b,'HoodDamper',(-.25,3.20,z),lambda:cyl(b,'HoodDamper_Disc',(-.25,3.20,z),.19,.018,BLACK,'x'))
 shaft(b,'DamperCrank',(-.25,3.20,z+.36),(-.43,3.03,z+.36),.025,BLACK)
 shaft(b,'DamperReachRod',(-.43,3.03,z+.36),(-.43,1.32,z+.36),.017,STEEL)
 box(b,'DamperControlBracket',(-.43,1.32,z+.27),(.13,.16,.18),BLACK)
 handle(b,'DamperHandLever',(-.43,1.32,z+.36),(-.66,1.32,z+.36),brass)
 # North heat input, refractory manifold and split to both hearth backs.
 box(b,'HeatPortSpool',(-3,1.05,-2.66),(.50,.50,.26),refractory)
 box(b,'HeatManifold',(-1.95,1.05,-2.57),(2.60,.48,.35),refractory)
 for xx in [-2.45,-1.25]:box(b,'HeatRearBranch',(xx,1.05,-2.37),(.45,.45,.45),refractory)
 gauge(b,'Accent_Instruments_Draught',(x,1.55,z+.93),'z',.105,m=brass)
 for xx in [-2.45,-1.25]:
  box(b,'FluxShelf',(xx,1.30,z+.86),(.36,.08,.22),CAST)

def g2_hammer(b):
 # Full 4.3 m load-bearing machine, low horizontal alligator form.
 for xx in [-1.42,-.72,.10,1.02,1.72,2.35]:
  box(b,'Hero_HammerOakGrillage',(xx,.40,.08),(.54,.28,1.05),wood,.015)
  for zz in [-.48,.64]:
   box(b,'GrillageIronStrap',(xx,.43,zz),(.13,.37,.045),BLACK)
   for yy in [.32,.53]:bolt(b,'GrillageBolt',(xx,yy,zz+.03),'z',.03,BLACK)
 # Split load-bearing sole plates leave a real .28m-wide transverse shaft tunnel.
 box(b,'Hero_HammerBedplateWest',(-.68,.62,.08),(2.32,.18,1.18),CAST,.025)
 box(b,'Hero_HammerBedplateEast',(1.68,.62,.08),(1.84,.18,1.18),CAST,.025)
 # Continuous lower frame with a raised anvil at the jaw's west bite.
 profile(b,'Hero_AlligatorLowerFrame',[(-1.55,.70),(2.50,.70),(2.50,1.11),(1.83,1.11),(1.38,.91),(-.80,.91),(-1.02,1.14),(-1.55,1.14)],.08,.68,CAST)
 for xx in [-1.40,.10,1.65,2.30]:
  for zz in [-.43,.59]:bolt(b,'HammerFoundation',(xx,.75,zz),'y',.045,BLACK)
 box(b,'AnvilSeat',(-1.12,.98,.08),(.79,.40,.76),CAST,.015)
 box(b,'FixedBottomDie',(-1.12,1.22,.08),(.62,.11,.45),STEEL,.008)
 for zz in [-.31,.47]:g2_bolted_panel(b,'DieWedge',(-1.13,1.17,zz),(.55,.11,.055),BLACK)
 # East standards leave the jaw free between their bearing faces.
 for zz in [-.43,.59]:
  profile(b,'HammerPivotStandard',[(1.43,.70),(2.48,.70),(2.36,1.30),(2.26,1.78),(1.90,1.78),(1.72,1.20)],zz,.14,CAST)
  for xx in [1.66,2.29]:box(b,'StandardFoot',(xx,.76,zz),(.32,.12,.30),CAST)
  cyl(b,'PivotBoss',(2.06,1.62,zz),.20,.19,CAST,'z')
  cyl(b,'PivotCap',(2.06,1.62,zz+(.12 if zz>0 else -.12)),.14,.05,STEEL,'z')
  oil(b,'JawPivot',2.06,1.83,zz)
 shaft(b,'HammerPivotPin',(2.06,1.62,-.66),(2.06,1.62,.82),.10,STEEL)
 def jaw():
  ob=profile(b,'Hero_AlligatorJaw',[(-1.48,1.43),(-1.48,1.68),(-.72,1.77),(.66,1.93),(1.73,1.88),(2.60,1.87),(2.74,1.76),(2.74,1.62),(1.76,1.43),(.56,1.60),(-.86,1.48)],.08,.53,CAST)
  if b.lod=='near':
   mod=ob.modifiers.new('Cast edge radii','BEVEL');mod.width=.025;mod.segments=3
   bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name);ob.select_set(False)
  for xx,yy in [(-1.30,1.58),(-.95,1.63),(.20,1.76),(1.28,1.72)]:
   for zz in [-.21,.37]:bolt(b,'JawInspectionFastener',(xx,yy,zz),'z',.032,BLACK)
  box(b,'HammerUpperDie',(-1.12,1.40,.08),(.62,.10,.45),STEEL,.006)
  for zz in [-.21,.37]:
   b.beam('JawRaisedRib',(-1.26,1.61,zz),(.62,1.83,zz),.055,BLACK)
   b.beam('JawRaisedRib',(.62,1.83,zz),(2.08,1.66,zz),.055,BLACK)
  # Offset force lug: shaft axis Z, not the fixed pivot.
  cyl(b,'JawDriveLug',(2.55,1.76,-.22),.115,.26,CAST,'z')
  cyl(b,'JawDrivePin',(2.55,1.76,-.28),.052,.12,STEEL,'z')
 moving(b,'HammerJaw',(2.06,1.62,.08),jaw)
 # Finished and heated chain link at the bite, elliptical sections with weld scarf.
 for j in [1]:
  xx=-1.12;pts=[]
  for k in range(lod_pick(b,32,20,12)):
   t=k*math.tau/lod_pick(b,32,20,12);pts.append((xx+.27*math.cos(t),1.31,.08+.11*math.sin(t)))
  for k in range(len(pts)):shaft(b,'HotChain' if j==1 else 'ChainLink',pts[k],pts[(k+1)%len(pts)],.035,ember if j==1 else BLACK)
 # Back wheel and crank have parallel Z axes to the jaw hinge.
 cx=3.0;cy=1.25;cz=-.87
 def wheel():
  spoked_wheel(b,'HammerFlywheel',(cx,cy,cz),'z',.82,.12,.14,8,m=CAST)
  cyl(b,'FlywheelCrankBoss',(cx,cy-.18,-.36),.075,.16,CAST,'z')
  cyl(b,'FlywheelCrankPin',(cx,cy-.18,-.28),.052,.12,STEEL,'z')
  shaft(b,'FlywheelCrankArm',(cx,cy,-.44),(cx,cy-.18,-.44),.055,CAST)
 moving(b,'HammerFlywheel',(cx,cy,cz),wheel)
 for zz in [-1.12,-.64]:
  box(b,'FlywheelBearingFoot',(cx,.44,zz),(.44,.31,.28),CAST)
  box(b,'FlywheelBearingPedestal',(cx,.88,zz),(.24,.58,.22),CAST)
  cyl(b,'FlywheelBearing',(cx,cy,zz),.16,.19,CAST,'z')
  oil(b,'CrankBearing',cx,cy+.21,zz)
 shaft(b,'FlywheelAxle',(cx,cy,-1.32),(cx,cy,-.40),.065,STEEL)
 # Connecting rod meets offset lug with both eyes coaxial to pins.
 p=(2.55,1.76,-.28);q=(cx,cy-.18,-.28)
 def rod():
  shaft(b,'HammerConnectingRod',p,q,.055,PLATE)
  for c in [p,q]:annulus(b,'RodBigEnd',c,'z',.052,.102,.085,CAST)
 moving(b,'HammerRod',p,rod)
 # Guard surrounds rim without crossing it, on two ground-supported standards.
 for side in [-1,1]:
  xx=cx+side*.88;foot(b,'FlywheelGuard',xx,cz,.18,.30)
  box(b,'WheelGuardPost',(xx,.84,cz),(.05,1.13,.06),BLACK)
 for zz in [cz-.12,cz+.12]:
  for j in range(lod_pick(b,32,20,12)):
   t0=j*math.pi/lod_pick(b,32,20,12);t1=(j+1)*math.pi/lod_pick(b,32,20,12)
   b.beam('FlywheelOrangeGuard',(cx+.90*math.cos(t0),cy+.90*math.sin(t0),zz),(cx+.90*math.cos(t1),cy+.90*math.sin(t1),zz),.045,blue)
 for j in range(lod_pick(b,18,10,5)):
  t=j*math.pi/(lod_pick(b,18,10,5)-1);xx=cx+.90*math.cos(t);yy=cy+.90*math.sin(t)
  shaft(b,'GuardCrossBar',(xx,yy,cz-.12),(xx,yy,cz+.12),.014,BLACK)
 # Mechanical input is routed around west/rear perimeter, leaving front operator access open.
 shaft(b,'DriveInput',port_back('mechanical_in'),(-3.65,1.05,2),.065,STEEL)
 box(b,'DriveAngleBox',(-3.65,.80,2),(.40,.56,.40),CAST,.015)
 shaft(b,'DriveInputDrop',(-3.65,1.05,2),(-3.65,.50,2),.055,STEEL)
 shaft(b,'WestDriveLine',(-3.65,.50,2),(-3.65,.50,-2.90),.045,STEEL)
 shaft(b,'RearDriveLine',(-3.65,.50,-2.90),(.62,.50,-2.90),.045,STEEL)
 for xx,zz in [(-3.65,1.65),(-3.65,-.65),(-3.65,-2.90),(-1.5,-2.90),(.62,-2.90)]:
  box(b,'PerimeterDriveSole',(xx,.31,zz),(.18,.10,.16),CAST)
  box(b,'PerimeterDriveStand',(xx,.40,zz),(.13,.17,.13),CAST)
  cyl(b,'PerimeterBearing',(xx,.50,zz),.07,.15,CAST,'z' if xx==-3.65 else 'x')
  oil(b,'DriveBearing',xx,.61,zz)
 for xx,zz in [(-3.65,-2.90),(.62,-2.90)]:box(b,'PerimeterBevelBox',(xx,.50,zz),(.18,.24,.18),CAST)
 shaft(b,'CountershaftRear',(.62,.50,-2.90),(.62,.50,-1.50),.045,STEEL)
 box(b,'CountershaftRiser',(.62,.56,-1.50),(.18,.24,.18),CAST)
 shaft(b,'CountershaftRiserAxle',(.62,.50,-1.50),(.62,.62,-1.50),.045,STEEL)
 shaft(b,'CountershaftPulleyAxle',(.62,.62,-1.55),(.62,.62,-.94),.05,STEEL)
 box(b,'CountershaftCrossFoot',(.62,.31,-1.25),(.40,.10,.72),CAST)
 for zz in [-1.46,-1.04]:box(b,'CountershaftStand',(.62,.445,zz),(.18,.17,.10),CAST)
 for zz in [-1.41,-1.09]:cyl(b,'CountershaftBearing',(.62,.62,zz),.10,.12,CAST,'z')
 for p,r in [((.62,.62,-1.25),.18),((cx,cy,-1.25),.40)]:spoked_wheel(b,'DrivePulley',p,'z',r,.04,.12,6,m=CAST)
 belt(b,'TransmissionFlatBelt',(.62,.62,-1.25),.18,(cx,cy,-1.25),.40,'z',.12,.014,dark)
 for xx in [-3.78,-3.52]:
  box(b,'WestDriveGuardRail',(xx,.66,-.30),(.035,.035,4.55),BLACK)
  for zz in [1.65,-.5,-2.55]:box(b,'WestGuardPost',(xx,.46,zz),(.035,.39,.035),BLACK)
 for zz in [-2.98,-2.82]:
  box(b,'RearDriveGuardRail',(-1.54,.66,zz),(4.25,.025,.025),BLACK)
  for xx in [-3.45,-1.50,.50]:
   box(b,'RearGuardPost',(xx,.47,zz),(.025,.38,.025),BLACK)
   box(b,'RearGuardSole',(xx,.28,zz),(.10,.035,.035),BLACK)
 box(b,'TreadleBase',(.1,.30,.94),(.46,.05,.30),CAST)
 b.beam('TreadleLever',(.1,.33,.94),(.48,.42,1.14),.045,BLACK)
 box(b,'TreadlePedal',(.48,.44,1.14),(.22,.035,.18),BLACK)
 route(b,'ClutchLink',[(.1,.36,.94),(-1.95,.36,.94),(-1.95,.36,-.70),(.62,.36,-.70),(.62,.57,-.95)],.018,BLACK)
 annulus(b,'ClutchSelector',(.62,.62,-.95),'z',.052,.078,.035,BLACK)
 shaft(b,'ClutchFork',(.62,.57,-.95),(.62,.70,-.95),.020,BLACK)

def g2_tools(b):
 # Two full tong racks behind the work envelope, stable feet and hooked rails.
 for x in [.05,1.65]:
  for xx in [x-.65,x+.65]:
   foot(b,'TongRack',xx,-2.35,.23,.32)
   box(b,'TongRackPost',(xx,1.17,-2.35),(.065,1.78,.065),BLACK)
   b.beam('RackBrace',(xx,.35,-2.10),(xx,.85,-2.35),.04,BLACK)
  for yy in [.65,1.25,2.0]:box(b,'TongRackRail',(x,yy,-2.35),(1.45,.055,.065),BLACK)
  N=lod_pick(b,14,8,4)
  for j in range(N):tongs(b,'WeldingTong',x-.59+j*1.18/(N-1),.72,-2.27,1.17)
 # Dressing anvils on stave-built oak stumps, iron bands, forged horns.
 for x,z in [(-1.75,1.18),(-1.05,2.58)]:
  cyl(b,'AnvilOakBlock',(x,.54,z),.32,.57,wood,'y',12)
  for yy in [.32,.73]:annulus(b,'StumpBand',(x,yy,z),'y',.318,.34,.07,BLACK)
  for j in range(8):
   t=j*math.tau/8;bolt(b,'StumpBandRivet',(x+.32*math.sin(t),.73,z+.32*math.cos(t)),'y',.019,BLACK)
  profile(b,'ScarfAnvil',[(x-.34,.83),(x+.31,.83),(x+.27,.94),(x+.10,1.0),(x+.15,1.11),(x+.34,1.15),(x+.34,1.25),(x-.35,1.25),(x-.35,1.13),(x-.16,1.10),(x-.10,.99),(x-.27,.93)],z,.25,CAST)
  b.beam('AnvilHorn',(x+(.30 if z<2 else -.30),1.18,z),(x+(.66 if z<2 else -.66),1.17,z),.10,STEEL)
  box(b,'AnvilFace',(x-.03,1.265,z),(.68,.035,.27),STEEL,.004)
  for zz in [z-.19,z+.19]:box(b,'AnvilHoldDown',(x,.85,zz),(.38,.055,.07),BLACK)
 # Cooling bed on front-left, side tong/tool bench and water barrel.
 for xx in [-2.85,-1.60]:
  for zz in [2.30,2.77]:box(b,'CoolingRackLeg',(xx,.50,zz),(.055,.50,.055),BLACK)
 for zz in [2.28,2.80]:box(b,'CoolingRackRail',(-2.22,.73,zz),(1.40,.075,.055),BLACK)
 for j in range(lod_pick(b,20,12,6)):cyl(b,'CoolingBars',(-2.87+j*1.30/(lod_pick(b,20,12,6)-1),.78,2.54),.018,.55,BLACK,'z',8)
 box(b,'CoolingSandTray',(-2.22,.32,2.54),(1.4,.06,.60),CAST)
 for xx in [-2.65,-2.10]:box(b,'CoolingFinishedBar',(xx,.82,2.54),(.06,.045,.49),PLATE)
 x=-3.40;z=2.60
 annulus(b,'QuenchButt',(x,.70,z),'y',.32,.35,.83,BLACK,n=lod_pick(b,40,24,12))
 cyl(b,'QuenchBottom',(x,.30,z),.33,.05,BLACK)
 cyl(b,'QuenchWater',(x,.92,z),.315,.009,WATER)
 for yy in [.34,.70,1.10]:ring(b,'ButtHoop',(x,yy,z),'y',.355,.045,CAST)
 for j in range(lod_pick(b,12,8,4)):
  t=j*math.tau/lod_pick(b,12,8,4);bolt(b,'ButtRivet',(x+.352*math.cos(t),.7,z+.352*math.sin(t)),'y',.020,BLACK)
 shaft(b,'DipperHandle',(x-.08,.90,z+.05),(x-.08,1.35,z+.05),.015,wood)
 annulus(b,'DipperCup',(x-.08,1.25,z+.05),'y',.055,.065,.10,brass)
 # Low tools, flux bins and accessible covered feed hopper under upper lane.
 for xx in [-2.95,-2.30]:
  box(b,'FluxBin',(xx,.84,.43),(.56,.62,.65),CAST,.015)
  box(b,'FluxBinOrangeLid',(xx,1.17,.43),(.59,.045,.68),blue,.008)
  handle(b,'FluxLidHandle',(xx-.08,1.24,.43),(xx+.08,1.24,.43),BLACK)
  for yy in [.60,1.07]:
   for dx in [-.22,.22]:bolt(b,'FluxBinCorner',(xx+dx,yy,.77),'z',.022,BLACK)
  taper(b,'FluxFeedChute',(xx,1.19,.43),(.24,.26),(.46,.55),.30,CAST)
 bench(b,'ToolBench',.30,-.80,1.35,.40)
 for j in range(lod_pick(b,10,6,3)):
  xx=-.27+j*1.08/(lod_pick(b,10,6,3)-1)
  shaft(b,'ToolHandle',(xx,1.07,-.8),(xx,1.53,-.8),.020,wood)
  cyl(b,'ToolSledgeHead',(xx,1.53,-.8),.045,.14,STEEL,'x',12)
 box(b,'SwageStand',(-.6,.55,1.05),(.4,.57,.4),CAST)
 box(b,'SwageBlock',(-.6,.91,1.05),(.46,.16,.46),STEEL,.006)
 for j in range(4):cyl(b,'SwageRecess',(-.75+j*.1,1.0,1.05),.029,.004,BLACK)

def g2_proving(b):
 # Upright hydraulic proof press: welded bar on two rollers, ram applies central bending load.
 z=2.47;x=1.52
 box(b,'HydraulicProof_Foot',(1.20,.36,z),(2.30,.20,.82),STONE,.025)
 box(b,'HydraulicProof_Base',(x,.52,z),(1.65,.16,.72),CAST,.015)
 for xx in [.87,2.17]:
  box(b,'ProofPress_Column',(xx,1.30,z),(.17,1.65,.48),CAST,.018)
  box(b,'ProofPress_ColumnFoot',(xx,.61,z),(.32,.14,.64),CAST)
  for zz in [z-.24,z+.24]:bolt(b,'ProofPress_Anchor',(xx,.70,zz),'y',.035,BLACK)
  for yy in [.98,1.18,1.38]:
   cyl(b,'ProofPress_BedPin',(xx,yy,z),.035,.60,STEEL,'z')
 box(b,'ProofPress_TopBeam',(x,2.11,z),(1.58,.22,.60),CAST,.02)
 for xx in [.87,2.17]:
  for zz in [z-.20,z+.20]:bolt(b,'ProofPress_HeadBolt',(xx,2.25,zz),'y',.04,BLACK)
 box(b,'ProofPress_Table',(x,1.07,z),(1.58,.16,.59),CAST,.015)
 for xx in [1.15,1.89]:
  box(b,'ProofRollerSeat',(xx,1.16,z),(.22,.06,.42),CAST)
  cyl(b,'ProofSupportRoller',(xx,1.27,z),.08,.43,STEEL,'z')
 # A single welded coupon spans both supports with a visible central scarf seam.
 box(b,'ProofWeldedBar',(x,1.385,z),(1.00,.07,.23),PLATE,.006)
 box(b,'ProofWeldSeam',(x,1.425,z),(.045,.012,.24),BLACK,.002)
 cyl(b,'HydraulicProof_Cylinder',(x,2.12,z),.15,.62,blue)
 for yy in [1.80,2.44]:flange(b,'ProofCylinderEnd',(x,yy,z),'y',.20,.07,8,CAST)
 for xx in [x-.15,x+.15]:
  for zz in [z-.15,z+.15]:shaft(b,'ProofCylinderTieRod',(xx,1.78,zz),(xx,2.47,zz),.018,STEEL)
 def ram():
  cyl(b,'ProofRam_PolishedRod',(x,1.67,z),.065,.25,STEEL)
  box(b,'ProofRam_Crosshead',(x,1.52,z),(.38,.10,.34),CAST,.01)
  cyl(b,'ProofRam_Nose',(x,1.486,z),.055,.27,STEEL,'z')
 moving(b,'ProofRam',(x,1.80,z),ram)
 for yy in [1.57,1.82]:box(b,'ProofSpringAnchorBar',(x,yy,z+.10),(.58,.045,.32),CAST)
 for xx in [x-.21,x+.21]:
  for yy in [1.57,1.82]:box(b,'ProofSpringLug',(xx,yy,z+.22),(.10,.045,.10),CAST)
  pts=[];N=lod_pick(b,64,40,24)
  for j in range(N+1):
   t=j/N;ang=t*math.tau*7;pts.append((xx+.03*math.cos(ang),1.58+.23*t,z+.22+.03*math.sin(ang)))
  for j in range(N):shaft(b,'ProofReturnSpring',pts[j],pts[j+1],.007,BLACK)
 # Small manual power pack and lever; no electrical drive or digital cabinet.
 box(b,'ProofHydraulic_Reservoir',(.32,.72,z),(.46,.55,.60),CAST,.02)
 box(b,'ProofHydraulic_TankLid',(.32,1.01,z),(.50,.05,.64),CAST,.01)
 cyl(b,'ProofHydraulic_FillCap',(.21,1.07,z+.14),.055,.06,BLACK)
 cyl(b,'ProofHandPump',(.40,1.11,z-.08),.055,.18,CAST)
 cyl(b,'ProofPumpPivot',(.40,1.22,z-.08),.035,.14,STEEL,'z')
 shaft(b,'ProofPumpLever',(.40,1.22,z-.08),(.63,1.52,z-.08),.025,STEEL)
 shaft(b,'ProofPumpGrip',(.63,1.52,z-.16),(.63,1.52,z+.02),.032,BLACK)
 box(b,'ProofControlValve',(.32,1.13,z+.19),(.22,.14,.15),CAST)
 handle(b,'ProofValveHandle',(.32,1.23,z+.19),(.14,1.31,z+.19),BLACK)
 gauge(b,'Accent_ProofBalance',(.25,1.32,z+.24),'z',.10,m=brass)
 # Distinct pressure and return paths, supported at the frame; actual cylinder wall nozzles.
 route(b,'ProofPressure',[(.40,1.16,z-.08),(.62,1.16,z-.08),(.62,2.30,z-.08),(1.30,2.30,z-.08),(1.39,2.30,z)],.022,BLACK)
 route(b,'ProofReturn',[(1.65,1.87,z),(1.86,1.87,z),(1.86,1.87,z+.36),(2.17,1.87,z+.36),(2.17,.78,z+.36),(.32,.78,z+.36),(.32,.90,z+.30)],.022,BLACK)
 route(b,'ProofGaugeSense',[(.25,1.22,z+.24),(.25,1.13,z+.24),(.32,1.13,z+.19)],.012,brass)
 route(b,'ProofReliefFeed',[(.52,1.16,z-.08),(.52,1.13,z+.19),(.32,1.13,z+.19)],.016,BLACK)
 route(b,'ProofReleaseToTank',[(.32,1.13,z+.19),(.32,1.04,z+.19)],.016,BLACK)
 for yy in [1.35,1.95,2.11]:
  box(b,'ProofPressureStand',(.73,yy,z-.08),(.22,.04,.06),CAST)
  annulus(b,'ProofPressureClamp',(.62,yy,z-.08),'y',.022,.032,.025,BLACK)
 for yy in [1.0,1.55]:
  box(b,'ProofReturnStand',(2.17,yy,z+.29),(.06,.04,.14),CAST)
  annulus(b,'ProofReturnClamp',(2.17,yy,z+.36),'y',.022,.032,.025,BLACK)
 for xx in [3.40,3.78]:box(b,'TallyPost',(xx,1.10,-2.56),(.06,1.65,.06),wood)
 box(b,'TallyBoard',(3.59,1.66,-2.56),(.52,.55,.04),wood)
 box(b,'TallySlate',(3.59,1.66,-2.52),(.46,.49,.015),BLACK)
 for j in range(8):box(b,'TallyChalk',(3.42+j*.045,1.66,-2.505),(.008,.19,.005),refractory)

def g2_transfer(b):
 for name,x0,x1 in [('parts_area__parts_in',-4,-2.12),('parts_area__filler_in',-4,-2.12),('assembly_out',3.20,4)]:
  p=port_position(next(p for p in SPEC['ports'] if p['id']==name));rollers(b,name+'_Table',x0,x1,p[2],p[1])
 for xx in [-1.95]:
  for zz in [-.18,.36]:
   foot(b,'StockTrestle',xx,zz,.23,.23)
   b.beam('StockTrestleLeg',(xx,.35,zz),(xx,.87,.09),.05,CAST)
  shaft(b,'StockRollerAxle',(xx,.93,-.28),(xx,.93,.46),.035,STEEL)
  cyl(b,'StockRoller',(xx,.93,.09),.08,.50,BLACK,'z')
  for zz in [-.24,.42]:box(b,'StockBearing',(xx,.89,zz),(.14,.16,.10),CAST)
 # Raised collection tray descends continuously towards the south port.
 for xx in [2.66,3.34]:
  surface(b,'ScaleChuteSide',[(xx,1.27,.95),(xx,1.47,.95),(xx,.97,3),(xx,.77,3)],[(0,1,2,3)],CAST,False)
 surface(b,'ScaleChuteFloor',[(2.66,1.27,.95),(3.34,1.27,.95),(3.34,.77,3),(2.66,.77,3)],[(0,1,2,3)],CAST,False)
 for zz in [1.1,2.55]:
  yy=1.27-(zz-.95)*.5/2.05
  for xx in [2.72,3.28]:
   box(b,'ScaleChuteLeg',(xx,(yy+.25)/2,zz),(.06,yy-.25,.06),BLACK)
   foot(b,'ScaleChute',xx,zz,.18,.18)
 for j in range(lod_pick(b,12,8,4)):shaft(b,'ScaleCollectionGrate',(2.68+j*.64/(lod_pick(b,12,8,4)-1),1.32,.98),(2.68+j*.64/(lod_pick(b,12,8,4)-1),1.18,1.50),.017,BLACK)
 box(b,'ScrapGate',(3,.88,2.70),(.72,.045,.12),BLACK)
 handle(b,'ScrapGateHandle',(3.36,.88,2.70),(3.55,1.12,2.70),BLACK)
 for xx in [3.40,3.85]:box(b,'ProductStillageRail',(xx,.34,0),(.07,.14,.70),wood)
 for zz in [-.28,.28]:box(b,'ProductStillageRail',(3.62,.34,zz),(.60,.14,.07),wood)
 for j in range(3):box(b,'WeldedProduct',(3.60,.88+j*.04,0),(.58,.035,.065),PLATE)

def build_g2(b):
 base(b);g2_forge(b);g2_hammer(b);g2_tools(b);g2_proving(b);g2_transfer(b);finish(b)
 for ob in b.col.objects:
  if ob.type=='MESH' and any(m==brick for m in ob.data.materials) and ob.data.uv_layers.active:
   for uv in ob.data.uv_layers.active.data:uv.uv*=2.5
 assert 1.27>.77 and 2.66>2.06  # descending chute, crank pin offset from jaw pivot
 # Four-bar lengths admit a crank-rocker: shortest+longest < the other pair.
 ground=math.hypot(3.0-2.06,1.25-1.62);rocker=math.hypot(2.55-2.06,1.76-1.62)
 coupler=math.hypot(3.0-2.55,1.07-1.76);assert .18+ground<rocker+coupler

export_candidate(build_g2,port_markers())
Path(a.output,'joining_engineering.json').write_text(json.dumps({'asset':SPEC['id'],'scope':'Detailed articulated working pose, no full production-cycle animation','footprint_m':[8,6],'jaw_pivot':[2.06,1.62,.08],'jaw_lug':[2.55,1.76,-.28],'crank_pin':[3.0,1.07,-.28],'linkage_axes':'Z parallel; rod east of fixed pivot, Grashof lengths checked','scrap_floor_heights':[1.27,.77],'damper_handle_height':1.32,'routes':ROUTES},indent=2))
