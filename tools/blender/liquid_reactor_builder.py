"""14x20m four-stage TL5+ hydroprocessor; exact exterior stair geometry and named circuits."""
from pathlib import Path
import sys,math,json,ast
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes
PIVOTS.clear();G=5
BLACK=paint('ForgedIron');STEEL=paint('LiquidReactorSatin');STONE=paint('LiquidReactorConcrete');LAG=paint('LiquidReactorLagging');CAB=paint('LiquidReactorCasing');FLOOR=paint('LiquidReactorDeck');GAUGE=STEEL
for m,n in [(BLACK,'ForgedIron'),(STEEL,'SatinSteel'),(STONE,'FineConcrete'),(LAG,'InsulationLagging'),(FLOOR,'ForgedIron')]:industrial_finishes.bind(m,project,n)
# Reuse already-reviewed pipe, grating, pressure head and machinery primitives.
_helpers=Path(project,'tools/blender/gas_reactor_builder.py').read_text()
_names={'finish_colour','box','batch','bolt','fluid_path','route','joint','foot','dome','deck','motor','chain'}
for node in ast.parse(_helpers).body:
 if isinstance(node,ast.FunctionDef) and node.name in _names:exec(compile(ast.get_source_segment(_helpers,node),'reactor_shared_'+node.name,'exec'))
finish_colour(STEEL,2.65,'LiquidReactor_Satin');finish_colour(STONE,2.6,'LiquidReactor_Concrete');finish_colour(LAG,1.4,'LiquidReactor_Lagging');finish_colour(FLOOR,3.5,'LiquidReactor_Deck')
SOCKETS={5:{}};ROUTES=[];ACCESS=[];CONNECTIONS=[];SEATS={};STAIRS=[];LAYOUT=[]
CENTRES=[(-1.55,-6.6),(1.55,-6.6),(-1.55,-3.4),(1.55,-3.4)]

def ring(b,n,p,axis,r,width=.055,mat=STEEL):return annulus(b,n,p,axis,r-.012,r+.025,width,mat,n=lod_pick(b,48,28,16))
def nozzle(b,n,seat,tip,r=.12,target='equipment'):
 v=(Vector(tip)-Vector(seat)).normalized();axis='xyz'[max(range(3),key=lambda i:abs(v[i]))]
 lean_tube(b,n+'_Neck',[seat,tip],r,lod_pick(b,16,10,6),STEEL)
 flange(b,n+'_WeldPad',seat,axis,r*1.45,.045,0,STEEL)
 for t in [-.025,.025]:flange(b,n+'_MatingFlange',tuple(Vector(tip)+v*t),axis,r*1.6,.04,lod_pick(b,8,0,0),STEEL)
 if b.lod=='near':SEATS[n]={'seat':seat,'tip':tip,'radius':r,'axis':tuple(v),'target':target}
 return tip

REVIEWED_ROUTES={'OilFeed': [[-0.6, 0.65, -9.75], [-0.6, 0.65, -9.35], [-6.42, 0.65, -9.35], [-6.42, 1.55, -9.35], [-6.42, 1.55, 5.3], [-6.42, 3.6, 5.3], [-6.42, 3.6, 7.15], [-5.95, 3.6, 7.15], [-5.95, 1.55, 7.15], [-5.4, 1.55, 7.15], [-5.4, 1.55, 6.88]], 'ProcessGasFeed': [(0, 0.65, -9.86), (0, 0.65, -9.35), (0, 0.95, -9.35), (-6.17, 0.95, -9.35), (-6.17, 1.05, -8.95), (-6.17, 1.05, 2), (-6.17, 1.8, 2), (-6.17, 1.8, 4), (-6.17, 1.05, 4), (-6.17, 1.05, 7.6), (-5.68, 1.05, 7.6), (-5.68, 1.55, 7.6), (-5.68, 1.55, 7.15)], 'HeaterToStage1': [[-5.25, 3.2, 3.25], [-5.25, 5.1, 3.25], [-4.7, 5.1, 3.25], [-4.7, 5.1, -5.35], [-4.7, 0.6, -5.35], [-0.2, 0.6, -5.35], [-0.2, 0.6, -6.6], [-0.2, 12.95, -6.6], [-1.12, 12.95, -6.6], [-1.12, 12.62, -6.6]], 'Interstage1': [[-1.55, 1.8, -5.33], [-1.55, 1.8, -5.12], [-1.55, 0.75, -5.12], [0.23, 0.75, -5.12], [0.23, 0.75, -6.6], [0.23, 12.95, -6.6], [1.98, 12.95, -6.6], [1.98, 12.62, -6.6]], 'Interstage2': [[1.55, 1.8, -5.33], [1.55, 1.8, -5.12], [1.55, 1.05, -5.12], [-0.2, 1.05, -5.12], [-0.2, 1.05, -3.4], [-0.2, 12.95, -3.4], [-1.12, 12.95, -3.4], [-1.12, 12.62, -3.4]], 'Interstage3': [[-1.55, 1.8, -4.67], [-1.55, 1.8, -4.88], [-1.55, 1.35, -4.88], [0.23, 1.35, -4.88], [0.23, 1.35, -3.4], [0.23, 12.95, -3.4], [1.98, 12.95, -3.4], [1.98, 12.62, -3.4]], 'HotEffluentToExchanger': [[1.55, 1.8, -4.67], [1.55, 1.8, -4.88], [1.55, 0.6, -4.88], [3.2, 0.6, -4.88], [3.2, 0.6, 0.3], [3.2, 3.25, 0.3], [0.65, 3.25, 0.3], [0.65, 3.25, 6.2], [-1.1, 3.25, 6.2], [-1.1, 2.85, 6.2], [-1.68, 2.85, 6.2]], 'GasPurge': [[0.2, 3.95, 3.4], [1.35, 3.95, 3.4], [1.35, 1.0, 3.4], [1.35, 1.0, 8.65], [-0.6, 1.0, 8.65], [-0.6, 1.0, 9.25], [-0.6, 0.65, 9.25], [-0.6, 0.65, 9.75]], 'ReliefCollector': [[0, 10.5, -5.3], [0, 2.7, -5.3], [4.8, 2.7, -5.3], [4.8, 2.7, 8.0], [4.8, 1.0, 8.0], [1.35, 1.0, 8.0]], 'RecycleHeader': [(2.85, 2, 6.2), (2.85, 4.2, 6.2), (3.2, 4.2, 6.2), (3.2, 4.2, -5), (0.9, 4.2, -5), (0.9, 10.4, -5)], 'MakeupToRecycle': [(3.5, 2.6805, 2.2), (3.5, 4.2, 2.2), (3.2, 4.2, 2.2)], 'CoolerToColdSeparator': [(-2.25, 2.65, 1), (-1.65, 2.65, 1), (-1.65, 1.75, 1), (-1.65, 1.75, 1.85), (-2.9, 1.75, 1.85), (-2.9, 1.75, 2.6), (-2.5, 1.75, 2.6)], 'KnockoutDrain': [(3.5, 0.675, 2.2), (3.5, 0.48, 2.2), (3.5, 0.48, 8.5), (-0.5, 0.48, 8.5)]}
EXTERNAL_ROUTE_PORTS={'OilFeed': ('feed_area__oil_feed', 0), 'ProcessGasFeed': ('feed_area__process_gas', 0), 'GasPurge': ('product_area__purge_gas', -1)}
def conn(b,n,pts,r=.10):
 if n in REVIEWED_ROUTES:
  pts=[tuple(v) for v in REVIEWED_ROUTES[n]]
  if n in EXTERNAL_ROUTE_PORTS:
   name,index=EXTERNAL_ROUTE_PORTS[n];pts[index]=port_back(name)
 return route(b,n,pts,r,STEEL)
