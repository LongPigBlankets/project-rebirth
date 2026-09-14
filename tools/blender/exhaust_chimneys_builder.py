"""Clean, reusable three-stack exhaust module; metres, Godot Y-up.
Run Blender --background --python this.py -- --kind exhaust_chimneys --output DIR --project REPO.
The sole external connector remains the Ventilation exhaust at (0, 3.2, 3).
"""
from pathlib import Path
import sys
project = sys.argv[sys.argv.index('--project') + 1]
source = Path(project, 'tools/blender/exhaust_builder.py').read_text()
exec(compile(source.split("\nexport_asset('exhaust_tower'")[0], 'exhaust_shared', 'exec'))

silver = mat('Chimney_PolishedSteel', (.65, .70, .74), .29, .78)
seams = mat('Chimney_BrushedFittings', (.35, .40, .44), .38, .72)
soot = mat('Chimney_InteriorSoot', (.035, .039, .04), .92, .08)
rim_soot = mat('Chimney_RimSoot', (.12, .14, .15), .72, .20)
pad = mat('Chimney_AnchorPads', (.28, .29, .27), .91)
# Helpers with default materials must also use clean metal, never legacy rust.
accent = seams
iron = seams

def soot_maps():
    # Small shared cylindrical bake: matte charcoal-black, like the heat vault,
    # with a soft smoky fringe rather than a solid scalloped strip of paint.
    from mathutils import noise
    width,height=512,256
    color=[]; orm=[]
    smooth=lambda t: max(0,min(1,t))**2*(3-2*max(0,min(1,t)))
    srgb=lambda c: c*12.92 if c<=.0031308 else 1.055*c**(1/2.4)-.055
    for y in range(height):
        v=y/(height-1)
        for x in range(width):
            t=x/(width-1)*math.tau
            p=Vector((math.cos(t)*2,math.sin(t)*2,v*3))
            cloud=noise.fractal(p,1,2,4)
            grain=noise.noise(p*22)
            amount=smooth((v-.16+cloud*.19)/.65)
            black=max(.004,.009+grain*.004)
            # PNG colour channels are sRGB; glTF scalar base colours are linear.
            color.extend([srgb(c*(1-amount)+black*amount) for c in [.65,.70,.74]]+[1])
            orm.extend([1,.29+.65*amount,.78*(1-amount)+.025*amount,1])
    nodes=rim_soot.node_tree.nodes; links=rim_soot.node_tree.links
    bs=nodes.get('Principled BSDF')
    for name,pixels in [('chimney_soot_color',color),('chimney_soot_orm',orm)]:
        image=bpy.data.images.new(name,width=width,height=height,alpha=True)
        image.colorspace_settings.name='sRGB' if name.endswith('color') else 'Non-Color'
        image.pixels.foreach_set(pixels); image.pack()
        tex=nodes.new('ShaderNodeTexImage'); tex.image=image; tex.extension='EXTEND'
        if name.endswith('color'): links.new(tex.outputs['Color'],bs.inputs['Base Color'])
        else:
            split=nodes.new('ShaderNodeSeparateColor'); links.new(tex.outputs['Color'],split.inputs[0])
            links.new(split.outputs['Green'],bs.inputs['Roughness'])
            links.new(split.outputs['Blue'],bs.inputs['Metallic'])
soot_maps()

