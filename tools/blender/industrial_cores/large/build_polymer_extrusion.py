"""Run in background Blender with -- build review attached [draft]."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from oil_bays import *
from oil_synthesis_site import instance
from build_polymer_recovery import verify
from extrusion_cooling import build_bay,water_finish,STRANDS,PITCH,DRAW_Y
from verify import check_windows
from extrusion_line import BINS

DEST=ROOT/'art_source/industrial_cores/large/polymer/extrusion-granulation'
KEY='extrusion_granulation'
G2='g2' in sys.argv
if G2:
    import extrusion_g2 as g2
    build_bay=g2.build_bay
    DEST=DEST.with_name('extrusion-granulation-g2')
MODEL=DEST/(KEY+('_g2' if G2 else '')+'.blend')
VIEWS=[
    ('Overview',(0,0,10),(1,-.374,.51),77,(1820,1340)),
    ('Clearance',(-9.6,-13.25,18.5),(1,.016,1.24),34,(1480,1160)),
    ('Drawing',(8.53,22.65,2.5),(.43,-1,1.23),24,(1620,1060)),
    ('Basin',(8.15,18.96,3.81),(1,-.54,.94),33,(1420,1020)),
    ('Glazing',(-4.4,3.6,9.3),(1,.24,.254),34,(1540,1060)),
    ('Reverse',(0,0,10),(-1,.53,.69),80,(1500,1140)),
    ('Lines',(6.1,-7.41,4.03),(.93,-.52,1.21),40,(1500,1140)),
    ('Roof',(-8.91,8,18.44),(.5,.34,1.64),50,(1380,1040))]

if G2:
    VIEWS=[('Overview',(0,0,14.3),(1,-.14,.467),74,(1950,1540)),
           ('Lines',(6.8,-10.6,5.7),(1,-.45,.969),48,(1640,1160)),
           ('Glazing',(-6,14,12),(1,-.215,.085),41,(1530,1310)),
           ('Plan',(0,0,10),(.005,0,1),66,(1680,1200)),
           ('Reverse',(0,0,14),(-1,.48,.754),83,(1620,1280)),
           VIEWS[2]]


def render(sc,name):
    sc.camera=sc.objects[name]
    sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
    sc.render.resolution_percentage=54 if 'draft' in args else 100
    sc.cycles.samples=3 if 'draft' in args else (7 if G2 else 9)
    sc.render.filepath=str(DEST/(name+'.png'))
    # Remove the outdoor equipment in the architectural elevation only.
    hidden=[]
    if G2 and name=='Glazing':
        for obj in sc.objects:
            if obj.get('assembly') and not obj.hide_render and not obj.name.startswith((
                'Hall /','Window glass','Bagging /','Dryer','Air cooler','Cooler gallery')):
                obj.hide_render=True
                hidden.append(obj)
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        for obj in hidden:obj.hide_render=False

def check_tower(sc):
    # Compare actual vertex extents along Y, including eaves, gutters and footings.
    def limits(prefix):
        ys=[(obj.matrix_world@v.co).y for obj in sc.objects if obj.type=='MESH'
            and obj.name.startswith(prefix) for v in obj.data.vertices]
        return min(ys),max(ys)
    roof=limits('Hall / slope ')
    tower=limits('Feed tower /')
    tanks=limits('Feed tower / gravimetric feeders')
    hall=limits('Hall /')
    gaps=dict(roof_to_frame=roof[0]-tower[1],roof_to_tanks=roof[0]-tanks[1],
              hall_to_frame=hall[0]-tower[1],stairs_to_boundary=tower[0]+30)
    assert min(gaps.values())>1,gaps
    for i,y in enumerate(BINS):
        ob=sc.objects['Pneumatic feed / header '+str(i+1)]
        centres=[ob.matrix_world@p.center for p in ob.data.polygons if len(p.vertices)==20]
        for x in (-13.07,-6.13):
            assert min((pt-Vector((x,y,28.21))).length for pt in centres)<.0001
    sc['clearance_m']=json.dumps(gaps)
    print('Clearance (m)',gaps,flush=True)

def check_pipework(sc):
    from mathutils.bvhtree import BVHTree
    from functools import lru_cache
    @lru_cache(None)
    def mesh(name):
        ob=sc.objects[name]
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                    [p.vertices[:] for p in ob.data.polygons],epsilon=.00001)
    pairs=[]
    def contact(a,b):
        assert mesh(a).overlap(mesh(b)),(a,b)
        pairs.append([a,b])
    cooler='Water skid / base and exchanger'
    outlet='Water skid / outlet connections'
    bridge='Dryers / maintenance bridge'
    product='Bagging / classifier and weigh chute'
    utility='Services / make-up and return'
    feeders='Feed tower / gravimetric feeders'
    for i in (1,2):
        line='Line %d / '%i
        feed='Pneumatic feed / header %d'%i
        dose='Dosing / blender %d'%i
        dryer='Dryer %d / centrifuge and screen'%i
        pump='Water skid / pump %d'%i
        contact('Service flange %d'%(i-1),feed)
        contact(feed,feeders)
        contact(feeders,dose)
        contact(dose,line+'gearbox and inlet')
        contact(line+'underwater cutting head',line+'slurry to dryer')
        contact(line+'slurry to dryer',dryer)
        contact(line+'cutter cooling',line+'underwater cutting head')
        contact(outlet,line+'cutter cooling')
        contact(dryer,bridge)
        contact(cooler,pump)
        contact(pump,outlet)
    for i in range(2,5):contact('Service flange %d'%i,utility)
    contact(utility,cooler)
    contact(utility,product)
    contact(bridge,product)
    contact(bridge,'Basin / return jet')
    contact('Basin / return jet','Basin / water surface')
    contact(outlet,'Basin / water surface')
    fibres='Drawing / taut white fibres'
    for target in ('Drawing / spinneret','Drawing / strand cutter','Basin / water surface'):
        hits=mesh(fibres).overlap(mesh(target))
        faces=sc.objects[fibres].data.polygons
        reached={round((faces[i].center.y-DRAW_Y)/PITCH+(STRANDS-1)/2) for i,_ in hits}
        assert reached==set(range(STRANDS)),(target,reached)
        pairs.append([fibres,target])
    print('Internal contacts',len(pairs),flush=True)
    sc['pipe_contacts']=json.dumps(pairs)

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    PLAN.append(dict(id=KEY,grades=[[4],[6]],plot=[40,60,40],motion='Screw drives, circulation pumps and draw rolls'))
    m=Studio(KEY,2 if G2 else 1)
    build_bay(m)
    tris=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    water_finish()
    sc=stage(m)
    for k,mat in matcache.items():
        name=k.split(':')[0]
        bs=mat.node_tree.nodes.get('Principled BSDF')
        if name=='stainless':
            bs.inputs['Roughness'].default_value=.242
            bs.inputs['Metallic'].default_value=.8
        if name=='clear':bs.inputs['Roughness'].default_value=.105
        if name in ('resin','motorblue','panelWhite'):
            bs.inputs['Coat Weight'].default_value=.31
            bs.inputs['Coat Roughness'].default_value=.21
        if name=='polyFibre':
            bs.inputs['Emission Color'].default_value=(1,.985,.932,1)
            bs.inputs['Emission Strength'].default_value=.65
            bs.inputs['Roughness'].default_value=.33
        if name=='foam':
            bs.inputs['Emission Color'].default_value=(.55,.96,1,1)
            bs.inputs['Emission Strength'].default_value=.6
    sc['model']=KEY+('_g2' if G2 else '_g1')
    if G2:
        sc['grade']=2
        sc['tech_level']=6
        g2.finishes()
    sc['footprint_m']=[40,60]
    sc['ports']=json.dumps(ports(KEY))
    sc['window_bays']=json.dumps(m.window_bays)
    sc['triangles']=tris
    for name,p in ports(KEY).items():
        marker=bpy.data.objects.new('Port_'+name,None)
        sc.collection.objects.link(marker)
        marker.location=p
        marker.empty_display_size=.16
    bpy.context.view_layer.update()
    pts=[ob.matrix_world@Vector(v) for ob in sc.objects if ob.get('assembly') for v in ob.bound_box]
    bounds=[(round(min(v[i] for v in pts),4),round(max(v[i] for v in pts),4)) for i in range(3)]
    print('Bounds',bounds,'triangles',tris,flush=True)
    assert bounds[:2]==[(-20.,20.),(-30.,30.)] and 0<=bounds[2][0] and bounds[2][1]<=40,bounds
    sc['bounds']=json.dumps(bounds)
    sc.frame_start=1
    sc.frame_end=192 if G2 else 96
    sc.render.fps=24
    for name in m.pivots:
        ob=sc.objects[name]
        axis=0 if name.startswith('Pump') else 2 if name.startswith('Air cooler') else 1
        speed={'Draw roll 0':.5,'Draw roll 1':-.625,'Draw roll 2':-.75,'Draw roll 3':1}.get(name,1)
        for f in range(1,sc.frame_end+2,4):
            ob.rotation_euler[axis]=(f-1)*tau/24*speed
            ob.keyframe_insert('rotation_euler',index=axis,frame=f)
        if G2:
            for layer in ob.animation_data.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for curve in bag.fcurves:
                            for point in curve.keyframe_points:point.interpolation='LINEAR'
    sc.frame_set(1)
    for view in VIEWS:camera(sc,*view)
    sc.camera=sc.objects['Overview']
    if not G2:sc.objects['Glazing'].data.clip_start=211
    check_windows(sc,2 if G2 else 1)
    if G2:
        g2.check(sc,m)
    else:
        check_tower(sc)
        check_pipework(sc)
    save(MODEL)

def attach(grade):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    sc=stage(None)
    key='polymer' if grade==1 else 'polymer_g2'
    label='Attached-G'+str(grade)
    sc['model']=KEY+'_attached'
    core=instance(sc,DEST.parents[1]/key/(key+'.blend'),'Polymer Works',(0,0,0))
    bay=instance(sc,MODEL,'Extrusion and Granulation',(-40,-30,0))
    fits=verify(bay,core)
    glass=bay['Window glass']
    mix=next(n for n in glass.data.materials[0].node_tree.nodes if n.type=='MIX_SHADER')
    assert mix.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT' and mix.inputs[0].default_value<.1
    data=dict(flange_errors_mm=fits,glass_opacity_per_face=round(mix.inputs[0].default_value,3))
    if G2:
        for prefix,count in [('Draw roll',4),('Pump coupling',2),('Line ',3),('Air cooler rotor',4)]:
            moving=[o for o in bay if o.name.startswith(prefix) and o.animation_data]
            assert len(moving)==count,(prefix,len(moving))
            data[prefix.strip()]=len(moving)
    (DEST/(label+'.json')).write_text(json.dumps(data,indent=2)+'\n')
    print('Verified',label,data,flush=True)
    camera(sc,'Joint',(-20,-30,1.52),(0,-.001,1),11,(1300,880))
    sc.camera.data.clip_start=239.05
    camera(sc,'Courtyard',(-35,-29,10.5),(.69,-.54,1.16),94,(1680,1320))
    camera(sc,'Plant',(-19,-2,10),(.41,-1,1.26),140,(1870,1810))
    camera(sc,label,(-16,-4,12),(-.82,-1,1.39),159,(1930,1740))
    save(DEST/(label+'.blend'))
    assert all(lib.filepath.startswith('//') and not lib.is_missing for lib in bpy.data.libraries)
    render(sc,label)
    if grade==1 or G2:
        render(sc,'Plant')
        render(sc,'Joint')
        render(sc,'Courtyard')

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    DEST.mkdir(parents=True,exist_ok=True)
    if 'build' in args:build()
    if 'review' in args or any(name in args for name,*_ in VIEWS):
        bpy.ops.wm.open_mainfile(filepath=str(MODEL))
        sc=bpy.context.scene
        for name,*_ in VIEWS:
            if 'review' in args or name in args:render(sc,name)
    if 'attached' in args:
        for grade in ((2,) if G2 else (1,2)):attach(grade)
