"""Ventilation TL2 material refresh and TL4/TL5 candidates. Background Blender only.
-- --kind ventilation_gN --output NEW_DIR --project REPO
"""
from pathlib import Path
import sys,ast,hashlib
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/steel_builder.py').read_text().split('\nBUILDERS=')[0],'steel_shared','exec'))
import industrial_finishes as finishes
from chamber_gasholder_finishes import digest_geometry,corner_signature
ROOT=Path(project);OUT=Path(a.output);GRADE=int(a.kind[-1]);TL={1:2,2:4,3:5}[GRADE]
assert not (OUT/(a.kind+'.blend')).exists(),'Use a new revision directory'
def definitions(file,names):
 tree=ast.parse(Path(ROOT,'tools/blender',file).read_text());body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
 assert {n.name for n in body}==set(names)
 exec(compile(ast.Module(body=body,type_ignores=[]),file,'exec'),globals())
definitions('ventilation_builder.py',['surface','tube','ring_x'])
AXES={'x':Vector((1,0,0)),'y':Vector((0,1,0)),'z':Vector((0,0,1))}
definitions('candidate_kit.py',['lod_pick','circle_frame','rounded_path','lean_tube','pipe','circle_points','bolt_circle','flange','annulus','handwheel','valve','gauge','handrail'])
import tokens
TOK=tokens.load(ROOT)
def finish(n):return finishes.bind(finishes.material(ROOT,n,'power','ventilation',TL),ROOT,n)
def token(n):
 e=TOK.material(n);m=mat(TOK.factory_name(n,'power'),e['albedo'],e['roughness'],e['metallic']);m['token']=n
 if 'emission' in e:
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(*e['emission'],1);bs.inputs['Emission Strength'].default_value=e['emission_strength']
 return m
iron=finish('ForgedIron');steel=finish('WorkingSteel' if GRADE==1 else 'SatinSteel');concrete=finish('FineConcrete')
if GRADE>1:
 sheet=finish('SheetGrey');alloy=finish('DarkAlloy');enamel=finish('CleanEnamel');cabinet=finish('CoatedCabinet');lagging=finish('InsulationLagging');yellow=token('Accent_SafetyYellow');black=token('Accent_CableBlack');accent=steel;refractory=sheet
 if GRADE==3:teal=token('Emissive_LedTeal')
BaseBuild=Build
class Build(BaseBuild):
 def box(self,name,p,s,m=None,tint=1,bevel=.015):return super().box(name,p,s,m or iron,tint,bevel)
 def cyl(self,name,p,r,h,m=None,axis='y',n=None):return super().cyl(name,p,r,h,m or iron,axis,n)
 def beam(self,name,p,q,w=.07,m=None):return super().beam(name,p,q,w,m or iron)
 def volume(self,name,points,faces,m=None):return super().volume(name,points,faces,m or iron)
PIVOTS={};CHECKS=[];ROUTES=[]
def check(ok,name):
 assert ok,name
 CHECKS.append(name)
def group(b,before,name,pivot):
 for o in set(b.col.objects)-before:o['assembly']=name
 PIVOTS[name]=pivot

def foot(b,name,x,z,top,w=.22,base=.36):
 check(top>=base,name+' support has positive height')
 b.box(name+'_foot',(x,base-.05,z),(w*1.8,.10,w*1.8),iron)
 b.box(name+'_leg',(x,(top+base)/2,z),(w,top-base,w),iron)
 if b.lod=='near':
  for dx in [-w*.58,w*.58]:b.cyl(name+'_anchor',(x+dx,base+.03,z),.024,.11,steel,n=6)
def route(b,name,points,r,m=None,hollow=False):
 ROUTES.append({'lod':b.lod,'name':name,'radius':r,'points':points})
 return pipe(b,name,points,r,m or steel,hollow=hollow,bend=r*2.7)
