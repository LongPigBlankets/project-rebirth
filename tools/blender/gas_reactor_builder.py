"""Concept-matched gas reactors. Godot metres; separate circuits and staged access.
Closed static source geometry, not pressure certification or full maintenance animation.
"""
from pathlib import Path
import sys,math,json
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes
PIVOTS.clear();G=SPEC['grade']
BLACK=paint('ForgedIron');STEEL=paint('GasReactorSatin');STONE=paint('GasReactorConcrete');LAG=paint('GasReactorLagging');CAB=paint('CoatedCabinet')
for m,n in [(BLACK,'ForgedIron'),(STEEL,'SatinSteel'),(STONE,'FineConcrete'),(LAG,'InsulationLagging'),(CAB,'CoatedCabinet')]:industrial_finishes.bind(m,project,n)


def finish_colour(material, factor, name):
 # Family-local packed map; never overwrite shared maps or change scene lighting.
 import numpy as np
 bs=material.node_tree.nodes.get('Principled BSDF')
 link=next(iter(bs.inputs['Base Color'].links));source=link.from_node.image
 image=bpy.data.images.new(name,width=source.size[0],height=source.size[1],alpha=True)
 image.colorspace_settings.name=source.colorspace_settings.name
 pixels=np.empty(len(source.pixels),dtype=np.float32);source.pixels.foreach_get(pixels)
 rgb=pixels.reshape(-1,4)[:,:3]
 # Blender byte-image pixel buffers are encoded sRGB, not scene-linear.
 linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
 linear=np.clip(linear*factor,0,1)
 rgb[:]=np.where(linear<=.0031308,linear*12.92,1.055*linear**(1/2.4)-.055)
 image.pixels.foreach_set(pixels)
 target=Path(a.output,'textures',name+'.png');target.parent.mkdir(parents=True,exist_ok=True)
 image.filepath_raw=str(target);image.file_format='PNG';image.save();image.pack()
 link.from_node.image=image

finish_colour(STEEL,2.65,'GasReactor_Satin')
finish_colour(STONE,2.6,'GasReactor_Concrete')
finish_colour(LAG,1.4,'GasReactor_Lagging')
if G==1:
 iron=_apply_token(iron,'Local_GasReactorPlate')
 finish_colour(iron,3.5,'GasReactor_Plate')

METAL=STEEL;GAUGE=brass if G==1 else STEEL
ROUTES=[];ACCESS=[];CONNECTIONS=[]
# Explicit vessel/header seats and flange faces. Pipes terminate on these faces;
# bends are kept outside the straight nozzle spools, never at the shell surface.
SOCKETS={1:{
 'Cold_Feed':(None,((-.80,1.05,2.17),(-1.01,1.05,2.17),'FourNozzleExchanger_Shell')),
 'Cold_ExchangerToHeater':(((-.50,1.32,2.17),(-.50,1.51,2.17),'FourNozzleExchanger_Shell'),((-1.75,1.70,.55),(-1.75,1.70,.80),'HeatReceiver_Receiver')),
 'Cold_HeaterToHead':(((-2.10,2.69,0),(-2.10,2.87,0),'HeatReceiver_Receiver'),((.85,4.34,-1.30),(.85,4.62,-1.30),'Hero_Vessel_Head')),
 'Hot_ConverterToExchanger':(((.85,1.82,-.75),(.85,1.63,-.75),'Hero_Vessel_Bottom'),((.70,1.32,2.17),(.70,1.51,2.17),'FourNozzleExchanger_Shell')),
 'Hot_ExchangerToKnockout':(((1.00,1.05,2.17),(1.22,1.05,2.17),'FourNozzleExchanger_Shell'),((1.74,1.60,1.60),(1.53,1.60,1.60),'Knockout_GreenCourse')),
 'Gas_Product':(((2.05,2.04,1.60),(2.05,2.23,1.60),'Knockout_Head'),None),
 'Liquid_Drain':(((2.05,.57,1.60),(2.05,.51,1.60),'Knockout_Bottom'),None),
 'ClosedRelief':(((1.25,4.44,-.75),(1.25,4.63,-.75),'Hero_Vessel_Head'),None),
},2:{
 'Catalyst_Spent':(((1.98,4.6,-1.1),(2.24,4.6,-1.1),'Hero_Vessel_Reactor_LowerShell'),((1.83,3.0,1.1),(2.08,3.0,1.1),'Hero_Vessel_Regenerator_LowerGreenServiceCourse')),
 'Catalyst_Regenerated':(((1.83,3.6,1.1),(2.03,3.6,1.1),'Hero_Vessel_Regenerator_LowerShell'),((1.1,2.70,-.91),(1.1,2.70,-.55),'Feed_Riser')),
 'Gas_Preheated':(((-2.10,2.14,0),(-2.10,2.34,0),'HeatReceiver_Receiver'),((1.1,2.70,-1.29),(1.1,2.70,-1.55),'Feed_Riser')),
 'Gas_ReactorProduct':(((1.78,9.72,-1.1),(1.78,10.00,-1.1),'Hero_Vessel_Reactor_Head'),((2.20,2.56,2.20),(2.20,2.74,2.20),'ProductKnockout_Head')),
 'Gas_Export':(((2.20,1.80,2.50),(2.20,1.80,2.66),'ProductKnockout_LowerShell'),None),
 'Flue_Regenerator':(((.9,6.58,1.1),(.9,6.76,1.1),'Hero_Vessel_Regenerator_Head'),None),
 'Air_Discharge':(((-1.81,.89,1.5),(-1.61,.89,1.5),'AirBlower_Volute'),((.9,2.15,1.1),(.9,1.96,1.1),'Hero_Vessel_Regenerator_Bottom')),
},3:{
 'Feed_Suction':(((-2.15,1.74,-1.85),(-2.15,1.93,-1.85),'SuctionKnockout_Head'),((-1.67,.88,1.78),(-1.84,.88,1.78),'Compressor_StageCylinder')),
 'Feed_Compressed':(((-.72,.88,1.95),(-.72,.88,2.10),'Compressor_StageHead'),((1.96,.90,-2.20),(2.13,.90,-2.20),'GuardFilter_LowerShell')),
 'Feed_Guarded':(((1.80,1.82,-2.20),(1.80,2.01,-2.20),'GuardFilter_Head'),((2.25,2.40,-1.86),(2.25,2.40,-2.07),'RecuperatorShell')),
 'Cold_RecuperatorToHeater':(((2.25,3.0,-1.34),(2.25,3.0,-1.14),'RecuperatorShell'),((-2.25,1.40,-.57),(-2.25,1.40,-.78),'StartupReceiver_Receiver')),
 'Feed_ToConverter':(((-2.25,1.94,0),(-2.25,2.12,0),'StartupReceiver_Receiver'),((.65,10.02,-.39),(.65,10.02,-.19),'Head_ServiceNozzle')),
 'Hot_ConverterOutlet':(((1.73,2.25,-.50),(1.94,2.25,-.50),'Hero_Vessel_LowerServiceBand'),((2.25,2.12,-1.60),(2.25,1.94,-1.60),'RecuperatorCover')),
 'Hot_RecuperatorToCooler':(((2.25,3.30,-1.60),(2.25,3.49,-1.60),'RecuperatorCover'),((2.12,3.60,1.34),(2.12,3.60,1.08),'AirCooler_Case')),
 'Cooling_TrimSupply':(((1.1,3.60,1.34),(1.1,3.60,1.08),'AirCooler_Case'),((1.55,1.60,1.49),(1.55,1.60,1.28),'TrimCooler_ClosedPackage')),
 'Cooling_ToSeparator':(((2.05,1.60,1.78),(2.23,1.60,1.78),'TrimCooler_ClosedPackage'),((2.38,2.40,.64),(2.38,2.40,.85),'PressureSeparator_GreenCourse')),
 'Loop_Recycle':(((2.38,3.05,.30),(2.38,3.23,.30),'PressureSeparator_Head'),None),
 'Gas_ControlledExport':(((2.38,2.05,-.04),(2.38,2.05,-.22),'PressureSeparator_LowerShell'),None),
 'Closed_ReliefRecovery':(((1.1,9.80,-.50),(1.1,9.99,-.50),'Hero_Vessel_Head'),None),
}}
def box(b,n,p,s,m=BLACK,bevel=.01):return b.box(n,p,s,m,bevel=bevel)
def batch(b,n,items,m):
 verts=[];faces=[];cube=((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))
 for p,s in items:
  k=len(verts);verts.extend((p[0]+x*s[0]/2,p[1]+y*s[1]/2,p[2]+z*s[2]/2) for x in (-1,1) for y in (-1,1) for z in (-1,1));faces.extend(tuple(k+j for j in f) for f in cube)
 return surface(b,n,verts,faces,m,False)
