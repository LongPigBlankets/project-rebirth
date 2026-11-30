"""Build the collapsed flatbed review variant on the approved regular chassis."""
from pathlib import Path
import math
import random
import bmesh
import bpy
from mathutils import Vector
from mathutils.noise import noise_vector

base=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(base/'builds/flatbed-regular-v4.blend'))
scene=bpy.context.scene
tractor=bpy.data.objects['Tractor']; trailer=bpy.data.objects['Trailer | kingpin pivot']
asset=bpy.data.collections['Articulated truck | regular'];asset.name='Articulated truck | destroyed'
root=bpy.data.objects['Flatbed_regular'];root.name='Flatbed_destroyed';root['condition']='destroyed'
rng=random.Random(1179)
reference=bpy.data.images.load(str(base/'concepts/flatbed-destroyed-v1.png'));reference.pack()
V=Vector
def matrix(ob):return tractor.matrix_world.inverted()@ob.matrix_world
def center(ob):return sum((matrix(ob)@V(p) for p in ob.bound_box),V((0,0,0)))/8
def clamp(v):return max(0,min(1,v))
def lerp(v,knots):
    if v<=knots[0][0]:return knots[0][1]
    for (a,l),(b,r) in zip(knots,knots[1:]):
        if v<=b:return l+(r-l)*(v-a)/(b-a)
    return knots[-1][1]
def gauss(t):return math.exp(-t*t)
def material(name,col,metal=.1,rough=.68):
    m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    return m
def mottled(name,colors,metal,rough,scale):
    m=material(name,colors[1],metal,rough);nt=m.node_tree
    coord=nt.nodes.new('ShaderNodeTexCoord');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=5.6;n.inputs['Roughness'].default_value=.79;nt.links.new(coord.outputs['Object'],n.inputs[0])
    ramp=nt.nodes.new('ShaderNodeValToRGB');r=ramp.color_ramp;r.interpolation='EASE'
    for i,(v,c) in enumerate(zip((.23,.40,.48,.525,.555,.64,.80),colors)):
        e=r.elements[i] if i<2 else r.elements.new(v);e.position=v;e.color=(*c,1)
    bs=nt.nodes.get('Principled BSDF');nt.links.new(n.outputs[0],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Base Color'])
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.012;nt.links.new(n.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    return m
oxide=mottled('Perforated steel | oxide and scale',[(.045,.035,.028),(.111,.069,.046),(.156,.083,.047),(.31,.18,.09),(.155,.122,.093),(.108,.085,.064),(.05,.044,.038)],.48,.78,13)
paint=mottled('Wreck | flaking petrol blue',[(.033,.064,.065),(.033,.072,.077),(.048,.101,.103),(.075,.122,.12),(.052,.038,.026),(.158,.094,.058),(.254,.166,.103)],.38,.69,5.1)
chassis=mottled('Wreck | grimy chassis steel',[(.03,.027,.024),(.062,.056,.045),(.089,.077,.061),(.078,.067,.052),(.125,.078,.048),(.19,.12,.071),(.27,.18,.096)],.47,.75,8.1)
railmat=mottled('Wreck | abraded galvanising',[(.12,.11,.09),(.21,.195,.162),(.27,.251,.224),(.20,.19,.164),(.148,.094,.062),(.29,.17,.088),(.20,.126,.086)],.54,.67,9)
timber=mottled('Split and exposed end grain',[(.06,.04,.026),(.13,.083,.049),(.17,.105,.067),(.224,.159,.093),(.288,.194,.123),(.176,.113,.069),(.115,.081,.051)],.01,.87,16)
rubber=bpy.data.materials['Road rubber'];dark=bpy.data.materials['Deep recess and window seals']
glassmat=material('Laminated glass | dirty broken edges',(.176,.224,.208),.47,.3)
def mesh(name,points,faces,m,parent=tractor,bev=0):
    data=bpy.data.meshes.new(name);data.from_pydata(points,[],faces);data.update()
    ob=bpy.data.objects.new(name,data);asset.objects.link(ob);ob.parent=parent;ob.matrix_parent_inverse=parent.matrix_world.inverted()@tractor.matrix_world;data.materials.append(m)
    if bev:
        mod=ob.modifiers.new('Rolled edge','BEVEL');mod.width=bev;mod.segments=2
    return ob
def cord(name,pts,r,m,parent=tractor):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=1;c.use_fill_caps=True
    sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
    for v,p in zip(sp.points,pts):v.co=(*p,1)
    ob=bpy.data.objects.new(name,c);asset.objects.link(ob);ob.parent=parent;ob.matrix_parent_inverse=parent.matrix_world.inverted()@tractor.matrix_world;c.materials.append(m)
    return ob
def uvmap(ob,pixels):
    uv=ob.data.uv_layers.active or ob.data.uv_layers.new(name='Surface')
    for l in ob.data.loops:
        x,y=pixels[l.vertex_index];uv.data[l.index].uv=(x/2048,1-y/683)
def sampled(name):
    m=material(name,(.16,.17,.16),.30,.70);nt=m.node_tree
    im=nt.nodes.new('ShaderNodeTexImage');im.image=reference;nt.links.new(im.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    return m
scuffed=sampled('Creased cab | surviving finish');roof_finish=sampled('Creased roof | torn enamel')
def replace_image(ob):
    for slot in ob.material_slots:
        m=slot.material
        if not m or not m.use_nodes:continue
        if not any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes):continue
        m=m.copy();m.name+=' | wreck';slot.material=m
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE':n.image=reference
def deform(ob,fn,subdiv=0,cuts=(),perforate=False):
    M=matrix(ob);inv=M.inverted()
    if ob.type=='CURVE':
        for spl in ob.data.splines:
            for v in spl.points:v.co=(*(inv@fn(M@v.co.xyz)),1)
        return
    if ob.type!='MESH':return
    bm=bmesh.new();bm.from_mesh(ob.data);bm.transform(M)
    if cuts:
        ys=[v.co.y for v in bm.verts]
        for y in cuts:
            if min(ys)+.005<y<max(ys)-.005:
                bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=V((0,y,0)),plane_no=V((0,1,0)),dist=.00001)
    if subdiv:
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=subdiv,use_grid_fill=True)
    if perforate:
        gone=[]
        for f in bm.faces:
            x,y,z=f.calc_center_median()
            if x>.42 and .4<z<2.20:
                a=((x-.96-.07*math.sin(z*9))/.14)**2+((z-1.48)/.36)**2
                b=((x-.86)/.22)**2+((z-2.13)/.10)**2
                if min(a,b)<.90+.27*math.sin(47*z+38*x):gone.append(f)
        bmesh.ops.delete(bm,geom=gone,context='FACES')
    for v in bm.verts:v.co=inv@fn(v.co)
    bm.to_mesh(ob.data);bm.free();ob.data.update()
