"""Build the TL2 Shared House, its three runtime meshes and furnished review views.
Model coordinates are metres. The public entrance faces south (negative Y).
"""
import argparse
import json
import math
from pathlib import Path
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from housing_mesh import HousingMesh

parser = argparse.ArgumentParser()
parser.add_argument('--output', required=True, type=Path)
out = parser.parse_args(sys.argv[sys.argv.index('--') + 1:]).output.resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
pi = math.pi
PLOT = (16, 10)
L, R, F, B = -6.15, 6.25, -3.04, 4.56
CY, EAVE, RIDGE = (F+B)/2, 5.16, 6.59
FLOORS = (.31, 2.85)
M = {}
UV = {}
# Palettes are sRGB, like the packed atlas images.
def linear(v):
    return ((v+.055)/1.055)**2.4 if v>.04045 else v/12.92

def mat(name, rgb, rough=.83, metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    c=tuple(linear(v) for v in rgb)+(1,)
    m.diffuse_color=c
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=c
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    M[name]=m
    return m

rng=np.random.default_rng(426)
def noise(n, freq):
    # Periodic continuous value noise for baked, game-compatible finishes.
    field=rng.normal(size=(freq,freq))
    u=np.arange(n)*freq/n
    i=u.astype(int); t=u-i; t=t*t*(3-2*t)
    lo=field[i[:,None],i]*(1-t)+field[i[:,None],(i+1)%freq]*t
    hi=field[((i+1)%freq)[:,None],i]*(1-t)+field[((i+1)%freq)[:,None],(i+1)%freq]*t
    return lo*(1-t[:,None])+hi*t[:,None]

def bake(m,rgb,repeat):
    n=rgb.shape[0]
    im=bpy.data.images.new(m.name+'_albedo',width=n,height=n,alpha=False)
    # Generated image pixels are written in scene-linear space when packed as sRGB.
    rgba=np.ones((n,n,4),np.float32); rgba[:,:,:3]=np.clip(rgb,.02,.98)
    im.pixels.foreach_set(rgba.ravel()); im.pack()
    node=m.node_tree.nodes.new('ShaderNodeTexImage'); node.image=im
    m.node_tree.links.new(node.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    UV[m]=repeat

def surface(name,rgb,scale,coarse=.06):
    m=mat(name,rgb); n=384
    v=noise(n,6)*coarse+noise(n,34)*.045+rng.normal(0,.038,(n,n))
    if name in ('Weathered_oak','Oiled_sash_timber','Scrubbed_floorboards'):
        y,x=np.indices((n,n))/n
        grain=y*47+.52*noise(n,4)+.32*np.sin(x*2*pi)
        v=.018*noise(n,5)+.019*np.cos(2*pi*grain)+.018*np.cos(2*pi*grain*3)+rng.normal(0,.011,(n,n))
    elif name in ('Natural_linen','Sage_blanket','Indigo_ticking','Madder_check','Ochre_wool'):
        y,x=np.indices((n,n))
        v=.008*noise(n,7)+.013*np.cos(2*pi*y/4)+.011*np.cos(2*pi*x/5)
    elif 'plain_tiles' in name:
        v=.024*noise(n,7)+.016*noise(n,48)+rng.normal(0,.013,(n,n))
    elif name=='Honey_sandstone':
        v*=.33
    bake(m,np.array(rgb)[None,None,:]+v[:,:,None],scale)
    return m

def masonry(washed=False):
    n=1280 if washed else 768
    size=7.36 if washed else 2.76
    y,x=np.indices((n,n))*size/n
    w,h=.230,.092
    grit=noise(n,80)*.0024+rng.normal(0,.0012,(n,n))
    yy=y+grit; row=np.floor(yy/h).astype(int)
    xx=x+row%2*w*.5+grit*1.4
    ix=np.floor(xx/w).astype(int); palette=rng.normal(size=(96,96))
    tint=palette[row%96,ix%96]
    edge=np.minimum.reduce([xx%w,w-xx%w,yy%h,h-yy%h])
    clay=np.clip((edge-.0023)/.006,0,1)
    tex=noise(n,35)*.031+noise(n,9)*.018+rng.normal(0,.026,(n,n))
    brick=np.array([.57,.334,.225])+tint[:,:,None]*[.060,.049,.040]+tex[:,:,None]
    mortar=np.array([.62,.554,.46])+tex[:,:,None]*.8
    colour=mortar*(1-clay[:,:,None])+brick*clay[:,:,None]
    if washed:
        # Large islands of remaining lime plaster with granular, undercut edges.
        field=noise(n,5)*.50+noise(n,11)*.30+noise(n,28)*.16+noise(n,96)*.075+tex
        keep=np.clip((field+.20+noise(n,270)*.07)*8,0,1)
        lime=np.array([.81,.76,.665])+tex[:,:,None]*1.25+noise(n,17)[:,:,None]*.023
        colour=colour*(1-keep[:,:,None])+lime*keep[:,:,None]
    m=mat('Flaking_limewash' if washed else 'Handmade_brick_and_lime_mortar',(.61,.41,.31))
    bake(m,colour,size)
    return m

brick=masonry(); plaster=masonry(True)
stone=surface('Honey_sandstone',(.65,.585,.485),1.6)
clay=surface('Kiln_fired_plain_tiles',(.50,.304,.193),1.3,.069)
clay2=surface('Smoked_plain_tiles',(.425,.271,.175),1.3,.059)
clay3=surface('Lichen_plain_tiles',(.477,.373,.233),1.2,.076)
earth=surface('Straw_and_loam',(.395,.355,.23),1.4)
soil=surface('Turned_garden_soil',(.291,.224,.151),.8)
gravel=surface('Gravel_and_dust',(.53,.462,.355),.65)
oak=surface('Weathered_oak',(.415,.341,.254),1.2,.035)
joinery=surface('Oiled_sash_timber',(.299,.238,.179),1.7,.025)
floorwood=surface('Scrubbed_floorboards',(.525,.412,.29),1.5,.037)
slate=surface('Slate_and_lead',(.318,.328,.31),.9,.032)
coal=mat('House_coal',(.16,.155,.143)); iron=mat('Blackened_cast_iron',(.198,.193,.174),.55,.42)
copper=mat('Aged_copper',(.47,.302,.175),.52,.54); brass=mat('Brass_fittings',(.58,.47,.263),.44,.62)
lime=surface('Interior_lime_plaster',(.80,.757,.66),2.2,.018)
pane=[mat('Sash_glass_'+str(i),c,.27,.18) for i,c in enumerate([(.255,.28,.265),(.33,.337,.288),(.25,.226,.199)])]
linen=surface('Natural_linen',(.808,.758,.636),.63,.025)
cloth=[surface(n,c,.65,.02) for n,c in [('Sage_blanket',(.46,.499,.373)),('Indigo_ticking',(.354,.423,.453)),('Madder_check',(.593,.354,.271)),('Ochre_wool',(.67,.515,.335))]]
leaf=[mat('Leaf_'+str(i),c) for i,c in enumerate([(.284,.35,.176),(.386,.475,.207),(.461,.521,.313),(.327,.417,.283),(.455,.40,.216)])]
flower=[mat('Flower_'+str(i),c) for i,c in enumerate([(.78,.60,.174),(.542,.42,.563),(.777,.735,.614)])]
def wall(b,side,y,openings):
    # Break the solid shell around real through-openings.
    X=sorted(set([L,R]+[x+dx for x,z,w,h in openings for dx in (-w/2,w/2)]))
    Z=sorted(set([.25,EAVE]+[zz for x,z,w,h in openings for zz in (z,z+h)]))
    for x1,x2 in zip(X,X[1:]):
        for z1,z2 in zip(Z,Z[1:]):
            x,z=(x1+x2)/2,(z1+z2)/2
            if any(abs(x-c)<w/2 and f<z<f+h for c,f,w,h in openings):continue
            b.box(side+'Brickwork',(x,y,z),(x2-x1,.19,z2-z1),brick)
            if not b.far:b.box(side+'Inside_plaster',(x,y+(.106 if y==F else -.106),z),(x2-x1,.018,z2-z1),lime)

def window(b,side,x,y,z,w,h,sgn,seed):
    name=side+'Sash_'+str(seed); yf=y+.026*sgn
    b.box(name,(x,y,z+h/2),(w,.063,h),pane[seed%3])
    for dx in [-w/2+.037,w/2-.037]:
        b.box(name,(x+dx,yf+.03*sgn,z+h/2),(.073,.093,h),joinery)
    for dz in (.045,h*.50,h-.045):
        b.box(name,(x,yf+.035*sgn,z+dz),(w,.10,.073),joinery)
    if not b.far:
        for dx in (-w/6,w/6):b.box(name,(x+dx,yf+.055*sgn,z+h/2),(.026,.045,h-.08),oak)
        for dz in (h*.25,h*.75):b.box(name,(x,yf+.057*sgn,z+dz),(w-.08,.041,.026),oak)
        for s in [-1,1]:
            for k in range(5):
                a=x+s*(w*.5-.078-k*.026)
                b.mesh(name,[(a,yf+.021*sgn,z+.10),(a+s*.032,yf+.029*sgn,z+.10),(a+s*(.015+k*.016),yf+.029*sgn,z+h-.07),(a+s*(k*.016-.02),yf+.021*sgn,z+h-.07)],[(0,1,2,3)],linen)
    b.box(name+'_sill',(x,y+sgn*.075,z-.055),(w+.19,.36,.12),stone)
    b.box(name+'_lintel',(x,y+sgn*.039,z+h+.085),(w+.25,.26,.17),stone)

def door(b,side,x,y,sgn):
    n=side+'Door';z=.30;w=.96
    b.box(n,(x,y,1.31),(w,.085,2.02),joinery)
    for i in range(7):
        b.box(n,(x-w/2+(i+.5)*w/7,y+.059*sgn,1.31),(w/7-.012,.032,2.0),oak)
    for dx in (-.51,.51):b.box(n,(x+dx,y+.049*sgn,1.49),(.078,.125,2.42),joinery)
    b.box(n,(x,y,2.49),(w,.082,.31),pane[0])
    for zz in (2.32,2.66):b.box(n,(x,y+.05*sgn,zz),(1.04,.13,.069),joinery)
    b.box(n,(x,y+.05*sgn,2.49),(.037,.105,.30),oak);b.box(n,(x,y+.05*sgn,2.77),(1.32,.32,.18),stone)
    b.rod(n,(x+.33,y,1.28),(x+.33,y+sgn*.15,1.28),.043,brass)
    if sgn>0:
        b.box(n+'_step',(x,y+.20,.165),(1.30,.38,.12),stone)
        return
    b.box(n+'_step',(x,y+.21*sgn,.18),(1.30,.48,.26),stone)
    b.box(n+'_step',(x,y+.49*sgn,.105),(1.44,.30,.12),stone)

def shell(b):
    xs=(-5.02,-2.94,-1.32,1.53,3.20,5.05)
    for prefix,y,sgn in [('Front_',F,-1),('Rear_',B,1)]:
        centres=xs if y==F else (-4.41,-2.33,1.66,4.68)
        dx=.17 if y==F else -.23
        openings=[]
        for z in (.99,3.58):
            for x in centres:
                high_light = y==B and x>2.7
                openings.append((x,z+.67 if high_light else z,.78 if high_light else .88,.59 if high_light else 1.26))
        wall(b,prefix,y,openings+[(dx,.30,1.08,2.40)])
        for i,(x,z,w,h) in enumerate(openings):window(b,prefix,x,y,z,w,h,sgn,i)
        door(b,prefix,dx,y,sgn)
    for name,x,m in [('West_',L,plaster),('East_',R,brick)]:
        b.box(name+'Gable',(x,CY,(.25+EAVE)/2),(.21,B-F,EAVE-.25),m)
        for xx in [x-.104,x+.104]:
            face=(0,1,2) if xx>x else (2,1,0)
            b.mesh(name+'Pediment',[(xx,F,EAVE),(xx,B,EAVE),(xx,CY,RIDGE)], [face],m)
        sx=1 if x==R else -1
        vx=x+sx*.119
        b.box(name+'Attic_vent',(vx,CY,5.74),(.05,.52,.68),iron)
        for yy in (CY-.28,CY+.28):b.box(name+'Attic_vent',(vx+.02*sx,yy,5.74),(.08,.065,.71),stone)
        for zz in (5.38,6.10):b.box(name+'Attic_vent',(vx, CY,zz),(.15,.64,.083),stone)
        for i in range(6):b.box(name+'Attic_vent',(vx+.037*sx,CY,5.48+i*.095),(.07,.43,.041),oak)
    b.box('Footing',(0.05,CY,.19),(R-L+.18,B-F+.17,.24),stone)
    for wall_y in (F,B):
        b.box(('Front_' if wall_y==F else 'Rear_')+'Eaves',(0.05,wall_y,5.15),(R-L+.20,.30,.19),joinery)

def roof(b,rand):
    extent=(B-F)/2+.23;pitch=(RIDGE-EAVE)/((B-F)/2)
    def z(t):return RIDGE+.08-t*pitch
    low,hi=L-.19,R+.19
    for s in (-1,1):
        def point(x,t,dh=0):return (x,CY+s*t,z(t)+dh)
        b.mesh('Roof_Sarking',[point(low,0),point(hi,0),point(hi,extent),point(low,extent)],[(0,1,2,3) if s>0 else (3,2,1,0)],joinery)
        for x in (low,hi):b.rod('Roof_Verge',point(x,0),point(x,extent),.075,oak,4)
        if b.far:
            b.mesh('Roof_Clay', [point(low,0,.04),point(hi,0,.04),point(hi,extent,.04),point(low,extent,.04)],[(0,1,2,3) if s>0 else (3,2,1,0)],clay)
            continue
        rows=25 if b.near else 20;step=extent/rows;wid=.218 if b.near else .28
        for j in range(rows):
            t=j*step; x=low-(j%2)*wid*.5
            while x<hi:
                a=max(x,low)+.003;d=min(x+wid,hi)-.003;x+=wid
                if d-a<.035:continue
                tail=t+step+rand.uniform(-.008,.008);lift=rand.uniform(.006,.022);c=min(.011,(d-a)/6)
                if not b.near:
                    points=[point(a,t,.02),point(d,t,.02),point(d,tail,.045),point(a,tail,.045)]
                    b.mesh('Roof_Plain_tiles_'+str(s),points,[(0,1,2,3) if s>0 else (3,2,1,0)],rand.choice((clay,clay,clay2)))
                    continue
                coords=[(a,t),(d,t),(d,tail-.012),(d-c,tail),(a+c,tail),(a,tail-.013)]
                pts=[point(xx,tt,lift+.008+(tt-t)*.14) for xx,tt in coords]+[point(xx,tt,lift-.014+(tt-t)*.14) for xx,tt in coords]
                fs=[tuple(range(6))]+[(i,6+i,6+(i+1)%6,(i+1)%6) for i in (1,2,3,4)]
                if s<0:fs=[tuple(reversed(f)) for f in fs]
                b.mesh('Roof_Plain_tiles_'+str(s),pts,fs,rand.choices([clay,clay2,clay3],[.68,.20,.12])[0])
    for i in range(26):
        a=low+(hi-low)*i/26;d=low+(hi-low)*(i+1)/26-.008
        pts=[(x,CY+.09*math.cos(pi*k/8),RIDGE+.095+.085*math.sin(pi*k/8)) for x in (a,d) for k in range(9)]
        b.mesh('Roof_Segmental_ridge',pts,[(k,k+9,k+10,k+1) for k in range(8)],clay2)
    cx,cy=5.28,CY+.16
    b.box('Roof_Stack',(cx,cy,6.57),(.64,.51,.99),brick)
    for zz,wx,dy in [(6.97,.72,.58),(7.06,.80,.63)]:
        b.box('Roof_Stack',(cx,cy,zz),(wx,dy,.092),brick if zz<7 else stone)
    b.rod('Roof_Chimney_pot',(cx,cy,7.10),(cx,cy,7.34),.125,clay2,16,.14)
    b.rod('Roof_Pot_lip',(cx,cy,7.33),(cx,cy,7.394),.162,clay,16)
    b.rod('Roof_Soot',(cx,cy,7.393),(cx,cy,7.396),.110,coal,16)

def laundry(b):
    y=F-.39
    for idx,(x1,x2) in enumerate([(-3.36,-.93),(1.1,3.62)]):
        n='Front_Airer'; mid=(x1+x2)/2
        def height(x):return 3.58-.15*(1-((x-mid)/((x2-x1)/2))**2)
        for x in (x1,x2):
            b.rod(n,(x,F-.10,3.39),(x,y,3.59),.024,iron)
        for i in range(10):
            a=x1+(x2-x1)*i/10;d=x1+(x2-x1)*(i+1)/10
            b.rod(n,(a,y,height(a)),(d,y,height(d)),.010,oak,5)
        for j in range(3):
            x0=x1+.12+j*.76; w=[.55,.71,.62][j]; h=[.66,.79,.59][(j+idx)%3]
            columns,rows=(12,8) if b.near else (6,4) if not b.far else (3,2)
            for k in range(columns):
                for l in range(rows):
                    def point(k,l):
                        u,v=k/columns,l/rows;x=x0+w*u
                        return (x,y-.022-.115*v+.045*math.sin(10*u+1.8*v),height(x)-h*v-.07*math.sin(pi*u)*(1-v*.3))
                    colour=linen if (idx+j)%3!=2 else cloth[2]
                    if (l in (5,6) and j==1) or ((idx+j)%3==2 and (k%4==0 or l%3==1)):colour=cloth[(idx+j)%3] if j==1 else linen
                    b.mesh(n,[point(k,l),point(k+1,l),point(k+1,l+1),point(k,l+1)],[(0,1,2,3)],colour)
            for x in (x0+.055,x0+w-.055):b.box(n,(x,y-.015,height(x)),(.031,.042,.09),oak)

def barrel(b,x,y):
    n='Yard_Rain_butt'
    for z1,z2,r1,r2 in [(.1,.20,.31,.35),(.2,.57,.35,.39),(.57,1.02,.39,.339)]:
        b.rod(n,(x,y,z1),(x,y,z2),r1,oak,16,r2)
    for z,r in ((.24,.359),(.55,.395),(.94,.354)):
        b.rod(n,(x,y,z),(x,y,z+.038),r,iron,16)
    b.rod(n,(x,y,1.023),(x,y,1.028),.306,pane[0],16)

def foliage(b,x,y,z,rad,h,rand,n,group):
    for k in range(n):
        a=2*pi*k/n+rand.uniform(-.4,.4); d=rad*rand.uniform(.64,1.15);w=d*.30;hh=h*rand.uniform(.65,1.22)
        co,si=math.cos(a),math.sin(a)
        shape=[(x,y,z),(x+.45*d*co-w*si,y+.45*d*si+w*co,z+hh*.63),(x+.58*d*co,y+.58*d*si,z+hh*.93),(x+d*co,y+d*si,z+hh*.8),(x+.45*d*co+w*si,y+.45*d*si-w*co,z+hh*.58)]
        b.mesh(group,shape,[(0,1,2),(1,3,2),(2,3,4),(0,2,4)],rand.choice(leaf))

def yard(b,rand):
    b.box('Yard_Plot',(0,0,.055),(PLOT[0]-.10,PLOT[1]-.12,.11),earth)
    for i in range(4):
        b.box('Yard_Flagstones',(.17+rand.uniform(-.04,.04),-4.70+.34*i,.124),(1.12+rand.uniform(-.06,.04),.316,.045),stone)
    for a,d in [((-7.78,-4.76),(-.51,-4.76)),((.85,-4.76),(7.78,-4.76)),((-7.78,-4.76),(-7.78,4.76)),((7.78,-4.76),(7.78,4.76))]:
        delta=Vector(d)-Vector(a);cnt=round(delta.length/(.174 if b.near else .206 if not b.far else .285))
        ux,uy=delta.normalized();wide=.044
        for z in (.30,.58):b.rod('Yard_Fence_rails',(*a,z),(*d,z),.046,oak,4)
        for i in range(cnt+1):
            u=i/cnt;x=a[0]+delta.x*u;y=a[1]+delta.y*u;h=rand.uniform(.71,.81)
            w=wide if i%9 else .060
            b.box('Yard_Pickets',(x,y,(h+.11)/2),(2*w if ux else .063,.063 if ux else 2*w,h-.11),oak)
            pts=[(x+ux*s-uy*t,y+uy*s+ux*t,zz) for t in (-.032,.032) for s,zz in ((-w,h),(w,h),(0,h+.095))]
            b.mesh('Yard_Pickets',pts,[(0,1,2),(5,4,3),(1,4,5,2),(0,2,5,3)],oak)
    # Gate is hinged open into the entrance path.
    for z in (.34,.68):b.rod('Yard_Gate',(-.51,-4.76,z),(-.88,-3.88,z),.048,oak,4)
    for i in range(7):
        t=i/6;b.box('Yard_Gate',(-.51-.37*t,-4.76+.88*t,.52),(.065,.09,.82),oak)
    b.rod('Yard_Gate',(-.51,-4.76,.25),(-.88,-3.88,.74),.047,oak,4)
    # West-side coal bunker, open towards the path.
    lo,hi=L-1.47,L-.12;y1,y2=-.04,2.49
    for x in (lo,hi):
        for y in (y1,y2):b.box('Yard_Coal_store_posts',(x,y,.91),(.105,.12,1.65),joinery)
    for i in range(14):
        y=y1+(i+.5)*(y2-y1)/14
        b.box('Yard_Coal_store_boards',(lo,y,.855),(.071,(y2-y1)/14-.012,1.5),oak)
    for i in range(8):
        x=lo+(i+.5)*(hi-lo)/8;h=1.78+.35*(x-lo)
        b.box('Yard_Coal_store_boards',(x,y2,h/2),((hi-lo)/8-.01,.072,h),oak)
    for i in range(16):
        y=y1-.10+i*.184
        a=(lo-.10,y,1.80);d=(hi+.08,y,2.30)
        b.mesh('Yard_Coal_store_roof',[a,d,(d[0],y+.18,d[2]),(a[0],y+.18,a[2])],[(0,1,2,3)],slate)
        b.rod('Yard_Coal_store_roof',a,d,.024,iron,6)
    for i in range(130 if b.near else 37):
        x=rand.uniform(lo+.10,hi-.11);y=rand.uniform(y1+.1,y2-.1);h=.24+.9*(y-y1)/(y2-y1)+rand.uniform(-.1,.14);w=rand.uniform(.08,.17)
        b.rod('Yard_Lump_coal',(x,y,.13),(x+w*.12,y,h),w,coal,5,w*.62)
    barrel(b,L+.25,F-.59)
    # Rainwater goods drain down the west front corner into the barrel.
    for yy in (F-.19,B+.18):
        b.rod('Roof_Eaves_gutter',(L-.14,yy,5.10),(R+.14,yy,5.13),.055,iron,10)
    for a,d in [((L+.15,F-.19,5.10),(L+.15,F-.21,1.32)),((L+.15,F-.21,1.32),(L+.25,F-.59,1.07))]:
        b.rod('Front_Rainwater_pipe',a,d,.041,iron,8)
    for z in (1.71,3.10,4.55):b.box('Front_Rainwater_pipe',(L+.15,F-.154,z),(.111,.13,.052),iron)
    for x in (-5.19,-4.78):
        b.rod('Rear_Heating_service',(x,B+.09,.65),(x,B+.35,.65),.058,copper,10)
        b.rod('Rear_Heating_service',(x,B+.30,.65),(x,B+.34,.65),.092,brass,10)
        b.rod('Rear_Heating_service',(x,B+.13,.65),(x,B+.13,1.18),.040,copper)
    b.box('Rear_Heating_service',(-4.78,B+.14,1.23),(.27,.15,.24),brass)
    for k,(x,y,dx,dy) in enumerate([(2.63,-4.01,3.37,.9),(-1.77,-4.18,2.26,.55),(6.96,.1,.94,5.9)]):
        b.box('Yard_Kitchen_beds',(x,y,.139),(dx,dy,.06),soil)
    for k in range(11 if b.near else 6):
        x=1.27+(k%6)*.53;y=-4.27+(k//6)*.46
        foliage(b,x,y,.18,.24,.29,rand,9,'Yard_Cabbage_rows')
        foliage(b,x,y,.22,.122,.29,rand,6,'Yard_Cabbage_rows')
    for y in (-2.29,-1.57,-.85,-.13,.59,1.31,2.03):
        for s in (-1,1):
            b.rod('Yard_Bean_canes',(6.96+s*.39,y,.15),(6.96-s*.08,y+.12,1.68),.022,oak,6)
            if not b.far:
                for i in range(8):
                    t=i/9;foliage(b,6.96+s*(.39-.47*t),y+.12*t,.19+1.46*t,.11,.15,rand,4,'Yard_Climbing_beans')
    b.rod('Yard_Bean_canes',(6.96,-2.50,1.47),(6.96,2.36,1.47),.025,oak,6)
    if not b.far:
        for x,zz in [(-2.92,1.00),(-1.27,3.58),(3.19,1.00)]:
            b.box('Front_Window_box',(x,F-.16,zz+.02),(.51,.16,.13),oak)
            for i in range(7):
                foliage(b,x-.20+i*.066,F-.17,zz+.09,.10,rand.uniform(.15,.29),rand,6,'Front_Pelargoniums')
                if i%2==0:b.rod('Front_Pelargoniums',(x-.20+i*.066,F-.16,zz+.27),(x-.20+i*.066,F-.16,zz+.32),.039,flower[i%3],6)
        for i in range(105 if b.near else 36):
            x=rand.uniform(-3.05,-.73);y=rand.uniform(-4.46,-3.78);h=rand.uniform(.31,.80)
            foliage(b,x,y,.15,.10,h*.65,rand,4,'Yard_Cottage_flowers')
            b.rod('Yard_Cottage_flowers',(x,y,.19),(x+.019,y,.13+h),.007,leaf[0],3)
            b.rod('Yard_Cottage_flowers',(x+.019,y,.13+h),(x+.022,y,.18+h),.027,flower[i%3],5,.016)
        for i in range(680 if b.near else 160):
            x=rand.uniform(-7.87,7.87);y=rand.uniform(-4.84,4.79)
            if L-.10<x<R+.10 and F-.1<y<B+.1 or abs(x-.17)<.72 and y<F:continue
            if (abs(x)>7.32 or y<-4.32 or rand.random()<.36):
                foliage(b,x,y,.116,rand.uniform(.04,.11),rand.uniform(.07,.21),rand,4,'Yard_Grass')

def bed(b,g,num,x,y,index):
    f=FLOORS[g];prefix=('Upper_' if g else 'Ground_')
    n=prefix+'Bedstead_'+str(num)
    for a in (-.426,.426):
        for d in (-.94,.94):
            b.box(n,(x+a,y+d,f+.37),(.068,.07,.74),joinery)
    h=f+.39
    b.box(n,(x,y,h-.08),(.89,1.96,.12),oak)
    b.box(prefix+'Mattress_'+str(num),(x,y,h+.04),(.825,1.86,.14),linen)
    b.box(n,(x,y-.23,h+.12),(.839,1.39,.059),cloth[index%4])
    b.box(n,(x,y+.29,h+.158),(.832,.155,.030),linen)
    b.box(n,(x,y+.67,h+.146),(.65,.34,.13),linen)
    b.box(n,(x,y+.945,f+.66),(.86,.063,.29),oak)
    b.box(n,(x,y+1.235,f+.24),(.68,.39,.48),floorwood)
    b.box(n,(x,y+1.235,f+.495),(.74,.42,.044),oak)
    b.box(n,(x,y+1.434,f+.32),(.58,.022,.17),joinery)
    b.rod(n,(x,y+1.44,f+.32),(x,y+1.48,f+.32),.026,brass)

def table(b,p,x,y,z,dx,dy,h):
    b.box(p,(x,y,z+h-.04),(dx,dy,.08),floorwood)
    for sx in (-1,1):
        for sy in (-1,1):b.box(p,(x+sx*(dx/2-.07),y+sy*(dy/2-.06),z+(h-.08)/2),(.083,.085,h-.08),joinery)

def interior(b):
    # At distance the opaque shell completely encloses the furniture.
    if not b.near:return
    x1,x2=-.34,.68; y1,y2=-.98,2.53
    for g,z in enumerate(FLOORS):
        pref='Upper_' if g else 'Ground_'
        for row in range(28):
            a=F+.10+row*(B-F-.20)/28;d=a+(B-F-.20)/28
            pieces=[(L+.1,R-.1,a,d)]
            if g and d>y1 and a<y2:
                pieces=[(L+.1,x1,a,d),(x2,R-.1,a,d)]
                if a<y1:pieces.append((x1,x2,a,y1))
                if d>y2:pieces.append((x1,x2,y2,d))
            for lo,hi,sy,ey in pieces:
                b.box(pref+'Floorboards',((lo+hi)/2,(sy+ey)/2,z-.061),(hi-lo,ey-sy-.008,.122),floorwood)
        # Continuous low wall sections make the cutaway boundaries readable.
        for y in (F+.11,B-.11):
            for lo,hi in ((L+.12,-.43),(.74,R-.12)):
                b.box(pref+'Skirting',((lo+hi)/2,y,z+.12),(hi-lo,.074,.24),lime)
        for x in (L+.12,R-.12):
            b.box(pref+'Skirting',(x,CY,z+.12),(.075,B-F-.20,.24),lime)
    for i in range(15):
        t=(i+1)/15;y=y1+(i+.5)*(y2-y1)/15;z=FLOORS[0]+t*(FLOORS[1]-FLOORS[0])
        b.box('Stair_Treads',(.17,y,z-.031),(.97,(y2-y1)/15+.013,.062),oak)
        b.box('Stair_Risers',(.17,y-(y2-y1)/30,z-.102),(.93,.035,.164),floorwood)
    for x in (-.29,.63):
        b.rod('Stair_Stringers',(x,y1,.36),(x,y2,2.80),.080,oak,4)
        b.rod('Stair_Handrails',(x,y1,1.38),(x,y2,3.79),.035,joinery,8)
        for i in range(8):
            t=i/7;y=y1+(y2-y1)*t;z=.50+2.41*t
            b.box('Stair_Balusters',(x,y,z+.42),(.041,.045,.84),oak)
        b.box('Upper_Landing_posts',(x,y2,3.31),(.088,.088,.94),oak)
        b.box('Upper_Landing_rails',(x,(y1+y2)/2,3.76),(.068,y2-y1,.074),joinery)
        for i in range(17):
            yy=y1+(y2-y1)*i/16;b.box('Upper_Landing_spindles',(x,yy,3.31),(.035,.04,.91),oak)
    b.box('Upper_Landing_rails',(.17,y1,3.76),(.99,.068,.074),joinery)
    for i in range(6):b.box('Upper_Landing_spindles',(-.29+i*.184,y1,3.31),(.04,.04,.91),oak)
    west_front=[(x,-1.60) for x in (-5.36,-3.51,-1.69)]
    west_back=[(x,1.99) for x in (-5.36,-3.51,-1.69)]
    east_front=[(x,-1.60) for x in (1.90,3.74,5.52)]
    for g,places in enumerate([west_front+west_back[:2],west_front+west_back+east_front+[(1.80,.74)]]):
        for i,(x,y) in enumerate(places):bed(b,g,i+1,x,y,i+g)
    # Doorways at each end connect the shared hall and sleeping rooms.
    for g in (0,1):
        for x in ([-.78] if g==0 else [-.78,1.00]):
            for a,d in ((F+.12,-1.72),(-.79,1.92),(2.85,B-.12)):
                name=('Upper_' if g else 'Ground_')+'Room_dividers'
                b.box(name+'_base',(x,(a+d)/2,FLOORS[g]+.24),(.076,d-a,.48),lime)
                b.box(name,(x,(a+d)/2,FLOORS[g]+1.27),(.076,d-a,1.58),lime)
                b.box(name,(x,(a+d)/2,FLOORS[g]+2.07),(.10,d-a,.09),oak)
                for y in (a,d):b.box(name,(x,y,FLOORS[g]+1.05),(.10,.056,2.1),oak)
    kitchen(b)
    for level in (0,1):
        bathroom(b,level)


porcelain=mat('Ivory_glazed_earthenware',(.91,.883,.784),.22)
enamel=mat('Bottle_green_enamel',(.228,.323,.273),.38,.18)
tile=mat('Celadon_wall_tile',(.60,.694,.611),.28)
grout=mat('Tile_grout',(.75,.73,.64),.90)
water=mat('Basin_water',(.491,.603,.60),.14,.18)
mirror=mat('Silvered_glass',(.665,.711,.702),.16,.60)

def pipe_run(b,name,points,r,metal,segments=10):
    for a,d in zip(points,points[1:]):
        b.rod(name,a,d,r,metal,segments)
    for prev,pt in zip(points,points[1:-1]):
        direction=(Vector(pt)-Vector(prev)).normalized()
        b.rod(name,Vector(pt)-direction*r,Vector(pt)+direction*r,r*1.28,metal,segments)

def dish(b,name,x,y,profile,rings=28):
    # Joined oval sections describe the outside, the rolled lip and the return into the bowl.
    for (a,c,z,m),(aa,cc,zz,_) in zip(profile,profile[1:]):
        vs=[(x+w*math.cos(i*2*pi/rings),y+d*math.sin(i*2*pi/rings),h)
            for w,d,h in [(a,c,z),(aa,cc,zz)] for i in range(rings)]
        b.mesh(name,vs,[(i,(i+1)%rings,rings+(i+1)%rings,rings+i) for i in range(rings)],m)

def fitting(b,name,x,y,z,along_x=False):
    tip=(x-.155,y,z+.14) if along_x else (x,y-.155,z+.14)
    bend=(tip[0],tip[1],tip[2]-.058)
    pipe_run(b,name,[(x,y,z),(x,y,z+.14),tip,bend],.020,brass)
    b.rod(name,(x,y,z+.14),(x,y,z+.207),.019,brass)
    b.rod(name,(x-.052,y,z+.207),(x+.052,y,z+.207),.013,brass)

def bathroom(b,level):
    floor=FLOORS[level];pre=('Upper_' if level else 'Ground_')+'Bath_'
    # The entry from the landing hall is in the west wall, clear of the bath and basin.
    for key,c,dim in [('south',(4.45,1.72),(3.56,.10)),('westA',(2.72,2.27),(.10,1.10)),('westB',(2.72,4.17),(.10,.59))]:
        b.box(pre+'Partition_base_'+key,(*c,floor+.38),(*dim,.76),tile)
        b.box(pre+'Partition_top_'+key,(*c,floor+1.59),(*dim,1.66),lime)
        b.box(pre+'Dado_cap',(*c,floor+.77),(dim[0]+.016,dim[1]+.016,.05),oak)
    # Paneled door, parked just inside along the north jamb.
    for j in range(6):
        x=2.79+j*.15
        b.box(pre+'Door',(x,3.87,floor+1.00),(.147,.055,2.00),oak)
    for z in (.22,1.02,1.84):b.box(pre+'Door',(3.17,3.83,floor+z),(.89,.045,.085),joinery)
    b.rod(pre+'Latch',(3.53,3.87,floor+1.03),(3.53,3.77,floor+1.03),.028,brass)
    # Textured small-format quarry floor and tiled back wall with a timber cap.
    b.box(pre+'Tile_bed',(4.47,3.10,floor+.014),(3.43,2.65,.024),grout)
    for ix in range(12):
        for iy in range(9):
            x=2.76+(ix+.5)*.281;y=1.79+(iy+.5)*.291
            b.box(pre+'Quarry_tiles',(x,y,floor+.034),(.274,.283,.020),slate if (ix+iy)%2 else stone)
    b.box(pre+'Tile_back',(4.47,B-.125,floor+.69),(3.43,.046,1.32),grout)
    for i in range(16):
        for j in range(6):
            b.box(pre+'Glazed_tiles',(2.78+(i+.5)*.211,B-.155,floor+.16+j*.204),(.205,.032,.199),tile)
    b.box(pre+'Tile_trim',(4.47,B-.16,floor+1.32),(3.43,.085,.065),joinery)

    b.box(pre+'East_tile_lining',(R-.115,3.14,floor+.68),(.044,2.66,1.26),tile)
    x,y=5.57,3.91
    dish(b,pre+'WC_pan',x,y,[(.148,.161,floor+.045,porcelain),(.131,.144,floor+.21,porcelain),
         (.208,.283,floor+.315,porcelain),(.227,.316,floor+.411,porcelain),(.232,.32,floor+.429,joinery),
         (.229,.318,floor+.456,joinery),(.167,.248,floor+.457,porcelain),(.159,.241,floor+.411,porcelain),
         (.077,.094,floor+.249,water),(.002,.002,floor+.249,water)])
    b.box(pre+'High_cistern',(x,B-.28,floor+1.76),(.59,.26,.35),enamel)
    b.box(pre+'Cistern_lid',(x,B-.28,floor+1.946),(.631,.294,.052),joinery)
    pipe_run(b,pre+'Flush_pipe',[(x,B-.28,floor+1.59),(x,B-.28,floor+.34),(x,y+.19,floor+.34)],.038,copper)
    b.rod(pre+'Flush_chain',(x-.23,B-.44,floor+1.82),(x-.23,B-.44,floor+1.03),.008,brass,6)
    b.rod(pre+'Flush_pull',(x-.23,B-.44,floor+1.05),(x-.23,B-.44,floor+.94),.025,oak)
    pipe_run(b,pre+'WC_branch',[(x,y+.08,floor+.19),(x,B+.16,floor+.16)],.065,iron)

    bx,by=3.62,4.14
    dish(b,pre+'Handbasin',bx,by,[(.117,.116,floor+.06,porcelain),(.091,.093,floor+.64,porcelain),
          (.227,.179,floor+.71,porcelain),(.340,.229,floor+.844,porcelain),(.291,.18,floor+.855,porcelain),
          (.052,.049,floor+.739,brass),(.002,.002,floor+.739,brass)])
    for xx in (bx-.134,bx+.134):fitting(b,pre+'Basin_taps',xx,by+.126,floor+.83)
    b.box(pre+'Mirror_frame',(bx,B-.19,floor+1.47),(.55,.07,.59),joinery)
    b.box(pre+'Mirror',(bx,B-.232,floor+1.47),(.484,.025,.524),mirror)
    pipe_run(b,pre+'Basin_trap',[(bx,by,floor+.739),(bx,by,floor+.53),(bx,by+.14,floor+.50),(bx,B-.21,floor+.57),(bx,B+.16,floor+.54),(x,B+.16,floor+.39)],.027,iron)
    tx,ty=4.85,2.44
    for dx in (-.57,.57):
        for dy in (-.20,.20):
            b.rod(pre+'Bath_feet',(tx+dx,ty+dy,floor+.05),(tx+dx*.89,ty+dy*.89,floor+.22),.053,iron,8,.035)
    dish(b,pre+'Slipper_tub',tx,ty,[(.63,.235,floor+.193,enamel),(.75,.318,floor+.28,enamel),
         (.836,.362,floor+.63,porcelain),(.84,.366,floor+.665,porcelain),(.765,.306,floor+.67,porcelain),
         (.668,.236,floor+.31,porcelain),(.57,.163,floor+.246,porcelain),(.001,.001,floor+.245,porcelain)],36)
    b.rod(pre+'Bath_waste',(tx+.48,ty,floor+.244),(tx+.48,ty,floor+.255),.026,brass)
    pipe_run(b,pre+'Tub_drain',[(tx+.48,ty,floor+.245),(tx+.48,ty,floor+.10),(R-.16,ty,floor+.08),(R-.16,B-.33,floor+.055),(x,B+.16,floor+.04)],.032,iron)
    for i,offset in enumerate((-.071,.071)):
        sy=B-.235-i*.047;rz=floor+.59+i*.083;rx=R-.17-i*.06
        pipe_run(b,pre+'Supply',[(rx,B+.12,rz),(rx,sy,rz),(bx+offset*1.89,sy,rz),(bx+offset*1.89,by+.126,rz),(bx+offset*1.89,by+.126,floor+.83)],.016,copper)
        py=ty+offset
        pipe_run(b,pre+'Tub_supply',[(rx,sy,rz),(rx,py,rz),(tx+.79,py,rz),(tx+.79,py,floor+.68)],.017,copper)
        fitting(b,pre+'Bath_pillar_taps',tx+.79,py,floor+.68,True)
    pipe_run(b,pre+'Cistern_feed',[(x+.28,B-.235,floor+.59),(x+.28,B-.235,floor+1.74),(x+.21,B-.28,floor+1.74)],.016,copper)
    # Period towel rail, folded towel and soap dish.
    b.rod(pre+'Towel_rail',(4.20,B-.22,floor+1.02),(4.81,B-.22,floor+1.02),.024,brass)
    b.box(pre+'Towel',(4.49,B-.25,floor+.79),(.42,.046,.465),linen)
    for dz in (.60,.64):b.box(pre+'Towel',(4.49,B-.277,floor+dz),(.416,.008,.021),cloth[1])

def kitchen(b):
    p='Ground_Kitchen_';z=FLOORS[0]
    # East wall kitchen with a working aisle between the benches and the range.
    table(b,p+'Dining_table',2.75,-.37,z,.96,3.91,.78)
    for xx in (1.93,3.57):table(b,p+'Dining_bench',xx,-.37,z,.32,3.82,.45)
    table(b,p+'End_stool',2.75,-2.64,z,.39,.39,.45)
    settings=[(2.75+side*.29,-2.0+i*.55) for side in (-1,1) for i in range(7)]
    settings.append((2.75,-2.17))
    for xx,yy in settings:
        b.rod(p+'Places',(xx,yy,z+.78),(xx,yy,z+.809),.096,porcelain,14)
        b.rod(p+'Mugs',(xx,yy+.145,z+.78),(xx,yy+.145,z+.878),.044,clay,12,.054)
    b.box(p+'Wall_lining',(R-.12,-.61,z+1.06),(.058,4.61,2.12),lime)
    for y in (-2.30,-1.25,-.20,.85,1.60):
        b.box(p+'Tile_splashback',(R-.155,y,z+1.23),(.036,.19 if y==1.60 else .99,.64),tile)
    # Range, round hob plates, fire doors and the flue through both floors to the stack.
    b.box(p+'Range',(5.69,-.29,z+.444),(.85,1.23,.888),enamel)
    b.box(p+'Range_top',(5.67,-.29,z+.91),(.91,1.27,.08),iron)
    for yy in (-.59,.00):
        b.box(p+'Oven_door',(5.246,yy,z+.45),(.049,.52,.52),iron)
        b.rod(p+'Oven_handle',(5.193,yy-.17,z+.61),(5.193,yy+.17,z+.61),.026,brass)
        b.rod(p+'Hobs',(5.60,yy,z+.952),(5.60,yy,z+.967),.185,coal,16)
    b.rod(p+'Stockpot',(5.6,-.02,z+.971),(5.6,-.02,z+1.17),.145,copper,16,.156)
    b.rod(p+'Pot_lid',(5.6,-.02,z+1.17),(5.6,-.02,z+1.19),.16,iron,16,.055)
    b.rod(p+'Pot_knob',(5.6,-.02,z+1.19),(5.6,-.02,z+1.23),.034,joinery)
    for prefix,lo,hi in [('Ground_',1.27,FLOORS[1]),('Upper_',FLOORS[1],EAVE)]:
        b.box(prefix+'Flue_breast',(6.00,-.27,(lo+hi)/2),(.30,.50,hi-lo),brick)
    b.rod('Roof_Attic_flue',(6.0,-.27,EAVE),(5.28,CY+.16,6.4),.16,brick,6)

    for yy,length in [(-1.88,1.85),(1.025,1.16)]:
        b.box(p+'Dresser',(5.79,yy,z+.421),(.66,length,.833),oak)
        for s in (-1,1):
            py=yy+s*length*.238
            b.box(p+'Cabinet_panel',(5.448,py,z+.43),(.031,length*.445,.66),joinery)
            b.box(p+'Cabinet_inset',(5.423,py,z+.43),(.024,length*.445-.085,.54),floorwood)
            b.rod(p+'Cabinet_knob',(5.40,py,z+.55),(5.35,py,z+.55),.024,brass)
    b.box(p+'Chopping_counter',(5.77,-1.88,z+.88),(.77,1.91,.086),floorwood)
    b.box(p+'Board',(5.69,-1.62,z+.94),(.43,.51,.038),oak)
    for k in range(3):
        x=5.57+.117*k;b.rod(p+'Loaves',(x,-2.44,z+.92),(x,-2.44,z+1.02),.082,clay3,10,.060)
    sx,sy=5.76,1.025;h=z+.86
    # Open rectangular Belfast sink with a recessed bottom and projecting apron.
    b.box(p+'Belfast_sink',(sx,sy,h),(.75,1.04,.069),porcelain)
    for side in (-1,1):
        b.box(p+'Belfast_sink',(sx+side*.354,sy,h+.105),(.047,1.04,.22),porcelain)
        b.box(p+'Belfast_sink',(sx,sy+side*.495,h+.105),(.665,.051,.22),porcelain)
    b.rod(p+'Strainer',(sx+.12,sy,h+.034),(sx+.12,sy,h+.042),.044,iron,14)
    pipe_run(b,p+'Sink_waste',[(sx+.12,sy,h+.034),(sx+.12,sy,z+.44),(R-.16,sy,z+.41),(R-.16,2.44,z+.08)],.03,iron)
    for i,off in enumerate((-.15,.15)):
        rx=R-.17-i*.06;rz=z+.59+i*.083
        pipe_run(b,p+'Sink_supply',[(rx,2.44+(-.071 if i==0 else .071),rz),(rx,sy+off,rz),(sx+.29,sy+off,rz),(sx+.29,sy+off,h+.226)],.017,copper)
        fitting(b,p+'Sink_taps',sx+.29,sy+off,h+.226,True)
    for height in (1.56,1.96):
        b.box(p+'Shelves',(6.025,-1.86,z+height),(.32,1.89,.057),oak)
        for yy in (-2.55,-1.15):
            b.rod(p+'Shelf_brackets',(6.12,yy,z+height-.21),(5.91,yy,z+height-.03),.023,iron)
        for i in range(6):
            yy=-2.58+i*.278;r=.065+(i%2)*.012
            b.rod(p+'Pantry_jars',(5.99,yy,z+height+.03),(5.99,yy,z+height+.20+i%2*.055),r,clay if i%3 else porcelain,12)
            b.rod(p+'Jar_lids',(5.99,yy,z+height+.20+i%2*.055),(5.99,yy,z+height+.224+i%2*.055),r+.007,oak,12)

def exterior_plumbing(b):
    x,y=5.57,B+.16
    pipe_run(b,'Rear_Cast_soil_stack',[(x,y,.11),(x,y,4.79),(x,B+.32,5.005),(x,B+.32,5.65)],.069,iron,12)
    b.rod('Rear_Vent_rim',(x,B+.32,5.60),(x,B+.32,5.68),.093,iron,12)
    for z in (.45,1.55,2.99,4.50):
        b.rod('Rear_Stack_collars',(x,y,z),(x,y,z+.077),.087,iron,12)
        b.box('Rear_Stack_bracket',(x,B+.11,z+.026),(.16,.16,.046),iron)
    for i in range(2):
        rx=R-.17-i*.06
        b.rod('Rear_Water_risers',(rx,B+.12,.115),(rx,B+.12,FLOORS[1]+.59+i*.083),.022,copper,10)
        for z in (.71,1.89,3.28):b.box('Rear_Water_clips',(rx,B+.107,z),(.062,.08,.038),brass)


def combined(collection,lod):
    bpy.ops.object.select_all(action='DESELECT')
    for original in collection.objects:
        ob=original.copy();ob.data=original.data.copy();scene.collection.objects.link(ob);ob.select_set(True)
    bpy.context.view_layer.objects.active=ob;bpy.ops.object.join()
    ob.name='HousingG3_'+lod;ob.data.calc_loop_triangles()
    return ob

cols=[];exports=[];report={}
for lod in ('near','medium','far'):
    b=HousingMesh(lod,"Shared_House",UV);rand=random.Random(921)
    shell(b);exterior_plumbing(b);roof(b,rand);yard(b,rand);laundry(b);interior(b);b.finish()
    ob=combined(b.col,lod);verts=[v.co for v in ob.data.vertices]
    bounds=[[round(fn(v[i] for v in verts),4) for i in range(3)] for fn in (min,max)]
    assert all(v>=lo for v,lo in zip(bounds[0],[-PLOT[0]/2,-PLOT[1]/2,0])) and all(v<=hi for v,hi in zip(bounds[1],[PLOT[0]/2,PLOT[1]/2,7.4])),bounds
    report[lod]=dict(triangles=len(ob.data.loop_triangles),bounds=bounds,parts=len(b.col.objects))
    cols.append(b.col);exports.append(ob)
assert report['near']['triangles']>report['medium']['triangles']>report['far']['triangles']
bpy.ops.object.select_all(action='DESELECT')
for ob in exports:ob.select_set(True)
bpy.context.view_layer.objects.active=exports[0]
bpy.ops.export_scene.gltf(filepath=str(out/'housing_g3.glb'),export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
for ob in exports:bpy.data.objects.remove(ob,do_unlink=True)
for col in cols[1:]:col.hide_render=True;col.hide_viewport=True
near_names={ob.name for ob in cols[0].objects}
for prefix in ('Ground_Bath_', 'Upper_Bath_'):
    assert all(prefix+part in near_names for part in ('WC_pan','High_cistern','Handbasin','Slipper_tub','Supply','WC_branch'))
assert all('Ground_Kitchen_'+part in near_names for part in ('Belfast_sink','Sink_supply','Sink_waste','Oven_door','Dining_table'))
beds=[sum(o.name.startswith(p+'_Mattress_') for o in cols[0].objects) for p in ('Ground','Upper')]
assert beds==[5,10]
(out/'housing_g3_metrics.json').write_text(json.dumps(dict(sleep_capacity=sum(beds),beds_per_floor=beds,plot_m=PLOT,house_m=[round(R-L,2),round(B-F,2)],individual_beds=sum(beds),bathrooms=2,toilets=2,handbasins=2,baths=2,kitchen_sinks=1,lods=report),indent=2)+'\n')

def aim(ob,pt):ob.rotation_euler=(Vector(pt)-ob.location).to_track_quat('-Z','Y').to_euler()
scene.world=bpy.data.worlds.new('Warm daylight');scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.76,.79,.82,1);bg.inputs[1].default_value=.46
for loc,energy,size in [((-6,-9,14),1750,6),((6,-3,9),680,7),((1,6,9),1100,6)]:
    bpy.ops.object.light_add(type='AREA',location=loc);ob=bpy.context.object;ob.data.energy=energy;ob.data.shape='DISK';ob.data.size=size;aim(ob,(0,0,2))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.006));bpy.context.object.data.materials.append(mat('Studio_ground',(.57,.543,.516)))
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=18;scene.cycles.use_denoising=True
scene.render.resolution_x=1440;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
def pose(loc,pt,scale):cam.location=loc;aim(cam,pt);cam.data.ortho_scale=scale
def shot(name,loc,pt,scale):
    pose(loc,pt,scale);scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
hero=((-10.8,-22.9,12.2),(0,0,2.68),19.6)
pose(*hero)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'housing_g3.blend'),compress=True)
shot('overview',*hero)
shot('reverse',(14,20,12.8),(.14,.18,2.45),20.2)
for floor in ('Ground_','Upper_'):
    for ob in cols[0].objects:
        ob.hide_render=not ob.name.startswith((floor,'Stair_')) or ('Room_dividers' in ob.name and '_base' not in ob.name) or 'Partition_top' in ob.name
    shot(floor.lower().rstrip('_')+'-floor',(-2.9,-6.6,14.7),(.05,.65,.83 if floor=='Ground_' else 3.32),15.58)
# Detail views use the same geometry, with the front sections of the walls lifted away.
for ob in cols[0].objects:
    ob.hide_render=not ob.name.startswith(('Ground_Kitchen_','Ground_Floorboards','Ground_Flue_breast','Ground_Skirting','Ground_Bath_Partition_base_south'))
shot('kitchen',(-.9,-5.9,6.1),(4.17,-.55,1.04),7.70)
for ob in cols[0].objects:
    ob.hide_render=not ob.name.startswith('Ground_Bath_') or 'Partition_top' in ob.name or ob.name.endswith('Door') or ob.name.endswith('Latch')
shot('washroom',(1.74,-2.62,6.72),(4.52,3.33,1.26),5.36)
print('SHARED_HOUSE_COMPLETE',beds,report,flush=True)