def bolt(b,n,p,axis='y',r=.023,m=STEEL):
 if b.lod=='near':b.cyl(n+'_Bolt',p,r,.05,m,axis=axis,n=6)
def fluid_path(b,n,points,r):
 # True tangent circular elbows. Never squeeze an elbow below the pipe's
 # outside radius: impossible routes fail construction instead of folding.
 pts=[Vector(p) for p in points];kept=[pts[0]]
 for i in range(1,len(pts)-1):
  if (pts[i]-kept[-1]).normalized().dot((pts[i+1]-pts[i]).normalized())<.99999:kept.append(pts[i])
 pts=kept+[pts[-1]];N=len(pts);cuts=[0.0]*N;angles=[0.0]*N
 for i in range(1,N-1):
  u=(pts[i]-pts[i-1]).normalized();v=(pts[i+1]-pts[i]).normalized();theta=math.acos(max(-1,min(1,u.dot(v))))
  assert theta<math.pi-.01,(n,'reversing pipe')
  angles[i]=theta;cuts[i]=1.50*r*math.tan(theta/2)
 sockets=SOCKETS.get(G,{}).get(n,(None,None));end_clear=[.055 if sockets[0] else .008,.055 if sockets[1] else .008]
 lengths=[(pts[i+1]-pts[i]).length for i in range(N-1)]
 reserves=[end_clear[0] if i==0 else end_clear[1] if i==N-2 else .008 for i in range(N-1)]
 for i,length in enumerate(lengths):
  assert cuts[i]+cuts[i+1]+reserves[i]<=length+1e-6,(n,'insufficient elbow space',tuple(pts[i]),tuple(pts[i+1]),round(length,3),round(cuts[i]+cuts[i+1]+reserves[i],3))
 for i in range(1,N-1):
  desired=2.8*r*math.tan(angles[i]/2)
  room=min(lengths[i-1]-cuts[i-1]-cuts[i]-reserves[i-1],lengths[i]-cuts[i]-cuts[i+1]-reserves[i])
  cuts[i]+=max(0,min(desired-cuts[i],room))
 path=[tuple(pts[0])];elbows=[]
 for i in range(1,N-1):
  u=(pts[i]-pts[i-1]).normalized();v=(pts[i+1]-pts[i]).normalized();theta=angles[i];radius=cuts[i]/math.tan(theta/2)
  start=pts[i]-u*cuts[i];centre=start+(v-u*math.cos(theta)).normalized()*radius;radial=start-centre;normal=u.cross(v).normalized()
  count=max(3,math.ceil(lod_pick(b,10,6,3)*theta/(math.pi/2)))
  for j in range(count+1):
   t=theta*j/count;path.append(tuple(centre+radial*math.cos(t)+normal.cross(radial)*math.sin(t)))
  elbows.append(dict(corner=tuple(pts[i]),radius=radius,trim=cuts[i],inner_radius=radius-r))
 path.append(tuple(pts[-1]))
 return path,elbows,[lengths[0]-cuts[1],lengths[-1]-cuts[-2]]
def route(b,n,pts,r=.09,m=STEEL):
 pts=list(pts)
 for end,spec in zip((0,-1),SOCKETS.get(G,{}).get(n,(None,None))):
  if spec is None:continue
  seat,tip,target=spec;v=(Vector(tip)-Vector(seat)).normalized();axis=max(range(3),key=lambda i:abs(v[i]));ax='xyz'[axis]
  assert abs(v[axis])>.999,(n,'nozzle must be axial')
  pts[end]=tip
  lean_tube(b,'Nozzle_'+n+str(end),[seat,tuple(Vector(tip)+v*.038)],r*1.025,lod_pick(b,16,12,8),STEEL)
  flange(b,'Nozzle_'+n+str(end)+'_WeldPad',seat,ax,r*1.48,.055,0,STEEL)
  for offset in (-.027,.027):flange(b,'Nozzle_'+n+str(end)+'_Flange',tuple(Vector(tip)+v*offset),ax,r*1.62,.044,lod_pick(b,6,0,0),STEEL)
  annulus(b,'Nozzle_'+n+str(end)+'_Gasket',tip,ax,r,r*1.55,.012,BLACK,n=16)
  tangent=(Vector(pts[1 if end==0 else -2])-Vector(tip)).normalized()
  assert tangent.dot(v)>.999,(n,'pipe must leave flange straight',tuple(tangent),tuple(v))
  if b.lod=='near':CONNECTIONS.append(dict(route=n,end=end,seat=seat,tip=tip,target=target,radius=r))
 clean=[]
 for p in pts:
  if not clean or (Vector(p)-Vector(clean[-1])).length>.001:clean.append(p)
 if len(clean)<2:return
 if r>=.04:
  path,elbows,straights=fluid_path(b,n,clean,r)
  ob=lean_tube(b,n,path,r,lod_pick(b,16 if r>=.12 else 10,10,6),m)
 else:
  path=rounded_path(clean,max(.12,r*2.8),lod_pick(b,6,3,1));elbows=[];straights=None
  ob=lean_tube(b,n,path,r,lod_pick(b,10,8,6),m)
 ob['circuit']=n
 if b.lod=='near':ROUTES.append({'name':n,'points':clean,'radius':r,'sweep_points':path,'circular_elbows':elbows,'end_straights':straights})
 if r>=.045 and b.lod!='far':
  for k,(pa,pb) in enumerate(zip(clean,clean[1:])):
   delta=Vector(pb)-Vector(pa);length=delta.length;axis=max(range(3),key=lambda i:abs(delta[i]))
   if length<1.1 or abs(delta[axis])/length<.999:continue
   count=max(1,int(length/2.3));direction=delta.normalized()
   for j in range(count):
    c=Vector(pa)+delta*((j+1)/(count+1));ax='xyz'[axis]
    flange(b,'Detail_'+n+'_FlangeA',tuple(c-direction*.025),ax,r*1.55,.035,6 if b.lod=='near' else 0,STEEL)
    flange(b,'Detail_'+n+'_FlangeB',tuple(c+direction*.025),ax,r*1.55,.035,0,STEEL)
    annulus(b,'Detail_'+n+'_Gasket',tuple(c),ax,r,r*1.48,.018,BLACK,n=16)
 return ob
def joint(b,n,p,axis='y',r=.15):
 flange(b,n,p,axis,r,.055,lod_pick(b,8,0,0),STEEL)
def foot(b,n,x,z,top=.35,size=.32):
 box(b,n+'_ConcreteFoot',(x,(top+.18)/2,z),(size,top-.18,size),STONE)
 box(b,n+'_BasePlate',(x,top+.025,z),(size+.04,.05,size+.04),BLACK)
 for dx in (-size*.3,size*.3):
  for dz in (-size*.3,size*.3):bolt(b,n,(x+dx,top+.06,z+dz))
def foundation(b):
 box(b,'Foundation',(0,.075,0),(5.8,.15,5.8),STONE)
 if b.lod!='far':
  N=lod_pick(b,15,9,5);step=5.68/N
  batch(b,'Paving',[((-2.84+(i+.5)*step,.165,-2.84+(j+.5)*step),(step-.012,.025,step-.012)) for i in range(N) for j in range(N)],STONE)
 for z in (-2.67,2.67):
  box(b,'DrainChannel',(0,.177,z),(5.25,.025,.13),BLACK,0)
  batch(b,'DrainGrating',[((-2.6+i*5.2/lod_pick(b,65,35,18),.198,z),(.019,.018,.13)) for i in range(lod_pick(b,66,36,19))],STEEL)
 for x in (-2.67,2.67):
  box(b,'DrainChannel',(x,.177,0),(.13,.025,5.25),BLACK,0)
  batch(b,'DrainGrating',[((x,.198,-2.6+i*5.2/lod_pick(b,65,35,18)),(.13,.018,.019)) for i in range(lod_pick(b,66,36,19))],STEEL)
def dome(b,n,x,z,r,y,up=True,m=STEEL,h=None):
 h=h or r*.46;N=lod_pick(b,56,36,24);rings=lod_pick(b,8,5,3);verts=[]
 for j in range(rings+1):
  t=math.pi*.5*j/rings;rr=max(.012,r*math.cos(t));yy=y+(1 if up else -1)*h*math.sin(t)
  verts.extend((x+rr*math.cos(i*math.tau/N),yy,z+rr*math.sin(i*math.tau/N)) for i in range(N))
 faces=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(rings) for i in range(N)];faces.append(tuple(rings*N+i for i in range(N)))
 return surface(b,n,verts,faces,m,True)
