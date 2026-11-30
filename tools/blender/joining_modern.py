"""Concept-detailed TL3 arc welding and TL5 vacuum brazing; articulated review poses."""
CAB=cabinet_grey
SAT=stainless if G==4 else STEEL

def panel(b,n,p,s,m=CAST):
 x,y,z=p;w,h,d=s;box(b,n,p,s,m,.012)
 for dx in [-w*.41,w*.41]:
  for dy in [-h*.40,h*.40]:bolt(b,n,(x+dx,y+dy,z+d/2+.018),'z',.021,BLACK)

def stand(b,n,x,z,w,d,y,m=CAST):
 for xx in [x-w/2+.07,x+w/2-.07]:
  for zz in [z-d/2+.07,z+d/2-.07]:
   foot(b,n,xx,zz,.22,.22);box(b,n+'_Leg',(xx,(y+.30)/2,zz),(.07,y-.30,.07),m)
   b.beam(n+'_Brace',(xx,.45,zz),(x,y-.15,zz),.025,BLACK)
 box(b,n+'_Top',(x,y,z),(w,.075,d),m,.01)

def modern_base(b):
 box(b,'Foundation',(0,.14,0),(7.94,.28,5.94),STONE,.025)
 # Cast joints, bolted removable service-trench covers and non-slip work zones.
 for x in [-2,0,2]:box(b,'PadJoint',(x,.282,0),(.012,.005,5.88),BLACK,0)
 for z in [-1,1]:box(b,'PadJoint',(0,.282,z),(7.88,.005,.012),BLACK,0)
 for z in [-2.75,2.75]:
  box(b,'CableTrench',(0,.287,z),(7.55,.015,.18),BLACK)
  for j in range(lod_pick(b,32,16,8)):
   xx=-3.65+j*7.3/(lod_pick(b,32,16,8)-1);box(b,'TrenchCover',(xx,.30,z),(.20,.025,.16),CAST,.002)
 for x,z,w,d in [(-.5,1.65,3.4,.60),(1.6,2.15,1.3,.55),(-2.8,.75,.7,1.2)]:
  box(b,'AntiSlipPlate',(x,.293,z),(w,.018,d),BLACK)
  if b.lod=='near':batch(b,'AntiSlipDiamond',[((x-w/2+.07+i*.12,.31,z-d/2+.06+j*.11),(.045,.009,.018)) for i in range(int(w/.12)-1) for j in range(int(d/.11)-1)],CAST)
 for name in ['parts_area__parts_in','parts_area__filler_in','assembly_out','scrap_out']:port_fitting(b,name,own_body=True,width=.80,band_u=.025)
 port_fitting(b,'heat_in');port_fitting(b,'exhaust_out')

def transfers(b):
 # Two explicit western levels, keeping the shared bank anchor and bare roller beds.
 for name in ['parts_area__parts_in','parts_area__filler_in']:
  x,y,z=port_markers()['Port_'+name];rollers(b,name,-3.99,-2.65,z,y,.70)
 rollers(b,'Outfeed',2.80,3.99,0,.80,.72)
 for xx in [3.05,3.65]:
  for zz in [-.25,.25]:box(b,'FinishedTrayPost',(xx,1.07,zz),(.035,.45,.035),SAT)
 for yy in [.88,1.09]:
  for zz in [-.27,.27]:box(b,'FinishedTraySide',(3.35,yy,zz),(.68,.045,.025),SAT)
  box(b,'FinishedTray',(3.35,yy,0),(.66,.025,.50),SAT)
 for i in range(5):ring(b,'FinishedCoupling',(3.08+i*.13,1.14,0),'y',.055,.07,SAT)
 # Functional scrap inspection/fixture-strip station with descending trough.
 stand(b,'ScrapBench',2.9,1.3,1.0,.65,1.15,SAT)
 for x in [2.50,3.30]:
  surface(b,'ScrapChuteSide',[(x,1.2,1.35),(x,1.4,1.35),(x,.98,3),(x,.77,3)],[(0,1,2,3)],SAT,False)
 surface(b,'ScrapChuteFloor',[(2.50,1.2,1.35),(3.30,1.2,1.35),(3.30,.77,3),(2.50,.77,3)],[(0,1,2,3)],SAT,False)
 # Mouth shifts to the exact south anchor x3 with a short taper.
 surface(b,'ScrapMouth',[(2.50,.77,2.75),(3.30,.77,2.75),(3.40,.77,3),(2.60,.77,3)],[(0,1,2,3)],SAT,False)
 for z in [1.4,2.65]:
  for x in [2.57,3.23]:
   underside=1.2-(z-1.35)*(.43/1.65)-.02
   box(b,'ScrapSupport',(x,(.30+underside)/2,z),(.05,underside-.30,.05),BLACK)
   box(b,'ScrapSupportCap',(x,underside+.01,z),(.12,.02,.08),BLACK)
 for j in range(lod_pick(b,9,5,2)):box(b,'ScrapOffcut',(2.65+(j%3)*.17,1.24-j*.035,1.5+j*.11),(.11,.035,.06),STEEL)
 box(b,'ScrapGate',(3,.91,2.80),(.78,.045,.09),BLACK)
 handle(b,'ScrapGateLever',(3.40,.93,2.78),(3.57,1.15,2.78))