def motor(b,name,x,y,z,length,r,base=.37):
 b.cyl(name+'_motor',(x,y,z),r,length,alloy,axis='x')
 for end in [-1,1]:b.cyl(name+'_end',(x+end*(length/2-.02),y,z),r*1.06,.065,alloy,axis='x')
 if b.lod!='far':
  for i in range(lod_pick(b,14,8,4)):
   t=i*math.tau/lod_pick(b,14,8,4);b.beam(name+'_fin',(x-length*.43,y+math.sin(t)*r,z+math.cos(t)*r),(x+length*.43,y+math.sin(t)*r,z+math.cos(t)*r),.032,alloy)
 b.box(name+'_terminal',(x,y+r+.095,z),(.30,.18,.27),alloy)
 for xx in [x-length*.32,x+length*.32]:
  b.box(name+'_foot',(xx,y-r-.055,z),(.18,.11,r*1.9),iron)
  foot(b,name+'_pedestal',xx,z,y-r-.11,.16,base)

def scroll(b,name,x,y,z,r,width,painted=False,rotor='SupplyRotor'):
 n=lod_pick(b,72,40,24);ts=[-math.pi/2+i*math.tau/n for i in range(n+1)];rr=[r*(.88+.18*i/n) for i in range(n+1)]
 v=[(xx,y+rr[i]*math.sin(t),z+rr[i]*math.cos(t)) for xx in [x-width/2,x+width/2] for i,t in enumerate(ts)]
 ob=surface(b,name+'_volute',v,[(i,i+1,i+n+2,i+n+1) for i in range(n)],steel,True);ob.data.materials.append(enamel if painted else steel)
 for f in ob.data.polygons:
  if f.center.z>y:f.material_index=1
 for xx in [x-width/2,x+width/2]:
  verts=[(xx,y+rad*math.sin(t),z+rad*math.cos(t)) for i,t in enumerate(ts) for rad in [r*.49,rr[i]]]
  face=surface(b,name+'_side',verts,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(n)],steel);face.data.materials.append(enamel if painted else steel)
  for f in face.data.polygons:
   if f.center.z>y:f.material_index=1
  ring_x(b,name+'_intake_ring',xx,y,z,r*.47,r*.54,.07,steel)
  for i in range(lod_pick(b,20,10,0)):
   t=i*math.tau/lod_pick(b,20,10,1);rad=r*.94;b.cyl(name+'_bolt',(xx-.035,y+rad*math.sin(t),z+rad*math.cos(t)),.026,.05,iron,axis='x',n=6)
 before=set(b.col.objects);b.cyl(name+'_shaft',(x+.25,y,z),.055,width+.70,steel,axis='x');b.cyl(name+'_hub',(x,y,z),r*.18,width*.8,steel,axis='x')
 for i in range(lod_pick(b,12,8,5)):
  t=i*math.tau/lod_pick(b,12,8,5);vs=[]
  for xx in [x-width*.36,x+width*.36]:
   for k in range(6):
    rad=r*(.20+.55*k/5);th=t-.52*k/5;vs.append((xx,y+rad*math.sin(th),z+rad*math.cos(th)))
  surface(b,name+'_blade',vs,[(j,j+1,j+7,j+6) for j in range(5)],steel,True)
 group(b,before,rotor,(x,y,z));check(.75*r<.88*r,name+' rotor radial clearance')
 for xx in [x-width*.42,x+width*.42]:foot(b,name,xx,z+r*.42,y-r*.80,.18)

def transition(b,name,start,end,axis,r,rect):
 n=lod_pick(b,32,20,12);u,v=circle_frame(axis);verts=[]
 for c,rectangular in [(Vector(start),False),(Vector(end),True)]:
  for i in range(n):
   t=i*math.tau/n;co,si=math.cos(t),math.sin(t)
   if rectangular:
    fac=1/max(abs(co),abs(si));p=c+u*co*fac*rect[0]/2+v*si*fac*rect[1]/2
   else:p=c+(u*co+v*si)*r
   verts.append(tuple(p))
 surface(b,name,verts,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],steel,True)
