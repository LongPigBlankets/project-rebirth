"""Build the fifteen-bed TL5 courtyard residence and its review renders."""
import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from housing_mesh import HousingMesh

parser=argparse.ArgumentParser()
parser.add_argument('--output',required=True,type=Path)
out=parser.parse_args(sys.argv[sys.argv.index('--')+1:]).output.resolve()
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
PLOT=(20,16)
L,R,F,B=-8.93,9.03,-1.38,7.34
EL,EF=5.20,-3.75
UL,UR,UF,UB=-6.84,3.92,1.04,6.96
GROUND,UPPER=.30,3.65
tau=math.tau
uv={}
rng=np.random.default_rng(4559)

def mat(name,c,rough=.74,metal=0,alpha=1,lit=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    rgba=tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in c)+(alpha,)
    m.diffuse_color=rgba;shader=m.node_tree.nodes.get('Principled BSDF')
    for key,v in [('Base Color',rgba),('Roughness',rough),('Metallic',metal),('Alpha',alpha)]:
        shader.inputs[key].default_value=v
    if lit:
        shader.inputs['Emission Color'].default_value=rgba;shader.inputs['Emission Strength'].default_value=lit
    return m

def field(n,f):
    g=rng.normal(size=(f,f));t=np.arange(n)*f/n;i=t.astype(int);t=t-i;t=t*t*(3-2*t)
    a=g[i[:,None],i]*(1-t)+g[i[:,None],(i+1)%f]*t
    b=g[((i+1)%f)[:,None],i]*(1-t)+g[((i+1)%f)[:,None],(i+1)%f]*t
    return a*(1-t[:,None])+b*t[:,None]

def image_node(m,name,array,data=False):
    size=array.shape[0];im=bpy.data.images.new(name,width=size,height=size,alpha=False)
    if data:im.colorspace_settings.name='Non-Color'
    rgba=np.ones((size,size,4),np.float32);rgba[:,:,:3]=np.clip(array,0,1);im.pixels.foreach_set(rgba.ravel());im.pack()
    node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=im
    return node

def mapped(name,c,scale,kind,rough=.78,metal=0):
    m=mat(name,c,rough,metal);uv[m]=scale
    n=1024 if kind=='stone' else 384;y,x=np.indices((n,n))/n
    grain=rng.normal(0,.014,(n,n));fine=field(n,52)*.012+grain;cloud=field(n,8);height=None
    color=np.array(c)+(fine+.014*cloud)[:,:,None]
    if kind=='stone':
        # Unequal courses and random-length ashlar with worn arrises, mortar and mineral bands.
        yy=np.mod(y+fine*.0019+field(n,38)*.00058,1);xx=np.mod(x+field(n,52)*.00065,1)
        course=np.array([0,.071,.179,.258,.335,.451,.529,.609,.713,.79,.895,1])
        row=np.searchsorted(course,yy,side='right')-1
        edge=np.minimum(yy-course[row],course[row+1]-yy);tint=np.zeros((n,n,3))
        for j in range(len(course)-1):
            widths=rng.uniform(.078,.22,7);cuts=np.concatenate(([0.],np.cumsum(widths)/sum(widths)));cuts[-1]=1
            mask=row==j;coords=(xx[mask]+j*.173)%1
            col=np.searchsorted(cuts,coords,side='right')-1
            edge[mask]=np.minimum(edge[mask],np.minimum(coords-cuts[col],cuts[col+1]-coords))
            tones=rng.normal(0,.057,7);ochre=rng.normal(0,.025,7)
            tint[mask]=tones[col,None]+ochre[col,None]*np.array([.7,.17,-.6])
        face=np.clip((edge-.0008)/.0033,0,1)
        vein=np.sin(tau*(15*y+2.3*x+.32*field(n,10)))**10
        pores=rng.random((n,n))>.978
        rock=np.array(c)+tint+(fine*1.5+cloud*.014+.019*vein-pores*.072)[:,:,None]
        color=rock*face[:,:,None]+(np.array([.51,.469,.410])+fine[:,:,None])*(1-face[:,:,None])
        height=face*.85+fine*.65+vein*.035
    elif kind=='wood':
        color+=(.022*np.sin(tau*(y*74+.56*field(n,4)))+.032*np.sin(tau*(y*16+.17*cloud)))[:,:,None]
    elif kind=='vertical_wood':
        color+=(.018*np.sin(tau*(x*58+.20*field(n,4)))+.019*np.sin(tau*(x*16+.10*cloud)))[:,:,None]
    elif kind=='weave':
        color+=(.035*np.cos(tau*x*64)*np.cos(tau*y*64)+.011*np.sin(tau*y*32))[:,:,None]
    elif kind=='gravel':color+=(grain*2+field(n,110)*.035)[:,:,None]
    elif kind=='metal':color+=.012*np.sin(tau*(x*3.0+y))[...,None]
    base=image_node(m,name+'_albedo',color)
    bs=m.node_tree.nodes.get('Principled BSDF');m.node_tree.links.new(base.outputs['Color'],bs.inputs['Base Color'])
    if height is not None:
        dx=(np.roll(height,-1,1)-np.roll(height,1,1))*.88;dy=(np.roll(height,-1,0)-np.roll(height,1,0))*.88
        normal=np.stack((-dx,-dy,np.ones_like(dx)),axis=2);normal/=np.linalg.norm(normal,axis=2,keepdims=True)
        src=image_node(m,name+'_normal',normal*.5+.5,True)
        nm=m.node_tree.nodes.new('ShaderNodeNormalMap');m.node_tree.links.new(src.outputs['Color'],nm.inputs['Color']);m.node_tree.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
    return m

stone=mapped('Honed_and_split_limestone',(.749,.688,.592),2.9,'stone')
teak=mapped('Thermally_modified_oak',(.607,.450,.278),1.31,'wood')
oak_fins=mapped('Rift_sawn_vertical_oak',(.614,.475,.32),1.5,'vertical_wood')
bronze=mat('Patinated_bronze_frames',(.236,.219,.192),.46,.52)
zinc=mapped('Folded_dark_zinc',(.267,.268,.281),2.7,'metal',.58,.46)
flash=mat('Bronze_coping',(.367,.348,.320),.52,.54)
pv_glass=mat('Smoked_photovoltaic_glass',(.115,.153,.159),.30,.16)
pv_glass.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.40
pv_frame=mat('Graphite_module_frames',(.185,.198,.198),.42,.57)
pv_lines=mat('Photovoltaic_cell_divisions',(.227,.247,.243),.42,.35)
glass=mat('Clear_architectural_glass',(.77,.83,.81),.17,.05,.075)
glazed=mat('Distant_glazing',(.37,.395,.377),.26,.16)
trav=mapped('Courtyard_travertine',(.735,.697,.62),2.0,'plain')
grit=mapped('River_gravel',(.536,.528,.477),.89,'gravel')
earth=mat('Planting_soil',(.297,.273,.211)); moss=mapped('Thyme_groundcover',(.425,.457,.315),1.06,'gravel')
ivory=mat('Clay_plaster',(.850,.820,.755))
cer=mat('Glazed_porcelain',(.917,.901,.851),.25)
linen=mapped('Oatmeal_linen',(.804,.771,.696),.49,'weave')
rattan=mapped('Basketweave',(.526,.438,.327),.48,'weave')
walnut=mapped('Smoked_walnut',(.42,.316,.23),1.27,'wood')
rug=mapped('Flax_boucle',(.662,.605,.503),.59,'weave')
textiles=[mat('Textile_'+str(i),c) for i,c in enumerate([(.545,.592,.54),(.576,.644,.65),(.647,.482,.372),(.724,.659,.564)])]
dark=mat('Basalt_threshold',(.299,.303,.287));brass=mat('Satin_brass',(.697,.602,.442),.35,.61)
light=mat('Opal_recessed_lights',(.98,.845,.612),.36,lit=2.0)
leaves=[mat('Foliage_'+str(i),c) for i,c in enumerate([(.273,.354,.20),(.359,.427,.228),(.470,.515,.29),(.371,.465,.343),(.577,.566,.349)])]
maple=[mat('Acer_leaf_'+str(i),c) for i,c in enumerate([(.57,.328,.238),(.67,.375,.239),(.735,.479,.30),(.58,.469,.227),(.442,.419,.204)])]
flowers=[mat('Blossoms_'+str(i),c) for i,c in enumerate([(.867,.854,.747),(.713,.658,.474),(.692,.637,.666)])]
bark=mat('Acer_bark',(.413,.337,.243));water=mat('Water',(.481,.576,.553),.16)
mirror=mat('Mirror',(.783,.818,.8),.16,.72)