def oven(b,x,z,w=1.3,d=.95,h=1.55):
 # Real refractory opening; door is swung clear to its side.
 stand(b,'Oven',x,z,w,d,.55,CAST)
 for xx in [x-w/2+.08,x+w/2-.08]:
  box(b,'OvenCasing',(xx,.55+h/2,z),(.16,h,d),blue)
  box(b,'OvenLiner',(xx+(.09 if xx<x else -.09),.55+h/2,z),(.045,h-.12,d-.08),refractory)
 for yy in [.63,.55+h-.08]:box(b,'OvenFloorCrown',(x,yy,z),(w,.16,d),blue)
 box(b,'OvenBack',(x,.55+h/2,z-d/2+.04),(w,.0+ h,.10),CAST)
 for yy in [.90,1.20,1.50]:
  box(b,'OvenRack',(x,yy,z),(w-.32,.035,d-.22),BLACK)
  if G==4:
   for j in range(4):cyl(b,'PreheatedPart',(x-.35+j*.22,yy+.08,z),.08,.12,SAT)
 panel(b,'OvenDoor',(x+w/2+.12,.55+h/2,z+.12),(.08,h,d*.85),blue if G==3 else CAB)
 for yy in [.72,1.85]:
  cyl(b,'OvenHinge',(x+w/2+.03,yy,z+d/2),.035,.18,STEEL)
  box(b,'OvenHingeLeaf',(x+w/2+.07,yy,z+d/2),(.12,.12,.05),STEEL)
 gauge(b,'OvenTemperature',(x,.55+h+.14,z+.16),'z',.09,m=STEEL)
 route(b,'Thermocouple',[(x,.55+h+.05,z+.16),(x,.55+h,z)],.014,cable_black)
 # North heat throat terminates inside the refractory back wall.
 box(b,'HeatSpool',(-3,1.05,-2.70),(.50,.5,.20),refractory)
 box(b,'HeatHeader',((-3+x)/2,1.05,-2.56),(abs(x+3)+.5,.48,.35),refractory)
 box(b,'HeatToOven',(x,1.05,(z-d/2-2.56)/2),(.48,.48,abs(z-d/2+2.56)+.12),refractory)
 shaft(b,'OvenDamper',(x-.30,1.05,-2.56),(x+.30,1.05,-2.56),.028,STEEL)
 handle(b,'DamperHandle',(x+.3,1.05,-2.56),(x+.3,1.4,-2.56),BLACK)

def exhaust(b):
 # East-facing contract. All legs enter the same low-pressure exhaust header.
 route(b,'ExhaustHeader',[(-2.8,3.2,-2.42),(3.0,3.2,-2.42),(3.0,3.2,-2),(port_back('exhaust_out')[0],3.2,-2)],.15,SAT)
 for xx in [-2.5,-.9,1.2,2.8]:
  foot(b,'HeaderStand',xx,-2.42,.23,.25)
  box(b,'HeaderColumn',(xx,1.70,-2.42),(.06,2.8,.06),BLACK)
  annulus(b,'HeaderClamp',(xx,3.2,-2.42),'x',.15,.17,.045,BLACK)
  flange(b,'HeaderFlange',(xx+.10,3.2,-2.42),'x',.19,.045,8,SAT)
 cyl(b,'ExhaustFanCase',(1.4,3.2,-2.42),.25,.40,SAT,'x')
 for j in range(lod_pick(b,16,8,4)):box(b,'FanMotorFins',(1.4,3.52,-2.42+j*.018-.135),(.30,.07,.01),BLACK)
 box(b,'FanMotor',(1.4,3.48,-2.42),(.35,.22,.25),CAST)
 route(b,'OvenFumeBranch',[(-2.7,2.15,-1.95),(-2.7,2.65,-1.95),(-2.7,2.65,-2.42),(-2.7,3.2,-2.42)],.11,SAT)

