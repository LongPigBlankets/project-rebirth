"""Bounded checks of actual editable G1 meshes; not a complete process simulation."""
import bpy, sys, json, struct
from pathlib import Path
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:];bpy.ops.wm.open_mainfile(filepath=argv[0]);bpy.context.view_layer.update()
col=next(c for c in bpy.data.collections if c.name=='electrolyser_g1_near_editable')
obs=[o for o in col.objects if o.type=='MESH'];checks=[]
def bounds(o):
 ps=[o.matrix_world@v.co for v in o.data.vertices];ps=[(p.x,p.z,-p.y) for p in ps]
 return ([min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)])
B={o.name:bounds(o) for o in obs}
def check(name,ok,evidence):checks.append({'check':name,'passed':bool(ok),'evidence':evidence})
def intersects(a,b):return all(min(a[1][i],b[1][i])-max(a[0][i],b[0][i])>.002 for i in range(3))
walls=[o for o in obs if 'SlateLongWall' in o.name or 'SlateEndWall' in o.name]
branches=[o for o in obs if '_FeedBranch' in o.name or '_DrawBranch' in o.name]
for ob in branches:
 cell=ob.name.split('_FeedBranch')[0].split('_DrawBranch')[0];bad=[w.name for w in walls if not w.name.startswith(cell+'_') and intersects(B[ob.name],B[w.name])]
 check(ob.name+' avoids other tanks',not bad,bad)
check('Six individual cell floors',len([o for o in obs if o.name.startswith('Hero_Cell_') and '_Floor' in o.name])==6,'6 required')
check('Twelve split gas covers',len([o for o in obs if '_SplitCover' in o.name])==12,'2 per divided cell')
for prefix in ('BusSupport_Stand','BusGuard_Post','GasHeader_GroundedStand'):
 selected=[o for o in obs if o.name.startswith(prefix)];bottoms=[B[o.name][0][1] for o in selected];check(prefix+' supported base elevations',bool(bottoms) and all(abs(v-(.29 if prefix.startswith('Gas') else .22))<.002 for v in bottoms),bottoms)
bus=[o for o in obs if o.name.startswith('Accent_Copper_Bus')]
term=[o for o in obs if o.name.startswith('Accent_Insulator_BusSupport_BrassTerminal')]
for ob in bus:
 touching=[t.name for t in term if intersects(B[ob.name],B[t.name])]
 check(ob.name+' has physical terminal contact',len(touching)>=4,touching)
props=[o for o in obs if o.name.startswith(('SpareRack_','ServiceStool_'))];south=max(B[o.name][1][2] for o in props)
check('South ground service aisle at least0.9m',2.9-south>=.9,{'clear_m':round(2.9-south,4),'prop_max_z':south,'floor_edge_z':2.9})
glb=Path(argv[0]).with_suffix('.glb').read_bytes();length=struct.unpack_from('<I',glb,12)[0];doc=json.loads(glb[20:20+length]);markers=[n['name'] for n in doc['nodes'] if n.get('name','').startswith('Port_')]
check('Four independent exported port markers',set(markers)=={'Port_brine_in','Port_liquor_out','Port_gas_area__hydrogen_out','Port_gas_area__anode_gas_out'},markers)
result={'scope':'Actual near-source meshes: six cells, split covers, liquid branches, bus contacts, support bases and south access. Not an exhaustive interference or animated sweep check.','checks':checks,'passed':all(c['passed'] for c in checks)}
Path(argv[1]).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failures':[c for c in checks if not c['passed']]}));raise SystemExit(0 if result['passed'] else 1)