def vessel(b,n,x,z,r,y0,y1,green=.65,riveted=False):
 split=y1-green
 b.cyl(n+'_LowerShell',(x,(y0+split)/2,z),r,split-y0,LAG if G==2 else iron if G==1 else STEEL,n=lod_pick(b,64,40,24))
 b.cyl(n+'_GreenCourse',(x,(split+y1)/2,z),r,green,blue,n=lod_pick(b,64,40,24))
 dome(b,n+'_Head',x,z,r,y1);dome(b,n+'_Bottom',x,z,r,y0,False,h=r*.28)
 for yy in [y0+.05,y0+(y1-y0)/3,y0+2*(y1-y0)/3,y1-.02]:
  annulus(b,n+'_CourseRing',(x,yy,z),'y',r-.005,r+(.06 if riveted else .025),.09 if riveted else .045,STEEL,n=lod_pick(b,56,36,24))
  if riveted:bolt_circle(b,n+'_CourseStuds',(x,yy+.06,z),'y',r+.035,32,.018,.055,STEEL)
 if b.lod!='far':
  for i in range(lod_pick(b,12,8,4)):
   a=math.tau*i/lod_pick(b,12,8,4);xx=x+(r+.004)*math.cos(a);zz=z+(r+.004)*math.sin(a)
   b.beam(n+'_PanelSeam',(xx,y0+.09,zz),(xx,y1-.06,zz),.011,STEEL)
   if riveted and b.lod=='near':
    for j in range(12):b.lump(n+'_Rivet',(xx,y0+.18+j*(y1-y0-.36)/11,zz),(.014,.014,.014),STEEL)
 return (x,y1+r*.46,z)
def legs(b,n,x,z,r,y,open_front=False):
 for a in (math.pi*.25,math.pi*.75,math.pi*1.25,math.pi*1.75):
  xx=x+r*math.cos(a);zz=z+r*math.sin(a);foot(b,n,xx,zz)
  column(b,n+'_Column',xx,zz,.40,y,.12,BLACK,False)
 pts=[(x+r*math.cos(a),z+r*math.sin(a)) for a in (math.pi*.25,math.pi*.75,math.pi*1.25,math.pi*1.75)]
 for i,(xx,zz) in enumerate(pts):
  qx,qz=pts[(i+1)%4]
  if open_front and i==0:
   # Clear nozzle bay, with a portal tie and high knee braces; the remaining
   # three faces keep their full diagonals and all four columns are retained.
   for yy in (1.05,y-.18):b.beam(n+'_PortalTie',(xx,yy,zz),(qx,yy,qz),.09,BLACK)
   b.beam(n+'_KneeBrace',(xx,y-.78,zz),(xx-.30,y-.18,zz),.065,BLACK)
   b.beam(n+'_KneeBrace',(qx,y-.78,qz),(qx+.30,y-.18,qz),.065,BLACK)
  else:b.beam(n+'_Brace',(xx,.45,zz),(qx,y-.1,qz),.06,BLACK)
def deck(b,n,x0,x1,z0,z1,y):
 strips=[];N=max(2,math.ceil((x1-x0)/lod_pick(b,.075,.14,.25)))
 for i in range(N+1):strips.append(((x0+(x1-x0)*i/N,y-.028,(z0+z1)/2),(.018,.055,z1-z0)))
 batch(b,n+'_Grating',strips,BLACK)
 for z in (z0,z1):box(b,n+'_Edge',((x0+x1)/2,y-.09,z),(x1-x0,.14,.06),BLACK)
 for x in (x0,x1):box(b,n+'_Edge',(x,y-.09,(z0+z1)/2),(.06,.14,z1-z0),BLACK)
 for z in (z0+(z1-z0)*.33,z0+(z1-z0)*.66):box(b,n+'_Joist',((x0+x1)/2,y-.09,z),(x1-x0,.06,.04),BLACK)
def rail(b,n,p,q,y,yellow=True):
 N=max(1,math.ceil((Vector(p)-Vector(q)).length/1.1))
 for i in range(N+1):
  x=p[0]+(q[0]-p[0])*i/N;z=p[1]+(q[1]-p[1])*i/N;b.beam('Accent_Access_'+n+'_Post',(x,y-.08,z),(x,y+.525,z),.032,BLACK)
 for h,m in ((.525,safety_yellow if yellow else BLACK),(.265,BLACK),(.05,BLACK)):
  b.beam('Accent_Access_'+n+'_Rail',(p[0],y+h,p[1]),(q[0],y+h,q[1]),.026 if h>.1 else .04,m)
def access(b,n,x0,x1,z0,z1,levels,bridge_to=None,bridge_z=None,tier_bounds=None,ladder_centres=None):
 # Alternating end approach: floor ends BEHIND incoming rung plane. Next flight starts at opposite end on that floor.
 cx=(x0+x1)/2;lo=.20
 for x in (x0,x1):
  for z in (z0,z1):foot(b,n,x,z,.32,.20);column(b,n+'_Post',x,z,.37,levels[-1],.07,BLACK,False)
 for i,hi in enumerate(levels):
  if tier_bounds:x0,x1=tier_bounds[i]
  cx=ladder_centres[i] if ladder_centres else (x0+x1)/2
  target=bridge_to[i] if isinstance(bridge_to,list) else bridge_to
  north=i%2==0;zp=z1-.80 if north else z0+.80;sgn=-1 if north else 1
  da=z0 if north else zp+.07;db=zp-.07 if north else z1
  deck(b,n+str(i),x0,x1,da,db,hi)
  rail(b,n+'_West'+str(i),(x0,da),(x0,db),hi)
  # Open east bridge bay if supplied; otherwise rail.
  if target is None:rail(b,n+'_East'+str(i),(x1,da),(x1,db),hi)
  else:
   bz=bridge_z[i] if isinstance(bridge_z,list) else bridge_z if bridge_z is not None else (da+db)/2;bz=max(da+.36,min(db-.36,bz));za=bz-.36;zb=bz+.36
   dest=target
   if isinstance(dest,tuple):
    vx,vz,vr=dest;dest=vx-math.sqrt(max(.02,vr*vr-(bz-vz)**2))-.06
   dest=max(x1+.025,dest)
   if za>da+.05:rail(b,n+'_EastA'+str(i),(x1,da),(x1,za),hi)
   if zb<db-.05:rail(b,n+'_EastB'+str(i),(x1,zb),(x1,db),hi)
   deck(b,n+'_Bridge'+str(i),x1,dest,za,zb,hi)
   rail(b,n+'_BridgeA'+str(i),(x1,za),(dest,za),hi);rail(b,n+'_BridgeB'+str(i),(x1,zb),(dest,zb),hi)
  far=da if north else db;rail(b,n+'_End'+str(i),(x0,far),(x1,far),hi)
  for xx in (cx-.30,cx+.30):
   b.beam(n+'_BlackLadderStile',(xx,lo+.03,zp),(xx,hi+1.05,zp),.04,BLACK)
   for yy in (lo+.2,(lo+hi)/2,hi-.2):b.beam(n+'_LadderBracket',(xx,yy,zp),(xx,yy,zp+sgn*.22),.025,BLACK)
  N=max(1,math.ceil((hi-lo-.2)/.28))
  for j in range(N):b.beam(n+'_BlackRung',(cx-.30,lo+.18+j*(hi-lo-.30)/max(1,N-1),zp),(cx+.30,lo+.18+j*(hi-lo-.30)/max(1,N-1),zp),.027,BLACK)
  # Threshold within .07m of rung plane, with handholds but no rail across exit.
  deck(b,n+'_Threshold'+str(i),cx-.34,cx+.34,min(zp, zp+sgn*.10),max(zp,zp+sgn*.10),hi)
  if b.lod=='near':ACCESS.append(dict(name=n+str(i),x=cx,z=zp,low=lo,high=hi,facing='north' if north else 'south',landing=[x0,x1,da,db],clear_width=.6))
  for x in (x0,x1):
   if tier_bounds and i==2 and x==x1:
    # Keep the middle-flight exit open. Brace the outer frame below the crown.
    b.beam(n+'_Diagonal',(-.70,lo+.16,z0),(-.70,8.0,z1),.035,BLACK)
   else:b.beam(n+'_Diagonal',(x,lo+.16,z0),(x,hi-.20,z1),.035,BLACK)
  lo=hi