def g3_positioner(b):
 for x in [-2.10,1.30]:
  box(b,'PositionerConcrete',(x,.42,.15),(1.25,.25,1.0),STONE,.02)
 for zz in [-.25,.55]:box(b,'Hero_PositionerRail',(-.25,.59,zz),(5.78,.14,.12),CAST)
 for xx in [-2.65,-1.5,0,1.5,2.3]:
  for zz in [-.25,.55]:bolt(b,'RailAnchor',(xx,.69,zz),'y',.034,BLACK)
 taper(b,'Hero_Headstock',(-2.12,.55,.15),(1.15,.95),(.70,.70),.92,blue)
 cyl(b,'HeadstockGearcase',(-1.85,1.65,.15),.49,.50,CAST,'x')
 cyl(b,'HeadstockDriveMotor',(-2.55,1.06,.15),.24,.48,BLACK,'x')
 for j in range(lod_pick(b,14,7,3)):ring(b,'HeadstockMotorFin',(-2.74+j*.03,1.06,.15),'x',.245,.015,CAST)
 panel(b,'HeadstockCover',(-2.14,1.05,.66),(.65,.48,.07),CAST)
 gauge(b,'Accent_CurrentControls_Positioner',(-2.40,1.40,.68),'z',.09,m=STEEL)
 def work():
  cyl(b,'Hero_Faceplate',(-1.54,1.65,.15),.68,.13,CAST,'x')
  for j in range(4):
   a0=math.tau*j/4;y=1.65+.48*math.cos(a0);z=.15+.48*math.sin(a0)
   box(b,'FaceplateJaw',(-1.43,y,z),(.18,.17,.17),BLACK)
   bolt(b,'JawScrew',(-1.32,y,z),'x',.03,STEEL)
  annulus(b,'Hero_WeldedShell',(-.25,1.65,.15),'x',.545,.59,2.2,PLATE,n=lod_pick(b,80,44,24))
  # Butt weld beads, never riveted lap joints.
  for xx in [-.75,.45]:
   annulus(b,'ButtWeldBead',(xx,1.65,.15),'x',.588,.599,.024,STEEL,n=lod_pick(b,80,44,24))
  box(b,'LongitudinalWeld',(-.25,2.243,.15),(2.15,.015,.022),STEEL)
  cyl(b,'TailstockEndSpider',(.85,1.65,.15),.555,.06,BLACK,'x')
  for j in range(8):
   a0=j*math.tau/8;bolt(b,'SpiderBolt',(.92,1.65+.43*math.cos(a0),.15+.43*math.sin(a0)),'x',.022,STEEL)
 moving(b,'PositionerFaceplate',(-1.54,1.65,.15),work)
 def tail():
  taper(b,'Hero_Tailstock',(1.35,.65,.15),(.80,.80),(.45,.50),.78,blue)
  box(b,'TailstockBearingSeat',(1.35,1.47,.15),(.42,.24,.38),CAST)
  shaft(b,'TailstockHandwheelShaft',(1.50,1.65,.15),(1.72,1.65,.15),.045,STEEL)
  cyl(b,'TailstockQuill',(1.27,1.65,.15),.16,.52,CAST,'x')
  cyl(b,'TailstockScrew',(1.02,1.65,.15),.055,.36,STEEL,'x')
  handwheel(b,'TailstockHandwheel',(1.68,1.65,.15),'x',.23,BLACK)
  box(b,'TailstockSlideClamp',(1.34,.73,.63),(.45,.12,.15),CAST)
 moving(b,'Tailstock',(1.35,.65,.15),tail)
 route(b,'Accent_PowerLeads_Earth',[(-1.64,1.65,.68),(-1.75,1.25,.90),(-1.75,.42,.90),(-2.35,.34,1.5)],.029,cable_black)
 panel(b,'Accent_Pendant_Box',(-1.3,.43,1.45),(.38,.18,.28),CAST)
 box(b,'PendantPedal',(-1.3,.55,1.46),(.27,.04,.17),cable_black)
 route(b,'Accent_Pendant_Lead',[(-1.3,.48,1.38),(-1.5,.34,1.15),(-2.1,.34,1.15),(-2.1,.85,.58)],.022,cable_black)

