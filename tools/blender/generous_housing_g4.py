"""Build the TL4 concrete-block and composite-clad Generous Housing review asset."""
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
L,R,F,B=-7.00,6.60,-2.23,5.40
C=(F+B)/2
FLOOR=(.35,3.13)
EAVE,RIDGE=5.98,7.23
PLOT=(18,12)
TAU=math.tau
uv_scales={}
rng=np.random.default_rng(4421)

def finish(name,rgb,rough=.78,metal=0,alpha=1):
    material=bpy.data.materials.new(name)
    material.use_nodes=True
    rgba=tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in rgb)+(alpha,)
    material.diffuse_color=rgba
    shader=material.node_tree.nodes.get('Principled BSDF')
    for key,val in [('Base Color',rgba),('Roughness',rough),('Metallic',metal),('Alpha',alpha)]:
        shader.inputs[key].default_value=val
    return material

def image_finish(name,base,scale,pattern,rough=.82,metal=0):
    m=finish(name,base,rough,metal)
    size=768
    yy,xx=np.indices((size,size))/size
    fine=rng.normal(0,.015,(size,size))
    tone=fine+.003*np.sin(TAU*(xx*4+yy*3))+.002*np.cos(TAU*(xx*14-yy*9))
    color=np.array(base)+tone[:,:,None]
    if pattern=='block':
        # Sixteen courses of 440 mm wide blocks across an eight-block sample.
        row=(yy*16).astype(int);u=xx*8+(row%2)*.5
        shift=rng.normal(0,.018,(16,8))[row,np.floor(u).astype(int)%8]
        edge=np.minimum.reduce([u%1,1-u%1,(yy*16%1)*.5,(1-yy*16%1)*.5])
        edge+=fine*.19
        mask=np.clip((edge-.007)/.014,0,1)
        color=(color+shift[:,:,None])*mask[:,:,None]+(np.array([.43,.425,.399])+fine[:,:,None])*(1-mask[:,:,None])
        pores=rng.random((size,size))>.985
        color-=pores[:,:,None]*.105
    elif pattern=='composite':
        u=xx*20
        groove=np.minimum(u%1,1-u%1)
        tint=rng.normal(0,.022,20)[np.floor(u).astype(int)%20]
        color+=(tint+.014*np.sin(TAU*(xx*141+.1*np.sin(TAU*yy))) -.136*np.clip(1-groove/.055,0,1))[:,:,None]
    elif pattern=='lawn':
        color+=rng.normal(0,.042,(size,size,1))*[.5,1,.40]
    image=bpy.data.images.new(name+'_colour',width=size,height=size,alpha=False)
    rgba=np.ones((size,size,4),dtype=np.float32);rgba[:,:,:3]=np.clip(color,.015,.98)
    image.pixels.foreach_set(rgba.ravel());image.pack()
    tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=image
    m.node_tree.links.new(tex.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    uv_scales[m]=scale
    return m

block=image_finish('Ground_split_face_concrete_block',(.665,.651,.603),3.52,'block')
clad=image_finish('Upper_cedar_tone_wood_polymer_composite',(.591,.436,.287),2.40,'composite')
paving=image_finish('Precast_terrace_flags',(.665,.646,.598),1.6,'plain')
metalroof=image_finish('Graphite_roof_panels',(.349,.365,.371),2.45,'plain',.53,.44)
lawn=image_finish('Lawn',(.414,.462,.247),1.4,'lawn')
frame=finish('Graphite_window_frames',(.187,.204,.213),.44,.42)
steel=finish('Brushed_stainless',(.640,.655,.647),.35,.71)
glass=finish('Low_reflection_glazing',(.73,.78,.765),.17,.06,.075)
darkglass=finish('Distant_glazing',(.305,.37,.365),.3,.1)
joint=finish('EPDM_shadow_joint',(.163,.162,.148))
trim=finish('Champagne_panel_edges',(.561,.484,.39),.57,.32)
ivory=finish('Warm_white_plaster',(.877,.854,.792))
oak=finish('Oiled_ash',(.624,.495,.352))
deck=finish('Composite_deck_edges',(.445,.356,.276))
basalt=finish('Basalt_plinth',(.408,.410,.397))
soil=finish('Garden_loam',(.328,.27,.196))
leaf=[finish('Foliage_'+str(i),c) for i,c in enumerate([(.248,.347,.178),(.364,.445,.204),(.437,.508,.247),(.292,.411,.268),(.465,.525,.325)])]
flowers=[finish('Flower_'+str(i),c) for i,c in enumerate([(.582,.484,.649),(.851,.829,.685),(.718,.626,.373)])]
fabric=[finish('Upholstery_'+str(i),c) for i,c in enumerate([(.61,.636,.535),(.488,.555,.587),(.711,.594,.436),(.721,.711,.652)])]
linen=finish('Warm_linen',(.878,.853,.788))
tile=finish('Teal_glazed_tiles',(.456,.597,.571),.37)
ceramic=finish('Sanitary_porcelain',(.925,.921,.875),.23)
worktop=finish('Pale_aggregate_composite',(.785,.769,.706),.45)
cabinets=finish('Moss_laminate',(.442,.504,.457))
water=finish('Trap_water',(.452,.572,.565),.19)
lightmat=finish('Opal_lamp',(.95,.874,.692),.32)
bookmats=fabric+[clad,ivory,frame]
# Front, rear, west and east faces share opening geometry and frame profiles.
facades={'Front':(L,R,F,-1,False),'Rear':(L,R,B,1,False),
         'West':(F,B,L,-1,True),'East':(F,B,R,1,True)}
openings={
    'Front':[(-3.70,.68,4.72,1.94,'picture'),(3.56,.35,1.55,2.24,'entry'),
             (-3.76,3.79,3.62,1.54,'casement'),(2.86,3.79,3.62,1.54,'casement')],
    'Rear':[(-4.03,.99,2.65,1.36,'casement'),(.16,1.93,.88,.59,'privacy'),
            (2.60,.35,1.10,2.14,'door'),(4.92,1.21,1.66,1.17,'casement'),
            (-3.99,3.79,2.72,1.48,'casement'),(.17,4.87,.86,.59,'privacy'),(3.94,3.79,2.72,1.48,'casement')],
    'West':[(.02,.81,2.01,1.72,'casement'),(3.39,1.16,1.33,1.20,'casement'),(1.71,3.83,1.12,1.53,'casement')],
    'East':[(.60,1.49,1.92,1.04,'casement'),(3.67,1.65,1.31,.85,'casement'),(1.16,3.88,1.28,1.52,'casement')]}
def facebox(b,side,name,u,z,width,height,offset,depth,mat):
    lo,hi,at,sign,swap=facades[side]
    c=(at+offset*sign,u,z) if swap else (u,at+offset*sign,z)
    dims=(depth,width,height) if swap else (width,depth,height)
    b.box(side+'_'+name,c,dims,mat)

def shell(b):
    for side,(lo,hi,at,sign,swap) in facades.items():
        holes=openings[side]
        fb=lambda name,u,z,w,h,off,depth,m:facebox(b,side,name,u,z,w,h,off,depth,m)
        xs=sorted(set([lo,hi]+[x+delta for x,z,w,h,k in holes for delta in (-w/2,w/2)]))
        zs=sorted(set([.28,3.06,EAVE]+[val for x,z,w,h,k in holes for val in (z,z+h)]))
        for a,d in zip(xs,xs[1:]):
            for base,top in zip(zs,zs[1:]):
                x,z=(a+d)/2,(base+top)/2
                if any(abs(x-u)<w/2 and f<z<f+h for u,f,w,h,k in holes):continue
                fb('Blockwork' if z<3.06 else 'Composite_skin',x,z,d-a,top-base,0,.19,block if z<3.06 else clad)
                if b.near:fb('Interior_lining',x,z,d-a,top-base,-.10,.012,ivory)
        fb('Drip_flashing',(hi+lo)/2,3.064,hi-lo+.1,.069,.09,.072,frame)
        fb('Eaves',(hi+lo)/2,EAVE-.015,hi-lo+.20,.113,.038,.21,deck)
        for u in (lo+.04,hi-.04):
            fb('Corner_channels',u,(3.10+EAVE)/2,.042,EAVE-3.10,.103,.030,trim)
        for index,(x,z,w,h,kind) in enumerate(holes):
            n=kind+'_'+str(index)
            if kind in ('entry','door'):
                fb(n,x,z+h/2,w,h,0,.082,frame)
                dw=1.01 if kind=='entry' else w-.08
                xx=x-w/2+dw/2+.035
                fb(n,xx,z+h/2,dw,h-.10,.065,.056,deck)
                if kind=='entry':
                    fb(n,x+w/2-.226,z+h/2,.365,h-.18,.065,.038,darkglass)
                    for j in range(7):fb(n,xx,z+.23+.29*j,dw-.062,.014,.095,.012,joint)
                fb(n,xx+dw*.30,z+1.01,.033,.37,.121,.082,steel)
            else:
                fb(n,x,z+h/2,w-.065,h-.056,.018,.012,darkglass if not b.near or kind=='privacy' else glass)
                count=3 if w>2.45 else 2 if w>1.3 else 1
                for j in range(count+1):
                    fb(n,x-w/2+j*w/count,z+h/2,.067 if j in (0,count) else .042,h,.048,.125,frame)
                for zz in (z+.033,z+h-.033):fb(n,x,zz,w,.066,.048,.125,frame)
                fb(n+'_drip',x,z-.03,w+.13,.048,.085,.235,basalt)
                if b.near and z>3 and kind=='casement':
                    drop=.22 if index%2 else .35
                    fb(n+'_Roller_shade',x,z+h-drop/2-.045,w-.14,drop,-.143,.029,linen)
                    fb(n+'_Shade_rail',x,z+h-drop-.055,w-.14,.022,-.144,.04,steel)
                if b.near and kind in ('picture','casement'):
                    for k in range(7):
                        offset=w/2-.068-k*.034
                        for sg in (-1,1):
                            fb(n+'_curtain',x+sg*offset,z+h*.50,.048,h-.15,-.118-(k%2)*.035,.032,linen)
        if swap:
            for delta in (-.10,.10):
                xx=at+delta;verts=[(xx,F,EAVE),(xx,B,EAVE),(xx,C,RIDGE)]
                b.mesh(side+'_Composite_gable',verts,[(0,1,2) if delta>0 else (2,1,0)],clad)
        # Individual board ribs continue up to each opening and across both gables.
        if b.near:
            for j in range(round((hi-lo)/.16)):
                x=lo+.08+j*.16
                intervals=[(3.10,RIDGE-(RIDGE-EAVE)*abs(x-C)/((B-F)/2) if swap else EAVE-.08)]
                for u,z,w,h,k in holes:
                    if abs(x-u)<w/2+.028:
                        intervals=[item for low,high in intervals for item in ((low,min(z,high)),(max(z+h,low),high)) if item[1]>item[0]]
                for low,high in intervals:
                    fb('Composite_battens',x,(low+high)/2,.019,high-low,.109,.027,clad)
    b.box('Ground_Raft',((L+R)/2,C,.17),(R-L+.26,B-F+.26,.34),basalt)
    # Sloping panel roof with standing seams, exposed rafter ends and gutter shoes.
    slope=(RIDGE-EAVE)/((B-F)/2)
    a,d=L-.38,R+.38
    for sg in (-1,1):
        ey=C+sg*((B-F)/2+.38)
        def z(y):return RIDGE+.12-abs(y-C)*slope
        v=[(a,C,z(C)),(d,C,z(C)),(d,ey,z(ey)),(a,ey,z(ey))]
        b.mesh('Roof_Skin',v+[(x,y,zz-.105) for x,y,zz in v],[(0,1,2,3) if sg>0 else (3,2,1,0),(4,5,6,7),(0,4,7,3),(1,5,6,2),(2,6,7,3)],metalroof)
        for i in range(1,29 if not b.far else 16):
            x=a+(d-a)*i/(29 if not b.far else 16)
            b.rod('Roof_Standing_seams',(x,C,z(C)+.008),(x,ey,z(ey)+.008),.029,metalroof,5)
        b.box('Roof_Fascia',((a+d)/2,ey,z(ey)-.080),(d-a,.12,.16),clad)
        b.box('Roof_Gutter',((a+d)/2,ey+sg*.074,z(ey)-.043),(d-a,.135,.115),frame)
        if not b.far:
            for i in range(23):
                xx=a+.21+i*(d-a-.42)/22
                b.box('Roof_Rafter_tails',(xx,ey-sg*.17,z(ey)-.142),(.067,.40,.095),deck)
        for xx in (L+.13,R-.13):
            pts=[(xx,ey+sg*.075,z(ey)-.04),(xx,ey+sg*.075,z(ey)-.31),(xx,ey-sg*.235,z(ey)-.55),(xx,ey-sg*.235,.16)]
            for p,q in zip(pts,pts[1:]):b.rod('Exterior_Downpipes',p,q,.048,frame,8)
    b.box('Roof_Ridge',((a+d)/2,C,RIDGE+.132),(d-a,.162,.085),metalroof)
    x,y=4.91,C+.48
    b.box('Roof_Service_stack',(x,y,7.19),(.61,.54,.91),block)
    b.box('Roof_Stack_coping',(x,y,7.65),(.70,.63,.092),basalt)
    b.rod('Roof_Balanced_flue',(x-.085,y,7.67),(x-.085,y,7.90),.104,steel,14)
    b.rod('Roof_Flue_cowl',(x-.085,y,7.89),(x-.085,y,7.98),.155,frame,16,.084)
    b.rod('Roof_Vent',(x+.16,y,7.67),(x+.16,y,7.90),.058,frame,10)

def pot(b,n,x,y,z,r,h):
    b.rod(n,(x,y,z),(x,y,z+h),r*.76,paving,16,r)
    b.rod(n,(x,y,z+h-.025),(x,y,z+h+.015),r*1.035,paving,16)
    b.rod(n,(x,y,z+h+.015),(x,y,z+h+.018),r*.88,soil,16)

def sprig(b,n,x,y,z,r,h,rand,count=7):
    for i in range(count):
        a=TAU*i/count+rand.uniform(-.34,.34)
        co,si=math.cos(a),math.sin(a);rad=r*rand.uniform(.61,1.07);height=h*rand.uniform(.74,1.21)
        w=.19*rad
        pts=[(x,y,z),(x+rad*.47*co-w*si,y+rad*.47*si+w*co,z+height*.68),
             (x+rad*.51*co,y+rad*.51*si,z+height*.91),(x+rad*co,y+rad*si,z+height),
             (x+rad*.47*co+w*si,y+rad*.47*si-w*co,z+height*.61)]
        b.mesh(n,pts,[(0,1,2),(1,3,2),(2,3,4),(0,2,4)],rand.choice(leaf))

def shrub(b,x,y,z,r,height,rand,bloom=False):
    clusters=26 if b.near else 13 if not b.far else 6
    for i in range(clusters):
        a=i*2.4;rad=math.sqrt((i+.3)/clusters);xx=x+math.cos(a)*rad*r;yy=y+math.sin(a)*rad*r
        zz=z+height*(.19+.55*math.sqrt(1-rad**2))
        b.rod('Garden_Shrub_stems',(x,y,z),(xx,yy,zz),.013,deck,5)
        sprig(b,'Garden_Shrubs',xx,yy,zz,r*.36,height*.27,rand,7)
        if bloom and i%2==0:
            for k in range(5):
                dx=.037*math.cos(k*TAU/5);dy=.037*math.sin(k*TAU/5)
                b.rod('Garden_Flower_heads',(xx+dx,yy+dy,zz+.12*height),(xx+dx,yy+dy,zz+.20*height),.042,flowers[1],5,.025)

def tree(b,x,y,rand):
    b.rod('Garden_Tree_trunk',(x,y,.11),(x+.04,y+.03,1.58),.096,deck,10,.054)
    for branch in range(9):
        a=branch*2.40;dx=math.cos(a);dy=math.sin(a);reach=rand.uniform(.56,1.05)
        tip=(x+dx*reach,y+dy*reach,rand.uniform(2.06,2.95))
        crotch=(x+.04,y+.03,.83+branch*.067)
        b.rod('Garden_Tree_limbs',crotch,tip,.045,deck,7,.012)
        for j in range(7 if b.near else 4 if not b.far else 2):
            ang=a+j*1.9;xx=tip[0]+math.cos(ang)*.45;yy=tip[1]+math.sin(ang)*.41;zz=tip[2]+rand.uniform(.09,.62)
            b.rod('Garden_Tree_twigs',tip,(xx,yy,zz),.012,deck,5,.004)
            for k in range(5 if b.near else 3):
                u=rand.uniform(-.23,.23);v=rand.uniform(-.23,.23)
                sprig(b,'Garden_Tree_leaves',xx+u,yy+v,zz+rand.uniform(-.20,.15),.203,.23,rand,6)

def legs(b,n,x,y,z,w,d,height,top,leg):
    b.box(n,(x,y,z+height-.035),(w,d,.07),top)
    for i in (-1,1):
        for j in (-1,1):b.box(n,(x+i*(w/2-.076),y+j*(d/2-.068),z+(height-.07)/2),(.056,.056,height-.07),leg)

def chair(b,n,x,y,z,direction):
    legs(b,n,x,y,z,.44,.44,.45,deck,frame)
    for xx in (x-.19,x+.19):b.rod(n,(xx,y+direction*.17,z+.42),(xx,y+direction*.22,z+.86),.018,frame,6)
    for k in range(4):b.box(n,(x,y+direction*(.19+k*.008),z+.56+k*.075),(.426,.035,.052),deck)

def porch_yard(b,rand):
    b.box('Plot_Lawn',(0,0,.066),(17.88,11.88,.132),lawn)
    # Flood the terrace in module-sized pavers with narrow open joints.
    for i in range(9):
        for j in range(5):
            b.box('Patio_Flags',(-6.14+i*.743,-5.39+j*.634,.157),(.734,.626,.061),paving)
    ramp_start,ramp_end=-5.93,F-1.59
    for i in range(4):
        a=ramp_start+(ramp_end-ramp_start)*i/4;d=ramp_start+(ramp_end-ramp_start)*(i+1)/4
        corners=[(x,y,.141+.207*(y-ramp_start)/(ramp_end-ramp_start)) for x,y in ((2.72,a),(4.42,a),(4.42,d-.004),(2.72,d-.004))]
        b.mesh('Porch_Ramped_path',corners+[(x,y,.132) for x,y,z in corners],[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],paving)
    b.box('Porch_Landing',(3.57,F-.76,.24),(4.03,1.66,.216),paving)
    b.box('Porch_Canopy',(3.58,F-.76,2.93),(4.04,1.58,.146),clad)
    b.box('Porch_Flashing',(3.58,F-.76,3.017),(4.07,1.59,.047),frame)
    for i in range(10):
        xx=5.43
        b.box('Porch_Composite_screen',(xx,F-.14-i*.153,1.595),(.083,.083,2.58),clad)
    for x in (1.67,5.48):
        b.box('Porch_Canopy_post',(x,F-1.46,1.61),(.09,.09,2.53),deck)
        b.box('Porch_Post_base',(x,F-1.46,.386),(.142,.142,.085),steel)
    for x in (2.25,4.80):
        b.box('Porch_Lamp',(x,F-.16,2.00),(.13,.16,.32),frame)
        b.box('Porch_Lamp_diffuser',(x,F-.248,2.0),(.091,.025,.23),lightmat)
    legs(b,'Patio_Dining_table',-3.66,-4.10,.19,2.24,.91,.74,deck,frame)
    for i in range(3):
        for sg in (-1,1):chair(b,'Patio_Chairs',-4.40+i*.74,-4.10+sg*.81,.19,sg)
    pot(b,'Patio_Table_planter',-3.66,-4.09,.93,.104,.123);sprig(b,'Patio_Table_plant',-3.66,-4.09,1.065,.16,.17,rand)
    for x,y,r,h in [(1.87,-2.84,.275,.41),(-6.01,-2.91,.29,.52),(-5.42,-2.98,.176,.32)]:
        pot(b,'Patio_Planters',x,y,.19,r,h);shrub(b,x,y,.19+h,r*.88,r*1.84,rand)
    for x,y,w,d in [(-3.80,-5.49,5.62,.71),(6.17,-4.56,2.54,1.78)]:
        b.box('Garden_Beds',(x,y,.184),(w,d,.12),soil)
        for sg in (-1,1):
            b.box('Garden_Bed_edging',(x,y+sg*d/2,.225),(w+.09,.074,.17),deck)
            b.box('Garden_Bed_edging',(x+sg*w/2,y,.225),(.075,d,.17),deck)
    tree(b,-7.05,-3.50,rand)
    for i in range(5):
        shrub(b,5.28+i*.42,-4.73+(i%2)*.55,.25,.33,.50,rand,i%2==0)
    for x,y in [(7.56,4.35),(-7.73,.73),(7.51,2.90)]:shrub(b,x,y,.14,.58,.89,rand,True)
    if b.near:
        for i in range(360):
            x=rand.uniform(-8.75,8.71);y=rand.uniform(-5.82,5.80)
            if (x < -7.18 or x>8.07 or (-4.35<y<-2.72 and .60<x<1.35)) and rand.random()<.8:
                sprig(b,'Garden_Grass',x,y,.13,.074,.099,rand,4)
    for i in range(65 if b.near else 27 if not b.far else 10):
        x=rand.uniform(-6.45,-1.16);y=rand.uniform(-5.78,-5.21);h=rand.uniform(.19,.47)
        sprig(b,'Garden_Lavender',x,y,.235,.132,h*.47,rand,5)
        for k in range(3):
            xx=x+.044*math.cos(k*2.1);yy=y+.044*math.sin(k*2.1)
            b.rod('Garden_Flower_spikes',(x,y,.245),(xx,yy,.23+h),.006,leaf[1],4)
            b.rod('Garden_Flower_spikes',(xx,yy,.23+h*.70),(xx,yy,.23+h),.025,flowers[i%2],6,.014)
    for x in (5.84,6.23,6.62):
        b.rod('Garden_Trellis',(x,-3.84,.22),(6.23,-3.81,1.91),.018,deck,6)
        sprig(b,'Garden_Climber',x,-3.84,.24,.20,.55,rand)
    for j in range(9):b.box('Service_Path_pavers',(7.31,-1.46+j*.76,.152),(1.13,.736,.041),paving)
    b.box('Service_Drain_cover',(7.31,1.58,.182),(.41,.41,.035),frame)
    if not b.far:
        for k in range(7):b.box('Service_Drain_slots',(7.31,1.44+k*.041,.203),(.294,.014,.009),joint)

def services(b):
    # Front-facing louvred heat-pump housing on the east side.
    b.box('Service_Heat_pump_feet',(R+.32,.25,.275),(.64,1.52,.23),basalt)
    b.box('Service_Heat_pump_case',(R+.37,.25,.88),(.59,1.46,1.04),frame)
    for i in range(16 if not b.far else 6):
        b.box('Service_Louvres',(R+.679,.25,.444+i*(.85/(16 if not b.far else 6))),(.043,1.28,.031),steel)
    for y in (-.13,.11):
        b.rod('Service_Conduits',(R+.05,y,.57),(R+.22,y,.57),.041,frame,8)
    mx=-5.97
    b.box('Service_North_cabinet',(mx,B+.18,1.12),(1.64,.34,1.25),basalt)
    for i in (-1,1):
        b.box('Service_Meter_doors',(mx+i*.393,B+.366,1.20),(.755,.045,.96),steel)
        b.box('Service_Locks',(mx+i*.08,B+.394,1.20),(.034,.022,.113),frame)
    for i,m in enumerate([fabric[2],fabric[1],clad]):
        x=mx-.54+i*.54
        b.rod('Service_Stubs',(x,B+.25,.65),(x,5.89,.65),.064,frame,12)
        b.rod('Service_ID_bands',(x,5.77,.65),(x,5.83,.65),.073,m,12)
    for level in (FLOOR[0],FLOOR[1]):
        b.rod('Service_Soil_branch',(.77,B-.21,level+.22),(.77,B+.18,level+.22),.062,frame,10)
    b.rod('Service_Soil_stack',(.77,B+.18,.14),(.77,B+.18,5.55),.072,frame,10)
    for z in (.78,2.54,4.51):b.rod('Service_Stack_collar',(.77,B+.18,z),(.77,B+.18,z+.072),.086,steel,10)

def wall_section(b,n,x,y,dx,dy,z,height):
    b.box(n+'_Dado',(x,y,z+.26),(dx,dy,.52),ivory)
    b.box(n+'_Full_height',(x,y,z+(height+.52)/2),(dx,dy,height-.52),ivory)
    b.box(n+'_Skirt',(x,y,z+.044),(dx+.012,dy+.012,.088),deck)

def floorboards(b,g):
    z=FLOOR[g];p='Upper' if g else 'Ground'
    hole=(-.51,.61,-.91,2.54)
    for i in range(33):
        y1=F+.10+i*(B-F-.2)/33;y2=y1+(B-F-.2)/33
        pieces=[(L+.10,R-.10,y1,y2)]
        x1,x2,lo,hi=hole
        if g and y1<hi and y2>lo:
            pieces=[(L+.10,x1,y1,y2),(x2,R-.10,y1,y2)]
            if y1<lo:pieces.append((x1,x2,y1,lo))
            if y2>hi:pieces.append((x1,x2,hi,y2))
        for xl,xr,yl,yr in pieces:b.box(p+'_Floor',((xl+xr)/2,(yl+yr)/2,z-.065),(xr-xl,yr-yl-.004,.13),oak)
    for yy in (F+.10,B-.10):
        for xl,xr in ((L+.10,2.60),(4.43,R-.10)):
            b.box(p+'_Perimeter',((xl+xr)/2,yy,z+.13),(xr-xl,.067,.26),ivory)
    for xx in (L+.11,R-.11):b.box(p+'_Perimeter',(xx,C,z+.13),(.07,B-F-.2,.26),ivory)
    for side in (-1,1):
        x=-1.53 if side==-1 else 1.57
        if not g and side==1:continue
        for aa,dd in ([(F+.12,.53),(1.55,2.24),(3.29,B-.12)] if g else [(2.14,2.24),(3.29,B-.12)]):
            wall_section(b,p+'_Bedroom_hall',x,(aa+dd)/2,.084,dd-aa,z,2.65)
        for yy in ([.53,2.24] if g else [2.24]):
            b.box(p+'_Bedroom_door_Full_height',(x+side*.497,yy,z+1.025),(.985,.049,2.05),oak)
            b.box(p+'_Bedroom_handle_Full_height',(x+side*.88,yy+.046,z+1.02),(.13,.049,.026),steel)
        lo,hi=(L+.11,x) if side==-1 else (x,R-.11)
        wall_section(b,p+'_Bedroom_divider',(lo+hi)/2,2.12,hi-lo,.09,z,2.65)

def stairs(b):
    lo,hi=-.91,2.54
    for i in range(16):
        y=lo+(i+.5)*(hi-lo)/16;z=FLOOR[0]+(i+1)*(FLOOR[1]-FLOOR[0])/16
        b.box('Stair_Tread',(.05,y,z-.037),(1.04,(hi-lo)/16+.012,.074),oak)
        b.box('Stair_Riser',(.05,y-(hi-lo)/32,z-.108),(.996,.041,.163),ivory)
    for x in (-.46,.56):
        for elev,rad,material in [(.01,.070,frame),(.98,.035,oak)]:
            b.rod('Stair_Flight',(x,lo,FLOOR[0]+elev+.10),(x,hi,FLOOR[1]+elev),rad,material,8)
        for i in range(10):
            t=i/9;y=lo+(hi-lo)*t;z=FLOOR[0]+.12+(FLOOR[1]-FLOOR[0]-.12)*t
            b.rod('Stair_Pickets',(x,y,z),(x,y,z+.94),.021,frame,8)
        b.box('Upper_Landing_rail',(x,(lo+hi)/2,FLOOR[1]+.98),(.069,hi-lo,.064),oak)
        for i in range(17):
            y=lo+i*(hi-lo)/16;b.rod('Upper_Landing_rail',(x,y,FLOOR[1]),(x,y,FLOOR[1]+.98),.017,frame,6)
    b.box('Upper_Landing_rail',(.05,lo,FLOOR[1]+.98),(1.05,.068,.064),oak)
    for i in range(6):
        x=-.46+i*.204;b.rod('Upper_Landing_rail',(x,lo,FLOOR[1]),(x,lo,FLOOR[1]+.98),.017,frame,6)

def bed(b,p,idx,x,y,z):
    n=p+'_Bed_'+str(idx)
    b.box(n,(x,y,z+.20),(1.02,2.04,.22),deck)
    b.box(p+'_Mattress_'+str(idx),(x,y,z+.393),(.994,1.99,.205),linen)
    b.box(n,(x,y+.975,z+.51),(1.048,.085,.91),oak)
    b.box(n,(x,y-.216,z+.521),(1.009,1.54,.083),fabric[idx%4])
    b.box(n,(x,y+.66,z+.558),(.74,.37,.135),linen)
    b.box(n,(x,y-.71,z+.57),(1.014,.35,.038),fabric[(idx+2)%4])
    for d in (-.11,-.086,.086,.11):b.box(n,(x,y-.71+d,z+.594),(1.005,.013,.013),linen)
    x+=.72
    b.box(n,(x,y+.65,z+.24),(.33,.41,.44),oak)
    b.box(n,(x,y+.44,z+.31),(.29,.018,.105),ivory)
    b.rod(n,(x,y+.64,z+.46),(x,y+.64,z+.61),.016,steel)
    b.rod(n,(x,y+.64,z+.61),(x,y+.64,z+.72),.090,linen,12,.072)

def bowl(b,n,x,y,z,w,d,height):
    profile=[(.45,.34,0),(.60,.56,.33),(.97,.96,.84),(1,1,.99),(.81,.78,1),(.72,.66,.81),(.22,.23,.50),(.01,.01,.47)]
    for (wx,dy,h),(ux,vy,k) in zip(profile,profile[1:]):
        pts=[(x+ww*w*math.cos(TAU*i/20),y+dd*d*math.sin(TAU*i/20),z+hh*height) for ww,dd,hh in [(wx,dy,h),(ux,vy,k)] for i in range(20)]
        b.mesh(n,pts,[(i,(i+1)%20,20+(i+1)%20,20+i) for i in range(20)],ceramic if k>.50 else water)

def bathroom(b,g):
    p=('Upper' if g else 'Ground')+'_Bathroom';z=FLOOR[g]
    for x in (-1.20,1.37):wall_section(b,p+'_Wall',x,4.41,.078,1.89,z,2.66)
    for a,d in [(-1.20,-.42),(.56,1.37)]:wall_section(b,p+'_Wall',(a+d)/2,3.47,d-a,.078,z,2.66)
    b.box(p+'_Door',(-.42,3.94,z+1.02),(.057,.95,2.04),oak)
    b.box(p+'_Door_handle',(-.365,4.30,z+1.06),(.069,.13,.031),steel)
    for ix in range(6):
        for iy in range(5):
            b.box(p+'_Tile',(-.965+ix*.419,3.67+iy*.366,z+.019),(.411,.358,.036),paving)
    b.box(p+'_Tiled_wall',(.087,B-.128,z+.62),(2.48,.059,1.25),tile)
    x,y=.76,4.90
    bowl(b,p+'_WC',x,y,z+.037,.234,.315,.41)
    b.box(p+'_Cistern',(x,5.20,z+.609),(.422,.193,.57),ceramic)
    b.box(p+'_Flush_button',(x,5.20,z+.901),(.078,.035,.012),steel)
    b.box(p+'_Vanity',(.98,3.93,z+.43),(.62,.67,.72),cabinets)
    bowl(b,p+'_Basin',1.01,3.95,z+.77,.33,.29,.165)
    b.rod(p+'_Tap',(1.24,3.96,z+.81),(1.24,3.96,z+1.10),.019,steel)
    b.rod(p+'_Tap',(1.24,3.96,z+1.10),(1.09,3.96,z+1.10),.019,steel)
    b.box(p+'_Mirror',(1.315,3.96,z+1.51),(.029,.57,.70),steel)
    b.box(p+'_Shower_tray',(-.70,4.81,z+.067),(.84,.90,.083),ceramic)
    b.rod(p+'_Shower_drain',(-.80,5.01,z+.107),(-.80,5.01,z+.115),.044,frame)
    b.box(p+'_Screen',(-.255,4.87,z+.94),(.021,.75,1.77),glass)
    b.box(p+'_Screen_trim',(-.255,4.87,z+1.84),(.026,.76,.035),steel)
    b.rod(p+'_Shower_rail',(-.69,5.22,z+.91),(-.69,5.22,z+1.99),.022,steel)
    b.rod(p+'_Shower_head',(-.69,5.22,z+1.98),(-.69,5.06,z+1.98),.021,steel)
    b.rod(p+'_Shower_head',(-.69,5.05,z+1.94),(-.69,5.05,z+1.98),.096,steel,12,.057)
    for xx in (-.785,-.60):b.rod(p+'_Mixer',(xx,5.23,z+.97),(xx,5.17,z+.97),.048,steel)
    for xx in (-.81,-.60):
        b.rod(p+'_Supply',(xx,B-.14,z+.04),(xx,B-.14,z+.97),.016,steel)
        b.rod(p+'_Supply',(xx,B-.14,z+.97),(xx,5.21,z+.97),.016,steel)
    b.rod(p+'_WC_outlet',(x,y+.18,z+.22),(.77,B+.18,z+.22),.058,frame)

def common_rooms(b):
    z=FLOOR[0]
    n='Ground_Lounge'
    # Place the sofa and bookcase on the sight line through the picture window.
    b.box(n+'_Rug',(-4.09,-.28,z+.018),(3.74,2.43,.033),fabric[3])
    b.box(n+'_Sofa',(-4.29,.83,z+.255),(3.18,.92,.40),fabric[0])
    b.box(n+'_Sofa',(-4.29,1.22,z+.62),(3.18,.20,.74),fabric[0])
    for sx in (-1,1):
        b.box(n+'_Sofa',(-4.29+sx*1.52,.80,z+.49),(.18,.91,.45),fabric[0])
    for i in range(3):
        xx=-5.20+i*.91
        b.box(n+'_Seat',(xx,.74,z+.47),(.881,.68,.18),fabric[3])
        b.box(n+'_Back_cushion',(xx,1.052,z+.68),(.884,.155,.47),fabric[0])
    b.box(n+'_Chaise',(-5.20,-.07,z+.31),(.96,.93,.54),fabric[0])
    legs(b,n+'_Coffee_table',-3.75,-.61,z,1.51,.57,.425,oak,frame)
    b.box(n+'_Book',(-3.94,-.60,z+.445),(.27,.19,.037),fabric[1])
    b.box(n+'_Bookcase',(-4.58,1.89,z+1.01),(2.49,.275,1.98),deck)
    rand=random.Random(812)
    for row in range(4):
        zz=z+.11+row*.453;b.box(n+'_Shelf',(-4.58,1.70,zz),(2.55,.38,.052),oak)
        xx=-5.75
        for i in range(17):
            w=rand.uniform(.054,.114);h=rand.uniform(.215,.353)
            b.box(n+'_Books',(xx+w/2,1.68,zz+.027+h/2),(w,.21,h),rand.choice(bookmats));xx+=w+.018
    b.rod(n+'_Lamp',(-6.19,.86,z+.02),(-6.19,.86,z+.085),.19,frame,16)
    b.rod(n+'_Lamp',(-6.19,.86,z+.085),(-6.19,.86,z+1.48),.021,steel)
    b.rod(n+'_Shade',(-6.19,.86,z+1.32),(-6.19,.86,z+1.68),.231,lightmat,20,.185)
    # Kitchen, induction top, sink and built-in appliances along the east wall.
    n='Ground_Kitchen'
    for i in range(6):
        yy=-1.53+i*.64
        b.box(n+'_Cabinets',(6.08,yy,z+.42),(.72,.627,.82),cabinets)
        b.box(n+'_Fronts',(5.70,yy,z+.47),(.046,.597,.67),oak if i==3 else cabinets)
        b.box(n+'_Pulls',(5.665,yy,z+.71),(.039,.197,.022),steel)
    for cy,wd in [(-.61,2.47),(1.91,.56)]:b.box(n+'_Worktops',(6.07,cy,z+.87),(.79,wd,.088),worktop)
    sx,sy=6.065,1.14
    b.box(n+'_Sink',(sx,sy,z+.796),(.78,1.00,.049),steel)
    for delta in (-1,1):
        b.box(n+'_Sink',(sx+.363*delta,sy,z+.86),(.053,1.01,.135),steel)
        b.box(n+'_Sink',(sx,sy+.48*delta,z+.86),(.70,.050,.135),steel)
    b.rod(n+'_Tap',(6.37,sy,z+.92),(6.37,sy,z+1.20),.021,steel)
    b.rod(n+'_Tap',(6.37,sy,z+1.20),(6.13,sy,z+1.20),.021,steel)
    b.box(n+'_Induction',(6.04,-.60,z+.930),(.57,.77,.025),frame)
    for dx in (-.13,.13):
        for dy in (-.19,.19):b.rod(n+'_Hobs',(6.04+dx,-.60+dy,z+.941),(6.04+dx,-.60+dy,z+.948),.106,basalt,16)
    b.box(n+'_Hood',(6.27,-.60,z+1.83),(.56,.86,.12),steel)
    b.box(n+'_Fridge',(5.21,2.41,z+1.0),(.84,.73,1.98),steel)
    for zz in (.695,1.04):b.box(n+'_Fridge_pulls',(5.21,2.029,z+zz),(.49,.043,.029),frame)
    b.box(n+'_Pantry',(6.08,2.61,z+.98),(.74,.67,1.95),oak)
    legs(b,n+'_Dining_table',3.10,.55,z,1.10,3.75,.765,worktop,frame)
    for sg in (-1,1):legs(b,n+'_Benches',3.1+sg*.86,.55,z,.35,3.73,.46,oak,frame)
    legs(b,n+'_End_stool',3.10,2.81,z,.39,.39,.46,oak,frame)
    for i in range(7):
        for sg in (-1,1):
            x,y=3.10+sg*.34,-1.02+i*.515
            b.rod(n+'_Plates',(x,y,z+.769),(x,y,z+.791),.095,ceramic,16)
    b.rod(n+'_Plates',(3.1,2.29,z+.769),(3.1,2.29,z+.791),.095,ceramic,16)
    b.box('Ground_Utility_boiler',(4.91,2.16,z+1.54),(.61,.42,.81),ivory)
    b.rod('Ground_Utility_flue',(4.91,2.10,z+1.94),(4.91,2.10,FLOOR[1]),.081,steel,10)
    b.rod('Upper_Utility_flue',(4.91,2.10,FLOOR[1]),(4.91,2.10,EAVE),.081,steel,10)
    for i in range(2):
        x=4.84+i*.72
        b.box('Ground_Utility_machines',(x,4.92,z+.48),(.67,.65,.86),ivory)
        b.rod('Ground_Utility_machines',(x,4.61,z+.46),(x,4.557,z+.46),.237,frame,16)
        b.rod('Ground_Utility_machines',(x,4.554,z+.46),(x,4.54,z+.46),.17,darkglass,16)
    b.box('Ground_Utility_counter',(5.22,4.90,z+.95),(1.55,.74,.085),worktop)

def interior(b):
    if not b.near:return
    stairs(b);common_rooms(b)
    for g,z in enumerate(FLOOR):
        floorboards(b,g);bathroom(b,g)
        p='Upper' if g else 'Ground'
        west=[-6.17,-4.23,-2.45];east=[2.37,4.19,5.75]
        places=[(xx,4.10) for xx in west]
        if g:places.extend([(xx,yy) for xx in east for yy in (-.77,4.10)]+[(xx,-.77) for xx in west])
        for i,(x,y) in enumerate(places):bed(b,p,i+1,x,y,z)
        if g:
            for x in (-4.55,4.15):
                b.box(p+'_Wardrobes',(x,1.86,z+.96),(1.49,.41,1.92),cabinets)
                b.box(p+'_Wardrobes',(x,1.648,z+.96),(.025,.012,1.88),joint)
    b.box('Roof_Service_chase',(4.91,C+.48,6.36),(.61,.54,1.24),block)

def join_export(collection,lod):
    bpy.ops.object.select_all(action='DESELECT')
    for part in collection.objects:
        duplicate=part.copy();duplicate.data=part.data.copy()
        scene.collection.objects.link(duplicate);duplicate.select_set(True)
    bpy.context.view_layer.objects.active=duplicate
    bpy.ops.object.join()
    duplicate.name='HousingG4_'+lod
    duplicate.data.calc_loop_triangles()
    return duplicate

collections=[];exports=[];report={}
for lod in ('near','medium','far'):
    b=HousingMesh(lod,'Generous_House',uv_scales)
    shell(b);services(b);porch_yard(b,random.Random(892));interior(b);b.finish()
    copy=join_export(b.col,lod)
    verts=[v.co for v in copy.data.vertices]
    bounds=[[round(fn(v[i] for v in verts),4) for i in range(3)] for fn in (min,max)]
    assert all(v>=lo for v,lo in zip(bounds[0],(-9,-6,0))) and all(v<=hi for v,hi in zip(bounds[1],(9,6,8))),bounds
    collections.append(b.col);exports.append(copy)
    report[lod]=dict(triangles=len(copy.data.loop_triangles),bounds=bounds,parts=len(b.col.objects))
beds=[sum(o.name.startswith(p+'_Mattress_') for o in collections[0].objects) for p in ('Ground','Upper')]
assert beds==[3,12]
assert report['near']['triangles']>report['medium']['triangles']>report['far']['triangles']
bpy.ops.object.select_all(action='DESELECT')
for ob in exports:ob.select_set(True)
bpy.context.view_layer.objects.active=exports[0]
bpy.ops.export_scene.gltf(filepath=str(out/'housing_g4.glb'),export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
for ob in exports:bpy.data.objects.remove(ob,do_unlink=True)
for col in collections[1:]:col.hide_render=True;col.hide_viewport=True
metrics=dict(plot_m=PLOT,house_m=[round(R-L,2),round(B-F,2)],sleep_capacity=sum(beds),beds_per_floor=beds,bedrooms=5,bathrooms=2,dining_places=15,lods=report)
(out/'housing_g4_metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')

def aim(ob,pt):ob.rotation_euler=(Vector(pt)-ob.location).to_track_quat('-Z','Y').to_euler()
scene.world=bpy.data.worlds.new('Warm sky');scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.82,.84,.88,1);bg.inputs[1].default_value=.59
for loc,energy,size in [((3,-11,14),2050,7),((-9,-4,10),1250,8),((2,8,12),1700,8)]:
    bpy.ops.object.light_add(type='AREA',location=loc);ob=bpy.context.object;ob.data.energy=energy;ob.data.shape='DISK';ob.data.size=size;aim(ob,(0,0,2))
bpy.ops.object.light_add(type='SUN',location=(-5,-7,11));sun=bpy.context.object;sun.data.energy=1.1;sun.data.angle=.16;aim(sun,(0,0,0))
# The living-room lamp warms the room visible through the picture window.
bpy.ops.object.light_add(type='POINT',location=(-5.96,.64,1.90))
lamp=bpy.context.object;lamp.name='Living_room_lamp';lamp.data.energy=105;lamp.data.color=(1.0,.83,.59);lamp.data.shadow_soft_size=.38
bpy.ops.mesh.primitive_plane_add(size=220,location=(0,0,-.006));bpy.context.object.data.materials.append(finish('Studio_ground',(.60,.57,.535)))
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1500;scene.render.resolution_y=1050;scene.render.resolution_percentage=100
def pose(loc,pt,scale):
    cam.location=loc;aim(cam,pt);cam.data.ortho_scale=scale
def shot(name,loc,pt,scale):
    pose(loc,pt,scale);scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
hero=((10.6,-24.4,11.0),(-.10,.0,2.82),22.45)
pose(*hero);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'housing_g4.blend'),compress=True)
shot('overview',*hero)
shot('terrace',(1.1,-16.1,4.7),(-1.50,-2.68,1.94),12.65)
shot('reverse',(-11.9,21.4,11.8),(-.16,.12,2.77),22.95)
for floor in ('Ground','Upper'):
    for ob in collections[0].objects:
        ob.hide_render=not ob.name.startswith((floor+'_','Stair_')) or '_Full_height' in ob.name or '_Bathroom_Door' in ob.name
    shot(floor.lower()+'-floor',(-3.2,-8.8,16.9),(-.20,1.50,.80 if floor=='Ground' else 3.58),17.15)
print('GENEROUS_HOUSE_COMPLETE',metrics,flush=True)
