"""Fixed review views, including both ends of the open truss roof."""
from mathutils import Vector
import bpy, os

VIEWS={
    'front':((.446,-1,.342),(0,-.7,6.8),99,1.75),
    'floor':((.292,-1,1.16),(0,-14,4.91),75,1.05),
    'profile':((.377,-1,.28),(0,-.7,6.65),90,1.79),
    'detail':((.334,-1,.493),(0,-44,5.7),42.5,1.44),
    'turning':((.277,-1,.331),(1,-49,2.48),20.92,1.94),
    'assembly':((.407,-1,.701),(.2,-6,3.98),24.82,1.14),
    'dispatch':((.537,1,.517),(0,46,6),49,1.49),
    'roof':((.593,1,.73),(0,29,11.8),54,1.33),
    'office':((-.748,-1,.47),(12,3,3.93),18,1.32),
    'station':((1,-.49,.271),(19.8,-30,3.12),12.11,1.35),
    'infeed':((.242,-1,.31),(6.79,-56.6,9.93),24.1,.70),
    'race':((-.565,-1,1.12),(6.8,-22,17),66,1.0),
    'head':((.181,-1,.456),(9.69,13,17.93),25.6,1.56),
    'bridge':((.257,-1,.36),(-.1,-47,10.78),35,1.86),
    'exterior':((.633,-1,.98),(0,-.2,7.2),125,1.22),
    'drains':((.92,1,.454),(17,43,10),16,1.17),
    'valley':((-.613,1,.625),(0,43.6,11.51),12.174,1.35),
    'upper':((.864,1,.53),(11.11,42.5,15.54),10.291,1.384),
    'pitch':((0,1,.032),(0,44,14.4),44.6,2.32),
    'frame':((.47,-1,.664),(0,-39,15),51,1.42),
}

def mount(scene):
    for name,(view,center,width,aspect) in VIEWS.items():
        obj=scene.objects.get(name)
        if not obj:
            obj=bpy.data.objects.new(name,bpy.data.cameras.new(name))
            bpy.data.collections['Review studio'].objects.link(obj)
        n=Vector(view).normalized()
        obj.location=Vector(center)+n*240
        obj.rotation_euler=(-n).to_track_quat('-Z','Y').to_euler()
        obj.data.type='ORTHO'
        obj.data.clip_end=269 if name=='pitch' else 500
        # Close inspection cameras look from inside the truss grid.
        obj.data.clip_start={'assembly':224,'office':227,'bridge':226}.get(name,.1)
        obj.data.ortho_scale=width
    configure(scene,'front',False)

def outputs(scene,draft):
    return os.environ.get('FACTORY_VIEWS','front infeed race head station pitch frame roof rear drains valley upper strategy turning assembly bridge detail floor dispatch office exterior profile').split()

def configure(scene,name,draft):
    # Isolate equipment for these two close-ups. Keep the complete frame
    # visible in the saved scene and all overall inspection views.
    scene.objects['Machining hall / open roof frame'].hide_render=name in ('assembly','bridge')
    for ob in scene.objects:
        if ob.name.startswith(('Lift /','Import /','Overhead /')):
            ob.hide_render=name in ('turning','bridge')
    aspect=VIEWS[name][3] if name in VIEWS else 1
    w=(1300 if draft else 2800) if name in ('front','profile') else (812 if draft else 1520)
    scene.render.resolution_x=w
    scene.render.resolution_y=round(w/aspect)
    scene.cycles.samples=2 if draft else (8 if name in ('front','profile') else 5)

if __name__=='__main__':
    # Re-render the saved file's selected inspection cameras without rebuilding geometry.
    from pathlib import Path
    sc=bpy.context.scene
    assert sc['model']=='manufacturing'
    for name in outputs(sc,False):
        configure(sc,name,False)
        sc.camera=sc.objects[name]
        sc.render.filepath=str(Path(bpy.data.filepath).with_name(name+'.png'))
        bpy.ops.render.render(write_still=True)