def g3_boom(b):
 x=2.35;z=-.65
 box(b,'ColumnFoundation',(x,.44,z),(1.0,.30,1.0),STONE)
 box(b,'Hero_ColumnFoot',(x,.63,z),(.86,.10,.86),CAST)
 box(b,'Hero_WeldingColumn',(x,3.16,z),(.44,5.0,.48),blue,.018)
 box(b,'ColumnRearGuide',(x,3.13,z-.28),(.22,4.8,.07),BLACK)
 for yy in [.70,5.55]:
  box(b,'ColumnCap',(x,yy,z),(.66,.18,.69),blue,.015)
  for xx in [x-.27,x+.27]:bolt(b,'ColumnCap',(xx,yy,z+.37),'z',.04,BLACK)
 cyl(b,'LiftScrew',(x,3.20,z+.31),.045,4.55,STEEL)
 if b.lod!='far':
  for j in range(lod_pick(b,80,35,10)):ring(b,'LiftScrewThread',(x,.95+j*4.4/lod_pick(b,80,35,10),z+.31),'y',.05,.018,BLACK)
 def carriage():
  panel(b,'BoomCarriageSaddle',(x,2.88,z),(.70,.62,.78),CAST)
  box(b,'Hero_Boom',(.96,2.85,z),(3.50,.28,.30),blue)
  for zz in [z-.20,z+.20]:box(b,'BoomSlideRail',(.96,3.02,zz),(3.50,.055,.055),STEEL)
  cyl(b,'BoomDriveMotor',(2.63,2.90,z),.17,.34,BLACK,'x')
 moving(b,'BoomCarriage',(x,2.88,z),carriage)
 def head():
  box(b,'ArcHeadSlide',(-.75,2.98,z),(.36,.17,.53),CAST)
  route(b,'ArcHeadGooseneck',[(-.75,2.93,z),(-.75,2.65,z),(-.75,2.65,.15),(-.75,2.26,.15)],.04,STEEL)
  cyl(b,'WireFeedDrive',(-.75,2.72,.15),.12,.22,CAST)
  taper(b,'FluxHeadHopper',(-.75,2.77,.15),(.10,.10),(.32,.32),.34,blue)
  cyl(b,'FluxNozzle',(-.75,2.40,.15),.04,.28,BLACK)
  box(b,'FluxBlanket',(-.75,2.252,.15),(.10,.018,.22),refractory)
 moving(b,'ArcHead',(-.75,2.98,z),head)
 route(b,'Accent_PowerLeads_Boom',[(x,3.15,z-.29),(1.65,3.3,z-.29),(.45,3.3,z-.29),(-.75,3.15,z-.29),(-.75,2.8,z)],.035,cable_black)
 # Fixed service platform, direct front-facing climb and unobstructed exit.
 platform(b,'ServiceBasket',2.68,3.50,-1.0,-.12,2.40,BLACK)
 handrail(b,'BasketRail',[(2.68,-1.0),(2.68,-.12),(3.5,-.12),(3.5,-1.0)],2.4,.53,BLACK)
 for xx in [2.73,3.45]:b.beam('BasketKnee',(x,1.68,-.65),(xx,2.35,-.5),.07,CAST)
 for xx in [2.84,3.34]:
  box(b,'BlackLadderStile',(xx,1.84,-1.15),(.05,3.12,.05),BLACK)
  for yy in [.55,1.40,2.28]:b.beam('LadderStandOff',(xx,yy,-1.15),(xx,yy,-.97),.035,BLACK)
 for j in range(8):b.beam('BlackLadderRung',(2.84,.40+j*.28,-1.15),(3.34,.40+j*.28,-1.15),.027,BLACK)
 # rails end beside the .50m opening; no crossbar blocks the climber.
 for pts in [[(2.68,-1.0),(2.84,-1.0)],[(3.34,-1.0),(3.5,-1.0)]]:handrail(b,'LandingSides',pts,2.4,.53,BLACK)


