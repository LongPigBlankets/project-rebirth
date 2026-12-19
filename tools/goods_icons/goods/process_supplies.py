"""Shared triangular process mark, with an individual catalyst specimen in front."""
from math import tau, sin, cos


def build_filter_media():
    e=MarketGoods('filter_media',26)
    e.pin('paper',(.273,0,.513),.283,.819,'paper',1,n=48)
    for j in range(22):
        a=j*tau/22
        e.block('rib',(.273+.288*cos(a),.288*sin(a),.509),(.046,.047,.785),'pearl',1,.012)
    for z in [.112,.94]:
        e.ring('cap',(.273,0,z),(0,0,1),.103,.343,.166,'navy',2)
        e.ring('trim',(.273,0,z+.085),(0,0,1),.303,.344,.021,'ice',2)
    e.pin('hole',(.273,0,.949),.107,.082,'char',3)
    e.pin('pad',(-.343,-.154,.125),.361,.249,'umber',4,n=56)
    e.pin('foam',(-.343,-.154,.242),.301,.063,'husk',5,n=48)
    for j in range(74):
        a=j*2.4
        r=.032*j**.5
        e.pin('pore',(-.343+r*cos(a),-.154+r*sin(a),.274),.008,.005,'umber',5,n=8)
    return e.done('Pleated cylindrical filter and perforated foam pad',[1,5])


def process_arrow(e):
    """Flat ink emblem behind the sample. Both strokes meet at one mitred apex."""
    supply_paint(e,'process ink','08253b')
    profiles=[
        [(-1,.061),(-.09,1.98),(.71,.061),(.54,.061),(-.11,1.635),(-.84,.061)],
        [(-1,.061),(.874,.061),(.874,0),(1,.12),(.874,.24),(.874,.179),(-.944,.179)]]
    for j,points in enumerate(profiles):
        y=.98+j*.02
        mark=e.loft('process arrow',[[(x,t,z) for x,z in points] for t in (y,y+.015)],'process ink',1)
        e.hosts.append(mark.name)


def alloy_finish(e,key,tones):
    """Sweep a soft diagonal reflection across an individual casting."""
    stops=[((j+1)/(len(tones)-1),rb_lin(bytes.fromhex(c))) for j,c in enumerate(tones)]
    mat=pw_toon_rgb('catalyst '+key,stops)
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    ramp=next(n for n in nodes if n.type=='VALTORGB')
    ramp.color_ramp.interpolation='LINEAR'
    tex=nodes.new('ShaderNodeTexCoord')
    dot=nodes.new('ShaderNodeVectorMath')
    dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=(1.18,.07,-.295)
    links.new(tex.outputs['Generated'],dot.inputs[0])
    links.new(dot.outputs['Value'],ramp.inputs['Fac'])
    e.materials[key]=mat


def sample_bar(e,tag,base,width,depth,height,taper,finish):
    """A rake along the mould walls and a narrow bright rolled lip."""
    o,u,v=map(Vector,(base,width,depth))
    top=Vector((.028 if taper else 0,0,height))
    def corners(t):
        return [o+u*(a+(1-2*a)*t*taper)+v*(b+(1-2*b)*t*taper*.47)+top*t
                for a,b in ((0,0),(1,0),(1,1),(0,1))]
    low,high=corners(0),corners(1)
    if not v.x:
        # The platinum stack recedes towards the centre of the top plate.
        for ring in (low,high):
            ring[2]-=u*.072
            ring[3]+=u*.072
    for i,tones in enumerate(finish):
        alloy_finish(e,'alloy%d_%d'%(tag,i),tones.split())
    body=e.loft('cast sample',[low,high],'alloy%d_0'%tag,tag)
    e.hosts.append(body.name)
    for i in (1,2):
        body.data.materials.append(e.mat('alloy%d_%d'%(tag,i)))
    # Front, long side and upper face have separate metal finishes.
    for face,index in zip(body.data.polygons,(0,2,0,1,1,0)):
        face.material_index=index
    bm=bmesh.new()
    bm.from_mesh(body.data)
    bm.normal_update()
    bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.015,segments=3,affect='EDGES')
    bm.to_mesh(body.data)
    bm.free()
    for a,b in [(0,1),(1,2),(3,0)]:
        e.rod(high[a].lerp(high[b],.045),high[a].lerp(high[b],.955),.008,'rim light',tag)
    e.rod(high[1].lerp(low[1],.03),low[1].lerp(high[1],.08),.007,'rim light',tag)


