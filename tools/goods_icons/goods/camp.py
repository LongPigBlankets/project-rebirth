"""Camp inventory. Keep the loose item source scenes editable and independent of the HUD camera."""
from pathlib import Path
from math import cos, sin, pi, tau
from mathutils import Matrix, Vector


def camp_meshes(e, source):
    """Append just the meshes. Bake their transforms before the kit calculates icon bounds."""
    path=RB_ROOT.parents[1]/'art_source/goods_icons/kit'/source
    with bpy.data.libraries.load(str(path),link=False) as (data,local):
        local.objects=data.objects
    parts=[]
    for ob in local.objects:
        if ob.type!='MESH':
            bpy.data.objects.remove(ob,do_unlink=True)
            continue
        e.k.col.objects.link(ob)
        parts.append(ob)
    bpy.context.view_layer.update()
    for ob in parts:
        ob.data.transform(ob.matrix_world)
        ob.matrix_world=Matrix.Identity(4)
    return parts


def build_scrap():
    # Preserve the hand-painted corrosion masks and the fitted camera of the original salvage set.
    e=MarketGoods('scrap',57.433,45)
    for ob in camp_meshes(e,'metal_scrap/metal_scrap.blend'):
        if ob.name in ('spanner','bar'):
            e.part(ob,1 if ob.name=='spanner' else 2,True)
        else:
            e.part(ob,2+int(ob.name[-1]))
    return e.done('Snapped spanner and rusted angle with curled copper leads',range(1,10))


def build_broken_glass():
    e=MarketGoods('broken_glass',34,45)
    # The source has independent painted facets. Its host attribute keeps a
    # shard's bevels and reflections with that shard in the outline pass.
    glass,=camp_meshes(e,'loose/broken_glass.blend')
    ids=sorted(set(row.value for row in glass.data.attributes['host'].data))
    for i,host in enumerate(ids):
        piece=glass.copy()
        piece.data=glass.data.copy()
        piece.name='fragment %02d'%host
        e.k.col.objects.link(piece)
        mesh=bmesh.new()
        mesh.from_mesh(piece.data)
        layer=mesh.faces.layers.int['host']
        bmesh.ops.delete(mesh,geom=[f for f in mesh.faces if f[layer]!=host],context='FACES')
        # Give each unjoined face a back and a thin glass edge for the icon.
        mesh.normal_update()
        bmesh.ops.solidify(mesh,geom=list(mesh.faces),thickness=.00025)
        mesh.to_mesh(piece.data)
        mesh.free()
        e.part(piece,1+i%14,True)
    bpy.data.objects.remove(glass,do_unlink=True)
    return e.done('Amber, green and pale blue glass fragments with a broken bottle neck',range(1,15))


def camp_paint(e,ob,palette,choose):
    """Keep different print colours on the same solid without an interior ink line."""
    slots=[]
    for key,code in palette.items():
        supply_paint(e,key,code)
        ob.data.materials.append(e.mat(key))
        slots.append(len(ob.data.materials)-1)
    for face in ob.data.polygons:
        face.material_index=slots[choose(face)]


def build_bottles():
    e=MarketGoods('bottles',16)
    bottle=Matrix.Translation((.023,-.006,0)) @ Matrix.Diagonal((1,1,1.026,1))
    tub=Matrix.Translation((.014,-.08,0)) @ Matrix.Rotation(-.318,4,'Z') @ Matrix.Translation((-.10,.053,0))
    for ob in camp_meshes(e,'loose/small_containers.blend'):
        m=ob.data
        if ob.name.startswith('Tub'):
            m.transform(tub)
            lid='base' not in ob.name
            e.part(ob,5 if 'tab' in ob.name else 4 if lid else 3,True)
            # Preserve the recessed lid, gasket and pull-tab as modelled for cargo.
            for i,mat in enumerate(m.materials):
                code=mat.name.split('.')[0]
                supply_paint(e,code,code)
                m.materials[i]=e.mat(code)
            if not lid:
                camp_paint(e,ob,{'cream':'fff1d3','shade':'d5c8ae','under':'ac9579'},
                           lambda f:0 if f.normal.y<-.84 else 1 if f.normal.z>-.3 else 2)
            continue
        m.transform(bottle)
        if ob.name.startswith('Glass'):
            e.part(ob,1,True)
            def glaze(f):
                n=f.normal
                if f.center.z<.031: return 4 if n.z<-.2 else 1
                if n.z>.45: return 1 if n.x<-.05 else 2
                if -.88<n.x<-.46 and n.y<0: return 0 if f.center.z>.06 else 1
                if n.x<.08: return 1
                return 2 if n.x<.88 else 3
            camp_paint(e,ob,{'glint':'ffedc8','seafoam':'79bfb5','teal':'479093',
                             'edge':'255966','foot':'214956'},glaze)
        elif ob.name.startswith('Cap'):
            e.part(ob,2)
            if 'grip' not in e.materials: supply_paint(e,'grip','39787b')
            m.materials[0]=e.mat('grip')
        else:
            e.part(ob,2,True)
            camp_paint(e,ob,{'cap':'0b273a','lid':'276065','shine':'78bbb2'},
                       lambda f:2 if f.normal.z>.8 and f.center.x<-.145 else 1 if f.normal.z>.35 else 0)
    # A printed glint follows the leading corner of the red rim.
    supply_paint(e,'lid shine','fff0cc')
    local=tub @ Matrix.Translation((.10,-.053,0)) @ Matrix.Rotation(-.12,4,'Z')
    glint=[(-.117,-.06),(-.117,.059),(-.114,.071),(-.103,.079),(-.079,.08),(-.03,.075),
           (-.084,.071),(-.1,.064),(-.103,.05)]
    shine=e.loft('lid shine',[[(x,y,z) for x,y in glint] for z in (.172,.174)],'lid shine',4)
    shine.data.transform(local)
    # Warm grey face within the base's ivory border.
    panel=e.block('base inset',(0,0,0),(.202,.012,.092),'shade',3,.005)
    panel.data.transform(local @ Matrix.Translation((0,-.109,.066)) @ Matrix.Rotation(.105,4,'X'))
    return e.done('Sea-glass bottle and ivory storage tub with red snap lid',[1,2,3,4,5])


