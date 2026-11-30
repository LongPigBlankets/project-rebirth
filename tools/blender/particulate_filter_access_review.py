"""G4 access audit and review-only 1.75 m people. Never exports model geometry."""
import argparse, json, math, runpy, sys, struct
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser();p.add_argument('--build',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);build=Path(a.build);out=build/'access-review';out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(build/'particulate_filter_g4.blend'))
obs=list(bpy.data.collections['particulate_filter_g4_near_editable'].objects)
def bounds(ob):
 pts=[ob.matrix_world@v.co for v in ob.data.vertices];pts=[(v.x,v.z,-v.y) for v in pts]
 return [min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]
boxes={o.name:bounds(o) for o in obs if o.type=='MESH'}
vertices={o.name:[Vector((v.x,v.z,-v.y)) for v in [o.matrix_world@p.co for p in o.data.vertices]] for o in obs if o.type=='MESH'}
trees={o.name:BVHTree.FromPolygons(vertices[o.name],[list(p.vertices) for p in o.data.polygons]) for o in obs if o.type=='MESH'}
def inside(point,tree):
 direction=Vector((.917,.263,.301)).normalized();origin=Vector(point);count=0
 for _ in range(100):
  hit,normal,index,distance=tree.ray_cast(origin,direction,100)
  if hit is None:return count%2==1
  count+=1;origin=hit+direction*.0001
 return False
boxfaces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def objects(prefix):return [(n,lo,hi) for n,(lo,hi) in boxes.items() if n.split('.')[0].startswith(prefix)]
def one(prefix):return objects(prefix)[0][1:]
checks=[]
def expect(value,label,detail=None):checks.append({'check':label,'passed':bool(value),'detail':detail})
flights=[('Access01_Ground','x',4.12,'DoorServiceDeck_deck'),('Access02_Gallery','z',6.70,'EastServiceGallery_deck'),('Access03_Roof','x',7.82,'TopDeck_deck')]
for name,axis,floor,deck in flights:
 ai=0 if axis=='x' else 2;li=2 if axis=='x' else 0
 rungs=objects(name+'_rung');hands=objects(name+'_handhold');plane=sum((lo[ai]+hi[ai])/2 for _,lo,hi in rungs)/len(rungs)
 hand_inner=sorted([(lo[li],hi[li]) for _,lo,hi in hands]);opening=hand_inner[1][0]-hand_inner[0][1]
 dlo,dhi=one(deck);gap=plane-dhi[ai]
 expect(max(hi[1] for _,lo,hi in rungs)<floor-.09,name+': rungs stop below landing',max(hi[1] for _,lo,hi in rungs))
 expect(opening>=.70,name+': actual flared handhold opening >= .70 m',opening)
 expect(min(hi[1] for _,lo,hi in hands)>=floor+1.09,name+': actual handholds >=1.09 m above landing')
 expect(.18<=gap<=.30,name+': actual receiving edge step gap .18–.30 m',gap)
 expect(len(objects(name+'_standoff'))>=6,name+': six physical standoffs')
 expect(len(objects(name+'_bracketbolt'))>=6,name+': near LOD bolted brackets')
padlo,padhi=one('GroundLadderEntryPad')
feet=objects('Access01_Ground_foot');rungs=objects('Access01_Ground_rung')
expect(.24<=min((lo[1]+hi[1])/2 for _,lo,hi in rungs)<=.30,'first rung reachable directly from ground',min((lo[1]+hi[1])/2 for _,lo,hi in rungs))
expect(all(lo[0]>=padlo[0] and hi[0]<=padhi[0] and lo[2]>=padlo[2] and hi[2]<=padhi[2] and abs(lo[1]-padhi[1])<.002 for _,lo,hi in feet),'both ladder foot plates sit completely on the low pad')
raw=(build/'particulate_filter_g4.glb').read_bytes();length=struct.unpack_from('<I',raw,12)[0];glb=json.loads(raw[20:20+length])
expect(not any(n.get('name','').startswith('REVIEW') for n in glb['nodes']),'runtime GLB contains no review people or annotations')
expect(not any(o.name.startswith('REVIEW') for o in obs),'editable source contains no review people or annotations')
# Standing/body positions along the actual turns; .50 shoulder width, .30 depth, 1.75 height.
# All gate leaves, flared handholds and rails remain in the obstacle set.
states=[('ground approach',(3.22,0,2.50),'west'),
 ('first dismount',(2.18,4.12,2.50),'west'),('turn north',(2.25,4.12,2.45),'north'),('next flight foot',(2.25,4.12,2.32),'north'),
 ('gallery dismount',(2.25,6.70,1.70),'north'),('gallery east jog',(2.44,6.70,1.70),'north'),('gallery walk north',(2.44,6.70,1.10),'north'),
 ('roof flight foot',(2.32,6.70,1.10),'west'),('roof dismount',(1.55,7.82,1.10),'west'),('roof aisle',(.40,7.82,1.10),'west')]
