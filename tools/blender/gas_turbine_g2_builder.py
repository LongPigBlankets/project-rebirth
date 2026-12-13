"""Modernised owner-approved Gas Turbine G2, TL5; staged review asset only.

Godot metres. Single turbine shaft, heat-recovery boiler and real service paths.
No generator, second steam turbine, operating-state claim or installation here.
"""
from pathlib import Path
import math
import sys

project = sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(), 'candidate_kit', 'exec'))
import industrial_finishes
from mathutils import Matrix
assert SPEC['id'] == 'gas_turbine_g2'
AXLE = 1.90
FINISHES = {n: paint(n) for n in ('FineConcrete', 'ForgedIron', 'SatinSteel', 'WorkingSteel', 'InsulationLagging', 'CoatedCabinet')}
LAGGING = FINISHES['InsulationLagging']
WORKING = FINISHES['WorkingSteel']
CASING = paint('GasTurbineCasing')
HOT_METAL = paint('DurableAlloy_Hot')
for name in ('InsulationLagging', 'WorkingSteel'):
    industrial_finishes.bind(FINISHES[name], project, name)


def recoloured_map(material, factor, name):
    """Fresh family-local PNG; normal, roughness and shared pixels stay intact."""
    bs=material.node_tree.nodes.get('Principled BSDF')
    link=next(iter(bs.inputs['Base Color'].links));source=link.from_node.image
    image=bpy.data.images.new(name,width=source.size[0],height=source.size[1],alpha=True)
    image.colorspace_settings.name=source.colorspace_settings.name
    import numpy as np
    pixels=np.empty(len(image.pixels),dtype=np.float32);source.pixels.foreach_get(pixels)
    pixels.reshape(-1,4)[:,:3]*=factor;np.clip(pixels,0,1,out=pixels)
    image.pixels.foreach_set(pixels)
    target=Path(a.output,'textures',name+'.png');target.parent.mkdir(parents=True,exist_ok=True)
    image.filepath_raw=str(target);image.file_format='PNG';image.save();image.pack()
    link.from_node.image=image


FINISHES['SatinSteel']=paint('GasTurbineSatin')
industrial_finishes.bind(FINISHES['SatinSteel'],project,'SatinSteel')
recoloured_map(FINISHES['SatinSteel'],2.0,'GasTurbine_G2_SatinSteel')
_annulus = annulus
_cylinder = Build.cyl
_pipe = pipe


def pipe(b, name, points, r, m=None, **kwargs):
    clean=[]
    for p in points:
        if not clean or (Vector(p)-Vector(clean[-1])).length>1e-7:clean.append(p)
    assert len(clean)>=2,(name,'empty pipe route')
    if b.lod=='near' and r<.12 and 'sides' not in kwargs:kwargs['sides']=8
    return _pipe(b,name,clean,r,m,**kwargs)


def annulus(b, name, center, axis, inner, outer, depth, m=None, n=None):
    from curved_shapes import segments
    minimum = lod_pick(b, 24, 16, 10) if outer > .40 else lod_pick(b, 14, 8, 6)
    return _annulus(b, name, center, axis, inner, outer, depth, m, segments(outer, b.lod, min(minimum, n) if n else minimum))


def compact_cylinder(self, name, p, r, h, m=iron, axis='y', n=None):
    minimum = lod_pick(self, 14, 8, 6)
    return _cylinder(self, name, p, r, h, m, axis, min(minimum, n) if n else minimum)


Build.cyl = compact_cylinder


def bore(b, body, point, radius, length, axis, minimum_segments=None):
    cutter = (_cylinder(b, 'Temporary_bore', point, radius, length, iron, axis=axis, n=minimum_segments)
              if minimum_segments else b.cyl('Temporary_bore', point, radius, length, iron, axis=axis, n=16))
    bpy.context.view_layer.objects.active = body
    modifier = body.modifiers.new('Physical_connection_bore', 'BOOLEAN')
    modifier.operation = 'DIFFERENCE'
    modifier.object = cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def finish(b):
    roles = {iron.name:'ForgedIron', concrete.name:'FineConcrete', stainless.name:'SatinSteel', cabinet_grey.name:'CoatedCabinet'}
    industrial_finishes.apply(b.col.objects, project, lambda n: FINISHES[n],
                             lambda ob, old: roles.get(old.name), uv_scale=2.5, weathering_retention=.12)


def axial_tube(b, name, x0, x1, r0, r1, material, y=AXLE, z=0, wall=.045):
    count = lod_pick(b, 28, 18, 12)
    vertices = [(x, y+r*math.cos(i*math.tau/count), z+r*math.sin(i*math.tau/count))
                for x, r in ((x0,r0),(x1,r1),(x0,r0-wall),(x1,r1-wall)) for i in range(count)]
    faces=[]
    for i in range(count):
        j=(i+1)%count
        faces += [(i,j,count+j,count+i),(2*count+i,3*count+i,3*count+j,2*count+j),
                  (i,2*count+i,2*count+j,j),(count+i,count+j,3*count+j,3*count+i)]
    return surface(b,name,vertices,faces,material,True)


def exact_elbow(b, name, points, radius, material, bend):
    """Swept open gas duct with circular tangent bends and no corner pinch."""
    pts=[Vector(p) for p in points];rings=[(pts[0],(pts[1]-pts[0]).normalized())]
    steps=lod_pick(b,10,6,4);sides=lod_pick(b,24,16,10)
    for i in range(1,len(pts)-1):
        u=(pts[i]-pts[i-1]).normalized();v=(pts[i+1]-pts[i]).normalized()
        assert abs(u.dot(v))<1e-5 and bend>radius,(name,'invalid elbow')
        assert (pts[i]-pts[i-1]).length>bend+(bend if i>1 else 0)+.008,(name,'short tangent')
        start=pts[i]-u*bend;centre=start+v*bend
        for j in range(steps+1):
            angle=j*math.pi*.5/steps
            rings.append((centre-v*bend*math.cos(angle)+u*bend*math.sin(angle),u*math.cos(angle)+v*math.sin(angle)))
    assert (pts[-1]-pts[-2]).length>bend+.008,(name,'short outlet')
    rings.append((pts[-1],(pts[-1]-pts[-2]).normalized()))
    vertices=[];previous_tangent=None;previous_u=None
    for p,tangent in rings:
        if previous_tangent is None:
            reference=Vector((0,1,0)) if abs(tangent.y)<.9 else Vector((0,0,1))
            u=tangent.cross(reference).normalized()
        else:
            u=(previous_tangent.rotation_difference(tangent) @ previous_u).normalized()
        v=tangent.cross(u)
        vertices.extend(tuple(p+radius*(u*math.cos(i*math.tau/sides)+v*math.sin(i*math.tau/sides))) for i in range(sides))
        previous_tangent=tangent;previous_u=u
    faces=[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)
           for j in range(len(rings)-1) for i in range(sides)]
    return surface(b,name,vertices,faces,material,True)


def mesh_grid(b, name, a0, a1, h0, h1, fixed, plane='xy', material=stainless):
    gap=lod_pick(b,.095,.16,.25);w=lod_pick(b,.008,.011,.015)
    na=max(1,math.ceil((a1-a0)/gap));nh=max(1,math.ceil((h1-h0)/gap));boxes=[]
    for i in range(na+1):boxes.append(((a0+(a1-a0)*i/na,(h0+h1)/2),(w,h1-h0)))
    for i in range(nh+1):boxes.append((((a0+a1)/2,h0+(h1-h0)*i/nh),(a1-a0,w)))
    vs=[];fs=[];cube=((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))
    for (aa,hh),(sa,sh) in boxes:
        k=len(vs)
        for da in (-sa/2,sa/2):
            for dh in (-sh/2,sh/2):
                for df in (-w/2,w/2):
                    vs.append((aa+da,hh+dh,fixed+df) if plane=='xy' else
                              ((aa+da,fixed+df,hh+dh) if plane=='xz' else (fixed+df,hh+dh,aa+da)))
        fs.extend(tuple(k+i for i in face) for face in cube)
    return surface(b,name,vs,fs,material,False)


