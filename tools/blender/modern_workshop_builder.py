"""Modern Workshop G3: explicit review build, Godot metres, no game installation.
Standalone Blender mesh construction; shared PBR finishes and mount export.
"""
import argparse, json, math, random, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import industrial_finishes as finishes
import curved_shapes
from contract_checks import anchors
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project);out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
spec=json.loads((root/'docs/asset-workflow/reviews/workshop-g3/scoped-contract.json').read_text());contract=spec['contract']
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene

def simple(name,rgb,rough=.6,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal;return m
mats={n:finishes.bind(finishes.material(root,n,'workshop','workshops',3),root,n) for n in ['FineConcrete','SheetGrey','SatinSteel','DarkAlloy','WorkingSteel','PolishedMetal']}
concrete=mats['FineConcrete'];sheet=mats['SheetGrey'];steel=mats['SatinSteel'];dark=mats['DarkAlloy'];working=mats['WorkingSteel'];chrome=working
orange=simple('Workshop_BlueShell',(.47,.13,.017),.43,.15)
brick=simple('Workshop_Modern_Brick',(.26,.115,.065),.94)
mortar=simple('Workshop_Mortar',(.19,.17,.14),.96)
glass=simple('Workshop_Monitor_Glass',(.025,.07,.085),.22,.22)
black=simple('Workshop_CableBlack',(.018,.023,.025),.84)
yellow=simple('Workshop_SafetyYellow',(.70,.38,.025),.56)
# All objects have metre-based UVs and only subtle, deterministic surface variation.
def xyz(v):return(v[0],-v[2],v[1])
class Build:
 def __init__(self,lod):
  self.lod=lod;self.group='Static';self.col=bpy.data.collections.new('modern_workshop_'+lod+'_editable');scene.collection.children.link(self.col)
 def mesh(self,name,verts,faces,mat):
  me=bpy.data.meshes.new(name);me.from_pydata([xyz(v) for v in verts],[],faces);me.materials.append(mat);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update();ob=bpy.data.objects.new(name,me);self.col.objects.link(ob);ob['assembly']=self.group
  uv=me.uv_layers.new(name='Surface');weather=me.color_attributes.new(name='Weathering',type='FLOAT_COLOR',domain='CORNER')
  for f in me.polygons:
   axes=[i for i in range(3) if i!=max(range(3),key=lambda k:abs(f.normal[k]))]
   value=random.uniform(.96,1.0)
   for li in f.loop_indices:
    co=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(co[axes[0]],co[axes[1]]);weather.data[li].color=(value,value,value,1)
  if mat==concrete:
   finishes.concrete_uv(ob)
   for c in weather.data:c.color=(1,1,1,1)
  return ob
 def box(self,n,p,s,m=steel):
  verts=[(p[0]+x*s[0]/2,p[1]+y*s[1]/2,p[2]+z*s[2]/2) for x,y,z in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
  return self.mesh(n,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)],m)
 def beam(self,n,p,q,w,m=steel,depth=None):
  p,q=Vector(p),Vector(q);axis=(q-p).normalized();ref=Vector((0,1,0)) if abs(axis.y)<.9 else Vector((1,0,0));u=axis.cross(ref).normalized()*w/2;v=axis.cross(u.normalized())*(depth or w)/2
  return self.mesh(n,[tuple(c+su*u+sv*v) for c in [p,q] for su,sv in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)],m)
 def cyl(self,n,p,r,length,m=working,axis='y'):
  count=curved_shapes.segments(r,self.lod);i='xyz'.index(axis);j,k=[v for v in range(3) if v!=i];verts=[]
  for d in [-length/2,length/2]:
   for t in range(count):
    v=list(p);v[i]+=d;v[j]+=r*math.cos(t*math.tau/count);v[k]+=r*math.sin(t*math.tau/count);verts.append(v)
  # Winding differs for a Y-axis circle; fix orientation by signed axis order.
  faces=[(t,(t+1)%count,count+(t+1)%count,count+t) for t in range(count)]+[tuple(range(count-1,-1,-1)),tuple(range(count,count*2))]
  if i==1:faces=[tuple(reversed(f)) for f in faces]
  ob=self.mesh(n,verts,faces,m);curved_shapes.smooth(ob);return ob
 def path(self,n,points,r,m=black):
  # Close-set smooth round segments are used only for small flexible cables/hook.
  for p,q in zip(points,points[1:]):
   p,q=Vector(p),Vector(q);ob=self.cyl(n,(0,0,0),r,(q-p).length,m);ob.rotation_euler=(Vector(xyz(q-p))).to_track_quat('Z','Y').to_euler();ob.location=xyz((p+q)/2)

