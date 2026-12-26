"""blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/power_electrics.py -- yard attached joint"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fabrication import *
from factory_court import append
import electric_hall as hall, electric_floor as floor, electric_transfer as link
import plant_manufacturing as plant

KEY='power_electrics'
DEST=CORE.parent/'power-electrics'
UNIT=DEST/'power-electrics.blend'
FULL=DEST/'attached.blend'
PLAN.append(dict(id=KEY,grades=[[3]],plot=[40,60,40],motion='Copper winding and transformer transfer'))
VIEWS={
 'yard':((0,0,10.2),(.203,-1,.458),58,(2048,1820),1),
 'attached':((-20,0,6),(-.341,-1,1.08),121,(2160,2160),1),
 'line':((-26,30,9),(-.10,-1,.847),74,(2016,1800),1),
 'joint':((-22.7,30,3.8),(-.87,-1,.67),16,(1800,1300),90),
 'throat':((-20,30,3.6),(-1,-.108,.095),10,(1576,1092),96),
 'insulation':((-1,-16.6,2.02),(.44,-1,.777),47,(1900,1260),1)
}
SINGLE=('insulation','yard')

def marker(sc,name,location):
    ob=bpy.data.objects.new(name,None)
    sc.collection.objects.link(ob)
    ob.location=location
    ob.empty_display_size=.15

def setup(m,unit):
    tris=m.finish()
    steel()
    finish()
    for key in ('winding','glint','copper'):
        if key not in matcache:continue
        shader=matcache[key].node_tree.nodes.get('Principled BSDF')
        shader.inputs['Metallic'].default_value=.81
        shader.inputs['Roughness'].default_value=.246
    sc=bpy.context.scene
    studio(m,sc,DEST,False,setup_only=True)
    sc.cycles.transparent_max_bounces=12
    sc['technology']=3
    sc['triangles']=tris
    for key,(target,axis,scale,size,_) in VIEWS.items():
        if (key in SINGLE)==unit:view(sc,key,target,axis,scale,size)
    if not unit:
        sc.objects['throat'].data.clip_start=225
    sc.camera=sc.objects['yard' if unit else 'attached']
    sc.render.resolution_x,sc.render.resolution_y=VIEWS[sc.camera.name][3]
    return sc

def build():
    m=Studio(KEY,1)
    floor.plinths(m)
    hall.shell(m)
    hall.crane(m)
    floor.populate(m)
    link.transfer(m)
    link.cargo(m)
    sc=setup(m,True)
    sc['model']=KEY
    sc['footprint_m']=[40,60]
    for label,point in [('Port_transfer',(20,0,1.52)),('Wing_outer',(-16.5,0,7)),('Wing_end',(0,23,21.1))]:
        marker(sc,label,point)
    link.animate(sc,mounted=False)
    for j in (1,2):
        w=sc.objects['Copper mandrel %d'%j]
        w.driver_add('rotation_euler',2).driver.expression='frame*0.121'
    bpy.context.view_layer.update()
    bounds=[]
    for i,limit in enumerate((20,30,40)):
        pts=[((o.matrix_world@Vector(p))[i],o.name) for o in sc.objects if o.type=='MESH' and o.name!='Ground' for p in o.bound_box]
        print('Limits',min(pts),max(pts),flush=True)
        assert min(pts)[0]>=(-.001 if i==2 else -limit-.001) and max(pts)[0]<=limit+.001
        bounds.append([round(min(pts)[0],4),round(max(pts)[0],4)])
    report=dict(bounds=bounds,attachment_triangles=sc['triangles'])
    save(UNIT)

    # Rebuild the same manufacturing core with only the occupied cassette changed.
    PLAN.append(dict(id='manufacturing',grades=[[3]],plot=[40,120,60],motion='Assembly'))
    m=Studio('manufacturing',1)
    m.name='manufacturing'
    m.key='manufacturing_large'
    m.wide_stations={(-1,30)}
    padfloor(m)
    transfer_stations(m)
    del m.parts['Transfer station / west_north']
    link.transfer(m,True)
    plant.build(m)
    sc=setup(m,False)
    sc['model']='manufacturing_with_power_electrics'
    sc['site']=json.dumps(m.ends)
    sc['window_bays']=json.dumps(m.window_bays)
    plant.import_markers(sc)
    for name,p in m.ends.items():marker(sc,'Station_'+name,p)
    c=append(sc,UNIT,'Power Electrics')
    origin=bpy.data.objects.new('West north',None)
    sc.collection.objects.link(origin)
    origin.location=(-40,30,0)
    for ob in c.objects:ob.parent=origin
    link.animate(sc,mounted=True)
    bpy.context.view_layer.update()
    save(FULL)
    bpy.ops.wm.open_mainfile(filepath=str(FULL))
    verify(bpy.context.scene,report)

def verify(sc,report):
    def world(o):
        return [o.matrix_world@v.co for v in o.data.vertices]
    def end(o):
        return sorted((p.y,p.z) for p in world(o) if abs(p.x+20)<.00005 and abs(p.z-1.52)<.00005)
    a,b=[sc.objects[k] for k in ('Side transfer','Transfer station / west_north')]
    left,right=end(a),end(b)
    assert len(left)==len(right)==2 and abs(left[1][0]-left[0][0]-link.WIDTH)<.00001,(left,right)
    err=max((Vector(p)-Vector(q)).length for p,q in zip(left,right))
    assert err<.00001
    assert (sc.objects['Port_transfer'].matrix_world.translation-sc.objects['Station_west_north'].matrix_world.translation).length<.00001
    for y in (30-3.412,30+3.412):
        for z in (.641,1.053):
            for ob in (a,b):
                assert any((ob.matrix_world@f.center-Vector((-20,y,z))).length<.00001 for f in ob.data.polygons)
    # Test the entire swept rectangular envelope, including the space between
    # bushings, against all evaluated geometry. Roller contact is intentional.
    ob=sc.objects[link.LOAD]
    sc.frame_set(1)
    before=world(ob)
    sc.frame_set(145)
    after=world(ob)
    low=Vector([min(p[i] for p in before) for i in range(3)])
    high=Vector([max(p[i] for p in after) for i in range(3)])
    print('Swept load',low,high,flush=True)
    assert high.x>-16.2 and min(p.x for p in after)>-20
    assert abs(low.z-1.52)<.00001 and abs(low.y+high.y-60)<.0001
    low.z+=.001
    graph=bpy.context.evaluated_depsgraph_get()
    def overlaps(pts):
        return all(max(p[i] for p in pts)>low[i] and min(p[i] for p in pts)<high[i] for i in range(3))
    for orig in sc.objects:
        if orig.type!='MESH' or orig==ob:continue
        o=orig.evaluated_get(graph)
        if not overlaps([o.matrix_world@Vector(v) for v in o.bound_box]):continue
        pts=world(o)
        for p in o.data.polygons:
            assert not overlaps([pts[k] for k in p.vertices]),(o.name,p.index,o.matrix_world@p.center)
    # Measure the receiving header from the model, independently of the brief.
    header=min(p.z for p in world(b) if abs(p.y-30)<3 and p.z>4)
    assert header-high.z>.399
    prev=before[0].x
    for f in range(sc.frame_start,sc.frame_end+1):
        sc.frame_set(f)
        p=ob.matrix_world@ob.data.vertices[0].co
        assert prev-.00001<=p.x<=after[0].x+.00001
        assert abs(p.y-before[0].y)+abs(p.z-before[0].z)<.00001
        prev=p.x
    sc.frame_set(1)
    report.update(checked_frames=sc.frame_end,portal_underside_m=round(header,3),
                  received_past_seam_m=round(min(p.x for p in after)+20,3),
                  remaining_deck_m=round(-20+link.END-high.x,3))
    report.update(lip_error_m=err,track_width_m=round(left[1][0]-left[0][0],3),couplings_checked=4,
                  skid_width_m=round(high.y-low.y,3),side_support_margin_m=round((link.WIDTH-high.y+low.y)/2,3),
                  travel_m=round(after[0].x-before[0].x,3),bushing_clearance_m=round(header-high.z,3),
                  fully_received=True,unobstructed=True)
    print('Passed',report,flush=True)
    (DEST/'checks.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    DEST.mkdir(exist_ok=True)
    if 'render' not in args:build()
    if 'movie' in args:
        if bpy.data.filepath!=str(FULL):bpy.ops.wm.open_mainfile(filepath=str(FULL))
        sc=bpy.context.scene
        sc.camera=sc.objects['joint']
        sc.camera.data.ortho_scale=23.2
        sc.camera.location.x-=2.32
        sc.render.resolution_x,sc.render.resolution_y=1008,672
        sc.cycles.samples=3
        sc.cycles.max_bounces=2
        sc.render.use_persistent_data=True
        sc.render.filepath='/private/tmp/pe-animation/frame'
        sc.frame_start=15
        sc.frame_end=135
        sc.frame_step=2
        bpy.ops.render.render(animation=True)
    for name in args:
        if name not in VIEWS:continue
        path=UNIT if name in SINGLE else FULL
        if bpy.data.filepath!=str(path):bpy.ops.wm.open_mainfile(filepath=str(path))
        sc=bpy.context.scene
        sc.camera=sc.objects[name]
        sc.frame_set(VIEWS[name][4])
        sc.render.resolution_x,sc.render.resolution_y=VIEWS[name][3]
        sc.render.resolution_percentage=40 if 'draft' in args else 100
        sc.cycles.samples=2 if 'draft' in args else 9
        dest=Path('/private/tmp/electric-test') if 'draft' in args else DEST
        sc.render.filepath=str(dest/(name+'.png'))
        bpy.ops.render.render(write_still=True)
