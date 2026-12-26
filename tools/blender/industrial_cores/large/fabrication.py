"""TL3 machining & fabrication B2. Blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/fabrication.py --"""
from pathlib import Path
import sys, json
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parents[1]/'production_pass')]
from manufacturing_line import *
from manufacturing_hall import pitch,finish
from manufacturing_rain import channel
from build import steel,studio
from turbine_block import save,view
from fabrication_yard import yard
from mathutils import Matrix


CORE=ROOT/'art_source/industrial_cores/large/manufacturing/manufacturing.blend'
OUT=CORE.parent/'machining-and-fabrication'
UNIT=OUT/'machining-and-fabrication.blend'
FULL=OUT/'attached.blend'
palette.update(olive='657B50',sill='37464C',floorwarm='ACAA9F')
metals.update(('olive','sill'))
PLAN.append(dict(id='machining_attachment',grades=[[3]],plot=[40,60,40],motion='Rotating spindle'))
H=10.4
E=6.6
B=16.4

def foundation(m):
    m.group('Expansion joints')
    m.box(0,0,0,40,60,.086,'mortar')
    for i in range(10):
        for j in range(15): m.box(i*4-18,j*4-28,.083,3.982,3.982,.027,m.vary('paving'),.007)
    m.group('Aisles')
    for x in [-15.7,-13.55,1.9,4.39,5.96]:
        m.box(x,-6.35,.11,.128,43.81,.008,'gantry')
    for y in [-28.21,-20.43,3.46,10.98,14.35]:
        m.box(-5.84,y,.11,15.48,.128,.008,'gantry')
    for x in [-11.98,-4.31]:
        m.box(x,-24.32,.11,.086,7.82,.008,'yellow')
    for x in (7.37,18.8):
        m.box(x,-14.87,.11,.116,28.83,.008,'gantry')
    for y in (-28.94,-23.69,-17.98,-3.33):
        m.box(13.08,y,.11,11.45,.115,.008,'gantry')
    for x,y in [(5.36,-16.5),(-12,12.8),(4.97,3.9),(-13.91,-27.8)]:
        m.box(x,y,.111,1.19,.67,.012,'gun')
        for k in range(12):m.box(x-.55+k*.1,y,.123,.041,.67,.012,'steel')

def transfer(m,stop=8.48,enclosed=True):
    # Match manufacturing_line.transfer_stations on the physical face X=20.
    m.group('Side transfer')
    start=max(16.,stop-.08)
    m.box((20+start)/2,0,.11,20-start,6,.068,'concrete',.035)
    rollers(m,(stop+19.98)*.5,0,2.57,19.82-stop,1.52,True)
    m.box(19.902,0,1.423,.196,2.573,.097,'inox')
    for q in SIDES:
        y=q*1.542
        guide=max(16.385,stop)
        m.box((guide+19.995)/2,y,.14,19.995-guide,.212,1.421,'ironcast')
        m.box((guide+19.95)/2,y,1.55,19.95-guide,.222,.087,'yellow')
        m.box(19.842,y,1.553,.301,.268,2.504,'gun')
        m.box(19.949,y,1.599,.102,.153,2.418,'gantry')
        for j in range(6):
            m.rod((19.66,y,1.792+j*.392),(19.695,y,1.792+j*.392),.055,'inox',6)
        v=q*2.162
        m.box(19.39,v,.32,.61,.677,.998,'graphite')
        m.box(19.726,v,.39,.062,.604,.914,'steel')
        for z,k in ((.641,'china'),(1.053,'railred')):
            # 2 mm recess on the original socket face.
            m.rod((19.73,v,z),(20.002,v,z),.148,k,24)
            m.rod((19.775,v,z),(19.82,v,z),.18,'inox',24)
            u=18.65 if k=='china' else 18.25
            m.roundpipe([(19.15,v,z),(u,v,z),(u,v,.11)],.07,k,.173)
    m.box(19.791,0,4.039,.401,3.502,.238,'gun')
    m.box(19.809,0,3.848,.204,2.907,.181,'yellow')
    m.box(19.817,0,3.728,.208,2.837,.116,'rubber')
    m.box(19.772,0,1.02,.4,2.883,.385,'graphite')
    if not enclosed:
        m.box(stop,0,1.15,.15,2.74,.37,'inox')
        return
    m.box(stop,0,1.14,.13,2.75,.53,'yellow')
    for q in SIDES:m.box(13.87,q*1.87,.11,9.89,.083,.01,'yellow')
    for q in SIDES:
        m.group('Outer transfer surround')
        m.box(19.5,q*2.43,1.37,.23,1.46,2.99,'workBrick')
        m.box(19.5,q*2.97,.11,.23,.47,1.27,'workBrick')
    m.box(19.5,0,4.36,.24,6.36,H-4.36,'ivory')
    for j in range(30):m.box(19.5,(j-14.5)*.21,4.36,.3,.042,H-4.36,'ivory')
    m.box(19.51,0,4.16,.31,3.87,.2,'steel')
    m.box(19.51,0,.11,.24,3.38,.9,'workBrick')