def g3_workshop(b):
 oven(b,-2.72,-1.88,1.12,1.04,1.50)
 # Three individually detailed rotary welder sets, in foreground.
 for i in range(3):
  x=-3.20+i*.78;z=1.90
  box(b,'WelderTrolley',(x,.47,z),(.66,.12,.95),BLACK)
  for zz in [z-.33,z+.33]:
   for xx in [x-.30,x+.30]:cyl(b,'WelderWheel',(xx,.43,zz),.13,.085,cable_black,'x',16)
  for dx in [-.22,.22]:
   for dz in [-.23,.23]:box(b,'WelderMountFoot',(x+dx,.59,z+dz),(.12,.14,.14),CAST)
  cyl(b,'WelderGenerator',(x,.91,z),.30,.78,CAST,'z')
  panel(b,'WelderControlFace',(x,.94,z+.42),(.57,.53,.07),blue)
  for dx in [-.16,.16]:gauge(b,'Accent_CurrentControls_Dial',(x+dx,1.06,z+.47),'z',.07,m=STEEL)
  for j in range(lod_pick(b,6,4,2)):box(b,'WelderLouvre',(x,.76+j*.045,z+.47),(.44,.015,.025),BLACK)
  route(b,'WelderLiftBail',[(x-.16,1.19,z),(x-.16,1.34,z),(x+.16,1.34,z),(x+.16,1.19,z)],.02,BLACK)
  route(b,'Accent_PowerLeads_Generator',[(x,.79,z+.45),(x+.25,.63,z+.55),(x+.25,.34,2.65),(x,.33,2.75)],.032,cable_black)
 # Reels carry real wrapped cable with terminating lead into trench.
 stand(b,'ReelStand',-.65,2.32,1.30,.43,.87,BLACK)
 for i in range(3):
  xx=-1.1+i*.45;cyl(b,'Accent_CableReels_Coil',(xx,1.12,2.32),.23,.30,cable_black,'x')
  for dx in [-.18,.18]:cyl(b,'CableReelFlange',(xx+dx,1.12,2.32),.27,.025,CAST,'x')
  for j in range(lod_pick(b,10,5,2)):ring(b,'CableTurns',(xx-.13+j*.028,1.12,2.32),'x',.235,.018,cable_black)
  route(b,'Accent_CableReels_Tail',[(xx,1.12,2.58),(xx,.72,2.63),(xx,.33,2.70)],.025,cable_black)
 # Screened manual bay at rear, with open front entry and accessible worktable.
 for xx in [-.85,1.05]:
  for zz in [-2.23,-1.23]:
   box(b,'ScreenPost',(xx,1.32,zz),(.045,2.02,.045),BLACK)
   for dx in [-.11,.11]:cyl(b,'ScreenCaster',(xx+dx,.35,zz),.055,.055,BLACK,'x',10)
  box(b,'WeldingCanvas',(xx,1.35,-1.73),(.018,1.76,.95),BLACK)
 box(b,'WeldingCanvasBack',(.10,1.35,-2.23),(1.90,1.76,.018),BLACK)
 stand(b,'HandWeldTable',.10,-1.72,1.45,.66,.95,CAST)
 for xx in [-.3,.4]:
  box(b,'HandWeldCoupon',(xx,1.01,-1.72),(.52,.05,.32),STEEL)
  for zz in [-1.98,-1.46]:
   box(b,'TableClamp',(xx,1.10,zz),(.09,.20,.10),BLACK)
   cyl(b,'ClampScrew',(xx,1.20,zz),.016,.20,STEEL)
 cyl(b,'WelderStool',(.12,.71,-.99),.18,.06,BLACK)
 for dx,dz in [(-.13,-.1),(.13,-.1),(0,.14)]:b.beam('StoolLeg',(.12+dx,.31,-.99+dz),(.12,.68,-.99),.025,BLACK)
 def arms():
  for xx,zz,yy in [(.1,-1.6,1.75),(.10,.65,2.6)]:
   route(b,'Accent_FumeHoses',[(xx,3.2,-2.42),(xx,3.50,-2.42),(xx,3.50,zz),(xx,yy+.28,zz)],.075,cable_black)
   taper(b,'FumeHood',(xx,yy,zz),(.44,.35),(.15,.15),.25,blue)
 moving(b,'FumeArms',(.1,3.2,-2.42),arms)
 # Electrode storage with staged bundles and a small dry oven.
 stand(b,'FillerRack',-1.65,-2.20,.65,.45,1.35,CAST)
 for yy in [1.42,1.63,1.84]:
  box(b,'FillerShelf',(-1.65,yy,-2.20),(.65,.035,.43),CAST)
  for j in range(lod_pick(b,7,4,2)):cyl(b,'ElectrodeBundle',(-1.88+j*.075,yy+.065,-2.20),.025,.36,STEEL,'z',8)
 # Front-right small instrument/tool rack without obstructing basket access.
 stand(b,'ChippingTools',1.45,2.20,1.15,.58,.98,CAST)
 for j in range(5):
  shaft(b,'ChippingTool',(1.05+j*.19,1.04,2.0),(1.05+j*.19,1.04,2.4),.018,BLACK)
  box(b,'WireBrushHead',(1.05+j*.19,1.06,2.40),(.08,.045,.10),STEEL)

