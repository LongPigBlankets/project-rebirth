"""Detailed TL5 paired process cells, horizontal stack and isolated service routes."""
from pathlib import Path
import sys,math
project=sys.argv[sys.argv.index('--project')+1]
helper=Path(project,'tools/blender/electrolyser_g2_builder.py').read_text().split('\nexport_candidate(')[0]
exec(compile(helper.replace("'electrolyser_g2'","'electrolyser_g3'"),'electrolyser_g2_helpers','exec'))
IRON=stainless
CX=3.25;CY=2.70;CZ=-.65
_deck_piece=deck_piece
def deck_piece(b,n,*args):
 before=set(b.col.objects);_deck_piece(b,n,*args)
 for ob in set(b.col.objects)-before:
  if ob.name.startswith(n+'_Foot'):
   xs=[v.co.x for v in ob.data.vertices];ys=[v.co.y for v in ob.data.vertices];cx=(min(xs)+max(xs))/2;cy=(min(ys)+max(ys))/2
   for v in ob.data.vertices:v.co.x+=max(-5.85,min(5.85,cx))-cx;v.co.y+=max(-2.85,min(2.85,cy))-cy
def box(b,n,p,s,m=None,bevel=.012):return b.box(n,p,s,m or stainless,bevel=bevel)
def bolt(b,n,p,axis='z',r=.022,m=None):
 if b.lod=='near':b.cyl(n+'_bolt',p,r,.035,m or stainless,axis=axis,n=6)
def panel(b,n,x,y,z,w,h,m=stainless,sign=1):
 box(b,n+'_Gasket',(x,y,z),(w+.025,h+.025,.022),BLACK)
 box(b,n+'_Skin',(x,y,z+sign*.025),(w,h,.035),m,.015)
 for xx in (x-w/2+.045,x+w/2-.045):
  for yy in (y-h/2+.06,y,y+h/2-.06):bolt(b,n,(xx,yy,z+sign*.055),r=.018)
def actuator(b,n,p,sign=1):
 x,y,z=p;box(b,'Accent_Actuator_'+n,(x,y,z),(.19,.22,.20),robot_orange)
 b.cyl(n+'_DriveNeck',(x,y-.17,z),.06,.14,stainless,n=16)
 box(b,'Accent_Teal_'+n,(x,y+.025,z+sign*.108),(.045,.04,.012),led_teal,0)
def foundation(b):
 box(b,'Foundation',(0,.08,0),(11.8,.16,5.8),STONE)
 if b.lod!='far':
  items=[];step=lod_pick(b,.42,.84,.84)
  for i in range(math.ceil(11.5/step)):
   for j in range(math.ceil(5.5/step)):
    x0=-5.75+i*step;x1=min(5.75,x0+step);z0=-2.75+j*step;z1=min(2.75,z0+step)
    items.append((((x0+x1)/2,.17,(z0+z1)/2),(x1-x0-.012,.025,z1-z0-.012)))
  batch(b,'Foundation_Pavers',items,STONE)
 for z in (-2.70,2.70):grate(b,'Drain',-5.6,5.6,z-.07,z+.07)
