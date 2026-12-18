"""Masonry and roofing. The inventory illustrations and cargo share the same forms."""
from math import cos, sin, pi, tau
import random


def masonry_block(e, origin, label):
    """One casting with two open cores, a shared web and chamfered rims."""
    cargo = globals().get('RB_CARGO')
    x,y,z = origin
    xs = [-.39,-.31,-.065,.065,.31,.39]
    ys = [-.19,-.098,.098,.19]
    mesh = bpy.data.meshes.new('block')
    bm = bmesh.new()
    corners = {}
    def corner(i,j,k):
        key = (i,j,k)
        if key not in corners:
            corners[key] = bm.verts.new((x+xs[i],y+ys[j],z+.38*k))
        return corners[key]
    def solid(i,j):
        return 0<=i<5 and 0<=j<3 and not (j==1 and i in (1,3))
    for i in range(5):
        for j in range(3):
            if not solid(i,j):
                continue
            ring = [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            for k in (0,1):
                bm.faces.new([corner(a,b,k) for a,b in ring])
            for side,(dx,dy) in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
                if solid(i+dx,j+dy):
                    continue
                a,b = ring[side],ring[(side+1)%4]
                face = bm.faces.new([corner(*a,0),corner(*a,1),corner(*b,1),corner(*b,0)])
                if j+dy==1 and i+dx in (1,3):
                    face.material_index = 1
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    bmesh.ops.bevel(bm,geom=[edge for edge in bm.edges if edge.calc_face_angle()>.5],
                    offset=.009,segments=1 if cargo else 3,affect='EDGES')
    bm.to_mesh(mesh)
    bm.free()
    e.part(e.k.obj('hollow_block',mesh,e.mat('cast_concrete')),label,True)
    mesh.materials.append(e.mat('concrete_core'))
    # Small flecks across the exposed faces, kept off the bevel and open cells.
    rnd = random.Random(132+label)
    grit = bmesh.new()
    for face in mesh.polygons:
        if face.material_index or face.area<.009 or face.normal.z<-.5:
            continue
        verts = [mesh.vertices[n].co for n in face.vertices]
        lo = Vector(tuple(map(min,zip(*verts))))
        hi = Vector(tuple(map(max,zip(*verts))))
        axis = max(range(3),key=lambda n:abs(face.normal[n]))
        for _ in range(round(face.area*(110 if cargo else 365))):
            r = rnd.uniform(.0035,.012)
            pos = Vector([lo[n] if n==axis else rnd.uniform(lo[n]+r,hi[n]-r) for n in range(3)])
            u = face.normal.orthogonal().normalized()
            v = face.normal.cross(u)
            p = pos+face.normal*.0008
            points = [grit.verts.new(p+r*(u*cos(a)+v*.68*sin(a))*rnd.uniform(.68,1.23))
                      for a in [tau*i/5+rnd.random()*.3 for i in range(5)]]
            grit.faces.new(points).material_index = rnd.randrange(3)
    specks = bpy.data.meshes.new('aggregate')
    grit.to_mesh(specks)
    grit.free()
    e.part(e.k.obj('aggregate',specks,e.mat('cement_shade')),label)
    for tone in ('cement_powder','enamel_grey'):
        specks.materials.append(e.mat(tone))


def build_concrete_block():
    e = Preserve('concrete_block',-34,22)
    if globals().get('RB_CARGO'):
        masonry_block(e,(0,0,0),1)
        return e.finish('Hollow concrete masonry unit with two chamfered cores')
    for label,point in enumerate([(-.535,.575,0),(.273,.575,0),(-.128,.575,.38)],1):
        masonry_block(e,point,label)
    # A flared, rolled steel funnel with a short outlet over a wet pour.
    x,y = 1.377,.481
    funnel = e.lathe('funnel',x,y,[(.48,.11),(.485,.126),(.58,.126),(.61,.13),
            (.639,.148),(.93,.395),(.957,.406),(1.017,.406),(1.025,.39),
            (1.022,.366),(.96,.367),(.765,.2),(.759,.18)],'pan_steel',4)
    e.hosts.append(funnel.name)
    e.ring('rolled_lip',(x,y,1.01),(0,0,1),.362,.427,.042,'steel',5)
    e.lathe('collar',x,y,[(.477,.117),(.477,.144),(.489,.147),(.519,.147),
            (.528,.133),(.528,.112)],'cream',6)
    e.lathe('funnel_band',x,y,[(.79,.25),(.797,.297),(.867,.356),(.872,.317)],'cream',6)
    e.lathe('mix_inlet',x,y,[(.925,.2),(.939,.327),(.958,.358),(.967,.33),
            (.968,.27),(.953,.173),(.917,.068)],'cement_powder',7)
    rnd = random.Random(211)
    rings = []
    for z,w in [(.001,.487),(.036,.397),(.09,.298),(.132,.18),(.165,.123),
                (.251,.089),(.347,.094),(.441,.099),(.51,.107)]:
        rings.append([(x+cos(a)*w*rnd.uniform(.79,1.2),y+sin(a)*w*rnd.uniform(.81,1.21),z)
                      for a in [tau*i/32 for i in range(32)]])
    pour = e.soft_loft('wet_mix',rings,'glass_clear',8,1)
    e.hosts.append(pour.name)
    for f in list(pour.data.polygons)[::6]:
        if f.center.z>.018 and (f.normal.y<-.19 or f.normal.z>.4):
            r = rnd.uniform(.004,.013)
            e.oval('gravel',f.center,(r*1.3,r,r),'cement_shade',8)
    info = e.finish('Three hollow concrete blocks with concrete pouring from a steel funnel')
    info['stipple']['groups'][0]['labels'] = [4]
    return info


def build_masonry_pallet():
    """Open four-way timber pallet, 840 mm square, with a 112 mm deck."""
    e = Machine('masonry_pallet',-34,22)
    for x in (-.362,0,.362):
        e.block('runner',(x,0,.009),(.116,.84,.018),'jute',1,.002,True)
        for y in (-.36,0,.36):
            e.block('foot',(x,y,.047),(.113,.117,.058),'jute',2,.003)
    for y in (-.36,0,.36):
        e.block('crosspiece',(0,y,.085),(.84,.12,.018),'jute',1,.002)
    for i in range(7):
        e.block('plank',((i-3)*.121,0,.103),(.114,.84,.018),'jute_light' if i%3 else 'jute',2,.002)
    return e.finish('Seven deck boards on timber skids')


def roof_piece(e, slate, x, y, z, label, detail=True):
    """A tapered split shingle or a chipped slate, with grain on the exposed face."""
    rnd = random.Random(200+label)
    cargo = globals().get('RB_CARGO')
    w = .094
    d = .155
    bevel = .004 if slate else .002
    def point(u,v,h):
        # The two roof samples recede slightly at the ridge in the illustration.
        scale = 1 if cargo else 1-(y+v)*.32
        centre = 0 if cargo else (.346 if slate else -.346)
        return (centre+(x-centre+u)*scale,y+v,z+h)
    outline = [(-w+bevel,-d),(-.03,-d+.002),(.04,-d+.0007),(w-bevel,-d),
               (w,-d+bevel),(w,d-.013),(w-.011,d),(-w+.011,d),(-w,d-.013),(-w,-d+bevel)]
    height = .017 if cargo else .028
    rings = [[point(u*k,v*k,h) for u,v in outline]
             for k,h in [(.978,0),(1,.002),(1,height-.004),(.96,height)]]
    body = e.loft('slate' if slate else 'shingle',rings,'roof_slate' if slate else 'cedar',label)
    e.hosts.append(body.name)
    if not cargo:
        body.data.materials.append(e.mat('steel_dark' if slate else 'jute'))
        body.data.materials.append(e.mat('cap_steel' if slate else 'grain_husk'))
        for face in body.data.polygons:
            if face.normal.z<.01:
                face.material_index = 1
            elif face.normal.z<.99:
                face.material_index = 2
        if slate:
            # Glints on the raised arris and the broken leading edge.
            for path in [[(-.084,.113),(-.066,.143),(-.059,.143),(-.084,.103)],
                         [(-.087,-.145),(-.033,-.138),(.021,-.144),(.082,-.141),
                          (.079,-.145),(.023,-.148),(-.031,-.142)]]:
                e.loft('arris',[[point(u,v,height+h) for u,v in path]
                                for h in [.0007,.001]],'steel',label)
        if y>0:
            e.loft('overlap',[[point(u,v,h) for u,v in
                       [(-.09,-.17),(.09,-.17),(.09,-.15),(-.09,-.15)]]
                       for h in [-.002,.0005]],'denim_dark' if slate else 'residue_brown',label)
    if not detail:
        return
    # Taper the facets at either end. Keep the cleft edges on the slate
    # diagonal, and the sapwood streaks along the length of the shingle.
    verts, faces, tones = [], [], []
    n = 7 if slate else 17
    steps = 7 if cargo else 18
    for line in range(n):
        if slate:
            offset = (line-3)*.066+rnd.uniform(-.016,.016)
            a,b = max(-.084,(-.144-offset)/.99),min(.084,(.144-offset)/.99)
        else:
            offset = (line-8)*.0095+rnd.uniform(-.003,.003)
            a,b = -.144+rnd.random()**4*.12,.144-rnd.random()**5*.1
        if b<=a:
            continue
        phase = rnd.uniform(0,tau)
        width = rnd.uniform(.002,.008) if slate else rnd.uniform(.0011,.0037)
        for j in range(steps+1):
            t = j/steps
            s = a+(b-a)*t
            r = width*(.1+sin(t*pi)**.55)*rnd.uniform(.7,1.15)
            u = offset+s*.99+.004*sin(11*t+phase)+rnd.uniform(-.003,.003) if slate else offset+.004*sin(t*7+phase)+.006*sin(t*4)
            k = len(verts)
            for delta in (-r,r):
                px,py = (s,u+delta) if slate else (u-delta,s)
                verts.append(point(px,py,height+.00045))
            if j:
                faces.append((k-2,k,k+1,k-1))
                tones.append(line%2)
    mesh = bpy.data.meshes.new('grain')
    mesh.from_pydata(verts,[],faces)
    e.part(e.k.obj('cleft' if slate else 'grain',mesh,e.mat('slate_cleft' if slate else 'cedar_grain')),label)
    mesh.materials.append(e.mat('slate_edge' if slate else 'grain_husk'))
    for f,tone in zip(mesh.polygons,tones):
        f.material_index = tone


def roof_bundle(e, slate):
    # Two stacks held together with a pair of steel bands around the short axis.
    for layer in range(6):
        for side in (-1,1):
            roof_piece(e,slate,side*.096,0,.017*layer,2*layer+(1 if side<0 else 2),layer==5)
    for y in (-.094,.094):
        for z in (-.001,.103):
            e.block('band',(0,y,z),(.384,.019,.002),'steel' if slate else 'steel_dark',13)
        for x in (-.191,.191):
            e.block('band_return',(x,y,.051),(.002,.019,.104),'steel' if slate else 'steel_dark',13)
        e.block('clasp',(.047,y,.105),(.032,.022,.003),'alloy_dark',14)
    return e.finish('Banded stacks of split slate' if slate else 'Banded stacks of cedar shingles')


def build_roof_shingles():
    return roof_bundle(Machine('roof_shingles',0,57),False)


def roof_gutter(e, centre):
    """Half-round channel below the drip edge with rolled lips, straps and a drop outlet."""
    y,z = -.315,-.02
    def arc(x,r):
        return [(x,y+r*cos(pi*i/16),z-r*sin(pi*i/16)) for i in range(17)]
    def channel(x,width,outer,inner,tone,name,label):
        e.loft(name,[arc(a,outer)+arc(a,inner)[::-1] for a in (x-width/2,x+width/2)],tone,label)
    channel(centre,.65,.055,.048,'pan_steel','gutter',13)
    for sign in (-1,1):
        e.pin('rolled_edge',(centre,y+sign*.051,z),.005,.66,'steel',13,'X')
        x = centre+sign*.325
        e.loft('stop_end',[arc(a,.057) for a in (x-.004,x+.004)],'cap_steel',13)
        channel(centre+sign*.183,.021,.061,.054,'steel','bracket',14)
        e.block('clip',(centre+sign*.183,y-.052,z),(.022,.017,.015),'steel',14,.002)
    x = centre+.26
    e.pin('outlet',(x,y,z-.076),.029,.058,'pan_steel',15,'Z')
    e.pin('drain',(x,y,z-.043),.024,.011,'denim_dark',13,'Z')
    e.pin('socket',(x,y,z-.066),.033,.019,'steel',15,'Z')


def build_roof_tiles():
    e = Machine('roof_tiles',-12,39)
    if globals().get('RB_CARGO'):
        return roof_bundle(e,True)
    for slate in (False,True):
        for row in range(2):
            for col in range(3):
                x = (.346 if slate else -.346)+(col-1)*.196
                roof_piece(e,slate,x,(row-.5)*.244,row*.028,1+col+3*row+6*slate)
    # Pitch the roof about the eaves, leaving the drainage channels level.
    pitch = Matrix.Translation((0,-.277,0)) @ Matrix.Rotation(math.radians(13),4,'X') @ Matrix.Translation((0,.277,0))
    for ob in e.k.col.objects:
        ob.data.transform(pitch)
    for centre in (-.346,.346):
        roof_gutter(e,centre)
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Translation((0,0,.125)))
    info = e.finish('Pitched cedar and slate roofs with half-round metal gutters')
    info['stipple']['groups'][0]['labels'] = []
    return info
