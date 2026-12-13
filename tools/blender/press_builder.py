"""Approved 12x6m presses: distinct TL2-5 mechanisms and editable review assemblies.
No runtime animation is asserted; load paths and unobstructed travel are authored explicitly.
"""
from pathlib import Path
import sys,math,json,ast
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes
PIVOTS.clear();G=SPEC['grade'];SOCKETS={G:{}};ROUTES=[]
BLACK=paint('PressIron');STEEL=paint('PressSteel');STONE=paint('PressConcrete');FLOOR=paint('PressDeck');GAUGE=STEEL
_helpers=Path(project,'tools/blender/gas_reactor_builder.py').read_text()
for node in ast.parse(_helpers).body:
 if isinstance(node,ast.FunctionDef) and node.name in {'finish_colour','box','batch','bolt','fluid_path','route','dome','deck','motor'}:exec(compile(ast.get_source_segment(_helpers,node),'press_shared_'+node.name,'exec'))
for m,n,f in [(BLACK,'ForgedIron',5.0),(STEEL,'WorkingSteel',1.65),(STONE,'FineConcrete',1.35),(FLOOR,'ForgedIron',3.5)]:
 industrial_finishes.bind(m,project,n);finish_colour(m,f,'Press_'+n+'_'+str(f))
CAB=paint('CoatedCabinet') if G>=3 else BLACK
SATIN=paint('SatinSteel') if G>=3 else STEEL
if G>=3:industrial_finishes.bind(SATIN,project,'SatinSteel')