def build(lod):
 random.seed(709153);b=Build(lod);B=b.box
 B('Concrete_raft',(0,.15,0),(8,.30,8),concrete)
 for side in [-1,1]:
  for z in [-3.50,0,3.50]:
   B('Stanchion_pad',(side*3.43,.38,z),(.65,.16,.65),concrete)
   B('Column_baseplate',(side*3.43,.49,z),(.51,.06,.51),dark)
   # Universal-column web and two flanges, not a solid black stick.
   B('Column_web',(side*3.43,2.92,z),(.08,4.80,.30),steel)
   for x in [-.17,.17]:B('Column_flange',(side*3.43+x,2.92,z),(.06,4.80,.36),steel)
   if lod=='near':
    for dx in [-.19,.19]:
     for dz in [-.19,.19]:b.cyl('Anchor_nut',(side*3.43+dx,.54,z+dz),.036,.07,dark)
   B('Gantry_bracket',(side*3.28,4.13,z),(.54,.17,.32),steel)
   b.beam('Gantry_bracket_knee',(side*3.43,3.70,z),(side*3.12,4.07,z),.12,steel)
  # Runway is supported at each of three columns, with continuous crane rail.
  B('Runway_web',(side*3.12,4.38,0),(.065,.42,7.1),steel)
  for y in [4.16,4.60]:B('Runway_flange',(side*3.12,y,0),(.32,.07,7.1),steel)
  B('Crane_rail',(side*3.12,4.67,0),(.075,.10,6.90),working)
  for z in [-3.22,3.22]:B('Rail_endstop',(side*3.12,4.83,z),(.23,.32,.15),yellow)
 # Side and north wall openings preserve G2 doorway dimensions exactly.
 for socket in contract['sockets']:
  sid=socket['id'];north=sid.startswith('north');side=-1 if sid.startswith('west') else 1
  def P(u,y,d=0):
   return (socket['position'][0]+u,y,-3.72+d) if north else (side*(3.72-d),y,socket['position'][2]+u)
  def S(w,h,t):return(w,h,t) if north else(t,h,w)
  for u in [-.87,.87]:B('Door_jamb_'+sid,P(u,1.42),S(.14,2.24,.21),dark)
  B('Door_lintel_'+sid,P(0,2.53),S(1.88,.16,.24),steel)
  B('Door_weatherhood_'+sid,P(0,2.69,-.065),S(1.98,.05,.39),sheet)
  # Walkable threshold from wall to exact outer socket boundary.
  B('Door_threshold_'+sid,P(0,.27,-.12),S(1.60,.06,.32),concrete)
  for u in [-.99,.99]:
   B('Room_coupling_lug_'+sid,P(u,2.07,-.14),S(.09,.25,.12),working)
   if lod!='far':B('Coupling_bolt_'+sid,P(u,2.09,-.22),S(.04,.055,.05),dark)
  b.group='BayCover_'+sid
  B('Removable_panel_'+sid,P(0,1.37,-.025),S(1.60,2.13,.055),sheet)
  if lod!='far':
   for u in [-.60,-.30,0,.30,.60]:B('Panel_stiffener_'+sid,P(u,1.37,-.065),S(.028,2.08,.025),sheet)
  b.group='Static'
 # Brick pier strips only BETWEEN doorways; upper wall has continuous cladding.
 for axis,side in [('x',-1),('x',1),('z',-1)]:
  def wall(n,u,y,w,h,thick,mat,offset=0):
   return B(n,(side*(3.72+offset),y,u) if axis=='x' else(u,y,side*(3.72+offset)),(thick,h,w) if axis=='x' else(w,h,thick),mat)
  for lo,hi in [(-3.62,-2.96),(-1.04,1.04),(2.96,3.62)]:
   wall('Masonry_mortar',(lo+hi)/2,1.36,hi-lo,2.12,.19,mortar)
   if lod!='far':
    for row in range(11):
     start=lo-.21*(row%2)
     while start<hi:
      l=max(lo,start);r=min(hi,start+.40)
      if r-l>.025:wall('Masonry_brick',(l+r)/2,.397+row*.19,r-l,.173,.23,brick)
      start+=.415
   else:wall('Masonry_panel',(lo+hi)/2,1.36,hi-lo,2.12,.23,brick)
  wall('Continuous_header',0,2.77,7.44,.28,.22,sheet)
  wall('High_cladding',0,3.28,7.44,.72,.10,sheet)
  wall('Upper_orange_fascia',0,5.05,7.44,.44,.12,orange)
  # Recessed daylight strip above room lintels; short panel divisions.
  for i in range(8):
   u=-3.255+i*.93;wall('Workshop_window',u,4.24,.86,1.10,.035,glass)
   wall('Window_mullion',u-.45,4.24,.045,1.18,.10,steel)
  for y in [3.67,4.81]:wall('Window_rail',0,y,7.44,.06,.12,steel)
  if lod=='near':
   for i in range(30):wall('Wall_profile_rib',-3.6+i*.248,3.28,.025,.70,.14,sheet)
 # Four-metre south goods entrance; doors park within the two side returns.
 for side in [-1,1]:
  B('Gate_pier',(side*3.16,2.30,3.70),(1.10,4.0,.18),sheet)
  B('Gate_jamb',(side*2.12,2.47,3.69),(.16,4.34,.24),dark)
  b.group='GateLeaves'
  # Two telescoping leaves per side close the 4.08m gate without needing an
  # impossible 2m single leaf to park outside the 8m building footprint.
  for leaf in range(2):
   x=side*(2.72+leaf*.45);z=3.82+leaf*.09
   B('Telescoping_gate_leaf',(x,2.33,z),(1.42,3.98,.055),sheet)
   if lod!='far':
    for y in [.60,1.4,2.2,3.0,3.8,4.25]:B('Gate_fold',(x,y,z+.04),(1.42,.028,.025),steel)
    B('Gate_handle',(x-side*.52,1.30,z+.045),(.035,.28,.035),dark)
  b.group='Static'
 B('Gate_header',(0,4.57,3.72),(7.46,.24,.20),steel)
 B('Gate_track',(0,4.42,3.83),(7.64,.09,.12),dark)
 B('Front_orange_band',(0,4.95,3.73),(7.46,.50,.14),orange)
 B('Gate_threshold',(0,.27,3.79),(4.08,.06,.40),concrete)
 # Complete roof, trusses, monitor, ventilation: removable in the review cutaway.
 b.group='Roof'
 for z in [-3.45,0,3.45]:
  B('Roof_tie',(0,5.27,z),(6.94,.14,.16),steel)
  for side in [-1,1]:
   b.beam('Rafter',(side*3.48,5.31,z),(0,6.32,z),.16,steel)
   b.beam('Truss_web',(side*2.8,5.35,z),(side*1.45,5.89,z),.07,dark)
   b.beam('Truss_web',(side*1.45,5.35,z),(0,6.26,z),.07,dark)
   b.beam('Roof_knee',(side*3.43,4.93,z),(side*2.78,5.40,z),.10,steel)
 for side in [-1,1]:
  # Roof slopes run parallel to rafters; lateral profile made from four vertices.
  x0,x1=side*.98,side*3.89;h0,h1=6.16,5.32
  b.mesh('Roof_plane',[(x0,h0,-3.94),(x1,h1,-3.94),(x1,h1,3.94),(x0,h0,3.94),(x0,h0-.055,-3.94),(x1,h1-.055,-3.94),(x1,h1-.055,3.94),(x0,h0-.055,3.94)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],sheet)
  if lod!='far':
   for i in range(20 if lod=='near' else 10):
    z=-3.85+i*7.7/(19 if lod=='near' else 9)
    b.beam('Roof_seam',(x0,h0+.025,z),(x1,h1+.025,z),.025,sheet)
  B('Eaves_gutter',(side*3.91,5.28,0),(.14,.12,7.84),dark)
  for z in [-3.69,3.55]:
   b.cyl('Downpipe',(side*3.91,2.74,z),.045,5.13,sheet)
   for y in [1.2,3.8]:b.beam('Downpipe_clip',(side*3.74,y,z),(side*3.94,y,z),.035,dark)
  for z in [-3.83,-1.28,1.28,3.83]:B('Monitor_post',(side*.98,6.46,z),(.075,.78,.08),steel)
  for y in [6.10,6.83]:B('Monitor_rail',(side*.98,y,0),(.10,.08,7.78),steel)
  if side>0:
   for i in range(6):B('Monitor_pane',(side*.98,6.46,-3.18+i*1.272),(.035,.62,1.20),glass)
  else:
   for i in range(6):B('Monitor_louvre',(side*.98,6.17+i*.105,0),(.14,.057,7.70),orange)
  # Supported overhanging monitor cap.
  b.beam('Monitor_cap',(side*.03,7.06,0),(side*1.13,6.88,0),7.94,sheet,depth=.055)
 for z in [-3.88,3.88]:B('Monitor_end',(0,6.45,z),(1.96,.74,.065),orange)
 # Glazed gable infill beneath the monitor, closing the roof-end triangles.
 for z in [-3.76,3.76]:
  for side in [-1,1]:
   for i in range(4):
    xa=i*.93;xb=(i+1)*.93;ya=6.44-xa*.288;yb=6.44-xb*.288
    b.mesh('Gable_glazing',[(side*xa,5.22,z),(side*xb,5.22,z),(side*xb,yb,z),(side*xa,ya,z),(side*xa,5.22,z+.035),(side*xb,5.22,z+.035),(side*xb,yb,z+.035),(side*xa,ya,z+.035)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)],glass)
    b.beam('Gable_glazing_bar',(side*xb,5.23,z-.02),(side*xb,yb,z-.02),.045,steel)
 # Ridge ventilators: squat mushroom cowls on open sided necks; no animation claim.
 for z in [-2.1,0,2.1]:
  b.cyl('Ventilator_flashing',(0,7.095,z),.30,.06,sheet)
  b.cyl('Ventilator_neck',(0,7.17,z),.17,.13,dark)
  b.cyl('Ventilator_cowl',(0,7.32,z),.31,.12,steel)
 b.group='CraneLongTravel'
 B('Crane_bridge',(0,4.90,.40),(6.26,.30,.30),steel)
 for y in [4.73,5.07]:B('Bridge_flange',(0,y,.40),(6.48,.045,.40),steel)
 for x in [-3.12,3.12]:
  B('End_carriage',(x,4.965,.40),(.27,.13,.95),dark)
  for z in [.08,.72]:b.cyl('Rail_wheel',(x,4.81,z),.09,.15,working,axis='x')
 b.group='CraneCrabAndHoist'
 for z in [.13,.67]:
  B('Trolley_cheek',(.35,4.66,z),(.55,.30,.06),dark)
  for x in [.15,.55]:b.cyl('Trolley_wheel',(x,4.813,z),.06,.08,working,axis='z')
 B('Hoist_trolley',(.35,4.52,.40),(.62,.15,.53),dark)
 b.cyl('Hoist_drum',(.35,4.39,.40),.17,.46,working,axis='x')
 for x in [.22,.48]:b.cyl('Hoist_rope',(x,3.52,.40),.016,1.48,black)
 B('Hook_block',(.35,2.77,.40),(.38,.20,.19),dark)
 # Hook is an actual open curved strip assembled from a swept solid mesh.
 points=[(.35+.15*math.cos(t),2.50+.18*math.sin(t),.40) for t in [math.radians(85+i*25) for i in range(12)]]
 b.path('Hook',points,.035,working)
 b.group='Static'
 # Electric lathe, drill and assembly bench remain inside the door approach strips.
 B('Lathe_base',(-1.65,.51,.25),(1.70,.42,.78),dark)
 for x in [-2.29,-1.02]:B('Lathe_pedestal',(x,.93,.25),(.35,.64,.61),sheet)
 B('Lathe_bed',(-1.65,1.30,.25),(1.72,.16,.51),working)
 B('Lathe_headstock',(-2.25,1.58,.25),(.42,.48,.58),orange)
 b.cyl('Lathe_chuck',(-1.97,1.61,.25),.21,.17,chrome,axis='x')
 B('Lathe_tailstock',(-.96,1.49,.25),(.27,.30,.33),sheet)
 b.cyl('Lathe_workpiece',(-1.53,1.61,.25),.065,.78,working,axis='x')
 B('Lathe_carriage',(-1.42,1.45,.48),(.32,.14,.37),steel)
 b.cyl('Lathe_handwheel',(-1.42,1.37,.79),.12,.04,dark,axis='z')
 B('Drill_foot',(1.73,.39,.10),(.62,.18,.65),dark)
 b.cyl('Drill_column',(1.73,1.35,-.13),.085,1.83,working)
 B('Drill_head',(1.73,2.16,.05),(.45,.34,.70),orange)
 b.cyl('Drill_spindle',(1.73,1.89,.30),.045,.28,chrome)
 B('Drill_table',(1.73,1.42,.16),(.61,.075,.58),working)
 b.beam('Drill_feed',(1.98,2.13,.08),(2.17,1.85,.08),.035,dark)
 B('Workstation_cabinet',(-1.40,.86,-1.63),(1.60,1.08,.69),sheet)
 B('Assembly_bench',(-1.40,1.43,-1.63),(1.76,.07,.81),working)
 if lod!='far':
  for y in [.56,.84,1.12]:
   B('Drawer_face',(-1.40,y,-1.26),(1.43,.24,.025),sheet)
   B('Drawer_pull',(-1.40,y,-1.225),(.38,.035,.04),dark)
 B('Electric_control',(1.80,1.28,-1.51),(.65,1.80,.49),sheet)
 B('Control_screen',(1.80,1.71,-1.248),(.46,.27,.03),glass)
 B('Control_lower_panel',(1.80,.82,-1.25),(.54,.77,.025),sheet)
 # Surface-mounted conduit terminates at the switch cabinet, not in midair.
 b.beam('Service_conduit',(1.80,.43,-1.51),(1.80,.43,-.36),.045,dark)
 b.beam('Machine_conduit',(1.80,.43,-.36),(1.73,.43,-.13),.045,dark)
 if lod!='far':
  for x in [1.64,1.80,1.96]:b.cyl('Control_button',(x,1.44,-1.24),.028,.027,black,axis='z')
  # Safety stripes border the central working aisle without blocking it.
  for x in [-.62,.62]:B('Aisle_marking',(x,.304,1.97),(.035,.006,2.9),yellow)
 bpy.context.view_layer.update();return b

