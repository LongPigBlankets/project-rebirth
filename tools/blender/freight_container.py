"""One corrugated freight container sized for the regular flatbed.

blender -b --factory-startup --python tools/blender/freight_container.py -- OUTPUT_DIR
"""
import sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fortification_builder import FortificationMesh, linear

bpy.ops.wm.read_factory_settings(use_empty=True)
m=FortificationMesh()
frame, paint, rib = '24434D','37606D','477582'
metal, dark, amber = 'B7BAB1','192A30','E6AD45'
m.block(0,0,.018,2.29,11.19,2.30,paint)
for i in range(40):
    y=(i-19.5)*.275
    # Pressed side channels and shallower ribs across the roof.
    for s in (-1,1):
        section=[(1.14,y-.104),(1.179,y-.063),(1.179,y+.063),(1.14,y+.104)]
        m.solid([[(s*x,s*v,z) for x,v in section] for z in (.108,2.275)],rib)
    m.block(0,y,2.317,2.03,.154,.03,rib,.044,.94)
for s in (-1,1):
    for z in (.005,2.275):
        m.block(s*1.149,0,z,.094,11.42,.098,frame)
        m.block(0,s*5.645,z,2.32,.113,.098,frame)
    for end in (-1,1):
        x,y=s*1.127,end*5.632
        m.block(x,y,.02,.143,.163,2.33,frame,.013)
        for z in (0,2.26):
            m.block(x,y,z,.16,.184,.124,dark,.014)
            m.block(x,y,z+.007,.162,.186,.083,metal,.012)
            m.block(x,y,z+.123,.064,.104,.003,'0F171B',.022)
        for j in range(3):
            m.block(s*1.2,y,.139+.081*j,.008,.13,.058,amber)
        for j in range(4):
            m.block(s*1.182,end*5.21,2.004+j*.044,.02,.287,.022,dark)
    # Front wall and rear door with pressed panels, gaskets and locking rods.
    m.block(s*.533,-5.62,.107,1.05,.055,2.161,dark)
    m.block(s*.533,-5.657,.128,1.013,.026,2.118,paint)
    for j in range(4):
        m.block(s*.533,-5.673,.208+j*.52,.955,.022,.36,rib,.01)
        m.block(s*(.147+j*.253),5.617,.11,.13,.06,2.154,rib,.017)
        m.block(s*1.014,-5.7,.25+j*.57,.156,.058,.066,metal)
    for x in (s*.18,s*.851):
        m.post((x,-5.715,.128),(x,-5.715,2.26),.019,metal)
        for z in (.16,.691,1.626,2.136):
            m.block(x,-5.718,z,.063,.055,.077,frame)
        m.block(x-s*.088,-5.74,.829,.219,.022,.038,metal)
    for i in range(7):
        m.block(s*1.198,(i-3)*1.64,.049,.009,.24,.025,amber if i%2==0 else metal)
    # Raised frames receive the game-generated cargo posters.
    m.block(s*1.179,0,.404,.035,1.599,1.599,frame)
m.block(0,0,2.345,1.65,1.65,.029,frame,.02)
mesh=bpy.data.meshes.new('Container')
mesh.from_pydata(m.vertices,[],m.faces)
mesh.update()
assert not mesh.validate()
color=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
for face,c in zip(mesh.polygons,m.finishes,strict=True):
    rgb=tuple(linear(c[j:j+2]) for j in (0,2,4))
    for i in face.loop_indices:
        color.data[i].color=(*rgb,1)
mat=bpy.data.materials.new('Freight enamel')
mat.use_nodes=True
shader=mat.node_tree.nodes['Principled BSDF']
node=mat.node_tree.nodes.new('ShaderNodeVertexColor')
node.layer_name='Color'
mat.node_tree.links.new(node.outputs[0],shader.inputs['Base Color'])
shader.inputs['Roughness'].default_value=.67
mesh.materials.append(mat)
obj=bpy.data.objects.new('freight_container',mesh)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.update()
print('SIZE',obj.dimensions)
out=Path(sys.argv[sys.argv.index('--')+1])
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'freight_container.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(out/'freight_container.glb'),export_format='GLB')
