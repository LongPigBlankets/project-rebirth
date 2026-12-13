"""Build the two yard revisions from their installed Blender collections."""
import ast
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

base=Path(__file__).resolve().parent
mine=base.parent
repo=mine.parents[1]
bins=sys.argv[-1]=='loadout'
slug='haulage_loadout' if bins else 'mine_waste_handling'
out=base/slug
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
with bpy.data.libraries.load(str(repo/'art_source'/slug/(slug+'_g1.blend'))) as (src,dst):
    dst.collections=[next(n for n in src.collections if n.startswith('Haulage and Loadout G1 |' if bins else 'Mine Waste Handling G1 |'))]
asset=dst.collections[0];scene.collection.children.link(asset)
bpy.context.view_layer.update()
def reuse(file,names):
    defs=[n for n in ast.parse(file.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(file),'exec'),globals())
reuse(repo/'.asset-image/pickups/build_pickup.py','empty mesh box setup finish line rod slab loft')
reuse(mine/'mine-control-g1/build.py','collection material')
reuse(mine/'mine-control-g2/build.py','camera light')
def mat(prefix):
    return next(m for m in bpy.data.materials if m.name.startswith(prefix))
steel=mat('Riveted bin plate' if bins else 'Oxidised iron')
reuse(mine/'mine-control-g2/build.py','girder')
group=None
ports={ob.name:ob.matrix_world.translation.copy() for ob in asset.all_objects if ob.name.startswith('Port_')}
def trim(ob,point,normal):
    world=ob.matrix_world
    ds=[(world@Vector(v)-point).dot(normal) for v in ob.bound_box]
    if max(ds)<.00001:return
    if min(ds)>.00001:
        bpy.data.objects.remove(ob,do_unlink=True)
        return
    deps=bpy.context.evaluated_depsgraph_get()
    geo=bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    ob.modifiers.clear()
    bm=bmesh.new();bm.from_mesh(geo)
    result=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
        plane_co=world.inverted()@point,plane_no=(world.to_3x3().transposed()@normal).normalized(),dist=.00001,clear_outer=True)
    edges=[e for e in result['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
    if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
    bm.to_mesh(geo);bm.free();geo.update();ob.data=geo
if bins:
    coll=asset
    back,front=-2.21,1.82
    edge=mat('Rolled angles');bright=mat('Cut and rubbed')
    names=('Transverse concrete','Brick cross-bearing','Bearing cap','Inclined hopper','Riveted bulkhead','Rolled bulkhead','Panel seam','West bin','Front plate','Continuous coping','Bolted vertical','Plate rivet','Sloping end','Stored aggregate','Broken mineral')
    for idx,sy in [(1,-1),(3,1)]:
        cell=next(o for o in asset.all_objects if o.name.startswith('Cell '+str(idx)+' |'))
        yc=sy*5.635
        for sx,xc in [(-1,back),(1,front)]:
            dx=.82
            dy=.32 if (idx==3 and sx==-1) else .76
            a=Vector((xc-sx*dx,yc,0));b=Vector((xc,yc-sy*dy,0))
            normal=Vector((sx/dx,sy/dy,0)).normalized()
            for ob in list(cell.children):
                if ob.type=='MESH' and ob.name.startswith(names):
                    trim(ob,a,normal)
            group=cell
            bottom=1.065
            za=2.50;zb=2.50 if sx==1 else 2.28
            def up(p,z):return p+Vector((0,0,z))
            slab('Clipped corner plate',[up(a,bottom),up(b,bottom),up(b,zb),up(a,za)],-.060*normal,steel)
            girder('Diagonal crown angle',up(a,za+.012),up(b,zb+.012),.09,.064,edge)
            for t in (.08,.92):
                p=a.lerp(b,t)+normal*.023
                girder('Corner lap strap',up(p,bottom+.015),up(p,za*(1-t)+zb*t-.04),.046,.036,edge)
                for z in (1.18,1.55,1.91,2.16):
                    rod('Corner plate rivet',up(p,z),up(p,z)+normal*.031,.022,bright,8)
            group=None
    assert len([o for o in asset.all_objects if o.name.startswith('Clipped corner plate')])==4
else:
    coll=next(c for c in asset.children if c.name.startswith('03 |'))
    cement=mat('Cast bench');liner=mat('Mineral-stained mortar')
    # Build full-depth cast returns at the eight wet corners. Each return is tangent to
    # both existing walls and has a coping strip following the same waterline radius.
    # The straight end coping crossed the side coping at exactly the same elevation.
    for ob in coll.objects:
        if ob.name.startswith('End coping'):ob.location.z+=.006
    bounds=(-3.325,3.685)
    for name,ymin,ymax in [('Dirty settling cell',.552,7.237),('Decant water surface',-6.275,.266)]:
        water=next(o for o in coll.objects if o.name.startswith(name))
        for x,sx in [(bounds[0],1),(bounds[1],-1)]:
            for y,sy in [(ymin,1),(ymax,-1)]:
                divider=abs(y-.41)<.25
                r=.78 if divider else 1.02
                def arc(t,rad):
                    return (x+sx*(r-rad*math.cos(t)),y+sy*(r-rad*math.sin(t)))
                n=24;vs=[];fs=[]
                # Top and bottom triangles meet the original square shell behind the new liner.
                for z in (-2.32, .22):
                    vs.append((x,y,z))
                    for i in range(n+1):
                        t=math.pi*.5*i/n
                        xx,yy=arc(t,r)
                        top=.208-(.12*math.sin(t) if divider else 0)
                        vs.append((xx,yy,top if z>0 else z))
                m=n+2
                for i in range(n):
                    fs.extend([(0,i+1,i+2),(m,m+i+2,m+i+1),(1+i,m+i+1,m+i+2,2+i)])
                fs+= [(0,m,m+1,1),(0,n+1,m+n+1,m)]
                mesh('Cast radiused wall return',vs,fs,liner)
                cv=[];cf=[]
                for i in range(n+1):
                    t=math.pi*.5*i/n;zt=.30-(.115*math.sin(t) if divider else 0)
                    for rad,z in [(r+.04,zt),(r-.095,zt),(r-.095,zt-.09),(r+.04,zt-.09)]:
                        xx,yy=arc(t,rad);cv.append((xx,yy,z))
                    if i:
                        k=4*i
                        for j in range(4):cf.append((k-4+j,k-4+(j+1)%4,k+(j+1)%4,k+j))
                cf.extend([(0,1,2,3),tuple(range(len(cv)-4,len(cv)))])
                curb=mesh('Curved cast coping',cv,cf,cement,.003)
                bm=bmesh.new();bm.from_mesh(curb.data)
                bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
                bm.to_mesh(curb.data);bm.free()
        # Remap the water grid to the same quarter circles, preserving its original ripple heights.
        inv=water.matrix_world.inverted()
        for v in water.data.vertices:
            pos=water.matrix_world@v.co
            yl,yr=(ymin,abs(pos.y-ymin)) if abs(pos.y-ymin)<abs(pos.y-ymax) else (ymax,abs(pos.y-ymax))
            radius=.78 if abs(yl-.41)<.25 else 1.02
            if yr<radius:
                inset=radius-math.sqrt(max(0,radius**2-(radius-yr)**2))
                u=(pos.x-bounds[0])/(bounds[1]-bounds[0])
                pos.x=bounds[0]+inset+u*(bounds[1]-bounds[0]-2*inset)
                v.co=inv@pos
        water.data.update()
    assert len([o for o in coll.objects if o.name.startswith('Curved cast coping')])==8
bpy.context.view_layer.update()
for name,pos in ports.items():assert (bpy.data.objects[name].matrix_world.translation-pos).length<.00001
print('VERIFIED',slug, list(ports),flush=True)
coll=collection('Photography',scene);group=None
ground=material('Studio ground',(.31,.31,.29),.88)
box('Floor',(0,0,-.26 if bins else -2.60),(210,210,.12),ground,0)
world=bpy.data.worlds.new('Daylight');world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.78,.83,.92,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.78;scene.world=world
sun=bpy.data.lights.new('Sun','SUN');sun.energy=2.8;sun.angle=.18
ob=bpy.data.objects.new('Sun',sun);coll.objects.link(ob);ob.rotation_euler=Vector((.42,.48,-1)).to_track_quat('-Z','Y').to_euler()
scene.name='01 | Yard';scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=True
scene.render.resolution_percentage=100;scene.render.resolution_x=1200;scene.render.resolution_y=1100
scene.camera=camera('Whole yard',(0,0,1 if bins else .40),((14,-18,16) if bins else (11,-24,23)),16 if bins else 32)
scene.render.filepath='//whole.png'
plan=scene.copy();plan.name='02 | Overhead'
c=camera('True overhead',(0,0,0),(0,0,36),14 if bins else 24.5);c.rotation_euler=(0,0,0)
plan.camera=c;plan.render.resolution_x=1100;plan.render.resolution_y=1200;plan.render.filepath='//plan.png'
detail=scene.copy();detail.name='03 | Corner detail'
detail.camera=camera('Corner detail',(0,-3.9,1.50) if bins else (.18,.48,-.42),(5,-9,11) if bins else (0,-8,24),7.8 if bins else 17)
detail.render.filepath='//detail.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/(slug+'_g1.blend')),compress=True)
for sc in (scene,plan,detail):bpy.ops.render.render(write_still=True,scene=sc.name)