def panel(b,n,x,y,z,w=.7,h=.8):
 box(b,n+'_Cabinet',(x,y,z),(w,h,.24),CAB)
 box(b,n+'_Door',(x,y,z+.135),(w-.04,h-.04,.025),brass if G==1 and n=='GaugeBoard' else CAB)
 for xx in (x-w*.35,x+w*.35):
  for yy in (y-h*.35,y+h*.35):bolt(b,n,(xx,yy,z+.17),'z',.017)
 for dx in (-w*.26,0,w*.26):
  gauge(b,'Accent_Instruments_'+n,(x+dx,y+h*.18,z+.19),'z',w*.11,stem=.04,m=GAUGE)
  b.cyl(n+'_Switch',(x+dx,y-h*.23,z+.18),.027,.045,BLACK,axis='z',n=12)
 for xx in (x-w*.32,x+w*.32):foot(b,n,xx,z,.30,.17);b.beam(n+'_Stand',(xx,.35,z),(xx,y-h*.5,z),.04,BLACK)
def manway(b,n,x,y,z,r=.24):
 route(b,n+'_Neck',[(x,y,z-.10),(x,y,z+.12)],r,STEEL);flange(b,n+'_Cover',(x,y,z+.15),'z',r*1.22,.07,12,STEEL)
 route(b,n+'_Handle',[(x-.10,y-.06,z+.20),(x-.10,y+.09,z+.20),(x+.10,y+.09,z+.20),(x+.10,y-.06,z+.20)],.017,BLACK)
def pot(b,n,x,z,r=.30,y0=.6,y1=2.0,green=.30):
 vessel(b,n,x,z,r,y0,y1,green)
 for dx,dz in ((-r*.6,-r*.6),(r*.6,-r*.6),(0,r*.7)):
  foot(b,n,x+dx,z+dz,.28,.16);b.beam(n+'_Leg',(x+dx,.33,z+dz),(x+dx,y0+.2,z+dz),.045,BLACK)
 # Level bridle, protected sight tube and real top/bottom connections.
 zz=z+r+.08
 route(b,n+'_LevelBridle',[(x,y0+.20,z+r*.9),(x,y0+.20,zz),(x,y1-.15,zz),(x,y1-.15,z+r*.9)],.018,GAUGE)
 b.cyl('Accent_Instruments_'+n+'_Level',(x,(y0+y1)/2,zz),.024,(y1-y0)*.50,GAUGE,n=12)
 for side in (-1,1):b.beam(n+'_GlassGuard',(x+side*.05,y0+.2,zz),(x+side*.05,y1-.15,zz),.012,BLACK)
def heater(b,n,x=-2.10,z=0,top=2.0):
 box(b,n+'_Receiver',(x,(top+.24)/2,z),(1.14,top-.24,1.18),refractory if G==1 else LAG)
 if G==1 and b.lod!='far':
  items=[]
  courses=math.ceil((top-.40)/.14)
  for j in range(courses):
   for i in range(4):items.append(((x-.43+i*.285,.32+j*(top-.40)/courses,z+.603),(.27,.12,.035)))
  batch(b,n+'_BrickCourses',items,brick)
 for xx in (x-.58,x+.58):
  for zz in (z-.60,z+.60):box(b,n+'_Strap',(xx,(top+.24)/2,zz),(.065,top-.24,.065),BLACK)
 for y in (.26,top):box(b,n+'_TopRim',(x,y,z),(1.22,.08,1.24),BLACK)
 box(b,n+'_Door',(x,1.0,z+.63),(.62,.72,.05),BLACK)
 for dx in (-.25,.25):
  for dy in (-.28,0,.28):bolt(b,n+'_Door',(x+dx,1+dy,z+.67),'z')
 route(b,n+'_DoorHandle',[(x+.12,.87,z+.70),(x+.12,1.12,z+.70)],.026,GAUGE)
 # Class fitting ends at port_back, connected to receiver through a square insulated sleeve.
 p=port_back('heat_in');box(b,n+'_HeatSleeve',((p[0]+x-.57)/2,1.05,0),(abs(p[0]-(x-.57)),1.1,1.1),LAG)
def motor(b,n,x,y,z,length=.65,r=.22):
 b.cyl(n+'_GreenMotor',(x,y,z),r,length,blue,axis='x',n=lod_pick(b,40,24,16))
 for i in range(lod_pick(b,12,7,4)):
  xx=x-length*.43+i*length*.86/max(1,lod_pick(b,12,7,4)-1);annulus(b,n+'_CoolingFin',(xx,y,z),'x',r-.01,r+.035,.018,blue,n=24)
 b.cyl(n+'_EndCap',(x-length*.52,y,z),r*.94,.08,BLACK,axis='x',n=24)
 box(b,n+'_TerminalBox',(x,y+r+.08,z),(.25,.16,.25),blue)
 for xx in (x-length*.3,x+length*.3):box(b,n+'_Feet',(xx,y-r-.08,z),(.15,.16,r*1.6),BLACK)
def exchanger(b,n,x,y,z,length=1.9,r=.3):
 b.cyl(n+'_Shell',(x,y,z),r,length,STEEL,axis='x',n=lod_pick(b,48,32,20))
 for xx in (x-length/2,x+length/2):flange(b,n+'_EndFlange',(xx,y,z),'x',r+.055,.07,12,STEEL)
 for xx in (x-length*.30,x+length*.30):
  foot(b,n,xx,z,.32,.48);box(b,n+'_Saddle',(xx,(.36+y-r)/2,z),(.17,y-r-.36,r*1.45),BLACK)
  annulus(b,n+'_ShellStrap',(xx,y,z),'x',r-.005,r+.018,.045,BLACK,n=32)
def chain(b,n,x,y0,y1,z):
 if b.lod=='near':
  N=math.ceil((y1-y0)/.09)
  for i in range(N):
   ob=annulus(b,n+'_Link',(x,y0+i*(y1-y0)/N,z),'x' if i%2 else 'z',.029,.044,.012,BLACK,n=12)
 else:route(b,n+'_Chain',[(x,y0,z),(x,y1,z)],.016,BLACK)
