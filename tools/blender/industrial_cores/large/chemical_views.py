"""Identical detail cameras for both chemical plant studies."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
VIEWS={
    'profile':((.38,-1,.472),(0,-4,10),87),
    'terraces':((1,-.29,.54),(0,31.7,10.94),71),
    'roof':((.62,-1,1.16),(0,31.7,12.14),64),
    'cooling':((.32,-1,.56),(.28,12.9,7.78),37.5),
    'electrical':((.41,-1,.78),(-2,26.5,12.5),31),
    'offices':((.72,-1,.647),(2,45.7,18.4),38),
    'feeds':((.39,-1,.23),(10.94,5,4.87),14.2),
    'rearfeeds':((-.64,1,.31),(-10.7,58,3.7),14),
    'presses':((.46,-1,.46),(-5.0,-49,2),27.8),
    'cabin':((.57,-1,.41),(11.25,-52.25,2.8),17.3),
    'reactors':((1,-.48,.477),(11.74,-22.79,6.022),17.25),
    'dosing':((.52,-1,.625),(7.92,-22.56,13.09),15),
    'scrubbers':((.45,-1,.338),(0,-34.36,8.21),33.1),
    'access':((.6,-1,.419),(12,-33.78,4.59),12.2)
}
def mount(scene):
    stage=bpy.data.collections['Review studio']
    for name,(direction,center,width) in VIEWS.items():
        obj=scene.objects.get(name)
        if obj is None:
            obj=bpy.data.objects.new(name,bpy.data.cameras.new(name))
            stage.objects.link(obj)
        cam=obj.data
        cam.type='ORTHO'
        cam.clip_end=500
        cam.clip_start=.1
        cam.ortho_scale=width
        normal=Vector(direction).normalized()
        obj.location=Vector(center)+normal*200
        obj.rotation_euler=(-normal).to_track_quat('-Z','Y').to_euler()
if __name__=='__main__':
    sc=bpy.context.scene
    mount(sc)
    names=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(VIEWS)
    if '--save-cameras' in names:
        names.remove('--save-cameras')
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
    sc.render.resolution_x=940
    sc.cycles.samples=4
    for name in names:
        hidden=[]
        # Inspect the short gap between the pipe rack and the first terrace.
        if name=='feeds':
            for ob in sc.objects:
                if ob.type!='MESH' or ob.hide_render or ob.name in ('Ground','Expansion joint slab'):continue
                if max(v[1]+ob.location.y for v in ob.bound_box)<2 or ob.name.startswith(('Services /','Transfer station','Manifold hardware','Agitation line','Batch line','Supply returns','Bridge supports','Dosing floor')):
                    ob.hide_render=True
                    hidden.append(ob)
        sc.render.resolution_y={'terraces':583,'feeds':748,'rearfeeds':727,'access':716}.get(name,940)
        sc.camera=sc.objects[name]
        sc.render.filepath=str(Path(bpy.data.filepath).with_name(name+'.png'))
        bpy.ops.render.render(write_still=True)
        for ob in hidden:ob.hide_render=False