def bank(b):
 for x in (-5.25,-3.2,-1.15,.10):
  for z in (-1.35,.45):
   box(b,'Hero_Bank_ConcreteFoot',(x,.29,z),(.40,.22,.40),STONE)
   box(b,'Hero_Bank_Support',(x,.55,z),(.22,.30,.22),BLACK)
   for dx in (-.13,.13):bolt(b,'BankAnchor',(x+dx,.41,z),'y')
 for z in (-1.43,.53):i_beam(b,'Hero_Bank_Base',(-5.7,.73,z),(.30,.73,z),.18,.12,BLACK)
 for i in range(6):
  x=-5.2+i;n=f'Hero_Bank_Cell{i}'
  box(b,n+'_PressureShell',(x,2.25,-.45),(.98,2.95,2.30),stainless,.045)
  box(b,'Internal_'+n+'_Divider',(x,2.4,-.45),(.05,3.2,2.16),refractory)
  for zz in (-1.63,.73):
   sign=-1 if zz<0 else 1
   panel(b,n+'_ServiceDoor',x,2.30,zz,.82,2.48,sign=sign)
   for xx in (x-.44,x+.44):
    box(b,n+'_StructuralBand',(xx,2.35,zz+sign*.05),(.065,3.12,.065),stainless)
    for yy in (1.12,2.3,3.45):
     box(b,n+'_Latch',(xx-.045,yy,zz+sign*.095),(.11,.07,.045),BLACK)
     b.beam(n+'_LatchHandle',(xx-.08,yy,zz+sign*.12),(xx+.025,yy,zz+sign*.12),.018,stainless)
   panel(b,n+'_UpperGreenPanel',x,3.28,zz+sign*.05,.78,.42,blue,sign=sign)
   panel(b,n+'_SmallHatch',x,2.50,zz+sign*.05,.34,.28,sign=sign)
   pipe(b,n+'_DoorHandle',[(x+.23,2.0,zz+sign*.09),(x+.23,2.0,zz+sign*.16),(x+.23,2.24,zz+sign*.16),(x+.23,2.24,zz+sign*.09)],.016,stainless,bend=.025)
  verts=[(x+xx,y,-.45+zz) for y,w,d in [(3.61,.98,2.32),(4.1,.85,1.96)] for xx,zz in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]
  surface(b,n+'_GreenCassetteHood',verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],blue,False)
  for z in (-1.58,.68):
   box(b,n+'_HoodFlange',(x,3.63,z),(1.0,.045,.10),stainless)
   for dx in (-.31,.31):bolt(b,n+'_HoodStud',(x+dx,3.67,z),'y',.025)
  for z in (-1.15,.25):pipe(b,n+'_LiftingEye',[(x-.18,4.11,z),(x-.18,4.22,z),(x+.18,4.22,z),(x+.18,4.11,z)],.025,stainless,bend=.04)
  pipe(b,n+'_FeedBranch',[(x,.98,-1.91),(x,.98,-1.58)],.04,stainless)
  pipe(b,n+'_DrawBranch',[(x,.90,.67),(x,.90,.79),(x,.56,.79)],.04,stainless)
 pipe(b,'Liquid_BankFeed',[(-5.2,.98,-1.91),(-.2,.98,-1.91)],.055,stainless)
 pipe(b,'Liquid_BankDraw',[(-5.2,.56,.79),(.48,.56,.79),(.48,.56,-2.15),(5.25,.56,-2.15),(5.25,.65,-2),port_back('liquor_out')],.055,stainless)
 for x in (-4.3,-2.3,-.3):
  box(b,'BankFeed_Foot',(x,.22,-1.91),(.18,.08,.18),STONE);b.beam('BankFeed_Support',(x,.26,-1.91),(x,.95,-1.91),.035,BLACK)
def cradle(b,x):
 inner=1.005;outer=1.10;N=lod_pick(b,30,20,12);verts=[]
 for xx in (x-.10,x+.10):
  for rr in (inner,outer):
   for j in range(N+1):
    a=math.pi+j*math.pi/N;verts.append((xx,CY+rr*math.sin(a),CZ+rr*math.cos(a)))
 k=N+1;faces=[]
 for j in range(N):faces.extend([(j,j+1,k+j+1,k+j),(2*k+j,3*k+j,3*k+j+1,2*k+j+1),(j,2*k+j,2*k+j+1,j+1),(k+j,k+j+1,3*k+j+1,3*k+j)])
 faces.extend([(0,k,3*k,2*k),(k-1,2*k-1,4*k-1,3*k-1)]);surface(b,'Hero_Cylinder_Saddle',verts,faces,BLACK,True)
 box(b,'Hero_Cylinder_Crosshead',(x,1.56,-.48),(.48,.14,2.42),BLACK)
 for z in (-1.60,.65):
  box(b,'Hero_Cylinder_Foot',(x,.27,z),(.58,.18,.45),STONE)
  box(b,'Hero_Cylinder_Leg',(x,.94,z),(.30,1.16,.22),BLACK)
  for dx in (-.19,.19):bolt(b,'SaddleAnchor',(x+dx,.38,z),'y',.026)
