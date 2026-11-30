"""Detailed G1 electrochemical cell bank, Y-up metres, editable rest pose."""
from pathlib import Path
import sys, math, json
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes
assert SPEC['id']=='electrolyser_g1'
PIVOTS.clear()
import electrolyser_finishes
IRON=iron; STONE=paint('ElectrolyserPaving'); SLATE=paint('ElectrolyserSlate'); wood=paint('ElectrolyserTimber')
for m,n in [(STONE,'ElectrolyserPaving'),(SLATE,'ElectrolyserSlate'),(wood,'ElectrolyserTimber')]:electrolyser_finishes.bind(m,project,n)

def box(b,n,p,s,m=IRON,bevel=.012):return b.box(n,p,s,m,bevel=bevel)
def bolt(b,n,p,axis='z',r=.022,m=IRON):
 if b.lod=='near':b.cyl(n+'_bolt',p,r,.035,m,axis=axis,n=6)
def batch(b,n,items,m):
 verts=[];faces=[];cube=((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))
 for p,s in items:
  k=len(verts);verts.extend((p[0]+x*s[0]/2,p[1]+y*s[1]/2,p[2]+z*s[2]/2) for x in (-1,1) for y in (-1,1) for z in (-1,1));faces.extend(tuple(k+j for j in f) for f in cube)
 return surface(b,n,verts,faces,m,False)
def masonry(b,n,x,z,w,d,top,base=.16):
 box(b,n+'_Mortar',(x,(base+top)/2,z),(w,top-base,d),STONE)
 if b.lod!='far':
  items=[];rows=max(1,round((top-base)/.12));h=(top-base)/rows
  for row in range(rows):
   y=base+(row+.5)*h
   for sign in (-1,1):
    for along,length in [('x',w),('z',d)]:
     start=-length/2;step=.28;offset=-.14 if row%2 else 0
     for j in range(math.ceil(length/step)+2):
      lo=max(start,start+j*step+offset);hi=min(length/2,start+(j+1)*step+offset)
      if hi-lo<.03:continue
      p=(x+(lo+hi)/2,y,z+sign*d/2) if along=='x' else (x+sign*w/2,y,z+(lo+hi)/2)
      s=(hi-lo-.012,h-.012,.035) if along=='x' else (.035,h-.012,hi-lo-.012)
      items.append((p,s))
  batch(b,n+'_BrickCourses',items,brick)
 box(b,n+'_StoneCap',(x,top+.045,z),(w+.09,.09,d+.09),STONE)
def grate(b,n,x0,x1,z0,z1,y=.19):
 box(b,n+'_DarkChannel',((x0+x1)/2,y-.07,(z0+z1)/2),(x1-x0,.10,z1-z0),dark)
 strips=[];alongx=x1-x0>z1-z0;length=(x1-x0 if alongx else z1-z0);N=max(1,math.ceil(length/lod_pick(b,.065,.13,.26)))
 for i in range(N):
  if alongx:strips.append(((x0+(i+.5)*(x1-x0)/N,y,(z0+z1)/2),(.018,.025,z1-z0)))
  else:strips.append((((x0+x1)/2,y,z0+(i+.5)*(z1-z0)/N),(x1-x0,.025,.018)))
 batch(b,n+'_DrainBars',strips,IRON)
 for side in (-1,1):
  if alongx:box(b,n+'_Frame',((x0+x1)/2,y,(z0+z1)/2+side*(z1-z0)/2),(x1-x0,.03,.018))
  else:box(b,n+'_Frame',((x0+x1)/2+side*(x1-x0)/2,y,(z0+z1)/2),(.018,.03,z1-z0))
def insulator(b,n,x,y,z,h=.24):
 b.cyl(n+'_Core',(x,y+h/2,z),.043,h,refractory,n=12)
 for i in range(lod_pick(b,5,3,2)):
  N=lod_pick(b,5,3,2);b.cyl(n+'_CeramicShed',(x,y+(i+.5)*h/N,z),.075,.025,refractory,n=12)
 b.cyl(n+'_BrassTerminal',(x,y+h+.035,z),.035,.07,brass,n=8)
 box(b,n+'_Foot',(x,y-.015,z),(.13,.03,.13))