def rounded_box(b,n,p,s,m=CAB):return box(b,n,p,s,m,.04)
def rail3(b,n,p,q,top=1.0):
 v=Vector(q)-Vector(p);N=max(1,math.ceil(v.length/1.2))
 for i in range(N+1):
  c=Vector(p)+v*i/N;b.beam(n+'_Post',tuple(c-Vector((0,.04,0))),tuple(c+Vector((0,top,0))),.035,BLACK)
 for h,m,w in [(top,safety_yellow,.035),(.5,BLACK,.028),(.07,BLACK,.055)]:
  b.beam(n+'_Rail',tuple(Vector(p)+Vector((0,h,0))),tuple(Vector(q)+Vector((0,h,0))),w,m)

def stair(b,n,p,q,width=1.2):
 p=Vector(p);q=Vector(q);delta=q-p;flat=Vector((delta.x,0,delta.z));run=flat.length;forward=flat.normalized();side=Vector((-forward.z,0,forward.x));N=16;rise=delta.y/N;going=run/N
 assert .15<rise<.20 and going>.30 and math.degrees(math.atan2(delta.y,run))<36
 for i in range(N):
  c=p+forward*(going*(i+.5))+Vector((0,rise*(i+1),0));ext=(width,.055,going+.016) if abs(forward.z)>.5 else (going+.016,.055,width)
  box(b,n+'_Tread',tuple(c-Vector((0,.028,0))),ext,BLACK,.003)
  nose=c+forward*(going*.42);ext2=(width,.012,.035) if abs(forward.z)>.5 else (.035,.012,width)
  box(b,'Accent_Access_'+n+'_Nosing',tuple(nose),ext2,safety_yellow,0)
  if b.lod=='near':
   for t in [-.28,0,.28]:
    a=c+side*(width*t)-forward*going*.42;z=c+side*(width*t)+forward*going*.42;b.beam(n+'_TreadGroove',tuple(a+Vector((0,.005,0))),tuple(z+Vector((0,.005,0))),.009,STEEL)
 for sign in [-1,1]:
  off=side*width*.5
  a=p+off*sign;b1=q+off*sign
  b.beam(n+'_Stringer',tuple(a-Vector((0,.16,0))),tuple(b1-Vector((0,.16,0))),.13,BLACK)
  rail3(b,'Accent_Access_'+n,tuple(a),tuple(b1))
 if b.lod=='near':STAIRS.append({'name':n,'start':tuple(p),'end':tuple(q),'width':width,'run':run,'rise':delta.y,'treads':N,'riser':rise,'going':going,'angle':math.degrees(math.atan2(delta.y,run))})

def slab(b):
 # Dark steel edge fascia and replaceable anti-slip panels over the foundation.
 box(b,'Foundation',(0,.15,0),(13.8,.30,19.8),FLOOR,.03)
 panel_x=13.0/7;panel_z=19.0/10
 for ix in range(7):
  for iz in range(10):
   x=-6.5+(ix+.5)*panel_x;z=-9.5+(iz+.5)*panel_z
   box(b,'Floor_AntiSlipPlate',(x,.306,z),(panel_x-.016,.012,panel_z-.016),FLOOR,.002)
   if b.lod=='near':
    batch(b,'Floor_FlushFasteners',[((x+dx,.313,z+dz),(.025,.002,.025)) for dx in [-panel_x/2+.06,panel_x/2-.06] for dz in [-panel_z/2+.06,panel_z/2-.06]],BLACK)
 # Alternating raised lozenges, kept below aisle paint and entry landing.
 # Batched into one mesh; medium/far preserve the plate seams without tiny treads.
 if b.lod=='near':
  verts=[];faces=[]
  for ix in range(49):
   for iz in range(72):
    x=-6.34+ix*.264;z=-9.34+iz*.263
    # Keep plate boundaries and painted aisle lines free of raised tread.
    px=(x+6.5)%panel_x;pz=(z+9.5)%panel_z
    if min(px,panel_x-px)<.09 or min(pz,panel_z-pz)<.09:continue
    if .9<z<8.5 and min(abs(x+.65),abs(x-1.0))<.10:continue
    angle=math.pi/4 if (ix+iz)%2 else -math.pi/4;c=math.cos(angle);q=math.sin(angle);k=len(verts)
    for y,scale in [(.312,1),(.316,.75)]:
     for u,v in [(-.065,0),(0,-.018),(.065,0),(0,.018)]:verts.append((x+(u*c-v*q)*scale,y,z+(u*q+v*c)*scale))
    faces.append((k+4,k+7,k+6,k+5))
    for j in range(4):faces.append((k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j))
  surface(b,'Floor_RaisedDiamondTread',verts,faces,FLOOR,False)
 for x in [-6.65,6.65]:
  box(b,'DrainChannel',(x,.314,0),(.14,.018,19.3),BLACK,0)
  batch(b,'DrainGrating',[((x,.331,-9.55+j*19.1/lod_pick(b,120,70,30)),(.14,.018,.025)) for j in range(lod_pick(b,121,71,31))],STEEL)
 for z in [-9.65,9.65]:
  box(b,'DrainChannel',(0,.314,z),(13.2,.018,.14),BLACK,0)
  batch(b,'DrainGrating',[((-6.5+j*13/lod_pick(b,90,50,25),.331,z),(.025,.018,.14)) for j in range(lod_pick(b,91,51,26))],STEEL)
 # Central aisle: clear of ground pipes, keep front product-bank approach separate.
 for x in [-.65,1.0]:box(b,'WalkwayEdge',(x,.32,4.7),(.035,.012,7.5),safety_yellow,0)