def specimen_co_mo(e):
    """Stacked trilobes. Each cut end is a single continuous clover section."""
    from math import sqrt
    for k,tones in [('petrol',('0a3841','155154','469686')),('graphite',('182a3a','304151','7e858d'))]:
        for i,c in enumerate(tones):
            supply_paint(e,k+str(i),c)
    for j,(x,z,key) in enumerate([(-.319,1.035,'petrol'),(-.576,.83,'graphite'),
                                   (-.034,.749,'petrol'),(-.47,.55,'petrol'),(-.035,.494,'graphite')]):
        tag=j+2
        y=.43-.421*j
        z-=.077
        def point(a,t,f=1):
            u=(a+tau/6)%(tau/3)-tau/6
            r=(.111*cos(u)+sqrt(.115**2-(.111*sin(u))**2))*f
            return (x+r*sin(a)+.355*t,y+.42*t,z+r*cos(a)+.138*t)
        angles=[i*tau/144 for i in range(144)]
        body=e.loft('trilobe',[[point(a,t,f) for a in angles]
                    for t,f in [(0,.949),(.028,1),(.948,1),(1,.912)]],key+'0',tag)
        e.hosts.append(body.name)
        for i in [1,2]:
            body.data.materials.append(e.mat(key+str(i)))
        for face in body.data.polygons:
            face.material_index=2 if face.index==0 else 2 if face.normal.z>.65 else 1 if face.normal.z>.06 else 0
        for low,high in [(-.49,1.09),(-2.05,-1.06)]:
            e.pipe('cut edge',[point(low+(high-low)*i/22,-.006,.96) for i in range(23)],.011,'rim light',tag)
        e.pipe('ridge',[point(.013,t) for t in (.057,.885)],.011,'rim light',tag)
    return 'Teal and graphite Co-Mo trilobes with continuous cut faces'


def specimen_fischer_tropsch(e):
    # A wide, oxidised lower bar and two narrower samples above it.
    sample_bar(e,2,(-.835,-.32,.37),(.46,0,-.132),(.69,.73,.22),.177,.105,(
        '4d494c a76543 b5633e 563e39','8b5337 4e3938 292a32 302632','b39374 4b4547 383744 403841'))
    sample_bar(e,3,(-.706,-.457,.601),(.224,0,-.073),(.719,.76,.229),.182,.124,(
        'cfc5bc 8090a0 485964 506271','425471 22354a 364557 273045','ffe0c3 7d889b 679eb1 fdecd3'))
    sample_bar(e,4,(-.402,-.751,.458),(.241,0,-.089),(.745,.78,.225),.194,.126,(
        'e6d6c2 b5aaac e3cab5 826e6a','d7cabc 706c77 b4a7a3 665d64','ffeedc 9c9295 d9c7b8 ffe4c6'))
    return 'Copper base beneath separate blue-grey and pale alloy samples'


def specimen_iron(e):
    supply_paint(e,'patina','af5d32')
    iron=('635c58 3b3739 40383b 242433','493d40 242531 35313a 4a3932','c1a481 555157 423f43 796757')
    for j,(x,y,z) in enumerate([(-.838,-.14,.464),(-.432,-.598,.348),(-.591,-1.39,.641)]):
        sample_bar(e,2+j,(x,y,z),(.366,0,-.116),(.732,.74,.228),.2,.113,iron)
        e.rod((x+.01,y,z+.009),(x+.347,y,z-.098),.008,'patina',2+j)
        e.rod((x+.372,y+.011,z-.106),(x+1.082,y+.728,z+.115),.007,'patina',2+j)
    return 'Three dark iron ingots with worn copper-brown rims'


def specimen_platinum(e):
    bright='ffefd5 d0c4b8 86848f bdb4a7 f2e3ca 928e8d'
    edge='59596a 868590 bdb4b1 6a6975 4b4958'
    sample_bar(e,2,(-.83,-.25,.369),(.241,0,-.098),(.463,.48,.139),.078,0,(edge,edge,bright))
    sample_bar(e,3,(-.108,-.25,.411),(.459,0,-.14),(.236,.48,.098),.078,0,(edge,edge,bright))
    for j in range(3):
        width=.816-.019*j
        sample_bar(e,4+j,(-.12-width/2,-.61,.461+j*.098),(width,0,0),
                   (0,.378,.086),.088,0,(edge if j!=1 else '494959 696779 9b9592 685f66 484654',edge,bright))
    return 'Three satin platinum plates above two splayed blanks'


