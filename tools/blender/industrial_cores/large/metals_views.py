"""Identical detail cameras for both metal refinery studies."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
VIEWS={
    'profile':((.36,-1,.275),(0,-2,9.5),85),
    'crane':((.42,-1,.495),(-6.23,-46.78,11.94),17.85),
    'lift':((-.32,-1,.241),(-7,-46.78,5.26),10.65),
    'access':((.729,-1,.36),(14.18,-56.36,6.31),15.44),
    'cells':((.4,-1,1.41),(-8.6,-52.3,2.27),13.46),
    'busbars':((.436,-1,.47),(6.3,-55.6,1.87),12.88),
    'door':((.18,-1,.105),(-7.01,-10.89,3.41),7.52),
    'facade':((-.12,-1,.233),(-7.011,-10.89,10.23),23.72),
    'roof':((-.63,1,.65),(-6.85,8.1,17.31),42.9),
    'hot':((.1,-1,.106),(6.08,-4.6,6.34),14.6),
    'exhaust':((.915,-.49,.51),(11.59,4.89,10.4),31.1),
    'channel':((.17,-.26,1),(10,-5,2.6),58.6),
    'tap':((.74,-1,.54),(7.32,-5.13,3.92),12.61),
    'outlet':((1,-.62,.48),(17,-28.94,1.98),11.52),
    'collector':((.55,1,.342),(8.84,51.67,7.46),23.4),
    'silos':((.61,-1,.44),(1.31,37.6,12.09),39.5),
    'shop':((-.64,1,.54),(-8.31,51.12,6.5),24.8),
    'transfer':((.8,.54,.68),(10.54,40.9,15.19),17.8),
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
    for name in names:
        hidden=[]
        # Remove foreground equipment in matched inspection views.
        cutoff={'door':-13.6,'facade':-13.6,'hot':-11.44,'silos':28.08}.get(name)
        if name in ('tap','channel'):cutoff=-13.6
        if cutoff is not None:
            # Glazing from several buildings and both crane cabs shares a mesh.
            # Filter by pane on a temporary copy so hidden equipment leaves no glass.
            import bmesh
            originals={}
            for key in ('Window glass','Recessed sashes','Stone and concrete reveals'):
                glass=sc.objects.get(key)
                if glass is None:continue
                originals[glass]=glass.data
                glass.data=glass.data.copy()
                bm=bmesh.new()
                bm.from_mesh(glass.data)
                bmesh.ops.delete(bm,geom=[v for v in bm.verts if (glass.matrix_world@v.co).y<cutoff],context='VERTS')
                bm.to_mesh(glass.data)
                bm.free()
            for ob in (() if name in ("tap","channel") else sc.objects):
                if ob.type!='MESH' or ob.hide_render or ob.name in ('Ground','Expansion joint slab'):continue
                if max(v[1]+ob.location.y for v in ob.bound_box)<cutoff or ob.name.startswith(('Services /','Transfer station','Manifold hardware','Cell bay','Crane runway')):
                    ob.hide_render=True
                    hidden.append(ob)
        if name in ('channel','tap'):
            # Look through the bay roof and crane superstructure to trace the full route.
            for ob in sc.objects:
                if ob.type=='MESH' and ob.name.startswith(('Dry bay','Extraction hood','Exhaust header','Crane runways','Travelling bridge','Operator cab','Crab and twin drums','Cell bay / lifting spreader','Services / east')):
                    ob.hide_render=True
                    hidden.append(ob)
        sc.cycles.samples=9 if name=='profile' else 4
        scale=2 if name=='profile' else 1
        sc.render.resolution_x=940*scale
        sc.render.resolution_y=scale*{'channel':1650,'profile':575,'crane':708,'access':838,'busbars':681,'roof':754,'exhaust':797,'silos':715}.get(name,940)
        sc.camera=sc.objects[name]
        sc.render.filepath=str(Path(bpy.data.filepath).with_name(name+'.png'))
        bpy.ops.render.render(write_still=True)
        for ob in hidden:ob.hide_render=False
        if cutoff is not None:
            for glass,original in originals.items():
                cropped=glass.data
                glass.data=original
                bpy.data.meshes.remove(cropped)