def tower_access(b):
 corners=[(-3.5,-.65,3.15),(-3.5,-8.3,5.95),(3.5,-8.3,8.75),(3.5,-.65,11.55)]
 flights=[((2.9,.35,-.65),(-2.9,3.15,-.65)),((-3.5,3.15,-1.25),(-3.5,5.95,-7.7)),((-2.9,5.95,-8.3),(2.9,8.75,-8.3)),((3.5,8.75,-7.7),(3.5,11.55,-1.25))]
 for i,(p,q) in enumerate(flights):stair(b,'PerimeterFlight'+str(i+1),p,q)
 # Entry landing at ground; no rails across approach.
 deck(b,'EntryLanding',2.9,4.1,-1.25,-.05,.35)
 for i,(x,z,h) in enumerate(corners):
  deck(b,'CornerLanding'+str(i+1),x-.6,x+.6,z-.6,z+.6,h)
  # Only exterior two edges receive rails; adjacent inner faces join flights.
  sx=1 if x>0 else -1;sz=1 if z>-4 else -1
  rail3(b,'CornerOuterX'+str(i),(x+sx*.6,h,z-.6),(x+sx*.6,h,z+.6))
  rail3(b,'CornerOuterZ'+str(i),(x-.6,h,z+sz*.6),(x+.6,h,z+sz*.6))
 for x in [-4.1,4.1]:
  for z in [-8.9,-.05]:
   foot(b,'TowerSupport',x,z,.55,.42);column(b,'TowerSupport_Post',x,z,.60,11.55,.16,BLACK,False)
 # Grounded intermediate posts support long landings/stringers, with braces kept outside walk volume.
 for x,z in [(-4.1,-4.5),(4.1,-4.5),(0,-8.9),(0,-.05)]:
  foot(b,'TowerMidSupport',x,z,.55,.32);column(b,'TowerMidSupport_Post',x,z,.6,11.4,.11,BLACK,False)
 for y in [3.0,5.8,8.6,11.4]:
  for z in [-8.9,-.05]:b.beam('TowerEdgeGirder',(-4.1,y,z),(4.1,y,z),.13,BLACK)
  for x in [-4.1,4.1]:b.beam('TowerEdgeGirder',(x,y,-8.9),(x,y,-.05),.13,BLACK)
 # Shared top grating: scan strips, cut the four cylindrical openings analytically.
 yy=11.55;x0=-4.1;x1=4.1;z0=-8.9;z1=-.05;spacing=lod_pick(b,.095,.17,.3);N=math.ceil((x1-x0)/spacing);items=[]
 for j in range(N+1):
  x=x0+j*(x1-x0)/N;holes=[]
  # 2.1m+ headroom opening above final east stair flight.
  if x>=2.88:holes.append((-6.65,-1.25))
  if -.4<=x<=.4:holes.extend([(-7.8,-5.5),(-4.5,-2.2)])
  for cx,cz in CENTRES:
   if abs(x-cx)<1.15:dz=math.sqrt(1.15**2-(x-cx)**2);holes.append((cz-dz,cz+dz))
  cursor=z0
  for low,high in sorted(holes):
   if low>cursor:items.append(((x,yy-.025,(cursor+low)/2),(.022,.05,low-cursor)))
   cursor=max(cursor,high)
  if cursor<z1:items.append(((x,yy-.025,(cursor+z1)/2),(.022,.05,z1-cursor)))
 batch(b,'SharedTop_Grating',items,BLACK)
 for x,z in CENTRES:ring(b,'TopVesselOpening',(x,yy-.04,z),'y',1.15,.10,BLACK)
 # Under-deck cross beams in gaps between the columns, never through a shell.
 for x in [-4.1,4.1]:b.beam('SharedTopGirder',(x,yy-.15,z0),(x,yy-.15,z1),.17,BLACK)
 for za,zb in [(-7.8,-5.5),(-4.5,-2.2)]:
  for xx in [-.4,.4]:rail3(b,'ServiceChaseRail',(xx,yy,za),(xx,yy,zb))
  for zz in [za,zb]:rail3(b,'ServiceChaseEnd',(-.4,yy,zz),(.4,yy,zz))
 for z in [z0,-5,z1]:b.beam('SharedTopGirder',(x0,yy-.15,z),((2.80 if z==-5 else x1),yy-.15,z),.17,BLACK)
 rail3(b,'TopNorth',(x0,yy,z0),(x1,yy,z0));rail3(b,'TopWest',(x0,yy,z0),(x0,yy,z1));rail3(b,'TopSouth',(x0,yy,z1),(x1,yy,z1))
 # East perimeter: final flight terminates at z=-1.25; top opening must remain clear.
 rail3(b,'TopEast',(x1,yy,z0),(x1,yy,-6.65))
 rail3(b,'StairwellInner',(2.88,yy,-6.65),(2.88,yy,-1.25))
 rail3(b,'StairwellHead',(2.88,yy,-6.65),(4.1,yy,-6.65))
 for x,z in [(-4.1,-8.9),(-4.1,-.05),(4.1,-8.9),(4.1,-.05)]:
  box(b,'Accent_Instrumentation_TaskLight',(x,11.23,z),(.32,.08,.15),CAB);box(b,'Accent_Instrumentation_TaskLens',(x,11.18,z),(.25,.012,.10),led_teal,0)


