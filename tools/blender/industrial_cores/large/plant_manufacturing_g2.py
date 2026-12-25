"""TL6 manufacturing core. Run blender -b -t 6 --python-exit-code 1 --python plant_manufacturing_g2.py -- [draft]"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fabrication import studio, steel
from manufacturing_cycle import *
from manufacturing_hall import open_frame, walls, finish
from manufacturing_imports import lift, conveyor, import_markers
from manufacturing_tools import press, printer, cutter
from verify import check_windows

KEY='manufacturing_g2'
ART=ROOT/'art_source/industrial_cores/large'/KEY
DRAFT=Path('/private/tmp/rebirth-water-expansion/large')/KEY

def cnc(m,x,y,i):
    m.group('Turning centre %d'%i)
    m.box(x,y,.11,10.37,5.73,.37,'ink',.16)
    m.box(x,y,.47,10.25,5.5,1.12,'cobalt',.19)
    m.box(x,y+2.38,1.57,10.11,.71,4.54,'rib',.12)
    m.box(x,y+.48,5.84,10.14,4.32,.49,'porcelain',.168)
    for t in SIDES:
        u=x+t*4.026
        m.box(u,y,1.57,2.17,5.46,4.51,'porcelain',.29)
        m.box(u,y-2.57,2.04,1.796,.37,3.3,'rib',.17)
        m.rot(x+t*4.04,y-2.2,5.88,2.01,1.67,.176,'porcelain',(.61,0,0))
        m.box(u,y-2.82,2.03,1.1,.143,.72,'ink',.078)
        for j in range(5):m.box(u,y-2.908,2.14+j*.116,.976,.044,.044,'steel')
        m.box(x+t*2.89,y-2.72,1.57,.219,.19,3.81,'cobalt')
        m.box(x+t*2.875,y-2.84,2.51,.074,.126,1.54,'steel')
        for a,b,r,k in [(2.98,2.68,1.35,'ink'),(2.68,2.48,1.019,'steel'),(2.48,2.17,.877,'silver')]:
            m.rod((x+a*t,y-.69,3.61),(x+b*t,y-.69,3.61),r,k,32)
    for j,(a,b,r) in enumerate([(-2.21,-1.77,.558),(-1.77,-1.26,.821),(-1.26,1.28,.51),(1.28,1.56,.95),(1.56,2.23,.673)]):
        m.rod((x+a,y-.69,3.61),(x+b,y-.69,3.61),r,'machined' if j%2==0 else 'galv',40)
    for j in range(13):
        x0=x+j*.174-1.118
        m.rod((x0,y-.69,3.61),(x0+.078,y-.69,3.61),.54,'steel',32)
    m.box(x,y-2.64,5.37,6.02,.29,.48,'cobalt')
    m.rot(x,y-2.02,5.89,6.18,1.57,.147,'cobalt',(.61,0,0))
    glass(m,x,y-2.62,1.71,5.643,.021,3.66)
    controls(m,x+4,y-2.869,3.08)
    m.box(x,y-2.05,5.23,4.77,.124,.133,'cool')
    m.cyl(x-3.87,y,6.33,.084,.541,'steel')
    m.cyl(x-3.87,y,6.84,.109,.281,'teal')

def floor(m):
    walls(m,front_only=True)
    open_frame(m)
    bridge(m)
    for i,x in enumerate(LANES,1):
        lift(m,x,i)
        conveyor(m,x,i)
    m.group('Cold rolled stock')
    for x in (-9.13,-1.61):
        for t in SIDES:
            u=x+2*t
            m.box(u,-55.83,.11,.51,4.65,.34,'ink')
            for q in SIDES:
                m.beam((u,-55.83+1.35*q,.34),(u,-55.83+2.14*q,2.93),.23,.283,'gantry')
        for i in range(3):
            for j in range(4-i):
                v=-55.83+(j-1.5+.5*i)*.93
                h=.91+i*.799
                m.rod((x-3.34,v,h),(x+3.34,v,h),.458,'machined',28)
                for t in SIDES:m.rod((x+3.34*t,v,h),(x+3.35*t,v,h),.339,'gun',28)
    for i,y in enumerate((-48,-39,-21,-12,-3,6)):
        if i in (1,3):press(m,-7.61,y,i)
        elif i in (2,5):printer(m,-7.61,y,i)
        else:
            cnc(m,-7.61,y,i)
            cutter(m,-7.61,y,i)
    for j,v in enumerate((-43,-36,-23,-15,-7,1,9)):
        shelves(m,10.67,v,.11,j)
        cabinet(m,8.36,v,.11,1.24,1.41,2.23,'fibre')
        bench(m,10.6,v+2.74)

    m.group('Machining / parts roller')
    rollers(m,.68,-15.5,3.36,60)
    for i,y in enumerate(FLOOR_Y):
        motor(m,.68,y,1.03,4)
        m.cyl(1.35,y,3.49,.106,.405,'silver')
        for t in SIDES:
            for x in (-1.88,6.55):m.box(x,y+3.41*t,.11,.1,.1,1.61,'gantry')
            m.box(2.34,y+3.41*t,1.44,8.53,.058,.075,'gantry')
            for j in range(28):m.box(-1.8+.298*j,y+3.41*t,.28,.026,.026,1.15,'gun')
    for x in (-13.06,-2.14,6.89,15.56):
        for y in (-42,-18,6):m.box(x,y,.11,.133,23.76,.018,'gantry')
    for s in SIDES:
        m.group('Cladding / '+str(s))
        for y in range(-58,14,8):
            m.box(s*19.76,y+4,15.76,.411,8,1.02,'cobalt')
            m.box(s*19.76,y+.165,.14,.446,.21,16.677,'cobalt')
            for j in range(23):
                m.box(s*19.91,y+.438+j*.327,6.12,.057,.044,5.46,'rib')

def cameras(sc,draft):
    studio(None,sc,None,draft,setup_only=True)
    sc.cycles.transparent_max_bounces=12
    sc.cycles.samples=3 if draft else 8
    sc.view_settings.exposure=.29
    sc.render.resolution_x=1152 if draft else 2304
    sc.render.resolution_y=864 if draft else 1728
    for name,direction,centre,width in (
        ('front',(.414,-1,.49),(0,1,16),115),
        ('shaft',(.116,-1,.128),(8.3,21.62,28),39),
        ('control',(-.318,-1,.318),(-8,22,27),41),
        ('strategy',(.74,-1,.88),(0,0,14),148),
        ('line',(.255,-1,.47),(-3,-39,5.1),31),
        ('press',(.235,-1,.345),(-7.6,-39,5.1),17),
        ('printer',(.4,-1,.57),(-7.6,-21,4.67),16),
        ('lathe',(.39,-1,.38),(-7.6,-48,3.75),15),
        ('floor',(.84,-1,1.15),(-3,-24,3.41),72),
        ('dispatch',(.2,1,.346),(0,55,4),45),
        ('loading',(-.57,1,.474),(0,58,5.72),51),
        ('rear_glass',(.485,1,.267),(7.4,33,30.2),51),
        ('rear_bays',(.425,1,.312),(0,35,18.5),84),
        ('rear',(-.55,1,.514),(0,6,17),124)):
        cam=bpy.data.cameras.new(name)
        cam.type='ORTHO'
        cam.ortho_scale=width
        cam.clip_end=600
        obj=bpy.data.objects.new(name,cam)
        bpy.data.collections['Review studio'].objects.link(obj)
        n=Vector(direction).normalized()
        obj.location=Vector(centre)+n*255
        obj.rotation_euler=(-n).to_track_quat('-Z','Y').to_euler()
        if name=='line':cam.clip_start=239
        if name in ('press','printer','lathe'):cam.clip_start=248
        if name=='floor':cam.clip_start=220
        if name=='front':
            sc.camera=obj
            for area in bpy.context.screen.areas:
                if area.type=='VIEW_3D':
                    sp=area.spaces.active
                    sp.region_3d.view_distance=109
                    sp.region_3d.view_rotation=obj.rotation_euler.to_quaternion()
                    sp.region_3d.view_location=Vector(centre)
                    sp.shading.color_type='MATERIAL'
                    sp.overlay.show_extras=False

def build(draft,game=False):
    PLAN.append(dict(id=KEY,grades=[[6]],plot=[40,120,60],motion='Working'))
    if game:
        from manufacturing_receivers import Factory,add_inserts
        m=Factory(KEY,1)
        m.wide_stations=set()
    else:m=Studio(KEY,1)
    m.name=KEY
    m.window_bays=[]
    padfloor(m)
    transfer_stations(m)
    floor(m)
    towers(m)
    lifts(m)
    comms(m)
    dispatch(m)
    jig=arm(m)
    if game:add_inserts(m,vertical=True)
    count=m.finish()
    steel()
    finish()
    for ob in bpy.context.scene.objects:
        if ob.type=='MESH':
            for j,mat in enumerate(ob.data.materials):
                if mat.name=='workBrick':ob.data.materials[j]=material('frameblue')
    for node in matcache['clear'].node_tree.nodes:
        if node.type=='MIX_SHADER':node.inputs[0].default_value=.012
        if node.type=='BSDF_TRANSPARENT':node.inputs[0].default_value=(.986,.993,1,1)
        if node.type=='BSDF_PRINCIPLED':node.inputs['Roughness'].default_value=.135
    matcache['clear'].diffuse_color=(.55,.79,.96,.12)
    sc=bpy.context.scene
    sc['model']=KEY
    sc['grade']=2
    sc['tech_level']=6
    sc['footprint_m']=[40,120]
    sc['window_bays']=json.dumps(m.window_bays)
    sc['site']=json.dumps(m.ends)
    sc['station_m']=[4,6]
    sc['attachment_limit_m']=40
    import manufacturing_dispatch
    manufacturing_dispatch.markers(sc)
    imports=import_markers(sc)
    for k,p in m.ends.items():
        ob=bpy.data.objects.new('Station_'+k,None)
        sc.collection.objects.link(ob)
        ob.location=p
    joints(sc,jig)
    bpy.context.view_layer.update()
    print('Built',count,flush=True)
    if game:return sc
    cameras(sc,draft)
    out=DRAFT if draft else ART
    out.mkdir(parents=True,exist_ok=True)
    sc.render.filepath='//front.png'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(KEY+'.blend')),compress=True)
    views=os.environ.get('MFG_VIEWS','front rear_bays rear_glass rear shaft control strategy dispatch loading').split()
    for name in sorted(views,key=lambda k:k=='loading'):
        if name=='loading':
            import polymer_views
            polymer_views.stage_vehicles(sc,approach_x=10.405)
        # Keep adjoining stations in the main scene. Clear the foreground
        # for tool inspection only, avoiding clipping the front stock.
        for ob in sc.objects:
            if ob.name.startswith('Cold rolled stock'):ob.hide_render=name=='lathe'
            if ob.name.startswith('Turning centre'):ob.hide_render=name=='press'
        sc.camera=sc.objects[name]
        sc.render.filepath=str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':build('draft' in sys.argv)
