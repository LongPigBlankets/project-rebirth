"""Build the five-storey Modern Apartments review source, game meshes and renders."""
import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from housing_mesh import HousingMesh

parser = argparse.ArgumentParser()
parser.add_argument('--output', type=Path, required=True)
out = parser.parse_args(sys.argv[sys.argv.index('--') + 1:]).output.resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
uv = {}
rng = np.random.default_rng(7245)
N=768
ygrid,xgrid=np.indices((N,N))/N

def noise(nx,ny):
    a=rng.normal(size=(ny,nx))
    x=xgrid*nx;y=ygrid*ny
    i=x.astype(int);j=y.astype(int);u=x-i;v=y-j
    u=u*u*(3-2*u);v=v*v*(3-2*v)
    return (1-v)*(a[j,i]*(1-u)+a[j,(i+1)%nx]*u)+v*(a[(j+1)%ny,i]*(1-u)+a[(j+1)%ny,(i+1)%nx]*u)

def tex(m,name,pixels,data=False):
    im=bpy.data.images.new(name,width=N,height=N,alpha=False)
    if data: im.colorspace_settings.name='Non-Color'
    buf=np.ones((N,N,4),np.float32);buf[:,:,:3]=np.clip(pixels,0,1)
    im.pixels.foreach_set(buf.ravel());im.pack()
    node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=im
    return node