def line(m,x,y,s,rot,kind,index,*,lift=0,unload=False):
    # Transform both the core machine geometry and each animation pivot.
    old=m.parts,m.pivots,m.m
    m.parts={};m.pivots={}
    m.group('Fixtures')
    if kind=='lathe':lathe(m,0,index%2,unload=unload)
    elif kind=='mill':mill(m,0,0)
    else:bench(m,0,0)
    parts,pivots=m.parts,m.pivots
    m.parts,m.pivots,m.m=old
    def transform(v):
        d=Vector(v)-Vector((1 if kind=='lathe' else 0,0,.11))
        return Vector((x,y,.11+lift))+Matrix.Rotation(rot,3,'Z')@(d*s)
    for name,mesh in parts.items():
        if not mesh.vertices:continue
        key='Shop %02d / '%index+name
        mesh.vertices=[transform(p) for p in mesh.vertices]
        if kind=='lathe':
            mesh.finishes=['olive' if k in ('tool','ironcast','housing') else k for k in mesh.finishes]
        m.parts[key]=mesh
        if name in pivots:m.pivots[key]=transform(pivots[name])

def shops(m):
    for i,(x,y,s,r) in enumerate([(13.04,-26,.535,0),(9.83,-11.85,.63,-pi/2),(10.02,9.43,.53,-pi/2),
                                   (-12.95,20.27,.54,0),(-1.54,20.27,.53,0),(-6.83,9.4,.398,0)]):
        line(m,x,y,s,r,'lathe',i)
    for i,(x,y) in enumerate([(10,-20.72),(14,-20.72),(15.91,-12.4),(15.91,-6.68),(15.91,6.4),
                               (15.91,12.7),(8.1,20.27),(13.5,20.27),(-13,25),(-6,25),(1,25)]):
        line(m,x,y,.8,0,'mill',i+10)
    m.group('Tooling and inspection')
    for x,y in [(-.48,12.34),(-12.6,12.44),(16.96,-17.63),(2.1,27.9),
                (-6,28.07),(12.9,27.88),(-14,28.08),(16.14,25.3),(8.62,25.3),(3.63,20.17)]:
        bench(m,x,y)
    # Task lights stand behind the lathes, clear of lifting paths.
    m.group('Suspended fluorescents')
    for y in (19.3,25.1):
        m.box(.035,y,10.08,38.93,.21,.3,'steel')
        for x in (-7.16,5.85):
            m.box(x,y,.11,.29,.29,10,'gun')
            m.box(x,y,.11,.55,.55,.37,'steel')
    for x,y in [(x,y) for x in (-13,-2,8.4,16) for y in (19.3,25.1)]+[(12.9,y) for y in (-26,-19,-12,-5,4,11)]:
        m.box(x,y,7.04,4.61,.56,.21,'gun')
        for s in SIDES:
            m.rod((x+s*1.88,y,7.2),(x+s*1.88,y,10.24),.037,'iron')
            m.rod((x-2.13,y+s*.137,7.),(x+2.13,y+s*.137,7.),.076,'lamp')
        if y<B:m.box(13.05,y,10.14,12.98,.15,.21,'steel')
        l=bpy.data.lights.new('Shop strip','AREA');l.energy=990;l.color=(1,.885,.706)
        l.shape='RECTANGLE';l.size=4.3;l.size_y=.58
        o=bpy.data.objects.new('Shop strip',l);bpy.context.collection.objects.link(o);o.location=(x,y,6.87)

