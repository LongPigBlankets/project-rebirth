"""TL3 paired rectangular cell bank and horizontal compressed plate stack.
Uses the established G1 detail helpers; original G1 geometry remains unchanged.
"""
from pathlib import Path
import sys,math
project=sys.argv[sys.argv.index('--project')+1]
_shared=Path(project,'tools/blender/electrolyser_builder.py').read_text().split('\nexport_candidate(build,port_markers())')[0]
exec(compile(_shared.replace("assert SPEC['id']=='electrolyser_g1'","assert SPEC['id']=='electrolyser_g2'"),'electrolyser_g1_helpers','exec'))
BLACK=paint('ForgedIron');LAG=paint('InsulationLagging')
industrial_finishes.bind(BLACK,project,'ForgedIron');industrial_finishes.bind(LAG,project,'InsulationLagging')
BX=-1.65;BZ=-.30;CX=2.18;CY=1.85;CZ=-.30

_vessel=vessel
def vessel(b,n,x,z,r,y0,y1):
 before=set(b.col.objects);_vessel(b,n,x,z,r,y0,y1)
 for ob in set(b.col.objects)-before:
  if ob.name.startswith(n+'_Clamp') or ob.name.startswith(n+'_Bracket'):bpy.data.objects.remove(ob,do_unlink=True)
 for y in (y0+.28,y1-.28):annulus(b,n+'_ShellBand',(x,y,z),'y',r-.002,r+.025,.04,IRON,n=lod_pick(b,32,20,12))

def fasteners(b,n,x0,x1,y0,y1,z):
 if b.lod=='near':
  for x in (x0,x1):
   for y in (y0,y1):bolt(b,n,(x,y,z),r=.018)
def bank(b):
 for x in (-3.35,-1.65,.05):
  for z in (-.92,.32):
   box(b,'Hero_Bank_StonePier',(x,.32,z),(.42,.28,.42),STONE)
   box(b,'Hero_Bank_Footplate',(x,.48,z),(.48,.04,.48),IRON)
   for dx in (-.16,.16):bolt(b,'BankAnchor',(x+dx,.525,z),'y')
 for z in (-1.14,.54):i_beam(b,'Hero_Bank_BaseRail',(-3.75,.59,z),(.45,.59,z),.16,.12,BLACK)
 for i in range(6):
  x=-3.4+i*.7;n=f'Hero_Bank_Cell{i}'
  box(b,n+'_LowerShell',(x,1.45,BZ),(.68,1.65,1.80),IRON,.025)
  # Lower plain cast iron, green upper side panels and shaped removable lid.
  for zz in (-1.215,.615):
   box(b,n+'_UpperGreenPanel',(x,2.40,zz),(.59,.58,.025),blue,.012)
   box(b,n+'_RecessedPanel',(x,1.55,zz),(.53,.95,.025),SLATE,.012)
   for xx in (x-.31,x+.31):
    box(b,n+'_VerticalRib',(xx,1.7,zz+(.028 if zz>0 else -.028)),(.065,2.05,.055),IRON)
    for yy in (.79,1.40,2.05,2.57):bolt(b,n+'_Rib',(xx,yy,zz+(.063 if zz>0 else -.063)),r=.018)
   for yy in (.72,2.15,2.67):box(b,n+'_CastBand',(x,yy,zz),(.70,.055,.07),IRON)
  # Sloped hip lid: closed profile with actual flange, hinge and clamp hardware.
  verts=[(x+xx,y,BZ+zz) for y,w,d in [(2.73,.68,1.82),(2.88,.55,1.56)] for xx,zz in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]
  surface(b,n+'_GreenHood',verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],blue,False)
  box(b,n+'_LidGasket',(x,2.715,BZ),(.69,.025,1.83),dark)
  for zz in (-1.16,.56):
   box(b,n+'_LidFlange',(x,2.74,zz),(.72,.04,.09),IRON)
   for dx in (-.23,.23):
    bolt(b,n+'_LidStud',(x+dx,2.78,zz),'y',.022)
    box(b,n+'_Hinge',(x+dx,2.81,zz),(.09,.08,.12),BLACK)
  for zz in (-.95,.35):pipe(b,n+'_LiftHandle',[(x-.16,2.90,zz),(x-.16,2.99,zz),(x+.16,2.99,zz),(x+.16,2.90,zz)],.018,IRON,bend=.04)
  box(b,'Internal_'+n+'_DividedInsert',(x,1.72,BZ),(.04,2.0,1.6),refractory)
  # Side drains pass below the deck, not through any operator route.
  pipe(b,n+'_LiquidBranch',[(x,1.0,.59),(x,1.0,.68),(x,.72,.68)],.045,IRON)
  flange(b,n+'_LiquidUnion',(x,.85,.68),'y',.075,.04,6,IRON)
  pipe(b,n+'_FeedBranch',[(x,.97,-1.5),(x,.97,-1.18)],.035,IRON)
 # End access cover and cast stiffeners.
 for x in (-3.74,.46):
  box(b,'Hero_Bank_EndPlate',(x,1.70,BZ),(.035,1.98,1.70),IRON)
  b.cyl('Hero_Bank_InspectionCover',(x,1.7,BZ),.24,.09,IRON,axis='x',n=24)
  flange(b,'Bank_InspectionBolts',(x,1.7,BZ),'x',.26,.035,10,IRON)
 pipe(b,'Bank_LiquidDrawHeader',[(-3.4,.72,.68),(.58,.72,.68),(.58,.72,1.1),(1.65,.72,1.1)],.06,IRON)
 pipe(b,'Bank_LiquidFeedHeader',[(-3.43,.97,-1.5),(.15,.97,-1.5)],.05,IRON)