def g1(b):
 x,z=.85,-.75;r=.85;legs(b,'MainFrame',x,z,.85,2.05)
 vessel(b,'Hero_Vessel',x,z,r,2.05,4.10,.75,True)
 for y in (2.65,3.35,4.35):
  flange(b,'WestConverterManway',(.01,y,-.75),'x',.17,.10,10,STEEL)
  if y>4.1:route(b,'UpperManwayNeck',[(.01,y,-.75),(.40,y,-.75)],.15)
 # All six sensors on visible southwest panel, wired to reachable instrument board.
 for i in range(6):
  xx=x-.56+i*.20;zz=z+math.sqrt(max(.02,r*r-(xx-x)**2))+.025
  b.cyl('Accent_Instruments_TemperatureHead',(xx,3.35,zz),.095,.095,brass,axis='z',n=16)
  route(b,'Accent_Instruments_Cable'+str(i),[(xx,3.28,zz),(xx,3.02,zz),(-.02+i*.035,2.75,.33),(-.02+i*.035,1.6,.33)],.013,cable_black)
 for yy in (2.60,3.10):
  b.cyl('Accent_Instruments_RearThermowellBoss',(x,yy,z-r-.02),.18,.10,brass,axis='z',n=24)
  route(b,'RearThermowellCable'+str(yy),[(x,yy,z-r-.08),(x+.20,yy,z-r-.08),(x+.20,2.27,z-r-.08)],.012,BLACK)
 box(b,'RearSensorJunction',(x+.20,2.15,z-r-.08),(.25,.28,.12),CAB)
 box(b,'RearSensorJunction_BrassLid',(x+.20,2.15,z-r-.15),(.22,.25,.02),brass)
 b.beam('RearSensorJunction_Bracket',(x+.20,2.15,z-r-.08),(x+.20,2.15,z-r+.05),.05,BLACK)
 panel(b,'GaugeBoard',-.07,1.25,.85,.78,.68)
 for xx in (-.47,.33):box(b,'Accent_Instruments_BrassFrame',(xx,1.25,1.01),(.035,.74,.035),brass)
 for yy in (.90,1.60):box(b,'Accent_Instruments_BrassFrame',(-.07,yy,1.01),(.83,.035,.035),brass)
 access(b,'Access',-1.35,-.25,-1.70,1.60,[2.20,4.10],bridge_to=(.85,-.75,.85),bridge_z=-.75)
 heater(b,'HeatReceiver',top=2.70);exchanger(b,'FourNozzleExchanger',.10,1.05,2.17,1.85,.30)
 pot(b,'Knockout',2.05,1.60,.33,.65,1.90,.32)
 # Cold side uses left axial inlet and upper-left outlet; hot side upper-right inlet/right axial outlet.
 route(b,'Cold_Feed',[port_back('feed_in'),(0,.45,-2.50),(-2.84,.30,-2.50),(-2.84,.30,2.17),(-1.35,.45,2.17),(-1.35,1.05,2.17),(-.825,1.05,2.17)],.075)
 route(b,'Cold_ExchangerToHeater',[(-.50,1.35,2.17),(-.50,1.95,2.17),(-1.75,1.95,2.17),(-1.75,1.70,2.17),(-1.75,1.70,1.10),(-1.75,1.70,.58)],.075)
 route(b,'Cold_HeaterToHead',[(-2.10,2.70,0),(-2.10,5.12,0),(-2.10,5.12,-2.10),(.85,5.12,-2.10),(.85,5.12,-1.30),(.85,4.40,-1.30)],.13)
 for y in (3.20,4.45):joint(b,'FeedRiserFlange',(-2.10,y,0),'y',.19)
 route(b,'Hot_ConverterToExchanger',[(.85,1.83,-.75),(.85,1.30,-.75),(.70,1.30,1.65),(.70,1.88,1.65),(.70,1.88,2.17),(.70,1.35,2.17)],.095)
 route(b,'Hot_ExchangerToKnockout',[(1.025,1.05,2.17),(1.55,1.05,2.17),(1.55,1.60,2.17),(1.20,1.60,2.17),(1.20,1.60,1.60),(1.73,1.60,1.60)],.095)
 route(b,'Gas_Product',[(2.05,2.05,1.60),(2.05,2.70,1.60),(2.52,2.70,1.60),(2.52,.45,1.60),(2.52,.45,0),port_back('product_out')],.08)
 route(b,'Liquid_Drain',[(2.05,.56,1.60),(2.05,.37,1.60),(2,.37,2.10),(2,.37,2.35),(2,.65,2.35),port_back('liquid_out')],.045)
 valve(b,'KnockoutDrainValve',(2,.37,2.23),'z',.035,stem='y',stem_length=.58,m=GAUGE)
 # Four explicit axial nozzle spools carry their own paired flanges.
 route(b,'Hot_IsolatedExchangerDrain',[(.70,.75,2.17),(.70,.42,2.17),(.70,.42,2.58),(2.0,.42,2.58),(2.0,.65,2.58)],.022)
 valve(b,'HotDrainIsolation',(.70,.60,2.17),'y',.025,stem='z',m=GAUGE)
 joint(b,'ColdDrainSealedCap',(-.50,.73,2.17),'y',.045)
 # Closed maintenance hatch/davit and no continuous solids input.
 b.cyl('ClosedCatalystHatch',(.85,4.57,-.75),.22,.18,STEEL,n=32);flange(b,'HatchCover',(.85,4.67,-.75),'y',.28,.065,12,STEEL)
 column(b,'DavitPost',1.60,-1.22,3.85,5.38,.08,BLACK,False);b.beam('DavitArm',(1.60,5.38,-1.22),(.85,5.38,-.75),.08,BLACK)
 chain(b,'DavitChain',.85,4.77,5.32,-.75)
 b.beam('Accent_Machinery_DavitMount',(1.40,3.93,-1.22),(1.60,3.93,-1.22),.12,BLACK)
 b.beam('DavitBrace',(1.40,3.45,-1.22),(1.60,3.93,-1.22),.07,BLACK)
 route(b,'ClosedRelief',[(1.25,4.44,-.75),(1.25,4.95,-.75),(1.96,4.95,-.75),(1.96,2.32,-.75),(2.05,2.32,-.75),(2.05,2.32,1.60)],.025)
def g2(b):
 legs(b,'ReactorFrame',1.1,-1.1,.92,4.45,open_front=True);vessel(b,'Hero_Vessel_Reactor',1.1,-1.1,.9,4.40,9.60,1.45)
 legs(b,'RegeneratorFrame',.9,1.1,.94,2.45);vessel(b,'Hero_Vessel_Regenerator',.9,1.1,.95,2.40,6.16,1.00)
 for xx,zz,rr,yy,hh in ((1.1,-1.1,.905,4.98,1.10),(.9,1.1,.955,3.0,1.10)):
  b.cyl('Hero_Vessel_'+('Reactor' if xx>1 else 'Regenerator')+'_LowerGreenServiceCourse',(xx,yy,zz),rr,hh,blue,n=lod_pick(b,64,40,24))
 # Riser and lower stripper visibly distinct under the tall disengagement vessel.
 b.cyl('Reactor_StrippingSection',(1.1,3.85,-1.1),.47,1.25,blue,n=40)
 for y in (3.3,3.75,4.2):joint(b,'StripperRing',(1.1,y,-1.1),'y',.51)
 route(b,'Feed_Riser',[(1.1,2.45,-1.1),(1.1,3.28,-1.1)],.22)
 for x,z,y in ((1.1,-1.1,9.66),(.9,1.1,6.22)):
  for dx in (-.25,.25):b.cyl('CycloneHeadCover',(x+dx,y+.13,z),.23,.20,STEEL,n=24);flange(b,'CycloneCover',(x+dx,y+.24,z),'y',.25,.045,8,STEEL)
 flange(b,'ReactorWestManway',(.15,8.65,-1.1),'x',.25,.12,12,STEEL)
 for yy in (3.65,5.95):flange(b,'RegeneratorWestManway',(-.10,yy,1.1),'x',.24,.12,12,STEEL)
 access(b,'Access',-1.20,-.15,-2.20,2.20,[3.2,5.5,8.2],bridge_to=[(.9,1.1,.95),(.9,1.1,.95),(1.1,-1.1,.90)],bridge_z=[1.1,1.1,-1.1])
 # Independent gravity transfers in separated lanes; no gas tee connects vessel crowns.
 route(b,'Catalyst_Spent',[(2.0,4.6,-1.1),(2.74,4.6,-1.1),(2.74,3.0,1.1),(1.85,3.0,1.1)],.17,LAG)
 route(b,'Catalyst_Regenerated',[(1.85,3.6,1.1),(2.34,3.6,1.1),(2.34,2.70,.10),(1.1,2.70,.10),(1.1,2.70,-1.1)],.17,LAG)
 for x,y,z,dy,dz in ((2.74,3.95,-.206,-1.6,2.2),(2.34,3.15,.60,-.9,-1.0)):
  # Valve flow axis follows the sloping transfer; the actuator stays perpendicular.
  before=set(b.col.objects)
  box(b,'Catalyst_SlideValveBody',(x,y,z),(.48,.34,.44),STEEL)
  for off in (-.20,.20):flange(b,'Catalyst_ValveEnd',(x,y+off,z),'y',.24,.055,lod_pick(b,8,0,0),STEEL)
  from mathutils import Matrix
  pivot=Vector(xyz((x,y,z)));direction=Vector(xyz((0,dy,dz))).normalized()
  rotation=Vector((0,0,1)).rotation_difference(direction).to_matrix().to_4x4()
  transform=Matrix.Translation(pivot)@rotation@Matrix.Translation(-pivot)
  for ob in set(b.col.objects)-before:ob.matrix_world=transform@ob.matrix_world
  box(b,'Accent_Machinery_ValveActuator',(x-.37,y,z),(.36,.20,.20),CAB)
  b.cyl('SlideValve_Ram',(x-.21,y,z),.042,.25,STEEL,axis='x',n=12)
 # Catalyst nozzle flanges sit on protected straight spools.
 heater(b,'HeatReceiver',top=2.15)
 # Blower, independently filtered intake. Yellow kept high/inboard away from fittings.
 x,z=-2.0,1.50;foot(b,'Blower',x,z,.34,.75)
 b.cyl('AirBlower_Volute',(x,.89,z),.34,.40,blue,axis='x',n=40)
 motor(b,'Accent_Machinery_BlowerMotor',-2.46,.76,z,.42,.20)
 box(b,'Blower_CouplingGuard',(-2.20,.77,z),(.18,.38,.43),safety_yellow)
 route(b,'Air_Intake',[(-2.0,1.12,z),(-2.0,3.45,z)],.18,STEEL)
 box(b,'Air_FilterHousing',(-2.0,3.68,z),(.62,.50,.55),CAB)
 batch(b,'Air_FilterLouvres',[((-2,3.48+j*.052,z+.285),(.55,.018,.02)) for j in range(8)],BLACK)
 for yy in (1.6,2.5,3.2):joint(b,'IntakeFlange',(-2,yy,z),'y',.23)
 route(b,'Air_Discharge',[(-1.80,.89,z),(-1.34,.89,z),(-1.34,.58,z),(-1.34,.58,-2.15),(.90,.58,-2.15),(.90,.58,1.1),(.9,2.14,1.1)],.09)
 route(b,'Gas_Feed',[port_back('feed_in'),(0,.45,-2.50),(-2.72,.45,-2.50),(-2.72,.45,-.80),(-2.10,.45,-.80),(-2.10,.90,-.80),(-2.10,.90,-.59)],.075)
 route(b,'Gas_Preheated',[(-2.10,2.15,0),(-2.10,2.70,0),(-2.10,2.70,-2.15),(1.10,2.70,-2.15),(1.10,2.70,-1.1)],.11)
 joint(b,'FeedInjection',(1.1,2.72,-1.1),'y',.28)
 # Tall product pipe and regenerator flue occupy entirely separate lanes.
 route(b,'Gas_ReactorProduct',[(1.78,10.01,-1.1),(1.78,10.24,-1.1),(2.40,10.24,-1.1),(2.40,10.24,-1.75),(2.40,1.95,-1.75),(2.40,1.95,1.50),(2.76,1.95,1.50),(2.76,3.02,1.50),(2.20,3.02,1.50),(2.20,3.02,2.20),(2.20,2.58,2.20)],.11)
 for y in (3.4,5.3,7.2,9.4):
  joint(b,'ProductDowncomer',(2.4,y,-1.75),'y',.16)
  b.beam('ProductPipeBracket',(1.78,y,-1.75),(2.4,y,-1.75),.045,BLACK)
 pot(b,'ProductKnockout',2.20,2.20,.32,.72,2.43,.45)
 # Finned trim cooler before knockout, centred in the independent product drop.
 for i in range(lod_pick(b,12,7,4)):annulus(b,'ProductCoolerFin',(2.40,2.95+i*.045,-1.75),'y',.11,.25,.012,STEEL,n=24)
 route(b,'Gas_Export',[(2.20,1.80,2.50),(2.20,1.80,2.86),(2.20,.75,2.86),(2.65,.75,2.86),(2.65,.45,2.86),(2.65,.45,0),port_back('product_out')],.075)
 route(b,'Liquid_ProductDrain',[(2.20,.63,2.20),(2.20,.45,2.20),(2,.45,2.35),(2,.65,2.35),port_back('liquid_out')],.04)
 route(b,'Flue_Regenerator',[(.9,6.60,1.1),(.9,7.05,1.1),(2.76,7.05,1.1),(2.76,7.05,-2.40),(2.76,3.2,-2.40),(2,3.2,-2.40),port_back('exhaust_out')],.10,STEEL)
 for y in (3.8,5.4,6.7):
  joint(b,'FlueFlange',(2.76,y,-2.40),'y',.145)
  b.beam('FlueSupport',(2.65,.25,-2.66),(2.65,6.9,-2.66),.05,BLACK) if y==3.8 else None
 # Closed local steam utility and aqueous return, all in NW utility bay.
 pot(b,'SteamWaterReceiver',-2.12,-1.50,.25,.53,1.52,.35)
 b.cyl('SteamVaporizer',(-1.62,1.12,-1.50),.16,1.10,STEEL,n=24)
 foot(b,'SteamVaporizer',-1.62,-1.5,.53,.30)
 box(b,'SteamPump',(-2.10,.47,-2.08),(.40,.25,.25),blue)
 route(b,'Steam_WaterPump',[(-2.12,.45,-1.50),(-2.12,.45,-2.08),(-1.62,.45,-2.08),(-1.62,.62,-1.50)],.025)
 route(b,'Steam_Stripping',[(-1.62,1.67,-1.50),(-1.62,3.08,-1.50),(.60,3.08,-1.50),(1.1,3.08,-1.50),(1.1,3.30,-1.50)],.032)
 # Separate aqueous sump takeoff: no hydrocarbon liquid/steam cross-connection.
 route(b,'Water_AqueousRecovery',[(2.20,.90,1.90),(2.20,.36,1.90),(1.95,.36,-2.35),(-2.12,.36,-2.35),(-2.12,1.30,-2.35),(-2.12,1.30,-1.75)],.025)
 joint(b,'WaterFillCap',(-2.12,1.66,-1.50),'y',.08)
 panel(b,'AnalogControl',.20,1.22,2.15,.90,1.20)
 stack_light(b,'Accent_Instruments_Beacon',(.15,8.40,.05),('amber',),pole=.18)
 # Distinct high-level trip band on regenerator level instrument.
 route(b,'Regen_LevelBridle',[(1.75,3.0,1.1),(1.94,3.0,1.1),(1.94,5.3,1.1),(1.75,5.3,1.1)],.025)
 b.cyl('Accent_Instruments_TripBand',(1.94,5.1,1.1),.040,.12,signal_red,n=12)