def curtain(m,side,lo,hi,count):
    def box(u,v,z,w,d,h,k):
        if side:m.box(E+v,u,z,d,w,h,k)
        else:m.box(u,B+v,z,w,d,h,k)
    step=(hi-lo)/count
    for j in range(count):
        p=lo+step*(j+.5)
        door=(side and abs(p)<1.1) or (not side and j==6)
        m.group('Courtyard steel')
        if not door:box(p,0,.11,step,.32,.33,'concrete')
        for z in [3.32,6.58,9.98]:
            box(p,0,z,step,.16,.116,'sill')
            box(p,-.094,z+.02,step,.043,.04,'steel')
        if j%3==1:box(p,.118,9.52,step,.23,.35,'gun')
        for z,top in [(.11 if door else .44,3.32),(3.44,6.58),(6.7,9.98)]:
            m.group('Window glass')
            box(p,.023,z,step-.074,.012,top-z,'clear')
        m.group('Courtyard steel')
        if door:
            for u in (p-step/2+.13,p,p+step/2-.13):
                box(u,0,.11,.084,.169,3.21,'graphite')
            for s in SIDES:
                box(p+s*step/4,0,.11,step/2,.19,.26,'gun')
                box(p+.16*s,-.141,1.18,.04,.05,.71,'silver')
                for z in [1.18,1.86]:box(p+.16*s,-.072,z,.04,.14,.041,'silver')
        else:
            box(p,0,.41,step,.379,.063,'steel')
        for u in ([lo] if j==0 else [])+[p+step/2]:
            primary=abs((u-lo)/step-round((u-lo)/step/3)*3)<.01 or u>hi-.01
            box(u,0,.11,.212 if primary else .09,.314 if primary else .16,H-.11,'graphite')
            box(u,-.093,.26,.047,.058,H-.31,'steel')
            if primary:
                box(u,.19,.11,.39,.638,.27,'gun')
                box(u,.24,.31,.183,.26,H-.33,'iron')
        box(p,0,10.09,step,.37,.31,'gun')

def cladding(m,side,axis,lo,hi,h,k):
    m.group('Outer walls')
    def panel(u,z,w,d,height,key,v=0):
        if side:m.box(axis+v,u,z,d,w,height,key)
        else:m.box(u,axis+v,z,w,d,height,key)
    mid=(lo+hi)*.5
    panel(mid,.11,hi-lo,.25,2.39,k)
    panel(mid,2.5,hi-lo,.24,h-2.5,'ivory')
    panel(mid,2.46,hi-lo,.34,.14,'steel')
    for j in range(ceil((hi-lo)/.21)):
        panel(lo+.1+j*.21,2.56,.042,.3,h-2.56,'ivory')
    n=ceil((hi-lo)/5.91)
    for i in range(n+1):
        u=lo+(hi-lo)*i/n
        panel(u,.11,.2,.49,h-.11,'gun')
        panel(u,.11,.39,.58,.33,'steel')

