"""Construction goods from the existing sack and ribbed steel posters."""
from math import cos, sin, pi, tau
import random


def cement_pack(e):
    # Sealed kraft valve bag laid on its broad face. Flat centre for the print.
    rings = []
    for z,w,d in [(0,.189,.111),(.003,.201,.127),(.021,.216,.144),
                  (.048,.218,.15),(.083,.216,.144),(.103,.201,.127),(.106,.187,.11)]:
        rings.append([(w*signed_power(cos(t),.33),d*signed_power(sin(t),.33),z)
                      for t in (i*pi/16 for i in range(32))])
    bag = e.loft('kraft',rings,'jute_light',1)
    e.hosts.append(bag.name)
    for face in bag.data.polygons:
        face.use_smooth = len(face.vertices)==4
    for hand in (-1,1):
        # Pinched ends with a folded return, distinct from stitched burlap.
        e.loft('gusset',[[(hand*x,y*d,.053+z*h) for y,z in
                 [(-1,-.55),(-.85,-1),(.85,-1),(1,-.55),(1,.55),(.85,1),(-.85,1),(-1,.55)]]
                 for x,d,h in [(.19,.125,.046),(.218,.133,.038),(.23,.128,.012)]],
                 'jute_light',1)
        e.block('seal',(hand*.231,0,.052),(.008,.257,.023),'jute',1,.002)
        e.block('stripe',(hand*.145,0,.1066),(.034,.218,.001),'thread_red',2)
        e.block('keyline',(hand*.115,0,.1066),(.007,.218,.001),'thread_red',2)
    # Three grey masonry blocks stamped within the two red bands.
    for x,y,w in [(0,.032,.15),(-.04,-.03,.07),(.04,-.03,.07)]:
        e.block('masonry',(x,y,.1066),(w,.05,.001),'steel_dark',3)


