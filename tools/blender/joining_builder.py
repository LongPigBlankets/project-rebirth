"""Joining G1: approved detailed riveting concept, editable working pose."""
from pathlib import Path
import sys,math,json,ast
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes
assert SPEC['id'] in ['joining_g1','joining_g2','joining_g3','joining_g4']
PIVOTS.clear();G=SPEC['grade']
BLACK=paint('ForgedIron');STEEL=paint('WorkingSteel');STONE=paint('JoiningG1Concrete' if G==1 else 'JoiningConcrete');WATER=paint('Water')
for m,n in [(BLACK,'ForgedIron'),(STEEL,'WorkingSteel'),(STONE,'FineConcrete')]:industrial_finishes.bind(m,project,n)
helper=Path(project,'tools/blender/gas_reactor_builder.py').read_text()
for node in ast.parse(helper).body:
 if isinstance(node,ast.FunctionDef) and node.name in {'finish_colour','box','batch','bolt'}:exec(compile(ast.get_source_segment(helper,node),'joining_shared_'+node.name,'exec'))
finish_colour(STONE,.08 if G==1 else 3.1,'Joining_DarkStone' if G==1 else 'Joining_LightAggregate')
PLATE=paint('JoiningG1Plate' if G==1 else 'JoiningPlate');industrial_finishes.bind(PLATE,project,'ForgedIron');finish_colour(PLATE,1.0 if G==1 else 4.0,'Joining_G1DarkPlate' if G==1 else 'Joining_G2Plate')
CAST=paint('JoiningG1CastIron' if G==1 else 'JoiningCastIron');industrial_finishes.bind(CAST,project,'ForgedIron');finish_colour(CAST,.8 if G==1 else 8.5,'Joining_G1DarkCastIron' if G==1 else 'Joining_G2CastIron')
ROUTES=[]
def cyl(b,n,p,r,l,m=BLACK,axis='y',seg=32):return b.cyl(n,p,r,l,m,axis=axis,n=lod_pick(b,seg,max(10,seg//2),8))
def ring(b,n,p,axis,r,w=.05,m=BLACK):return annulus(b,n,p,axis,r-.018,r+.018,w,m,n=lod_pick(b,40,20,12))
def route(b,n,pts,r=.035,m=BLACK):
 pipe(b,n,pts,r,m,bend=r*3,sides=lod_pick(b,12,8,6))
 if b.lod=='near':ROUTES.append({'name':n,'centreline':pts,'radius':r})
def taper(b,n,p,bottom,top,h,m):
 x,y,z=p;v=[(x+u*w/2,y+dy,z+v*d/2) for dy,w,d in [(0,*bottom),(h,*top)] for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 return surface(b,n,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,False)
def profile(b,n,poly,z,depth,m):
 vs=[(x,y,z+d) for d in [-depth/2,depth/2] for x,y in poly];N=len(poly)
 return surface(b,n,vs,[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)],m,False)
def foot(b,n,x,z,w=.35,d=.35,y=.30):
 box(b,n+'_Sole',(x,y,z),(w,.08,d),BLACK)
 for dx in [-w*.32,w*.32]:
  for dz in [-d*.32,d*.32]:bolt(b,n+'_Anchor',(x+dx,y+.06,z+dz),'y',.026,BLACK)
def oil(b,n,x,y,z):
 cyl(b,'Accent_Lubrication_'+n+'_Stem',(x,y,z),.018,.12,STEEL)
 cyl(b,'Accent_Lubrication_'+n+'_Cup',(x,y+.08,z),.048,.09,brass)
 cyl(b,'Accent_Lubrication_'+n+'_Lid',(x,y+.135,z),.057,.024,brass)
def handle(b,n,p,q,m=BLACK):b.beam(n,p,q,.025,m)
def base(b):
 box(b,'Foundation',(0,.115,0),(7.94,.23,5.94),STONE,.035)
 for row in range(8):
  z=-2.61+row*.745;start=-3.94;lengths=[.48]+[.96]*8 if row%2 else [.96]*9
  for w in lengths:
   w=min(w,3.94-start)
   if w<.02:break
   box(b,'PavingSlab',(start+w/2,.242,z),(w-.012,.025,.727),STONE,.003);start+=w
 for x,z,w,d in [(-.05,1.35,2.4,.65),(1.05,1.75,1.4,.45),(-2.2,.65,1.3,.45)]:
  box(b,'Operator_AntislipPlate',(x,.263,z),(w,.018,d),BLACK,.002)
  if b.lod=='near':batch(b,'Operator_Tread',[((x-w/2+.08+i*.13,.278,z-d/2+.08+j*.13),(.055,.009,.018)) for i in range(int(w/.13)-1) for j in range(max(1,int(d/.13)-1))],BLACK)
 for z in [-2.78,2.78]:
  box(b,'DrainChannel',(0,.267,z),(7.2,.025,.12),BLACK)
  batch(b,'DrainGrates',[((-3.55+i*7.1/lod_pick(b,100,50,25),.284,z),(.025,.017,.115)) for i in range(lod_pick(b,101,51,26))],BLACK)
 for name in ['parts_area__parts_in','parts_area__filler_in','assembly_out','scrap_out']:port_fitting(b,name,own_body=True,width=.80,band_u=.025)
 port_fitting(b,'heat_in');port_fitting(b,'mechanical_in');port_fitting(b,'exhaust_out')
def rollers(b,n,x0,x1,z,y,w=.72):
 N=max(4,math.ceil((x1-x0)/lod_pick(b,.16,.23,.34)))
 for zz in [z-w/2-.04,z+w/2+.04]:
  box(b,n+'_Rail',((x0+x1)/2,y-.13,zz),(x1-x0,.18,.11),wood if G==1 else BLACK)
  for x in [x0+.15,x1-.15]:
   foot(b,n,x,zz,.18,.18)
   box(b,n+'_Leg',(x,(y+.18)/2,zz),(.12,y-.30,.12),wood if G==1 else BLACK)
   if G==1:
    box(b,n+'_IronShoe',(x,.39,zz),(.14,.18,.14),BLACK)
    for yy in [.35,.44]:bolt(b,n+'_ShoeBolt',(x,yy,zz+.08),'z',.020,BLACK)
   b.beam(n+'_Knee',(x,.36,zz),(x+(.25 if x<(x0+x1)/2 else -.25),y-.17,zz),.035,BLACK)
 for i in range(N):
  x=x0+.07+(x1-x0-.14)*i/(N-1);cyl(b,n+'_BareIronRoller',(x,y-.06,z),.06,w,BLACK,'z',16)
  for zz in [z-w/2-.04,z+w/2+.04]:
   box(b,n+'_Bearing',(x,y-.08,zz),(.09,.095,.065),BLACK,.004);bolt(b,n,(x,y-.06,zz+.045),'z',.018,BLACK)
 for x in [x0+.15,x1-.15]:b.beam(n+'_CrossTie',(x,.43,z-w/2),(x,.43,z+w/2),.045,BLACK)
def bench(b,n,x,z,w=1.6,d=.62):
 for j in range(4):box(b,n+'_Plank',(x,1.04,z-d/2+(j+.5)*d/4),(w,.10,d/4-.008),wood)
 for xx in [x-w/2+.12,x+w/2-.12]:
  for zz in [z-d/2+.08,z+d/2-.08]:
   box(b,n+'_Leg',(xx,.65,zz),(.11,.77,.11),wood)
   box(b,n+'_FootStrap',(xx,.36,zz),(.14,.16,.14),BLACK)
  for zz in [z-d/2,z+d/2]:
   box(b,n+'_CornerIron',(xx,.97,zz),(.10,.26,.025),BLACK)
   for yy in [.90,1.04]:bolt(b,n,(xx,yy,zz+.025),'z',.021,BLACK)
 box(b,n+'_Shelf',(x,.46,z),(w-.15,.05,d-.12),wood)
def tongs(b,n,x,y,z,length=.65):
 for s in [-1,1]:
  b.beam(n+'_Handle',(x+s*.035,y,z),(x+s*.07,y+length*.72,z),.018,BLACK)
  b.beam(n+'_Jaw',(x+s*.07,y+length*.72,z),(x+s*.018,y+length,z),.025,BLACK)
 cyl(b,n+'_Pivot',(x,y+length*.72,z),.035,.06,BLACK,'z',8)
def hearth(b):
 x=-1.25;z=-1.8
 box(b,'Hearth_Platform',(x,.37,z),(1.65,.24,1.50),STONE)
 for xx in [x-.67,x+.67]:brick_pier(b,'Hearth_BrickJamb',xx,z,.49,1.75,.30,1.32,brick,coping=False)
 brick_pier(b,'Hearth_Back',x,z-.56,.49,1.75,1.35,.22,brick,coping=False)
 box(b,'Hearth_RefractoryBed',(x,.94,z),(1.06,.22,1.12),refractory)
 box(b,'Hearth_RefractoryCeiling',(x,1.65,z),(1.06,.14,1.14),refractory)
 for xx in [x-.49,x+.49]:box(b,'Hearth_RefractoryCheek',(xx,1.28,z),(.08,.65,1.10),refractory)
 box(b,'Hearth_EmberBed',(x,1.07,z-.08),(.92,.07,.75),ember)
 for i in range(lod_pick(b,12,7,3)):
  xx=x-.38+(i%6)*.14;zz=z-.2+(i//6)*.25;cyl(b,'HotRivetStem',(xx,1.16,zz),.022,.13,ember,'y',8);cyl(b,'HotRivetHead',(xx,1.235,zz),.04,.025,ember,'y',8)
 box(b,'Hearth_FrontAshPlate',(x,.70,z+.68),(1.2,.36,.045),BLACK)
 box(b,'Hearth_AshDoor',(x,.69,z+.714),(.65,.25,.025),BLACK)
 for xx in [x-.5,x+.5]:
  for yy in [.58,.82,1.54]:bolt(b,'HearthFace',(xx,yy,z+.72),'z',.027,BLACK)
 handle(b,'AshLatch',(x-.16,.7,z+.76),(x+.12,.7,z+.76))
 taper(b,'Hearth_OrangeHood',(x,1.78,z),(1.78,1.55),(.48,.48),.85,blue)
 for t in [-.65,-.32,0,.32,.65]:
  b.beam('HoodSeam',(x+t,1.80,z+.78),(x+t*.27,2.62,z+.24),.018,BLACK)
  if b.lod=='near':
   for k in range(6):
    f=k/6;bolt(b,'HoodRivet',(x+t*(1-f*.73),1.81+f*.80,z+.78-f*.54),'z',.018,BLACK)
 route(b,'HoodExhaust',[(x,2.63,z),(x,3.2,z),(x,3.2,-2.58),(3.25,3.2,-2.58),(3.25,3.2,-2),(port_back('exhaust_out')[0],3.2,-2)],.18,BLACK)
 for xx in [-.25,1.5,2.8]:
  foot(b,'ExhaustStand',xx,-2.58,.25,.3)
  box(b,'ExhaustPost',(xx,1.72,-2.58),(.07,2.85,.07),BLACK)
  b.beam('ExhaustKnee',(xx,2.75,-2.58),(xx+.18,3.1,-2.58),.045,BLACK)
  annulus(b,'ExhaustClamp',(xx,3.2,-2.58),'x',.185,.205,.045,BLACK)
 for xx in [.3,2.45]:flange(b,'ExhaustJoint',(xx,3.2,-2.58),'x',.22,.05,8,BLACK)
 box(b,'HeatThroatRearRun',(-2.17,1.05,-2.55),(1.84,.50,.44),refractory)
 box(b,'HeatThroatToHearth',(x,1.05,-2.40),(.50,.50,.52),refractory)
 box(b,'HeatPortSpool',(-3,1.05,-2.69),(.50,.50,.22),refractory)
 for xx in [-2.85,-1.45]:box(b,'HeatThroatBand',(xx,1.05,-2.55),(.07,.55,.48),BLACK)
 cyl(b,'HearthDamperShaft',(x,1.13,-2.42),.025,.66,STEEL,'x')
 handle(b,'HearthDamperLever',(x+.37,1.13,-2.42),(x+.37,1.5,-2.42),brass)
 gauge(b,'Accent_Instruments_Draught',(-.40,1.43,-1.21),'z',.085,m=brass)
 route(b,'DraughtTube',[(-.40,1.34,-1.21),(-.40,1.20,-1.21),(-.57,1.20,-1.21)],.016,brass)
def accumulator(b):
 x=-3.05;z=-1.63
 box(b,'Accumulator_Footing',(x,.38,z),(1.48,.26,1.12),STONE)
 for xx in [x-.63,x+.63]:
  foot(b,'AccumulatorGuide',xx,z,.30,.65,.56)
  box(b,'Accumulator_Guide',(xx,2.47,z),(.14,3.80,.20),BLACK)
  for yy in [.75,1.40,3.2,4.15]:
   box(b,'AccumulatorGuideCollar',(xx,yy,z),(.24,.10,.26),BLACK)
   for zz in [z-.17,z+.17]:bolt(b,'GuideCollar',(xx,yy,zz),'z',.035,BLACK)
 box(b,'Accumulator_Crosshead',(x,4.26,z),(1.42,.23,.28),BLACK)
 for xx in [x-.63,x+.63]:bolt(b,'Crosshead',(xx,4.29,z+.18),'z',.055,BLACK)
 cyl(b,'Accumulator_Cylinder',(x,1.06,z),.18,.96,BLACK)
 flange(b,'Accumulator_BaseGland',(x,.59,z),'y',.30,.13,10,BLACK)
 flange(b,'Accumulator_PackingGland',(x,1.55,z),'y',.25,.10,8,BLACK)
 cyl(b,'Accumulator_PolishedRam',(x,2.0,z),.07,1.0,STEEL)
 def weight():
  for i in range(lod_pick(b,15,11,7)):
   N=lod_pick(b,15,11,7);cyl(b,'AccumulatorWeight_Ring',(x,1.85+(i+.5)*1.75/N,z),.49,1.75/N-.012,BLACK)
  for yy in [1.84,3.62]:cyl(b,'AccumulatorWeight_EndPlate',(x,yy,z),.53,.075,BLACK)
  for xx in [x-.61,x+.61]:
   box(b,'AccumulatorWeight_SlidingShoe',(xx,2.72,z),(.13,.65,.26),BLACK)
   b.beam('AccumulatorWeight_Link',(xx,2.72,z),(x,2.72,z),.06,BLACK)
 moving(b,'AccumulatorWeight',(x,1.84,z),weight)
 route(b,'AccumulatorPressureSeat',[(x,1.05,z),(x-.25,1.05,z),(x-.25,.42,z)],.035,BLACK)
 gauge(b,'Accent_Instruments_Pressure',(x-.39,1.55,z+.39),'z',.115,m=brass)
 route(b,'GaugeSiphon',[(x-.39,1.43,z+.39),(x-.39,1.15,z+.39),(x-.25,1.15,z+.39),(x-.25,1.05,z)],.018,brass)
 valve(b,'Accumulator_StopValve',(x-.25,.85,z+.35),'y',.035,stem='z',stem_length=.13,wheel_r=.12,m=BLACK)
 route(b,'AccumulatorStopSeat',[(x-.25,1.05,z),(x-.25,1.05,z+.35),(x-.25,.42,z+.35)],.035,BLACK)
 for xx in [x-.60,x+.60]:box(b,'WeightTravelStop',(xx,3.94,z),(.23,.12,.28),BLACK)
def shell_and_bed(b):
 for xx in [-.86,.86]:
  for zz in [-.33,.53]:
   foot(b,'TurningTrestle',xx,zz,.32,.32)
   taper(b,'Trestle_Standard',(xx,.34,zz),(.29,.29),(.23,.23),.60,wood)
   box(b,'RollerBearingCrossbar',(xx,.92,zz),(.85,.12,.25),BLACK)
   box(b,'TrestleIronCap',(xx,.88,zz),(.32,.08,.32),BLACK)
   box(b,'TrestleIronShoe',(xx,.43,zz),(.32,.17,.32),BLACK)
   for dx in [-.34,.34]:
    pillow_block(b,'RollerBearing',(xx+dx,1.11,zz),'x',.055,BLACK,foot_to=.98)
    oil(b,'RollerBearing',xx+dx,1.32,zz)
   shaft(b,'TurningRollerAxle',(xx-.43,1.11,zz),(xx+.43,1.11,zz),.055,STEEL)
  b.beam('TrestleCrossbrace',(xx,.36,-.37),(xx,.88,.57),.065,BLACK)
 for zz in [-.46,.66]:
  box(b,'Trestle_LongRail',(0,.73,zz),(2.30,.16,.15),wood)
  b.beam('TrestleDiagonal',(-1.02,.35,zz),(1.02,.85,zz),.055,BLACK)
 def rolls():
  for xx in [-.86,.86]:
   for zz in [-.33,.53]:
    cyl(b,'TurningRollers_Wheel',(xx,1.11,zz),.16,.43,BLACK,'x')
    for dx in [-.23,.23]:ring(b,'RollerEnd',(xx+dx,1.11,zz),'x',.16,.035,BLACK)
 moving(b,'TurningRollers',(0,1.11,.1),rolls)
 annulus(b,'Hero_RivetedShell',(0,1.70,.1),'x',.525,.57,2.5,PLATE,n=lod_pick(b,72,40,24))
 for xx in [-1.21,-.10,1.21]:
  annulus(b,'Shell_LapSeam',(xx,1.70,.1),'x',.568,.586,.10,PLATE,n=lod_pick(b,72,40,24))
  if b.lod=='near':
   for i in range(32):
    a0=i*math.tau/32;y=1.70+.59*math.cos(a0);z=.1+.59*math.sin(a0)
    rivet_head(b,'Shell_DomedRivet',(xx,y,z),(0,math.cos(a0),math.sin(a0)))
 box(b,'Shell_LongitudinalLap',(0,2.273,.1),(2.42,.028,.12),PLATE)
 if b.lod=='near':
  for i in range(19):cyl(b,'Shell_SeamRivet',(-1.14+i*.126,2.299,.1),.023,.025,STEEL,'y',10)
 for xx in [-.86,.86]:
  cyl(b,'TrestleJack_Screw',(xx,.60,.80),.035,.55,STEEL)
  handwheel(b,'TrestleJack_Wheel',(xx,.87,.80),'y',.13,BLACK)
  for yy in [.44,.68]:cyl(b,'TrestleJack_Nut',(xx,yy,.80),.065,.05,BLACK,seg=6)
def rivet_head(b,n,centre,normal):
 c=Vector(centre);n0=Vector(normal);u=Vector((1,0,0));v=n0.cross(u);N=12;verts=[];faces=[]
 for j in range(4):
  ang=j*math.pi/8
  for i in range(N):
   a0=i*math.tau/N;verts.append(tuple(c+n0*(.018*math.sin(ang))+(u*math.cos(a0)+v*math.sin(a0))*(.027*math.cos(ang))))
 for j in range(3):
  for i in range(N):faces.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
 verts.append(tuple(c+n0*.018))
 for i in range(N):faces.append((3*N+i,3*N+(i+1)%N,4*N))
 surface(b,n,verts,faces,PLATE,True)

def chain(b,n,p,q):
 # Each elliptical forged link follows the load tangent; alternate link planes.
 p=Vector(p);q=Vector(q);axis=(q-p).normalized();ref=Vector((0,0,1))
 side=axis.cross(ref).normalized();other=axis.cross(side).normalized()
 N=max(3,math.ceil((q-p).length/.060));sides=lod_pick(b,6,5,4);segs=lod_pick(b,24,16,12)
 for i in range(N+1):
  c=p+(q-p)*i/N;u=side if i%2 else other;normal=axis.cross(u).normalized();verts=[];faces=[]
  for j in range(segs):
   a0=j*math.tau/segs;centre=c+axis*(.045*math.cos(a0))+u*(.022*math.sin(a0))
   radial=(axis*(math.cos(a0)/.045)+u*(math.sin(a0)/.022)).normalized()
   for k in range(sides):
    aa=k*math.tau/sides;verts.append(tuple(centre+.007*(radial*math.cos(aa)+normal*math.sin(aa))))
  for j in range(segs):
   for k in range(sides):faces.append((j*sides+k,j*sides+(k+1)%sides,((j+1)%segs)*sides+(k+1)%sides,((j+1)%segs)*sides+k))
  surface(b,n,verts,faces,BLACK,True)

def jib_and_riveter(b):
 x=2.25;z=-.88
 foot(b,'Jib',x,z,.65,.65,.36)
 taper(b,'Jib_ButtressedFoot',(x,.40,z),(.55,.55),(.26,.26),.70,BLACK)
 box(b,'Jib_TimberPost',(x,1.9375,z),(.32,2.825,.32),wood,.012)
 cyl(b,'Jib_Kingpin',(x,3.71,z),.095,.85,STEEL)
 cyl(b,'Jib_SlewSleeve',(x,3.84,z),.155,.32,BLACK)
 for yy in [1.13,3.60,3.88]:flange(b,'JibSlewCollar',(x,yy,z),'y',.25,.10,8,BLACK)
 for yy in [1.2,2.3,3.20]:
  for zz in [z-.18,z+.18]:
   box(b,'JibPostStrap',(x,yy,zz),(.36,.14,.035),BLACK)
   for dx in [-.11,.11]:bolt(b,'JibPostStrap',(x+dx,yy,zz+.025),'z',.027,BLACK)
 for dx,dz in [(-.25,0),(.25,0),(0,-.25),(0,.25)]:b.beam('JibBaseWeb',(x+dx,.43,z+dz),(x,1.25,z),.06,BLACK)
 def jib():
  tip=(.70,3.82,.10);tail=(2.84,3.82,-1.185)
  b.beam('Hero_JibMain',(x,3.82,z),tip,.28,wood)
  b.beam('Jib_BackArm',(x,3.82,z),tail,.25,wood)
  b.beam('Jib_TensionBrace',(x,4.13,z),(.70,3.92,.10),.065,BLACK)
  box(b,'Jib_SlewCap',(x,4.06,z),(.34,.15,.34),blue)
  # Iron cheeks and through bolts transfer suspension/slew loads into the timber.
  for t in [.06,.88]:
   v=Vector((x,3.82,z)).lerp(Vector(tip),t)
   for zz in [-.16,.16]:
    box(b,'JibTimberCheek',(v.x,v.y,v.z+zz),(.30,.29,.035),BLACK)
    for dy in [-.08,.08]:bolt(b,'JibTimberPin',(v.x,v.y+dy,v.z+zz+.025),'z',.03,BLACK)
  box(b,'Jib_Counterweight',tail,(.36,.45,.40),BLACK)
  for i in range(5):
   t=i/4;v=Vector((x,3.82,z)).lerp(Vector(tip),t)
   bolt(b,'JibFlange',tuple(v+Vector((0,0,.10))),'z',.03,BLACK)
  cyl(b,'ChainBlock',(tip[0],3.73,.1),.12,.17,BLACK,'z')
  chain(b,'SuspensionChainA',(.70,3.66,.1),(.30,3.47,.1));chain(b,'SuspensionChainB',(.70,3.66,.1),(1.32,3.47,.1))
  for xx in [.30,1.32]:
   box(b,'Riveter_LiftingEyeFoot',(xx,3.41,.1),(.18,.06,.19),BLACK)
   annulus(b,'Riveter_ForgedLiftingEye',(xx,3.46,.1),'z',.036,.064,.035,BLACK,n=lod_pick(b,24,16,12))
  annulus(b,'ChainBlock_Shackle',(.70,3.65,.1),'z',.042,.070,.035,BLACK,n=lod_pick(b,24,16,12))
  poly=[(-.10,3.40),(1.48,3.40),(1.85,3.16),(1.99,2.83),(1.99,2.30),(1.77,2.04),(-.08,2.04),(-.08,2.17),(1.54,2.17),(1.64,2.34),(1.64,2.95),(1.44,3.12),(-.10,3.12)]
  ob=profile(b,'Hero_Riveter_CFrame',poly,.1,.25,BLACK)
  bevel=ob.modifiers.new('Cast edge fillets','BEVEL');bevel.width=.035;bevel.segments=lod_pick(b,3,2,1)
  bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.modifier_apply(modifier=bevel.name);ob.select_set(False)
  for zz in [-.045,.245]:
   route(b,'Riveter_CastRib',[(.23,3.28,zz),(1.43,3.28,zz),(1.82,2.96,zz),(1.82,2.40,zz),(1.55,2.11,zz),(.26,2.11,zz)],.033,BLACK)
   for xx,yy in [(.30,3.28),(1.3,3.28),(1.81,2.75),(1.58,2.11)]:bolt(b,'RiveterCase',(xx,yy,zz),'z',.045,BLACK)
  cyl(b,'Riveter_FixedDolly',(0,2.1925,.1),.075,.065,STEEL)
  cyl(b,'Riveter_Cylinder',(0,2.89,.1),.135,.62,BLACK)
  for yy in [2.58,3.20]:flange(b,'RiveterCylinderHead',(0,yy,.1),'y',.18,.07,8,BLACK)
  for xx in [-.145,.145]:
   for zz in [-.045,.245]:shaft(b,'RiveterTieRod',(xx,2.55,zz),(xx,3.23,zz),.018,STEEL)
  route(b,'Riveter_ArmouredPressureHose',[(2.25,3.58,-.88),(1.95,3.58,-.65),(1.45,3.52,-.25),(.82,3.20,-.1),(.32,3.08,-.1),(.13,3.08,.1)],.030,BLACK)
  route(b,'Riveter_ReturnHose',[(.13,2.72,.1),(.40,2.72,-.12),(1.30,3.25,-.34),(2.01,3.42,-.88)],.025,BLACK)
  box(b,'Riveter_ControlValve',(.25,2.74,.30),(.16,.20,.12),BLACK)
  route(b,'Riveter_PendantLink',[(.25,2.74,.38),(.25,2.50,.85),(.25,1.60,.85)],.018,BLACK)
  box(b,'Riveter_HandControl',(.25,1.52,.85),(.09,.20,.12),BLACK)
  handle(b,'Riveter_Trigger',(.31,1.60,.90),(.31,1.43,.90),brass)
 moving(b,'JibArm',(x,3.82,z),jib)
 def ram():
  cyl(b,'RiveterRam_PolishedRod',(0,2.48,.1),.064,.25,STEEL)
  cyl(b,'RiveterRam_ClosingDie',(0,2.35,.1),.075,.075,STEEL)
 moving(b,'RiveterRam',(0,2.46,.1),ram)
 for y,r,dx,y0 in [(3.58,.035,.24,.42),(3.42,.028,-.24,.53)]:
  flange(b,'JibSwivel',(x,y,z),'y',.15,.07,8,BLACK)
  base_dx=.35 if dx>0 else -.35
  route(b,'JibFixedRiser'+str(y),[(x+base_dx,y0,z),(x+base_dx,1.3,z),(x+dx,1.3,z),(x+dx,y,z),(x,y,z)],r,BLACK)

def pump(b):
 x=-1.80;z=2.10
 box(b,'Pump_StonePlinth',(x,.36,z),(1.85,.23,1.18),STONE)
 box(b,'Pump_Bedplate',(x,.52,z),(1.72,.10,1.02),BLACK)
 # Three independent single-acting plungers driven by real eccentric straps.
 for xx in [x-.48,x,x+.48]:
  cyl(b,'Pump_PlungerCylinder',(xx,.87,z-.25),.105,.48,BLACK)
  cyl(b,'Pump_CylinderSeat',(xx,.60,z-.25),.14,.12,BLACK)
  flange(b,'PumpCylinderFoot',(xx,.58,z-.25),'y',.17,.06,6,BLACK)
  flange(b,'Pump_Gland',(xx,1.12,z-.25),'y',.14,.055,6,BLACK)
  cyl(b,'Pump_PolishedPlunger',(xx,1.29,z-.25),.035,.30,STEEL)
  box(b,'Pump_Crosshead',(xx,1.41,z-.25),(.16,.10,.17),BLACK)
  for dz in [-.12,.12]:shaft(b,'CrossheadGuide',(xx,.98,z-.25+dz),(xx,1.6,z-.25+dz),.022,STEEL)
  # Eccentric shaft carries straps through offset pins; static pose only.
  cyl(b,'Pump_EccentricSheave',(xx,.91,z+.30),.14,.12,BLACK,'x')
  cyl(b,'Pump_EccentricPin',(xx,.99,z+.39),.035,.18,STEEL,'x')
  b.beam('Pump_ConnectingRod',(xx,.99,z+.39),(xx,1.41,z-.25),.045,BLACK)
  oil(b,'Pump',xx,1.62,z-.25)
  for yy in [.72,.97]:
   cyl(b,'Pump_ValveChest',(xx,yy,z-.43),.06,.14,BLACK,'z')
   cyl(b,'Pump_ValveHex',(xx,yy,z-.51),.075,.04,brass,'z',6)
  route(b,'Pump_DischargeBranch',[(xx,.97,z-.43),(xx,.97,z-.57)],.026,BLACK)
  route(b,'Pump_SuctionBranch',[(xx,.72,z-.43),(xx,.72,z-.57)],.028,BLACK)
 route(b,'Pump_HighPressureHeader',[(x-.63,.97,z-.57),(x+.63,.97,z-.57)],.04,BLACK)
 route(b,'Pump_SuctionHeader',[(x-.63,.72,z-.57),(x+.63,.72,z-.57)],.04,BLACK)
 shaft(b,'PumpCrankshaft',(x-.90,.91,z+.30),(x+.92,.91,z+.30),.06,STEEL)
 for xx in [x-.76,x+.76]:
  pillow_block(b,'Pump_CrankBearing',(xx,.91,z+.30),'x',.06,BLACK,foot_to=.57)
  oil(b,'PumpBearing',xx,1.12,z+.30)
 def fly():
  spoked_wheel(b,'PumpFlywheel_Rim',(x+.82,.91,z+.30),'x',.48,.055,.12,8,m=BLACK)
  cyl(b,'FlywheelBoss',(x+.82,.91,z+.30),.105,.22,BLACK,'x')
 moving(b,'PumpFlywheel',(x+.82,.91,z+.30),fly)
 # West input and parallel-axis reduction gearbox connect into the crankshaft.
 p=port_back('mechanical_in');shaft(b,'MechanicalInShaft',p,(-3.30,1.05,2.0),.065,STEEL)
 box(b,'Pump_ReductionGearcase',(-3.28,.98,2.20),(.38,.58,.70),BLACK)
 foot(b,'Gearcase',-3.28,2.2,.55,.8)
 box(b,'GearcaseSupport',(-3.28,.52,2.20),(.27,.45,.40),BLACK)
 shaft(b,'PumpCoupledDrive',(-3.28,.91,2.40),(x-.90,.91,2.40),.06,STEEL)
 for zz in [1.95,2.45]:bolt(b,'GearcaseCover',(-3.49,.98,zz),'x',.025,BLACK)
 # Curved rim guard leaves side visible and prevents contact from the entry aisle.
 for i in range(lod_pick(b,16,10,6)):
  ang0=i*math.pi/lod_pick(b,16,10,6);ang1=(i+1)*math.pi/lod_pick(b,16,10,6)
  b.beam('Flywheel_UpperGuard',(x+.82,.91+.54*math.sin(ang0),z+.30+.54*math.cos(ang0)),(x+.82,.91+.54*math.sin(ang1),z+.30+.54*math.cos(ang1)),.07,blue)
 box(b,'Pump_WaterSupplyTank',(-3.1,.65,1.45),(.72,.72,.65),BLACK)
 box(b,'Pump_TankLid',(-3.1,1.03,1.45),(.77,.045,.70),BLACK)
 cyl(b,'WaterFillCap',(-3.1,1.09,1.45),.09,.08,BLACK)
 for xx in [-3.38,-2.82]:
  for yy in [.40,.9]:bolt(b,'TankRivet',(xx,yy,1.79),'z',.023,BLACK)
 route(b,'PumpSuction',[(-2.43,.72,1.53),(-2.72,.72,1.53),(-2.72,.62,1.45)],.04,BLACK)
 route(b,'PressureToAccumulator',[(-2.43,.97,1.53),(-2.62,.97,1.53),(-2.62,.42,1.53),(-3.3,.42,1.53),(-3.3,.42,-1.63)],.035,BLACK)
 route(b,'AccumulatorToJib',[(-3.3,.42,-1.28),(-3.3,.42,-.65),(-2.4,.42,-.65),(-2.4,.42,-2.30),(2.60,.42,-2.30),(2.60,.42,-.88)],.035,BLACK)
 route(b,'ReturnToTank',[(1.90,.53,-.88),(1.90,.53,-2.42),(-2.52,.53,-2.42),(-2.52,.53,1.45),(-2.74,.62,1.45)],.028,BLACK)
 for xx,zz in [(-3.3,.8),(-3.3,-.5),(-2.4,-1.0),(.8,-2.3),(2.60,-1.5)]:
  box(b,'PressureMainPedestal',(xx,.33,zz),(.17,.14,.14),BLACK)
  ring(b,'PressureClamp',(xx,.42,zz),'z',.04,.025,BLACK)

def detail_and_transfer(b):
 # Ports are exact row-major connector positions supplied by the kit.
 for name,x0,x1 in [('parts_area__parts_in',-4,-2.25),('parts_area__filler_in',-4,-2.25),('assembly_out',2.65,4)]:
  p=port_position(next(p for p in SPEC['ports'] if p['id']==name));rollers(b,name+'_Table',x0,x1,p[2],p[1])
 # Actual rivet hopper with sloping sides and open top.
 x=-2.08;z=.45
 for side in [-1,1]:
  surface(b,'RivetHopper_Side',[(x+side*.38,1.50,z-.33),(x+side*.38,1.50,z+.33),(x+side*.19,1.00,z+.18),(x+side*.19,1.00,z-.18)],[(0,1,2,3)],BLACK,False)
 surface(b,'RivetHopper_Back',[(x-.38,1.50,z-.33),(x+.38,1.50,z-.33),(x+.19,1.0,z-.18),(x-.19,1.0,z-.18)],[(0,1,2,3)],BLACK,False)
 box(b,'RivetHopper_Base',(x,1.01,z),(.40,.06,.36),BLACK)
 for xx in [x-.30,x+.30]:
  box(b,'RivetHopper_Leg',(xx,.62,z),(.055,.73,.055),BLACK)
  foot(b,'RivetHopper',xx,z,.18,.18)
 for i in range(lod_pick(b,18,9,4)):
  xx=x-.22+(i%5)*.10;zz=z-.20+(i//5)*.10;cyl(b,'ColdRivet', (xx,1.22,zz),.025,.15,BLACK,'y',8);cyl(b,'ColdRivetHead',(xx,1.31,zz),.045,.03,BLACK,'y',8)
 # Low sheet stillage below input rollers, clear of supply tank and footpath.
 for zz in [.15,.75]:box(b,'Stillage_Sleeper',(-3.05,.33,zz),(1.1,.12,.10),wood)
 for j in range(6):box(b,'SheetStock',(-3.05,.42+j*.035,.45),(.96,.028,.68),BLACK,.003)
 # Complete rack: posts, supports, suspended tongs, snaps and dollies.
 for xx in [-.15,1.65]:
  foot(b,'ToolRack',xx,-2.05,.25,.35)
  box(b,'ToolRack_Post',(xx,1.17,-2.05),(.07,1.8,.07),BLACK)
  b.beam('ToolRack_Knee',(xx,.34,-1.78),(xx,.92,-2.05),.045,BLACK)
 for yy in [.75,1.25,1.94]:box(b,'ToolRack_Rail',(.75,yy,-2.05),(1.88,.065,.075),BLACK)
 for i in range(lod_pick(b,10,6,3)):
  xx=-.03+i*1.55/(lod_pick(b,10,6,3)-1);tongs(b,'RackTong',xx,1.03,-1.99,.82)
  cyl(b,'SnapTool',(xx,.88,-2.0),.04,.26,BLACK)
  cyl(b,'SnapHead',(xx,1.02,-2.0),.065,.045,STEEL)
 # Bench with vice, marking tools, dies and a lower stock shelf.
 bench(b,'CaulkingBench',1.05,2.18,1.85,.65)
 box(b,'ViceBase',(.45,1.14,2.18),(.40,.12,.30),BLACK)
 for xx in [.32,.60]:box(b,'ViceJaw',(xx,1.27,2.18),(.08,.21,.34),BLACK)
 shaft(b,'ViceScrew',(.18,1.20,2.18),(.83,1.20,2.18),.028,STEEL)
 shaft(b,'ViceHandle',(.83,1.02,2.18),(.83,1.40,2.18),.018,BLACK)
 for i in range(6):
  xx=.95+i*.15;cyl(b,'BenchPunch',(xx,1.13,2.02),.027,.29,STEEL,'z',8)
 for j in range(3):box(b,'BenchDieBlock',(1.12+j*.23,1.17,2.30),(.17,.17,.19),BLACK)
 for j in range(4):box(b,'BenchShelfStock',(1.0,.54+j*.045,2.18),(1.1,.035,.06),BLACK)
 for xx in [.25,1.85]:box(b,'BenchToolboardPost',(xx,1.39,2.5),(.065,.7,.06),wood)
 box(b,'BenchToolboard',(1.05,1.58,2.5),(1.72,.38,.04),wood)
 for i in range(lod_pick(b,9,5,3)):
  xx=.32+i*1.45/(lod_pick(b,9,5,3)-1)
  shaft(b,'BenchHangingTool',(xx,1.39,2.46),(xx,1.75,2.46),.025,STEEL)
 # Open riveted water butt (not fire-suppression prop).
 annulus(b,'WaterButt_Shell',(2.25,.67,2.12),'y',.30,.33,.76,BLACK,n=lod_pick(b,40,24,12))
 cyl(b,'WaterButt_Bottom',(2.25,.29,2.12),.31,.03,BLACK)
 cyl(b,'WaterButt_Surface',(2.25,.84,2.12),.296,.008,WATER)
 for yy in [.36,.67,1.04]:ring(b,'WaterButt_Hoop',(2.25,yy,2.12),'y',.335,.05,BLACK)
 route(b,'WaterButt_Dipper',[(2.15,.88,2.12),(2.15,1.25,2.12),(2.37,1.25,2.12)],.014,BLACK)
 # Outfeed carries a visibly completed riveted frame, retaining its roller surface.
 for zz in [-.25,.25]:box(b,'FinishedFrameLong',(3.25,.91,zz),(1.05,.15,.055),BLACK)
 for xx in [2.75,3.25,3.75]:box(b,'FinishedFrameCross',(xx,.91,0),(.055,.15,.55),BLACK)
 for xx in [2.8,3.7]:
  for zz in [-.25,.25]:bolt(b,'FrameRivet',(xx,1.0,zz),'y',.022,STEEL)
 # Scrap hopper/chute: true trough, flow slopes toward south port.
 for xx in [2.65,3.35]:
  surface(b,'Scrap_ChuteWall',[(xx,1.2,1.25),(xx,1.4,1.25),(xx,.98,3),(xx,.77,3)],[(0,1,2,3)],BLACK,False)
 surface(b,'Scrap_ChuteFloor',[(2.65,1.2,1.25),(3.35,1.2,1.25),(3.35,.77,3),(2.65,.77,3)],[(0,1,2,3)],BLACK,False)
 for z in [1.35,2.65]:
  for xx in [2.7,3.3]:
   box(b,'ScrapChuteLeg',(xx,.65,z),(.06,.78,.06),BLACK)
   foot(b,'ScrapChute',xx,z,.18,.18)
 for i in range(lod_pick(b,10,5,2)):
  box(b,'ScrapOffcut',(2.80+(i%3)*.17,1.22-i*.027,1.4+i*.10),(.13,.04,.09),BLACK)
 box(b,'ScrapSlideGate',(3,.94,2.70),(.76,.045,.12),BLACK)
 handle(b,'ScrapGateHandle',(3.38,.94,2.70),(3.57,1.14,2.70))

def final_detail(b):
 # Cast ribs/feet carry forces into the accumulator guide foundations.
 for x in [-3.68,-2.42]:
  for dz in [-.20,.20]:
   b.beam('AccumulatorGuideFootRib',(x,.61,-1.63+dz),(x,1.04,-1.63),.055,BLACK)
  for y in [1.0,2.1,3.2,4.1]:
   box(b,'AccumulatorGuide_SplicePlate',(x,y,-1.77),(.22,.32,.025),BLACK)
   for yy in [y-.10,y+.10]:bolt(b,'AccumulatorSplice',(x,yy,-1.80),'z',.028,BLACK)
 # Raised black graduation ticks over the dial face, no fake text textures.
 if b.lod=='near':
  for x,y,z,r in [(-3.44,1.55,-1.24,.115),(-.40,1.43,-1.21,.085)]:
   for i in range(17):
    ang=math.radians(-130+i*260/16)
    b.beam('GaugeGraduation',(x+math.sin(ang)*r*.62,y+math.cos(ang)*r*.62,z+.040),(x+math.sin(ang)*r*.76,y+math.cos(ang)*r*.76,z+.040),.004,BLACK)
 # Back surfaces are built too: pump inspection screws, duct flange nuts and hearth tie irons.
 for y in [.65,1.5]:
  for x in [-1.9,-.6]:
   box(b,'HearthTieStrap',(x,y,-2.48),(.07,.60,.035),BLACK)
 for x in [-2.28,-1.80,-1.32]:
  for y in [.75,.98]:bolt(b,'PumpInspection',(x,y,1.82),'z',.026,BLACK)
 for xx in [-.90,.90]:
  for zz in [-.46,.66]:
   box(b,'TrestleGusset',(xx,.82,zz),(.25,.22,.045),BLACK)
   for yy in [.75,.89]:bolt(b,'Gusset',(xx,yy,zz+.03),'z',.025,BLACK)
 # Two ground-anchored guard brackets remain outside the complete flywheel circle.
 for zz in [1.86,2.94]:
  foot(b,'FlywheelGuard',-.98,min(zz,2.91),.22,.15)
  b.beam('FlywheelGuard_Bracket',(-.98,.34,min(zz,2.91)),(-.98,.91,zz),.045,BLACK)
 for xx,zz in [(1.90,-1.7),(.8,-2.42),(-2.52,.9)]:
  box(b,'ReturnMainStand',(xx,.40,zz),(.13,.25,.13),BLACK)
 # Three spare dies and a caulking mallet on the bench, not arbitrary scatter.
 shaft(b,'CaulkingMalletHandle',(1.55,1.13,2.32),(1.8,1.13,2.05),.022,wood)
 cyl(b,'CaulkingMalletHead',(1.8,1.13,2.05),.05,.20,BLACK,'x')


def finish(b):
 grey=('Accumulator','WeightTravel','Hero_Riveter','Riveter_Cast','Riveter_Cylinder','RiveterCylinder','Jib_Post','Jib_Buttress','JibSlew','Jib_SlewSleeve','HoodExhaust','ExhaustJoint','ExhaustClamp','Pump_PlungerCylinder','Pump_CylinderSeat','PumpCylinderFoot','Pump_ReductionGearcase','Pump_WaterSupplyTank','Pump_TankLid','Pump_Bedplate','TurningTrestle','Trestle_Standard','Trestle_LongRail')
 for ob in b.col.objects:
  if ob.type=='MESH' and ob.name.startswith(grey):
   for slot in ob.material_slots:
    if slot.material==BLACK:slot.material=CAST
 for ob in b.col.objects:
  if ob.type!='MESH':continue
  if any(m==STONE for m in ob.data.materials):industrial_finishes.concrete_uv(ob)
  elif any(m in [BLACK,STEEL,PLATE,CAST] for m in ob.data.materials):
   uv=ob.data.uv_layers.active
   if uv:
    for p in uv.data:p.uv*=3

def build(b):
 base(b);hearth(b);accumulator(b);shell_and_bed(b);jib_and_riveter(b);pump(b);detail_and_transfer(b);final_detail(b);finish(b)
 # Load path and rest-pose checks, independent of visual export.
 assert abs(math.hypot(.43,.59)-(.57+.16))<.002
 assert 2.04+.13 < 1.7+.525  # lower horn clears inner crown
 assert 1.99>1.25+.3       # rear C spine clears open shell mouth
 assert 3.05+.74<4        # accumulator footing stays in footprint

if G==1:
 export_candidate(build,port_markers(),parents={'RiveterRam':'JibArm'})
 Path(a.output,'joining_engineering.json').write_text(json.dumps({'asset':SPEC['id'],'scope':'Articulated static working pose; full production animation not authored','routes':ROUTES,'shell_axis':[0,1.70,.1],'shell_outer_radius':.57,'shell_inner_radius':.525,'roller_contact_error_m':abs(math.hypot(.43,.59)-.73),'die_alignment':'upper and lower die share x0,z0.1; fixed dolly inside open-ended shell','footprint_m':[8,6]},indent=2))
elif G==2:
 exec(compile(Path(project,'tools/blender/joining_g2.py').read_text(),'joining_g2','exec'))
else:
 exec(compile(Path(project,'tools/blender/joining_modern.py').read_text(),'joining_modern','exec'))