def cyl(b,n,p,r,l,m=BLACK,axis='y',seg=36):return b.cyl(n,p,r,l,m,axis=axis,n=lod_pick(b,seg,max(12,seg//2),8))
def ring(b,n,p,axis,r,w=.07,m=STEEL):return annulus(b,n,p,axis,r-.02,r+.025,w,m,n=lod_pick(b,48,24,12))
def extrusion(b,n,poly,z,depth,m):
 v=[(x,y,z+d) for d in [-depth/2,depth/2] for x,y in poly];N=len(poly);f=[tuple(range(N-1,-1,-1)),tuple(range(N,N*2))]
 f += [(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 return surface(b,n,v,f,m,False)
def tapered(b,n,p,bottom,top,h,m):
 x,y,z=p;v=[(x+u*w/2,y+dy,z+v*d/2) for dy,w,d in [(0,*bottom),(h,*top)] for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 return surface(b,n,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,False)
def fixings(b,n,p,s,axis='z',r=.025):
 if b.lod!='near':return
 x,y,z=p;u,v=(0,1) if axis=='z' else (0,2)
 for a0 in [-1,1]:
  for a1 in [-1,1]:
   q=list(p);q[u]+=a0*(s[u]/2-.065);q[v]+=a1*(s[v]/2-.065);bolt(b,n,q,axis,r)
def foot(b,n,x,z,w=.45,d=.45,top=.36):
 box(b,n+'_Plinth',(x,(top+.25)/2,z),(w,top-.25,d),STONE,.02)
 box(b,n+'_Sole',(x,top+.04,z),(w*.85,.08,d*.85),BLACK)
 fixings(b,n,(x,top+.10,z),(w,.1,d),'y',.035)
def oil(b,n,p):
 x,y,z=p;cyl(b,'Accent_Lubrication_'+n+'_Stem',(x,y,z),.025,.13,STEEL)
 cyl(b,'Accent_Lubrication_'+n+'_Cup',(x,y+.10,z),.065,.09,brass if G<3 else STEEL)
 cyl(b,'Accent_Lubrication_'+n+'_Lid',(x,y+.16,z),.075,.035,BLACK)
def rail(b,n,p,q,h=.75):
 p=Vector(p);q=Vector(q);N=max(1,math.ceil((q-p).length/1.3));m=safety_yellow if G>=3 else BLACK
 for i in range(N+1):
  v=p+(q-p)*i/N;b.beam(n+'_Post',tuple(v),tuple(v+Vector((0,h,0))),.035,BLACK)
 for yy in [h,h*.5]:b.beam('Accent_Safety_'+n if G>=3 else n,tuple(p+Vector((0,yy,0))),tuple(q+Vector((0,yy,0))),.032,m)
def stairs(b,n,x,z,y,w=.8):
 # Faces north, landing opens into the platform. No rail across the top.
 N=math.ceil((y-.25)/.18);run=N*.28
 for i in range(N):
  yy=.25+(i+1)*(y-.25)/N;zz=z+run-(i+.5)*.28
  box(b,n+'_Tread',(x,yy-.025,zz),(w,.05,.29),BLACK)
  if G>=3:box(b,'Accent_Safety_'+n+'_Nosing',(x,yy+.005,zz+.12),(w,.012,.025),safety_yellow,0)
 for dx in [-w/2,w/2]:
  b.beam(n+'_Stringer',(x+dx,.18,z+run),(x+dx,y-.12,z),.09,BLACK)
  rail(b,n,(x+dx,.25,z+run),(x+dx,y,z))
def base(b):
 if G==1:return early_base(b)
 box(b,'Foundation',(0,.125,0),(11.84,.25,5.84),STONE,.04)
 if G>=3:
  for i in range(12):
   for j in range(6):box(b,'Floor_AntislipPlate',(-5.5+i,.258,-2.5+j),(.978,.018,.978),FLOOR,.002)
  if b.lod=='near':
   batch(b,'Floor_DiamondTread',[((-.0+x*.22,.274,z*.22),(.064,.009,.018)) for x in range(-25,26) for z in range(-12,13) if (x+z)%2==0],BLACK)
 else:
  for i in range(12):
   for j in range(6):box(b,'StonePaving',(-5.5+i,.257,-2.5+j),(.982,.014,.982),STONE,.002)
 for x in [-5.72,5.72]:
  box(b,'Drain',(x,.27,0),(.16,.025,5.4),BLACK)
  batch(b,'DrainGrate',[((x,.29,-2.65+i*5.3/lod_pick(b,70,35,16)),(.15,.018,.022)) for i in range(lod_pick(b,71,36,17))],STEEL)
 # Pallet mouths meet roller beds at exact 0.8m.
 for name in ['stock_in','product_out','scrap_out']:
  port_fitting(b,name,own_body=True)
 port_fitting(b,'heat_in')
 if G<3:port_fitting(b,'mechanical_in')

def rollers(b,n,x0,x1,z,y=.8,w=.8):
 if G==1:return early_rollers(b,n,x0,x1,z,y,w)
 N=max(3,math.ceil((x1-x0)/lod_pick(b,.20,.32,.50)))
 for zz in [z-w/2,z+w/2]:
  box(b,n+'_Channel',((x0+x1)/2,y-.11,zz),(x1-x0,.16,.09),BLACK)
  for xx in [x0+.12,x1-.12]:
   foot(b,n,xx,zz,.24,.24,.28);box(b,n+'_Leg',(xx,(y+.3)/2,zz),(.07,y-.3,.07),BLACK)
 for i in range(N+1):
  xx=x0+(x1-x0)*i/N;cyl(b,n+'_Roller',(xx,y-.07,z),.07,w,STEEL,'z',20)
  for zz in [z-w/2,z+w/2]:cyl(b,n+'_Bearing',(xx,y-.07,zz),.09,.055,BLACK,'z',12)

def furnace(b,modern=False):
 x=-4.35;z=-1.45;w=1.85;d=1.65;h=2.5 if G<3 else 2.8
 box(b,'Furnace_Platform',(x,.37,z),(2.05,.24,1.9),STONE)
 # Separate walls form a genuinely open furnace mouth toward +Z.
 for xx in [x-w/2+.16,x+w/2-.16]:box(b,'Furnace_Jamb',(xx,1.315,z),(.32,.81,d),brick if G<3 else CAB)
 box(b,'Furnace_Back',(x,1.15,z-d/2+.12),(w,.0+1.45,.24),brick if G<3 else CAB)
 box(b,'Furnace_Sill',(x,.70,z),(w,.42,d),refractory)
 box(b,'Furnace_InnerBack',(x,1.2,z-.55),(1.1,.7,.04),refractory)
 box(b,'Furnace_LocalHotStock',(x,.96,z-.1),(.7,.10,.55),ember)
 box(b,'Furnace_Lintel',(x,1.835,z),(w,.23,d),brick if G<3 else BLACK)
 if G==1:
  tapered(b,'Furnace_OrangeHood',(x,1.95,z),(2.0,1.8),(.62,.62),.85,blue)
  brick_pier(b,'Furnace_BrickFlue',x,z,2.8,4.3,.60,.60,brick)
  # Hood seams and rivets; no fabricated pipe fuel input.
  for xx in [x-.94,x+.94]:b.beam('HoodSeam',(xx,1.95,z+.9),(x+(xx-x)*.31,2.8,z+.31),.025,BLACK)
 else:
  box(b,'Furnace_UpperCasing',(x,2.12,z),(w,.55,d),blue,.06)
  cyl(b,'Furnace_Flue',(x,3.20,z-.35),.14,1.6,STEEL)
  tapered(b,'Furnace_RainCap',(x,4.0,z-.35),(.44,.44),(.02,.02),.16,BLACK)
  for xx in [x-.63,x+.63]:box(b,'Door_Guide',(xx,1.72,z+.87),(.07,2.05,.08),BLACK)
  def door():
   box(b,'FurnaceDoor_Insulated',(x,2.12,z+.88),(1.14,.74,.12),BLACK)
   box(b,'FurnaceDoor_OrangeFace',(x,2.12,z+.955),(1.0,.60,.035),blue)
   fixings(b,'FurnaceDoor',(x,2.12,z+.98),(1,.6,.1))
  if G==3:moving(b,'FurnaceDoor',(x,2.12,z+.88),door)
  else:door()
  for xx in [x-.62,x+.62]:pipe(b,'DoorLiftChain',[(xx,2.47,z+.88),(xx,2.93,z+.88),(xx,2.93,z+.4)],.018,BLACK)
  shaft(b,'DoorLiftShaft',(x-.75,2.93,z+.88),(x+.75,2.93,z+.88),.055,STEEL)
 # Heat throat enters normal to rear wall, with insulated collar.
 p=port_back('heat_in');route(b,'FurnaceHeatThroat',[p,(-5,1.05,-2.28)],.13,STEEL)
 flange(b,'FurnaceHeatSeat',(-5,1.05,-2.28),'z',.23,.10,8,STEEL)
 rollers(b,'Feed',-5.73,-3.55,0)
 for dx in [-.5,0,.5]:box(b,'StockBillets',(x+dx,.88,.05),(.34,.12,.5),STEEL)
 for xx in [x-.8,x+.8]:
  for yy in ([1.0,1.6] if G==1 else [1.0,1.6,2.3]):bolt(b,'FurnaceSkin',(xx,yy,z+.84),'z',.035)
 gauge(b,'Accent_Instruments_Furnace',(-3.25,1.6,-1.9),'z',.09,stem=.16,m=STEEL)
 route(b,'FurnaceThermowell',[(-3.25,1.42,-1.9),(-3.25,1.2,-1.9),(-3.43,1.2,-1.9)],.025,STEEL)

def scrap(b):
 # Raised open chute oriented into the south bulk port, walls remain outside load path.
 z0=1.4;z1=2.73
 for dx in [-.35,.35]:b.beam('ScrapChute_Edge',(3+dx,1.15,z0),(3+dx,.80,z1),.07,BLACK)
 surface(b,'ScrapChute_Floor',[(2.65,1.1,z0),(3.35,1.1,z0),(3.35,.75,z1),(2.65,.75,z1)],[(0,1,2,3)],STEEL)
 for xx in [2.64,3.36]:surface(b,'ScrapChute_Wall',[(xx,1.1,z0),(xx,.75,z1),(xx,.95,z1),(xx,1.3,z0)],[(0,1,2,3)],BLACK)
 for i in range(lod_pick(b,8,4,2)):
  ob=box(b,'ScrapCutoff',(2.8+(i%3)*.18,1.12-i*.035,1.55+i*.13),(.16,.05,.10),STEEL)

def tools_rack(b,x,z):
 box(b,'ToolRack_Top',(x,1.08,z),(1.15,.10,.35),wood if G<3 else BLACK)
 for xx in [x-.47,x+.47]:b.beam('ToolRack_Leg',(xx,.27,z+.12),(xx,1.03,z),.08,wood if G<3 else BLACK)
 for j in range(lod_pick(b,6,4,2)):
  xx=x-.44+j*.17
  for sign in [-1,1]:b.beam('Tongs',(xx+sign*.025,.43,z+.2),(xx+sign*.045,1.15,z+.2),.018,STEEL)
  ring(b,'Tongs_Handle',(xx,1.18,z+.2),'z',.045,.022,STEEL)

def cpress(b,x,z,group=None,modern=False):
 foot(b,'Trim',x,z,1.2,1.2,.48)
 # Concave C section, mouth to east; extrusion retains the actual throat.
 pts=[(x-.52,.48),(x+.50,.48),(x+.50,.90),(x+.06,.90),(x-.09,.97),(x-.18,1.12),(x-.18,1.43),(x-.09,1.58),(x+.06,1.65),(x+.5,1.65),(x+.5,2.05),(x+.15,2.18),(x-.26,2.08),(x-.52,1.82)]
 extrusion(b,'Trim_CFrame',pts,z,.64,BLACK)
 for zz in [z-.36,z+.36]:
  for yy in [.65,1.85]:box(b,'Trim_Rib',(x,yy,zz),(.85,.12,.07),BLACK)
 def slide():
  box(b,'TrimSlide_Block',(x+.25,1.48,z),(.25,.38,.4),STEEL)
  box(b,'TrimDie_Upper',(x+.25,1.26,z),(.38,.08,.45),BLACK)
 if group:moving(b,group,(x+.25,1.48,z),slide)
 else:slide()
 box(b,'TrimDie_Lower',(x+.25,.98,z),(.4,.1,.46),STEEL)
 if modern:
  cyl(b,'TrimHydraulicCylinder',(x+.25,2.16,z),.16,.5,blue)
 else:
  shaft(b,'Trim_CrankShaft',(x+.25,2.18,z-.65),(x+.25,2.18,z+.48),.085,STEEL)
  for zz in [z-.28,z+.28]:pillow_block(b,'Trim_CrankBearing',(x+.25,2.18,zz),'z',.085,BLACK,foot_to=1.98)
  cyl(b,'Trim_Eccentric',(x+.25,2.18,z+.41),.18,.09,BLACK,'z')
  shaft(b,'Trim_ConnectingRod',(x+.25,2.03,z+.41),(x+.25,1.67,z+.41),.055,STEEL)
  cyl(b,'Trim_WristPin',(x+.25,1.67,z+.32),.07,.28,STEEL,'z')
  if G==1:
   b.beam('ManualShear_Lever',(x+.25,2.18,z+.46),(x+1.05,1.60,z+.46),.07,BLACK)
   shaft(b,'ManualShear_HandGrip',(x+.87,1.73,z+.46),(x+1.15,1.52,z+.46),.055,wood)
  else:
   spoked_wheel(b,'Trim_Flywheel',(x+.25,2.18,z-.50),'z',.49,.06,.16,8,m=iron)
   cyl(b,'TrimMotor',(x+1.0,.92,z-.3),.17,.45,BLACK,'z')
   foot(b,'TrimMotor',x+1.0,z-.3,.5,.65,.65)
   cyl(b,'TrimMotor_Pulley',(x+1.0,.92,z-.5),.12,.16,STEEL,'z')
   belt(b,'TrimDriveBelt',(x+1.0,.92,z-.5),.12,(x+.25,2.18,z-.5),.49,'z',.08,.01,cable_black)
  oil(b,'Trim',(x+.25,2.43,z-.28))
 for yy in [.65,1.85]:fixings(b,'TrimFrame',(x,yy,z+.34),(.8,.25,.1))


def g1(b):
 base(b);furnace(b);rollers(b,'Discharge',1.75,5.73,0);scrap(b)
 # Single helve pivot. Cam depresses tail from above, lifting the head at left.
 px=.1;py=1.8;pz=.15
 for zz in [-.42,.72]:
  foot(b,'HelvePedestal',px,zz,1.05,.58,.99)
  tapered(b,'Hero_HelveBearingStandard',(px,1.03,zz),(.82,.43),(.43,.37),.63,BLACK)
  pillow_block(b,'HelveBearing',(px,py,zz),'z',.13,BLACK)
  oil(b,'HelveBearing',(px,2.10,zz))
 def helve():
  box(b,'Hero_OakHelve',(-.6,py,pz),(3.5,.55,.56),wood,.025)
  shaft(b,'Helve_Trunnion',(px,py,-.72),(px,py,.99),.13,STEEL)
  for xx in [-1.95,-1.5,-.5,.25,1.05]:
   for zz in [pz-.302,pz+.302]:box(b,'Helve_IronStrap',(xx,py,zz),(.15,.58,.045),BLACK)
   for yy in [py-.295,py+.295]:box(b,'Helve_IronStrap',(xx,yy,pz),(.15,.04,.64),BLACK)
   bolt(b,'HelveStrap',(xx,py,pz+.34),'z',.035)
  tapered(b,'Hero_HammerHead',(-2.15,1.24,pz),(.64,.72),(.82,.82),.96,BLACK)
  box(b,'Hammer_PolishedFace',(-2.15,1.23,pz),(.62,.07,.70),STEEL)
  cyl(b,'Helve_TailFollower',(1.05,2.13,pz),.07,.45,STEEL,'z')
 moving(b,'Helve',(px,py,pz),helve)
 box(b,'Anvil_IsolatedFooting',(-2.15,.48,pz),(1.2,.46,1.2),STONE,.04)
 tapered(b,'Anvil',(-2.15,.71,pz),(.83,.9),(.5,.57),.40,BLACK)
 box(b,'Anvil_Die',(-2.15,1.15,pz),(.55,.12,.62),STEEL)
 # Four-lobe cam, at the nose nearest the tail. Ring y min2.125 contacts roller top2.125.
 cx=1.05;cy=2.80
 def cam():
  N=lod_pick(b,96,48,24);v=[]
  for zz in [pz-.16,pz+.16]:
   for i in range(N):
    a0=i*math.tau/N;r=.47+.13*max(0,math.cos(4*(a0+math.pi/2)))**2;v.append((cx+r*math.cos(a0),cy+r*math.sin(a0),zz))
  f=[tuple(range(N-1,-1,-1)),tuple(range(N,N*2))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
  surface(b,'Hero_FourLobeCam',v,f,BLACK,False)
  shaft(b,'CamAxle',(cx,cy,-1.65),(cx,cy,.8),.11,STEEL)
  spoked_wheel(b,'Cam_LargePulley',(cx,cy,-1.25),'z',.60,.055,.20,6,m=BLACK)
 moving(b,'CamWheel',(cx,cy,pz),cam)
 for zz in [-.45,.68]:
  foot(b,'CamStand',cx,zz,.36,.32,.35)
  tapered(b,'CamStand_Post',(cx,.65,zz),(.48,.36),(.23,.25),1.89,iron)
  pillow_block(b,'CamBearing',(cx,cy,zz),'z',.11,BLACK)
 # Parallel NS shafts. First stage from port to overhead countershaft; second to cam.
 def drive():
  for xx,yy in [(3,1.05),(3,3.60)]:
   shaft(b,'DriveAxle',(xx,yy,-2.78),(xx,yy,-.95),.09,STEEL)
  for pos,r in [((3,1.05,-2.2),.24),((3,3.6,-2.2),.58),((3,3.6,-1.25),.22)]:spoked_wheel(b,'ReductionPulley',pos,'z',r,.04,.17,6,m=BLACK)
  belt(b,'Reduction_Belt1',(3,1.05,-2.2),.24,(3,3.6,-2.2),.58,'z',.14,.014,wood)
  belt(b,'Reduction_Belt2',(3,3.6,-1.25),.22,(cx,cy,-1.25),.60,'z',.14,.014,wood)
 moving(b,'LineShaft',(3,1.05,-2.78),drive)
 for zz in [-2.55,-.98]:
  foot(b,'DriveTower',3,zz,.42,.38,.35);box(b,'DriveTower_Post',(3,1.96,zz),(.28,3.22,.28),BLACK)
  for yy in [1.05,3.6]:pillow_block(b,'DriveBearing',(3,yy,zz),'z',.09,BLACK);oil(b,'Drive',(3,yy+.27,zz))
 shaft(b,'InputCoupling',port_back('mechanical_in'),(3,1.05,-2.55),.12,STEEL)
 # Low return spring, attached only to helve side and grounded bracket.
 for j in range(5):
  pts=[(-.9+i*.12,2.34-j*.025+.13*math.sin(i/16*math.pi),.75) for i in range(17)]
  lean_tube(b,'Helve_LeafSpring',pts,.018,6,BLACK)
 box(b,'SpringGroundAnchor',(.98,2.05,.75),(.13,.65,.14),BLACK)
 b.beam('SpringFollowerLink',(-.9,2.32,.75),(-.9,1.82,.36),.045,STEEL)
 # Oliver pedal hammer and quench trough.
 foot(b,'Oliver',-3.85,1.62,.75,.7,.36)
 for xx in [-4.1,-3.6]:box(b,'Oliver_Standard',(xx,.95,1.62),(.1,1.18,.13),BLACK)
 box(b,'Oliver_Anvil',(-3.85,.83,2.10),(.32,.24,.35),STEEL)
 def oliver():
  shaft(b,'Oliver_Pivot',(-4.12,1.42,1.62),(-3.58,1.42,1.62),.06,STEEL)
  b.beam('Oliver_Pole',(-3.85,1.42,1.62),(-3.85,1.28,2.12),.09,wood)
  box(b,'Oliver_Head',(-3.85,1.16,2.10),(.18,.25,.18),BLACK)
 moving(b,'OliverPole',(-3.85,1.42,1.62),oliver)
 b.beam('Oliver_Treadle',(-3.85,.36,1.55),(-3.85,.32,2.2),.09,BLACK)
 tools_rack(b,-2.35,2.05)
 for xx in [-.65,.65]:box(b,'Quench_End',(xx,.65,2.05),(.06,.55,.7),BLACK)
 for zz in [1.7,2.4]:box(b,'Quench_Wall',(0,.65,zz),(1.35,.55,.05),BLACK)
 box(b,'Quench_Surface',(0,.72,2.05),(1.24,.025,.63),STEEL)
 for xx in [-.6,.6]:fixings(b,'QuenchRivets',(xx,.65,2.435),(.15,.45,.1))
 cpress(b,3.0,1.1)


def g2(b):
 base(b);furnace(b);rollers(b,'Discharge',3.2,5.73,0);scrap(b)
 x=-1.2;z=-.15
 box(b,'Hero_HammerFoundation',(x,.48,z),(2.4,.46,1.7),STONE)
 # Cast standards taper toward their upper guide heads; ribbed, not monolithic boxes.
 for xx in [x-.83,x+.83]:
  pts=[(xx-.32,.71),(xx+.32,.71),(xx+.19,4.86),(xx+.27,4.86),(xx+.27,5.2),(xx-.27,5.2),(xx-.27,4.86),(xx-.19,4.86)]
  extrusion(b,'Hero_CastGuideStandard',pts,z,.62,BLACK)
  for zz in [z-.33,z+.33]:
   b.beam('Guide_Rib',(xx-.21,.76,zz),(xx-.12,4.8,zz),.07,BLACK)
   b.beam('Guide_Rib',(xx+.21,.76,zz),(xx+.12,4.8,zz),.07,BLACK)
  box(b,'Guide_WearingStrip',(xx+( .22 if xx<x else -.22),2.2,z),(.05,2.7,.52),STEEL)
  for yy in [.84,1.5,2.6,3.6,4.8]:bolt(b,'Standard',(xx,yy,z+.36),'z',.047)
  oil(b,'Guide',(xx,3.95,z+.35))
 # Upper bridge has a through-slot for the rising board, never a beam through timber.
 for zz in [z-.24,z+.24]:box(b,'Hero_UpperBridge',(x,5.08,zz),(2.2,.40,.28),blue)
 box(b,'Hammer_AnvilBlock',(x,.94,z),(1.12,.45,.95),BLACK)
 box(b,'Hammer_BottomDie',(x,1.22,z),(.77,.12,.63),STEEL)
 def tup():
  box(b,'Hero_Tup',(x,1.53,z),(1.05,.54,.55),BLACK,.035)
  box(b,'Tup_Die',(x,1.23,z),(.75,.06,.60),STEEL)
  box(b,'Hero_LiftingBoard',(x,3.1,z),(.49,2.6,.12),wood,.008)
  for yy in [1.94,2.14]:
   box(b,'Board_Clamp',(x,yy,z+.09),(.55,.13,.07),BLACK)
   for dx in [-.17,.17]:bolt(b,'BoardClamp',(x+dx,yy,z+.14),'z',.027)
 moving(b,'Tup',(x,1.53,z),tup)
 def rolls():
  # Front and rear opposing rolls pinch the .12m board on Z faces, both axes X.
  for zz in [z-.36,z+.36]:
   cyl(b,'FrictionRoll',(x,3.6,zz),.30,.75,STEEL,'x')
   shaft(b,'RollAxle',(x-.68,3.6,zz),(x+.68,3.6,zz),.08,BLACK)
   ring(b,'RollEnd',(x-.40,3.6,zz),'x',.30,.06,BLACK)
 moving(b,'FrictionRolls',(x,3.6,z),rolls)
 for xx in [x-.63,x+.63]:
  for zz in [z-.36,z+.36]:pillow_block(b,'RollBearing',(xx,3.6,zz),'x',.08,BLACK)
  for zz in [z-.70,z+.70]:box(b,'RollOrangeGuard',(xx,3.65,zz),(.38,.95,.09),blue)
 # Mechanically aligned rear drive plus guarded right-angle reduction to roll axle.
 shaft(b,'MechanicalInput',port_back('mechanical_in'),(3,1.05,-1.85),.10,STEEL)
 spoked_wheel(b,'DriveInput',(3,1.05,-1.95),'z',.25,.04,.12,6,m=BLACK)
 spoked_wheel(b,'DriveUpper',(3,3.6,-1.95),'z',.5,.05,.15,8,m=BLACK)
 belt(b,'HammerDriveBelt',(3,1.05,-1.95),.25,(3,3.6,-1.95),.5,'z',.11,.012,wood)
 for xx in [3,.1]:
  foot(b,'DriveStand',xx,-1.95,.5,.5,.4);box(b,'DriveStand',(xx,1.9,-1.95),(.17,3,.17),BLACK)
 box(b,'BevelGearcase',(3,3.6,-1.95),(.50,.50,.50),BLACK,.06)
 shaft(b,'CrossDrive',(3,3.6,-1.95),(-1.85,3.6,-1.95),.08,STEEL)
 box(b,'RollRightAngleCase',(-1.85,3.6,-1.95),(.45,.48,.48),BLACK,.06)
 shaft(b,'NS_RollFeed',(-1.85,3.6,-1.95),(-1.85,3.6,z-.65),.075,STEEL)
 # Roll gears on left side intermesh and counter-rotate, guarded as one assembly.
 for zz in [z-.36,z+.36]:
  cyl(b,'RollTimingGear',(-1.85,3.6,zz),.36,.08,BLACK,'x')
  for k in range(lod_pick(b,18,12,6)):
   aa=k*math.tau/lod_pick(b,18,12,6);box(b,'GearTooth',(-1.85,3.6+.36*math.sin(aa),zz+.36*math.cos(aa)),(.10,.055,.055),STEEL,0)
 box(b,'RollDriveGearcase',(-1.85,3.60,z-.65),(.23,.45,.50),BLACK,.04)
 # Accessible low operator deck, stairs aligned into open south face.
 deck(b,'OperatorLanding',.05,.95,.22,1.02,.85)
 stairs(b,'OperatorStair',.50,1.02,.85,.80)
 rail(b,'OperatorRail',(.95,.85,.22),(.95,.85,1.02));rail(b,'OperatorRail',(.05,.85,.22),(.95,.85,.22))
 box(b,'Accent_Cable_Switchbox',(.68,1.18,.32),(.20,.42,.15),cable_black)
 pipe(b,'Accent_Cable_Conduit',[(.68,.97,.32),(.68,.45,.32),(1.6,.45,.32),(1.6,.45,-1.95)],.018,cable_black)
 cpress(b,2.3,1.05,'TrimSlide');tools_rack(b,-2.8,1.9)
 # Replaceable die rack visible between workstations.
 for yy in [.52,.98,1.44]:
  box(b,'DieRack_Shelf',(1.55,yy,-.5),(.85,.06,.65),BLACK)
  for xx in [1.3,1.8]:box(b,'SpareDie',(xx,yy+.15,-.5),(.32,.23,.48),STEEL)
 for xx in [1.1,2.0]:box(b,'DieRack_Post',(xx,.9,-.5),(.06,1.4,.06),BLACK)
 def cooling():
  for i in range(lod_pick(b,18,10,5)):box(b,'CoolingBelt_Slat',(3.5+i*.115,.82,.02),(.06,.04,.70),BLACK)
 moving(b,'CoolingBelt',(4.5,.82,0),cooling)


def hydraulic_pack(b):
 x=3.45;z=-1.65
 box(b,'HydraulicSkid',(x,.4,z),(3.25,.22,1.65),BLACK)
 box(b,'OilReservoir',(x,1.00,z),(2.8,1.0,1.15),STEEL,.06)
 for i,xx in enumerate([2.35,3.25,4.15]):
  # Motor/pump axes are collinear X. Coupling closes the axial .03m gap.
  motor(b,'PumpMotor'+str(i),xx,1.72,z,.52,.18)
  cyl(b,'PumpCoupling',(xx+.275,1.72,z),.09,.06,STEEL,'x')
  cyl(b,'HydraulicPump',(xx+.43,1.72,z),.14,.28,STEEL,'x')
  route(b,'PumpSuction'+str(i),[(xx+.43,1.58,z),(xx+.43,1.50,z)],.055,STEEL)
  route(b,'PumpDischarge'+str(i),[(xx+.43,1.86,z),(xx+.43,2.15,z)],.035,STEEL)
  valve(b,'PumpIsolation'+str(i),(xx+.43,2.01,z),'y',.035,'z',.08,.07,BLACK)
  gauge(b,'Accent_Instruments_Pump'+str(i),(xx+.43,2.32,z),'z',.07,stem=.17,m=STEEL)
 route(b,'PressureManifold',[(2.55,2.15,z),(4.58,2.15,z)],.065,STEEL)
 for yy in [.7,1.0,1.3]:cyl(b,'TankAccessBolt',(x,yy,z+.60),.035,.035,STEEL,'z',6)
 flange(b,'ReservoirCleanout',(x+.65,1.0,z+.60),'z',.28,.06,12,STEEL)
 for i in range(4):
  xx=2.2+i*.55;cyl(b,'Accumulator',(xx,2.05,-2.42),.17,2.5,BLACK)
  dome(b,'AccumulatorHead',xx,-2.42,.17,3.30,True,BLACK,.16)
  box(b,'AccumulatorClamp',(xx,1.2,-2.42),(.44,.10,.39),STEEL)
  route(b,'AccumulatorBranch'+str(i),[(xx,.8,-2.42),(xx,.6,-2.42),(xx,.6,-2.70)],.04,STEEL)
 route(b,'AccumulatorHeader',[(2.2,.6,-2.70),(3.85,.6,-2.70)],.065,STEEL)
 for xx in [4.4,4.75]:
  cyl(b,'ReturnFilter',(xx,1.3,-.75),.13,.65,STEEL)
  flange(b,'FilterCap',(xx,1.64,-.75),'y',.17,.06,8,BLACK)
 box(b,'OilCooler',(4.9,1.45,-1.65),(.25,1.12,.8),BLACK)
 batch(b,'OilCoolerFins',[((5.035,.94+i*.08,-1.65),(.025,.025,.75)) for i in range(lod_pick(b,14,8,4))],STEEL)
 gauge(b,'Accent_Instruments_PowerPack',(3.45,1.67,-.95),'z',.10,stem=.16,m=STEEL)
 oil(b,'PowerPack',(3.3,1.55,-1.65))


def g3(b):
 base(b);furnace(b,True);hydraulic_pack(b);rollers(b,'Discharge',3.3,5.73,0);scrap(b)
 x=-.6;z=-.25
 for xx in [x-.98,x+.98]:box(b,'Hero_Bed',(xx,.60,z),(.76,.65,2.1),BLACK,.06)
 # A 1.00m tooling channel is widened to1.20m by inner relief; carriage remains above the floor.

 for xx in [x-1.16,x+1.16]:
  for zz in [z-.72,z+.72]:
   foot(b,'PressColumn',xx,zz,.7,.7,.5)
   cyl(b,'Hero_TieColumn',(xx,2.85,zz),.18,4.7,SATIN)
   for yy in [1.02,4.55]:cyl(b,'ColumnCollar',(xx,yy,zz),.24,.25,BLACK)
   for yy in [.80,5.07]:cyl(b,'ColumnNut',(xx,yy,zz),.29,.24,STEEL,seg=6)
 box(b,'Hero_Crown',(x,4.67,z),(3.15,.65,2.25),blue,.08)
 for zz in [z-1.15,z+1.15]:
  for xx in [x-1.3,x-.65,x,x+.65,x+1.3]:box(b,'Crown_Web',(xx,4.67,zz),(.10,.60,.12),blue)
  for yy in [4.35,4.98]:box(b,'Crown_Flange',(x,yy,zz),(3.2,.12,.15),blue)
 cyl(b,'RamCylinder',(x,4.06,z),.54,.72,BLACK)
 def crosshead():
  cyl(b,'PolishedRam',(x,3.35,z),.40,1.12,SATIN)
  box(b,'Hero_Crosshead',(x,2.65,z),(2.75,.48,1.95),BLACK,.05)
  for xx in [x-1.16,x+1.16]:
   for zz in [z-.72,z+.72]:ring(b,'CrossheadBearing',(xx,2.65,zz),'y',.22,.42,STEEL)
  box(b,'UpperTool',(x,2.33,z),(1.0,.18,.80),STEEL)
 moving(b,'Crosshead',(x,2.65,z),crosshead)
 box(b,'LowerTool',(x,1.06,z),(1.45,.27,.85),STEEL)
 for dx in [-.8,-.4,0,.4,.8]:box(b,'Bed_TSlot',(x+dx,.94,z),(.04,.02,1.45),FLOOR,0)
 # Crown reservoir, mounted saddles, large prefill valve on normal vertical nozzle.
 for xx in [x-.8,x+.8]:box(b,'PrefillTankSaddle',(xx,5.11,z),(.3,.22,1.05),BLACK)
 cyl(b,'Hero_PrefillTank',(x,5.62,z),.49,2.1,blue,'x',48)
 for xx in [x-1.05,x+1.05]:cyl(b,'PrefillTankHead',(xx,5.62,z),.49,.10,blue,'x',48)
 for xx in [x-.75,x+.75]:ring(b,'TankBand',(xx,5.62,z),'x',.5,.07,BLACK)
 flange(b,'TankHatch',(x,6.14,z),'y',.20,.08,10,STEEL)
 route(b,'Prefill',[(x,5.62,z-.49),(x,5.62,-2.0),(x,4.67,-2.0),(x,4.67,-1.37)],.16,STEEL)
 valve(b,'PrefillValve',(x,5.15,-2.0),'y',.14,'x',.20,.17,BLACK)
 # Paired pressure/return lines follow rear frame; endpoints seated in crown/reservoir.
 route(b,'HydraulicPressure',[(2.55,2.15,-1.65),(2.10,2.15,-1.65),(2.10,2.15,-2.05),(.78,2.15,-2.05),(.78,4.67,-2.05),(.78,4.67,-1.37)],.065,STEEL)
 route(b,'HydraulicReturn',[(.18,4.67,-1.37),(.18,4.67,-2.75),(.18,3.65,-2.75),(4.4,3.65,-2.75),(4.4,1.95,-2.75),(4.4,1.95,-.75),(4.4,1.70,-.75)],.085,STEEL)
 for xx in [.78,.18]:flange(b,'CrownNozzle',(xx,4.67,-1.37),'z',.13,.06,6,STEEL)
 route(b,'ParallelFilterFeed',[(4.4,1.95,-.75),(4.75,1.95,-.75),(4.75,1.70,-.75)],.045,STEEL)
 for xx in [4.4,4.75]:
  route(b,'FilterOutlet'+str(round(xx*100)),[(xx,.975,-.75),(xx,.80,-.75),(xx,.80,-1.075)],.055,STEEL)
  flange(b,'ReservoirReturnSeat',(xx,.8,-1.075),'z',.09,.06,6,STEEL)
 # Pressure riser supports are added by g3_detail on a separate fixed stanchion.
 # Die carriage rolls straight forward through an uninterrupted guard gap.
 for xx in [x-.46,x+.46]:box(b,'DieCar_Rail',(xx,.32,1.1),(.085,.12,3.1),STEEL)
 def car():
  box(b,'DieCar_Chassis',(x,.55,1.92),(1.05,.22,1.03),BLACK)
  for xx in [x-.46,x+.46]:
   for zz in [1.55,2.29]:cyl(b,'DieCar_Wheel',(xx,.44,zz),.15,.11,STEEL,'x')
  box(b,'DieCar_ExchangeDie',(x,.80,1.92),(.85,.26,.82),STEEL)
 moving(b,'DieCar',(x,.55,1.92),car)
 # Rail manipulator keeps the die-car channel free. Articulated source pose.
 for xx in [-3.5,-2.65]:box(b,'ManipulatorRail',(xx,.32,1.2),(.07,.10,2.1),STEEL)
 def manip():
  box(b,'Manipulator_Base',(-3.05,.60,1.2),(1.0,.4,1.05),safety_yellow)
  box(b,'Manipulator_Counterweight',(-3.5,.99,1.2),(.6,.55,.8),BLACK)
  for zz in [.98,1.42]:
   b.beam('Manipulator_Arm',(-3.1,.95,zz),(-2.45,1.78,zz),.18,safety_yellow)
   b.beam('Manipulator_Forearm',(-2.45,1.78,zz),(-1.75,1.65,zz),.16,safety_yellow)
   cyl(b,'ManipulatorPivot',(-2.45,1.78,zz),.15,.11,STEEL,'z')
   shaft(b,'ManipulatorCylinder',(-3.25,.9,zz),(-2.92,1.205,zz),.07,BLACK)
  b.beam('Manipulator_Reach',(-1.75,1.65,1.2),(-1.15,1.65,.4),.13,BLACK)
  for xx in [-1.25,-1.05]:box(b,'Manipulator_Jaw',(xx,1.65,.35),(.055,.2,.3),STEEL)
 moving(b,'Manipulator',(-3.05,.6,1.2),manip)
 # Front railing leaves x[-1.25,.05] clear for carriage; no gate across travel.
 rail(b,'FrontLeft',(-4.9,.28,2.6),(-1.4,.28,2.6));rail(b,'FrontRight',(.2,.28,2.6),(1.8,.28,2.6))
 # Crown service platform and ladder face aligned north-south into landing opening.
 deck(b,'CrownService',1.1,1.95,-1.0,1.0,4.3)
 rail(b,'CrownOuter',(1.95,4.3,-1),(1.95,4.3,1));rail(b,'CrownEnd',(1.1,4.3,1),(1.95,4.3,1))
 for xx in [1.16,1.88]:
  box(b,'CrownLadder_Rail',(xx,2.8,-1.25),(.045,5.1,.045),BLACK)
  box(b,'CrownLandingBridge',(xx,4.25,-1.12),(.045,.05,.28),BLACK)
 for j in range(15):shaft(b,'CrownLadder_Rung',(1.16,.55+j*.25,-1.25),(1.88,.55+j*.25,-1.25),.02,BLACK)
 for yy in [.7,2.0,3.3]:
  for xx in [1.16,1.88]:b.beam('LadderBracket',(xx,yy,-1.25),(xx,yy,-.98),.03,BLACK)
 cpress(b,2.35,1.18,modern=True)
 def conveyor():
  for i in range(lod_pick(b,18,10,5)):box(b,'FlashConveyor_Slat',(3.45+i*.115,.84,0),(.07,.06,.72),BLACK)
 moving(b,'FlashConveyor',(4.5,.84,0),conveyor)
 box(b,'Accent_Cable_Console',(1.25,1.0,1.35),(.48,1.10,.38),CAB)
 for xx in [1.13,1.37]:gauge(b,'Accent_Instruments_Console',(xx,1.4,1.56),'z',.07,stem=.04,m=STEEL)
 pipe(b,'Accent_Cable_Control',[(1.25,.44,1.35),(1.25,.37,1.35),(1.8,.37,1.35),(1.8,.37,-1.9),(3.2,.37,-1.9)],.022,cable_black)


def g4(b):
 base(b);rollers(b,'Feed',-5.73,-3.65,0);rollers(b,'Discharge',2.2,5.73,0);scrap(b)
 x=-.65;z=-.35
 # Two deep yoke cheeks and top/bottom reaction beams carry pressure load.
 for xx in [x-1.28,x+1.28]:
  foot(b,'YokeAnchor',xx,z,.85,2.1,.42)
  box(b,'Hero_YokeCheek',(xx,3.0,z),(.43,5.15,1.55),BLACK,.09)
  for yy in [1,2.15,3.4,4.7,5.35]:
   box(b,'YokeRib',(xx,yy,z+.82),(.48,.12,.12),BLACK)
   for zz in [z-.8,z+.8]:bolt(b,'YokeStud',(xx,yy,zz),'z',.07)
 box(b,'Hero_UpperReactionBeam',(x,5.39,z),(3.0,.52,1.85),BLACK,.08)
 # Reaction ring leaves a real bore; wedge blocks retracted at loading pose.
 annulus(b,'Hero_LowerReactionRing',(x,2.26,z),'y',.38,1.04,.26,BLACK,n=lod_pick(b,64,32,16))
 for xx in [x-.99,x+.99]:
  box(b,'LowerCrossheadSeat',(xx,2.26,z),(.65,.35,1.5),BLACK)
  box(b,'RetractedPressureWedge',(xx,2.42,z+.55),(.40,.14,.62),STEEL)
  cyl(b,'WedgeActuator',(xx,2.43,z-.38),.08,.65,STEEL,'z')
 # Wire-wound barrel: visible spiral courses, OD1.6/bore.6, not an empty thin shell.
 annulus(b,'Hero_PressureBarrel',(x,3.78,z),'y',.30,.80,2.70,SATIN,n=lod_pick(b,72,40,20))
 for yy in [2.45,5.12]:annulus(b,'BarrelEndCollar',(x,yy,z),'y',.30,.85,.14,STEEL,n=lod_pick(b,64,32,16))
 turns=lod_pick(b,72,38,16);pts=[]
 for i in range(turns*lod_pick(b,40,24,12)+1):
  aa=i*math.tau/lod_pick(b,40,24,12);yy=2.51+i/(turns*lod_pick(b,40,24,12))*2.54
  pts.append((x+.808*math.cos(aa),yy,z+.808*math.sin(aa)))
 lean_tube(b,'Hero_PrestressWire',pts,lod_pick(b,.012,.017,.024),lod_pick(b,6,5,4),STEEL)
 cyl(b,'FixedUpperClosure',(x,5.18,z),.34,.35,STEEL)
 tapered(b,'Hero_OrangeShroud',(x,5.57,z),(3.25,2.10),(2.85,1.7),.56,blue)
 box(b,'ShroudTop',(x,6.16,z),(2.9,.09,1.75),blue,.03)
 for xx in [x-1.1,x,x+1.1]:
  box(b,'ShroudPanelSeam',(xx,5.82,z+1.01),(.02,.43,.018),BLACK,0)
  fixings(b,'ShroudPanel',(xx,5.82,z+1.02),(.75,.45,.1),'z',.025)
 for xx in [x-1.2,x+1.2]:annulus(b,'CertifiedLiftEye',(xx,6.3,z),'z',.085,.15,.09,BLACK)
 # Rail carriage, separately editable lift. Basket fits .6m bore with .055m radial clearance.
 for xx in [x-.45,x+.45]:box(b,'LoadCar_Rail',(xx,.32,.70),(.07,.12,3.55),STEEL)
 def loadcar():
  box(b,'LoadCar_Chassis',(x,.54,1.43),(1.08,.22,1.08),BLACK)
  for xx in [x-.45,x+.45]:
   for zz in [1.05,1.82]:cyl(b,'LoadCar_Wheel',(xx,.43,zz),.14,.10,STEEL,'x')
  for xx in [x-.40,x+.40]:
   b.beam('HandlingScissor',(xx,.63,1.03),(xx,.85,1.83),.075,safety_yellow)
   b.beam('HandlingScissor',(xx,.63,1.83),(xx,.85,1.03),.075,safety_yellow)
 moving(b,'LoadCar',(x,.54,1.43),loadcar)
 def closure():
  cyl(b,'LowerClosure',(x,.96,1.43),.34,.20,STEEL)
  cyl(b,'LowerClosureSeal',(x,1.08,1.43),.295,.05,BLACK)
  cyl(b,'BasketBase',(x,1.13,1.43),.245,.06,STEEL)
  for yy in [1.16,1.53,1.95]:ring(b,'LoadBasketRing',(x,yy,1.43),'y',.245,.03,STEEL)
  for k in range(lod_pick(b,24,16,8)):
   aa=k*math.tau/lod_pick(b,24,16,8);shaft(b,'BasketWire',(x+.239*math.cos(aa),1.16,1.43+.239*math.sin(aa)),(x+.239*math.cos(aa),1.95,1.43+.239*math.sin(aa)),.008,STEEL)
  for yy in [1.25,1.55,1.83]:cyl(b,'Basket_Workpiece',(x,yy,1.43),.15,.17,STEEL)
 moving(b,'ClosureLift',(x,.96,1.43),closure)
 # Robot uses a larger, visibly dimensioned 3.6m reach; open eastern transfer face.
 rx=-3.35;rz=.65
 cyl(b,'RobotPedestal',(rx,.58,rz),.42,.62,BLACK)
 def robot():
  p0=(rx,.95,rz);p1=(-3.65,2.24,.65);p2=(-1.55,2.30,1.43);p3=(x,2.10,1.43)
  cyl(b,'RobotTurret',p0,.32,.30,robot_orange)
  for n,p,q,r in [('UpperArm',p0,p1,.19),('ForeArm',p1,p2,.14),('Wrist',p2,p3,.10)]:
   shaft(b,'Robot_'+n,p,q,r,robot_orange)
   cyl(b,'Robot_'+n+'_Joint',p,r*1.3,.28,BLACK,'z')
  for dx in [-.09,.09]:box(b,'Robot_Gripper',(x+dx,2.01,1.43),(.035,.21,.09),STEEL)
  pipe(b,'Accent_Cable_Robot',[(rx,.95,.9),(-3.65,2.24,.9),(-1.55,2.30,1.65),(x,2.1,1.65)],.035,cable_black)
 moving(b,'RobotArm',(rx,.95,rz),robot)
 # Guard on west/front, open transfer on east, no pane across robot-to-basket reach.
 for zz in [-.1,1.8]:
  for xx in [-4.25,-2.35]:box(b,'RobotGuardPost',(xx,1.2,zz),(.05,1.85,.05),STEEL)
  box(b,'RobotGuardTop',(-3.3,2.1,zz),(1.95,.06,.06),STEEL)
  box(b,'RobotGuardBase',(-3.3,.3,zz),(1.95,.06,.06),STEEL)
  if zz>0:box(b,'RobotGuardPane',(-3.3,1.2,zz),(1.80,1.72,.018),glass)
 box(b,'RobotGuardWest',(-4.25,1.2,1.2),(.018,1.72,1.15),glass)
 # West feed aperture z[-.4,.4] and rear oven transfer face are open/interlocked.
 for xx in [-4.25,-2.35]:box(b,'Accent_Safety_Interlock',(xx,1.65,1.84),(.07,.32,.07),safety_yellow)
 # Compact thermal oven and conveyor-fed workpiece station west.
 ox=-4.25;oz=-1.65
 box(b,'OvenSkid',(ox,.40,oz),(2.0,.25,1.45),BLACK)
 for xx in [ox-.85,ox+.85]:box(b,'OvenSide',(xx,1.4,oz),(.10,1.75,1.25),STEEL,.025)
 for yy in [.575,2.225]:box(b,'OvenRoofBase',(ox,yy,oz),(1.70,.10,1.25),STEEL,.025)
 box(b,'OvenBack',(ox,1.4,oz-.575),(1.60,1.55,.10),STEEL)
 for xx in [ox-.475,ox+.475]:box(b,'OvenDoorSide',(xx,1.4,oz+.66),(.35,1.35,.09),STEEL,.02)
 box(b,'OvenDoorLower',(ox,.955,oz+.66),(.60,.41,.09),STEEL,.02)
 box(b,'OvenDoorUpper',(ox,1.895,oz+.66),(.60,.31,.09),STEEL,.02)
 for xx in [ox-.775,ox+.775]:box(b,'OvenFrontJamb',(xx,1.4,oz+.62),(.25,1.75,.10),STEEL,.02)
 for yy in [.625,2.175]:box(b,'OvenFrontHeaderSill',(ox,yy,oz+.62),(1.30,.20,.10),STEEL,.02)
 box(b,'OvenWindow',(ox,1.45,oz+.715),(.60,.58,.025),glass)
 # Single-side hinges and opposite latch are fitted in g4_detail.
 cyl(b,'OvenVent',(ox,2.48,oz),.12,.40,STEEL)
 route(b,'HeatThroat',[port_back('heat_in'),(-5,1.05,-2.32)],.13,STEEL)
 flange(b,'HeatSeat',(-5,1.05,-2.32),'z',.22,.08,8,STEEL)
 for xx in [-5.3,-4.9,-4.5]:cyl(b,'StockCup',(xx,.94,0),.11,.26,STEEL)
 # Argon recovery package and restrained bottle rack, all terminations at valves.
 sx=3.3;sz=-1.7
 box(b,'RecoverySkid',(sx,.40,sz),(3.3,.22,1.65),BLACK)
 for xx in [2.0,4.3]:
  for zz in [-2.4,-1.0]:box(b,'RecoveryUpright',(xx,1.55,zz),(.08,2.2,.08),STEEL)
 for yy in [.5,2.6]:box(b,'RecoveryCrossmember',(3.15,yy,-1),(2.22,.09,.08),STEEL)
 motor(b,'RecoveryMotor',2.65,1.05,-1.65,.72,.23)
 def comp():
  cyl(b,'Compressor_Crankcase',(3.5,1.05,-1.65),.31,.55,BLACK,'x')
  for zz in [-1.9,-1.4]:
   cyl(b,'CompressorHead_Cylinder',(3.55,1.55,zz),.14,.7,STEEL)
   for yy in [1.35,1.45,1.55,1.65]:ring(b,'HeadCoolingFin',(3.55,yy,zz),'y',.17,.025,STEEL)
 moving(b,'CompressorHead',(3.5,1.05,-1.65),comp)
 box(b,'RecoveryHeatExchanger',(2.25,1.8,-1.35),(.38,.90,.65),STEEL)
 batch(b,'RecoveryHX_Fins',[((2.25,1.38+i*.06,-.995),(.33,.025,.04)) for i in range(lod_pick(b,15,9,4))],BLACK)
 def fan():
  cyl(b,'CoolingFanHub',(2.25,1.8,-.94),.08,.07,BLACK,'z')
  for k in range(5):
   aa=k*math.tau/5;b.beam('CoolingFanBlade',(2.25,1.8,-.94),(2.25+.29*math.cos(aa),1.8+.29*math.sin(aa),-.94),.065,BLACK)
 moving(b,'CoolingFan',(2.25,1.8,-.94),fan)
 for i in range(4):
  xx=4.35+i*.32;cyl(b,'ArgonBottle',(xx,1.45,-2.1),.125,1.90,SATIN)
  dome(b,'BottleShoulder',xx,-2.1,.125,2.4,True,STEEL,.10)
  cyl(b,'BottleValve',(xx,2.57,-2.1),.035,.16,STEEL)
  handwheel(b,'BottleValveWheel',(xx,2.65,-2.1),'y',.06,BLACK)
  route(b,'BottleBranch'+str(i),[(xx,2.57,-2.1),(xx,2.57,-2.40),(xx,2.76,-2.40)],.018,STEEL)
 for yy in [.85,1.8]:box(b,'BottleRestraint',(4.84,yy,-1.96),(1.25,.07,.04),BLACK)
 route(b,'BottleHeader',[(4.35,2.76,-2.4),(5.31,2.76,-2.4)],.03,STEEL)
 route(b,'RecoveryDelivery',[(3.55,1.9,-1.4),(3.55,2.9,-1.4),(1.15,2.9,-1.4),(1.15,5.06,-1.4),(1.15,5.06,.82),(-.65,5.06,.82),(-.65,5.06,-.01)],.04,STEEL)
 route(b,'RecoveryReturn',[(-.65,3.0,.45),(-.65,3.0,.82),(1.15,3.0,.82),(1.15,.6,.82),(1.15,.6,-2.0),(2.25,.6,-2.0),(2.25,1.55,-2.0),(2.25,1.55,-1.675)],.045,STEEL)
 flange(b,'UpperClosureGasNozzle',(-.65,5.06,-.01),'z',.065,.055,6,STEEL)
 flange(b,'BarrelGasRecoveryNozzle',(-.65,3.0,.45),'z',.09,.055,6,STEEL)
 route(b,'BottleSupply',[(4.35,2.76,-2.4),(4.0,2.76,-2.4),(4.0,1.9,-2.4),(3.55,1.9,-2.4),(3.55,1.9,-1.9)],.025,STEEL)
 for i in range(3):
  xx=3.15+i*.65;box(b,'Accent_Cable_Cabinet',(xx,1.1,.75),(.61,1.65,.45),CAB,.025)
  box(b,'CabinetDoor',(xx,1.1,1.0),(.56,1.55,.025),CAB,.01)
  box(b,'CabinetLatch',(xx+.18,1.1,1.03),(.025,.17,.025),BLACK)
  box(b,'Accent_Status_LED',(xx,1.65,1.03),(.16,.025,.015),led_teal,0)
  for j in range(lod_pick(b,5,3,1)):box(b,'CabinetLouvre',(xx,.48+j*.055,1.025),(.38,.018,.02),BLACK,0)
 gauge(b,'Accent_Instruments_Argon',(3.6,2.2,-.9),'z',.09,stem=.12,m=STEEL)
 oil(b,'Compressor',(3.45,1.35,-1.65))
 rail(b,'RecoveryRear',(1.75,.3,-2.75),(5.6,.3,-2.75))
 rail(b,'FrontRight',(1.2,.28,2.5),(2.0,.28,2.5))
 for xx in [x-.64,x+.64]:box(b,'Accent_Safety_LoadChannel',(xx,.278,1.5),(.035,.01,2.45),safety_yellow,0)


def finish_detail(b):
 # Exposed casting ribs, panel seams, studded inspection covers, maintenance tools.
 if G<3:
  # Smaller real brick courses at sensible metre scale, avoiding giant block UVs.
  for ob in list(b.col.objects):
   if ob.type=='MESH' and any(m==brick for m in ob.data.materials):
    industrial_finishes.concrete_uv(ob)
    for uv in ob.data.uv_layers.active.data:uv.uv*=4.166667
   if ob.type=='MESH' and any(k in ob.name for k in ['Hero_HammerHead','Hero_FourLobeCam','Hero_CastGuideStandard','Helve_IronStrap','Trim_CFrame','DriveTower_Post']):
    for slot in ob.material_slots:
     if slot.material==BLACK:slot.material=iron
  # Forge doors, masonry bond strips and hood flange rows.
  x=-4.35;z=-1.45
  box(b,'ForgeSide_AshDoor',(x-.935,1.10,z),(.06,.65,.64),iron)
  for zz in [z-.24,z+.24]:box(b,'AshDoor_Hinge',(x-.98,1.10,zz),(.06,.4,.07),BLACK)
  for xx in [-5.13,-3.57]:
   box(b,'FurnaceFrontStrap',(xx,1.22,-.60),(.07,1.35,.05),iron)
   for yy in [.62,.92,1.22,1.52,1.82]:bolt(b,'FurnaceStrap',(xx,yy,-.56),'z',.027)
  for i in range(lod_pick(b,14,8,4)):
   xx=-5.22+i*1.74/max(1,lod_pick(b,14,8,4)-1)
   bolt(b,'HoodFlange',(xx,1.97,-.54),'z',.023)
  # Tooling on the bench and a separate stump anvil.
  cyl(b,'AnvilStump',(-1.4,.55,2.1),.23,.58,wood)
  box(b,'BenchAnvil',(-1.4,.92,2.1),(.45,.16,.27),iron)
  for yy in [.35,.72]:ring(b,'StumpBand',(-1.4,yy,2.1),'y',.235,.045,iron)
 if G==1:
  for xx in [-.15,.35]:
   for zz in [-.42,.72]:
    b.beam('HelvePedestal_Web',(xx,.63,zz+.15),(.1,1.62,zz+.15),.075,iron)
  for xx in [-2.43,-1.87]:
   for zz in [-.22,.52]:bolt(b,'AnvilAnchor',(xx,.75,zz),'y',.055)
  for yy in [.46,.62,.78]:
   for xx in [-.6,-.3,0,.3,.6]:bolt(b,'QuenchRivet',(xx,yy,2.438),'z',.025)
  for z0 in [-2.55,-.98]:
   b.beam('DriveTower_Brace',(3,.8,z0),(3,2.5,z0+.40 if z0< -2 else z0-.4),.065,iron)
  # Substantial base on the cam frame, stays below the moving helve.
  for zz in [-.45,.68]:
   box(b,'CamMasonryPier',(1.05,.59,zz),(.62,.68,.45),STONE)
   for yy in [.42,.64,.83]:box(b,'CamPierStoneJoint',(1.05,yy,zz+.23),(.59,.012,.015),iron,0)
 if G==2:
  box(b,'Accent_Cable_DriveControlCabinet',(4.55,1.4,-1.75),(1.45,2.2,.75),cabinet_grey,.035)
  for xx in [4.22,4.88]:
   box(b,'ControlCabinetDoor',(xx,1.4,-1.36),(.65,2.02,.035),cabinet_grey,.01)
   box(b,'ControlLatch',(xx+.2,1.38,-1.32),(.035,.22,.035),BLACK)
   gauge(b,'Accent_Instruments_DriveMeter',(xx,2.1,-1.30),'z',.13,stem=.04,m=STEEL)
   for yy in [.65,.76,.87]:box(b,'ControlVent',(xx,yy,-1.32),(.45,.035,.02),BLACK)
  for xx in [-2.03,-.37]:
   box(b,'StandardMachinedPlate',(xx,1.8,.19),(.30,1.65,.035),STEEL)
   for yy in [1.05,1.55,2.05,2.55]:
    for dx in [-.10,.10]:bolt(b,'GuideAdjuster',(xx+dx,yy,.23),'z',.026)
  # Rear gearbox cover, coupling flanges and black mesh belt guard.
  for xx in [.1,3.0]:
   flange(b,'DriveCoupling',(xx,3.6,-1.95),'x',.15,.12,8,STEEL)
  for zz in [-2.16,-1.74]:
   for xx in [2.45,3.55]:box(b,'DriveGuard_Frame',(xx,2.28,zz),(.045,3.35,.035),iron)
   for yy in [.605,3.955]:box(b,'DriveGuard_Frame',(3,yy,zz),(1.10,.045,.035),iron)
   # Open grille strips with real gaps; no solid plate over whole mechanism.
   if b.lod!='far':
    for j in range(lod_pick(b,19,10,5)):box(b,'DriveGuardSlot',(2.5+j*1.0/(lod_pick(b,19,10,5)-1),2.28,zz),(.018,3.3,.035),BLACK,0)
  for xx in [-2.03,-.37]:
   for zz in [-.52,.22]:
    for sign in [-1,1]:
     b.beam('StandardRaisedFlange',(xx+sign*.29,.76,zz),(xx+sign*.17,4.84,zz),.105,iron)
    for yy in [.83,3.08,4.76]:box(b,'StandardCrossRib',(xx,yy,zz),(.60,.13,.14),iron)
   box(b,'StandardAnchorPlate',(xx,.76,-.15),(.85,.12,.98),iron)
   for dx in [-.30,.30]:
    for zz in [-.51,.21]:bolt(b,'StandardFoundationStud',(xx+dx,.85,zz),'y',.055)
   for yy in [2.8,4.5]:
    box(b,'GuideInspectionPlate',(xx,yy,.24),(.34,.35,.06),BLACK)
    fixings(b,'GuidePlate',(xx,yy,.29),(.34,.35,.1),'z',.027)
  # Above frame is a capped board guide; slot remains open for full travel.
  for xx in [-1.52,-.88]:box(b,'UpperBoardGuide',(xx,4.6,-.15),(.06,1.1,.32),BLACK)
 if G>=3:
  # Hatches and caster details are contrasted dark metal, not blank grey panels.
  for ob in list(b.col.objects):
   if ob.type=='MESH' and any(k in ob.name for k in ['YokeRib','LoadCar_Chassis','Hero_Bed','Hero_Crosshead','ColumnCollar','RetractedPressureWedge']):
    for slot in ob.material_slots:
     if slot.material==BLACK:slot.material=iron
  for i in range(lod_pick(b,6,4,2)):
   xx=3.5+i*.30;box(b,'FinishedForging',(xx,.92,0),(.20,.17,.35),STEEL,.025)
 if G==3:
  for xx in [-1.76,.56]:
   for zz in [-.97,.47]:
    for yy in [.45,4.7]:
     flange(b,'AnchorWasher',(xx,yy,zz),'y',.29,.07,6,STEEL)
  for xx in [-1.8,-1.2,-.6,0,.6]:
   for yy in [4.42,4.9]:bolt(b,'CrownFace',(xx,yy,.91),'z',.045)
  # Prefill and reservoir fluid level indicators with fixed end seats.
  box(b,'OilLevel_Back',(4.35,1.0,-1.06),(.14,.72,.035),iron)
  box(b,'OilLevel_Sight',(4.35,1.0,-1.035),(.045,.59,.02),glass)
  for yy in [.72,1.27]:cyl(b,'SightSeat',(4.35,yy,-1.01),.04,.06,STEEL,'z')
 if G==4:
  for xx in [-1.93,.63]:
   for yy in [1.0,2.2,4.2,5.3]:
    box(b,'YokeBoltedFace',(xx,yy,.45),(.40,.44,.06),iron)
    for dx in [-.11,.11]:
     for dy in [-.13,.13]:bolt(b,'YokeMainStud',(xx+dx,yy+dy,.49),'z',.035)
  for xx in [-1.6,.3]:
   box(b,'ShroudVentBacking',(xx,5.85,.67),(.50,.27,.035),iron)
   batch(b,'ShroudVentLouvres',[((xx,5.75+i*.04,.698),(.44,.018,.018)) for i in range(lod_pick(b,6,4,2))],STEEL)
  box(b,'ShroudServiceHatch',(-.65,6.225,-.35),(1.30,.065,1.1),blue)
  fixings(b,'Hatch',(-.65,6.27,-.35),(1.25,.1,1.05),'y',.035)
  for yy in [2.52,5.04]:bolt_circle(b,'VesselStud',(-.65,yy,-.35),'y',.73,lod_pick(b,24,12,6),.025,.10,BLACK)
  for xx in [-1.93,.63]:
   pipe(b,'SensorConduit',[(xx,1.2,.55),(xx,5.5,.55),(xx,5.5,.38)],.018,cable_black)
   box(b,'SensorBox',(xx,1.2,.55),(.17,.24,.12),CAB)
   box(b,'Accent_Status_Interlock',(xx,1.22,.62),(.07,.025,.01),led_teal,0)
  for xx in [2.,4.3]:
   b.beam('RecoverySkid_Brace',(xx,.55,-2.35),(xx,2.5,-1.05),.045,STEEL)
  # Robot shoulder/gear covers and visible mount studs; attached to RobotArm.
  def robot_detail():
   for p,r in [((-3.35,.95,.82),.25),((-3.65,2.24,.82),.22),((-1.55,2.3,1.60),.16)]:
    flange(b,'RobotGearCover',p,'z',r,.07,8,BLACK)
  moving(b,'RobotArm',(-3.35,.95,.65),robot_detail)
 # Source keeps meaningful material scale for all concrete rather than per-box UV stretch.
 for ob in list(b.col.objects):
  if ob.type=='MESH' and any(m==STONE for m in ob.data.materials):industrial_finishes.concrete_uv(ob)

def build(b):
 {1:g1,2:g2,3:g3,4:g4}[G](b);finish_detail(b)
 if G==1:early_detail(b);legibility_shape(b);early_finishes(b)
 if G==2:g2_detail(b);legibility_shape(b);g2_finishes(b)
 if G==3:g3_detail(b);legibility_shape(b);g3_finishes(b)
 if G==4:g4_detail(b);legibility_shape(b);g4_finishes(b)
 legibility_finishes(b)

if G==1:exec(compile(Path(project,'tools/blender/press_g1_detail.py').read_text(),'press_g1_detail','exec'))

if G==2:exec(compile(Path(project,'tools/blender/press_g2_detail.py').read_text(),'press_g2_detail','exec'))

if G==3:exec(compile(Path(project,'tools/blender/press_g3_detail.py').read_text(),'press_g3_detail','exec'))

if G==4:exec(compile(Path(project,'tools/blender/press_g4_detail.py').read_text(),'press_g4_detail','exec'))

exec(compile(Path(project,'tools/blender/press_legibility.py').read_text(),'press_legibility','exec'))

export_candidate(build,port_markers())
Path(a.output,'press_engineering.json').write_text(json.dumps({'grade':G,'footprint_m':[12,6],'motion':'separate editable assemblies; joints and production animation not authored','mechanisms':{'g1':'single pivot; top cam depresses tail; parallel NS reduction shafts','g2':'board thickness .12; opposing roll gap .12; board4.2; extended upper guides; tup stroke1.2','g3':'die car centre1.92+/- .515, rails clear front guard','g4':'basketOD.49,bore.60; retracted pressure wedges/reaction ring separate from handling lift; robot reach3.6'},'routes':ROUTES,'route_coordinate_scope':'Pre-extension design centre-lines. For G4 only, add G4_CHAMBER_EXTENSION to Y coordinates above3.60m; saved mesh is authoritative.','upper_extensions_m':{'g2_guide':G2_GUIDE_EXTENSION,'g4_chamber':G4_CHAMBER_EXTENSION}},indent=2))
