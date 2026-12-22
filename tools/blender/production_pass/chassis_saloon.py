"""Make the detailed icon shell from the installed Car's editable meshes."""
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import pi, sin, cos

def shell(m,model_path,red,ink,iron,zinc,tin,cream,salmon):
    m.group('Saloon')
    # Append copies, including the two original live arch cutters. Keep the
    # curved nose, lighting recesses, shoulder and short rear deck unaltered.
    trim={'grille':ink,'lower_intake':ink,'lower_slat_0':iron}
    for j in range(3):trim['grille_bar_'+str(j)]=zinc
    for s in ('-1','1'):
        trim['arch_catchlight_'+s]=cream
        trim['headlamp_housing_'+s]=ink
        trim['lower_corner_'+s]=ink
    body_name='passat_new_continuous_body'
    with bpy.data.libraries.load(str(model_path),link=False) as (available,parts):
        parts.objects=[body_name,*trim]
    body=parts.objects[0]
    cutters=[mod.object for mod in body.modifiers]
    assert len(cutters)==2
    for obj in [body,*cutters]:bpy.context.collection.objects.link(obj)
    def append(mesh,tone):
        start=len(m.m.vertices)
        m.m.vertices.extend(tuple(v.co) for v in mesh.vertices)
        for f in mesh.polygons:
            m.m.face(tuple(start+i for i in f.vertices),tone)
    for obj,k in zip(parts.objects[1:],trim.values()):append(obj.data,k)
    # Follow the original skin for the poster highlights before removing panels.
    bpy.context.view_layer.update()
    skin=BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get())
    def stroke(points,tone=cream,r=.022,top=False):
        strip=[]
        for a,b in zip(points,points[1:]):
            steps=max(2,int((Vector(a)-Vector(b)).length/.037))
            for i in range(steps):
                u,v=Vector(a).lerp(Vector(b),i/steps)
                start,axis=((u,v,3),(0,0,-1)) if top else ((3,u,v),(-1,0,0))
                hit,normal,_,_=skin.ray_cast(Vector(start),Vector(axis))
                if hit is not None:strip.append(hit+normal*.009)
        if len(strip)>1:m.tube(strip,r,tone,8)
    # Pierce the skin rather than drawing dark door panels. A second material
    # tags cut faces so we can discard caps and see the floor and bulkheads.
    def punch(name,outline,side=False):
        vs=[(u,a,b) if side else (a,b,u) for u in ((-2,2) if side else (.718,2.5)) for a,b in outline]
        n=len(outline)
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        for i in range(n):
            j=(i+1)%n
            faces.append((i,j,j+n,i+n))
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(vs,[],faces)
        for mat in body.data.materials:mesh.materials.append(mat)
        for f in mesh.polygons:f.material_index=1
        bm=bmesh.new();bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bm.to_mesh(mesh);bm.free()
        ob=bpy.data.objects.new(name,mesh)
        bpy.context.collection.objects.link(ob)
        cutters.append(ob)
        mod=body.modifiers.new(name,'BOOLEAN')
        mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=ob
    # Rounded door returns with a slim horizontal belt between doors and glass.
    def soften(points,r):
        pts=[Vector(p) for p in points]
        for i,p in enumerate(pts):
            a=p.lerp(pts[i-1],r);b=p.lerp(pts[(i+1)%len(pts)],r)
            for t in (0,.25,.5,.75,1):yield tuple((1-t)**2*a+2*t*(1-t)*p+t*t*b)
    def trace(points):
        return [(-1.4+(u-325)*3.69/1065,(710-v)*3.69/1065) for u,v in points]
    stroke(trace([(539,377),(789,366),(924,360)]),cream,.023)
    stroke(trace([(964,358),(1268,343),(1412,333),(1469,335)]),salmon,.023)
    stroke(trace([(926,355),(935,483),(926,582)]),ink,.016)
    stroke(trace([(959,362),(952,493),(947,575)]),salmon,.018)
    stroke(trace([(1267,342),(1244,484),(1222,577)]),ink,.016)
    stroke(trace([(507,580),(880,580),(1217,577)]),salmon,.023)
    stroke(trace([(507,370),(506,466),(509,588),(904,588),(1217,586)]),ink,.017)
    stroke([(2.29+.532*cos(t*pi/32),.432+.534*sin(t*pi/32)) for t in range(5,29)],salmon,.024)
    for side in (-1,1):
        stroke([(side*.55,-2.289),(side*.752,-2.109),(side*.908,-1.526),(side*.943,-.937)],cream,.033,True)
        stroke([(side*.959,-.747),(side*.88,-.32),(side*.827,.185)],salmon,.022,True)
    # Taper the painted roof glint against the actual crowned panel.
    for j in range(35):
        t=j/34
        x=-.736+1.368*t
        y=.394+.052*t*t
        shine=.221*sin(pi*t)**.7
        for u in (y,y+shine+.001):
            hit,_,_,_=skin.ray_cast(Vector((x,u,3)),Vector((0,0,-1)))
            m.m.vertices.append(tuple(hit+Vector((0,0,.012))))
        if j:
            i=len(m.m.vertices)
            m.m.face((i-4,i-2,i-1,i-3),cream if j<26 else salmon)
    stroke([(1.817,1.188),(2.144,1.211),(2.486,1.208),(2.752,1.17)],salmon,.017)
    stroke([(-.747,.419),(-.254,.422),(.608,.419),(1.677,.421)],ink,.016)
    for pts in [
        [(532,367),(932,351),(941,225),(838,232),(750,254),(663,295),(532,367)],
        [(966,349),(1255,337),(1227,262),(1120,239),(966,228),(966,349)],
        [(1290,337),(1380,334),(1371,307),(1280,270),(1290,337)],
        [(525,386),(924,368),(916,570),(520,570),(525,386)],
        [(966,366),(1235,354),(1201,566),(958,570),(966,366)]]:
        stroke(trace(pts),ink,.018)
    for name,pts in [
        ('Driver opening',[(524,386),(924,368),(916,570),(520,570)]),
        ('Passenger opening',[(966,366),(1235,354),(1201,566),(958,570)]),
        ('Front light',[(531,367),(932,351),(941,222),(835,228),(750,248),(660,289)]),
        ('Rear light',[(966,349),(1255,337),(1230,257),(1120,233),(966,221)]),
        ('Quarter light',[(1290,337),(1380,334),(1371,302),(1280,267)])]:
        punch(name,list(soften(trace(pts),.112)),True)
    punch('Windscreen',list(soften([(-.932,-.795),(-.47,-.98),(0,-1.051),(.47,-.98),(.932,-.795),(.77,.24),(.67,.289),(-.67,.289),(-.77,.24)],.08)))
    punch('Rear screen',list(soften([(-.739,1.842),(.739,1.842),(.845,2.425),(-.845,2.425)],.12)))
    punch('Engine bay',list(soften([(-.742,-2.021),(-.52,-2.198),(0,-2.274),(.52,-2.198),(.742,-2.021),(.861,-.973),(0,-1.159),(-.861,-.973)],.07)))
    bpy.context.view_layer.update()
    solid=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    bm=bmesh.new();bm.from_mesh(solid)
    caps=[f for f in bm.faces if f.material_index==1]
    assert caps,'No cuts through the donor body'
    bmesh.ops.delete(bm,geom=caps,context='FACES')
    # The boundary follows the original curved surface. Give cut panels a
    # thin dark return inside and a light-catching pressed lip at the top.
    bm.verts.index_update()
    bm.normal_update()
    start=len(m.m.vertices)
    m.m.vertices.extend(tuple(v.co) for v in bm.verts)
    for f in bm.faces:
        x,y,z=f.calc_center_median()
        well=any((y-a)**2+(z-.43)**2<.456**2 for a in (-1.4,2.29))
        dark=well or z<.283 or f.normal.z<-.69 or (f.normal.z<-.28 and z<.89)
        m.m.face(tuple(start+v.index for v in f.verts),ink if dark else red)
    for edge in bm.edges:
        if not edge.is_boundary:continue
        a,b=edge.verts
        p,q=a.co,b.co
        i=len(m.m.vertices)
        m.m.vertices.extend((tuple(p),tuple(q),tuple(q-b.normal*.045),tuple(p-a.normal*.045)))
        m.m.face((i,i+1,i+2,i+3),ink)
    bm.free()
    for ob in [*parts.objects,*cutters]:bpy.data.objects.remove(ob,do_unlink=True)
    # Pressed interior metalwork visible through the open doors and bonnet.
    B=m.box;C=m.cyl;R=m.rod
    B(0,.47,.31,2.25,2.53,.098,zinc)
    B(0,-.883,.356,2.13,.104,.838,iron)
    B(0,1.71,.409,2.11,.121,.746,iron)
    for i in range(6):
        x=(i-2.5)*.34
        B(x,.442,.405,.051,2.28,.038,iron)
        R((x,-.952,1.064),(x,-.923,1.064),.034,ink,12)
    for s in (-1,1):
        B(s*1.074,.466,.392,.149,2.23,.073,tin)
        B(s*.982,1.625,.418,.131,.158,.726,zinc)
        for z in (.545,1.041):R((s*1.053,1.58,z),(s*1.073,1.58,z),.033,ink,12)
        B(s*.838,-1.483,.455,.126,.985,.458,iron)
        B(s*.842,-1.452,.92,.109,.927,.034,tin)
        C(s*.552,-1.471,.603,.227,.327,tin,20,.139)
        C(s*.552,-1.471,.93,.084,.029,ink,18)
        B(s*.436,-1.524,.373,.191,1.39,.129,iron)
        for v in (-.834,.746,1.763):
            B(s*1.037,v,.374,.124,.12,.764,zinc)
            for h in (.54,1.02):R((s*1.164,v,h),(s*1.208,v,h),.029,ink,10)
        for y in (-1.4,2.29):
            # Shaded inner wheel tubs.
            rings=[]
            for i in range(29):
                u=y-.451*cos(i*pi/28)
                z=.43+.451*sin(i*pi/28)
                lower=.255+.125*sin(i*pi/28)
                rings.append([(s*1.081,u,lower),(s*.89,u,lower),(s*.89,u,z),(s*1.081,u,z)])
            m.m.solid(rings,ink)
    B(0,-2.103,.575,1.208,.101,.305,tin,.025)
    for i in range(5):R((.235*(i-2),-2.163,.831),(.235*(i-2),-2.147,.831),.028,ink,10)
    for y in (-.808,.718,1.706):
        B(-.941,y,.408,.122,.159,.74,zinc)
    B(0,1.708,1.107,1.896,.167,.087,zinc)
    B(-.921,.57,1.104,.077,2.567,.088,zinc)
    B(-.963,.52,.568,.054,2.532,.529,iron)
    for v in (-.476,.409,1.423):
        R((-.9,v,1.136),(-.887,v,1.136),.023,ink,10)
