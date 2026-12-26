"""800 kV yard for the TL5 plant. +Y faces the line, X follows the crossarm."""
from yard import *

BANKS=(-11.38,-3.,5.38)
BANK_Y=49.88
CX,Y=-3.,58.59
BUS_X=(-15.95,-7.19,1.19,9.95)
# Low bus nearest the tower. Successive higher phases step away from the tower.
BUSES=((56.88,11.64),(55.63,14.04),(54.38,16.44))
palette.update(grid_glass='77B5B3',grid_edge='368082',grid_red='933028')


def transformers(m):
    """Instance the installed asset's near mesh and use its actual terminal markers."""
    scene=bpy.context.scene
    before=set(scene.objects)
    path='assets/buildings/reviewed/transformer_g2.glb'
    bpy.ops.import_scene.gltf(filepath=str(ROOT/path))
    imported={o.name:o for o in scene.objects if o not in before}
    source=imported['transformer_g2_near']
    mesh=source.data
    points={k:[imported['Terminal_%s_%d'%(k,i)].matrix_world.translation.copy()
               for i in (3,2,1)] for k in ('input','output')}
    # Turn the high bushings north. Keep just one copy of the geometry in the file.
    m.extra=[]
    for x in BANKS:
        ob=bpy.data.objects.new('Grid transformer %g'%x,mesh)
        scene.collection.objects.link(ob)
        placement=Matrix.Translation((x,BANK_Y,.11))@Matrix.Rotation(pi,4,'Z')
        ob.matrix_world=placement
        ob['assembly']=ob.name
        ob['source_asset']=path
        m.extra.append(ob)
        m.group('Transformer feeds')
        for p in points['input']:
            u,v,h=placement@p
            m.roundpipe([(u,v,h-.06),(u,v,h+.62),(u,45.27,h+.62),
                         (u,45.27,.134)],.077,'graphite',.46)
            m.cyl(u,45.27,.142,.168,.36,'gun')
            m.cyl(u,45.27,.5,.115,.59,'oxidegrey')
        m.group('Grid takeoff')
        for p,(by,bh) in zip(points['output'],BUSES):
            u,v,h=placement@p
            m.cyl(u,v,h-.068,.119,.31,'steel')
            m.roundpipe([(u,v,h+.08),(u,v,h+.63),(u,by-.22,bh-.62),
                         (u,by,bh)],.085,'inox',.34)
            m.rod((u-.16,by,bh),(u+.16,by,bh),.165,'gun')
        fans(m,x)
    for obj in imported.values():bpy.data.objects.remove(obj,do_unlink=True)


def fans(m,x):
    m.group('Transformer fan banks %g'%x)
    for s in SIDES:
        u=x+s*3.54
        for v in (BANK_Y-1.07,BANK_Y+.52):
            for h in (1.62,3.05):
                m.rod((u-s*.052,v,h),(u+s*.14,v,h),.686,'grid_red',32)
                m.rod((u+s*.128,v,h),(u+s*.155,v,h),.63,'black',32)
                m.ring(u+s*.201,v,h,.652,.056,'steel','X',28)
                for j in range(8):
                    a=tau*j/8
                    m.rot(u+s*.198,v+.368*cos(a),h+.368*sin(a),.05,.45,.166,
                          'caststeel',(a+.27,0,0))
                m.rod((u+s*.14,v,h),(u+s*.295,v,h),.167,'silver',18)
                for r in (.33,.53):m.ring(u+s*.274,v,h,r,.018,'gun','X',20)
                for a in (.786,2.356):
                    m.rod((u+s*.275,v-.49*cos(a),h-.49*sin(a)),
                          (u+s*.275,v+.49*cos(a),h+.49*sin(a)),.025,'gun',8)


def buses(m):
    # Open stands between the transformer bays keep the bank faces accessible.
    m.group('Bus gantry')
    for u in BUS_X:
        m.box(u,55.72,.111,1.03,3.37,.46,'concrete',.08)
        for s in SIDES:
            v=55.63+s*1.25
            m.box(u,v,.565,.74,.74,.14,'gun')
            m.cyl(u,v,.7,.227,8.09,'steel',12,.173)
            for j in range(4):
                m.beam((u,v,.71+2*j),(u,55.63-s*1.25,2.71+2*j),.114,.114,'gun')
        m.box(u,55.63,8.69,.52,3.23,.36,'gun')
        for v,h in BUSES:
            m.cyl(u,v,9.047,.18,h-11.46,'steel')
            m.cyl(u,v,h-2.45,.287,.21,'gun')
            m.cyl(u,v,h-2.27,.153,2.25,'porcelain',16)
            for j in range(12):
                m.cyl(u,v,h-2.2+j*.166,.29,.099,'porcelain',16,.164)
            m.cyl(u,v,h-.2,.232,.27,'steel')
    m.group('Grid takeoff')
    for v,h in BUSES:
        m.rod((BUS_X[0]-.18,v,h),(BUS_X[-1]+.18,v,h),.117,'caststeel',16)


