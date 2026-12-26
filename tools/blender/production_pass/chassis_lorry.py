"""An editable cab study using the actual flatbed tractor pressings."""
import bpy
from mathutils import Vector

def stripped_cab(m, source):
    m.group('Cab')
    teal='497A7F';mint='78A5A4';deep='24525D'
    ink='091A28';iron='35404B';zinc='817A72';tin='ABA396';cream='FFE8BD'
    # Load the individual metal panels before the runtime exporter joins the
    # tractor and bakes its atlas. Leave the glazing, doors and trim behind.
    panels={
        teal:['Cab roof | formed high crown','Cab corner wrap','High sleeper wall',
              'Front side roof rail','Side A pillar skin','Side B pillar skin',
              'Pressed cab face and contoured lower bumper','Wiper cowl','Step box upper cheek',
              'Roof ventilation hatch pressing','Mudguard upper flare'],
        deep:['Folded roof edge','Full wheelarch return','Roof outer formed rib','Cab ventilation slot | folded opening'],
        ink:['Cab rear bulkhead','Windscreen horizontal seal','Windscreen pillar seal',
             'Lower bumper intake | inset core','Tapered upper grille | inset core',
             'Clearance lens gasket','Tapered upper grille | folded opening',
             'Inlaid headlamp pocket | inset core','Cab ventilation slot | inset core'],
        iron:['Cab floor pan','Lower bumper intake | folded opening','Inlaid headlamp pocket | folded opening'],
        cream:['Flush roof clearance lens'],
        tin:['Tapered upper grille | shaped crossbar']
    }
    tones={name:tone for tone,names in panels.items() for name in names}
    with bpy.data.libraries.load(str(source),link=False) as (library,parts):
        names=[n for n in library.objects if n.split('.')[0] in tones]
        assert set(tones)=={n.split('.')[0] for n in names}
        parts.objects=['Tractor',*names]
    tractor,*objects=parts.objects
    for obj in parts.objects:bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    for obj,name in zip(objects,names):
        ev=obj.evaluated_get(graph)
        mesh=ev.to_mesh()
        start=len(m.m.vertices)
        verts=[ev.matrix_world@v.co for v in mesh.vertices]
        # Separate the grille bars at catalogue size. The lower shutter on
        # the runtime mesh intersects its recessed backing from this angle.
        if name.startswith(('Flush roof clearance lens','Clearance lens gasket')):
            centre=sum(verts,Vector())/len(verts)
            for p in verts:
                p.x+=(p.x-centre.x)*.20
                p.z+=(p.z-centre.z)*.28
                p.y-=.04
        if 'shaped crossbar' in name:
            for p in verts:p.y-=.049
        if name.startswith(('Pressed cab face','Tapered upper grille','Cab ventilation')):
            for p in verts:
                p.z+=.16*max(0,min((p.z-1.08)/.69,(2.25-p.z)/.48))
        m.m.vertices.extend(tuple(p) for p in verts)
        for f in mesh.polygons:
            tone=tones[name.split('.')[0]]
            if name.startswith('Pressed cab face') and (ev.matrix_world@f.center).z<.85:
                tone=deep
            m.m.face(tuple(start+i for i in f.vertices),tone)
        ev.to_mesh_clear()
    for obj in objects+[tractor]:bpy.data.objects.remove(obj,do_unlink=True)
    # Exposed crossmember in the empty sleeper, with its row of fasteners.
    m.box(0,-1.68,2.365,2.25,.12,.14,zinc,.025)
    for i in range(-4,5):
        m.rod((i*.236,-1.73,2.435),(i*.236,-1.8,2.435),.033,ink,10)
    for x in (-1.07,1.07):
        m.box(x,-1.685,1.52,.105,.108,1.82,iron)
    def line(pts,k=cream,r=.017):
        m.tube(pts,r,k,8)
    # Stamped jambs, roof beads and light catches follow the original creases.
    for s in (-1,1):
        def side(points,k=cream,r=.017):
            line([(s*x,y,z) for x,y,z in points],k,r)
        side([(1.22,-2.18,1.48),(1.22,-2.18,2.13),(1.16,-2.18,3.25),
              (1.16,-2.23,3.33),(1.16,-3.04,3.33),(1.16,-3.10,3.28),
              (1.235,-3.39,2.16),(1.235,-3.39,1.32),(1.235,-3.34,1.25),
              (1.235,-2.98,1.25),(1.235,-2.69,1.41),(1.22,-2.18,1.48)],ink,.028)
        side([(1.24,-2.14,1.58),(1.24,-2.14,2.12),(1.18,-2.14,3.22),
              (1.18,-2.09,3.29),(1.18,-1.72,3.29)],mint,.025)
        side([(1.25,-2.79,1.27),(1.25,-2.54,1.4),(1.25,-2.24,1.46),(1.25,-1.6,1.44)],cream,.021)
        side([(1.155,-3.36,2.37),(1.155,-3.16,3.33),(1.10,-3.15,3.39),
              (.84,-3.26,3.40),(.48,-3.32,3.40),(0,-3.335,3.4)],ink,.035)
        side([(1.134,-3.38,2.43),(1.08,-3.44,2.37),(.88,-3.51,2.37),
              (.6,-3.55,2.37),(0,-3.564,2.37)],ink,.038)
        side([(1.15,-3.41,2.47),(1.13,-3.46,2.365),(1.01,-3.495,2.313),
              (.74,-3.55,2.313),(0,-3.59,2.313)],cream,.021)
        side([(1.17,-3.41,2.37),(1.14,-3.205,3.32)],cream,.019)
        side([(.89,-3.09,3.735),(.975,-3.015,3.755),(1.053,-2.85,3.75),
              (1.053,-1.88,3.75)],cream,.024)
        side([(.76,-3.23,3.659),(.4,-3.245,3.659),(0,-3.25,3.659)],cream,.015)
        side([(.805,-3.64,1.935),(.699,-3.675,1.21),(.63,-3.709,1.061),
              (.48,-3.71,1.061),(0,-3.712,1.061)],mint,.019)
        side([(1.19,-2.12,1.59),(1.19,-2.12,2.13),(1.124,-2.12,3.33)],deep,.060)
        side([(1.195,-2.176,1.55),(1.195,-2.176,2.22),(1.14,-2.176,3.35)],iron,.049)
        side([(1.185,-3.36,2.40),(1.18,-3.17,3.25)],deep,.026)
        side([(1.166,-2.15,3.385),(1.16,-1.84,3.38),(1.16,-1.57,3.37)],ink,.023)
        side([(1.23,-2.133,2.12),(1.23,-1.685,2.12),(1.23,-1.6,2.19)],mint,.021)
        side([(1.175,-2.14,2.425),(.928,-1.713,2.425)],zinc,.057)
        m.box(s*1.13,-2.42,1.48,.1,1.49,.095,iron,.018)
        for z in (1.72,1.93):
            m.rod((s*1.19,-2.114,z),(s*1.25,-2.114,z),.032,ink,10)
    for y in (-2.64,-2.23):
        m.box(0,y,3.825,1.3,.109,.019,ink,.04)
        m.box(0,y+.057,3.828,1.21,.035,.019,mint,.014)
