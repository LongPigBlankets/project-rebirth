"""Open the saved studies without mutating them. Run with blender -b --python-exit-code 1 --python tools/blender/industrial_cores/large/check.py"""
from pathlib import Path
import json,sys
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'production_pass'))
from verify import check_windows,ROOT
sys.path.insert(0,str(HERE))
from core_limits import validate_height

def validate_dispatch(sc,data):
    info=json.loads(sc['dispatch'])
    assert info==data['dispatch'] and set(info)=={'pickup','lorry','belt_out','pipe_out'}
    for key,item in info.items():
        marker=sc.objects['Dispatch_'+key]
        assert (marker.location-Vector(item['point'])).length<.001
        assert marker['direction']=='+Y' and marker['kind']=='out' and marker['mode']==item['mode']
    for key,bed in [('pickup',.835),('lorry',1.492)]:
        x,y,z=info[key]['point']
        mesh=sc.objects['Dispatch / '+key+' platform'].data
        assert abs(z-.109-bed)<1e-5 and abs(info[key]['bed_m']-bed)<1e-5
        assert any(abs(v.co.z-z)<.001 and abs(v.co.y-57.63)<.001 for v in mesh.vertices)
        assert any(abs(v.co.y-y)<.001 for v in mesh.vertices)
    for key,assembly,point in [('belt_out','belt out',(-1,60,.8)),('pipe_out','pipe out',(5,60,.65))]:
        assert (Vector(info[key]['point'])-Vector(point)).length<.001
        mesh=sc.objects['Dispatch / '+assembly].data
        edge=[v.co for v in mesh.vertices if v.co.y>59.998]
        assert edge and abs((max(p.x for p in edge)+min(p.x for p in edge))*.5-point[0])<.001
        z=max(p.z for p in edge) if key=='belt_out' else (max(p.z for p in edge)+min(p.z for p in edge))*.5
        assert abs(z-point[2])<.001
    # Compare actual slopes of the two long folded roofs on each half.
    length=36 if sc['model']=='polymer_g2' else 24
    mesh=sc.objects['Dispatch hall / roof, vent curbs and drainage'].data
    for side in [-1,1]:
        for a,b in [(0,2.195),(1.93,11.165)]:
            panels=[f for f in mesh.polygons if f.normal.z>.9 and
                    abs((f.center.x+4.965)*side-(a+b)*.5)<.05 and f.area>(b-a)*.85]
            assert len(panels)==length and all(abs(side*f.normal.x/f.normal.z-3.44/10.805)<.001 for f in panels)
    print('Verified north loading platforms, belt and pipe outlets and matching roof slopes')