def cradle(b,x):
 r=.705;outer=.815;N=lod_pick(b,24,16,10);verts=[]
 for xx in (x-.09,x+.09):
  for rr in (r,outer):
   for j in range(N+1):
    t=math.pi+j*math.pi/N;verts.append((xx,CY+rr*math.sin(t),CZ+rr*math.cos(t)))
 k=N+1;faces=[]
 for j in range(N):faces.extend([(j,j+1,k+j+1,k+j),(2*k+j,3*k+j,3*k+j+1,2*k+j+1),(j,2*k+j,2*k+j+1,j+1),(k+j,k+j+1,3*k+j+1,3*k+j)])
 faces.extend([(0,k,3*k,2*k),(k-1,2*k-1,4*k-1,3*k-1)]);surface(b,'Hero_Cylinder_ContouredSaddle',verts,faces,BLACK,True)
 top=CY-outer+.04
 box(b,'Hero_Cylinder_SaddleCrosshead',(x,top-.05,CZ),(.44,.10,1.18),BLACK)
 for dz in (-.47,.47):box(b,'Hero_Cylinder_PedestalLeg',(x,(.29+top-.10)/2,CZ+dz),(.36,top-.39,.15),BLACK)
 box(b,'Hero_Cylinder_GroundPad',(x,.20,CZ),(.68,.04,1.45),STONE)
 box(b,'Hero_Cylinder_BasePlate',(x,.255,CZ),(.64,.07,1.40),BLACK)
 for zz in (CZ-.57,CZ+.57):bolt(b,'CylinderAnchor',(x,.31,zz),'y',.027)

