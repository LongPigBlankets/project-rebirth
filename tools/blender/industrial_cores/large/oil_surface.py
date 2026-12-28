"""Directional finish shared by the refinery attachment builders."""
from oil_services import matcache

def grain_finish(finishes):
    for k,(family,metal,rough,stretch,spread) in finishes.items():
        mat=matcache[k]
        mat['industrial_family']=family
        nodes=mat.node_tree.nodes
        link=mat.node_tree.links.new
        bs=nodes['Principled BSDF']
        bs.inputs['Metallic'].default_value=metal
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Coat Weight'].default_value=.245 if family==7 else .066
        bs.inputs['Anisotropic'].default_value=.33 if family==6 else .075
        grain=next(n for n in nodes if n.type=='TEX_NOISE' and n.inputs['Scale'].default_value<10)
        grain.inputs['Scale'].default_value=2.08
        grain.inputs['Detail'].default_value=4
        v=nodes.new('ShaderNodeVectorMath')
        v.operation='MULTIPLY'
        v.inputs[1].default_value=stretch
        v.location=(-930,350)
        link(nodes['Texture Coordinate'].outputs['Object'],v.inputs[0])
        link(v.outputs[0],grain.inputs['Vector'])
        remap=nodes.new('ShaderNodeMapRange')
        remap.location=(-290,-473)
        for i,f in enumerate((.26,.74,rough+.112,rough-.086),1):
            remap.inputs[i].default_value=f
        link(grain.outputs[0],remap.inputs[0])
        link(remap.outputs[0],bs.inputs['Roughness'])
        for node in nodes:
            if node.type=='VALTORGB':
                for j,e in enumerate(node.color_ramp.elements):
                    e.color=tuple(min(1,c*(1+(2*j-1)*spread)) for c in mat.diffuse_color[:3])+(1,)
            if node.type=='BUMP':
                node.inputs['Strength'].default_value=.098 if family==7 else .062
                node.inputs['Distance'].default_value=.003
            if node.type=='AMBIENT_OCCLUSION':node.inputs['Distance'].default_value=.82