def dial(b,n,x,y,z,r=.13):
 gauge(b,n,(x,y,z),'z',r,stem=.04,m=brass)
 if b.lod=='near':
  for i in range(11):
   t=math.pi*.15+i*math.pi*1.7/10
   b.beam(n+'_Tick',(x+r*.65*math.sin(t),y+r*.65*math.cos(t),z+.039),(x+r*.78*math.sin(t),y+r*.78*math.cos(t),z+.039),.006,IRON)
def frame(b,n,x,y,z,w=1.18,d=.70,m=IRON):
 for xx in (x-w/2,x+w/2):box(b,n+'_Side',(xx,y,z),(.055,.055,d),m)
 for zz in (z-d/2,z+d/2):box(b,n+'_End',(x,y,zz),(w,.055,.055),m)
def cells(b):
 for row,z in enumerate([-.65,.75]):
  for col,x in enumerate([-1.6,0,1.6]):
   n=f'Hero_Cell_{row}_{col}';masonry(b,n+'_Plinth',x,z,1.35,.9,.34)
   box(b,n+'_Floor',(x,.47,z),(1.25,.10,.8),SLATE)
   for side in (-1,1):
    box(b,n+'_SlateLongWall',(x,.94,z+side*.405),(1.25,.90,.065),SLATE)
    box(b,n+'_SlateEndWall',(x+side*.60,.94,z),(.065,.90,.80),SLATE)
    for yy in (.51,1.34):
     box(b,n+'_TimberRail',(x,yy,z+side*.47),(1.42,.13,.12),wood,.018)
     box(b,n+'_TimberEnd',(x+side*.68,yy,z),(.13,.13,.94),wood,.018)
    for xx in (x-.65,x+.65):
     box(b,n+'_TimberPost',(xx,.94,z+side*.45),(.13,1.03,.14),wood,.018)
     for yy in (.55,1.32):
      box(b,n+'_CastCornerStrap',(xx,yy,z+side*.532),(.18,.18,.026))
      for dx in (-.045,.045):bolt(b,n,(xx+dx,yy,z+side*.55))
    for dx in (-.20,.20):box(b,n+'_SlateJoint',(x+dx,.93,z+side*.441),(.009,.67,.006),dark,0)
   box(b,n+'_PorousDivider',(x,.96,z),(.06,.91,.75),refractory)
   for j in range(lod_pick(b,8,6,4)):
    xx=x-.49+j*.98/(lod_pick(b,8,6,4)-1);box(b,'Internal_'+n+'_Electrode',(xx,.98,z),(.025,.78,.68),IRON)
   for sign in (-1,1):
    box(b,n+'_SplitCover',(x+sign*.315,1.43,z),(.59,.055,.78),IRON)
    box(b,n+'_Gasket',(x+sign*.315,1.399,z),(.60,.014,.79),dark,0)
    for zz in (z-.30,z+.30):
     box(b,n+'_CoverClamp',(x+sign*.55,1.48,zz),(.12,.035,.055),brass);bolt(b,n+'_Clamp',(x+sign*.55,1.51,zz),'y',.017)
   frame(b,n+'_ElectrodeLiftFrame',x,1.50,z)
   for xx in (x-.43,x+.43):
    for zz in (z-.25,z+.25):pipe(b,n+'_LiftEye',[(xx-.045,1.52,zz),(xx-.045,1.60,zz),(xx+.045,1.60,zz),(xx+.045,1.52,zz)],.014,IRON,bend=.025)
   for side in (-1,1):insulator(b,'Accent_Insulator_Cell',x+side*.51,1.49,z+.38,.22)
   entry=z+(.43 if row==0 else -.43)
   pipe(b,n+'_FeedBranch',[(x+.48,.88,0),(x+.48,.88,entry)],.025,IRON)
   pipe(b,n+'_DrawBranch',[(x+.56,.64,entry),(x+.56,.64,.12)],.025,IRON)
