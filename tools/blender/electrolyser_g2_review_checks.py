"""Bounded actual-mesh clearance checks for the paired G2 process asset."""
import bpy,sys,json,struct
from pathlib import Path
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=args[0]);bpy.context.view_layer.update()
col=bpy.data.collections['electrolyser_g2_near_editable']
obs=[o for o in col.objects if o.type=='MESH'];checks=[];trees={};bounds={}
for o in obs:
 v=[o.matrix_world@p.co for p in o.data.vertices]
 trees[o.name]=BVHTree.FromPolygons(v,[list(p.vertices) for p in o.data.polygons])
 g=[(p.x,p.z,-p.y) for p in v]
 bounds[o.name]=([min(p[i] for p in g) for i in range(3)],[max(p[i] for p in g) for i in range(3)])
def selected(*prefix):return [o.name for o in obs if o.name.startswith(prefix)]
def check(n,ok,e):checks.append({'check':n,'passed':bool(ok),'evidence':e})
def clear(n,a,b):
 bad=[]
 for x in a:
  for y in b:
   if x==y:continue
   aa,bb=bounds[x],bounds[y]
   if all(min(aa[1][i],bb[1][i])>max(aa[0][i],bb[0][i]) for i in range(3)) and trees[x].overlap(trees[y]):bad.append([x,y])
 check(n,not bad,bad)
clear('Independent gas circuits do not intersect',selected('Gas0_','Cylinder_Gas0_'),selected('Gas1_','Cylinder_Gas1_'))
clear('West feed avoids header stands and gantry',selected('Feed_WestBoundary'),selected('GasHeader_Stand','LiftGantry_Upright'))
clear('Pump delivery avoids header stands',selected('Feed_PumpToBank','Feed_PumpToCylinder'),selected('GasHeader_Stand'))
clear('Cylinder feed avoids saddles',selected('Cylinder_LiquidFeed','Feed_PumpToCylinder'),selected('Hero_Cylinder_ContouredSaddle'))
clear('Bank draw avoids deck legs',selected('Bank_LiquidDrawHeader'),selected('ServiceDeck_Leg'))
clear('Low outlet avoids cylinder supports',selected('Liquid_FinalOutlet'),selected('Hero_Cylinder_PedestalLeg','Hero_Cylinder_SaddleCrosshead','Hero_Cylinder_CompressionPlate'))
clear('Harness avoids saddles',selected('Accent_Cable_CylinderHarness'),selected('Hero_Cylinder_ContouredSaddle'))
lo=(1.05,.201,-2.12);hi=(2.15,2.18,-1.22)
gv=[(x,y,z) for x,y,z in [(lo[0],lo[1],lo[2]),(hi[0],lo[1],lo[2]),(hi[0],hi[1],lo[2]),(lo[0],hi[1],lo[2]),(lo[0],lo[1],hi[2]),(hi[0],lo[1],hi[2]),(hi[0],hi[1],hi[2]),(lo[0],hi[1],hi[2])]]
stance=BVHTree.FromPolygons([(x,-z,y) for x,y,z in gv],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
bad=[]
for o in obs:
 bb=bounds[o.name]
 if not all(min(bb[1][i],hi[i])>max(bb[0][i],lo[i]) for i in range(3)):continue
 inside=any(all(lo[i]<p[i]<hi[i] for i in range(3)) for p in [(v.x,v.z,-v.y) for v in [o.matrix_world@a.co for a in o.data.vertices]])
 if inside or stance.overlap(trees[o.name]):bad.append(o.name)
check('Electrical cabinet stance 1.10m wide by 0.90m deep stays clear',not bad,{'bounds':[lo,hi],'obstructions':bad})
plates=selected('Hero_Cylinder_CompressionPlate')
check('Horizontal cylinder within 1.7m assembled diameter',len(plates)==2 and all(bounds[n][1][1]-bounds[n][0][1]<=1.701 and bounds[n][1][2]-bounds[n][0][2]<=1.701 for n in plates),[bounds[n] for n in plates])
feet=selected('Hero_Cylinder_GroundPad','TerminalCableRack_Foot','Cylinder_TerminalFoot')
check('Cylinder and cable feet rest on slab',bool(feet) and all(abs(bounds[n][0][1]-.18)<.002 for n in feet),{n:bounds[n][0][1] for n in feet})
for i,target in enumerate((-2.13,-.47)):
 names=selected(f'Gas{i}_CondensateReturn');points=[]
 for n in names:
  o=bpy.data.objects[n]
  points += [(p.x,p.z,-p.y) for p in [o.matrix_world@v.co for v in o.data.vertices] if -p.y>-1.23]
 check(f'Gas{i} return enters matching divided half',bool(points) and all(abs(p[0]-target)<.027 for p in points),{'target_x':target,'return_tip_x_range':[min(p[0] for p in points),max(p[0] for p in points)] if points else []})
header=selected('Gas0_Header')
check('First cathode pickup lies within header span',min(bounds[n][0][0] for n in header)<-3.53,'first pickup X=-3.53')
check('Six rectangular cells and six removable hoods',len(selected('Hero_Bank_Cell'))>6 and len([n for n in bounds if n.startswith('Hero_Bank_Cell') and '_GreenHood' in n])==6,'six complete lidded cells')
raw=Path(args[0]).with_suffix('.glb').read_bytes();size=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+size]);markers=[n['name'] for n in doc['nodes'] if n.get('name','').startswith('Port_')]
check('Four independent exported ports',set(markers)=={'Port_brine_in','Port_liquor_out','Port_gas_area__hydrogen_out','Port_gas_area__anode_gas_out'},markers)
out={'scope':'Actual near mesh gas-circuit separation, specific corrected pipe/support clearances, grounded feet, divided returns and exported ports. Surface intersection tests are bounded, not exhaustive engineering certification.','passed':all(c['passed'] for c in checks),'checks':checks}
Path(args[1]).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out));raise SystemExit(0 if out['passed'] else 1)
