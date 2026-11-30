"""Build the low-density G1 housing review asset. Blender coordinates in metres."""
import argparse
import json
import math
from pathlib import Path
import random
import runpy
import sys

import bpy
import numpy as np
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument('--output', required=True, type=Path)
parser.add_argument('--kit', default='/Users/crisu/Price of Everything/blender-assets/sprite_kit.py')
args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
out = args.output.resolve()
out.mkdir(parents=True, exist_ok=True)
Kit = runpy.run_path(args.kit)['Kit']
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
root = Path(__file__).resolve().parents[2]
pi = math.pi
sin, cos = math.sin, math.cos


def material(name, rgb, rough=.83, metallic=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    shader = m.node_tree.nodes.get('Principled BSDF')
    for key, value in [('Base Color', (*rgb, 1)), ('Roughness', rough), ('Metallic', metallic)]:
        shader.inputs[key].default_value = value
    return m


def texture(mat, img, socket):
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    source = nodes.new('ShaderNodeTexImage')
    source.image = img
    target = nodes.get('Principled BSDF')
    if socket == 'Normal':
        bump = nodes.new('ShaderNodeNormalMap')
        bump.inputs['Strength'].default_value = .48
        links.new(source.outputs['Color'], bump.inputs['Color'])
        links.new(bump.outputs[0], target.inputs[socket])
    else:
        links.new(source.outputs['Color'], target.inputs[socket])


def baked(name, values, color=False):
    image = bpy.data.images.new(name, width=values.shape[1], height=values.shape[0], alpha=False)
    image.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    rgba = np.ones((*values.shape[:2], 4), np.float32)
    rgba[:,:,:3] = np.clip(values, 0, 1)
    image.pixels.foreach_set(rgba.ravel())
    image.filepath_raw = str(out / (name + '.png'))
    image.file_format = 'PNG'
    image.save()
    image.pack()
    return image


def cloth_maps():
    n = 768
    rng = np.random.default_rng(61)
    freq = np.fft.fftfreq(n)*n
    radius = freq[:,None]**2 + freq[None,:]**2
    def field(scale):
        a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n))) * np.exp(-radius/(scale**2))).real
        return np.clip(a / a.std(), -3, 3)
    y,x = np.mgrid[0:n,0:n] / n
    wear, fleck, dirt = field(4), field(31), field(95)
    weave = .48*sin_grid(x*127) + .4*sin_grid(y*143)
    crease = np.exp(-np.abs(field(6)) * 14)
    tone = np.clip(1+.049*wear+.029*fleck+.021*dirt+.014*weave-.080*crease,.39,1.4)
    tint = np.array([.56,.475,.375])[None,None,:] * tone[:,:,None]
    relief = .22*weave + crease*.65 + .1*fleck
    dy, dx = np.gradient(relief)
    normal = np.stack([-dx,-dy,np.ones_like(dx)], axis=2)
    normal /= np.linalg.norm(normal,axis=2)[:,:,None]
    return (baked('G1_flax_and_patches',tint,True),baked('G1_woven_normal',normal*.5+.5),
            baked('G1_cloth_roughness',np.clip(.86+.025*fleck-.17*crease,.58,.98)[:,:,None]))


def sin_grid(x):
    return np.sin(2*pi*x)


canvas = material('Tent_Plastic',(.55,.45,.32))
colour, normal, roughness = cloth_maps()
for img, slot in [(colour,'Base Color'),(normal,'Normal'),(roughness,'Roughness')]:
    texture(canvas,img,slot)
