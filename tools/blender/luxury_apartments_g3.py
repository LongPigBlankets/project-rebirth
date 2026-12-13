"""Create the 150-bed TL5 tower and its Blender review views, in metres."""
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
root=Path(__file__).resolve().parents[2]
# The tower uses the approved TL5 house's packed oak, textiles and roof finishes.
library=root/'art_source/housing/housing_g5.blend'
names=['Thermally_modified_oak','Smoked_walnut','Smoked_photovoltaic_glass','Graphite_module_frames',
       'Photovoltaic_cell_divisions','Clear_architectural_glass','Distant_glazing','Clay_plaster',
       'Oatmeal_linen','Flax_boucle','Glazed_porcelain','Satin_brass','Basalt_threshold',
       'Patinated_bronze_frames','Opal_recessed_lights','Planting_soil','Courtyard_travertine']
with bpy.data.libraries.load(str(library),link=False) as (existing,selected):
    assert set(names)<=set(existing.materials)
    selected.materials=names
oak,walnut,pv,pv_frame,pv_cell,glass,distant,plaster,linen,boucle,china,brass,basalt,bronze,lamp,soil,trav=selected.materials
uv={oak:1.31,walnut:1.27,linen:.49,boucle:.59,trav:2.0}

def finish(name,color,rough=.65,metal=0,alpha=1):
    m=bpy.data.materials.new(name);m.use_nodes=True
    rgba=tuple(((np.array(color)+.055)/1.055)**2.4)+(alpha,)
    m.diffuse_color=rgba
    bs=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',rgba),('Metallic',metal),('Roughness',rough),('Alpha',alpha)]:bs.inputs[k].default_value=v
    return m

stone=finish('Jura_limestone_panels',(.79,.748,.656))
honed=finish('Honed_cream_stone',(.77,.72,.62),.57)
honey=finish('Anodised_bronze_fins',(.47,.364,.238),.39,.66)
shadow=finish('Recessed_joint',(.233,.217,.197))
inox=finish('Brushed_lift_steel',(.64,.615,.563),.36,.68)
civic=finish('Lift_lobby_enamel',(.33,.389,.389),.5,.3)
guardglass=finish('Balustrade_laminated_glass',(.53,.63,.61),.19,.05,.16)
cloth=[finish('Apartment_linen_'+str(i),c) for i,c in enumerate([(.65,.697,.602),(.735,.59,.454),(.541,.628,.645),(.692,.653,.568)])]
tile=finish('Bathroom_porcelain_tile',(.66,.694,.66))
leaf=[finish('Terrace_leaf_'+str(i),v) for i,v in enumerate([(.386,.439,.253),(.51,.539,.314),(.316,.405,.251),(.467,.527,.312)])]
flower=[finish('Lavender',(.67,.593,.708)),finish('White_blossom',(.887,.871,.743))]
def packed_map(m):
    n=768;rand=np.random.default_rng(329);y,x=np.indices((n,n))/n
    def field(fx,fy):
        a=rand.normal(size=(fy,fx));u=x*fx;v=y*fy;i=u.astype(int);j=v.astype(int)
        u-=i;v-=j;u=u*u*(3-2*u);v=v*v*(3-2*v)
        return (1-v)*(a[j,i]*(1-u)+a[j,(i+1)%fx]*u)+v*(a[(j+1)%fy,i]*(1-u)+a[(j+1)%fy,(i+1)%fx]*u)
    fine=rand.normal(0,1,(n,n));cloud=field(9,8);lines=field(5,30)
    grain=.013*fine+.012*cloud+.007*lines
    vein=np.exp(-((np.sin(math.tau*(3*y-x+.12*cloud+.10*field(3,3))))/.14)**2)*.017
    pinholes=(field(189,120)>.96)*np.maximum(0,fine)*.046
    rgba=np.ones((n,n,4),np.float32)
    rgba[:,:,:3]=np.clip(np.array([.795,.747,.652])+(grain-vein-pinholes)[:,:,None],0,1)
    im=bpy.data.images.new('Jura_fossil_and_mineral_colour',width=n,height=n,alpha=False)
    im.pixels.foreach_set(rgba.ravel());im.pack()
    node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=im
    m.node_tree.links.new(node.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    uv[m]=2.86
packed_map(stone)
L,R,F,B=-12.50,12.50,-7.42,7.58
base=.20; first=5.26; rise=3.08; crown=first+10*rise
def box(b,n,x1,x2,y1,y2,z1,z2,m):
    assert min(x2-x1,y2-y1,z2-z1)>0,(n,x1,x2,y1,y2,z1,z2)
    b.box(n,((x1+x2)/2,(y1+y2)/2,(z1+z2)/2),(x2-x1,y2-y1,z2-z1),m)
def rod(b,n,a,d,r,m):
    b.rod(n,a,d,r,m,8 if b.near else 6)
def rounded(b,n,x,y,z,width,depth,height,r,m):
    # Chamfered corners on cushions, stone counters and porcelain.
    a=width/2;d=depth/2;r=min(r,a*.85,d*.85)
    ring=[(-a+r,-d),(a-r,-d),(a,-d+r),(a,d-r),(a-r,d),(-a+r,d),(-a,d-r),(-a,-d+r)]
    p=[(x+i,y+j,k) for k in (z,z+height) for i,j in ring]
    b.mesh(n,p,[tuple(reversed(range(8))),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)],m)
def plane(b,n,axis,at,a,d,z,top,m):
    p=[(a,at,z),(d,at,z),(d,at,top),(a,at,top)] if axis=='y' else [(at,a,z),(at,d,z),(at,d,top),(at,a,top)]
    b.mesh(n,p,[(0,1,2,3)],m)
def rectwall(b,n,axis,t,a,d,z,top,m,depth=.11):
    if axis=='y':box(b,n,a,d,t-depth/2,t+depth/2,z,top,m)
    else:box(b,n,t-depth/2,t+depth/2,a,d,z,top,m)
def partition(b,n,axis,t,a,d,z,h,door=None):
    for i,j in ([(a,d)] if door is None else [(a,door-.50),(door+.5,d)]):
        if j>i:rectwall(b,n,axis,t,i,j,z,z+h,plaster)
    if door is not None:
        rectwall(b,n,axis,t,door-.50,door+.50,z+2.21,z+h,plaster)
        rectwall(b,n+'_jamb',axis,t,door-.50,door-.45,z,z+2.21,walnut,.13)
def glazing(b,n,axis,t,a,d,z,h,sign=1,door=False,curtains=False):
    m=glass if b.near else distant
    plane(b,n+'_Glass',axis,t,a,d,z+.03,z+h-.035,m)
    ct=max(1,round((d-a)/1.31))
    for i in range(ct+1):
        u=a+(d-a)*i/ct
        rectwall(b,n+'_Stiles',axis,t+sign*.013,u-.024,u+.024,z,z+h,bronze,.083)
    for zz in (z,z+h-.052):rectwall(b,n+'_Rails',axis,t,a,d,zz,zz+.052,bronze,.088)
    if door:
        mid=(a+d)/2
        rectwall(b,n+'_Pull',axis,t+sign*.087,mid+.095,mid+.13,z+.83,z+1.31,brass,.047)
    if curtains and b.near:
        for s in (-1,1):
            for i in range(5+int(abs(a+t+z))%4):
                u=a+.028+i*.056 if s==-1 else d-.028-i*.056
                rectwall(b,n+'_Sheers',axis,t-sign*(.15+(i%2)*.025),u-.034,u+.034,z+.11,z+h-.10,linen,.038)
def parapet(b,n,axis,t,a,d,z):
    rectwall(b,n+'_shoe',axis,t,a,d,z,z+.086,honey,.093)
    count=max(1,math.ceil((d-a)/1.60))
    for i in range(count):
        p=a+(d-a)*i/count;q=a+(d-a)*(i+1)/count
        plane(b,n+'_Glass',axis,t,p+.008,q-.008,z+.076,z+1.05,guardglass)
        if i==0 or not b.far:rectwall(b,n+'_Stanchions',axis,t,p,p+.025,z+.04,z+1.06,bronze,.038)
    rectwall(b,n+'_Edge',axis,t,a,d,z+1.045,z+1.082,honey,.047)