def roofs(m):
    curtain(m,True,-29.42,B,19)
    curtain(m,False,-19.43,E,11)
    cladding(m,True,19.5,-29.42,-3.17,H,'workBrick')
    cladding(m,True,19.5,3.17,29.45,H,'workBrick')
    cladding(m,True,-19.43,B,29.45,H,'workBrick')
    cladding(m,False,29.45,-19.43,19.5,H,'endBrick')
    m.group('Zinc roofs')
    pitch(m,13.05,0,6.61,59.24,H,1.86)
    for y in [-16.8,6.3,23.23]:
        length=15.96 if y!=23.23 else 11.43
        for s in SIDES:
            x=13.05+s*1.28
            m.box(x,y,H+1.41,.117,length,.43,'gun')
            m.box(x,y,H+2.91,.15,length,.19,'gun')
            m.group('Window glass')
            m.box(x,y,H+1.83,.013,length,1.08,'clear')
            m.group('Zinc roofs')
            for j in range(15):
                m.box(x,y-length*.5+j*length/14,H+1.85,.14,.079,1.24,'steel')
        for s in SIDES:m.box(13.05,y+s*length/2,H+1.74,2.61,.11,1.29,'gun')
        pitch(m,13.05,y,1.49,length+.26,H+2.99,.52)
    # Close the end gables over the portal.
    for s in SIDES:
        for i in range(52):
            x=13.05+(i-25.5)*.248
            m.box(x,s*29.44,H-.28,.249,.177,.32+1.81*(1-abs(x-13.05)/6.5),'ivory')
        m.box(13.05,s*29.4,H-.41,13.14,.32,.44,'gun')
    # Transverse north hall. Separate eaves meet in the valley channel.
    for s in SIDES:
        m.rot(-6.64,22.98+s*3.28,H+.82,26.12,6.76,.155,'roofblue',(-s*atan2(1.64,6.56),0,0))
        for j in range(52):
            m.rot(-19.58+j*.51,22.98+s*3.28,H+.917,.067,6.76,.059,'galv',(-s*atan2(1.64,6.56),0,0))
        for x in (-19.46,6.28):
            for j in range(27):
                m.box(x,22.98+s*(j+.5)*.24,H-.13,.141,.245,.19+1.62*(1-(j+.5)/27),'ivory')
    m.box(-6.64,22.98,H+1.74,26.2,.48,.153,'steel')
    for x in (-15,-7,1):
        m.box(x,22.98,H+1.37,1.86,1.96,.48,'gun')
        m.cyl(x,22.98,H+1.77,.64,1.52,'steel',40)
        for i in range(7):m.cyl(x,22.98,H+2.32+i*.12,.91,.083,'inox',48,.79)
        m.cyl(x,22.98,H+3.14,.98,.27,'galv',48,.27)
    m.group('Gutters and downpipes')
    for y in (-21,-5.3,13.48,19.55,26.95):
        x=17.48
        m.box(x,y,10.73,1.29,1.23,.59,'gun')
        m.cyl(x,y,11.26,.497,.85,'galv',32)
        for j in range(4):
            m.cyl(x,y,11.86+.133*j,.667,.099,'inox',32,.548)
        m.cyl(x,y,12.37,.705,.212,'steel',32,.26)
    for x,lo,hi,cross in [(6.31,-29.59,29.58,False),(19.795,-29.59,29.58,False),
                           (16.29,-19.7,6.17,True),(29.68,-19.7,6.17,True)]:
        p=channel(m,x,lo,hi,H-.04,.32,.28,cross)
        u,v,z=p
        m.cyl(u,v,.11,.128,z-.1,'galv',24)
        for j in range(6):m.cyl(u,v,.42+j*1.73,.149,.081,'gun',16)
        m.cyl(u,v,.11,.179,.67,'iron',20)
    m.group('Utility pod')
    for y in [-28,-25.57]:
        x=16.54
        m.box(x,y,11.37,2.16,2.04,.89,'ivory',.09)
        for dx in (-.89,.89):m.box(x+dx,y,10.94,.169,1.89,.54,'steel')
        m.cyl(x,y,12.26,.791,.07,'graphite',40)
        for j in range(5):m.ring(x,y,12.337,.154+j*.14,.019,'silver','Z',36)
        for j in range(4):
            a=j*pi/4;m.rod((x-.78*cos(a),y-.78*sin(a),12.34),(x+.78*cos(a),y+.78*sin(a),12.34),.017,'steel')

VIEWS={
    'yard':((0,0,5.5),(-.247,-1,.433),60,(2048,1664)),
    'glazing':((-3.6,15.4,4.95),(-.49,-1,.255),26,(1780,1030)),
    'turning':((11,-21,3.8),(-.71,-1,.29),26,(1740,1120)),
    'transfer':((19.63,0,2.42),(1,-.41,.315),11,(1560,1040)),
    'attached':((-10,-11,6.05),(-.53,-1,.89),139,(2400,1890)),
    'join':((-20,-30,1.71),(-.27,-1,1.02),12,(1650,1050)),
}
def cameras(sc,assembly):
    for name,(focus,direction,scale,size) in VIEWS.items():
        if assembly!=(name in ('attached','join')):continue
        view(sc,name,focus,direction,scale,size)
        if name=='glazing':sc.camera.data.clip_start=216
        if name=='join':sc.camera.data.clip_start=1
    active='attached' if assembly else 'yard'
    sc.camera=sc.objects[active]
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
            space.region_3d.view_location=Vector(VIEWS[active][0])
            space.region_3d.view_distance=VIEWS[active][2]*.8
            space.shading.color_type='MATERIAL'
            space.overlay.show_extras=False
    sc.render.resolution_x,sc.render.resolution_y=VIEWS[sc.camera.name][3]
    sc.render.filepath='//'+sc.camera.name+'.png'