def soot_tip(b,x,z,top,radius):
    n={'near':48,'medium':28,'far':16}[b.lod]
    points=[]
    for y in [top-.95,top]:
        for i in range(n+1):
            t=i*math.tau/n; r=radius(y)
            points.append((x+r*math.cos(t),y,z+r*math.sin(t)))
    ob=surface(b,'Smoky_tip',points,[(i,i+1,i+n+2,i+n+1) for i in range(n)],rim_soot,True)
    for face in ob.data.polygons:
        for li in face.loop_indices:
            index=ob.data.loops[li].vertex_index
            ob.data.uv_layers.active.data[li].uv=((index%(n+1))/n,index//(n+1))

def rounded_header(b):
    # A single swept U header: both ends turn smoothly into the outer stacks.
    n={'near':10,'medium':6,'far':3}[b.lod]; r=.55
    pts=[(-1.50,3.2,-.08),(-1.50,3.2,.65)]
    pts += [(-.95-r*math.cos(t),3.2,.65+r*math.sin(t)) for t in [i*math.pi/2/n for i in range(1,n+1)]]
    pts.append((.95,3.2,1.20))
    pts += [(.95+r*math.sin(t),3.2,.65+r*math.cos(t)) for t in [i*math.pi/2/n for i in range(1,n+1)]]
    pts.append((1.50,3.2,-.08))
    header=tube(b,'Continuous_swept_header',pts,.27,.028,silver)
    trunk=tube(b,'Continuous_center_intake',[(0,3.2,-.08),(0,3.2,2.47)],.27,.028,silver)
    # Weld the intersection instead of leaving intersecting closed end caps.
    bpy.context.view_layer.objects.active=header
    mod=header.modifiers.new('Welded_tee','BOOLEAN'); mod.operation='UNION'; mod.object=trunk
    bpy.ops.object.modifier_apply(modifier=mod.name); bpy.data.objects.remove(trunk,do_unlink=True)
    # Round-to-square transition meets the existing ventilation flange exactly.
    count={'near':32,'medium':16,'far':8}[b.lod]; points=[]
    for z in [2.45,2.86]:
        for inner in [False,True]:
            for i in range(count):
                t=i*math.tau/count; radius=.27-(.028 if inner else 0)
                scale=radius if z<2.5 else radius/max(abs(math.sin(t)),abs(math.cos(t)))
                points.append((scale*math.cos(t),3.2+scale*math.sin(t),z))
    faces=[]
    for i in range(count):
        j=(i+1)%count
        faces.extend([(i,j,j+2*count,i+2*count),(i+count,i+3*count,j+3*count,j+count),
                      (i,i+count,j+count,j),(i+2*count,j+2*count,j+3*count,i+3*count)])
    surface(b,'Round_to_square_adapter',points,faces,silver,True)
    b.duct('Single_ventilation_flange',(0,3),(0,1),.16,height=3.2,width=.54,depth=.52,m=seams)
    for z in [1.82,2.40]: tube(b,'Intake_coupling',[(0,3.2,z-.025),(0,3.2,z+.025)],.29,.025,seams)

def shell(b, name, x, z, rings, material):
    n = {'near': 48, 'medium': 28, 'far': 16}[b.lod]
    points = [(x + r * math.cos(i * math.tau / n), y,
               z + r * math.sin(i * math.tau / n)) for y, r in rings for i in range(n)]
    faces = [(j*n+i, j*n+(i+1)%n, (j+1)*n+(i+1)%n, (j+1)*n+i)
             for j in range(len(rings)-1) for i in range(n)]
    ob = surface(b, name, points, faces, material, True)
    return ob

def chimneys(b):
    for index, (x, top) in enumerate([(-1.50, 9.40), (0, 10.30), (1.50, 11.20)]):
        z = -.42
        plate(b, 'Discrete_anchor_pad', (x, .10, z), (1.48, .20, 1.56), pad)
        plate(b, 'Steel_anchor_plate', (x, .25, z), (1.44, .10, 1.50), seams)
        # Full-height freestanding welded metal shells: no masonry or thin stilts.
        radius = lambda y: .43+.22*(1-(y-.30)/(top-.30))+.055*max(0,1-(y-.30)/2.5)**2
        shell(b, 'Tapered_stack_%d'%index, x, z,
              [(y,radius(y)) for y in [.30,1.2,2.8,top-.95]], silver)
        soot_tip(b,x,z,top,radius)
        # Real open mouth and visible dark inside, no solid cap.
        shell(b, 'Open_sooted_mouth', x,z,[(top,.43),(top,.385),(top-.75,radius(top-.75)-.045)],soot)
        shell(b, 'Base_socket', x,z,[(.30,.723),(.43,.723),(.43,radius(.43))],seams)
        # Fine welded seams, subdued rather than thick decorative iron bands.
        for y in [2.75,5.5,8.15]:
            r=radius(y)
            shell(b,'Welded_course_seam',x,z,[(y-.014,r+.006),(y+.014,r+.006)],seams)
        for sign in [-1,1]:
            for dz in [-.46,.46]:
                # Triangular anchor stiffeners meet both the shell and base plate.
                pts=[(x+sign*.49,.30,z+dz),(x+sign*.69,.30,z+dz),
                     (x+sign*.49,.84,z+dz)]
                surface(b,'Anchor_gusset',pts+[(px,py,pz+.035) for px,py,pz in pts],
                        [(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],seams)
                if b.lod=='near':
                    b.cyl('Anchor_nut',(x+sign*.53,.34,z+dz),.045,.06,seams,n=6)
        # Service hatch conforms to the front of the broad lower shell.
        plate(b,'Inspection_hatch',(x,1.12,z+.65),(.47,.60,.07),seams)
        plate(b,'Hatch_face',(x,1.12,z+.70),(.38,.49,.035),silver)
        if b.lod!='far':
            b.beam('Hatch_handle',(x+.10,1.06,z+.76),(x+.10,1.20,z+.76),.025,seams)
            tube(b,'Drain',[(x,.65,z+.67),(x,.40,z+.90)],.035,.008,seams)
    rounded_header(b)
    for x in [-.22,.22]:
        b.beam('Inlet_support',(x,.15,2.12),(x,2.94,2.12),.07,seams)
        plate(b,'Support_foot',(x,.10,2.12),(.30,.20,.32),pad)
    # Compact rear maintenance ladder, with cage only in the close LOD.
    if b.lod!='far':
        for x in [-.23,.23]: b.beam('Ladder_rail',(x,.32,-1.35),(x,9.90,-1.35),.035,seams)
        for i in range(32): b.beam('Ladder_rung',(-.23,.45+i*.29,-1.35),(.23,.45+i*.29,-1.35),.025,seams)
        for y in [1.3,3.5,5.8,8.1]:
            for x in [-.23,.23]: b.beam('Ladder_bracket',(x,y,-1.35),(x,y,-.90),.032,seams)
        if b.lod=='near':
            for y in [3.0,4.6,6.2,7.8,9.4]:
                pts=[(.44*math.cos(math.pi*i/12),y,-1.34-.44*math.sin(math.pi*i/12)) for i in range(13)]
                for p,q in zip(pts,pts[1:]): b.beam('Ladder_safety_hoop',p,q,.028,seams)
            for x,z in [(-.44,-1.34),(0,-1.78),(.44,-1.34)]: b.beam('Cage_rail',(x,3,z),(x,9.4,z),.022,seams)

export_asset('exhaust_chimneys',chimneys,{
    'Port_exhaust_in':(0,3.2,3),'ExhaustOutlet':(0,10.3,-.42),
    'StackMouth_left':(-1.50,9.4,-.42),'StackMouth_center':(0,10.3,-.42),
    'StackMouth_right':(1.50,11.2,-.42)})
