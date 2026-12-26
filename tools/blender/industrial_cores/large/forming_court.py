"""Build the approved forming & drawing attachment and a mounted comparison scene.
blender -b -t 7 --python-exit-code 1 --python tools/blender/industrial_cores/large/forming_court.py -- yard attached joint detail
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fabrication import *
from factory_court import append
import forming_transfer as output
import factory_stock, forming_machines as machines, forming_hall as shell

KEY='forming_drawing'
PLAN.append(dict(id=KEY,grades=[[3]],plot=[40,60,40],motion='Press, roll and draw'))
DEST=CORE.parent/'forming-and-drawing'
UNIT=DEST/'forming-and-drawing.blend'
FULL=DEST/'attached.blend'
VIEWS={
 'yard':((0,0,12.7),(.36,-1,.421),63,(2112,1780)),
 'detail':((0,-11,4),(.78,-1,.594),54,(2020,1390)),
 'attached':((-20,0,6),(-.365,-1,1.04),121,(2216,2216)),
 'joint':((-20,30,2),(-.67,-1,.69),15,(1720,1260)),
 'outfeed':((4.1,1.74,1.9),(.152,-1,1.673),34,(2048,1024)),
 'release':((8.17,2.36,2.02),(.129,-1,1.723),14.56,(1800,1070)),
 'line':((-26,29,11),(.055,-1,.784),76,(1920,1620)),
}

def apron(m):
    m.group('Expansion joints')
    m.box(0,0,0,40,60,.086,'mortar')
    for i in range(10):
        for j in range(15):m.box(i*4-18,j*4-28,.083,3.982,3.982,.027,m.vary('paving'),.007)
    m.group('Apron markings')
    for a,b,c,d in [(-10.96,16.88,-26.26,-16.29),(-5.12,13.127,-11.85,-1.971),
                    (-11.42,-5.39,-10.12,-4.49),(-11.265,-6.32,9.624,19.513),
                    (-7.61,3.,14.81,22.311),(5.93,17.06,14.81,22.311)]:
        for u in (a,b):m.box(u,(c+d)/2,.11,.129,d-c,.013,'gantry')
        for v in (c,d):m.box((a+b)/2,v,.11,b-a,.126,.013,'gantry')
    for s in SIDES:m.box(16.71,2.82*s,.11,6.4,.119,.014,'gantry')
    for y in (-27.9,9.82):
        for x in (-6.,12.4):
            m.box(x,y,.11,3.06,.817,.039,'ironcast')
            for j in range(25):m.box(x-1.45+j*.12,y,.149,.052,.782,.027,'galv')

def cameras(sc,names):
    for name in names:view(sc,name,*VIEWS[name])

def create():
    m=Studio(KEY,1);m.stock=[]
    apron(m)
    shell.store(m)
    shell.hall(m)
    machines.press(m,-2.91,19.72,1)
    machines.press(m,10.71,19.72,2)
    machines.strip_feed(m)
    machines.rolling_mill(m,3.97,-6.471)
    machines.blanks(m)
    machines.drawing(m)
    output.outfeed(m)
    n=m.finish()
    steel();finish()
    for key in ('winding','glint','copper'):
        mat=matcache[key]
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Metallic'].default_value=.81
        bs.inputs['Roughness'].default_value=.236
        bs.inputs['Anisotropic'].default_value=.36
    tris,stock=factory_stock.install(m)
    assert stock==dict(wire=18,flexible_alloy=18)
    sc=bpy.context.scene
    sc['model']=KEY;sc['technology']=3
    sc['footprint_m']=[40,60];sc['triangles']=n+tris
    for key,p in [('Port_transfer',(20,0,1.52)),('Wing_outer',(-15.7,0,6)),('Wing_end',(0,23,10))]:
        o=bpy.data.objects.new(key,None)
        sc.collection.objects.link(o)
        o.location=p;o.empty_display_size=.14
    bpy.context.view_layer.update()
    unit=list(sc.objects)
    for axis,(lo,hi) in enumerate([(-20,20.003),(-30,30),(-.001,40)]):
        points=[((o.matrix_world@Vector(p))[axis],o.name) for o in unit if o.type=='MESH' for p in o.bound_box]
        print('Range',min(points),max(points),flush=True)
        assert min(points)[0]>=lo and max(points)[0]<=hi
    studio(m,sc,DEST,True,setup_only=True)
    sc.cycles.transparent_max_bounces=12
    sc.cycles.samples=9
    cameras(sc,['detail','release','outfeed','yard'])
    core=append(sc,CORE,'Reference')
    bpy.context.view_layer.update()
    # Check the stock roof at each frame interval and across the fall.
    roof=sc.objects['Stock shed roof']
    for j in range(6):
        for u in (-19.4,-16.,-12.1):
            hit,p,normal,_=roof.ray_cast(Vector((u,-25.72+j*6.86,12)),Vector((0,0,-1)))
            assert hit and normal.x<-.2 and normal.z>.96 and abs(p.z-(7.382+(u+19.718)*1.72/7.915))<.17
    assert all(v.co.y>28 for v in sc.objects['Window glass'].data.vertices)
    probes=[((j-13)*37.92/27,28.81,16.99) for j in range(27)]
    fixed=[o for o in unit if not o.name.startswith('Carrier ')]
    results=validate(sc,fixed,core.objects,outboard=True,panes=probes,clearance=29.84)
    results.update(roof_samples=18,triangles=n+tris,display_goods=stock,clear_path_test_depth_m=29.84)
    for good in stock:
        meshes={o.data for o in unit if o.get('catalog_good')==good}
        assert len(meshes)==1 and next(iter(meshes)).color_attributes.active_color
    results['shared_stock_meshes']=len(stock)
    (DEST/'checks.json').write_text(json.dumps(results,indent=2)+'\n')
    print('Verified',results,flush=True)
    for ob in list(core.objects):bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.collections.remove(core)
    output.motion(sc)
    save(UNIT)
    bpy.ops.wm.open_mainfile(filepath=str(CORE))
    sc=bpy.context.scene
    unit=append(sc,UNIT,'Forming and Drawing')
    origin=bpy.data.objects.new('West north',None)
    sc.collection.objects.link(origin)
    origin.location=(-40,30,0)
    for ob in unit.objects:ob.parent=origin
    bpy.context.view_layer.update()
    assert (sc.objects['Port_transfer'].matrix_world.translation-sc.objects['Station_west_north'].matrix_world.translation).length<.0001
    sc['model']='manufacturing_with_forming'
    sc.render.fps=output.FPS
    sc.frame_start=1;sc.frame_end=output.FRAMES
    sc.frame_set(output.SHOW)
    cameras(sc,['joint','line','attached'])
    save(FULL)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    DEST.mkdir(exist_ok=True)
    if 'render' not in args:create()
    for name in args:
        if name not in VIEWS:continue
        path=UNIT if name in ('yard','detail','outfeed','release') else FULL
        if bpy.data.filepath!=str(path):bpy.ops.wm.open_mainfile(filepath=str(path))
        sc=bpy.context.scene
        sc.frame_set({'release':84,'outfeed':96,'joint':151}.get(name,output.SHOW))
        sc.camera=sc.objects[name]
        sc.render.resolution_x,sc.render.resolution_y=VIEWS[name][-1]
        sc.render.resolution_percentage=40 if 'draft' in args else 100
        sc.cycles.samples=2 if 'draft' in args else 9
        sc.cycles.transparent_max_bounces=12
        dest=Path('/private/tmp/forming-preview') if 'draft' in args else DEST
        sc.render.filepath=str(dest/(name+'.png'))
        bpy.ops.render.render(write_still=True)
