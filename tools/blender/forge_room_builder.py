"""Forge G1/TL2: editable room source and portable LODs, fixed workshop doorway."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from contract_checks import anchors
import industrial_finishes as finishes
import shared_materials
from masonry_uv import shared_planar_uv
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
spec=json.loads((root/'docs/asset-workflow/reviews/forge-g1/scoped-contract.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
m={n:finishes.bind(finishes.material(root,n,'workshop','workshops',2),root,n) for n in ['FineConcrete','ForgedIron','WorkingSteel','ReclaimedSheet']}
def simple(n,c,r=1,metal=0):
 mat=bpy.data.materials.new(n);mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=metal;return mat
brick=shared_materials.material(root,'Shared_Brick','workshop');wood=simple('Workshop_Timber',(.22,.115,.05));coal=simple('Forge_Coal',(.016,.014,.012),.92);water=simple('Forge_QuenchWater',(.055,.08,.065),.24);blue=simple('Forge_MetallurgyBlue',(.07,.14,.20),.67,.25)
ember=simple('Forge_Embers',(.6,.075,.007),.9);bs=ember.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(1,.085,.005,1);bs.inputs['Emission Strength'].default_value=.6
iron=m['ForgedIron'];steel=m['WorkingSteel'];sheet=m['ReclaimedSheet'];concrete=m['FineConcrete']
# Pack the same timber maps the runtime uses, so the editable source also carries them.
nt=wood.node_tree;bs=nt.nodes.get('Principled BSDF')
for suffix,slot in [('Color','Base Color'),('Roughness','Roughness'),('Normal','Normal')]:
 im=bpy.data.images.load(str(root/f'assets/buildings/storage/timber_storage_Storage_Timber_{suffix}.png'));im.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color';im.pack();tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im
 if suffix=='Normal':
  nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.4;nt.links.new(tex.outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],bs.inputs[slot])
 else:nt.links.new(tex.outputs['Color'],bs.inputs[slot])
def bounds(o):
 pts=[(v.co.x,v.co.z,-v.co.y) for v in o.data.vertices];return [min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]
def overlap(a,b,c,d):return all(min(b[i],d[i])-max(a[i],c[i])>.004 for i in range(3))
def build(lod):
 random.seed(290926);col=bpy.data.collections.new('forge_g1_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,iron,concrete);B=b.box
 B('Independent_concrete_raft',(0,.15,2),(4,.3,4),concrete)
 def wall(name,x,z,w,h,axis='x',bottom=.3):
  # Shared texture carries the brick bond, at the established .24 repeats/metre.
  # Preserve random stream for every unchanged timber, coal and metal object.
  ob=B(name,(x,bottom+h/2,z),(w,h,.18) if axis=='x' else(.18,h,w),brick)
  if lod!='far':
   old_bricks=0;rows=round(h/.18)
   for row in range(rows):
    cuts=[-w/2,w/2];start=-w/2+(.20 if row%2 else .4)
    while start<w/2:cuts.append(start);start+=.4
    old_bricks+=len(cuts)-1
   for _ in range(old_bricks*7-6):random.random()
 # Rear leaves the fixed host doorway open, side walls remain below work sightline.
 for x in [-1.43,1.43]:wall('Rear_brick_pier',x,.10,.96,2.52)
 wall('Rear_door_lintel',0,.10,1.90,.32,bottom=2.50)
 B('Rear_iron_lintel',(0,2.475,.10),(1.98,.05,.20),iron)
 for x in [-1.84,1.84]:wall('Side_brick_wall',x,1.98,3.80,.72,axis='z')
 for x in [-1.84,1.84]:
  for z in [.23,3.72]:
   top=3.34-z*.13
   B('Timber_post',(x,(1.02+top)/2,z),(.16,top-1.02,.16),wood)
   B('Post_shoe',(x,1.08,z),(.18,.12,.18),iron)
  b.beam('Eave_beam',(x,3.31,.13),(x,2.82,3.88),.16,wood)
  b.beam('Corner_knee',(x,2.16,3.72),(x,2.83,3.05),.09,wood)
 B('Front_tie',(0,2.85,3.72),(3.75,.15,.16),wood)
 B('Category_fascia',(0,2.95,3.78),(1.45,.16,.055),blue)
 # Roof is split around the chimney aperture, rather than intersecting the stack.
 b.group='Roof'
 hole=(-1.79,-.91,2.81,3.69)
 xs=[-1.97,hole[0],hole[1],1.97];zs=[.03,hole[2],hole[3],3.94]
 def ry(z):return 3.40-z*.13
 for xa,xb in zip(xs,xs[1:]):
  for za,zb in zip(zs,zs[1:]):
   if hole[0]<(xa+xb)/2<hole[1] and hole[2]<(za+zb)/2<hole[3]:continue
   verts=[(x,ry(z)+dy,z) for dy in [-.025,.025] for x,z in [(xa,za),(xb,za),(xb,zb),(xa,zb)]]
   b.mesh('Roof_sheet',verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],sheet)
 for x in [-1.75,-1.30,-.85,-.4,.05,.5,.95,1.4,1.85]:
  ranges=[(.03,2.80),(3.70,3.94)] if hole[0]<x<hole[1] else[(.03,3.94)]
  for z0,z1 in ranges:b.beam('Standing_seam',(x,ry(z0)+.04,z0),(x,ry(z1)+.04,z1),.025,sheet)
 for z in [.3,1.5,2.7]:b.beam('Roof_purlin',(-1.88,ry(z)-.075,z),(1.88,ry(z)-.075,z),.09,wood)
 # The firebrick chimney is independently founded and hollow all the way up.
 b.group='ForgeStack'
 cx,cz=-1.35,3.25
 B('Stack_foundation',(cx,.39,cz),(.94,.18,.94),concrete)
 # North face has an inlet below the roof, coincident with the hood neck.
 for x in [cx-.30,cx+.30]:wall('Stack_side',x,cz,.78,7.92,axis='z',bottom=.48)
 wall('Stack_back',cx,cz+.30,.42,7.92,bottom=.48)
 wall('Stack_front_below_inlet',cx,cz-.30,.42,1.92,bottom=.48)
 wall('Stack_front_above_inlet',cx,cz-.30,.42,5.82,bottom=2.58)
 B('Flue_inlet_lintel',(cx,2.5875,cz-.30),(.50,.025,.20),iron)
 for y in [3.0,5.4,7.8]:
  for x in [cx-.402,cx+.402]:B('Chimney_iron_strap',(x,y,cz),(.022,.055,.82),iron)
  for z in [cz-.402,cz+.402]:B('Chimney_iron_strap',(cx,y,z),(.82,.055,.022),iron)
 # A four-sided rim keeps an open flue mouth. No hidden cap plugging the chimney.
 for x in [cx-.32,cx+.32]:B('Chimney_coping',(x,8.34,cz),(.22,.12,.86),brick)
 for z in [cz-.32,cz+.32]:B('Chimney_coping',(cx,8.34,z),(.42,.12,.22),brick)
 b.group='Static'
 def lump(name,pos,r,mat):
  n=7 if lod=='near' else 5;verts=[]
  for y,scale in [(-.35,.75),(.2,1),(.7,.45)]:
   for k in range(n):
    t=k*math.tau/n;rr=r*scale*random.uniform(.8,1.2);verts.append((pos[0]+rr*math.cos(t),pos[1]+y*r,pos[2]+rr*math.sin(t)))
  faces=[tuple(range(n-1,-1,-1)),tuple(range(2*n,3*n))]
  faces += [(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(2) for k in range(n)]
  return b.mesh(name,verts,faces,mat)
 # Hearth is a lined open pan, supported on four legs and a low cross frame.
 for x in [-1.72,-.70]:
  for z in [1.98,2.76]:B('Hearth_leg',(x,.61,z),(.12,.62,.12),iron)
 B('Ash_tray',(-1.21,.42,2.37),(.88,.055,.60),iron)
 B('Hearth_pan',(-1.21,.96,2.37),(1.30,.12,1.05),iron)
 for x in [-1.83,-.59]:B('Hearth_firebrick_rim',(x,1.095,2.37),(.12,.15,1.05),brick)
 for z in [1.88,2.86]:B('Hearth_firebrick_rim',(-1.21,1.095,z),(1.12,.15,.12),brick)
 B('Coke_bed',(-1.20,1.045,2.35),(1.0,.06,.77),coal)
 for i in range(25 if lod=='near' else 12):
  x=random.uniform(-1.60,-.79);z=random.uniform(2.05,2.70);lump('Coal_lump',(x,1.10,z),random.uniform(.035,.075),ember if i%5==0 else coal)
 # Hollow hood: four independent thin trapezoids; open bottom and open neck.
 low=[(-1.87,1.85,1.86),(-.54,1.85,1.86),(-.54,1.85,2.80),(-1.87,1.85,2.80)]
 high=[(-1.56,2.46,2.61),(-1.14,2.46,2.61),(-1.14,2.46,2.80),(-1.56,2.46,2.80)]
 for i in range(4):
  j=(i+1)%4;pts=[low[i],low[j],high[j],high[i]];ob=b.mesh('Hollow_gathering_hood',pts,[(0,1,2,3)],sheet)
  mod=ob.modifiers.new('Sheet_thickness','SOLIDIFY');mod.thickness=.018;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
 # Hood throat enters a matching open brick aperture, with no intervening cap.
 for x in [-1.569,-1.131]:B('Hood_neck_cheek',(x,2.49,2.79),(.018,.18,.36),sheet)
 B('Hood_neck_crown',(-1.35,2.57,2.79),(.456,.018,.36),sheet)
 B('Hood_neck_front',(-1.35,2.51,2.61),(.42,.10,.018),sheet)
 B('Hood_neck_floor',(-1.35,2.409,2.91),(.42,.018,.22),sheet)
 for x in [-1.78,-.65]:b.beam('Hood_support',(x,1.02,2.78),(x,1.86,2.78),.045,iron)
 # Mechanical hand-crank centrifugal blower; air outlet runs into the hearth side.
 for x in [-1.55,-1.05]:B('Blower_stand',(x,.61,1.02),(.09,.62,.09),iron)
 B('Blower_stand_top',(-1.30,.93,1.02),(.67,.06,.46),iron)
 b.cyl('Blower_casing',(-1.30,1.21,1.02),.27,.24,iron,axis='x')
 b.cyl('Blower_intake_ring',(-1.16,1.21,1.02),.17,.035,steel,axis='x')
 if lod!='far':
  for y in [1.10,1.16,1.22,1.28,1.34]:B('Intake_guard',(-1.135,y,1.02),(.014,.016,.23),iron)
 b.tube('Continuous_blast_pipe',[(-1.30,1.01,1.21),(-1.30,.81,1.38),(-1.30,.79,1.75),(-1.30,.79,2.34),(-1.30,.99,2.34)],.07,iron)
 b.group='Crank'
 b.cyl('Crank_spindle',(-1.52,1.21,1.02),.032,.19,iron,axis='x')
 b.beam('Crank_arm',(-1.61,1.21,1.02),(-1.61,1.39,1.17),.034,iron)
 b.cyl('Crank_grip',(-1.69,1.39,1.17),.04,.16,iron,axis='x')
 b.group='Static'
 # Anvil on a timber stump, with tapered waist and a continuous forged horn.
 b.cyl('Anvil_stump',(.86,.57,2.23),.31,.54,wood)
 B('Anvil_foot',(.86,.89,2.23),(.48,.10,.38),iron)
 b.mesh('Anvil_waist',[(x,y,z) for y,w,d in [(.94,.18,.13),(1.10,.27,.18)] for x,z in [(.86-w,2.23-d),(.86+w,2.23-d),(.86+w,2.23+d),(.86-w,2.23+d)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],iron)
 B('Anvil_work_face',(.86,1.145,2.23),(.65,.09,.36),steel)
 b.mesh('Anvil_horn',[(1.185,1.10,2.10),(1.185,1.10,2.36),(1.185,1.185,2.10),(1.185,1.185,2.36),(1.65,1.14,2.23)],[(0,1,3,2),(0,4,1),(2,3,4),(0,2,4),(1,4,3)],steel)
 # Quench trough has walls and an inset surface, not a solid blue block.
 B('Quench_floor',(1.18,.40,3.27),(1.10,.10,.65),iron)
 for x in [.66,1.70]:B('Quench_side',(x,.63,3.27),(.07,.46,.65),iron)
 for z in [2.98,3.56]:B('Quench_end',(1.18,.63,z),(.99,.46,.07),iron)
 B('Quench_water',(1.18,.72,3.27),(.965,.01,.505),water)
 # Fuel bunker and workbench fit on the right of the through-access aisle.
 B('Coal_bin_floor',(1.40,.36,.77),(.74,.10,.79),wood)
 for x in [1.065,1.735]:B('Coal_bin_side',(x,.60,.77),(.07,.48,.79),wood)
 for z in [.41,1.13]:B('Coal_bin_end',(1.40,.60,z),(.60,.48,.07),wood)
 B('Coal_bin_load',(1.40,.70,.77),(.58,.08,.61),coal)
 for i in range(15 if lod=='near' else 5):lump('Stored_coal',(random.uniform(1.16,1.63),.77,random.uniform(.52,1.02)),.07,coal)
 for x in [1.4,1.77]:
  for z in [1.43,1.88]:B('Vice_bench_leg',(x,.65,z),(.09,.7,.09),wood)
 B('Vice_bench',(1.58,1.03,1.66),(.55,.10,.73),wood)
 B('Vice_body',(1.39,1.16,1.66),(.22,.16,.23),iron)
 for z in [1.54,1.78]:B('Vice_jaw',(1.39,1.28,z),(.25,.08,.045),steel)
 b.cyl('Vice_screw',(1.39,1.15,1.89),.02,.27,steel,axis='z');b.cyl('Vice_handle',(1.39,1.15,2.03),.012,.24,steel)
 for i in range(3):
  z=1.49+i*.15;b.beam('Hung_tongs',(1.78,1.51,z),(1.76,1.08,z+.045),.018,iron)
 for z in [1.38,1.93]:B('Tool_rack_upright',(1.80,1.29,z),(.04,.50,.04),iron)
 B('Tool_rail',(1.80,1.5,1.64),(.09,.06,.64),iron)
 for ob in col.objects:
  if brick in list(ob.data.materials):shared_planar_uv(ob)
 # No equipment or structure may occupy the host doorway and central access strip.
 checks=0;errors=[]
 for ob in col.objects:
  lo,hi=bounds(ob);checks+=1
  if lo[0]<-2.001 or hi[0]>2.001 or lo[2]<-.001 or hi[2]>4.001 or lo[1]<-.001 or hi[1]>8.401:errors.append(ob.name+' outside room')
  if ob.get('assembly')!='ForgeStack' and hi[1]>6.301:errors.append(ob.name+' exceeds ordinary clearance')
  if ob.get('assembly')=='ForgeStack' and (lo[0]<-1.84 or hi[0]>-.86 or lo[2]<2.76 or hi[2]>3.74):errors.append(ob.name+' outside stack allowance')
  if ob.name!='Independent_concrete_raft':
   checks+=1
   if overlap(lo,hi,[-.45,.315,0],[.45,2.44,3.70]):errors.append(ob.name+' obstructs access')
 # Actual roof triangles must not intersect brick chimney triangles.
 from mathutils.bvhtree import BVHTree
 def tree(o):
  o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
 roofs=[o for o in col.objects if o.name.startswith(('Roof_sheet','Standing_seam','Roof_purlin'))]
 stacks=[o for o in col.objects if o.get('assembly')=='ForgeStack']
 for r in roofs:
  rt=tree(r)
  for s in stacks:
   lo,hi=bounds(r);a,d=bounds(s)
   if not overlap(lo,hi,a,d):continue
   checks+=1
   if rt.overlap(tree(s)):errors.append(r.name+' intersects '+s.name)
 # Keep the actual chimney bore open from the inlet to the coping.
 for ob in stacks:
  lo,hi=bounds(ob);checks+=1
  if overlap(lo,hi,[-1.55,2.61,3.05],[-1.15,8.40,3.45]):errors.append(ob.name+' plugs the flue bore')
 posts=[o for o in col.objects if o.name.startswith('Timber_post')]
 sidewalls=[o for o in col.objects if o.name.startswith('Side_brick_wall')]
 for post in posts:
  lo,hi=bounds(post);checks+=1;center=[(lo[i]+hi[i])/2 for i in range(3)]
  supported=False
  for wall_ob in sidewalls:
   a,d=bounds(wall_ob)
   if a[0]<=center[0]<=d[0] and a[2]<=center[2]<=d[2] and abs(d[1]-lo[1])<.015:supported=True
  if not supported:errors.append(post.name+' lacks masonry bearing')
 assert not errors,errors
 return b,{'checks':checks,'failures':errors}
metrics={};checks={};runtime=[];parents={};sources=[]
for lod in ['near','medium','far']:
 b,checks[lod]=build(lod);sources.append(b.col);totals={'triangles':0,'surfaces':0,'parts':len(b.col.objects)}
 for group in sorted({o.get('assembly','Static') for o in b.col.objects}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for src in b.col.objects:
   if src.get('assembly','Static')!=group:continue
   ob=src.copy();ob.data=src.data.copy();scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=group+'_'+lod;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);ob.data.calc_loop_triangles();totals['triangles']+=len(ob.data.loop_triangles);totals['surfaces']+=len(ob.data.materials)
  if group not in parents:
   par=bpy.data.objects.new(group,None);scene.collection.objects.link(par);parents[group]=par;runtime.append(par)
  ob.parent=parents[group];runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod],totals;assert totals['surfaces']<=spec['budget']['surfaces'],totals
anchors(spec,runtime);bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=str(out/'workshop_room_forge.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'workshop_room_forge.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks,'scope':'Bounds, access and roof/stack intersections; visual review still required. Static geometry only.'})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('FORGE_BUILD_COMPLETE',json.dumps(metrics))