patch = material('Tent_WaxedRepair',(.27,.201,.127),.61)
# Reuse the weave on coated repairs, with a darker waxed colour baked for export.
values=np.empty(len(colour.pixels),dtype=np.float32)
colour.pixels.foreach_get(values)
values=values.reshape(colour.size[1],colour.size[0],4)[:,:,:3]
texture(patch,baked('G1_waxed_canvas',values*np.array([.78,.81,.84]),True),'Base Color')
texture(patch,normal,'Normal')
edge = material('Tent_Hems',(.22,.159,.091))
cord = material('Tent_Hemp',(.34,.235,.132))
stitch = material('Tent_FlaxThread',(.61,.50,.34))
bark = material('Tent_Timber',(.204,.128,.061))
wood = material('Tent_WeatheredBoards',(.22,.14,.077))
grain = material('Tent_Endgrain',(.128,.083,.043))
felt = material('Tent_Wool',(.266,.175,.094),.98)
felt2 = material('Tent_DyedWool',(.175,.197,.141),.96)
hide = material('Tent_Leather',(.119,.077,.041))
iron = material('Tent_GalvanisedBasin',(.31,.315,.287),.46,.69)
shadow = material('Tent_Shadow',(.043,.033,.025))
earth = material('Tent_Earth',(.25,.20,.14))
soil_img = bpy.data.images.load(str(root/'assets/terrain/dirt_color.png'))
pixels=np.empty(len(soil_img.pixels),np.float32)
soil_img.pixels.foreach_get(pixels)
lum=pixels.reshape(soil_img.size[1],soil_img.size[0],4)[:,:,:3].mean(axis=2)
signal=np.clip((lum-lum.mean())/max(lum.std(),.001),-2.2,2.5)
mud=np.array([.245,.171,.098])[None,None,:]*(1+.23*signal[:,:,None])
texture(earth,baked('G1_packed_earth',mud,True),'Base Color')
grass = material('Tent_DryGrass',(.177,.168,.069))
stone = material('Tent_Stones',(.27,.244,.204))

HALF_WIDTH, HALF_LENGTH, RIDGE = 2.81, 3.00, 3.18


def roof(side,u,v):
    # Roof settles between four guy stations. Local diagonal ridges fan out from ties.
    y = HALF_LENGTH*(2*v-1)
    bay = 3*v
    valley = sin(pi*bay)**2
    z = RIDGE-.057*sin(pi*v) - (2.27+.09*valley)*u-.21*sin(pi*u)
    z += .025*sin(30*u+11*v)*sin(pi*u)
    h = min(1,max(0,(u-.37)/.63))
    z += h*.062*cos(13*pi*v-6*(1-u))*sin(pi*u+.27)
    return (side*(HALF_WIDTH*u-.10*valley*u**2), y, z)