def leafball(b,n,x,y,z,r,rand,count,colors):
    for i in range(count):
        yaw=rand.random()*math.tau;u=rand.uniform(-.9,1);rr=r*rand.random()**.33
        reach=math.sqrt(1-u*u)*rr
        cx=x+math.cos(yaw)*reach;cy=y+math.sin(yaw)*reach;cz=z+rr*u
        a=rand.random()*math.tau;dx=math.cos(a);dy=math.sin(a)
        length=r*rand.uniform(.18,.38);w=length*.52
        b.mesh(n,[(cx-dx*length,cy-dy*length,cz),(cx-dy*w,cy+dx*w,cz+w*.42),
                  (cx+dx*length,cy+dy*length,cz+length*.56),(cx+dy*w,cy-dx*w,cz)],[(0,1,2),(0,2,3)],rand.choice(colors))
def greenery(b,n,x,y,z,r,h,rand,bloom=False):
    nheads=7 if b.near else 4 if not b.far else 3
    for j in range(nheads):
        a=j*2.40;rr=r*rand.uniform(.25,.74)
        cx=x+math.cos(a)*rr;cy=y+math.sin(a)*rr;cz=z+h*rand.uniform(.48,.88)
        if b.near:rod(b,n,(x,y,z),(cx,cy,cz),.012,walnut)
        leafball(b,n,cx,cy,cz,r*.55,rand,21 if b.near else 10,leaf)
        if bloom and not b.far:leafball(b,n,cx,cy,cz+r*.29,r*.18,rand,8,flower)
def urn(b,n,x,y,z,r,h):
    b.rod(n,(x,y,z),(x,y,z+h),r*.68,honed,16,r)
    b.rod(n,(x,y,z+h-.035),(x,y,z+h+.015),r+.015,honed,16)
    b.rod(n,(x,y,z+h+.016),(x,y,z+h+.026),r*.88,soil,16)
def olive(b,n,x,y,z,h,rand):
    mid=(x+.06,y+.03,z+h*.53)
    b.rod(n,(x,y,z),mid,h*.032,walnut,9,h*.017)
    for i in range(12 if b.near else 7):
        a=i*2.4;rad=h*rand.uniform(.18,.30)
        tip=(x+math.cos(a)*rad,y+math.sin(a)*rad,z+h*(.62+i*.025))
        b.rod(n,(x+.03,y,z+h*(.36+.025*i)),tip,.032,walnut,7,.011)
        for j in range(3):
            xx=tip[0]+.21*math.cos(a+j*2.0);yy=tip[1]+.21*math.sin(a+j*2.0)
            leafball(b,n,xx,yy,tip[2]+.14,h*.16,rand,45 if b.near else 20,leaf)