def cylinder(b):
 b.cyl('Hero_Cylinder_Core',(CX,CY,CZ),.96,4.62,stainless,axis='x',n=lod_pick(b,80,48,28))
 count=lod_pick(b,54,34,22)
 for i in range(count):b.cyl('Hero_Cylinder_CellPlate',(1.0+i*4.5/(count-1),CY,CZ),1.0,.027,stainless,axis='x',n=lod_pick(b,56,36,24))
 for x in (.85,5.65):
  b.cyl('Hero_Cylinder_EndPlate',(x,CY,CZ),1.10,.14,stainless,axis='x',n=lod_pick(b,80,48,28))
  annulus(b,'Hero_Cylinder_GreenRim',(x+(-.08 if x<3 else .08),CY,CZ),'x',.82,1.07,.035,blue,n=48)
  sign=-1 if x<3 else 1
  b.cyl('Hero_Cylinder_EndCover',(x+sign*.10,CY,CZ),.58,.08,stainless,axis='x',n=40)
  flange(b,'Cylinder_Inspection',(x+sign*.16,CY,CZ),'x',.30,.045,12,stainless)
  for j in range(14):
   a=math.tau*j/14;yy=CY+1.02*math.cos(a);zz=CZ+1.02*math.sin(a)
   b.cyl('Hero_Cylinder_RodNut',(x+sign*.115,yy,zz),.042,.07,stainless,axis='x',n=6)
   if x<3:b.cyl('Hero_Cylinder_TieRod',(CX,yy,zz),.012,4.98,stainless,axis='x',n=8)
 for x in (1.1,5.4):cradle(b,x)
 for strand in range(2):
  pts=[];count=lod_pick(b,280,170,90)
  for j in range(count+1):
   t=j/count;a=math.tau*6.5*t;pts.append((1.40+t*3.5+strand*.075,CY+1.07*math.cos(a),CZ+1.07*math.sin(a)))
  lean_tube(b,'Accent_Cable_CylinderHarness',pts,.025,lod_pick(b,10,8,6),cable_black)
  for j in range(13):
   t=(j+.5)/13;a=math.tau*6.5*t;x=1.4+t*3.5+strand*.075
   b.beam('Cylinder_CeramicStandoff',(x,CY+1.00*math.cos(a),CZ+1.00*math.sin(a)),(x,CY+1.07*math.cos(a),CZ+1.07*math.sin(a)),.06,refractory)
  for end,p in enumerate((pts[0],pts[-1])):
   x=1.35 if end==0 else 5.1
   pipe(b,'Accent_Cable_TerminalLead',[p,(p[0],p[1],.60),(x,p[1],.60),(x,2.4+strand*.1,.60),(x,2.4+strand*.1,.76)],.032,cable_black,bend=.10)
 for x in (1.35,5.1):
  box(b,'Cylinder_TerminalBox',(x,2.35,.80),(.42,.68,.30),stainless)
  panel(b,'Cylinder_TerminalDoor',x,2.35,.97,.36,.59)
  box(b,'Accent_Teal_Terminal',(x-.10,2.48,1.02),(.025,.22,.012),led_teal,0)
  b.beam('Terminal_Stand',(x,.22,.75),(x,2.05,.75),.06,BLACK);box(b,'Terminal_Foot',(x,.20,.75),(.25,.04,.25),BLACK)
 for i,x in enumerate((1.65,4.70)):
  hz=-1.85-i*.27;hy=4.75+i*.27
  pipe(b,f'Cylinder_Gas{i}_Takeoff',[(x,3.64,CZ),(x,4.35,CZ),(x,4.35,hz),(x,hy,hz)],.055,stainless)
  flange(b,'Cylinder_Nozzle',(x,3.78,CZ),'y',.10,.045,8,stainless)
 pipe(b,'Cylinder_LiquidFeed',[(5.13,2.5,-1.57),(5.13,2.5,-2.28),(5.13,.97,-2.28)],.05,stainless)
 pipe(b,'Cylinder_LiquidDraw',[(3.75,1.80,-.50),(3.75,.56,-.50),(3.75,.56,-2.15)],.045,stainless)
def stairs(b,n,x0,x1,z0,z1,y0,y1):
 N=6;run=(x1-x0)/N
 for i in range(N):
  a=x0+i*run;c=a+run;yy=y0+(y1-y0)*(i+1)/(N+1)
  batch(b,n+'_Tread',[(((a+c)/2,yy-.025,z0+(j+.5)*(z1-z0)/8),(abs(run),.05,.028)) for j in range(8)],BLACK)
 for z in (z0,z1):
  b.beam(n+'_Stringer',(x0,y0,z),(x1,y1-.06,z),.065,BLACK)
  b.beam('Accent_Access_'+n,(x0,y0+.525,z),(x1,y1+.525,z),.025,safety_yellow)
  for t in (0,.5,1):b.beam(n+'_RailPost',(x0+t*(x1-x0),y0+t*(y1-y0),z),(x0+t*(x1-x0),y0+t*(y1-y0)+.525,z),.03,BLACK)