def panel(b,n,side,t,u,z,w,h,depth,m):
    if side=='x':b.box(n,(t,u,z),(depth,w,h),m)
    else:b.box(n,(u,t,z),(w,depth,h),m)

def facade(b,n,side,sign,t,a,d,low,high,openings,m):
    # Build the envelope around through-openings with real jambs and recessed joinery.
    us=sorted(set([a,d]+[x+k*w/2 for x,z,w,h,kind in openings for k in (-1,1)]))
    zs=sorted(set([low,high]+[zz for x,z,w,h,kind in openings for zz in (z,z+h)]))
    for u1,u2 in zip(us,us[1:]):
        for z1,z2 in zip(zs,zs[1:]):
            u=(u1+u2)/2;zc=(z1+z2)/2
            if any(abs(x-u)<w/2 and z<zc<z+h for x,z,w,h,k in openings):continue
            panel(b,n+'_Masonry',side,t,u,zc,u2-u1,z2-z1,.248,m)
            if b.near:panel(b,n+'_Lining',side,t-sign*.13,u,zc,u2-u1,z2-z1,.013,ivory)
    for j,(u,z,w,h,kind) in enumerate(openings):
        name=n+'_'+kind+str(j)
        def part(du,dz,ww,hh,offset,dd,material):
            panel(b,name,side,t+sign*offset,u+du,z+dz,ww,hh,dd,material)
        if kind=='service_door':
            part(0,h/2,w,h,0,.08,walnut);part(w*.35,h*.49,.036,.28,.068,.07,brass)
            continue
        panes=max(1,round(w/1.35))
        for i in range(panes+1):
            part(-w/2+i*w/panes,h/2,.066 if i in (0,panes) else .041,h,-.045,.116,bronze)
        part(0,.033,w,.066,-.045,.116,bronze);part(0,h-.033,w,.066,-.045,.116,bronze)
        part(0,h/2,w-.067,h-.058,-.072,.012,glass if b.near and kind!='frost' else glazed)
        part(0,-.025,w+.09,.049,.018,.30,trav)
        if kind=='slider':
            part(-w/2+w/panes+.072,h*.43,.032,.27,.032,.064,brass)
            part(0,.014,w,.022,.101,.074,bronze)
        if b.near and kind not in ('frost','slot'):
            for sg in (-1,1):
                for k in range(7):
                    offset=sg*(w/2-.047-k*.044)
                    part(offset,h/2,.059,h-.165,-.205-.034*math.cos(k*2.2),.039,linen)

def coping(b,n,x1,x2,y1,y2,z,perimeter=True):
    b.box(n+'_Deck',((x1+x2)/2,(y1+y2)/2,z-.070),(x2-x1,y2-y1,.14),zinc)
    for sg in ((-1,1) if perimeter else ()):
        yy=y1 if sg<0 else y2
        b.box(n+'_Fascia',((x1+x2)/2,yy,z+.111),(x2-x1+.10,.135,.326),flash)
        b.box(n+'_Cap',((x1+x2)/2,yy,z+.287),(x2-x1+.16,.183,.039),zinc)
        xx=x1 if sg<0 else x2
        b.box(n+'_Fascia',(xx,(y1+y2)/2,z+.111),(.134,y2-y1,.326),flash)
        b.box(n+'_Cap',(xx,(y1+y2)/2,z+.287),(.182,y2-y1+.08,.039),zinc)
    step=.66 if b.near else 1.3
    for i in range(1,math.ceil((x2-x1)/step)):
        xx=x1+i*step
        b.box(n+'_Seams',(xx,(y1+y2)/2,z+.016),(.024,y2-y1-.12,.035),zinc)

def pavilion_roof(b):
    left,right=UL-.32,UR+.32
    front,rear=UF-.38,UB+.32
    ridge=front+4.70
    eave_z,ridge_z=6.95,8.43
    def height(y):
        run=ridge-front if y<=ridge else rear-ridge
        return ridge_z-abs(y-ridge)*(ridge_z-eave_z)/run

    # All layer heights are relative to the same two roof planes.
    def layer(name,x1,x2,y1,y2,offset,thickness,material):
        corners=[(x1,y1),(x2,y1),(x2,y2),(x1,y2)]
        verts=[(x,y,height(y)+z) for z in (offset,offset+thickness) for x,y in corners]
        b.mesh(name,verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                           (2,3,7,6),(3,0,4,7)],material)

    def surface(name,x1,x2,y1,y2,offset,material):
        corners=[(x1,y1),(x2,y1),(x2,y2),(x1,y2)]
        b.mesh(name,[(x,y,height(y)+offset) for x,y in corners],[(0,1,2,3)],material)

    # Close the attic over the pavilion walls and continue their vertical oak fins.
    section=[(UF-.12,6.82),(UB+.12,6.82),(UB+.12,height(UB+.12)-.07),
             (ridge,ridge_z-.07),(UF-.12,height(UF-.12)-.07)]
    pts=[(x,y,z) for x in (UL-.12,UR+.12) for y,z in section]
    b.mesh('Roof_Oak_gables',pts,[(4,3,2,1,0),(5,6,7,8,9)]+
           [(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)],walnut)
    for x in (UL-.16,UR+.16):
        for i in range(32 if not b.far else 19):
            y=UF+.09+i*(UB-UF-.18)/(31 if not b.far else 18)
            h=height(y)-.10-6.82
            b.box('Roof_Gable_fins',(x,y,6.82+h/2),(.14,.063,h),oak_fins)

    for y1,y2 in ((front,ridge),(ridge,rear)):
        layer('Roof_Zinc_pitch',left,right,y1,y2,-.08,.08,zinc)
        for i in range(1,19):
            x=left+i*(right-left)/19
            layer('Roof_Standing_seams',x-.011,x+.011,y1,y2,0,.022,zinc)
        for x in (left,right):
            layer('Roof_Verge_flashing',x-.028,x+.028,y1,y2,-.09,.111,flash)
        cap_y1,cap_y2=(ridge-.11,ridge) if y1==front else (ridge,ridge+.11)
        layer('Roof_Ridge_cap',left-.025,right+.025,cap_y1,cap_y2,.022,.024,zinc)
    for y,sign,wall_y in ((front,-1,UF),(rear,1,UB)):
        # A folded open trough and an offset leader draining onto the lower roof.
        channel=y+sign*.063
        for dy,z,w,h in ((0,6.835,.143,.022),(-.067,6.89,.014,.11),(.067,6.89,.014,.11)):
            b.box('Roof_Eaves_trough',((left+right)/2,channel+dy,z),(right-left,w,h),flash)
        for x in (left,right):
            b.box('Roof_Trough_ends',(x,channel,6.89),(.015,.146,.11),flash)
        x=UR-.25
        path=[(x,channel,6.842),(x,channel,6.67),(x,wall_y+sign*.28,6.51),
              (x,wall_y+sign*.28,3.77),(x,wall_y+sign*.41,3.69)]
        for a,d in zip(path,path[1:]):
            b.rod('Roof_Rain_leaders',a,d,.046,flash,8)

    # Three rows of landscape modules, seated above the standing seams.
    centre=(left+right)/2
    row_depth=1.12/math.hypot(1,(ridge_z-eave_z)/(ridge-front))
    for row in range(3):
        y1=(front+ridge)/2-1.5*row_depth-.032+row*(row_depth+.032)
        y2=y1+row_depth
        for col in range(5):
            x1=centre+(col-2)*1.93-.95
            x2=x1+1.90
            layer('Roof_PV_frames',x1,x2,y1,y2,.029,.034,pv_frame)
            surface('Roof_PV_glass',x1+.023,x2-.023,y1+.022,y2-.022,.065,pv_glass)
            if b.near:
                for i in range(1,12):
                    x=x1+.023+i*(1.90-.046)/12
                    surface('Roof_PV_cells',x-.002,x+.002,y1+.023,y2-.023,.067,pv_lines)
                for i in range(1,6):
                    y=y1+.022+i*(row_depth-.044)/6
                    surface('Roof_PV_cells',x1+.023,x2-.023,y-.002,y+.002,.068,pv_lines)

