"""Identical detail cameras for both petroleum refinery studies."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
VIEWS={
    'crown':((.65,-1,.57),(8.38,-9.3,53.5),22.5,0),
    'bridge':((.12,-1,.24),(0,-12,34),20,0),
    'storage':((.48,-1,.45),(-5.9,-51.7,4.7),25.4,0),
    'receivers':((.055,-1,.257),(8.92,-37,3.928),15.21,6.83),
    'pumps':((-.023,-1,.149),(8.38,-24.6,3.033),15.98,2.64),
    'control':((-.45,-1,.38),(10.89,-53.66,4.2),15.5,0),
    'heaters':((-.81,1,.504),(-9.14,48.11,14.2),37.9,0),
    'coolers':((1,.65,.924),(9.6,38.3,6.62),22,0),
    'hall':((.57,1,.46),(9.12,52.91,5.3),19.9,0),
    'transfer':((-1,-.56,.414),(-8.64,19.8,14.92),37,0),
    'stairs':((.053,-1,.182),(0,-17.4,8.1),18.75,4.22),
    'profile':((.307,-1,.345),(0,-7,25),85,0)
}
def mount(scene):
    stage=bpy.data.collections['Review studio']
    for name,(direction,center,width,clip) in VIEWS.items():
        obj=scene.objects.get(name)
        if obj is None:
            obj=bpy.data.objects.new(name,bpy.data.cameras.new(name))
            stage.objects.link(obj)
        cam=obj.data
        cam.type='ORTHO'
        cam.clip_end=500
        if clip:cam.clip_start=200-clip
        cam.ortho_scale=width
        normal=Vector(direction).normalized()
        obj.location=Vector(center)+normal*200
        obj.rotation_euler=(-normal).to_track_quat('-Z','Y').to_euler()
if __name__=='__main__':
    sc=bpy.context.scene
    mount(sc)
    if '--save-cameras' in sys.argv:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
    sc.render.resolution_x=988
    sc.cycles.samples=5
    for name in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else VIEWS):
        if name=='--save-cameras':continue
        # Cut away entire foreground assemblies instead of bisecting pipes.
        hidden=[]
        if name in ('pumps','stairs','receivers'):
            sc.objects[name].data.clip_start=.1
            for ob in sc.objects:
                if ob.type!='MESH' or ob.name=='Ground':continue
                low=min(p[1]+ob.location.y for p in ob.bound_box)
                north={'receivers':-42.71,'pumps':-27.25,'stairs':-21.18}[name]
                if low<north and ob.name!='Expansion joint slab' and not ob.hide_render:
                    ob.hide_render=True
                    hidden.append(ob)
        sc.render.resolution_y={'pumps':442,'receivers':646}.get(name,988)
        sc.camera=sc.objects[name]
        sc.render.filepath=str(Path(bpy.data.filepath).with_name(name+'.png'))
        bpy.ops.render.render(write_still=True)
        for ob in hidden:ob.hide_render=False
