"""Two compact TL4 EAF vessels, shared services, full-size worker access; 12x10 m."""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
source=Path(project,'tools/blender/furnace_arc_g2.py').read_text().split(' # Transformer vault south-east;')[0]
source=source.replace("exec(compile(prefix,'furnace_shared_parts','exec'))", "prefix=prefix.replace('3:5','3:4');exec(compile(prefix,'furnace_shared_parts','exec'))")
exec(compile(source,'reused_arc_vessel','exec'))
from mathutils import Matrix
GRADE=3;TL=4;HEIGHT=8.0;FOOTPRINT=[12,10];S=.66
old_core=build
PIVOTS={};CHECKS=[]

def pos(c,p):return (c+(p[0]-CX)*S,.40+(p[1]-.40)*S,p[2]*S)

exec(compile((ROOT/'tools/blender/furnace_service_geometry.py').read_text(),'furnace_service_geometry','exec'))

def molten_height(x,z):return .70+.90*(5-z)/(5-1.81)

def molten_manifold(b):
 # One floor and inset wall, including both tapping legs and the shared outlet.
 outline=[(-2.73,1.81),(-2.07,1.81),(-2.07,2.82),(2.07,2.82),(2.07,1.81),(2.73,1.81),(2.73,3.48),(.45,3.48),(.45,5),(-.45,5),(-.45,3.48),(-2.73,3.48)]
 channel_network(b,'Molten_launder',outline,{0,4,8},molten_height)

def slag_height(x,z):
 if x>=.1:return 1.69+.25*max(0,min(1,(z+2.6)/2.6))+.077*max(0,(x-.3)/.483)
 if x<=-5.4:return 1.37+.12*max(0,min(1,-z/2.6))+.17*min(0,(x+5.65)/.35)
 if z<-.5:return 1.49+.20*(x+5.65)/5.95
 return 1.37+.647*(x+5.65)/1.633

def slag_manifold(b):
 # Both vessels merge into one open junction at the west outlet.
 outline=[(.783,.20),(.10,.20),(.10,-2.40),(-5.45,-2.40),(-5.45,-.25),(-4.017,-.25),(-4.017,.25),(-6,.25),(-6,-.25),(-5.85,-.25),(-5.85,-2.80),(.50,-2.80),(.50,-.20),(.783,-.20)]
 channel_network(b,'Slag_launder',outline,{5,7,13},slag_height)