def girder(m,a,b,w=.153,k='steel'):
    m.beam(a,b,w,w,k)


def lattice_leg(m,s):
    foot=CX+s*9.4
    m.box(foot,Y,.106,3.17,2.708,.725,'concrete',.18)
    m.box(foot,Y,.83,2.786,2.39,.21,'gun',.112)
    # The two legs rake inwards to the truss, then splay to carry the shield wires.
    rings=[]
    for j in range(17):
        t=j/16
        rings.append((foot-s*2.97*t,1+35*t,1.145-.46*t,.998-.324*t))
    rings.extend([(CX+s*6.43,38.6,.685,.674),(CX+s*6.82,40.91,.61,.602),
                  (CX+s*7.21,43.18,.538,.53),(CX+s*7.63,45.4,.461,.449),
                  (CX+s*8.07,47.38,.384,.368)])
    for i,(x,z,w,d) in enumerate(rings):
        corners=[(x+a*w,Y+b*d,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        for j,pt in enumerate(corners):
            nxt=(j+1)%4
            girder(m,pt,corners[nxt],.156,'gun')
            if not i:
                m.box(pt[0],pt[1],1.009,.47,.344,.135,'steel')
                continue
            girder(m,prev[j],pt,.248 if i<=17 else .172,'gun')
            girder(m,prev[j],corners[nxt],.148)
            if i<6 or j%2==0:girder(m,prev[nxt],pt,.127)
            if i%4==0:m.box(pt[0],pt[1],z-.19,.32,.32,.38,'caststeel')
        prev=corners
    end=x+2.76*s
    for t in SIDES:
        v=Y+t*d
        a,b,c=(x,v,z),(end,v,z),(end-.66*s,v,z-1.29)
        for p,q in [(a,b),(b,c),(c,a),(c,(x-.44*s,v,z-1.98))]:girder(m,p,q,.166,'gun')
    girder(m,(end,Y-d,z),(end,Y+d,z),.23)
    m.cyl(end,Y,z,.172,.41,'silver')
    m.cyl(end,Y,47.79,.172,.21,'red')
    m.box(x,Y,z,.893,.868,.159,'gun')
    m.cyl(x,Y,z+.15,.182,.28,'railred')


def tower(m):
    m.group('H pylon / steel and footings')
    for s in SIDES:lattice_leg(m,s)
    for j in range(17):
        x=CX-16+j*2
        for t in SIDES:
            v=Y+t*.75
            girder(m,(x,v,36),(x,v,38.6),.16,'gun')
            h=36 if t==-1 else 38.6
            girder(m,(x,Y-.75,h),(x,Y+.75,h),.176,'gun')
            if j==16:continue
            girder(m,(x,Y-.75,h),(x+2,Y+.75,h),.117)
            for a in (36,38.6):
                girder(m,(x,v,a),(x+2,v,a),.243,'gun')
                girder(m,(x,v,a),(x+2,v,74.6-a),.148)
    for s in SIDES:
        for t in SIDES:
            v=Y+t*.69
            for k in (-1,1):
                girder(m,(CX+s*6.66,v,33.81),(CX+s*6.43+k*2.58,v,36),.237,'gun')
        # Maintenance ladder and landing at the truss.
        x=CX+s*6.43
        m.box(x,Y,38.71,2.626,1.778,.109,'galv')
        for t in SIDES:
            for j in range(4):m.cyl(x-1.235+j*.824,Y+t*.829,38.804,.036,1.113,'hazard',8)
            for h in (39.37,39.91):girder(m,(x-1.24,Y+t*.829,h),(x+1.24,Y+t*.829,h),.065,'hazard')
        a,b=-.32,.32
        for d in (a,b):
            girder(m,(CX+s*9.4+d,Y-1.16,1.03),(x+d,Y-.965,36),.071,'galv')
            girder(m,(x+d,Y-.965,36),(x+d,Y-.965,38.74),.071,'galv')
        for j in range(104):
            t=j/104
            z=1.19+t*37.71
            t=min(1,(z-1)/35)
            u=CX+s*(9.4-2.97*t)
            girder(m,(u+a,Y-1.16+.195*t,z),(u+b,Y-1.16+.195*t,z),.047,'steel')
        for j in range(0,17,2):
            t=j/16
            u=CX+s*(9.4-2.97*t)
            v=Y-1.16+.195*t
            girder(m,(u-1.145+.46*t,Y-.998+.324*t,1+35*t),
                   (u+1.145-.46*t,Y-.998+.324*t,1+35*t),.128,'gun')
            for d in (a,b):girder(m,(u+d,v,1+35*t),(u+d,Y-.998+.324*t,1+35*t),.089,'steel')


def suspension(m,x):
    # Paired strings converge on a single yoke per phase.
    for s in SIDES:
        top=Vector((x+s*3.24,Y,35.98))
        bottom=Vector((x+s*.47,Y,28.37))
        m.box(top.x,Y,35.68,.64,1.55,.33,'gun')
        m.rod(top,bottom,.127,'steel',12)
        direction=(top-bottom).normalized()
        for j in range(29):
            c=bottom.lerp(top,.089+.0288*j)
            m.rod(c,c+.112*direction,.376,'grid_glass',16,.193)
            m.rod(c-.044*direction,c,.375,'grid_edge',16)
        for f in (.02,.96):
            c=bottom.lerp(top,f)
            m.rod(c,c+.27*direction,.195,'inox',12)
    m.box(x,Y,28.08,1.69,.474,.336,'caststeel',.07)
    m.cyl(x,Y,27.41,.232,.73,'gun')
    for h,r in [(28.96,1.115),(28.46,.986)]:
        m.ring(x,Y,h,r,.089,'machined','Z',36)
        for s in SIDES:m.rod((x,Y,28.26),(x,Y+s*r,h),.059,'steel')
    m.rod((x,Y-.59,27.42),(x,Y+.532,27.42),.254,'steel')
    m.ring(x,Y+.502,27.42,.736,.084,'inox','Y',28)
    for i in range(6):
        a=tau*i/6
        m.rod((x,Y+.502,27.42),(x+.736*cos(a),Y+.502,27.42+.736*sin(a)),.075,'steel')


def bundle(m,x,v,h,centre):
    # Six separated conductors rise from each phase bus. The middle bundle also
    # serves the original cable socket at 20.5 m. Hexagonal spacer frames resist twist.
    m.cyl(x,v,h-.15,.179,.535,'gun')
    m.cyl(x,v,h+.322,.553,.128,'steel')
    def point(i,z,r):
        a=tau*i/6
        t=(z-h-.39)/(27.42-h-.39)
        # Bow the jumpers towards the rack, leaving the edge clear for the cable.
        return (x+r*cos(a),v+(Y-v)*t-.83*sin(pi*t)+r*sin(a),z)
    for i in range(6):
        pts=[point(i,h+.39+(27.42-h-.39)*j/16,.5+.249*sin(pi*j/16)) for j in range(17)]
        m.tube(pts,.074,'graphite',10)
        u,w,z=pts[-1]
        m.rod((u,w,z),(x,w,z),.079,'inox')
        for j in (4,8,12):
            height=pts[j][2]
            a,b=pts[j],point(i+1,height,.5+.249*sin(pi*j/16))
            m.rod(a,b,.057,'silver',8)
            m.cyl(a[0],a[1],height-.115,.122,.23,'gun',10)
        if centre:
            hub=point(0,20.5,0)
            m.rod(hub,point(i,20.5,.749),.083,'steel')
    if centre:
        m.rod(hub,(x,59.907,20.5),.21,'inox',24)
        m.rod((x,Y+.557,20.5),(x,Y+.996,20.5),.422,'gun',24)


def grid(m):
    transformers(m)
    buses(m)
    tower(m)
    for i,(v,h) in enumerate(BUSES):
        x=CX+(i-1)*12.46
        m.group('V insulators / phase %d'%(i+1))
        suspension(m,x)
        m.group('Six conductor bundle / phase %d'%(i+1))
        bundle(m,x,v,h,i==1)