def access(b):
 deck_piece(b,'ServiceDeck',-3.25,.35,.90,2.0,1.8)
 deck_piece(b,'StairTurn',-5.9,-4.9,.90,2.90,.99)
 stairs(b,'LowerFlight',-3.25,-4.9,1.95,2.9,.18,.99);stairs(b,'UpperFlight',-4.9,-3.25,.90,1.85,.99,1.8)
 guard(b,'DeckFront',(-3.25,2.0),(.35,2.0),1.8);guard(b,'DeckEast',(.35,.9),(.35,2.0),1.8)
 guard(b,'TurnWest',(-5.9,.9),(-5.9,2.9),.99,False);guard(b,'TurnSouth',(-5.9,2.9),(-4.9,2.9),.99);guard(b,'TurnNorth',(-5.9,.9),(-4.9,.9),.99,False)
 # Small reachable local panel, no display.
 panel(b,'DeckControl',-1.7,2.65,.79,.42,.36)
 box(b,'Accent_Teal_Deck',(-1.82,2.67,.86),(.025,.18,.012),led_teal,0)
 for x in (-1.7,-1.58):b.cyl('DeckControl_Button',(x,2.65,.86),.035,.03,robot_orange,axis='z',n=12)
def gas_trains(b):
 for i,x in enumerate((-2.8,-1.95)):
  hy=4.75+i*.27;hz=-1.85-i*.27;z=-2.50
  pipe(b,f'Gas{i}_Header',[(-5.38,hy,hz),(4.70,hy,hz)],.065,stainless)
  for j in range(6):
   xx=-5.2+j+(-.18 if i==0 else .18)
   pipe(b,f'Gas{i}_BankPickup',[(xx,4.06,-1.0+i*.25),(xx,hy,-1.0+i*.25),(xx,hy,hz)],.03,stainless)
  vessel(b,f'Gas{i}_Separator',x,z,.23,.70,3.18)
  for dz in (-.17,.17):b.beam('Separator_Leg',(x,.20,z+dz),(x,.86,z+dz),.05,BLACK)
  pipe(b,f'Gas{i}_Inlet',[(x,hy,hz),(x,2.70,hz),(x,2.70,z+.20)],.055,stainless)
  flange(b,'Separator_Inlet',(x,2.70,z+.27),'z',.09,.05,8,stainless)
  p=port_back('gas_area__'+('hydrogen_out' if i==0 else 'anode_gas_out'));ey=3.65+i*.30
  lane=-2.70 if i==0 else -2.55
  pipe(b,f'Gas{i}_DryOutlet',[(x,3.16,z),(x,ey,z),(x,ey,lane),(p[0],ey,lane),(p[0],p[1],lane),p],.035,stainless)
  rx=-3.38 if i==0 else -1.02
  pipe(b,f'Gas{i}_Condensate',[(x,.73,z),(x,.60,z),(rx,.60,z),(rx,.60,-1.77),(rx,1.15,-1.77),(rx,1.15,-1.58)],.025,stainless)
  actuator(b,f'Gas{i}_Isolation',(x,3.37,z))
 for x in (-3.9,-.45,4.5):
  box(b,'HeaderStand_Foot',(x,.22,-2.70),(.23,.08,.24),STONE)
  b.beam('HeaderStand',(x,.26,-2.70),(x,5.1,-2.70),.065,BLACK)
  for hy,hz in ((4.75,-1.85),(5.02,-2.12)):b.beam('HeaderStand_Crossarm',(x,hy-.10,-2.70),(x,hy-.10,hz),.06,BLACK)