def check(b):
 failures=[];count=0
 for ob in b.col.objects:
  pts=[ob.matrix_world@v.co for v in ob.data.vertices];lo=[min(p[i] for p in pts) for i in range(3)];hi=[max(p[i] for p in pts) for i in range(3)];count+=1
  if min(lo[:2]) < -4.001 or max(hi[:2])>4.001 or lo[2]<-.001 or hi[2]>7.4:failures.append(ob.name+' outside envelope')
  if ob.get('assembly','').startswith('BayCover_'):continue
  for s in contract['sockets']:
   if s['id'].startswith('north'):c=[s['position'][0]-.78,2.70,.315];d=[s['position'][0]+.78,4,2.44]
   else:
    side=s['position'][0];z=-s['position'][2];c=[-4 if side<0 else 2.70,z-.78,.315];d=[-2.70 if side<0 else 4,z+.78,2.44]
   count+=1
   if all(min(hi[i],d[i])-max(lo[i],c[i])>.003 for i in range(3)):failures.append(ob.name+' blocks '+s['id'])
  # Keep the south goods door and central access clear to 2m inside.
  count+=1
  if all(min(hi[i],[.70,-1.55,2.45][i])-max(lo[i],[-.70,-3.99,.315][i])>.003 for i in range(3)):failures.append(ob.name+' blocks central entrance')
 # Crane-to-roof actual vertex bounds, no dependence on group names alone for heights.
 crane=[o for o in b.col.objects if o.get('assembly') in ['CraneLongTravel','CraneCrabAndHoist']]
 rafters=[o for o in b.col.objects if o.name.startswith(('Roof_tie','Rafter','Truss_web'))]
 top=max((o.matrix_world@v.co).z for o in crane for v in o.data.vertices);bottom=min((o.matrix_world@v.co).z for o in rafters for v in o.data.vertices);count+=1
 if bottom-top<.10:failures.append('Crane roof clearance below 0.10m')
 return {'checks':count,'failures':failures,'crane_roof_clearance_m':round(bottom-top,3)}