def hide_curve(points):
    """Periodic Catmull-Rom outline through the irregular scallops of a hide."""
    pts=[Vector(pair) for pair in points]
    for i,b in enumerate(pts):
        a,c,d=pts[i-1],pts[(i+1)%len(pts)],pts[(i+2)%len(pts)]
        for k in range(8):
            t=k/8
            yield .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)


def build_leather():
    e=MarketGoods('leather',78)
    for key,code in [('russet','a44926'),('tan','c76b33'),('crease','87341e'),
                     ('gold','df8b48'),('burnish','ffe6b7'),('edge','69301e')]:
        supply_paint(e,key,code)
    side=[(0,.466),(.09,.487),(.145,.464),(.202,.399),(.313,.369),(.405,.397),
          (.439,.382),(.47,.333),(.495,.287),(.45,.254),(.381,.213),(.331,.121),
          (.313,.009),(.331,-.134),(.399,-.25),(.494,-.333),(.448,-.386),
          (.411,-.445),(.322,-.408),(.236,-.402),(.136,-.465),(.079,-.48),(0,-.469)]
    contour=list(hide_curve(side+[(-x,y+.009*sin(14*x)) for x,y in reversed(side[1:-1])]))
    # Round the cut edge into a thicker shadow at the four flared corners.
    rings=[]
    for scale,z in [(.988,0),(1,.012),(.994,.025),(.978,.035)]:
        rings.append([(x*scale,y*scale,z+(.02 if z<.034 else 0)*max(0,abs(x)+abs(y)-.5))
                      for x,y in contour])
    ob=e.loft('tanned hide',rings,'russet',1)
    ob.data.materials.append(e.mat('edge'))
    ob.data.materials.append(e.mat('tan'))
    for f in ob.data.polygons:
        f.material_index=1 if f.normal.z<.2 else 2 if f.normal.z<.97 else 0
    # Sweeping highlights follow the direction in which the hide was stretched.
    def patch(tone,z,points):
        path=list(hide_curve(points))
        e.loft(tone,[[(x,y,h) for x,y in path] for h in (z-.001,z)],tone,1)
    patch('tan',.036,[(-.445,.304),(-.4,.376),(-.323,.35),(-.204,.384),(-.122,.46),
        (.006,.448),(.112,.461),(.194,.386),(.292,.351),(.406,.378),(.376,.339),
        (.207,.211),(.106,.063),(-.062,-.011),(-.18,-.098),(-.32,-.253),
        (-.434,-.327),(-.376,-.243),(-.314,-.112),(-.299,.026),(-.327,.164),(-.379,.242)])
    patch('burnish',.037,[(-.407,.288),(-.229,.329),(-.114,.431),(-.034,.422),
        (.028,.434),(-.036,.407),(-.105,.409),(-.197,.316)])
    patch('russet',.037,[(-.277,.105),(-.167,.194),(.04,.246),(.152,.298),
        (.057,.203),(-.034,.165),(-.164,.158)])
    patch('tan',.037,[(-.276,-.335),(-.14,-.247),(.072,-.25),(-.041,-.282),(-.17,-.288)])
    patch('crease',.036,[(.281,.146),(.276,-.054),(.316,-.205),(.416,-.337),
        (.334,-.29),(.222,-.163),(.216,-.035)])
    result=e.done('Single chestnut hide with stretched shoulders and burnished folds')
    # A single sheet has no neighbouring parts to define its outline.
    result['outline']['standard_weights']['outer']=12.5
    return result