def cylinder(b):
 b.cyl('Hero_Cylinder_Core',(CX,CY,CZ),.67,2.92,IRON,axis='x',n=lod_pick(b,64,40,24))
 count=lod_pick(b,40,28,18)
 for i in range(count):
  x=.77+i*2.82/(count-1);b.cyl('Hero_Cylinder_CellPlate',(x,CY,CZ),.70,.026,IRON,axis='x',n=lod_pick(b,48,32,20))
 for x in (.68,3.68):
  b.cyl('Hero_Cylinder_CompressionPlate',(x,CY,CZ),.845,.12,blue,axis='x',n=lod_pick(b,64,40,24))
  b.cyl('Hero_Cylinder_EndFlange',(x+(-.075 if x<2 else .075),CY,CZ),.54,.04,IRON,axis='x',n=32)
  b.cyl('Hero_Cylinder_EndAccess',(x+(-.10 if x<2 else .10),CY,CZ),.24,.055,IRON,axis='x',n=24)
  for j in range(10):
   t=j*math.tau/10;yy=CY+.805*math.cos(t);zz=CZ+.805*math.sin(t)
   b.cyl('Hero_Cylinder_TensionNut',(x+(-.09 if x<2 else .09),yy,zz),.039,.06,brass,axis='x',n=6)
   if x<2:b.cyl('Hero_Cylinder_TieRod',(CX,yy,zz),.014,3.16,IRON,axis='x',n=10)
 for x in (.83,3.53):cradle(b,x)
 # Two physically separate insulated conductors, bundled across4.5turns.
 for strand in range(2):
  pts=[];count=lod_pick(b,220,130,65)
  for j in range(count+1):
   t=j/count;ang=math.tau*4.5*t;x=.92+t*2.3+strand*.065
   pts.append((x,CY+.746*math.cos(ang),CZ+.746*math.sin(ang)))
  lean_tube(b,'Accent_Cable_CylinderHarness',pts,.027,lod_pick(b,10,8,6),cable_black)
  for j in range(9):
   t=(j+.35)/9;ang=math.tau*4.5*t;x=.92+t*2.3+strand*.065
   p=(x,CY+.70*math.cos(ang),CZ+.70*math.sin(ang));q=(x,CY+.745*math.cos(ang),CZ+.745*math.sin(ang))
   b.beam('Cylinder_CeramicCableStandoff',p,q,.06,refractory)
  # Ends connect to separate terminal housings, not back into the same circuit.
  for index,pt in enumerate([pts[0],pts[-1]]):
   xx=1.0 if index==0 else 3.4;ty=1.3+strand*.11;tz=.69
   pipe(b,'Accent_Cable_TerminalLead',[pt,(pt[0],pt[1],.62),(xx,pt[1],.62),(xx,ty,.62),(xx,ty,tz)],.027,cable_black,bend=.12)
 for x in (1.,3.4):
  box(b,'Cylinder_TerminalBox',(x,1.30,.75),(.33,.46,.26),IRON)
  box(b,'Cylinder_TerminalLid',(x,1.30,.895),(.34,.45,.025),blue)
  fasteners(b,'CylinderTerminal',x-.12,x+.12,1.14,1.46,.915)
  box(b,'Cylinder_TerminalStand',(x,.73,.73),(.065,1.08,.065),BLACK);box(b,'Cylinder_TerminalFoot',(x,.20,.73),(.23,.04,.23),BLACK)
 # Two independent gas takeoffs and lower liquid takeoff.
 for i,x in enumerate((1.10,3.20)):
  hz=-1.36-i*.20
  pipe(b,f'Cylinder_Gas{i}_Takeoff',[(x,2.47,CZ),(x,2.83,CZ),(x,2.83,hz),(x,3.25+i*.22,hz)],.045,IRON)
  flange(b,'Cylinder_Nozzle',(x,2.56,CZ),'y',.08,.04,6,IRON)
 pipe(b,'Cylinder_LiquidFeed',[(3.35,1.8,-.96),(3.35,1.8,-1.33),(3.35,.98,-1.33)],.04,IRON)
 pipe(b,'Cylinder_LiquidDraw',[(2.4,1.30,0),(2.4,.76,0),(2.4,.76,1.10),(2.4,.76,1.40)],.045,IRON)

def deck_piece(b,n,x0,x1,z0,z1,y):
 bars=[];N=math.ceil((x1-x0)/lod_pick(b,.065,.13,.26))
 for i in range(N+1):bars.append(((x0+(x1-x0)*i/N,y-.025,(z0+z1)/2),(.018,.045,z1-z0)))
 for i in range(math.ceil((z1-z0)/.22)+1):
  z=z0+(z1-z0)*i/max(1,math.ceil((z1-z0)/.22));bars.append((((x0+x1)/2,y-.06,z),(x1-x0,.05,.022)))
 batch(b,n+'_OpenGrating',bars,BLACK)
 for z in (z0,z1):i_beam(b,n+'_Edge', (x0,y-.10,z),(x1,y-.10,z),.14,.065,BLACK)
 for x in (x0,x1):
  i_beam(b,n+'_End',(x,y-.10,z0),(x,y-.10,z1),.14,.065,BLACK)
  for z in ((z0+.17 if n=='ServiceDeck' else z0),z1):box(b,n+'_Leg',(x,(.22+y-.17)/2,z),(.065,y-.39,.065),BLACK);box(b,n+'_Foot',(x,.20,z),(.22,.04,.22),BLACK)