ground_front=[(-5.44,.32,5.62,2.68,'slider'),(-.31,.32,3.72,2.68,'slider'),(3.17,.32,2.37,2.68,'casement')]
def structure(b):
    facade(b,'Shell_South','y',-1,F,L,EL,GROUND,3.57,ground_front,stone)
    facade(b,'Shell_West','x',-1,L,F,B,GROUND,3.57,[(-.11,.72,.68,2.11,'slot'),(1.70,.72,.68,2.11,'slot'),(5.66,1.24,1.48,1.36,'casement')],stone)
    facade(b,'Shell_Return','x',-1,EL,EF,F,GROUND,3.57,[(-2.51,.34,1.73,2.55,'slider')],stone)
    facade(b,'Shell_Wing','y',-1,EF,EL,R,GROUND,3.57,[(7.31,.63,2.49,2.24,'casement')],stone)
    facade(b,'Shell_East','x',1,R,EF,B,GROUND,3.57,[(-1.21,.97,1.61,1.8,'casement'),(2.38,1.69,.9,.83,'frost'),(5.64,1.70,.98,.83,'frost')],stone)
    facade(b,'Shell_North','y',1,B,L,R,GROUND,3.57,[(x,.99,1.96,1.49,'casement') for x in (-6.92,-2.84,1.11,5.05)]+[(8.11,1.91,.86,.67,'frost')],stone)
    upperholes=[(-5.47,UPPER+.12,1.70,2.51,'casement'),(-2.03,UPPER+.045,3.87,2.64,'casement'),(2.09,UPPER+.12,1.87,2.51,'casement')]
    facade(b,'Pavilion_South','y',-1,UF,UL,UR,UPPER,6.83,upperholes,walnut)
    facade(b,'Pavilion_North','y',1,UB,UL,UR,UPPER,6.83,[(x,UPPER+.60,2.26,1.77,'casement') for x in (-5.02,-1.46,2.05)],walnut)
    for x,sign in ((UL,-1),(UR,1)):
        facade(b,'Pavilion_Side'+str(sign),'x',sign,x,UF,UB,UPPER,6.83,[(4.88,UPPER+.56,1.03,1.83,'casement')],walnut)
    for a,d in [(UL+.07,-4.0),(.14,UR-.07)]:
        count=round((d-a)/(.15 if not b.far else .23))
        for i in range(count):
            xx=a+(i+.5)*(d-a)/count
            b.box('Pavilion_Oak_fins',(xx,UF-.17,(UPPER+6.83)/2),(.061,.178,6.83-UPPER-.08),oak_fins)
    for x in (UL,UR):
        for i in range(32 if not b.far else 19):
            y=UF+.09+i*(UB-UF-.18)/(31 if not b.far else 18)
            if 4.27<y<5.51:continue
            b.box('Pavilion_Side_fins',(x+(-.16 if x==UL else .16),y,5.24),(.17,.063,3.12),oak_fins)
    # The soil and roof membranes lie outside the stairwell opening.
    for a,d,lo,hi in [(L-.1,R+.1,2.97,B+.08),(L-.1,R+.1,F-.08,1.79),(L-.1,-2.01,1.79,2.97),(2.03,R+.1,1.79,2.97),(EL-.09,R+.1,EF-.09,F-.08)]:
        b.box('Roof_Intermediate_slab',((a+d)/2,(lo+hi)/2,3.48),(d-a,hi-lo,.19),ivory)
    # Flat perimeter roofs cover the one-storey wings around the recessed pavilion.
    for name,a,d,lo,hi in [('Roof_South',L-.22,EL+.02,F-1.58,UF-.15),
            ('Roof_East',UR+.16,R+.21,UF-.15,B+.20),('Roof_West',L-.22,UL-.16,UF-.15,B+.20),
            ('Roof_Rear',UL-.16,UR+.16,UB+.13,B+.20),('Roof_SouthEast',EL+.02,R+.21,EF-.23,UF-.15)]:
        coping(b,name,a,d,lo,hi,3.60,False)
    edge=[(L-.22,F-1.58),(EL+.02,F-1.58),(EL+.02,EF-.23),(R+.21,EF-.23),(R+.21,B+.20),(L-.22,B+.20)]
    for i,(x,y) in enumerate(edge):
        xx,yy=edge[(i+1)%len(edge)]
        for top,w,h,m in [(3.711,.135,.326,flash),(3.887,.183,.039,zinc)]:
            b.box('Roof_Perimeter_coping',((x+xx)/2,(y+yy)/2,top),(abs(xx-x)+w,abs(yy-y)+w,h),m)
    pavilion_roof(b)
    b.box('Shell_Soffit',((L+EL)/2,F-.79,3.499),(EL-L,1.57,.09),teak)
    b.box('Shell_End_pier',(L,F-.74,1.90),(.29,1.55,3.25),stone)
    for x in (-7.70,-5.25,-2.80,-.35,2.10,4.51):
        b.rod('Shell_Downlight_rims',(x,F-.83,3.437),(x,F-.83,3.467),.075,bronze,12)
        b.rod('Shell_Downlights',(x,F-.83,3.432),(x,F-.83,3.442),.052,light,12)
    for x,y,z in [(L-.105,F-.97,3.80),(R+.12,EF+.35,3.81),(R+.12,B-.42,3.80)]:
        b.rod('Shell_Downpipes',(x,y,.19),(x,y,z),.063,flash,10)
        for zz in (.66,2.35,3.39):b.rod('Shell_Pipe_clips',(x,y,zz),(x,y,zz+.052),.077,bronze,10)