def dryfeed(b):
 # Receiving vestibule at the real bulk inlet, taper to closed screw feeder.
 box(b,'Bulk_Receiver',(-4.95,1.38,-2.30),(.80,.66,.80),stainless)
 p=port_back('feed_in');box(b,'Bulk_InletSleeve',((p[0]-5.32)/2,1.30,-2.0),(-5.32-p[0],.60,.60),stainless)
 verts=[(x,y,z) for y,w in ((1.05,.8),(.73,.24)) for x,z in [(-4.95-w/2,-2.3-w/2),(-4.95+w/2,-2.3-w/2),(-4.95+w/2,-2.3+w/2),(-4.95-w/2,-2.3+w/2)]]
 surface(b,'Bulk_ReceiverCone',verts,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],stainless)
 for x in (-5.25,-4.65):b.beam('Bulk_ReceiverLeg',(x,.20,-2.3),(x,1.05,-2.3),.06,BLACK)
 pipe(b,'Bulk_LowerScrew',[(-4.95,.76,-2.3),(-4.2,.76,-2.3)],.15,stainless)
 b.cyl('Bulk_LiftCasing',(-4.2,3.1,-2.3),.18,4.8,stainless,n=lod_pick(b,32,20,12))
 for y in (1.2,2.2,3.2,4.2,5.1):flange(b,'Bulk_LiftFlange',(-4.2,y,-2.3),'y',.22,.05,8,stainless)
 for x in (-4.49,-3.91):
  box(b,'Bulk_TowerFoot',(x,.24,-2.3),(.22,.12,.30),STONE);b.beam('Bulk_TowerPost',(x,.30,-2.3),(x,5.5,-2.3),.07,BLACK)
  for y in (1.4,2.8,4.2,5.4):b.beam('Bulk_TowerTie',(x,y,-2.3),(-4.2,y,-2.3),.06,BLACK)
 pipe(b,'Bulk_UpperTransfer',[(-4.2,5.4,-2.3),(-4.2,5.4,-1.38)],.15,stainless)
 box(b,'Bulk_DosingManifold',(-2.7,5.4,-1.38),(6.0,.30,.32),stainless)
 for i in range(6):
  x=-5.2+i;pipe(b,'Bulk_DosingDrop',[(x,5.25,-1.38),(x,4.00,-1.38)],.08,stainless)
  b.cyl('Dose_ValveBody',(x,4.55,-1.38),.11,.22,stainless,n=16)
  b.cyl('Dose_ValveStem',(x+.15,4.55,-1.38),.045,.20,stainless,axis='x',n=12)
  box(b,'Accent_Actuator_Dose',(x+.28,4.55,-1.38),(.20,.20,.20),robot_orange)
 def drive():
  box(b,'Accent_Actuator_FeedMotor',(-4.2,5.72,-2.3),(.34,.42,.34),robot_orange)
  for y in (5.62,5.70,5.78):box(b,'FeedMotor_Fin',(-4.2,y,-2.3),(.38,.025,.38),robot_orange)
 moving(b,'FeedDrive',(-4.2,5.53,-2.3),drive)