def foundation(b):
 box(b,'CatchFloor_Mortar',(0,.075,0),(7.8,.15,5.8),STONE)
 items=[];dx=.34 if b.lod=='near' else .68;dz=.28 if b.lod=='near' else .56
 if b.lod!='far':
  for j in range(math.ceil(5.65/dz)):
   z0=-2.82+j*dz;z1=min(2.82,z0+dz)
   for i in range(math.ceil(7.65/dx)+1):
    x0=max(-3.82,-3.82+i*dx-(dx*.5 if j%2 else 0));x1=min(3.82,-3.82+(i+1)*dx-(dx*.5 if j%2 else 0))
    if x1-x0>.03:items.append((((x0+x1)/2,.16,(z0+z1)/2),(x1-x0-.012,.045,z1-z0-.012)))
  batch(b,'CatchFloor_IndividualPavers',items,STONE)
 for z in (-2.66,2.66):grate(b,'PerimeterDrain',-3.65,3.65,z-.09,z+.09)
 for x in (-3.66,3.66):grate(b,'PerimeterDrain',x-.09,x+.09,-2.55,2.55)
 for x in (-2.44,2.44):grate(b,'CellCatchDrain',x-.075,x+.075,-1.20,1.35)
def electrical(b):
 x,z=-2.80,1.45;masonry(b,'Switchboard_BrickPlinth',x,z,.90,.58,.58)
 box(b,'Switchboard_SlateBack',(x,1.19,z),(.92,1.12,.13),SLATE)
 for xx in (x-.46,x+.46):box(b,'Switchboard_CastEdge',(xx,1.19,z+.045),(.055,1.18,.06))
 for j in range(3):
  xx=x-.30+j*.30;dial(b,'Accent_Dials_Meter',xx,1.46,z+.13,.115)
  for yy in (.83,1.13):
   b.cyl('Accent_Dials_SwitchInsulator',(xx,yy,z+.15),.05,.09,refractory,axis='z',n=12);box(b,'Accent_Dials_BrassSwitchJaw',(xx,yy,z+.21),(.07,.08,.065),brass)
  b.beam('Accent_Dials_KnifeSwitch',(xx,.85,z+.25),(xx,1.10,z+.25),.035,copper)
  b.beam('Switch_OperatingLever',(xx,1.08,z+.25),(xx,1.22,z+.32),.028,IRON)
  b.cyl('Switch_TimberGrip',(xx,1.23,z+.33),.035,.14,wood,axis='x',n=12)
  for y in (.68,1.70):bolt(b,'Switchboard',(xx,y,z+.09))
 for row,zz in enumerate([.02,1.43]):
  for polarity in (-1,1):
   y=1.76+(polarity+1)*.055;zline=zz+polarity*.055
   pipe(b,'Accent_Copper_Bus',[(-2.80,y,zline),(2.15,y,zline)],.018,copper)
   for x in [-2.0,-.8,.8,2.1]:
    sy=y-.31
    insulator(b,'Accent_Insulator_BusSupport',x,sy,zline,.25)
    box(b,'BusSupport_Stand',(x,(.22+sy-.03)/2,zline),(.045,sy-.25,.045));box(b,'BusSupport_Foot',(x,.20,zline),(.18,.04,.14))
   for x in [-1.6,0,1.6]:
    tx=x+polarity*.51;tz=([-.65,.75][row])+.38
    pipe(b,'Accent_Copper_ElectrodeBranch',[(tx,y,zline),(tx,y,tz),(tx,1.745,tz)],.013,copper)
   pipe(b,'Accent_Copper_SwitchFeed',[(-2.8+polarity*.12,1.65,1.45),(-2.8+polarity*.12,1.85,1.45),(-2.8+polarity*.12,1.85,zline),(-2.80,y,zline)],.018,copper)
  for x in [-2.04,2.18]:
   box(b,'BusGuard_Post',(x,1.105,zz+.15),(.032,1.77,.032));box(b,'BusGuard_GroundFoot',(x,.20,zz+.15),(.14,.04,.14))
  b.beam('BusGuard_Rail',(-2.04,1.99,zz+.15),(2.18,1.99,zz+.15),.027,IRON)