def cab(p):
    x,y,z=p;near=clamp((x+.5)/1.60);fore=clamp((2.40-y)/1.85)
    high=clamp((z-1.32)/2.35);nose=clamp((1.19-y)/.96)
    crush=.51*near*fore+.08*fore+.29*gauss((y-.63-.21*x)/.24)*(.3+.7*near)
    ridge=.20*gauss((y-1.43-.12*x)/.22)*near
    bottom=gauss((z-1.31)/.57)*near*nose
    return V((x-.18*near*high*fore+.053*bottom*math.sin(12*z+3*y),
              y+.29*high*fore*near+.13*bottom+.047*bottom*math.sin(17*z-8*x),
              z-high**1.52*(crush-ridge)-.092*nose*near-.035*fore))
def loose_door(p):
    q=cab(p);free=clamp((p.y-.26)/1.17)
    q.x+=free*(.235+.135*clamp((p.z-1.4)/1.8));q.z-=free*(.19+.06*math.sin(p.z*6))
    q.y+=.085*free*clamp((p.z-1.55)/1.7);return q
original=list(tractor.children)
for ob in original:
    n=ob.name;c=center(ob)
    if ob.type=='EMPTY':continue
    if n.startswith(('Laminated curved windscreen','Clear drop glass','Cab roof | formed','Folded roof edge','Roof ventilation','Roof longitudinal','Roof outer','Pressed crown seam','Flexible antenna','Short radio whip')):
        bpy.data.objects.remove(ob,do_unlink=True);continue
    if n.startswith(('Flush roof clearance lens','Clearance lens gasket')) or (c.x>.7 and n.startswith(('Front side roof rail','Side B pillar','Flush glass seal'))):
        bpy.data.objects.remove(ob,do_unlink=True);continue
    if c.x>0 and (('irror' in n or 'folding pivot' in n or 'clearance lens' in n or 'Clearance lens gasket' in n) or n.startswith(('Wide pressed headlamp','Faceted headlamp reflector','Headlamp glazing seal'))):
        bpy.data.objects.remove(ob,do_unlink=True);continue
    if c.y>2.35 or n.startswith(('Axle housing','Air spring','Frame crossmember','Ladder frame')):continue
    door=c.x>.7 and n.startswith(('Stamped cab door','Rolled lower door seam','Pressed side window sill','Door latch','Recess for','Flush glass seal','Side B pillar','Front side roof rail'))
    if n.startswith('Pressed cab face'):
        replace_image(ob);deform(ob,cab,3,perforate=True);continue
    if n.startswith('Stamped cab door') and c.x>0:
        ob.data.materials[0]=scuffed;uvmap(ob,[(300,444),(348,443),(365,422),(389,406),(435,406),(454,333),(377,329),(321,322)])
    elif n.startswith(('High sleeper','Cab rear bulkhead','Side A pillar','Side B pillar','Pressed side window','Front side roof','Cab corner wrap')):ob.data.materials[0]=paint
    elif n.startswith(('Wiper cowl','Inlaid headlamp','Tapered upper grille','Lower bumper intake','Mudguard upper','Bumper outside','Bumper corner')):ob.data.materials[0]=chassis
    deform(ob,loose_door if door else cab,2 if ob.type=='MESH' and n.startswith(('Stamped cab door','High sleeper','Cab rear bulkhead','Tapered upper grille | shaped','Cab corner wrap','Mudguard upper')) else 0)