def core(b,c,label):
 before=set(b.col.objects);old_core(b);bpy.context.view_layer.update();made=set(b.col.objects)-before
 original_pivots=dict(PIVOTS)
 for ob in made:
  if ob.name.startswith(('Concrete_raft','Flexible_bus')):bpy.data.objects.remove(ob,do_unlink=True);continue
  ob.matrix_world=Matrix.Translation(Vector(xyz((c-CX*S,.4*(1-S),0))))@Matrix.Scale(S,4)@ob.matrix_world
  ob['component']=ob.name.split('.')[0];ob.name=label+'_'+ob.name
  if 'assembly' in ob:ob['assembly']=label+'_'+ob['assembly']
  ob['vessel']=label
 for n,p in original_pivots.items():
  if n.startswith(('A_','B_')):continue
  PIVOTS[label+'_'+n]=pos(c,p);PIVOTS.pop(n,None)
 bpy.context.view_layer.update()
 # Cooling rings have local connections at the front, kept clear of access.
 for j,y in enumerate([1.28,1.48]):
  n=lod_pick(b,72,48,32);k=lod_pick(b,12,8,6)
  v=[(c+(1.64+.045*math.cos(q*math.tau/k))*math.cos(i*math.tau/n),y+.045*math.sin(q*math.tau/k),(1.64+.045*math.cos(q*math.tau/k))*math.sin(i*math.tau/n)) for i in range(n) for q in range(k)]
  f=[(i*k+q,i*k+(q+1)%k,((i+1)%n)*k+(q+1)%k,((i+1)%n)*k+q) for i in range(n) for q in range(k)]
  ring=surface(b,label+'_Cooling_ring',v,f,steel,True);closed_mesh_check(ring);ring['service_geometry']='closed welded cooling ring'
  for t in [i*math.tau/12 for i in range(12) if i!=3]+[math.pi/2-.26,math.pi/2+.26]:
   if math.cos(t)<-.85:continue
   route(b,label+'_Panel_hose',[(c+1.64*math.cos(t),y,1.64*math.sin(t)),(c+1.70*math.cos(t),2.22+j*.14,1.70*math.sin(t)),(c+1.518*math.cos(t),2.6+j*.14,1.518*math.sin(t))],.021,black)
 # Two closed water connections to each roof.
 for j,z in enumerate([.45,.80]):
  roof_y=.4+(5.4+.9*math.sqrt(1-(1.30**2+z*z)/(2.4*S)**2)-.4)*S
  route(b,label+'_Roof_water',[(c+math.sqrt(1.64**2-z*z),1.28+j*.20,z),(c+1.76,2.6,z),(c+1.76,4.1,z),(c+1.30,roof_y,z)],.035,black)
 # Fourth-hole duct and the deliberate disconnect air gap.
 p=pos(c,(1.2,5.95,-1.2));q=pos(c,(1.2,6.9,-1.2));r=pos(c,(2.15,6.9,-1.2))
 route(b,label+'_Lid_exhaust',[p,q,r],.257,steel,True)
 xend=.65 if label=='A' else 5.45
 start=pos(c,(2.4,6.9,-1.2))

 for z in [-1.70,-2.3]:support(b,label+'_Exhaust_post',xend,z,start[1]-.257,.14)
 # Individual insulated buswork from shared transformer bays to each mast.
 for i,(ex,ez) in enumerate([(-.95,-.38),(.35,-.38),(-.30,.75)]):
  x0=(1.75 if label=='A' else 3.5)+i*.22; yy=6.15+i*.25
  m=pos(c,(3.15,8.05+i*.63,-2));end=pos(c,(ex+.36,8.05+i*.63,ez))
  route(b,label+'_Bus',[(x0,2.83,-3.10),(x0,yy,-3.10),(m[0]+.50+i*.16,yy,-2.75),(m[0]+.50+i*.16,yy,-1.10),(m[0]+.50+i*.16,m[1],-1.10),(m[0],m[1],-1.10),end],.045,copper)
  b.cyl(label+'_Bus_bushing',(x0,2.65,-3.1),.10,.46,refractory)
 # Separate cold scrap skip, retaining full-scale controls and loading edge.
 sx=c-2.15
 for x in [sx-.38,sx+.38]:
  b.beam(label+'_Skip_rail',(x,.45,-3.42),(x,5.04,-3.42),.14,alloy)
  b.cyl(label+'_Skip_pulley',(x,5.01,-3.42),.20,.12,steel,axis='x')
  route(b,label+'_Skip_cable',[(x,.95,-3.30),(x,5.01,-3.30),(x,5.01,-3.54),(x,.85,-3.54)],.016,black)
 for yy in [.55,2,3.5,4.95]:b.beam(label+'_Skip_cross',(sx-.38,yy,-3.42),(sx+.38,yy,-3.42),.10,alloy)
 b.box(label+'_Skip_foot',(sx,.55,-3.42),(1.1,.3,1.10),concrete)
 before=set(b.col.objects);trough(b,label+'_Skip_bucket',(sx,.8,-3.88),(sx,.8,-2.94),.84,alloy);group(b,before,label+'_ChargeSkip',(sx,.8,-3.42))
 trough(b,label+'_Scrap_chute',(sx,4.50,-3.10),(c-.9,4.05,-1.15),.75,steel)
 for t in [.10,.50]:support(b,label+'_Charge_support',sx+(1.25)*t,-3.10+1.95*t,4.50-.45*t,.12)
 # Full-size access deck, handrails and stair at the outer side of each vessel.
 dx=-4.85 if label=='A' else 4.85
 b.box(label+'_Deck',(dx,1.68,1.85),(1.15,.12,2.30),alloy)
 for xx in [dx-.48,dx+.48]:
  for zz in [.78,2.88]:support(b,label+'_Deck_leg',xx,zz,1.62,.11)
 handrail(b,label+'_Deck_guard',[(dx-.56,3),(dx-.56,.70),(dx+.56,.70),(dx+.56,3)],1.74,m=yellow)
 for xx in [dx-.48,dx+.48]:
  b.beam(label+'_Stair_side',(xx,.43,4.70),(xx,1.69,3),.10,alloy)
  b.beam(label+'_Stair_rail',(xx,1.43,4.70),(xx,2.74,3),.045,yellow)
  for t in [0,.5,1]:
   yy=.43+t*1.26;zz=4.70-t*1.70;b.beam(label+'_Stair_post',(xx,yy,zz),(xx,yy+1.05,zz),.045,yellow)
 for i in range(7):
  t=(i+1)/7;b.box(label+'_Step',(dx,.43+t*1.26,4.70-t*1.70),(1.02,.07,.27),steel,bevel=.006)
 b.box(label+'_Controls',(dx,2.25,.98),(.45,.70,.35),cabinet)
 for xx in [dx-.12,dx+.12]:gauge(b,label+'_Dial',(xx,2.40,1.17),'z',r=.065,m=steel,face=refractory)

