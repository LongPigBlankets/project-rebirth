"""TL6 chemical plant. 40 x 120 m, south press court and rear worker entrance."""
from equipment import *
from chemical_g2_lines import lines
from chemical_g2_labs import laboratories,gallery
from chemical_g2_storage import storage,edge_rack
from plant_chemical import finish as original_finish
from polymer_finish import station_finish

palette.update(pearl='E2E8EB',ink='143755',aqua='23BCCA',brushedCap='BEC3CD',duplex='89929F',
               titanium='9DAEBA',oxidegrey='37485B',zinc='8699A9')
metals.update(('pearl','ink','aqua','duplex','brushedCap','titanium','oxidegrey','zinc'))


def transfer_stations(m):
    stations(m,side_rack=edge_rack)


def build(m):
    lines(m)
    gallery(m)
    storage(m)
    laboratories(m)
    station_finish(m)
    # Apply the TL6 finish only to this core, including its shared G1 subassemblies.
    for name,mesh in m.parts.items():
        mapping={'ivory':'pearl','peacock':'ink','duck':'ink'}
        if name.startswith('Terrace '):mapping['duck']='zinc'
        if name.startswith('Recessed sashes'):mapping['gun']='ink'
        for i,key in enumerate(mesh.finishes):
            base,sep,value=key.partition(':')
            if base in mapping:mesh.finishes[i]=mapping[base]+sep+value
    m.front=(.474,-1,.418)


def finish():
    original_finish()
    for key,mat in matcache.items():
        name=key.partition(':')[0]
        if name not in ('pearl','ink','aqua','duplex','brushedCap','titanium','zinc','clear'):continue
        ns=mat.node_tree.nodes
        bs=ns.get('Principled BSDF')
        satin=name in ('duplex','brushedCap','titanium','zinc')
        if satin:
            bs.inputs['Metallic'].default_value=.49 if name=='duplex' else .79
            bs.inputs['Roughness'].default_value=.318
            bs.inputs['Anisotropic'].default_value=.37
            st=ns.new('ShaderNodeVectorMath')
            st.operation='MULTIPLY'
            st.inputs[1].default_value=(.38,.38,7.2)
            mat.node_tree.links.new(ns.get('Texture Coordinate').outputs['Object'],st.inputs[0])
        else:
            bs.inputs['Coat Weight'].default_value=.32
            bs.inputs['Roughness'].default_value=.227
        for node in ns:
            if node.type=='MIX_SHADER':node.inputs[0].default_value=.16
            if node.type=='BSDF_TRANSPARENT':node.inputs[0].default_value=(.638,.884,.98,1)
            if node.type=='TEX_NOISE' and satin:mat.node_tree.links.new(st.outputs[0],node.inputs[0])
            if node.type=='BUMP':node.inputs['Strength'].default_value=.053
            if node.type=='VALTORGB':
                for e,k in zip(node.color_ramp.elements,(.81,1.12)):
                    e.color=(*(c*k for c in mat.diffuse_color[:3]),1)


def cameras(sc,draft):
    sc.render.resolution_x,sc.render.resolution_y=(1200,842) if draft else (2100,1466)
    sc.cycles.samples=3 if draft else 7
    for name,direction,focus,width in [
        ('front',(.474,-1,.418),(0,0,10.68),102),
        ('strategy',(1.23,-1,1.251),(0,0,8.2),137),
        ('tanks',(.48,-1,.73),(0,18.62,9.38),55),
        ('gallery',(.747,-1,.497),(0,-6,12.86),54),
        ('roof',(-.591,1,.734),(0,42,11.77),62),
        ('presses',(.498,-1,.538),(0,-47,5.45),53),
        ('plan',(0,0,1),(0,0,1),132)]:
        ob=sc.objects.get(name)
        if ob is None:
            ob=bpy.data.objects.new(name,bpy.data.cameras.new(name))
            bpy.data.collections['Review studio'].objects.link(ob)
        ob.data.type='ORTHO'
        ob.data.clip_end=550
        ob.data.ortho_scale=width
        n=Vector(direction).normalized()
        ob.location=Vector(focus)+n*240
        ob.rotation_euler=(-n).to_track_quat('-Z','Y').to_euler()
        if name=='plan':ob.rotation_euler=(0,0,pi/2)
    sc['review']='docs/asset-workflow/reviews/industrial-cores/large/grade-two/chemical-brief.md'
    return os.environ.get('CHEMICAL_VIEWS','front tanks gallery' if draft else 'front tanks gallery strategy roof presses plan').split()