def collision(label,pos,facing):
 x,y,z=pos;hx,hz=(.29,.29) if facing=='turn' else ((.15,.25) if facing=='west' else (.25,.15));lo=(x-hx,y+.08,z-hz);hi=(x+hx,y+1.75,z+hz)
 corners=[Vector((xx,yy,zz)) for xx in [lo[0],hi[0]] for yy in [lo[1],hi[1]] for zz in [lo[2],hi[2]]];body=BVHTree.FromPolygons(corners,boxfaces)
 hit=[]
 for name,(a,b) in boxes.items():
  if name.startswith('Internal_'):continue
  if not all(min(hi[i],b[i])-max(lo[i],a[i])>.001 for i in range(3)):continue
  # Narrow phase removes false positives from long bent conduit AABBs; containment stays checked.
  overlap=bool(body.overlap(trees[name]))
  contained=any(all(lo[i]+.001<v[i]<hi[i]-.001 for i in range(3)) for v in vertices[name])
  if overlap or contained or inside(tuple((lo[i]+hi[i])/2 for i in range(3)),trees[name]):hit.append(name)
 expect(not hit,label+': 1.75 m body envelope clear',hit)
 return hit
for name,pos,facing in states:collision(name,pos,facing)
for centre in [(2.18,4.12,2.50),(2.44,6.70,1.10)]:collision('turning envelope '+str(centre),centre,'turn')
for start,end,face in [((2.18,4.12,2.50),(2.25,4.12,2.45),'north'),((2.25,4.12,2.45),(2.25,4.12,2.32),'north'),((2.25,6.70,1.70),(2.44,6.70,1.70),'north'),((2.44,6.70,1.70),(2.44,6.70,1.10),'north'),((2.44,6.70,1.10),(2.32,6.70,1.10),'west')]:
 for k in range(1,8):collision('walk segment '+str(start)+' sample '+str(k),tuple(start[i]+(end[i]-start[i])*k/7 for i in range(3)),face)
# Sample each ascent and each horizontal step-off, not merely endpoints.
for name,axis,floor,deck in flights:
 r=objects(name+'_rung');ai=0 if axis=='x' else 2;li=2 if axis=='x' else 0
 plane=sum((lo[ai]+hi[ai])/2 for _,lo,hi in r)/len(r);lat=sum((lo[li]+hi[li])/2 for _,lo,hi in r)/len(r)
 bottom=min(lo[1] for _,lo,hi in r);face='west' if axis=='x' else 'north'
 for k in range(9):
  y=bottom+(floor-bottom)*k/8;pos=(plane+.22,y,lat) if axis=='x' else (lat,y,plane+.22)
  collision(name+' ascent sample '+str(k),pos,face)
 dest=next(pos for label,pos,f in states if label=={'Access01_Ground':'first dismount','Access02_Gallery':'gallery dismount','Access03_Roof':'roof dismount'}[name])
 start=(plane+.22,floor,lat) if axis=='x' else (lat,floor,plane+.22)
 for k in range(1,8):collision(name+' step-off sample '+str(k),tuple(start[i]+(dest[i]-start[i])*k/7 for i in range(3)),face)
report={'scope':'Actual editable-mesh AABB broad phase plus triangle BVH intersection and containment tests of .50 m shoulder/.30 m depth/1.75 m body envelopes, sampled climbs, exits, platform walks and conservative turning envelopes; includes flared stiles, open gates and railings. Not safety certification or full human motion simulation.','checks':checks,'failures':[c for c in checks if not c['passed']],'passed':all(c['passed'] for c in checks),'states':states,'review_figures_exported':False}
(out/'access-audit.json').write_text(json.dumps(report,indent=2)+'\n');print('ACCESS_AUDIT',len(checks),'checks',len(report['failures']),'failures',json.dumps(report['failures']))
# Use the standard lit/tinted GLB setup, then add figures to this review scene only.
sys.argv=['review_render.py','--','--glb',str(build/'particulate_filter_g4.glb'),'--out',str(out),'--views','none','--finish-environment','--industry','chemistry','--res','1400x1100']
setup=runpy.run_path(str(Path(__file__).with_name('review_render.py')),run_name='__main__');scene=bpy.context.scene;camera=scene.camera
review_col=bpy.data.collections.new('REVIEW_ONLY_PEOPLE_AND_ROUTE');scene.collection.children.link(review_col)
def move(ob):
 for col in list(ob.users_collection):col.objects.unlink(ob)
 review_col.objects.link(ob);return ob
def xyz(q):return Vector((q[0],-q[2],q[1]))
def mat(name,rgba):
 m=bpy.data.materials.new(name);m.diffuse_color=rgba;m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=rgba;m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.6;return m
person_mat=mat('REVIEW Human orange',(1,.24,.035,1));dark=mat('REVIEW boots',(0.035,.045,.06,1));arrowmat=mat('REVIEW route cyan',(.02,.65,1,1));labelmat=mat('REVIEW labels',(1,1,1,1));labelmat.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,1,1,1);labelmat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1
def cube(name,pos,size,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=xyz(pos));ob=move(bpy.context.object);ob.name=name;ob.dimensions=(size[0],size[2],size[1]);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);ob.data.materials.append(material);return ob
def beam(name,start,end,r,material):
 aa,bb=xyz(start),xyz(end);d=bb-aa;bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=r,depth=d.length,location=(aa+bb)/2);ob=move(bpy.context.object);ob.name=name;ob.rotation_euler=d.to_track_quat('Z','Y').to_euler();ob.data.materials.append(material);return ob
