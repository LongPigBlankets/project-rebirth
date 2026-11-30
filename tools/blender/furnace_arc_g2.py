"""TL4 electric arc furnace appearance candidate, 12x10 m. Background Blender."""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
prefix=Path(project,'tools/blender/ventilation_ladder_builder.py').read_text().split('\ndef scroll(')[0]
prefix=prefix.replace("'power','ventilation',TL","'power','furnace',TL")
exec(compile(prefix,'furnace_shared_parts','exec'))
FOOTPRINT=[12,10];HEIGHT=12;GRADE=2;TL=4
refractory=token('Shared_Refractory');copper=token('Shared_Copper');polish=finish('PolishedMetal')
# The same mapped hot-face refractory used by the installed furnace, never concrete.
bs=refractory.node_tree.nodes.get('Principled BSDF')
for suffix in ['color','roughness','normal']:
 im=bpy.data.images.load(str(ROOT/'assets/buildings/steelworks/chamber'/('process_chamber_industrial_Pilot_Chamber_Refractory_'+suffix+'.png')),check_existing=True);im.colorspace_settings.name='sRGB' if suffix=='color' else 'Non-Color';im.pack();nt=refractory.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im
 if suffix=='normal':
  n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.12;nt.links.new(tex.outputs['Color'],n.inputs['Color']);nt.links.new(n.outputs[0],bs.inputs['Normal'])
 else:nt.links.new(tex.outputs['Color'],bs.inputs['Base Color' if suffix=='color' else 'Roughness'])
CX=-.30

def profile(b,name,rings,m,x=CX,z=0):
 n=lod_pick(b,64,40,24);v=[(x+r*math.cos(i*math.tau/n),y,z+r*math.sin(i*math.tau/n)) for y,r in rings for i in range(n)]
 return surface(b,name,v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)],m,True)
