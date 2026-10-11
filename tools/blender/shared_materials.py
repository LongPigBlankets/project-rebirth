"""Bind existing token materials and their committed texture sets without rebaking."""
from pathlib import Path
import bpy
import tokens

def material(project,token,factory):
    library=tokens.load(project);entry=library.material(token)
    name=library.factory_name(token,factory)
    existing=bpy.data.materials.get(name)
    if existing is not None:
        assert existing.get('token')==token, 'Material name already bound to another source'
        return existing
    mat=bpy.data.materials.new(name);mat.use_nodes=True;mat['token']=token
    nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*entry['albedo'],1)
    bs.inputs['Roughness'].default_value=entry['roughness'];bs.inputs['Metallic'].default_value=entry['metallic']
    prefix=entry.get('texture_set')
    if prefix:
        for suffix,slot in [('color','Base Color'),('roughness','Roughness'),('normal','Normal')]:
            path=Path(project)/(prefix+'_'+suffix+'.png')
            image=bpy.data.images.load(str(path),check_existing=True);image.colorspace_settings.name='sRGB' if suffix=='color' else 'Non-Color';image.pack()
            tex=nt.nodes.new('ShaderNodeTexImage');tex.image=image
            if suffix=='normal':
                normal=nt.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=entry.get('normal_scale',1)
                nt.links.new(tex.outputs['Color'],normal.inputs['Color']);nt.links.new(normal.outputs['Normal'],bs.inputs[slot])
            else:nt.links.new(tex.outputs['Color'],bs.inputs[slot])
        mat['texture_set']=prefix
    return mat