def rounded(b,n,x,y,z,dx,dy,dz,r,m):
    # Three bevel rings leave cushions, bedsides and upholstery soft at game scale.
    r=min(r,dx*.46,dy*.46,dz*.85)
    rings=[];segments=3 if b.near and max(dx,dy)>1.35 else 2 if not b.far else 1
    for inset,zz in [(r*.33,z-dz/2),(0,z-dz/2+min(dz*.24,r*.5)),(0,z+dz/2-min(dz*.22,r*.52)),(r*.29,z+dz/2)]:
        pts=[]
        for cx,cy,ang in [(dx/2-r,dy/2-r,0),(-dx/2+r,dy/2-r,90),(-dx/2+r,-dy/2+r,180),(dx/2-r,-dy/2+r,270)]:
            for i in range(segments+1):
                a=math.radians(ang+90*i/segments)
                pts.append((x+cx+(r-inset)*math.cos(a),y+cy+(r-inset)*math.sin(a),zz))
        rings.append(pts)
    k=len(rings[0]);faces=[tuple(reversed(range(k))),tuple(range(3*k,4*k))]
    for j in range(3):
        for i in range(k):faces.append((j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i))
    b.mesh(n,sum(rings,[]),faces,m)

def rect(b,n,a,d,lo,hi,z,h,m):
    b.box(n,((a+d)/2,(lo+hi)/2,z+h/2),(d-a,hi-lo,h),m)

def table(b,n,x,y,z,w,d,h,top,leg):
    rounded(b,n,x,y,z+h-.047,w,d,.095,.075,top)
    for i in [-1,1]:
        for j in [-1,1]:
            b.box(n,(x+i*(w*.5-.11),y+j*(d*.5-.11),z+(h-.094)/2),(.071,.071,h-.094),leg)

def chair(b,p,x,y,z,side):
    table(b,p,x,y,z,.46,.46,.455,teak,walnut)
    rounded(b,p,x,y,z+.482,.455,.445,.077,.053,linen)
    rounded(b,p,x,y+side*.203,z+.70,.48,.07,.40,.052,teak)
    rounded(b,p,x,y+side*.162,z+.72,.448,.052,.29,.04,linen)

def sofa(b,n,x,y,z,w,orient='x',outdoor=False):
    def part(a,c,zz,ww,dd,hh,r,m):
        if orient=='x':rounded(b,n,x+a,y+c,z+zz,ww,dd,hh,r,m)
        else:rounded(b,n,x-c,y+a,z+zz,dd,ww,hh,r,m)
    skin=rattan if outdoor else rug
    part(0,0,.176,w-.17,.87,.215,.075,walnut)
    part(0,0,.34,w,1.0,.28,.083,skin)
    part(0,.425,.649,w,.175,.70,.096,skin)
    for sg in [-1,1]:part(sg*(w/2-.104),-.015,.518,.225,.96,.47,.099,skin)
    count=3 if w>2.8 else 2
    span=(w-.43)/count
    for i in range(count):
        a=-(w-.43)/2+(i+.5)*span
        part(a,-.10,.525,span-.021,.72,.205,.09,linen)
        part(a,.245,.78,span-.019,.19,.48,.077,linen)
    for k,sg in enumerate((-1,1)):
        part(sg*(w*.5-.42),.042,.767,.392,.183,.376,.087,textiles[0 if outdoor else k+2])
    if outdoor and b.near:
        for i in range(20):
            yy=-.447+i*.046
            for sg in (-1,1):b.box(n,(x+sg*(w/2-.01),y+yy,z+.518),(.027,.018,.34),walnut)

def pot(b,n,x,y,z,r,h):
    for h0,h1,r0,r1 in ((0,.18,.60,.85),(.18,.60,.85,1),(.60,.97,1,.83),(.97,1,.83,.84)):
        b.rod(n,(x,y,z+h*h0),(x,y,z+h*h1),r*r0,trav,18,r*r1)
    b.rod(n,(x,y,z+h),(x,y,z+h+.006),r*.73,earth,18)

def leaves_at(b,n,x,y,z,rad,hh,rand,mats,count):
    for i in range(count):
        a=rand.random()*tau;c,s=math.cos(a),math.sin(a);r=rad*rand.uniform(.5,1)
        w=r*rand.uniform(.105,.28);h=hh*rand.uniform(.38,1.18)
        pts=[(x,y,z),(x+c*r*.46-s*w,y+s*r*.46+c*w,z+h*.62),
             (x+c*r*.59,y+s*r*.59,z+h*.84),(x+c*r,y+s*r,z+h*.69),
             (x+c*r*.46+s*w,y+s*r*.46-c*w,z+h*.62)]
        b.mesh(n,pts,[(0,1,2),(1,3,2),(2,3,4),(0,2,4)],rand.choice(mats))

def plant(b,n,x,y,z,r,h,rand,bloom=False):
    count=9 if b.near else 5 if not b.far else 3
    for j in range(count):
        a=j*2.40;offset=r*math.sqrt((j+.25)/count)*.69
        dx=math.cos(a)*offset;dy=math.sin(a)*offset;rise=h*rand.uniform(.24,.65)
        tip=(x+dx,y+dy,z+rise)
        b.rod(n,(x,y,z),tip,.009 if r<.4 else .014,bark,5)
        leaves_at(b,n,*tip,r*.52,h*.44,rand,leaves,7 if b.near else 4)
        if bloom and not b.far:
            for i in range(3 if b.near else 2):
                px=tip[0]+rand.uniform(-.08,.08);py=tip[1]+rand.uniform(-.08,.08);pz=tip[2]+h*.30
                b.mesh(n,[tip,(tip[0]+.009,tip[1],tip[2]),(px+.006,py,pz),(px-.006,py,pz)],[(0,1,2,3)],leaves[0])
                petals=[(px,py,pz-.006)]
                for petal in range(8):
                    arc=tau*petal/8
                    radius=.060 if petal%2==0 else .027
                    petals.append((px+radius*math.cos(arc),py+radius*math.sin(arc),pz+radius*.38))
                b.mesh(n,petals,[(0,1+k,1+(k+1)%8) for k in range(8)],flowers[j%3 if j%6==0 else 0])

def tuft(b,x,y,z,r,h,rand):
    for i in range(18 if b.near else 7):
        a=rand.random()*tau;co,si=math.cos(a),math.sin(a);rr=r*rand.uniform(.38,1.1);rise=h*rand.uniform(.45,1.15)
        w=.012+rr*.044;xx=x+rr*.33*co;yy=y+rr*.33*si
        b.mesh('Court_Grasses',[(x-w*si,y+w*co,z),(x+w*si,y-w*co,z),(xx+w*si,yy-w*co,z+rise*.86),(xx-w*si,yy+w*co,z+rise*.86),(x+rr*co,y+rr*si,z+rise*.70)],[(0,1,2,3),(3,2,4)],rand.choice(leaves))