def cooler(b):
 x,z=.30,1.78;y=3.45
 supports=[(-2.45,.84,True),(-2.70,2.23,False),(2.10,.90,False),(2.10,2.16,False)]
 for xx,zz,common_pad in supports:
  if common_pad:
   box(b,'CoolerSharedPlinthSole',(xx,.445,zz),(.27,.05,.15),BLACK)
   for dx in (-.08,.08):
    for dz in (-.04,.04):bolt(b,'CoolerSharedAnchor',(xx+dx,.49,zz+dz))
   low=.47
  else:foot(b,'CoolerSupport',xx,zz,.34,.23);low=.39
  column(b,'CoolerSupport',xx,zz,low,y,.09,STEEL,False)
  b.beam('CoolerPortalCorbel',(xx,y-.10,zz),(xx,y-.10,1.02 if zz<1 else 2.23),.14,STEEL)
 for zz,left in ((1.02,-2.45),(2.23,-2.70)):
  i_beam(b,'CoolerPortalBeam',(left,y-.07,zz),(2.10,y-.07,zz),.20,.12,STEEL)
 for xx in (-1.70,-.70,.30,1.30,2.05):
  i_beam(b,'CoolerBearingJoist',(xx,y-.08,1.02),(xx,y-.08,2.23),.16,.08,STEEL)
 for xx,zz,_ in supports:
  b.beam('CoolerPortalKnee',(xx,y-.65,zz),(xx+(.45 if xx<0 else -.45),y-.15,zz),.07,STEEL)
 box(b,'AirCooler_Case',(x,y+.27,z),(4.40,.56,.94),blue)
 for zz in (z-.49,z+.49):
  batch(b,'AirCooler_ExposedFins',[((x-2.14+i*4.28/lod_pick(b,64,32,16),y+.27,zz),(.018,.46,.045)) for i in range(lod_pick(b,65,33,17))],STEEL)
 for xx in (-1.30,-.20,.90,2.0):
  annulus(b,'AirCooler_FanRing',(xx,y+.61,z),'y',.32,.36,.07,BLACK,n=40)
  b.cyl('AirCooler_FanHub',(xx,y+.60,z),.075,.08,BLACK,n=16)
  for i in range(6):
   a=math.tau*i/6;b.beam('AirCooler_FanBlade',(xx,y+.61,z),(xx+.29*math.cos(a),y+.61,z+.29*math.sin(a)),.065,BLACK)
  for rr in (.10,.18,.26,.34):annulus(b,'AirCooler_FanGuard',(xx,y+.67,z),'y',rr-.006,rr+.006,.014,BLACK,n=32)
  for i in range(8):
   a=math.tau*i/8;b.beam('AirCooler_GuardSpoke',(xx,y+.67,z),(xx+.34*math.cos(a),y+.67,z+.34*math.sin(a)),.012,BLACK)
 # Closed trim refrigeration package below cooler, own supported plinth.
 box(b,'TrimCooler_Platform',(1.55,.36,1.78),(1.12,.24,.65),STONE)
 box(b,'TrimCooler_ClosedPackage',(1.55,1.30,1.78),(1.05,1.80,.62),CAB)
 for i in range(9):box(b,'TrimCooler_Louvre',(1.55,.75+i*.07,2.10),(.88,.025,.025),BLACK)
 for dx in (-.37,.37):bolt(b,'TrimCooler',(1.55+dx,1.60,2.115),'z')
 rail(b,'CoolerGuard',(x-2.20,z+.49),(x+2.20,z+.49),y+.60)