def build_medicine():
    e=MarketGoods('medicine',10)
    for key,code in [('brown','72320f'),('syrup','994307'),('light','bc560e'),
                     ('gold','ffa935'),('lid','fff0cb'),('flute','b8a684'),
                     ('ivory','faedcf'),('under','d4b68b'),('red gel','ca4137'),
                     ('red shadow','88251d'),('reflection','ffae86'),('chalk','fff3d8')]:
        supply_paint(e,key,code)
    def turned(name,y,profile,tone,label):
        return e.loft(name,[[(r*cos(i*tau/80),y+r*sin(i*tau/80),z)
                        for i in range(80)] for z,r in profile],tone,label)
    jar=turned('amber medicine bottle',.1,[(0,.279),(.014,.31),(.038,.328),(.068,.334),
        (.356,.334),(.406,.327),(.449,.301),(.491,.247),(.515,.232),(.611,.232)],'syrup',1)
    def glaze(f):
        n=f.normal
        if f.center.z<.068: return 3
        if -.845<n.x<-.52 and n.y<0: return 1
        if n.x<-.51 or n.z>.45: return 2
        return 3 if n.x>.82 else 0
    camp_paint(e,jar,{'amber body':'974008','amber gleam':'ffa737',
                     'amber bevel':'c45a0c','dark side':'703009'},glaze)
    e.oval((-.01,-.224,.081),(.244,.045,.029),'light',1)
    e.ring('glass heel',(0,.10,.061),(0,0,1),.28,.336,.023,'brown',1)
    e.pin('tamper band',(0,.10,.593),.249,.038,'brown',1,n=64)
    turned('cap',.1,[(.58,.248),(.594,.257),(.608,.259),(.738,.259),
                     (.758,.253),(.769,.231)],'lid',2)
    e.ring('cap rim',(0,.10,.745),(0,0,1),.232,.261,.014,'flute',2)
    for i in range(32):
        a=tau*i/32
        e.pin('flute',(.259*cos(a),.10+.259*sin(a),.674),.009,.109,'flute',2,n=12)
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Translation((0,0,.129)) @ Matrix.Diagonal((1,1,.923,1)))
    # Rounded two-colour capsules, with independent near-side reflections.
    for side,angle,z in [(-1,.31,.108),(1,-.38,.158)]:
        prior=set(e.k.col.objects)
        def half(direction,paint,shadow,label):
            profile=[(direction*(.104+.111*sin(a)),.111*cos(a)) for a in
                     [0,.18,.37,.56,.76,.96,1.16,1.33,1.49,1.55]]
            shell=e.loft('capsule half',[[(x,r*cos(tau*j/40),r*sin(tau*j/40)) for j in range(40)]
                         for x,r in [(0,.111)]+profile],paint,label)
            shell.data.materials.append(e.mat(shadow))
            for f in shell.data.polygons: f.material_index=int(f.normal.z<-.28)
        half(-1,'red gel','red shadow',3 if side<0 else 5)
        half(1,'ivory','under',4 if side<0 else 6)
        e.pipe('gel shine',[(-.17,-.079,.049),(-.153,-.08,.063),
                             (-.115,-.08,.077),(-.019,-.08,.077)],.012,'reflection',3 if side<0 else 5)
        for ob in set(e.k.col.objects)-prior:
            ob.data.transform(Matrix.Diagonal((1,.95,.91,1)))
        e.layout(prior,(side*.217,-.322,z),-angle,'Y')
    prior=set(e.k.col.objects)
    tab=turned('scored tablet',0,[(-.055,.143),(-.045,.165),(-.033,.17),(.031,.17),
                                 (.05,.162),(.056,.149)],'chalk',7)
    tab.data.materials.append(e.mat('under'))
    for f in tab.data.polygons: f.material_index=int(f.normal.z<.4)
    e.block('score',(0,0,.056),(.296,.018,.006),'flute',7,.002)
    e.layout(prior,(0,0,0),.486,'X')
    e.layout(prior,(.03,-.613,.078),-.51,'Y')
    result=e.done('Amber medicine bottle, two red and cream capsules and a scored tablet',range(1,8))
    result['outline']['standard_weights'].update(outer=10.5,inner=5.8)
    result['stipple']['groups'][0]['labels']=[1,3,5]
    return result