def guard(b,n,p,q,y,yellow=True):
 L=(Vector(q)-Vector(p)).length;N=max(1,math.ceil(L/1.1))
 for i in range(N+1):
  x=p[0]+(q[0]-p[0])*i/N;z=p[1]+(q[1]-p[1])*i/N;b.beam(n+'_Post',(x,y-.11,z),(x,y+.525,z),.035,BLACK)
 for h in (.265,.525):b.beam('Accent_Access_'+n,(p[0],y+h,p[1]),(q[0],y+h,q[1]),.025,safety_yellow if yellow else BLACK)
 b.beam(n+'_Toe',(p[0],y+.05,p[1]),(q[0],y+.05,q[1]),.055,BLACK)

def access(b):
 y=1.15;deck_piece(b,'ServiceDeck',-3.65,.35,.73,1.83,y);deck_piece(b,'StairLanding',-1.70,-.75,1.75,2.82,y)
 for lo,hi in [(-3.65,-1.75),(-.70,.35)]:guard(b,'DeckFront',(lo,1.83),(hi,1.83),y)
 guard(b,'DeckEast',(.35,.73),(.35,1.83),y);guard(b,'DeckWest',(-3.65,.73),(-3.65,1.83),y,False)
 guard(b,'LandingSouth',(-1.70,2.82),(-.75,2.82),y);guard(b,'LandingEast',(-.75,1.83),(-.75,2.82),y)
 # Seven rises from ground floor, six open treads; final rise ends on landing.
 lo=-3.08;hi=-1.70;rise=(y-.18)/7;run=(hi-lo)/6
 for i in range(6):
  x0=lo+i*run;x1=lo+(i+1)*run;yy=.18+(i+1)*rise
  batch(b,'StairTread_OpenBars',[((x0+(j+.5)*run/5,yy-.025,2.35),(.023,.05,.90)) for j in range(5)],BLACK)
  for z in (1.90,2.80):box(b,'StairTread_Edge',((x0+x1)/2,yy-.035,z),(run,.07,.025),BLACK)
 for z in (1.91,2.79):
  b.beam('StairStringer',(lo,.19,z),(hi,y-.06,z),.07,BLACK)
  b.beam('Accent_Access_StairRail',(lo,.18+.525,z),(hi,y+.525,z),.025,safety_yellow)
  for i in (0,3,6):
   x=lo+i*run;yy=.18+(y-.18)*i/6;b.beam('StairRailPost',(x,yy,z),(x,yy+.525,z),.03,BLACK)
 # Reachable analog panel faces the deck, not placed in its walkway.
 box(b,'DeckControls_Backboard',(-2.75,2.05,.665),(.55,.42,.08),IRON)
 for i in range(2):dial(b,'Accent_Dials_Deck',-2.9+i*.3,2.09,.73,.095)
 for xx in (-2.92,-2.58):box(b,'DeckControls_Stand',(xx,1.56,.66),(.035,.60,.035),BLACK)