def main_vessel(b,i,x,z):
 n='Hero_Reactor'+str(i);r=1.05
 b.cyl(n+'_ConcreteRing',(x,.45,z),1.14,.3,STONE,n=lod_pick(b,56,36,24))
 b.cyl(n+'_Skirt',(x,1.0,z),1.03,.8,blue,n=lod_pick(b,64,40,24))
 for k in range(lod_pick(b,12,8,4)):
  a=k*math.tau/lod_pick(b,12,8,4);xx=x+1.035*math.cos(a);zz=z+1.035*math.sin(a)
  # Tangent seam on skirt, black ventilation grilles with steel bars.
  verts=[(xx-t*math.sin(a)+r0*math.cos(a),1.05+v,zz+t*math.cos(a)+r0*math.sin(a)) for t in [-.14,.14] for v in [-.14,.14] for r0 in [-.015,.015]]
  surface(b,n+'_Vent',verts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],BLACK,False)
 b.cyl(n+'_LowerServiceCourse',(x,2.7,z),r,2.6,blue,n=lod_pick(b,72,44,28))
 b.cyl(n+'_Shell',(x,7.35,z),r,6.7,STEEL,n=lod_pick(b,72,44,28))
 b.cyl(n+'_GreenUpperCourse',(x,11.275,z),r,1.15,blue,n=lod_pick(b,72,44,28))
 dome(b,n+'_GreenHead',x,z,r,11.85,m=blue,h=.52);dome(b,n+'_Bottom',x,z,r,1.4,False,h=.30)
 for yy in [1.45,3.5,5.6,7.7,9.8,11.82]:ring(b,n+'_CladdingLap',(x,yy,z),'y',r)
 if b.lod!='far':
  for k in range(lod_pick(b,10,6,4)):
   a=k*math.tau/lod_pick(b,10,6,4);b.beam(n+'_PanelSeam',(x+1.052*math.cos(a),1.45,z+1.052*math.sin(a)),(x+1.052*math.cos(a),11.80,z+1.052*math.sin(a)),.011,STEEL)
 flange(b,n+'_HeadStudRing',(x,11.86,z),'y',1.10,.10,lod_pick(b,28,0,0),STEEL)
 nozzle(b,n+'_HatchNeck',(x,12.30,z),(x,12.52,z),.30,n+'_GreenHead');flange(b,n+'_Hatch',(x,12.56,z),'y',.38,.085,lod_pick(b,16,0,0),STEEL)
 route(b,n+'_HatchHandle',[(x-.12,12.61,z),(x-.12,12.70,z),(x+.12,12.70,z),(x+.12,12.61,z)],.018,BLACK)
 # Dedicated inner-side sensor rail; instrumentation bodies terminate at visible thermowells.
 inward=-1 if x>0 else 1;sz=z+.38;xx=x+inward*(r+.04)
 for yy in [2.4,5.4,8.4,10.6]:
  seat=(x+inward*math.sqrt(r*r-.38*.38),yy,sz);tip=(x+inward*(r+.25),yy,sz)
  nozzle(b,n+'_Thermowell'+str(yy),seat,tip,.04,n+'_Shell');gauge(b,'Accent_Instrumentation_'+n,(tip[0],yy+.12,sz),'z',.08,stem=.08,m=STEEL)
  box(b,'Accent_Instrumentation_Transmitter',(tip[0],yy-.14,sz),(.12,.12,.12),blue);box(b,'Accent_Instrumentation_LED',(tip[0],yy-.14,sz+.067),(.055,.035,.009),led_teal,0)
  route(b,n+'_Signal'+str(yy),[(tip[0],yy-.2,sz),(x+inward*1.35,yy-.2,sz),(x+inward*1.35,1.50,sz)],.009,BLACK)
 # Reachable TL5+ sealed sensor-service cassette, mounted clear of outside stairs.
 outer=-1 if x<0 else 1;px=x+outer*1.13
 box(b,n+'_SensorCassette',(px,2.05,z),(.16,1.85,.85),blue,.025)
 for yy in [1.25,2.80]:
  b.beam(n+'_CassetteBracket',(x+outer*.98,yy,z),(px,yy,z),.045,STEEL)
 for yy in [1.60,2.25]:
  face=px+outer*.10
  box(b,'Accent_Instrumentation_CassetteDisplay',(face,yy,z),(.025,.18,.34),BLACK)
  box(b,'Accent_Instrumentation_CassetteStatus',(face+outer*.016,yy,z),(.008,.09,.20),led_teal,0)
  for zz in [z-.30,z+.30]:bolt(b,n+'_CassetteScrew',(face,yy,zz),'x',.015)
 # Foot bolts and capped vessel-down maintenance opening.
 flange(b,n+'_BaseRing',(x,.64,z),'y',1.12,.08,lod_pick(b,20,0,0),STEEL)
 ms=-1 if z<-5 else 1
 nozzle(b,n+'_Maintenance',(x,1.55,z+ms*1.02),(x,1.55,z+ms*1.28),.16,n+'_Shell');flange(b,n+'_MaintenanceBlank',(x,1.55,z+ms*1.31),'z',.24,.07,lod_pick(b,10,0,0),STEEL)
 ring(b,n+'_MaintenanceRed',(x,1.55,z+ms*1.34),'z',.24,.025,signal_red)
 # Named seats for stage inlet and outlet.
 nozzle(b,n+'_Inlet',(x+.43,12.27,z),(x+.43,12.62,z),.115,n+'_GreenHead')
 sgn=1 if z<-5 else -1
 outy=1.8
 nozzle(b,n+'_Outlet',(x,outy,z+sgn*1.04),(x,outy,z+sgn*1.27),.115,n+'_Shell')