def japanese_maple(b,x,y,z,rand):
    # Branch junctions carry tiered sprays of individually lobed leaves.
    def taper(n,a,d,w1,w2):b.rod(n,a,d,w1,bark,9,w2)
    stem=(x-.07,y+.10,z+1.42)
    taper('Court_Maple_trunk',(x,y,z),stem,.125,.086)
    arms=11 if not b.far else 7
    for i in range(arms):
        a=i*2.399;reach=rand.uniform(.74,1.28);co,si=math.cos(a),math.sin(a)
        root=(stem[0],stem[1],stem[2]-.38+i*.037)
        joint=(x+co*reach*.48,y+si*reach*.48,z+1.81+i*.10)
        end=(x+co*reach,y+si*reach,z+2.00+i*.122)
        taper('Court_Maple_limbs',root,joint,.060,.038);taper('Court_Maple_limbs',joint,end,.039,.016)
        for j in range(6 if b.near else 3):
            angle=a+j*1.82;rr=rand.uniform(.31,.62)
            tip=(end[0]+math.cos(angle)*rr,end[1]+math.sin(angle)*rr,end[2]+rand.uniform(.12,.49))
            taper('Court_Maple_twigs',end,tip,.014,.004)
            for k in range(18 if b.near else 8 if not b.far else 4):
                rad=math.sqrt(rand.random())*.43;theta=rand.random()*tau
                xx=tip[0]+math.cos(theta)*rad;yy=tip[1]+math.sin(theta)*rad;zz=tip[2]+.16*(1-rad/.43)+rand.uniform(-.07,.08)
                yaw=rand.random()*tau;length=rand.uniform(.077,.135);points=[(xx,yy,zz)]
                for m in range(9):
                    phi=yaw+math.radians(-122+244*m/8);dist=length*(1.0 if m%2==0 else .39)
                    points.append((xx+math.cos(phi)*dist,yy+math.sin(phi)*dist,zz+.045*math.cos(phi-yaw)-.17*dist))
                b.mesh('Court_Maple_leaves',points,[(0,m,m+1) for m in range(1,9)],rand.choice(maple))

def landscape(b):
    rand=random.Random(9104)
    rect(b,'Court_Base',-9.91,9.91,-7.91,7.91,0,.137,grit)
    rect(b,'Court_South_bed',-9.8,9.8,-7.79,-6.66,.139,.025,moss)
    # Terrace pavers are flush to the sliding door threshold.
    for i in range(13):
        for j in range(6):
            xx=-8.65+(i+.5)*.985;yy=-6.51+(j+.5)*.855
            if .00<xx<2.10 and j<3:continue
            b.box('Court_Limestone_flags',(xx,yy,.204),(.975,.846,.144),trav)
    for x1,x2,y1,y2 in [(4.16,9.79,-7.61,-3.91),(-9.68,-8.76,-6.59,6.81),(-8.72,.16,-7.64,-6.52)]:
        rect(b,'Court_Planting',x1,x2,y1,y2,.137,.055,moss)
    # A line of single stepping slabs leads from the front boundary to the right slider.
    for i in range(5):
        b.box('Court_Stepping_stones',(1.09,-7.50+i*.73,.20),(1.72,.62,.123),trav)
    for n,(x,y,r,h) in enumerate([(-7.98,-2.37,.44,.77),(-7.95,-4.62,.38,.62),(.80,-1.99,.39,.61)]):
        pot(b,'Court_Stone_urns',x,y,.276,r,h)
        plant(b,'Court_Olives',x,y,.276+h,r*1.65,h*1.43,rand)
    rect(b,'Court_Woven_rug',-7.44,-2.45,-6.04,-3.10,.278,.029,rug)
    sofa(b,'Court_Woven_settee',-6.71,-4.27,.314,2.60,'x',True)
    offset=math.radians(38)
    verts=b.parts['Court_Woven_settee'][0]
    for i,(x,y,z) in enumerate(verts):
        dx,dy=x+6.71,y+4.27
        verts[i]=(-6.71+dx*math.cos(offset)-dy*math.sin(offset),-4.27+dx*math.sin(offset)+dy*math.cos(offset),z)
    table(b,'Court_Teak_coffee_table',-4.92,-5.11,.314,1.61,.91,.39,teak,teak)
    pot(b,'Court_Table_bowl',-4.92,-5.10,.708,.17,.088);leaves_at(b,'Court_Table_plant',-4.92,-5.10,.79,.20,.16,rand,leaves,12)
    rect(b,'Court_Bench_base',7.22,7.89,-7.12,-4.03,.19,.43,dark)
    for k in range(7):
        b.box('Court_Bench_slats',(7.25+k*.096,-5.58,.662),(.082,3.08,.083),teak)
    b.box('Court_Bench_back',(7.94,-5.58,.765),(.19,3.30,.75),stone)
    for yy in (-6.49,-4.64):
        rounded(b,'Court_Bench_cushions',7.75,yy,.90,.22,.48,.42,.063,linen)
    for yy in (-7.25,-3.92):
        b.box('Court_Light_pier',(7.59,yy,.59),(.88,.30,.85),trav)
        b.box('Court_Light_reveal',(7.59,yy-.156,.57),(.23,.025,.41),bronze)
        b.box('Court_Light_diffuser',(7.59,yy-.174,.56),(.132,.018,.28),light)
    japanese_maple(b,5.89,-5.76,.191,rand)
    for x,y,r,h in [(4.5,-4.04,.56,.65),(7.38,-4.51,.67,.67),(8.97,-4.25,.69,.87),
                      (4.53,-6.94,.49,.50),(-8.87,-6.91,.57,.66),(-8.80,-3.49,.56,.66),
                      (-1.64,-7.22,.51,.50),(.21,-7.31,.42,.56),(8.90,-7.25,.53,.45),
                      (9.46,3.9,.34,.71),(-9.37,5.61,.33,.74),(4.75,-6.63,.44,.44)]:
        plant(b,'Court_Flowering_borders',x,y,.19,r,h,rand,True)
    for i in range(142 if b.near else 38 if not b.far else 16):
        if i%3==0:x,y=rand.uniform(4.34,9.23),rand.uniform(-5.81,-4.17)
        else:x,y=rand.uniform(-9.18,-.04),rand.uniform(-7.50,-6.75)
        tuft(b,x,y,.18,rand.uniform(.17,.34),rand.uniform(.25,.58),rand)
    for k in range(32 if b.near else 9):
        xx=rand.uniform(4.44,6.96) if k%2 else rand.uniform(-9.15,-.04)
        yy=rand.uniform(-6.83,-4.01) if k%2 else rand.uniform(-7.52,-6.75)
        plant(b,'Court_Underplanting',xx,yy,.19,rand.uniform(.21,.34),rand.uniform(.20,.37),rand,k%3==0)
    for i in range(46 if b.near else 12):
        x=rand.uniform(4.36,8.7);y=rand.uniform(-6.04,-4.05)
        leaves_at(b,'Court_Ferns',x,y,.20,rand.uniform(.16,.28),rand.uniform(.17,.33),rand,leaves,6)