def specimen_vanadium(e):
    # Mineral blooms follow the cast surfaces across bevels and corners.
    for name,tones in [('bloom','586d6d 828276 bda56f d8c7a2 8f7756'),
                       ('oxide','263d4a 435967 505b62 64615c 847452'),
                       ('shadow','192637 202b3b 2e3746 353946 484646')]:
        steps=[(t,rb_lin(bytes.fromhex(c))) for t,c in zip((.39,.49,.56,.635,1),tones.split())]
        mat=pw_toon_rgb('mineral '+name,steps)
        nodes,links=mat.node_tree.nodes,mat.node_tree.links
        ramp=next(n for n in nodes if n.type=='VALTORGB')
        ramp.color_ramp.interpolation='LINEAR'
        noise=nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=13
        noise.inputs['Detail'].default_value=4
        noise.inputs['Roughness'].default_value=.71
        geo=nodes.new('ShaderNodeNewGeometry')
        links.new(geo.outputs['Position'],noise.inputs['Vector'])
        links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
        e.materials[name]=mat
    for j,(x,z,w,s,dx) in enumerate([(-.815,.393,.292,.091,.222),(-.448,.323,.318,.064,.181),
                    (.002,.391,.26,.094,.257),(-.646,.741,.286,.088,.165),(-.208,.707,.327,.071,.191)]):
        o=Vector((x,-.51*j,z))
        u=Vector((w,0,-s))
        v=Vector((dx,.417,.203))
        h=Vector((.017*sin(j*2-1),0,.303))
        edge=[o,o+u,o+u+v,o+v]
        body=e.loft('vanadium cube',[edge,[p+h for p in edge]],'shadow',j+2)
        e.hosts.append(body.name)
        body.data.materials.append(e.mat('oxide'))
        body.data.materials.append(e.mat('bloom'))
        body.data.polygons[1].material_index=2
        body.data.polygons[2].material_index=1
        bm=bmesh.new()
        bm.from_mesh(body.data)
        bm.normal_update()
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.014,segments=3,affect='EDGES')
        bm.to_mesh(body.data)
        bm.free()
        e.rod(o+h+u*.056,o+h+u*.955,.007,'rim light',j+2)
    return 'Five staggered vanadium cubes with ochre and blue-grey mineral blooms'


