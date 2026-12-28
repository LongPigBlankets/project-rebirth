"""A2 storage. Reuse the cargo tank and the actual castings from the good icon scenes."""
from oil_services import *
from collections import Counter
from functools import lru_cache

palette.update(rackBlue='17497D',rackOrange='D16522',platinum='D9D7CD',vanadium='626656',
               pallor='F2E6D0',bronzed='92815D',cuZn='C46438',zBead='C99447')
metals.update(('rackBlue','rackOrange','platinum','vanadium','bronzed','cuZn'))
KIT=ROOT/'art_source/goods_icons/kit'
TANK='catalyst_ziegler_natta'
TANK_WIDTH=7.28
TANK_X=(6.82,14.56)
TY=-26.85
GROUND=.11
SHELVES=(-20.18,-14.43)
LEVELS=5
PITCH=1.94
# Each bank has four pallet positions per level, from the ground up.
LOADS=(
    (('iron','cu_zn','fischer_tropsch','cans'),
     ('vanadium','iron','cans','platinum'),
     ('platinum','fischer_tropsch','co_mo','cans'),
     ('cu_zn','vanadium','zeolite','iron'),
     ('platinum','vanadium','alumina','cans')),
    (('cu_zn','iron','vanadium','fischer_tropsch'),
     ('iron','platinum','cans','cu_zn'),
     ('cans','fischer_tropsch','iron','platinum'),
     ('vanadium','cu_zn','platinum','co_mo'),
     ('cans','platinum','cu_zn','vanadium')))

def can(m,x,y,z,r,h,k):
    m.cyl(x,y,z,r,h,k,32)
    for u in (.024,.3*h,.68*h,h-.025):m.cyl(x,y,z+u-.017,r+.018,.034,'galv',32)
    m.cyl(x,y,z+h,.94*r,.015,'brushed',32)
    m.cyl(x+r*.63,y,z+h+.015,r*.12,.032,'gun',10)
    m.box(x,y-r-.002,z+.38*h,r*.89,.013,h*.215,'ivory')
    m.box(x,y-r-.01,z+.43*h,r*.48,.005,h*.06,'rackBlue')

@lru_cache(None)
def template(good,name,basis):
    # The original icon meshes encode the viewing angle in their vertices.
    # Undo that shear so the palletised samples sit square on the deck.
    path=KIT/good/(good+'.blend')
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        assert name in src.objects,(good,name)
        dst.objects=[name]
    ob=dst.objects[0]
    transform=Matrix(basis).transposed().inverted()
    pts=[transform@v.co for v in ob.data.vertices]
    lo=Vector(map(min,zip(*pts)));hi=Vector(map(max,zip(*pts)))
    pts=[tuple((p[i]-lo[i])/(hi[i]-lo[i])-(.5 if i<2 else 0) for i in range(3)) for p in pts]
    faces=[(tuple(f.vertices),f.material_index) for f in ob.data.polygons]
    bpy.data.objects.remove(ob,do_unlink=True)
    return pts,faces