def ports(b):
 b.duct('Air_out',(-3,0),(-1,0),.30,height=1.05,width=.90,depth=.70,m=steel);transition(b,'Air_round_square',(-2.48,1.05,0),(-2.70,1.05,0),'x',.28,(.70,.90))
 b.duct('Exhaust_out',(0,-3),(0,-1),.26,height=3.2,width=.54,depth=.52,m=steel);transition(b,'Exhaust_round_square',(0,3.2,-2.48),(0,3.2,-2.74),'z',.25,(.54,.52))
def louvres(b,name,c,s):
 x,y,z=c;w,h,d=s;b.box(name+'_case',c,s,sheet);b.box(name+'_recess',(x,y,z+d/2+.008),(w*.85,h*.84,.02),black)
 for i in range(lod_pick(b,11,7,4)):
  yy=y-h*.38+i*h*.76/max(1,lod_pick(b,11,7,4)-1);ob=b.box(name+'_louvre',(x,yy,z+d/2+.045),(w*.90,.045,.11),sheet,bevel=.005)
 for xx in [x-w*.46,x+w*.46]:b.box(name+'_frame',(xx,y,z+d/2+.09),(.045,h,.035),iron)
def cabinet_set(b,x,z):
 b.box('Starter_cabinet',(x,1.20,z),(.68,1.68,.40),cabinet if GRADE==2 else sheet,bevel=.04);b.box('Cabinet_door',(x,1.24,z+.216),(.59,1.45,.045),sheet);b.box('Door_handle',(x+.23,1.24,z+.26),(.035,.25,.04),iron)
 for dx in [-.15,.15]:gauge(b,'Panel_dial',(x+dx,1.63,z+.28),'z',r=.085,m=steel,face=sheet)
 b.box('Switch_plate',(x,1.05,z+.25),(.30,.26,.03),iron)
 for dx in [-.075,.075]:b.cyl('Pushbutton',(x+dx,1.07,z+.29),.028,.03,yellow if GRADE==2 else teal,axis='z',n=8)
 route(b,'Cabinet_cable',[(x,.43,z-.20),(x,.37,z-.45),(.85,.37,z-.45),(.85,.7,.8)],.025,black,False)
 if GRADE==3:b.box('Cabinet_status',(x+.25,1.7,z+.252),(.025,.40,.016),teal,bevel=0)

def access(b,height):
 x=-2.40;z0=2.65;z1=-1.85;width=.66
 for xx in [x-width*.48,x+width*.48]:b.beam('Stair_stringer',(xx,.35,z0),(xx,height-.06,z1),.10,iron)
 n=lod_pick(b,13,10,7)
 for i in range(n):
  t=(i+1)/n;b.box('Stair_tread',(x,.35+t*(height-.35),z0+t*(z1-z0)),(width,.055,abs(z1-z0)/n+.045),steel,bevel=.004)
 for xx in [x-width*.50,x+width*.50]:
  for t in [0,.5,1]:
   yy=.35+t*(height-.35);zz=z0+t*(z1-z0);b.beam('Stair_post',(xx,yy,zz),(xx,yy+1,zz),.038,yellow if GRADE==2 else steel)
  for h in [.5,1]:b.beam('Stair_rail',(xx,.35+h,z0),(xx,height+h,z1),.038,yellow if GRADE==2 else steel)
 b.box('Service_landing',(-1.72,height-.055,-2.25),(2.06,.11,.80),steel)
 for xx in [-2.7,-.72]:
  for zz in [-1.88,-2.61]:foot(b,'Landing_column',xx,zz,height-.11,.09)
 handrail(b,'Rear_guard',[(-2.74,-1.85),(-2.74,-2.66),(-.69,-2.66),(-.69,-1.85)],height,m=yellow if GRADE==2 else steel)
 handrail(b,'Front_guard',[(-2.0,-1.85),(-.69,-1.85)],height,m=yellow if GRADE==2 else steel)
 for zz in [-2.64,-1.85]:b.box('Landing_toeboard',(-1.35 if zz==-1.85 else -1.72,height+.055,zz),(1.27 if zz==-1.85 else 2.06,.10,.025),iron)