def measure(key):
    out=ROOT/'art_source/industrial_cores/large'/key
    data=json.loads((out/'checks.json').read_text())
    bpy.ops.wm.open_mainfile(filepath=str(out/(key+'.blend')))
    sc=bpy.context.scene
    bpy.context.view_layer.update()
    assert list(sc['footprint_m'])==[40,120] and sc['attachment_limit_m']==40
    assert list(sc['station_m'])==[4,6]
    assert list(sc['site']) and json.loads(sc['site'])==data['ports']
    objects=[o for o in sc.objects if o.type=='MESH' and o.name!='Ground']
    assert len(objects)==data['assemblies']
    points=[o.matrix_world@Vector(v) for o in objects for v in o.bound_box]
    dims=[[round(min(p[j] for p in points),4),round(max(p[j] for p in points),4)] for j in range(3)]
    assert dims==data['bounds'] and dims[:2]==[[-20,20],[-60,60]] and dims[2][0]==0
    validate_height(key,objects)
    for edge in ['west','east']:
        for end in ['north','south']:
            label=edge+'_'+end
            o=sc.objects['Transfer station / '+label]
            assert abs(o.dimensions.x-4)<.001 and abs(o.dimensions.y-6)<.001
            x=20 if edge=='east' else -20
            y=30 if end=='north' else -30
            assert (sc.objects['Station_'+label].location-Vector((x,y,1.52))).length<.001
            if key=='manufacturing':
                lips=[v.co for v in o.data.vertices if abs(v.co.x-x)<.001 and abs(v.co.z-1.52)<.001]
                assert len(lips)==2 and (sum(lips,Vector())/2-Vector((x,y,1.52))).length<.001
                continue
            for i in [-2,-1,0,1,2]:
                center=Vector((x,y+i*1.057,1.52))
                face=[v.co for v in o.data.vertices if abs(v.co.x-x)<.0001 and (v.co-center).length<.31]
                if key in ('metals','metals_g2') and label=='east_south' and i==0:
                    assert not face
                    outlet=sc.objects['Molten channel / station']
                    mouth=[v.co for v in outlet.data.vertices if abs(v.co.x-x)<.001 and abs(v.co.z-1.52)<.001]
                    assert len(mouth)==2 and (sum(mouth,Vector())/2-center).length<.001
                    continue
                assert len(face)==24 and (sum(face,Vector())/24-center).length<.0001
    def group(stem):return [o for o in objects if o.name.startswith(stem)]
    if key in ('power','power_g2'):
        upgraded=key=='power_g2'
        count_trains=2 if upgraded else 4
        assert sc['tech_level']==data['tech_level']==(5 if upgraded else 3)
        assert not any(group(name) for name in ('Dispatch','Pickup','Lorry','Dock'))
        assert len(group('Exhaust chimney '))==len(group('Water storage '))==2
        assert len(group('Alternator '))==len(group('Power shaft '))==count_trains
        assert len(group('Grid transformer '))==(3 if upgraded else 2)
        for label in ('HP turbine','LP turbine'):
            units=group(label+' ')
            assert len(units)==count_trains
            # Probe from above each casing so a future roof cannot obscure a train.
            for ob in units:
                # Use the shaft centre, excluding the adjacent lube skid from the probe.
                if upgraded:
                    x=float(ob.name.split()[-1])
                    y=-46.5 if label=='HP turbine' else -33.4
                else:
                    x,y=map(float,ob.name.split()[-2:])
                    y-=8.75 if label=='HP turbine' else 4.53
                origin=Vector((x,y,60))
                hit,pt,*_=ob.ray_cast(origin,Vector((0,0,-1)))
                assert hit,ob.name
                for other in objects:
                    if other==ob:continue
                    inv=other.matrix_world.inverted()
                    blocked=other.ray_cast(inv@origin,Vector((0,0,-1)),distance=59.999-pt.z)[0]
                    assert not blocked,(ob.name,other.name)
        ports=json.loads(sc['terminals'])
        assert ports==data['terminals']
        expected={'electricity_out':20.5,'exhaust_out':3.2,'hot_water_out':1.05,
                  'coolant_in':.65,'water_in':.65,'gas_in':.45}
        assert set(ports)==set(expected)
        for name,p in ports.items():
            x,v=p['offset']
            north=name not in ('water_in','gas_in')
            assert p['direction']==('north' if north else 'south')
            assert p['kind']==('out' if name.endswith('_out') else 'in')
            assert p['height']==expected[name] and v==(0 if north else 59)
            target=Vector((x*2-19,60 if north else -60,p['height']))
            assert (sc.objects['Port_'+name].location-target).length<.001
            edge=[v.co for v in sc.objects['Terminal / '+name].data.vertices if abs(v.co.y-target.y)<.0001]
            assert len(edge)==28 and (sum(edge,Vector())/len(edge)-target).length<.001,name
        if upgraded:
            assert sc['grade']==2 and data['panes']==438
            assert len(group('Control floor '))==4 and len(group('Air cooler rotor '))==4
            assert len(group('Annular combustor '))==2
            assert all(abs(max(p.co.z for p in ob.data.vertices)-66)<.001 for ob in group('Exhaust chimney '))
            assert {tuple(round(n,3) for n in o.location) for o in group('Power shaft ')}=={(-9,-24.916,6.28),(2,-24.916,6.28)}
            from check_turbine_block import OUT,tree,ring
            from mathutils import Matrix
            # Inspect the existing application-specific exhaust routes without adding them to the core.
            def parts(path,prefix):
                with bpy.data.libraries.load(str(path),link=True) as (src,dst):
                    dst.objects=[name for name in src.objects if name.startswith(prefix)]
                return dst.objects
            block=parts(OUT/'gas_turbine_block.blend',('Block / utility station','Block / exhaust outlet'))
            routes=parts(OUT/'returns.blend','Return')+parts(OUT.parent/'extensions/upper_ducts.blend','Upper')
            diverted=parts(OUT.parent/'extensions/diverted_ducts.blend',('Low','High'))
            assert len(routes)==8 and len(diverted)==4 and len(block)==2
            host={o.name:tree(o) for o in objects}
            collector=parts(OUT.parent/'extensions/stack_generator.blend','Rear collector')
            assert len(collector)==1 and host['North turbine discharge'].overlap(tree(collector[0]))
            assert host['North turbine discharge'].overlap(host['Rear stack inlet'])
            for obj in routes+diverted:
                mesh=tree(obj)
                bay=obj.name[-2:]
                sign=-1 if bay[0]=='W' else 1
                y=30 if bay[1]=='N' else -30
                touches={name for name,geo in host.items() if geo.overlap(mesh)}
                suffix='1.3' if y>0 else '-34.2'
                expected=set() if obj in diverted else {'Exhaust chimney '+suffix}
                if sign<0 and obj.name.startswith('Return'): expected.add('Return bearing '+suffix)
                assert touches==expected,(obj.name,touches)
                if not obj.name.startswith('Return'):continue
                station='Transfer station / '+('east' if sign>0 else 'west')+('_north' if y>0 else '_south')
                transform=Matrix.Translation(Vector((40*sign,y,0)))@Matrix.Rotation(0 if sign>0 else 3.141592653589793,4,'Z')
                for i in range(-2,4):
                    flue=i==3
                    c=Vector((20*sign,y if flue else y+i*1.057,11.04 if flue else 1.52))
                    r,count=(1.499,48) if flue else (.296,24)
                    face=ring(obj if flue else sc.objects[station],Matrix.Identity(4),c,r,count,sign)
                    part=next(o for o in block if o.name==('Block / exhaust outlet' if flue else 'Block / utility station'))
                    # ring() reads the local face normal before the west half-turn.
                    partner=ring(part,transform,c,r,count,-1)
                    assert max(min((u-v).length for v in partner) for u in face)<.0001
            for key1,key2 in [('Machine bed 2','Exhaust chimney -34.2'),('Return bearing 1.3','North turbine discharge'),
                              ('Machine bed 2','North turbine discharge'),('Air filter house -9','Fuel conditioning skid')]:
                assert not host[key1].overlap(host[key2]),(key1,key2)
            banks=group('Grid transformer ')
            assert len({ob.data for ob in banks})==1
            assert len(group('Transformer fan banks '))==3
            steel='H pylon / steel and footings'
            truss=sc.objects[steel]
            assert abs(max(p.co.z for p in truss.data.vertices)-48)<.001
            assert abs(truss.dimensions.x-32)<.3
            for ob in banks:
                assert ob['source_asset']=='assets/buildings/reviewed/transformer_g2.glb'
                assert abs(ob.dimensions.x-8)<.001 and abs(ob.dimensions.y-8)<.001
                for contact in ['Grid takeoff','Transformer feeds','Transformer fan banks '+ob.name.split()[-1]]:
                    assert host[ob.name].overlap(host[contact]),(ob.name,contact)
                for other in [steel,'Bus gantry','Buried cable trays','District return skid']:
                    assert not host[ob.name].overlap(host[other]),(ob.name,other)
            for i in range(1,4):
                drop=host['Six conductor bundle / phase %d'%i]
                string=host['V insulators / phase %d'%i]
                assert string.overlap(host[steel]) and string.overlap(drop),i
                assert drop.overlap(host['Grid takeoff']) and not drop.overlap(host[steel]),i
                assert bool(drop.overlap(host['Terminal / electricity_out']))==(i==2),i
            print('Verified 48 m tower, three 800 kV transformer connections and centre cable socket')
            print('Verified 24 matching attachment faces, 12 duct paths, three transformer banks and four control floors')
        print('Verified exposed turbine sections, alternators, two stacks and six utility terminals')
    if key=='manufacturing':
        from mathutils.bvhtree import BVHTree
        assert sc['tech_level']==3 and data['panes']==1154
        assert len(group('Lathe / bed '))==2 and len(group('Vertical mill '))==6
        assert len(group('Pedestal crane /'))==2 and len(group('Test benches /'))==2
        from math import atan, degrees
        # Measure roof faces directly, including both sides of each raised strip.
        slopes=[]
        for sign in (-1,1):
            mesh=sc.objects['High bay roof / %d'%sign].data
            for side in (-1,1):
                for run in (9.717,1.51):
                    faces=[p for p in mesh.polygons if p.normal.z>.9 and
                           abs(p.center.x-sign*9.88-side*run/2)<.04 and p.area>run*19]
                    assert len(faces)==1
                    n=faces[0].normal
                    slopes.append(degrees(atan(side*n.x/n.z)))
        assert all(abs(angle-18.9858111)<.001 for angle in slopes),slopes
        frame=sc.objects['Machining hall / open roof frame']
        assert not frame.hide_render and not frame.hide_get()
        crane=group('Travelling bridge ')+group('Operator cab ')+group('Crab and twin drums ')
        assert len(crane)==3
        # Measure the underside over the actual runway, excluding wall corbels at the receiver.
        underside=min(v.co.z for v in frame.data.vertices if v.co.y<-12 and v.co.y>-54)
        clearance=underside-max((o.matrix_world@v.co).z for o in crane for v in o.data.vertices)
        assert clearance>.6,clearance
        for s in (-1,1):
            wall=sc.objects['Perimeter / %d'%s]
            tops=[v.co.z for v in wall.data.vertices if v.co.y<-56]
            assert abs(max(tops)-16.877)<.001
        # Vertical samples above the crane between every longitudinal tie
        # and in all nine truss bays must pass through open air.
        for y in range(-54,14,8):
            for x in (-17.7,-10.4,-3.2,1.75,12.28,17.7):
                for obj in objects:
                    inv=obj.matrix_world.inverted()
                    assert not obj.ray_cast(inv@Vector((x,y,24)),inv.to_3x3()@Vector((0,0,-1)),distance=8)[0],(obj.name,x,y)
        print('Rear roof pitches', [round(s,4) for s in slopes], 'Crane clearance',round(clearance,3),'m. 54 open roof probes passed.')
        assert sc.camera.name=='front'
        def tree(obj):
            mesh=obj.data
            return BVHTree.FromPolygons([obj.matrix_world@v.co for v in mesh.vertices],
                                         [f.vertices[:] for f in mesh.polygons])
        def separate(a,b):
            hits=tree(a).overlap(tree(b))
            assert not hits,(a.name,b.name,len(hits),[(a.data.polygons[i].center[:],b.data.polygons[j].center[:]) for i,j in hits[:2]])
        for i in ('0','1'):
            bed=sc.objects['Lathe / bed '+i]
            spindle=sc.objects['Lathe / spindle and turning '+i]
            separate(bed,spindle)
        for ob in group('Perimeter /'):
            separate(ob,sc.objects['Tool stores'])
        for ob in group('Perimeter /')+[frame]:
            separate(ob,sc.objects['Stock racks'])
        for ob in crane:separate(frame,ob)
        from manufacturing_checks import validate_imports
        validate_imports(sc,data,objects,frame,crane,separate)
        drains=group('Drainage /')
        assert len(drains)==9 and len(group('Drainage / monitor'))==4
        for channel in drains:
            # One sloping sole in each open channel, with fall towards the outlet.
            floors=[p for p in channel.data.polygons if p.normal.z>.9999 and p.area>1.7
                    and .00295<max(abs(p.normal.x),abs(p.normal.y))<.0032]
            assert len(floors)==1,channel.name
        print('Verified nine open gutters with falls to outlets')
        for side,h in (('lorry',1.601),('pickup',.944)):
            dock=sc.objects['Dispatch / '+side].data
            assert any(abs(v.co.y-51.04)<.001 and abs(v.co.z-h)<.001 for v in dock.vertices)
            ramps=[p for p in dock.polygons if p.normal.z>.98 and p.area>16 and abs(p.center.y-43.5)<.01]
            assert len(ramps)==1 and abs(ramps[0].normal.y/ramps[0].normal.z+(h-1.03)/5)<.001
        print('Verified machining clearances, side roller paths, intake, and dock slopes')
    if key in ('polymer','polymer_g2'):
        validate_dispatch(sc,data)
        if key=='polymer_g2':
            assert sc['grade']==2 and sc['tech_level']==data['tech_level']==6
            original=json.loads((out.parent/'polymer/checks.json').read_text())
            assert data['dispatch']==original['dispatch'] and data['ports']==original['ports']
            fans=group('Air cooler rotor ')
            assert len(fans)==6 and all(2.07<o.dimensions.x<2.15 for o in fans)
            assert all(max(abs(o.bound_box[0][a]+o.bound_box[6][a]) for a in (0,1))<.001 for o in fans)
            assert len(group('Resin conditioning'))==1
            hall=sc.objects['Dispatch hall / roof, vent curbs and drainage']
            assert 36.4 < hall.dimensions.y < 37
            assert sorted(round((min(p[1] for p in ob.bound_box)+max(p[1] for p in ob.bound_box))*.5,3)
                          for ob in group('Loop assembly'))==[-7,-7,6,6]
            assert len(group('Extruder '))==len(group('Packing line '))==2
            assert len(group('Pellet bin '))==2
            # Trace through the actual glass to the barrel, bagger and pallet of each line.
            glass=sc.objects['Window glass']
            nodes=glass.data.materials['clear'].node_tree.nodes
            assert any(n.type=='BSDF_TRANSPARENT' for n in nodes)
            assert any(n.type=='MIX_SHADER' and n.inputs[0].default_value<.1 for n in nodes)
            deps=bpy.context.evaluated_depsgraph_get()
            for i,y in enumerate((37.275,49.275)):
                for dy,h,kind in ((0,10.01,'Extruder '),(3.25,4.17,'Packing line '),
                                  (-3.53,1.37,'Packing line ')):
                    d=Vector((-1,0,0))
                    hit,point,_,_,obj,_=sc.ray_cast(deps,(16.4,y+dy,h),d,distance=12)
                    assert hit and obj==glass,(i,h,obj)
                    hit,_,_,_,obj,_=sc.ray_cast(deps,point+d*.025,d,distance=4)
                    assert hit and obj.name==kind+str(i),(i,h,obj)
            print('Verified view through the glass to both extruders, baggers and stacks, plus G1 dispatch parity')
        tanks=[o for o in group('Tank ') if o.name.split()[1][0] in '+-' and min(v[1] for v in o.bound_box)<0]
        assert len(tanks)==(9 if key=='polymer_g2' else 12) and len(group('Loop assembly'))==4
        if key=='polymer_g2':
            lid=bpy.data.materials['polishedLid'].node_tree.nodes.get('Principled BSDF')
            assert lid.inputs['Metallic'].default_value>.9 and lid.inputs['Roughness'].default_value<.25
            for y,h in ((-48,11.9),(-36,17.9),(-21,23.9)):
                for x in (-11.35,0,11.35):
                    tank=sc.objects['Tank %+.2f %+.1f'%(x,y)].evaluated_get(deps)
                    hit,point,_,face=tank.ray_cast((x+2,y+.37,30),(0,0,-1))
                    assert hit and tank.data.materials[tank.data.polygons[face].material_index].name=='polishedLid'
                    assert h+.9<point.z<h+1.1
            # The middle rank sits closest to the two fixed front stations.
            # The expanded wall now reaches past both rear stations.
            from check_turbine_block import tree as world_tree
            envelope=world_tree(sc.objects['Dispatch hall / envelope'])
            glass_tree=world_tree(glass)
            for side,edge in ((-1,'west'),(1,'east')):
                station=world_tree(sc.objects['Transfer station / '+edge+'_south'])
                for prefix in ('Tank ', 'Tank access '):
                    near=sc.objects[prefix+'%+.2f -36.0'%(side*11.35)]
                    assert not station.overlap(world_tree(near)),near.name
                station=world_tree(sc.objects['Transfer station / '+edge+'_north'])
                hits=station.overlap(envelope)
                assert not hits and not station.overlap(glass_tree),(edge,len(hits),[
                    tuple(round(d,4) for d in sc.objects['Dispatch hall / envelope'].data.polygons[j].center)
                    for j in sorted(set(j for _,j in hits))[:12]])
            print('Verified nine polished lids, six compact fans, loop positions, 36 m hall and station clearances')
        from mathutils.bvhtree import BVHTree
        deps=bpy.context.evaluated_depsgraph_get()
        portals=group('Pump portal ')
        assert len(portals)==4 and ('portal' if key=='polymer' else 'reactors') in sc.objects
        for portal in portals:
            circulation=sc.objects[portal.name.replace('Pump portal ','Circulation ')]
            def tree(ob):
                assert ob.matrix_world.is_identity
                return BVHTree.FromObject(ob,deps)
            hits=tree(portal).overlap(tree(circulation))
            assert not hits,(portal.name,len(hits))
        print('Verified four pump portals clear of circulation assemblies')
        for o in tanks:
            # The top of the wider foundation and base of the shell share Z.
            caps=[f for f in o.data.polygons if len(f.vertices)==64 and abs(f.center.z-.65)<.001]
            assert len(caps)==2 and (caps[0].center-caps[1].center).length<.001
            for cap,radius in zip(sorted(caps,key=lambda f:f.area),[5.12,5.362]):
                assert all(abs((o.data.vertices[i].co-cap.center).length-radius)<.001 for i in cap.vertices)
    if key=='refinery_g2':
        assert sc['grade']==2 and sc['tech_level']==data['tech_level']==6
        for label,n in [('Chimney ',2),('Flue filters ',2),('Reflux control ',2),
                        ('Compressor train ',3),('Exchanger ',6),('Process filters ',6)]:
            assert len(group(label))==n,label
        for stack in group('Chimney '):
            assert abs(max(v.co.z for v in stack.data.vertices)-60)<.001
        from mathutils.bvhtree import BVHTree
        deps=bpy.context.evaluated_depsgraph_get()
        tanks=group('Front process tank ')
        assert len(tanks)==2
        # Check the cylindrical wall itself. Galleries and pipe bundles are wider.
        clear=group('LPG sphere')+group('Crude transfer')+group('Transfer station / ')+group('Process control / ')+group('Transfer pump ')
        obstacles={o.name:BVHTree.FromObject(o,deps) for o in clear}
        for s in (-1,1):
            tank=sc.objects['Front process tank %g'%(s*8.38)]
            assert abs(max(v.co.z for v in tank.data.vertices)-72)<.001
            caps=[f for f in tank.data.polygons if len(f.vertices)==96 and abs(f.center.z-69)<.001]
            assert len(caps)==2
            center=Vector((s*8.38,-36.18,69))
            assert all(abs((tank.data.vertices[i].co-center).length-6)<.001 for cap in caps for i in cap.vertices)
            mesh=BVHTree.FromObject(tank,deps)
            for name,obstacle in obstacles.items():
                assert not mesh.overlap(obstacle),(tank.name,name)
        assert not BVHTree.FromObject(tanks[0],deps).overlap(BVHTree.FromObject(tanks[1],deps))
        print('Verified two front tanks 12 m across and 72 m tall, two 60 m stacks and clear inlet equipment')
        for filters in group('Process filters '):
            # Three dished filter bodies per floor. Dish rims coincide with the upper and lower shell caps.
            caps=[f for f in filters.data.polygons if len(f.vertices)==56 and abs(f.area-3.391)<.005]
            seams={tuple(round(c,3) for c in f.center) for f in caps}
            assert len(seams)==6 and len({p[:2] for p in seams})==3,(filters.name,seams)
        print('Verified two fired trains, three compressors and 18 filter vessels')
    if key in ('refinery','refinery_g2'):
        assert len(group('Transfer pump '))==8 and len(group('Naphtha and reflux drums '))==4
        assert len(group('Furnace '))==2 and len(group('Distillation column '))==5
        assert len(group('Tower walkways '))==2 and len(group('Tower overhead '))==2
        assert len(group('LPG sphere'))==6 and len(group('Air cooler rotor'))==27
        for s in [-1,1]:
            tower=sc.objects['Distillation column %g %g'%(s*8.38,-11.85)]
            # Measure the upper shell course, excluding the raised seams on the dome.
            caps=[f for f in tower.data.polygons if len(f.vertices)>=64 and abs(f.center.z-49.114)<.001]
            assert len(caps)==2  # shell top and dished head base
            center=Vector((s*8.38,-11.85,49.114))
            assert all(abs((tower.data.vertices[i].co-center).length-6)<.001 for cap in caps for i in cap.vertices)
    if key=='cracker_g2':
        assert sc['grade']==2 and sc['tech_level']==data['tech_level']==6
        for label,n in [('Furnace ',4),('Convection and catalyst ',4),('Chimney ',4),
                        ('Transfer exchanger ',4),('Turbo compressor ',2),('Front stair ',4),
                        ('Air cooler bridge ',2),('Coalescer ',6),('Cold box headers ',2),
                        ('Column galleries ',4),('Separation column ',4),('Overhead return ',4)]:
            assert len(group(label))==n,(label,len(group(label)))
        for bank in group('Convection and catalyst '):
            mesh=bank.data
            for finish in ('heaterAlloy','ventSteel','stainless'):
                assert mesh.materials[finish]['industrial_family']==6
            # Four broad corner facets between the flat faces of the tapered hood.
            steel=mesh.materials.find('stainless')
            corners=[f for f in mesh.polygons if f.material_index==steel and f.area>1
                     and 26<f.center.z<27 and min(abs(f.normal.x),abs(f.normal.y))>.42]
            assert len(corners)==4,(bank.name,len(corners))
        for stack in group('Chimney '):
            assert abs(max(v.co.z for v in stack.data.vertices)-58)<.001
        rotors=group('Air cooler rotor ')
        assert len(rotors)==24 and all(abs(o.location.z-10.698)<.001 for o in rotors)
        for side in (-1,1):
            bank=[o.location for o in rotors if o.location.x*side>0]
            assert len({p.x for p in bank})==4 and len({p.y for p in bank})==3
            assert len({(p.x,p.y) for p in bank})==12
        # Measure individual upper shell courses independently of the gallery rails.
        for x,y,h in [(-9.26,16.8,38.34),(3.49,16.8,33.17),(-9.26,34.4,48.49),(3.49,34.4,54.82)]:
            column=sc.objects['Separation column %g %g'%(x,y)]
            center=Vector((x,y,h))
            caps=[f for f in column.data.polygons if len(f.vertices)==80 and abs(f.center.z-h)<.001]
            assert len(caps)==2,(column.name,len(caps))
            assert all(abs((column.data.vertices[i].co-center).length-4.62)<.001 for f in caps for i in f.vertices)
        from mathutils.bvhtree import BVHTree
        deps=bpy.context.evaluated_depsgraph_get()
        def clearance(parts,others):
            obstacles={o.name:BVHTree.FromObject(o,deps) for o in others}
            for part in parts:
                tree=BVHTree.FromObject(part,deps)
                for name,obstacle in obstacles.items():
                    if part.name!=name:
                        assert not tree.overlap(obstacle),(part.name,name)
        boxes=[o for o in group('Cold box ') if not o.name.startswith('Cold box headers ')]
        assert len(boxes)==2
        clearance(group('Transfer station / '),boxes+group('Side distribution ')+group('Gas filter rack')+
                  group('Coalescer ')+group('Dryer beds')+group('Transfer exchanger '))
        clearance(group('Front stair '),group('Transfer exchanger ')+group('Compression cross headers'))
        clearance(group('Separation column '),boxes+group('Separation column ')+group('Control hall / '))
        clearance(group('Column galleries '),boxes+group('Column galleries ')+group('Control hall / '))
        dispatch=json.loads(sc['dispatch'])
        assert dispatch==data['dispatch'] and len(dispatch)==5
        receivers=group('Rear receiver ')
        assert len(receivers)==4 and len(group('Solids feeder'))==1
        bank=receivers+group('Solids feeder')
        clearance(bank,bank+group('Control hall / ')+group('Services / ')+group('Column galleries '))
        rack=BVHTree.FromObject(sc.objects['Receiver pipe rack'],deps)
        for i,x in enumerate((-15,-11,-7,-3,-1),1):
            bulk=i==5
            name='pipe_out_bulk' if bulk else 'pipe_out_%d'%i
            item=dispatch[name]
            center=Vector((x,60,.65))
            marker=sc.objects['Dispatch_'+name]
            assert (marker.location-center).length<.0001 and (Vector(item['point'])-center).length<.0001
            assert marker['direction']=='+Y' and marker['kind']=='out'
            assert marker['mode']==item['mode']==('bulk' if bulk else 'fluid')
            assert item['source']==('Solids feeder' if bulk else 'Rear receiver %d'%i)
            part=sc.objects[item['source']]
            edge=[v.co for v in part.data.vertices if abs(v.co.y-60)<.0001]
            # Both the gasket and bore end in open concentric rings on the boundary.
            assert len(edge)==80 and (sum(edge,Vector())/80-center).length<.0001
            radius=.235 if bulk else .185
            for r in (radius,radius+.104):
                assert sum(abs((p-center).length-r)<.0001 for p in edge)==40
            if not bulk:
                assert rack.overlap(BVHTree.FromObject(part,deps))
                caps=[f for f in part.data.polygons if len(f.vertices)==48]
                for y in (44.785,55.215):
                    axis=Vector((x,y,2.622))
                    assert any((f.center-axis).length<.001 and
                               all(abs((part.data.vertices[v].co-axis).length-1.534)<.001 for v in f.vertices)
                               for f in caps),(name,y)
        print('Verified four horizontal receivers and a separate solids feeder with five open rear pipe flanges')
        print('Verified 4 fired trains, 24 independent fan pivots, 4 × 9.24 m columns and transfer clearances')
    if key=='cracker':
        assert len(group('Air cooler rotor '))==16 and len(group('Feed treatment '))==3
        assert len(group('Distillation column '))==6 and len(group('Treatment receiver '))==3
        assert len(group('Column galleries '))==6 and len(group('Tower overhead '))==6
        assert len(group('Front stair '))==4 and len(group('Side distribution '))==2
        assert len(group('Furnace '))==4 and len(group('Turbo compressor'))==3
    if key in ('chemical','chemical_g2'):
        upgraded=key=='chemical_g2'
        assert len(group('Storey '))>=8 and len(group('Ground entries '))==4
        assert len(group('Vent extraction and wash column'))==3
        assert len(group('Slurry pump'))==3 and len(group('Air cooler rotor'))==8
        if upgraded:
            from check_turbine_block import tree
            assert sc['grade']==2 and sc['tech_level']==data['tech_level']==6
            assert len(group('Dosing skid '))==len(group('Plate shifter '))==3
            assert len(group('Rolled shell '))==len(group('Cooling plenum '))==2
            for sign,side in [(-1,'west'),(1,'east')]:
                shell=sc.objects['Rolled shell %d'%sign]
                assert (shell.dimensions-Vector((14,14,14.6))).length<.001
                assert abs(max(v[2] for v in shell.bound_box)-15.2)<.001
                assert not tree(sc.objects['Tank ladder %d'%sign]).overlap(tree(sc.objects['Tank feed %d'%sign]))
                skin=tree(shell)
                for name in ['Services / '+side,'Transfer station / '+side+'_north','Glazed control gallery']:
                    assert not skin.overlap(tree(sc.objects[name])),name
                assert skin.overlap(tree(sc.objects['Tank feed %d'%sign]))
                assert skin.overlap(tree(sc.objects['Tank crossover']))
            print('Verified twin 14 m diameter, 14.6 m high tanks, crossover, feed contact and outer service clearance')
        else:
            assert len(group('Terrace 2 / transformers'))==1
        for level in range(3 if upgraded else 1,5):
            roof=sc.objects['Terrace %d / deck and rainwater'%level]
            assert abs(min(v[1] for v in roof.bound_box)-(6.337+(level-1)*12.7125))<.55
            assert any(abs(v.co.z-(.165+level*5.2+.054))<.002 for v in roof.data.vertices)
            if level==3 or (level==4 and not upgraded):assert len(group('Terrace %d / office ventilation'%level))==1
        # The pipes must pass into a solid part of the ground wall. Check
        # the three tube ends at each bank, and the entire high rack drop.
        for x in [-11,11]:
            front=31.762 if upgraded else 6.337
            if not upgraded:
                drop=sc.objects['Rack drops %g'%x]
                assert max(v[1] for v in drop.bound_box)<front
            for end,plane,sign in [('front',front,-1),('rear',57.187,1)]:
                joint=sc.objects['Ground entries %s %g'%(end,x)]
                assert max(v[2] for v in joint.bound_box)<3.5
                for i,z in enumerate([1.23,1.981,2.712]):
                    u=x+(i-1)*.81
                    pos=Vector((u,plane-sign*.447,z))
                    rim=[v.co for v in joint.data.vertices if abs(v.co.y-pos.y)<.001 and (v.co-pos).length<.139]
                    assert len(rim)>=8 and (sum(rim,Vector())/len(rim)-pos).length<.001
                    skin=sc.objects['Storey 1 / skin']
                    ok,pt,_,_=skin.ray_cast((u,plane+sign*.52,z),(0,-sign,0),distance=.94)
                    assert ok and abs(pt.y-plane)<.035
        print('Verified four storeys and twelve ground-floor pipe penetrations')

        assert len(group('Batch line '))==15 and len(group('Filter press '))==3
    if key=='metals_g2':
        from mathutils.bvhtree import BVHTree
        assert sc['tech_level']==data['tech_level']==5 and sc['grade']==2
        assert sc['molten_out']==data['molten_out']=='east_south'
        for name,count in [('Travelling bridge ',3),('Operator cab ',3),('Cell bank ',6),
                ('Charge silo ',2),('Clean stack ',3),('EAF / graphite ',6),
                ('EAF / regulator ',6),('EAF / water cooled shell ',2),('EAF / tap ',2)]:
            assert len(group(name))==count,name
        dispatch=json.loads(sc['dispatch'])
        assert dispatch==data['dispatch'] and set(dispatch)=={'pickup','lorry'}
        assert not any(o.name.endswith('_near') for o in objects)
        trolley=sc.objects['Dispatch / lifting gear']
        rig=sc.objects['Dispatch / spreader']
        assert trolley.data.shape_keys.key_blocks['Pay out rope'].value==0.
        evaluated=trolley.evaluated_get(bpy.context.evaluated_depsgraph_get())
        assert 7.07<min(v.co.z for v in evaluated.data.vertices)<7.1
        assert min(v.co.z for v in rig.data.vertices)>4.073+.109
        # Check both stops, and travel across the full centre roller line.
        for name,bed in [('pickup',.835),('lorry',1.492)]:
            item=dispatch[name]
            assert (sc.objects['Dispatch_'+name].location-Vector(item['point'])).length<.001
            x,y,z=item['hook_target']
            assert item['point'][0]==x and abs(z-bed-.109)<.0001
            assert abs(x)+max(abs(v.co.x-3.84) for v in trolley.data.vertices)<6.7
            assert abs(y-54.4)<.001 and 0<min(v.co.z for v in rig.data.vertices)-z<4
        # The factory wall must leave a real passage for the outgoing bundles.
        for u in (-.57,0,.57):
            assert not sc.ray_cast(bpy.context.evaluated_depsgraph_get(),
                                   (u,46.28,2.08),(0,1,0),distance=1.12)[0]
        print('Verified two outer silos, open dispatch door, paired stops and trolley reach')
        for label,count,slope in [('flat',160,0),('bevel',80,1)]:
            mesh=sc.objects['WindowPane / '+label].data
            lights=[f for f in mesh.polygons if f.area>2 and f.normal.z>.65]
            assert len(lights)==count and all(abs(f.normal.x/f.normal.z+slope)<.0001 for f in lights)
            assert all(m.name.startswith('clear:') for m in mesh.materials)
            assert max(v.co.y for v in mesh.vertices)<21.11
            roof=sc.objects['Utility roof / '+label].data
            assert min(v.co.y for v in roof.vertices)>21 and max(v.co.y for v in roof.vertices)>46.7
            assert all(not m.name.startswith('clear') for m in roof.materials)
        for name,count in [('Air cooler rotor ',4),('Roof transformer ',2),('Roof switchgear ',2),
                           ('Leach mixer ',2),('Solution receiver ',2)]:
            assert len(group(name))==count,name
        deps=bpy.context.evaluated_depsgraph_get()
        # A sight line from the west must hit the process vessel before any wall.
        for tank in group('Leach mixer ')+group('Solution receiver '):
            y=float(tank.name.split()[-1])
            # Sample across the shell to allow for the narrow walkway posts.
            hits=[sc.ray_cast(deps,(-16.2,y+i*.32,5.95),(1,0,0),distance=5)[4]
                  for i in range(-5,6)]
            assert hits.count(tank)>=9,(tank.name,hits)
        def tree(o):return BVHTree.FromObject(o,deps)
        trunk=tree(sc.objects['Fume trunk'])
        for elbow in group('EAF / fume elbow '):
            assert trunk.overlap(tree(elbow))
        filters=[o for o in group('Baghouse ') if '/' not in o.name]
        assert len(filters)==3 and all(trunk.overlap(tree(bag)) for bag in filters)
        for stack in group('Clean stack '):assert not trunk.overlap(tree(stack))
        for bridge in group('Travelling bridge '):
            for cabin in group('Control / '):
                assert not tree(bridge).overlap(tree(cabin)),bridge.name
        for rod in group('EAF / graphite '):
            end=rod.name.split('graphite ')[1]
            electrode=tree(rod)
            assert electrode.overlap(tree(sc.objects['EAF / regulator '+end]))
            row=end.split()[0]
            assert electrode.overlap(tree(sc.objects['EAF / water cooled shell '+row]))
            assert not electrode.overlap(tree(sc.objects['EAF / fume elbow '+row]))
            assert not any(electrode.overlap(tree(other)) for other in group('EAF / graphite ') if other!=rod)
        heights=[]
        for label in ('run','station'):
            ob=sc.objects['Molten channel / '+label]
            track=tree(ob)
            for prefix in ('Crane runways','Services / east','EAF / cradle','Manifold hardware 1 -30'):
                for other in group(prefix):
                    assert not track.overlap(tree(other)),(label,other.name)
            if label=='run':
                for tap in group('EAF / tap '):assert track.overlap(tree(tap))
            heights.extend(f.center.z for f in ob.data.polygons if f.normal.z>.95
                           and ob.data.materials[f.material_index].name=='molten')
        assert len(heights)==3 and heights[0]>heights[1]>heights[2]>1.52
        print('Verified rear service deck, four visible vessels, 240 roof lights, twin arc sets, exhaust header and descending hot channel')
    if key=='metals':
        for stem,n in [('Travelling bridge ',2),('Operator cab ',2),('Crab and twin drums ',2),
                       ('Cell bank ',6),('Cell switchgear ',6),('Mist main ',2),
                       ('Furnace ',3),('Extraction hood ',3),('Crucible tap ',3),('Exhaust header ',3),
                       ('Vent extraction and wash column ',3),('Fines silo ',4),('Baghouse ',2)]:
            assert len(group(stem))==n,stem
        assert sc['tech_level']==data['tech_level']==3
        assert sc['molten_out']==data['molten_out']=='east_south'
        caps=sc.objects['Tankhouse / chamfered ridge caps']
        assert abs(max(v.co.z for v in caps.data.vertices)-19.893)<.001
        # The three caps are offset to the left of the original bay centres.
        edges={round(v.co.x,3) for v in caps.data.vertices if abs(v.co.z-19.893)<.001}
        assert edges=={round(x-1.66+s*.311,3) for x in (-12.72,-7.01,-1.30) for s in (-1,1)}
        from mathutils.bvhtree import BVHTree
        deps=bpy.context.evaluated_depsgraph_get()
        run=sc.objects['Molten channel / run']
        station=sc.objects['Molten channel / station']
        for duct in (run,station):
            tree=BVHTree.FromObject(duct,deps)
            for stem in ('Crane runways','Services / east','Vent extraction and wash column ',
                         'Cell bank ','Dry bay ','Furnace ','Manifold hardware 1 -30'):
                for other in group(stem):
                    assert not tree.overlap(BVHTree.FromObject(other,deps)),(duct.name,other.name)
        heights=[]
        for duct in (run,station):
            for face in duct.data.polygons:
                if face.normal.z>.95 and duct.data.materials[face.material_index].name.startswith('molten'):
                    heights.append(face.center.z)
        assert len(heights)==7 and all(a>b for a,b in zip(heights,heights[1:])),heights
        print('Verified TL3, three taps, ridge caps and descending route to east_south')
        # Locate actual headbar corners on both the tank and the spreader.
        def positions(stem,z):
            found=set()
            for obj in group(stem):
                for point in obj.data.vertices:
                    u,v,h=point.co
                    if abs(h-z)<.0001 and abs(u+7-1.644)<.0001:
                        found.add(round(v,3))
            return found
        def ends(y,slots):
            return {round(y+i*.362+side*.061,3) for i in slots for side in (-1,1)}
        all_slots=set().union(*(ends(-53.57+6.79*j,range(-8,9)) for j in range(6)))
        installed=positions('Cell bank -7',3.085)
        lifted=positions('Cell bay / lifting spreader ',6.821)
        assert lifted==ends(-46.78,range(-5,6)) and installed==all_slots-lifted
        print('Verified eleven suspended cathodes directly over their vacant positions')
    check_windows(sc,1)
    print('Verified',key,dims,flush=True)

sites=['polymer','polymer_g2','refinery','refinery_g2','cracker','cracker_g2','chemical','chemical_g2','metals','metals_g2','manufacturing','power','power_g2']
for key in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sites):
    assert key in sites
    measure(key)