def services(b):
 # Closed wet skid, to the east of the electrical cabinet approach.
 x,z=3.12,-2.10;box(b,'WetSkid_Pad',(x,.27,z),(1.0,.18,1.18),STONE)
 vessel(b,'WetSkid_FeedReceiver',x,z,.24,.66,1.77)
 for xx in (x-.17,x+.17):b.beam('FeedReceiver_Leg',(xx,.36,z),(xx,.82,z),.045,IRON)
 box(b,'Pump_Base',(2.78,.43,-1.73),(.60,.14,.40),IRON)
 b.cyl('Pump_Casing',(2.78,.69,-1.73),.22,.24,IRON,axis='x',n=24)
 b.cyl('Pump_Motor',(3.16,.69,-1.73),.17,.40,IRON,axis='x',n=24)
 for i in range(lod_pick(b,8,5,3)):annulus(b,'Pump_MotorCoolingFin',(3.00+i*.043,.69,-1.73),'x',.168,.19,.015,IRON,n=20)
 moving(b,'CirculationPump',(2.96,.69,-1.73),lambda:b.cyl('Pump_Coupling',(2.96,.69,-1.73),.055,.20,IRON,axis='x',n=12))
 box(b,'Pump_MotorFeet',(3.16,.48,-1.73),(.33,.16,.32),BLACK)
 pipe(b,'Feed_WestBoundary',[port_back('brine_in'),(-3.80,1.05,0),(-3.80,1.05,-1.48),(-3.80,.60,-1.48),(.65,.60,-1.48),(.65,.10,-1.48),(2.35,.10,-1.48),(2.35,.60,-1.48),(3.12,.60,-1.48),(3.12,.60,-2.1),(3.12,.74,-2.1)],.025,IRON,bend=.06)
 pipe(b,'Feed_ReceiverToPump',[(3.12,.72,-2.1),(2.78,.72,-2.1),(2.78,.69,-1.85)],.045,IRON)
 pipe(b,'Feed_PumpToBank',[(2.78,.90,-1.73),(2.78,.97,-1.73),(2.35,.97,-1.73),(2.35,.10,-1.73),(.65,.10,-1.73),(.65,.97,-1.73),(.15,.97,-1.73),(.15,.97,-1.5)],.05,IRON)
 pipe(b,'Feed_PumpToCylinder',[(2.78,.97,-1.73),(3.35,.97,-1.73),(3.35,.98,-1.33)],.04,IRON)
 for x in (-3.3,-1.2,3.0):
  box(b,'FeedHeader_Foot',(x,.22,-1.48),(.18,.08,.20),STONE);b.beam('FeedHeader_Support',(x,.26,-1.48),(x,.60,-1.48),.035,BLACK)
 # Two supply lines dip into separate under-slab trenches across the cabinet approach.
 # Cabinet has a measured clear south stance; analog TL3 face.
 x,z=1.60,-2.5;box(b,'Electrical_Pad',(x,.25,z),(1.02,.14,.57),STONE);box(b,'Electrical_Cabinet',(x,1.25,z),(.90,1.86,.40),IRON)
 box(b,'Electrical_GreenDoor',(x,1.30,z+.215),(.80,1.62,.035),blue)
 for i in range(2):
  for j in range(2):dial(b,'Accent_Dials_Cabinet',x-.20+i*.40,1.60+j*.28,z+.26,.095)
 for xx in (x-.20,x+.20):
  b.cyl('Electrical_Isolator',(xx,1.12,z+.29),.085,.06,BLACK,axis='z',n=16);b.beam('Electrical_IsolatorLever',(xx,1.12,z+.34),(xx+.09,1.20,z+.34),.025,brass)
 for yy in (.60,.70,.80):box(b,'CabinetLouvre',(x,yy,z+.25),(.59,.02,.03),BLACK)
 # Cable tray overhead, clears the north ground approach. Downleads follow real stands.
 for j in range(3):
  xx=x-.12+j*.12
  if j<2:
   endx=1.0 if j==0 else 3.4
   route=[(xx,2.17,z),(xx,3.6,z),(xx,3.6,.75),(endx,3.6,.75),(endx,1.53,.75)]
  else:route=[(xx,2.17,z),(xx,3.6,z),(xx,3.6,-1.35),(.20,3.6,-1.35),(.20,2.5,-1.35)]
  pipe(b,'Accent_Cable_Main',route,.03,cable_black,bend=.18)
 box(b,'Bank_ElectricalJunction',(.20,2.5,-1.28),(.30,.30,.23),IRON)
 for yy in (2.3,2.9,3.5):box(b,'CableRack_Clamp',(x,yy,z),(.65,.06,.09),IRON)
 for xx in (1.23,1.98):box(b,'CableRack_Stand',(xx,1.94,z),(.05,3.48,.05),BLACK)
 for zz in (-2.5,-1.35,-.3):box(b,'CableRack_TopCrossbar',(x,3.57,zz),(.86,.06,.08),IRON)
 b.beam('CableRack_OverheadSpine',(1.60,3.57,-2.5),(1.60,3.57,-.3),.065,BLACK)
 for xx in (1.15,3.55):
  box(b,'TerminalCableRack_Foot',(xx,.20,.98),(.22,.04,.22),BLACK)
  b.beam('TerminalCableRack_Post',(xx,.22,.98),(xx,3.6,.98),.045,BLACK)
  for yy in (1.65,2.3,2.95,3.6):b.beam('TerminalCableRack_Clamp',(xx,yy,.98),(xx-.15,yy,.75),.035,IRON)
 b.beam('TerminalCableRack_Crossbar',(1.0,3.6,.75),(3.55,3.6,.75),.05,BLACK)
 # Rear columns and the external terminal posts support the overhead cable route.
 # Coil cooler entirely separate from gas services, grounded in SE bay.
 for xx in (2.05,3.15):
  box(b,'Cooler_Foot',(xx,.23,1.55),(.26,.10,.32),STONE);box(b,'Cooler_EndFrame',(xx,.83,1.55),(.08,1.12,.30),IRON)
 pts=[]
 for i in range(8):
  yy=.42+i*.12
  pts.extend([(2.07 if i%2==0 else 3.13,yy,1.55),(3.13 if i%2==0 else 2.07,yy,1.55)])
 pipe(b,'Liquid_CoolerCoil',pts,.027,copper,bend=.06)
 pipe(b,'Liquid_BankToCooler',[(1.65,.72,1.1),(1.65,.42,1.1),(2.07,.42,1.1),(2.07,.42,1.55)],.045,IRON)
 pipe(b,'Liquid_CylinderToCooler',[(2.4,.76,1.40),(2.4,.42,1.40),(2.07,.42,1.40),(2.07,.42,1.55)],.04,IRON)
 pipe(b,'Liquid_FinalOutlet',[(2.07,1.26,1.55),(2.07,1.26,1.82),(3.20,1.26,1.82),(3.20,.65,1.82),(3.20,.65,0),port_back('liquor_out')],.065,IRON)
 valve(b,'OutletValve',(3.20,.65,1.14),'z',.065,wheel_r=.11,m=brass)

