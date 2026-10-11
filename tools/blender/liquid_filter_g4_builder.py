"""TL5 membrane filtration skid. Static geometry with explicit banked liquid endpoints."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from separation_shapes import bounds,surf
from fabricated_ducts import ring
from forge_extraction import hollow_path
from pipe_shapes import rounded_path
from mechanical_shapes import cylinder
from contract_checks import transform
from access_guards import guard,gate,validate as validate_guards
import shared_materials,asset_contract
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
doc=root/'docs/asset-workflow/reviews/liquid-filter-g4';spec=json.loads((doc/'scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256'];assert not asset_contract.contract_problems(spec)
library=json.loads((root/'data/catalog/style_tokens.json').read_text());assert not asset_contract.port_problems(spec,library);ends=asset_contract.ports(spec,library)
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
iron=mat('Local_ForgedIron');steel=mat('Local_WorkingSteel');satin=mat('Local_SatinSteel');sheet=mat('Local_SheetGrey');paint=mat('Local_CleanEnamel');brass=mat('Accent_Brass');concrete=mat('Local_FineConcrete');cable=bpy.data.materials['Filter_BlackCable'];yellow=bpy.data.materials['Filter_SafetyYellow']
def simple(n,color,roughness=.7,metallic=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*color,1);s.inputs['Roughness'].default_value=roughness;s.inputs['Metallic'].default_value=metallic;return m
composite=simple('Filter_WhiteComposite',(.79,.81,.79),.34);composite['role']='Smooth gel-coated fibre-reinforced pressure-vessel shell; non-metallic, no concrete grain.'
teal=simple('Filter_StatusTeal',(.015,.5,.41),.27);red=simple('Filter_StatusRed',(.60,.025,.015),.38)
def pipe(b,n,pts,r=.04,m=None):return hollow_path(b,n,rounded_path(pts,max(.06,r*1.8),5 if b.lod=='near' else 3),r,max(.006,r-.009),m or satin)
def flange(b,n,p,d,r=.05):return ring(b,surf,n,p,d,max(.005,r-.009),r+.035,.032,satin,24 if b.lod=='near' else 16)
def foot(b,n,x,z,top,w=.10):
 b.box(n,(x,(top+.35)/2,z),(w,top-.35,w),satin);b.box(n+'_base',(x,.39,z),(w+.13,.08,w+.13),iron)
 for dx in [-.07,.07]:b.cyl(n+'_anchor',(x+dx,.447,z),.015,.035,steel)
def motor(b,n,x,y,z,r=.16,length=.48):
 b.cyl(n,(x,y,z),r,length,satin,'x')
 for i in range(8 if b.lod=='near' else 5):
  off=-length*.4+i*length*.8/(7 if b.lod=='near' else 4);ring(b,surf,n+'_fin',(x+off,y,z),(1,0,0),r,r+.025,.015,iron,24 if b.lod=='near' else 16)
 b.box(n+'_terminal',(x,y+r+.05,z),(.16,.12,.15),sheet)
def gauge(b,n,x,y,z):
 b.cyl(n+'_rim',(x,y,z),.078,.044,iron,'z');b.cyl(n+'_face',(x,y,z+.025),.064,.010,composite,'z');b.beam(n+'_needle',(x,y,z+.036),(x+.03,y+.035,z+.036),.007,iron)
def valve(b,n,p,axis='y'):
 b.cyl(n+'_body',p,.065,.13,steel,axis);x,y,z=p
 b.cyl(n+'_stem',(x,y+.13,z),.018,.20,satin)
 ring(b,surf,n+'_wheel',(x,y+.23,z),(0,1,0),.065,.082,.017,iron,24)
 for dx,dz in [(1,0),(0,1)]:b.beam(n+'_spoke',(x-dx*.07,y+.23,z-dz*.07),(x+dx*.07,y+.23,z+dz*.07),.012,iron)
def tank(b,n,x,z,r,y0,height):
 # Shallow dished metal ends, continuous revolution rather than flat cylinder caps.
 count=64 if b.lod=='near' else 32;ys=[y0,y0+.07,y0+.13,y0+height-.13,y0+height-.07,y0+height];rs=[r*.42,r*.88,r,r,r*.88,r*.42]
 verts=[(x+rr*math.cos(i*math.tau/count),yy,z+rr*math.sin(i*math.tau/count)) for yy,rr in zip(ys,rs) for i in range(count)]
 faces=[(j*count+i,j*count+(i+1)%count,(j+1)*count+(i+1)%count,(j+1)*count+i) for j in range(5) for i in range(count)]+[tuple(range(count-1,-1,-1)),tuple(5*count+i for i in range(count))]
 ob=b.mesh(n,verts,faces,satin)
 for f in ob.data.polygons:f.use_smooth=len(f.vertices)==4
 for yy in [y0+.14,y0+height-.14]:ring(b,surf,n+'_seam',(x,yy,z),(0,1,0),r-.006,r+.015,.025,steel,32)
 for dx in [-r*.65,r*.65]:foot(b,n+'_leg',x+dx,z,y0+.18,.055)
 return ob

def build(lod):
 random.seed(10054);col=bpy.data.collections.new('liquid_filter_g4_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,iron,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or iron,axis)
 b.group='Foundation';B('Concrete_plinth',(0,.175,0),(5.6,.35,5.6),concrete)
 for z in [-2.73,2.73]:B('Concrete_kerb',(0,.445,z),(5.45,.19,.14),concrete)
 for x in [-2.73,2.73]:
  for z,length in [(-1.93,1.47),(1.74,1.84)]:B('Concrete_kerb',(x,.445,z),(.14,.19,length),concrete)
 b.group='Frame'
 for x in [-2.22,2.22]:
  for z in [-1.08,.30]:foot(b,'Rack_standard',x,z,4.55,.10)
 for y in [1.79,2.79,3.79,4.55]:
  for z in [-.82,.07]:B('Rack_crossbeam',(0,y,z),(4.54,.11,.08),satin)
 for x in [-2.22,2.22]:
  for y in [1.79,2.79,3.79,4.55]:B('Rack_side_transom',(x,y,-.39),(.11,.11,1.49),satin)
  for y in [1.0,2.3,3.5]:b.beam('Rack_side_brace',(x,y,-1.08),(x,y+.85,.30),.042,iron)
 for x in [-2.22,2.22]:B('Header_standoff',(x,4.52,.38),(.10,.18,.20),satin)
 B('Header_green',(0,4.52,.43),(4.54,.36,.10),paint)
 for x in [-1.9,-1.45,-1,-.55]:B('Header_status',(x,4.52,.486),(.12,.045,.015),teal)
 # Every end cap is north; support saddles never cover the cap or pull corridor.
 xs=[-1.875+.75*i for i in range(6)]
 for row,y in enumerate([2.,3.,4.]):
  for j,x in enumerate(xs):
   b.group='MembraneRack';b.cyl('Membrane_shell',(x,y,-.40),.11,1.20,composite,'z')
   for z in [-.80,.05]:
    ring(b,surf,'Membrane_clamp',(x,y,z),(0,0,1),.111,.128,.045,steel,32 if lod=='near' else 16)
    B('Membrane_saddle',(x,y-.15,z),(.22,.105,.08),satin)
   b.group='VesselCaps'
   for z in [-1.01,.21]:
    ring(b,surf,'Membrane_cap_ring',(x,y,z),(0,0,1),.078,.137,.055,satin,32 if lod=='near' else 16)
    b.cyl('Membrane_end_cap',(x,y,z),.105,.034,sheet,'z')
    if lod!='far':
     for k in range(6):
      t=k*math.tau/6;b.cyl('Membrane_cap_bolt',(x+.118*math.cos(t),y+.118*math.sin(t),z+(-.04 if z<0 else .04)),.013,.038,iron,'z')
   b.beam('Cap_handle',(x-.05,y,-1.065),(x+.05,y,-1.065),.018,satin)
   for dx in [-.05,.05]:b.beam('Cap_handle_standoff',(x+dx,y,-1.04),(x+dx,y,-1.065),.018,satin)
   B('Membrane_tag',(x+.16,y+.03,.22),(.055,.09,.018),sheet)
   # Small radial feed / reject branches terminate in explicit vessel nozzles.
   b.group='HighPressurePipes'
   for z,label,headerz,side,dy in [(-.70,'Feed',.43,1,.29),(-.22,'Reject',.64,-1,.47)]:
    pipe(b,label+'_vessel_branch',[(x+side*.09,y,z),(x+side*.22,y,z),(x+side*.22,y+dy,z),(x+side*.22,y+dy,headerz)],.025)
    b.cyl(label+'_nozzle',(x+side*.10,y,z),.038,.075,satin,'x')
   b.group='PermeatePipes'
   # Three different depth planes keep the upper takeoffs clear of the lower ones.
   zz=.92+row*.16
   pipe(b,'Permeate_takeoff',[(x,y,.23),(x,y,zz),(x,1.60,zz)],.018)
   flange(b,'Permeate_union',(x,y,.275),(0,0,1),.023)
  b.group='HighPressurePipes'
  for zz,label,dy in [(.43,'Feed',.29),(.64,'Reject',.47)]:
   pipe(b,label+'_tier_header',[(-2.12,y+dy,zz),(2.18,y+dy,zz)],.043)
   for x in [-2.13,2.19]:b.cyl(label+'_header_cap',(x,y+dy,zz),.045,.018,steel,'x')
  b.group='PermeatePipes';pipe(b,'Permeate_row_header',[(-1.90,1.60,.92+row*.16),(2.47,1.60,.92+row*.16)],.040)
  b.cyl('Permeate_header_cap',(-1.91,1.60,.92+row*.16),.043,.022,steel,'x')
 # Stage reject goes up to the next feed header at the EAST side of the rack.
 b.group='HighPressurePipes'
 for y in [2.,3.]:pipe(b,'Stage_interconnector',[(2.16,y+.47,.64),(2.43,y+.47,.64),(2.43,y+1.29,.64),(2.43,y+1.29,.43),(2.16,y+1.29,.43)],.043)
 # Prefilters: two serial cartridge bodies, grounded support and accessible vents.
 b.group='Prefilters'
 for x in [-1.50,-.75]:
  tank(b,'Prefilter_body',x,-.42,.175,.50,1.4)
  b.cyl('Prefilter_neck',(x,1.98,-.42),.025,.17,satin);valve(b,'Prefilter_vent',(x,2.07,-.42))
  pipe(b,'Prefilter_drain',[(x,.50,-.42),(x,.42,-.42),(x,.42,-.10)],.018)
  for k in range(4):
   t=k*math.tau/4;b.cyl('Prefilter_lid_bolt',(x+.155*math.cos(t),1.80,-.42+.155*math.sin(t)),.018,.07,iron)
 pipe(b,'Feed_boundary',[(-3,.65,0),(-2.05,.65,0),(-2.05,1.25,0),(-1.50,1.25,0),(-1.50,1.25,-.26)],.075)
 flange(b,'Feed_port',(-2.97,.65,0),(1,0,0),.075)
 pipe(b,'Prefilter_series',[(-1.34,1.25,-.42),(-.91,1.25,-.42)],.050)
 gauge(b,'Prefilter_differential',-1.10,1.58,-.16)
 for x in [-1.50,-.75]:pipe(b,'Differential_impulse',[(x,1.40,-.26),(x,1.58,-.16),(-1.10,1.58,-.16)],.010)
 B('Differential_bracket',(-1.10,1.47,-.19),(.08,.17,.06),satin)
 pipe(b,'Differential_mount',[(-1.10,1.25,-.42),(-1.10,1.39,-.42),(-1.10,1.39,-.19)],.018)
 # Main feed pump has a straight, guarded drive train on one bedplate.
 b.group='FeedPump';B('Feed_bed',(-.85,.45,1.28),(2.95,.20,.62),satin)
 b.cyl('Feed_multistage_casing',(-1.31,.81,1.28),.18,1.20,sheet,'x')
 for x in [-1.84,-1.57,-1.30,-1.03,-.76]:ring(b,surf,'Feed_stage_joint',(x,.81,1.28),(1,0,0),.18,.192,.025,steel,32)
 motor(b,'Feed_motor',.18,.81,1.28,.20,.65);b.cyl('Safety_feed_coupling',(-.37,.81,1.28),.11,.42,yellow,'x')
 for x in [-1.65,-.94,.18]:B('Feed_mount',(x,.61,1.28),(.30,.14,.40),iron)
 pipe(b,'Prefilter_pump',[(-.75,1.10,-.26),(-.75,1.10,.65),(-2.12,1.10,.65),(-2.12,.81,1.28),(-1.91,.81,1.28)],.055)
 b.cyl('Feed_suction_strainer',(-2.08,.81,1.28),.095,.19,satin,'x')
 # Hydraulic turbocharger: separate wet ends, common short guarded shaft.
 b.group='RecoveryTurbine';B('Recovery_bed',(1.23,.45,1.42),(1.12,.20,.64),satin)
 for x,n in [(.90,'Recovery_booster'),(1.56,'Recovery_turbine')]:
  b.cyl(n,(x,.83,1.42),.23,.27,satin,'x');B(n+'_foot',(x,.61,1.42),(.27,.16,.38),iron)
  ring(b,surf,n+'_casing_seam',(x,.83,1.42),(1,0,0),.23,.245,.035,steel,32)
 b.cyl('Safety_recovery_coupling',(1.23,.83,1.42),.092,.39,yellow,'x')
 b.group='HighPressurePipes'
 pipe(b,'Feed_booster',[(-.76,.99,1.28),(-.76,1.23,1.28),(.90,1.23,1.28),(.90,1.03,1.42)],.046)
 valve(b,'Feed_slow_valve',(-.55,1.23,1.28),'x')
 pipe(b,'Boosted_feed',[(.90,.83,1.64),(.90,.83,1.76),(2.45,.83,1.76),(2.45,2.29,1.76),(2.45,2.29,.43),(2.18,2.29,.43)],.048)
 pipe(b,'Final_reject',[(2.18,4.47,.64),(2.77,4.47,.64),(2.77,1.50,.64),(1.56,1.50,.64),(1.56,1.50,1.42),(1.56,1.05,1.42)],.047)
 pipe(b,'Pressure_gauge_stem',[(.35,1.23,1.28),(.35,1.38,1.28),(.35,1.40,1.34)],.017)
 gauge(b,'Feed_pressure',.35,1.46,1.34)
 # Pressure relief empties into the contained cleaning drain; it is not left hanging.
 pipe(b,'Relief_branch',[(1.10,.83,1.76),(1.10,.83,1.92),(.48,.83,1.92),(.48,1.34,1.91)],.025)
 b.cyl('Relief_spring',(.48,1.46,1.91),.049,.24,steel)
 pipe(b,'Relief_discharge',[(.48,1.35,1.91),(.18,1.35,1.91),(.18,.53,2.13)],.025)
 b.group='RejectSystem';tank(b,'Reject_break_tank',2.20,2.18,.39,.72,1.20)
 pipe(b,'Recovery_low_reject',[(1.56,.83,1.19),(1.81,.83,1.19),(1.81,1.34,1.19),(2.20,1.34,1.19),(2.20,1.34,1.82)],.052)
 valve(b,'Reject_throttle',(1.88,1.34,1.19),'x')
 pipe(b,'Reject_vent',[(2.20,1.92,2.18),(2.20,2.18,2.18),(2.45,2.18,2.18),(2.45,2.03,2.18)],.033)
 pipe(b,'Brine_outlet',[(2.56,1.25,2.18),(2.83,1.25,2.18),(2.83,1.25,0),(3,1.25,0)],.09)
 flange(b,'Brine_port',(2.97,1.25,0),(1,0,0),.09)
 B('Reject_level_back',(2.20,1.35,2.575),(.11,.62,.035),iron);B('Reject_level_window',(2.20,1.35,2.60),(.055,.49,.018),teal)
 b.group='PermeatePipes';pipe(b,'Permeate_collection',[(2.47,1.60,.88),(2.47,1.60,1.26),(2.59,1.60,1.26),(2.59,.65,1.26),(2.59,.65,0),(3,.65,0)],.09)
 flange(b,'Permeate_port',(2.97,.65,0),(1,0,0),.09)
 b.cyl('Conductivity_cell',(2.59,1.15,1.26),.115,.22,sheet);B('Conductivity_display',(2.59,1.15,1.39),(.13,.09,.04),teal)
 # Cleaning skid lies south-west; no obstruction in the north element-pull corridor.
 b.group='CleaningSkid';B('CIP_liner',(-1.05,.372,2.20),(2.94,.042,.90),cable)
 for z in [1.76,2.65]:B('Safety_CIP_kerb',(-1.05,.44,z),(2.94,.14,.04),yellow)
 for x in [-2.51,.42]:B('Safety_CIP_kerb',(x,.44,2.20),(.04,.14,.90),yellow)
 tank(b,'CIP_tank',-2.0,2.20,.40,.57,1.22)
 b.cyl('CIP_lid',(-2.0,1.84,2.20),.18,.08,satin)
 b.beam('CIP_lid_handle',(-2.07,1.91,2.20),(-1.93,1.91,2.20),.021,iron)
 B('CIP_dosing_cabinet',(-.93,1.12,2.25),(.78,1.44,.66),sheet)
 for x in [-1.11,-.77]:
  B('CIP_door',(x,1.14,2.594),(.33,1.30,.025),sheet);B('CIP_door_handle',(x+.10,1.05,2.62),(.022,.18,.035),iron)
 B('CIP_hazard_plate',(-.93,1.54,2.615),(.19,.15,.018),yellow)
 b.group='CleaningPump';B('Cleaning_bed',(-.13,.43,2.23),(.82,.16,.50),satin);b.cyl('Cleaning_pump',(-.37,.68,2.23),.14,.20,satin,'x');motor(b,'Cleaning_motor',.10,.68,2.23,.12,.30)
 b.cyl('Safety_CIP_coupling',(-.13,.68,2.23),.065,.25,yellow,'x')
 for x in [-.37,.10]:B('Cleaning_mount',(x,.54,2.23),(.19,.10,.23),iron)
 b.group='CleaningPipes'
 pipe(b,'CIP_suction',[(-1.63,.73,2.20),(-1.48,.73,2.20),(-1.48,.73,1.87),(-.47,.73,1.87),(-.47,.68,2.23)],.028)
 pipe(b,'CIP_supply',[(-.37,.81,2.23),(-.37,.99,2.23),(.50,.99,2.23),(.50,.99,1.80),(.50,1.83,1.80),(2.45,1.83,1.80),(2.45,2.29,1.76)],.028)
 valve(b,'CIP_supply_isolation',(.50,1.28,1.80))
 pipe(b,'CIP_return',[(2.77,3.65,.64),(2.90,3.65,.64),(2.90,3.65,1.67),(-2.0,3.65,1.67),(-2.0,2.07,1.67),(-2.0,2.07,2.20),(-2.0,1.79,2.20)],.026)
 valve(b,'CIP_return_isolation',(-2.0,2.24,1.67))
 # Raised return is supported by a dedicated portal, above the skid service space.
 b.group='Frame'
 for x in [-2.15,2.65]:
  foot(b,'CIP_return_post',x,1.68,3.60,.055)
  b.beam('CIP_return_bracket',(x,3.60,1.68),(x+.15,3.65,1.68),.035,satin)
 B('CIP_return_crossbar',(.25,3.58,1.68),(4.86,.07,.055),satin)
 # North access: a wide gallery, the lower cap pull region remains clear beneath.
 b.group='Access';B('Service_platform',(0,2.40,-1.975),(4.62,.10,1.55),satin)
 B('Stair_landing',(-2.62,2.40,-1.63),(.65,.10,.86),satin)
 for x in [-2.22,2.22]:
  for z in [-2.63,-1.25]:foot(b,'Gallery_standard',x,z,2.35,.085)
 for z in [-2.61,-1.29]:B('Gallery_underbeam',(0,2.29,z),(4.54,.10,.08),iron)
 guard(b,'Safety_gallery_back',[(-2.27,-2.70),(2.27,-2.70),(2.27,-1.25)],2.45,yellow)
 guard(b,'Safety_gallery_west',[(-2.27,-2.70),(-2.27,-2.10)],2.45,yellow)
 # Front rail is behind the vessel axis, clear of the north withdrawal swept volume.
 for i in range(6):gate(b,'Safety_cap_access_gate',(-2.25+.75*i,-1.25),(-1.50+.75*i,-1.25),2.45,yellow)
 guard(b,'Safety_landing_outer',[(-2.91,-2.04),(-2.91,-1.23)],2.45,yellow)
 guard(b,'Safety_landing_back',[(-2.91,-2.04),(-2.36,-2.04)],2.45,yellow)
 for i in range(12):
  z=1.39-(i+1)*.225;y=.35+(i+1)*2.10/12;B('Access_step',(-2.62,y-.035,z),(.56,.07,.235),satin)
 for x in [-2.91,-2.33]:
  b.beam('Stair_stringer',(x,.35,1.40),(x,2.40,-1.31),.045,iron)
  for h in [.50,1.0]:b.beam('Safety_stair_rail',(x,.35+h,1.40),(x,2.45+h,-1.31),.029,yellow)
  for y,z in [(.35,1.40),(1.40,.045),(2.45,-1.31)]:b.beam('Safety_stair_post',(x,y,z),(x,y+1,z),.035,yellow)
 # Vented sampling mast: independent rear corner, outside all cap pull envelopes.
 b.group='Mast';b.cyl('Mast_column',(2.54,3.91,-2.45),.18,7.10,satin)
 B('Mast_base',(2.54,.425,-2.45),(.45,.15,.45),iron)
 for y in [1.1,4.6,7.1]:ring(b,surf,'Mast_seam',(2.54,y,-2.45),(0,1,0),.18,.20,.05,steel,32)
 b.cyl('Mast_neck',(2.54,7.58,-2.45),.085,.28,satin);b.cyl('Mast_bonnet',(2.54,7.74,-2.45),.23,.06,sheet)
 b.cyl('Beacon_support',(2.54,7.82,-2.45),.024,.14,iron);b.cyl('Control_beacon',(2.54,7.93,-2.45),.055,.13,teal)
 B('Mast_teal_strip',(2.54,5.0,-2.263),(.045,3.50,.02),teal)
 # Separate small atmospheric CIP vent, never connected to pressurised feed.
 pipe(b,'CIP_vent',[(-2.0,1.79,2.20),(-2.0,2.02,2.20),(-2.0,2.02,2.67),(-2.0,.59,2.67),(2.54,.59,2.67),(2.54,.59,-2.45),(2.54,1.0,-2.45)],.022)
 for y in [1.80,2.02]:B('Sample_coupon',(2.54,y,-2.23),(.15,.13,.10),sheet)
 b.group='Controls';B('Control_cabinet',(.94,1.78,2.34),(.78,1.45,.38),sheet)
 for x in [.66,1.22]:foot(b,'Control_leg',x,2.34,1.1,.055)
 B('Control_door',(.94,1.78,2.543),(.70,1.36,.025),sheet);B('Control_teal_edge',(.60,1.78,2.566),(.025,1.33,.017),teal)
 for x in [.72,.94,1.16]:gauge(b,'Control_gauge',x,2.13,2.59)
 B('Control_screen',(.94,1.77,2.568),(.41,.19,.02),iron);B('Control_screen_lit',(.94,1.77,2.585),(.35,.13,.016),teal)
 for x,m in [(.77,teal),(1.08,red)]:b.cyl('Control_button',(x,1.48,2.583),.030,.035,m,'z')
 B('Control_handle',(1.20,1.67,2.58),(.023,.17,.035),iron)
 pipe(b,'Motor_conduit',[(.18,1.06,1.28),(.18,1.14,1.28),(.51,1.14,1.28),(.51,.55,1.28),(.94,.55,2.34),(.94,1.05,2.34)],.018,cable)
 # Clean TL5 surfaces: no random per-face grunge on composite or enamel.
 for ob in col.objects:
  if any(m in list(ob.data.materials) for m in [composite,paint]):
   for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 return b

def check(b):
 errors=[];count=validate_guards(b)
 for ob in b.col.objects:
  lo,hi=bounds(ob);count+=1
  if any(lo[i]<[-3,0,-3][i]-.003 or hi[i]>[3,8,3][i]+.003 for i in range(3)):errors.append(ob.name+' outside '+str((lo,hi)))
  if not ob.data.uv_layers or not ob.data.color_attributes.get('Weathering'):errors.append(ob.name+' lacks UV/weathering')
 def tree(o):return BVHTree.FromPolygons([v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],all_triangles=False)
 pipes=[o for o in b.col.objects if o.name.startswith(('Stage_interconnector','Final_reject','Boosted_feed','CIP_return','Permeate_takeoff','Feed_vessel_branch','Reject_vessel_branch','CIP_supply','CIP_vent','CIP_suction','Feed_boundary','Prefilter_pump','Feed_booster')) and o.get('assembly')!='Frame']
 obstacles=[o for o in b.col.objects if o.name.startswith(('Service_platform','Access_step','Rack_standard','Gallery_standard','Control_cabinet','CIP_dosing_cabinet','Prefilter_body','Rack_crossbeam','Rack_side_transom','CIP_return_post'))]
 trees={o.name:tree(o) for o in obstacles}
 for pp in pipes:
  pt=tree(pp)
  for ob in obstacles:
   count+=1
   intended=(pp.name.startswith('Feed_boundary') and ob.name.startswith('Prefilter_body') and bounds(ob)[0][0]<-1.6) or (pp.name.startswith('Prefilter_pump') and ob.name.startswith('Prefilter_body') and bounds(ob)[0][0]>-1.0)
   if not intended and pt.overlap(trees[ob.name]):errors.append(pp.name+' intersects '+ob.name)
 # Actual swept prism for each straight element withdrawal, excluding its own cap.
 for y in [2.,3.,4.]:
  for x in [-1.875+.75*i for i in range(6)]:
   for ob in b.col.objects:
    if ob.name.startswith(('Membrane_','Cap_','Safety_cap_access_gate_leaf')):continue
    lo,hi=bounds(ob);count+=1
    if all(hi[k]>[x-.115,y-.115,-2.38][k] and lo[k]<[x+.115,y+.115,-1.08][k] for k in range(3)):
     vv=[(xx,-zz,yy) for xx,yy,zz in [(x-.115,y-.115,-2.38),(x+.115,y-.115,-2.38),(x+.115,y+.115,-2.38),(x-.115,y+.115,-2.38),(x-.115,y-.115,-1.08),(x+.115,y-.115,-1.08),(x+.115,y+.115,-1.08),(x-.115,y+.115,-1.08)]]
     prism=BVHTree.FromPolygons(vv,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)])
     contained=any(x-.115<v.co.x<x+.115 and y-.115<v.co.z<y+.115 and 1.08<v.co.y<2.38 for v in ob.data.vertices)
     if contained or prism.overlap(tree(ob)):errors.append('Element pull blocked by '+ob.name)
 assert sum(o.name.startswith('Membrane_shell') for o in b.col.objects)==18
 assert sum(o.name.startswith('Permeate_takeoff') for o in b.col.objects)==18
 assert not errors,sorted(set(errors))
 return {'checks':count+2,'failures':errors,'scope':'Bounds; UV/weathering; guard-post support; selected pipe/structure crossings; 18 vessel counts and straight 1.3m element-pull prisms. Static author validation, not an operating or safety certificate.'}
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
  ob.parent=parents[group];ob.matrix_parent_inverse=parents[group].matrix_world.inverted();runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod] and totals['surfaces']<=spec['budget']['surfaces'],totals
for port in ends:
 ob=bpy.data.objects.new('Port_'+port['id'],None);scene.collection.objects.link(ob);ob.matrix_world=transform(asset_contract.position(port,spec['footprint']),[0,0,0]);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0];bpy.ops.export_scene.gltf(filepath=str(out/'liquid_filter_g4.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('liquid_filter_g4_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'liquid_filter_g4.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',[dict(p,position=asset_contract.position(p,spec['footprint'])) for p in ends])]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('LIQUID_FILTER_G4_COMPLETE',json.dumps(metrics))