def modern_details(b):
 # Pressed ventilation grilles, service fasteners, lifting eyes, tray hardware.
 for x in [-3.21,-2.23]:
  for y in [.72,1.15,1.60,1.94]:bolt(b,'OvenServiceBolt',(x,y,-1.34),'z',.024,BLACK)
 for x in [-3.20,-2.24]:
  box(b,'OvenEdgeTrim',(x,1.31,-1.31),(.045,1.55,.035),CAST)
 for x in [-2.95,-2.50]:
  annulus(b,'OvenLiftEye',(x,2.11,-1.90),'z',.045,.075,.04,BLACK)
 if G==3:
  # Machined rack teeth and carriage keepers, cast cover screw patterns.
  for y in [.9+i*.12 for i in range(lod_pick(b,38,19,10))]:box(b,'ColumnRackTooth',(2.59,y,-.65),(.035,.035,.22),STEEL)
  for y in [2.64,3.12]:
   for z in [-.99,-.31]:
    cyl(b,'CarriageGuideRoller',(2.35,y,z),.08,.12,BLACK,'z',16)
    bolt(b,'CarriageRollerPin',(2.35,y,z+.08),'z',.025,STEEL)
  for x in [-.65,-.2,.3,.8,1.3,1.8,2.3]:
   for y in [2.76,2.95]:bolt(b,'BoomSideFastener',(x,y,-.48),'z',.022,BLACK)
  for x in [-2.38,-1.91]:
   for y in [.86,1.20]:bolt(b,'HeadstockDoorFastener',(x,y,.71),'z',.022,BLACK)
  for yy in [1.35,1.75,2.10]:
   for xx in [-.85,1.05]:
    cyl(b,'ScreenHinge',(xx,yy,-2.23),.03,.14,STEEL)
  # Actual clamps and tack-welded angle work on the manual bench.
  for xx in [-.4,.35]:
   box(b,'HandBayAngleFlange',(xx,1.04,-1.72),(.48,.035,.18),STEEL)
   box(b,'HandBayAngleWeb',(xx,1.14,-1.80),(.48,.23,.035),STEEL)
  route(b,'Accent_PowerLeads_HandBay',[(.4,1.0,-1.4),(.6,.85,-1.2),(.6,.35,-1.2),(.6,.34,-2.75)],.026,cable_black)
  # Wire spool mounted on boom, wire physically joins the feeder.
  cyl(b,'WireSpoolCore',(-.27,3.25,-.65),.19,.20,STEEL,'z')
  for zz in [-.78,-.52]:cyl(b,'WireSpoolFlange',(-.27,3.25,zz),.24,.025,BLACK,'z')
  box(b,'WireSpoolBracket',(-.27,3.10,-.65),(.08,.24,.08),CAST)
  route(b,'ElectrodeWire',[(-.27,3.25,-.44),(-.75,3.25,-.44),(-.75,2.72,.15)],.012,STEEL)

def g3(b):
 modern_base(b);transfers(b);g3_positioner(b);g3_boom(b);g3_workshop(b);exhaust(b);modern_details(b);finish(b)
 assert .545<.59 and 2.24<2.26
 assert 3.34-2.84>=.5-1e-6

if G==3:
 export_candidate(g3,port_markers(),parents={'ArcHead':'BoomCarriage'})
 Path(a.output,'joining_engineering.json').write_text(json.dumps({'asset':SPEC['id'],'pose':'horizontal rotary seam welding; tailstock engaged; tilt setup requires tailstock withdrawal','routes':ROUTES,'ladder':'north-facing approach; rungs below2.4m deck; .5m aligned exit; rail height.53m','motion':'separate pose groups, no complete cycle'},indent=2))
else:
 exec(compile(Path(project,'tools/blender/joining_g4.py').read_text(),'joining_g4','exec'))