def equipment_base(b,n,x,z,sx,sz):
 box(b,n+'_Grout',(x,.45,z),(sx,.3,sz),STONE,.015);box(b,n+'_Bedplate',(x,.64,z),(sx-.12,.08,sz-.12),BLACK)
 for xx in [x-sx*.40,x+sx*.40]:
  for zz in [z-sz*.4,z+sz*.4]:bolt(b,n,(xx,.72,zz),r=.035)
def control_cabinet(b,n,x,z,w=1.1,h=1.9):
 equipment_base(b,n,x,z,w+.18,.85);rounded_box(b,n+'_Case',(x,.72+h/2,z),(w,h,.65))
 for dx in [-w*.24,w*.24]:
  box(b,n+'_Door',(x+dx,.72+h/2,z+.34),(w*.46,h-.08,.025),CAB)
  route(b,n+'_DoorHandle',[(x+dx+w*.14,1.35,z+.38),(x+dx+w*.14,1.58,z+.38)],.014,BLACK)
  for yy in [.95,2.1]:box(b,n+'_Hinge',(x+dx-w*.19,yy,z+.37),(.035,.12,.025),STEEL)
 box(b,'Accent_Instrumentation_'+n+'_Screen',(x,1.95,z+.37),(.3,.24,.035),BLACK)
 box(b,'Accent_Instrumentation_'+n+'_Display',(x,1.95,z+.393),(.25,.17,.008),led_teal,0)
 for j in range(3):b.cyl(n+'_Switch',(x-.16+j*.16,1.65,z+.38),.035,.035,signal_red if j==2 else BLACK,axis='z',n=12)
 if b.lod!='far':
  for j in range(9):box(b,n+'_Louver',(x,1.02+j*.045,z+.37),(w*.68,.018,.018),BLACK,0)

def exchange_train(b):
 x=-3.9;z=6.2;length=3.7;r=.43
 equipment_base(b,'ExchangeRack',x,z,4.5,1.7)
 for xx in [-5.25,-2.55]:
  for zz in [z-.57,z+.57]:column(b,'ExchangeRack_Post',xx,zz,.68,3.15,.11,BLACK,False)
  for yy in [1.07,2.37]:b.beam('ExchangeRack_Crossbar',(xx,yy,z-.62),(xx,yy,z+.62),.13,BLACK)
 for j,y in enumerate([1.55,2.85]):
  n='Exchanger'+str(j+1);b.cyl(n+'_Shell',(x,y,z),r,length,STEEL,axis='x',n=lod_pick(b,56,36,20))
  for xx in [x-length/2,x+length/2]:
   flange(b,n+'_ChannelFlange',(xx,y,z),'x',r+.11,.12,lod_pick(b,16,0,0),STEEL)
   b.cyl(n+'_EndCover',(xx+(-.09 if xx<x else .09),y,z),r*.94,.12,STEEL,axis='x',n=lod_pick(b,48,28,16))
  for xx in [-5.25,-2.55]:
   # Split saddle lower half; bearing intersects shell intentionally, legs reach crossbar.
   box(b,n+'_Saddle',(xx,y-r-.13,z),(.20,.30,.68),BLACK)
   ring(b,n+'_RetainingBand',(xx,y,z),'x',r,.045,BLACK)
  for xx in [-5.4,-2.4]:nozzle(b,n+'_ColdSide'+str(xx),(xx,y,z+.40),(xx,y,z+.68),.105,n+'_Shell')
  nozzle(b,n+'_ChannelWest',(x-length/2-.15,y,z),(x-length/2-.37,y,z),.10,n+'_EndCover')
  nozzle(b,n+'_ChannelEast',(x+length/2+.15,y,z),(x+length/2+.37,y,z),.10,n+'_EndCover')
  if b.lod!='far':
   for yy in [-.20,0,.20]:route(b,n+'_InsulationSeam',[(x-length*.44,y+yy,z+math.sqrt(r*r-yy*yy)+.003),(x+length*.44,y+yy,z+math.sqrt(r*r-yy*yy)+.003)],.008,STEEL)


def separator(b,n,x,z,r,y0,y1):
 for dx,dz in [(-r*.65,-r*.65),(r*.65,-r*.65),(0,r*.7)]:foot(b,n,x+dx,z+dz,.65,.20)
 for dx,dz in [(-r*.65,-r*.65),(r*.65,-r*.65),(0,r*.7)]:column(b,n+'_Leg',x+dx,z+dz,.7,y0,.07,BLACK,False)
 b.cyl(n+'_Shell',(x,(y0+y1)/2,z),r,y1-y0,STEEL,n=lod_pick(b,48,28,18));dome(b,n+'_Head',x,z,r,y1,h=r*.48);dome(b,n+'_Bottom',x,z,r,y0,False,h=r*.35)
 for yy in [y0,y1]:ring(b,n+'_Seam',(x,yy,z),'y',r)
 zz=z+r+.18
 route(b,n+'_LevelBridle',[(x,y0+.2,z+r-.02),(x,y0+.2,zz),(x,y1-.15,zz),(x,y1-.15,z+r-.02)],.025)
 gauge(b,'Accent_Instrumentation_'+n,(x+.13,(y0+y1)/2,zz),'z',.10,stem=.09,m=STEEL)
 box(b,'Accent_Instrumentation_'+n+'_Level',(x,(y0+y1)/2,zz+.05),(.09,(y1-y0)*.6,.07),BLACK)
 box(b,'Accent_Instrumentation_'+n+'_Display',(x,(y0+y1)/2,zz+.09),(.04,.15,.015),led_teal,0)
 for yy in [y0+.35,y1-.35]:flange(b,n+'_LevelUnion',(x,yy,zz),'y',.055,.055,0,STEEL)
 nozzle(b,n+'_In',(x-r,y0+.65,z),(x-r-.25,y0+.65,z),.11,n+'_Shell')
 nozzle(b,n+'_Top',(x,y1+r*.43,z),(x,y1+r*.43+.28,z),.10,n+'_Head')
 nozzle(b,n+'_Liquid',(x,y0-r*.30,z),(x,y0-r*.30-.22,z),.08,n+'_Bottom')