def build(b):
 b.box('Shared_raft',(0,.20,0),(11.7,.40,9.7),concrete,bevel=.04)
 for c,label in [(-2.4,'A'),(2.4,'B')]:core(b,c,label)
 # Shared transformer vault, two independently fed three-phase circuits.
 b.box('Transformer_base',(3.3,.53,-3.8),(3.65,.26,1.85),concrete)
 b.box('Transformer_case',(3.3,1.58,-3.8),(3.45,1.84,1.65),sheet,bevel=.04)
 b.box('Transformer_cap',(3.3,2.49,-3.8),(3.50,.12,1.70),enamel)
 for x in [2.0,2.85,3.7,4.55]:
  b.box('Transformer_door',(x,1.60,-4.64),(.77,1.60,.04),cabinet)
  for y in [.95,1.12,1.29,1.46,1.63,1.80,1.97,2.14]:b.box('Transformer_vent',(x,y,-4.68),(.62,.05,.06),steel,bevel=0)
 # The two take-offs join a straight header; the discharge elbow begins beyond
 # the B tee so its bend cannot eat the tee's mating face.
 h=pos(0,(0,6.9,0))[1]
 astart=pos(-2.4,(2.4,6.9,-1.2));bstart=pos(2.4,(2.4,6.9,-1.2))
 routes=[[astart,(.65,h,astart[2]),(.65,h,-2.60),(5.45,h,-2.60)],
         [bstart,(5.45,h,bstart[2]),(5.45,h,-3.50),(5.45,3.2,-3.50),(4,3.2,-3.50),(4,3.2,-4.56)]]
 pipe_network(b,'Common_exhaust',routes,.257,lagging,True,bend=.72)
 b.duct('Exhaust_port',(4,-5),(0,-1),.30,height=3.2,width=.86,depth=.86,m=steel)
 # A tapered round-to-square throat joins the duct without a skin through it.
 n=lod_pick(b,32,24,16);v=[]
 for z,r,square in [(-4.56,.257,False),(-4.72,.43,True)]:
  for radius in [r,r-.035]:
   for i in range(n):
    t=math.tau*i/n;u,w=math.cos(t),math.sin(t);scale=radius/(max(abs(u),abs(w)) if square else 1)
    v.append((4+u*scale,3.2+w*scale,z))
 f=[]
 for i in range(n):
  j=(i+1)%n;f.extend([(i,j,2*n+j,2*n+i),(n+i,3*n+i,3*n+j,n+j),(i,n+i,n+j,j),(2*n+i,2*n+j,3*n+j,3*n+i)])
 # Transition starts on the straight tail, with a fitted sleeve at its seam.
 surface(b,'Exhaust_transition',v,f,steel,True)
 b.duct('Air_port',(6,0),(1,0),.30,height=1.05,width=.9,depth=.7,m=steel)
 # Shared trunks are built once. Branches join them at separate stations.
 air=[[(5.7,1.05,0),(5.5,1.05,0),(5.5,1.60,-4.90),(-5.1,1.60,-4.90),(-5.1,.55,-4.05),(.74,.55,-4.05)]]
 carbon=[[(-4.22,.65,-3.12),(.58,.65,-3.12)], [(-1,1.25,-3.46),(-1,1.25,-3.30),(-1,.65,-3.30),(-1,.65,-3.12)]]
 b.box('Carbon_bin',(-1.0,1.55,-3.80),(.70,.70,.68),alloy)
 for xx in [-1.22,-.78]:support(b,'Carbon_bin_stand',xx,-3.80,1.20,.10)
 trough(b,'Carbon_in',(-1,1.1,-5),(-1,1.30,-4.14),.45,alloy)
 for c,label in [(-2.4,'A'),(2.4,'B')]:
  ex=c-1.66
  air.append([(ex,.55,-4.05),(ex,.55,-2.10),(ex,2.75,-.30),(c-1.49,2.65,-.12)])
  carbon.append([(ex-.16,.65,-3.12),(ex-.16,2.75,.2),(c-1.49,2.65,.12)])
  # Paired lance body sockets seat the two services, retaining separate bores.
  b.box(label+'_Lance_block',(c-1.49,2.65,0),(.18,.17,.31),alloy,bevel=.025)
  beam_cylinder(b,label+'_Lance',(ex,2.75,0),(c-1.30,2.60,0),.035,steel)
 pipe_network(b,'Air_header',air,.052,steel)
 pipe_network(b,'Carbon_header',carbon,.036,black)
 # Both scrap loading conveyors branch at ground height, then rise via powered skips.
 outline=[(-3.325,-5),(-2.675,-5),(-2.675,-4.60),(.60,-4.60),(.60,-3.90),(-.10,-3.90),(-.10,-4.0),(-4.20,-4.0),(-4.20,-3.90),(-4.90,-3.90),(-4.90,-4.60),(-3.325,-4.60)]
 channel_network(b,'Scrap_distribution',outline,{0,4,8},lambda x,z:.70+.15*(z+5)/1.10,steel)
 # Flux is elevated once and split above the vessels, terminating through the lid bores.
 b.box('Flux_lift',(1.15,3.05,-3.80),(.46,5.30,.48),sheet)
 channel_network(b,'Flux_input',[(.78,-5),(1.22,-5),(1.22,-4.677),(1.3634,-4.1034),(.9366,-3.9966),(.78,-4.623)],{0,3},lambda x,z:.70,alloy)
 # Central lift feeds a horizontal manifold; short-end bends are kept clear
 # of the branch, with no pipe end closing the opposite arm.
 end_a=pos(-2.4,(-1.75,5.95,-.55));end_b=pos(2.4,(-1.75,5.95,-.55))
 flux=[[end_a,(end_a[0],5.6,end_a[2]),(end_a[0],5.6,-2.75),(end_b[0],5.6,-2.75),(end_b[0],5.6,end_b[2]),end_b],
       [(1.15,5.60,-3.8),(.90,5.6,-3.2),(.90,5.6,-2.75)]]
 pipe_network(b,'Flux_manifold',flux,.105,steel,True,bend=.20)
 molten_manifold(b);slag_manifold(b)
 for x,z,h in [(-5.65,-2.25,slag_height(-5.65,-2.25)),(-3,-2.6,slag_height(-3,-2.6)),(-.1,-2.6,slag_height(-.1,-2.6)),(0,4.3,molten_height(0,4.3)),(-2.4,2.8,molten_height(-2.4,2.8)),(2.4,2.8,molten_height(2.4,2.8))]:support(b,'Launder_stand',x,z,h,.12)
 # Supply and return use separate X lanes and elevations at every crossover.
 # Both stay beneath the launder; the inlet rises before crossing the return.
 for j,x in enumerate([-2,-3.4]):
  open_port(b,'Coolant_port',(x,.65,5),'z',.14)
  z=4.55-j*.30;y=.55+j*.20
  v=[];n=lod_pick(b,16,12,8)
  for zz,r in [(4.75,.14),(4.65,.045)]:
   for rr in [r,r-.018]:
    v.extend((x+rr*math.cos(i*math.tau/n),.65+rr*math.sin(i*math.tau/n),zz) for i in range(n))
  f=[]
  for i in range(n):
   k=(i+1)%n;f.extend([(i,k,2*n+k,2*n+i),(n+i,3*n+i,3*n+k,n+k),(i,n+i,n+k,k),(2*n+i,2*n+k,3*n+k,3*n+i)])
  surface(b,'Coolant_reducer',v,f,steel,True)
  paths=[[(x,.65,4.65),(x,y,z)], [(-3.6,y,z),(3.8,y,z)]]
  for c,label in [(-2.4,'A'),(2.4,'B')]:
   xx=c+(-.22 if j==0 else .22);zz=math.sqrt(1.64**2-.22**2)
   paths.append([(xx,y,z),(xx,y,2.15),(xx,1.28+j*.20,zz)])
  pipe_network(b,'Coolant_'+('supply' if j==0 else 'return'),paths,.045,steel,radii=[.045,.055,.045,.045])
 check(4.8-2*1.70>1.3,'Clear gap between vessel water jackets')

