"""TL5 two-bed converter with preserved five-port contract."""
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
doc=root/'docs/asset-workflow/reviews/contactor-g4';spec=json.loads((doc/'scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256'];assert not asset_contract.contract_problems(spec)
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

teal=mat('Emissive_LedTeal');red=mat('Accent_SignalRed')
catalyst=bpy.data.materials.new('Contactor_CatalystCeramic');catalyst.use_nodes=True;bs=catalyst.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.19,.17,.13,1);bs.inputs['Roughness'].default_value=.82

# Scoped transparency/emission: the shared binder intentionally defaults to opaque materials.
glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.18
glass.surface_render_method='DITHERED'
for em,strength in [(teal,.65),(amber,.5)]:
 bs=em.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=bs.inputs['Base Color'].default_value;bs.inputs['Emission Strength'].default_value=strength

def reducer(b,name,p,q,r0,r1):
 p,q=Vector(p),Vector(q);axis=(q-p).normalized();u=axis.cross(Vector((0,1,0)))
 if u.length<.01:u=axis.cross(Vector((1,0,0)))
 u.normalize();v=axis.cross(u);n=32 if b.lod=='near' else 16;verts=[]
 for c,r in [(p,r0),(q,r1),(q,r1-.014),(p,r0-.014)]:
  verts.extend(tuple(c+r*(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))) for i in range(n))
 faces=[(k*n+i,k*n+(i+1)%n,((k+1)%4)*n+(i+1)%n,((k+1)%4)*n+i) for k in range(4) for i in range(n)]
 return smooth(b.mesh(name,verts,faces,steel))