def compressor(b):
 equipment_base(b,'Compressor',3.9,6.2,4.0,2.3)
 b.cyl('Compressor_SilverStage',(2.55,1.28,6.2),.42,1.0,STEEL,axis='x',n=lod_pick(b,48,28,18))
 for x in [2.05,2.55,3.05]:flange(b,'Compressor_StageFlange',(x,1.28,6.2),'x',.48,.09,lod_pick(b,12,0,0),STEEL)
 for x in [2.2,2.8]:box(b,'Compressor_Foot',(x,.88,6.2),(.25,.35,.65),BLACK)
 motor(b,'CompressorDrive',4.25,1.28,6.2,1.35,.36)
 b.cyl('Accent_DriveGuard',(3.45,1.28,6.2),.27,.65,safety_yellow,axis='x',n=24)
 if b.lod=='near':
  for j in range(9):ring(b,'DriveGuard_Slots',(3.17+j*.07,1.28,6.2),'x',.274,.015,BLACK)
 for z in [5.25,7.15]:
  rounded_box(b,'CompressorEnclosure',(4.7,1.55,z),(1.65,1.75,.25))
  box(b,'CompressorGreenPanel',(4.7,1.55,z+(.14 if z>6 else -.14)),(1.35,1.3,.025),blue)
  for j in range(lod_pick(b,14,8,4)):
   box(b,'CompressorLouver',(4.7,1.05+j*.065,z+(.16 if z>6 else -.16)),(1.10,.026,.02),BLACK,0)
 rounded_box(b,'CompressorTop',(4.7,2.45,6.2),(1.65,.12,2.15))
 nozzle(b,'CompressorSuction',(2.3,1.66,6.2),(2.3,2.0,6.2),.13,'Compressor_SilverStage')
 nozzle(b,'CompressorDischarge',(2.85,1.66,6.2),(2.85,2.0,6.2),.11,'Compressor_SilverStage')
 control_cabinet(b,'DriveController',5.6,3.6,.95,1.65)

def cooler(b):
 x=-3.75;z=1.0
 for xx in [x-1.1,x+1.1]:
  for zz in [z-.60,z+.60]:foot(b,'Cooler',xx,zz,.48,.32);column(b,'Cooler_Post',xx,zz,.53,2.8,.10,BLACK,False)
 box(b,'AirCooler_Core',(x,2.65,z),(2.45,.35,1.4),blue)
 for j in range(lod_pick(b,35,18,8)):box(b,'AirCooler_Fin',(x-1.13+j*2.26/max(1,lod_pick(b,35,18,8)-1),2.65,z),(.022,.34,1.44),STEEL,0)
 for xx in [x-.60,x+.60]:
  b.cyl('AirCooler_FanShadow',(xx,2.86,z),.53,.06,BLACK,n=32)
  ring(b,'AirCooler_FanRing',(xx,2.92,z),'y',.52,.08,BLACK)
  for j in range(lod_pick(b,5,4,3)):
   theta=j*math.tau/lod_pick(b,5,4,3);b.beam('AirCooler_FanBlade',(xx,2.91,z),(xx+.44*math.cos(theta),2.91,z+.44*math.sin(theta)),.13,STEEL)
  for rr in [.17,.30,.42,.51]:ring(b,'AirCooler_FanGuard',(xx,2.99,z),'y',rr,.016,BLACK)
 nozzle(b,'CoolerIn',(-5.0,2.65,z),(-5.25,2.65,z),.10,'AirCooler_Core');nozzle(b,'CoolerOut',(-2.50,2.65,z),(-2.25,2.65,z),.10,'AirCooler_Core')

def heater(b):
 x=-5.25;z=3.25;equipment_base(b,'FeedHeater',x,z,1.7,2.0)
 rounded_box(b,'FeedHeater_InsulatedBody',(x,1.8,z),(1.45,2.2,1.65),LAG)
 for zz in [z-.86,z+.86]:
  box(b,'FeedHeater_ServiceDoor',(x,1.8,zz),(1.3,2.02,.06),CAB)
  box(b,'FeedHeater_GreenPanel',(x,1.8,zz+(.04 if zz>z else -.04)),(.98,1.5,.03),blue)
  for j in range(lod_pick(b,15,8,4)):box(b,'FeedHeater_Louver',(x,1.2+j*.075,zz+(.06 if zz>z else -.06)),(.80,.028,.025),BLACK,0)
 nozzle(b,'HeaterFeed',(-4.54,2.30,z),(-4.28,2.30,z),.10,'FeedHeater_InsulatedBody');nozzle(b,'HeaterOut',(-5.25,2.90,z),(-5.25,3.20,z),.105,'FeedHeater_InsulatedBody')
 b.cyl('HeaterFlue',(x-.40,3.75,z-.35),.16,1.7,STEEL,n=24);ring(b,'HeaterFlueCollar',(x-.4,3.1,z-.35),'y',.18,.1,BLACK)
 b.cyl('HeaterFlueCowl',(x-.4,4.64,z-.35),.23,.15,BLACK,n=24)
 # Connect west heat anchor via isolated insulated adjacency sleeve, outside service aisle.
 pp=port_back('heat_in');box(b,'HeatReceiverSleeve',((pp[0]-5.98)/2,1.05,3),(abs(pp[0]+5.98),.75,.75),LAG)
 box(b,'HeatReceiverElbow',(-5.98,1.05,3.13),(.28,.75,.75),LAG)


