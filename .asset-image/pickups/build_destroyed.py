"""Build the wreck from the approved damaged v3 pickup, in Blender background mode."""
from math import sin, cos, exp, pi, tau
from pathlib import Path
import random
import bpy
import bmesh
from mathutils import Vector, Matrix

folder=Path(__file__).resolve().parent
src=folder/'builds'/'pickup-damaged-v3.blend'
bpy.ops.wm.open_mainfile(filepath=str(src))
scene=bpy.context.scene
coll=bpy.data.collections['Pickup | damaged']
coll.name='Pickup | destroyed'
root=bpy.data.objects['Pickup_damaged']
root.name='Pickup_destroyed'
root['source_variant']=src.name
rng=random.Random(786)

def find(prefix):
    return [o for o in coll.objects if o.name.startswith(prefix)]
def one(prefix):
    objs=find(prefix)
    assert len(objs)==1,(prefix,[o.name for o in objs])
    return objs[0]
def remove(*prefixes):
    for o in find(prefixes):
        bpy.data.objects.remove(o,do_unlink=True)
def link(name,data,mat=None):
    o=bpy.data.objects.new(name,data)
    coll.objects.link(o)
    o.parent=root
    if mat: data.materials.append(mat)
    return o
def mesh(name,verts,faces,mat,bevel=0):
    d=bpy.data.meshes.new(name); d.from_pydata(verts,[],faces); d.update()
    o=link(name,d,mat)
    if bevel:
        m=o.modifiers.new('Rolled edges','BEVEL'); m.width=bevel; m.segments=3
        o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return o
def solid(name,rings,mat,bevel=0):
    n=len(rings[0]); fs=[tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))]
    fs.extend((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n))
    return mesh(name,[v for row in rings for v in row],fs,mat,bevel)