def partition(b,n,side,t,a,d,z,opening=None):
    spans=[(a,d)] if opening is None else [(a,opening-.49),(opening+.49,d)]
    for u,v in spans:
        if v<=u:continue
        panel(b,n+'_Cut',side,t,(u+v)/2,z+.28,v-u,.56,.09,ivory)
        panel(b,n+'_Above',side,t,(u+v)/2,z+1.68,v-u,2.24,.09,ivory)
        panel(b,n+'_Cut',side,t,(u+v)/2,z+.054,v-u,.108,.105,walnut)
    if opening is not None:
        panel(b,n+'_Above',side,t,opening,z+2.50,.98,.60,.09,ivory)
        # A pocket door remains visible at the jamb without taking floor space.
        panel(b,n+'_Above',side,t,opening-.458,z+1.06,.065,2.12,.054,walnut)

def bedrooms(b,g):
    z=UPPER if g else GROUND;p='Upper' if g else 'Ground'
    xlist=[UL,-3.30,.28,UR] if g else [L,-4.90,-.87,3.15,7.02]
    back=UB if g else B;front=3.94 if g else 4.09
    for i,(a,d) in enumerate(zip(xlist,xlist[1:])):
        name=p+'_Twin_'+str(i+1)
        if i:partition(b,name,'x',a,front,back-.09,z)
        partition(b,name,'y',front,a+.04,d-.04,z,(a+d)/2)
        y=back-1.29
        for j,x in enumerate((a+.85,d-.85)):bed(b,p,i*2+j+1,x,y,z,i)
        rounded(b,name+'_Nightstand',(a+d)/2,y+.67,z+.265,.47,.46,.51,.041,walnut)
        b.rod(name+'_Pendant',((a+d)/2,y+.67,z+.52),((a+d)/2,y+.67,z+.86),.017,brass)
        b.rod(name+'_Shade',((a+d)/2,y+.67,z+.78),((a+d)/2,y+.67,z+.99),.126,linen,16,.101)
    if not g:
        partition(b,'Ground_Suite','x',1.77,F+.13,.84,z)
        partition(b,'Ground_Suite','y',.84,1.77,6.86,z,4.01)
        bed(b,p,9,3.20,-.255,z,3)
        sofa(b,'Ground_Suite_settee',7.10,-.04,z,1.70)
        table(b,'Ground_Suite_console',8.61,-1.35,z,.40,1.45,.76,teak,bronze)
        rounded(b,'Ground_Suite_ottoman',6.14,-2.72,z+.24,.74,.61,.43,.12,rug)

def bed(b,p,idx,x,y,z,shade):
    n=p+'_Bed_'+str(idx);h=z+.49
    rounded(b,n,x,y,z+.23,1.19,2.12,.29,.08,walnut)
    rounded(b,p+'_Mattress_'+str(idx),x,y,h,1.15,2.07,.243,.09,linen)
    rounded(b,n,x,y+.987,z+.58,1.24,.15,1.00,.11,rattan)
    rounded(b,n,x,y-.16,h+.143,1.162,1.67,.122,.073,linen)
    rounded(b,n,x,y+.733,h+.213,.86,.38,.159,.115,linen)
    rounded(b,n,x,y-.69,h+.217,1.17,.40,.047,.043,textiles[shade%4])
    for off in (-.14,.14):b.box(n,(x,y-.69+off,h+.243),(1.15,.021,.009),teak)

def basin(b,n,x,y,z,rx,ry,height,m=cer):
    rings=[(.43,.42,0),(.63,.61,.27),(.97,.97,.83),(1,1,.98),(.86,.80,1),(.75,.68,.85),(.19,.15,.37),(.008,.008,.37)]
    for (a,d,h),(aa,dd,hh) in zip(rings,rings[1:]):
        vs=[(x+rx*k*math.cos(i*tau/24),y+ry*j*math.sin(i*tau/24),z+height*v) for k,j,v in [(a,d,h),(aa,dd,hh)] for i in range(24)]
        b.mesh(n,vs,[(i,(i+1)%24,(i+1)%24+24,i+24) for i in range(24)],m if hh>.38 or h<.38 else water)

def bathroom(b,p,x,y,w,d,z,entry_side):
    n=p+'_Bath_'+str(round(y))
    # Rear wall is the wet wall. A clear door connects each room to the hall or suite.
    partition(b,n,'x',x,y,y+d,z,(y+.65) if entry_side=='left' else None)
    if entry_side=='right':partition(b,n,'x',x+w,y,y+d,z,y+.79)
    partition(b,n,'y',y,x,x+w,z,(x+w*.56) if entry_side=='south' else None)
    rect(b,n+'_Tile',x+.06,x+w-.06,y+.06,y+d-.06,z+.003,.03,trav)
    if p=='Upper' or y<2:
        partition(b,n,'y',y+d,x,x+w,z)
    wall_y=y+d-.12
    b.box(n+'_Wet_wall',(x+w/2,wall_y,z+.68),(w-.12,.084,1.31),trav)
    sx,sy=x+.50,wall_y-.42
    rect(b,n+'_Shower',sx-.40,sx+.40,sy-.39,sy+.36,z+.036,.065,cer)
    b.box(n+'_Shower_screen',(sx+.40,sy+.03,z+1.01),(.021,.69,1.87),glass)
    b.rod(n+'_Rail',(sx,wall_y-.068,z+.83),(sx,wall_y-.068,z+2.08),.021,brass)
    b.rod(n+'_Arm',(sx,wall_y-.068,z+2.08),(sx,sy,z+2.08),.021,brass)
    b.rod(n+'_Rose',(sx,sy,z+2.049),(sx,sy,z+2.081),.126,brass,14)
    tx,ty=x+w-.47,wall_y-.43
    basin(b,n+'_WC',tx,ty,z+.045,.237,.315,.422)
    rounded(b,n+'_WC_cistern',tx,wall_y-.118,z+.56,.442,.179,.68,.041,cer)
    b.box(n+'_Flush',(tx,wall_y-.21,z+.78),(.088,.018,.046),brass)
    vx,vy=x+w-.38,y+.63
    if entry_side=='right':vx=x+.40
    rounded(b,n+'_Vanity',vx,vy,z+.45,.58,.65,.69,.08,walnut)
    basin(b,n+'_Basin',vx,vy,z+.792,.303,.277,.158)
    b.rod(n+'_Tap',(vx+.17,vy+.17,z+.84),(vx+.17,vy+.17,z+1.117),.018,brass)
    b.rod(n+'_Tap',(vx+.17,vy+.17,z+1.12),(vx+.06,vy+.08,z+1.12),.018,brass)
    b.box(n+'_Mirror',(vx+.282 if entry_side!='right' else vx-.282,vy,z+1.52),(.025,.52,.65),mirror)
    for i in range(2):
        xx=x+w-.24-i*.071
        b.rod(n+'_Water_lines',(xx,wall_y-.07,z+.04),(xx,wall_y-.07,z+.80),.015,brass,8)
    b.rod(n+'_Waste',(tx,ty+.16,z+.18),(tx,wall_y+.14,z+.15),.053,bronze,10)

