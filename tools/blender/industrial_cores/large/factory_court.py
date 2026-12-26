"""Build the west-north templates and both mirrored halves of the factory.
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/factory_court.py -- yard plan full
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fabrication import *
import assembly_court, factory_stock
DEST=CORE.parent/'mechanical-assembly'
FILES=[OUT/'outboard.blend',DEST/'mechanical-assembly.blend']
COMBINED=DEST/'brackets.blend'
PLAN.append(dict(id='mechanical_assembly',grades=[[3]],plot=[40,60,40],motion='Index table'))
VIEWS={
 'yard':((0.,0.,6.),(.21,-1,.571),65,(2048,1664)),
 'stock':((2,-21,1.6),(.24,-1,.72),36,(1900,960)),
 'machining':((0.,0.,5.),(.24,-1,.55),65,(1820,1470)),
 'plan':((0,0,4),(0,-.006,1),130,(1880,1880)),
 'full':((0,0,5),(.29,-1,1.58),162,(2200,2020)),
}

def machining(m):
    foundation(m);shops(m);roofs(m);yard(m,show_goods=True)
    # The former outside transfer opening becomes a pedestrian and service door.
    m.group('Service portal')
    m.box(19.5,0,4.37,.31,6.34,6.03,'ivory')
    for j in range(30):m.box(19.5,(j-14.5)*.21,4.37,.35,.047,6.03,'ivory')
    m.box(19.5,0,4.16,.39,6.36,.24,'gun')
    for q in SIDES:
        m.box(19.5,q*2.67,.11,.31,.98,4.07,'workBrick')
        m.box(19.5,q*2.15,.11,.47,.21,4.12,'gantry')
    for j in range(6):m.box(19.5,0,3.49+.117*j,.143,4.16,.097,'galv')
    # Reflect prior shop geometry, keeping bevels, local pivots and outside normals.
    for data in m.parts.values():
        data.vertices=[(-x,y,z) for x,y,z in data.vertices]
        data.faces=[tuple(reversed(face)) for face in data.faces]
    for key,(x,y,z) in m.pivots.items():m.pivots[key]=(-x,y,z)
    for ob in bpy.context.scene.objects:ob.location.x*=-1
    # Short receiving bed terminates before the travelling crane rail.
    transfer(m,17.92,False)
    for x,part in [(12.62,'moving_parts'),(.54,'vessel')]:
        for y in (5.54,8.05):
            factory_stock.place(m,part,x,y,1.445,2.62,2.06,1.68,1)

def mount_camera(sc,name):
    p,d,w,size=VIEWS[name]
    view(sc,name,p,d,w,size)

def build_unit(i):
    model=['machining_attachment','mechanical_assembly'][i]
    m=Studio(model,1)
    m.stock=[]
    (assembly_court.build if i else machining)(m)
    tris=m.finish()
    steel();finish()
    display_tris,counts=factory_stock.install(m)
    tris+=display_tris
    sc=bpy.context.scene
    sc['model']=model
    sc['technology']=3
    sc['footprint_m']=[40,60]
    sc['triangles']=tris
    mat=matcache['clear']
    mat.diffuse_color=(.43,.69,.78,.16)
    for n in mat.node_tree.nodes:
        if n.type=='BSDF_TRANSPARENT':n.inputs[0].default_value=(.93,.968,.985,1)
        if n.type=='MIX_SHADER':n.inputs[0].default_value=.057
    for k,c,power in [('lamp',(1,.773,.48,1),7),('brightarc',(.34,.71,1,1),22)]:
        if k in matcache:
            b=matcache[k].node_tree.nodes.get('Principled BSDF')
            b.inputs['Emission Color'].default_value=c
            b.inputs['Emission Strength'].default_value=power
    for key,mat in matcache.items():
        if key.startswith('vesselplate'):
            bs=mat.node_tree.nodes.get('Principled BSDF')
            bs.inputs['Metallic'].default_value=.68
            bs.inputs['Roughness'].default_value=.361
    for key,p in [('Port_transfer',(20,0,1.52)),('Wing_outer',((-15.9 if i else -13),0,5)),('Wing_end',(0,23,9))]:
        ob=bpy.data.objects.new(key,None)
        sc.collection.objects.link(ob)
        ob.location=p
        ob.empty_display_size=.13
    bpy.context.view_layer.update()
    unit=list(sc.objects)
    for axis,(a,b) in enumerate([(-20,20.003),(-30,30),(-.001,40)]):
        points=[((o.matrix_world@Vector(p))[axis],o.name) for o in unit if o.type=='MESH' for p in o.bound_box]
        print(model,min(points),max(points),flush=True)
        assert min(points)[0]>=a and max(points)[0]<=b
    studio(m,sc,DEST,True,setup_only=True)
    sc.cycles.samples=8;sc.cycles.transparent_max_bounces=12
    if i:mount_camera(sc,'stock')
    mount_camera(sc,'yard' if i else 'machining')
    save(FILES[i])
    core=append(sc,CORE,'Reference')
    bpy.context.view_layer.update()
    results=validate(sc,unit,core.objects,outboard=True,assembly=bool(i))
    results['triangles']=tris
    results['display_goods']=counts
    (FILES[i].parent/'outboard-checks.json').write_text(json.dumps(results,indent=2))
    print('Verified',model,results,flush=True)

def append(sc,path,name):
    c=bpy.data.collections.new(name);sc.collection.children.link(c)
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        dst.objects=[k for k in src.objects if k not in ['Ground','Day','Front strip','Silver rim','Skylight']]
    for o in dst.objects:
        if o.type in ['MESH','EMPTY'] or (o.type=='LIGHT' and o.name.startswith(('Shop strip','Welding arc'))):c.objects.link(o)
    return c

def site():
    bpy.ops.wm.open_mainfile(filepath=str(CORE))
    sc=bpy.context.scene
    for y,i in [(30,1),(-30,0)]:
        template=append(sc,FILES[i],'Northwest' if i else 'Southwest')
        for sx in (1,-1):
            parent=bpy.data.objects.new(('West' if sx==1 else 'East')+(' north' if i else ' south'),None)
            sc.collection.objects.link(parent)
            parent.location=(-40*sx,y,0)
            parent.scale=(sx,1 if i else -1,1)
            if sx==1:
                for o in template.objects:o.parent=parent
            else:
                c=bpy.data.collections.new('Northeast' if i else 'Southeast')
                sc.collection.children.link(c)
                for o in template.objects:
                    cp=o.copy();c.objects.link(cp);cp.parent=parent
    sc['model']='enclosed_manufacturing'
    mount_camera(sc,'plan');mount_camera(sc,'full')
    bpy.context.view_layer.update()
    save(COMBINED)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    DEST.mkdir(exist_ok=True)
    if 'render' not in args:
        if 'onlyB' not in args:build_unit(0)
        build_unit(1)
        site()
    for name in args:
        if name not in VIEWS:continue
        path={'stock':FILES[1],'yard':FILES[1],'machining':FILES[0]}.get(name,COMBINED)
        if bpy.data.filepath!=str(path):bpy.ops.wm.open_mainfile(filepath=str(path))
        sc=bpy.context.scene
        sc.camera=sc.objects[name]
        sc.render.resolution_x,sc.render.resolution_y=VIEWS[name][-1]
        sc.render.resolution_percentage=42 if 'draft' in args else 100
        sc.cycles.samples=2 if 'draft' in args else 8
        sc.cycles.transparent_max_bounces=12
        dest=Path('/private/tmp/bracket-review') if 'draft' in args else DEST
        sc.render.filepath=str(dest/(name+'.png'))
        bpy.ops.render.render(write_still=True)
