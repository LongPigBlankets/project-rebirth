"""Run in background Blender with -- build review attached [draft]."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from oil_bays import *
from oil_synthesis_site import instance
from build_polymer_recovery import verify
from rubber_line import build_bay, load_shelves, receiving_head, BELT_Z
from verify import check_windows

DEST=ROOT/'art_source/industrial_cores/large/polymer/rubber-curing'
KEY='rubber_curing'
MODEL=DEST/(KEY+'.blend')
def select_g2():
    global DEST,MODEL
    DEST=DEST.with_name('rubber-curing-g2')
    MODEL=DEST/(KEY+'_g2.blend')

VIEWS=[
 ('Conveyor',(6,0,5.36),(.38,-1,.79),34,(1680,1010)),
 ('Collection',(-4,-10,3.7),(.001,-.008,1),32,(1350,1500)),
 ('Overview',(0,0,8.8),(1,-.37,.64),74,(1920,1310)),
 ('Rear',(0,0,7),(-1,.56,.67),78,(1560,1040)),
 ('Lines',(7.4,-14.53,5.48),(1,-.42,.71),34,(1660,1270)),
 ('Racks',(13.28,9.68,4.15),(1,-.29,.37),8.9,(1450,950)),
 ('Workshop',(-10.4,9.38,6.45),(1,0,.06),20,(1470,960)),
 ('Roof',(-11.3,3.56,13),(.73,-.21,1.44),44,(1470,980)),
 ('Feed',(8.47,-2.18,3.22),(1,.48,1.75),32,(1460,980))]
def render(sc,name):
    sc.camera=sc.objects[name]
    sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
    sc.render.resolution_percentage=54 if 'draft' in args else 100
    sc.cycles.samples=3 if 'draft' in args else (9 if name in ('Handoff','Overview','Conveyor') else 6)
    sc.render.filepath=str(DEST/(name+'.png'))
    if name=='Joint' and sc['grade']==2:
        # The cutaway camera is inside the service hood, below the deck.
        light=bpy.data.lights.new('Inspection light','AREA')
        light.shape='RECTANGLE'
        light.size=2.5
        light.size_y=4.4
        light.energy=290
        ob=bpy.data.objects.new(light.name,light)
        ob.location=(-20,-30,3.18)
        sc.collection.objects.link(ob)
    bpy.ops.render.render(write_still=True)
    if name=='Joint' and sc['grade']==2:
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.lights.remove(light)

def checks(sc):
    from mathutils.bvhtree import BVHTree
    from functools import lru_cache
    @lru_cache(None)
    def mesh(name):
        ob=sc.objects[name]
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                    [p.vertices[:] for p in ob.data.polygons],epsilon=.00001)
    pairs=[]
    def contact(a,b):
        assert mesh(a).overlap(mesh(b)),(a,b)
        pairs.append([a,b])

    for j in range(5):
        contact('Service flange %d'%j,'Utility %d'%j)
    for j in (1,2):
        line='Calender %d / '%j
        for u in (0,1):
            contact('Utility %d'%u,line+'cast cheeks and bearings')
        assert not mesh(line+'continuous web').overlap(mesh('Cure / insulated enclosure'))
    contact('Utility 2','Cure / steam and condensate')
    contact('Utility 3','Steam skid / circulation')
    contact('Utility 4','Steam skid / receivers')
    for name in ('Rubber / ring stacks','Rubber / accordion stack'):
        assert sum(o.name.startswith(name) for o in sc.objects)==(35 if sc['grade']==2 else 20)
    for tip in ('export belt','trestles','lift','collection','Belt cleats' if sc['grade']==2 else 'bundles'):
        piece=tip if tip=='Belt cleats' else 'Rubber transfer / '+tip
        for ob in sc.objects:
            if ob.name.startswith(('Utility ','Service flange ','Cure / insulated','Hall /','Calender ')):
                assert not mesh(piece).overlap(mesh(ob.name)),(piece,ob.name)
    contact('Rubber transfer / export belt','Rubber transfer / lift')
    contact('Rubber transfer / export belt','Rubber transfer / trestles')
    for i in (0,1):contact('Rubber transfer / collection','Folder %d / takeoff'%i)
    print('Verified equipment contacts',len(pairs),'and two clear sheet paths',flush=True)

def animate_g1(sc,m):
    for name in m.pivots:
        ob=sc.objects[name]
        for f in range(1,98,4):
            phase=(f-1)*tau/96
            if name.startswith('Hall press'):
                ob.location.z=m.pivots[name][2]-.694*(1-cos(phase+int(name[-1])*.66))
                ob.keyframe_insert('location',index=2,frame=f)
            else:
                if name.startswith('Folder'):
                    angle=.26*sin(2*phase)
                elif 'guide' in name:angle=-phase*3*(-1)**int(name[-1])
                else:angle=phase*2*(-1)**int(name[-1])
                ob.rotation_euler[1]=angle
                ob.keyframe_insert('rotation_euler',index=1,frame=f)

def build(game=False):
    grade=2 if MODEL.stem.endswith('_g2') else 1
    if grade==2:
        import rubber_g2
        rubber_g2.colours()
    PLAN.append(dict(id=KEY,grades=[[4],[6]],plot=[40,60,40],motion='Calenders, guides and moulding presses'))
    m=Studio(KEY,grade)
    build_bay(m,game)
    if game:receiving_head(m,True)
    tris=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    sc=stage(m)
    for k,mat in matcache.items():
        name=k.split(':')[0]
        bs=mat.node_tree.nodes.get('Principled BSDF')
        if name=='chromeRoll':
            bs.inputs['Roughness'].default_value=.224
            bs.inputs['Metallic'].default_value=.77
            for node in mat.node_tree.nodes:
                if node.type=='VALTORGB':
                    for el,v in zip(node.color_ramp.elements,(.45,.61)):el.color=(v,v+.019,v+.037,1.)
                if node.type=='BUMP':node.inputs['Strength'].default_value=.045
        if name in ('sheet','rimrubber'):
            bs.inputs['Roughness'].default_value=.52
            bs.inputs['Specular IOR Level'].default_value=.32
        if name in ('tealmotor','pinePress','edgePine'):
            bs.inputs['Coat Weight'].default_value=.24
            bs.inputs['Roughness'].default_value=.42
        if name=='clear':bs.inputs['Roughness'].default_value=.09
    sc['model']=KEY+'_g'+str(grade)
    sc['grade']=grade
    load_shelves(sc)
    sc['tech_level']=m.t
    if grade==2: rubber_g2.finishes()
    sc['footprint_m']=[40,60]
    endpoints=dict(ports(KEY),rubber_out=[20,0,BELT_Z])
    sc['ports']=json.dumps(endpoints)
    sc['window_bays']=json.dumps(m.window_bays)
    sc['triangles']=tris
    for name,p in endpoints.items():
        marker=bpy.data.objects.new('Port_'+name,None)
        sc.collection.objects.link(marker)
        marker.location=p
        marker.empty_display_size=.16
    bpy.context.view_layer.update()
    if game or grade==2:
        # The receiver belongs to the bay so it appears on just the fitted
        # station, including mirrored slots. Reuse one folded stock mesh.
        if game:
            for key in ('rollers','housing'):
                sc.objects['Rubber receiver / '+key].location.x=20
        template=sc.objects['Rubber / accordion stack']
        for j in range(6):
            bundle=template.copy()
            bundle.name='Transit bundle '+str(j)
            bundle.rotation_euler=(0,0,0)
            bundle.location=(0,0,0)
            sc.collection.objects.link(bundle)
        if game:return sc
    pts=[ob.matrix_world@Vector(v) for ob in sc.objects if ob.get('assembly') for v in ob.bound_box]
    bounds=[(round(min(v[i] for v in pts),4),round(max(v[i] for v in pts),4)) for i in range(3)]
    print('Bounds',bounds,'triangles',tris,flush=True)
    assert bounds[:2]==[(-20.,20.),(-30.,30.)] and 0<=bounds[2][0] and bounds[2][1]<=40,bounds
    sc['bounds']=json.dumps(bounds)
    sc.frame_start=1
    sc.frame_end=96
    sc.render.fps=24
    if grade==2: rubber_g2.animate(sc,m)
    else: animate_g1(sc,m)
    sc.frame_set(1)
    for view in VIEWS:camera(sc,*view)
    sc.camera=sc.objects['Overview']
    sc.objects['Workshop'].data.clip_start=232.5
    if grade==2:sc.objects['Glass'].data.clip_start=234.31
    check_windows(sc,grade)
    if 'verify' in args:
        checks(sc)
        if grade==2:rubber_g2.validate(sc)
    save(MODEL)

def attach(grade):
    if not any(f['id']==KEY for f in PLAN):
        PLAN.append(dict(id=KEY,grades=[[4]],plot=[40,60,40],motion='Receiving table'))
    m=Studio(KEY,1)
    receiving_head(m,game=MODEL.stem.endswith("_g2"))
    m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    for ob in bpy.context.scene.objects:
        ob.location=(-20,-30,0)
    sc=stage(None)
    key='polymer' if grade==1 else 'polymer_g2'
    label='Attached-G'+str(grade)
    sc['model']=KEY+'_attached'
    if MODEL.stem.endswith('_g2'):
        sc.frame_end=864
        sc.render.fps=24
        sc['grade']=2
        sc['tech_level']=6
    core=instance(sc,DEST.parents[1]/key/(key+'.blend'),'Polymer Works',(0,0,0))
    bay=instance(sc,MODEL,'Rubber and Curing',(-40,-30,0))
    fits=verify(bay,core)
    glass=bay['Window glass']
    mix=next(n for n in glass.data.materials[0].node_tree.nodes if n.type=='MIX_SHADER')
    assert mix.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT' and mix.inputs[0].default_value<.1
    from mathutils import Matrix
    from mathutils.bvhtree import BVHTree
    def surface(ob,matrix):
        return BVHTree.FromPolygons([matrix@v.co for v in ob.data.vertices],
                                    [p.vertices[:] for p in ob.data.polygons],epsilon=.00001)
    roller=sc.objects['Rubber receiver / rollers']
    house=sc.objects['Rubber receiver / housing']
    output=bay['Rubber transfer / export belt']
    assert abs(max(p[0] for p in output.bound_box)-20)<1e-4
    assert abs(min(p[0] for p in roller.bound_box))<1e-4
    # Sample the working surfaces, excluding the higher chain guards at the sides.
    for ob in (roller,output):
        # Roller ends are at 991 mm, the rubber belt edge at 960.5 mm.
        edge=.991 if ob==roller else .9605
        z=max(p.co.z for p in ob.data.vertices if abs(abs(p.co.y)-edge)<.0001)
        assert abs(z-BELT_Z)<.005,(ob.name,z)
    for s in (-1,1):
        for v in (-30,30):
            pose=Matrix.Translation((20*s,v,0))@Matrix.Diagonal((-s,1,1,1))
            mount=pose@Matrix.Translation((-20,0,0))
            assert (mount@bay['Port_rubber_out'].location-pose@Vector((0,0,BELT_Z))).length<1e-5
            receiver=surface(house,pose)
            assert surface(output,mount).overlap(surface(roller,pose))
            for ob in core:
                if ob.type!='MESH':continue
                pts=[ob.matrix_world@Vector(pt) for pt in ob.bound_box]
                if max(q.z for q in pts)<5.15:continue
                if min(q.y for q in pts)>v+3 or max(q.y for q in pts)<v-3:continue
                if min(q.x*s for q in pts)>20 or max(q.x*s for q in pts)<16:continue
                if ob.name.startswith('Transfer station / '):
                    assert receiver.overlap(surface(ob,ob.matrix_world)),(s,v,ob.name)
                    continue
                assert not receiver.overlap(surface(ob,ob.matrix_world)),(s,v,ob.name)
    data=dict(rubber_conveyor_z_m=BELT_Z,flange_errors_mm=fits,glass_opacity_per_face=round(mix.inputs[0].default_value,3))
    (DEST/(label+'.json')).write_text(json.dumps(data,indent=2)+'\n')
    print('Verified',label,data,flush=True)
    camera(sc,'Joint',(-20,-30,1.52),(0,-.001,1),11,(1300,880))
    sc.camera.data.clip_start=239.05
    camera(sc,'Handoff',(-22.12,-30,6.42),(-.55,-1,.69),16.6,(1580,1090))
    camera(sc,'Courtyard',(-35,-29,10.5),(.69,-.54,1.16),94,(1680,1320))
    camera(sc,'Plant',(-19,-2,10),(.41,-1,1.26),140,(1870,1810))
    if grade==2:camera(sc,label,(-19,-2,10),(.41,-1,1.26),140,(1870,1810))
    else:camera(sc,label,(-16,-4,12),(-.82,-1,1.39),159,(1930,1740))
    save(DEST/(label+'.blend'))
    assert all(lib.filepath.startswith('//') and not lib.is_missing for lib in bpy.data.libraries)
    if 'check_fit' in args:return
    render(sc,label)
    if grade==1 or MODEL.stem.endswith('_g2'):
        render(sc,'Handoff')
        if grade==1:render(sc,'Plant')
        render(sc,'Joint')
        render(sc,'Courtyard')

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if 'g2' in args:
        select_g2()
        VIEWS[4]=('Lines',(10,-14.4,8.4),(1,-.38,.53),36,(1660,1270))
        VIEWS[5]=('Racks',(16,16.12,5.6),(1,-.28,.32),34,(1600,950))
        VIEWS.extend([('Presses',(4.2,15.24,8.7),(.89,.18,.68),34,(1580,1260)),
                      ('Extruders',(-12.2,-21.83,16),(.94,-.53,.31),32,(1340,1510)),
                      ('Glass',(-11,4,8.2),(1,-.1,.115),40,(1580,930))])
    DEST.mkdir(parents=True,exist_ok=True)
    if 'build' in args:build()
    if 'joint' in args:
        bpy.ops.wm.open_mainfile(filepath=str(DEST/'Attached-G2.blend'))
        render(bpy.context.scene,'Joint')
    if 'review' in args or any(name in args for name,*_ in VIEWS):
        bpy.ops.wm.open_mainfile(filepath=str(MODEL))
        sc=bpy.context.scene
        for name,*_ in VIEWS:
            if 'review' in args or name in args:render(sc,name)
    if 'attached' in args or 'check_fit' in args:
        for grade in ((2,) if 'g2' in args else (1,2)):attach(grade)
