"""Export vertex-tinted civic buildings with shared texture maps and three detail levels."""
import bpy
from armouries import Shell, LAMP
from fortification_builder import linear
from dedupe_textures import read_glb, externalise, write_glb


def export(project, output, name, family, model, builder, bounds, wood=False, lamps=True, modern=False,
           parts=(), markers=(), finish_uv_metres=(1.65,2.45), lamp_color=None, wall_map=None, tint_all=False, metal=False, growth=(), surfaces=None, glass=False, mesh_finish=None):

    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats, paths = {}, {}
    maps = [('finish','fortification/fortification_g3_weathering.png'),
            ('wood','storage/timber_storage_Storage_Timber_Color.png'), (LAMP,None)]
    if metal:
        maps.append(('metal', maps[0][1]))
    if glass:
        maps.append(('glass', maps[0][1]))
    if growth:
        # Reuse the same 4 x 4 spray atlas as the map trees.
        maps.extend([('leaves','../trees/leaf_atlas_color.png'),('grass','../terrain/grass_color.png')])
    if wall_map:
        maps.append(("wall", wall_map.name))
    if surfaces:
        maps.extend(surfaces.maps)
    for key, path in maps:
        if (key=='wood' and not wood) or (key==LAMP and not lamps):
            continue
        mat=bpy.data.materials.new(family+"_"+key)
        mat.use_nodes=True
        tree=mat.node_tree
        inputs=tree.nodes.get("Principled BSDF").inputs
        inputs['Roughness'].default_value=.82 if not modern else .56
        if key=="metal":
            inputs['Metallic'].default_value=.58
            inputs['Roughness'].default_value=.32
        if key=="glass":
            inputs['Alpha'].default_value=.18
            inputs['Roughness'].default_value=.14
            mat.surface_render_method='BLENDED'
            mat.use_backface_culling=False
        file=None
        if path:
            tex=tree.nodes.new("ShaderNodeTexImage")
            local=key=='wall' or (surfaces and key in surfaces.local)
            file=wall_map if key=='wall' else output/path if local else project/'assets/buildings'/path
            tex.image=bpy.data.images.load(str(file),check_existing=bool(surfaces))
            tex.image.pack()
            if key=='leaves':
                tree.links.new(tex.outputs['Alpha'],inputs['Alpha'])
                mat.use_backface_culling=False
            tex.location=(-800,240)
            paths[tex.image.name.split('.')[0]]=path if local else '../'+path
            tree.links.new(tex.outputs['Color'],inputs['Base Color'])
        else:
            inputs['Emission Color'].default_value=lamp_color or (1,.76,.4,1)
            if lamp_color:
                inputs['Base Color'].default_value=lamp_color
            inputs['Emission Strength'].default_value=2.35
        if surfaces:
            surfaces.configure(key,mat,file,paths)
        mats[key]=mat
    models=[]
    def anchor(label, location):
        node=bpy.data.objects.new(label,None)
        bpy.context.collection.objects.link(node)
        node.location=location
        node.select_set(True)
        return node

    for label, location in markers:
        anchor(label,location)

    def make_mesh(label, level, build, parent):
        m=Shell(level)
        build(m)
        w,d,h=bounds
        for x,y,z in m.vertices:
            assert abs(x)<=w and abs(y)<=d and 0<=z<=h,(name,x,y,z)
        mesh=bpy.data.meshes.new(f"{label}_{level}")
        mesh.from_pydata(m.vertices,[],m.faces)
        mesh.update()
        assert not mesh.validate()
        for mat in mats.values():
            mesh.materials.append(mat)
        uv=mesh.uv_layers.new()
        tint=mesh.color_attributes.new(name="Tint",type="FLOAT_COLOR",domain="CORNER")
        mesh.color_attributes.active_color=tint
        if surfaces:
            surfaces.prepare(label,level,mesh)
        for poly,c in zip(mesh.polygons,m.finishes):
            key="wall" if c.startswith("wall_") else "wood" if c.startswith("wood_") else LAMP if c==LAMP else "finish"
            if glass and c.startswith("glass_"): key="glass"
            if metal and c.startswith("metal_"): key="metal"
            if c.startswith('grass_'): key='grass'
            if c.startswith('leaf_'):
                key='leaves'
                tile=int(c.split('_')[1])
                assert 0<=tile<14 and len(poly.loop_indices)==4
            if surfaces and (key=="finish" or (key=="wall" and not wall_map)):
                key=surfaces.material(c)
            poly.material_index=list(mats).index(key)
            c="FFFFFF" if key==LAMP else c[-6:]
            rgb=[linear(c[i:i+2]) for i in (0,2,4)]
            axis=max(range(3),key=lambda a:abs(poly.normal[a]))
            for loop in poly.loop_indices:
                x,y,z=mesh.vertices[mesh.loops[loop].vertex_index].co
                u,v = (y if axis==0 else x), (y if axis==2 else z)
                if key=="wood":
                    # Break up repeating grain between adjoining pieces of sawn timber.
                    u += (poly.index//6 % 7)*.57
                if key=='leaves':
                    # Root at the bottom of each tile, with a small guard band.
                    u,v=((.012,.012),(.988,.012),(.988,.988),(.012,.988))[loop-poly.loop_start]
                    uv.data[loop].uv=((tile%4+u)/4,(3-tile//4+v)/4)
                elif key=="wall":
                    uv.data[loop].uv=(u/6+.5, v/4)
                else:
                    uv.data[loop].uv=(u/finish_uv_metres[0],v/finish_uv_metres[1])
                shade=.66+.34*min(1,z/.45)
                if surfaces:
                    uv.data[loop].uv,rgb_shade=surfaces.paint(key,rgb,poly,(x,y,z),uv.data[loop].uv)
                    tint.data[loop].color=(*rgb_shade,1)
                    continue
                tint.data[loop].color=(*(v*shade for v in rgb),1)
        if mesh_finish:
            mesh_finish(m,mesh,uv)
        obj=bpy.data.objects.new(mesh.name,mesh)
        bpy.context.collection.objects.link(obj)
        obj.select_set(True)
        if parent is not None:
            mesh.transform(parent.matrix_basis.inverted())
            obj.parent=parent
        if level!="near":
            models.append(obj)
        return obj

    for label, location, build in [(model,None,builder), *parts]:
        parent=anchor(label,location) if location is not None else None
        for level in ("near","medium","far"):
            obj=make_mesh(label,level,build,parent)
            if label==model and level=="near":
                models.insert(0,obj)
    if growth:
        canopy=anchor('Overgrowth',(0,0,0))
        for label,build in growth:
            for level in ('near','medium','far'):
                make_mesh(label,level,build,canopy)
    bpy.context.view_layer.objects.active=models[0]
    glb=output/(name+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(glb),use_selection=True,export_vertex_color='MATERIAL' if tint_all else 'ACTIVE',
                              export_all_vertex_colors=True,export_animations=False)
    doc,binary=read_glb(glb)
    if growth:
        foliage=next(mat for mat in doc['materials'] if mat['name']==family+'_leaves')
        foliage.update(alphaMode='MASK',alphaCutoff=.36,doubleSided=True)
    if tint_all:
        # Blender 5.2 can whiten secondary materials in ACTIVE mode. Export
        # the single Tint layer explicitly and promote it past the white
        # placeholder created for materials without a vertex-color node.
        for mesh in doc['meshes']:
            for primitive in mesh['primitives']:
                attrs=primitive['attributes']
                if 'COLOR_1' in attrs:
                    attrs['COLOR_0']=attrs.pop('COLOR_1')
                assert 'COLOR_0' in attrs
    refs={i:paths[im['name'].split('.')[0]] for i,im in enumerate(doc['images'])}
    write_glb(glb,*externalise(doc,binary,refs))
    for mesh in doc['meshes']:
        count=sum(doc['accessors'][p['indices']]['count']//3 for p in mesh['primitives'])
        print(mesh['name'],count,'triangles',len(mesh['primitives']),'surfaces')
        assert count <= {'near':16000,'medium':4000,'far':1600}[mesh['name'].split('_')[-1]]
    for key,mat in mats.items():
        if key==LAMP: continue
        tree=mat.node_tree
        base=tree.nodes.get("Principled BSDF").inputs["Base Color"]
        color=tree.nodes.new("ShaderNodeVertexColor")
        color.layer_name="Tint"
        color.location=(-800,-80)
        mix=tree.nodes.new("ShaderNodeMixRGB")
        mix.location=(-445,160)
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1
        tree.links.new(base.links[0].from_socket,mix.inputs[1])
        tree.links.new(color.outputs["Color"],mix.inputs[2])
        tree.links.new(mix.outputs[0],base)
    for obj in models[1:]:
        obj.hide_set(True)
        obj.hide_render=True
    bpy.ops.wm.save_as_mainfile(filepath=str(output/(name+'.blend')),compress=True)