def mat(name,color,kind='',scale=2,rough=.74,metal=0,alpha=1,glow=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    base=tuple(((np.array(color)+.055)/1.055)**2.4)+(alpha,)
    shader=m.node_tree.nodes.get('Principled BSDF')
    for prop,value in [('Base Color',base),('Roughness',rough),('Metallic',metal),('Alpha',alpha)]:
        shader.inputs[prop].default_value=value
    m.diffuse_color=base
    if glow:
        shader.inputs['Emission Color'].default_value=base
        shader.inputs['Emission Strength'].default_value=glow
    if kind:
        fine=rng.normal(size=(N,N)); sm=noise(10,8); broad=noise(4,4)
        tone=.019*fine+.015*sm+.01*broad
        pix=np.array(color)+tone[:,:,None]
        if kind=='brick':
            # Stretcher bond with a slightly irregular arris and individual kiln tones.
            rows,cols=24,8
            vy=(ygrid+.0006*noise(55,71))*rows
            row=np.floor(vy).astype(int)%rows
            vx=(xgrid+.0006*noise(55,56))*cols+(row%2)*.5
            col=np.floor(vx).astype(int)%cols
            fx=vx%1;fy=vy%1
            tones=rng.normal(0,.043,(rows,cols))[row,col]
            reds=rng.normal(0,.030,(rows,cols))[row,col]
            edge=np.minimum(np.minimum(fx,1-fx)/cols,np.minimum(fy,1-fy)/rows)
            face=np.clip((edge-.0011)/.0023,0,1)
            clay=np.array(color)+(tone+tones+.013*noise(93,61))[:,:,None]+reds[:,:,None]*np.array([.85,.19,-.28])
            pix=clay*face[:,:,None]+(np.array([.59,.531,.46])+tone[:,:,None])*(1-face[:,:,None])
            h=face*.85+.042*fine
            dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.63;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.63
            norma=np.stack((-dx,-dy,np.ones_like(dx)),axis=2);norma/=np.linalg.norm(norma,axis=2,keepdims=True)
            im=tex(m,name+'_normal',norma*.5+.5,True)
            normal=m.node_tree.nodes.new('ShaderNodeNormalMap')
            m.node_tree.links.new(im.outputs['Color'],normal.inputs['Color']);m.node_tree.links.new(normal.outputs['Normal'],shader.inputs['Normal'])
        if kind=='cast':
            pores=np.maximum(0,noise(270,220)-1.3)
            pix+=(.009*noise(82,8)-.064*pores)[:,:,None]
        if kind=='grain':pix+=(.032*noise(9,150)+.017*np.sin(math.tau*(ygrid*55+.19*sm)))[:,:,None]
        if kind=='lawn':pix+=(.055*fine+.043*noise(150,90)+.03*broad)[:,:,None]
        if kind=='roof':pix+=(.027*noise(195,170)+.023*fine)[:,:,None]
        m.node_tree.links.new(tex(m,name+'_colour',pix).outputs['Color'],shader.inputs['Base Color'])
        uv[m]=scale
    return m

brick=mat('Kiln_fired_stretcher_brick',(.59,.365,.252),'brick',1.92)
cast=mat('Ivory_boardmarked_concrete',(.752,.721,.658),'cast',2.73)
sill=mat('Weathered_precast_sills',(.594,.574,.52),'cast',2.15)
floor=mat('Sandstone_terrazzo',(.68,.643,.56),'cast',2.12)
zinc=mat('Galvanised_cappings',(.465,.47,.447),rough=.51,metal=.42)
roof=mat('Bituminous_roof',(.37,.366,.36),'roof',2.40)
frame=mat('Graphite_window_frames',(.220,.237,.222),rough=.43,metal=.49)
railmat=mat('Sage_grey_balustrade',(.339,.361,.318),rough=.49,metal=.43)
steel=mat('Galvanised_steel_furniture',(.536,.55,.526),rough=.44,metal=.53)
wood=mat('Oiled_oak',(.569,.414,.282),'grain',1.15)
plaster=mat('Warm_lime_plaster',(.833,.798,.724))
glass=mat('Clear_glazing',(.65,.73,.735),rough=.15,metal=.02,alpha=.085)
darkglass=mat('Distant_sash_glass',(.323,.367,.349),rough=.27,metal=.21)
civic=mat('Blue_grey_entry_enamel',(.30,.382,.393),rough=.54,metal=.25)
gold=mat('Brass_fittings',(.64,.52,.34),rough=.39,metal=.55)
light=mat('Opal_diffuser',(.98,.81,.51),rough=.32,glow=2)
china=mat('Glazed_porcelain',(.91,.896,.836),rough=.26)
slate=mat('Tiled_wet_room',(.51,.554,.53),'cast',1.2)
fabric=[mat('Upholstery_'+str(i),v) for i,v in enumerate([(.78,.734,.634),(.493,.57,.516),(.513,.582,.635),(.706,.478,.373),(.68,.628,.49)])]
terra=mat('Clay_pots',(.658,.40,.279))
earth=mat('Compost',(.32,.281,.217))
lawn=mat('Grass_mix',(.46,.485,.31),'lawn',1.5)
foliage=[mat('Foliage_'+str(i),v) for i,v in enumerate([(.284,.375,.202),(.398,.477,.232),(.508,.55,.298),(.338,.433,.272),(.479,.504,.252)])]
blossom=[mat('Flowers_'+str(i),v) for i,v in enumerate([(.817,.569,.609),(.907,.82,.674),(.705,.613,.707)])]
rubber=mat('Cycle_tyres',(.182,.183,.163))
L,R,F,B=-12.5,12.5,-7,8
core=2.28
base=.22
storey=3.27
levels=[base+i*storey for i in range(5)]
roof_level=base+5*storey

def box(b,n,x1,x2,y1,y2,z1,z2,m):
    b.box(n,((x1+x2)/2,(y1+y2)/2,(z1+z2)/2),(x2-x1,y2-y1,z2-z1),m)
def beam(b,n,a,d,w,h,m):
    a,d=Vector(a),Vector(d);axis=(d-a).normalized()
    u=axis.cross(Vector((0,0,1)))
    if u.length<.01:u=Vector((1,0,0))
    u.normalize();v=axis.cross(u).normalized()
    vs=[p+u*i*w/2+v*j*h/2 for p in (a,d) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    b.mesh(n,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def bar(b,n,a,d,r,m):
    b.rod(n,a,d,r,m,8 if b.near else 6)
def guard(b,n,a,d,pickets=False):
    length=(Vector(d)-Vector(a)).length
    for h,r in [(1.04,.031),(.11,.019)]:
        bar(b,n,tuple(Vector(a)+Vector((0,0,h))),tuple(Vector(d)+Vector((0,0,h))),r,railmat)
    count=max(1,math.ceil(length/(1.27 if not b.far else 2.55)))
    for i in range(count+1):
        v=Vector(a).lerp(Vector(d),i/count);b.box(n,(v.x,v.y,v.z+.52),(.044,.044,1.04),railmat)
    if not b.far:
        count=math.ceil(length/(.17 if pickets else .36))
        for i in range(1,count):
            v=Vector(a).lerp(Vector(d),i/count)
            b.box(n,(v.x,v.y,v.z+.565),(.022,.022,.93),railmat)

def wall(b,n,axis,at,start,end,z,height,holes,m,sign=1):
    """Build real openings. Local u runs along the facade, local v points outdoors."""
    def part(label,u,v,h,w,depth,hh,material):
        xyz=(u,at+sign*v,z+h) if axis=='y' else (at+sign*v,u,z+h)
        dims=(w,depth,hh) if axis=='y' else (depth,w,hh)
        b.box(n+label,xyz,dims,material)
    edges=sorted({start,end,*[du for u,w,h,hh,k in holes for du in (u-w/2,u+w/2)]})
    for l,r in zip(edges,edges[1:]):
        centre=(l+r)/2
        opening=next((o for o in holes if abs(o[0]-centre)<o[1]/2),None)
        ranges=[(0,height)] if not opening else [(0,opening[2]),(opening[2]+opening[3],height)]
        for lo,hi in ranges:
            if hi-lo>.003:part('_wall',centre,0,(hi+lo)/2,r-l,.18,hi-lo,m)
    for j,(u,w,h,hh,kind) in enumerate(holes):
        if kind=='passage':continue
        if kind=='solid':
            part('_doors',u,-.033,h+hh/2,w-.025,.062,hh-.025,wood)
            part('_handles',u+w*.34,.025,h+.98,.11,.055,.03,steel)
        else:
            pane=glass if b.near or kind=='stair' else darkglass
            part('_glazing',u,-.022,h+hh/2,w-.04,.016,hh-.04,pane)
        bars=max(1,round(w/(1.06 if kind!='stair' else 1.15)))
        for i in range(bars+1):
            part('_frames',u-w/2+i*w/bars,.022,h+hh/2,.058 if i in (0,bars) else .036,.095,hh,frame)
        for hz in (h+.026,h+hh-.027):
            part('_frames',u,.022,hz,w,.096,.052,frame)
        if kind=='win':
            part('_vents',u,.027,h+hh*.72,w,.083,.032,frame)
            part('_sills',u,.072,h-.034,w+.14,.29,.078,sill)
        if kind=='entry':
            for sg in (-1,1):part('_pulls',u+sg*.12,.105,h+1.14,.032,.068,.46,steel)
        if b.near and kind in ('win','slider'):
            for sg in (-1,1):
                for i in range(5+(j*3+int(z))%5):
                    part('_curtains',u+sg*(w/2-.045-i*.055),-.145-(i%2)*.028,h+hh*.50,.063,.042,hh-.105,fabric[0 if j%3 else 4])
            if j%3==int(z)%3:
                part('_blind',u,-.17,h+hh*.82,w-.10,.034,hh*.29,fabric[0])

def divide(b,n,axis,at,a,d,z,opening=None,height=2.91):
    holes=[] if opening is None else [(opening,.90,0,2.13,'passage')]
    wall(b,n,axis,at,a,d,z,height,holes,plaster)

def slab(b,k,z):
    n=f'Storey{k+1}_'
    # Both stairs pass through genuine openings in the floor plates.
    if k==0:
        box(b,n+'Deck',L,R,F,B,z-.18,z,floor)
    else:
        for x1,x2,y1,y2 in [(L,-core,F,-.46),(core,R,F,-.46),(L,R,-.46,1.06),
                (L,9.48,1.06,B),(9.48,R,6.16,B)]:
            box(b,n+'Deck',x1,x2,y1,y2,z-.19,z,floor)
    for x in (L+.115,-core-.085,core+.085,R-.115):
        b.box('Frame_Street_columns',(x,F+.115,z+storey/2),(.26,.28,storey),cast)
    for x in (L+.1,R-.1):
        for y in (-.35,B-.12):
            b.box('Frame_Side_columns',(x,y,z+storey/2),(.22,.25,storey),cast)
    b.box('Frame_Floor_bands',(0,B,z+storey-.115),(R-L+.05,.265,.34),cast)
    for x1,x2 in ((L-.025,-core),(core,R+.025)):
        box(b,'Frame_Floor_bands',x1,x2,F-.1325,F+.1325,z+storey-.285,z+storey+.055,cast)
    b.box('Frame_Stair_transom',(0,F+.04,z+storey-.055),(core*2,.12,.11),frame)
    for x in (L,R):
        b.box('Frame_Return_bands',(x,(F+B)/2,z+storey-.115),(.24,B-F,.34),cast)
    if b.near:
        for x in [-9.15,-5.65,5.65,9.15]:
            b.box('Frame_Casting_joint',(x,F-.136,z+storey-.119),(.014,.006,.302),sill)
        for side in (-1,1):
            for x in [side*4.2,side*9.9]:
                b.rod('Frame_Soffit_light',(x,-6.14,z+storey-.211),(x,-6.14,z+storey-.193),.092,light,12)

def shell(b,k,z):
    n=f'Envelope{k+1}';height=storey-.16
    for sign in (-1,1):
        outer=12.38
        # Two twin rooms and a larger living-room opening share each loggia.
        coords=[(sign*11.0,1.96,.65,1.79,'win'),(sign*8.22,2.13,.53,1.90,'win'),
                (sign*4.68,3.22,.025,2.52,'slider')]
        a,d=(core,outer) if sign>0 else (-outer,-core)
        face=F+.1 if k==0 and sign==-1 else -5.39
        if k==0 and sign==-1:coords[-1]=(sign*4.67,2.88,.72,1.69,'win')
        wall(b,n+'_South','y',face,a,d,z,height,coords,brick,-1)
        if k:
            guard(b,n+'_Balcony_rails',(a+.11,F+.16,z+.015),(d-.11,F+.16,z+.015),True)
            # Weatherproof party screens at the loggia ends enclose the recess.
            for x in (a+.04,d-.04):
                box(b,n+'_Balcony_return',x-.065,x+.065,F+.14,face,z,z+height,cast)
            if b.near:
                for x in (a+.36,d-.37):
                    b.box(n+'_Scuppers',(x,F+.24,z+.022),(.21,.14,.025),frame)
    for x,sign in [(L,-1),(R,1)]:
        holes=[(y,1.34,.93,1.72,'win') for y in (-3.58,3.79,6.34)]
        if x==R:
            holes=[(-3.66,1.40,.89,1.66,'win'),(4.11,.84,.88,1.58,'win')]
            if k==0:holes.append((.29,1.19,0,2.27,'entry'))
        wall(b,n+'_Ends','x',x,F+.17,B-.10,z,height,holes,brick,sign)
    rear_width=(9.48-L)/3
    holes=[]
    for i in range(3):
        x=L+rear_width*i
        holes.extend([(x+rear_width*.25,1.75,.88,1.72,'win'),(x+rear_width*.75,1.75,.88,1.72,'win')])
    holes.append((11,1.18,.96,1.34,'win') if k else (11,1.24,0,2.26,'solid'))
    wall(b,n+'_Rear','y',B,L+.1,R-.1,z,height,holes,brick)
    opening=(0,4.12,0,storey-.11,'stair') if k else (0,2.92,0,2.93,'entry')
    wall(b,n+'_Stair_facade','y',F+.035,-core+.07,core-.07,z,storey-.09,[opening],cast,-1)
    # Continuous skin across the hall-side walls of the primary core.
    for x in (-core,core):
        box(b,n+'_Core_side',x-.076,x+.076,F+.19,-.45,z,z+height,plaster)
    if k==0:
        box(b,n+'_Door_canopy',-2.50,2.50,-7.57,-6.90,z+2.93,z+3.07,cast)
        for x in (-1.12,1.12):
            b.rod('Lobby_Downlights',(x,-7.29,z+2.911),(x,-7.29,z+2.93),.084,light,12)

def stairs(b,k,z):
    n=f'Storey{k+1}_'
    # The glazed return stair runs across the facade. Its east landing opens into the hall.
    if k:
        box(b,n+'Main_landing',1.18,core-.08,F+.15,-.45,z-.16,z,floor)
        for lo,hi in ((F+.18,-5.54),(-2.56,-.47)):
            guard(b,n+'Landing_guard',(1.19,lo,z),(1.19,hi,z))
    box(b,n+'Main_half_landing',-core+.08,-1.18,-5.55,-2.54,z+storey/2-.15,z+storey/2,floor)
    guard(b,n+'Half_landing_rail',(-2.16,-5.49,z+storey/2),(-2.16,-2.58,z+storey/2))
    for y,x0,x1,h in [(-4.84,1.18,-1.18,z),(-3.27,-1.18,1.18,z+storey/2)]:
        step=(x1-x0)/10
        for j in range(10):
            top=h+(j+1)*storey/20
            b.box(n+'Main_steps',(x0+(j+.5)*step,y,top-.064),(abs(step)+.012,1.40,.128),floor)
        for sg in (-1,1):
            dy=y+sg*.665
            beam(b,n+'Stair_carriages',(x0,dy,h-.11),(x1,dy,h+storey/2-.11),.116,.19,cast)
            guard(b,n+'Stair_rails',(x0,dy,h+.07),(x1,dy,h+storey/2+.07))
    for x in (-core+.20,core-.20):
        b.box(n+'Lobby_wall_lights',(x,-2.61,z+2.21),(.16,.20,.20),light)
    if b.near and k==0:
        for j in range(25):
            x=-2.16;y=-1.60+(j%5)*.211
            b.box(n+'Post_boxes',(x,y,z+.84+(j//5)*.19),(.095,.198,.174),civic)
            b.box(n+'Post_box_slots',(x+.054,y,z+.88+(j//5)*.19),(.013,.104,.023),frame)
    if k==4:return
    # Secondary enclosed stair at the east end of the common hallway.
    box(b,n+'East_half_landing',9.54,12.36,4.84,6.16,z+storey/2-.15,z+storey/2,floor)
    for x,y0,y1,h in [(10.22,2.32,4.84,z),(11.63,4.84,2.32,z+storey/2)]:
        dy=(y1-y0)/10
        for j in range(10):
            b.box(n+'East_steps',(x,y0+(j+.5)*dy,h+(j+1)*storey/20-.068),(1.31,abs(dy)+.01,.136),cast)
        beam(b,n+'East_stringers',(x,y0,h-.11),(x,y1,h+storey/2-.11),.91,.16,cast)
        guard(b,n+'East_rails',(x+.63,y0,h+.06),(x+.63,y1,h+storey/2+.06))

def cover(b):
    z=roof_level
    for x1,x2,y1,y2 in [(L,R,-.46,B),(L,-core,F,-.46),(core,R,F,-.46)]:
        box(b,'Roof_Membrane',x1,x2,y1,y2,z-.18,z,roof)
    # A full-level landing below the stair head connects the top flight to the roof access door.
    box(b,'Roof_Membrane',-core,core,F,-5.75,z-.18,z,roof)
    box(b,'Roof_Stair_landing',1.18,core-.08,-5.75,-.45,z-.16,z,floor)
    for x in (L,R):
        b.box('Roof_Parapet',(x,(F+B)/2,z+.18),(.23,B-F+.14,.39),cast)
        b.box('Roof_Drip_coping',(x,(F+B)/2,z+.397),(.30,B-F-.30,.046),zinc)
    for y in (F,B):
        b.box('Roof_Parapet',(0,y,z+.18),(25.10,.23,.39),cast)
        b.box('Roof_Drip_coping',(0,y,z+.397),(25.30,.30,.046),zinc)
    for j in range(1,19):
        x=L+j*25/19
        intervals=[(F+.16,B-.16)] if abs(x)>core else [(-.45,B-.16)]
        for a,d in intervals:b.box('Roof_Felt_laps',(x,(a+d)/2,z+.006),(.026,d-a,.009),roof)
    for x in (-core,core):
        box(b,'Roof_Stair_head',x-.075,x+.075,-5.80,-.42,z,z+2.30,cast)
    wall(b,'Roof_Access','y',-.44,-core,core,z,2.30,[(1.54,.96,0,2.07,'solid')],cast)
    wall(b,'Roof_Street_door','y',-5.75,-core,core,z,2.30,[(1.55,.98,0,2.06,'solid')],cast,-1)
    b.box('Roof_Access_door',(1.55,-5.88,z+1.027),(.94,.025,2.0),civic)
    b.box('Roof_Door_pull',(1.87,-5.907,z+1.04),(.13,.046,.033),steel)
    b.box('Roof_Bulkhead_light',(.72,-5.90,z+1.91),(.20,.089,.14),light)
    box(b,'Roof_Head_coping',-core-.105,core+.105,-5.90,-.32,z+2.30,z+2.41,zinc)
    # A screened cistern and vent enclosure stay behind the stair head.
    box(b,'Roof_Cistern_plinth',-1.88,1.88,.92,3.64,z,z+.15,sill)
    box(b,'Roof_Cistern_screen',-1.74,1.74,1.07,3.49,z+.15,z+1.70,railmat)
    for y in (1.06,3.51):
        for j in range(11):
            b.box('Roof_Screen_louvres',(0,y,z+.25+j*.13),(3.53,.096,.065),zinc)
    for x,y in [(-8.9,4.1),(-6.1,-1.7),(6.24,4.7),(9.76,-1.2)]:
        b.rod('Roof_Vent_boots',(x,y,z),(x,y,z+.10),.245,frame,10,.16)
        bar(b,'Roof_Stack_vents',(x,y,z+.10),(x,y,z+.60),.09,zinc)
        b.rod('Roof_Vent_cowls',(x,y,z+.58),(x,y,z+.65),.143,zinc,12)

def rounded(b,n,x,y,z,w,d,h,r,m):
    pts=[]
    for sx,sy,angle in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
        for j in range(4):
            a=math.radians(angle+30*j)
            pts.append((x+sx*(w/2-r)+r*math.cos(a),y+sy*(d/2-r)+r*math.sin(a)))
    ct=len(pts)
    verts=[(px,py,zz) for zz in (z,z+h) for px,py in pts]
    b.mesh(n,verts,[tuple(reversed(range(ct))),tuple(range(ct,ct*2))]+[(i,(i+1)%ct,(i+1)%ct+ct,i+ct) for i in range(ct)],m)

def bed(b,n,x,y,z,i):
    b.box(n+'_Base',(x,y,z+.25),(.82,1.96,.34),wood)
    rounded(b,n+'_Mattress',x,y,z+.42,.85,1.94,.16,.074,fabric[0])
    b.box(n+'_Cover',(x,y-.26,z+.604),(.865,1.34,.084),fabric[i%5])
    rounded(b,n+'_Pillow',x,y+.65,z+.58,.65,.38,.12,.09,fabric[0])
    b.box(n+'_Cuff',(x,y+.31,z+.65),(.862,.101,.018),fabric[(i+2)%5])
    b.box(n+'_Head',(x,y+.99,z+.48),(.88,.062,.80),wood)

def dining(b,n,x,y,z,w=.88):
    b.box(n,(x,y,z+.753),(w,.72,.063),wood)
    for sx in (-1,1):
        for sy in (-1,1):
            b.box(n,(x+sx*(w/2-.08),y+sy*.27,z+.369),(.049,.049,.74),frame)
    for sy in (-1,1):
        b.box(n,(x,y+sy*.57,z+.42),(.41,.39,.065),wood)
        b.box(n,(x,y+sy*.74,z+.65),(.41,.046,.43),wood)
        for dx in (-.14,.14):b.box(n,(x+dx,y+sy*.57,z+.196),(.034,.29,.39),frame)

def sofa(b,n,x,y,z,w=1.3):
    rounded(b,n,x,y,z+.12,w,.64,.32,.068,fabric[2])
    b.box(n,(x,y+.27,z+.60),(w,.14,.52),fabric[2])
    for sg in (-1,1):rounded(b,n,x+sg*w*.23,y-.035,z+.43,w*.43,.43,.115,.05,fabric[1])
def kitchen(b,n,x,y,z):
    b.box(n,(x,y,z+.45),(2.17,.60,.90),fabric[1])
    b.box(n,(x,y,z+.918),(2.22,.64,.060),floor)
    for dx in (-.75,-.24,.27,.78):
        b.box(n,(x+dx,y-.307,z+.47),(.48,.031,.76),wood)
        b.box(n,(x+dx+.13,y-.333,z+.73),(.106,.027,.024),steel)
    b.box(n,(x-.55,y,z+.958),(.57,.40,.022),steel)
    b.box(n,(x-.55,y,z+.973),(.43,.28,.015),slate)
    bar(b,n,(x-.55,y+.19,z+.95),(x-.55,y+.19,z+1.20),.023,steel)
    bar(b,n,(x-.55,y+.19,z+1.20),(x-.55,y+.02,z+1.20),.023,steel)
    b.box(n,(x+.64,y,z+.956),(.60,.53,.018),frame)
    for sx in (-1,1):
        for sy in (-1,1):
            b.rod(n,(x+.64+sx*.14,y+sy*.12,z+.97),(x+.64+sx*.14,y+sy*.12,z+.983),.083,frame,10)

def bathroom(b,n,x1,x2,y1,y2,z):
    box(b,n+'_Tile',x1,x2,y1,y2,z+.002,z+.031,slate)
    cx=(x1+x2)/2;cy=y2-.47
    b.box(n+'_Shower',(cx,cy,z+.079),(x2-x1-.10,.83,.09),china)
    b.box(n+'_Screen',(x1+.16,y2-.89,z+.97),(.25,.040,1.82),glass)
    b.box(n+'_Cistern',(x2-.26,y1+.49,z+.69),(.34,.36,.49),china)
    rounded(b,n+'_WC',x2-.52,y1+.49,z+.18,.59,.41,.23,.18,china)
    rounded(b,n+'_Seat',x2-.51,y1+.49,z+.41,.46,.34,.045,.15,slate)
    b.box(n+'_Basin',(x1+.24,y1+.51,z+.82),(.39,.57,.16),china)
    bar(b,n+'_Shower_rail',(x1+.12,y2-.19,z+1.02),(x1+.12,y2-.19,z+2.01),.018,steel)
    bar(b,n+'_Shower_head',(x1+.12,y2-.19,z+2.00),(x1+.32,y2-.25,z+1.97),.042,steel)
    b.box(n+'_Mirror',(x1+.067,y1+.50,z+1.43),(.025,.51,.65),steel)

def apartments(b,k,z):
    n=f'Storey{k+1}_'
    # Shared hallway and its rear stair landing span the full building width.
    if k:box(b,n+'East_floor_landing',9.48,R,1.06,2.32,z-.16,z,floor)
    divide(b,n+'Stair_enclosure','x',9.48,1.06,B,z)
    divide(b,n+'Stair_lobby','y',1.08,9.48,R,z,10.89)
    if not b.near:return
    for unit,sg in enumerate((1,-1),1):
        at=lambda u: (L+.10+u) if sg==1 else (R-.10-u)
        e1,e2=sorted((at(0),at(10.05)))
        divide(b,n+'Corridor','y',-.46,e1,e2,z,at(4.63))
        front=F+.19 if k==0 and sg==1 else -5.33
        for u in (2.71,5.42):divide(b,n+'Bed_partitions','x',at(u),front,-1.96,z)
        for j in range(2):
            edges=sorted((at(j*2.71),at((j+1)*2.71)))
            divide(b,n+'Bedroom_doors','y',-1.96,*edges,z,at(j*2.71+1.38))
            for t in range(2):
                bed(b,n+f'Flat{unit}_Bed{j*2+t+1}',at(j*2.71+.57+1.55*t),front+1.28,z,unit+k+j+t)
        low,high=sorted((at(8.12),at(10.02)))
        divide(b,n+'Bath_walls','x',at(8.12),-2.59,-.46,z)
        divide(b,n+'Bath_door','y',-2.59,low,high,z,(low+high)/2)
        bathroom(b,n+'Wet_room',low+.07,high-.07,-2.52,-.54,z)
        kitchen(b,n+'Kitchen',at(6.76),-.85,z)
        sofa(b,n+'Living_room',at(8.85),-4.08,z,1.43)
        dining(b,n+'Dining_table',at(6.78),-3.18,z,.97)
    rw=(9.48-L)/3
    for j in range(3):
        x=L+j*rw
        if j:divide(b,n+'Party_wall','x',x,1.05,B,z)
        divide(b,n+'Corridor','y',1.06,x,x+rw,z,x+2.68)
        divide(b,n+'Bedrooms','x',x+rw/2,4.64,B,z)
        for i in range(2):
            a=x+i*rw/2
            divide(b,n+'Room_doors','y',4.64,a,a+rw/2,z,a+rw/4)
            for t in range(2):
                bed(b,n+f'Flat{j+3}_Bed{i*2+t+1}',a+.74+t*(rw/2-1.48),6.76,z,j+i+t+k)
        divide(b,n+'Bath_partition','x',x+1.88,1.06,3.28,z,2.04)
        divide(b,n+'Bath_partition','y',3.28,x,x+1.88,z)
        bathroom(b,n+'Wet_room',x+.09,x+1.81,1.14,3.21,z)
        kitchen(b,n+'Kitchen',x+rw/2,3.98,z)
        sofa(b,n+'Living_room',x+rw-1.48,3.93,z,1.74)
        dining(b,n+'Dining_table',x+4.35,2.35,z,1.15)

def spray(b,n,origin,size,rand,colors,count):
    ox,oy,oz=origin
    for j in range(count):
        theta=rand.random()*math.tau
        t=rand.uniform(-.8,1);radius=rand.random()**.33
        rr=math.sqrt(1-t*t)*radius
        x=ox+size*rr*math.cos(theta);y=oy+size*rr*math.sin(theta);z=oz+size*radius*t*.89
        a=rand.random()*math.tau;dx,dy=math.cos(a),math.sin(a)
        length=size*rand.uniform(.15,.32);w=length*.47
        b.mesh(n,[(x-dx*length,y-dy*length,z-.015),(x-dy*w,y+dx*w,z+w*.30),
                  (x+dx*length,y+dy*length,z+length*.58),(x+dy*w,y-dx*w,z-w*.20)],[(0,1,2),(0,2,3)],rand.choice(colors))
def shrub(b,n,x,y,z,r,h,rand,flower=False):
    heads=9 if b.near else 5 if not b.far else 3
    for j in range(heads):
        a=rand.random()*math.tau;rr=r*math.sqrt(rand.random())
        cx=x+rr*math.cos(a);cy=y+rr*math.sin(a);cz=z+h*(.56+.34*rand.random())
        if b.near:bar(b,n+'_sprigs',(x,y,z),(cx,cy,cz),max(.009,r*.019),wood)
        spray(b,n+'_leaves',(cx,cy,cz),r*.67,rand,foliage,28 if b.near else 13 if not b.far else 9)
        if flower and not b.far:
            spray(b,n+'_flowers',(cx,cy,cz+r*.32),r*.22,rand,[blossom[int(abs(x+y))%3]],10)
def tree(b,x,y,h,rand):
    bark=wood
    root=(x,y,.21);joint=(x+.08,y+.05,h*.54)
    b.rod('Garden_Tree_trunks',root,joint,.106,bark,9,.065)
    for j in range(12 if b.near else 8):
        a=j*2.40;length=h*rand.uniform(.15,.27)
        start=(x+.06,y,h*(.31+.034*j))
        end=(x+math.cos(a)*length,y+math.sin(a)*length,h*(.62+.024*j))
        b.rod('Garden_Tree_boughs',start,end,.049,bark,7,.014)
        for t in range(5 if b.near else 3):
            yaw=a+t*1.37
            tip=(end[0]+.46*math.cos(yaw),end[1]+.46*math.sin(yaw),end[2]+rand.uniform(.14,.61))
            if b.near:bar(b,'Garden_Twigs',end,tip,.014,bark)
            spray(b,'Garden_Tree_leaves',tip,.53,rand,foliage,62 if b.near else 25 if not b.far else 14)

def pot(b,n,x,y,z,r,h):
    b.rod(n,(x,y,z),(x,y,z+h),r*.70,terra,12,r)
    b.rod(n,(x,y,z+h-.043),(x,y,z+h+.012),r*1.04,terra,12)
    b.rod(n,(x,y,z+h+.012),(x,y,z+h+.020),r*.91,earth,12)
def chair(b,n,x,y,z):
    b.box(n,(x,y,z+.433),(.42,.407,.046),wood)
    b.box(n,(x,y+.18,z+.68),(.43,.055,.335),wood)
    for sg in (-1,1):
        beam(b,n,(x+sg*.18,y+.22,z),(x+sg*.18,y-.13,z+.445),.034,.039,steel)
        beam(b,n,(x+sg*.18,y-.23,z),(x+sg*.18,y+.17,z+.81),.033,.039,steel)
def balcony(b,k,z):
    if k==0:return
    rand=random.Random(210+k)
    for sg in (-1,1):
        if b.far:continue
        for i,u in enumerate([3.26,7.12,11.39]):
            if i==1 and (k+(sg==1))%2==0:continue
            x=sg*u+rand.uniform(-.26,.26);y=-6.47+rand.uniform(-.15,.25)
            r=.18 if i%2 else .24
            pot(b,'Balcony_Pots',x,y,z,r,.40)
            shrub(b,'Balcony_Plant',x,y,z+.42,.29 if i%2 else .46,.72 if i%2 else .90,rand,(k+i)%4==0)
        if (k+(sg==1))%3==0:
            x=sg*6.0
            for off in (-.52,.52):
                beam(b,'Balcony_Drying_stand',(x+off,-6.75,z+.03),(x+off,-6.16,z+.94),.024,.024,steel)
                beam(b,'Balcony_Drying_stand',(x+off,-6.16,z+.03),(x+off,-6.75,z+.94),.024,.024,steel)
            for j in range(4):
                y=-6.74+j*.16
                bar(b,'Balcony_Drying_stand',(x-.61,y,z+.94),(x+.61,y,z+.94),.012,steel)
                if b.near and j%2==0:
                    for i in range(7):
                        x1=x-.49+i*.125
                        y0=y+.028*math.sin(i*1.6)
                        y1=y+.028*math.sin((i+1)*1.6)
                        b.mesh('Balcony_Laundry',[(x1,y0,z+.943),(x1+.125,y1,z+.943),
                            (x1+.125,y1-.035,z+.39+.025*math.cos(i+1)),(x1,y0-.035,z+.39+.025*math.cos(i))],
                            [(0,1,2,3)],fabric[(j+k)%5])
        else:
            x=sg*5.45
            chair(b,'Balcony_Folding_chairs',x-.76,-6.12,z)
            if b.near:chair(b,'Balcony_Folding_chairs',x+.71,-6.12,z)
            bar(b,'Balcony_Table_leg',(x,-6.19,z),(x,-6.19,z+.68),.049,frame)
            b.rod('Balcony_Table_tops',(x,-6.19,z+.69),(x,-6.19,z+.74),.33,wood,16)
            if b.near:
                pot(b,'Balcony_Table_pot',x,-6.19,z+.74,.083,.115)
                spray(b,'Balcony_Herbs',(x,-6.19,z+.93),.108,rand,foliage,24)
        if (k+sg)%3==0:
            x=sg*8.84
            b.box('Balcony_Window_box',(x,F+.23,z+1.04),(1.17,.26,.22),terra)
            for j in (-1,0,1):shrub(b,'Balcony_Trailing_pot',x+j*.37,F+.14,z+1.12,.20,.20,rand,True)
            if b.near:
                for j in range(9):
                    xx=x+rand.uniform(-.54,.54);drop=rand.uniform(.23,.78)
                    bar(b,'Balcony_Trailing_vines',(xx,F+.09,z+1.14),(xx+.08,F-.02,z+1.14-drop),.009,foliage[0])
                    for t in range(5):
                        spray(b,'Balcony_Ivy',(xx+.02*t,F-.015,z+1.13-drop*t/4),.082,rand,foliage,8)

def bike(b,x,y,z):
    n='Store_Bicycles'
    # Wheels point into the cycle store. The entrance view sees the handlebars at a slight angle.
    def point(u,zz,across=0):return (x+.37*u+across,y+.929*u,zz+z)
    for u in (-.57,.57):
        for j in range(16):
            a=j*math.tau/16;d=(j+1)*math.tau/16
            bar(b,n,point(u+.32*math.cos(a),.34+.32*math.sin(a)),point(u+.32*math.cos(d),.34+.32*math.sin(d)),.023,rubber)
            if b.near and j%2==0:bar(b,n,point(u,.34),point(u+.31*math.cos(a),.34+.31*math.sin(a)),.006,steel)
    for a,d in [((-.57,.34),(0,.34)),((-.57,.34),(-.23,.81)),((0,.34),(-.23,.81)),((-.23,.81),(.33,.78)),((0,.34),(.33,.78)),((.57,.34),(.33,.78)),((.33,.78),(.34,.93))]:
        bar(b,n,point(*a),point(*d),.029,frame)
    bar(b,n,point(.34,.93,-.22),point(.34,.93,.22),.021,steel)
    b.box(n,point(-.24,.86),(.15,.26,.066),rubber)

def site(b):
    rand=random.Random(661)
    box(b,'Site_Base',-14.98,14.98,-9.98,9.98,0,.124,sill)
    def pave(n,a,d,lo,hi):
        nx=max(1,round((d-a)/1.30));ny=max(1,round((hi-lo)/.99))
        for i in range(nx):
            for j in range(ny):
                dx=(d-a)/nx;dy=(hi-lo)/ny
                box(b,n,a+i*dx+.009,a+(i+1)*dx-.009,lo+j*dy+.008,lo+(j+1)*dy-.008,.125,.216,floor)
    pave('Court_Entrance_paving',-14.66,14.66,-8.34,F)
    pave('Court_Entrance_paving',-2.70,2.70,-9.96,-8.34)
    pave('Court_Side_paths',L-.95,L,F,B)
    pave('Court_Side_paths',R,R+1.12,F,B)
    pave('Court_Service_paving',L-.95,R+1.12,B,9.69)
    for x1,x2,y1,y2 in [(-14.80,-2.7,-9.81,-8.36),(2.70,14.8,-9.81,-8.36),(-14.8,L-.97,-8.34,9.72),(R+1.15,14.8,-8.34,9.72)]:
        box(b,'Garden_Lawns',x1,x2,y1,y2,.13,.195,lawn)
    for x in (-13.00,13.00):tree(b,x,-7.94,4.17 if x<0 else 3.76,rand)
    for x in [-11.38,-10.31,-8.76,-3.28,3.45,4.33,11.64]:
        shrub(b,'Garden_Foundation_beds',x,-7.44,.22,.44+rand.random()*.18,.57+rand.random()*.21,rand,True)
    for sg in (-1,1):
        for i in range(13):
            y=-6.68+i*1.12
            shrub(b,'Garden_Side_hedges',sg*14.32,y,.20,.40,.52,rand)
        pot(b,'Lobby_Planters',sg*2.00,-7.43,.216,.30,.48)
        shrub(b,'Lobby_Greenery',sg*2.00,-7.43,.70,.32,.88,rand)
    for x in [-5.28,12.05]:
        for i in range(4):b.box('Court_Bench_slats',(x,-7.77+.101*i,.66),(1.90,.088,.054),wood)
        for i in range(3):b.box('Court_Bench_slats',(x,-7.375,.78+i*.108),(1.90,.060,.081),wood)
        for off in (-.69,.69):b.box('Court_Bench_legs',(x+off,-7.61,.43),(.064,.33,.43),frame)
    if not b.far:
        for i in range(5):bike(b,6.24+i*.93,-6.22,base+.012)
    # Dark open mesh lets individual cycles and stands read behind the street gates.
    for x in (5.53,8.97,11.87):
        b.box('Store_Cycle_gate',(x,F+.13,1.32),(.065,.062,2.16),frame)
    for z in (.34,2.37):
        b.box('Store_Cycle_gate',(8.70,F+.13,z),(6.38,.063,.053),frame)
    b.box('Store_Cycle_gate_latch',(8.87,F+.08,1.24),(.14,.045,.054),steel)
    if not b.far:
        for i in range(41):
            b.box('Store_Cycle_gate',(5.53+i*.158,F+.13,1.35),(.014,.02,2.02),frame)
        for i in range(8):b.box('Store_Cycle_gate',(8.70,F+.13,.38+i*.267),(6.38,.02,.014),frame)
    # Pipe-bank row and column positions stay fixed at north tile [1,0].
    box(b,'Services_Trench',-12.78,-10.18,8.0,9.52,.122,.226,sill)
    box(b,'Services_Meter_room',-11.70,-10.16,B+.105,B+.37,.35,1.82,civic)
    for j in range(6):
        x=-12+(j%3-1)*.54;z=.65+(j//3)*.60
        bar(b,'Services_Pipe_bank',(x,9.43,z),(x,9.97,z),.055,zinc)
        bar(b,'Services_Pipe_bands',(x,9.78,z),(x,9.84,z),.070,[gold,civic,frame][j%3])
    box(b,'Services_Header',-12.80,-11.20,9.29,9.45,.22,1.46,railmat)
    for x in (-11.43,-11.10,-10.77):
        bar(b,'Services_Meter_feeds',(x,8.43,.22),(x,8.43,.61),.034,zinc)
        bar(b,'Services_Meter_feeds',(x,8.43,.61),(x,8.24,.61),.034,zinc)
    for x in (9.13,10.13):
        box(b,'Services_Refuse_bins',x-.35,x+.35,8.44,9.14,.23,1.10,railmat)
        box(b,'Services_Bin_lids',x-.38,x+.38,8.41,9.17,1.10,1.17,frame)

def export_lod(b):
    b.finish()
    bpy.ops.object.select_all(action='DESELECT')
    for original in b.col.objects:
        ob=original.copy();ob.data=original.data.copy();scene.collection.objects.link(ob)
        ob.select_set(True)
    bpy.context.view_layer.objects.active=ob;bpy.ops.object.join()
    ob.name='DenseHousingG2_'+b.lod;ob.data.calc_loop_triangles()
    bounds=[[round(fn(v.co[i] for v in ob.data.vertices),3) for i in range(3)] for fn in (min,max)]
    assert all(v>=limit for v,limit in zip(bounds[0],[-15,-10,0])) and all(v<=limit for v,limit in zip(bounds[1],[15,10,19.6])),bounds
    return ob,dict(triangles=len(ob.data.loop_triangles),bounds=bounds)

metrics={};collections=[];exports=[]
for lod in ('near','medium','far'):
    b=HousingMesh(lod,'Modern_apartments',uv)
    site(b)
    for k,z in enumerate(levels):
        slab(b,k,z);shell(b,k,z);stairs(b,k,z);apartments(b,k,z);balcony(b,k,z)
        for sg in (-1,1):
            x=sg*4.66
            bar(b,'Living_Pendants',(x,-3.66,z+2.78),(x,-3.66,z+3.07),.013,frame)
            b.rod('Living_Pendant_shades',(x,-3.66,z+2.62),(x,-3.66,z+2.78),.16,light,12,.055)
    cover(b)
    ob,metrics[lod]=export_lod(b)
    collections.append(b.col);exports.append(ob)
near=collections[0]
beds=[]
for k in range(5):
    counts=[sum(o.name.startswith(f'Storey{k+1}_Flat{j}_Bed') and o.name.endswith('_Mattress') for o in near.objects) for j in range(1,6)]
    assert counts==[4]*5,counts
    beds.append(sum(counts))
assert metrics['near']['triangles']>metrics['medium']['triangles']>metrics['far']['triangles']
bpy.ops.object.select_all(action='DESELECT')
for ob in exports:ob.select_set(True)
bpy.context.view_layer.objects.active=exports[0]
bpy.ops.export_scene.gltf(filepath=str(out/'dense_housing_g2.glb'),export_format='GLB',use_selection=True,export_animations=False)
for ob in exports:bpy.data.objects.remove(ob,do_unlink=True)
for col in collections[1:]:col.hide_render=True;col.hide_viewport=True
report=dict(plot_m=[30,20],tiles=[15,10],flats_per_floor=[5]*5,beds_per_floor=beds,sleep_capacity=sum(beds),lods=metrics)
(out/'dense_housing_g2_metrics.json').write_text(json.dumps(report,indent=2)+'\n')

def aim(ob,target):ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
scene.world=bpy.data.worlds.new('Warm overcast daylight');scene.world.use_nodes=True
sky=scene.world.node_tree.nodes.get('Background');sky.inputs[0].default_value=(.87,.86,.83,1);sky.inputs[1].default_value=.57
for loc,power,size in [((-14,-19,24),6500,14),((13,-10,17),4400,12),((5,17,24),5700,12)]:
    bpy.ops.object.light_add(type='AREA',location=loc);ob=bpy.context.object
    ob.data.energy=power;ob.data.shape='DISK';ob.data.size=size;aim(ob,(0,0,7))
bpy.ops.object.light_add(type='SUN',location=(-8,-18,23));ob=bpy.context.object
ob.data.energy=1.57;ob.data.angle=.18;aim(ob,(0,0,0))
for k,z in enumerate(levels):
    for x,y,zz,power in [(0,-3.17,2.70,93),(-4.75,-3.55,2.59,98),(4.78,-3.55,2.59,88),(-9.8,-4.11,2.46,49),(9.55,-4.17,2.56,65)]:
        bpy.ops.object.light_add(type='POINT',location=(x,y,z+zz));ob=bpy.context.object;ob.name='Interior_lamp'
        ob.data.energy=power;ob.data.color=(1,.81,.62);ob.data.shadow_soft_size=.48
bpy.ops.mesh.primitive_plane_add(size=340,location=(0,0,-.014));bpy.context.object.data.materials.append(mat('Studio_floor',(.69,.655,.595)))
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1600;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
def pose(loc,target,scale):
    cam.location=loc;aim(cam,target);cam.data.ortho_scale=scale
def render(n,loc,target,scale):
    pose(loc,target,scale);scene.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
hero=((-17,-48,22.6),(0,-.3,8.3),38.4)
pose(*hero);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'dense_housing_g2.blend'),compress=True)
render('overview',*hero)
render('balconies-and-stair',(4.9,-27.8,12.18),(-.56,-5.82,8.05),18.3)
render('reverse',(20,38,22.5),(0,.21,8.0),39)
for ob in near.objects:ob.hide_render=not ob.name.startswith(('Storey2_','Envelope2'))
render('typical-floor',(.23,-4.65,38),(0,.40,4.32),28.95)
print('MODERN_APARTMENTS_READY',report,flush=True)