def build_cement():
    e = Preserve('cement',0,14)
    if globals().get('RB_CARGO'):
        cement_pack(e)
        return e.finish('Stackable folded kraft cement bag with two red bands')
    # Pattern coordinates in cm across and up the sack. The third measurement
    # is depth towards the viewer, making the creases part of the paper mesh.
    def pouch(name, outline, creases, label):
        from mathutils.geometry import delaunay_2d_cdt
        points = list(outline)
        faces = [list(range(len(outline)))]
        shades = ['kraft_paper']
        for shade, corners in creases:
            indices = []
            for pt in corners:
                if isinstance(pt, int):
                    indices.append(pt)
                else:
                    indices.append(len(points))
                    points.append(pt)
            faces.append(indices)
            shades.append(shade)
        # Constrain the triangulation to the creases and turn the outer paper
        # edge around to the back panel. All folds share their edge vertices.
        plane = [Vector((x,z)) for x,z,d in points]
        # Keep the interior on the left of each edge when assigning panel colours.
        for face in faces:
            if sum(plane[a].cross(plane[b]) for a,b in zip(face,face[1:]+face[:1]))<0:
                face.reverse()
        _,_,tris,src,_,regions = delaunay_2d_cdt(plane,[],faces,1,.0001)
        vertices = [(.01*x-.96,-.01*d,.01*z) for x,z,d in points]
        panels,paints = [],[]
        for tri,region in zip(tris,regions):
            if 0 in region:
                panels.append([src[i][0] for i in tri])
                paints.append(shades[max(region)])
        n = len(points)
        vertices.extend((x,.075,z) for x,y,z in vertices[:len(outline)])
        for i in range(len(outline)):
            j = (i+1)%len(outline)
            panels.append([i,j,n+j,n+i])
            paints.append('jute_light')
        panels.append(list(range(n,len(vertices))))
        paints.append('jute')
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices,[],panels)
        palette = list(dict.fromkeys(paints))
        for paint in palette:
            mesh.materials.append(e.mat(paint))
        for face,paint in zip(mesh.polygons,paints):
            face.material_index = palette.index(paint)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        if name=='paper_sack':
            # Cut the two pairs of printed lines into the folded paper. Use a
            # single surface so the ink follows the creases without z-fighting.
            bands = ((.164,.224),(.249,.267),(.698,.716),(.741,.801))
            mesh.materials.append(e.mat('thread_red'))
            for lo,hi in bands:
                for height in (lo,hi):
                    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                                           plane_co=(0,0,height),plane_no=(0,0,1),dist=.00001)
            for face in bm.faces:
                z = face.calc_center_median().z
                if any(lo<z<hi for lo,hi in bands):
                    face.material_index = len(mesh.materials)-1
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        ob = e.part(e.k.obj(name,mesh,None),label)
        e.hosts.append(ob.name)

    pouch('paper_sack',[
        (3,0,22),(93,0,22),(98,3,19),(94,21,18),(92,39,17),
        (96,79,19),(91,104,16),(10,98,19),(6,81,18),(4,30,17),
        (5,18,17),(0,4,19)],[
        ('kraft_shadow',[7,(39,85,21),6]),
        ('kraft_shadow',[(13,81,22),(32,76,26),(12,91,28)]),
        ('label_paper',[(31,65,31),(16,33,27),(16,74,24),(39,75,24),(81,93,24)]),
        ('kraft_shadow',[(68,65,28),(87,75,20),(91,98,23)]),
        ('kraft_shadow',[(64,31,29),(84,44,19),(91,37,24),(91,76,23)]),
        ('jute_light',[(61,22,30),(82,26,24),(91,22,23),(90,33,30),(83,34,31)]),
        ('jute_light',[(85,10,26),(94,4,22),(91,21,20)]),
        ('label_paper',[11,(8,10,31),(40,19,29),(18,16,30),(24,31,28),(12,19,27)]),
        ('jute_light',[0,(21,2,24),(35,16,24),(8,8,29)]),
        ('kraft_shadow',[(23,2,21),(89,3,23),(67,11,31)]),
        ('kraft_shadow',[(6,29,19),(10,17,22),(20,32,28),(10,25,23),(15,54,23)])],1)
    pouch('folded_lip',[
        (5,94,34),(47,93,34),(83,95,34),(92,102,25),(97,97,18),
        (101,108,17),(95,122,15),(13,112,21),(6,101,31)],[
        ('denim_dark',[0,1,2,3,(82,98,35),(45,97,35)]),
        ('label_paper',[0,(15,109,27),(72,117,21),(25,99,33),(44,109,28),(17,107,28)]),
        ('label_paper',[(63,100,31),(81,100,33),6,(81,116,22)]),
        ('denim_dark',[(83,99,30),(88,106,28),(94,119,19)]),
        ('jute_light',[3,4,5,6,(91,108,25)])],2)

    rnd = random.Random(44)
    # Overlapping pours make a broken, stepped ridge tapering to the right.
    for j,(x,y,width,depth,height) in enumerate([
            (.251,.807,.637,.362,.521),(.4,.475,.59,.261,.408),
            (.547,.197,.449,.226,.312)]):
        loops = []
        for h,r in [(0,1),(.16,.89),(.4,.671),(.67,.415),(.79,.332),(.974,.117),(1,.055)]:
            ring = []
            for i in range(24):
                a = tau*i/24
                w = r*(1+.06*cos(7*a+j)+rnd.uniform(-.076,.076))
                # A ridge runs down the near side of each pour.
                if sin(a)<0:
                    w *= (1+.74*max(0, 1-abs(cos(a)+.18)/.81))
                ring.append((x+width*(w*cos(a)+.083*(1-h)),
                             y+depth*w*sin(a),.002+height*h*rnd.uniform(.966,1.033)))
            loops.append(ring)
        heap = e.soft_loft('powder',loops,'cement_powder',3,1)
        e.hosts.append(heap.name)
        # The lower face of each pour sits in the shadow of the next ridge.
        heap.data.materials.append(e.mat('cement_shade'))
        for face in heap.data.polygons:
            if face.center.z<height*(.54+.35*face.normal.x) and j<2:
                face.material_index = 1
        # Vary positions within faces so the grains do not trace the mesh.
        for face in heap.data.polygons:
            if face.normal.y>-.25 or face.normal.z<.12 or rnd.random()<.12:
                continue
            vertex = heap.data.vertices[rnd.choice(list(face.vertices))].co
            u,v,z = face.center.lerp(vertex,rnd.uniform(.05,.83))
            if u<-.03 or v>.91 or z<.02:
                continue
            r = rnd.uniform(.0025,.0085)
            e.oval('grit',(u,v,z),(r,r,r*.87),'galvanised' if rnd.random()<.75 else 'glass_clear',3)
    for j in range(22):
        x = rnd.uniform(.047,.965)
        r = rnd.uniform(.004,.015) if j>5 else rnd.uniform(.022,.045)
        y = -.223+.69*(x-.31)**2+rnd.uniform(-.055,.04)
        e.oval('crumb',(x,y,r*.63),(r,r*.95,r*.63),'cement_powder',3)
    info = e.finish('Folded kraft sack with paired red bands beside three ridges of grey cement powder')
    # Preserve the paper's crease lines and use the stipple only on the cement.
    info['revision'] = 'cement_v3'
    info['stipple']['groups'][0]['labels'] = [3]
    return info