def pipe_rack(b):
 for z in [1.0,3.5,7.0]:
  for x in [-1.1,1.15]:foot(b,'PipeRack',x,z,.48,.32);column(b,'PipeRack_Post',x,z,.54,3.7,.12,BLACK,False)
  b.beam('PipeRack_Header',(-1.1,3.7,z),(1.15,3.7,z),.16,BLACK)
 for x in [-1.1,1.15]:b.beam('PipeRack_Longitudinal',(x,3.62,1),(x,3.62,7),.13,BLACK)
 # Low cable trough along west equipment edge with closed drop into each cabinet.
 for z in [-.3,2,4.2]:
  foot(b,'CableTraySupport',-5.98,z,.45,.2);column(b,'CableTray_Post',-5.98,z,.5,2.45,.05,BLACK,False)
  b.beam('CableTray_Cantilever',(-5.98,2.45,z),(-6.42,2.45,z),.04,STEEL)
 for x in [-6.42,-6.18]:b.beam('CableTray_Rail',(x,2.45,-.6),(x,2.45,4.5),.035,STEEL)
 batch(b,'CableTray_Rungs',[((-6.3,2.45,-.6+j*.18),(.24,.025,.025)) for j in range(lod_pick(b,29,15,8))],STEEL)
 for x in [-6.36,-6.30,-6.24]:route(b,'CableTray_Cable',[(x,2.47,-.6),(x,2.47,4.5)],.012,BLACK)


def service_supports(b):
 for z in [-4.8,-2.4,.0,2.5]:
  foot(b,'HeaterTransferSupport',-4.7,z,.48,.23);column(b,'HeaterTransferSupport_Post',-4.7,z,.53,4.97,.055,BLACK,False)
  box(b,'HeaterTransferSupport_Shoe',(-4.7,4.98,z),(.18,.04,.17),BLACK)
 for z in [-4.8,-1.8,1.4,4.3,7.6]:
  foot(b,'ReliefSupport',4.8,z,.48,.2);column(b,'ReliefSupport_Post',4.8,z,.53,2.63,.045,BLACK,False)

 for z in [-8,-5.5,-3,.0,2.3,4.7,7.1]:
  foot(b,'WestFeedSupport',-5.98,z,.43,.18)
  column(b,'WestFeedSupport_Post',-5.98,z,.48,1.4,.045,BLACK,False)
  b.beam('WestFeedSupport_Upper',(-6.52,1.42,z),(-5.98,1.42,z),.05,BLACK)
  b.beam('WestFeedSupport_Lower',(-6.30,.96,z),(-5.98,.96,z),.04,BLACK)
 for z in [1,3.5,7]:
  for x in [-1.1,1.15]:column(b,'PipeRack_UpperPost',x,z,3.7,4.1,.06,BLACK,False)
  b.beam('PipeRack_UpperRail',(-1.1,3.80,z),(1.15,3.80,z),.05,BLACK)