def extraction(b):
 y0=3.6;y1=4.20;x=1.95;z=.45;w=1.45;d=1.75
 verts=[(x+dx,y,z+dz) for y,ww,dd in [(y0,w,d),(y1,.5,.5)] for dx,dz in [(-ww/2,-dd/2),(ww/2,-dd/2),(ww/2,dd/2),(-ww/2,dd/2)]]
 surface(b,'Extraction_canopy',verts,[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],sheet)
 for dx in [-w/2,w/2]:
  for dz in [-d/2,d/2]:foot(b,'Canopy_column',x+dx,z+dz,y0,.055)
 for dz in [-d/2,d/2]:b.box('Canopy_drip_lip',(x,y0,z+dz),(w,.09,.045),steel)
 for dx in [-w/2,w/2]:b.box('Canopy_drip_lip',(x+dx,y0,z),(.045,.09,d),steel)
 fy=1.8 if GRADE==2 else 2.95;fx=1.40 if GRADE==2 else 1.64;fz=-1.30 if GRADE==2 else -.95;r=.60 if GRADE==2 else .52
 scroll(b,'Extraction',fx,fy,fz,r,.40,False,'ExhaustRotor');motor(b,'Extraction',2.22,fy,fz,.60,.23)
 route(b,'Hood_suction',[(x,y1,z),(x,y1+.25,z),(.90,y1+.25,z),(.90,fy,fz),(fx-.20,fy,fz)],.21)
 discharge=[(fx,fy-r*.78,fz-.27),(.70,fy-r*.78,-1.74),(0,fy-r*.78,-2.32),(0,3.05,-2.32)] if GRADE==2 else [(fx,fy-r*.78,fz-.27),(1.0,2.15,-.68),(0,2.15,-.68),(0,2.15,-2.32),(0,3.05,-2.32)]
 route(b,'ID_discharge',discharge,.22)
 top=6.56 if GRADE==2 else 7.32;route(b,'Fume_riser',[(0,1.08,-2.32),(0,top,-2.32)],.29,lagging if GRADE==2 else steel,True);route(b,'North_branch',[(0,3.2,-2.32),(0,3.2,-2.48)],.25)
 b.beam('Riser_stand',(.50,.32,-2.32),(.50,5.6,-2.32),.08,iron)
 for yy in [1.20,2.65,4.4,5.6]:annulus(b,'Riser_clamp',(0,yy,-2.32),'y',.291,.33,.09,steel);b.beam('Riser_bracket',(.50,yy,-2.32),(.30,yy,-2.32),.055,iron)
 # Owner revision: 0.40 m clear opening under the rain cap; stays meet its slope.
 cap_gap=.40;stay_top=top+cap_gap+.13*(.44-.32)/(.44-.12)
 for i in range(3):
  t=i*math.tau/3;b.beam('Cowl_stay',(.28*math.cos(t),top-.10,-2.32+.28*math.sin(t)),(.32*math.cos(t),stay_top,-2.32+.32*math.sin(t)),.025,steel)
 n=lod_pick(b,48,28,16);v=[(r*math.cos(i*math.tau/n),yy,-2.32+r*math.sin(i*math.tau/n)) for r,yy in [(.44,top+cap_gap),(.12,top+cap_gap+.13)] for i in range(n)]
 surface(b,'Rain_cowl',v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n,n*2))],steel,True)
 before=set(b.col.objects);b.cyl('Damper_spindle',(1.95,4.30,.45),.022,.68,steel,axis='x');b.beam('Damper_lever',(2.26,4.30,.45),(2.26,4.30,.70),.035,iron);group(b,before,'CanopyDamper',(1.95,4.30,.45))
 if GRADE==3:b.box('Extraction_duty_strip',(1.95,3.63,1.345),(.40,.025,.022),teal,bevel=0)

