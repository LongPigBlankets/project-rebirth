"""Coiler bore/slot checks and selected hydraulic/cooling route contacts for G3."""
import argparse,json,hashlib,math,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser();p.add_argument('--blend',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);bpy.ops.wm.open_mainfile(filepath=a.blend)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from component_clearance import route_contacts
checks=[]
def check(condition,label):checks.append({'check':label,'passed':bool(condition)})
for lod in ('near','medium','far'):
 obs=list(bpy.data.collections['rolling_mill_g3_'+lod+'_editable'].objects)
 shells=[o for o in obs if o.name.split('.')[0]=='Coiler_drum_housing']
 check(len(shells)==2,lod+': two hollow coiler shells')
 for ob in shells:
  xc=sum((ob.matrix_world@v.co).x for v in ob.data.vertices)/len(ob.data.vertices)
  xc=min((-3.20,.99),key=lambda x:abs(x-xc))
  check(abs(ob.get('hollow_inner_radius',0)-.46)<1e-6,lod+': reel cavity '+ob.name)
  tree=BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[list(p.vertices) for p in ob.data.polygons])
  for z in (-.50,0,.50):
   # Blender (x,-Godot z,Godot y): a strip must pass through both casing sides.
   hit=tree.ray_cast(Vector((xc-1,-z,.81)),Vector((1,0,0)),2)[0]
   check(hit is None,lod+': clear transverse stock slot '+ob.name+' z='+str(z))
  hit=tree.ray_cast(Vector((xc,0,.85)),Vector((0,0,1)),1)[0]
  check(hit is not None and abs(hit.z-(.85+.46))<.04,lod+': inner top wall exists '+ob.name)
 for ob in [o for o in obs if o.name.split('.')[0]=='Coiler_end_cover']:
  pts=[ob.matrix_world@v.co for v in ob.data.vertices]
  if sum(v.y for v in pts)/len(pts)<0:continue  # south solid cover
  xc=min((-3.20,.99),key=lambda x:abs(x-sum(v.x for v in pts)/len(pts)))
  radii=[math.hypot(v.x-xc,v.z-.85) for v in pts];r=min(radii)
  n=len({round(math.atan2(v.z-.85,v.x-xc),5) for v,rv in zip(pts,radii) if abs(rv-r)<1e-4})
  check(r*math.cos(math.pi/n)>.09,lod+': shaft clears north cover '+ob.name)
 check(len([o for o in obs if o.name.split('.')[0]=='Coiler_saddle' and o.get('support_contract')])==4,lod+': four curved saddle supports')
# Feet must contact both a motor frame and a foundation/tank top.
for lod in ('near','medium','far'):
 obs=[o for o in bpy.data.collections['rolling_mill_g3_'+lod+'_editable'].objects if o.type=='MESH']
 vertices={o:[o.matrix_world@v.co for v in o.data.vertices] for o in obs}
 def tree(o):return BVHTree.FromPolygons(vertices[o],[list(p.vertices) for p in o.data.polygons])
 for prefix,motor,base in [('Mill_motor_mount','Mill_motor_frame','Mill_motor_bed'),('Reel_motor_mount','Reel_motor_frame','Reel_motor_bed'),('Downcoiler_motor_mount','Downcoiler_motor_frame','Downcoiler_motor_bed'),('HP_pump_motor_mount','HP_pump_motor_frame','HP_pump_skid'),('HPU_motor_mount','HPU_motor_pump_frame','HPU_tank')]:
  feet=[o for o in obs if o.name.split('.')[0]==prefix]
  motors=[o for o in obs if o.name.split('.')[0]==motor];bases=[o for o in obs if o.name.split('.')[0]==base]
  for foot in feet:
   pts=vertices[foot];zmin=min(v.z for v in pts);cx=sum(v.x for v in pts)/len(pts);cy=sum(v.y for v in pts)/len(pts)
   supported=any(abs(zmin-max(v.z for v in vertices[b]))<1e-4 and min(v.x for v in vertices[b])<=cx<=max(v.x for v in vertices[b]) and min(v.y for v in vertices[b])<=cy<=max(v.y for v in vertices[b]) for b in bases)
   check(supported and any(tree(foot).overlap(tree(m)) for m in motors),lod+': motor foot contacts casing and base '+foot.name)
allowed={
 'Liquid_inlet_pipe':'Liquid_inlet_flange Liquid_isolating_valve Liquid_strainer Liquid_pipe_pier Treatment_exchanger',
 'Coil_coolant_flow':'Induction_coil_box Induction_inverter',
 'Coil_coolant_return':'Induction_coil_box Induction_inverter',
 'HP_descale_line':'HP_plunger_pump Descaler_header_tee',
 'Descaler_HP_header':'Descaler_header_tee Descaler_hood Descaler_blank_flange',
 'Descaler_header_tee':'Descaler_HP_header HP_descale_line',
 'Supply_main':'Treatment_exchanger Spray_feed Laminar_feed Supply_main_pier',
 'Spray_feed':'Supply_main Work_roll_spray_link Work_roll_spray',
 'Work_roll_spray_link':'Spray_feed Work_roll_spray',
 'Work_roll_spray':'Work_roll_spray_link Spray_feed Work_roll_spray_arm Spray_blank_flange',
 'Laminar_feed':'Supply_main Laminar_manifold Laminar_header',
 'Laminar_manifold':'Laminar_feed Laminar_header Laminar_blank_flange',
 'Laminar_header':'Laminar_manifold Laminar_nozzle Laminar_blank_flange',
 'Make_up_line':'Treatment_exchanger Induction_inverter',
 'HGC_rack_line':'HPU_tank HGC_valve_block',
 'HGC_crossover':'HGC_valve_block',
}
contacts=route_contacts(bpy.data.collections['rolling_mill_g3_near_editable'].objects,
 {route:{name:'Designed nozzle, inline tee, enclosed process connection or support' for name in names.split()} for route,names in allowed.items()})
report={'checks':checks,'contacts':contacts,'tool_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'limits':'Coiler shell stock-path rays, shaft bore clearance and selected pipe surface contacts. Not full internal machinery, fluid balance or complete working-animation certification.'}
Path(a.output).write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'checks':len(checks),'failures':[c for c in checks if not c['passed']],'unexpected_contacts':contacts['unexpected']}))
assert all(c['passed'] for c in checks)