def build_rebar():
    e = Machine('rebar',42,36)
    if globals().get('RB_CARGO'):
        return rebar_bundle(e,.47)
    # The shear faces are bright, while alternating skew ribs catch light on the shafts.
    for i,x in enumerate((-.445,0,.445)):
        z = .174
        y = (-.059,-.138,-.015)[i]
        shaft = 'steel_dark' if i<2 else 'pan_steel'
        bar = e.pin('shaft',(x,y,z),.146,2.425,shaft,i+1,'Y',64)
        e.hosts.append(bar.name)
        e.pin('cut',(x,y-1.215,z),.137,.008,'enamel_light_grey',i+4,'Y',64)
        for j in range(4):
            d = -.096+.021*j
            span = (.128**2-d*d)**.5
            e.pipe('shear_mark',[(x+.707*(d+t),y-1.219,z+.707*(d-t)) for t in
                   (-span,span)],.003,'steel',i+4)
        e.pin('back',(x,y+1.215,z),.138,.008,'galvanised',i+1,'Y',64)
        for side in (-1,1):
            e.pin('longitudinal',(x+.143*side,y,z),.011,2.392,shaft,i+1,'Y',12)
        for j in range(11):
            loops = []
            for along,r in [(-.032,.14),(-.021,.163),(-.012,.17),(.008,.17),(.02,.16),(.032,.14)]:
                row = []
                for k in range(40):
                    a = tau*k/40
                    row.append((x+r*cos(a),y-1.039+j*.207+along+.12*cos(a),z+r*sin(a)))
                loops.append(row)
            e.soft_loft('rib',loops,'galvanised' if i<2 else 'steel',i+1,1)
    return e.finish('Three deformed steel bars with raised ribs, longitudinal seams and bright cut ends')


def rebar_bundle(e,length):
    # Different cuts of the same round stock. The timbers and bands belong to
    # this bundle, so the bars stay on their supports even on a partial load.
    portable = length<1
    long_stock = length>2
    half = length*.5
    foot = 0 if portable else .037
    positions = [t*length for t in ((-.413,-.205,0,.205,.413) if long_stock else (-.32,.32))]
    # The bundle and straps follow the stock diameter independently of the icon.
    radius = .009
    pitch = .0195
    rise = .0165
    courses = (7,6,7,6,7)
    half_width = (courses[0]-1)*pitch*.5+radius
    top = foot+.004+2*radius+rise*(len(courses)-1)
    for layer,count in enumerate(courses):
        z = foot+.004+radius+rise*layer
        for i in range(count):
            x = (i-(count-1)*.5)*pitch
            inset = .006*((layer+3*i)%4)
            tone = ('steel_dark','pan_steel','enamel_grey','steel_dark','steel_dark')[(i+layer)%5]
            bar = e.pin('rod',(x,0,z),radius,length-2*inset,tone,1,'Y',10)
            e.hosts.append(bar.name)
            # Fresh cut faces use a brighter tone than the mill scale.
            bar.data.materials.append(e.mat('steel'))
            for face in bar.data.polygons:
                if len(face.vertices)>4:
                    face.material_index = 1
                    face.use_smooth = False
            if layer!=len(courses)-1:
                continue
            ribs = 5 if portable else (32 if long_stock else 14)
            for j in range(ribs):
                # Stagger the raised ribs so adjacent rods read as separate lengths.
                y = (j+.5+(.14 if portable else .29)*sin(2.47*i))*length/ribs-half
                if min(abs(y-p) for p in positions)<.046:
                    continue
                # Shallow angled ribs only on the exposed top courses.
                width = .012 if long_stock else .0055
                e.loft('deformation',[[(x+r*cos(a),y+d+.006*cos(a),z+r*sin(a))
                           for r,d in [(.008,-width),(.0103,-width*.42),
                                       (.0103,width*.42),(.008,width)]]
                           for a in [k*pi/4 for k in range(5)]],'galvanised',1)
    for y in positions:
        if not portable:
            e.block('bearer',(0,y,.0185),(.158,.104,.037),'jute',2,.003)
        w = .021 if portable else .041
        # The folded strap crosses the outside of the stack.
        for x in (-half_width-.002,half_width+.002):
            e.block('band',(x,y,(foot+top)*.5+.002),(.005,w,top-foot),'enamel_gold',3)
        for z in (foot+.002,top+.002):
            e.block('band',(0,y,z),(2*half_width+.008,w,.004),'enamel_gold',3)
        e.block('crimp',(.012,y,top+.006),(.033,w+.004,.005),'steel_dark',4)
    return e.finish('Banded ribbed steel stock, %.2f m cut' % length)


def build_rebar_pickup():
    return rebar_bundle(Machine('rebar_pickup',42,36),1.90)


def build_rebar_lorry():
    return rebar_bundle(Machine('rebar_lorry',42,36),9.50)