def compressor(b):
 box(b,'Compressor_Grout',(-1.50,.30,1.3125),(2.25,.24,1.225),STONE)
 for zz in (.98,1.85):box(b,'Compressor_BaseRail',(-1.5,.46,zz),(2.20,.10,.10),BLACK)
 motor(b,'Accent_Machinery_MakeupMotor',-2.25,.82,1.25,.58,.24)
 box(b,'Compressor_CouplingGuard',(-1.83,.83,1.25),(.24,.46,.46),safety_yellow)
 box(b,'Compressor_Crankcase',(-1.05,.85,1.14),(1.23,.62,.48),blue,.05)
 for x in (-1.45,-.72):
  # Crossheads and rods, two explicitly reciprocating cylinders facing south.
  box(b,'Compressor_Crosshead',(x,.88,1.45),(.36,.34,.32),STEEL,.035)
  route(b,'Compressor_PistonRod',[(x,.88,1.53),(x,.88,1.72)],.045,STEEL)
  r=.23 if x<-1 else .17
  b.cyl('Compressor_StageCylinder',(x,.88,1.78),r,.28,blue,axis='z',n=32)
  flange(b,'Compressor_StageHead',(x,.88,1.94),'z',r+.045,.05,10,STEEL)
  for yy in (.68,1.08):
   b.beam('Compressor_RodGuard',(x-.20,yy,1.40),(x-.20,yy,1.72),.018,BLACK)
   b.beam('Compressor_RodGuard',(x+.20,yy,1.40),(x+.20,yy,1.72),.018,BLACK)
  joint(b,'CompressorStageNozzle',(x,1.14,1.78),'y',.085)
  gauge(b,'Accent_Instruments_StageGauge',(x,1.42,1.78),'z',.08,stem=.1,m=STEEL)
 joint(b,'Stage1GasSuction',(-1.73,.88,1.78),'x',.085)
 joint(b,'Stage2GasDischarge',(-.72,.88,1.97),'z',.085)
 # Guarded exposed intercooler joins first and second stage, never decoration.
 route(b,'Compression_Interstage',[(-1.45,1.11,1.78),(-1.45,1.55,1.78),(-.72,1.55,1.78),(-.72,1.05,1.78)],.055)
 for i in range(lod_pick(b,15,9,4)):annulus(b,'Compressor_IntercoolerFin',(-1.37+i*.04,1.55,1.78),'x',.056,.12,.012,STEEL,n=16)
 # Dedicated loop circulator is distinct from the low-pressure makeup intake.
 b.cyl('LoopCirculator_Case',(-.25,.85,1.80),.18,.32,blue,axis='z',n=24)
 box(b,'LoopCirculator_Foot',(-.25,.55,1.80),(.36,.25,.40),BLACK)
 box(b,'LoopCirculator_GroundedPad',(-.25,.3025,1.80),(.46,.245,.50),STONE)
 for x in (-2.45,-.50):
  for z in (1.0,1.8):bolt(b,'CompressorAnchor',(x,.52,z))
def g3(b):
 x,z=.65,-.50;r=1.10
 box(b,'VesselFoundation',(x,.95,z),(2.60,1.50,2.60),STONE)
 box(b,'VesselBaseRing',(x,1.75,z),(2.32,.10,2.32),BLACK)
 for p in circle_points((x,1.83,z),'y',1.13,12):bolt(b,'FoundationAnchor',p,r=.04)
 b.cyl('Hero_Vessel_ForgedShell',(x,5.50,z),r,7.4,STEEL,n=lod_pick(b,80,48,28))
 for yy in (2.2,3.8,5.4,7.0,8.6):annulus(b,'Hero_Vessel_ForgingSeam',(x,yy,z),'y',r-.005,r+.010,.022,STEEL,n=64)
 # Pressure collar, genuine stud-ring closure and green ancillary tops.
 b.cyl('Hero_Vessel_LowerServiceBand',(x,2.60,z),1.107,1.40,blue,n=64)
 b.cyl('Hero_Vessel_PressureCollar',(x,8.97,z),1.36,.48,signal_red,n=64)
 shoulder=[]
 for yy,rr in ((8.35,1.10),(8.73,1.36)):
  shoulder.extend((x+rr*math.cos(i*math.tau/64),yy,z+rr*math.sin(i*math.tau/64)) for i in range(64))
 surface(b,'Hero_Vessel_ForgedShoulder',shoulder,[(i,(i+1)%64,(i+1)%64+64,i+64) for i in range(64)],STEEL,True)
 flange(b,'Hero_Vessel_ClosureFlange',(x,9.26,z),'y',1.48,.16,0,STEEL)
 bolt_circle(b,'Hero_Vessel_ClosureStud',(x,9.40,z),'y',1.37,24,.055,.22,BLACK)
 dome(b,'Hero_Vessel_Head',x,z,1.35,9.35,True,STEEL,.52)
 b.cyl('Head_ServiceNozzle',(x,10.02,z),.15,.30,blue,n=24);flange(b,'Head_ServiceCap',(x,10.19,z),'y',.21,.06,10,STEEL)
 # Fore/aft lifting gantry clears the west ladder landings and broad closure.
 for zz in (-2.12,1.12):
  column(b,'HeadGantryPost',.65,zz,8.4,11.40,.10,BLACK,False)
  box(b,'GantryMount',(.65,8.55,zz),(.32,.55,.22),blue)
  b.beam('GantryRadialAttachment',(.65,8.55,zz),(.65,8.55,zz+(.52 if zz<0 else -.52)),.18,BLACK)
  for yy in (8.40,8.68):bolt(b,'GantryMount',(.82,yy,zz),'x',.035)
 i_beam(b,'HeadGantryBeam',(.65,11.40,-2.19),(.65,11.40,1.19),.18,.16,BLACK)
 b.cyl('HoistBlock',(.65,11.16,-.50),.13,.15,safety_yellow,axis='z',n=24);chain(b,'HoistChain',.65,10.32,11.08,-.50)
 access(b,'Access',-1.55,-.70,-2.70,.20,[3.30,6.30,9.60],bridge_to=[(.65,-.50,1.10),(.65,-.50,1.10),None],bridge_z=-.50,tier_bounds=[(-1.55,-.70),(-1.85,-.70),(-1.85,-.95)],ladder_centres=[-1.125,-1.125,-1.40])
 # Upper landing widens west on braced outriggers. Its east edge is guarded,
 # clear of closure studs; no bridge attempts to enter the enlarged head.
 for zz in (-2.70,.20):
  for yy in (3.30,6.30,9.60):
   b.beam('UpperAccess_Outrigger',(-1.55,yy-.12,zz),(-1.85,yy-.12,zz),.10,BLACK)
   # Short steel corbel above the north header; other bays use full knees.
   low=yy-.20 if yy==3.30 and zz<0 else yy-.65
   b.beam('UpperAccess_Knee',(-1.55,low,zz),(-1.85,yy-.12,zz),.07,BLACK)
  column(b,'UpperAccess_WestPost',-1.85,zz,3.18,9.60,.07,BLACK,False)
  column(b,'UpperAccess_EastPost',-.95,zz,6.18,9.60,.07,BLACK,False)
  for yy in (6.18,9.48):b.beam('UpperAccess_EastTie',(-.95,yy,zz),(-.70,yy,zz),.07,BLACK)
 for yy in (3.7,6.7):manway(b,'PressureInstrumentCover',-.05,yy,.35,.15)
 heater(b,'StartupReceiver',x=-2.25,top=1.95)
 compressor(b);cooler(b);pot(b,'PressureSeparator',2.38,.30,.36,.65,2.90,.65)
 pot(b,'SuctionKnockout',-2.15,-1.85,.22,.50,1.65,.30)
 panel(b,'AnalogControl',.20,1.15,1.02,.40,.75)
 # North feed remains low; make-up and loop recycle remain separate.
 route(b,'Feed_Makeup',[port_back('feed_in'),(0,.45,-2.73),(-2.15,.45,-2.73),(-2.15,.9,-2.73),(-2.15,.90,-2.06)],.045)
 route(b,'Feed_Suction',[(-2.15,1.75,-1.85),(-2.15,2.18,-1.85),(-2.93,2.18,-1.85),(-2.93,.32,-1.85),(-2.93,.32,2.45),(-2.93,.62,2.45),(-2.02,.62,2.45),(-2.02,.62,1.78),(-2.02,.88,1.78),(-1.68,.88,1.78)],.05)
 # Compressed feed goes to a closed guard/exchanger train along north edge, clear of access feet.
 pot(b,'GuardFilter',1.80,-2.20,.18,.45,1.75,.25)
 route(b,'Feed_Compressed',[(-.72,.88,1.94),(-.72,.88,2.25),(-.72,1.82,2.25),(.30,1.82,2.20),(.30,.90,2.20),(.30,.90,2.40),(2.90,.90,2.40),(2.90,.90,-2.50),(2.38,.90,-2.50),(2.38,.90,-2.20),(1.80,.90,-2.20)],.05)
 route(b,'Feed_Guarded',[(1.80,1.83,-2.2),(1.80,2.18,-2.2),(1.80,2.18,-2.38),(2.25,2.18,-2.38),(2.25,2.4,-2.38),(2.25,2.4,-1.88)],.05)
 route(b,'Cold_RecuperatorToHeater',[(2.25,3.0,-1.32),(2.25,3.0,-.90),(2.65,3.0,-.90),(2.65,3.0,-2.65),(-2.65,3.0,-2.65),(-2.65,1.40,-2.65),(-2.65,1.40,-1.05),(-2.25,1.40,-1.05),(-2.25,1.40,-.59)],.05)
 route(b,'Feed_ToConverter',[(-2.25,1.95,0),(-2.25,2.30,0),(-2.25,2.30,.75),(-.55,2.30,.75),(-.55,10.02,.75),(.65,10.02,.75),(.65,10.02,-.50)],.065)
 for yy in (3.2,5.3,7.5,9.5):joint(b,'FeedRiserFlange',(-.55,yy,.75),'y',.105)
 # Hot outlet from shell side -> recuperator -> cooler -> separator at loop pressure.
 # Real closed four-nozzle recuperator, hot axial stream and separate cold shell side.
 b.cyl('RecuperatorShell',(2.25,2.70,-1.60),.28,1.20,STEEL,n=32)
 for yy in (2.12,3.28):flange(b,'RecuperatorCover',(2.25,yy,-1.60),'y',.32,.07,10,STEEL)
 for xx in (2.08,2.42):
  foot(b,'Recuperator',xx,-1.60,.30,.16);b.beam('RecuperatorSupport',(xx,.35,-1.60),(xx,2.20,-1.60),.045,BLACK)
 route(b,'Hot_ConverterOutlet',[(1.74,2.25,-.50),(2.25,2.25,-.50),(2.25,1.68,-.50),(2.25,1.68,-1.60),(2.25,2.10,-1.60)],.07)
 route(b,'Hot_RecuperatorToCooler',[(2.25,3.30,-1.60),(2.25,3.84,-1.60),(2.12,3.84,.65),(2.12,3.60,.65),(2.12,3.60,1.30)],.07)
 # Explicit shell-side nozzle spools replace flanges sitting on bends.
 route(b,'Cooling_TrimSupply',[(1.1,3.60,1.30),(1.1,3.60,.82),(1.1,2.0,.82),(1.55,2.0,.82),(1.55,1.60,.82),(1.55,1.60,1.47)],.05)
 route(b,'Cooling_ToSeparator',[(1.90,1.60,1.78),(2.63,1.60,1.78),(2.63,2.40,1.78),(2.38,2.40,1.78),(2.38,2.40,.66)],.065)
 route(b,'Loop_Recycle',[(2.38,3.06,.30),(2.38,3.65,.30),(2.70,3.65,.30),(2.70,.38,.30),(2.70,.32,2.65),(-.25,.32,2.65),(-.25,.38,2.20),(-.25,.85,2.20),(-.25,.85,1.96)],.05)
 route(b,'Loop_CirculatorDischarge',[(-.25,.85,1.64),(-.25,.85,1.48),(.05,.85,1.48),(.05,.50,1.48),(.05,.50,2.18),(.80,.50,2.18),(.80,.90,2.18),(.80,.90,2.40)],.045)
 route(b,'Gas_ControlledExport',[(2.38,2.05,-.04),(2.38,2.05,-.48),(2.65,2.05,-.48),(2.65,.45,-.48),(2.65,.45,0),port_back('product_out')],.045)
 valve(b,'ExportPressureControl',(2.65,1.25,-.48),'y',.045,stem='z',m=STEEL)
 route(b,'Liquid_LevelDraw',[(2.38,.55,.30),(2.38,.40,.30),(2.38,.40,2.38),(2,.40,2.38),(2,.65,2.38),port_back('liquid_out')],.04)
 valve(b,'LiquidLetdown',(2.38,.40,1.0),'z',.035,stem='y',stem_length=.65,m=STEEL)
 route(b,'Closed_ReliefRecovery',[(1.1,9.80,-.50),(1.1,10.20,-.50),(1.1,10.20,-.85),(2.44,10.20,-.85),(2.44,3.32,-.85),(2.38,3.32,-.85),(2.38,3.32,.30)],.022)
 stack_light(b,'Accent_Instruments_Beacon',(.65,10.3,-2.12),('red',),pole=.20)
 # Reachable small analogue sensors on supported capillary lines.
 for yy in (3.4,4.8,6.2,7.6):
  gauge(b,'Accent_Instruments_Pressure',(.25,yy,.65),'z',.09,stem=.16,m=STEEL)
  route(b,'Instrument_Capillary'+str(yy),[(.25,yy,.64),(.0,yy,.64),(.0,2.0,.64),(.0,1.52,1.25)],.009,BLACK)
