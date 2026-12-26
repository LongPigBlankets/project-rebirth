"""Matched inspection cameras allow the two source scenes to be compared at equal scale."""
from pathlib import Path
import sys,bpy,json,math
from mathutils import Matrix
from mathutils import Vector

VIEWS={
    'dock':((-.42,1,.284),(-5.127,56.74,4.126),24.51),
    'loading':((-.797,1,.521),(-6.228,61.17,4.133),30.86),
    'portal':((.09,-1,.125),(7.56,5,2.71),10.28),
    'tanks':((.46,-1,.62),(5,-44.6,8.37),26),
    'pumps':((.525,-1,.291),(.15,-55.67,2.95),13.41),
    'station':((1,-.49,.51),(18,-30,2.74),10.81),
    'hall':((-.66,1,.55),(-4.91,46.83,9.71),40.4),
    'reactors':((.86,-.93,.43),(7.56,5,30.07),22.5),
    'separator':((1,-.34,.36),(14.89,10.15,16.81),20.15)
}

def mount(scene,names=None):
    stage=bpy.data.collections['Review studio']
    for name,(direction,center,width) in VIEWS.items():
        if name in scene.objects or (names is not None and name not in names):continue
        cam=bpy.data.cameras.new(name)
        cam.type='ORTHO'
        cam.clip_end=500
        if name=='portal':cam.clip_start=196.52  # Section behind the access ladder
        cam.ortho_scale=width
        obj=bpy.data.objects.new(name,cam)
        stage.objects.link(obj)
        normal=Vector(direction).normalized()
        obj.location=Vector(center)+normal*200
        obj.rotation_euler=(-normal).to_track_quat('-Z','Y').to_euler()

def stage_vehicles(scene,*,approach_x=-8.54):
    """Use full-size game meshes for the inspection shot only."""
    root=Path(__file__).resolve().parents[4]
    pads=json.loads(scene['dispatch'])
    def slab(name,x,y,z,w,d,h,k):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2))
        o=bpy.context.object
        o.name=name
        o.scale=(w,d,h)
        mat=next((m for m in bpy.data.materials if m.name.split(':')[0]==k),None)
        if mat:o.data.materials.append(mat)
    metal=scene['model']=='metals_g2'
    slab('Approach',0 if metal else approach_x,70,.0,14.7,20,.109,'paving')
    for name,model in [('lorry','trailer_trucks/flatbed_regular'),('pickup','pickups/pickup_regular')]:
        before=set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(root/'assets/vehicles'/(model+'.glb')))
        bpy.context.view_layer.update()
        parts=[ob for ob in bpy.data.objects if ob not in before]
        meshes={ob:ob.matrix_world.copy() for ob in parts if ob.type=='MESH' and ob.name.endswith('_near')}
        assert len(meshes)==(14 if name=='lorry' else 17)
        for ob in parts:
            if ob not in meshes:bpy.data.objects.remove(ob,do_unlink=True)
        x,stop,top=pads[name]['point']
        base=top-pads[name]['bed_m']
        pts=[world@v.co for ob,world in meshes.items() for v in ob.data.vertices]
        length=max(p.y for p in pts)-min(p.y for p in pts)
        width=max(abs(p.x) for p in pts)*2
        assert width<3.6
        if metal:
            tx,ty,tz=pads[name]['hook_target']
            # The central 1.03 x 1.42 m bundle must be inside both cargo beds.
            rear=stop+.007
            if name=='lorry':
                trailer=[world@v.co for ob,world in meshes.items() if ob.name=='Trailer_near'
                         for v in ob.data.vertices]
                front=rear+max(p.y for p in pts)-min(p.y for p in trailer)
                assert front<60,front
                print('Trailer inside apron, forward end',round(front,3),flush=True)
                assert rear+.12<ty-.71<ty+.71<rear+11.46
            else:
                assert rear+length<60 and rear+.18<ty-.71<ty+.71<rear+2.23
            assert abs(x-tx)<.001 and abs(top-tz)<.001
        for side in [-1,1]:
            guide=(2.13 if name=='lorry' else 1.68) if metal else 1.84
            slab('Guide',x+side*guide,60+length/2,.11,.083,length,.009,'ivory')
        # In the imported GLBs the cab faces -Y. The rear extremity touches the buffers.
        pos=Matrix.Translation((x,stop+max(p.y for p in pts)+.007,base-min(p.z for p in pts)))@Matrix.Rotation(math.pi,4,'Z')
        for ob,world in meshes.items():
            ob.parent=None
            ob.matrix_world=pos@world
        print('Vehicle fit',name,round(length,3),round(width,3),round(top-base,3),flush=True)
        bpy.context.view_layer.update()
        # Check the final contact pose against the physical dispatch assemblies.
        from mathutils.bvhtree import BVHTree
        deps=bpy.context.evaluated_depsgraph_get()
        def tree(ob):
            geo=ob.evaluated_get(deps)
            return BVHTree.FromPolygons([geo.matrix_world@v.co for v in geo.data.vertices],[f.vertices[:] for f in geo.data.polygons])
        near=[ob for ob in scene.objects if ob.type=='MESH' and ob.name.startswith('Dispatch /') and
              max(v[1] for v in ob.bound_box)>stop and min(v[0] for v in ob.bound_box)<x+width/2 and max(v[0] for v in ob.bound_box)>x-width/2]
        obstacles={ob:tree(ob) for ob in near}
        for ob in meshes:
            if min((ob.matrix_world@Vector(v)).y for v in ob.bound_box)>60:continue
            part=tree(ob)
            for other,geom in obstacles.items():
                assert not part.overlap(geom),(ob.name,other.name)
        if metal:
            from metals_dispatch import stage_hook
            vehicle=[tree(ob) for ob in meshes]
            for clearance in (.5,.25,.1,.025):
                stage_hook(scene,name,clearance)
                block=tree(scene.objects['Dispatch / spreader'])
                assert not any(block.overlap(body) for body in vehicle),(name,clearance)
            stage_hook(scene,'lorry',4.593-pads['lorry']['point'][2])
        print('Dispatch clearance passed',name,flush=True)

def render(scene,path,names=None):
    scene.render.resolution_x=scene.render.resolution_y=1080
    scene.cycles.samples=7
    cameras=list(names or VIEWS)
    # Render in the empty scene first. No parked vehicles are saved to the plant.
    for name in sorted(cameras,key=lambda k:k=='loading'):
        if name=='loading':stage_vehicles(scene)
        scene.render.resolution_x=1560 if name in ('dock','loading') else 1080
        scene.render.resolution_y=930 if name=='dock' else 1210 if name=='loading' else 1080
        scene.camera=scene.objects[name]
        scene.render.filepath=str(path/(name+'.png'))
        exposure=scene.view_settings.exposure
        if name=='portal':
            # View the transfer beam through the access opening, under the deck.
            scene.camera.data.clip_start=196.95
            scene.view_settings.exposure=exposure+1.18
        bpy.ops.render.render(write_still=True)
        scene.view_settings.exposure=exposure

if __name__=='__main__':
    scene=bpy.context.scene
    names=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(VIEWS)
    mount(scene,names)
    render(scene,Path(bpy.data.filepath).parent,names)