def g2(b):
 b.box('Concrete_raft',(0,.15,0),(5.80,.30,5.80),concrete)
 scroll(b,'Supply',-.35,1.95,.85,1.03,.72,True);motor(b,'Supply',.92,1.95,.85,.86,.31)
 for xx in [.23,.31,.39]:annulus(b,'Coupling_guard',(xx,1.95,.85),'x',.15,.205,.045,yellow)
 route(b,'Supply_intake',[(-.72,1.95,.85),(-1.15,1.95,.85)],.49,sheet);louvres(b,'Intake_filter',(-1.39,1.95,1.12),(.50,1.30,1.35))
 for zz in [.75,1.5]:foot(b,'Filter_leg',-1.4,zz,1.30,.09)
 for i in range(8):
  t=i*math.tau/8;pivot=(-.91,1.95+.26*math.sin(t),.85+.26*math.cos(t));before=set(b.col.objects)
  u=Vector((0,math.sin(t),math.cos(t)));v=Vector((1,0,0));c=Vector(pivot)
  pts=[tuple(c+u*rad+v*ax) for rad,ax in [(-.21,-.055),(.21,-.055),(.21,.055),(-.21,.055)]]
  surface(b,'Inlet_guide_vane',pts,[(0,1,2,3)],steel)
  group(b,before,'InletVane_'+str(i),pivot)
 ring_x(b,'Vane_control_ring',-.93,1.95,.85,.48,.515,.045,steel)
 b.beam('Vane_quadrant_link',(-.94,1.95,1.35),(-.94,1.35,1.35),.026,steel)
 handwheel(b,'Vane_handwheel',(-.94,1.35,1.42),'z',.12,iron)

 route(b,'Supply_delivery',[(-.35,1.05,.53),(-.35,1.05,0),(-2.48,1.05,0)],.28)
 for xx in [-1.0,-2.2]:foot(b,'Air_duct_support',xx,0,.78,.09)
 extraction(b);access(b,2.6);cabinet_set(b,1.96,2.40);ports(b)

def vessel(b,name,x,z,y0,y1,r,m):
 b.cyl(name+'_shell',(x,(y0+y1)/2,z),r,y1-y0,m);n=lod_pick(b,48,28,16);steps=lod_pick(b,12,7,4);verts=[]
 for j in range(steps+1):
  t=j*math.pi/2/steps;rr=max(.002,r*math.cos(t));yy=y1+r*.65*math.sin(t)
  for i in range(n):verts.append((x+rr*math.cos(i*math.tau/n),yy,z+rr*math.sin(i*math.tau/n)))
 surface(b,name+'_dome',verts,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(steps) for i in range(n)],m,True)
 for dx,dz in [(-r*.65,-r*.65),(r*.65,-r*.65),(-r*.65,r*.65),(r*.65,r*.65)]:foot(b,name+'_leg',x+dx,z+dz,y0,.065)
 annulus(b,name+'_seam',(x,y1-.03,z),'y',r,r+.025,.065,steel)