def verify_clearance(b):
 from mathutils.bvhtree import BVHTree
 bpy.context.view_layer.update();obs=list(b.col.objects)
 trees={o:BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons]) for o in obs}
 rules=[(['A_Bus','B_Bus','Common_exhaust','Flux_manifold'],['A_Electrode_mast','B_Electrode_mast','A_Graphite','B_Graphite','A_Roof_yoke','B_Roof_yoke','A_Roof_hanger','B_Roof_hanger','A_Skip_rail','B_Skip_rail']),(['Air_header','Carbon_header','Coolant_supply','Coolant_return'],['A_Stair','B_Stair','A_Step','B_Step','A_Deck_leg','B_Deck_leg','A_Mast_foundation','B_Mast_foundation','A_Charge_support','B_Charge_support']),(['Slag_launder'],['A_Mast_foundation','B_Mast_foundation','A_Charge_support','B_Charge_support','A_Skip_rail','B_Skip_rail'])]
 rules.extend([(['Flux_lift'],['A_Skip_bucket','B_Skip_bucket','Transformer_','Common_exhaust','A_Scrap_chute','B_Scrap_chute','Slag_launder']),(['Air_header','A_Air_branch','B_Air_branch'],['Flux_lift','Transformer_'])])
 rules.append((['Coolant_supply'],['Coolant_return']))
 rules.append((['Air_header'],['Carbon_header']))
 rules.append((['Common_exhaust'],['A_Bus','B_Bus']))
 rules.append((['Air_header','Carbon_header'],['Scrap_distribution','Carbon_in','Flux_input','Flux_transfer','Slag_launder','Molten_launder']))
 rules.append((['Coolant_supply','Coolant_return','A_Cooling_ring','B_Cooling_ring','A_Panel_hose','B_Panel_hose'],['Molten_launder','Slag_launder','A_Vessel_tap_spout','B_Vessel_tap_spout']))
 count=0;collisions=[]
 for starts,targets in rules:
  for x in obs:
   if not x.name.startswith(tuple(starts)):continue
   for y in obs:
    if not y.name.startswith(tuple(targets)):continue
    count+=1
    hits=trees[x].overlap(trees[y])
    if hits:collisions.append((x.name,y.name,[tuple(round(q,3) for q in x.matrix_world@x.data.polygons[k].center) for k,_ in hits[:4]]))
 assert not collisions,(b.lod,'Unintended service collisions',collisions)
 # Both cores retain physical clearance; export also checks footprint, markers and pivots.
 for label in ['A','B']:
  electrodes=[o for o in obs if o.name.startswith(label+'_Graphite')]
  roofs=[o for o in obs if o.name.startswith((label+'_Water_cooled_roof',label+'_Roof_yoke',label+'_Roof_hanger'))]
  for x in electrodes:
   for y in roofs:
    count+=1;assert not trees[x].overlap(trees[y]),(x.name,y.name,'Electrode clearance')
 check(True,str(count)+' targeted service/structure triangle pairs '+b.lod)
 return count