def validate(sc,unit,host,*,outboard=False,assembly=False,panes=None,clearance=None):
    def face(o,x,y,z,count):
        return [p for p in o.data.polygons if len(p.vertices)==count and
                (p.center-Vector((x,y,z))).length<.0002 and abs(p.normal.x)>.99]
    def lip(o,at):
        pts=[v.co for v in o.data.vertices if abs(v.co.x-at.x)<.0001 and abs(v.co.z-at.z)<.0001]
        assert len(pts)==2 and (sum(pts,Vector())*.5-at).length<.0001,(o,at,pts)
        return pts
    ob=next(o for o in unit if o.name=='Side transfer')
    edge=lip(ob,Vector((20,0,1.52)))
    def clear(group,origin,direction,length):
        for o in group:
            if o.type!='MESH' or o.hide_render:continue
            inv=o.matrix_world.inverted()
            ray=inv.to_3x3()@Vector(direction)
            hit,pos,_,_=o.ray_cast(inv@Vector(origin),ray.normalized(),distance=length*ray.length)
            assert not hit,(o.name,origin,pos)
    # Check through each pane centre, including upper panes of both doors.
    glass=next(o for o in unit if o.name=='Window glass')
    assert any(n.type=='BSDF_TRANSPARENT' for n in glass.data.materials[0].node_tree.nodes)
    opaque=[o for o in unit if o!=glass]
    checks=0
    for side,lo,hi,n in ([] if assembly or panes is not None else [(True,-29.42,B,19),(False,-19.43,E,11)]):
        for j in range(n):
            u=lo+(hi-lo)*(j+.5)/n+.5
            for z in (2.5,5.12,8.36):
                p=(E-.5,u,z) if side else (u,B-.5,z)
                d=(1,0,0) if side else (0,1,0)
                if outboard:
                    p=(-p[0],p[1],p[2])
                    d=(-d[0],d[1],d[2])
                inv=glass.matrix_world.inverted()
                assert glass.ray_cast(inv@Vector(p),inv.to_3x3()@Vector(d),distance=1)[0],p
                clear(opaque,p,d,1)
                checks+=1
    if assembly:
        for j in range(24):
            point=Vector((-18.4+(j+.5)*36.8/24,15.95,9.4))
            assert glass.ray_cast(point,Vector((0,1,0)),distance=1)[0],point
            clear(opaque,point,(0,1,0),1)
            checks+=1
    for point in panes or []:
        inv=glass.matrix_world.inverted()
        assert glass.ray_cast(inv@Vector(point),inv.to_3x3()@Vector((0,1,0)),distance=1)[0],point
        clear(opaque,point,(0,1,0),1)
        checks+=1
    results={'transparent_panes_checked':checks}
    if clearance is None:clearance=(10.55 if assembly else 2.04) if outboard else 11.33
    for x in (-20,20):
        for y in (-30,30):
            key=('east' if x>0 else 'west')+('_north' if y>0 else '_south')
            p=Vector((x,y,1.52))
            s=1 if x<0 else -1
            port=next(o for o in host if o.name=='Transfer station / '+key)
            mark=next(o for o in host if o.name=='Station_'+key)
            assert (mark.location-p).length<.0001
            pts=lip(port,p)
            offset=Vector((2*x,y,0))
            sy=(1 if y>0 else -1) if outboard else s
            def world(v):return offset+Vector((s*v.x,sy*v.y,v.z))
            gap=max(min((world(a)-b).length for b in pts) for a in edge)
            assert gap<.0001
            errors=[]
            for side in SIDES:
                for height in (.641,1.053):
                    f=face(ob,20.002,side*2.162,height,24)
                    g=face(port,-19.998*s,y+sy*side*2.162,height,16)
                    assert len(f)==len(g)==1,(key,height,side,f,g)
                    errors.append((world(f[0].center)-g[0].center).length)
                    assert abs(f[0].normal.x*s+g[0].normal.x)<.001
            assert max(errors)<.0001
            for dy in [-1.15,0,1.15]:
                for z in (1.56,2.6,3.52):
                    clear(unit,(20.01,dy,z),(-1,0,0),clearance)
                    clear(host,(x-s*.01,y+sy*dy,z),(s,0,0),3.84)
            results[key]=dict(roller_gap_m=gap,utility_gap_m=max(errors),location=list(p),yaw=0 if s==1 else 180,reflect_depth=sy!=s)
    return results

