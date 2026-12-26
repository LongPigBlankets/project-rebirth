"""TL6 Robotics and Automation, concept C. Blender -b -t 5 --python robotics_court.py -- yard attached"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fabrication import *
from factory_court import append
import robotics_hall as hall
import robotics_line as line
KEY='robotics_automation'
PLAN.append(dict(id=KEY,grades=[[6]],plot=[40,60,40],motion='Index vehicle and articulate robot'))
DEST=CORE.parent/'robotics-automation'
UNIT=DEST/'robotics-automation.blend'
FULL=DEST/'attached.blend'
VIEWS={
 'yard':((0,0,13),(.235,-1,.664),68,(1840,2024),39),
 'cell':((3,-11,2),(.16,-1,1.04),38,(1820,1390),33),
 'servers':((3,21.21,14.65),(.038,-1,.156),31,(1736,1176),39),
 'rear':((0,0,14.6),(.76,1,.83),83,(1632,1530),38),
 'attached':((-20,0,9.5),(-.312,-1,1.05),132,(2000,2000),44),
 'port':((-22.83,30,2.41),(-.76,-1,.824),14.71,(1540,1000),53),
 'pair':((-31,28,12),(-.127,-1,.815),81,(1840,1620),47),
 'movie':((-33,25,4.7),(-.13,-1,1.347),52,(1088,960),39)}
SINGLE=('yard','cell','servers','rear')
def cameras(sc,mounted):
    for key,(target,d,size,res,_) in VIEWS.items():
        if (key in SINGLE)==mounted:continue
        view(sc,key,target,d,size,res)
    name='attached' if mounted else 'yard'
    sc.camera=sc.objects[name]
    sc.render.resolution_x,sc.render.resolution_y=VIEWS[name][3]
    sc.render.filepath='//'+name+'.png'
    sc.cycles.transparent_max_bounces=20
    sc.frame_set(VIEWS[name][-1])
    bpy.context.view_layer.update()

def build():
    m=Studio(KEY,1)
    line.foundation(m)
    panes=hall.build(m)
    hall.details(m)
    line.conveyor(m)
    line.services(m)
    joints=line.arm(m)
    line.rover(m)
    m.finish()
    steel()
    finish()
    for n in matcache['clear'].node_tree.nodes:
        if n.type=='MIX_SHADER':n.inputs[0].default_value=.018
        if n.type=='BSDF_TRANSPARENT':n.inputs[0].default_value=(.98,.993,1.,1)
    matcache['clear'].diffuse_color=(.65,.86,.93,.1)
    for k,e in [('live',2.),('screen',.29),('safetylight',2.9),('teal',.55),('lamp',1.56)]:
        bs=matcache[k].node_tree.nodes.get('Principled BSDF')
        bs.inputs['Emission Color'].default_value=(*rgb(palette[k]),1)
        bs.inputs['Emission Strength'].default_value=e
    sc=bpy.context.scene
    for o in sc.objects:
        if o.type=='MESH' and ('server' in o.name or 'frame' in o.name or 'console' in o.name or 'fan bank' in o.name or 'slat' in o.name):
            o.modifiers.clear()
    count=line.motion(sc,joints)
    sc['model']=KEY;sc['technology']=6;sc['footprint_m']=[40,60]
    for label,p in [('Port_transfer',(20,0,line.DECK)),('Wing_outer',(-16.15,0,hall.TOP)),('Wing_end',(0,25,hall.TOP))]:
        ob=bpy.data.objects.new(label,None)
        sc.collection.objects.link(ob)
        ob.location=p;ob.empty_display_size=.13
    sc.frame_set(39)
    unit=list(sc.objects)
    triangles=sum(len(o.data.loop_triangles) for o in unit if o.type=='MESH')
    sc['triangles']=triangles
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
    fixed=[o for o in unit if not o.name.startswith('Unit ')]
    result=validate(sc,fixed,ref.objects,outboard=True,panes=panes[0],clearance=4.38)
    for p in panes[1]:
        glass=sc.objects['Window glass']
        assert glass.ray_cast(Vector(p),Vector((-1,0,0)),distance=1)[0],p
        for o in fixed:
            if o.type!='MESH' or o==glass:continue
            inv=o.matrix_world.inverted()
            assert not o.ray_cast(inv@Vector(p),inv.to_3x3()@Vector((-1,0,0)),distance=1)[0],(p,o.name)
    result['transparent_panes_checked']+=len(panes[1])
    result.update(bounds=bounds,triangles=triangles,articulated_arms=count)
    print('Checks',result,flush=True)
    for ob in list(ref.objects):bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.collections.remove(ref)
    save(UNIT)
    bpy.ops.wm.open_mainfile(filepath=str(CORE))
    sc=bpy.context.scene
    shop=append(sc,UNIT,'Robotics and Automation')
    root=bpy.data.objects.new('West north',None)
    sc.collection.objects.link(root)
    root.location=(-40,30,0)
    for o in shop.objects:
        if not o.parent:o.parent=root
    sc.render.fps=24
    sc.frame_start=1;sc.frame_end=line.FRAMES
    line.mounted_dispatch(sc)
    sc['model']='manufacturing_with_robotics_automation'
    cameras(sc,True)
    save(FULL)
    bpy.ops.wm.open_mainfile(filepath=str(FULL))
    verify(bpy.context.scene,result)
    (DEST/'checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS',result,flush=True)

def verify(sc,result):
    port=sc.objects['Port_transfer']
    target=sc.objects['Station_west_north']
    assert (port.matrix_world.translation-target.matrix_world.translation).length<.0001
    last=sc.objects['Unit 15 chassis']
    live=[o for o in sc.objects if o.name.startswith('Unit ') and o.name.endswith('chassis')]
    gap=100.
    for frame in range(1,line.FRAMES+1):
        sc.frame_set(frame)
        pos=[o.matrix_world.translation for o in live if o.scale.x>.1]
        for i,a in enumerate(pos):
            assert abs(a.z-1.52)<.0001
            for b in pos[:i]:gap=min(gap,(a-b).length)
        if frame==74:assert last.matrix_world.translation.x>target.location.x+1.5
    assert gap>3.4
    from robotics_checks import check_tools,check_dispatch
    check_dispatch(sc,result)
    result["wrist_checks"]=check_tools(sc)
    result.update(minimum_carrier_centres=gap,frames=line.FRAMES)
    sc.frame_set(44)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    DEST.mkdir(exist_ok=True)
    if 'render' not in args:build()
    for name in args:
        if name not in VIEWS:continue
        path=UNIT if name in SINGLE else FULL
        if bpy.data.filepath!=str(path):bpy.ops.wm.open_mainfile(filepath=str(path))
        sc=bpy.context.scene
        sc.camera=sc.objects[name]
        sc.frame_set(VIEWS[name][-1])
        sc.render.resolution_x,sc.render.resolution_y=VIEWS[name][3]
        sc.render.resolution_percentage=43 if 'draft' in args else 100
        sc.cycles.samples=2 if 'draft' in args else 7
        sc.render.filepath=str(DEST/(name+'.png'))
        if name=='movie':
            sc.render.use_persistent_data=True
            sc.cycles.samples=2;sc.cycles.max_bounces=2
            sc.render.filepath='/private/tmp/ra-movie/frame'
            sc.frame_step=2
            bpy.ops.render.render(animation=True)
        else:bpy.ops.render.render(write_still=True)