def vessel(b,n,x,z,r,y0,y1):
 N=lod_pick(b,32,20,12);verts=[];profile=[(y0,r*.24),(y0+.08,r*.72),(y0+.16,r),(y1-.16,r),(y1-.08,r*.72),(y1,r*.24)]
 for y,rr in profile:verts.extend((x+rr*math.cos(i*math.tau/N),y,z+rr*math.sin(i*math.tau/N)) for i in range(N))
 faces=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(len(profile)-1) for i in range(N)];faces.extend([tuple(range(N-1,-1,-1)),tuple((len(profile)-1)*N+i for i in range(N))]);surface(b,n+'_Body',verts,faces,IRON,True)
 for y in (y0+.22,y1-.22):flange(b,n+'_Flange',(x,y,z),'y',r+.04,.045,8,IRON)
 for y in (1.65,2.8,3.95):
  annulus(b,n+'_Clamp',(x,y,z),'y',r-.002,r+.025,.045,IRON,n=N);box(b,n+'_Bracket',(x,y,z-.26),(.14,.075,.35))
def process(b):
 for x in (-3.65,-2.15):
  for z in (-2.40,-1.30):
   box(b,'Tower_StoneFoot',(x,.26,z),(.35,.20,.35),STONE);i_beam(b,'Tower_Column',(x,.36,z),(x,5.05,z),.15,.12,IRON);box(b,'Tower_AnchorPlate',(x,.38,z),(.28,.045,.28))
   for dx in (-.09,.09):
    for dz in (-.09,.09):bolt(b,'Tower_Anchor',(x+dx,.425,z+dz),'y')
 for y in (.55,1.65,2.8,3.95,5.05):
  for z in (-2.40,-1.30):i_beam(b,'Tower_Crossmember',(-3.65,y,z),(-2.15,y,z),.12,.08,IRON)
  for x in (-3.65,-2.15):b.beam('Tower_SideTie',(x,y,-2.40),(x,y,-1.30),.08,IRON)
  for x in (-3.65,-2.15):
   for z in (-2.45,-1.25):
    box(b,'Tower_JointFishplate',(x,y,z),(.22,.23,.028))
    for dx in (-.065,.065):
     for dy in (-.065,.065):bolt(b,'Tower_Rivet',(x+dx,y+dy,z),r=.018)
 for i,(lo,hi) in enumerate(zip([.55,1.65,2.8,3.95],[1.65,2.8,3.95,5.05])):
  b.beam('Tower_BackDiagonal',(-3.65 if i%2 else -2.15,lo,-2.40),(-2.15 if i%2 else -3.65,hi,-2.40),.08,IRON)
  b.beam('Tower_SideDiagonal',(-3.65,lo,-2.40),(-3.65,hi,-1.30),.07,IRON)
 for i,x in enumerate([-3.28,-2.55]):
  z=-1.94;top=5.30-i*.12;hy=2.18+i*.22;hz=-1.45-i*.27
  vessel(b,f'GasCircuit{i}_Conditioner',x,z,.22,.64,4.90-i*.12)
  pipe(b,f'GasCircuit{i}_TopReturn',[(x,4.86-i*.12,z),(x,top,z),(x,top,-1.48),(x,hy,-1.48),(x,hy,hz)],.065,IRON,bend=.22)
  pipe(b,f'GasCircuit{i}_Header',[(x,hy,hz),(2.03,hy,hz)],.065,IRON)
  for xx in (-1.05,1.96):
   box(b,'GasHeader_GroundFoot',(xx,.235,hz),(.28,.11,.28),STONE)
   i_beam(b,'GasHeader_GroundedStand',(xx,.29,hz),(xx,hy-.08,hz),.09,.07,IRON)
   box(b,'GasHeader_SaddleSeat',(xx,hy-.073,hz),(.18,.055,.18))
   annulus(b,'GasHeader_SaddleClamp',(xx,hy,hz),'x',.065,.081,.055,IRON,n=20)
  for xx in (-1.9,.6):flange(b,'GasHeader_BoltedUnion',(xx,hy,hz),'x',.095,.035,6,IRON)
  for row,zz in enumerate([-.65,.75]):
   for col,cx in enumerate([-1.6,0,1.6]):
    xx=cx+(-.31 if i==0 else .31)
    pipe(b,f'GasCircuit{i}_Cell{row}{col}_Pickup',[(xx,1.47,zz-.28),(xx,hy,zz-.28),(xx,hy,hz)],.024,IRON,bend=.10)
    flange(b,'CellGas_Union',(xx,1.63,zz-.28),'y',.045,.025,0,brass)
  ex=-1.6+(-.31 if i==0 else .31)
  pipe(b,f'GasCircuit{i}_Condensate',[(x,.70,z),(x,.55,z),(ex,.55,z),(ex,.55,-.93),(ex,.95,-.93),(ex,.95,-.88)],.022,IRON)
  p=port_back('gas_area__'+('hydrogen_out' if i==0 else 'anode_gas_out'))
  pipe(b,f'GasCircuit{i}_Export',[(x,1.25,z-.20),(x,1.25,-2.72-i*.10),(p[0],1.25,-2.72-i*.10),p],.035,IRON)
  valve(b,f'GasCircuit{i}_Isolator',(x,1.25,-2.58),'z',.042,wheel_r=.095,m=brass)
 for side,x in [('Feed',-3.02),('Draw',3.05)]:
  top=.74 if side=='Feed' else .43;masonry(b,side+'_BrickBase',x,0,.74,.74,top);cy=1.03 if side=='Feed' else .70
  box(b,side+'_ReceiverFloor',(x,cy-.18,0),(.70,.07,.65))
  for s in (-1,1):
   box(b,side+'_ReceiverWall',(x+s*.35,cy,0),(.045,.37,.70));box(b,side+'_ReceiverWall',(x,cy,s*.35),(.70,.37,.045))
  box(b,side+'_ClosedLid',(x,cy+.20,0),(.75,.035,.75))
  for xx in (x-.26,x+.26):
   for zz in (-.26,.26):bolt(b,side+'_Lid',(xx,cy+.23,zz),'y')
  pipe(b,side+'_LidHandle',[(x-.12,cy+.23,0),(x-.12,cy+.31,0),(x+.12,cy+.31,0),(x+.12,cy+.23,0)],.018,IRON,bend=.04)
 pipe(b,'Liquid_WestInlet',[port_back('brine_in'),(-3.39,1.05,0)],.08,IRON);valve(b,'Liquid_FeedValve',(-3.58,1.05,0),'x',.08,wheel_r=.12,m=brass)
 pipe(b,'Liquid_FeedHeader',[(-2.67,1.0,0),(-2.50,1.0,0),(-2.50,.88,0),(2.08,.88,0)],.045,IRON)
 pipe(b,'Liquid_DrawHeader',[(-2.06,.64,.12),(2.72,.64,.12)],.05,IRON)
 pipe(b,'Liquid_EastOutlet',[(3.40,.65,0),port_back('liquor_out')],.08,IRON);valve(b,'Liquid_DrawValve',(3.59,.65,0),'x',.075,wheel_r=.11,m=brass)
 for x in [-1.9,0,1.9]:
  for zz,yy in [(0,.88),(.12,.64)]:box(b,'LiquidHeader_GroundFoot',(x,.22,zz),(.20,.10,.20),STONE);b.beam('LiquidHeader_Stand',(x,.27,zz),(x,yy,zz),.04,IRON)