def person(pos,facing):
 x,y,z=pos
 def local(side,h,depth):return (x+depth,y+h,z+side) if facing=='west' else (x+side,y+h,z+depth)
 cube('REVIEW torso',local(0,1.23,0),(.27,.56,.45) if facing=='west' else (.45,.56,.27),person_mat)
 cube('REVIEW pelvis',local(0,.90,0),(.23,.20,.34) if facing=='west' else (.34,.20,.23),person_mat)
 for side in [-1,1]:
  beam('REVIEW leg',local(side*.11,.11,0),local(side*.11,.86,0),.07,dark)
  cube('REVIEW boot',local(side*.11,.065,0),(.28,.13,.13) if facing=='west' else (.13,.13,.28),dark)
  beam('REVIEW arm',local(side*.205,1.42,0),local(side*.205,.96,-.015),.045,person_mat)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.13,location=xyz(local(0,1.62,0)));ob=move(bpy.context.object);ob.name='REVIEW head';ob.data.materials.append(person_mat)
def arrow(start,end):
 aa,bb=xyz(start),xyz(end);d=(bb-aa).normalized();beam('REVIEW route',start,end,.025,arrowmat)
 bpy.ops.mesh.primitive_cone_add(vertices=10,radius1=.09,radius2=0,depth=.22,location=bb-d*.06);ob=move(bpy.context.object);ob.rotation_euler=d.to_track_quat('Z','Y').to_euler();ob.data.materials.append(arrowmat)
def label(text,pos):
 curve=bpy.data.curves.new('REVIEW caption','FONT');curve.body=text;curve.size=camera.data.ortho_scale*.022;curve.align_x='CENTER';curve.extrude=.001;ob=bpy.data.objects.new('REVIEW caption',curve);review_col.objects.link(ob);ob.location=camera.location+camera.rotation_euler.to_matrix()@Vector((0,camera.data.ortho_scale*.30,-2));ob.rotation_euler=camera.rotation_euler;curve.materials.append(labelmat)
def render(name,target,eye,scale,figures,arrows,caption):
 for ob in list(review_col.objects):bpy.data.objects.remove(ob,do_unlink=True)
 camera.data.type='ORTHO';camera.data.ortho_scale=scale;camera.location=xyz(eye);camera.rotation_euler=(xyz(target)-camera.location).to_track_quat('-Z','Y').to_euler()
 for pos,facing in figures:person(pos,facing)
 for start,end in arrows:arrow(start,end)
 label(caption,(target[0],target[1]+1.75,target[2]))
 scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
render('01-ground-entry',(2.6,1.45,2.35),(9,5.0,8),5.0,[((3.22,0,2.50),'west')],[((3.35,.25,2.5),(2.95,.25,2.5)),((2.98,.65,2.5),(2.98,2.30,2.5))],'1  Ground approach and first flight')
render('02-middle-dismount',(2.05,4.85,2.1),(9,7.7,9),4.8,[((2.18,4.12,2.50),'west')],[((2.95,4.30,2.50),(2.18,4.30,2.50)),((2.18,4.30,2.45),(2.25,4.30,2.32))],'2  Middle landing: step west, then turn north')
render('03-next-flight-foot',(2.05,4.85,2.1),(9,7.7,9),4.8,[((2.25,4.12,2.32),'north')],[((2.25,4.35,2.32),(2.25,5.75,2.32))],'3  Turn north to the next flight')
render('04-gallery-dismount',(2.20,7.30,1.35),(9,10,9),4.8,[((2.25,6.70,1.70),'north')],[((2.25,6.88,2.32),(2.25,6.88,1.70)),((2.25,6.88,1.70),(2.44,6.88,1.70)),((2.44,6.88,1.70),(2.44,6.88,1.10))],'4  Upper landing: step off, then move east')
render('05-roof-dismount',(1.45,8.40,1.05),(9,11,9),4.8,[((1.55,7.82,1.10),'west')],[((2.32,8.02,1.10),(1.55,8.02,1.10)),((1.55,8.02,1.10),(.55,8.02,1.10))],'5  Step west into the roof service aisle')
render('06-continuous-route',(0,5.2,0),(13,11,16),17.0,[((3.22,0,2.50),'west'),((2.18,4.12,2.50),'west'),((2.25,6.70,1.70),'north'),((1.55,7.82,1.10),'west')],[((2.98,.70,2.5),(2.98,3.80,2.5)),((2.25,4.45,2.32),(2.25,6.3,2.32)),((2.32,6.95,1.1),(2.32,7.65,1.1))],'Ground → doors → service gallery → roof')
print('REVIEW_ONLY_RENDERED',str(out))

if not report['passed']:raise SystemExit(1)