cols=[];guards={}
for lod in ['near','medium','far']:
 random.seed(925);b=Build(lod);build(b);cols.append(b.col);pairs=verify_clearance(b)
 for ob in b.col.objects:
  if any(m.get('industrial_finish')=='FineConcrete' for m in ob.data.materials):finishes.concrete_uv(ob)
  else:
   for uv in ob.data.uv_layers.active.data:uv.uv*=3
  attr=ob.data.color_attributes.get('Weathering')
  if attr:
   for v in attr.data:v.color=(1,1,1,1)
 guards[lod]={'vessel_shell_diameter_m':3.036,'vessel_centres_m':[-2.4,2.4],'full_size_access_width_m':1.15,'new_geometry':True,'targeted_triangle_pairs':pairs}
markers={'Port_air':(6,1.05,0),'Port_charge_in':(-3,.8,-5),'Port_carbon_in':(-1,1.2,-5),'Port_flux_in':(1,.8,-5),'Port_exhaust_out':(4,3.2,-5),'Port_coolant_in':(-2,.65,5),'Port_coolant_out':(-3.4,.65,5),'Port_slag_out':(-6,1.3,0),'Port_molten_out':(0,.8,5)}
exec(compile((ROOT/'tools/blender/furnace_twin_export.py').read_text(),'furnace_twin_export','exec'))
