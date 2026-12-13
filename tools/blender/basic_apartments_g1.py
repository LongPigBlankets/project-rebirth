"""Build the ten-flat prefab walk-up in metres and stage its three LODs and review views."""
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
parser.add_argument('--output', required=True, type=Path)
out = parser.parse_args(sys.argv[sys.argv.index('--') + 1:]).output.resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
uv = {}
rng = np.random.default_rng(418)
N = 512
yy, xx = np.indices((N, N)) / N
def noise(nx, ny):
    a = rng.normal(0, 1, (ny, nx))
    x, y = xx*nx, yy*ny
    i, j = x.astype(int), y.astype(int)
    u, v = x-i, y-j
    u, v = u*u*(3-2*u), v*v*(3-2*v)
    return (a[j,i]*(1-u)+a[j,(i+1)%nx]*u)*(1-v)+(a[(j+1)%ny,i]*(1-u)+a[(j+1)%ny,(i+1)%nx]*u)*v

def material(name, color, kind='', scale=2, rough=.82, metal=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    shader=m.node_tree.nodes.get('Principled BSDF')
    rgb=np.array(color)
    base=tuple(((rgb+.055)/1.055)**2.4)+(1,)
    shader.inputs['Base Color'].default_value=base
    shader.inputs['Roughness'].default_value=rough
    shader.inputs['Metallic'].default_value=metal
    m.diffuse_color=base
    if kind:
        fine=rng.normal(0,1,(N,N)); blot=noise(13,15); coarse=noise(4,5)
        tone=.018*fine+.027*blot+.018*coarse
        pix=rgb+tone[:,:,None]
        if kind in ('paint','grain'):
            streak=noise(166,6); raised=np.sin(math.tau*(xx*93+.18*noise(8,5)+.18*noise(23,9)))
            tone+=.039*streak+.013*raised
            pix=rgb+tone[:,:,None]
            if kind=='paint':
                peel=np.clip((streak*.50+blot*.58+coarse*.24+fine*.19-.71)*1.8,0,1)
                pix=pix*(1-peel[:,:,None])+(np.array([.43,.37,.296])+.034*fine[:,:,None])*peel[:,:,None]
        elif kind=='metal':
            runs=noise(115,11)
            corrosion=np.clip((blot*.41+noise(108,34)*.36+coarse*.36+runs*.34+fine*.13-.93)*2.1,0,1)
            pix=(pix+.031*runs[:,:,None])*(1-corrosion[:,:,None])+np.array([.385,.277,.195])*corrosion[:,:,None]
        elif kind=='gravel':
            pix=rgb+(.074*fine+.045*noise(160,141)+.025*blot)[:,:,None]
        image=bpy.data.images.new(name+'_colour',width=N,height=N,alpha=False)
        rgba=np.ones((N,N,4),dtype=np.float32);rgba[:,:,:3]=np.clip(pix,.012,.97)
        image.pixels.foreach_set(rgba.ravel());image.pack()
        node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=image
        m.node_tree.links.new(node.outputs['Color'],shader.inputs['Base Color'])
        uv[m]=scale
    return m

paint=[material('Panel_'+str(i),c,'paint',1.65) for i,c in enumerate(
    [(.51,.525,.424),(.574,.577,.475),(.477,.503,.408),(.624,.608,.528),(.55,.547,.443),(.456,.48,.415)])]
wood=material('Silvered_sawn_wood',(.46,.40,.325),'grain',1.56)
timber=material('Dark_structural_timber',(.352,.298,.233),'grain',1.82)
doorwood=material('Weathered_door',(.432,.319,.247),'grain',1.2)
metal=material('Galvanised_sheet',(.431,.437,.424),'metal',4.87,.74,.34)
darkmetal=material('Patch_galvanised_sheet',(.381,.399,.386),'metal',3.42,.75,.30)
iron=material('Oxidised_tube',(.215,.184,.15),'metal',.94,.71,.39)
bolt=material('Zinc_hardware',(.48,.45,.38),rough=.55,metal=.5)
cream=material('Window_putty',(.718,.691,.597),'paint',1)
glass=material('Domestic_glass',(.48,.533,.518),rough=.20,metal=.08)
glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.23
opaque=material('Distant_window',(.287,.312,.289),rough=.27)
concrete=material('Worn_cast_concrete',(.53,.51,.46),'gravel',2.1)
grit=material('Grit_and_clinker',(.455,.421,.363),'gravel',1.5)
plaster=material('Cream_wallboard',(.70,.672,.572),'paint',2.1)
linen=[material('Resident_linen_'+str(i),c) for i,c in enumerate([(.73,.67,.55),(.43,.50,.43),(.40,.47,.52),(.56,.378,.31),(.62,.57,.46)])]
brass=material('Cast_brass',(.56,.438,.264),rough=.47,metal=.48)
light=material('Amber_lamp',(.96,.80,.51),rough=.32)
brick=material('Hearth_brick',(.49,.324,.243),'gravel',1.8)
grass=[material('Yard_grass_'+str(i),c) for i,c in enumerate([(.30,.33,.20),(.398,.389,.231),(.40,.44,.27)])]
leaf=material('Domestic_plants',(.31,.397,.225))
water=material('Basin_water',(.304,.357,.316),rough=.17)
L,R,F,B=-10.8,12.2,-3.35,8.65
bay=(R-L)/4
levels=[.30,3.45,6.60]
def line(b,n,a,d,r,m=iron,segments=8):
    b.rod(n,a,d,r,m,segments)
def beam(b,n,a,d,w,h,m):
    a,d=Vector(a),Vector(d); axis=(d-a).normalized()
    lateral=axis.cross(Vector((0,0,1)))
    if lateral.length<.001:lateral=Vector((1,0,0))
    lateral.normalize(); normal=axis.cross(lateral).normalized()
    pts=[p+lateral*u*w/2+normal*v*h/2 for p in (a,d) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    b.mesh(n,pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def tin(b,n,lo,hi,point,m):
    steps=max(2,math.ceil((hi-lo)/.15)*(5 if b.near else 3 if not b.far else 2))
    vs=[]
    for i in range(steps+1):
        u=lo+(hi-lo)*i/steps;wave=.027*math.cos(u*math.tau/.15)
        vs.extend(point(u,v,wave) for v in (0,1))
    b.mesh(n,vs,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(steps)],m)

def facade(b,k,side,t,a,d,sign,openings):
    z=levels[k]; height=3.15
    p=f'Envelope_{k}_{side}{sign}'
    def box(n,u,off,h,w,depth,hh,mat):
        centre=(u,t+sign*off,z+h) if side=='y' else (t+sign*off,u,z+h)
        dims=(w,depth,hh) if side=='y' else (depth,w,hh)
        b.box(p+n,centre,dims,mat)
    def inside(u,h):return any(abs(u-c)<w/2 and low<h<low+hh for c,low,w,hh,_ in openings)
    rand=random.Random(186+k*23+sign*4+(side=='y')*75)
    edges=[a+(d-a)*i/math.ceil((d-a)/1.16) for i in range(math.ceil((d-a)/1.16)+1)]
    zs=sorted({0,height,*[h for _,low,_,hh,_ in openings for h in (low,low+hh)]})
    for index,(u1,u2) in enumerate(zip(edges,edges[1:])):
        shade=rand.choice(paint)
        cuts=sorted({u1,u2,*[u for c,_,w,_,_ in openings for u in [c-w/2,c+w/2] if u1<u<u2]})
        for x,end in zip(cuts,cuts[1:]):
            for h,top in zip(zs,zs[1:]):
                mid=(h+top)/2; centre=(x+end)/2
                if not inside(centre,mid):
                    box('_Cladding',centre,0,mid,end-x,.14,top-h,shade)
                    if b.near:box('_Lining',centre,-.077,mid,end-x,.014,top-h,plaster)
        for h,top in zip(zs,zs[1:]):
            if not inside(u1,(h+top)/2):
                box('_Battens',u1,.094,(h+top)/2,.069,.063,top-h,wood)
                if b.near and top-h>.35:
                    for zz in [h+.12,top-.12]: box('_Nailheads',u1,.128,zz,.019,.012,.019,iron)
    box('_Band',(a+d)/2,.083,3.085,d-a,.102,.122,wood)
    for j,(u,h,w,hh,kind) in enumerate(openings):
        isdoor=kind=='door'
        frame=wood if isdoor else cream
        for sg in (-1,1):box('_Casing',u+sg*(w/2+.024),.099,h+hh/2,.085,.083,hh+.12,frame)
        box('_Lintel',u,.10,h+hh+.026,w+.15,.095,.095,frame)
        box('_Sills',u,.11,h+.01,w+.18,.19,.072,wood if isdoor else cream)
        if isdoor:
            for j2 in range(6):box('_Plank_doors',u-w/2+(j2+.5)*w/6,.015,h+hh/2,w/6-.008,.074,hh-.028,doorwood if j%3 else paint[2])
            for zz in (.23,hh-.22):box('_Door_rails',u,.065,h+zz,w-.08,.035,.088,timber)
            box('_Latch',u+w*.31,.096,h+.99,.046,.048,.15,bolt)
            box('_Handle',u+w*.26,.128,h+1.005,.14,.025,.027,iron)
            if b.near:
                box('_Lamp_plate',u+w*.7,.11,h+hh+.13,.24,.105,.25,iron)
                box('_Frosted_light',u+w*.7,.19,h+hh+.13,.16,.085,.14,light)
        else:
            box('_Glass',u,-.012,h+hh/2,w-.032,.019,hh-.04,glass if b.near else opaque)
            box('_Mullions',u,.052,h+hh/2,.045,.062,hh,cream)
            box('_Opening_sash',u,.053,h+hh*.60,w,.052,.037,cream)
            if b.near:
                for sg in (-1,1):
                    for f in range(4+(j+2*k+(sg==1))%6):
                        box('_Curtain_folds',u+sg*(w/2-.034-f*.052),-.151-.022*(f%2),h+hh/2,.058,.035,hh-.09,linen[(j+k)%5 if (j+k)%4==0 else 0])
                if (j+k)%3==0:box('_Blind',u,-.15,h+hh*.83,w-.08,.024,hh*.29,linen[4])

def roofz(y):return 9.91+(y-F)*.067
def shell(b):
    for k,z in enumerate(levels):
        for y,sg in [(F,-1),(B,1)]:
            openings=[]
            for apt in range(4):
                x=L+apt*bay
                if sg==-1: openings.extend([(x+1.31,0,.94,2.22,'door'),(x+3.79,.86,1.65,1.30,'win')])
                else: openings.extend([(x+1.38,.93,1.22,1.26,'win'),(x+4.18,.93,1.22,1.26,'win')])
            facade(b,k,'y',y,L,R,sg,openings)
        for x,sg in [(L,-1),(R,1)]:
            openings=[(y,1.12,.85,.96,'win') for y in ((4.5,) if sg==-1 else (-.1,4.5))]
            facade(b,k,'x',x,F,B,sg,openings)
            if not b.far:
                for idx,y in enumerate((-.62,1.1,6.26) if sg==-1 else (.92,6.75)):
                    if (idx+k)%3==0 or (k==0 and idx==1):
                        low=z+.13;high=low+(1.86 if idx%2==0 else 2.76)
                        tin(b,'Envelope_Repairs',y-.73,y+.73,lambda u,v,w:(x+sg*(.15+w),u,low+v*(high-low)),darkmetal if idx%2 else metal)
    for x in (L,R):
        b.mesh('Roof_Side_infill',[(x,F,9.75),(x,B,9.75),(x,B,roofz(B)),(x,F,roofz(F))],[(0,1,2,3)],paint[2])
    b.box('Roof_Rear_head',((L+R)/2,B,(9.75+roofz(B))/2),(R-L,.15,roofz(B)-9.75),paint[2])
    b.box('Roof_Front_head',((L+R)/2,F,9.82),(R-L,.15,.17),wood)
    y0,y1=-5.31,B+.27
    for j in range(17):
        x1=L-.32+j*(R-L+.64)/17;x2=L-.32+(j+1)*(R-L+.64)/17
        for row in range(4):
            lo=y0+(y1-y0)*row/4;hi=y0+(y1-y0)*(row+1)/4+.025
            tin(b,'Roof_Lapped_iron',x1,x2,lambda u,v,w:(u,lo+v*(hi-lo),roofz(lo+v*(hi-lo))+w+.012*row),metal if (j+3*row)%11 else darkmetal)
        if b.near:
            for r in range(9):
                y=y0+.20+r*(y1-y0-.40)/8
                b.box('Roof_Fixings',(x1+.05,y,roofz(y)+.065),(.036,.036,.026),bolt)
    for x in (L-.32,R+.32):beam(b,'Roof_Verge',(x,y0,roofz(y0)-.035),(x,y1,roofz(y1)-.035),.11,.126,wood)
    for y in (y0,y1):b.box('Roof_Eaves',((L+R)/2,y,roofz(y)-.065),(R-L+.66,.09,.145),wood)
    for i in range(23):
        x=L+.12+i*(R-L-.24)/22
        beam(b,'Roof_Rafter_tails',(x,F+.05,roofz(F)-.13),(x,y0+.04,roofz(y0)-.13),.10,.16,timber)
    for x,y in [(L+1.26,.29),(L+2*bay-.16,5.92),(L+3*bay+1.26,.29)]:
        z=roofz(y)
        b.box('Roof_Flashing',(x,y,z+.054),(.67,.63,.075),darkmetal)
        for h,top,r,m in [(0,.16,.205,iron),(.08,.85,.116,iron),(.67,.73,.14,bolt),(.83,.90,.225,iron)]:
            line(b,'Roof_Stove_flues',(x,y,z+h),(x,y,z+top),r,m,14)
    for y in (y0-.04,y0-.17):b.box('Roof_Gutter',((L+R)/2,y,roofz(y0)-.11),(R-L+.66,.024,.13),darkmetal)
    b.box('Roof_Gutter',((L+R)/2,y0-.104,roofz(y0)-.171),(R-L+.66,.16,.027),darkmetal)
    for x in (L+.16,R-.18):
        pts=[(x,y0-.1,roofz(y0)-.16),(x,y0-.1,9.18),(x,-5.05,8.94),(x,-5.05,.33),(x,-5.23,.23)]
        for a,d in zip(pts,pts[1:]):line(b,'Roof_Downpipes',a,d,.059,darkmetal,10)

def rail(b,n,a,d):
    length=(Vector(d)-Vector(a)).length
    steps=max(1,math.ceil(length/1.85))
    for i in range(steps+1):
        x,y,z=Vector(a).lerp(Vector(d),i/steps)
        line(b,n,(x,y,z),(x,y,z+1.04),.026)
        if b.near:line(b,n+'_Sockets',(x,y,z+.01),(x,y,z+.066),.050,iron)
    for h,r in ((.53,.019),(1.03,.031)):
        line(b,n,(a[0],a[1],a[2]+h),(d[0],d[1],d[2]+h),r)
def galleries(b):
    outer=-5.05; inner=F-.03
    for i in range(9):
        x=L+i*(R-L)/8
        b.box('Gallery_Pier',(x,outer,.21),(.43,.43,.42),concrete)
        b.box('Gallery_Posts',(x,outer,5.02),(.165,.172,9.33),timber)
        for z in levels[1:]:
            for sg in (-1,1):
                if (i==0 and sg<0) or (i==8 and sg>0):continue
                beam(b,'Gallery_Knee_braces',(x,outer,z-.87),(x+.66*sg,outer,z-.18),.12,.14,wood)
                if b.near:line(b,'Gallery_Coach_bolts',(x,outer-.104,z-.66),(x,outer-.083,z-.66),.037,bolt)
            beam(b,'Gallery_Knee_braces',(x,outer,z-.99),(x,outer+.79,z-.16),.12,.13,wood)
    for z in levels[1:]:
        for yy in (outer,inner):
            b.box('Gallery_Bearers',((L+R)/2,yy,z-.164),(R-L+.16,.17,.235),timber)
        for i in range(17):
            x=L+i*(R-L)/16
            b.box('Gallery_Joists',(x,(inner+outer)/2,z-.108),(.103,inner-outer+.18,.13),timber)
        for j in range(10):
            for i in range(6):
                dx=(R-L)/6
                b.box('Gallery_Floorboards',(L+(i+.5)*dx,outer+(j+.5)*(inner-outer)/10,z-.035),(dx-.009,(inner-outer)/10-.007,.07),wood)
        rail(b,'Gallery_Street_rail',(L,outer,z),(R,outer,z))
        rail(b,'Gallery_End_rail',(R,outer,z),(R,inner,z))
    # Two flights flank a central well. Whole-floor platforms meet the gallery end.
    farx,nearx=L-2.08,L-.70
    south,north=-4.11,-1.83
    landing_low=-5.09
    for k in range(3):
        z=levels[k]
        b.box('Stair_Gallery_level_landings',((L+farx-.60)/2,(south+landing_low)/2,z-.062),(L-(farx-.60),south-landing_low,.124),wood)
        rail(b,'Stair_South_edge',(farx-.60,landing_low,z),(L,landing_low,z))
        if k>0:rail(b,'Stair_Outer_edge',(farx-.60,landing_low,z),(farx-.60,south,z))
        if k==2:rail(b,'Stair_Top_guard',(farx-.60,south,z),(farx+.58,south,z))
    for k in range(2):
        base=levels[k];half=(levels[k+1]-base)/2
        deck=base+half
        b.box('Stair_Return_landings',((farx+nearx)/2,north+.56,deck-.061),(nearx-farx+1.22,1.14,.122),wood)
        rail(b,'Stair_Return_guard',(farx-.61,north+1.12,deck),(nearx+.61,north+1.12,deck))
        for x in (farx-.61,nearx+.61):rail(b,'Stair_Return_guard',(x,north,deck),(x,north+1.12,deck))
        for x,y0,y1,z in [(farx,south,north,base),(nearx,north,south,deck)]:
            dy=(y1-y0)/9
            for i in range(9):
                b.box('Stair_Individual_treads',(x,y0+(i+.5)*dy,z+(i+1)*half/9-.033),(1.18,abs(dy)+.016,.066),wood)
            for sg in (-1,1):
                xx=x+sg*.575
                beam(b,'Stair_Stringers',(xx,y0,z-.057),(xx,y1,z+half-.057),.091,.165,timber)
                rail(b,'Stair_Flight_rail',(xx,y0,z),(xx,y1,z+half))
    for x in (farx-.54,nearx+.53):
        for y,top in [(landing_low+.11,levels[-1]),(north+.94,levels[-2]+1.575)]:
            b.box('Stair_Stone_feet',(x,y,.19),(.37,.37,.38),concrete)
            b.box('Stair_Props',(x,y,(top+.33)/2),(.124,.124,top-.33),timber)
    # Level approach from the west side of the bottom landing.
    for i in range(2):
        b.box('Stair_Entry_step',(farx-.77-i*.27,(south+landing_low)/2,.14-i*.045),(.30,south-landing_low,.17-i*.09),wood)

def table(b,n,x,y,z,w,d,h):
    b.box(n,(x,y,z+h-.04),(w,d,.08),wood)
    for sx in (-1,1):
        for sy in (-1,1):b.box(n,(x+sx*(w/2-.11),y+sy*(d/2-.1),z+h/2),(.085,.085,h),timber)
def bench(b,n,x,y,z,w):
    table(b,n,x,y,z,w,.36,.47)
def partition(b,n,side,t,a,d,z,door=None):
    def part(u,h,w,hh):
        pos=(u,t,z+h) if side=='y' else (t,u,z+h)
        dims=(w,.102,hh) if side=='y' else (.102,w,hh)
        b.box(n,pos,dims,plaster)
    if door is None:part((a+d)/2,1.48,d-a,2.96)
    else:
        for s,e in ((a,door-.46),(door+.46,d)):
            if e>s:part((s+e)/2,1.48,e-s,2.96)
        part(door,2.55,.92,.82)
def furniture(b,k):
    z=levels[k];p=f'Floor{k+1}_'
    b.box(p+'Deck',((L+R)/2,(F+B)/2,z-.071),(R-L,B-F,.142),wood)
    if not b.near:return
    for j in range(1,4):
        if k==0 and j==2:partition(b,p+'Partitions','x',L+j*bay,F,B,z,1.1)
        else:partition(b,p+'Partitions','x',L+j*bay,F,B,z)
    for a in range(4):
        x=L+a*bay
        if k==0 and a in (1,2):
            if a==1:
                for i in range(4):
                    table(b,p+'Prep_counters',x+.85,1.14+i*1.64,z,1.20,1.46,.87)
                for j in range(2):
                    b.box(p+'Cast_ranges',(x+3.25+j*.86,5.92,z+.49),(.84,1.13,.98),iron)
                    line(b,p+'Cooking_rings',(x+3.25+j*.86,5.94,z+.986),(x+3.25+j*.86,5.94,z+1.02),.27,bolt,16)
                for shelf in (.55,1.13,1.71):
                    b.box(p+'Pantry_shelves',(x+2.8,7.94,z+shelf),(4.0,.68,.065),wood)
                    for j in range(7):line(b,p+'Kitchen_jars',(x+1.2+j*.48,7.9,z+shelf+.036),(x+1.2+j*.48,7.9,z+shelf+.26),.088,linen[(j+1)%5])
            else:
                for i in range(4):
                    cy=-1.9+i*2.7
                    table(b,p+'Dining_tables',x+2.85,cy,z,3.65,.86,.79)
                    for sg in (-1,1):bench(b,p+'Dining_benches',x+2.85,cy+sg*.82,z,3.47)
            continue
        split=x+bay/2;start=1.55
        partition(b,p+'Bed_dividers','x',split,start,B,z)
        for idx,(left,right) in enumerate(((x,split),(split,x+bay))):
            partition(b,p+'Room_entries','y',start,left,right,z,(left+right)/2)
            coords=[(left+.62,B-1.26),(right-.62,B-1.26)]
            if idx==1:coords.append((right-.62,B-3.65))
            for num,(bx,by) in enumerate(coords):
                key=p+f'Bed_{a+1}_{idx+1}_{num+1}'
                b.box(key+'_Frame',(bx,by,z+.30),(.87,1.98,.17),timber)
                b.box(key+'_Mattress',(bx,by,z+.455),(.83,1.90,.16),linen[0])
                b.box(key+'_Quilt',(bx,by-.25,z+.56),(.845,1.37,.09),linen[(k+a+idx+num)%5])
                b.box(key+'_Pillow',(bx,by+.64,z+.576),(.65,.37,.15),linen[0])
                b.box(key+'_Head',(bx,by+1,z+.41),(.89,.074,.82),wood)
                for sg in (-1,1):b.box(key+'_Feet',(bx+sg*.32,by-.89,z+.14),(.095,.095,.28),timber)
        table(b,p+'Flat_tables',x+4.02,-1.22,z,1.61,.85,.76)
        for sg in (-1,1):bench(b,p+'Flat_benches',x+4.02,-1.22+sg*.69,z,1.45)
        b.box(p+'Dressers',(x+.66,.54,z+.55),(.79,1.51,1.10),paint[3])

def cloth(b,n,x,y,z,w,h,m):
    vs=[];cols=12
    for j in range(4):
        for i in range(cols+1):
            u=i/cols;v=j/3
            vs.append((x+(u-.5)*w,y+.036*math.sin(u*math.tau*3+.7*v)+.072*v*v,
                       z-.042*math.sin(u*math.pi)-h*v+.028*v*math.sin(13*u)))
    b.mesh(n,vs,[(j*(cols+1)+i,j*(cols+1)+i+1,(j+1)*(cols+1)+i+1,(j+1)*(cols+1)+i) for j in range(3) for i in range(cols)],m)
def yard(b):
    rand=random.Random(451)
    b.box('Site_Gravel',(0,0,.055),(29.96,19.96,.11),grit)
    for x in [L+.14,L+bay,L+2*bay,L+3*bay,R-.14]:
        for y in (F+.1,B-.1):b.box('Site_Footings',(x,y,.17),(.60,.57,.34),concrete)
    def paving(x1,x2,y1,y2):
        nx=max(1,round((x2-x1)/1.85));ny=max(1,round((y2-y1)/1.77))
        for i in range(nx):
            for j in range(ny):
                dx=(x2-x1)/nx;dy=(y2-y1)/ny
                b.box('Yard_Path_flags',(x1+(i+.5)*dx,y1+(j+.5)*dy,.147),(dx-.025,dy-.025,.074),concrete)
    paving(-14.42,12.40,-5.28,F+.04);paving(-14.5,-13.42,-9.88,-5.28);paving(-14.5,8.7,-7.05,-6.16)
    # A fine wire lattice preserves a view through the yard boundary.
    def fence(x1,y1,x2,y2):
        length=math.hypot(x2-x1,y2-y1);n=math.ceil(length/2.3)
        for j in range(n+1):
            t=j/n;x=x1+(x2-x1)*t;y=y1+(y2-y1)*t
            b.box('Yard_Fence_posts',(x,y,.77),(.10,.11,1.36),wood)
            b.box('Yard_Fence_caps',(x,y,1.46),(.12,.13,.041),darkmetal)
        line(b,'Yard_Fence_wire',(x1,y1,1.33),(x2,y2,1.33),.017,iron)
        if not b.far:
            count=round(length/.24)
            for j in range(count):
                t=j/count;u=(j+1)/count
                x=x1+(x2-x1)*t;y=y1+(y2-y1)*t
                xx=x1+(x2-x1)*u;yy=y1+(y2-y1)*u
                # Cross the short ribbons to form a wire lattice.
                for base in (.16,.52,.88):
                    for h1,h2 in [(base,base+.36),(base+.36,base)]:
                        b.mesh('Yard_Fence_mesh',[(x,y,h1),(xx,yy,h2),(xx,yy,h2+.012),(x,y,h1+.012)],[(0,1,2,3)],iron)
    fence(-14.75,-9.74,-14.75,8.85);fence(-13.36,-9.74,14.75,-9.74);fence(14.75,-9.74,14.75,8.85)
    # Open front gate is aligned with the west stair approach.
    for h in (.27,1.28):line(b,'Yard_Gate',(-14.73,-9.72,h),(-14.51,-8.43,h),.028)
    for x,y in [(-14.73,-9.72),(-14.51,-8.43)]:line(b,'Yard_Gate',(x,y,.24),(x,y,1.30),.028)
    for y,x in [(-7.69,-8.1),(-8.51,5.25)]:
        for xx in (x-2.88,x+2.88):
            b.box('Yard_Line_posts',(xx,y,1.16),(.10,.10,2.10),wood)
        for j in range(8):
            x1=x-2.88+.72*j;x2=x1+.72
            ht=lambda xx:2.14-.15*(1-((xx-x)/2.88)**2)
            line(b,'Yard_Clothesline',(x1,y,ht(x1)),(x2,y,ht(x2)),.014,timber,5)
            if j in (0,1,3,4,5,7):
                cloth(b,'Yard_Laundry',x1+.36,y,ht(x1+.36),.59,.69+(j%3)*.14,linen[(j+(1 if y<-8 else 0))%5])
                if b.near:
                    for s in (-.23,.23):b.box('Yard_Clothespegs',(x1+.36+s,y,ht(x1+.36)+.015),(.029,.04,.076),wood)
    for x,y in [(-7.1,-4.52),(.9,-4.42),(7.0,-7.5)]:bench(b,'Yard_Benches',x,y,.18,1.50)
    x,y=1.5,-7.77
    for dx in (-.56,.56):b.box('Yard_Trough_feet',(x+dx,y,.43),(.23,.51,.58),concrete)
    b.box('Yard_Basin',(x,y,.70),(1.66,.77,.13),concrete)
    for sg in (-1,1):
        b.box('Yard_Basin',(x+sg*.80,y,.87),(.10,.78,.34),concrete)
        b.box('Yard_Basin',(x,y+sg*.34,.87),(1.55,.095,.34),concrete)
    b.box('Yard_Water',(x,y,.834),(1.48,.58,.03),water)
    line(b,'Yard_Tap',(x,y+.46,.11),(x,y+.46,1.27),.041,iron)
    line(b,'Yard_Tap',(x,y+.46,1.26),(x,y+.08,1.26),.034,brass)
    line(b,'Yard_Tap',(x,y+.08,1.26),(x,y+.08,1.16),.034,brass)
    for k in (1,2):
        for i,x in enumerate((L+3.1,L+10.24,R-3.85)):
            z=levels[k]
            cloth(b,'Gallery_Drying_linen',x,-5.105,z+1.055,.63+i*.12,.56+i*.08,linen[(i+2*k)%5])
    for j in range(15):
        x=9.75+(j%5)*.225;y=-4.29;z=.30+(j//5)*.188
        line(b,'Yard_Split_logs',(x,y-.28,z),(x+.015,y+.28,z+.01),.116,doorwood,7)
        line(b,'Yard_Log_ends',(x,y-.29,z),(x,y-.278,z),.106,wood,7)
    for x,y,z in [(L+3.1,-4.3,.19),(R-2,-4.04,.19),(-5.6,-4.0,3.45),(3.24,-4.12,6.60)]:
        b.rod('Garden_Pots',(x,y,z),(x,y,z+.38),.17,brick,12,.24)
        for j in range(18 if b.near else 8):
            a=rand.random()*math.tau;dx=math.cos(a);dy=math.sin(a);h=rand.uniform(.53,.88)
            b.mesh('Garden_Leaves',[(x,y,z+.33),(x+.14*dx-.064*dy,y+.14*dy+.064*dx,z+h-.11),(x+.26*dx,y+.26*dy,z+h),(x+.14*dx+.064*dy,y+.14*dy-.064*dx,z+h-.11)],[(0,1,2,3)],leaf)
    for i in range(480 if b.near else 130 if not b.far else 35):
        x=rand.uniform(-14.5,14.5);y=rand.uniform(-9.62,9.60)
        if L-.42<x<R+.45 and -5.42<y<B+.18:continue
        if -7.1<y<-6.10 or x< -13.39 and y< -4.11:continue
        for j in range(6):
            dx=rand.uniform(-.13,.13);dy=rand.uniform(-.12,.12)
            b.mesh('Yard_Weed_tufts',[(x+dx,y+dy,.111),(x+dx+.027,y+dy,.111),(x+dx*1.5,y+dy*1.5,.14+rand.random()*.17)],[(0,1,2)],rand.choice(grass))

def utilities(b):
    # Wash facilities share the narrow eastern service yard.
    x,y=13.24,2.2
    b.box('Wash_Boiler_hearth',(x,y,.40),(1.25,1.26,.57),brick)
    b.rod('Wash_Copper_vessel',(x,y,.68),(x,y,1.20),.44,brass,18,.52)
    b.rod('Wash_Vessel_rim',(x,y,1.19),(x,y,1.24),.55,iron,18)
    b.rod('Wash_Vessel_lid',(x,y,1.24),(x,y,1.32),.53,darkmetal,18,.11)
    b.box('Wash_Fire_door',(x,y-.635,.42),(.53,.055,.34),iron)
    line(b,'Wash_Stovepipe',(x,y+.53,.62),(x,y+.53,3.18),.086,iron,10)
    for j in range(3):
        y=4.0+j*1.37
        b.box('Wash_Privy_doors',(13.86,y,1.23),(.077,1.17,2.12),paint[(j+3)%6])
        b.box('Wash_Privy_latches',(13.92,y+.39,1.22),(.07,.115,.04),iron)
        for z in (.42,1.90):b.box('Wash_Privy_straps',(13.914,y-.38,z),(.031,.30,.045),iron)
        for sg in (-1,1):b.box('Wash_Privy_screens',(13.10,y+sg*.64,1.26),(1.54,.086,2.20),wood)
        b.box('Wash_Privy_roofs',(13.10,y,2.43),(1.73,1.40,.105),darkmetal)
    mx=-9.68
    b.box('Services_Meter_backboard',(mx,B+.144,1.09),(1.56,.15,1.50),wood)
    for i,m in enumerate((brass,iron)):
        x=mx-.40+i*.79
        b.box('Services_Meters',(x,B+.275,1.08),(.32,.20,.37),m)
        line(b,'Services_Riser',(x,B+.24,.22),(x,B+.24,1.05),.044,iron)
        line(b,'Services_Riser',(x,B+.24,1.19),(x,B+.24,2.07),.044,iron)
        line(b,'Services_Riser',(x,B+.24,2.05),(x,B-.02,2.05),.044,iron)
    for i in range(6):
        x=-12+(i%3-1)*.54;z=.65+(i//3)*.60
        line(b,'Services_Bank_stubs',(x,9.39,z),(x,9.95,z),.056,iron)
        line(b,'Services_Union_bands',(x,9.76,z),(x,9.85,z),.073,brass if i<2 else darkmetal)
        if i>1:line(b,'Services_Blank_caps',(x,9.93,z),(x,9.97,z),.073,darkmetal)
    b.box('Services_Backplate',(-12,9.36,.91),(1.52,.13,.98),darkmetal)
    for x in (-12.55,-11.45):b.box('Services_Bank_legs',(x,9.36,.33),(.09,.10,.49),iron)
    b.box('Services_Covered_trench',(-11.03,9.06,.139),(2.87,.46,.048),concrete)

def domestic_details(b):
    # Scattered tools, storage and washing belong to individual households.
    for x,y,z,r,h in [(-9.0,-3.79,.18,.25,.49),(8.59,-3.92,.18,.24,.51),
                        (3.18,-3.88,levels[1],.17,.33),(-8.80,-3.88,levels[2],.16,.31),
                        (2.9,-7.42,.114,.18,.32),(6.1,-8.88,.114,.17,.28)]:
        b.rod('Yard_Tapered_pails',(x,y,z),(x,y,z+h),r*.80,metal,14,r)
        line(b,'Yard_Pail_interiors',(x,y,z+h+.002),(x,y,z+h+.008),r*.90,iron,14)
        for hh in (.13,.85):
            rr=r*(.8+.2*hh)
            line(b,'Yard_Pail_hoops',(x,y,z+h*hh),(x,y,z+h*hh+.022),rr+.009,darkmetal,14)
        if b.near:
            points=[(x+r*math.cos(j*math.pi/8),y,z+h*.82+r*math.sin(j*math.pi/8)) for j in range(9)]
            for a,d in zip(points,points[1:]):line(b,'Yard_Pail_handles',a,d,.011,iron,5)
    for x,y in [(L+6.40,-3.73),(L+17.25,-3.70)]:
        beam(b,'Yard_Broomsticks',(x,y-.23,.23),(x+.36,y,1.39),.034,.034,wood)
        b.box('Yard_Broomheads',(x,y-.22,.26),(.34,.10,.21),timber)
    if b.near:
        rand=random.Random(1869)
        for i in range(140):
            x=rand.uniform(-14.72,14.71);y=rand.choice([-9.49,-5.69])+rand.uniform(-.15,.15)
            if x< -13.33:continue
            for j in range(6):
                xx=x+rand.uniform(-.10,.10);yy=y+rand.uniform(-.12,.12)
                b.mesh('Yard_Long_grass',[(xx,yy,.112),(xx+.025,yy,.112),
                       (xx+rand.uniform(-.13,.13),yy+.07,rand.uniform(.20,.34))],[(0,1,2)],rand.choice(grass))
        for k,z in enumerate(levels):
            p=f'Floor{k+1}_'
            for apt in range(4):
                if k==0 and apt in (1,2):continue
                x=L+bay*apt
                for bedidx,(bx,by) in enumerate([(x+.62,B-1.26),(x+bay/2-.62,B-1.26),
                        (x+bay/2+.62,B-1.26),(x+bay-.62,B-1.26),(x+bay-.62,B-3.65)]):
                    for j in range(2):
                        b.box(p+'Blanket_bindings',(bx,by-.72+j*.07,z+.61),(.849,.033,.018),linen[(k+apt+bedidx+1)%5])
                for j in range(3):
                    b.box(p+'Cupboard_fronts',(x+1.065,.54,z+.23+j*.321),(.040,1.39,.298),wood)
                    b.box(p+'Cupboard_pulls',(x+1.096,.54,z+.25+j*.321),(.055,.16,.035),bolt)
                for j in range(2):
                    bx=x+3.8+j*.48
                    line(b,p+'Enamel_bowls',(bx,-1.22,z+.765),(bx,-1.22,z+.841),.086,linen[0],12)
                for j in range(2):
                    xx=x+.45+1.06*j
                    b.box(p+'Underbed_chests',(xx,3.7,z+.25),(.58,.74,.48),timber)
                    b.box(p+'Chest_lids',(xx,3.7,z+.514),(.62,.76,.052),wood)
            if k==0:
                for j in range(4):
                    x=L+2*bay+2.85;cy=-1.9+j*2.7
                    for i in range(5):
                        for sg in (-1,1):
                            line(b,p+'Dinner_plates',(x+(i-2)*.63,cy+sg*.22,z+.791),(x+(i-2)*.63,cy+sg*.22,z+.805),.102,linen[0],12)
                line(b,p+'Range_outlet',(L+bay+3.25,5.92,z+1.07),(L+2*bay-.16,5.92,z+1.07),.095,iron,10)
                for x in (L+1.26,L+3*bay+1.26):
                    b.box(p+'Room_hearth',(x,.29,z+.06),(1.02,.94,.12),brick)
                    b.box(p+'Room_stoves',(x,.29,z+.43),(.60,.53,.64),iron)
                    b.box(p+'Stove_hatch',(x,.009,z+.42),(.40,.035,.34),darkmetal)
            for x,y in [(L+1.26,.29),(L+2*bay-.16,5.92),(L+3*bay+1.26,.29)]:
                start=z if k else z+(.98 if y>1 else .75)
                top=roofz(y) if k==2 else levels[k+1]
                line(b,p+'Stove_flues',(x,y,start),(x,y,top),.095,iron,10)

def finish_lod(b):
    b.finish()
    bpy.ops.object.select_all(action='DESELECT')
    copies=[]
    for original in b.col.objects:
        ob=original.copy();ob.data=original.data.copy();scene.collection.objects.link(ob)
        copies.append(ob);ob.select_set(True)
    bpy.context.view_layer.objects.active=copies[-1];bpy.ops.object.join()
    ob=copies[-1];ob.name='DenseHousingG1_'+b.lod
    ob.data.calc_loop_triangles()
    bounds=[[round(fn(v.co[i] for v in ob.data.vertices),3) for i in range(3)] for fn in (min,max)]
    assert all(a>=b for a,b in zip(bounds[0],[-15,-10,0])) and all(a<=b for a,b in zip(bounds[1],[15,10,13.4])),bounds
    return ob,dict(triangles=len(ob.data.loop_triangles),bounds=bounds)
collections=[];exports=[];metrics={}
for lod in ('near','medium','far'):
    b=HousingMesh(lod,'Prefab_apartments',uv)
    shell(b);galleries(b);yard(b);utilities(b);domestic_details(b)
    for k in range(3):furniture(b,k)
    ob,metrics[lod]=finish_lod(b)
    collections.append(b.col);exports.append(ob)
near=collections[0]
beds=[sum(o.name.startswith(f'Floor{k+1}_Bed_') and o.name.endswith('_Mattress') for o in near.objects) for k in range(3)]
assert beds==[10,20,20],beds
assert metrics['near']['triangles']>metrics['medium']['triangles']>metrics['far']['triangles']
bpy.ops.object.select_all(action='DESELECT')
for ob in exports:ob.select_set(True)
bpy.context.view_layer.objects.active=exports[0]
bpy.ops.export_scene.gltf(filepath=str(out/'dense_housing_g1.glb'),export_format='GLB',use_selection=True,export_animations=False)
for ob in exports:bpy.data.objects.remove(ob,do_unlink=True)
for col in collections[1:]:col.hide_render=True;col.hide_viewport=True
report=dict(plot_m=[30,20],tiles=[15,10],flats_per_floor=[2,4,4],beds_per_floor=beds,sleep_capacity=sum(beds),lods=metrics)
(out/'dense_housing_g1_metrics.json').write_text(json.dumps(report,indent=2)+'\n')
def aim(ob,target):ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
scene.world=bpy.data.worlds.new('Overcast daylight');scene.world.use_nodes=True
sky=scene.world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.85,.86,.88,1);sky.inputs[1].default_value=.65
for loc,target,watts,size in [((-14,-21,23),(0,-2,3),5900,13),((14,-5,15),(0,0,3),2700,11),((3,13,21),(0,0,2),3600,12)]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    ob=bpy.context.object;ob.data.energy=watts;ob.data.shape='DISK';ob.data.size=size;aim(ob,target)
bpy.ops.object.light_add(type='SUN',location=(-12,-18,23))
sun=bpy.context.object;sun.data.energy=1.55;sun.data.angle=.17;aim(sun,(0,0,0))
bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.014))
bpy.context.object.data.materials.append(material('Studio_floor',(.66,.632,.59)))
bpy.ops.object.camera_add()
cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1600;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
def pose(loc,target,scale):
    cam.location=loc;aim(cam,target);cam.data.ortho_scale=scale
def render(name,loc,target,scale):
    pose(loc,target,scale);scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
hero=((-18,-46,17.2),(0,.1,4.30),36.7)
pose(*hero);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'dense_housing_g1.blend'),compress=True)
render('overview',*hero)
render('gallery-and-yard',(-16,-28,10.8),(-5.0,-4.45,4.85),19.6)
render('reverse',(23,34,17.8),(.2,.3,4.05),39)
for k,label in [(0,'ground-floor'),(1,'typical-upper-floor')]:
    for ob in near.objects:ob.hide_render=not ob.name.startswith(f'Floor{k+1}_')
    render(label,(1.4,-8,36),(.70,2.68,levels[k]+.65),27.5)
print('BASIC_APARTMENTS_READY',report,flush=True)