# A creased panel across the whole roof, with doubled sheet along the ridge
# and a torn leading edge above the empty windscreen.
def lid(u,v):
    x=(u*2-1)*1.143
    y=.356+1.75*v+.18*abs(2*u-1)**5*(1-v)
    shoulder=clamp(min(u,1-u)*5.8)
    edge=clamp(min(v,1-v)*4.3)*math.sin(.5*math.pi*shoulder)
    # Two diagonal creases occupy different depths of the crumpled sheet.
    def ridge(distance,width):
        return max(0,1-abs(distance)/width)
    z=3.454+.229*edge-.086*gauss((u-.55)/.26)*gauss((v-.39)/.30)
    fold_line=.44+.27*u
    z+=.205*ridge(v-fold_line,.21)*(.3+.7*u)
    z-=.147*ridge(v-fold_line+.12,.115)*(.15+.85*u)
    z-=.101*ridge(v-.15-.19*u,.17)*u
    z+=.039*ridge(u-.85+.28*v,.10)
    z-=.046*gauss((u-.84)/.13)*max(0,1-v/.08)*(.5+.5*math.sin(u*75))
    return cab(V((x,y,z)))
nu,nv=42,44;points=[lid(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
faces=[]
for j in range(nv):
    for i in range(nu):
        u=(i+.5)/nu;v=(j+.5)/nv
        if (.69<u<.94 and v<.045+.025*math.sin(u*89)) or (.73<u<.99 and abs(v-.596-.23*u)<.015*(u-.7)*3.7):continue
        k=j*(nu+1)+i;faces.append((k,k+1,k+nu+2,k+nu+1))
roof=mesh('Buckled roof skin',points,faces,paint)
# Rectify only the painted sheet between its leading lip and the rear crest.
# The mesh carries the folds and aperture even when seen from the reverse side.
roof_rows=[(0,[(38,250),(220,288),(350,304),(417,275),(515,321)]),
           (.4,[(110,198),(260,213),(390,220),(471,173),(595,241)]),
           (.72,[(177,155),(332,155),(450,150),(540,96),(680,184)]),
           (1,[(363,117),(449,102),(540,88),(618,50),(735,163)])]
def roof_sample(u,v,axis):
    return lerp(v,[(j,lerp(u,list(zip((0,.34,.61,.81,1),[p[axis] for p in row])))) for j,row in roof_rows])
uvmap(roof,[(65+roof_sample(i/nu,j/nv,0)/2,32+roof_sample(i/nu,j/nv,1)/2) for j in range(nv+1) for i in range(nu+1)])
roof.data.materials[0]=roof_finish
# Weather the exposed side of the fold with narrow broken slivers of bare
# steel. The underlying petrol enamel occupies the full panel.
for f in roof.data.polygons:f.use_smooth=True
for i in range(64):
    u=rng.uniform(.10,.985);row=.44+.27*u if i<41 else .15+.19*u
    u1=min(.994,u+rng.uniform(.008,.054))
    v=row+rng.uniform(-.014,.009);h=rng.uniform(.0006,.0035)
    dz=V((0,0,.0028))
    pts=[lid(u,v)+dz,lid(u1,v+.22*(u1-u))+dz,lid(u1-.004,v+.22*(u1-u)+h)+dz,lid(u+.002,v+h*.6)+dz]
    mesh('Chipped crease in roof enamel',pts,[(0,1,2,3)],oxide)
for u in (.11,.17,.27):
    cord('Distorted roof strengthening bead',[lid(u,.19+t*.032)+V((0,0,.004)) for t in range(20)],.007,paint)
lip=roof.modifiers.new('Exposed sheet return','SOLIDIFY');lip.thickness=.015
for u in (0,1):
    edge=[lid(u,j/nv) for j in range(nv+1)]
    vv=edge+[cab(V(((2*u-1)*1.145,.55+1.545*j/nv,3.365))) for j in range(nv+1)]
    mesh('Folded side roof flange',vv,[(j,j+1,j+nv+2,j+nv+1) for j in range(nv)],paint)
for i in range(18):
    u=(i+.35)/18;p=lid(u,.018)
    if .69<u<.925:continue
    mesh('Torn brow tab',[p,p+V((.051,.002,.008)),p+V((.018,-.037,-rng.uniform(.012,.050)))],[(0,1,2)],oxide)
cord('Folded radio aerial',[lid(.63,.45),lid(.63,.45)+V((.06,-.11,.033)),lid(.63,.45)+V((.17,.10,.191))],.005,oxide)
# Laminated fragments still gripped by the upper gasket, leaving the steering
# wheel, dashboard and seats visible through the missing pane.
def glasspoint(u,v):
    x=2*(u-.5)*(1.17-.03*v)
    return cab(V((x,.092+.219*v+.20*abs(2*u-1)**5,2.39+v*1.007)))
# The outer brow folds back into the header except at the torn corner.
for i in range(45):
    u=i/45;u1=(i+1)/45
    lower=[glasspoint(t,.998) for t in (u,u1)]
    upper=[lid(t,.002) for t in (u,u1)]
    if .78<u<.9:
        upper=[pt+V((.005,-.012,.032*math.sin(109*t))) for pt,t in zip(upper,(u,u1))]
    mesh('Folded header | outer return',[lower[0],lower[1],upper[1],upper[0]],[(0,1,2,3)],paint)
# Reinstate a formed strip under the torn door surround to show the
# separation of the roof, body jamb and the twisted door.
door_frame=[loose_door(V((1.184,.31,2.205))), V((1.225,.79,3.205)),
            V((1.418,1.50,2.945)),loose_door(V((1.18,1.435,2.44)))]
for left,right in zip(door_frame,door_frame[1:]):
    tangent=(right-left).normalized()
    ux=V((1,0,0));edge=ux.cross(tangent).normalized()
    pts=[p+ux*w+edge*h for p in (left,right) for w,h in [(-.019,-.029),(.019,-.029),(.019,.029),(-.019,.029)]]
    mesh('Bent door window pressing',pts,[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,4+(j+1)%4,4+j) for j in range(4)],paint,bev=.004)
# Cab jamb and exposed inner return remain attached to the body behind the door.
pts=[cab(V((1.145,y,z))) for y,z in [(.50,3.39),(.68,3.40),(1.92,3.40),(2.10,3.36),(2.08,3.23),(1.77,3.24),(.65,3.265),(.49,3.255)]]
mesh('Crushed cab cant rail',pts,[tuple(range(8))],chassis)
for a,b in [(.014,.128),(.169,.279),(.34,.397),(.56,.663),(.78,.866),(.907,.98)]:
    pts=[glasspoint(a,.997),glasspoint(b,.997)]
    for j in range(8):pts.append(glasspoint(b-(b-a)*j/7,.98-rng.uniform(.015,.144)*math.sin((j+.3)/8*math.pi)))
    mesh('Broken laminated glass under header',pts,[tuple(range(len(pts)))],glassmat)
for a,b in [(.07,.24),(.38,.48),(.66,.78),(.85,.98)]:
    pts=[glasspoint(a,0),glasspoint(b,0),glasspoint(b-.014,.03),glasspoint((a+b)/2,.095),glasspoint(a+.013,.018)]
    mesh('Glass remnants at scuttle',pts,[(0,1,2,3,4)],glassmat)
# Upturned metal at the torn corner, with hoses and the vacant headlight bowl behind it.
for j in range(8):
    z=1.17+j*.125;x=.86+.10*math.sin(z*10)
    p=cab(V((x,-.004,z)))
    mesh('Delaminated nose pressing',[p,p+V((.115,.028,.028)),p+V((.074,-.010,-.060)),p+V((.021,-.022,-.034))],[(0,1,2),(0,2,3)],paint if j%3 else oxide)
for j in range(4):
    pts=[cab(V((.885+.055*j+.035*math.sin(i*.65+j),.080+.036*math.sin(i*.66),1.79-.096*i))) for i in range(12)]
    cord('Loose wiring behind impact',pts,.007+j*.001,dark)
stations=[(4.30,0),(5.85,0),(6.60,-.045),(8.21,-.241),(9.72,-.456),(9.99,-.538),(10.19,-.466),(11.13,-.232),(11.90,-.069),(12.40,-.024),(13.1,0),(16,0)]
def sag(p):
    x,y,z=p
    depth=lerp(y,stations)*(.83+.17*clamp((x+.75)/1.6))
    depth*=lerp(z,[(0,.38),(.40,.52),(.82,.70),(1.32,.96),(1.49,1),(2.7,1)])
    return V((x+.050*gauss((y-9.96)/.84)*clamp((x+.6)/1.6),y,z+depth))
def crushed_head(p):
    x,y,z=p
    h=clamp((z-1.49)/.86)
    d=gauss((x-.18-.40*(z-1.92))/.44)*(.69+.31*math.sin(z*23+x*6))
    return V((x+.047*h*d,y+.138*d*(.32+.68*h),z-.108*h*d))
decktop=bpy.data.materials['Deck timber | weathered plank faces']
nt=decktop.node_tree;bs=nt.nodes['Principled BSDF'];previous=bs.inputs['Base Color'].links[0].from_socket
shade=nt.nodes.new('ShaderNodeMixRGB');shade.blend_type='MULTIPLY';shade.inputs[0].default_value=1
shade.inputs[2].default_value=(.68,.63,.56,1);nt.links.new(previous,shade.inputs[1]);nt.links.new(shade.outputs[0],bs.inputs['Base Color'])
# Split every board that crosses the kink at a different point along its grain.
# The actual deck is open along the breaks, revealing the bent crossmembers.
def plank(name,x0,x1,rows,mat):
    n=12;pts=[]
    for dz in (0,-.076):
        for row in rows:
            for j,(yy,zz) in enumerate(row):pts.append(sag(V((x0+(x1-x0)*j/(n-1),yy,zz+dz))))
    count=len(pts)//2;fs=[];upper=[]
    for k in range(count-n):
        if k%n==n-1:continue
        upper.append(len(fs));fs.extend([(k,k+1,k+n+1,k+n),(k+count,k+n+count,k+n+1+count,k+1+count)])
    for j in (0,n-1):
        for i in range(len(rows)-1):
            k=i*n+j;fs.append((k,k+n,k+n+count,k+count))
    for i in (0,len(rows)-1):
        for j in range(n-1):
            k=i*n+j;fs.append((k,k+count,k+1+count,k+1))
    ob=mesh(name,pts,fs,mat,trailer);ob.data.materials.append(decktop);ob.data.materials.append(timber)
    uv=ob.data.uv_layers.new(name='Longitudinal grain')
    for k in upper:
        f=ob.data.polygons[k];f.material_index=1
        for li in f.loop_indices:
            x,y,z=pts[ob.data.loops[li].vertex_index]
            t=.22+.70*(y-4.29)/11.71;s=(x+1.225)/2.45
            uv.data[li].uv=((538+1293*t+190*s)/2048,1-(310-89*t+(28+2*t)*s)/683)
    for f in list(ob.data.polygons)[-22:]:f.material_index=2
for ob in list(trailer.children):
    n=ob.name
    if ob.type=='EMPTY':continue
    c=center(ob)
    if n.startswith('Weathered deck plank'):
        M=matrix(ob);xyz=[M@v.co for v in ob.data.vertices]
        x0=min(p.x for p in xyz);x1=max(p.x for p in xyz);lo=min(p.y for p in xyz);hi=max(p.y for p in xyz)
        cut=9.88+.18*c.x+.10*math.sin(c.x*11)
        if lo+.1<cut<hi-.1:
            grain_tip=rng.uniform(.17,.83)
            jag=[.16*gauss((j/11-grain_tip)/.16)+.033*math.sin(j*.77+grain_tip)+rng.uniform(-.022,.022) for j in range(12)]
            gap=rng.uniform(.068,.19);rise=rng.choice((-.025,.012,.022,.038,.078,.125));drift=rng.uniform(-.032,.032)
            for fore in (True,False):
                rows=[]
                for y in sorted(set([lo if fore else hi]+[v for v,_ in stations if (lo<v<cut-.28 if fore else cut+.29<v<hi)]+[cut-.29 if fore else cut+.3,cut])):
                    rr=[]
                    for j in range(12):
                        if y==cut:rr.append((cut+jag[j]+(0 if fore else gap+abs(.045*math.sin(j))),1.488+(rise if fore else .031)+drift*(j/11-.5)))
                        else:rr.append((y,1.488))
                    rows.append(rr)
                plank('Fractured deck timber',x0,x1,rows,ob.data.materials[0])
            for j in range(3):
                x=rng.uniform(x0,x1);y=cut+jag[int((x-x0)/(x1-x0)*11)];z=1.488+rise-.025
                obpts=[sag(V((x-.014,y-.032,z))),sag(V((x+.012,y-.028,z+.009))),sag(V((x+.004,y+rng.uniform(.08,.22),z+rng.uniform(-.04,.045))))]
                mesh('Exposed grain at deck fracture',obpts,[(0,1,2)],timber,trailer)
            bpy.data.objects.remove(ob,do_unlink=True);continue
    if n.startswith(('Fine deck grain','Lengthwise deck scoring','Elongated timber knot','Countersunk deck fixing')) and 9.4<c.y<10.45:
        bpy.data.objects.remove(ob,do_unlink=True);continue
    if n.startswith('Trailer splashguard') and c.x>0 and abs(c.y-13.72)<.28:
        bpy.data.objects.remove(ob,do_unlink=True);continue
    if n.startswith('Headboard'):
        deform(ob,crushed_head,5 if 'panel' in n else 1)
        if 'panel' in n:replace_image(ob)
        else:
            if ob.data.materials:ob.data.materials[0]=railmat
    elif n.startswith(('Axle housing','Air spring')) and abs(c.y-13.72)<.35:
        deform(ob,lambda p:V((p.x,p.y,p.z-.232*clamp((p.x+1.035)/2.07))))
    elif 'axle' not in n.lower():
        deform(ob,sag,cuts=[v for v,_ in stations])
    if n.startswith(('Continuous steel rub rail','Bed perimeter','Intact underrun','Side guard hanger','Underrun rail end','Underrun corner','Landing leg','Main tapered')):
        ob.data.materials[0]=chassis if 'beam' in n or 'hanger' in n else railmat
        if 'Continuous steel rub' in n:
            for slot in ob.material_slots:slot.material=railmat
# Lower the centre near-side trailer hub until its steel lip rests on the
# floor. The other eleven wheels retain their tyre contact and original track.
wheel=next(ob for ob in trailer.children if ob.type=='EMPTY' and ob.name.startswith('Trailer axle 2') and ob.location.x>0)
for ob in list(wheel.children):
    if ob.name.startswith(('Pneumatic casing','Staggered shoulder','Sidewall mould','Scuffed outer tyre')):
        bpy.data.objects.remove(ob,do_unlink=True);continue
    if ob.type in ('CURVE','MESH') and ob.data.materials:ob.data.materials[0]=oxide
bpy.context.view_layer.update()
rim=bpy.context.evaluated_depsgraph_get()
def min_height(ob):
    ev=ob.evaluated_get(rim);me=ev.to_mesh()
    value=min((ev.matrix_world@v.co).z for v in me.vertices);ev.to_mesh_clear();return value
rest=min(min_height(o) for o in wheel.children if o.type in ('MESH','CURVE'))
wheel.location.z-=rest;bpy.context.view_layer.update()
hub=matrix(wheel).translation
def scrap_tire(a,r,xx):
    return V((hub.x+xx,hub.y+r*math.cos(a),max(.004,hub.z+r*math.sin(a))))
for i in range(19):
    start=i*math.tau/19+rng.uniform(-.12,.03);length=rng.uniform(.35,.88)
    if i in (1,2,4):length+=.2
    pts=[]
    for k in range(17):
        t=k/16;a=start+length*t
        r=.350+.113*math.sin(math.pi*t)+.036*math.sin(k*.59+i)
        xx=rng.uniform(-.013,.012)+.05*math.cos(a*3+i)
        for side in (-1,1):pts.append(scrap_tire(a,r+.015*side*math.sin(i+k),xx+side*(.018+.043*math.sin(t*math.pi))))
    mesh('Ragged casing ply',pts,[(k,k+1,k+3,k+2) for k in range(0,32,2)],rubber,trailer)
for i in range(48):
    a=rng.uniform(-math.pi,math.pi);span=rng.uniform(.50,2.37);spread=rng.uniform(-.122,.17);rr=rng.uniform(.36,.49)
    path=[]
    for j in range(28):
        t=j/27;s=a+t*span
        path.append(scrap_tire(s,rr+.027*math.sin(s*4+i)+.035*math.sin(t*7+i),spread+.018*math.cos(s*7+i)))
    cord('Frayed tyre reinforcement',path,rng.uniform(.0025,.005),chassis,trailer)
# Ragged outer bead remains seated on the rim. Curled fragments reach toward
# the original tread diameter, with splits between the strips.
for i in range(11):
    a0=.10+i*math.pi/11;span=rng.uniform(.21,.38);vv=[]
    for j in range(11):
        a=a0+j/10*span;t=j/10
        for level in range(3):
            rr=(.329,.391,.46+.063*math.sin(t*math.pi)+.018*math.sin(i*4+j*1.9))[level]
            xx=(.145,.174,.148+.048*math.cos(t*6+i))[level]
            vv.append(scrap_tire(a,rr,xx))
    mesh('Split sidewall carcass',vv,[(k,k+1,k+4,k+3) for k in range(30) if k%3<2],rubber,trailer)
# Chips lie on their respective vehicle sections so both segment pivots work.
for kind,x,y,parent,count in [('Cab',.64,.25,tractor,82),('Tyre',1.18,13.73,trailer,76)]:
    for i in range(count):
        xx=x+rng.uniform(-.95,.90);yy=y+rng.uniform(-.82,.74);r=rng.uniform(.010,.088)
        if kind=='Tyre':xx=max(.91,xx)
        h=rng.uniform(.003,.023);pts=[]
        for j in range(5):
            a=j*math.tau/5;r0=r*rng.uniform(.45,1.2)
            pts.append((xx+r0*math.cos(a),yy+r0*.53*math.sin(a),.002+rng.random()*h))
        mesh(kind+' debris',pts,[(0,1,2),(0,2,3),(0,3,4)],rng.choice([oxide,paint,glassmat] if kind=='Cab' else [rubber,chassis,timber]),parent)
# Extend the weathering to the surviving running gear and tank straps.
for ob in list(asset.objects):
    if ob.type not in ('MESH','CURVE') or not ob.data.materials:continue
    if ob.name.startswith(('Fuel tank |','Tank retaining strap','Battery cabinet','Rear drive | pressed','Trailer splashguard','Wheel nut','Axle end cap','Door latch','Folding tubular mirror','Twin mirror shell','Tank strap','Cabinet service','Cabinet lid','Fuel filler','Pressed wheel')):
        ob.data.materials[0]=railmat if ob.name.startswith('Fuel tank |') else chassis
    if ob.name.startswith(('Recessed steel rim','Pierced ten-vent','Dished wheel centre','Rolled rim lip')):ob.data.materials[0]=oxide if ob.parent==wheel else railmat
for im in bpy.data.images:
    if im.source=='FILE' and im.users and not im.packed_file:im.pack()
scene.render.filepath='//../renders/flatbed-destroyed-v1.png'
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(base/'builds/flatbed-destroyed-v1.blend'),compress=True)
bpy.ops.render.render(write_still=True)