def gas_trains(b):
 # Tall frame and two closed independent conditioning loops.
 for x in (-3.5,-2.5):
  for z in (-2.55,-1.68):
   box(b,'Mast_Foot',(x,.25,z),(.30,.14,.30),STONE);i_beam(b,'Mast_Column',(x,.32,z),(x,6.2,z),.12,.10,IRON)
 for y in (1.1,2.4,3.7,5.,6.2):
  for z in (-2.55,-1.68):i_beam(b,'Mast_Crossbar',(-3.5,y,z),(-2.5,y,z),.10,.07,IRON)
  for x in (-3.5,-2.5):b.beam('Mast_SideTie',(x,y,-2.55),(x,y,-1.68),.065,IRON)
 for i,(lo,hi) in enumerate(zip([.32,1.1,2.4,3.7,5.],[1.1,2.4,3.7,5.,6.2])):b.beam('Mast_Diagonal',(-3.5 if i%2 else -2.5,lo,-2.55),(-2.5 if i%2 else -3.5,hi,-2.55),.065,IRON)
 for i,x in enumerate((-1.7,-.70)):
  z=-2.08;mx=-3.28+i*.55;hy=3.25+i*.22;hz=-1.36-i*.20
  vessel(b,f'Gas{i}_Separator',x,z,.23,.76,2.95)
  for dx in (-.17,.17):b.beam('Separator_Leg',(x+dx,.20,z),(x+dx,.95,z),.05,IRON)
  dial(b,'Accent_Dials_Separator',x,1.90,z+.25,.105)
  pipe(b,f'Gas{i}_Header',[(-3.60,hy,hz),(3.20,hy,hz)],.055,IRON)
  # Rectangle takeoffs end on opposite divided halves; cylinder on separate nozzles.
  for j in range(6):
   xx=-3.4+j*.7+(-.13 if i==0 else .13)
   pipe(b,f'Gas{i}_BankBranch',[(xx,2.86,-.82+i*.22),(xx,hy,-.82+i*.22),(xx,hy,hz)],.026,IRON)
  pipe(b,f'Gas{i}_HeaderToSeparator',[(x,hy,hz),(x,2.55,hz),(x,2.55,z+.20)],.055,IRON)
  # Closed top U, jacket and descending dry outlet. No shared vent or return.
  fy=3.1+i*.48;ey=1.25+i*.30;ez=-2.58-i*.14
  pipe(b,f'Gas{i}_RiserFeed',[(x,2.95,z),(x,fy,z),(mx,fy,z),(mx,6.25,z),(mx,6.25,-1.90),(mx,6.42,-1.90),(mx,6.42,-2.35),(mx,ey,-2.35)],.06,IRON,bend=.15)
  b.cyl(f'Gas{i}_RiserLagging',(mx,4.66,z),.115,2.85,LAG,n=32)
  for yy in (3.28,4.0,4.8,5.6,6.03):annulus(b,'Riser_JacketBand',(mx,yy,z),'y',.114,.129,.035,IRON,n=24)
  p=port_back('gas_area__'+('hydrogen_out' if i==0 else 'anode_gas_out'))
  route=[(mx,ey,-2.35),(mx,ey,ez),(p[0],ey,ez)]
  if ey!=p[1]:route.append((p[0],p[1],ez))
  pipe(b,f'Gas{i}_Export',route+[p],.035,IRON)
  rx=-2.13 if i==0 else -.47
  pipe(b,f'Gas{i}_CondensateReturn',[(x,.78,z),(x,.68,z),(x,.68,-1.4),(rx,.68,-1.4),(rx,1.05,-1.4),(rx,1.05,-1.18)],.025,IRON)
 for xx in (-2.25,.28,2.50):
  box(b,'GasHeader_Foot',(xx,.23,-1.90),(.24,.10,.45),STONE);i_beam(b,'GasHeader_Stand',(xx,.28,-1.90),(xx,3.5,-1.90),.09,.075,BLACK)
  for hy,hz in ((3.25,-1.36),(3.47,-1.56)):
   box(b,'GasHeader_CrossSupport',(xx,hy-.085,-1.65),(.12,.05,.73),IRON);annulus(b,'GasHeader_Saddle',(xx,hy,hz),'x',.055,.073,.05,IRON,n=16)