def box(name,xyz,dims,mat,bevel=.01):
    x,y,z=xyz; w,l,h=[d/2 for d in dims]
    return solid(name,[[(x+u*w,y+v*l,z+t*h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for t in (-1,1)],mat,bevel)
def rod(name,start,end,r,mat,n=16,bevel=.002):
    a,b=Vector(start),Vector(end); axis=(b-a).normalized()
    u=axis.orthogonal().normalized(); v=axis.cross(u)
    return solid(name,[[p+r*(u*cos(tau*i/n)+v*sin(tau*i/n)) for i in range(n)] for p in (a,b)],mat,bevel)
def line(name,points,r,mat):
    data=bpy.data.curves.new(name,'CURVE'); data.dimensions='3D'; data.bevel_depth=r; data.bevel_resolution=2; data.use_fill_caps=True
    sp=data.splines.new('POLY'); sp.points.add(len(points)-1)
    for p,v in zip(sp.points,points): p.co=(*v,1)
    return link(name,data,mat)
def mat(name,color,metal=0,rough=.7):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.diffuse_color=(*color,1)
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metal; bs.inputs['Roughness'].default_value=rough
    return m
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def bell(x,c,w): return exp(-((x-c)/w)**2)
def bounds(o):
    pts=[o.matrix_world@Vector(v) for v in o.bound_box]
    return [(min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3)]
def freeze(o):
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    new=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
    o.modifiers.clear(); o.data=new
def warp(o,fn):
    inv=o.matrix_world.inverted_safe()
    if o.type=='MESH':
        freeze(o)
        for v in o.data.vertices: v.co=inv@fn(o.matrix_world@v.co)
        o.data.update()
    elif o.type=='CURVE':
        for sp in o.data.splines:
            for v in sp.points: v.co=(*(inv@fn(o.matrix_world@v.co.xyz)),v.co.w)
def hit(o,origin,direction):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); inv=e.matrix_world.inverted_safe()
    yes,p,_,_=e.ray_cast(inv@Vector(origin),inv.to_3x3()@Vector(direction))
    return e.matrix_world@p if yes else None

# The texture coordinates rotate with the vehicle, so corrosion stays registered across seams.
frame=link('Settled chassis',None)
def corrosion(name,base,threshold,metal=.44):
    m=mat(name,base,metal,.65); tree=m.node_tree; nodes=tree.nodes; bs=nodes.get('Principled BSDF')
    def plug(value,n,slot):
        if hasattr(value,'is_output'): tree.links.new(value,n.inputs[slot])
        else: n.inputs[slot].default_value=value
    vec=nodes.new('ShaderNodeTexCoord'); vec.object=frame
    coord=vec.outputs['Object']
    def noise(scale,detail):
        n=nodes.new('ShaderNodeTexNoise'); plug(coord,n,0); n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=.68
        return n.outputs['Fac']
    def calc(op,a,b):
        n=nodes.new('ShaderNodeMath'); n.operation=op
        plug(a,n,0); plug(b,n,1); return n.outputs[0]
    def ramp(value,palette):
        n=nodes.new('ShaderNodeValToRGB'); rr=n.color_ramp;rr.elements.remove(rr.elements[1])
        for i,(pos,col) in enumerate(palette):
            el=rr.elements.new(pos) if i else rr.elements[0];el.position=pos;el.color=(*col,1)
        plug(value,n,0);return n.outputs[0]
    def mix(f,a,b):
        n=nodes.new('ShaderNodeMixRGB');plug(f,n,0);plug(a,n,1);plug(b,n,2)
        return n.outputs[0]
    large=noise(2.25,6); medium=noise(16,4); fine=noise(135,3)
    xyz=nodes.new('ShaderNodeSeparateXYZ');plug(coord,xyz,0)
    low=calc('MAXIMUM',0,calc('SUBTRACT',.90,xyz.outputs['Z']))
    edge=nodes.new('ShaderNodeAttribute');edge.attribute_name='Enamel wear'
    bias=calc('ADD',calc('MULTIPLY',low,.33),calc('MULTIPLY',edge.outputs['Fac'],.18))
    field=calc('ADD',large,calc('ADD',bias,calc('MULTIPLY',calc('SUBTRACT',medium,.50),.24)))
    rustmask=calc('MULTIPLY',calc('SUBTRACT',field,threshold),55)
    primer=calc('MULTIPLY',calc('SUBTRACT',field,threshold-.022),65)
    chips=ramp(medium,[(.21,tuple(c*.59 for c in base)),(.74,tuple(c*1.16 for c in base))])
    rust=ramp(medium,[(.18,(.036,.017,.010)),(.38,(.071,.027,.013)),(.51,(.156,.056,.021)),(.64,(.299,.116,.041)),(.82,(.164,.076,.042))])
    colour=mix(rustmask,mix(primer,chips,(.276,.211,.143,1)),rust)
    plug(colour,bs,'Base Color')
    plug(calc('SUBTRACT',metal,calc('MULTIPLY',calc('MINIMUM',1,calc('MAXIMUM',0,rustmask)),metal*.75)),bs,'Metallic')
    ridge=calc('MULTIPLY',calc('MINIMUM',1,calc('MAXIMUM',0,rustmask)),.32)
    plug(calc('ADD',.51,ridge),bs,'Roughness')
    bump=nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.006;bump.inputs['Strength'].default_value=.54
    plug(calc('ADD',calc('MULTIPLY',medium,.55),calc('ADD',calc('MULTIPLY',fine,.34),ridge)),bump,'Height')
    plug(bump.outputs['Normal'],bs,'Normal')
    return m

enamel=corrosion('Blue-grey enamel breaking into scale',(.108,.137,.166),.528)
wheelsteel=corrosion('Dirt-stained surviving wheel steel',(.216,.199,.166),.575,.56)
rotten=corrosion('Exfoliating roof and wing edges',(.097,.123,.143),.474)
zinc=corrosion('Pitted zinc and iron oxide',(.191,.175,.143),.485,.61)
iron=corrosion('Oxidised cast iron',(.102,.085,.068),.475,.43)
step=corrosion('Scaling rocker and bumper steel',(.175,.158,.136),.454,.61)
oxide=corrosion('Lifted oxide scale',(.235,.089,.031),.426,.21)
dark=mat('Soot-darkened iron',(.037,.033,.027),.51,.69)
rubber=mat('Dead black rubber',(.030,.028,.025),.035,.85)
hosemat=mat('Dusty rubber hoses',(.050,.044,.035),.07,.81)
alloy=corrosion('Dull engine aluminium',(.28,.267,.225),.603,.65)
bottle=mat('Stained translucent reservoir',(.36,.299,.203),.03,.67)
# Remove lost components and the later bolt-on bedside patch, as shown in the wreck reference.
remove('Crowned single-piece bonnet','Fine bonnet shut line','Chipped bonnet fold highlights','Inner wing under damaged',
       'Windscreen safety glass','Door window safety glass','Rear window safety glass','Laminated glass radial fracture',
       'Fine branching fracture','Short glass cross fracture','Interior mirror','Mirror stalk','Quarter-light division',
       'Bare steel rear quarter repair','Scouring on bare metal patch','Domed repair rivet')
for o in list(coll.objects):
    if o.type not in ('MESH','CURVE'):continue
    for i,m in enumerate(o.data.materials):
        if not m:continue
        if m.name.startswith('Enamel |'):
            o.data.materials[i]=rotten if o.name.startswith(('Rolled single-cab roof','Rolled fender','Rolled upper wing','Tailgate swage')) else enamel
        elif m.name.startswith('Warm stamped'):o.data.materials[i]=wheelsteel
        elif m.name.startswith(('Rubbed zinc','Brushed galvanised','Brushed, weathered','Warm stamped','Buff primer')):
            o.data.materials[i]=zinc
        elif m.name.startswith(('Aged bumper','Boot-polished','Bright machined')):o.data.materials[i]=step
# Collapse towards the front centre, leaving the near rear pillar as the high point.
def squash(p):
    x,y,z=p
    t=smooth(1.30,1.84,z)
    forward=1-smooth(-.55,.15,y)
    trough=.30*bell(x+.24*(y+.3),-.20,.41)
    fold=.060*bell(x+.23*(y+.35),.22,.071)-.058*bell(x+.23*(y+.35),.035,.12)
    dz=-.048-.13*forward-trough+fold-.042*(1-smooth(-.65,.67,x))
    return Vector((x+t*.027*sin(y*7+x*3),y-t*(.065+.235*forward)+t*.017*sin(x*12),z+t*dz))
for o in find(('Rolled single-cab roof','Windscreen steel surround','Rear window steel surround','Door window steel surround',
               'Windscreen glazing rubber','Door window glazing rubber','Rear window glazing rubber','Cab drip channel',
               'Door upper shut line','Pressed cab vent')):
    # The long straight header/gasket edges also have to follow the collapsed
    # roof. Sample across them before bending, otherwise they bridge its trough.
    if o.type=='MESH' and 'steel surround' in o.name:
        mod=o.modifiers.new('Cab fold stations','SUBSURF')
        mod.subdivision_type='SIMPLE';mod.levels=4;mod.render_levels=4
    elif o.type=='CURVE':
        for sp in o.data.splines:
            old=[pt.co.copy() for pt in sp.points]
            pts=[]
            for j in range(len(old) if sp.use_cyclic_u else len(old)-1):
                a,b=old[j],old[(j+1)%len(old)]
                count=max(1,int((b.xyz-a.xyz).length/.035)+1)
                pts.extend(a.lerp(b,k/count) for k in range(count))
            if not sp.use_cyclic_u:pts.append(old[-1])
            sp.points.add(len(pts)-len(old))
            for pt,co in zip(sp.points,pts):pt.co=co
    warp(o,squash)
# Bend the fascia around the missing tyre and let the bumper hang from its far mounting.
def buckle(p):
    x,y,z=p
    near=smooth(-.55,.86,x); corner=smooth(.38,.85,x)
    return Vector((x+.013*corner, y+.065*corner+.038*bell(x,.2,.35),z-.055-.143*near-.047*bell(x,.24,.19)))
def sag_bumper(p):
    x,y,z=p
    return Vector((x-.035*smooth(.50,.94,x),y+.065*bell(x,.33,.24),z-.10-.094*smooth(-.60,.80,x)-.034*bell(x,.39,.19)))
for o in find(('Stamped front header','Single recessed front panel','Bent grille louvre','Broken grille louvre','Grille reveal',
               'Recessed divider','Radiator behind torn grille','Fine ribbed radiator core','Lamp bucket','Headlamp bezel',
               'Amber indicator','Indicator prism','Wraparound side marker','Wraparound clear marker','Sealed-beam fluted',
               'Lens seating edge','Upper lens diffusion flute','Lower radiator crossmember')):
    if o.name.startswith(('Stamped front header','Single recessed front panel')):
        mod=o.modifiers.new('Crumpled header stations','SUBSURF');mod.subdivision_type='SIMPLE';mod.levels=2;mod.render_levels=2
    warp(o,buckle)
for o in find(('Deep wraparound chrome bumper','Bumper corner return','Bumper coach bolt')):
    warp(o,sag_bumper)
def torn_wing(p):
    x,y,z=p
    front=1-smooth(-1.99,-1.08,y); near=smooth(.4,.87,x)
    lower=1-smooth(.68,.96,z)
    return Vector((x+front*near*(.041*sin(17*y+8*z)-.052),y+.066*near*front*lower,
                   z+front*(-.065-.099*near+.23*near*lower)+.026*near*front*sin(y*22)))
for o in find(('Pressed quarter with rolled arch','Rolled fender hem','Rolled upper wing shoulder',
               'Wheelhouse return','Inboard wheelhouse','Scuffs on crumpled wing')):
    if bounds(o)[1][1]<-.60:warp(o,torn_wing)
# Dark interior and a finished engine bay replace the absent bonnet.
box('Oil-stained bay floor',(0,-1.46,.676),(1.45,1.02,.083),dark,.026)
for sy in (-1,1):
    box('Engine mounting bracket',(sy*.30,-1.50,.745),(.22,.18,.12),iron,.021)
    box('Inner fender shelf',(sy*.661,-1.48,.874),(.283,.89,.074),iron,.039)
    rows=[]
    for j in range(26):
        y=-2.018+j/25*1.03
        z=.988+.203*j/25+.024*sin(j*.55)*(.8 if sy>0 else .34)
        x=sy*(.731+.022*sin(j*.68))
        rows.append([(x,y,z),(x+sy*.081,y,z+.012),(sy*.881,y,z-.034),(sy*.846,y,.83)])
    solid('Torn engine bay flange',rows,rotten,.004)
line('Twisted radiator support',[(-.792,-1.997,1.055),(-.46,-1.986,1.079),(-.09,-1.956,1.017),(.25,-1.938,.959),(.75,-1.928,.989)],.031,iron)
box('Engine block',(.02,-1.47,.854),(.46,.585,.31),iron,.051)
# Cast valve cover with rounded shoulders and bolted flange.
def cover(z,w,l):
    return [(w*dx,-1.48+l*dy,z) for dx,dy in [(-.79,-1),(.78,-1),(1,-.78),(1,.80),(.77,1),(-.78,1),(-1,.78),(-1,-.78)]]
solid('Pressed engine top cover',[cover(.958,.248,.328),cover(1.006,.251,.331),cover(1.087,.205,.290),cover(1.107,.170,.256)],alloy,.009)
for sy in (-1,1):
    for j in range(4):
        yy=-1.68+j*.13
        rod('Rocker cover bolt',(sy*.195,yy,1.02),(sy*.195,yy,1.045),.014,iron,6)
        line('Ignition lead',[(sy*.11,yy,1.103),(sy*.19,yy-.012,1.13),(sy*.26,yy+.011,1.04),(sy*.267,yy+.05,.961)],.009,hosemat)
rod('Air cleaner base',(-.362,-1.513,.951),(-.362,-1.513,1.089),.134,iron,40,.007)
rod('Air cleaner lip',(-.362,-1.513,1.081),(-.362,-1.513,1.105),.145,alloy,40,.005)
line('Intake trunk',[(-.361,-1.503,.993),(-.31,-1.44,1.036),(-.165,-1.44,1.040)],.041,rubber)
box('Battery shell',(.591,-1.228,.987),(.234,.33,.202),rubber,.015)
box('Battery top',(.591,-1.228,1.093),(.245,.337,.031),dark)
for sy in (-1,1):
    rod('Battery post',(.591+sy*.077,-1.32,1.104),(.591+sy*.077,-1.32,1.131),.016,alloy,16)
    line('Battery lead',[(.591+sy*.077,-1.32,1.13),(.605+sy*.092,-1.37,1.135),(.71,-1.42,1.053),(.706,-1.54,.897)],.011,rubber)
box('Expansion tank',(-.624,-1.147,1.018),(.19,.229,.19),bottle,.043)
rod('Tank neck',(-.622,-1.147,1.096),(-.622,-1.147,1.135),.040,dark,16)
for j in range(4):
    y=-1.66+.117*j
    line('Curved manifold branch',[(.18,y,1.02),(.272,y,1.012),(.322,y-.010,.967),(.329,y+.025,.904),(.305,y+.047,.862)],.024,iron)
line('Radiator hose',[(.10,-1.73,.984),(.142,-1.816,1.057),(.218,-1.894,1.061),(.298,-1.952,.985)],.031,rubber)
line('Heater hose',[(-.19,-1.279,.991),(-.279,-1.220,1.125),(-.30,-1.119,1.144),(-.28,-.967,1.078)],.021,hosemat)
for x in (-.49,-.40,.36,.44):
    rod('Firewall gland',(x,-.968,1.066),(x,-.985,1.066),.028,dark,16)
    line('Bulkhead wiring',[(x,-.985,1.066),(x+.016,-1.057,1.086),(x+.03,-1.185,.982),(x+.065,-1.26,.915)],.007,rubber)
# Service details on the exposed engine: oil filler, cover ribs, an oxidised
# alternator with vent slots, belt pulleys and a strapped overflow reservoir.
for xx in (-.115,-.070,.064,.111):
    box('Stamped rocker cover rib',(xx,-1.492,1.110),(.015,.328,.016),alloy,.006)
rod('Oil filler collar',(.053,-1.328,1.098),(.053,-1.328,1.124),.046,iron,24)
rod('Oil filler cap',(.053,-1.328,1.124),(.053,-1.328,1.143),.045,dark,12)
rod('Alternator casing',(-.267,-1.704,.928),(-.267,-1.834,.928),.085,alloy,32,.008)
for j in range(10):
    a=tau*j/10
    xx=-.267+.065*cos(a); zz=.928+.065*sin(a)
    rod('Alternator ventilation slot',(xx,-1.833,zz),(xx,-1.838,zz),.013,dark,10)
for xx,zz,r in [(-.267,.928,.045),(.007,.819,.087)]:
    rod('Grooved belt pulley',(xx,-1.838,zz),(xx,-1.875,zz),r,iron,32)
    rod('Pulley centre bolt',(xx,-1.876,zz),(xx,-1.886,zz),.015,alloy,6)
line('Slack accessory belt',[(-.285,-1.858,.887),(-.044,-1.858,.749),(.038,-1.858,.742),(.084,-1.858,.798),(.083,-1.858,.857),(.041,-1.858,.899),(-.253,-1.858,.970),(-.296,-1.858,.954),(-.310,-1.858,.921),(-.285,-1.858,.887)],.009,rubber)
line('Reservoir retaining strap',[(-.725,-1.154,.956),(-.724,-1.154,1.074),(-.696,-1.154,1.109),(-.552,-1.154,1.109),(-.525,-1.154,1.075),(-.525,-1.154,.956)],.008,iron)
for j in range(4):
    xx=-.36+j*.23
    box('Bulkhead seam bracket',(xx,-.939,1.224),(.064,.037,.088),iron,.006)
    rod('Bulkhead bracket rivet',(xx,-.955,1.23),(xx,-.966,1.23),.010,zinc,12)
# Rear projectile holes cut the actual load-box skins. Project the chipped edge
# onto each stamped surface before cutting, including the swaged tailgate.
def puncture(panel,side,u,z,r,axis):
    def cast(du,dz):
        origin=(side*1.42,u+du,z+dz) if axis=='side' else (u+du,2.88,z+dz)
        direction=(-side,0,0) if axis=='side' else (0,-1,0)
        p=hit(panel,origin,direction)
        assert p is not None,(panel.name,u,z,du,dz)
        return p
    direction=Vector((side,0,0) if axis=='side' else (0,1,0))
    tangent=Vector((0,1,0) if axis=='side' else (1,0,0))
    poly=[]
    for j in range(17):
        a=tau*j/17; rad=r*rng.uniform(.85,1.13)
        poly.append((rad*cos(a),rad*sin(a)*1.04))
    rings=[[cast(dy*scale,dz*scale) for dy,dz in poly] for scale in (1.59,1.22,1)]
    center=cast(0,0)
    cut=solid('Temporary punched opening',[[center+tangent*dy+Vector((0,0,dz))+direction*dep for dy,dz in poly] for dep in (-.16,.09)],dark)
    bm=bmesh.new();bm.from_mesh(cut.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(cut.data);bm.free()
    bpy.context.view_layer.update()
    m=panel.modifiers.new('Perforation','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=cut
    bpy.context.view_layer.objects.active=panel
    bpy.ops.object.modifier_move_to_index(modifier=m.name,index=0)
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cut,do_unlink=True)
    bpy.context.view_layer.update()
    origin=center+direction*.25
    assert hit(panel,origin,-direction) is None, (panel.name,'opening did not clear')
    rings=[[p+direction*.0015 for p in row] for row in rings]
    rings.append([center+tangent*dy*.79+Vector((0,0,dz*.79))-direction*.012 for dy,dz in poly])
    n=len(poly); fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(3) for i in range(n)]
    lip=mesh('Ragged perforation rim',[p for row in rings for p in row],fs,alloy)
    lip.data.materials.append(oxide);lip.data.materials.append(dark)
    for f in lip.data.polygons:
        f.material_index=2 if f.index>=2*n else (1 if f.index<n or rng.random()<.23 else 0)
    mesh('Shadowed inner skin', [center+tangent*dy*1.4+Vector((0,0,dz*1.4))-direction*.030 for dy,dz in poly],[tuple(range(n))],dark)
rear_skins=[o for o in find('Pressed quarter with rolled arch') if bounds(o)[1][0]>0]
for panel in rear_skins:
    side=1 if bounds(panel)[0][0]>0 else -1
    hits=[(.735,.987,.031),(1.240,1.20,.030),(1.998,1.206,.030),(2.329,1.025,.034)] if side>0 else [(.813,1.048,.028),(1.86,1.087,.031)]
    for y,z,r in hits:puncture(panel,side,y,z,r,'side')
gate=one('Tailgate pressing')
for x,z,r in [(-.51,.983,.032),(-.34,1.131,.027),(.37,1.047,.034),(.59,1.165,.028)]:
    puncture(gate,1,x,z,r,'end')
    # Clear any pressed trim strip crossing this particular opening.
    for strip in find('Tailgate swage'):
        if bounds(strip)[1][1]<2:continue
        if not (bounds(strip)[2][0]-r<z<bounds(strip)[2][1]+r):continue
        hole=rod('Temporary trim clearance',(x,2.40,z),(x,2.73,z),r,None,20,0)
        bpy.context.view_layer.update()
        mod=strip.modifiers.new('Punctured swage','BOOLEAN');mod.object=hole;mod.operation='DIFFERENCE'
        bpy.context.view_layer.objects.active=strip
        bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(hole,do_unlink=True)
# Layer a few thin, lifting strips into the crushed roof and bed caps.
roof=one('Rolled single-cab roof')
bpy.context.view_layer.update()
flakes=[]; faces=[]
for j in range(125):
    y=rng.uniform(-.73,.079); x=rng.choice((-.40,.017,.308,.61))+rng.gauss(0,.064)+.17*y
    l=rng.uniform(.031,.167); w=rng.uniform(.007,.042)
    shape=[(0,-.22),(.15,-.51),(.56,-.41),(.82,-.53),(1,-.16),(.83,.41),(.41,.52),(.13,.43)]
    pts=[]
    for s,t in shape:
        xx=x+w*t+l*s*.29; yy=y+s*l
        p=hit(roof,(xx,yy,2.45),(0,0,-1))
        if p is None:break
        p.z+=.0016+(.006+.49*w)*s*s
        pts.append(p)
    if len(pts)==len(shape):
        k=len(flakes);flakes.extend(pts);faces.append(tuple(range(k,k+len(pts))))
peel=mesh('Lifting layers on buckled roof',flakes,faces,rotten)
peel.data.materials.append(oxide);peel.data.materials.append(enamel)
for f in peel.data.polygons:f.material_index=rng.choice((0,0,1,1,2))
m=peel.modifiers.new('Flaking sheet edge','SOLIDIFY');m.thickness=.0021
# Give arch edges and sill hems a visibly rough flaking outline.
chips=[];faces=[]
for o in [*rear_skins,*find('Swaged door skin')]:
    b=bounds(o); sy=1 if b[0][0]>0 else -1
    for j in range(108):
        y=rng.uniform(b[1][0]+.04,b[1][1]-.06); z=rng.uniform(.55,.88)
        l=rng.uniform(.014,.068);w=rng.uniform(.004,.023)
        pts=[]
        for a,h in [(0,0),(.18,.49),(.43,.30),(.61,.62),(1,.12),(.64,-.52),(.22,-.39)]:
            p=hit(o,(sy*1.43,y+l*a,z+w*h),(-sy,0,0))
            if p is None:break
            p.x+=sy*(.0015+.005*a)
            pts.append(p)
        if len(pts)==7:
            start=len(chips);chips.extend(pts);faces.append(tuple(range(start,start+7)))
mesh('Scaling lower body seams',chips,faces,oxide)
# Keep the undeformed 2.86 m wheelbase. Settle the body about the rear axle;
# build the exposed suspension in the corresponding unpitched coordinates.
front_pivot=one('Front right wheel pivot'); far=one('Front left wheel pivot')
assert abs(abs(front_pivot.location.y-one('Rear right wheel pivot').location.y)-2.86)<.001
bed=one('Pressed bed floor with load runners')
assert abs((bounds(bed)[1][1]-bounds(bed)[1][0])-2.248)<.003
for child in list(front_pivot.children):bpy.data.objects.remove(child,do_unlink=True)
slope=.085
rear_y=1.43
pitch=Matrix.Translation((0,rear_y,.416)) @ Matrix.Rotation(slope,4,'X') @ Matrix.Translation((0,-rear_y,-.416))
hub=Vector((.842,-1.43,.170))
local=pitch.inverted()@hub
# The disc and drum sit on the ground. The lugs project from the exposed hub.
def wheel_ring(name,profile,mat):
    rings=[[(hub.x+x,hub.y+r*cos(tau*j/64),hub.z+r*sin(tau*j/64)) for j in range(64)] for x,r in profile]
    o=solid(name,rings,mat,.002)
    o['grounded']=True
    return o
drum=wheel_ring('Exposed brake drum',[(-.130,.139),(-.123,.165),(-.092,.169),(-.085,.157),(-.040,.168),(.011,.170),(.023,.159),(.029,.123),(.026,.070)],iron)
drumface=wheel_ring('Brake drum face',[(-.007,.135),(.032,.138),(.039,.121),(.044,.085)],zinc)
cap=rod('Grease cap on bare hub',(hub.x+.032,hub.y,hub.z),(hub.x+.078,hub.y,hub.z),.060,iron,28,.006)
wheelparts=[drum,drumface,cap,
    wheel_ring('Bare rolled drum lip',[(.007,.163),(.010,.168),(.015,.168),(.018,.163)],alloy),
    wheel_ring('Machined brake face rim',[(.026,.136),(.037,.139),(.040,.134)],wheelsteel)]
for j in range(6):
    a=tau*j/6; yy=hub.y+.093*cos(a); zz=hub.z+.093*sin(a)
    wheelparts.append(rod('Exposed wheel stud',(hub.x+.032,yy,zz),(hub.x+.066,yy,zz),.0125,iron,12))
for o in wheelparts:
    o.parent=front_pivot
    # Source parts use ground coordinates. Make the new pivot the actual hub.
    o.location=-hub
front_pivot.location=hub; front_pivot.scale=(1,1,1)
for ob in find('Rear splash flap'):
    if bounds(ob)[0][0]>0 and bounds(ob)[1][0]<0:bpy.data.objects.remove(ob,do_unlink=True)
for station in (-1.60,-1.25):
    p=(.467,station,.592)
    rod('Lower suspension arm',p,(local.x-.095,local.y,local.z+.012),.037,iron,16)
    rod('Suspension bush',(p[0]-.048,p[1],p[2]),(p[0]+.049,p[1],p[2]),.052,rubber)
rod('Exposed upright',(local.x-.105,local.y,local.z-.04),(.737,-1.41,.736),.049,iron)
a=Vector((local.x-.086,local.y-.01,local.z+.036)); b=Vector((.694,-1.586,.846))
axis=(b-a).normalized();u=axis.orthogonal().normalized();v=axis.cross(u)
rod('Shock body',a,a.lerp(b,.58),.043,iron)
rod('Shock rod',a.lerp(b,.53),b,.021,alloy)
coil=[]
for j in range(124):
    t=j/123;theta=5.5*tau*t
    coil.append(a.lerp(b,t)+.076*(cos(theta)*u+sin(theta)*v))
line('Exposed front coil spring',coil,.0145,iron)
for t in (.0,.99):
    p=a.lerp(b,t)
    rod('Spring seat',p-.012*axis,p+.012*axis,.089,iron,28)
# An aged rear crossmember sits below the tailgate. The bumper remains on
# its two original rails even after the nose suspension has settled.
box('Rear body crossmember',(0,2.490,.755),(1.60,.112,.121),iron,.018)
for xx in (-.54,.54):
    box('Rear bumper mounting iron',(xx,2.492,.671),(.092,.215,.095),dark,.011)
# A compliant flat under the far side keeps the three remaining tyres grounded.
far.scale.z*=.637; far.location.z*=.637
# Reparent all body components together. Rear wheels stay on their axle centres.
for o in list(root.children):
    if o==frame or 'wheel pivot' in o.name:continue
    o.parent=frame
frame.matrix_local=pitch
# A small broken grille fragment and sheet chips sit below the damaged corner.
for j in range(4):
    rod('Detached grille blade fragment',(.09,-2.40-.036*j,.021),(.47-.018*j,-2.455-.036*j,.030),.009,dark,8)
for x in (.11,.31,.43):
    line('Detached grille rib',[(x,-2.395-(x-.1)*.13,.019),(x-.012,-2.53-(x-.1)*.13,.027)],.012,iron)
for j in range(45):
    x=rng.uniform(.24,1.03);y=rng.uniform(-2.39,-1.48);r=rng.uniform(.005,.023)*(2 if j<7 else 1)
    points=[(x+r*rng.uniform(.7,1.4)*cos(k*tau/7),y+r*rng.uniform(.6,1.7)*sin(k*tau/7),rng.uniform(.003,.011)) for k in range(7)]
    mesh('Grounded flakes of scale',points,[tuple(range(7))],oxide)
fragment=solid('Shed painted wing fragment',[
    [(x,y,z+dz) for x,y,z in [(.51,-2.43,.018),(.57,-2.48,.011),(.69,-2.458,.009),(.745,-2.409,.013),(.704,-2.361,.039),(.606,-2.375,.053),(.55,-2.390,.028)]]
    for dz in (0,.0035)],rotten)
# Retain both requested viewpoints in the editable file.
def aim(cam,point):
    cam.rotation_euler=(Vector(point)-cam.location).to_track_quat('-Z','Y').to_euler()
cam=scene.camera
cam.name='Wreck front three-quarter'
cam.data.shift_x=cam.data.shift_y=0
target=Vector((0,.06,.79))
cam.location=target+Vector((15.2,-12.05,7.05))
aim(cam,target);cam.data.lens=132
rear_cam=cam.copy();rear_cam.data=cam.data.copy();cam.users_collection[0].objects.link(rear_cam)
rear_cam.name='Wreck rear three-quarter'
rear_cam.location=target+Vector((13.3,14.7,7.0))
aim(rear_cam,(0,.21,.77));rear_cam.data.lens=139
scene.cycles.samples=56
scene.render.filepath='//../renders/pickup-destroyed-v2.png'
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.objects.active=root
bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'builds'/'pickup-destroyed-v2.blend'))
for camera,filename in ((cam,'pickup-destroyed-v2.png'),(rear_cam,'pickup-destroyed-v2-rear.png')):
    scene.camera=camera;scene.render.filepath=str(folder/'renders'/filename);bpy.ops.render.render(write_still=True)