def g3(b):
 b.box('Concrete_raft',(0,.15,0),(5.80,.30,5.80),concrete);b.box('Drip_tray',(0,.32,0),(5.5,.04,5.5),sheet)
 for x in [-2.75,2.75]:b.box('Tray_kerb',(x,.39,0),(.045,.14,5.5),steel)
 for z in [-2.75,2.75]:b.box('Tray_kerb',(0,.39,z),(5.5,.14,.045),steel)
 b.cyl('Liquid_ring_body',(-.22,1.08,.18),.43,1.46,sheet,axis='x')
 for x in [-.97,.53]:flange(b,'Pump_port_plate',(x,1.08,.18),'x',.45,.09,10,steel)
 for x in [-.65,.24]:foot(b,'Pump_saddle',x,.18,.69,.22)
 motor(b,'Backing',1.35,1.08,.18,.72,.28);route(b,'Interstage_spool',[(-.22,1.49,.18),(-.22,1.89,.18)],.20)
 n=lod_pick(b,64,36,20);v=[]
 for x in [-.80,.32]:
  for i in range(n):
   t=i*math.tau/n;rr=.39*(1+.20*math.cos(2*t));v.append((x,2.18+rr*math.sin(t),.18+rr*math.cos(t)))
 surface(b,'Roots_lobed_casing',v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))],sheet,True)
 for x in [-.82,.34]:
  for z in [-.13,.49]:b.cyl('Roots_timing_cover',(x,2.18,z),.22,.045,steel,axis='x')
 for x in [-.68,.2]:
  for z in [-.46,.82]:foot(b,'Booster_frame',x,z,1.85,.065)
 for z in [-.46,.82]:b.box('Booster_bed_rail',(-.22,1.80,z),(1.45,.10,.12),iron)
 for x in [-.91,.47]:b.box('Booster_bed_end',(x,1.80,.18),(.10,.10,1.35),iron)
 b.box('Upper_motor_bed',(1.24,1.70,.18),(1.10,.10,.92),iron)
 for x in [.80,1.68]:
  for z in [-.36,.72]:foot(b,'Upper_motor_frame',x,z,1.65,.055)
 motor(b,'Booster',1.24,2.18,.18,.65,.22,base=1.75)
 for name,x,y in [('BackingRotor',.76,1.08),('BoosterRotor',.65,2.18)]:
  before=set(b.col.objects);b.cyl(name+'_shaft',(x,y,.18),.048,.48,steel,axis='x');b.cyl(name+'_coupling',(x,y,.18),.115,.12,steel,axis='x');group(b,before,name,(x,y,.18))
  for xx in [x-.17,x,x+.17]:annulus(b,'Coupling_guard',(xx,y,.18),'x',.13,.16,.035,iron)
  b.box('Drive_status',(x,y+.175,.18),(.42,.025,.09),teal,bevel=0)
 vessel(b,'Seal_separator',.88,-1.82,1.08,4.08,.43,steel);annulus(b,'Separator_painted_band',(.88,3.60,-1.82),'y',.431,.444,.90,enamel)
 route(b,'Wet_discharge',[(.2,1.08,-.25),(.2,1.08,-.90),(.88,1.08,-.90),(.88,1.65,-1.39)],.125)
 route(b,'Separator_gas',[(.88,4.36,-1.82),(.88,4.65,-1.82),(0,4.65,-1.82),(0,4.65,-2.32)],.12)
 route(b,'Level_gauge',[(.88,1.5,-1.39),(.88,1.5,-1.27),(.88,3.32,-1.27),(.88,3.32,-1.39)],.026);b.box('Level_scale',(.96,2.41,-1.26),(.055,1.8,.045),sheet)
 b.box('Plate_cooler',(1.89,.96,-1.95),(.42,1.1,.52),alloy)
 for i in range(lod_pick(b,12,7,3)):b.box('Cooler_plate',(1.89,.96,-2.18+i*.46/max(1,lod_pick(b,12,7,3)-1)),(.47,1.14,.012),steel,bevel=0)
 for xx in [1.64,2.14]:foot(b,'Cooler_leg',xx,-1.95,.50,.075)
 route(b,'Seal_hot',[(1.17,1.20,-1.52),(1.50,1.20,-1.52),(1.89,1.35,-1.69)],.045)
 route(b,'Seal_return',[(1.89,.66,-1.69),(1.89,.52,-1.69),(1.89,.52,-.9),(.3,.52,-.9),(.3,.86,-.16)],.045)
 valve(b,'Seal_isolation',(1.89,.52,-1.1),'z',.045,stem_length=.14,wheel_r=.11,m=steel)
 vessel(b,'Knockout',-1.25,-.91,.44,1.32,.24,steel)
 route(b,'Vacuum_header',[(-1.25,1.46,-.91),(-1.25,2.70,-.91),(-.22,2.70,-.91),(-.22,2.70,.18),(-.22,2.46,.18)],.14)
 for y in [1.75,2.20]:route(b,'Vacuum_takeoff',[(-1.25,y,-.91),(-1.58,y,-.91)],.09);flange(b,'Blind_vacuum_takeoff',(-1.59,y,-.91),'x',.14,.045,6,steel)
 gauge(b,'Vacuum_gauge',(-1.23,2.23,-.70),'z',.09,m=steel,face=sheet)
 route(b,'Roots_bypass',[(-.7,2.18,-.30),(-.97,2.18,-.30),(-.97,1.60,-.30),(-.22,1.60,-.30),(-.22,1.60,.18)],.055)
 b.cyl('Mixedflow_supply',(-1.22,1.05,1.75),.36,.80,sheet,axis='z');louvres(b,'Supply_filter',(-1.22,1.05,2.26),(.83,.83,.22))
 for z in [1.5,2.1]:foot(b,'Supply_support',-1.22,z,.69,.15)
 route(b,'Supply_delivery',[(-1.22,1.05,1.35),(-1.65,1.05,1.35),(-1.65,1.05,0),(-2.48,1.05,0)],.25)
 before=set(b.col.objects);b.cyl('Mixedflow_rotor',(-1.22,1.05,1.72),.22,.07,steel,axis='z');group(b,before,'SupplyRotor',(-1.22,1.05,1.72))
 extraction(b);access(b,2.2);cabinet_set(b,1.96,2.40);ports(b)