def detail_pass(b):
 if G==1:
  for yy in (3.15,4.65):
   b.beam('Riser_FrameTie',(-1.35,yy,-1.7),(-1.35,yy,1.6),.055,BLACK)
   b.beam('Riser_Support',(-2.1,yy,0),(-1.35,yy,0),.055,BLACK)
   annulus(b,'Riser_Clamp',(-2.1,yy,0),'y',.13,.15,.09,BLACK,n=24)
 if G==2:
  for yy in (3.8,5.4,6.7):b.beam('Flue_Bracket',(2.65,yy,-2.66),(2.76,yy,-2.40),.035,BLACK)
  foot(b,'FlueSupport',2.65,-2.66,.30,.20)
  for x,z,r,ys in [(1.1,-1.1,.90,[4.45,6.13,7.87,9.58]),(.9,1.1,.95,[2.43,3.65,4.87,6.13])]:
   for yy in ys:
    annulus(b,'Shell_CladdingLap',(x,yy,z),'y',r,r+.025,.06,STEEL,n=40)
    if b.lod=='near':
     for pp in circle_points((x,yy,z),'y',r+.027,24):b.lump('Shell_LapFastener',pp,(.014,.014,.014),BLACK)
   for yy in ([5.8,7.3,8.8] if x>1 else [3.5,4.9]):
    gauge(b,'Accent_Instruments_LocalGauge',(x,yy,z+r+.13),'z',.085,stem=.15,m=STEEL)
    route(b,'Gauge_Impulse_'+str(x)+'_'+str(yy),[(x,yy,z+r+.11),(x+.16,yy,z+r+.11),(x+.16,yy-.28,z+r+.11),(x+.16,yy-.28,z+r-.03)],.012)
 if G==3:
  for yy in (2.3,3.8,5.4,7.0,8.6):
   annulus(b,'PressureCourse_Reinforcement',(.65,yy,-.5),'y',1.095,1.12,.05,STEEL,n=64)
  # Paired insulated thermowells and fine pressure capillaries share a real clamp rail.
  for xx in (.34,.52):
   route(b,'Accent_Instruments_SensorRail'+str(xx),[(xx,2.1,.62),(xx,8.45,.62)],.012,BLACK)
   for yy in (3.3,4.8,6.3,7.8):
    box(b,'SensorRail_Clamp',(xx,yy,.62),(.065,.09,.035),STEEL)
    bolt(b,'SensorRail',(xx,yy,.65),'z',.012)
  for yy in (3.1,5.4,7.5,9.2):
   b.beam('FeedRiser_VesselClamp',(-.55,yy,.75),(-.15,yy,.25),.035,BLACK)
 # Small hinges, analog recorder window and handles make cabinets actual equipment.
 for ob in list(b.col.objects):
  if ob.name.startswith('AnalogControl_Cabinet') or ob.name.startswith('GaugeBoard_Cabinet'):
   verts=[ob.matrix_world@v.co for v in ob.data.vertices];xs=[v.x for v in verts];ys=[v.z for v in verts];zs=[-v.y for v in verts]
   x=(min(xs)+max(xs))/2;y=(min(ys)+max(ys))/2;z=max(zs)+.035;w=max(xs)-min(xs)
   box(b,'Control_RecorderRecess',(x,y-.05,z),(w*.30,.25,.025),BLACK)
   box(b,'Control_RecorderPaper',(x,y-.05,z+.016),(w*.24,.20,.008),refractory,0)
   if b.lod=='near':
    for j in range(6):box(b,'Recorder_Grid',(x,y-.13+j*.03,z+.022),(w*.22,.003,.005),BLACK,0)
   route(b,'Control_DoorHandle',[(x+w*.39,y-.12,z+.03),(x+w*.39,y+.10,z+.03)],.014,BLACK)
   for yy in (y-.22,y+.22):box(b,'Control_Hinge',(x-w*.46,yy,z),(.06,.12,.045),STEEL)

def build(b):
 foundation(b)
 {1:g1,2:g2,3:g3}[G](b)
 detail_pass(b)
export_candidate(build,port_markers())
Path(a.output,'engineering-layout.json').write_text(json.dumps({'asset':SPEC['id'],'routes':ROUTES,'equipment_connections':CONNECTIONS,'access_flights':ACCESS,'notes':'Static concept interpretation; hidden vessel internals omitted from runtime. Routes are named separate circuits; Blender/Godot review required.'},indent=2))