def liftbeam(b):
 for x in (-3.93,.50):
  box(b,'LiftGantry_Foot',(x,.24,-.65),(.12 if x<0 else .24,.12,.26),STONE);i_beam(b,'LiftGantry_Upright',(x,.30,-.65),(x,4.06,-.65),.15,.10,IRON)
  box(b,'LiftGantry_Gusset',(x+.06 if x<0 else x,3.96,-.75),(.20,.25,.03),IRON)
 i_beam(b,'LiftGantry_IBeam',(-3.98,4.10,-.65),(.55,4.10,-.65),.20,.16,IRON)
 def load():
  x,z=-1.3,-.65
  for zz in (z-.12,z+.12):
   box(b,'Lift_TrolleyCheek',(x,3.95,zz),(.32,.21,.025),IRON)
   for dx in (-.10,.10):b.cyl('Lift_TrolleyWheel',(x+dx,4.04,zz),.055,.04,IRON,axis='z',n=16)
  b.cyl('Lift_ChainBlock',(x,3.78,z),.12,.14,IRON,axis='z',n=24);annulus(b,'Lift_GearRing',(x,3.78,z+.075),'z',.075,.11,.02,brass,n=20)
  chain(b,'Lift_LoadChain',(x,3.73,z),(x,3.22,z))
  pipe(b,'Lift_Hook',[(x,3.24,z),(x+.04,3.17,z),(x,3.10,z),(x-.07,3.13,z),(x-.07,3.19,z)],.017,IRON,bend=.03)
  for dx in (-.16,.16):
   for zz in (-.95,.35):chain(b,'Lift_Sling',(x-.03,3.13,z),(x+dx,2.99,zz))
 moving(b,'CellCoverLift',(-1.3,3.78,-.65),load)

def build(b):
 foundation(b);bank(b);cylinder(b);access(b);services(b);gas_trains(b);liftbeam(b)
 for ob in b.col.objects:
  if ob.type=='MESH' and ob.data.uv_layers.active and any(m==STONE for m in ob.data.materials):industrial_finishes.concrete_uv(ob)
export_candidate(build,port_markers())