def grid(k,name,a,b,fn,mat,uv=(1,1),flip=False,smooth=True):
    vs=[fn(i/a,j/b) for j in range(b+1) for i in range(a+1)]
    faces=[]
    for j in range(b):
        for i in range(a):
            p=j*(a+1)+i
            f=(p,p+1,p+a+2,p+a+1)
            faces.append(f[::-1] if flip else f)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vs,[],faces)
    mesh.update()
    layer=mesh.uv_layers.new(name='UVMap')
    for loop in mesh.loops:
        ix=loop.vertex_index
        layer.data[loop.index].uv=(ix%(a+1)/a*uv[0],ix//(a+1)/b*uv[1])
    return k.obj(name,mesh,mat,smooth=smooth)


def tube(k,name,pts,r,mat,n=6):
    if k.col.name.endswith('_FAR'):
        n=min(n,4)
    return k.sweep(name,pts,r,mat,seg=n)


def ring(k,name,c,rx,ry,z,r,mat,n=20):
    tube(k,name,[(c[0]+rx*cos(i*2*pi/n),c[1]+ry*sin(i*2*pi/n),z) for i in range(n+1)],r,mat,5)


def profile(k,name,c,levels,mat,n):
    # Elliptical courses also allow the toe of a boot to project beyond the cuff.
    return grid(k,name,n,len(levels)-1,lambda u,v: course(c,levels[round(v*(len(levels)-1))],u),mat)


def course(c,level,u):
    rx,ry,z,offset=level
    return c[0]+rx*cos(2*pi*u),c[1]+offset+ry*sin(2*pi*u),z


def shell(k,lod):
    nu,nv={'near':(17,32),'medium':(7,13),'far':(4,8)}[lod]
    for s in (-1,1):
        def at(u,v):
            return roof(s,u,v)
        grid(k,'Hand_sewn_fly',nu,nv,at,canvas,(1.4,2.7),s<0)
        def wall(u,v):
            x,y,z=at(1,u)
            hem=.082+.037*sin(8*pi*u)**2
            folds=.08*sin(27*pi*u+.83*v)+.037*sin(43*pi*u-v)
            return x+s*((1-v)*.073 + folds*sin(v*pi)),y,hem+v*(z-hem)
        grid(k,'Gathered_skirt',nv,max(2,nu//3),wall,canvas,(2.6,.63),s<0)
        if lod!='far':
            for v in (.23,.51,.76):
                tube(k,'Felled_panel_seam',[Vector(at(i/nu,v))+Vector((s*.003,0,.009)) for i in range(nu+1)],.009,edge,5)
            for u0,u1,v0,v1 in [(.15,.46,.28,.48),(.67,.88,.74,.85),(.43,.53,.055,.133)]:
                def panel(u,v):
                    q=Vector(at(u0+(u1-u0)*u+.004*sin(pi*v),v0+(v1-v0)*v+.008*(u-.5)))
                    q+=Vector((s*.005,0,.006))
                    return q
                grid(k,'Overlapping_waxed_patch',7 if lod=='near' else 3,8 if lod=='near' else 4,panel,patch,(1,1),s<0)
                if lod=='near':
                    for uu in (.015,.985):
                        tube(k,'Wax_patch_hem',[panel(uu,j/8) for j in range(9)],.007,edge,4)
                    for vv in (.025,.975):
                        for i in range(10):
                            a=panel((i+.13)/10,vv)
                            b=panel((i+.70)/10,vv)
                            k.dircyl('Repair_stitch',a+Vector((0,0,.003)),b+Vector((0,0,.003)),.004,stitch,segments=4)
        if lod=='near':
            tube(k,'Bound_eave',[at(1,j/nv) for j in range(nv+1)],.016,edge,6)
            for v in (.012,.985):
                tube(k,'Bound_fly_end',[at(i/nu,v) for i in range(nu+1)],.017,edge,5)
            for v in (.11,.35,.61,.91):
                # Folded fastening tabs sewn across the local fly-to-skirt seam.
                pt=Vector(at(.974,v))
                tube(k,'Skirt_lashing',[pt,pt+Vector((s*.092,-.045,-.091)),pt+Vector((s*.102,.008,-.154)),pt+Vector((s*.075,.045,-.072))],.014,cord,5)
        for j in range(4):
            v=j/3
            at_eave=Vector(at(1,v))
            peg=Vector((s*(3.82+.20*(j%2)),at_eave.y+(.38 if j==3 else -.38 if j==0 else .12),.15))
            tab=Vector(at(.89,v*.978+.011))
            tube(k,'Reinforcement_tab',[tab,at_eave,at_eave+Vector((s*.09,0,-.04))],.039,edge,6)
            stop=at_eave+Vector((s*.076,0,-.037))
            steps=5 if lod=='near' else 2
            line=[stop.lerp(peg,t/steps)-Vector((0,0,.026*sin(pi*t/steps))) for t in range(steps+1)]
            tube(k,'Guyline',line,.019,cord,5)
            tip=peg+Vector((s*.048,0,.13))
            k.dircyl('Driven_wood_stake',peg-Vector((s*.05,0,.11)),tip,.043,bark,segments=7)
            if lod=='near':
                toggle=stop.lerp(peg,.69)
                k.dircyl('Wooden_rope_slider',toggle-Vector((.035,.01,.035)),toggle+Vector((.035,.01,.035)),.033,bark,segments=6)
                tube(k,'Doubled_guy_tail',[toggle,peg+Vector((0,.045,0)),stop.lerp(peg,.79)+Vector((0,.025,-.055))],.011,cord,4)
    for end in (-1,1):
        y=end*HALF_LENGTH
        if end==1:
            for side in (-1,1):
                grid(k,'Closed_end',nu,4,lambda u,v:(roof(side,u,1)[0],y-.026*sin(pi*v),.081+v*(roof(side,u,1)[2]-.081)),canvas,(1.25,1.25),side>0)
        else:
            for side in (-1,1):
                # Gable halves gather at waist level and part below the ridge.
                def curtain(u,v):
                    height=.082+v*(RIDGE-.082)
                    if height<=roof(side,1,0)[2]:
                        ratio=(height-.082)/(roof(side,1,0)[2]-.082)
                        span=HALF_WIDTH+.073*(1-ratio)
                    else:
                        lo,hi=0.,1.
                        for _ in range(14):
                            mid=(lo+hi)*.5
                            if roof(side,mid,0)[2]>height:lo=mid
                            else:hi=mid
                        span=HALF_WIDTH*(lo+hi)*.5
                    inner=(.69*(1-v)+.71*math.exp(-((v-.40)/.19)**2))*(1-v**3)
                    inner=min(inner,span*.89)
                    x=side*(inner+(span-inner)*u)
                    folds=.12*cos(9*pi*u+v*2)*(.24+.76*sin(pi*v)**2)*(1-.68*u)
                    return x, y+(-.076+folds)*(1-u),height
                grid(k,'Tied_door_leaf',nu,nu,curtain,canvas,(1.3,1.4),side<0)
                tube(k,'Bound_door_edge',[curtain(.01,i/nu) for i in range(nu+1)],.018,edge,5)
                a=Vector(curtain(.015,.38))
                stop=Vector(curtain(.49,.38))
                stop.y-=.023
                tube(k,'Door_tie',[a-Vector((0,.05,.025)),a-Vector((side*.04,.115,0)),(a+stop)*.5-Vector((0,.14,.03)),stop],.023,cord,5)
                tube(k,'Tie_tail',[stop,stop+Vector((side*.035,-.025,-.24))],.015,cord,5)
        for side in (-1,1):
            k.dircyl('Shear_leg',(side*1.28,y+.11,.081),(side*-.045,y+.11,3.37),.063,bark,segments=10)
        for j in range(3 if lod=='near' else 1):
            ring(k,'Shear_lashing',(0,y+.11),.135,.090,3.17+j*.029,.017,cord,12)
    k.dircyl('Timber_ridge',(0,-3.26,3.255),(0,3.24,3.255),.074,bark,segments=12)
    for y in np.linspace(-2.89,2.89,7 if lod!='far' else 4):
        for ang in [-.027,.027] if lod=='near' else [0]:
            tube(k,'Fly_ridge_lashing',[(.102*cos(t*pi/8),y+ang,.113*sin(t*pi/8)+3.239) for t in range(17)] if lod=='near' else [(.102*cos(t*pi/4),y+ang,.113*sin(t*pi/4)+3.239) for t in range(9)],.015,cord,5)

def domestic(k,lod):
    near = lod=='near'
    far = lod=='far'
    k.box('Interior_groundcloth',0,0,.068,5.48,5.92,.025,shadow)
    for side in (-1,1):
        for row in range(5):
            x,y=side*1.60,-2.26+row*1.13
            colour=felt if (row+(side==1))%2 else felt2
            k.box('Sleeping_pad',x,y,.111,1.92,.85,.064,colour)
            # Cylindrical rolled heads show the ten individual sleeping places.
            cx=side*.81
            k.dircyl('Rolled_blanket',(cx,y-.39,.304),(cx,y+.39,.304),.185,colour,segments=12 if near else 7)
            if not far:
                for yy in (y-.23,y+.23):
                    k.dircyl('Roll_strap',(cx,yy-.017,.304),(cx,yy+.017,.304),.188,hide,segments=9 if near else 4)
                grid(k,'Rumpled_cover',6 if near else 2,4 if near else 2,
                     lambda u,v:(x+side*.13+.85*(2*u-1),y+.392*(2*v-1),.15+.095*sin(pi*v)+.022*sin(6*pi*u+3*v)*sin(pi*v)),colour)
                if near:
                    tube(k,'Spiral_wool_end',[(cx+(.025+.143*t/27)*cos(t*.54),y-.392,.304+(.025+.143*t/27)*sin(t*.54)) for t in range(0,28,2)],.006,edge,5)
    for j in range(5 if not far else 3):
        y=-3.66+j*(.7/(4 if not far else 2))
        k.box('Threshold_board',.014*cos(j),y,.104,1.36+.05*sin(j),.15 if not far else .218,.059,wood)
        if near:
            for x in (-.50,.5):
                k.dircyl('Board_nail',(x,y,.133),(x,y,.137),.013,iron,segments=6)
    if far:
        k.box('Packing_crate',-1.94,-3.37,.33,.77,.55,.50,wood)
        return
    x,y=-1.99,-3.42
    for dx in (-.36,.36):
        for dy in (-.247,.247):
            k.box('Crate_corner',x+dx,y+dy,.35,.067,.067,.54,grain)
    for j in range(3):
        for dy in (-.26,.26):
            k.box('Crate_slat',x,y+dy,.16+j*.176,.79,.042,.147,wood)
        for dx in (-.378,.378):
            k.box('Crate_end',x+dx,y,.16+j*.176,.045,.485,.147,wood)
    k.box('Crate_floor',x,y,.098,.74,.52,.055,wood)
    def towel(u,v):
        xx=x-.225+.37*u
        if v<.55:
            return xx,y+.11-.70*v,.619+.018*cos(5*pi*u)
        return xx,y-.278-.02*sin(pi*v),.613-.58*(v-.55)+.02*sin(4*pi*u)
    grid(k,'Folded_drying_cloth',10 if near else 4,10 if near else 4,towel,felt2)
    if near:
        for u in (.19,.245,.84):
            tube(k,'Towel_selvedge',[Vector(towel(u,j/14))+Vector((0,-.002,.003)) for j in range(15)],.007,stitch,4)
    c=(-1.34,-3.57)
    profile(k,'Wash_basin',c,[(.04,.04,.083,0),(.208,.208,.087,0),(.288,.288,.315,0),(.286,.286,.325,0),(.270,.270,.308,0),(.20,.20,.10,0),(.002,.002,.10,0)],iron,24 if near else 8)
    ring(k,'Rolled_basin_lip',c,.282,.282,.322,.014,iron,24 if near else 12)
    for x,y in [(1.02,-3.41),(1.27,-3.39)]:
        profile(k,'Work_boot',(x,y),[(.083,.164,.083,-.07),(.091,.169,.113,-.07),(.085,.144,.165,-.049),(.072,.077,.216,.025),(.075,.081,.359,.024),(.061,.067,.361,.024),(.058,.064,.296,.024)],hide,12 if near else 5)
        k.dircyl('Boot_insole',(x,y+.023,.29),(x,y+.023,.295),.061,shadow,segments=10)
        if near:
            for z in (.208,.243,.278):
                k.dircyl('Boot_laces',(x-.043,y-.051,z),(x+.042,y-.054,z+.014),.006,cord,segments=4)


def terrain(k,lod):
    # A worn patch of ground surrounds the pegs and entrance, all within the placement reservation.
    rng=random.Random(838)
    def surface(u,v):
        return ((u-.5)*(9.72-.27*abs(v*2-1)**8), (v-.5)*(7.87-.21*abs(u*2-1)**8),
                .048+.012*sin(25*u)*sin(23*v))
    grid(k,'Trampled_earth',12 if lod=='near' else 5,10 if lod=='near' else 4,surface,earth,(3.1,2.55))
    if lod!='near':
        return
    verts,faces=[],[]
    for j in range(430):
        x=rng.uniform(-4.64,4.64)
        y=rng.uniform(-3.69,3.69)
        if abs(x)<2.98 or (sin(7*x+2*y)+cos(x-3*y) < -.05):
            continue
        for i in range(rng.randrange(3,8)):
            angle=rng.uniform(0,2*pi)
            dx,dy=cos(angle),sin(angle)
            sx,sy=x+rng.uniform(-.065,.065),y+rng.uniform(-.065,.065)
            reach=rng.uniform(.04,.14)
            idx=len(verts)
            verts.extend([(sx-.011*dy,sy+.011*dx,.053),(sx+.011*dy,sy-.011*dx,.053),(sx+reach*dx,sy+reach*dy,rng.uniform(.106,.23))])
            faces.append((idx,idx+1,idx+2))
    mesh=bpy.data.meshes.new('Winter_grasses');mesh.from_pydata(verts,[],faces);mesh.update()
    k.obj('Winter_grasses',mesh,grass)
    for j in range(95):
        x,y=rng.uniform(-4.66,4.66),rng.uniform(-3.70,3.70)
        if abs(x)<2.97 and abs(y)<3.28: continue
        r=rng.uniform(.025,.082)
        profile(k,'Worn_stone',(x,y),[(r,r*.68,.048,0),(r*.8,r*.54,.052+.32*r,.005),(.002,.002,.052+.47*r,.008)],stone,6)


def lod_mesh(lod):
    collection=bpy.data.collections.new('TENT_'+lod.upper())
    scene.collection.children.link(collection)
    k=Kit(collection)
    shell(k,lod)
    domestic(k,lod)
    terrain(k,lod)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in collection.objects:
        dup=ob.copy()
        dup.data=ob.data.copy()
        scene.collection.objects.link(dup)
        dup.select_set(True)
    bpy.context.view_layer.objects.active=dup
    bpy.ops.object.join()
    mesh=bpy.context.object
    mesh.name='Tent_'+lod
    mesh.data.calc_loop_triangles()
    pts=[mesh.matrix_world@v.co for v in mesh.data.vertices]
    bounds=[[round(f(p[i] for p in pts),5) for i in range(3)] for f in (min,max)]
    return collection,mesh,dict(triangles=len(mesh.data.loop_triangles),bounds_blender=bounds,source_parts=len(collection.objects))


# Apply a wood grain projection to timber in both the editable model and the runtime mesh.
wood_image=bpy.data.images.load(str(root/'assets/buildings/storage/timber_storage_Storage_Timber_Color.png'))
wood_image.pack()
texture(wood,wood_image,'Base Color')
texture(bark,wood_image,'Base Color')
# Dark wool and scuffed leather share the low-frequency weave of the repaired fly.
for mat,base in [(felt,(.275,.175,.085)),(felt2,(.167,.168,.096)),(hide,(.093,.050,.026))]:
    tint=baked(mat.name+'_weathering',np.array(base)[None,None,:]*(.71+.51*values[:,:,:1]))
    texture(mat,tint,'Base Color')
    texture(mat,normal,'Normal')
collections,meshes,report=[],[],{}
for level in ('near','medium','far'):
    collection,merged,measurement=lod_mesh(level)
    collections.append(collection);meshes.append(merged);report[level]=measurement
    for ob in [*collection.objects,merged]:
        if not any(m in (wood,bark,felt,felt2,hide) for m in ob.data.materials):continue
        uv=ob.data.uv_layers.active if ob.data.uv_layers else ob.data.uv_layers.new(name='UVMap')
        for f in ob.data.polygons:
            mat=ob.data.materials[f.material_index]
            if mat not in (wood,bark,felt,felt2,hide):continue
            axis=max(range(3),key=lambda i:abs(f.normal[i]))
            a,b=[i for i in (0,1,2) if i!=axis]
            for li in f.loop_indices:
                v=ob.data.vertices[ob.data.loops[li].vertex_index].co
                uv.data[li].uv=(v[a]*(2.1 if mat==bark else .9),v[b]*2.4)
print('TENT_METRICS',json.dumps(report),flush=True)
(out/'tent_metrics.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.ops.object.select_all(action='DESELECT')
for ob in meshes:ob.select_set(True)
bpy.context.view_layer.objects.active=meshes[0]
bpy.ops.export_scene.gltf(filepath=str(out/'communal_tent.glb'),export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_cameras=False,export_lights=False)
for ob in meshes:bpy.data.objects.remove(ob,do_unlink=True)
for col in collections[1:]:
    col.hide_render=True
    col.hide_viewport=True

def aim(ob,point):
    ob.rotation_euler=(Vector(point)-ob.location).to_track_quat('-Z','Y').to_euler()


def light(name,xyz,watts,size,target):
    bpy.ops.object.light_add(type='AREA',location=xyz)
    ob=bpy.context.object;ob.name=name;ob.data.energy=watts;ob.data.shape='DISK';ob.data.size=size;ob.visible_glossy=False
    aim(ob,target)


scene.world=bpy.data.worlds.new('Review ambient')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.59,.56,.52,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.48
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,.002))
ob=bpy.context.object;ob.name='Studio floor'
ob.data.materials.append(material('Review_WarmGrey',(.27,.248,.225)))
light('Broad skylight',(-4,-6,10),1250,7,(0,0,.8))
light('Raking sunlight',(5,4,8),1750,4,(0,0,1.5))
light('Entrance bounce',(-.8,-6,3.3),360,3,(0,.4,1))
light('Interior canvas bounce',(0,-2.15,1.60),48,.56,(0,.65,.22))
bpy.ops.object.camera_add()
camera=bpy.context.object;scene.camera=camera
camera.data.type='ORTHO'
scene.render.engine='CYCLES';scene.cycles.samples=22;scene.cycles.use_denoising=True
scene.render.resolution_x=1440;scene.render.resolution_y=1024;scene.render.resolution_percentage=100
shots=[('overview',(7.1,-12.2,5.10),(0,-.12,1.25),11.72),
       ('entrance',(1.35,-10.4,3.14),(0,-1.46,1.27),7.9),
       ('reverse',(-8.1,10.3,5.25),(0,.05,1.24),12.2)]
def camera_pose(location,target,scale):
    camera.location=location;aim(camera,target);camera.data.ortho_scale=scale
camera_pose(*shots[0][1:])
scene.render.filepath='//overview.png'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'communal_tent.blend'))
for name,location,target,scale in shots:
    camera_pose(location,target,scale)
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