IDENTITY=((1,0,0),(0,1,0),(0,0,1))
def lot(m,family,x,y,z):
    good='catalyst_'+family
    title='Goods / '+good
    m.group(title)
    def sample(u,v,b,w,d,h,k,name='cast sample',basis=IDENTITY):
        verts,faces=template(good,name,basis)
        start=len(m.m.vertices)
        m.m.vertices.extend((x+u+a*w,y+v+j*d,z+b+t*h) for a,j,t in verts)
        for f,i in faces:m.m.face(tuple(start+j for j in f),k if isinstance(k,str) else k[i%len(k)])
        m.stock[good]+=1
    if family=='platinum':
        for i in range(5):
            sample(.025*(i%2),0,i*.215,2.38,1.41,.21,('brushed','steel','platinum'),
                   'cast sample.002',((.816,0,0),(0,.378,.086),(0,0,.088)))
    elif family=='vanadium':
        for i in range(3):
            for j in SIDES:
                for l in range(2):
                    sample((i-1)*.78,j*.37,l*.606,.745,.7,.606,
                           ('gun','vanadium','bronzed'),'vanadium cube',((.292,0,-.091),(.222,.417,.203),(.017*sin(-1),0,.303)))
    elif family in ('iron','cu_zn','fischer_tropsch'):
        u,v={'iron':((.366,0,-.116),(.732,.74,.228)),
             'cu_zn':((1.069,0,0),(.331,.647,.205)),
             'fischer_tropsch':((.46,0,-.132),(.69,.73,.22))}[family]
        colors={'iron':['iron','gun','steel'],'cu_zn':['cuZn','silver']*2,
                'fischer_tropsch':['oxide','linerBlue','brushed']}[family]
        for i,k in enumerate(colors):
            for s in SIDES:
                sample(s*.61,0,i*1.1/len(colors),1.17,1.42,1.1/len(colors),k,basis=(u,v,(0,0,1)))
    elif family=='co_mo':
        for i in range(5):
            for j in range(3):
                sample((i-2)*.46,0,j*.421,.448,1.35,.421,('peacock' if (i+j)%3 else 'iron'),'trilobe',
                       ((1,0,0),(.355,.42,.138),(0,0,1)))
    elif family=='alumina':
        for i in range(6):
            for j in range(4):
                for t in range(3):
                    sample((i-2.5)*.378,(j-1.5)*.36,t*.364,.378,.36,.364,'pallor','oval')
    elif family=='zeolite':
        for s in SIDES:
            sample(.601*s,0,0,1.16,1.16,.78,'zBead','beads')
            sample(.601*s,0,.68,1.14,1.14,.32,('zBead','brass'),'granules')
    if family in ('alumina','co_mo','zeolite'):
        for s in SIDES:
            m.group('Window glass')
            for corners in (((-1.22,s*.77),(1.22,s*.77)),((s*1.22,-.77),(s*1.22,.77))):
                start=len(m.m.vertices)
                for b in (0,1.32):
                    m.m.vertices.extend((x+u,y+v,z+b) for u,v in corners)
                m.m.face((start,start+1,start+3,start+2),'clear')
            m.group('Storage / bin surrounds')
            for t in SIDES:m.box(x+s*1.22,y+t*.77,z,.061,.061,1.32,'steel')
        m.group('Window glass')
        m.box(x,y,z+1.32,2.5,1.59,.017,'clear')
        m.group('Storage / bin surrounds')
        for s in SIDES:
            m.box(x,y+s*.764,z+1.32,2.5,.067,.048,'silver')
            m.box(x+s*1.217,y,z+1.32,.067,1.59,.048,'silver')
        m.box(x,y,z,2.49,1.59,.031,'steel')

def rack_bank(m,y,rows):
    assert len(rows)==LEVELS and all(len(row)==4 for row in rows)
    for i in range(5):
        x=4.44+3.26*i
        m.group('Storage / rack frames')
        for s in SIDES:
            m.box(x,y+s*.943,.11,.32,.37,.1,'iron')
            m.box(x,y+s*.943,.21,.165,.148,.37+LEVELS*PITCH,'rackBlue')
            for j in range(int(LEVELS*PITCH/.155)):m.box(x,y+s*1.02,.38+j*.155,.035,.01,.065,'graphite')
            for j in range(LEVELS):
                m.beam((x+s*.037,y-s*.93,.44+j*PITCH),(x+s*.037,y+s*.93,2.34+j*PITCH),.059,.064,'rackBlue')
        for j in range(LEVELS+1):m.box(x,y,.4+PITCH*j,.134,1.89,.103,'rackBlue')
        if i in (0,4):
            # Protect the end posts without obstructing the working aisle.
            u=x+(-.31 if i==0 else .31)
            for v in (y-.93,y+.93):
                m.box(u,v,.11,.35,.35,.105,'gun')
                m.cyl(u,v,.215,.116,1.05,'yellow')
                m.cyl(u,v,.91,.12,.116,'black')
                m.oval(u,v,1.265,.116,.116,.04,'yellow')
    for j,row in enumerate(rows):
        for i,kind in enumerate(row):
            x=6.07+3.26*i
            z=.5+PITCH*j
            m.group('Storage / pallet beams')
            for s in SIDES:
                m.box(x,y+s*.943,z-.19,3.16,.132,.19,'rackOrange')
                m.box(x,y+s*.943,z-.19,3.16,.15,.029,'ochre')
            m.box(x,y,z-.09,2.96,1.79,.09,'steel')
            for k in (-1,0,1):m.box(x+k*1.1,y,z,.149,1.71,.134,'oak')
            for k in range(9):m.box(x,y+(k-4)*.192,z+.134,2.72,.177,.045,m.vary('board'))
            m.box(x,y-1.023,z-.22,.52,.028,.27,'white')
            for a,b in [((-.089,.048),(0,.202)),((0,.202),(.089,.048)),((.089,.048),(-.089,.048))]:
                m.beam((x+a[0],y-1.046,z-.22+a[1]),(x+b[0],y-1.046,z-.22+b[1]),.025,.023,'navy')
            if kind=='cans':
                for n in range(3):
                    for s in SIDES:
                        can(m,x+(n-1)*.86,y+s*.42,z+.179,.389,1.18,('enamel','railred','yellow','brushed')[(j+n+s)%4])
            else:lot(m,kind,x,y,z+.179)