metrics={};checks={};runtime=[];sources=[];parents={}
for lod in ['near','medium','far']:
 b=build(lod);sources.append(b.col);checks[lod]=check(b);assert not checks[lod]['failures'],checks[lod]
 totals={'triangles':0,'surfaces':0,'parts':len(b.col.objects)}
 for group in sorted({o.get('assembly','Static') for o in b.col.objects}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for source in b.col.objects:
   if source.get('assembly','Static')!=group:continue
   ob=source.copy();ob.data=source.data.copy();scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=group+'_'+lod;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);ob.data.calc_loop_triangles();totals['triangles']+=len(ob.data.loop_triangles);totals['surfaces']+=len(ob.data.materials)
  if group not in parents:
   par=bpy.data.objects.new(group,None);scene.collection.objects.link(par);parents[group]=par;runtime.append(par)
  ob.parent=parents[group];runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod],totals;assert totals['surfaces']<=spec['budget']['surfaces'],totals
anchors(contract,runtime)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=str(out/'modern_workshop.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Scoped_contract.json').write(json.dumps(spec,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'modern_workshop.blend'))
(out/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n');(out/'geometry-checks.json').write_text(json.dumps({'passed':True,'lods':checks,'scope':'All LOD vertex bounds, six conservative doorway clearance envelopes and crane/roof vertical clearance. Static appearance only, not swept motion certification.'},indent=2)+'\n')
print('MODERN_WORKSHOP_BUILD_COMPLETE',json.dumps(metrics))
