"""Recessed laboratory service panels and accessible entrance, within a 4m annex."""
import bpy,math
from pipe_shapes import rounded_path
from fabricated_ducts import ring as detailed_ring
from curved_shapes import smooth

def build(b,steel,polish,dark,sheet,enamel,paint,glass,concrete):
 B=b.box
 def ring(builder,surface,name,center,axis,inner,outer,depth,material):
  # Subpixel collar bores disappear at far LOD; keep silhouette and coloured bands.
  if b.lod=='far' and name!='Service_handwheel':
   return b.cyl(name,center,outer,depth,material,axis='xyz'[max(range(3),key=lambda i:abs(axis[i]))])
  return detailed_ring(builder,surface,name,center,axis,inner,outer,depth,material)
 def cut(o,c):
  m=o.modifiers.new('Exterior_recess','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=c;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=m.name)
 def surface(b,n,v,f,m,curved):
  o=b.mesh(n,v,f,m)
  if curved:smooth(o)
  return o
 # Recess only the upper side service panels, leaving the approved silhouette intact.
 for o in b.col.objects:
  if o.name.startswith('Modern_upper_panel'):
   for v in o.data.vertices:v.co.x-=.25 if v.co.x>0 else -.25
 # Side-wall identification: readable flask silhouette, not a fictitious hazard rating.
 b.group='RoomShell'
 def flask(side,zc):
  x=side*1.955
  B('Chemistry_sign_back',(x,1.19,zc),(.018,.58,.54),enamel)
  contour=[(-.065,.22),(.065,.22),(.065,.06),(.20,-.19),(.18,-.23),(-.18,-.23),(-.20,-.19),(-.065,.06)]
  b.mesh('Chemistry_flask_emblem',[(x+side*.012,1.19+y,zc+z) for z,y in contour],[tuple(range(8))],paint)
  B('Chemistry_flask_liquid',(x+side*.016,1.04,zc),(.008,.04,.24),enamel)
 flask(1,2.03);flask(-1,2.13)
 # Precision pipe trains above the ribbon windows, housed in shallow metal trays.
 for side,za,zb in [(1,.28,3.68),(-1,1.64,3.68)]:
  x=side*1.80;mid=(za+zb)/2
  for y in [2.775,3.335]:B('Service_recess_lip',(side*1.78,y,mid),(.28,.035,zb-za),steel)
  for z in [za,zb]:B('Service_recess_end',(side*1.78,3.055,z),(.28,.56,.035),sheet)
  for i,y in enumerate([2.90] if b.lod=='far' else [2.90,3.18]):
   path=rounded_path([(side*1.67,y,za+.15),(x,y,za+.15),(x,y,zb-.15),(side*1.67,y,zb-.15)],.06,5 if b.lod=='near' else 3)
   b.tube('Service_line',path,.028,polish)
   for z in [za+.15,zb-.15]:
    cutter=b.cyl('Temporary_service_bore',(side*1.65,y,z),.032,.20,dark,axis='x')
    for panel in list(b.col.objects):
     if panel.name.startswith('Modern_upper_panel'):cut(panel,cutter)
    bpy.data.objects.remove(cutter,do_unlink=True)
    ring(b,surface,'Service_bulkhead',(side*1.70,y,z),(1,0,0),.028,.060,.045,steel)
   for z in [za+.38,zb-.38]:
    B('Service_pipe_standoff',(side*1.745,y,z),(.14,.05,.05),dark)
    ring(b,surface,'Service_pipe_clamp',(x,y,z),(0,0,1),.028,.041,.045,steel)
   for z in [za+.52,zb-.52]:ring(b,surface,'Service_identification_band',(x,y,z),(0,0,1),.028,.034,.10,paint if i==0 else enamel)
   z=mid+(-.23 if i==0 else .23)
   b.cyl('Service_valve_body',(x,y,z),.052,.13,steel,axis='z')
   b.cyl('Service_valve_stem',(side*1.885,y,z),.018,.11,polish,axis='x')
   ring(b,surface,'Service_handwheel',(side*1.955,y,z),(1,0,0),.065,.077,.022,dark)
   for angle in [0,math.pi/2]:
    dy,dz=.065*math.cos(angle),.065*math.sin(angle)
    b.beam('Service_handwheel_spoke',(side*1.955,y-dy,z-dz),(side*1.955,y+dy,z+dz),.014,dark)
  # Round pressure dial attached to the lower train through a short nipple.
  z=za+.75
  b.cyl('Service_gauge_stem',(side*1.89,2.90,z),.018,.13,steel,axis='x')
  b.cyl('Service_gauge_case',(side*1.952,2.90,z),.090,.048,steel,axis='x')
  b.cyl('Service_gauge_face',(side*1.978,2.90,z),.074,.005,enamel,axis='x')
  b.beam('Service_gauge_pointer',(side*1.984,2.90,z),(side*1.984,2.94,z+.041),.011,dark)
 # Tank level gauge, two connected taps and protective scale; fixed visual rest state.
 b.group='SideTank'
 B('Tank_level_backing',(-1.903,2.10,.49),(.025,1.86,.105),enamel)
 b.tube('Tank_level_return',rounded_path([(-1.75,1.22,.49),(-1.945,1.22,.49),(-1.945,3.0,.49),(-1.75,3.0,.49)],.055,5),.022,polish)
 B('Tank_level_window',(-1.972,2.10,.49),(.013,1.44,.035),glass)
 for j in range(5 if b.lod=='far' else 9):B('Tank_level_tick',(-1.921,1.40+j*(1.40/(4 if b.lod=='far' else 8)),.455),(.01,.014,.033),dark)
 for y in [1.25,2.97]:
  b.cyl('Tank_level_isolator',(-1.85,y,.49),.039,.10,steel,axis='x')
 # External door on free front edge. It is independent of the rear host doorway.
 b.group='RoomShell'
 cutter=B('Temporary_front_door',(0,1.48,3.88),(1.16,2.36,.30),dark)
 for o in list(b.col.objects):
  if o.name.startswith(('Modern_front_panel','Modern_front_glass','Modern_front_curb')):cut(o,cutter)
 bpy.data.objects.remove(cutter,do_unlink=True)
 # Threshold/stairs notch is the only foundation geometry change in this revision.
 cutter=B('Temporary_stair_notch',(0,.15,3.80),(1.20,.40,.64),dark)
 for o in b.col.objects:
  if o.name.startswith('Independent_concrete_raft'):cut(o,cutter)
 bpy.data.objects.remove(cutter,do_unlink=True)
 for x in [-.59,.59]:B('Exterior_door_jamb',(x,1.40,3.59),(.075,2.20,.10),steel)
 B('Exterior_door_lintel',(0,2.49,3.59),(1.26,.08,.10),steel)
 B('Exterior_door_leaf',(0,1.385,3.59),(1.10,2.13,.045),sheet)
 B('Exterior_door_window',(0,1.79,3.62),(.79,.90,.016),glass)
 B('Exterior_door_kickplate',(0,.59,3.62),(1.0,.38,.018),polish)
 for y in [1.19,1.36]:b.cyl('Exterior_handle_mount',(.43,y,3.66),.018,.07,steel,axis='z')
 b.beam('Exterior_pull_handle',(.43,1.19,3.70),(.43,1.36,3.70),.021,dark)
 # Returns close recess sides and head without intruding into interior aisle.
 for x in [-.59,.59]:B('Exterior_door_reveal',(x,1.48,3.75),(.055,2.34,.30),sheet)
 B('Exterior_door_reveal_top',(0,2.615,3.75),(1.16,.055,.30),sheet)
 b.group='Foundation'
 B('Exterior_lower_step',(0,.075,3.88),(1.16,.15,.22),concrete)
 B('Exterior_upper_step',(0,.15,3.625),(1.16,.30,.29),concrete)
 for y,z in [(.156,3.972),(.306,3.762)]:B('Exterior_step_nosing',(0,y,z),(1.14,.012,.026),dark)
