"""Window stock, transport racks and sawn timber for Project Rebirth."""
from math import cos, sin, pi, tau, sqrt
from mathutils import Matrix, Vector


def frame_corner(e, side, label):
    """Mitred hollow extrusion. The two cut ends expose the glazing rebate and webs."""
    def point(u,v,z):
        return (side*(u+v)/sqrt(2),(v-u)/sqrt(2),z)
    def section(name,profile,tone):
        return e.loft(name,[[point(-v+.001,v,z) for v,z in profile],
                            [point(.895,v,z) for v,z in profile]],tone,label)
    profile = [(-.122,.006),(-.116,0),(-.051,0),(-.051,.026),(.051,.026),
               (.051,0),(.116,0),(.122,.006),(.122,.228),(.115,.235),
               (.091,.235),(.051,.196),(-.116,.196),(-.122,.19)]
    bar = section('extrusion',profile,'alloy_grey')
    e.hosts.append(bar.name)
    bar.data.materials.append(e.mat('pan_steel'))
    bar.data.materials.append(e.mat('cream'))
    bar.data.materials.append(e.mat('steel'))
    for f in bar.data.polygons:
        if f.normal.z>.9: f.material_index=3
        if .5<f.normal.z<.9: f.material_index=2
        if abs(f.normal.z)<.01 and f.index>1: f.material_index=1
    def cut(name,tool):
        mod=bar.modifiers.new(name,'BOOLEAN')
        mod.operation='DIFFERENCE'
        mod.object=tool
        bpy.context.view_layer.objects.active=bar
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(tool,do_unlink=True)
    # Two actual voids and a dividing web. Cut past the end of the profile.
    for outline in [[(-.102,.022),(-.072,.022),(-.072,.046),(.072,.046),(.072,.022),
                     (.102,.022),(.102,.124),(-.102,.124)],
                    [(-.102,.143),(.102,.143),(.102,.212),(.095,.212),(.055,.176),(-.102,.176)]]:
        cut('hollow',e.loft('bore',[[point(u,v,z) for v,z in outline] for u in (.114,.96)],'steel_dark',label))
    def punch(u,length,radius,rounded):
        if rounded:
            half=length*.5-radius
            path=[(u+sign*half+radius*cos(a),-.027+radius*sin(a))
                  for sign in (1,-1) for a in [(1-sign)*pi/2-pi/2+i*pi/18 for i in range(19)]]
        else:
            path=[(u+i*length*.5,-.027+j*radius) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        cut('hardware',e.loft('slot',[[point(x,y,z) for x,y in path] for z in (.16,.215)],'steel_dark',label))
    if side<0:
        for u in (.32,.681): punch(u,.228,.026,False)
    else:
        punch(.51,.39,.056,True)
        for u in (.247,.743): punch(u,.041,.0205,True)
    bar.data.update()
    cavity = len(bar.data.materials)
    bar.data.materials.append(e.mat('denim_dark'))
    bar.data.materials.append(e.mat('steel_dark'))
    bar.data.materials.append(e.mat('cream'))
    for f in bar.data.polygons:
        u=(side*f.center.x-f.center.y)/sqrt(2)
        v=(side*f.center.x+f.center.y)/sqrt(2)
        if u>.8949:
            f.material_index=cavity+2
        elif abs(v)<.109 and .018<f.center.z<.1959:
            f.material_index=cavity if f.normal.z>.5 else cavity+1
    section('edge',[(-.123,.135),(-.122,.135),(-.122,.165),(-.123,.165)],'enamel_grey')
    for ob in e.k.col.objects:
        if ob['part_label']==label:
            ob.data.transform(Matrix.Diagonal((1,1,1.13,1)))
    return bar


def window_unit(e):
    """Unglazed frame with stepped inner stops, gaskets and two drainage slots."""
    def rail(name,inset,width,depth,offset,tone,label):
        w,h=.6-inset,.55-inset
        for axis in (0,1):
            for sign in (-1,1):
                loops=[]
                for s in (-1,1):
                    loop=[]
                    for d,y in [(0,0),(width,0),(width,depth),(0,depth)]:
                        x,z=(s*(w-d),sign*(h-d)) if axis==0 else (sign*(w-d),s*(h-d))
                        loop.append((x,offset+y,z+.55))
                    loops.append(loop)
                piece=e.loft(name,loops,tone,label)
                if name=='rail': e.hosts.append(piece.name)
    rail('rail',0,.064,.072,-.036,'steel',1)
    rail('reveal',.064,.018,.043,-.0215,'pan_steel',2)
    rail('bead',.067,.012,.046,-.023,'alloy_grey',3)
    rail('gasket',.082,.009,.019,-.0095,'denim_dark',4)
    for side in (-1,1):
        for x in (-.395,.395):
            e.block('drain',(x,side*.0363,.029),(.097,.001,.012),'steel_dark',5)
        for z in (.20,.9):
            e.block('hinge',(-.57,side*.0363,z),(.026,.001,.074),'alloy_core',5)
    return e.finish('Open window frame with glazing stops and rubber gaskets')


def build_window_frame():
    e=Machine('window_frame',0,41)
    if globals().get('RB_CARGO'):
        return window_unit(e)
    for side,label in [(-1,1),(1,2)]:
        frame_corner(e,side,label)
    info=e.finish('Mitred hollow window profiles with drainage slots and a lock recess')
    info['stipple']['groups'][0]['labels']=[]
    return info


def build_window_rack():
    """A steel A-frame with padded steps, longitudinal ties and retaining toes."""
    e=Machine('window_rack',-30,25)
    for x in (-.405,.405):
        e.block('runner',(x,0,.019),(.074,1.36,.038),'steel_dark',1,.003,True)
    for y in (-.448,.448):
        e.block('crossbeam',(0,y,.055),(.96,.075,.034),'pan_steel',1,.003,True)
        for s in (-1,1):
            e.block('pad',(s*.304,y,.076),(.34,.073,.008),'denim_dark',2)
            e.block('toe',(s*.474,y,.103),(.012,.075,.062),'canvas_ochre',3,.002)
            e.pipe('brace',[(s*.123,y,.072),(s*.026,y,1.074)],.021,'pan_steel',4)
    e.block('spine',(0,0,1.075),(.086,1.19,.044),'steel_dark',5,.003)
    for y in (-.59,.59):
        e.block('cap',(0,y,1.075),(.087,.023,.045),'canvas_ochre',6)
    return e.finish('Steel window transport A-frame')


def plank_marks(e,label,name,ribbons,tone):
    """Fine strips following the grain on one face, with no extra contour ink."""
    vertices,faces=[],[]
    for ribbon in ribbons:
        for i,pair in enumerate(ribbon):
            k=len(vertices)
            vertices.extend(pair)
            if i: faces.append((k-2,k-1,k+1,k))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    e.part(e.k.obj(name,mesh,e.mat(tone)),label)


def sawn_plank(e,layer,cargo,truck=False):
    # Broader, shorter sample cuts make the grain visible on a small icon.
    width,length,height=(.148,1.899,.04) if cargo else (.45,1.80,.155)
    a,b=width/2,length/2-(0 if cargo else .06*layer)
    bevel=.003 if cargo else .012
    label=layer+1
    x=0 if cargo else (layer-1)*.003
    y=0 if cargo else (layer-1)*.062
    z=layer*height
    def point(u,v,h):
        return (x+u,y+v,z+h)
    profile=[(-a+bevel,0),(a-bevel,0),(a,bevel),(a,height-bevel),
             (a-bevel,height),(-a+bevel,height),(-a,height-bevel),(-a,bevel)]
    sections=[[point(u*k,v,h) for u,h in profile] for v,k in [(-b,1),(b,1)]]
    board=e.loft('board',sections,'pine',label)
    e.hosts.append(board.name)
    for tone in ('pine_side','pine_end','kraft_paper'):
        board.data.materials.append(e.mat(tone))
    for face in board.data.polygons:
        if abs(face.normal.y)>.99: face.material_index=2
        elif abs(face.normal.x)>.99 or face.normal.z<0: face.material_index=1
        elif face.normal.z<.98: face.material_index=3
    if truck:
        # Keep each course readable from the end, even when stacked tightly.
        for sign in (-1,1):
            e.block('saw_line',(0,sign*(b+.00015),.002),(.14,.00025,.004),'pine_shadow',label)
    if not cargo:
        e.block('cut_highlight',(x,y-b-.001,z+height-.012),(width-.012,.002,.015),'cream',label)
        e.block('planed_edge',(x+a-.019,y,z+height+.0004),(.017,length-.12*layer,.0008),'cream',label)
    # End grain curves come from the same growth rings on both ends of each cut.
    for end in (-1,1):
        curves=[]
        origin=-.90 if layer==0 else .90
        for j in (range(1,6,2) if truck else range(6)):
            ribbon=[]
            steps=3 if truck else (6 if cargo else 18)
            radius=.21+.286*j
            # Clip the rings to the board height. Stop the small arcs at the pith.
            start=math.asin(.080/radius)
            stop=math.asin(min(1,.72/radius))
            for i in range(steps+1):
                theta=start+(stop-start)*i/steps
                pair=[]
                for r in (radius-.045,radius+.045):
                    u=origin-(1 if origin>0 else -1)*r*cos(theta)
                    pair.append(point(a*u,end*(b+.0003),height*(r*sin(theta)-.027)/.788))
                ribbon.append(pair)
            curves.append(ribbon if (end==-1)==(origin<0) else ribbon[::-1])
        plank_marks(e,label,'rings',curves,'pine_ring')
    # Long ribbons on the narrower edges.
    for side in (-1,1):
        stripes=[]
        for j in range(2):
            stripe=[]
            steps=3 if truck else (9 if cargo else 26)
            for i in range(steps+1):
                t=i/steps
                h=.33+j*.35+.063*sin(8*t+layer+j)+.031*sin(t*17+layer*2)
                stripe.append([point(side*(a+.0003),b*(t*1.96-.98),height*(h+d)) for d in (-.052,.052)])
            stripes.append(stripe[::-1] if side==1 else stripe)
        plank_marks(e,label,'edge_grain',stripes,'pine_shadow')
    if layer!=2 and not truck: return
    # Grain bends around a single brown knot.
    lines=[]
    steps=8 if truck else (18 if cargo else 60)
    for j in (range(1,3) if truck else range(4)):
        line=[]
        for i in range(steps+1):
            t=i/steps
            bend=math.exp(-((t-.66)/.094)**2)
            u=(j-1.5)*.446+.052*sin(11*t+j*.75)+.029*sin(23*t+1)
            u+=(-1 if j<2 else 1)*bend*(.23 if j in [1,2] else .083)+.12*bend
            vein=.058+.023*cos(t*12+j)
            line.append([point((u+d)*a,(t*1.996-.998)*b,height+.0003) for d in (-vein,vein)])
        lines.append(line)
    plank_marks(e,label,'grain',lines,'pine_ring')
    if truck: return
    for i,(radius,tone) in enumerate([(.232,'pine_ring'),(.115,'pine_shadow')]):
        e.loft('knot',[[point((cos(t)*radius+.12)*a,(.32+sin(t)*radius*.37)*b,h)
                       for t in (tau*j/20 for j in range(20))]
                       for h in [height+.0004+i*.0003,height+.0006+i*.0003]],tone,label)


def build_sawn_lumber():
    e=Machine('sawn_lumber',32,18)
    cargo=globals().get('RB_CARGO')
    for layer in range(3):
        sawn_plank(e,layer,cargo)
    if cargo:
        for y in (-.62,.62):
            for z in (-.002,.122):
                e.block('strapping',(0,y,z),(.154,.038,.004),'steel_dark',4)
            for x in (-.0755,.0755):
                e.block('return',(x,y,.06),(.003,.038,.12),'steel_dark',4)
            e.block('buckle',(.019,y,.1245),(.031,.043,.001),'steel',5)
    info=e.finish('Three sawn boards with exposed end grain and a knot')
    info['stipple']['groups'][0]['labels']=[]
    return info


def build_lumber_plank():
    # Each truck shares one board mesh. The lashings follow the loaded height.
    e=Machine('lumber_plank',32,18)
    sawn_plank(e,0,True,truck=True)
    return e.finish('Single 1.90 m sawn board for stacked loads')