def build(lod):
 random.seed(94004);col=bpy.data.collections.new('contactor_g4_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,satin,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or steel,axis)
 shells=[];cx,cz=1.0,-.6
 def flow(n,pts,r=.175,m=steel):return pipe(b,n,pts,r,m)
 def bore(parts,p,q,r):
  for ob in parts:cut(ob,b.tube('Temporary_bore',[p,q],r,steel))
 b.group='Foundation';slab=B('Shared_concrete_slab',(0,.175,0),(5.6,.35,5.6),concrete)
 for x,z,sx,sz in [(-2.7,-.4,.55,1.5),(-2,-.8,1.8,.55),(2.65,.28,.7,1.2)]:cut(slab,B('Temporary_gas_recess',(x,.35,z),(sx,.30,sz),dark))
 from industrial_finishes import concrete_uv
 concrete_uv(slab)
 for x0,x1,z in [(-2.8,-.4,-2.72),(.4,2.8,-2.72),(-2.8,-.18,2.72),(.18,2.8,2.72)]:B('Bund',((x0+x1)/2,.43,z),(x1-x0,.16,.12),concrete)
 for x in [-2.72,2.72]:
  for z0,z1 in [(-2.7,-1.1),(1.0,2.7)]:B('Bund',(x,.43,(z0+z1)/2),(.12,.16,z1-z0),concrete)
 # Hollow continuous skirt and pressure shell; front half removable for inspection.
 for group,start in [('ShellFront',0),('ShellBack',math.pi)]:
  b.group=group
  for y0,y1,r,m in [(.35,2.4,.85,satin),(2.4,8.6,.8,satin),(8.6,10.3,.8,paint)]:shells.append(move(shell_sector(b,'Converter_shell',y0,y1,r-.027,r,start,start+math.pi,m),cx,z=cz))
  for y,rad in [(.43,.87),(2.40,.83),(5.65,.812),(8.6,.814),(10.28,.82)]:move(shell_sector(b,'Shell_seam',y-.018,y+.018,rad-.015,rad,start,start+math.pi,steel),cx,z=cz)
 b.group='Roof';head=move(spherical_head(b,'Green_formed_head',10.3,.8,.50,.025,.30,paint),cx,z=cz);shells.append(head)
 ring(b,surf,'Loading_hatch_neck',(cx,10.78,cz),(0,1,0),.275,.33,.18,steel,48)
 b.group='CatalystDavit';b.cyl('Loading_hatch_cover',(cx,10.91,cz),.365,.075,satin)
 for i in range(12):
  t=i*math.tau/12;b.cyl('Hatch_bolt',(cx+.338*math.cos(t),10.963,cz+.338*math.sin(t)),.018,.035,dark)
 b.cyl('Davit_post',(1.63,11.10,-.7),.062,1.1,polish);b.beam('Davit_arm',(1.63,11.62,-.7),(1,11.62,-.6),.075,steel);b.beam('Davit_brace',(1.63,11.18,-.7),(1.05,11.62,-.6),.037,steel)
 b.tube('Hatch_lift_link',[(1,11.62,-.6),(1,10.97,-.6)],.018,polish)
 B('Davit_LED',(1.57,11.1,-.70),(.018,.8,.025),teal)
 b.group='Roof';ring(b,surf,'Davit_socket',(1.63,10.63,-.7),(0,1,0),.061,.10,.16,dark,24)
 b.beam('Davit_foot_bracket',(1.63,10.58,-.7),(1.35,10.65,-.7),.085,steel)
 flow('Relief_tail',[(1.38,10.59,-.95),(1.95,10.59,-.95),(1.95,11.35,-.95)],.05)
 b.cyl('Relief_body',(1.51,10.59,-.95),.09,.18,steel,axis='x')
 # Curved bottom pressure head is above the dry skirt space.
 b.group='BottomHead';bottom=move(spherical_head(b,'Converter_bottom_head',2.4,.8,.37,.025,.09,satin),cx,z=cz)
 for v in bottom.data.vertices:v.co.z=4.8-v.co.z
 # Dry skirt access door and ventilation; this is not an opening into the pressure shell.
 b.group='ShellFront';direction=Vector((-.7071068,0,.7071068));tangent=Vector((direction.z,0,-direction.x));base=Vector((cx,1.17,cz));doorparts=[]
 for ob in shells[:]:
  if 'Converter_shell' not in ob.name:continue
  # Only the skirt intersects this tool.
  cut(ob,b.beam('Temporary_skirt_door',base+direction*.65,base+direction*1.05,.70,dark,depth=1.4))
 door=b.beam('Skirt_access_door',base+direction*.842,base+direction*.868,.66,sheet,depth=1.35)
 for y in [.58,1.75]:b.beam('Door_hinge',base+direction*.88-tangent*.34+Vector((0,y-1.17,0)),base+direction*.88-tangent*.34+Vector((0,y-1.10,0)),.04,steel)
 for j in range(4):
  p=base+direction*.881+Vector((0,-.27+j*.11,0));b.beam('Door_vent_slot',p-tangent*.21,p+tangent*.21,.035,black,depth=.013)
 p=base+direction*.889+Vector((0,.72,0));b.beam('Skirt_door_LED',p-tangent*.32,p+tangent*.32,.022,teal)
 # Two porous-bed proxies with exposed granules and true open support grids.
 b.group='CatalystBeds'
 for y0,y1 in [(3.2,5.2),(6.4,8.0)]:
  b.cyl('Catalyst_bulk_proxy',(cx,(y0+y1)/2,cz),.713,y1-y0,catalyst)
  # Visible outside grains are enlarged for review, not literal catalyst particle dimensions.
  n={'near':48,'medium':32,'far':20}[lod];rows={'near':16,'medium':10,'far':6}[lod];vs=[];fs=[]
  for j in range(rows):
   for i in range(n):
    t=(i+.5*(j%2))*math.tau/n;r=.716;h=y0+(j+.5)*(y1-y0)/rows;rad=.028 if lod=='near' else .038
    centre=Vector((cx+r*math.cos(t),h,cz+r*math.sin(t)));axis=Vector((-.3*math.sin(t),1,.3*math.cos(t))).normalized();u=axis.cross(Vector((0,0,1))).normalized();v=axis.cross(u);st=len(vs)
    for dy in [-.045,.045]:
     for k in range(6):vs.append(tuple(centre+axis*dy+rad*(u*math.cos(k*math.tau/6)+v*math.sin(k*math.tau/6))))
    fs.extend(tuple(st+a for a in f) for f in [(k,(k+1)%6,6+(k+1)%6,6+k) for k in range(6)]+[tuple(range(5,-1,-1)),tuple(range(6,12))])
  b.mesh('Catalyst_surface_grains',vs,fs,catalyst)
  for y in [y0-.035,y1+.045]:
   ring(b,surf,'Bed_support_ring',(cx,y,cz),(0,1,0),.69,.775,.06,steel,48)
   for i in range(-7,8):
    d=i*.09;ext=math.sqrt(.73*.73-d*d)
    b.beam('Bed_grid',(cx+d,y,cz-ext),(cx+d,y,cz+ext),.024,steel,depth=.035)
    b.beam('Bed_retaining_wire',(cx-ext,y+.018,cz+d),(cx+ext,y+.018,cz+d),.009,steel)
 # Quench ring and open mixer below it, separating the two catalyst beds.
 b.group='QuenchInternals';pts=[(cx+.61*math.cos(i*math.tau/64),5.8,cz+.61*math.sin(i*math.tau/64)) for i in range(65)];pipe(b,'Quench_ring',pts,.04,steel)
 for i in range(24):
  t=i*math.tau/24;pipe(b,'Quench_nozzle',[(cx+.61*math.cos(t),5.8,cz+.61*math.sin(t)),(cx+.54*math.cos(t),5.69,cz+.54*math.sin(t))],.012,polish)
 for i in range(-3,4):
  x=i*.18;extent=math.sqrt(.7*.7-x*x);b.beam('Mixer_vane',(cx+x,5.48,cz-extent),(cx+x+.04,5.56,cz+extent),.075,steel,depth=.014)
 # Glass inspection ports are game-readability concessions, accessible from galleries.
 b.group='ShellFront';view_direction=Vector((0,0,1));view_tangent=Vector((1,0,0))
 for y in [4.95,7.91]:
  p=Vector((cx,y,cz))+view_direction*.76;q=Vector((cx,y,cz))+view_direction*.97
  bore(shells,tuple(p-view_direction*.10),tuple(q),.209);pipe(b,'Bed_view_neck',[p,q],.200,steel)
  ring(b,surf,'View_port_bezel',q,view_direction,.171,.250,.075,polish,48)
  ring(b,surf,'View_port_LED',q+view_direction*.044,view_direction,.173,.193,.010,teal,48)
  b.tube('Bed_view_glass',[q+view_direction*.045,q+view_direction*.054],.172,glass)
  for i in range(8):
   t=i*math.tau/8;c=q+view_tangent*(.228*math.cos(t))+Vector((0,.228*math.sin(t),0));b.tube('View_bezel_bolt',[c,c+view_direction*.055],.012,dark)
 # Capped maintenance nozzle is deliberately disconnected from all process lines.
 b.group='Maintenance';pipe(b,'Catalyst_unload_neck',[(1.4,2.3,-.6),(1.4,1.10,-.6),(1.4,1.10,-1.60)],.135,steel)
 bore(shells,(1.4,1.1,-1.1),(1.4,1.1,-1.75),.16)
 ring(b,surf,'Unload_flange',(1.4,1.1,-1.63),(0,0,1),.123,.20,.055,steel,32);b.cyl('Unload_blind',(1.4,1.1,-1.67),.195,.055,satin,axis='z');ring(b,surf,'Unload_red_rim',(1.4,1.1,-1.7),(0,0,1),.174,.196,.016,red,32)
 for i in range(8):
  t=i*math.tau/8;b.tube('Unload_bolt',[(1.4+.176*math.cos(t),1.1+.176*math.sin(t),-1.70),(1.4+.176*math.cos(t),1.1+.176*math.sin(t),-1.73)],.014,dark)
 bore([bottom],(1.4,2.45,-.6),(1.4,1.95,-.6),.160)
 # Preheater behind north heat throat. Removable cover reveals a supported internal feed coil.
 b.group='Preheater';heater=B('Preheater_casing',(0,1.18,-2.18),(1.2,1.66,1.13),sheet);cut(heater,B('Temporary_heater_cavity',(0,1.20,-2.18),(1.07,1.45,1.01),dark))
 B('Preheater_foot',(0,.43,-2.18),(1.3,.16,1.18),dark)
 b.group='PreheaterCover';heater_top=B('Preheater_green_top',(0,2.04,-2.18),(1.24,.12,1.17),paint)
 b.group='Preheater';B('Heat_receiver',(0,1.05,-2.79),(.56,.56,.40),dark)
 for x in [-.26,.26]:B('Heat_throat_side',(x,1.05,-2.94),(.08,.52,.12),steel)
 for y in [.79,1.31]:B('Heat_throat_edge',(0,y,-2.94),(.52,.08,.12),steel)
 B('Heat_throat_dark',(0,1.05,-2.88),(.43,.43,.012),black)
 pts=[]
 for i in range(129):
  t=i/128*math.tau*4;pts.append((.36*math.cos(t),.68+i/128*1.08,-2.18+.36*math.sin(t)))
 coil=flow('Preheater_feed_coil',pts,.06,dark)
 for x in [-.42,.42]:B('Coil_support',(x,1.22,-2.18),(.035,1.24,.7),steel)
 # Feed/effluent exchanger: independent tube and shell connections.
 b.group='Exchanger';b.cyl('Feed_effluent_exchanger',(.2,1.25,1.25),.25,2.4,satin,axis='x')
 for x in [-1.03,1.43]:
  b.cyl('Exchanger_head',(x,1.25,1.25),.29,.075,satin,axis='x');ring(b,surf,'Exchanger_flange',(x,1.25,1.25),(1,0,0),.21,.32,.07,steel,40)
  for i in range(12):
   t=i*math.tau/12;b.tube('Exchanger_bolt',[(x-.07,1.25+.297*math.cos(t),1.25+.297*math.sin(t)),(x+.07,1.25+.297*math.cos(t),1.25+.297*math.sin(t))],.014,dark)
 for x in [-.45,.85]:
  B('Exchanger_saddle',(x,.69,1.25),(.16,.68,.42),dark);ring(b,surf,'Exchanger_clamp',(x,1.25,1.25),(1,0,0),.249,.277,.06,steel,32)
 b.group='GasPipes'
 flow('Gas_inlet',[(-3,.45,0),(-2.79,.45,0),(-2.79,.45,-.8),(-1.20,.45,-.8),(-1.20,1.25,-.8),(-1.20,1.25,1.25),(-1.0,1.25,1.25)])
 flow('Feed_to_preheater',[(1.40,1.25,1.25),(1.9,1.25,1.25),(1.9,1.25,1.70),(1.9,2.35,1.70),(2.25,2.35,1.70),(2.25,2.35,-2.18),(.95,2.35,-2.18),(.95,1.4,-2.18),(.36,.68,-2.50)])
 bore([heater],(.95,1.4,-2.18),(.36,.68,-2.50),.23)
 reducer(b,'Coil_inlet_reducer',(.36,.68,-2.50),(.36,.68,-2.18),.175,.06)
 flow('Hot_feed_riser',[(.36,1.76,-1.86),(.36,2.4,-1.86),(.25,2.4,-2.18),(.25,10,-2.18),(1,10,-2.18),(1,10,-1.10)])
 reducer(b,'Coil_outlet_reducer',(.36,1.76,-2.18),(.36,1.76,-1.86),.06,.175)
 bore([heater,heater_top],(.36,1.76,-1.86),(.36,2.5,-1.86),.21);bore(shells,(1,10,-1.7),(1,10,-1.05),.205)
 for y in [3.1,5.9,8.7]:b.beam('Feed_riser_bracket',(.67,y,-1.31),(.25,y,-2.18),.055,dark)
 for z in [-2.18,1.70]:
  B('Pipe_bridge_post',(2.25,1.30,z),(.085,1.9,.085),dark);ring(b,surf,'Pipe_bridge_clamp',(2.25,2.35,z),(0,0,1),.174,.21,.06,dark,24)
 flow('Converted_to_exchanger',[(1,2.11,-.6),(1,1.85,-.6),(.55,1.85,-.6),(.55,1.85,.8),(.55,1.40,1.20)],.14)
 bore(shells,(.55,1.85,-.6),(.55,1.85,.4),.166);bore([bottom],(1,2.45,-.6),(1,1.9,-.6),.165)
 flow('Exchanger_to_knockout',[(-.25,1.38,1.20),(-.25,1.85,1.20),(2.45,1.85,1.20),(2.45,1.40,1.20),(2.45,1.40,.82)],.14)
 b.group='Knockout';ko=b.cyl('Knockout_shell',(2.25,1.10,.55),.35,1.1,satin);b.cyl('Knockout_top',(2.25,1.68,.55),.36,.08,satin);b.cyl('Knockout_bottom',(2.25,.52,.55),.36,.08,satin)
 for x in [2.02,2.48]:B('Knockout_leg',(x,.43,.55),(.07,.16,.2),dark)
 b.group='GasPipes';flow('Gas_outlet',[(2.4,1.10,.55),(2.66,1.10,.55),(2.66,.45,.55),(2.66,.45,0),(3,.45,0)])
 for p in [(-2.965,.45,0),(2.965,.45,0)]:flange(b,'Gas_connection',p,(1,0,0),.175)
 b.group='GasControlValve';b.cyl('Outlet_actuator',(2.62,1.37,.55),.09,.19,dark);b.tube('Outlet_actuator_stem',[(2.62,1.10,.55),(2.62,1.29,.55)],.025,polish)
 b.group='Vent';flow('Knockout_relief',[(2.25,1.70,.55),(2.25,1.98,.55),(1.98,1.98,.55),(1.98,11.32,.55)],.045)
 for y in [3,5.6,8.2,10.5]:b.beam('Vent_bracket',(1.62,y,-.10),(1.98,y,.55),.035,steel)
 b.cyl('Beacon_base',(1.98,11.39,.55),.08,.12,dark);b.cyl('Amber_beacon',(1.98,11.50,.55),.074,.12,amber)
 # Quench is the only liquid inlet; condensate is the only liquid outlet.
 b.group='LiquidPipes';flow('Quench_supply',[(0,.65,3),(0,.65,2.2),(.35,.65,2.2),(.35,1.3,2.2),(.1,1.3,1.85),(.1,5.8,1.85),(.1,5.8,.2),(.57,5.8,-.17)],.05)
 bore(shells,(.1,5.8,.2),(.65,5.8,-.25),.075)
 for y in [2.5,5.0]:b.beam('Quench_riser_clip',(-.65,y,2.46),(.1,y,1.85),.036,dark)
 flow('Condensate_draw',[(2.25,.60,.55),(2.25,.60,-1.55),(-2,.60,-1.55),(-2,.65,-3)],.05)
 for p in [(0,.65,2.965),(-2,.65,-2.965)]:flange(b,'Liquid_connection',p,(0,0,1),.05)
 b.group='QuenchValve';b.cyl('Quench_positioner',(.35,1.35,2.32),.10,.13,dark,axis='z');b.tube('Quench_valve_stem',[(.35,1.3,2.2),(.35,1.35,2.32)],.022,polish)
 # Seven alternating stair flights, with the three main galleries at inspection and hatch levels.
 b.group='Access'
 for x in [-2.55,-.65]:
  for z in [-.12,2.46]:B('Stair_column',(x,5.52,z),(.085,10.34,.085),dark)
 levels=[.35,1.63,2.91,4.19,5.79,7.39,8.99,10.59]
 for f in range(7):
  y0,y1=levels[f:f+2];xc=-2.07 if f%2==0 else -1.12;z0,z1=(2.12,.24) if f%2==0 else (.24,2.12)
  for dx in [-.40,.40]:
   b.beam('Stair_stringer',(xc+dx,y0-.08,z0),(xc+dx,y1-.08,z1),.065,steel)
   b.beam('Stringer_LED',(xc+dx,y0-.13,z0),(xc+dx,y1-.13,z1),.014,teal)
   for h in [.5,1.0]:b.beam('Stair_handrail',(xc+dx,y0+h,z0),(xc+dx,y1+h,z1),.030,yellow)
   for t in [0,.5,1]:b.beam('Stair_stanchion',(xc+dx,y0+(y1-y0)*t,z0+(z1-z0)*t),(xc+dx,y0+(y1-y0)*t+1,z0+(z1-z0)*t),.027,yellow)
  for i in range(1,10):
   t=i/9;y=y0+(y1-y0)*t;z=z0+(z1-z0)*t;B('Stair_tread',(xc,y-.025,z),(.78,.05,.24),steel)
   for j in [-.28,0,.28]:B('Tread_grip',(xc+j,y+.006,z),(.02,.012,.20),dark)
  north=f%2==0;lz=-.16 if north else 2.52
  B('Stair_landing',(-1.595,y1-.04,lz),(1.97,.08,.84),dark)
  stair_landing(b,'Landing_guard',y1,north,yellow,open_east=f in [2,4,6])
 for y in [4.19,7.39,10.59]:
  deck=B('Converter_gallery',(.52,y-.04,.15),(2.8,.08,1.40),steel);cut(deck,b.cyl('Temporary_gallery_clearance',(cx,y,cz),.87,.3,dark))
  for z in [-.02,.82]:
   b.beam('Gallery_brace',(-.65,y-.68,-.12),(.40,y-.08,z),.055,dark)
  guard(b,'Gallery_outer',[(-.85,.27),(-.85,.82),(1.88,.82),(1.88,-.02)],y,yellow)
  guard(b,'Gallery_landing_link',[(-.65,-.56),(-.65,-.52)],y,yellow)
  guard(b,'Gallery_back_left',[(-.85,-.52),(.10,-.52)],y,yellow)
  guard(b,'Gallery_back_right',[(1.87,-.52),(1.88,-.02)],y,yellow)
  # The top head drops below guard height: protect the vessel-side cutout, leaving a hatch gate.
  if y>10:
   guard(b,'Top_inner_left',[(.10,-.52),(.13,-.25),(.35,.03)],y,yellow)
   guard(b,'Top_inner_right',[(1.65,.03),(1.87,-.25),(1.87,-.52)],y,yellow)
   gate(b,'Top_hatch_access',(.35,.03),(1.65,.03),y,yellow)
  b.beam('Gallery_outer_brace',(1.57,y-.60,-.04),(1.75,y-.08,.82),.055,dark)
  b.beam('Gallery_LED',(-.85,y-.08,.82),(1.91,y-.08,.82),.020,teal)
 # Ground instrument panel, outside the first stair flight and in front of exchanger.
 b.group='Instruments';B('Control_cabinet',(-.85,1.22,2.14),(.80,1.35,.38),sheet)
 for x in [-1.14,-.56]:B('Cabinet_leg',(x,.49,2.14),(.06,.28,.11),dark)
 B('Panel_recess',(-.85,1.25,2.336),(.65,1.07,.025),black)
 for y in [1.00,1.40]:
  B('Screen_frame',(-.85,y,2.355),(.50,.26,.025),steel);B('Screen',(-.85,y,2.372),(.44,.20,.010),black)
  for i in range(4):B('Screen_trace',(-1.0+i*.10,y-.025+i*.015,2.380),(.075,.016,.005),teal)
 for x in [-1.05,-.84,-.63]:b.cyl('Panel_button',(x,.79,2.38),.025,.025,teal,axis='z')
 B('Panel_glass',(-.85,1.23,2.397),(.64,1.03,.010),glass)
 B('Cabinet_handle',(-.47,1.12,2.4),(.024,.18,.025),dark)
 for dx in [0,.04]:pipe(b,'Instrument_conduit',[(-.66+dx,.75,2.0),(-.60+dx,.75,2.46),(-.60+dx,5.2,2.46)],.012,steel)
 B('Instrument_junction',(-.60,5.2,2.46),(.18,.24,.13),sheet)
 for ob in col.objects:
  if ob.get('curved_surface'):smooth(ob)
  if any(m in [satin,steel,paint,sheet,polish] for m in ob.data.materials):
   for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 return b
def check(b):
 errors=[];count=validate_guards(b)
 for ob in b.col.objects:
  lo,hi=bounds(ob);count+=1
  if any(lo[i]<[-3,0,-3][i]-.003 or hi[i]>[3,11.8,3][i]+.003 for i in range(3)):errors.append(ob.name+' outside envelope')
  if not ob.data.uv_layers or not ob.data.color_attributes.get('Weathering'):errors.append(ob.name+' lacks surface attributes')
 def tree(o):return BVHTree.FromPolygons([v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],all_triangles=False)
 pipes=[o for o in b.col.objects if o.name.startswith(('Gas_inlet','Gas_outlet','Feed_to_preheater','Hot_feed_riser','Converted_to_exchanger','Exchanger_to_knockout','Quench_supply','Condensate_draw','Catalyst_unload_neck'))]
 targets=[o for o in b.col.objects if o.name.startswith(('Converter_shell','Converter_bottom_head','Stair_tread','Stair_column','Stair_stringer','Stair_landing','Converter_gallery','Shared_concrete_slab','Gallery_brace','Gallery_outer_brace','Exchanger_saddle','Preheater_casing','Preheater_green_top'))]
 cache={o.name:tree(o) for o in pipes+targets}
 for p in pipes:
  for t in targets:
   count+=1
   if cache[p.name].overlap(cache[t.name]):errors.append(p.name+' intersects '+t.name)
 for i,p in enumerate(pipes):
  for q in pipes[i+1:]:
   count+=1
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
   if group in ['QuenchValve','CatalystDavit','GasControlValve']:par.matrix_world=transform([.35,1.3,2.2] if group=='QuenchValve' else [1.63,10.63,-.7] if group=='CatalystDavit' else [2.62,1.29,.55],[0,0,0])
  ob.parent=parents[group];ob.matrix_parent_inverse=parents[group].matrix_world.inverted();runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod] and totals['surfaces']<=spec['budget']['surfaces'],totals
for port in ends:
 ob=bpy.data.objects.new('Port_'+port['id'],None);scene.collection.objects.link(ob);ob.matrix_world=transform(asset_contract.position(port,spec['footprint']),[0,0,0]);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0];bpy.ops.export_scene.gltf(filepath=str(out/'contactor_g4.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('contactor_g4_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'contactor_g4.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',[dict(p,position=asset_contract.position(p,spec['footprint'])) for p in ends])]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('CONTACTOR_G4_COMPLETE',json.dumps(metrics))