def stairs(b):
    a,d=-2.01,2.03;lo,hi=1.79,2.97;steps=19;rise=(UPPER-GROUND)/steps
    for i in range(steps):
        x=a+(i+.5)*(d-a)/steps;z=GROUND+(i+1)*rise
        b.box('Stair_Tread',(x,(lo+hi)/2,z-.036),((d-a)/steps+.018,hi-lo-.055,.072),teak)
        b.box('Stair_Riser',(x-(d-a)/steps/2,(lo+hi)/2,z-rise/2),(.034,hi-lo-.08,rise),walnut)
    for y in (lo+.042,hi-.042):
        b.rod('Stair_Stringer',(a,y,GROUND+.07),(d,y,UPPER-.068),.083,bronze,4)
        b.rod('Stair_Handrail',(a,y,GROUND+1.13),(d,y,UPPER+1.00),.036,teak,8)
        for i in range(11):
            u=i/10;z=GROUND+.12+(UPPER-GROUND-.12)*u;x=a+(d-a)*u
            b.rod('Stair_Baluster',(x,y,z),(x,y,z+.99),.020,bronze,8)
        # The upper hall is guarded along the opening, with the landing open at the east end.
        b.box('Upper_Guard',(0.01,y,UPPER+1.01),(d-a,.053,.052),teak)
        for i in range(5):
            x=a+(d-a)*i/4
            b.box('Upper_Guard',(x,y,UPPER+.51),(.041,.041,1.02),bronze)
            if i<4:b.box('Upper_Guard_glass',(x+(d-a)/8,y,UPPER+.52),((d-a)/4-.052,.018,.90),glass)
    b.box('Upper_Guard',(a,(lo+hi)/2,UPPER+1.01),(.053,hi-lo,.052),teak)
    b.box('Upper_Guard_glass',(a,(lo+hi)/2,UPPER+.52),(.020,hi-lo-.05,.90),glass)

def floor_slab(b,n,a,d,lo,hi,z):
    rect(b,n+'_Structure',a,d,lo,hi,z-.154,.138,ivory)
    for row in range(max(1,round((hi-lo)/.247))):
        rows=max(1,round((hi-lo)/.247));strip=(hi-lo)/rows;yy=lo+row*strip
        rect(b,n+'_Oak_floor',a,d,yy,yy+strip-.003,z-.016,.016,teak)

def cabinetry(b,n,x,y,z,w,d,h):
    rounded(b,n,x,y,z+h/2,w,d,h,.042,walnut)
    count=max(1,round(w/.56))
    for i in range(count):
        xx=x-w/2+(i+.5)*w/count
        b.box(n,(xx,y-d/2-.014,z+h*.51),(w/count-.017,.027,h-.10),teak)
        b.box(n,(xx,y-d/2-.037,z+h*.79),(w/count*.52,.027,.023),bronze)

def shelves(b,n,x,y,z,w):
    b.box(n,(x,y,z+1.05),(w,.19,2.05),walnut)
    rand=random.Random(48)
    for row in range(4):
        zz=z+.13+row*.46
        b.box(n,(x,y-.11,zz),(w,.35,.047),teak)
        for i in range(round(w/.145)):
            xx=x-w/2+.09+i*.145;h=rand.uniform(.19,.34)
            b.box(n,(xx,y-.18,zz+.025+h/2),(.095,.17,h),rand.choice(textiles+[linen,walnut]))

def living(b):
    z=GROUND
    rect(b,'Ground_Lounge_rug',-8.34,-3.46,-.99,1.65,z+.003,.026,rug)
    sofa(b,'Ground_Lounge_sofa',-6.09,1.65,z+.03,3.72)
    rounded(b,'Ground_Lounge_chaise',-7.35,.74,z+.297,1.08,1.44,.41,.11,linen)
    table(b,'Ground_Lounge_coffee',-5.68,-.16,z+.03,1.63,.71,.39,walnut,bronze)
    b.box('Ground_Art_Frame',(-5.80,2.96,z+1.82),(1.45,.068,.93),brass)
    b.box('Ground_Art_Canvas',(-5.80,2.912,z+1.82),(1.35,.035,.84),textiles[3])
    # Solid backing for lounge art. The hall passes behind it to the bedrooms.
    wall='Ground_Lounge_gallery';partition(b,wall,'y',3.03,L,-3.61,z)
    for x in (-8.15,-3.95):
        table(b,'Ground_Side_tables',x,1.61,z,.53,.53,.56,walnut,bronze)
        b.rod('Ground_Table_lamps',(x,1.61,z+.56),(x,1.61,z+1.00),.024,brass)
        b.rod('Ground_Table_lamps',(x,1.61,z+.93),(x,1.61,z+1.17),.167,light,14,.119)
    table(b,'Ground_Dining_table',-1.94,-.12,z,4.09,.98,.755,trav,walnut)
    for i in range(7):
        x=-3.65+i*.568
        for sg in (-1,1):
            chair(b,'Ground_Dining_chairs',x,-.12+sg*.806,z,sg)
            b.rod('Ground_Dining_settings',(x,-.12+sg*.277,z+.756),(x,-.12+sg*.277,z+.778),.102,cer,14)
    chair(b,'Ground_End_chair',.445,-.12,z,1)
    b.rod('Ground_Dining_settings',(-.06,-.12,z+.756),(-.06,-.12,z+.778),.102,cer,14)
    cabinetry(b,'Ground_Kitchen_fronts',4.52,2.47,z,3.47,.70,.85)
    rect(b,'Ground_Kitchen_counter',2.74,4.46,2.08,2.86,z+.85,.085,trav)
    rect(b,'Ground_Kitchen_counter',5.42,6.31,2.08,2.86,z+.85,.085,trav)
    sx,sy=4.94,2.47
    b.box('Ground_Kitchen_sink',(sx,sy,z+.859),(.96,.78,.041),bronze)
    for sg in (-1,1):
        b.box('Ground_Kitchen_sink',(sx+sg*.468,sy,z+.90),(.026,.77,.082),bronze)
        b.box('Ground_Kitchen_sink',(sx,sy+sg*.378,z+.90),(.94,.025,.082),bronze)
    b.rod('Ground_Kitchen_tap',(sx,sy+.30,z+.93),(sx,sy+.30,z+1.23),.022,brass)
    b.rod('Ground_Kitchen_tap',(sx,sy+.30,z+1.23),(sx,sy+.09,z+1.23),.022,brass)
    rounded(b,'Ground_Induction',3.49,sy,z+.945,.76,.58,.022,.03,bronze)
    for i in (-1,1):
        for j in (-1,1):b.rod('Ground_Hobs',(3.49+i*.181,sy+j*.134,z+.955),(3.49+i*.181,sy+j*.134,z+.962),.105,dark,16)
    cabinetry(b,'Ground_Fridge',6.39,2.36,z,.62,.89,2.18)
    shelves(b,'Ground_Pantry',4.96,2.92,z+.93,2.35)
    for x in (3.03,3.94,4.92):
        b.rod('Ground_Pendants',(x,2.38,2.80),(x,2.38,3.42),.009,bronze,6)
        b.rod('Ground_Pendants',(x,2.38,2.64),(x,2.38,2.81),.108,brass,14,.038)
        b.rod('Ground_Pendants',(x,2.38,2.634),(x,2.38,2.646),.081,light,12)

