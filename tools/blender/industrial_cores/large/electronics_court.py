"""BLENDER background build: electronics_court.py -- yard attached joint gallery merge"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fabrication import *
from factory_court import append
import electronics_hall as hall
import electronics_lines as line
import factory_stock as stock

KEY='electronics_assembly'
PLAN.append(dict(id=KEY,grades=[[4]],plot=[40,60,40],motion='Populate and inspect boards'))
DEST=CORE.parent/'electronics-assembly'
UNIT=DEST/'electronics-assembly.blend'
FULL=DEST/'attached.blend'
VIEWS={
 'yard':((0,0,9.2),(.177,-1,.538),57,(1960,1930),94),
 'benches':((-.9,17.61,7.788),(0,-1,.211),16.4,(1620,920),94),
 'gallery':((3.84,17.3,8.46),(0,-1,.036),31.25,(1920,1164),94),
 'cell':((-.4,-17.61,3.),(.218,-1,.377),28,(1800,1080),36),
 'attached':((-20,0,6),(-.345,-1,1.092),122,(2100,2100),94),
 'boardflow':((-32,23.2,2.05),(-.143,-1,2.31),39.6,(1152,992),110),
 'merge':((-31,22,2.13),(-.099,-1,2.241),41,(1860,1630),94),
 'joint':((-22.56,30,2.3),(-.86,-1,.669),12.5,(1680,1110),52),
 'pair':((-31,30,10),(-.128,-1,.782),77,(1936,1696),34)
}
SINGLE=('yard','gallery','cell','benches')
# Two front and two rear carriers alternate at the merge at 2.5 s intervals.
CARRIERS=[('Front 1',0,76),('Front 2',0,196),('Rear 1',1,16),('Rear 2',1,136)]
SHOW=94
FRAMES=240

def load_trays(m):
    for key,i,arrival in CARRIERS:
        m.group('Tray '+key)
        m.box(0,0,0,1.743,1.742,.124,'ink',.066)
        m.box(0,0,.124,1.691,1.692,.039,'galv',.061)
        for s in SIDES:
            m.box(s*.811,0,.163,.062,1.643,.072,'deepteal')
            m.box(0,s*.811,.163,1.649,.062,.072,'deepteal')
            m.box(.52,s*.866,.039,.291,.016,.061,'gantry')
        stock.place(m,'integrated_electronics',0,0,.163,1.485,1.485,.404)

def route(i,age,host):
    # age=0 when the tray is centred on the shared right-angle table.
    y=line.LINES[i]
    start=(-162,-82)[i]
    if age<start or age>52:return None
    def tween(a,b,u,v):
        t=min(1,max(0,(age-u)/(v-u)))
        # Trapezoidal speed with eased starts and stops.
        q=.125
        t=(t*t/(2*q) if t<q else 1-q-(1-t)**2/(2*q) if t>1-q else t-q*.5)/(1-q)
        return a+(b-a)*t
    x=tween(7.683,line.X,start,start+41) if age<0 else tween(line.X,22.06 if host else 18.986,4,48)
    return Vector((x,tween(y,0,start+46,0),line.Z))

def animate(sc,host):
    sc.render.fps=24
    sc.frame_start=1
    sc.frame_end=FRAMES
    for key,i,arrival in CARRIERS:
        tray=sc.objects['Tray '+key]
        if host:tray.animation_data_clear()
        for f in range(1,FRAMES+1):
            age=(f-arrival+187)%FRAMES-187
            p=route(i,age,host)
            tray.location=p if p is not None else Vector((7.683,line.LINES[i],line.Z))
            tray.scale=(1.,)*3 if p is not None else (.00001,)*3
            tray.keyframe_insert(data_path='location',frame=f)
            tray.keyframe_insert(data_path='scale',frame=f)
        action=tray.animation_data.action
        for curve in action.layers[0].strips[0].channelbags[0].fcurves:
            for k in curve.keyframe_points:
                k.interpolation='CONSTANT' if curve.data_path=='scale' else 'LINEAR'
    if not host:
        for i,label in enumerate(line.ROWS):
            ob=sc.objects[label+' pick head']
            for f in range(1,FRAMES+1):
                t=tau*(f+9*i)/30
                ob.location=Vector((-5.123+.685*sin(t),line.LINES[i],3.6-.273*(1-cos(2*t))*.5))
                ob.keyframe_insert(data_path='location',frame=f)
    sc.frame_set(SHOW)
    bpy.context.view_layer.update()

def cameras(sc,mounted):
    for key,(target,dirn,size,res,_) in VIEWS.items():
        if (key in SINGLE)==mounted:continue
        view(sc,key,target,dirn,size,res)
        if key=='gallery':sc.objects[key].data.clip_start=236.105
        if key=='benches':sc.objects[key].data.clip_start=235.91
    sc.camera=sc.objects['attached' if mounted else 'yard']
    sc.render.resolution_x,sc.render.resolution_y=VIEWS[sc.camera.name][3]
    sc.render.filepath='//'+sc.camera.name+'.png'
    sc.cycles.transparent_max_bounces=24

def verify_routes(sc,report):
    # Test swept rectangles on straight runs at the actual tray height. Three
    # segments comprise each route, including the final run through the wall.
    paths=[]
    for y in line.LINES:
        paths.extend([((7.683,y),(line.X,y)),((line.X,y),(line.X,0))])
    paths.append(((line.X,0),(22.06,0)))
    origin=Vector((-40,30,0))
    dynamic={sc.objects['Tray '+k] for k,_,_ in CARRIERS}
    fixed=[o for o in sc.objects if o.type=='MESH' and o not in dynamic and o.parent not in dynamic]
    def hit(p,q,pts):
        return all(min(v[j] for v in pts)<q[j] and max(v[j] for v in pts)>p[j] for j in range(3))
    for a,b in paths:
        lo=origin+Vector((min(a[0],b[0])-.872,min(a[1],b[1])-.872,1.521))
        hi=origin+Vector((max(a[0],b[0])+.872,max(a[1],b[1])+.872,2.091))
        for ob in fixed:
            if not hit(lo,hi,[ob.matrix_world@Vector(p) for p in ob.bound_box]):continue
            pts=[ob.matrix_world@p.co for p in ob.data.vertices]
            for face in ob.data.polygons:
                assert not hit(lo,hi,[pts[j] for j in face.vertices]),(ob.name,face.index,ob.matrix_world@face.center)
    arrivals=[]
    nearest=100
    for f in range(1,FRAMES+1):
        sc.frame_set(f)
        live=[]
        for k,i,a in CARRIERS:
            ob=sc.objects['Tray '+k]
            if ob.scale.x<.01:continue
            p=ob.matrix_world.translation-origin
            assert abs(p.z-line.Z)<.0001
            assert (ob.children[0].matrix_world.translation-ob.matrix_world.translation-Vector((0,0,.163))).length<.0001
            if f==a:
                assert (p-Vector((line.X,0,line.Z))).length<.0001
                arrivals.append([k,f])
            if f==(a+48-1)%FRAMES+1:assert p.x-.872>20
            for old in live:
                nearest=min(nearest,max(abs(p.x-old.x),abs(p.y-old.y))-1.744)
            live.append(p)
    assert nearest>0 and len(arrivals)==4
    report.update(checked_frames=FRAMES,clear_paths=len(paths),arrivals=arrivals,minimum_carrier_gap_m=round(nearest,4))
    sc.frame_set(SHOW)

def build():
    m=Studio(KEY,1)
    m.stock=[]
    hall.hall(m)
    line.build(m)
    load_trays(m)
    total=m.finish()
    steel()
    finish()
    # Neutral low-iron glazing. Use a very small reflection component on each
    # face to keep benches readable through the two skins of a safety cell.
    for n in matcache['clear'].node_tree.nodes:
        if n.type=='MIX_SHADER':n.inputs[0].default_value=.014
        if n.type=='BSDF_TRANSPARENT':n.inputs[0].default_value=(.984,.993,1.,1)
    matcache['clear'].diffuse_color=(.65,.86,.93,.1)
    for lamp in bpy.data.lights:
        if lamp.name.startswith('Shop strip') and lamp.size>6:
            lamp.energy=930
            lamp.color=(1.,.789,.531)
    tris,counts=stock.install(m)
    sc=bpy.context.scene
    n=counts['integrated_electronics']
    for j,(key,_,_) in enumerate(CARRIERS):
        ob=sc.objects['Goods_integrated_electronics_%02d'%(n-3+j)]
        ob.parent=sc.objects['Tray '+key]
    sc['model']=KEY;sc['technology']=4;sc['footprint_m']=[40,60]
    sc['triangles']=total+tris
    for label,p in [('Port_transfer',(20,0,line.Z)),('Wing_outer',(-16.47,0,6.7)),('Wing_end',(0,23,hall.TOP))]:
        ob=bpy.data.objects.new(label,None)
        sc.collection.objects.link(ob)
        ob.location=p;ob.empty_display_size=.13
    animate(sc,False)
    unit=list(sc.objects)
    fixed=[o for o in unit if not o.name.startswith('Tray ') and not o.parent]
    bounds=[]
    for axis,(lo,hi) in enumerate(((-20,20.003),(-30,30),(0,40))):
        pts=[((o.matrix_world@Vector(p))[axis],o.name) for o in unit if o.type=='MESH' for p in o.bound_box]
        print('Bounds',min(pts),max(pts),flush=True)
        assert min(pts)[0]>=lo-.0001 and max(pts)[0]<=hi+.0001
        bounds.append([round(min(pts)[0],4),round(max(pts)[0],4)])
    studio(m,sc,DEST,False,setup_only=True)
    cameras(sc,False)
    ref=append(sc,CORE,'Reference')
    bpy.context.view_layer.update()
    panes=[(-11.792+(j+.5)*3.884,hall.FACE-.45,2.17+f*hall.PITCH) for j in range(8) for f in range(3)]
    panes.extend([(-11.16+(j+.5)*3.577,y-6.091,3.721) for j in range(6) for y in line.LINES])
    result=validate(sc,fixed,ref.objects,outboard=True,panes=panes,clearance=4.453)
    result.update(bounds=bounds,triangles=total+tris,goods=counts)
    print('Checks',result,flush=True)
    for ob in list(ref.objects):bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.collections.remove(ref)
    save(UNIT)
    bpy.ops.wm.open_mainfile(filepath=str(CORE))
    sc=bpy.context.scene
    shop=append(sc,UNIT,'Electronics Assembly')
    root=bpy.data.objects.new('West north',None)
    sc.collection.objects.link(root)
    root.location=(-40,30,0)
    for o in shop.objects:
        if not o.parent:o.parent=root
    animate(sc,True)
    assert (sc.objects['Port_transfer'].matrix_world.translation-sc.objects['Station_west_north'].matrix_world.translation).length<.0001
    sc['model']='manufacturing_with_electronics_assembly'
    cameras(sc,True)
    save(FULL)
    bpy.ops.wm.open_mainfile(filepath=str(FULL))
    verify_routes(bpy.context.scene,result)
    (DEST/'checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS',result,flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    DEST.mkdir(exist_ok=True)
    if 'render' not in args:build()
    if 'movie' in args:
        if bpy.data.filepath!=str(FULL):bpy.ops.wm.open_mainfile(filepath=str(FULL))
        sc=bpy.context.scene
        sc.camera=sc.objects['boardflow']
        sc.render.resolution_x,sc.render.resolution_y=VIEWS['boardflow'][3]
        sc.render.resolution_percentage=80
        sc.cycles.samples=2
        sc.cycles.max_bounces=2
        sc.render.use_persistent_data=True
        sc.render.filepath='/private/tmp/electronics-movie/panel'
        sc.frame_start=55
        sc.frame_end=173
        sc.frame_step=2
        bpy.ops.render.render(animation=True)
    for name in args:
        if name not in VIEWS:continue
        path=UNIT if name in SINGLE else FULL
        if bpy.data.filepath!=str(path):bpy.ops.wm.open_mainfile(filepath=str(path))
        sc=bpy.context.scene
        sc.camera=sc.objects[name]
        sc.frame_set(VIEWS[name][-1])
        sc.render.resolution_x,sc.render.resolution_y=VIEWS[name][3]
        sc.render.resolution_percentage=40 if 'draft' in args else 100
        sc.cycles.samples=2 if 'draft' in args else 8
        dest=Path('/private/tmp/ea-draft') if 'draft' in args else DEST
        sc.render.filepath=str(dest/(name+'.png'))
        bpy.ops.render.render(write_still=True)
