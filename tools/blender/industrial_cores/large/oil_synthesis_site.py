"""Linked previews and mounting checks. Run blender -b --python oil_synthesis_site.py -- 1 2"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import DEST, stage, save, camera, matcache
from turbine_block import library
from check_turbine_block import ring
from mathutils import Vector, Matrix
import bpy, json

KEY='synthesis_finishing'

def instance(scene,path,name,at):
    group=bpy.data.collections.new(name)
    skip={'Ground','Silver rim','Day','Skylight','Front strip'}
    for ob in library(path,lambda key:key not in skip):
        if ob.type in ('LIGHT','EMPTY','MESH'):group.objects.link(ob)
    root=bpy.data.objects.new(name+' mount',None)
    scene.collection.objects.link(root)
    root.location=at
    root.instance_type='COLLECTION'
    root.instance_collection=group
    bpy.context.view_layer.update()
    return group.objects

def validate(core,bay):
    glass=bay['Window glass']
    mix=next(n for n in glass.data.materials[0].node_tree.nodes if n.type=='MIX_SHADER')
    assert mix.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT'
    assert mix.inputs[0].default_value<.1
    assert len(glass.data.vertices)==32
    assert sum(ob.name.startswith('Air cooler rotor') for ob in bay)==6
    results={}
    for side in (-1,1):
        for y in (-30,30):
            name=('west' if side<0 else 'east')+('_south' if y<0 else '_north')
            # Match the east-west reflection applied by the in-game works viewer.
            pose=Matrix.Translation((side*40,y,0))@Matrix.Diagonal((-side,1,1,1))
            c=core['Station_'+name].location
            errors=[]
            for i in range(5):
                p=c+Vector((0,(i-2)*1.057,0))
                assert (pose@bay['Port_service_'+str(i)].location-p).length<.0001
                core_ring=ring(core['Transfer station / '+name],Matrix.Identity(4),p,.296,24,side)
                flange=ring(bay['Service flange '+str(i)],pose,p,.296,24,1)
                err=max(min((b-a).length for a in core_ring) for b in flange)
                assert err<.0001,(name,i,err)
                errors.append(round(err*1000,6))
            results[name]=errors
    return dict(rim_errors_mm=results,glass_opacity_per_face=round(mix.inputs[0].default_value,3))

def shot(sc,name):
    sc.camera=sc.objects[name]
    sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
    sc.render.filepath=str(DEST/(name+'.png'))
    bpy.ops.render.render(write_still=True)

def preview(grade):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    sc=stage(None)
    sc.cycles.samples=7
    sc['model']=KEY+'_attached'
    name=KEY+'_g'+str(grade)
    source='cracker' if grade==1 else 'cracker_g2'
    core=instance(sc,DEST.parent/source/(source+'.blend'),'Petrochemical Plant',(0,0,0))
    bay=instance(sc,DEST/(KEY+'.blend'),'Synthesis and Finishing',(-40,-30,0))
    report=validate(core,bay)
    print('CHECK',name,report,flush=True)
    (DEST/(name+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    camera(sc,name+'-connection',(-20,-30,2.1),(-.19,-1,.63),14,(1456,1000))
    camera(sc,name+'-detail',(-32,-29,12),(-.18,-1,.93),94,(1840,1510))
    camera(sc,name,(-16,-4,13 if grade==1 else 16),(-.48,-1,1.1),148 if grade==1 else 159,(1960,1960))
    save(DEST/('attached_'+name+'.blend'))
    assert all(lib.filepath.startswith('//') and not lib.is_missing for lib in bpy.data.libraries)
    shot(sc,name)
    if grade==1:shot(sc,name+'-detail')

def details():
    bpy.ops.wm.open_mainfile(filepath=str(DEST/(KEY+'.blend')))
    sc=bpy.context.scene
    for label,suffix in [('Tank access','stairs'),('Reactor glazing','glass')]:
        sc.camera=sc.objects[label]
        sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
        sc.render.filepath=str(DEST/(KEY+'-'+suffix+'.png'))
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(DEST/('attached_'+KEY+'_g1.blend')))
    sc=bpy.context.scene
    bpy.context.view_layer.update()
    assert all(lib.filepath.startswith('//') and not lib.is_missing for lib in bpy.data.libraries)
    # Horizontal cut above the valve wheels exposes the mating halves below both roofs.
    name=KEY+'-seam'
    camera(sc,name,(-20,-30,1.5),(0,-.001,1),9.1,(1550,1270))
    sc.camera.data.clip_start=239.06
    shot(sc,name)

if __name__=='__main__':
    for g in sys.argv[sys.argv.index('--')+1:]:
        if g=='details':details()
        else:preview(int(g))