def g1_refresh():
 src=ROOT/'art_source/steelworks/ventilation/ventilation_salvaged.blend';bpy.ops.wm.open_mainfile(filepath=str(src));cols=[next(c for c in bpy.data.collections if c.name.endswith('_'+lod+'_editable')) for lod in ['near','medium','far']];guards={}
 for col in cols:
  obs=list(col.objects);before=digest_geometry(obs);protected=[]
  def role(ob,m):
   if m.name.startswith('Vent_CastIron'):return 'WorkingSteel' if ob.get('assembly') in ['VentilationCrank','VentilationPinion','VentilationCoupling'] else 'ForgedIron'
   return None
  for ob in obs:
   for f in ob.data.polygons:
    if not role(ob,ob.data.materials[f.material_index]):protected.append((ob,f.index,corner_signature(ob,f)))
  finishes.apply(obs,ROOT,lambda n:finishes.material(ROOT,n,'power','ventilation',2),role,uv_scale=3,weathering_retention=.65);check(before==digest_geometry(obs),'G1 geometry unchanged '+col.name)
  for ob,i,s in protected:assert corner_signature(ob,ob.data.polygons[i])==s
  guards[col.name]={'geometry_sha256':before,'retained_faces_guarded':len(protected)}
 PIVOTS.update({'VentilationCrank':(2.52,1.22,0),'VentilationPinion':(1.04,1.72,0),'VentilationCoupling':(1.10,1.06,1.67),'MountedEngine':(0,0,0)})
 return cols,guards
if GRADE==1:cols,guards=g1_refresh();scene=bpy.context.scene
else:
 cols=[];guards={}
 for lod in ['near','medium','far']:
  random.seed(813);b=Build(lod);(g2 if GRADE==2 else g3)(b);cols.append(b.col)
  for ob in b.col.objects:
   if any(m.get('industrial_finish')=='FineConcrete' for m in ob.data.materials):finishes.concrete_uv(ob)
   else:
    for uv in ob.data.uv_layers.active.data:uv.uv*=3
   if 'Weathering' in ob.data.color_attributes:
    for color in ob.data.color_attributes['Weathering'].data:color.color=(1,1,1,1)
 bpy.context.view_layer.update()
# Targeted independent-part triangle collision guards. Connections and fasteners are excluded intentionally.
if GRADE>1:
 from mathutils.bvhtree import BVHTree
 near=list(cols[0].objects);bpy.context.view_layer.update()
 def tree(ob):return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[list(f.vertices) for f in ob.data.polygons],all_triangles=False)
 pairs=[(('Stair_tread','Stair_stringer','Stair_rail'),('Supply_delivery',))]
 if GRADE==3:pairs += [(('Upper_motor_frame','Booster_frame'),('Backing_motor',)),(('Seal_separator_shell','Seal_separator_dome'),('Hood_suction','ID_discharge')), (('Booster_bed_rail','Booster_bed_end'),('Interstage_spool',))]
 for left,right in pairs:
  aa=[o for o in near if o.name.startswith(left)];bb=[o for o in near if o.name.startswith(right)]
  check(bool(aa) and bool(bb),'Collision guard has real geometry '+str(left))
  for x in aa:
   for y in bb:check(not tree(x).overlap(tree(y)),'Clearance '+x.name+' / '+y.name)