def specimen_ziegler_natta(e):
    supply_paint(e,'safety gold','bd7101','ffb400','ffd449')
    supply_paint(e,'blue frame','092d50','17588c','448bcb')
    supply_paint(e,'rail trim','a7dfff')
    supply_paint(e,'placard','ffecc9')
    supply_paint(e,'liquid','dc9035','ffc147','ffe299')
    supply_paint(e,'crystal faces','3d333b','614a47','866553')
    prior=set(e.k.col.objects)
    # Domed pressure vessel in a blue frame with two top fittings.
    tank=e.loft('gold vessel',[[(x,r*cos(a),r*sin(a)) for a in (tau*i/80 for i in range(80))]
                for x,r in [(-.656,.08),(-.63,.17),(-.558,.249),(-.487,.269),
                            (.487,.269),(.558,.249),(.63,.17),(.656,.08)]],'safety gold',2)
    e.hosts.append(tank.name)
    for x in (-.439,.439):
        e.block('saddle',(x,0,-.255),(.093,.46,.093),'blue frame',3,.009)
    for x,r in [(0,.085),(.203,.034)]:
        e.pin('filler neck',(x,0,.285),r*.78,.072,'safety gold',2,n=48)
        e.pin('lid',(x,0,.328),r,.039,'safety gold',2,n=48)
    for s in [-1,1]:
        x,z=s*.575,s*.293
        for y in [-.315,.315]:
            e.block('rail',(0,y,z),(1.154,.054,.055),'blue frame',3,.005)
            e.block('upright',(x,y,0),(.054,.054,.579),'blue frame',3,.005)
            e.block('rail shine',(0,y-.028,z+.016),(1.071,.005,.01),'rail trim',3)
            e.block('upright shine',(x-.016,y-.028,0),(.01,.005,.488),'rail trim',3)
            for side in [-1,1]:
                e.block('corner casting',(x,y,side*.293),(.095,.09,.092),'blue frame',4,.011)
                e.block('socket',(x,y-.046,side*.293),(.046,.005,.039),'process ink',4,.006)
        for side in [-1,1]:
            e.block('side beam',(x,0,side*.293),(.054,.626,.054),'blue frame',3,.005)
    e.block('cream plate',(.089,-.274,.01),(.774,.025,.279),'placard',2,.012)
    decal=formula_mesh(e.k.col,'formula','Al2R6',e.mat('process ink'),.681,.231)
    decal.data.transform(Matrix.Translation((.089,-.291,.01)) @ Matrix.Rotation(tau/4,4,'X'))
    e.part(decal,2)
    for s in (-1,1):
        e.pipe('shoulder shine',[(s*x,-.145,z) for x,z in
               [(.521,.212),(.55,.195),(.576,.165),(.596,.13),(.615,.078)]],.018,'rim light',2)
    e.pipe('tank glint',[(-.464,-.208,.17),(-.306,-.215,.164),(.226,-.215,.164)],.009,'rim light',2)
    # Project the end of the vessel and both rear rails above the front frame.
    view=Matrix(((1,.406,0,.219),(0,1,0,0),(-.027,.211,1,.843),(0,0,0,1)))
    for ob in set(e.k.col.objects)-prior:
        ob.data.transform(view)
    prior=set(e.k.col.objects)
    # A rolled beaker lip, pouring spout, meniscus and suspended flakes.
    alloy_finish(e,'glass wall','adb4b9 fff6e4 e9e5d8 8a8a8e 536277'.split())
    glass=e.pin('beaker wall',(0,0,.234),.193,.46,'glass wall',5,n=72)
    e.hosts.append(glass.name)
    e.ring('glass rim',(0,0,.47),(0,0,1),.18,.213,.024,'placard',5)
    e.loft('spout',[[(-.251,t,.423),(-.178,t,.481),(-.168,t,.409)] for t in (-.059,.04)],'placard',5)
    e.pin('solution',(0,0,.168),.196,.296,'liquid',5,n=72)
    for z,r in [(.023,.197),(.315,.197),(.481,.211)]:
        e.ring('highlight',(0,0,z),(0,0,1),r-.012,r,.011,'rim light',5)
    for x in [-.151,.162]:
        e.rod((x,-.13,.01),(x,-.13,.442),.009,'placard',5)
    for x,z,w,tilt in [(-.091,.252,.079,.31),(.006,.183,.12,.412),(.109,.223,.062,.68),
                       (-.113,.13,.073,-.12),(-.021,.087,.094,.281),(.094,.111,.081,-.23)]:
        old=set(e.k.col.objects)
        e.loft('mineral flake',[[(w*u,y,.031*v) for u,v in [(-.54,-.36),(-.33,.54),(.45,1),(.36,-.71)]]
                for y in (0,.018)],'crystal faces',6)
        e.rod((-.37*w,-.003,.005),(.326*w,-.003,.024),.006,'placard',6)
        e.layout(old,(x,-.205,z),-tilt,'Y')
    e.layout(prior,(-.411,-.99,.324),.203,'X')
    return 'Ziegler-Natta vessel in blue corner frame with flake-filled beaker'


def specimen_alumina(e):
    supply_paint(e,'ceramic','596e83','d5c9be','fff0da')
    for j in range(3):
        for i in range(3-j):
            e.oval(((i-1+j*.5)*.378,-.169+.056*j,.516+.294*j),(.215,.185,.188),'ceramic',2+j*3+i,-.699)
    return 'Alumina pellets'


def specimen_cu_zn(e):
    # Square edges and an oblique view keep both metal layers visible.
    for j,(face,side,top) in enumerate([
        ('b1c3d3 a6b9cb 889cb1','768fa5 3f5466','afbece c8d6dd'),
        ('e05318 c6410d fb8a34 9e300e','89321a 6f2717','ffad5f d54c17 c54a19 f08238')]):
        sample_bar(e,2+j,(-.817,-.31-j*.01,.213+j*.173),(1.069,0,0),
                   (.331,.647,.205),.173,0,(face,side,top))
    return 'Copper and zinc plates'