def liquid_and_power(b):
 # Under-slab feed keeps both switchback and cabinet paths clear.
 p=port_back('brine_in')
 pipe(b,'Feed_Boundary',[p,(-5.68,1.05,0),(-5.68,.10,0),(5.0,.10,0),(5.0,.10,-2.4),(5.0,.65,-2.4)],.04,stainless)
 vessel(b,'Liquid_FeedReceiver',5.0,-2.4,.22,.60,1.75)
 box(b,'LiquidPump_Base',(4.4,.29,-2.35),(.58,.18,.45),STONE)
 b.cyl('LiquidPump',(4.4,.58,-2.35),.18,.36,stainless,axis='x',n=24)
 b.cyl('LiquidPump_Motor',(4.1,.58,-2.35),.15,.25,stainless,axis='x',n=24)
 pipe(b,'Feed_ReceiverToPump',[(5,.67,-2.4),(4.4,.67,-2.4)],.045,stainless)
 pipe(b,'Feed_ToBank',[(4.4,.75,-2.35),(4.4,.97,-2.35),(-.20,.97,-2.35),(-.20,.98,-1.91)],.045,stainless)
 pipe(b,'Feed_ToCylinder',[(4.4,.97,-2.35),(5.13,.97,-2.35),(5.13,.97,-2.28)],.04,stainless)
 # South-facing power cubicle outside the deck, with1m clear standing depth.
 x,z=1.7,1.4;box(b,'PowerCabinet_Pad',(x,.26,z),(1.14,.16,.74),STONE)
 box(b,'PowerCabinet',(x,1.28,z),(1.0,1.88,.60),stainless,.035)
 panel(b,'PowerCabinet_Door',x,1.30,z+.32,.90,1.73)
 box(b,'Accent_Teal_Cabinet',(x-.30,1.65,z+.38),(.025,.42,.012),led_teal,0)
 for zz in (.55,.67,.79):box(b,'Cabinet_Louvre',(x,zz,z+.38),(.60,.025,.025),BLACK)
 actuator(b,'CabinetIsolator',(x+.25,1.45,z+.42))
 for x in (1.42,5.23):
  z=1.02 if x<3 else .65
  box(b,'CableFrame_Foot',(x,.20,z),(.22,.04,.22),BLACK);b.beam('CableFrame_Post',(x,.22,z),(x,4.4,z),.055,BLACK)
 b.beam('CableFrame_Beam',(1.35,4.4,.80),(5.28,4.4,.80),.06,BLACK)
 for x in (1.42,5.23):b.beam('CableFrame_Arm',(x,4.4,1.02 if x<3 else .65),(x,4.4,.80),.05,BLACK)
 for i,end in enumerate((1.35,5.1)):
  x=1.6+i*.2;pipe(b,'Accent_Cable_Power',[(x,2.22,1.4),(x,4.4,1.4),(x,4.4,.8),(end,4.4,.8),(end,2.70,.8)],.04,cable_black,bend=.16)
 # Real finned cooler with motor/fan and two independent coolant legs.
 x,z=4.25,1.55;box(b,'Cooler_Pad',(x,.27,z),(1.45,.18,.80),STONE)
 for xx in (x-.62,x+.62):box(b,'Cooler_Frame',(xx,1.0,z),(.08,1.32,.45),BLACK)
 count=lod_pick(b,30,16,8)
 batch(b,'Cooler_Fins',[((x-.56+j*1.12/(count-1),1.0,z),(.018,1.16,.35)) for j in range(count)],stainless)
 for yy in (.42,1.58):box(b,'Cooler_Header',(x,yy,z),(1.30,.10,.40),stainless)
 for xx in (x-.3,x+.3):
  annulus(b,'Cooler_FanRing',(xx,1.0,z+.25),'z',.23,.27,.06,BLACK,n=32)
  b.cyl('Cooler_FanHub',(xx,1.0,z+.29),.065,.07,BLACK,axis='z',n=16)
  for a in range(4):
   t=a*math.pi/2;b.beam('Cooler_FanBlade',(xx+.06*math.cos(t),1+.06*math.sin(t),z+.28),(xx+.22*math.cos(t+.2),1+.22*math.sin(t+.2),z+.28),.07,BLACK)
 for i in range(2):
  xx=3.85+i*.65;yy=.42+i*1.16
  pipe(b,'Coolant'+str(i),[(xx,yy,1.55),(xx,yy,1.08),(xx,2.10,1.08),(xx,2.10,.04)],.03,stainless)
def tapping_and_fume(b):
 # Covered channel under the cylinder: supported sides and a separately articulated lid.
 end=port_back('molten_out')[0]
 box(b,'Tap_RefractoryFloor',((.26+end)/2,.72,0),(end-.26,.16,.48),refractory)
 for z in (-.24,.24):box(b,'Tap_ChannelWall',((.26+end)/2,.87,z),(end-.26,.30,.06),stainless)
 for x in (.65,2.5,4.5,5.5):
  box(b,'Tap_Foot',(x,.25,0),(.28,.14,.55),STONE);box(b,'Tap_Support',(x,.50,0),(.14,.36,.40),BLACK)
 def lid():
  box(b,'Tapping_Lid',((.26+end)/2,1.04,0),(end-.26,.05,.56),stainless)
  for x in (1.4,3.4,5.2):pipe(b,'Tapping_Handle',[(x-.12,1.07,0),(x-.12,1.15,0),(x+.12,1.15,0),(x+.12,1.07,0)],.015,BLACK,bend=.02)
 moving(b,'TappingCover',(.26,1.04,-.27),lid)
 for i in range(6):
  x=-5.2+i;pipe(b,'Fume_Branch',[(x,4.08,-.88),(x,5.80,-.88)],.055,stainless)
 pipe(b,'Fume_Header',[(-5.2,5.80,-.88),(3.0,5.80,-.88),(3.0,5.80,-2.65),(3.0,3.2,-2.65),port_back('offgas_out')],.14,stainless)
 for x in (-5.55,-.05,3.0):
  z=-2.65 if x==3 else -1.62;box(b,'FumeStand_Foot',(x,.22,z),(.22,.08,.22),STONE);b.beam('FumeStand',(x,.26,z),(x,5.80,z),.07,BLACK)
  b.beam('FumeStand_Arm',(x,5.65,z),(x,5.65,-.88),.07,BLACK)
 vessel(b,'Argon_Receiver',5.35,2.2,.25,.50,1.90)
 for dx in (-.18,.18):b.beam('Argon_Leg',(5.35+dx,.20,2.2),(5.35+dx,.65,2.2),.045,BLACK)
 pipe(b,'Argon_Inlet',[port_back('inert_gas_in'),(3,1.05,2.65),(5.35,1.05,2.65),(5.35,1.05,2.40)],.035,stainless)
 # North-facing regulator and reachable control above the receiver shoulder.
 actuator(b,'ArgonRegulator',(5.35,1.40,1.91),-1)
 pipe(b,'Argon_RegulatorNozzle',[(5.35,1.24,2.02),(5.35,1.24,1.91)],.05,stainless)
 pipe(b,'Argon_Process',[(5.35,1.72,2.20),(5.35,1.72,2.0),(5.70,1.72,2.0),(5.70,.10,2.0),(.05,.10,2.0),(.05,.10,.1),(.05,2.3,.1),(-.20,2.3,.1)],.026,stainless)