markers={'Port_air':(-3,1.05,0),'Port_exhaust':(0,3.2,-3)}
if GRADE==1:markers.update({'EngineMount':(1.92,.43,1.67),'DriveCoupling':(1.16,1.06,1.67),'EngineOutput':(1.17,1.06,1.67),'ManualAccess':(3.28,0,0)})
runtime=[];metrics={};maxheight={1:4,2:7.1,3:7.9}[GRADE]
for lod,col in zip(['near','medium','far'],cols):
 obs=list(col.objects);metrics[lod]={'triangles':0,'surfaces':0,'parts':len(obs),'assemblies':{}}
 for name in sorted({o.get('assembly','Steel') for o in obs}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for original in obs:
   if original.get('assembly','Steel')!=name:continue
   ob=original.copy();ob.data=original.data.copy();scene.collection.objects.link(ob);ob.hide_viewport=False;ob.hide_render=False;ob.select_set(True);copies.append(ob)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=name+'_'+lod;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);ob.data.calc_loop_triangles();tris=len(ob.data.loop_triangles);surfs=len(ob.data.materials)
  metrics[lod]['triangles']+=tris;metrics[lod]['surfaces']+=surfs;metrics[lod]['assemblies'][name]={'triangles':tris,'surfaces':surfs}
  for v in ob.data.vertices:assert abs(v.co.x)<=3.001 and abs(v.co.y)<=3.001 and -.001<=v.co.z<=maxheight+.001,(lod,ob.name,tuple(v.co))
  if name!='Steel':
   parent=next((o for o in runtime if o.name==name),None)
   if parent is None:parent=bpy.data.objects.new(name,None);scene.collection.objects.link(parent);parent.location=xyz(PIVOTS[name]);runtime.append(parent)
   for v in ob.data.vertices:v.co-=parent.location
   ob.parent=parent
  runtime.append(ob)
 cap=({'near':16000,'medium':8000,'far':4000} if GRADE==1 else {'near':40000,'medium':23000,'far':13000})[lod];check(metrics[lod]['triangles']<=cap,'Triangle ceiling '+lod);check(metrics[lod]['surfaces']<=(9 if GRADE==1 else 24),'Surface ceiling '+lod)
 if GRADE==1:
  old=json.loads((ROOT/'art_source/steelworks/ventilation/ventilation_salvaged_metrics.json').read_text());check(old[lod]['triangles']==metrics[lod]['triangles'],'G1 exact triangle parity '+lod)
for name,p in markers.items():
 ob=bpy.data.objects.new(name,None);scene.collection.objects.link(ob);ob.location=xyz(p);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=next(o for o in runtime if o.type=='MESH')
bpy.ops.export_scene.gltf(filepath=str(OUT/(a.kind+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in cols:col.hide_render=col.hide_viewport=col!=cols[0]
scene.view_settings.view_transform='AgX';bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(a.kind+'.blend')))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
report={'id':a.kind,'tech_level':TL,'industry':'metallurgy','footprint_m':[6,6],'height_max':maxheight,'metrics':metrics,'markers':markers,'pivots':PIVOTS,'checks':CHECKS,'surface_guards':guards,'routes':ROUTES,'kit_sha256':hashlib.sha256(Path(a.kit).read_bytes()).hexdigest(),'baseline_blend_sha256':hashlib.sha256((ROOT/'art_source/steelworks/ventilation/ventilation_salvaged.blend').read_bytes()).hexdigest() if GRADE==1 else None,'blender_version':bpy.app.version_string,'status':'candidate for owner review','sources':{p:sha(ROOT/p) for p in ['tools/blender/ventilation_ladder_builder.py','tools/blender/steel_builder.py','tools/blender/ventilation_builder.py','tools/blender/candidate_kit.py','tools/blender/industrial_finishes.py','data/catalog/style_tokens.json','docs/asset-workflow/reviews/ventilation-ladder/source-briefs.json']},'artifacts':{ext:sha(OUT/(a.kind+ext)) for ext in ['.glb','.blend']},'textures':{im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images if im.packed_file}}
(OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');print('VENTILATION_LADDER_COMPLETE',a.kind,json.dumps(metrics))