def specimen_zeolite(e):
    supply_paint(e,'amber bead','ad7241','efb466','ffdf9a')
    supply_paint(e,'sand bead','926042','d49b67','fbd494')
    supply_paint(e,'bowl','2d4960','78a4bd','a6cfe2')
    # Leave a window between the two lips so the packed beads show through.
    e.pin('glass base',(0,0,.399),.555,.032,'bowl',2,n=100)
    for z in (.405,.578):
        lip=e.ring('rolled lip',(0,0,z),(0,0,1),.531,.573,.033,'bowl',2)
        e.ring('lip glint',(0,0,z+.016),(0,0,1),.546,.564,.007,'rim light',2)
        e.hosts.append(lip.name)
    for side in (-1,1):
        e.block('glass edge',(.549*side,0,.485),(.039,.12,.19),'bowl',2,.011)
    e.pin('beads',(0,0,.482),.543,.143,'sand bead',3,n=80)
    e.oval((0,0,.525),(.537,.537,.143),'amber bead',3)
    # Repeat one smooth low-resolution bead mesh throughout the dish.
    seed=bmesh.new()
    bmesh.ops.create_icosphere(seed,subdivisions=2,radius=1)
    seed.verts.index_update()
    points=[v.co.copy() for v in seed.verts]
    shell=[tuple(v.index for v in face.verts) for face in seed.faces]
    seed.free()
    verts,faces=[],[]
    for j in range(900):
        a=j*2.4
        r=.0196*j**.5
        z=.525+.143*(1-(r/.537)**2)**.5
        if j>=728:
            row,col=divmod(j-728,43)
            a=tau*(.5+(col+.5*(row%2))/86)
            r=.541
            z=.428+row*.037
        size=.018+.003*sin(19*j) if j%77 else .029
        pos=Vector((r*cos(a),r*sin(a),z))
        start=len(verts)
        verts.extend(pos+size*v for v in points)
        faces.extend(tuple(start+i for i in face) for face in shell)
    mesh=bpy.data.meshes.new('granules')
    mesh.from_pydata(verts,[],faces)
    grains=e.part(e.k.obj('granules',mesh,e.mat('amber bead')),3,True)
    grains.data.materials.append(e.mat('sand bead'))
    for face in mesh.polygons:
        face.use_smooth=True
        face.material_index=int(face.index//len(shell)%3==1)
    for a in (-2.47,-.79):
        e.rod((.567*cos(a),.567*sin(a),.407),(.567*cos(a),.567*sin(a),.566),.011,'rim light',3)
    return 'Fine zeolite granules visible through a glass dish'


def catalyst_tank_cargo(e):
    e.pin('tank',(0,0,.679),.298,.995,'golden',2,'X',48)
    for x in (-.54,.54):
        for y in (-.277,.277):
            e.block('upright',(x,y,.672),(.062,.065,.691),'navy',3,.009)
        for z in [.35,.98]: e.block('brace',(x,0,z),(.062,.638,.065),'navy',3,.01)
    for z in [.35,.98]: e.block('rail',(0,-.291,z),(1.154,.064,.058),'navy',3,.01)
    e.block('plate',(.109,-.289,.677),(.648,.035,.297),'paper',4,.012)
    e.block('stripe',(.109,-.311,.677),(.424,.013,.051),'navy',4)
    for z in [.35,.98]: e.block('rail',(0,.291,z),(1.154,.064,.058),'navy',3,.01)
    return e.done('Protected catalyst tank in transport frame')


CATALYST_SPECIMENS={
    'alumina':specimen_alumina,'cu_zn':specimen_cu_zn,'zeolite':specimen_zeolite,
    'co_mo':specimen_co_mo,'fischer_tropsch':specimen_fischer_tropsch,'iron':specimen_iron,
    'platinum':specimen_platinum,'vanadium':specimen_vanadium,'ziegler_natta':specimen_ziegler_natta,
}


def catalyst(kind):
    e=MarketGoods('catalyst_'+kind,0)
    if e.small and kind=='ziegler_natta':
        return catalyst_tank_cargo(e)
    supply_paint(e,'rim light','ffebbe')
    if not e.small:
        process_arrow(e)
    before=set(e.k.col.objects)
    description=CATALYST_SPECIMENS[kind](e)
    # The pellets and dish originally used a tilted camera. Apply the
    # pitch to the specimen alone so the emblem stays exactly face-on.
    if kind in ('alumina','zeolite'):
        scale,offset={'alumina':(1.12,-.034),'zeolite':(1.21,.086)}[kind]
        angle=.45 if kind=='zeolite' else .27925
        pose=Matrix.Translation((-.121,0,offset)) @ Matrix.Rotation(angle,4,'X') @ Matrix.Scale(scale,4)
        for ob in set(e.k.col.objects)-before:
            ob.data.transform(pose)
    info=e.done(description,list(range(2,8)))
    if kind!='co_mo':
        info['stipple'].update(dot_radius_fraction=.0023,strength=.29,spacing_fraction=.011)
    return info


for catalyst_id in CATALYST_SPECIMENS:
    globals()['build_catalyst_'+catalyst_id]=lambda key=catalyst_id: catalyst(key)