def liftbeam(b):
 for x in (-5.75,.40):
  box(b,'Lift_Foot',(x,.24,.05),(.22,.12,.25),STONE);i_beam(b,'Lift_Post',(x,.30,.05),(x,5.05,.05),.16,.12,BLACK)
 i_beam(b,'Lift_Runway',(-5.83,5.10,.05),(.48,5.10,.05),.22,.16,stainless)
 def trolley():
  x=-2.2;box(b,'Lift_Trolley',(x,4.96,.05),(.45,.20,.44),stainless)
  for dx in (-.14,.14):
   for z in (-.15,.25):b.cyl('Lift_Wheel',(x+dx,5.05,z),.07,.045,BLACK,axis='z',n=16)
  box(b,'Accent_Actuator_LiftDrive',(x,4.85,.30),(.27,.24,.22),robot_orange)
  b.cyl('Lift_CableDrum',(x,4.78,.05),.13,.28,BLACK,axis='z',n=24)
  for dx in (-.10,.10):pipe(b,'Lift_Cable',[(x+dx,4.76,.05),(x+dx,4.40,.05)],.012,BLACK)
  box(b,'Lift_Spreader',(x,4.37,-.45),(.65,.08,1.55),stainless)
  for dx in (-.16,.16):
   for z in (-1.15,.25):pipe(b,'Lift_Sling',[(x+dx,4.37,z),(x+dx,4.22,z)],.018,BLACK)
 moving(b,'CassetteLift',(-2.2,4.95,.05),trolley)
 b.beam('Status_Mast',(.3,1.8,1.65),(.3,2.75,1.65),.035,stainless)
 for i,m in enumerate((beacon_green,beacon_amber,beacon_red)):b.cyl('Accent_Status_Lamp',(.3,2.80+i*.105,1.65),.055,.09,m,n=16)

def bank_service_recess(b):
 cutter=box(b,'Temporary_RecessCutter',(-5.55,1.10,-1.10),(.95,1.40,3.40),BLACK,0)
 for ob in list(b.col.objects):
  if ob.type!='MESH' or not ob.name.startswith(('Hero_Bank_Cell0','Internal_Hero_Bank_Cell0')):continue
  ps=[ob.matrix_world@v.co for v in ob.data.vertices]
  if min(p.z for p in ps)>=1.80 or min(p.x for p in ps)>=-5.075:continue
  mod=ob.modifiers.new('Sealed lower service recess','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
  bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
  if not ob.data.vertices:bpy.data.objects.remove(ob,do_unlink=True)
 bpy.data.objects.remove(cutter,do_unlink=True)

def build(b):
 foundation(b);bank(b);bank_service_recess(b);cylinder(b);access(b);gas_trains(b);dryfeed(b);liquid_and_power(b);tapping_and_fume(b);liftbeam(b)
 for ob in b.col.objects:
  if ob.type=='MESH' and ob.data.uv_layers.active and any(m==STONE for m in ob.data.materials):industrial_finishes.concrete_uv(ob)
export_candidate(build,port_markers())