def circuits(b):
 # Cold oil/process-gas combine deliberately at the lower exchanger shell-side inlet.
 p=port_back('feed_area__oil_feed');conn(b,'OilFeed',[p,(p[0],.65,-9.35),(-6.42,.65,-9.35),(-6.42,1.55,-9.35),(-6.42,1.55,7.35),(-5.4,1.55,7.35),(-5.4,1.55,6.88)],.10)
 p=port_back('feed_area__process_gas');conn(b,'ProcessGasFeed',[p,(p[0],.65,-9.60),(-6.17,.65,-9.60),(-6.17,1.05,-9.60),(-6.17,1.05,7.35),(-6.17,1.55,7.35)],.07)
 conn(b,'ColdExchangeSeries',[(-2.4,1.55,6.88),(-2.4,1.55,7.35),(-2.4,2.85,7.35),(-2.4,2.85,6.88)],.10)
 conn(b,'ColdExchangeToHeater',[(-5.4,2.85,6.88),(-5.4,2.85,7.65),(-3.7,2.85,7.65),(-3.7,3.85,7.65),(-3.7,3.85,3.25),(-3.7,2.30,3.25),(-4.28,2.30,3.25)],.10)
 # Feed/interstage risers each occupy their own pair-local X/Z lane, never a common header.
 conn(b,'HeaterToStage1',[(-5.25,3.20,3.25),(-5.25,3.65,3.25),(-4.7,3.65,3.25),(-4.7,3.65,-5),(-.2,3.65,-5),(-.2,3.65,-6.6),(-.2,12.95,-6.6),(-1.12,12.95,-6.6),(-1.12,12.62,-6.6)],.105)
 for k,(start,end) in enumerate(zip(CENTRES,CENTRES[1:])):
  x,z=start;xx,zz=end;sgn=1 if z<-5 else -1;outz=z+sgn*1.27;outy=1.8;lane=.23 if xx>0 else -.2;low=.75+k*.23
  conn(b,'Interstage'+str(k+1),[(x,outy,outz),(x,outy,outz+sgn*.35),(x,low,outz+sgn*.35),(lane,low,outz+sgn*.35),(lane,low,zz),(lane,12.95,zz),(xx+.43,12.95,zz),(xx+.43,12.62,zz)],.095)
 # Final effluent uses an east service lane and two exchanger tube sides in series.
 conn(b,'HotEffluentToExchanger',[(1.55,2.4,-4.72),(1.55,2.4,-5.10),(2.6,2.4,-5.10),(2.6,.9,-5.10),(2.6,.9,.3),(2.6,3.88,.3),(.65,3.88,.3),(.65,3.88,6.2),(-1.1,3.88,6.2),(-1.1,2.85,6.2),(-1.68,2.85,6.2)],.10)
 conn(b,'HotExchangeSeries',[(-6.12,2.85,6.2),(-6.48,2.85,6.2),(-6.48,1.55,6.2),(-6.12,1.55,6.2)],.10)
 conn(b,'HotExchangerToSeparator',[(-1.68,1.55,6.2),(-1.30,1.55,6.2),(-1.30,2.25,6.2),(-1.30,2.25,5.25),(-1.30,3.90,5.25),(-3.30,3.90,5.25),(-3.30,1.85,5.25),(-3.30,1.85,4.45),(-2.85,1.85,4.45)],.10)
 conn(b,'HotVapourToCooler',[(-2,4.088,4.45),(-2,4.38,4.45),(-6.0,4.38,4.45),(-6.0,4.38,1),(-6.0,2.65,1),(-5.25,2.65,1)],.10)
 conn(b,'CoolerToColdSeparator',[(-2.25,2.65,1),(-1.65,2.65,1),(-1.65,2.65,1.7),(-2.9,2.65,1.7),(-2.9,1.75,1.7),(-2.9,1.75,2.6),(-2.5,1.75,2.6)],.08)
 conn(b,'ColdGasToCompressor',[(-1.8,3.2735,2.6),(-1.8,3.95,2.6),(.2,3.95,2.6),(.2,3.95,6.2),(2.3,3.95,6.2),(2.3,2.0,6.2)],.12)
 conn(b,'RecycleHeader',[(2.85,2.0,6.2),(2.85,4.20,6.2),(.9,4.20,6.2),(.9,4.20,-5),(.9,10.4,-5)],.10)
 separator(b,'HydrogenKnockout',3.5,2.2,.35,1.0,2.25)
 p=port_back('feed_area__hydrogen_makeup');conn(b,'MakeupHydrogen',[p,(p[0],.65,-9.45),(5.2,.65,-9.45),(5.2,.65,2.95),(2.6,.65,2.95),(2.6,1.65,2.95),(2.6,1.65,2.2),(2.9,1.65,2.2)],.07)
 conn(b,'MakeupToRecycle',[(3.5,2.6805,2.2),(3.5,4.2,2.2),(.9,4.2,2.2)],.07)
 conn(b,'KnockoutDrain',[(3.5,.675,2.2),(3.5,.43,2.2),(3.5,.43,8.5),(0,.43,8.5),(0,.48,9.15)],.025)
 for i,(x,z) in enumerate(CENTRES):
  yy=4.5+i*1.4;side_z=z+(1.05 if z<-5 else -1.05);tipz=side_z+(.25 if z<-5 else -.25)
  nozzle(b,'Quench'+str(i),(x,yy,side_z),(x,yy,tipz),.065,'Hero_Reactor'+str(i+1)+'_Shell')
  conn(b,'QuenchBranch'+str(i),[(.9,yy,-5),(x,yy,-5),(x,yy,tipz)],.065)
  valve(b,'QuenchControl'+str(i),(x,yy,(tipz-5)/2),'z',.065,stem='x',stem_length=.18,m=STEEL)
 # Relief tips follow each pair's dedicated inner service bay; vertical header offset Z from process risers.
 for i,(x,z) in enumerate(CENTRES):
  tip=nozzle(b,'Relief'+str(i),(x,12.27,z-.43),(x,12.62,z-.43),.045,'Hero_Reactor'+str(i+1)+'_GreenHead')
  lanez=z-.43
  conn(b,'ReliefBranch'+str(i),[tip,(x,12.90,lanez),(0,12.90,lanez),(0,10.5,lanez),(0,10.5,-5.3)],.04)
 conn(b,'ReliefCollector',[(0,10.5,-5),(0,3.45,-5),(0,3.45,.5),(1.35,3.45,.5),(1.35,.65,.5),(1.35,.65,8.7)],.05)
 p=port_back('product_area__distillate');conn(b,'Distillate',[(-2,.80,4.45),(-2,.65,4.45),(-1.45,.65,4.45),(-1.45,.65,8.8),(p[0],.65,8.8),(p[0],.65,8.8),p],.055)
 p=port_back('product_area__sour_water');conn(b,'SourWater',[(-1.8,.745,2.6),(-1.8,.48,2.6),(-.5,.48,2.6),(-.5,.48,9.15),(p[0],.48,9.15),(p[0],.65,9.15),p],.045)
 p=port_back('product_area__purge_gas');conn(b,'GasPurge',[(.2,3.95,3.4),(1.35,3.95,3.4),(1.35,.65,3.4),(1.35,.65,8.7),(p[0],.65,8.7),(p[0],.65,8.7),p],.045)
 nozzle(b,'ColdHydrocarbon',(-1.35,1.35,2.6),(-1.1,1.35,2.6),.065,'ColdSeparator_Shell')
 conn(b,'ColdLiquidRecovery',[(-1.1,1.35,2.6),(-.8,1.35,2.6),(-.8,.65,2.6),(-.8,.65,4.45),(-1.45,.65,4.45)],.045)
 for n,x,y,z,axis in [('FeedIsolation',-6.42,1.55,3.9,'z'),('RecycleIsolation',3.2,4.2,4.8,'z'),('ProductLetdown',-1.45,.65,7.5,'z')]:
  valve(b,n,(x,y,z),axis,.065,stem='y',stem_length=.35,wheel_r=.14,m=STEEL)
  box(b,'Accent_Instrumentation_'+n+'_Positioner',(x+.12,y+.45,z),(.15,.15,.14),blue)

def build(b):
 slab(b)
 for i,(x,z) in enumerate(CENTRES):main_vessel(b,i+1,x,z)
 tower_access(b);exchange_train(b);compressor(b);cooler(b);heater(b)
 separator(b,'HotSeparator',-2,4.45,.60,1.2,3.55)
 separator(b,'ColdSeparator',-1.8,2.6,.45,1.1,2.8)
 for x,z in [(-5.2,-1),(-5.2,-2.5)]:control_cabinet(b,'ProcessControl',x,z,1.2,1.9)
 pipe_rack(b);service_supports(b);circuits(b)
 stack_light(b,'Accent_Instrumentation_Trip',(-4,11.55,-8.8),('red',),pole=.25)
export_candidate(build,port_markers())
Path(a.output,'engineering-layout.json').write_text(json.dumps({'asset':SPEC['id'],'footprint_m':[14,20],'stairs':STAIRS,'routes':ROUTES,'seats':SEATS,'top_platform':{'height':11.55,'bounds':[-4.1,4.1,-8.9,-.05],'cutout_radius':1.15,'vessel_radius':1.05},'notes':'Static staged pressure plant. Detailed route/mesh/access audits and visual review required.'},indent=2))