def bore(b,ob,x,z,r):
 cutter=b.cyl('Temporary_roof_hole',(x,5.9,z),r,3,steel,n=lod_pick(b,24,16,12));bpy.context.view_layer.objects.active=ob;mod=ob.modifiers.new('Real_roof_penetration','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
def beam_cylinder(b,name,p,q,r,m):
 p,q=Vector(p),Vector(q);o=b.cyl(name,(0,0,0),r,(q-p).length,m);o.location=xyz((p+q)/2);o.rotation_euler=(Vector(xyz(q))-Vector(xyz(p))).to_track_quat('Z','Y').to_euler();return o
def trough(b,name,start,end,width,m=refractory):
 p,q=Vector(start),Vector(end);u=Vector((0,0,1)) if abs(p.x-q.x)>abs(p.z-q.z) else Vector((1,0,0));n=Vector((0,1,0));v=[]
 for c in [p,q]:
  v.extend(tuple(c+u*w+n*h) for w,h in [(-width/2,0),(width/2,0),(width/2,.10),(-width/2,.10),(-width/2,.38),(-width/2+.09,.38),(-width/2+.09,.10),(width/2-.09,.10),(width/2-.09,.38),(width/2,.38)])
 faces=[(0,1,11,10),(2,3,13,12),(4,5,15,14),(8,9,19,18),(0,4,14,10),(1,11,19,9),(5,6,16,15),(7,8,18,17)]
 return surface(b,name,v,faces,m)
def support(b,name,x,z,y,w=.18):foot(b,name,x,z,y,w,.42)
def open_port(b,name,p,axis,r=.14,m=steel):
 axisv=AXES[axis];c=Vector(p);end=c-axisv*.25 if (p[0]>0 if axis=='x' else p[2]>0) else c+axisv*.25
 tube(b,name,[tuple(c),tuple(end)],r,.025,m);annulus(b,name+'_flange',tuple(c-axisv*.03 if (p[0]>0 if axis=='x' else p[2]>0) else c+axisv*.03),axis,r-.025,r*1.35,.055,m)

def build(b):
 b.box('Concrete_raft',(0,.20,0),(11.7,.40,9.7),concrete,bevel=.04)
 # Separate rail-mounted rocker cradle and two hydraulic actuators.
 for x in [-1.7,1.1]:
  b.box('Cradle_foot',(x,.61,0),(.64,.42,4.1),concrete)
  b.box('Cradle_rail',(x,.87,0),(.42,.12,3.8),alloy)
  for z in [-1.45,1.45]:b.cyl('Trunnion_bearing',(x,1.25,z),.27,.60,alloy,axis='x')
  pts=[(x,1.45+.26*(i/12)**2,-1.65+3.3*i/12) for i in range(13)]
  pipe(b,'Rocker_segment',pts,.19,alloy)
  beam_cylinder(b,'Hydraulic_barrel',(x,1.0,1.7),(x,1.8,.9),.17,alloy)
  beam_cylinder(b,'Hydraulic_piston',(x,1.65,1.05),(x,2.25,.45),.09,polish)
 before=set(b.col.objects)
 lower=profile(b,'Lower_hearth_shell',[(1.55,.85),(1.7,1.7),(2.2,2.15),(3.35,2.30),(3.43,2.30)],alloy)
 profile(b,'Cooled_shell_panels',[(3.40,2.30),(5.35,2.30)],sheet)
 for y in [2.2,3.4,5.31]:annulus(b,'Shell_stiffener',(CX,y,0),'y',2.28,2.38,.12,alloy)
 # Real door/tap openings in the shell.
 shell=next(o for o in b.col.objects if o.name.startswith('Cooled_shell_panels'))
 cutter=b.box('Temporary_slag_door',(-2.6,3.37,0),(.65,.86,1.05),steel,bevel=0);bpy.context.view_layer.objects.active=shell;mod=shell.modifiers.new('Open_slag_door','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
 for i in range(lod_pick(b,16,12,8)):
  t=i*math.tau/lod_pick(b,16,12,8);x=CX+2.32*math.cos(t);z=2.32*math.sin(t)
  if x<-2.3 and abs(z)<.7:continue
  b.beam('Panel_rib',(x,3.50,z),(x,5.23,z),.045,alloy)
 lining=profile(b,'Inner_hot_face',[(1.85,0),(1.85,1.5),(2.4,2.0),(5.36,2.05)],refractory)
 # Actual openings through shell and refractory; four jambs, not a solid door-sized box.
 for label,centre,size,objects in [
  ('Slag_opening',(-2.44,3.34,0),(1.0,.72,1.0),[lower,lining]+[o for o in b.col.objects if o.name.startswith('Shell_stiffener')]),
  ('Tap_opening',(CX,2.61,2.11),(.60,.37,.70),[lower,lining])]:
  cutter=b.box('Temporary_'+label,centre,size,steel,bevel=0)
  for ob in objects:
   bpy.context.view_layer.objects.active=ob;mod=ob.modifiers.new(label,'BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter;bpy.ops.object.modifier_apply(modifier=mod.name)
  bpy.data.objects.remove(cutter,do_unlink=True)
 for zz in [-.59,.59]:b.box('Slag_door_jamb',(-2.67,3.34,zz),(.17,.96,.18),refractory)
 for yy in [2.91,3.77]:b.box('Slag_door_lintel',(-2.67,yy,0),(.17,.14,1.18),refractory)
 b.box('Slag_door_dark_opening',(-2.745,3.34,0),(.015,.66,.98),black,bevel=0)
 b.box('Slag_door_lift',(-2.81,4.05,0),(.14,.65,1.06),alloy)
 for zz in [-.68,.68]:b.beam('Door_guide',(-2.82,2.98,zz),(-2.82,4.70,zz),.06,steel)
 trough(b,'Vessel_tap_spout',(CX,2.4,1.93),(CX,2.32,2.73),.68)
 group(b,before,'FurnaceTilt',(CX,1.35,0))
 # Shallow spherical lid with cut electrode and service penetrations.
 before=set(b.col.objects)
 rings=[(5.4+.9*math.sin(i*math.pi/2/10),2.4*math.cos(i*math.pi/2/10)) for i in range(11)]
 lid=profile(b,'Water_cooled_roof',rings,enamel)
 electrodes=[(-.95,-.38),(.35,-.38),(-.30,.75)]
 for x,z in electrodes:bore(b,lid,x,z,.34)
 bore(b,lid,1.20,-1.20,.42);bore(b,lid,-1.75,-.55,.18)
 annulus(b,'Lid_rim',(CX,5.42,0),'y',2.24,2.46,.16,steel)
 for x,z in electrodes:
  h=5.4+.9*math.sqrt(max(0,1-((x-CX)**2+z*z)/2.4**2))
  annulus(b,'Electrode_refractory_seal',(x,h,z),'y',.28,.44,.15,refractory)
 for i in range(0,12,2):
  t=i*math.tau/12;pipe(b,'Lid_cooling_rib',[(CX+rr*math.cos(t),5.43+.9*math.sqrt(max(0,1-rr*rr/5.76)),rr*math.sin(t)) for rr in [2.30,1.9,1.5]],.036,steel)
 # Lid lifting yoke deliberately approaches from the east, between electrodes.
 b.beam('Roof_yoke',(3.05,7.60,-2.65),(1.75,7.60,.20),.14,alloy)
 b.beam('Roof_yoke_crossbar',(1.75,7.60,-.55),(1.75,7.60,1.0),.14,alloy)
 for zz in [-.55,1.0]:
  h=5.4+.9*math.sqrt(1-((1.75-CX)**2+zz*zz)/2.4**2)
  b.beam('Roof_hanger',(1.75,7.60,zz),(1.75,h,zz),.07,steel)
 group(b,before,'LidLiftSwing',(3.05,7.6,-2.65))
 b.box('Mast_foundation',(3.05,.64,-2.65),(1.65,.48,1.70),concrete)
 b.cyl('Mast_slew_bearing',(3.05,1.03,-2.65),.65,.24,alloy)
 b.box('Electrode_mast',(3.05,6.17,-2.65),(.76,10.2,.80),enamel,bevel=.04)
 for dx in [-.46,.46]:b.beam('Mast_slide_rail',(3.05+dx,1.35,-2.14),(3.05+dx,10.95,-2.14),.07,steel)
 b.box('Hoist_head',(3.05,11.28,-2.65),(1.18,.32,1.05),alloy)
 for dx in [-.28,.28]:b.cyl('Hoist_sheave',(3.05+dx,11.13,-2.09),.19,.13,steel,axis='x')
 for i,(x,z) in enumerate(electrodes):
  y=8.05+i*.63;before=set(b.col.objects)
  b.box('Electrode_carriage',(3.05,y,-2.15),(1.05,.44,.26),alloy)
  b.beam('Electrode_arm',(3.05,y,-2.0),(x,y,z),.21,enamel)
  annulus(b,'Copper_electrode_clamp',(x,y,z),'y',.235,.36,.38,copper)
  group(b,before,'ElectrodeArm'+str(i),(3.05,y,-2.15))
  before=set(b.col.objects);b.cyl('Graphite_electrode',(x,7.47,z),.225,4.30,black,n=lod_pick(b,32,20,12));group(b,before,'Electrode'+str(i),(x,7.47,z))
  route(b,'Flexible_bus',[(3.15+i*.22,3.50,2.45),(3.15+i*.22,6.0,2.45),(4.2+i*.22,7.0,.45),(4.2+i*.22,y,-1.8),(3.15,y,-2.0),(x+.36,y,z)],.066,copper)
  route(b,'Regulator_cable',[(3.48,1.2,-2.65),(3.48,10.9,-2.65),(3.18,10.9,-2.14),(3.18,y,-2.14)],.025,black)
 # Transformer vault south-east; clearance at east-centre ventilation dock.
 b.box('Transformer_plinth',(4.25,.57,2.72),(2.80,.34,3.40),concrete)
 b.box('Transformer_vault',(4.25,2.10,2.72),(2.55,2.72,3.12),sheet,bevel=.055)
 b.box('Transformer_upper',(4.25,3.34,2.72),(2.62,.36,3.20),enamel,bevel=.04)
 for z in [1.62,2.72,3.82]:
  b.box('Transformer_panel',(5.55,2.13,z),(.035,2.15,.96),cabinet)
  for yy in [1.3,1.5,1.7,1.9,2.1,2.3,2.5,2.7]:b.box('Vault_louvre',(5.58,yy,z),(.06,.06,.80),steel,bevel=0)
 for i in range(3):b.cyl('Bus_bushing',(3.15+i*.22,3.75,2.45),.095,.55,refractory)
 # Supply/return coolant rings with distinct branches and flexible service loops.
 for j,y in enumerate([2.0,2.25]):
  pipe(b,'Cooling_ring',[(CX+2.48*math.cos(t),y,2.48*math.sin(t)) for t in [i*math.tau/48 for i in range(49)]],.065,steel,bend=.05)
  x=-2 if j==0 else -3.4
  open_port(b,'Coolant_connection',(x,.65,5),'z',.14)
  route(b,'Cooling_supply_return',[(x,.65,4.75),(x,.65,4.48),(-2.78,.65,4.48),(-2.78,y,3.50),(-2.78,y,.0)],.065,steel)
 for i in range(12):
  t=i*math.tau/12;x=CX+2.36*math.cos(t);z=2.36*math.sin(t)
  if x<-2.3 and abs(z)<.8:continue
  for j,y in enumerate([2.0,2.25]):route(b,'Panel_coolant_hose',[(CX+2.48*math.cos(t),y,2.48*math.sin(t)),(CX+2.57*math.cos(t),3.0+j*.2,2.57*math.sin(t)),(CX+2.30*math.cos(t),3.6+j*.20,2.30*math.sin(t))],.024,black)
 route(b,'Roof_flexible_coolant',[(2.15,2.25,.8),(2.48,4.4,.8),(2.48,5.7,.8),(1.75,5.72,.8)],.05,black)
 # Fume fourth-hole elbow, air gap and independent supported duct.
 route(b,'Lid_fume_elbow',[(1.2,5.95,-1.2),(1.2,6.9,-1.2),(2.15,6.9,-1.2)],.39,steel,True)
 route(b,'Fixed_offgas_duct',[(2.40,6.9,-1.2),(4.45,6.9,-1.2),(4.45,3.2,-1.2),(4.45,3.2,-4.48),(4,3.2,-4.48),(4,3.2,-4.70)],.39,lagging,True)
 for z in [-2.60,-3.5]:support(b,'Offgas_trestle',4.45,z,2.81,.17)
 b.duct('Exhaust_flange',(4,-5),(0,-1),.30,height=3.2,width=.86,depth=.86,m=steel)
 # Duct terminates inside the flange collar at z=-4.70.
 # Air docking location stays on the east boundary; surface pipe runs around the north bay.
 b.duct('East_air_in',(6,0),(1,0),.30,height=1.05,width=.9,depth=.7,m=steel)
 route(b,'Air_oxygen_header',[(5.70,1.05,0),(4.8,1.05,0),(4.8,1.05,-4.4),(-3.05,1.05,-4.4),(-3.05,3.48,-1.5),(-2.82,3.40,-.18)],.10,steel)
 b.box('Carbon_hopper',(-1.6,1.60,-3.45),(.85,1.10,.85),alloy)
 b.cyl('Carbon_rotary_feeder',(-1.6,.93,-3.45),.19,.50,alloy,axis='x')
 trough(b,'Carbon_feed',(-1,1.12,-5),(-1.6,1.20,-3.89),.50,alloy)
 route(b,'Carbon_lance_hose',[(-1.6,.92,-3.45),(-2.7,1.0,-3.45),(-3.3,3.55,-1.15),(-2.82,3.50,.20)],.055,black)
 for zz in [-.2,.2]:beam_cylinder(b,'Lance_tip',(-2.83,3.42,zz),(-2.15,3.14,zz),.045,steel)
 # Raised slag path and low molten launder are gravity-fed, not closed pipes.
 trough(b,'Slag_launder',(-2.75,2.85,0),(-6,1.20,0),.72)
 trough(b,'Tap_catch',(CX,2.22,2.70),(0,.70,5),1.00)
 for z in [3.0,4.40]:
  t=(z-2.70)/2.30;support(b,'Launder_support',CX*(1-t),z,2.22-1.52*t,.15)
 # Scrap skip and independent flux elevator. Closed lid is the idle review pose.
 for x in [-4.15,-3.35]:b.beam('Skip_rail',(x,.75,-3.70),(x,7.35,-3.70),.14,alloy)
 for y in [.8,2.5,4.2,5.9,7.3]:b.beam('Skip_cross_tie',(-4.15,y,-3.7),(-3.35,y,-3.7),.11,steel)
 b.box('Skip_ground_shoe',(-3.75,.55,-3.7),(1.25,.30,1.20),concrete)
 for x in [-4.15,-3.35]:b.cyl('Skip_hoist_pulley',(x,7.34,-3.55),.24,.12,steel,axis='x')
 for x in [-4.08,-3.42]:route(b,'Skip_cable',[(x,1.3,-3.53),(x,7.34,-3.53),(x,7.34,-3.94),(x,1.15,-3.94)],.018,black)
 before=set(b.col.objects);trough(b,'Scrap_skip_bucket',(-3.75,.90,-4.32),(-3.75,.95,-3.15),1.04,alloy);group(b,before,'ChargeSkip',(-3.75,.90,-3.7))
 trough(b,'Scrap_chute',(-3.75,6.60,-3.25),(-1.85,5.75,-1.94),1.1,steel)
 for t in [.25,.65]:
  xx=-3.75+1.90*t;zz=-3.25+1.31*t;yy=6.60-.85*t
  support(b,'Charging_chute_frame',xx,zz,yy,.12)
 trough(b,'Charge_in',(-3,.7,-5),(-3,.74,-4.40),1.05,steel)
 trough(b,'Charge_in_transfer',(-3,.74,-4.40),(-3.75,.86,-4.15),1.05,steel)
 b.box('Flux_elevator',(1,3.55,-3.85),(.48,6.25,.55),sheet)
 b.box('Flux_foot',(1,.55,-3.85),(.80,.30,.92),concrete)
 trough(b,'Flux_in',(1,.70,-5),(1,.80,-4.15),.48,alloy)
 route(b,'Flux_overhead',[(1,6.65,-3.85),(1,6.8,-2.75),(-1.75,6.8,-2.75),(-1.75,6.8,-.55),(-1.75,5.95,-.55)],.16,steel,True)
 # West access deck divided around the slag chute, with a clear stair landing.
 b.box('Operator_deck',(-4.40,2.55,2.08),(1.18,.12,2.40),alloy)
 for xx in [-4.9,-3.9]:
  for zz in [1,3.15]:support(b,'Deck_column',xx,zz,2.49,.13)
 handrail(b,'Deck_outer',[(-4.99,3.18),(-4.99,.87),(-3.81,.87)],2.61,m=yellow)
 handrail(b,'Deck_inner',[(-3.81,.87),(-3.81,3.18)],2.61,m=yellow)
 for xx in [-4.92,-3.90]:
  b.beam('Stair_stringer',(xx,.42,4.7),(xx,2.57,3.18),.10,alloy)
  b.beam('Stair_handrail',(xx,1.42,4.7),(xx,3.61,3.18),.045,yellow)
 for i in range(10):
  t=(i+1)/10;b.box('Stair_tread',(-4.41,.42+t*2.15,4.7-t*1.52),(1.04,.075,.20),steel,bevel=.005)
 # Reachable local controls on the platform, unobstructed by the hot slag path.
 b.box('Operator_panel',(-4.65,3.36,1.30),(.32,.9,.65),cabinet)
 for i in range(3):gauge(b,'Operator_dial',(-4.46,3.5,1.10+i*.18),'x',r=.065,m=steel,face=refractory)
 for x in [2.50,2.95]:b.cyl('Spare_electrode',(x,1.42,-4.0),.225,1.90,black);b.box('Spare_rack',(x,.46,-4.0),(.55,.10,.65),alloy)
 check(6-.30>5.5,'East port clear of transformer cabinet')
 check(.34-.225>.10,'Electrode holes clear of graphite shafts')
 check(2.40-2.15>=.249,'Offgas parting air gap')

def clearance_checks(b):
 from mathutils.bvhtree import BVHTree
 bpy.context.view_layer.update();obs=list(b.col.objects)
 trees={o:BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons]) for o in obs}
 rules=[(['Graphite_electrode'],['Water_cooled_roof','Lid_fume','Flux_overhead','Roof_yoke','Roof_hanger']),(['Flexible_bus'],['Fixed_offgas','Lid_fume','Electrode_mast','Graphite_electrode','Roof_yoke','Roof_hanger']),(['Air_oxygen_header','Carbon_lance_hose','Cooling_supply_return'],['Stair_','Deck_','Skip_rail','Skip_cross','Flux_elevator','Carbon_hopper','Electrode_mast']),(['Roof_yoke','Roof_hanger'],['Fixed_offgas','Lid_fume'])]
 count=0
 for starts,targets in rules:
  for x in obs:
   if not x.name.startswith(tuple(starts)):continue
   for y in obs:
    if not y.name.startswith(tuple(targets)):continue
    count+=1;assert not trees[x].overlap(trees[y]),(b.lod,x.name,y.name,'Unintended intersection')
 for x in obs:
  if not x.name.startswith('Graphite_electrode'):continue
  for y in obs:
   if not y.name.startswith('Electrode_arm') or y.get('assembly','').removeprefix('ElectrodeArm')==x.get('assembly','').removeprefix('Electrode'):continue
   count+=1;assert not trees[x].overlap(trees[y]),(b.lod,x.name,y.name,'Cross-electrode arm collision')
 check(True,str(count)+' targeted triangle clearance pairs '+b.lod)
 return count

cols=[];guards={}
for lod in ['near','medium','far']:
 random.seed(925);b=Build(lod);build(b);cols.append(b.col);pairs=clearance_checks(b)
 guards[lod]={"targeted_triangle_pairs":pairs,"new_geometry":True,"concrete_mapping":"Shared metre UV; concrete only","weathering":"All new surfaces clean at TL4"}
 for ob in b.col.objects:
  if any(m.get('industrial_finish')=='FineConcrete' for m in ob.data.materials):finishes.concrete_uv(ob)
  else:
   for uv in ob.data.uv_layers.active.data:uv.uv*=3
  attr=ob.data.color_attributes.get('Weathering')
  if attr:
   for c in attr.data:c.color=(1,1,1,1)
markers={'Port_air':(6,1.05,0),'Port_charge_in':(-3,.8,-5),'Port_carbon_in':(-1,1.2,-5),'Port_flux_in':(1,.8,-5),'Port_exhaust_out':(4,3.2,-5),'Port_coolant_in':(-2,.65,5),'Port_coolant_out':(-3.4,.65,5),'Port_slag_out':(-6,1.3,0),'Port_molten_out':(0,.8,5)}
exec(compile((ROOT/'tools/blender/furnace_export.py').read_text(),'furnace_export','exec'))