def chain(b,n,p,q):
 p=Vector(p);q=Vector(q);L=(q-p).length;axis=(q-p).normalized();u=axis.cross(Vector((0,0,1)))
 if u.length<.1:u=axis.cross(Vector((1,0,0)))
 u.normalize();v=axis.cross(u).normalized()
 if b.lod!='near':pipe(b,n,[p,q],.013,IRON);return
 N=max(2,round(L/.052))
 for i in range(N):
  c=p+(q-p)*(i+.5)/N;side=u if i%2==0 else v
  pts=[tuple(c+axis*math.cos(t*math.tau/12)*.038+side*math.sin(t*math.tau/12)*.023) for t in range(13)]
  lean_tube(b,n+'_Link',pts,.006,5,IRON)
def hoist(b):
 z=.75
 for x in (-2.42,2.42):
  box(b,'Gantry_StoneFoot',(x,.27,z),(.40,.20,.45),STONE);i_beam(b,'Gantry_Column',(x,.37,z),(x,3.05,z),.17,.14,IRON);box(b,'Gantry_BasePlate',(x,.38,z),(.34,.045,.34))
  for xx in (x-.10,x+.10):
   for zz in (z-.1,z+.1):bolt(b,'Gantry_Anchor',(xx,.42,zz),'y')
  for side in (-1,1):
   box(b,'Gantry_JointPlate',(x,2.93,z+side*.10),(.26,.32,.035))
   for yy in (2.83,3.03):bolt(b,'Gantry_Joint',(x,yy,z+side*.125))
  b.beam('Gantry_Knee',(x,2.65,z),(x+(.35 if x<0 else -.35),3.04,z),.075,IRON)
 i_beam(b,'Gantry_OverheadIBeam',(-2.55,3.10,z),(2.55,3.10,z),.22,.20,IRON)
 for x in (-2.50,2.50):box(b,'Gantry_EndStop',(x,3.12,z),(.07,.33,.28))
 def lift():
  for zz in (z-.15,z+.15):
   box(b,'ManualLift_TrolleyCheek',(0,2.94,zz),(.40,.27,.035))
   for xx in (-.13,.13):b.cyl('ManualLift_TrolleyWheel',(xx,3.04,zz),.07,.055,IRON,axis='z',n=16)
  b.cyl('ManualLift_ChainBlock',(0,2.71,z),.14,.17,IRON,axis='z',n=24)
  annulus(b,'ManualLift_BrassGearRim',(0,2.71,z+.09),'z',.10,.135,.026,brass,n=24);b.cyl('ManualLift_Hub',(0,2.71,z+.11),.05,.05,brass,axis='z',n=12)
  chain(b,'ManualLift_LoadChain',(0,2.65,z),(0,1.97,z))
  pipe(b,'ManualLift_Hook',[(0,2.00,z),(.04,1.94,z),(.03,1.85,z),(-.055,1.83,z),(-.10,1.90,z)],.021,IRON,bend=.05)
  for xx in (-.43,.43):
   for zz in (z-.25,z+.25):chain(b,'ManualLift_Sling',(-.04,1.87,z),(xx,1.60,zz))
  chain(b,'ManualLift_HandChain',(.16,2.72,z+.16),(.16,1.65,z+.16));chain(b,'ManualLift_HandChain',(.23,1.65,z+.16),(.23,2.72,z+.16))
  pipe(b,'ManualLift_ChainBottom',[(.16,1.65,z+.16),(.16,1.61,z+.16),(.23,1.61,z+.16),(.23,1.65,z+.16)],.012,IRON,bend=.025)
 moving(b,'ManualElectrodeLift',(0,2.71,z),lift)
 for x in (-1.25,-.45):
  z=1.68
  for xx in (x-.26,x+.26):
   for zz in (z-.22,z+.22):box(b,'SpareRack_TimberLeg',(xx,.48,zz),(.08,.60,.08),wood)
  for yy in (.27,.76):frame(b,'SpareRack_IronFrame',x,yy,z,.60,.54)
  for j in range(lod_pick(b,5,4,3)):
   xx=x-.20+j*.1;box(b,'SpareRack_DryElectrode',(xx,.65,z),(.035,.74,.37),SLATE);b.beam('SpareRack_LiftBar',(xx,.99,z-.23),(xx,.99,z+.23),.032,copper)
 for xx in (.35,.65):
  for zz in (1.58,1.88):box(b,'ServiceStool_Leg',(xx,.35,zz),(.07,.38,.07),wood)
 box(b,'ServiceStool_Seat',(.5,.57,1.73),(.48,.07,.46),wood)
def build(b):
 foundation(b);cells(b);electrical(b);process(b);hoist(b)
 for ob in b.col.objects:
  if ob.type=='MESH' and ob.data.uv_layers.active and any(m==STONE for m in ob.data.materials):industrial_finishes.concrete_uv(ob)

export_candidate(build,port_markers())
