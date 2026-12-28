"""Place the actual approved refinery and four self-contained workshops, without scaling."""
import sys
from metal_bay_kit import *

def append(sc,path,label,pose):
    group=bpy.data.collections.new(label)
    sc.collection.children.link(group)
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        names=list(src.objects)
        dst.objects=names.copy()
    objects={}
    for key,o in zip(names,dst.objects):
        if o is None:continue
        if o.type=='CAMERA' or key in ['Ground','Silver rim','Day','Front strip','Skylight']:
            bpy.data.objects.remove(o,do_unlink=True)
            continue
        group.objects.link(o)
        objects[key]=o
        o.matrix_world=pose@o.matrix_basis
        if key in ['Molten channel / station','Gravity feed / refractory continuation','Molten stream / receiving']:
            o.modifiers.clear()
    bpy.context.view_layer.update()
    return objects

def mouth(obj,goal,hot):
    # Match the whole refractory section, or all 24 points of the flange.
    points=[]
    for v in obj.data.vertices:
        p=obj.matrix_world@v.co
        if abs(p.x-goal.x)>.0001:continue
        if hot:
            if abs(p.y-goal.y)<.6 and abs(p.z-goal.z)<.5:points.append(p)
        elif abs((p-goal).length-.296)<.0001:points.append(p)
    if hot:
        lip=[p for p in points if abs(p.z-goal.z)<.0001]
        assert len(lip)==2 and abs((lip[0]-lip[1]).length-.582)<.00001
    else:
        assert len(points)==24,(obj.name,len(points))
        lip=points
    assert (sum(lip,Vector())/len(lip)-goal).length<.00002,(obj.name,goal)
    return points

def fit_casting(sc,core,grade):
    # Remove precisely the same groups hidden by the runtime.
    for key,ob in list(core.items()):
        if key.startswith(('Caster blank','Furnace ','Crucible tap','Dry bay','Extraction hood','Exhaust header',
                           'Vent extraction','Molten channel','EAF /','Bath reflection')):
            bpy.data.objects.remove(ob,do_unlink=True)
            del core[key]
    core.update(append(sc,OUT/('casting_g%d.blend'%grade),'Casting and cooling',Matrix.Identity(4)))

def verify(core,part,k):
    bay=SLOTS[k]
    c=core['Station_'+bay].matrix_world.translation
    result={}
    for i,(label,xyz) in enumerate(ports(k).items()):
        returning=label=='return'
        hot=returning or label=='molten'
        goal=c+Vector((0,xyz[1],0))
        if returning:
            tag='WS' if k=='smelting' else 'ES'
            goal=core['Station_cast_'+tag].matrix_world.translation
        p=part['Port_'+label].matrix_world.translation
        assert (goal-p).length<.00001,(k,label,goal,p)
        a=mouth(core['Ladle run '+tag if returning else 'Molten channel / station' if hot else 'Transfer station / '+bay],goal,hot)
        b=mouth(part['Ladle run out' if returning else 'Gravity feed / refractory continuation' if hot else 'Service flange '+str(i)],goal,hot)
        assert len(a)==len(b)
        worst=0.
        for turn in range(4):
            R=Matrix.Rotation(turn*pi/2,3,'Z')
            left=[R@v for v in a]
            right=[R@v for v in b]
            for A,B in [(left,right),(right,left)]:
                worst=max(worst,max(min((u-v).length for v in B) for u in A))
        assert worst<.00002,(k,label,worst)
        result[label]=dict(position=list(p),vertices=len(a),max_delta_mm=worst*1000)
    return result