def shell(b, name, lo, hi, material, wall=.045, omit=()):
    """Six separate thin casing walls, so each nozzle has a real cuttable face."""
    result={};centre=[(lo[i]+hi[i])/2 for i in range(3)];size=[hi[i]-lo[i] for i in range(3)]
    for axis,label in enumerate(('x','y','z')):
        for sign,coordinate in (('-',lo[axis]),('+',hi[axis])):
            face=label+sign
            if face in omit:continue
            p=list(centre);d=list(size);p[axis]=coordinate;d[axis]=wall
            result[face]=b.box(name+'_'+face,p,d,material,bevel=0)
    return result


def cut_box(b, body, centre, size):
    cutter=b.box('Temporary_rectangular_opening',centre,size,iron,bevel=0)
    bpy.context.view_layer.objects.active=body
    mod=body.modifiers.new('Physical_rectangular_opening','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)


def rails(b, name, points, floor, top=1.10):
    for x,z in points:
        b.box(name+'_post',(x,floor+top/2,z),(.035,top,.035),stainless)
        b.box(name+'_seat',(x,floor+.012,z),(.075,.024,.075),stainless,bevel=0)
    for p,q in zip(points,points[1:]):
        assert abs(p[0]-q[0])<1e-5 or abs(p[1]-q[1])<1e-5
        b.box(name+'_toeplate',((p[0]+q[0])/2,floor+.045,(p[1]+q[1])/2),
              (abs(q[0]-p[0])+.025,.08,abs(q[1]-p[1])+.025),safety_yellow,bevel=0)
        for y in (top*.5,top):
            b.beam(name+'_rail',(p[0],floor+y,p[1]),(q[0],floor+y,q[1]),.030,safety_yellow if y==top else stainless)


def dial(b, name, p, facing='z', r=.065):
    sign=-1 if facing.startswith('-') else 1;axis=facing[-1];n=AXES[axis]*sign;c=Vector(p)
    b.cyl(name+'_case',p,r,.045,stainless,axis=axis)
    b.cyl(name+'_face',tuple(c+n*.027),r*.82,.009,refractory,axis=axis)
    if b.lod!='far':
        u,v=circle_frame(axis)
        b.beam(name+'_needle',tuple(c+n*.035),tuple(c+n*.035+(u+v)*r*.35),.006,iron)


def machine_core(b):
    for x in (-.85,1.00,2.55,3.25):
        for z in (-.55,.55):
            b.box('Machine_Pad',(x,.09,z),(.45,.18,.35),concrete)
            b.box('Machine_Soleplate',(x,.205,z),(.40,.05,.30),stainless)
        b.box('Machine_Crossmember',(x,.40,0),(.16,.34,1.28),iron)
    for z in (-.55,.55):b.box('Machine_Skid', (1.15,.37,z),(4.55,.28,.10),iron)
    for x,r in ((-.85,.68),(1.00,.63)):
        b.box('Turbine_Pedestal',(x,.83,0),(.28,.86,.55),stainless)
        annulus(b,'Turbine_Saddle',(x,AXLE,0),'x',r-.003,r+.045,.20,stainless)
    axial_tube(b,'Turbine_HotLagging',-1.25,-.40,.68,.68,LAGGING)
    axial_tube(b,'Turbine_AnnularCombustor',-.40,.30,.70,.70,CASING)
    axial_tube(b,'Turbine_Compressor',.30,1.65,.63,.63,stainless)
    for x,r in ((-1.22,.70),(-.40,.73),(.30,.71),(1.62,.66)):
        annulus(b,'Turbine_Joint', (x,AXLE,0),'x',r-.06,r,.055,stainless)
        if b.lod=='near':bolt_circle(b,'Turbine_RestrainedFasteners',(x,AXLE,0),'x',r-.025,8,.018,.065,stainless)
    for z in (-.615,.615):
        b.box('Compressor_RemovablePanel',(.95,1.92,z),(1.05,.60,.045),blue)
        b.box('Compressor_ServiceLatch',(.75,1.70,z*1.055),(.12,.04,.035),stainless)
    for i in range(18):
        angle=i*math.tau/18;y=AXLE+.69*math.cos(angle);z=.69*math.sin(angle)
        b.cyl('Premix_Nozzle_%02d'%i,(-.08,y,z),.044,.18,HOT_METAL,axis='x')
        pipe(b,'Premix_FuelFeed_%02d'%i,[(-.02,AXLE+.77*math.cos(angle),.77*math.sin(angle)),
                                        (-.02,AXLE+.69*math.cos(angle),.69*math.sin(angle))],.012,stainless)
        if b.lod!='far':b.cyl('Premix_UnlitSight',(-.181,y,z),.017,.012,cable_black,axis='x')
    ring=circle_points((-.02,AXLE,0),'x',.77,lod_pick(b,36,24,16))
    lean_tube(b,'Combustor_StagingManifold',ring+[ring[0]],.023,lod_pick(b,8,6,5),stainless,caps=False)
    def rotor():b.cyl('Rotor_HighShaft',(.525,AXLE,0),.09,3.55,WORKING,axis='x')
    moving(b,'Rotor',(.525,AXLE,0),rotor)


def intake_and_gearbox(b):
    inlet=axial_tube(b,'Intake_AnnularPlenum',1.65,2.20,.78,.78,blue)
    cut_box(b,inlet,(1.93,2.65,0),(.44,.40,.84))
    axial_tube(b,'Intake_CompressorTransition',1.60,1.70,.63,.78,blue)
    annulus(b,'Intake_ClosedEastWall',(2.20,AXLE,0),'x',.215,.78,.045,blue)
    axial_tube(b,'Intake_CentrebodyBore',1.62,2.23,.215,.215,stainless,wall=.045)
    for i in range(4):
        t=i*math.pi/2
        b.beam('Intake_CentrebodyStrut',(1.93,AXLE+.215*math.cos(t),.215*math.sin(t)),
               (1.93,AXLE+.735*math.cos(t),.735*math.sin(t)),.045,stainless)
    for i in range(lod_pick(b,16,12,8)):
        t=i*math.tau/lod_pick(b,16,12,8)
        b.beam('Intake_FixedGuideVane',(1.70,AXLE+.29*math.cos(t),.29*math.sin(t)),
               (1.74,AXLE+.61*math.cos(t+.045),.61*math.sin(t+.045)),.025,stainless)
    def guide():
        b.cyl('GuideVane_Pivot',(1.76,2.58,.28),.035,.11,WORKING,axis='z')
        b.beam('GuideVane_PitchLinkage',(1.76,2.58,.28),(1.60,2.73,.28),.025,WORKING)
    moving(b,'GuideVaneLinkage',(1.76,2.58,.28),guide)
    high=b.box('Reduction_HighCase',(2.525,1.65,0),(.65,2.10,1.0),CASING)
    low=b.box('Reduction_LowCase',(3.185,1.085,0),(.67,1.07,.96),CASING)
    b.box('Reduction_ConnectingCase',(2.84,1.38,0),(.16,1.10,.88),CASING)
    bore(b,high,(2.23,1.9,0),.112,.35,'x',24)
    bore(b,low,(3.45,1.05,0),.112,.35,'x',24)
    bore(b,low,(3.15,.75,-.48),.075,.30,'z',20)
    annulus(b,'Reduction_HighInputBore',(2.205,1.90,0),'x',.105,.19,.12,stainless)
    annulus(b,'Reduction_LowOutputBore',(3.51,1.05,0),'x',.105,.19,.12,stainless)
    b.box('Reduction_Base',(2.86,.56,0),(1.40,.16,1.08),stainless)
    def output():b.cyl('Output_LowShaft',(3.55,1.05,0),.09,.70,WORKING,axis='x')
    moving(b,'OutputShaft',(3.55,1.05,0),output)
    end=port_back('mechanical_out')[0]
    for z in (-.245,.245):mesh_grid(b,'Output_NeutralGuard',3.52,end,.79,1.31,z,'xy')
    for y in (.79,1.31):mesh_grid(b,'Output_GuardHorizontal',3.52,end,-.245,.245,y,'xz')
    mesh_grid(b,'Output_GuardEnd',-.245,.245,.79,1.31,end,'zy')
    # Remove only the rotating shaft aperture from the end panel.
    guard=next(o for o in reversed(list(b.col.objects)) if o.name.startswith('Output_GuardEnd'))
    bore(b,guard,(end,1.05,0),.112,.12,'x',24)
    for y in (.79,1.31):
        for z in (-.245,.245):b.beam('Output_GuardFrame',(3.52,y,z),(end,y,z),.025,stainless)
    b.box('Starter_Pad',(3.15,.09,-1.10),(.68,.18,.64),concrete)
    b.box('Starter_Mount',(3.15,.38,-1.10),(.48,.40,.45),stainless)
    b.cyl('Starter_Motor',(3.15,.75,-1.10),.21,.55,CASING,axis='z')
    b.cyl('Starter_ClutchCase',(3.15,.75,-.70),.14,.30,stainless,axis='z')
    def turning():
        b.cyl('Starter_InputShaft',(3.15,.75,-.53),.065,.30,WORKING,axis='z')
        b.beam('Starter_ReleaseLever',(3.34,.89,-1.05),(3.34,1.13,-1.10),.025,WORKING)
    moving(b,'TurningGear',(3.15,.75,-.53),turning)


def filter_house(b):
    for x in (.50,2.65):
        for z in (-1.,1.):
            b.box('Filter_Pad',(x,.09,z),(.26,.18,.26),concrete)
            b.box('Filter_Leg',(x,2.245,z),(.11,4.31,.11),stainless)
            b.beam('Filter_Outrigger',(x,4.34,z),(x,4.34,.70 if z>0 else -.70),.11,stainless)
        b.box('Filter_Crosshead',(x,4.34,0),(.12,.12,1.52),stainless)
    for z in (-1.,1.):
        b.beam('Filter_Diagonal',(.50,.45,z),(2.65,4.28,z),.045,stainless)
        b.box('Filter_LongBeam',(1.575,4.34,z),(2.26,.12,.10),stainless)
    for x in (.50,2.65):b.box('Filter_RedEnd',(x,5.70,0),(.045,2.60,1.40),blue)
    north=b.box('Filter_NorthWall',(1.575,5.70,-.70),(2.15,2.60,.045),blue)
    cut_box(b,north,(1.60,5.36,-.70),(.80,1.92,.12))
    b.box('Filter_ClosedDoor',(1.60,5.36,-.735),(.78,1.90,.035),CASING)
    b.cyl('FilterDoor_Handle',(1.90,5.40,-.78),.025,.15,stainless)
    for y in (4.62,6.08):b.box('Filter_DoorHinge',(1.225,y,-.765),(.045,.10,.03),stainless)
    b.box('Filter_RedRoof',(1.575,6.97,0),(2.25,.06,1.50),blue)
    b.box('Filter_Media',(1.575,5.70,.66),(2.03,2.45,.04),cable_black)
    for y in (4.80,5.50,6.20):
        hood=b.box('Filter_WeatherHood',(1.575,y+.13,.86),(2.10,.05,.46),blue)
        centre=Vector(xyz((1.575,y+.13,.86)));rot=Matrix.Rotation(math.radians(24),3,'X')
        for v in hood.data.vertices:v.co=centre+rot@(v.co-centre)
        for x in (.54,2.61):b.beam('Filter_HoodSeat',(x,y+.20,.70),(x,y+.04,1.02),.025,stainless)
    for x in (.50,2.65):
        for z in (-.70,.70):b.box('Filter_CornerFrame',(x,5.70,z),(.07,2.60,.07),stainless)
    top=[(.50,4.40,-.70),(2.65,4.40,-.70),(2.65,4.40,.70),(.50,4.40,.70)]
    bottom=[(1.72,3.20,-.43),(2.14,3.20,-.43),(2.14,3.20,.43),(1.72,3.20,.43)]
    surface(b,'Filter_ColdHopper',top+bottom,[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],blue,False)
    shell(b,'Intake_Throat',(1.72,2.56,-.43),(2.14,3.22,.43),blue,.035,('y-','y+'))
    for y in (2.78,2.90,3.02,3.14):
        for x in (1.69,2.17):b.box('Intake_Bellows',(x,y,0),(.04,.035,.94),cable_black)
        for z in (-.46,.46):b.box('Intake_Bellows',(1.93,y,z),(.52,.035,.04),cable_black)


def ladder_flight(b, name, x, z, base, top, facing, receive_x):
    """A climb column beside its receiving floor, with rearward side transfer."""
    direction=1 if facing=='north' else -1
    for xx in (x-.30,x+.30):
        b.box(name+'_Foot',(xx,base+.025,z),(.14,.05,.17),iron)
        b.box(name+'_Stile',(xx,(base+top)/2,z),(.04,top-base,.05),iron)
        b.box(name+'_Handhold',(xx,top+.55,z),(.04,1.10,.05),iron)
        back=z-direction*.50
        b.box(name+'_BackPost',(xx,(base+top)/2,back),(.06,top-base,.06),iron)
        b.box(name+'_BackFoot',(xx,base+.025,back),(.14,.05,.17),iron)
        for yy in (base+.70,(base+top)/2,top-.20):
            b.beam(name+'_Standoff',(xx,yy,z),(xx,yy,back),.03,iron)
    count=math.ceil((top-base-.37)/.29)+1
    for i in range(count):
        yy=base+.27+(top-base-.37)*i/(count-1)
        b.box(name+'_Rung_%02d'%i,(x,yy,z),(.60,.032,.085),iron,bevel=0)
    # Hoops stop below the exit floor; no cage or rung spans the side-step.
    for yy in (base+1.90,top-.25):
        if yy>=top-.15:continue
        points=[(x+.48*math.cos(i*math.pi/12),yy,z+direction*.48*math.sin(i*math.pi/12)) for i in range(13)]
        pipe(b,name+'_LowerCageHoop',points,.013,iron)
        for side in (-1,1):b.beam(name+'_CageAttachment',(x+side*.30,yy,z),(x+side*.48,yy,z),.025,iron)
    for t in (math.pi*.25,math.pi*.50,math.pi*.75):
        b.beam(name+'_LowerCageRail',(x+.48*math.cos(t),base+1.90,z+direction*.48*math.sin(t)),
               (x+.48*math.cos(t),top-.25,z+direction*.48*math.sin(t)),.018,iron)
    b.beam(name+'_TopCrosshead',(x-.30,top-.15,z-direction*.50),(x+.30,top-.15,z-direction*.50),.10,iron)
    b.beam(name+'_PlatformSeat',(x,top-.15,z-direction*.50),(receive_x,top-.15,z-direction*.50),.10,iron)


def parked_gate(b, name, x, z, y, outward):
    b.box(name+'_Jamb',(x,y+.55,z),(.035,1.10,.035),stainless)
    for yy in (y+.55,y+1.08):b.beam(name+'_ParkedRail',(x,yy,z),(x+outward*.88,yy,z),.03,safety_yellow if yy==y+1.08 else stainless)
    b.box(name+'_ParkedEnd',(x+outward*.88,y+.55,z),(.03,1.06,.03),stainless)


def hrsg_access(b):
    decks=[(3.0,-3.65,-1.55,1.35,2.70),(6.0,-2.75,-.75,1.35,2.70),(9.4,-3.65,-1.55,.65,2.70)]
    for index,(y,x0,x1,z0,z1) in enumerate(decks,1):
        name='HRSGPlatform%02d'%index
        b.box(name+'_Deck',((x0+x1)/2,y-.05,(z0+z1)/2),(x1-x0,.10,z1-z0),iron,bevel=0)
        if index==3:
            deck=next(ob for ob in b.col.objects if ob.name.startswith(name+'_Deck'))
            for xx in (-2.95,-2.70):
                bore(b,deck,(xx,y,.85),.082,.20,'y',20)
                annulus(b,name+'_PipeCurb',(xx,y+.025,.85),'y',.073,.105,.08,stainless)
        # Cantilevers bear the front steel girt, clear the riser/downcomers.
        for x in (-2.50,-1.65):
            b.box(name+'_Cantilever',(x,y-.16,1.60),(.10,.28 if index==1 else .20,2.20),stainless)
            if index>1:b.beam(name+'_Knee',(x,y-.95,.50),(x,y-.25,2.35),.07,stainless)
            else:b.box(name+'_RootStiffener',(x,2.84,.56),(.18,.28,.20),stainless)
        for z in (z0+.08,z1-.08):
            b.box(name+'_TransverseBeam',((x0+x1)/2,y-.18,z),(x1-x0,.16,.10),stainless)
        b.box('Accent_01_AccessNosings_Platform%02d'%index,((x0+x1)/2,y+.007,z1-.03),(x1-x0,.014,.035),safety_yellow,bevel=0)
        # Guarded south edge; side receiving opening stays fully unobstructed.
        rails(b,name+'_South',[(x0+.04,z1-.035),(x1-.04,z1-.035)],y)
        if index in (1,3):
            rails(b,name+'_West',[(x0+.04,z0+.04),(x0+.04,z1-.035)],y)
            rails(b,name+'_EastShort',[(x1-.035,z0+.04),(x1-.035,1.76)],y)
            parked_gate(b,name+'_Gate',x1-.035,1.76,y,1)
        else:
            rails(b,name+'_East',[(x1-.035,z0+.04),(x1-.035,z1-.035)],y)
            rails(b,name+'_WestShort',[(x0+.035,z0+.04),(x0+.035,1.76)],y)
            parked_gate(b,name+'_Gate',x0+.035,1.76,y,-1)
        if index<3:
            b.box(name+'_DoorBridge',(-2.10,y-.05,1.01),(.90,.10,.82),iron,bevel=0)
            for x in (-2.55,-1.65):rails(b,name+'_BridgeSide',[(x,.68),(x,1.31)],y)
            # Short north guards outside the open bridge join.
            if x0< -2.55:rails(b,name+'_NorthWest',[(x0+.04,z0+.04),(-2.59,z0+.04)],y)
            if x1> -1.65:rails(b,name+'_NorthEast',[(-1.61,z0+.04),(x1-.04,z0+.04)],y)
        else:
            rails(b,name+'_North',[(x0+.04,.69),(x1-.04,.69)],y)
    ladder_flight(b,'HRSGAccess01',-1.15,2.20,0,3.0,'north',-1.65)
    ladder_flight(b,'HRSGAccess02',-3.15,2.20,3.0,6.0,'north',-2.65)
    ladder_flight(b,'HRSGAccess03',-1.15,2.20,6.0,9.4,'north',-1.65)


def filter_access(b):
    b.box('FilterLanding_Deck',(1.525,4.35,-1.675),(1.15,.10,1.95),iron,bevel=0)
    for x in (1.02,2.03):
        b.box('FilterLanding_LongBeam',(x,4.23,-1.675),(.08,.14,1.95),stainless)
        for z in (-2.58,-1.00):
            b.box('FilterLanding_Pad',(x,.08,z),(.18,.16,.18),concrete)
            b.box('FilterLanding_Leg',(x,2.20,z),(.065,4.08,.065),stainless)
        b.beam('FilterLanding_Brace',(x,.40,-2.58),(x,4.20,-1.00),.04,stainless)
    rails(b,'FilterLanding_West',[(.99,-.74),(.99,-2.61),(2.06,-2.61)],4.4)
    rails(b,'FilterLanding_EastShort',[(2.06,-.74),(2.06,-1.68)],4.4)
    parked_gate(b,'FilterLanding_Gate',2.06,-1.68,4.4,1)
    b.box('Accent_01_AccessNosings_Filter',(1.525,4.407,-2.60),(1.08,.014,.035),safety_yellow,bevel=0)
    ladder_flight(b,'FilterLadder',2.50,-2.15,0,4.4,'south',2.00)


def hrsg_structure(b):
    for x in (-3.90,-1.30):
        for z in (-1.48,.88):
            b.box('HRSG_Foundation',(x,.10,z),(.16,.20,.28),concrete)
            b.box('HRSG_MainColumn',(x,4.85,z),(.12,9.30,.12),stainless)
        for y in (2.85,5.85,9.25):
            b.beam('HRSG_FrameCrosshead',(x,y,-1.55),(x,y,.88),.14,stainless)
            b.beam('HRSG_FrontOutrigger',(x,y,.50),(x,y,.88),.14,stainless)
    for y in (2.85,5.85,9.25):
        for z in (-1.55,.50):
            if y==2.85 and z==-1.55:
                for x0,x1 in ((-3.96,-3.45),(-2.75,-1.24)):
                    b.box('HRSG_CooledOutletSplitGirt',((x0+x1)/2,y,z),(x1-x0,.18,.13),stainless)
                for xx in (-3.49,-2.71):b.box('HRSG_CooledOutletJamb',(xx,3.025,z),(.08,.35,.13),stainless)
                b.box('HRSG_CooledOutletBridge',(-3.10,3.20,z),(.86,.12,.13),stainless)
            else:b.box('HRSG_FrameGirt',(-2.60,y,z),(2.72,.18,.13),stainless)
    for y in (5.05,8.45):
        b.box('HRSG_KneeGirt',(-2.60,y,.50),(2.72,.15,.13),stainless)
        for x in (-3.90,-1.30):b.beam('HRSG_KneeGirtOutrigger',(x,y,.50),(x,y,.88),.12,stainless)
    b.box('HRSG_StackStayGirt',(-2.60,5.20,-1.55),(2.72,.15,.13),stainless)
    for x in (-3.68,-3.12):b.box('HotRiser_MountingChannel',(x,5.70,.565),(.07,6.40,.06),stainless)
    for x in (-3.90,-1.30):
        b.beam('HRSG_FrameBrace',(x,.30,-1.48),(x,2.75,.88),.05,stainless)
    lower=shell(b,'Hero_HRSGCasing_Lower',(-3.80,3.00,-1.60),(-1.20,6.60,.60),CASING,omit=('y-','y+'))
    upper=shell(b,'Hero_HRSGCasing_Upper',(-3.80,6.60,-1.60),(-1.20,9.50,.60),blue,omit=('y-',))
    plenum=shell(b,'HRSG_LowerCollectionPlenum',(-3.80,2.75,-1.60),(-1.20,3.00,.60),CASING,omit=('y+',))
    cut_box(b,plenum['y-'],(-3.25,2.75,-1.265),(1.0,.20,.73))
    well=shell(b,'HRSG_CollectionWell',(-3.75,2.40,-1.63),(-2.75,3.05,-.90),CASING,omit=('y+',))
    # No panels across the actual receiving door thresholds.
    for floor in (3.0,6.0):
        cut_box(b,lower['z+'],(-2.10,floor+.95,.60),(.78,1.90,.15))
        if floor+1.90>6.60:cut_box(b,upper['z+'],(-2.10,floor+.95,.60),(.78,1.90,.15))
        b.box('HRSG_ServiceDoor',(-2.10,floor+.95,.63),(.76,1.88,.035),CASING)
        b.cyl('HRSG_DoorHandle',(-1.82,floor+1.02,.68),.025,.15,stainless)
        for yy in (floor+.30,floor+1.65):b.box('HRSG_DoorHinge',(-2.45,yy,.66),(.045,.09,.04),stainless)
    # Restrained removable-panel seams rather than exposed boiler clutter.
    for y in (4.55,6.60):
        for z in (-1.625,.625):b.box('HRSG_PanelSeam',(-2.50,y,z),(2.57,.025,.018),stainless)
    # The accepted hot inlet stops below the upper receiving platform.
    cut_box(b,upper['z+'],(-3.40,8.95,.60),(.50,.52,.16))
    bore(b,well['z-'],(-3.10,2.78,-1.63),.247,.16,'z',24)
    bore(b,plenum['z-'],(-3.10,2.78,-1.60),.247,.16,'z',24)
    bore(b,lower['z-'],(-3.10,2.78,-1.60),.247,.16,'z',24)
    return lower,upper,plenum,well


def gas_paths(b):
    for x in (-2.60,-1.80):
        for z in (-.70,.70):
            b.box('Diverter_Foot',(x,.08,z),(.18,.16,.18),concrete)
            b.box('Diverter_Support',(x,.655,z),(.06,.99,.06),stainless)
        b.box('Diverter_BearingBeam',(x,1.13,0),(.10,.08,1.48),stainless)
    axial_tube(b,'Exhaust_SealedDiffuser',-1.70,-1.25,.72,.68,LAGGING)
    chamber=shell(b,'Exhaust_DiverterCase',(-2.70,1.15,-.75),(-1.70,2.65,.75),LAGGING,.045)
    bore(b,chamber['x+'],(-1.70,1.90,0),.685,.14,'x',28)
    cut_box(b,chamber['x-'],(-2.70,1.90,0),(.14,.50,.50))
    bore(b,chamber['z-'],(-2.00,1.90,-.75),.278,.14,'z',24)
    # A short rectangular HRSG leg, two closed transition elbows and the
    # vertical hot riser are separate real shells with matched openings.
    shell(b,'HotBranch_Horizontal',(-3.15,1.65,-.25),(-2.70,2.15,.25),LAGGING,omit=('x-','x+'))
    elbow=shell(b,'HotBranch_FirstTurn',(-3.65,1.65,-.25),(-3.15,2.15,.25),LAGGING)
    cut_box(b,elbow['x+'],(-3.15,1.90,0),(.14,.50,.50))
    cut_box(b,elbow['z+'],(-3.40,1.90,.25),(.50,.50,.14))
    shell(b,'HotBranch_SouthLeg',(-3.65,1.65,.25),(-3.15,2.15,.64),LAGGING,omit=('z-','z+'))
    turn=shell(b,'HotBranch_RisingTurn',(-3.65,1.65,.64),(-3.15,2.16,1.16),LAGGING)
    cut_box(b,turn['z-'],(-3.40,1.90,.64),(.50,.50,.14))
    cut_box(b,turn['y+'],(-3.40,2.16,.90),(.50,.14,.52))
    shell(b,'HotRiser_Vertical',(-3.65,2.16,.64),(-3.15,8.69,1.16),LAGGING,omit=('y-','y+'))
    hood=shell(b,'HotRiser_InletTurn',(-3.65,8.69,.60),(-3.15,9.21,1.16),LAGGING)
    cut_box(b,hood['y-'],(-3.40,8.69,.90),(.50,.14,.52))
    cut_box(b,hood['z-'],(-3.40,8.95,.60),(.50,.52,.14))
    for y in (2.50,4.30,6.80,8.50):
        for x in (-3.68,-3.12):b.beam('HotRiser_WallBracket',(x,y,.58),(x,y,.90),.045,stainless)
        b.box('HotRiser_ExpansionBand',(-3.40,y,1.18),(.58,.055,.035),stainless)
    # Closed common collector contains the full bypass and cooled-gas bores.
    collector=annulus(b,'Stack_CommonCollector',(-3.10,2.475,-2.25),'y',.47,.52,2.25,stainless)
    b.cyl('Stack_CollectorBottom',(-3.10,1.365,-2.25),.52,.03,stainless)
    bore(b,collector,(-2.58,1.90,-2.25),.278,.65,'x',24)
    bore(b,collector,(-3.10,2.78,-1.73),.247,.65,'z',24)
    exhaust=next(p for p in SPEC['ports'] if p['id']=='exhaust_out')
    rr=asset_contract.fitting(exhaust,TOKENS.data).get('radius_m',.21)
    bore(b,collector,(-3.0,3.20,-2.75),rr+.008,.65,'z',24)
    exact_elbow(b,'Bypass_SealedDuct',[(-2.00,1.90,-.75),(-2.00,1.90,-2.25),(-3.10,1.90,-2.25)],.27,LAGGING,.32)
    annulus(b,'Bypass_DiverterSocket',(-2.00,1.90,-.75),'z',.267,.31,.12,stainless)
    annulus(b,'Bypass_CollectorSocket',(-2.57,1.90,-2.25),'x',.267,.31,.14,stainless)
    annulus(b,'CooledGas_Outlet',(-3.10,2.78,(-1.63-2.25)/2),'z',.205,.24,.62,LAGGING)
    for z in (-1.63,-1.75):annulus(b,'CooledGas_SealedCollar',(-3.10,2.78,z),'z',.237,.29,.12,stainless)
    back=port_back('exhaust_out')
    export=annulus(b,'Exhaust_ExportBranch',(-3.0,3.20,(-2.25+back[2])/2),'z',rr-.035,rr,abs(back[2]+2.25),LAGGING)
    annulus(b,'Export_CollectorSocket',(-3.0,3.20,-2.755),'z',rr-.003,rr+.055,.14,stainless)
    stack=annulus(b,'Stack_OpenShell',(-3.10,(3.55+11.65)/2,-2.25),'y',.455,.50,11.65-3.55,stainless)
    for y in (5.20,9.20):
        annulus(b,'Stack_StayBand',(-3.10,y,-2.25),'y',.495,.545,.09,stainless)
        for x in (-3.55,-2.65):b.beam('Stack_HRSGStay',(x,y,-2.10),(x,y,-1.55),.065,stainless)
    annulus(b,'Stack_RedHeadBand',(-3.10,11.15,-2.25),'y',.499,.52,.95,blue)
    for x in (-3.72,-2.48):
        for z in (-2.88,-1.62):
            b.box('Stack_Foot',(x,.09,z),(.16,.18,.16),concrete)
            b.box('Stack_LowerPortal',(x,.735,z),(.07,1.29,.07),stainless)
        b.box('Stack_SupportBeam',(x,1.30,-2.25),(.10,.10,1.35),stainless)
    for z in (-2.70,-1.80):b.box('Stack_CollectorSeat',(-3.10,1.34,z),(1.28,.08,.10),stainless)
    for i in range(3):
        t=i*math.tau/3;b.box('Stack_CowlStandoff',(-3.10+.44*math.cos(t),11.77,-2.25+.44*math.sin(t)),(.03,.30,.03),stainless)
    n=lod_pick(b,24,16,10);vs=[(-3.10+.63*math.cos(i*math.tau/n),11.85,-2.25+.63*math.sin(i*math.tau/n)) for i in range(n)]+[(-3.10,12.0,-2.25)]
    surface(b,'Stack_RainCap',vs,[(i,(i+1)%n,n) for i in range(n)],stainless,True)
    # Paired isolation discs: bypass open, HRSG closed in the editable rest
    # pose. External linked cranks show how one ground actuator selects them.
    def diverter():
        b.box('Diverter_HRSGClosedBlade',(-2.675,1.90,0),(.025,.48,.48),HOT_METAL)
        b.cyl('Diverter_HRSGSpindle',(-2.675,1.50,0),.028,1.40,WORKING)
        b.beam('Diverter_HRSGCrank',(-2.675,.80,0),(-2.48,.80,0),.03,WORKING)
    moving(b,'DiverterBlade',(-2.675,1.90,0),diverter)
    b.cyl('Diverter_BypassOpenBlade',(-2.00,1.90,-.68),.255,.025,HOT_METAL,axis='x')
    b.cyl('Diverter_BypassSpindle',(-2.00,1.50,-.68),.028,1.40,WORKING)
    for x,z in ((-2.675,0),(-2.00,-.68)):
        bore(b,chamber['y-'],(x,1.15,z),.033,.15,'y',20)
        annulus(b,'Diverter_SpindleGland',(x,1.14,z),'y',.031,.065,.09,stainless)
    b.beam('Diverter_BypassCrank',(-2.00,.80,-.68),(-1.805,.80,-.68),.03,stainless)
    b.beam('Diverter_CoupledLink',(-2.48,.80,0),(-1.805,.80,-.68),.025,stainless)
    for point in ((-2.48,.80,0),(-1.85,.80,0),(-1.85,.80,2.80)):
        b.box('Diverter_RemoteGearcase',point,(.09,.09,.09),stainless)
    b.beam('Diverter_RemoteCrossShaft',(-2.48,.80,0),(-1.85,.80,0),.025,WORKING)
    b.beam('Diverter_RemoteShaft',(-1.85,.80,0),(-1.85,.80,2.80),.025,WORKING)
    b.box('Diverter_RemoteStand',(-1.85,.62,2.72),(.05,1.14,.05),stainless)
    b.box('Diverter_RemoteFoot',(-1.85,.05,2.72),(.18,.10,.18),concrete)
    b.cyl('Diverter_RemoteStem',(-1.85,.975,2.80),.025,.35,WORKING)
    handwheel(b,'Diverter_GroundHandle',(-1.85,1.15,2.80),'y',.11,stainless)
    # Export is shut and local stack is open, both real discs in real bores.
    bore(b,export,(-3.0,3.20,-2.75),.023,.55,'x',20)
    b.cyl('Export_ClosedFlap',(-3.0,3.20,-2.75),rr-.038,.02,WORKING,axis='z')
    b.cyl('Export_FlapSpindle',(-2.78,3.20,-2.75),.019,.85,WORKING,axis='x')
    bore(b,stack,(-3.10,4.20,-2.25),.027,1.25,'x',20)
    b.cyl('Stack_OpenFlap',(-3.10,4.20,-2.25),.447,.02,WORKING,axis='z')
    b.cyl('Stack_FlapSpindle',(-2.88,4.20,-2.25),.022,1.55,WORKING,axis='x')
    for x,y,z in ((-2.36,3.20,-2.75),(-2.11,4.20,-2.25)):
        b.beam('ExhaustSelector_Crank',(x,y,z),(x,y-.16,z+.16),.03,stainless)
    b.beam('ExhaustSelector_Link',(-2.36,3.04,-2.59),(-2.11,4.04,-2.09),.024,stainless)
    b.box('ExhaustSelector_GroundStand',(-1.77,.68,-2.65),(.06,1.24,.06),stainless)
    b.box('ExhaustSelector_GroundFoot',(-1.77,.06,-2.65),(.24,.12,.24),concrete)
    b.beam('ExhaustSelector_OperatingRod',(-2.36,3.04,-2.59),(-1.77,1.30,-2.65),.024,stainless)
    handwheel(b,'ExhaustSelector_GroundHandle',(-1.77,1.30,-2.70),'z',.12,stainless)


def water_and_steam(b, hrsg):
    lower,upper,plenum,well=hrsg
    drum=axial_tube(b,'Drum_PressureShell',-3.75,-1.25,.55,.55,stainless,y=10.05,z=-.30,wall=.035)
    count=lod_pick(b,28,18,12)
    for x,sign in ((-3.75,-1),(-1.25,1)):
        rings=lod_pick(b,6,4,3);vertices=[]
        for j in range(rings):
            t=j*math.pi*.5/rings
            vertices.extend((x+sign*.15*math.sin(t),10.05+.55*math.cos(t)*math.cos(i*math.tau/count),-.30+.55*math.cos(t)*math.sin(i*math.tau/count)) for i in range(count))
        vertices.append((x+sign*.15,10.05,-.30));tip=len(vertices)-1
        faces=[(j*count+i,j*count+(i+1)%count,(j+1)*count+(i+1)%count,(j+1)*count+i) for j in range(rings-1) for i in range(count)]
        faces.extend(((rings-1)*count+i,(rings-1)*count+(i+1)%count,tip) for i in range(count))
        surface(b,'Drum_DishedHead',vertices,faces,stainless,True)
    for x in (-3.30,-1.70):
        annulus(b,'Drum_SaddleBand',(x,10.05,-.30),'x',.547,.58,.10,stainless)
        for z in (-.72,.12):b.box('Drum_SaddleFoot',(x,9.58,z),(.20,.17,.10),stainless)
    # Three disjoint banks. Internal pressure paths are explicit even though
    # the approved casing remains closed in ordinary renders.
    banks=[('Economiser',3.40,4.00,-3.45,-1.55,-.25),('Evaporator',4.65,8.45,-3.45,-1.55,-.25),('Superheater',8.85,9.18,-2.95,-1.55,-.25)]
    hanger_roots={}
    for name,y0,y1,x0,x1,z in banks:
        for yy in (y0,y1):b.cyl(name+'_Header',((x0+x1)/2,yy,z),.07,x1-x0,stainless,axis='x')
        n=lod_pick(b,12,8,6)
        for i in range(n):
            xx=x0+.05+(x1-x0-.10)*i/(n-1)
            pipe(b,name+'_HeatedTube_%02d'%i,[(xx,y0,z),(xx,y0+.12,-1.10),(xx,y1-.12,-1.10),(xx,y1,z)],.025,stainless)
        for xx in (x0+.08,x1-.08):
            b.beam(name+'_SuspensionBracket',(xx,y1,-1.10),(xx,y1,z),.030,stainless)
            key=round(xx,3);hanger_roots[key]=min(y1,hanger_roots.get(key,y1))
    for xx,y0 in hanger_roots.items():b.beam('HRSG_BankSuspensionRod',(xx,y0,-1.10),(xx,9.40,-1.10),.020,stainless)
    b.box('HRSG_BankSuspensionRail',(-2.50,9.40,-1.10),(2.15,.10,.10),stainless)
    for xx in (-3.55,-1.60):b.box('HRSG_BankTopCrosshead',(xx,9.40,-.525),(.12,.12,2.05),stainless)
    # West-side inlet bay X[-3.65,-3.15] stays separate from the superheater.
    pipe(b,'Feedwater_EconomiserInlet',[(-.05,.90,1.30),(-.65,.90,1.30),(-.65,.90,-1.25),(-.65,3.40,-1.25),(-1.55,3.40,-1.25),(-1.55,3.40,-.25)],.037,stainless)
    bore(b,lower['x+'],(-1.20,3.40,-1.25),.043,.14,'x',20)
    annulus(b,'Feedwater_EconomiserGland',(-1.20,3.40,-1.25),'x',.035,.070,.09,stainless)
    pipe(b,'Economiser_DrumFeed',[(-1.70,4.00,-.25),(-1.70,4.00,-1.72),(-1.70,10.05,-1.72),(-1.70,10.05,-.85)],.045,stainless)
    bore(b,lower['z-'],(-1.70,4.00,-1.60),.051,.14,'z',20)
    annulus(b,'Economiser_FeedReturnGland',(-1.70,4.00,-1.60),'z',.043,.075,.10,stainless)
    bore(b,drum,(-1.70,10.05,-.85),.051,.18,'z',20)
    annulus(b,'Drum_FeedNozzle',(-1.70,10.05,-.85),'z',.043,.080,.12,stainless)
    pipe(b,'Drum_UnheatedDowncomer',[(-2.95,10.05,.25),(-2.95,10.05,.85),(-2.95,4.65,.85),(-2.95,4.65,-.25)],.065,stainless)
    pipe(b,'Evaporator_MixtureReturn',[(-2.70,8.45,-.25),(-2.70,8.45,.85),(-2.70,10.28,.85),(-2.70,10.28,.20)],.065,stainless)
    for xx,yy in ((-2.95,4.65),(-2.70,8.45)):
        bore(b,lower['z+'] if yy<6.60 else upper['z+'],(xx,yy,.60),.071,.15,'z',20)
        annulus(b,'Evaporator_CasingNozzle',(xx,yy,.62),'z',.063,.098,.14,stainless)
    for xx,yy,zz in ((-2.95,10.05,.25),(-2.70,10.28,.20)):
        bore(b,drum,(xx,yy,zz),.071,.25,'z',20)
        annulus(b,'Drum_CirculationNozzle',(xx,yy,zz),'z',.063,.098,.13,stainless)
    for yy in (4.90,6.70,8.10):
        for xx in (-2.95,-2.70):b.beam('Circulation_PipeBracket',(xx,yy,.60),(xx,yy,.85),.03,stainless)
    for yy in (4.20,6.30,8.40):b.beam('FeedReturn_PipeBracket',(-1.70,yy,-1.60),(-1.70,yy,-1.72),.025,stainless)
    # Steam from the drum goes through the hot-zone bank before export.
    pipe(b,'Steam_DrumToSuperheater',[(-2.35,10.60,-.30),(-2.35,10.85,-.30),(-2.35,10.85,-1.10),(-1.80,10.85,-1.10),(-1.80,9.18,-1.10),(-1.80,9.18,-.25)],.065,stainless)
    bore(b,drum,(-2.35,10.60,-.30),.071,.18,'y',20)
    annulus(b,'Steam_DrumTakeoffNozzle',(-2.35,10.60,-.30),'y',.063,.095,.12,stainless)
    bore(b,upper['y+'],(-1.80,9.50,-1.10),.071,.15,'y',20)
    annulus(b,'Steam_SuperheaterRoofGland',(-1.80,9.50,-1.10),'y',.063,.095,.12,stainless)
    pipe(b,'Steam_SuperheaterOutlet',[(-1.55,8.85,-.25),(-1.05,8.85,-.25),(-1.05,8.85,1.05)],.12,LAGGING)
    bore(b,upper['x+'],(-1.20,8.85,-.25),.128,.16,'x',24)
    annulus(b,'Steam_CasingOutlet',(-1.20,8.85,-.25),'x',.117,.165,.12,stainless)
    pipe(b,'Steam_MainDrop',[(-1.05,8.85,1.05),(-1.05,3.60,1.05),(-1.05,3.08,1.45),(1.00,3.08,1.45),port_back('steam_out')],.14,LAGGING)
    b.cyl('Steam_StopValveBody',(-1.05,8.25,1.05),.19,.32,stainless)
    b.cyl('Steam_CheckValveBody',(-1.05,7.65,1.05),.18,.28,stainless)
    b.beam('Steam_RemoteValveDrive',(-1.05,8.25,1.05),(-1.43,8.25,1.05),.045,WORKING)
    b.box('Steam_RemoteValveGear',(-1.43,8.25,1.05),(.12,.12,.12),stainless)
    b.cyl('Steam_RemoteValveStem',(-1.43,9.475,1.05),.023,2.45,WORKING)
    handwheel(b,'Steam_UpperServiceHandle',(-1.43,10.70,1.05),'y',.12,stainless)
    for yy in (4.30,6.70,8.60):
        b.beam('Steam_MainHanger',(-1.20,yy,.50),(-1.05,yy,1.05),.045,stainless)
        annulus(b,'Steam_MainClamp',(-1.05,yy,1.05),'y',.138,.17,.07,stainless)
    b.beam('Steam_LowSupportArm',(.50,3.08,1.0),(.50,3.08,1.45),.055,stainless)
    b.beam('Steam_LowSupportArm',(2.65,3.08,1.0),(1.0,3.08,2.30),.055,stainless)
    # Level glasses and vent outlets have actual connections and no discharge
    # toward the receiving ladder. No generated operating plume is implied.
    for xx in (-2.45,-2.05):
        pipe(b,'LevelGlass_UpperConnection',[(xx,10.32,.18),(xx,10.55,.80)],.018,stainless)
        pipe(b,'LevelGlass_LowerConnection',[(xx,9.85,.21),(xx,10.10,.80)],.018,stainless)
        b.cyl('Accent_03_LevelGlass_Drum',(xx,10.325,.80),.027,.45,glass)
        b.box('LevelGlass_Backplate',(xx,10.325,.765),(.085,.52,.02),stainless)
    for xx in (-2.85,-2.15):
        bore(b,drum,(xx,10.60,-.30),.048,.18,'y',20)
        pipe(b,'Relief_VentPipe',[(xx,10.60,-.30),(xx,10.95,-.30),(xx,10.95,-.75),(xx,11.85,-.75)],.043,stainless,hollow=True,wall=.008)
        b.cyl('Relief_ValveBody',(xx,10.78,-.30),.08,.22,stainless)
        b.beam('Relief_VentStay',(xx,10.95,-.75),(xx,10.95,-.30),.025,stainless)
    b.cyl('Blowdown_ContainedPot',(-3.0,.55,-.50),.16,.70,stainless)
    b.box('Blowdown_PotFoot',(-3.0,.12,-.50),(.36,.24,.36),concrete)
    bore(b,drum,(-1.55,9.50,-.30),.031,.18,'y',20)
    bore(b,upper['y+'],(-1.55,9.50,-.30),.031,.15,'y',20)
    bore(b,upper['x+'],(-1.20,9.30,-.30),.031,.15,'x',20)
    annulus(b,'Drum_BlowdownNozzle',(-1.55,9.50,-.30),'y',.023,.055,.10,stainless)
    annulus(b,'Blowdown_CasingGland',(-1.20,9.30,-.30),'x',.023,.055,.10,stainless)
    pipe(b,'Drum_ContainedBlowdown',[(-1.55,9.50,-.30),(-1.55,9.30,-.30),(-.55,9.30,-.30),(-.55,9.30,1.80),(-.55,.95,1.80),(-3.0,.95,1.80),(-3.0,.95,-.50),(-3.0,.85,-.50)],.025,stainless)
    pipe(b,'Steam_WarmupDrain',[(-1.05,8.25,1.05),(-.80,8.25,1.05),(-.80,.95,1.05),(-3.0,.95,1.05),(-3.0,.95,-.50),(-3.0,.85,-.50)],.023,stainless)


def fuel_and_feed_pumps(b):
    ports={alias:next(p for p in SPEC['ports'] if p['id'].endswith('__'+alias))
           for alias in ('fuel_gas_in','fuel_liquid_in','water_in')}
    b.box('Fuel_SkidPad',(-2.80,.075,2.00),(1.55,.15,1.40),concrete)
    b.box('Fuel_SkidFrame',(-2.80,.19,2.00),(1.45,.08,1.30),stainless)
    for index,key in enumerate(('fuel_gas_in','fuel_liquid_in')):
        p=port_back(ports[key]);z=p[2]
        pipe(b,'Fuel_GasInlet' if index==0 else 'Fuel_LiquidInlet',[p,(-2.05,.65,z)],.055,stainless)
        for x in (-3.45,-2.70,-2.12):
            b.box('Fuel_PipeStand',(x,.43,z),(.05,.43,.05),stainless)
        if index==0:
            b.cyl('Fuel_GasFilter',(-3.35,.79,z),.11,.34,CASING)
            for x in (-2.95,-2.60):valve(b,'Fuel_GasDoubleBlock',(x,.65,z),'x',.055,stem='y',stem_length=.30,wheel_r=.10,m=stainless)
            pipe(b,'Fuel_ClosedBleed',[(-2.78,.65,z),(-2.78,1.05,z),(-3.15,1.05,z),(-3.15,.88,z)],.016,stainless)
            b.box('Fuel_GasPositioner',(-2.38,1.02,z),(.13,.18,.14),CASING)
            b.cyl('Fuel_GasControlStem',(-2.38,.80,z),.025,.28,stainless)
        else:
            b.cyl('Fuel_LiquidStrainer',(-3.35,.77,z),.10,.30,CASING)
            b.box('Fuel_LiquidPump',(-2.65,.66,z),(.24,.24,.21),stainless)
            b.box('Fuel_LiquidPumpMount',(-2.65,.385,z),(.25,.31,.23),stainless)
            b.cyl('Fuel_LiquidMotor',(-2.90,.60,z),.10,.24,CASING,axis='x')
            b.box('Fuel_LiquidMotorMount',(-2.90,.38,z),(.26,.30,.20),stainless)
            b.cyl('Fuel_LiquidRemoteStem',(-2.15,.975,z),.021,.65,WORKING)
            b.box('Fuel_LiquidRemoteGear',(-2.15,1.30,z),(.08,.08,.08),stainless)
            b.cyl('Fuel_LiquidRemoteShaft',(-2.15,1.30,(z+2.82)/2),.018,2.82-z,WORKING,axis='z')
            b.box('Fuel_LiquidRemoteSupport',(-2.15,.77,2.70),(.04,1.06,.04),stainless)
            b.box('Fuel_LiquidRemoteFoot',(-2.15,.12,2.70),(.16,.24,.18),concrete)
            handwheel(b,'Fuel_LiquidGroundHandle',(-2.15,1.30,2.82),'z',.105,stainless)
        pipe(b,'Fuel_ChangeoverFeed_'+key,[(-2.05,.65,z),(-2.02,.70,z),(-2.02,.70,2.00)],.047,stainless)
    b.box('Fuel_ChangeoverManifold',(-2.02,.70,2.00),(.15,.18,.56),stainless)
    pipe(b,'Fuel_CombustorDelivery',[(-2.02,.70,2.00),(-1.65,.70,2.00),(-1.65,.70,1.08),(-.02,.70,1.08),(-.02,1.90,1.08),(-.02,1.90,.77)],.032,stainless)
    b.box('Fuel_LocalPanel',(-2.85,1.32,2.62),(.66,.32,.08),CASING)
    for x in (-3.12,-2.58):b.box('Fuel_PanelSupport',(x,.78,2.58),(.035,1.08,.035),stainless)
    b.box('Accent_02_LocalStatus_Fuel',(-2.85,1.43,2.666),(.50,.025,.012),led_teal)
    dial(b,'Fuel_GroundGauge',(-2.95,1.30,2.67),'z',.058)
    # Feedwater has its own third port, pumps and check valves. The inlet line
    # stays behind the ladder plane, never through its ground approach.
    water=port_back(ports['water_in'])
    pipe(b,'Water_IndependentBankRun',[water,(-1.70,.65,water[2]),(-1.70,.45,1.00),(-.05,.45,1.00),(-.05,.45,1.30)],.043,stainless)
    b.box('FeedPumps_Pad',(-.05,.075,1.50),(1.0,.15,.70),concrete)
    for x,group in ((-.30,'FeedPumpA'),(.20,'FeedPumpB')):
        b.box(group+'_Base',(x,.225,1.50),(.35,.15,.55),stainless)
        b.box(group+'_PumpCase',(x,.48,1.30),(.22,.28,.23),stainless)
        b.box(group+'_PumpFeet',(x,.32,1.30),(.23,.08,.24),stainless)
        b.cyl(group+'_MotorCase',(x,.50,1.62),.16,.37,CASING,axis='z')
        b.box(group+'_MotorFeet',(x,.335,1.62),(.25,.12,.24),stainless)
        def rotor(xx=x):b.cyl(group+'_GuardedRotor',(xx,.50,1.42),.045,.38,WORKING,axis='z')
        moving(b,group,(x,.50,1.42),rotor)
        pipe(b,group+'_Suction',[(-.05,.45,1.30),(x,.45,1.30)],.035,stainless)
        pipe(b,group+'_Discharge',[(x,.55,1.30),(x,.90,1.30),(-.05,.90,1.30)],.035,stainless)
        b.cyl(group+'_CheckValve',(x,.75,1.30),.062,.14,stainless)
        b.cyl(group+'_ControlStem',(x,1.05,1.30),.023,.30,stainless)
        b.beam(group+'_RemoteHandle',(x,1.20,1.30),(x,1.20,1.95),.025,stainless)
    dial(b,'Feedwater_GroundGauge',(-.05,1.30,1.93),'z',.065)
    b.box('Feedwater_GaugeStand',(-.05,.88,1.88),(.045,.86,.045),stainless)
    b.box('Feedwater_GaugeFoot',(-.05,.09,1.88),(.18,.18,.18),concrete)


def oil_and_controls(b):
    b.box('Oil_Pad',(-.025,.075,-1.98),(1.25,.15,.98),concrete)
    b.box('Oil_Tank',(-.35,.60,-1.95),(.58,.90,.65),CASING)
    b.box('Oil_FilterMount',(-.25,1.055,-1.95),(.82,.05,.40),stainless)
    for x in (-.55,.05):
        b.box('Oil_Pump',(x,.34,-2.35),(.18,.18,.16),stainless)
        b.box('Oil_PumpFoot',(x,.20,-2.35),(.20,.10,.18),stainless)
        b.cyl('Oil_DuplexFilter',(x,1.22,-1.95),.10,.32,stainless)
        pipe(b,'Oil_PumpSuction',[(x,.34,-2.25),(x,.34,-2.35)],.020,stainless)
        pipe(b,'Oil_PumpToFilter',[(x,.34,-2.40),(x,1.10,-2.40),(x,1.10,-1.95)],.020,stainless)
        pipe(b,'Oil_FilterToHeader',[(x,1.35,-1.95),(x,1.35,-1.65),(.15,1.35,-1.65)],.021,stainless)
    pipe(b,'Oil_TankSuctionManifold',[(-.55,.34,-2.25),(.05,.34,-2.25)],.025,stainless)
    cooler=b.box('Oil_CoolerCase',(.40,.83,-1.95),(.40,1.26,.85),CASING)
    bore(b,cooler,(.40,.88,-2.38),.19,.30,'z',32)
    b.box('Oil_CoolerFoot',(.40,.175,-1.95),(.38,.05,.70),stainless)
    mesh_grid(b,'Oil_CoolerGuard',.20,.60,.64,1.12,-2.43,'xy')
    def fan():
        b.cyl('OilCoolerFan_Hub',(.40,.88,-2.40),.055,.035,stainless,axis='z')
        for i in range(6):
            t=i*math.tau/6
            b.beam('OilCoolerFan_Blade',(.40,.88,-2.40),(.40+.16*math.cos(t),.88+.16*math.sin(t),-2.40),.025,stainless)
    moving(b,'OilCoolerFan',(.40,.88,-2.40),fan)
    pipe(b,'Oil_FilteredToCooler',[(.15,1.35,-1.65),(.15,1.15,-1.65),(.21,1.15,-1.65)],.021,stainless)
    pipe(b,'Oil_CoolerToSupply',[(.21,.55,-1.70),(.15,.55,-1.70),(.15,.65,-1.70),(.15,.65,-.84)],.024,stainless)
    pipe(b,'Oil_PressureHeader',[(-.85,.65,-.84),(2.65,.65,-.84)],.024,stainless)
    pipe(b,'Oil_ReturnHeader',[(-.85,.48,-.78),(2.65,.48,-.78)],.028,stainless)
    for x in (-.85,1.00):
        b.box('Oil_BearingFeedBlock',(x,1.90,-.72),(.12,.10,.10),stainless)
        pipe(b,'Oil_BearingFeed',[(x,.65,-.84),(x,1.90,-.84),(x,1.90,-.72)],.017,stainless)
        pipe(b,'Oil_BearingDrain',[(x,1.85,-.72),(x,.48,-.72),(x,.48,-.78)],.019,stainless)
    pipe(b,'Oil_GearboxFeed',[(2.65,.65,-.84),(2.65,1.25,-.84),(2.65,1.25,-.50)],.018,stainless)
    pipe(b,'Oil_GearboxDrain',[(2.65,.65,-.50),(2.65,.48,-.50),(2.65,.48,-.78)],.022,stainless)
    pipe(b,'Oil_ReturnToTank',[(.0,.48,-.78),(.0,.48,-1.62),(-.10,.48,-1.62)],.027,stainless)
    for x in (-.85,.90,2.65):
        b.box('Oil_PipeFoot',(x,.07,-.84),(.15,.14,.15),concrete)
        b.box('Oil_PipePost',(x,.38,-.84),(.025,.50,.025),stainless)
        b.beam('Oil_ReturnClip',(x,.48,-.84),(x,.48,-.78),.022,stainless)
    pipe(b,'Oil_FillConnection',[(-.35,1.02,-2.10),(-.35,1.15,-2.10),(-.35,1.15,-2.45)],.030,stainless)
    b.cyl('Oil_GroundFill',(-.35,1.15,-2.45),.055,.10,stainless,axis='z')
    dial(b,'Oil_GroundGauge',(.05,1.28,-2.45),'-z',.065)
    b.cyl('Accent_03_LevelGlass_Oil',(-.35,.74,-2.285),.022,.42,glass)
    # Flush cabinet, local indications and physical handles; no screen/PC.
    b.box('Controls_Pad',(2.15,.075,2.20),(1.08,.15,.72),concrete)
    b.box('Controls_Base',(2.15,.175,2.20),(1.02,.05,.62),stainless)
    b.box('Controls_Cabinet',(2.15,1.20,2.20),(1.0,2.0,.60),cabinet_grey)
    for x in (1.90,2.40):
        b.box('Controls_Door',(x,1.25,2.515),(.47,1.84,.025),cabinet_grey)
        b.box('Controls_GroundHandle',(x+.15,1.30,2.56),(.035,.15,.04),stainless)
    b.box('Accent_02_LocalStatus_Cabinet',(1.71,1.65,2.535),(.025,.70,.014),led_teal)
    for x in (1.96,2.18,2.40):dial(b,'Controls_LocalDial',(x,1.80,2.55),'z',.058)
    pipe(b,'Accent_04_ControlCable_Main',[(2.15,.28,2.20),(1.40,.28,2.20),(1.40,.28,1.05),(-2.85,.28,1.05),(-2.85,.28,2.58),(-2.85,1.20,2.58)],.025,cable_black)
    pipe(b,'Accent_04_ControlCable_Starter',[(1.40,.28,1.05),(3.48,.28,1.05),(3.48,.28,-1.10),(3.34,.28,-1.10),(3.34,.75,-1.10)],.020,cable_black)


def build(b):
    machine_core(b)
    intake_and_gearbox(b)
    filter_house(b)
    hrsg=hrsg_structure(b)
    gas_paths(b)
    water_and_steam(b,hrsg)
    hrsg_access(b)
    filter_access(b)
    fuel_and_feed_pumps(b)
    oil_and_controls(b)
    finish(b)
    for port in SPEC['ports']:port_fitting(b,port)
    for ob in b.col.objects:
        if ob.get('port_part')=='bolt' and str(ob.get('port_fitting','')).startswith('fuel_area__'):
            ob.location.x+=.006


export_candidate(build, port_markers())
