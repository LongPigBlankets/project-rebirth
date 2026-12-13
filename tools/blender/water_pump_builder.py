"""Approved tall water-pump family. Godot metres; editable rest-pose groups.

All tower access is allocated before process equipment. Circular elbows preserve
straight tangencies; no shared geometry/material helper is modified here.
"""
from pathlib import Path
import math
import sys
project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(), 'candidate_kit', 'exec'))
import industrial_finishes

GRADE = SPEC['grade']
WATER = paint('Water')
PIPE_CLAY = paint('PipeClay') if GRADE == 1 else None
PIPE_WATER = paint('PipeWaterCloth' if GRADE == 1 else 'PipeWaterMark') if GRADE < 3 else None
# Read existing pipeworks maps; never regenerate shared textures during a build.
if GRADE == 1:
    for material, filename in ((PIPE_CLAY, 'ClayBrown'), (PIPE_WATER, 'ClothWater')):
        tex = material.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(str(Path(project, 'assets/materials/pipes', filename + '.png')), check_existing=True)
        tex.image.colorspace_settings.name = 'sRGB'
        tex.image.pack()
        material.node_tree.links.new(tex.outputs['Color'], material.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
FINISHES = {n: paint(n) for n in ('FineConcrete', 'ForgedIron', 'SheetGrey', 'SatinSteel', 'CoatedCabinet')} if GRADE > 1 else {}


def recoloured_map(material, factor, name):
    """Bake a family-only finish while retaining the shared texture's grain.

    Input image pixels are scene-linear. The packed map is an explicit material
    choice, not a lighting/camera change, and never overwrites shared assets.
    """
    bs=material.node_tree.nodes.get('Principled BSDF')
    link=next(iter(bs.inputs['Base Color'].links))
    source=link.from_node.image
    image=bpy.data.images.new(name,width=source.size[0],height=source.size[1],alpha=True)
    image.colorspace_settings.name=source.colorspace_settings.name
    import numpy as np
    pixels=np.empty(len(image.pixels),dtype=np.float32)
    source.pixels.foreach_get(pixels)
    pixels.reshape(-1,4)[:,:3]*=factor
    np.clip(pixels,0,1,out=pixels)
    image.pixels.foreach_set(pixels)
    target=Path(a.output,'textures',name+'.png')
    target.parent.mkdir(parents=True,exist_ok=True)
    image.filepath_raw=str(target)
    image.file_format='PNG'
    image.save()
    image.pack()
    link.from_node.image=image


if GRADE==1:
    wood=_apply_token(wood,'Local_PalePumpTimber')
    recoloured_map(wood,1.4,'WaterPump_PaleTimber')
elif GRADE==2:
    OILED_IRON=paint('OiledPumpIron')
    industrial_finishes.bind(OILED_IRON,project,'ForgedIron')
    recoloured_map(OILED_IRON,.35,'WaterPump_OiledIron')


def finish(b):
    if GRADE == 1:
        # Same shared timber maps; metre-scale grain follows each timber's length.
        for ob in b.col.objects:
            if ob.type!='MESH' or not any(m is wood for m in ob.data.materials):
                continue
            mesh=ob.data
            if not mesh.uv_layers.active:
                continue
            extent=[max(v.co[i] for v in mesh.vertices)-min(v.co[i] for v in mesh.vertices) for i in range(3)]
            along=ob.get('wood_grain_axis',max(range(3),key=lambda i:extent[i]))
            for face in mesh.polygons:
                cross=next(i for i in range(3) if i!=along and abs(face.normal[i])<.9)
                axis=along if abs(face.normal[along])<.9 else next(i for i in range(3) if i!=cross and abs(face.normal[i])<.9)
                for li in face.loop_indices:
                    co=mesh.vertices[mesh.loops[li].vertex_index].co
                    mesh.uv_layers.active.data[li].uv=(co[cross]*1.6,co[axis]*.45)
        return
    industrial_finishes.bind(FINISHES['SheetGrey'], project, 'SheetGrey')
    roles = {iron.name: 'ForgedIron', concrete.name: 'FineConcrete',
             stainless.name: 'SatinSteel', cabinet_grey.name: 'CoatedCabinet'}
    industrial_finishes.apply(b.col.objects, project, lambda n: FINISHES[n],
                             lambda ob, old: roles.get(old.name), uv_scale=2.5,
                             weathering_retention=.18)
    if GRADE==2:
        for ob in b.col.objects:
            if ob.type=='MESH':
                for i,material in enumerate(ob.data.materials):
                    if material is FINISHES['ForgedIron']: ob.data.materials[i]=OILED_IRON


def duct(b, name, points, radius, material, bend=None, open_end=False, open_start=False, bands=()):
    """Orthogonal circular elbows with exact tangents and explicit space checks."""
    pts = [Vector(p) for p in points]
    if len(pts) == 2:
        ob=lean_tube(b, name, points, radius, lod_pick(b, 16, 10, 6), material,caps=not (open_end or open_start))
        return ob
    bends = [bend or max(radius * 2.5, .10)] * (len(pts)-2)
    rings = [(pts[0], (pts[1]-pts[0]).normalized())]
    for i in range(1, len(pts)-1):
        u = (pts[i]-pts[i-1]).normalized()
        v = (pts[i+1]-pts[i]).normalized()
        r = bends[i-1]
        assert abs(u.dot(v)) < 1e-5, (name, 'non-orthogonal route')
        assert (pts[i]-pts[i-1]).length > r + (bends[i-2] if i > 1 else 0) + .008, (name, 'short tangent')
        assert r > radius, (name, 'pinched elbow')
        start = pts[i]-u*r
        centre = start+v*r
        for j in range(lod_pick(b, 8, 5, 3)+1):
            a = math.pi*.5*j/lod_pick(b, 8, 5, 3)
            rings.append((centre-v*r*math.cos(a)+u*r*math.sin(a), u*math.cos(a)+v*math.sin(a)))
    assert (pts[-1]-pts[-2]).length > bends[-1]+.008, (name, 'short last tangent')
    rings.append((pts[-1], (pts[-1]-pts[-2]).normalized()))
    # Split actual pipe faces for contents markings: no overlaid cylinders or
    # change to the bore, routing, footprint, or worker clearance.
    if bands:
        split = []
        for (a, ta), (c, tc) in zip(rings, rings[1:]):
            split.append((a, ta))
            if abs(a.x-c.x) < 1e-6 and abs(a.z-c.z) < 1e-6 and abs(a.y-c.y) > .001:
                cuts = [h+d for h in bands for d in (-.135,.135) if min(a.y,c.y) < h+d < max(a.y,c.y)]
                for y in sorted(cuts, reverse=c.y<a.y):
                    split.append((Vector((a.x,y,a.z)), ta))
        split.append(rings[-1])
        rings = split
    count = lod_pick(b, 16, 10, 6)
    vertices = []
    for p, tangent in rings:
        ref = Vector((0, 1, 0)) if abs(tangent.y) < .9 else Vector((0, 0, 1))
        u = tangent.cross(ref).normalized()
        v = tangent.cross(u).normalized()
        vertices.extend(tuple(p+radius*(u*math.cos(i*math.tau/count)+v*math.sin(i*math.tau/count))) for i in range(count))
    faces = [(j*count+i, j*count+(i+1)%count, (j+1)*count+(i+1)%count, (j+1)*count+i) for j in range(len(rings)-1) for i in range(count)]
    if not open_start:
        faces.append(tuple(range(count-1,-1,-1)))
    if not open_end:
        faces.append(tuple((len(rings)-1)*count+i for i in range(count)))
    ob = surface(b, name, vertices, faces, material, True)
    if bands:
        ob.data.materials.append(PIPE_WATER)
        for j in range(len(rings)-1):
            a,c = rings[j][0],rings[j+1][0]
            if abs(a.x-c.x)<1e-6 and abs(a.z-c.z)<1e-6 and any(abs((a.y+c.y)/2-h)<.135001 for h in bands):
                for face in ob.data.polygons[j*count:(j+1)*count]:
                    face.material_index=1
    return ob


def timber_floor(b,name,p,size):
    """Tongued planks, shallow joints; one floor mesh preserves audit identity."""
    x,y,z=p;sx,sy,sz=size
    parts=[b.box(name,(x,y-.003,z),(sx,sy-.006,sz),wood,bevel=0)]
    n=lod_pick(b,max(3,math.ceil(sz/.20)),max(3,math.ceil(sz/.32)),max(2,math.ceil(sz/.50)))
    for i in range(n):
        parts.append(b.box(name+'_board',(x,y+sy/2-.003,z-sz/2+(i+.5)*sz/n),(sx,.006,sz/n-.004),wood,bevel=0))
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts:ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.object.join()
    parts[0].name=name;parts[0]['wood_grain_axis']=0
    return parts[0]


def open_funnel(b,name,x,z,bottom,top,material):
    n=lod_pick(b,20,12,8);verts=[]
    for y,r in ((bottom,.045),(top,.095),(bottom,.033),(top,.083)):
        verts.extend((x+r*math.cos(i*math.tau/n),y,z+r*math.sin(i*math.tau/n)) for i in range(n))
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces.extend([(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(n+i,n+j,3*n+j,3*n+i),(i,2*n+i,2*n+j,j)])
    return surface(b,name,verts,faces,material,True)


def rail(b, name, p, q, y, material):
    material = safety_yellow if GRADE == 3 else material
    for x,z in (p,q):
        b.beam(name+'_post', (x,y,z), (x,y+1.02,z), .045, material)
    for h in (.50, 1.00):
        b.beam(name+'_bar', (p[0],y+h,p[1]), (q[0],y+h,q[1]), .035, material)
    b.beam(name+'_toe', (p[0],y+.075,p[1]), (q[0],y+.075,q[1]), .09, material)


def access(b, levels, material):
    """Alternating north/south through ladders in a dedicated one-metre east bay.

    Receiving floors stop .20m behind rung planes. Opposite ends extend .45m
    beyond the next ladder plane, supporting an actual approach body and feet.
    """
    for x in (.52, 1.94):
        for z in (-1.94,1.94):
            column(b, 'AccessSupport', x,z,0,levels[-1] if z<0 else levels[-2], .09, material,base=False)
            b.box('AccessSupport_base',(min(x,1.91),.025,max(-1.91,min(1.91,z))),(.15,.05,.15),material,bevel=0)
    b.box('AccessGroundPad', (1.25,levels[0]/2,0), (1.40,levels[0],3.90), material, bevel=0)
    for i,(lo,hi) in enumerate(zip(levels,levels[1:])):
        sign = 1 if i%2 == 0 else -1
        plane = sign*1.45
        edge = sign*1.25
        zmin,zmax = (-1.95,1.25) if sign > 0 else (-1.25,1.95)
        name = 'Access%02d' % (i+1)
        if GRADE==1:
            timber_floor(b,name+'_landing',(1.25,hi-.055,(zmin+zmax)/2),(1.40,.11,zmax-zmin))
        else:
            b.box(name+'_landing', (1.25,hi-.055,(zmin+zmax)/2), (1.40,.11,zmax-zmin),material,bevel=0)
        for edge_z in (zmin,zmax):
            z=max(-1.89,min(1.89,edge_z))
            b.beam(name+'_crossbearer',(.20,hi-.13,z),(1.94,hi-.13,z),.12,material)
        # Side rails stop at the receiving edge; the exit is an actual opening.
        rail(b,name+'_outerguard',(1.95,zmin),(1.95,zmax),hi,material)
        if i == len(levels)-2 or GRADE == 3 or (GRADE == 2 and i == 0):
            rail(b,name+'_innerguard',(.55,zmin),(.55,-.42),hi,material)
            rail(b,name+'_innerguard',(.55,.42),(.55,zmax),hi,material)
        else:
            rail(b,name+'_innerguard',(.55,zmin),(.55,zmax),hi,material)
        far = -sign*1.95
        rail(b,name+'_farend',(.55,far),(1.95,far),hi,material)
        for a,c in ((.55,.56),(1.34,1.95)):
            rail(b,name+'_exitreturn',(a,edge),(c,edge),hi,material)
        # Open service gate parks on the inner jamb, clear of the eastward dismount jog.
        b.beam(name+'_gatehinge',(.56,hi,edge),(.56,hi+1.02,edge),.035,safety_yellow if GRADE==3 else material)
        for yy in (hi+.50,hi+1.0):
            b.beam(name+'_gate_open',(.56,yy,edge),(.56,yy,edge-sign*.70),.028,safety_yellow if GRADE==3 else material)
        for side in (-1,1):
            x= .94+side*.275
            b.beam(name+'_stile',(x,lo,plane),(x,hi-.28,plane),.045,material)
            b.beam(name+'_flare',(x,hi-.28,plane),( .94+side*.36,hi,plane),.045,material)
            b.beam(name+'_handhold',( .94+side*.36,hi,plane),( .94+side*.36,hi+1.0,plane),.045,material)
            b.box(name+'_foot',(x,lo+.025,plane),(.12,.05,.15),material,bevel=0)
            for yy in (lo+.3,(lo+hi)/2,hi-.25):
                b.beam(name+'_standoff',(x,yy,plane),(x,yy,plane-sign*.22),.045,material)
            b.beam(name+'_ladderhost',(x,lo,plane-sign*.22),(x,hi-.10,plane-sign*.22),.07,material)
        first,last=lo+.25,hi-.20
        count=max(2,math.ceil((last-first)/(.28 if b.lod!='far' else .56))+1)
        for rung in range(count):
            yy=first+(last-first)*rung/(count-1)
            b.beam(name+'_rung',(.665,yy,plane),(1.215,yy,plane),.032,material)
    # Header/equipment service bridge: wall-side guard openings are intentionally
    # authored separately by each grade, to match a real service face.


def frame(b, top, material, levels):
    for x in (-1.45,.20):
        for z in (-1.05,1.05):
            if GRADE==3:
                column(b,'Hero_TowerPost_LowerCoat',x,z,0,2.6,.12,blue)
                column(b,'Hero_TowerPost_UpperSteel',x,z,2.6,top,.12,material,base=False)
            else:
                column(b,'Hero_TowerPost',x,z,.0,top,.15 if GRADE==1 else .12,material)
    for y in levels:
        coat=blue if GRADE==3 and y<=2.6 else material
        for z in (-1.05,1.05):
            b.beam('Hero_TowerCrosshead',(-1.45,y,z),(.20,y,z),.16,coat)
        for x in (() if GRADE==2 and y==9.1 else (-1.45,.20)):
            b.beam('Hero_TowerTie',(x,y,-1.05),(x,y,1.05),.14,coat)
    for i,(lo,hi) in enumerate(zip(levels,levels[1:])):
        # Bracing stays on west and north structural faces, outside the east bay.
        coat=blue if GRADE==3 and hi<=2.6 else material
        brace_x=-1.58 if GRADE==2 and lo==6.1 else -1.45
        b.beam('Hero_TowerWestBrace',(brace_x,lo,(-1 if i%2 else 1)*1.05),(brace_x,hi,(1 if i%2 else -1)*1.05),.105,coat)
        if brace_x!=-1.45:
            for y,z in ((lo,(-1 if i%2 else 1)*1.05),(hi,(1 if i%2 else -1)*1.05)):
                b.beam('HeaderBraceSeat',(-1.45,y,z),(brace_x,y,z),.08,material)
        b.beam('Hero_TowerNorthBrace',(-1.45 if i%2 else .20,lo,-1.05),(.20 if i%2 else -1.45,hi,-1.05),.105,coat)
    if b.lod=='near':
        for y in levels:
            for x in (-1.45,.20):
                b.cyl('FrameJointPeg' if GRADE==1 else 'FrameJointBolt',(x,y,1.145),.035,.07,material,axis='z',n=6)


def service_bridge(b,y,z,material):
    b.box('ServiceBridge',( .40,y-.055,z),(.40,.11,.76),material,bevel=0)
    for zz in (z-.38,z+.38):
        b.beam('ServiceBridgeBearer',(.15,y-.13,zz),(.65,y-.13,zz),.10,material)


def build(b):
    {'pump':g1,'pump_g2':g2,'pump_g3':g3}[SPEC['id']](b)
    finish(b)
    if b.lod == 'near':
        bpy.context.view_layer.update()
        pts=[ob.matrix_world @ Vector(c) for ob in b.col.objects if ob.type=='MESH' for c in ob.bound_box]
        assert max(p.z for p in pts) >= 10.0, 'Owner tall tower minimum is 10 actual metres'


def header(b, timber=False):
    """Atmospheric vessel: fill, draw-off and overflow are separate penetrations."""
    m=wood if timber else iron
    cx,cz=-.65,0
    r=.72 if timber else .82
    bottom,top=(9.16 if timber else 7.40),(10.10 if timber else 10.35)
    if timber:
        b.box('Hero_HeaderBottom',(cx,bottom+.05,0),(1.44,.10,1.44),wood)
        count=lod_pick(b,9,6,4)
        for side in (-1,1):
            b.box('HeaderTonguedInnerWall',(cx,(bottom+top)/2,side*(r-.045)),(1.40,top-bottom,.035),wood,bevel=0)
            b.box('HeaderTonguedInnerWall',(cx+side*(r-.045),(bottom+top)/2,0),(.035,top-bottom,1.40),wood,bevel=0)
            for i in range(count):
                p=-r+(i+.5)*2*r/count
                b.box('Hero_HeaderPlank',(cx+p,(bottom+top)/2,side*r),(2*r/count-.003,top-bottom,.075),wood,bevel=.002)
                b.box('Hero_HeaderPlank',(cx+side*r,(bottom+top)/2,p),(.075,top-bottom,2*r/count-.003),wood,bevel=.002)
            for yy in (bottom+.12,top-.14):
                b.box('HeaderTimberBinding',(cx,yy,side*(r+.045)),(1.56,.09,.065),wood)
                b.box('HeaderTimberBinding',(cx+side*(r+.045),yy,0),(.065,.09,1.56),wood)
        # Compact shallow weather cover, planked rather than an oversize roof.
        for side in (-1,1):
            for i in range(count):
                x0=cx-.79+i*1.58/count+.002;x1=cx-.79+(i+1)*1.58/count-.002
                vs=[(x,y,z) for x in (x0,x1) for y,z in ((10.27,0),(10.12,side*.79),(10.18,side*.79),(10.33,0))]
                surface(b,'HeaderWeatherCoverBoard',vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],wood)
    else:
        middle=bottom+.35
        b.cyl('Hero_HeaderLowerCoat',(cx,(bottom+middle)/2,cz),r,middle-bottom,blue,n=lod_pick(b,24,16,10))
        b.cyl('Hero_HeaderUpperSteel',(cx,(middle+top)/2,cz),r,top-middle,m,n=lod_pick(b,24,16,10))
        for y in (bottom+.08,top-.12):
            annulus(b,'HeaderBinding',(cx,y,cz),'y',r,r+.035,.075,m,n=lod_pick(b,24,16,10))
    # Separate cover with vertical vent neck makes its atmospheric status explicit.
    if not timber:
        b.cyl('HeaderWeatherCover',(cx,top+.06,cz),r+.035,.12,blue,n=lod_pick(b,24,16,10))
    duct(b,'HeaderScreenedVent',[(cx,top+.10,cz),(cx,10.42 if timber else 10.88,cz)],.06,PIPE_CLAY if timber else m,open_end=True)
    b.cyl('HeaderVentCap',(cx,10.47 if timber else 10.97,cz),.15,.06,PIPE_CLAY if timber else m,n=12)
    # Service hatch on east face, directly beside the supported bridge.
    b.box('HeaderInspectionHatch',(cx+r,9.62,.0),(.08,.54,.50),m,bevel=.018)
    b.beam('HeaderHatchHandle',(cx+r+.05,9.55,-.13),(cx+r+.05,9.72,-.13),.035,m)
    service_bridge(b,9.1,0,m)
    for x in (-1.28,.0):
        bearing_y=9.08 if timber else 7.32
        b.beam('HeaderBearing',(x,bearing_y,-1.05),(x,bearing_y,1.05),.16,m)
    if not timber:
        for z in (-1.05,1.05):
            b.beam('HeaderLowerCrosshead',(-1.45,7.32,z),(.20,7.32,z),.16,m)
    # Overflow is independent of the delivery and terminates above a real drain.
    duct(b,'HeaderOverflow',[(cx-r+.06,9.94 if timber else 10.18,0),(-1.82,9.94 if timber else 10.18,0),(-1.82,.36,0)],.055,PIPE_CLAY if timber else m,bend=.12,open_end=True,bands=(2,4,6,8) if timber else ())
    b.box('OverflowDrain',(-1.82,.12,0),(.28,.24,.32),m,bevel=.015)
    for y in (1,3.1,6.1,9.1):
        b.beam('OverflowClip',(-1.45,y,-1.05),(-1.82,y,0),.04,m)


def g1(b):
    levels=[.18,3.1,6.1,9.1]
    timber_floor(b,'TimberApron',(-.55,.09,0),(2.2,.18,3.6))
    for x in (-1.35,.15):
        b.box('FoundationSleeper',(x,.075,0),(.25,.15,3.65),wood,bevel=0)
    frame(b,9.15,wood,levels)
    access(b,levels,wood)
    header(b,True)
    # Low force cylinder with two separate check-valve chambers.
    b.cyl('Hero_ForceCylinder',(-.62,.76,.0),.22,1.12,wood,n=lod_pick(b,24,16,10))
    for y in (.32,1.21):
        annulus(b,'CylinderWoodCollar',(-.62,y,0),'y',.21,.26,.10,wood)
    b.box('InletClackHousing',(-.85,.38,0),(.28,.24,.26),wood)
    b.box('OutletClackHousing',(-.38,.42,0),(.25,.24,.26),wood)
    # Concealed wetwell below apron, no fictitious tall suction column.
    b.cyl('WetwellSealedKerb',(-.62,.23,0),.36,.10,wood)
    duct(b,'ForcePressureRiser',[(-.38,.42,0),(-.10,.42,0),(-.10,.42,-.90),(-.65,.42,-.90),(-.65,9.72,-.90),(-.65,9.72,-.60)],.055,PIPE_CLAY,bend=.12,bands=(2,4,6,8))
    duct(b,'GravityDowncomer',[(-.65,9.27,.60),(-.65,9.27,.95),(-1.08,9.27,.95),(-1.08,.86,.95),(-1.08,.86,1.48)],.065,PIPE_CLAY,bend=.15,open_end=True,bands=(2,4,6,8))
    annulus(b,'OpenWoodSpoutLip',(-1.08,.86,1.45),'z',.044,.071,.08,PIPE_CLAY,n=16)
    for yy in (1.0,3.1,6.1,9.1):
        b.beam('RiserClip',(.20,yy,-1.05),(-.65,yy,-.90),.055,wood)
        b.beam('DeliveryClip',(-1.45,yy,1.05),(-1.08,yy,.95),.055,wood)
    b.box('SpoutWoodStopcock',(-1.08,.86,1.25),(.20,.18,.22),wood)
    b.cyl('SpoutControlStem',(-1.08,.98,1.25),.035,.12,wood,n=10)
    b.beam('SpoutControl',(-1.08,1.02,1.25),(-1.08,1.02,1.64),.045,wood)
    # Fully supported low open trough; the spout actually overhangs its bowl.
    b.box('TroughFloor',(-.83,.38,1.39),(1.0,.10,.58),wood)
    for x in (-1.35,-.31):
        b.box('TroughEnd',(x,.56,1.39),(.08,.42,.66),wood)
    for z in (1.07,1.71):
        b.box('TroughSide',(-.83,.56,z),(1.12,.42,.08),wood)
    b.box('TroughResidualWater',(-.83,.45,1.39),(.94,.018,.52),WATER,bevel=0)
    for x in (-1.19,-.47):
        b.box('TroughFoot',(x,.22,1.39),(.15,.30,.54),wood)
    # Articulated rest-pose drive: two parallel arms, not a sideways fan.
    for x in (-1.12,-.12):
        b.box('LeverBearingCheek',(x, .73,-.45),(.16,1.10,.26),wood)
    b.cyl('LeverFulcrum',(-.62,1.29,-.45),.065,1.26,wood,axis='x',n=12)
    def levers():
        for x in (-1.12,-.12):
            b.beam('Hero_LeverArm',(x,1.08,-1.72),(x,1.39,.12),.075,wood)
            b.cyl('OperatorGrip',(x,1.08,-1.72),.0325,.30,wood,axis='x',n=lod_pick(b,12,8,6))
        b.beam('LeverTailYoke',(-1.12,1.39,.12),(-.12,1.39,.12),.08,wood)
        b.cyl('TailPinnedJoint',(-.62,1.39,.12),.045,.16,wood,axis='x',n=10)
    moving(b,'LeverAssembly',(-.62,1.29,-.45),levers)
    def piston_parts():
        b.beam('PistonRod',(-.62,.95,0),(-.62,1.30,0),.055,wood)
        b.beam('ArticulatedConnectingLink',(-.62,1.30,0),(-.62,1.39,.12),.048,wood)
        b.cyl('CrossheadPin',(-.62,1.30,0),.04,.15,wood,axis='x',n=10)
    moving(b,'Piston',(-.62,1.30,0),piston_parts)
    b.box('RodGuide',(-.62,1.22,0),(.16,.10,.16),wood)


def public_tap(b,source,material,group):
    rise_z=.34 if GRADE==3 else .95
    duct(b,'PublicTapSupply',[source,(-.65,source[1],rise_z),(-.65,1.12,rise_z),(-.65,1.12,1.30)],.04,material,bend=.10,open_end=True)
    annulus(b,'TapBody',(-.65,1.12,1.22),'z',.030,.065,.18,material,n=16)
    b.cyl('TapValveStem',(-.65,1.18,1.22),.018,.09,material,n=10)
    moving(b,group,(-.65,1.20,1.22),lambda: b.beam('TapLeverHandle',(-.65,1.20,1.22),(-.46,1.20,1.22),.025,material))
    b.box('TapBucketShelf',(-.65,.57,1.28),(.52,.08,.48),stainless if GRADE==3 else iron)
    b.beam('TapShelfPost',(-.65,.25,1.10),(-.65,1.08 if GRADE==3 else .57,1.10),.08,iron)
    b.box('TapDrainRecess',(-.65,.265,1.28),(.62,.03,.56),iron,bevel=0)


def g2(b):
    levels=[.25,3.1,6.1,9.1]
    b.box('ConcreteRaft',(0,.125,0),(3.8,.25,3.8),concrete,bevel=0)
    frame(b,9.16,iron,levels)
    access(b,levels,iron)
    header(b)
    b.cyl('BoreSealedKerb',(-.78,.38,-.48),.34,.26,concrete,n=20)
    b.cyl('Hero_BoreCasing',(-.78,.66,-.48),.18,.55,iron,n=20)
    b.box('Hero_DischargeHead',(-.78,1.02,-.48),(.62,.38,.62),iron,bevel=.05)
    b.cyl('Hero_Motor',(-.78,1.69,-.48),.30,.92,iron,n=lod_pick(b,24,16,10))
    b.cyl('MotorLimewashBonnet',(-.78,2.17,-.48),.36,.14,blue,n=lod_pick(b,24,16,10))
    moving(b,'PumpShaft',(-.78,1.30,-.48),lambda:b.cyl('PumpShaftBody',(-.78,1.30,-.48),.055,.30,iron,n=12))
    moving(b,'GuardedDriveHub',(-.78,1.40,-.48),lambda:b.cyl('GuardedDriveHubBody',(-.78,1.40,-.48),.12,.16,iron,n=12))
    for x in (-1.03,-.53):
        b.beam('CouplingGuardBar',(x,1.15,-.18),(x,1.50,-.18),.025,iron)
    b.beam('CouplingGuardTop',(-1.03,1.50,-.18),(-.53,1.50,-.18),.03,iron)
    # Pressure-fill main heads west, deliberately separate from low east gravity delivery.
    flange(b,'HeadDischarge',(-1.11,1.02,-.48),'x',.16,.07,6)
    duct(b,'PressureFillRiser',[(-1.11,1.02,-.48),(-1.73,1.02,-.48),(-1.73,9.83,-.48),(-1.73,9.83,0),(-1.35,9.83,0)],.08,iron,bend=.14,bands=tuple(range(2,10)))
    b.box('SwingCheckBody',(-1.34,1.02,-.48),(.30,.24,.24),iron)
    b.cyl('FillIsolation_body',(-1.73,1.55,-.48),.12,.24,iron,n=16)
    for yy in (1.43,1.67):flange(b,'FillIsolation_flange',(-1.73,yy,-.48),'y',.145,.04,6,iron)
    b.cyl('FillIsolation_bonnet',(-1.86,1.55,-.48),.06,.16,iron,axis='x',n=12)
    b.beam('FillIsolation_stem',(-1.90,1.55,-.48),(-1.955,1.55,-.48),.025,iron)
    handwheel(b,'FillIsolation_handwheel',(-1.955,1.55,-.48),'x',.13,iron)
    # Low independent surge vessel: branch only to the pump-side pressure riser.
    b.cyl('Hero_ClosedSurgeVessel',(-.32,2.22,.46),.31,2.15,iron,n=lod_pick(b,24,16,10))
    for x in (-.58,-.06):
        for z in (.27,.65):
            b.beam('SurgeFrameLeg',(x,.25,z),(x,1.23,z),.065,iron)
    service_bridge(b,3.1,0,iron)
    b.box('SurgeFrameBearing',(-.32,1.14,.46),(.76,.10,.70),iron)
    duct(b,'SurgeWaterBranch',[(-1.73,1.35,-.48),(-1.73,1.35,.46),(-.50,1.35,.46)],.055,iron,bend=.13)
    # Direct crown connection to an east service manifold; no isolating valve.
    duct(b,'SurgeCrownManifold',[(-.32,3.31,.46),(-.32,4.05,.46),(.05,4.05,.46),(.05,4.05,.09)],.035,iron,bend=.10)
    b.cyl('SurgeReliefValveBody',(.05,4.05,0),.085,.18,iron,axis='z',n=12)
    b.cyl('SurgeReliefSpringBonnet',(.05,4.18,0),.055,.22,iron,n=12)
    b.cyl('ReliefServiceHandle',(.05,4.30,0),.065,.04,iron,n=6)
    b.cyl('Accent_01_AirChargingStem',(.095,4.05,.29),.025,.12,brass,axis='x',n=10)
    b.cyl('Accent_01_AirChargingCap',(.16,4.05,.29),.035,.035,brass,axis='x',n=6)
    duct(b,'SurgeReliefDrain',[(.05,4.05,-.09),(.05,4.05,-.45),(-1.18,4.05,-.45),(-1.18,.36,-.45)],.03,iron,bend=.10,open_end=True)
    b.box('ReliefDrainReceiver',(-1.18,.28,-.45),(.20,.07,.23),iron)
    duct(b,'SurgeServiceDrain',[(-.12,1.35,.46),(.16,1.35,.46),(.16,.38,.46)],.022,iron,bend=.065)
    b.cyl('SurgeDrainStopcock',(.0,1.35,.46),.045,.12,brass,axis='x',n=10)
    flange(b,'SurgeWaterNozzle',(-.65,1.35,.46),'x',.095,.055,4,iron)
    gauge(b,'Accent_01_PressureGauge',(-1.16,1.48,.46),'z',.10,m=brass)
    duct(b,'Accent_01_GaugeConnection',[(-1.40,1.35,.46),(-1.16,1.35,.46),(-1.16,1.35,.10),(-1.16,1.48,.10),(-1.16,1.48,.34)],.018,brass,bend=.04)
    # Separate downcomer to exact fitting back; low pipe under the service bay.
    back=port_back('water_out')
    duct(b,'GravityDelivery',[(-.65,7.52,.72),(-.65,7.52,1.10),(.17,7.52,1.10),(.17,7.52,.70),(.17,.65,.70),(.17,.65,1.0),back],.085,iron,bend=.13)
    public_tap(b,(.17,.65,.95),brass,'TapLever')
    b.box('Accent_02_Starter',(-1.36,1.24,.36),(.50,1.10,.34),cabinet_grey)
    b.cyl('StarterCableGland',(-1.36,1.82,.36),.06,.10,cable_black,n=10)
    b.beam('StarterPedestal',(-1.36,.25,.36),(-1.36,.96,.36),.07,iron)
    duct(b,'Accent_02_MotorCable',[(-1.36,1.50,.36),(-1.36,2.42,.36),(-.78,2.42,.36),(-.78,2.42,-.48),(-.78,2.12,-.48)],.035,cable_black,bend=.12)
    duct(b,'ScreenedBoreVent',[(-.78,.68,-.68),(-.78,.68,-.92),(-.78,2.72,-.92),(-.40,2.72,-.92),(-.40,2.48,-.92)],.035,iron,bend=.10,open_end=True)
    for y in (1,3.1,6.1,9.1):
        b.beam('FillRiserClip',(-1.45,y,-1.05),(-1.73,y,-.48),.045,iron)
        b.beam('DowncomerClip',(.20,min(y,7.3),1.05),(.17,min(y,7.3),.70),.045,iron)


def fan(b,name,center,r,material,group):
    x,y,z=center
    annulus(b,name+'_rim',center,'z',r*.84,r,.12,material,n=lod_pick(b,24,16,10))
    def rotor():
        b.cyl(name+'_hub',center,r*.18,.15,material,axis='z',n=12)
        for p in circle_points(center,'z',r*.78,6 if b.lod!='far' else 3):
            b.beam(name+'_blade',center,p,r*.18,material)
    moving(b,group,center,rotor)


def g3(b):
    levels=[.25,2.6,5.3,8.1]
    b.box('ConcreteRaft',(0,.125,0),(3.8,.25,3.8),concrete,bevel=0)
    frame(b,9.2,stainless,[.25,2.6,5.3,8.1,9.2])
    access(b,levels,stainless)
    for y in levels[1:]:
        shelf=b.box('EquipmentShelf',(-.63,y-.065,-.05),(1.85,.13,2.15),stainless,bevel=0)
        penetrations=[(-.08,-.11,.07)] if y==2.6 else [(-.22,.62,.16),(.14,-.28,.16),(-1.13,.16,.07)] if y==8.1 else []
        for px,pz,rr in penetrations:
            bore(b,shelf,(px,y-.065,pz),rr,.40,'y')
            annulus(b,'ServicePenetrationRim',(px,y+.015,pz),'y',rr,rr+.025,.035,stainless,n=12)
        service_bridge(b,y,0,stainless)
    # Ground wet equipment, kept north of the public apron.
    # Real two-tone shell segments: civic coating protects the lower wet receiver.
    b.cyl('Hero_RawReceiver_LowerCoat',(-.65,.545,-.22),.43,.51,blue,n=lod_pick(b,24,16,10))
    b.cyl('Hero_RawReceiver_UpperSteel',(-.65,.975,-.22),.43,.35,stainless,n=lod_pick(b,24,16,10))
    receiver_lid=b.cyl('RawReceiverLid',(-.65,1.18,-.22),.45,.08,stainless,n=lod_pick(b,24,16,10))
    bore(b,receiver_lid,(-.65,1.18,.16),.046,.24,'y')
    b.cyl('RawReceiverVent',(-.86,1.33,-.22),.035,.25,stainless,n=10)
    b.box('DeliveryPump',(-.12,.52,-.22),(.34,.32,.34),blue,bevel=.04)
    duct(b,'ReceiverToPump',[(-.25,.46,-.22),(.01,.46,-.22)],.045,stainless)
    for x,name in ((-.95,'MineralCartridge'),(-.42,'UVBarrel')):
        b.cyl(name,(x,1.08,.34),.13,.58,stainless,n=lod_pick(b,20,12,8))
        flange(b,name+'_ServiceCap',(x,1.39,.34),'y',.16,.06,4,stainless)
        b.beam(name+'_Bracket',(x,.78,.34),(x,.78,-.01),.045,stainless)
    duct(b,'PumpToMineral',[(-.12,.60,-.22),(-.12,.60,.34),(-.95,.60,.34),(-.95,.82,.34)],.035,stainless,bend=.09)
    duct(b,'MineralToUV',[(-.95,1.29,.34),(-.95,1.55,.34),(-.42,1.55,.34),(-.42,1.29,.34)],.035,stainless,bend=.10)
    back=port_back('water_out')
    duct(b,'PolishedDelivery',[(-.42,.83,.34),(-.42,.65,.34),(.23,.65,.34),(.23,.65,1.0),back],.055,stainless,bend=.07)
    public_tap(b,(.23,.65,.34),stainless,'DeliveryTap')
    b.box('Accent_02_ControlCabinet',(-1.31,1.32,.22),(.48,1.20,.38),cabinet_grey,bevel=.025)
    b.beam('CabinetSupport',(-1.31,.25,.22),(-1.31,.87,.22),.07,stainless)
    b.box('Accent_01_ControlStatus',(-1.31,1.73,.42),(.35,.035,.018),led_teal,bevel=0)
    # Refrigeration shelf: compressor, condenser and receiver/drier are distinct.
    b.cyl('RefrigerantCompressor',(-1.02,3.03,-.40),.27,.68,stainless,n=lod_pick(b,24,16,10))
    b.box('CompressorFeet',(-1.02,2.69,-.40),(.65,.16,.65),stainless)
    b.box('CondenserHousing',(-.46,3.40,-.84),(.95,1.28,.38),FINISHES['SheetGrey'],bevel=.025)
    fan(b,'CondenserFan',(-.46,3.42,-1.06),.38,stainless,'CondenserFan')
    b.cyl('RefrigerantReceiver',(-.08,2.98,-.11),.10,.60,stainless,n=14)
    for k in range(lod_pick(b,9,5,3)):
        yy=2.89+k*.11
        b.beam('CondenserFin',(-.89,yy,-1.055),(-.04,yy,-1.055),.018,stainless)
    # Rotor above the middle platform, its drive/window face serves the east bay.
    b.box('Hero_RotorCasing',(-.63,6.17,-.05),(1.70,1.67,.86),FINISHES['SheetGrey'],bevel=.05)
    b.box('RotorLowerLimewash',(-.63,5.66,.398),(1.62,.53,.035),blue,bevel=.015)
    def rotor():
        b.cyl('Hero_DesiccantRotor',(-.63,6.21,.42),.66,.16,iron,axis='z',n=lod_pick(b,32,20,12))
        # Recessed honeycomb media, not a radial fan. Single mesh per face matrix.
        rr=lod_pick(b,.050,.085,.135);verts=[];faces=[]
        for row in range(-9,10):
            cy=row*1.5*rr
            for col in range(-9,10):
                cx=col*math.sqrt(3)*rr+(row%2)*math.sqrt(3)*rr/2
                if math.hypot(cx,cy)+rr>.615:continue
                start=len(verts)
                for radius,zz in ((rr,.535),(rr*.77,.535),(rr*.77,.503)):
                    verts.extend((-.63+cx+radius*math.cos(math.pi/6+k*math.pi/3),6.21+cy+radius*math.sin(math.pi/6+k*math.pi/3),zz) for k in range(6))
                for k in range(6):
                    j=(k+1)%6
                    faces.extend([(start+k,start+j,start+6+j,start+6+k),(start+6+k,start+6+j,start+12+j,start+12+k)])
        surface(b,'Hero_RotorHoneycombMedia',verts,faces,stainless)
        annulus(b,'RotorMediaRetainingRing',(-.63,6.21,.52),'z',.615,.66,.045,stainless,n=lod_pick(b,32,20,12))
    moving(b,'DesiccantRotor',(-.63,6.21,.42),rotor)
    # Narrow sector separator and small purposeful glass inspection cover.
    b.beam('RotorSectorSeal',(-.63,6.21,.535),(-.98,5.65,.535),.045,stainless)
    b.beam('RotorSectorSeal',(-.63,6.21,.535),(-.28,5.65,.535),.045,stainless)
    b.box('Accent_03_InspectionWindow',(-.19,6.45,.55),(.36,.40,.035),glass,bevel=.018)
    b.box('RotorServiceHatch',(.235,6.15,0),(.045,.72,.66),stainless,bevel=.02)
    b.beam('RotorHatchHandle',(.27,6.06,.20),(.27,6.27,.20),.025,stainless)
    duct(b,'ProcessFanNeck',[(-.79,6.30,-.46),(-.79,6.30,-.85)],.26,stainless)
    fan(b,'ProcessFan',(-.79,6.30,-.65),.31,stainless,'ProcessFan')
    duct(b,'ProcessDryExhaust',[(-.79,6.30,-.82),(-.79,6.30,-1.26),(-.79,10.68,-1.26),(-.20,10.68,-1.26)],.22,blue,bend=.32,open_end=True)
    annulus(b,'DryCowlOpenLip',(-.10,10.68,-1.26),'x',.20,.26,.20,blue,n=20)
    b.box('Accent_01_CowlStatus',(-.25,10.96,-1.26),(.40,.04,.04),led_teal,bevel=0)
    b.box('EastFilterCassetteAccess',(.245,5.71,-.15),(.055,.34,.66),stainless,bevel=.015)
    # West intake below rotor; the tall cowl discharges east, away from it.
    b.box('ProcessIntakePlenum',(-1.38,5.95,-.05),(.25,.88,.78),FINISHES['SheetGrey'])
    for j in range(lod_pick(b,7,4,2)):
        b.box('IntakeLouvre',(-1.53,5.62+j*.11,-.05),(.035,.055,.70),stainless,bevel=0)
    # Upper shelf contains actual equipment, not an empty extension.
    b.box('Hero_EvaporatorChamber',(-.84,8.71,-.28),(1.02,1.08,1.05),FINISHES['SheetGrey'],bevel=.04)
    b.box('EvaporatorServiceNeck',(-.055,8.67,-.28),(.55,.78,.81),FINISHES['SheetGrey'],bevel=.018)
    b.box('EvaporatorServiceDoor',(.235,8.67,-.28),(.055,.76,.79),blue,bevel=.02)
    b.beam('EvaporatorServiceHandle',(.275,8.88,-.05),(.275,9.02,-.05),.025,stainless)
    b.box('EvaporatorCondensatePan',(-.84,8.19,-.28),(1.06,.10,1.09),stainless,bevel=.02)
    b.box('RegenHeater',(-.22,8.72,.62),(.65,.61,.52),blue,bevel=.03)
    fan(b,'RegenFan',(-.22,8.72,.94),.23,stainless,'RegenFan')
    for zz in (-.49,.49):
        b.box('RegenSectorPlenum',(-.63,5.80,zz),(.50,.34,.20),stainless,bevel=.025)
    # Closed air loop: heater→small rotor sector→evaporator→fan.
    duct(b,'RegenHotLeg',[(-.22,8.42,.62),(-.22,7.54,.62),(-1.35,7.54,.62),(-1.35,7.54,-.90),(-1.35,5.80,-.90),(-.63,5.80,-.90),(-.63,5.80,-.48)],.12,stainless,bend=.20)
    duct(b,'RegenMoistLeg',[(-.63,5.80,.55),(-.63,5.80,.88),(.14,5.80,.88),(.14,7.90,.88),(.14,7.90,-.28),(.14,8.71,-.28),(-.31,8.71,-.28)],.12,stainless,bend=.20)
    duct(b,'RegenReturn',[(-.84,8.71,-.80),(-.84,9.58,-.80),(-.22,9.58,-.80),(-.22,9.58,1.26),(-.22,8.72,1.26),(-.22,8.72,1.00)],.12,stainless,bend=.16)
    # Refrigerant loop uses narrow tube, never water or air duct diameter.
    duct(b,'RefrigerantHotGas',[(-1.02,3.31,-.40),(-1.02,3.70,-.40),(-.46,3.70,-.40),(-.46,3.70,-.68)],.026,stainless,bend=.10)
    duct(b,'CondenserToReceiver',[(-.08,2.91,-.68),(-.08,2.91,-.41),(-.08,3.24,-.41),(-.08,3.24,-.11)],.023,stainless,bend=.08)
    duct(b,'LiquidLine',[(-.08,2.72,-.11),(-.08,2.48,-.11),(-1.60,2.48,-.11),(-1.60,8.72,-.11),(-1.33,8.72,-.11)],.023,stainless,bend=.08)
    duct(b,'InsulatedSuction',[(-1.33,8.48,-.42),(-1.64,8.48,-.42),(-1.64,3.06,-.42),(-1.02,3.06,-.42)],.045,cable_black,bend=.12)
    # Local liquid trap, air break, then vented fall. No ten-metre sealed siphon.
    duct(b,'CondensateTrap',[(-1.13,8.16,.16),(-1.13,7.74,.16),(-1.47,7.74,.16),(-1.47,7.98,.16),(-1.75,7.98,.16),(-1.75,7.87,.16)],.035,stainless,bend=.08,open_end=True)
    open_funnel(b,'CondensateAirBreakFunnel',-1.75,.16,7.68,7.82,stainless)
    duct(b,'VentedCondensateDrop',[(-1.75,7.68,.16),(-1.75,1.48,.16),(-.65,1.48,.16),(-.65,1.35,.16)],.045,stainless,bend=.09,open_end=True,open_start=True)
    open_funnel(b,'RawReceiverAirBreakInlet',-.65,.16,1.17,1.27,stainless)
    # Long services clipped to actual structure, away from the human route.
    duct(b,'Accent_02_ControlTrunk',[(-1.31,1.55,.22),(-1.31,1.82,.22),(-1.62,1.82,.22),(-1.62,9.05,.22)],.055,cable_black,bend=.10)
    for y in (2.6,5.3,8.1):
        b.beam('WestPipeBracket',(-1.45,y,.16),(-1.75,y,.16),.055,stainless)
        b.beam('DryStackClip',(-.79,y,-1.05),(-.79,y,-1.26),.06,stainless)
        b.beam('CableCleat',(-1.45,y,.22),(-1.62,y,.22),.04,stainless)


export_candidate(build,port_markers())
