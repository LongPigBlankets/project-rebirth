"""G2 electric steelworks. Build from the project root with
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/build.py -- metals_g2
"""
from equipment import *
from metals_cells import cells
from metals_bridges import bridges
from metals_thermal import bath_material
from polymer_finish import station_finish, finish as metal_finish
from metals_glazed import hall_g2
from metals_arc import melt_shop, filtration
from metals_dispatch import dispatch, dock_markers


def build(m):
    cells(m)
    # Reuse the pickup position of the eleven missing cathodes on bank -7.
    bridges(m,[(-46.78,-7,True),(-33.2,7,False),(-19.62,-3,False)])
    hall_g2(m)
    bath_material()
    melt_shop(m)
    filtration(m)
    dispatch(m)
    station_finish(m)
    m.front=(1.38,-1,.665)
    m.detail=((1,-.66,.4),(9,1.8,11),42)


def finish():
    metal_finish()
    for key,shade,mix in [('clear','82AEBF',.17),('clear:1.01','638FA9',.23),
                          ('clear:1.02','638A9E',.31),('clear:1.03','82AABB',.21)]:
        mat=material(key)
        mat.diffuse_color=(*rgb(shade),.4)
        for n in mat.node_tree.nodes:
            if n.type=='BSDF_TRANSPARENT': n.inputs[0].default_value=(.79,.91,.99,1)
            if n.type=='MIX_SHADER': n.inputs[0].default_value=mix
            if n.type=='BSDF_PRINCIPLED':
                n.inputs['Base Color'].default_value=(*rgb(shade),1)
                n.inputs['Roughness'].default_value=.265
                n.inputs['Metallic'].default_value=.11


def cameras(scene,draft):
    # Frame the actual geometry, excluding the studio floor and its bounding box.
    points=[o.matrix_world@Vector(p) for o in scene.objects if o.get('assembly') for p in o.bound_box]
    scene.render.resolution_x,scene.render.resolution_y=(1260,756) if draft else (1800,1080)
    bpy.data.objects['Silver rim'].data.energy*=.29
    bpy.data.objects['Skylight'].data.energy*=.72
    scene.cycles.samples=3 if draft else 6
    scene.cycles.transparent_max_bounces=12
    for name,direction in [('front',(1.38,-1,.665)),('strategy',(1.36,-1,1.49)),('rear',(-1.4,1,.78))]:
        ob=scene.objects[name]
        rot=(-Vector(direction)).to_track_quat('-Z','Y')
        axes=list(zip(*(rot.inverted()@p for p in points)))
        ob.rotation_euler=rot.to_euler()
        ob.location=rot@Vector([.5*(min(a)+max(a)) for a in axes])+Vector(direction).normalized()*240
        ob.data.ortho_scale=1.063*max(max(axes[0])-min(axes[0]),(max(axes[1])-min(axes[1]))*5/3)
    stage=bpy.data.collections['Review studio']
    for name,direction,location,width in [('roof',(.46,-1,.77),(-6,4,25),62),
                                          ('loading',(-.215,1,.322),(0,55.3,7.77),32.8),
                                          ('pickup_loading',(-.242,1,.464),(-2.9,54.21,3.77),16.25),
                                          ('gantry',(-.34,1,.398),(0,54.81,8.1),33.3),
                                          ('process',(-1,.183,.354),(-11,33.91,10.09),36.5),
                                          ('utilities',(-1,.81,1.05),(-4,33.9,35),41),
                                          ('tapping',(1,-.26,.58),(13,-5,5),22)]:
        camera=bpy.data.cameras.new(name)
        camera.type='ORTHO'
        camera.ortho_scale=width
        camera.clip_end=600
        ob=bpy.data.objects.new(name,camera)
        stage.objects.link(ob)
        ob.location=Vector(location)+Vector(direction).normalized()*200
        ob.rotation_euler=(-Vector(direction)).to_track_quat('-Z','Y').to_euler()
    scene['review']='docs/asset-workflow/reviews/industrial-cores/large/grade-two/metal-eaf-brief.md'
    if draft:return ['loading','pickup_loading']
    if 'dispatch' in sys.argv:return ['gantry','rear','loading','pickup_loading']
    return ['gantry','rear','front','strategy','utilities','process','loading','pickup_loading']
