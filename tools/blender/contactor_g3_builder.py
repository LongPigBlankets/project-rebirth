"""TL4 twin-tower contactor with regeneration and fixed legacy endpoints."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from access_guards import guard,gate,stair_landing,validate as validate_guards
from separation_shapes import bounds,surf,cut
from fabricated_ducts import ring
from forge_extraction import hollow_path
from pipe_shapes import rounded_path
from mechanical_shapes import cylinder
from curved_shapes import smooth
from masonry_uv import shared_planar_uv
from tray_shapes import shell_sector,hole_array
from vessel_heads import spherical_head
from contract_checks import transform
import shared_materials,asset_contract
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
doc=root/'docs/asset-workflow/reviews/contactor-g3';spec=json.loads((doc/'scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256'];assert not asset_contract.contract_problems(spec)
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
iron=mat('Local_ForgedIron');steel=mat('Local_WorkingSteel');satin=mat('Local_SatinSteel');brass=mat('Accent_Brass');paint=mat('Local_CleanEnamel');concrete=mat('Local_FineConcrete');glass=mat('Shared_Glass');black=mat('Accent_CableBlack');sheet=mat('Local_SheetGrey')
dark=mat('Local_DarkAlloy');polish=mat('Local_PolishedMetal');yellow=mat('Accent_SafetyYellow');amber=mat('Emissive_BeaconAmber');white=sheet
library=json.loads((root/'data/catalog/style_tokens.json').read_text());ends=asset_contract.ports(spec,library)
def pipe(b,n,pts,r,m=iron):return hollow_path(b,n,rounded_path(pts,max(.10,r*1.5),8 if b.lod=='near' else 5),r,max(.008,r-.014),m)
def flange(b,n,p,d,r):return ring(b,surf,n,p,d,r-.014,r+.07,.055,iron,32 if b.lod=='near' else 16)

def move(ob,x=0,y=0,z=0):
 for v in ob.data.vertices:v.co+=Vector((x,-z,y))
 return ob

def build(lod):
 random.seed(93003);col=bpy.data.collections.new('contactor_g3_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,satin,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or steel,axis)
 shells={};pipes=[]
 def flow(n,pts,r=.055,m=steel):
  ob=pipe(b,n,pts,r,m);pipes.append(ob);return ob
 def bore(parts,p,q,r):
  for ob in parts:cut(ob,b.tube('Temporary_nozzle_bore',[p,q],r,steel))
 def vessel(label,cx,cz,r,base,top,band):
  parts=[]
  for group,t0 in [('ShellFront',0),('ShellBack',math.pi)]:
   b.group=group
   for y0,y1,m in [(base,top-band,satin),(top-band,top,paint)]:parts.append(move(shell_sector(b,label+'_cladding',y0,y1,r-.025,r,t0,t0+math.pi,m),cx,z=cz))
   for y in [base+.08,top-band,top-.04]+[base+1.4*i for i in range(1,int((top-base)/1.4)+1) if base+1.4*i<top-band-.1]:
    move(shell_sector(b,label+'_weld_seam',y-.014,y+.014,r-.001,r+.014,t0,t0+math.pi,steel),cx,z=cz)
   for y in [base+.3+i*.6 for i in range(int((top-base-.3)/.6))]:
    t=t0+.3;b.tube(label+'_cladding_fastener',[(cx+(r+.003)*math.cos(t),y,cz+(r+.003)*math.sin(t)),(cx+(r+.018)*math.cos(t),y,cz+(r+.018)*math.sin(t))],.012,steel)
  b.group='Roof';parts.append(move(spherical_head(b,label+'_top_head',top,r,.3,.018,.065,satin),cx,z=cz))
  pipe(b,label+'_relief_neck',[(cx,top+.27,cz),(cx,top+.39,cz)],.065,steel);b.cyl(label+'_relief_body',(cx,top+.38,cz),.09,.12,dark)
  b.group='BottomHeads';head=move(spherical_head(b,label+'_bottom_head',base,r,.36,.018,.08,satin),cx,z=cz)
  for v in head.data.vertices:v.co.z=2*base-v.co.z
  parts.append(head);shells[label]=parts
  b.group='Structure'
  for dx in [-r*.8,r*.8]:
   for dz in [-r*.8,r*.8]:
    B(label+'_foot',(cx+dx,.40,cz+dz),(.32,.10,.32),dark);B(label+'_leg',(cx+dx,(.45+base)/2,cz+dz),(.14,base-.45,.14),dark)
  ring(b,surf,label+'_bearing',(cx,base-.015,cz),(0,1,0),r-.06,r+.07,.10,dark,48)
  for dz in [-r*.8,r*.8]:b.beam(label+'_brace',(cx-r*.8,.55,cz+dz),(cx+r*.8,base-.12,cz+dz),.055,dark)
  # Open tray holes and alternate segmental downcomers, with support rings and overflow weirs.
  b.group='Trays'
  count=14 if label=='Absorber' else 8;start=2.85 if label=='Absorber' else 2.8;step=.45 if label=='Absorber' else .4
  for i in range(count):
   y=start+i*step;rr=r-.07;side=1 if i%2==0 else -1
   tray=b.cyl(label+'_sieve_tray',(cx,y,cz),rr,.022,steel)
   cut(tray,B('Temporary_downcomer_aperture',(cx+side*(rr-.025),y,cz),(.22,.12,2*r),dark))
   centres=[(cx+xx*.16,cz+zz*.16) for xx in range(-5,6) for zz in range(-5,6) if math.hypot(xx*.16,zz*.16)<rr-.12 and side*xx*.16<rr-.17]
   cut(tray,hole_array(b,'Temporary_sieve_apertures',centres,y,.026,.09,steel))
   xx=side*(rr-.135);ext=math.sqrt(rr*rr-xx*xx)
   B(label+'_overflow_weir',(cx+xx,y+.045,cz),(.018,.09,2*ext),steel)
   B(label+'_downcomer',(cx+xx,y-step*.45,cz),(.018,step*.90,2*ext),steel)
   ring(b,surf,label+'_tray_seat',(cx,y-.026,cz),(0,1,0),rr-.035,r-.024,.03,dark,32)
  return parts
 b.group='Foundation';slab=B('Shared_concrete_slab',(0,.175,0),(5.6,.35,5.6),concrete)
 for x,z,sx,sz in [(-2.6,0,.8,.6),(-2.72,1.4,.50,2.9),(-1.10,2.72,3.85,.50),(2.38,0,1,.65)]:cut(slab,B('Temporary_pipe_recess',(x,.35,z),(sx,.34,sz),dark))
 from industrial_finishes import concrete_uv
 concrete_uv(slab)
 # Bunds leave engineered openings for the fixed low gas lines and heat throat.
 for x0,x1,z in [(-2.8,-.4,-2.72),(.4,2.8,-2.72),(.65,2.8,2.72)]:B('Concrete_bund',((x0+x1)/2,.43,z),(x1-x0,.16,.12),concrete)
 for x in [-2.72,2.72]:
  for z0,z1 in [(-2.7,-.30),(.3,2.7)]:B('Concrete_bund',(x,.43,(z0+z1)/2),(.12,.16,z1-z0),concrete)
 A=vessel('Absorber',1.15,.65,.75,2.0,9.7,.95)
 R=vessel('Regenerator',-1.35,-1.5,.6,2.0,6.8,.85)
 # Heat-fed horizontal kettle directly behind its north-facing throat.
 b.group='Reboiler'
 kettle=b.cyl('Reboiler_clad_kettle',(.55,1.12,-1.95),.40,2.1,satin,axis='x')
 for x in [-.25,1.32]:
  B('Kettle_saddle',(x,.62,-1.95),(.16,.53,.75),dark);ring(b,surf,'Kettle_saddle_band',(x,1.12,-1.95),(1,0,0),.398,.423,.07,steel)
 for x in [-.53,1.63]:
  b.cyl('Reboiler_channel_cover',(x,1.12,-1.95),.435,.075,satin,axis='x')
  for j in range(12):
   t=j*math.tau/12;b.tube('Kettle_cover_bolt',[(x-.06,1.12+.405*math.cos(t),-1.95+.405*math.sin(t)),(x+.06,1.12+.405*math.cos(t),-1.95+.405*math.sin(t))],.018,dark)
 B('Heat_receiver_body',(0,.94,-2.53),(.62,.78,.62),dark)
 for x in [-.26,.26]:B('Heat_throat_side',(x,1.05,-2.93),(.08,.52,.14),steel)
 for y in [.79,1.31]:B('Heat_throat_header',(0,y,-2.93),(.52,.08,.14),steel)
 B('Heat_throat_recess',(0,1.05,-2.85),(.43,.43,.018),black)
 flow('Boilup_return',[(.95,1.12,-1.95),(.95,1.12,-1.1),(-.50,1.12,-1.1),(-.50,2.52,-1.1),(-1.15,2.52,-1.35)],.115)
 flow('Reboiler_draw',[(-1.35,1.69,-1.5),(-1.35,.87,-1.5),(-.65,.87,-1.5),(-.65,.87,-1.95),(-.50,.87,-1.95)],.075)
 bore(R,(-.45,2.52,-1.1),(-1.15,2.52,-1.35),.14)
 # Diagonal exchanger with four separate connections and bolted removable channel heads.
 b.group='Exchanger';e0=Vector((-.65,1.58,-.68));e1=Vector((.65,1.58,.46));ea=(e1-e0).normalized()
 exchanger=b.tube('Lean_rich_exchanger',[e0,e1],.25,satin)
 for c in [e0,e1]:
  ring(b,surf,'Exchanger_channel_flange',c,ea,.20,.31,.07,steel,48)
  b.tube('Exchanger_channel_cover',[c-ea*.05,c+ea*.05],.28,satin)
  for j in range(12):
   t=j*math.tau/12;v=Vector((-ea.z*math.cos(t),math.sin(t),ea.x*math.cos(t)))*.283
   b.tube('Exchanger_head_bolt',[c+v-ea*.07,c+v+ea*.07],.014,dark)
 for t in [.25,.75]:
  c=e0.lerp(e1,t);B('Exchanger_saddle',(c.x,.94,c.z),(.23,1.18,.35),dark)
 # Two compact direct-coupled machines, separate fixed yellow guards and rotary shafts.
 b.group='PumpSkid';B('Dual_pump_bedplate',(.25,.46,2.04),(2.5,.17,.91),dark)
 for label,x in [('RichPump',-.38),('LeanPump',.88)]:
  b.group='PumpSkid';b.cyl(label+'_motor',(x,.86,2.07),.20,.42,paint,axis='z');b.cyl(label+'_volute',(x,.85,1.71),.22,.22,satin,axis='z')
  for z in [1.68,2.12]:B(label+'_foot',(x,.61,z),(.31,.18,.16),dark)
  for i in range(10):
   t=i*math.tau/10;b.beam(label+'_motor_fin',(x+.205*math.cos(t),.86+.205*math.sin(t),1.91),(x+.205*math.cos(t),.86+.205*math.sin(t),2.24),.018,dark)
  B(label+'_terminal',(x,1.1,2.1),(.18,.14,.17),sheet)
  b.group=label;b.tube(label+'_shaft',[(x,.85,1.78),(x,.85,1.88)],.04,polish)
  b.group='PumpSkid';ring(b,surf,label+'_coupling_guard',(x,.85,1.84),(0,0,1),.075,.12,.13,yellow,24)
 # Gas path stays low and outside the stair legs; entry rises in front of absorber.
 b.group='GasPipes'
 flow('Gas_inlet',[(-3,.45,0),(-2.79,.45,0),(-2.79,.45,2.75),(.38,.45,2.75),(.38,2.48,2.75),(.38,2.48,1.2),(.90,2.48,1.2)],.175)
 bore(A,(.25,2.48,1.2),(1.05,2.48,1.2),.205)
 # Overhead knock-out is outboard, supported by tower brackets and clear of stairs.
 b.group='Knockout';ko=b.cyl('Knockout_drum',(2.26,8.89,.20),.33,1.15,paint);b.cyl('Knockout_top',(2.26,9.49,.2),.34,.08,satin);b.cyl('Knockout_bottom',(2.26,8.29,.2),.34,.08,satin)
 for y in [8.4,9.35]:b.beam('Knockout_support',(1.67,y,.20),(2.26,y,.20),.075,dark)
 b.group='GasPipes';flow('Absorber_overhead',[(1.68,9.47,.65),(2.26,9.47,.65),(2.26,9.40,.20)],.15)
 bore(A,(1.60,9.47,.65),(1.99,9.47,.65),.177)
 flow('Gas_outlet',[(2.26,8.8,.2),(2.60,8.8,.2),(2.60,.45,.2),(2.60,.45,0),(3,.45,0)],.175)
 for y in [1.2,3.2,5.3,7.4]:
  b.beam('Gas_riser_bracket',(1.82,y,.38),(2.60,y,.2),.06,dark)
  flange(b,'Gas_riser_union',(2.60,y+.10,.2),(0,1,0),.175)
 for p,d in [((-2.965,.45,0),(1,0,0)),((2.965,.45,0),(1,0,0)),((.38,1.8,2.75),(0,1,0))]:flange(b,'Gas_connection',p,d,.175)
 flow('Knockout_drain',[(2.26,8.27,.2),(2.26,2.70,.2),(1.7,2.7,.2)],.025)
 bore(A,(2,2.7,.2),(1.5,2.7,.2),.044)
 b.group='GasControlValve';b.cyl('Gas_valve_actuator',(2.60,1.32,.52),.12,.22,dark,axis='z');b.tube('Gas_valve_stem',[(2.6,1.32,.2),(2.6,1.32,.44)],.025,polish)
 b.group='Roof';flow('Relief_tail',[(1.15,10.07,.65),(1.15,10.07,-.10),(1.55,10.07,-.10),(1.55,10.31,-.10)],.055)
 B('Stack_light_bracket',(1.74,9.76,.3),(.48,.055,.08),dark);b.cyl('Stack_light_base',(1.92,9.83,.3),.085,.13,dark);b.cyl('Amber_stack_light',(1.92,9.96,.3),.075,.17,amber)
 # Rich side: absorber sump -> pump -> exchanger -> fourth regenerator tray.
 b.group='LiquidPipes'
 flow('Rich_suction',[(1.15,1.65,.65),(1.15,1.35,.65),(-.38,1.35,.65),(-.38,1.35,1.40),(-.38,.85,1.40),(-.38,.85,1.65)],.055)
 flow('Rich_exchanger_feed',[(-.38,1.00,1.71),(-.38,1.19,1.71),(-.88,1.19,1.71),(-.88,.96,.15),(-.88,.96,-.90),tuple(e0)],.055)
 flow('Rich_regenerator_return',[tuple(e1),(.82,1.58,.6),(.82,1.80,.6),(.82,1.80,-.7),(-.65,1.80,-.7),(-.65,4.40,-.7),(-1.20,4.40,-1.2)],.055)
 bore(R,(-.85,4.4,-.9),(-1.2,4.4,-1.2),.079)
 # Lean side uses shell nozzles at different axial stations, clear of the tube side.
 flow('Lean_suction',[(-1.55,2.22,-1.15),(-1.55,2.22,-.65),(-1.55,1.22,-.65),(-.05,1.22,-.65),(-.05,1.22,1.03),(.88,1.22,1.03),(.88,.65,1.03),(.88,.65,1.52),(.88,.85,1.52),(.88,.85,1.65)],.055)
 bore(R,(-1.55,2.22,-1.5),(-1.55,2.22,-.87),.079)
 flow('Lean_exchanger_feed',[(.88,1.0,1.71),(.88,1.21,1.71),(1.38,1.21,1.71),(1.38,1.21,-.30),(.15,1.21,-.30),(.15,1.67,-.30)],.055)
 flow('Lean_absorber_return',[(-.10,1.69,-.07),(-.10,2.1,-.07),(.18,2.1,-.07),(.18,8.75,-.07),(.85,8.75,.4)],.055)
 bore(A,(.3,8.75,.0),(1.15,8.75,.65),.082)
 for y in [3.5,5.6,7.7]:b.beam('Lean_riser_clip',(.58,y,.17),(.18,y,-.07),.033,steel)
 flow('Fresh_media',[(0,.65,3),(0,.65,2.92),(0,1.1,2.92),(0,1.1,2.45),(1.6,1.1,2.45),(1.6,.65,2.1),(1.6,.65,1.20),(.88,.65,1.2)],.05)
 flange(b,'Media_connection',(0,.65,2.965),(0,0,1),.05)
 # Regenerator overhead has a compact cooling coil and receiver before the liquid-only waste port.
 b.group='Recovery';b.cyl('Overhead_condenser',(-2.23,4.85,-1.65),.21,1.0,satin)
 for y in [4.4,5.3]:b.beam('Condenser_bracket',(-1.92,y,-1.65),(-2.23,y,-1.65),.055,dark)
 receiver=b.cyl('Recovered_liquor_receiver',(-2.05,1.0,-2.18),.23,.80,satin)
 for x in [-2.20,-1.90]:B('Receiver_leg',(x,.49,-2.18),(.07,.28,.14),dark)
 b.group='LiquidPipes';flow('Regenerator_overhead',[(-1.35,7.17,-1.5),(-2.23,7.17,-1.5),(-2.23,5.36,-1.5),(-2.23,5.25,-1.65)],.065)
 flow('Condensate_to_receiver',[(-2.23,4.4,-1.65),(-2.23,1.7,-1.65),(-2.05,1.7,-2.18),(-2.05,1.36,-2.18)],.05)
 flow('Spent_draw',[(-2.05,.65,-2.18),(-2.05,.65,-2.55),(-2,.65,-2.55),(-2,.65,-3)],.05);flange(b,'Spent_connection',(-2,.65,-2.965),(0,0,1),.05)
 # Passive finned overhead cooler; no invented utility pipe ends.
 b.group='Recovery'
 for yy in [4.40+i*.055 for i in range(18)]:ring(b,surf,'Condenser_cooling_fin',(-2.23,yy,-1.65),(0,1,0),.209,.30,.012,steel,32)
 # Ground-level gas run has saddles between the service crossings.
 b.group='Structure'
 for xx in [-1.7,-.5]:
  B('Gas_ground_pedestal',(xx,.15,2.75),(.28,.30,.30),dark)
  ring(b,surf,'Gas_ground_saddle',(xx,.45,2.75),(1,0,0),.174,.205,.09,dark,24)
 # Compact switchback stairs on west side, six rises and continuous landings.
 b.group='Access'
 for x in [-2.55,-.65]:
  for z in [-.12,2.46]:B('Stair_column',(x,4.3,z),(.085,7.9,.085),dark)
 for flight in range(6):
  y0=.35+flight*1.30;y1=y0+1.30;xc=-2.07 if flight%2==0 else -1.12;z0,z1=(2.12,.24) if flight%2==0 else (.24,2.12)
  for dx in [-.40,.40]:
   b.beam('Stair_stringer',(xc+dx,y0-.08,z0),(xc+dx,y1-.08,z1),.065,dark)
   for h in [.5,1.0]:b.beam('Stair_handrail',(xc+dx,y0+h,z0),(xc+dx,y1+h,z1),.033,yellow)
   for t in [0,.5,1]:b.beam('Stair_stanchion',(xc+dx,y0+(y1-y0)*t,z0+(z1-z0)*t),(xc+dx,y0+(y1-y0)*t+1,z0+(z1-z0)*t),.027,yellow)
  for i in range(1,9):
   t=i/8;z=z0+(z1-z0)*t;y=y0+(y1-y0)*t;B('Stair_tread',(xc,y-.025,z),(.78,.05,.27),steel)
   for j in [-.3,0,.3]:B('Tread_grip',(xc+j,y+.006,z),(.025,.013,.23),dark)
  north=flight%2==0;landing_z=-.16 if north else 2.52
  B('Stair_landing',(-1.595,y1-.04,landing_z),(1.97,.08,.84),dark)
  stair_landing(b,'Landing_guard',y1,north,yellow,open_east=not north,open_north=abs(y1-4.25)<.01)
 # Three galleries serve absorber manways; middle also connects to regenerator.
 for y in [2.95,5.55,8.15]:
  B('Absorber_gallery',(-.26,y-.04,1.775),(1.08,.08,2.25),dark)
  for z in [.69,2.27]:
   b.beam('Gallery_support',(-.65,y-.70,.24 if z<1 else 2.46),(.20,y-.07,z),.055,dark)
  guard(b,'Gallery_outer',[(-.77,2.90),(.25,2.90),(.25,.69),(-.77,.69)],y,yellow)
  guard(b,'Gallery_west',[(-.77,.69),(-.77,2.10)],y,yellow)
 # Bridge now meets the north stair landing; its door moves with its working platform.
 B('Regenerator_bridge',(-1.38,4.21,-.47),(1.65,.08,.55),dark)
 guard(b,'Bridge_west',[(-2.18,-.22),(-2.18,-.72),(-1.68,-.72)],4.25,yellow)
 guard(b,'Bridge_east',[(-1.03,-.72),(-.58,-.72),(-.58,-.22)],4.25,yellow)
 # Side-entry davit manways with bored necks; covers on the camera-facing half.
 for label,cx,cz,r,ys,d in [('Absorber',1.15,.65,.75,[3.28,5.88,8.48],Vector((-.8,0,.6))),('Regenerator',-1.35,-1.5,.6,[4.58],Vector((0,0,1)))]:
  b.group='ShellFront'
  for y in ys:
   p=Vector((cx,y,cz))+d*(r-.04);q=Vector((cx,y,cz))+d*(r+.17);pipe(b,label+'_manway',[p,q],.19,steel);bore(shells[label],tuple(p-d*.1),tuple(q),.211)
   flange(b,label+'_manway_flange',q,d,.19);b.tube(label+'_manway_cover',[q,q+d*.045],.23,satin)
   tangent=Vector((d.z,0,-d.x))
   for j in range(12):
    t=j*math.tau/12;v=q+tangent*(.212*math.cos(t))+Vector((0,.212*math.sin(t),0));b.tube('Manway_bolt',[v+d*.045,v+d*.075],.014,dark)
   b.beam('Manway_davit',tuple(p+Vector((0,.31,0))),tuple(q+Vector((0,.31,0))),.028,steel);b.beam('Manway_hanger',tuple(q+Vector((0,.31,0))),tuple(q+Vector((0,.18,0))),.02,steel)
 # Instrument cabinet faces south, outside the stair entry, with physically supported lines.
 b.group='Instruments';B('Control_cabinet',(-2.22,1.15,2.14),(.57,1.1,.36),sheet)
 for x in [-2.42,-2.02]:B('Cabinet_leg',(x,.51,2.14),(.06,.34,.08),dark)
 for x in [-2.35,-2.12]:
  b.tube('Cabinet_gauge',[(x,1.40,2.325),(x,1.40,2.35)],.072,steel);b.tube('Gauge_face',[(x,1.40,2.35),(x,1.40,2.355)],.06,white);b.beam('Gauge_needle',(x,1.40,2.36),(x-.025,1.44,2.36),.009,dark)
 B('Chart_recess',(-2.22,1.09,2.328),(.35,.23,.022),black)
 for j in range(5):B('Chart_grid',(-2.22,1.02+j*.035,2.342),(.30,.006,.003),steel)
 B('Cabinet_handle',(-1.99,.91,2.34),(.025,.15,.025),dark)
 # Shift the whole cabinet to the clear ground-level bay beneath the upper return flight.
 for ob in col.objects:
  if ob.get('assembly')=='Instruments':move(ob,x=1.10)
 B('Instrument_junction',(-.60,5.50,2.46),(.16,.22,.13),sheet)
 for dx in [0,.035]:
  pipe(b,'Instrument_conduit',[(-1.12+dx,.74,2.14),(-.60+dx,.74,2.46),(-.60+dx,5.5,2.46)],.012,steel)
  for y in [1.0,2.9,4.6]:b.beam('Conduit_clip',(-.65,y,2.46),(-.58,y,2.46),.023,dark)
 for ob in col.objects:
  if ob.get('curved_surface'):smooth(ob) # restore split normals after nozzle booleans
  if any(m in [satin,steel,paint,sheet,polish] for m in ob.data.materials):
   for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 return b

def check(b):
 errors=[];count=validate_guards(b)
 for ob in b.col.objects:
  lo,hi=bounds(ob);count+=1
  if any(lo[i]<[-3,0,-3][i]-.003 or hi[i]>[3,10.4,3][i]+.003 for i in range(3)):errors.append(ob.name+' outside envelope')
  if not ob.data.uv_layers or not ob.data.color_attributes.get('Weathering'):errors.append(ob.name+' lacks surface attributes')
 def tree(o):return BVHTree.FromPolygons([v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],all_triangles=False)
 pipes=[o for o in b.col.objects if o.name.startswith(('Gas_inlet','Gas_outlet','Rich_suction','Rich_exchanger_feed','Rich_regenerator_return','Lean_suction','Lean_exchanger_feed','Lean_absorber_return','Fresh_media','Spent_draw','Boilup_return','Reboiler_draw'))]
 targets=[o for o in b.col.objects if o.name.startswith(('Absorber_cladding','Regenerator_cladding','Stair_tread','Stair_column','Stair_stringer','Stair_landing','Absorber_gallery','Shared_concrete_slab','Absorber_leg','Regenerator_leg','Absorber_brace','Regenerator_brace','Exchanger_saddle','Kettle_saddle','Gallery_support','Gallery_post','Gallery_front_rail'))]
 cache={o.name:tree(o) for o in pipes+targets}
 for p in pipes:
  for t in targets:
   count+=1
   if cache[p.name].overlap(cache[t.name]):errors.append(p.name+' intersects '+t.name)
 for i,p in enumerate(pipes):
  for q in pipes[i+1:]:
   count+=1
   if p.name.startswith('Lean_suction') and q.name.startswith('Fresh_media'):continue # documented make-up tee
   if q.name.startswith('Lean_suction') and p.name.startswith('Fresh_media'):continue
   if cache[p.name].overlap(cache[q.name]):errors.append(p.name+' crosses separate circuit '+q.name)
 # Exact geometry results are retained even on a failed iteration; no thresholds relaxed.
 report={'checks':count,'failures':errors,'scope':'All-LOD bounds and UV/weathering; main process pipe versus vessel shell, staircase, gallery and foundation mesh intersections. Fitted nozzles excluded; static rest pose, not exhaustive plant certification.'}
 (out/('geometry-'+b.lod+'.json')).write_text(json.dumps(report,indent=2))
 assert not errors,errors
 return report
metrics={};checks={};runtime=[];parents={};sources=[]
for lod in ['near','medium','far']:
 b=build(lod);checks[lod]=check(b);sources.append(b.col);totals={'triangles':0,'surfaces':0}
 for group in sorted({ob['assembly'] for ob in b.col.objects}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for src in b.col.objects:
   if src['assembly']!=group:continue
   ob=src.copy();ob.data=src.data.copy();scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=group+'_'+lod;ob.data.calc_loop_triangles();totals['triangles']+=len(ob.data.loop_triangles);totals['surfaces']+=len(ob.data.materials)
  if group not in parents:
   par=bpy.data.objects.new(group,None);scene.collection.objects.link(par);parents[group]=par;runtime.append(par)
   if group in ['RichPump','LeanPump','GasControlValve']:par.matrix_world=transform([-.38,.85,1.84] if group=='RichPump' else [.88,.85,1.84] if group=='LeanPump' else [2.6,1.32,.44],[0,0,0])
  ob.parent=parents[group];ob.matrix_parent_inverse=parents[group].matrix_world.inverted();runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod] and totals['surfaces']<=spec['budget']['surfaces'],totals
for port in ends:
 ob=bpy.data.objects.new('Port_'+port['id'],None);scene.collection.objects.link(ob);ob.matrix_world=transform(asset_contract.position(port,spec['footprint']),[0,0,0]);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0];bpy.ops.export_scene.gltf(filepath=str(out/'contactor_g3.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('contactor_g3_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'contactor_g3.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',[dict(p,position=asset_contract.position(p,spec['footprint'])) for p in ends])]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('CONTACTOR_G3_COMPLETE',json.dumps(metrics))