def storage(m):
    m.stock=Counter()
    m.group('Storage / apron')
    for x in (2.87,18.57):
        m.box(x,-20.6,.112,.094,17.8,.009,'yellow')
    for y in (-29.46,-11.74,-24.51,-21.58,-18.78,-15.83):
        m.box(10.72,y,.112,15.79,.1,.01,'yellow')
    for y,rows in zip(SHELVES,LOADS,strict=True):
        rack_bank(m,y,rows)
    # The original ISO frames sit on the paving, nose to tail. All hardware
    # follows the same origin as the associated cargo mesh.
    for x in TANK_X:
        m.group('Storage / tie bands and tank access')
        for u in (-2.51,2.91):
            m.rod((x+u-.082,TY,GROUND+2.256),(x+u+.082,TY,GROUND+2.256),1.904,'brushed',64)
            for s in SIDES:m.box(x+u,TY+s*1.15,GROUND+.13,.22,.42,.82,'rackBlue')
        ladder(m,x-1.77,TY-2.187,GROUND,GROUND+4.39)
        for s in SIDES:
            for h in (.27,4.12):m.box(x-1.77+s*.28,TY-2.04,GROUND+h,.066,.38,.055,'steel')
        m.cyl(x,TY,GROUND+4.1,.314,.39,'yellow',36)
        collar(m,x,TY,GROUND+4.5,.382,'yellow')
        m.cyl(x,TY,GROUND+4.55,.32,.067,'yellow',36)

def tank_pair(m):
    import factory_stock
    path=factory_stock.PROPS/('loose_'+TANK+'.glb')
    bpy.ops.import_scene.gltf(filepath=str(path))
    proto,=bpy.context.selected_objects
    mesh=proto.data
    assert mesh.color_attributes.active_color
    w,d,h=proto.dimensions
    assert w>d and abs(min(p[2] for p in proto.bound_box))<.001
    f=TANK_WIDTH/w
    mat=bpy.data.materials.new('Ziegler Natta / original cargo colours')
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    col=mat.node_tree.nodes.new('ShaderNodeVertexColor')
    col.layer_name=mesh.color_attributes.active_color.name
    hues=mat.node_tree.nodes.new('ShaderNodeHueSaturation')
    hues.inputs['Saturation'].default_value=1.21
    mat.node_tree.links.new(col.outputs['Color'],hues.inputs['Color'])
    mat.node_tree.links.new(hues.outputs['Color'],bs.inputs['Base Color'])
    bs.inputs['Metallic'].default_value=.27
    bs.inputs['Roughness'].default_value=.34
    mesh.materials.clear()
    mesh.materials.append(mat)
    for i,x in enumerate(TANK_X):
        ob=proto if not i else proto.copy()
        if i:bpy.context.collection.objects.link(ob)
        ob.name='Goods / ISO tank '+str(i+1)
        ob.scale=(f,)*3
        ob.location=(x,TY,GROUND)
        ob['catalog_good']=TANK
        ob['assembly']=ob.name
        ob['source_asset']=str(path.relative_to(ROOT))
    for k in m.stock:
        ob=bpy.data.objects['Goods / '+k]
        ob['source_asset']=str((KIT/k/(k+'.blend')).relative_to(ROOT))
        ob['sample_count']=m.stock[k]
        # Keep the supplied bevels on these castings.
        ob.modifiers.clear()
    m.stock[TANK]=len(TANK_X)
    assert len(m.stock)==9
    return 2*len(mesh.loop_triangles)