def interiors(b):
    if not b.near:return
    floor_slab(b,'Ground',L+.11,R-.11,F+.12,B-.12,GROUND)
    floor_slab(b,'Ground',EL+.12,R-.11,EF+.12,F+.12,GROUND)
    for a,d,lo,hi in [(UL+.11,UR-.11,2.97,UB-.12),(UL+.11,UR-.11,UF+.10,1.79),(UL+.11,-2.01,1.79,2.97),(2.03,UR-.11,1.79,2.97)]:
        floor_slab(b,'Upper',a,d,lo,hi,UPPER)
    stairs(b);bedrooms(b,0);bedrooms(b,1);living(b)
    bathroom(b,'Ground',7.02,4.09,1.91,3.13,GROUND,'south')
    bathroom(b,'Ground',6.86,.84,2.06,2.27,GROUND,'south')
    bathroom(b,'Upper',UL+.12,UF+.12,2.17,1.92,UPPER,'right')
    table(b,'Upper_Desk',-3.34,1.91,UPPER,1.76,.70,.76,walnut,bronze)
    chair(b,'Upper_Desk_chair',-3.26,2.56,UPPER,1)
    shelves(b,'Upper_Study_shelves',-3.38,2.98,UPPER,1.88)
    plant(b,'Upper_Indoor_plant',2.99,1.50,UPPER+.38,.269,.77,random.Random(98))
    pot(b,'Upper_Indoor_urn',2.99,1.50,UPPER,.219,.38)
    for prefix,z,x,y in [('Ground',GROUND,7.36,2.71),('Upper',UPPER,-6.26,2.89)]:
        for i in range(2):
            b.rod(prefix+'_Pipe_risers',(x+.075*i,y,z-.14),(x+.075*i,y,z+1.09),.014,brass,8)

def services(b):
    x=-7.0
    b.box('Service_Meter_recess',(x,B+.105,1.23),(1.80,.221,1.06),bronze)
    for i in (-1,1):
        b.box('Service_Meter_doors',(x+i*.43,B+.23,1.23),(.83,.038,1.00),flash)
        b.box('Service_Cabinet_pulls',(x+i*.10,B+.262,1.28),(.026,.038,.17),brass)
    for idx,m in enumerate((textiles[2],textiles[1],brass)):
        xx=x+(idx-1)*.6
        b.rod('Service_Pipe_stubs',(xx,B+.1,.65),(xx,7.999,.65),.051,bronze,10)
        b.rod('Service_ID_bands',(xx,7.87,.65),(xx,7.94,.65),.061,m,10)
    b.box('Service_Drain_cover',(8.1,7.69,.146),(.462,.42,.026),dark)
    for k in range(7):b.box('Service_Drain_slots',(7.96+k*.045,7.69,.164),(.017,.29,.012),bronze)

def combine(collection,lod):
    bpy.ops.object.select_all(action='DESELECT')
    for original in collection.objects:
        copy=original.copy();copy.data=original.data.copy()
        scene.collection.objects.link(copy);copy.select_set(True)
    bpy.context.view_layer.objects.active=copy;bpy.ops.object.join()
    copy.name='HousingG5_'+lod;copy.data.calc_loop_triangles()
    return copy

collections=[];exports=[];report={}
for lod in ('near','medium','far'):
    b=HousingMesh(lod,'Courtyard_residence',uv)
    structure(b);services(b);landscape(b);interiors(b);b.finish()
    ob=combine(b.col,lod);vs=[v.co for v in ob.data.vertices]
    bounds=[[round(fn(v[i] for v in vs),4) for i in range(3)] for fn in (min,max)]
    assert all(v>=limit for v,limit in zip(bounds[0],(-10,-8,0))) and all(v<=limit for v,limit in zip(bounds[1],(10,8,8.6))),bounds
    report[lod]=dict(triangles=len(ob.data.loop_triangles),bounds=bounds,parts=len(b.col.objects))
    collections.append(b.col);exports.append(ob)
beds=[sum(o.name.startswith(prefix+'_Mattress_') for o in collections[0].objects) for prefix in ('Ground','Upper')]
assert beds==[9,6],beds
assert report['near']['triangles']>report['medium']['triangles']>report['far']['triangles']
bpy.ops.object.select_all(action='DESELECT')
for ob in exports:ob.select_set(True)
bpy.context.view_layer.objects.active=exports[0]
bpy.ops.export_scene.gltf(filepath=str(out/'housing_g5.glb'),export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
for ob in exports:bpy.data.objects.remove(ob,do_unlink=True)
for col in collections[1:]:col.hide_render=True;col.hide_viewport=True
metrics=dict(plot_m=PLOT,bedrooms=8,sleep_capacity=sum(beds),beds_per_floor=beds,bathrooms=3,dining_places=15,lods=report)
(out/'housing_g5_metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')

def aim(ob,pt):ob.rotation_euler=(Vector(pt)-ob.location).to_track_quat('-Z','Y').to_euler()
scene.world=bpy.data.worlds.new('Courtyard daylight');scene.world.use_nodes=True
sky=scene.world.node_tree.nodes.get('Background');sky.inputs[0].default_value=(.83,.82,.80,1);sky.inputs[1].default_value=.59
for loc,energy,size in [((-5,-13,15),2350,8),((8,-2,11),1500,7),((2,9,13),1300,8)]:
    bpy.ops.object.light_add(type='AREA',location=loc);ob=bpy.context.object;ob.data.energy=energy;ob.data.shape='DISK';ob.data.size=size;aim(ob,(0,0,2))
bpy.ops.object.light_add(type='SUN',location=(-6,-9,12));sun=bpy.context.object;sun.data.energy=1.36;sun.data.angle=.20;aim(sun,(0,0,0))
for x,y,z,power in [(-6.05,.19,2.58,88),(-3.25,1.84,5.06,72),(3.3,.18,2.21,72),(3.63,1.39,2.76,52)]:
    bpy.ops.object.light_add(type='POINT',location=(x,y,z))
    ob=bpy.context.object;ob.name='Interior_practical';ob.data.energy=power;ob.data.color=(1.0,.78,.50);ob.data.shadow_soft_size=.59
bpy.ops.mesh.primitive_plane_add(size=260,location=(0,0,-.01))
bpy.context.object.data.materials.append(mat('Studio_floor',(.637,.608,.576)))
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1600;scene.render.resolution_y=1120;scene.render.resolution_percentage=100
def pose(loc,target,scale):
    cam.location=loc;aim(cam,target);cam.data.ortho_scale=scale
def render(name,loc,target,scale):
    pose(loc,target,scale);scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
hero=((-10.8,-28.5,11.8),(-.14,-.18,2.78),24.7)
pose(*hero);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'housing_g5.blend'),compress=True)
render('overview',*hero)
render('courtyard',(-6.64,-18.76,6.05),(-.31,-3.54,1.65),17.95)
render('reverse',(12.50,23.40,12.35),(.14,.39,2.67),25.45)
render('solar-roof',(14.3,-20.8,18.4),(-1.3,3.6,7.05),16.7)
for floor in ('Ground','Upper'):
    for ob in collections[0].objects:
        ob.hide_render=not ob.name.startswith((floor+'_','Stair_')) or '_Above' in ob.name

    if floor=='Ground':render('ground-floor',(-2.3,-7.0,18.4),(.03,2.14,1.53),20.95)
    else:render('upper-floor',(-.75,-.13,22.6),(-1.42,4.05,4.28),13.45)
print('LUXURY_HOUSING_COMPLETE',metrics,flush=True)