def create():
    OUT.mkdir(parents=True,exist_ok=True)
    m=Studio('machining_attachment',1)
    foundation(m);transfer(m);shops(m);roofs(m);yard(m)
    tris=m.finish();steel();finish()
    for k,mat in matcache.items():
        if k.startswith('vesselplate'):
            bs=mat.node_tree.nodes.get('Principled BSDF')
            bs.inputs['Metallic'].default_value=.68
            bs.inputs['Roughness'].default_value=.361
        if k=='brightarc':
            bs=mat.node_tree.nodes.get('Principled BSDF')
            bs.inputs['Emission Color'].default_value=(.34,.71,1,1)
            bs.inputs['Emission Strength'].default_value=22
    clear=matcache['clear']
    clear.diffuse_color=(.43,.69,.78,.16)
    for n in clear.node_tree.nodes:
        if n.type=='BSDF_TRANSPARENT':n.inputs[0].default_value=(.93,.968,.985,1)
        if n.type=='MIX_SHADER':n.inputs[0].default_value=.057
    lamp=matcache['lamp'].node_tree.nodes.get('Principled BSDF')
    if lamp:
        lamp.inputs['Emission Color'].default_value=(1,.773,.48,1)
        lamp.inputs['Emission Strength'].default_value=7
    sc=bpy.context.scene
    bpy.context.view_layer.update()
    unit=list(sc.objects)
    sc['model']='machining_attachment'
    sc['footprint_m']=[40,60];sc['triangles']=tris
    marker=bpy.data.objects.new('Port_transfer',None);sc.collection.objects.link(marker)
    marker.location=(20,0,1.52);marker.empty_display_size=.18
    unit.append(marker)
    sc['technology']=3
    bounds=[]
    for i in range(3):
        points=[((o.matrix_world@Vector(p))[i],o.name) for o in unit if o.type=='MESH' for p in o.bound_box]
        print('Axis',i,min(points),max(points),flush=True)
        bounds.append([min(points)[0],max(points)[0]])
    for (lo,hi),(a,b) in zip(bounds,[(-20,20.003),(-30,30),(-.001,40)]):
        assert lo>=a and hi<=b,(lo,hi)
    sc.cycles.transparent_max_bounces=12
    studio(m,sc,OUT,True,setup_only=True)
    cameras(sc,False)
    sc.cycles.samples=8
    bpy.context.preferences.filepaths.save_version=0
    save(UNIT)
    with bpy.data.libraries.load(str(CORE),link=False) as (src,dst):
        dst.objects=[n for n in src.objects if n not in ['Day','Front strip','Silver rim','Skylight','Ground']]
    core=bpy.data.collections.new('Manufacturing Core TL3')
    sc.collection.children.link(core)
    for o in dst.objects:
        if o.type in ('MESH','EMPTY'):core.objects.link(o)
    bpy.context.view_layer.update()
    results=validate(sc,unit,core.objects)
    (OUT/'alignment.json').write_text(json.dumps(results,indent=2))
    print('Verified all four manufacturing ports',results,flush=True)
    bay=bpy.data.collections.new('Machining and Fabrication SW')
    sc.collection.children.link(bay)
    root=bpy.data.objects.new('Southwest attachment',None);bay.objects.link(root)
    for ob in unit:
        for c in list(ob.users_collection):c.objects.unlink(ob)
        bay.objects.link(ob)
        ob.parent=root
    root.location=(-40,-30,0)
    cameras(sc,True)
    sc['model']='manufacturing_with_machining'
    bpy.context.view_layer.update()
    save(FULL)

def render(names,draft):
    for name in names:
        path=FULL if name in ('attached','join') else UNIT
        if bpy.data.filepath!=str(path):bpy.ops.wm.open_mainfile(filepath=str(path))
        sc=bpy.context.scene
        sc.camera=sc.objects[name]
        sc.render.resolution_x,sc.render.resolution_y=VIEWS[name][3]
        sc.render.resolution_percentage=46 if draft else 100
        dest=Path('/private/tmp/rebirth-fabrication') if draft else OUT
        sc.render.filepath=str(dest/(name+'.png'))
        sc.cycles.samples=2 if draft else 8
        sc.cycles.transparent_max_bounces=12
        hidden=[]
        if name=='glazing':
            # Isolate the shop walls and interior for the glazing inspection.
            for o in sc.objects:
                if o.type=='MESH' and not o.hide_render and o.name.startswith((
                        'Vessel /','Weld /','Portal /','Crab and twin','Welding screens','Yard /')):
                    o.hide_render=True
                    hidden.append(o)
        if name=='join':
            for o in sc.objects:
                if o.type=='MESH' and not o.hide_render and o.name not in (
                        'Ground','Side transfer','Transfer station / west_south','Expansion joints'):
                    o.hide_render=True
                    hidden.append(o)
        bpy.ops.render.render(write_still=True)
        for o in hidden:o.hide_render=False

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if 'render' not in args:create()
    render([n for n in args if n in VIEWS],'draft' in args)
