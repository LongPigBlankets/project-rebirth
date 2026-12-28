"""Run with blender -b --factory-startup --python craft_export.py."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kit import *
from finish_channels import output_dir,pack_existing
from envelope import SLATES
import textiles,leather,paper,insulation,valve,garage,rail,marine,hangar,oil,water,waste,maintenance,data
import bmesh

def envelope_colours(mesh,swatches,well=None):
    """Retain soil, grain and raised edges on GLBs without the Cycles nodes."""
    output=[]
    keys=[mat.name.split(':')[0] for mat in mesh.materials]
    for face in mesh.polygons:
        k=keys[face.material_index]
        upright=abs(face.normal.z)<.25
        # Give the narrow standing folds a different value from the broad pans.
        fold=k=='cream' and upright and face.area<.125
        for vi in face.vertices:
            r,g,b,alpha=swatches[face.material_index]
            x,y,z=mesh.vertices[vi].co
            dirt=max(0,1-z/1.25)
            shade=1-.32*dirt
            grain=sin(8.42*x+5.37*y+1.21*z)*sin(3.14*y-6.73*z)
            if k in ('brick','rock','stone','concrete','mortar'):
                shade*=.97+.115*grain
                if k=='mortar':shade*=.67
                if upright and abs(face.normal.z)<.01 and face.area<.01:shade*=.76
            elif k in ('cream','steel','galv','gun'):
                shade*=.95+.056*grain
                if fold:shade*=.72
            elif k in SLATES:
                shade*=.96+.142*grain
                if grain>.57:r,g,b=r*1.18,g*1.08,b*.81
            elif k in woodset:
                shade*=.96+.114*grain
            if well:
                # Sample in pad coordinates, even on meshes with animation pivots.
                # Rust and chalk marks run with the slope of each sheet.
                grade,part,origin=well
                u,v,h=x+origin.x,y+origin.y,z+origin.z
                cloud=sin(2.11*u+1.03*v)*sin(1.62*v-.81*h)+.44*grain
                if part=='Roofsheets':
                    streak=.6*sin(v*17.47+.72*u)+.4*sin(v*9.66-.27*u)
                    shade*=.94+(.093 if grade==1 else .056)*cloud+.092*streak
                    if grade==1:
                        wear=max(0.,min(1.,.93*streak+.34*cloud-.38+.51*max(0.,(7.-h)*1.7)))
                        r*=1+.23*wear
                        g*=1-.40*wear
                        b*=1-.65*wear
                elif part=='Pavingandfalls' and k=='paving':
                    # Blend the tile tones into a continuous yard, darken under plant.
                    r,g,b=(.38*q+.62*base for q,base in zip((r,g,b),(.331,.322,.295)))
                    wear=max(0.,1.-((u+.5)/9)**2-((v+2.)/6.5)**2)
                    shade*=1.21+.105*cloud-.34*wear
                elif k in ('silver','galv','gun','steel','iron','power','885240'):
                    shade*=.91+.073*cloud
                    if k in ('silver','galv'):
                        shade*=.94+.12*face.normal.z
                    if grade==1 and k in ('power','iron','gun','885240'):
                        patina=max(0.,cloud-.27)
                        r*=1.+.32*patina
                        b*=1.-.22*patina
                elif k in ('cream','green','brick'):
                    shade*=.94+.064*cloud
            output.extend((r*shade,g*shade,b*shade,alpha))
    return output

def export(builder,grade):
    m=Studio(builder.__name__,grade)
    builder.build(m)
    m.finish()
    export_model(m,grade)

def export_model(m,grade):
    out=output_dir(ROOT,m.key)
    out.mkdir(exist_ok=True,parents=True)
    for obj in list(bpy.context.scene.objects):
        if obj.type!="MESH" or obj.name.startswith("Shore water"):
            bpy.data.objects.remove(obj,do_unlink=True)
            continue
        mesh=obj.data
        obj.modifiers.clear()
        if obj.get('assembly')=='Pickup on hoist':
            # Preserve the production pickup's own painted surfaces and wheel colours.
            if mesh.color_attributes:
                attr=mesh.color_attributes[0]
                mesh.color_attributes.active_color_index=0
                if obj.name.startswith('Body_surface02'):
                    for value in attr.data:
                        r,g,b,a=value.color
                        value.color=(.39*r,.89*g,1.39*b,a)
            while mesh.uv_layers:mesh.uv_layers.remove(mesh.uv_layers[0])
            obj.name='HoistedPickup'+obj.name
            mesh.materials.clear()
            continue
        if m.key in ('hangar','oil'):
            # Keep the signed wing/rotor identifiers distinct through GLTF export.
            obj.name=obj.name.replace(' -1',' L').replace(' 1',' R')
        if obj.name.startswith('Robot -1'):obj.name=obj.name.replace('Robot -1','RobotL')
        if obj.name.startswith('Robot 1'):obj.name=obj.name.replace('Robot 1','RobotR')
        # Keep transparent panes on a separate surface for the runtime glass material.
        clear={i for i,mat in enumerate(mesh.materials) if mat.name.split(':')[0]=='clear'}
        if clear:
            pane=obj.copy()
            pane.data=mesh.copy()
            bpy.context.collection.objects.link(pane)
            pane.name='WindowPane'+obj.name.replace(' ','')
            for src,glass in ((mesh,False),(pane.data,True)):
                bm=bmesh.new()
                bm.from_mesh(src)
                bmesh.ops.delete(bm,geom=[f for f in bm.faces if (f.material_index in clear)!=glass],context='FACES')
                bm.to_mesh(src)
                bm.free()
            pane.data.materials.clear()
        if not mesh.polygons:
            bpy.data.objects.remove(obj,do_unlink=True)
            continue
        if obj.name.startswith('Discharge'):obj.name='Discharge'
        if obj.name=='Pile pier':
            for vertex in mesh.vertices:
                if vertex.co.z<.01:vertex.co.z=-2
        obj.name=obj.name.replace(' ','').replace('-','')
        colours=[tuple(mat.diffuse_color) for mat in mesh.materials]
        col=mesh.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
        if hasattr(m,'ends') or m.key in ('hangar','oil','water','waste','maintenance','data') or obj.name in ('Fittinghall','Yardoffices','Standingseamroof','Railbaywalls','Archedspandrels','Buttressesandgutters','Workshopwalls','Northlights','Machinehall','Drywing','Trusscanopy','Stoneandconcretereveals','Stoneplinthandboardedgables','Standingseamwallpanels','Sealedroofmembrane','Masonryquoins'):
            col.data.foreach_set('color',envelope_colours(mesh,colours,(grade,obj.name,obj.location) if m.key=='oil' else None))
        else:
            col.data.foreach_set('color',[v for f in mesh.polygons for _ in f.loop_indices for v in colours[f.material_index]])
        pack_existing(mesh,col)
        mesh.materials.clear()
    if m.key=='oil':
        pipe_marker('heat_in',bpy.data.objects['Heatingjacket'],(-15,0,.45),0)
        pipe_marker('oil_out',bpy.data.objects['Oiloutlet'],(15,-6,.45),0)
        if grade==2:
            pipe_marker('gas_out',bpy.data.objects['Closedgasheader'],(8,15,.45),1)
            pipe_marker('water_out',bpy.data.objects['Producedwaterandcondensate'],(14,15,.45),1)
    # Keep both west-facing oil connections distinct on the same assembly.
    ports={
        'water':[('dirty_in','Westrawinlet',0,-m.w/2),('water_out','Eastcleanoutlet',0,m.w/2),
                 ('sludge_out','Northsludgeoutlet',1,m.d/2)],
        'waste':[('oil_in','Heatedtransfer',0,-m.w/2),('heavy_out','Heatedtransfer',0,-m.w/2),
                 ('toxic_out','Sludgeoutlet',1,m.d/2)] if grade==2 else []
    }
    for name,part,axis,end in ports.get(m.key,[]):
        obj=bpy.data.objects[part]
        ring=[v.co for v in obj.data.vertices if abs(v.co[axis]-end)<.0001]
        if part=='Heatedtransfer':
            ring=[v for v in ring if (v.y<0)==(name=='oil_in')]
        marker=bpy.data.objects.new('Port_'+name,None)
        marker.location=sum(ring,Vector((0,0,0)))/len(ring)
        bpy.context.collection.objects.link(marker)
    for name,(mesh,p) in getattr(m,'ends',{}).items():
        axis=0 if abs(p.x)==m.grid[0] else 1
        ring=[Vector(v) for v in mesh.vertices if abs(v[axis]-p[axis])<.0001]
        assert ring and (sum(ring,Vector())/len(ring)-p).length<.001,name
        marker=bpy.data.objects.new('Port_'+name,None)
        marker.location=p
        bpy.context.collection.objects.link(marker)
    bpy.ops.export_scene.gltf(filepath=str(out/(m.name+'.glb')),export_format='GLB',export_materials='NONE',
        export_vertex_color='ACTIVE',export_active_vertex_color_when_no_material=True,export_yup=True,
        export_texcoords=True,export_animations=False)

if __name__=='__main__':
    for builder in (leather,textiles,paper,insulation,valve,garage,rail,marine,hangar,oil,water,waste,maintenance,data):
        if '--' in sys.argv and builder.__name__ not in sys.argv[sys.argv.index('--')+1:]:continue
        for g in range(1,1+len(next(f for f in PLAN if f["id"]==builder.__name__)["grades"])):
            export(builder,g)