def screen_finish():
    m=finish('Laser_perforated_bronze',(.43,.327,.222),.46,.60)
    n=192;y,x=np.indices((n,n));row=y//24;u=((x+(row%2)*12)%24)-12;v=(y%24)-12
    rgba=np.ones((n,n,4),np.float32);rgba[:,:,:3]=1;rgba[:,:,3]=np.clip((np.sqrt(u*u+v*v)-6.3)*.7,0,1)
    im=bpy.data.images.new('Bronze_staggered_punch_mask',width=n,height=n,alpha=True)
    im.pixels.foreach_set(rgba.ravel());im.pack()
    node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=im
    m.node_tree.links.new(node.outputs['Alpha'],m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'])
    uv[m]=.36
    return m
screenmetal=screen_finish()
def screen(b,n,axis,t,a,d,z,h):
    plane(b,n+'_perforations',axis,t,a,d,z,z+h,screenmetal if b.near else honey)
    for u in (a,d):rectwall(b,n+'_edges',axis,t,u-.023,u+.023,z,z+h,bronze,.05)
    for zz in (z,z+h-.035):rectwall(b,n+'_tracks',axis,t,a,d,zz,zz+.035,bronze,.061)
    if not b.far:rectwall(b,n+'_mullion',axis,t,(a+d)/2-.016,(a+d)/2+.016,z,z+h,honey,.044)
def armchair(b,n,x,y,z,w=.91):
    rounded(b,n,x,y,z+.12,w,.87,.27,.075,walnut)
    rounded(b,n,x,y-.045,z+.37,w-.12,.68,.17,.085,linen)
    rounded(b,n,x,y+.36,z+.42,w,.14,.50,.06,boucle)
    for sg in (-1,1):
        rounded(b,n,x+sg*(w-.10)/2,y,z+.38,.10,.82,.24,.043,oak)
def lowtable(b,n,x,y,z,r):
    b.rod(n,(x,y,z+.05),(x,y,z+.36),r*.42,bronze,12)
    b.rod(n,(x,y,z+.36),(x,y,z+.405),r,honed,16)
def span(k):
    # Two successive terraces are cut into the south mass, with side guards at each return.
    retreat=max(0,k-8)
    return L,R,F+1.46*retreat
def piers(b,n,axis,t,centres,z,h,w,depth):
    for u in centres:
        for j in range(2):
            rectwall(b,n+'_Stone',axis,t,u-w/2,u+w/2,z+j*h/2+.007,z+(j+1)*h/2-.008,stone,depth)
        rectwall(b,n+'_Joint',axis,t,u-w/2+.014,u+w/2-.014,z+h/2-.012,z+h/2+.012,shadow,depth-.025)
def shaft_openings():
    return [(-12.21,-9.79,-.52,4.28),(9.79,12.21,-.52,4.28),(-2.08,2.08,.86,3.05)]
def deck(b,n,l,r,f,back,z,holes):
    xs=sorted({l,r,*[u for a,d,_,_ in holes for u in (a,d) if l<u<r]})
    for a,d in zip(xs,xs[1:]):
        voids=sorted((lo,hi) for x1,x2,lo,hi in holes if x1<(a+d)/2<x2)
        y=f
        for lo,hi in voids:
            if lo>y:box(b,n,a,d,y,lo,z-.16,z,trav)
            y=max(y,hi)
        if back>y:box(b,n,a,d,y,back,z-.16,z,trav)
def railing_garden(b,n,x1,x2,y,z,rand):
    box(b,n+'_Planter',x1,x2,y-.23,y+.23,z,z+.35,stone)
    box(b,n+'_Soil',x1+.04,x2-.04,y-.192,y+.192,z+.347,z+.36,soil)
    count=max(2,round((x2-x1)/.63))
    for j in range(count):
        xx=x1+(j+.5)*(x2-x1)/count
        greenery(b,n+'_Planting',xx,y,z+.36,.32,.38+rand.random()*.37,rand,j%4==0)
# A bowed, laminated PV balustrade follows each projecting balcony in flat modules.
panel=finish('Balcony_photovoltaic_cells',(.19,.271,.289),.26,.48)
bus=finish('Solar_cell_interconnects',(.46,.55,.55),.38,.48)
trim=finish('Pearl_anodised_aluminium',(.77,.79,.77),.36,.50)
def extrusion(b,n,loop,z,thickness,m):
    count=len(loop)
    pts=[(x,y,h) for h in (z-thickness,z) for x,y in loop]
    sides=[(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
    b.mesh(n,pts,[tuple(reversed(range(count))),tuple(range(count,2*count))]+sides,m)

def pv_balcony(b,n,a,d,y,z,projection):
    # The back edge lands on the slab. Rounded shoulders bring the rail back to the wall.
    radius=.72
    edge=[(a,y+.09),(a,y-projection+radius)]
    for i in range(1,5):
        angle=math.pi+i*math.pi/8
        edge.append((a+radius+radius*math.cos(angle),y-projection+radius+radius*math.sin(angle)))
    length=d-a-2*radius
    panels=max(2,round(length/1.14))
    for i in range(1,panels+1):
        edge.append((a+radius+length*i/panels,y-projection))
    for i in range(1,5):
        angle=-math.pi/2+i*math.pi/8
        edge.append((d-radius+radius*math.cos(angle),y-projection+radius+radius*math.sin(angle)))
    edge.append((d,y+.09))
    extrusion(b,n+'Soffit',edge,z-.13,.12,oak)
    extrusion(b,n+'Ribbon',edge,z+.043,.173,trim)
    for j,((x,y0),(u,v)) in enumerate(zip(edge,edge[1:])):
        dx=u-x;dy=v-y0;length=math.hypot(dx,dy)
        nx=dy/length;ny=-dx/length
        def pt(t,h,offset=0):
            return (x+dx*t+nx*offset,y0+dy*t+ny*offset,z+h)
        rod(b,n+'Handrail',pt(0,1.135),pt(1,1.135),.025,trim)
        if j==0 or j==4 or length>.7 or j==len(edge)-2:
            rod(b,n+'Posts',pt(.02,.05),pt(.02,1.135),.023,pv_frame)
        b.mesh(n+'Guard', [pt(.008,.09),pt(.992,.09),pt(.992,1.11),pt(.008,1.11)],[(0,1,2,3)],guardglass)
        if length<.52:continue
        # Canted cassettes sit on the outside of the continuous safety glass.
        def face(nm,lo,hi,bottom,top,m,spacer):
            def on(t,h):return pt(t,h,.075+(1.00-h)*.125+spacer)
            b.mesh(n+nm,[on(lo,bottom),on(hi,bottom),on(hi,top),on(lo,top)],[(0,1,2,3)],m)
        face('Frames',.018,.982,.14,1.015,pv_frame,0)
        face('PV',.042,.958,.17,.985,panel,.004)
        if b.near:
            for i in range(1,6):
                t=.042+i*.916/6
                face('Cell_grid',t-.003,t+.003,.17,.985,bus,.007)
            for i in range(1,4):
                h=.17+i*.815/4
                face('Cell_grid',.042,.958,h-.004,h+.004,bus,.007)
            for t in (.10,.90):
                rod(b,n+'Cleats',pt(t,.25),pt(t,.25,.18),.024,inox)

def suite_shell(b,k,z):
    n=f'Level{k:02d}_'; l,r,f=span(k)
    pl,pr,pf=span(max(1,k-1))
    # The upper terraces use the exposed deck of the floor below.
    holes=[] if b.far else shaft_openings()
    if k==1 and not b.far:
        holes=[(a,d,lo,5.68 if i<2 else hi) for i,(a,d,lo,hi) in enumerate(holes)]
        for sg in (-1,1):
            a,d=sorted((sg*9.79,sg*12.21))
            parapet(b,n+'Podium_stair_guard','y',5.68,a,d,z)
            for xx in (a,d):parapet(b,n+'Podium_stair_guard','x',xx,4.29,5.68,z)
    deck(b,n+'Floor',pl,pr,pf,B,z,holes)
    for axis,t,a,d in [('y',pf,pl,pr),('y',B,pl,pr),('x',pl,pf,B),('x',pr,pf,B)]:
        rectwall(b,n+'Slab_fascia',axis,t,a,d,z-.185,z+.045,stone,.17)
    closure=max(-5.45,f+1.42)
    rand=random.Random(1021+k)
    # Four loggias, separated by full-height limestone blades and sliding bronze panels.
    for sg in [-1,1]:
        bays=[(7.73,abs(r)-.10,closure),(.37,4.68,f+1.12)]
        for j,(i0,i1,t) in enumerate(bays):
            a,d=sorted([sg*i0,sg*i1]);u=(a+d)/2
            glazing(b,n+'South_suites','y',t,a,d,z+.045,rise-.28,-1,True,True)
            rectwall(b,n+'Clerestory','y',t,a,d,z+rise-.23,z+rise-.12,oak,.14)
            for x in (a,d):
                box(b,n+'Loggia_reveals',x-.04,x+.04,f+.10,t,z+.02,z+rise-.14,oak)
            box(b,n+'Warm_soffits',a,d,f+.04,t,z+rise-.184,z+rise-.146,oak)
            if j==0:
                pv_balcony(b,n+'Solar_balcony_',a,d,f,z,1.22 if (k//2+sg)%3 else 1.72)
            else:
                parapet(b,n+'Loggia_rails','y',f+.065,a,d,z+.045)
            if b.near:
                for x in (a+.42,d-.41):
                    b.rod(n+'Downlights',(x,f+.52,z+rise-.204),(x,f+.52,z+rise-.183),.060,lamp,10)
                if j==0:
                    armchair(b,n+'Loggia_furniture',u-.55,f+.82,z+.05)
                    armchair(b,n+'Loggia_furniture',u+.53,f+.85,z+.05)
                    lowtable(b,n+'Loggia_table',u,f+.49,z+.05,.22)
                else:
                    lowtable(b,n+'Cafe_table',u,f+.55,z+.05,.25)
            if j==1 and b.near:
                xx=u+sg*.29
                rod(b,n+'Reading_lamp',(xx,t+.63,z+rise-.19),(xx,t+.63,z+1.99),.012,brass)
                b.rod(n+'Opal_reading_shade',(xx,t+.63,z+1.79),(xx,t+.63,z+1.99),.175,lamp,12,.072)
            if not b.far or j==0:
                x=a+.40 if (sg+k)%3 else d-.40
                urn(b,n+'Containers',x,f+.64,z+.05,.22,.34)
                greenery(b,n+'Balcony_foliage',x,f+.64,z+.42,.38,.78,rand,k%4==1)
        a,d=sorted((sg*4.80,sg*6.65))
        glazing(b,n+'Screened_room','y',f+.35,a,d,z+.07,rise-.28,-1)
        shift=.10+.13*((k+(sg==1))%3)
        screen(b,n+'Solar_screen','y',f+.066,a+shift,d-.045,z+.12,rise-.35)
        for u in (4.72,6.76):
            rectwall(b,n+'Bronze_reveals','y',f+.12,sg*u-.07,sg*u+.07,z,z+rise,honey,.27)
    piers(b,n+'Front_pilasters','y',f+.04,[-7.25,0,7.25],z,rise,.91,.42)
    # Four glazed side bays alternate with standing stone fins and bronze edge strips.
    for sx in [l,r]:
        for j,(a,d) in enumerate(zip([f,-2.9,.28,3.66],[-2.9,.28,3.66,B])):
            glazing(b,n+'Side_windows','x',sx+(.10 if sx<0 else -.10),a+.11,d-.11,z+.14,rise-.34,1 if sx>0 else -1,False,j%2==0)
            rectwall(b,n+'Spandrels','x',sx,a,d,z,z+.31,honed,.20)
            if j in (1,3):
                screen(b,n+'Side_brise_soleil','x',sx+(.12 if sx>0 else -.12),a+.19,a+.84,z+.34,rise-.53)
        piers(b,n+'Side_pilasters','x',sx,[f,-2.9,.28,3.66,B],z,rise,.42,.39)
    # Each rear flat has a private inset terrace at the outside corner.
    for sg in (-1,1):
        a,d=sorted((sg*8.58,sg*(abs(r)-.13)))
        glazing(b,n+'Rear_loggia','y',B-1.32,a,d,z+.03,rise-.23,1,True,True)
        parapet(b,n+'Rear_loggia_guard','y',B-.06,a,d,z+.03)
        if b.near:armchair(b,n+'Rear_chair',(a+d)/2,B-.75,z+.02)
        a,d=sorted((sg*.12,sg*8.57))
        glazing(b,n+'Rear_windows','y',B-.12,a,d,z+.40,rise-.62,1,False,True)
        rectwall(b,n+'Rear_sill','y',B-.08,a,d,z,z+.39,stone,.23)
    piers(b,n+'Rear_piers','y',B-.05,[-8.52,-4.36,0,4.36,8.52],z,rise,.48,.34)
    if k>8:
        parapet(b,n+'Terrace_guard','y',pf+.065,pl+.09,pr-.09,z+.046)
        for x in (pl+.075,pr-.075):parapet(b,n+'Side_terrace_guard','x',x,pf+.10,f-.07,z+.046)
        for a,d in [(pl+.55,-5.7),(-4.77,-1.24),(1.24,4.77),(5.70,pr-.55)]:
            railing_garden(b,n+'Terrace_gardens',a,d,pf+.53,z+.045,rand)
        for x in [pl+1.61,pr-1.60]:
            urn(b,n+'Terrace_urns',x,pf+1.12,z+.04,.42,.50)
            olive(b,n+'Terrace_olives',x,pf+1.12,z+.57,2.03,rand)

def circulation(b,n,z,h,podium=False,last=False,upper=False,transfer=False):
    if b.far:return
    # Both fire stairs have a full landing at the hall and a half landing beyond the flights.
    for sg in (-1,1):
        left,right=sorted((sg*9.79,sg*12.21))
        if upper and sg<0:left,right=-4.65,-2.23
        inside=right if sg<0 else left
        outside=left if sg<0 else right
        length=4.12 if podium else 2.76
        y0=.44;y1=y0+length
        for xx in (left,right):
            door=-.04 if xx==inside or ((podium or (transfer and sg<0)) and xx==outside) else None
            partition(b,n+'Stair_enclosure','x',xx,-.60,y1+1.12,z,h,door)
        rectwall(b,n+'Stair_back','y',y1+1.10,left,right,z,z+h,plaster)
        rectwall(b,n+'Stair_front','y',-.58,left,right,z,z+h,plaster)
        box(b,n+'Stair_landing',left,right,-.55,y0,z-.15,z,trav)
        if last and sg<0:continue
        box(b,n+'Half_landing',left,right,y1,y1+1.08,z+h/2-.14,z+h/2,trav)
        if b.far:continue
        for lane,(ya,yb,za) in enumerate([(y0,y1,z),(y1,y0,z+h/2)]):
            x=left+.64+lane*1.14;steps=15 if podium else 10
            dy=(yb-ya)/steps
            for j in range(steps):
                zt=za+(j+1)*h/(2*steps)
                b.box(n+'Stair_treads',(x,ya+(j+.5)*dy,zt-.07),(1.08,abs(dy)+.018,.14),trav)
            edge=x+(.52 if lane==0 else -.52)
            rod(b,n+'Handrails',(edge,ya,za+1.00),(edge,yb,za+h/2+1.00),.028,honey)
            for t in (0,.5,1):
                zz=za+h*t/2;yy=ya+(yb-ya)*t
                rod(b,n+'Rail_posts',(edge,yy,zz),(edge,yy,zz+1.00),.019,bronze)
    for x in [-1.04,1.04]:
        for xx in (x-.99,x+.99):rectwall(b,n+'Lift_well','x',xx,.89,3.02,z,z+h,basalt)
        rectwall(b,n+'Lift_well','y',3.01,x-.99,x+.99,z,z+h,basalt)
        for sg in (-1,1):
            rectwall(b,n+'Lift_jamb','y',.89,x+sg*.82-.15,x+sg*.82+.15,z,z+h,stone,.21)
            mid=x+sg*.328
            rectwall(b,n+'Lift_leaves','y',.889,mid-.322,mid+.322,z+.017,z+2.27,inox,.055)
        rectwall(b,n+'Lift_lintel','y',.89,x-.69,x+.69,z+2.27,z+h,stone,.21)
        b.box(n+'Lift_indicator',(x,.764,z+2.47),(.30,.036,.084),civic)
        b.box(n+'Call_plate',(x+.819,.752,z+1.10),(.113,.045,.20),bronze)
    if podium:
        box(b,n+'Lift_pits',-2.03,2.03,.91,3.00,z-.14,z,basalt)
def kitchen(b,n,x,y,z,width=1.88,orient='y'):
    def part(s,t,h,w,d,hh,m):
        if orient=='x':b.box(n,(x+t,y+s,z+h),(d,w,hh),m)
        else:b.box(n,(x+s,y+t,z+h),(w,d,hh),m)
    part(0,0,.436,width,.59,.87,walnut)
    part(0,0,.908,width+.04,.64,.069,honed)
    for i in range(4):
        off=-width/2+(i+.5)*width/4
        part(off,-.311,.45,width/4-.019,.031,.77,oak)
        part(off,-.335,.72,.14,.022,.026,honey)
    part(-width*.25,0,.947,.50,.36,.017,inox)
    part(-width*.25,0,.958,.388,.261,.011,basalt)
    part(width*.24,0,.952,.52,.40,.021,bronze)
    part(-width*.25,.20,1.045,.025,.025,.21,brass)
    part(-width*.25,.13,1.15,.027,.17,.029,brass)
def washroom(b,n,x1,x2,y1,y2,z,door_on='south'):
    h=2.80
    for axis,t,a,d,where in [('y',y1,x1,x2,'south'),('y',y2,x1,x2,'north'),('x',x1,y1,y2,'west'),('x',x2,y1,y2,'east')]:
        partition(b,n,axis,t,a,d,z,h,(a+d)/2 if where==door_on else None)
    box(b,n+'_Tile',x1+.06,x2-.06,y1+.05,y2-.05,z+.004,z+.03,tile)
    box(b,n+'_Shower',x1+.09,x2-.09,y2-.83,y2-.08,z+.031,z+.09,china)
    plane(b,n+'_Shower_glass','y',y2-.83,x1+.09,x1+.52,z+.09,z+1.88,glass)
    rod(b,n+'_Rain_shower',(x1+.22,y2-.15,z+1.09),(x1+.22,y2-.15,z+2.10),.022,inox)
    rod(b,n+'_Rain_shower',(x1+.22,y2-.15,z+2.10),(x1+.22,y2-.41,z+2.10),.022,inox)
    rounded(b,n+'_WC',x2-.34,y1+.49,z+.14,.44,.65,.30,.16,china)
    rounded(b,n+'_Seat',x2-.34,y1+.46,z+.44,.35,.44,.028,.13,tile)
    rounded(b,n+'_Vanity',x1+.27,y1+.58,z+.38,.40,.68,.50,.04,walnut)
    rounded(b,n+'_Washbasin',x1+.27,y1+.58,z+.88,.43,.69,.11,.08,china)
def mattress(b,n,x,y,z,i):
    rounded(b,n+'_Platform',x,y,z+.12,.95,2.04,.28,.064,walnut)
    rounded(b,n+'_Mattress',x,y,z+.40,.93,1.99,.185,.08,linen)
    rounded(b,n+'_Quilt',x,y-.25,z+.584,.948,1.43,.085,.045,linen)
    rounded(b,n+'_Runner',x,y-.66,z+.673,.95,.37,.027,.018,cloth[i%4])
    rounded(b,n+'_Pillow',x,y+.67,z+.585,.71,.37,.117,.095,linen)
    rounded(b,n+'_Headboard',x,y+.99,z+.22,1.02,.098,.80,.045,boucle)
def suites(b,k,z):
    n=f'Level{k:02d}_';l,r,f=span(k)
    if not b.near:return
    front=max(-5.45,f+1.42)+.13
    for j,sg in enumerate([-1,1],1):
        def xs(a,d):return sorted((sg*a,sg*d))
        a,d=xs(4.51,12.33)
        partition(b,n+'Suite_entry','y',-.58,a,d,z,2.91,sg*8.94)
        partition(b,n+'Bedroom','x',sg*7.46,front,-.58,z,2.91,-1.33)
        partition(b,n+'Party_wall','x',sg*4.51,f+.34,-.58,z,2.91)
        for i,u in enumerate([5.14,6.79]):
            mattress(b,n+f'Flat{j}_Bed{i+1}',sg*u,front+1.12,z,k+j+i)
        a,d=xs(10.42,12.24)
        washroom(b,n+f'Flat{j}_Bath',a,d,-2.69,-.59,z,'west' if sg>0 else 'east')
        kitchen(b,n+'Galley',sg*8.41,-1.99,z,1.69,'x')
        armchair(b,n+'Lounge',sg*(9.57 if k==10 else 10.94),front+.65,z,1.29)
        lowtable(b,n+'Coffee_table',sg*(8.50 if k==10 else 9.91),front+.58,z,.29)
    # Centre apartment, a twin room, a single room and a lounge facing the middle loggias.
    central=f+1.24
    partition(b,n+'Centre_entry','y',-.58,-4.49,4.49,z,2.91,.52)
    for x in [-1.65,2.46]:partition(b,n+'Centre_bedrooms','x',x,central,-.58,z,2.91,central+.68)
    for i,x in enumerate([-3.90,-2.41,3.48]):
        mattress(b,n+f'Flat3_Bed{i+1}',x,central+1.10,z,k+i)
    washroom(b,n+'Centre_bath',-1.59,-.05,-2.64,-.60,z,'east')
    kitchen(b,n+'Centre_galley',1.83,-1.66,z,1.57,'x')
    armchair(b,n+'Centre_sofa',.07,central+.58,z,1.29)
    for j,sg in enumerate([-1,1],4):
        a,d=sorted((sg*2.12,sg*9.75))
        partition(b,n+'Rear_entry','y',.85,a,d,z,2.91,sg*5.37)
        for i,(lo,hi) in enumerate([(2.39,5.52),(5.52,8.65)]):
            a,d=sorted((sg*lo,sg*hi))
            partition(b,n+'Twin_room_entry','y',4.44,a,d,z,2.91,(a+d)/2)
            partition(b,n+'Twin_room_wall','x',sg*lo,4.44,B,z,2.91)
            for t in range(2):
                mattress(b,n+f'Flat{j}_Bed{i*2+t+1}',sg*(lo+.68+1.75*t),6.35,z,k+i+t)
        partition(b,n+'Rear_party','x',sg*8.65,4.44,B-1.44,z,2.91)
        a,d=sorted((sg*2.20,sg*4.12))
        washroom(b,n+f'Flat{j}_Bath',a,d,.96,3.18,z,'east' if sg>0 else 'west')
        kitchen(b,n+'Rear_kitchen',sg*7.42,1.22,z)
        armchair(b,n+'Rear_sofa',sg*8.86,3.71,z,1.45)
        lowtable(b,n+'Rear_table',sg*7.77,3.03,z,.39)
    partition(b,n+'Rear_flat_divider','x',0,3.02,B,z,2.91)

def solar_canopy(b,n,l,r,f,back,z,slope,rows,cols):
    def z_at(y):return z+(y-f)*slope
    def skin(label,x1,x2,y1,y2,bottom,top,m):
        c=[(x1,y1),(x2,y1),(x2,y2),(x1,y2)]
        pts=[(x,y,z_at(y)+v) for v in (bottom,top) for x,y in c]
        b.mesh(n+label,pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    skin('_Timber_soffit',l,r,f,back,-.195,-.055,oak)
    skin('_Metal_roof',l-.018,r+.018,f-.02,back+.02,-.06,.022,pv_frame)
    for a,d,lo,hi in [(l,l+.067,f,back),(r-.067,r,f,back),(l,r,f,f+.08),(l,r,back-.08,back)]:
        skin('_Bronze_fascia',a,d,lo,hi,-.20,.055,honey)
    dx=(r-l-.30)/cols;dy=(back-f-.30)/rows
    for i in range(cols):
        for j in range(rows):
            x=l+.15+i*dx;y=f+.15+j*dy
            skin('_Modules',x+.016,x+dx-.016,y+.016,y+dy-.016,.023,.052,pv)
            if b.near:
                for h in range(1,4):
                    yy=y+h*dy/4
                    c=[(x+.022,yy-.004),(x+dx-.022,yy-.004),(x+dx-.022,yy+.004),(x+.022,yy+.004)]
                    b.mesh(n+'_Cell_strings',[(xx,vy,z_at(vy)+.053) for xx,vy in c],[(0,1,2,3)],pv_cell)
    for i in range(max(4,cols//2)):
        x=l+.75+(r-l-1.5)*i/(max(4,cols//2)-1)
        zz=z_at(f+.24)-.20
        b.rod(n+'_Downlights',(x,f+.24,zz-.022),(x,f+.24,zz),.078,lamp,12)
    box(b,n+'_Front_gutter',l,r,f-.085,f+.018,z-.11,z-.058,honey)
def chandelier(b,x,y,z,r):
    for rr,dz in [(r,0),(r*.68,-.35)]:
        ct=32
        for j in range(ct):
            a=j*math.tau/ct;d=(j+1)*math.tau/ct
            pts=[(x+rr*math.cos(i),y+rr*math.sin(i),z+dz) for i in [a,d]]
            rod(b,'Lobby_Chandelier',*pts,.027,brass)
            rod(b,'Lobby_Ring_diffuser',*[(u,v,w-.032) for u,v,w in pts],.018,lamp)
        for j in range(3):
            a=j*math.tau/3
            rod(b,'Lobby_Suspension',(x+rr*math.cos(a),y+rr*math.sin(a),z+dz),(x+rr*.55*math.cos(a),y+rr*.55*math.sin(a),first-.19),.009,bronze)
def podium(b):
    n='Podium';z=base;h=first-z
    for a,d,lo,hi in [(-13,L,-8,8),(R,13,-8,8),(L,R,-8,F),(L,R,B,8)]:
        box(b,n+'_Coping',a,d,lo,hi,first-.185,first+.02,stone)
    deck(b,n+'_Terrazzo',-13,13,-8,8,z,[])
    for y in (-7.83,7.84):
        for a,d in [(-12.77,-8.89),(-8.23,-4.13),(-3.65,3.65),(4.13,8.23),(8.89,12.77)]:
            glazing(b,n+'_Atrium','y',y,a,d,z+.07,h-.42,-1 if y<0 else 1,a<0<d)
            rectwall(b,n+'_Atrium_transoms','y',y,a,d,z+2.64,z+2.68,bronze,.084)
        piers(b,n+'_Rusticated_columns','y',y,[-12.80,-8.56,-3.90,3.90,8.56,12.80],z,h,.54,.42)
        rectwall(b,n+'_Stone_lintel','y',y,-13,13,first-.39,first,stone,.35)
    for sx in (-13,13):
        for a,d in [(-7.73,-4.13),(-3.86,-.70),(-.52,.70),(1.0,4.35),(4.72,7.70)]:
            glazing(b,n+'_Side','x',sx,a,d,z+.04,h-.34,1 if sx>0 else -1,a<0<d)
        piers(b,n+'_Side_columns','x',sx,[-7.78,-4,-.58,.85,4.55,7.78],z,h,.36,.23)
        rectwall(b,n+'_Side_lintel','x',sx,-7.91,7.91,first-.31,first,stone,.26)
    # The entry door pair sits in a glazed portal under the smaller photovoltaic canopy.
    rectwall(b,'Lobby_Entrance_transom','y',-7.92,-1.65,1.65,z+2.54,z+2.66,honey,.18)
    for x in (-1.62,0,1.62):
        box(b,'Lobby_Portal',x-.036,x+.036,-7.99,-7.84,z,z+2.57,honey)
    for sg in (-1,1):
        rod(b,'Lobby_Entry_pulls',(sg*.115,-8.033,1.05),(sg*.115,-8.033,1.64),.024,brass)
    for x in [-7.47,-3.85,3.85,7.47]:
        box(b,'Lobby_Canopy_moment_brackets',x-.07,x+.07,-9.30,-7.49,first-.48,first-.32,bronze)
    solar_canopy(b,'Lobby_Canopy',-8.56,8.56,-9.65,-7.59,first-.26,.061,1,12)
    circulation(b,'Podium_',z,h,True)
    if b.near:
        chandelier(b,0,-5.23,3.95,1.30)
        for sg in (-1,1):
            for j in range(3):armchair(b,'Lobby_Club_chairs',sg*(7.11+j*1.17),-5.75,z)
            lowtable(b,'Lobby_Lounge_table',sg*8.35,-6.66,z,.45)
            for i in range(6):
                x=sg*(7.41+i*.66)
                box(b,'Lobby_Millwork',x-.30,x+.30,-3.26,-2.95,z+.07,z+2.74,walnut)
                for s in range(4):
                    box(b,'Lobby_Shelf',x-.30,x+.30,-3.44,-3.24,z+.43+s*.57,z+.47+s*.57,oak)
                    for t in range(3):
                        b.box('Lobby_Books',(x-.20+t*.12,-3.38,z+.62+s*.57),(.078,.12,.28+t*.028),cloth[(i+t)%4])
        rounded(b,'Lobby_Concierge_desk',4.4,-2.10,z+.05,2.73,1.1,.93,.12,walnut)
        rounded(b,'Lobby_Stone_counter',4.40,-2.10,z+.98,2.87,1.17,.094,.13,honed)
        for j in range(50):
            x=-8.92+(j%10)*.42;zz=z+.72+(j//10)*.266
            b.box('Lobby_Mailboxes',(x,-1.09,zz),(.393,.18,.238),honey)
            b.box('Lobby_Mailslots',(x,-1.187,zz+.046),(.21,.013,.020),bronze)
        for j in range(8):
            x=3.40+j*.63
            b.box('Lobby_Parcel_lockers',(x,1.40,1.30),(.61,.48,1.94),civic)
            b.box('Lobby_Locker_latches',(x+.20,1.145,1.46),(.055,.039,.105),inox)
        washroom(b,'Podium_WC',-7.5,-4.65,2.5,5.0,z)
        for j in range(6):
            x=3.36+j*.85
            for y in [4.62,5.24]:rod(b,'Podium_Cycle_stands',(x,y,z),(x,y,z+.77),.030,inox)
            rod(b,'Podium_Cycle_stands',(x,4.62,z+.77),(x,5.24,z+.77),.030,inox)
UPPER_WEST=-5.10
def garden_tree(b,n,x,y,z,height,rand):
    # Dense inner foliage gives each crown volume, with individual leaves on the outer twigs.
    trunk=(x+.09,y+.04,z+height*.49)
    b.rod(n+'_Trunk',(x,y,z),trunk,.102,walnut,9,.065)
    for j in range(8 if b.near else 6):
        angle=2.40*j;reach=height*(.22 if j<6 else .13)
        xx=x+reach*math.cos(angle);yy=y+reach*math.sin(angle)
        zz=z+height*(.66+.053*(j%5))
        b.rod(n+'_Limbs',(x+.06,y+.04,z+height*(.36+.035*j)),(xx,yy,zz),.051,walnut,7,.018)
        ring=8 if b.near else 6
        rad=height*rand.uniform(.18,.235)
        verts=[(xx,yy,zz-rad*.75)]
        for i,(width,level) in enumerate([(.78,-.39),(1,.08),(.76,.48)]):
            for t in range(ring):
                a=math.tau*(t+.24*(i%2))/ring
                r=rad*width*rand.uniform(.88,1.11)
                verts.append((xx+r*math.cos(a),yy+r*math.sin(a),zz+rad*level))
        verts.append((xx,yy,zz+rad*.76))
        faces=[]
        for t in range(ring):
            u=(t+1)%ring
            faces.append((0,1+u,1+t))
            for i in range(2):
                a=1+i*ring
                faces.append((a+t,a+u,a+ring+u,a+ring+t))
            faces.append((1+ring*2+t,1+ring*2+u,len(verts)-1))
        col=leaf[j%len(leaf)]
        b.mesh(n+'_Crown',verts,faces,col)
        if b.near:leafball(b,n+'_Leaf_tips',xx,yy,zz,rad*1.18,rand,65,leaf)

def raised_bed(b,n,a,d,lo,hi,z,rand,trees=()):
    rounded(b,n+'_Curved_planter',(a+d)/2,(lo+hi)/2,z,d-a,hi-lo,.47,.30,honed)
    rounded(b,n+'_Soil',(a+d)/2,(lo+hi)/2,z+.47,d-a-.14,hi-lo-.14,.035,.26,soil)
    nx=max(1,round((d-a)/.87));ny=max(1,round((hi-lo)/.83))
    for i in range(nx):
        for j in range(ny):
            xx=a+(d-a)*(i+.5)/nx; yy=lo+(hi-lo)*(j+.5)/ny
            greenery(b,n+'_Underplanting',xx,yy,z+.50,.47,.55+.35*rand.random(),rand,(i+j)%3==0)
    for x,y,h in trees:
        height=min(h,2.08) if z==crown else h
        garden_tree(b,n+'_Trees',x,y,z+.50,height,rand)

def bench(b,n,x,y,z,width):
    for off in (-.28,.28):
        b.box(n+'Feet',(x+off*width,y,z+.24),(.12,.46,.48),pv_frame)
    for j in range(5):
        b.box(n+'Oak_seat',(x,y-.23+j*.115,z+.495),(width,.096,.065),oak)
    for j in range(3):
        b.box(n+'Oak_back',(x,y+.25,z+.63+j*.12),(width,.068,.095),oak)
    for off in (-.28,.28):
        b.box(n+'Back_brackets',(x+off*width,y+.26,z+.57),(.065,.06,.61),pv_frame)

def stair_head(b,n,left,right,z,exitx):
    for x in (left,right):partition(b,n,'x',x,-.57,4.31,z,2.35,-.04 if x==exitx else None)
    for y in (-.57,4.3):rectwall(b,n,'y',y,left,right,z,z+2.35,stone,.14)
    box(b,n+'Cap',left-.10,right+.10,-.67,4.41,z+2.35,z+2.44,trim)
    box(b,n+'Landing',left,right,-.55,.44,z-.15,z,trav)
    # A shallow planted roof and vertical wood rainscreen soften the stair enclosure.
    box(b,n+'Sedum_bed',left+.04,right-.04,-.48,4.22,z+2.445,z+2.52,leaf[2])
    rand=random.Random(935)
    for i in range(3):
        for j in range(8):
            greenery(b,n+'Sedum',left+.44+.71*i,-.20+j*.55,z+2.52,.36,.20,rand,j%3==0)
    for y in (-.65,4.38):
        for j in range(16):
            xx=left+.05+(right-left-.10)*j/15
            b.box(n+'Wood_battens',(xx,y,z+1.18),(.054,.06,2.31),oak)

def lower_garden(b,z):
    rand=random.Random(284)
    stair_head(b,'Sky_garden_lower_stair',-12.21,-9.79,z,-9.79)
    for axis,t,a,d in [('x',L,F,B),('y',F,L,UPPER_WEST),('y',B,L,UPPER_WEST)]:
        parapet(b,'Sky_garden_Guard',axis,t,a,d,z+.04)
    raised_bed(b,'Sky_garden_Street',-12.29,-5.38,F+.23,F+2.06,z,rand,
               [(-11.05,-6.23,2.61),(-6.99,-6.15,2.06)])
    raised_bed(b,'Sky_garden_North',-12.24,-5.48,5.94,7.34,z,rand,[(-10.02,6.62,2.42)])
    bench(b,'Sky_garden_',-9.31,-4.40,z,3.12)
    for x in (-11.8,-7.24):
        for y in (-4.91,-2.32):
            b.box('Sky_garden_Pergola_posts',(x,y,z+1.31),(.10,.12,2.62),pv_frame)
    for y in (-4.91,-2.32):b.box('Sky_garden_Pergola_rails',(-9.52,y,z+2.61),(4.79,.14,.14),pv_frame)
    for i in range(18):b.box('Sky_garden_Timber_louvres',(-11.86+i*.276,-3.615,z+2.72),(.09,2.89,.13),oak)
    # Connect the stairs via a sheltered, step-free landing on the north side of the pergola.
    for x in (-8.68,-7.58,-6.48):
        box(b,'Sky_garden_Paving',x-.53,x+.53,-1.25,1.24,z+.003,z+.019,honed)

def upper_storey(b,k,z):
    n=f'Level{k:02d}_';l=UPPER_WEST;r=R
    f=-6.02 if k<10 else -5.40
    lower_f=F if k==8 else (-6.02 if k==10 else f)
    holes=[(-4.65,-2.23,-.52,4.28),(9.79,12.21,-.52,4.28),(-2.08,2.08,.86,3.05)]
    if k==8:
        # The upper west stair begins on this terrace. The lower west stair arrives through its own opening.
        holes[0]=(-12.21,-9.79,-.52,4.28)
    deck(b,n+'Floor',L if k==8 else l,r,lower_f,B,z,holes)
    for axis,t,a,d in [('x',l,f,B),('x',r,f,B),('y',B,l,r)]:
        rectwall(b,n+'Ribbon',axis,t,a,d,z-.18,z+.04,trim,.20)
    frontage=[(l,.35),(.35,5.84),(5.84,r)]
    for idx,(a,d) in enumerate(frontage):
        glazing(b,n+'Sliding_suite_doors','y',f+.30,a+.11,d-.11,z+.02,rise-.21,-1,True,True)
        rectwall(b,n+'Suite_blade','x',a+.045,f-.15,f+.51,z,z+rise-.15,trim,.13)
        pv_balcony(b,n+'Veranda_',a+.065,d-.065,f+.22,z,1.87 if idx!=1 or k==8 else 1.23)
        if b.near:
            armchair(b,n+'Veranda_chairs',a+1.02,f-.30,z+.046)
            lowtable(b,n+'Veranda_tables',a+1.89,f-.40,z+.046,.27)
    for x in (l,r):
        for a,d in [(f,-1.00),(-1.00,.82),(.82,4.43),(4.43,B)]:
            glazing(b,n+'Corner_glass','x',x,a+.055,d-.055,z+.10,rise-.32,1 if x>0 else -1,k==8 and x==l and a==-1.0,True)
        for y in [f,-1,.82,4.43,B]:
            rectwall(b,n+'Corner_posts','x',x,y-.065,y+.065,z,z+rise-.13,pv_frame,.15)
    for a,d in [(l,1.65),(1.65,4.36),(4.36,8.91),(8.91,r)]:
        glazing(b,n+'Garden_elevation','y',B-.07,a+.06,d-.06,z+.18,rise-.43,1,False,True)
    if k==8:lower_garden(b,z)
    circulation(b,n,z,rise,last=k==10,upper=True,transfer=k==8)
    if not b.near:return
    for j,((a,d),ct) in enumerate(zip(frontage,[2,2,3]),1):
        x=a+.68; yf=f+.42; divider=a+ct*1.02+.74
        partition(b,n+'Suite_entries','y',-.58,a,d,z,2.89,d-.78)
        if j>1:partition(b,n+'Party_wall','x',a,yf,-.58,z,2.89)
        rectwall(b,n+'Oak_sleeping_screen','x',divider,yf,yf+.96,z,z+2.25,oak,.075)
        for i in range(ct):
            mattress(b,n+f'Flat{j}_Bed{i+1}',x+i*1.03,yf+1.15,z,j+i+k)
        washroom(b,n+f'Flat{j}_Bath',a+.09,divider-.07,-2.81,-.64,z,'east')
        kitchen(b,n+'Kitchen',d-.39,-2.37,z,1.44,'x')
        armchair(b,n+'Sofa',divider+.70,yf+.69,z)
    for j,(a,d) in enumerate([(l,4.36),(4.36,r)],4):
        door=3.10 if j==4 else 6.70
        partition(b,n+'Hall_entry','y',.85,max(2.11,a),min(d,9.74),z,2.89,door)
        if j==5:partition(b,n+'Rear_party_wall','x',a,.86,B,z,2.89)
        # Both rear suites have two twin rooms facing the garden elevation.
        for i in range(2):
            x=a+.62+i*2.65
            for t in range(2):mattress(b,n+f'Flat{j}_Bed{i*2+t+1}',x+1.27*t,6.51,z,j+i+t)
            partition(b,n+'Twin_room','y',5.37,x-.57,x+2.01,z,2.89,x+.77)
            partition(b,n+'Twin_wall','x',x+2.02,5.37,B,z,2.89)
        washroom(b,n+f'Flat{j}_Bath',d-1.77,d-.10,5.25,7.47,z,'south')
        kitchen(b,n+'Rear_galley',3.94 if j==4 else 9.19,2.76,z,1.56,'x')
        armchair(b,n+'Rear_lounge',d-1.05,4.66,z)
def rooftop(b):
    z=crown; l=UPPER_WEST; r=R; f=-5.40
    deck(b,'Roof_Garden_deck',l,r,f,B,z,[(9.79,12.21,-.52,4.28),(-2.08,2.08,.86,3.05)])
    for axis,t,a,d in [('y',B,l,r),('y',f,l,r),('x',l,f,B),('x',r,f,B)]:
        parapet(b,'Roof_Garden_guard',axis,t,a,d,z)
        rectwall(b,'Roof_Parapet_ribbon',axis,t,a,d,z-.20,z+.04,trim,.20)
    stair_head(b,'Roof_Garden_stair',9.79,12.21,z,9.79)
    # Both lifts open directly onto the roof promenade below their compact overrun.
    for x in (-1.04,1.04):
        for xx in (x-.99,x+.99):rectwall(b,'Roof_Lift_core','x',xx,.89,3.04,z,z+2.62,stone)
        rectwall(b,'Roof_Lift_core','y',3.04,x-.99,x+.99,z,z+2.62,stone)
        for sg in (-1,1):
            rectwall(b,'Roof_Lift_portals','y',.88,x+sg*.815-.156,x+sg*.815+.156,z,z+2.62,stone,.17)
            mid=x+sg*.325
            rectwall(b,'Roof_Lift_doors','y',.895,mid-.316,mid+.316,z,z+2.22,inox,.06)
        rectwall(b,'Roof_Lift_header','y',.88,x-.67,x+.67,z+2.22,z+2.62,stone,.17)
    box(b,'Roof_Lift_cap',-2.14,2.14,.70,3.20,z+2.60,z+2.72,trim)
    # A low service cabinet is reached from the stair, behind a louvred enclosure.
    box(b,'Roof_Mechanical',5.66,7.66,3.32,4.64,z+.11,z+1.20,inox)
    for x in (6.14,7.20):
        b.rod('Roof_Extract',(x,3.99,z+1.20),(x,3.99,z+1.27),.36,pv_frame,14)
    for j in range(8):
        zz=z+.16+j*.185
        for xx in (5.47,7.86):b.box('Roof_Plant_louvres',(xx,3.97,zz),(.083,1.73,.112),honey)
        b.box('Roof_Plant_louvres',(6.665,4.81,zz),(2.47,.085,.112),honey)
    rand=random.Random(412)
    raised_bed(b,'Roof_Garden_Southgrove',l+.24,1.72,f+.20,f+1.78,z,rand,
               [(-3.70,-4.30,2.52),(.19,-4.18,2.30)])
    raised_bed(b,'Roof_Garden_Eastgrove',6.02,12.20,f+.22,f+2.08,z,rand,
               [(7.19,-4.15,2.12),(10.76,-4.03,2.48)])
    raised_bed(b,'Roof_Garden_Rearborder',l+.25,12.22,6.01,7.30,z,rand,
               [(-3.60,6.62,2.35),(2.66,6.65,2.20),(10.19,6.66,2.35)])
    raised_bed(b,'Roof_Garden_Herbbed',l+.20,l+1.46,-1.71,3.85,z,rand)
    raised_bed(b,'Roof_Garden_Meadow',3.12,6.45,.36,2.16,z,rand,[(5.31,1.27,1.88)])
    # Freestanding timber seats, a solar shade and an open east-west walking loop.
    for x,y,w in [(-1.85,-2.70,2.60),(8.20,-2.61,2.62),(2.80,5.33,2.22)]:
        bench(b,'Roof_Garden_',x,y,z,w)
    for x in (2.56,5.10):
        for y in (-4.73,-1.93):
            b.box('Roof_Pergola_post',(x,y,z+1.19),(.115,.12,2.38),pv_frame)
    solar_canopy(b,'Roof_Garden_Solar_pergola',2.23,5.40,-5.00,-1.63,z+2.49,.066,3,3)
    armchair(b,'Roof_Garden_Reading_seats',3.26,-3.46,z)
    armchair(b,'Roof_Garden_Reading_seats',4.57,-3.46,z)
    lowtable(b,'Roof_Garden_Coffee',3.91,-4.05,z,.28)
    for i in range(12):
        x=l+.23+i*1.42
        box(b,'Roof_Garden_Promenade',x,x+1.40,-1.61,-.69,z+.002,z+.018,honed)

def site(b):
    rand=random.Random(762)
    box(b,'Site_Structure',-14.97,14.97,-9.97,9.97,0,.137,basalt)
    # Paving follows the entire plot perimeter, leaving a level approach at the centre.
    for x1,x2,y1,y2 in [(-14.94,14.94,-9.94,-8),(-14.94,14.94,8,9.94),(-14.94,-13,-8,8),(13,14.94,-8,8)]:
        nx=max(1,round((x2-x1)/1.12));ny=max(1,round((y2-y1)/.91))
        for i in range(nx):
            for j in range(ny):
                dx=(x2-x1)/nx;dy=(y2-y1)/ny
                box(b,'Site_Travertine_flags',x1+i*dx+.007,x1+(i+1)*dx-.007,y1+j*dy+.007,y1+(j+1)*dy-.007,.138,base,trav)
    for sg in [-1,1]:
        a,d=sorted((sg*9.26,sg*14.36))
        railing_garden(b,'Site_Forecourt_beds',a,d,-8.92,base,rand)
        urn(b,'Site_Olive_urn',sg*6.0,-8.52,base,.57,.68)
        olive(b,'Site_Olives',sg*6.0,-8.52,base+.70,2.23,rand)
        for y in [-5.40,-2.97,3.90,6.56]:
            box(b,'Site_Raised_beds',sg*14.02-.48,sg*14.02+.48,y-.86,y+.86,base,base+.23,honed)
            greenery(b,'Site_Side_gardens',sg*14.02,y,base+.24,.57,.68,rand,True)
        for x in (sg*4.40,sg*8.73):
            b.box('Site_Bollards',(x,-9.48,.64),(.14,.14,.84),bronze)
            b.box('Site_Bollard_light',(x,-9.552,.94),(.093,.014,.16),lamp)
    for i in range(6):
        x=-12+(i%3-1)*.54;zz=.65+.6*(i//3)
        rod(b,'Services_Utility_bank',(x,9.47,zz),(x,9.95,zz),.057,inox)
        rod(b,'Services_ID_bands',(x,9.75,zz),(x,9.82,zz),.069,[brass,civic,bronze][i%3])
    box(b,'Services_Backplate',-12.75,-11.24,9.36,9.48,.21,1.39,bronze)
    box(b,'Services_Underfloor_duct',-12.8,-10.8,8.02,9.40,base,base+.030,basalt)
    box(b,'Services_Meter_recess',-11.9,-10.55,7.97,8.26,.34,1.73,civic)
    for i in range(3):
        x=-11.72+i*.39
        rod(b,'Services_Feeds',(x,8.27,.21),(x,8.27,.77),.041,inox)
        rod(b,'Services_Feeds',(x,8.27,.77),(x,8.10,.77),.041,inox)


def export_lod(b):
    b.finish()
    bpy.ops.object.select_all(action='DESELECT')
    for original in b.col.objects:
        obj=original.copy()
        obj.data=original.data.copy()
        scene.collection.objects.link(obj)
        obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.join()
    obj.name='DenseHousingG3_'+b.lod
    obj.data.calc_loop_triangles()
    bounds=[[round(fn(v.co[i] for v in obj.data.vertices),3) for i in range(3)] for fn in (min,max)]
    assert all(a>=b for a,b in zip(bounds[0],[-15,-10,0])) and all(a<=b for a,b in zip(bounds[1],[15,10,39])),bounds
    return obj,dict(triangles=len(obj.data.loop_triangles),bounds=bounds)

metrics={};collections=[];exports=[]
for lod in ('near','medium','far'):
    b=HousingMesh(lod,'Luxury_apartments',uv)
    site(b)
    podium(b)
    for k in range(1,11):
        z=first+(k-1)*rise
        if k<8:
            suite_shell(b,k,z)
            circulation(b,f'Level{k:02d}_',z,rise)
            suites(b,k,z)
        else:
            upper_storey(b,k,z)
    rooftop(b)
    obj,metrics[lod]=export_lod(b)
    collections.append(b.col)
    exports.append(obj)
near=collections[0]
beds=[]
for k in range(1,11):
    counts=[sum(o.name.startswith(f'Level{k:02d}_Flat{j}_Bed') and o.name.endswith('_Mattress') for o in near.objects) for j in range(1,6)]
    assert counts==[2,2,3,4,4],counts
    beds.append(sum(counts))
assert metrics['near']['triangles']>metrics['medium']['triangles']>metrics['far']['triangles']
bpy.ops.object.select_all(action='DESELECT')
for obj in exports:obj.select_set(True)
bpy.context.view_layer.objects.active=exports[0]
bpy.ops.export_scene.gltf(filepath=str(out/'dense_housing_g3.glb'),export_format='GLB',use_selection=True,export_animations=False)
for obj in exports:bpy.data.objects.remove(obj,do_unlink=True)
for col in collections[1:]:
    col.hide_render=True
    col.hide_viewport=True
report=dict(plot_m=[30,20],tiles=[15,10],flats_per_floor=[5]*10,beds_per_flat=[2,2,3,4,4],beds_per_floor=beds,sleep_capacity=sum(beds),lods=metrics)
(out/'dense_housing_g3_metrics.json').write_text(json.dumps(report,indent=2)+'\n')

def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
scene.world=bpy.data.worlds.new('Warm architectural daylight')
scene.world.use_nodes=True
sky=scene.world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.87,.86,.83,1)
sky.inputs[1].default_value=.56
for loc,power,size in [((-16,-26,36),8500,15),((16,-14,26),5500,13),((5,22,38),8500,14)]:
    bpy.ops.object.light_add(type='AREA',location=loc);obj=bpy.context.object
    obj.data.energy=power;obj.data.shape='DISK';obj.data.size=size;aim(obj,(0,0,15))
bpy.ops.object.light_add(type='SUN',location=(-12,-19,29));obj=bpy.context.object
obj.data.energy=1.49;obj.data.angle=.15;aim(obj,(0,0,0))
def point(x,y,z,power):
    bpy.ops.object.light_add(type='POINT',location=(x,y,z));obj=bpy.context.object
    obj.data.energy=power;obj.data.color=(1,.79,.54);obj.data.shadow_soft_size=.47
for x in (-8,0,8):point(x,-5.20,3.64,220)
for k in range(1,11):
    l,r,f=span(k)
    for x in (-10,-2.1,10):point(x,max(-5.45,f+1.42)+.61,first+(k-1)*rise+2.66,72)
bpy.ops.mesh.primitive_plane_add(size=500,location=(0,0,-.013))
bpy.context.object.data.materials.append(finish('Studio_floor',(.84,.79,.71)))
bpy.ops.object.camera_add()
cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_percentage=100
def pose(loc,target,scale,width,height):
    cam.location=loc;aim(cam,target);cam.data.ortho_scale=scale
    scene.render.resolution_x=width;scene.render.resolution_y=height
def render(name,*view):
    pose(*view)
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
hero=((-32,-61,43),(0,-.36,18.3),51.6,1260,1580)
pose(*hero);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'dense_housing_g3.blend'),compress=True)
render('overview',*hero)
render('terraces-and-crown',(-19,-38,50),(0,-.4,31.30),34.9,1540,1180)
render('roof-garden',(-23,-21,72),(.4,.30,32.80),35.7,1560,1200)
render('entrance-and-loggias',(8.0,-34,8.35),(0,-6.18,4.88),23.7,1480,960)
render('reverse',(26,48,37),(0,.20,18.50),50.6,1260,1580)
for obj in near.objects:
    obj.hide_render=not obj.name.startswith('Level04_') or 'Warm_soffits' in obj.name
render('typical-floor',(0,-6.8,66),(0,0,first+3*rise+.75),29.7,1530,1040)
print('LUXURY_APARTMENTS_READY',report,flush=True)