def build(stage,camera,save,render,grades=(1,2)):
    for grade in grades:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        matcache.clear()
        sc=stage(None)
        sc['model']='metal_refinery_with_bays'
        sc['core_grade']=grade
        sc['footprint_m']=[120,120]
        sc['tech_level']=4 if grade==1 else 5
        cut_ground(sc,40,-30,-1)
        src='metals' if grade==1 else 'metals_g2'
        core=append(sc,OUT.parents[1]/src/(src+'.blend'),'Metal Refinery G%d'%grade,Matrix.Identity(4))
        fit_casting(sc,core,grade)
        connections={}
        bays={}
        for name,slot in SLOTS.items():
            s=-1 if slot.startswith('west') else 1
            y=30 if slot.endswith('north') else -30
            T=Matrix.Translation((40*s,y,0))@Matrix.Diagonal((-s,1,1,1))
            source=OUT.with_name('attachments-g%d'%grade)
            bays[name]=append(sc,source/(name+'.blend'),name.replace('_',' ').title()+' G%d'%grade,T)
            connections[name]=verify(core,bays[name],name)
        sc['verified_mouths']=json.dumps(connections)
        label='attached' if grade==1 else 'attached_g2'
        (OUT/(label+'.json')).write_text(json.dumps(connections,indent=2)+'\n')
        print('Verified G%d all 22 port profiles at 4 orientations'%grade,flush=True)
        camera(sc,'beds'+str(grade),(10,5,4.8),(1,-.33,.73),42,(1580,1040))
        if grade==1:
            camera(sc,'hearths',(0,-30,17),(.048,-1,.48),133,(2220,1360))
            camera(sc,'overhead',(0,0,0),(0,-.001,1),126,(2100,2100))
            camera(sc,'reverse',(0,1,6),(-.45,1,.907),170,(2120,1770))
            camera(sc,'channel',(26,-30,1),(.27,-1,.52),25,(1850,1060))
        camera(sc,label,(0,0,6),(.44,-1,1.033),169,(2440,2040))
        camera(sc,'casting'+str(grade),(0,-7,6),(.11,-1,2.34),79,(1510,1480))
        camera(sc,'return'+str(grade),(10,4,5),(1,-.48,.84),43,(1570,1080))
        camera(sc,'transfer'+str(grade),(7,19,2.5),(.58,-.61,.89),30,(1590,1060))
        camera(sc,'dock'+str(grade),(-7.98 if grade==1 else 0,54,3),(.28,1,.52),24,(1590,1060))
        camera(sc,'front_bays'+str(grade),(0,-30,8),(.054,-1,1.62),132,(2280,1250))
        camera(sc,'west_melt'+str(grade),(-33,-33,6),(.37,-1,1.87),60,(1536,1480))
        camera(sc,'east_melt'+str(grade),(33,-30,7),(-.23,-1,1.87),62,(1536,1480))
        if grade==2:
            camera(sc,'rear_bays2',(0,30,7),(.043,-1,1.81),132,(2280,1300))
        sc.camera=sc.objects[label]
        save(OUT/(label+'.blend'))
        sc.cycles.samples=4
        if 'north' in sys.argv:
            render(sc,['rear_bays2',label] if grade==2 else [label,'overhead','reverse'])
            continue
        if 'flow' in sys.argv:
            render(sc,[k+str(grade) for k in ('front_bays','west_melt','east_melt')]+[label])
            if grade==1:render(sc,['hearths','overhead','channel','reverse'])
            continue
        if 'layout-only' not in sys.argv:
            for group in bays.values():
                for ob in group.values():ob.hide_render=True
            render(sc,['transfer'+str(grade),'dock'+str(grade)])
            for group in bays.values():
                for ob in group.values():ob.hide_render=False
        if 'delivery-only' in sys.argv:continue
        if 'review' in sys.argv:
            render(sc,[label,'casting'+str(grade)])
            if grade==1:render(sc,['overhead','reverse','channel'])
            continue
        if 'layout-only' in sys.argv:
            sc.cycles.samples=4
            render(sc,[label]+(['overhead','reverse','channel'] if grade==1 else []))
            continue
        sc.cycles.samples=4
        render(sc,['casting'+str(grade),'return'+str(grade)])
        for group in bays.values():
            for ob in group.values():ob.hide_render=True
        render(sc,['beds'+str(grade)])
        if 'source-only' in sys.argv:continue
        for group in bays.values():
            for ob in group.values():ob.hide_render=False
        render(sc,[label])
        if grade==1:
            sc.cycles.samples=4
            render(sc,['channel','overhead','reverse'])
            # Cutaway for reviewing the joints only. Keep the saved assembly complete.
            for group in [core,bays['steelmaking']]:
                for key,ob in group.items():
                    if ob.type!='MESH':continue
                    if key.startswith(('Service flange','Gravity feed','Receiving ladle','Molten stream','Rail well','Molten channel','Paving /','Expansion joint')):continue
                    if key=='Transfer station / east_south':
                        import bmesh
                        mesh=bmesh.new();mesh.from_mesh(ob.data)
                        bmesh.ops.delete(mesh,geom=[v for v in mesh.verts if v.co.z>3.45],context='VERTS')
                        mesh.to_mesh(ob.data);mesh.free()
                    else:ob.hide_render=True
            camera(sc,'joint',(25.09,-30,1.22),(.179,-1,.978),23.1,(1850,1060))
            render(sc,['joint'])
