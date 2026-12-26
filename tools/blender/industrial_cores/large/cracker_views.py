"""Identical detail cameras for both petrochemical studies."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
VIEWS={
    'profile':((.29,-1,.54),(0,-9,17),91,0),
    'stacks':((.52,-1,.42),(8.5,-17,34.1),25,0),
    'shoulders':((.46,-1,.5),(8.5,-17,20),21.8,0),
    'stairs':((.18,-1,.33),(0,-24,11.7),32,0),
    'racks':((1,-.4,.55),(15.6,-17.5,7.2),18.5,0),
    'coolers':((.37,-1,.58),(8.24,-54.65,2.9),19.9,0),
    'drives':((.4,-1,.38),(0,-46.83,2.45),11.65,1),
    'receivers':((.85,-1,.64),(10.12,-38.65,3.12),16.3,1),
    'columns':((-.9,-.49,.48),(-9.32,17.75,20),33,0),
    'separation':((1,.12,.55),(8.79,34.59,4.3),22.6,0),
    'workshop':((.5,1,.56),(8.97,49.64,6.6),20.2,0),
    'pipeway':((-.18,1,.82),(0,31,10),37,0)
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
        cam.clip_start=.1
        cam.ortho_scale=width
        normal=Vector(direction).normalized()
        obj.location=Vector(center)+normal*200
        obj.rotation_euler=(-normal).to_track_quat('-Z','Y').to_euler()
if __name__=='__main__':
    sc=bpy.context.scene
    mount(sc)
    sc.render.resolution_x=940
    sc.cycles.samples=4
    for name in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else VIEWS):
        hidden=[]
        if name in ('drives','receivers'):
            for ob in sc.objects:
                if ob.type!='MESH' or ob.hide_render:continue
                if ob.name.startswith(('Air cooler','Fan deck','Cooler ')) or (name=='receivers' and ob.name.startswith('Turbo compressor')):
                    ob.hide_render=True
                    hidden.append(ob)
        sc.render.resolution_y={'drives':592,'stairs':748,'racks':672}.get(name,940)
        sc.camera=sc.objects[name]
        sc.render.filepath=str(Path(bpy.data.filepath).with_name(name+'.png'))
        bpy.ops.render.render(write_still=True)
        for ob in hidden:ob.hide_render=False
