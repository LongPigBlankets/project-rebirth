"""Reopen the saved scenes in background Blender and check geometry and orders."""
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[3]
DOC=ROOT/'docs/asset-workflow/reviews/production-module-pass'
ART=ROOT/'art_source/production_pass'
def check_windows(scene,g):
    # Cast through every light from the exterior. No wall, backing panel
    # or solid metal face may fill a pane inside the masonry thickness.
    bays=json.loads(scene['window_bays'])
    assert bays
    deps=bpy.context.evaluated_depsgraph_get()
    panes=0
    blocked=[]
    for axis,side,center,z,width,height,nx,nz in bays:
        normal=Vector((side,0,0)) if side else Vector((0,-1,0))
        for i in range(nx):
            u=center+width*((i+.5)/nx-.5)
            for j in range(nz):
                h=z+height*(j+.5)/nz
                if scene['model']=='data_g1' and nz==2:
                    h=z+height*(.395 if j==0 else .895)
                ref=Vector((axis,u,h)) if side else Vector((u,axis,h))
                if side==2:  # Rear gable, exterior faces +Y
                    normal,ref=Vector((0,1,0)),Vector((u,axis,h))
                if scene['model'].startswith(('rail_','marine_')):
                    normal=Vector((0,side,0)) if side else Vector((1,0,0))
                    ref=Vector((-u,axis,h)) if side else Vector((-axis,u,h))
                hits=[]
                for ob in scene.objects:
                    if ob.type!='MESH' or ob.name=='Backdrop':continue
                    inv=ob.matrix_world.inverted()
                    hit,loc,_,idx=ob.ray_cast(inv@(ref+.18*normal),inv.to_3x3()@(-normal),distance=.34)
                    if hit:
                        geo=ob.evaluated_get(deps).data
                        mat=geo.materials[geo.polygons[idx].material_index]
                        hits.append((ob.name,mat.name,(ref-ob.matrix_world@loc).dot(normal)))
                if len(hits)!=1 or hits[0][0:2]!=('Window glass','clear') or hits[0][2]<=.04:
                    blocked.append((g,ref,hits))
                panes+=1
    assert not blocked,(len(blocked),blocked[:4])
    print('Transparent inset panes',g,panes)

def check_trestle(scene):
    # Reconstruct the same two-circle linkage as the runtime. Test only the
    # new structure, excluding the central bearing which touches the beam.
    from math import cos,sin,tau,acos
    from mathutils import Matrix
    from mathutils.bvhtree import BVHTree
    def tree(ob,matrix):
        return BVHTree.FromPolygons([matrix@v.co for v in ob.data.vertices],
                                    [tuple(f.vertices) for f in ob.data.polygons])
    braces=[tree(scene.objects[k],scene.objects[k].matrix_world) for k in ('Foundation ties','Braced legs')]
    def pivot(key):return scene.objects[key].location.xz
    def test(key,origin,angle):
        ob=scene.objects[key]
        move=Matrix.Translation((origin.x,ob.location.y,origin.y))@Matrix.Rotation(-angle,4,'Y')
        part=tree(ob,move)
        assert not any(part.overlap(still) for still in braces),(key,step)
    saddle=pivot('Walking beam')
    axle=pivot('Counterweights')
    pin=pivot('Pitman 1')
    joint=pivot('Crosshead')
    link=(joint-pin).length
    radius=(joint-saddle).length
    for step in range(72):
        a=tau*step/72
        crank=pin-axle
        drive=axle+Vector((cos(a)*crank.x-sin(a)*crank.y,sin(a)*crank.x+cos(a)*crank.y))
        axis=drive-saddle
        b=acos((radius**2+axis.length_squared-link**2)/(2*radius*axis.length))
        u=axis.normalized()
        end=saddle+radius*(cos(b)*u+sin(b)*Vector((-u.y,u.x)))
        test('Counterweights',axle,a)
        test('Walking beam',saddle,-(joint-saddle).angle_signed(end-saddle))
        for side in (-1,1):
            test('Pitman '+str(side),drive,-(joint-pin).angle_signed(end-drive))
    print('Trestle clear at all 72 crank positions')

def check_water(scene,g):
    from math import tau
    from mathutils import Matrix
    from mathutils.bvhtree import BVHTree
    w,d=scene['footprint_m']
    assert (w,d)==((18,14) if g==1 else (22,20))
    floor=scene.objects['Settling basin']
    # Measure the actual bottom slab, excluding the projecting coping.
    xs=[v.co.x for v in floor.data.vertices if v.co.z<.104]
    diameter=max(xs)-min(xs)
    assert abs(diameter-(8.96 if g==1 else 11.2))<.001,diameter
    print('Plot and settling tank',w,d,diameter)
    for name,axis,end in [('West raw inlet',0,-w/2),('East clean outlet',0,w/2),('North sludge outlet',1,d/2)]:
        ob=scene.objects[name]
        ring=[v.co.z for v in ob.data.vertices if abs(v.co[axis]-end)<.0001]
        assert ring and abs((min(ring)+max(ring))/2-.45)<.001,(name,ring)
    def bounds(name,matrix=None):
        ob=scene.objects[name]
        transform=ob.matrix_world if matrix is None else matrix
        return BVHTree.FromPolygons([transform@v.co for v in ob.data.vertices],
                                    [tuple(f.vertices) for f in ob.data.polygons])
    still=['Settling basin','Fixed bridge','Bridge access','Pump hall','Media filter','Underflow pump and return']
    if g==2:still+=['Biological basins','Blower and air header']
    fixed={n:bounds(n) for n in still}
    assert not fixed['Fixed bridge'].overlap(fixed['Pump hall'])
    assert not fixed['Bridge access'].overlap(fixed['Settling basin'])
    assert not fixed['Bridge access'].overlap(fixed['Underflow pump and return'])
    if g==2:
        for part in ('Biological basins','Pump hall','Blower and air header'):
            assert not fixed['Settling basin'].overlap(fixed[part]),part
        assert not fixed['Bridge access'].overlap(fixed['Biological basins'])
        assert not fixed['Blower and air header'].overlap(bounds('East clean outlet'))
    rake=scene.objects['Clarifier rake']
    for step in range(72):
        turn=rake.matrix_world@Matrix.Rotation(tau*step/72,4,'Z')
        moving=bounds(rake.name,turn)
        for name,mesh in fixed.items():
            assert not moving.overlap(mesh),(name,step)
    print('Three service ports at 0.45 m and rake clear at 72 positions',flush=True)

def check_waste(scene,g):
    from mathutils.bvhtree import BVHTree
    from mathutils import Matrix
    from math import tau
    assert tuple(scene['footprint_m'])==((15,10) if g==1 else (30,15))
    assert scene['technology']==(3 if g==1 else 5)
    def tree(name,matrix=None):
        obj=scene.objects[name]
        mat=obj.matrix_world if matrix is None else matrix
        return BVHTree.FromPolygons([mat@v.co for v in obj.data.vertices],
                                    [tuple(f.vertices) for f in obj.data.polygons])
    # Every roof lite must have clear sky above and free space below the glass.
    lights=scene.objects['Northlights']
    assert len(lights.data.polygons)==(30 if g==1 else 20)*6
    checked=0
    for f in lights.data.polygons:
        if f.normal.z<.4 or f.area<.45:continue
        checked+=1
        origin=f.center.lerp(lights.data.vertices[f.vertices[0]].co,.47)+Vector((0,0,.26))
        for ob in scene.objects:
            if ob.type!='MESH' or ob==lights:continue
            hit=ob.ray_cast(ob.matrix_world.inverted()@origin,Vector((0,0,-1)),distance=.52)[0]
            assert not hit,(g,ob.name,f.center)
    assert checked==len(lights.data.polygons)//6
    print('Clear roof lights',checked)
    fixed={k:tree(k) for k in ('Sorting hall','Screen chassis','Split discharge','Feed guards','Incline and supports','Picking access') if k in scene.objects}
    drum=scene.objects['Rotary screen']
    for step in range(72):
        spin=drum.matrix_world@Matrix.Rotation(step*tau/72,4,'X')
        moving=tree(drum.name,spin)
        for name,mesh in fixed.items():
            assert not moving.overlap(mesh),(g,step,name)
    print('Rotary screen clear at all 72 positions')
    if g==2:
        # A pickup can reverse onto the weighbridge from the south edge.
        lane=BVHTree.FromPolygons([(x,y,z) for z in (.308,2.451)
                                  for y in (-7.5,-1.738) for x in (-6.636,-3.956)],
                                  [(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)])
        for ob in scene.objects:
            if ob.type!='MESH' or ob.name=='Backdrop':continue
            assert not lane.overlap(tree(ob.name)),ob.name
            for vertex in ob.data.vertices:
                x,y,z=ob.matrix_world@vertex.co
                assert not (-6.636<x<-3.956 and y<-1.738 and .308<z<2.451),ob.name
        print('Clear south approach to the weighbridge')
        for part,axis,limit in [('Heated transfer',0,-15),('Sludge outlet',1,7.5)]:
            ends=[v.co.z for v in scene.objects[part].data.vertices if abs(v.co[axis]-limit)<.001]
            assert ends and abs((min(ends)+max(ends))/2-.45)<.001

def check_data_centre(scene):
    from math import tau
    from mathutils import Matrix
    from mathutils.bvhtree import BVHTree
    objects=scene.objects
    fans=[o for o in objects if o.name.startswith('Fan ') and o.get('cycle_cue')]
    assert len(fans)==27
    guard=objects['Fan shrouds']
    fixed=BVHTree.FromPolygons([guard.matrix_world@v.co for v in guard.data.vertices],
                               [tuple(f.vertices) for f in guard.data.polygons])
    for fan in fans:
        vertices=[v.co.copy() for v in fan.data.vertices]
        faces=[tuple(f.vertices) for f in fan.data.polygons]
        assert all((fan.location-other.location).length>1.4 for other in fans if fan!=other)
        for i in range(72):
            pose=fan.matrix_world@Matrix.Rotation(tau*i/72,4,'Z')
            rotor=BVHTree.FromPolygons([pose@v for v in vertices],faces)
            assert not rotor.overlap(fixed),(fan.name,i)
    print('Clear fan sweeps',len(fans)*72)
    # Check the actual rack faces, including their projecting handles and indicators.
    racks=[o for o in objects if o.name.startswith('Rack ') and o.name.endswith('10 servers')]
    assert len(racks)==10
    banks={}
    for o in racks:
        pts=[o.matrix_world@v.co for v in o.data.vertices]
        lo,hi=min(v.x for v in pts),max(v.x for v in pts)
        banks.setdefault(round((lo+hi)*.5,2),[]).append((lo,hi,min(v.y for v in pts),max(v.y for v in pts)))
    assert [len(banks[k]) for k in sorted(banks)]==[3,4,3]
    previous=None
    for key in sorted(banks):
        row=sorted(banks[key],key=lambda b:b[2])
        if previous:assert row[0][0]-previous>1.2
        assert all(a[3]<b[2] for a,b in zip(row,row[1:]))
        assert row[0][2]>-4.65
        previous=row[0][1]
    # South approach remains open up to the recessed portal. Sample the actual geometry.
    deps=bpy.context.evaluated_depsgraph_get()
    for x in (-2.83,-1.371,.123,1.204):
        for z in (.52,1.71,2.365):
            hit,pt,_,_,obj,_=scene.ray_cast(deps,Vector((x,-10,z)),Vector((0,1,0)),distance=2.5)
            assert hit and -8.2<pt.y<-7.8,(x,z,obj and obj.name,pt)
    print('Three server banks, clear aisles and 12 airlock rays verified')

def check_service_halls(scene,key,g,w,d):
    objects=scene.objects
    def extent(name,axis):
        obj=objects[name]
        coords=[(obj.matrix_world@v.co)[axis] for v in obj.data.vertices]
        return min(coords),max(coords)
    if key=='maintenance':
        assert (w,d)==((20,12) if g<3 else (24,18))
        bays=scene['garage_centres_m']
        assert len(bays)==(1 if g<3 else 2)
        # Sweep the pickup envelope from the apron into each service bay.
        # Include both mirrors and a margin around the measured near LOD.
        from mathutils.bvhtree import BVHTree
        f=scene['garage_front_m']
        for x in bays:
            verts=[(x+dx,y,z) for z in (.159,2.231) for y in (-d*.5,f+5.311) for dx in (-1.276,1.276)]
            box=BVHTree.FromPolygons(verts,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)])
            for o in objects:
                if o.type!='MESH' or o.name=='Backdrop':continue
                pts=[o.matrix_world@v.co for v in o.data.vertices]
                mesh=BVHTree.FromPolygons(pts,[tuple(face.vertices) for face in o.data.polygons])
                assert not box.overlap(mesh),(x,o.name)
                assert not any(abs(pt.x-x)<1.276 and pt.y<f+5.311 and .159<pt.z<2.231 for pt in pts),(x,o.name)
        print('Pickup approach clear',len(bays))
        if g==1:
            roof=objects['Northlights'].data
            assert sum(roof.materials[f.material_index].name.startswith('clear') for f in roof.polygons)==3*14*6
        if g==2:
            # The lift must line up with the gearbox at rest.
            hook=objects['Lifting hook'].location
            load=objects['Gearbox'].location
            assert (hook.xy-load.xy).length<.01 and hook.z>load.z
        if g==3:
            assert extent('Upper dispatch',2)[0]>=5.4
            assert extent('Open roof workshop',2)[0]>9.8
            assert extent('External stair',2)[1]>10.75
            assert extent('Aerial',2)[1]>13
            assert max(extent(k,2)[1] for k in objects.keys() if k.startswith('Test robot'))<4.24
    if key=='data':
        assert (w,d)==(20,20)
        check_data_centre(scene)
        assert objects['Roof lid • enable for exterior'].hide_render and not objects['Viewing glass'].hide_render
        assert any(m.name.split(':')[0]=='clear' for m in objects['Viewing glass'].data.materials)
    if key=='farm':
        assert (w,d)==(24,20)
        if g==1:
            assert extent('Projecting hay store',1)[0]<-4.55
            assert extent('Projecting hay store',2)[1]<4.6
        else:
            assert extent('Fish raceways',1)[0]>5.75
            assert extent('Fish raceways',2)[1]>3.25
            assert extent('Raceway inlet and overflow',1)[1]<d/2
    if key=='fermentation':
        assert (w,d)==(16,14)
        # The two corrugated drums must clear each other at every angle.
        rolls=[objects['Crusher roll '+str(n)] for n in (1,2)]
        assert all(r.location.x < -5 for r in rolls)
        radius=[max(v.co.yz.length for v in r.data.vertices) for r in rolls]
        assert sum(radius)<(rolls[0].location-rolls[1].location).length
        if g==2:assert abs(extent('Access stair',0)[0]-5.08)<.1
    if key=='preserves':
        assert (w,d)==(14,12)
        if g==1:
            assert extent('Heated kettle',0)[0]>extent('Second preserving kettle',0)[1]
            assert extent('Heated kettle',1)[0]>extent('Packing table',1)[1]
        else:
            assert extent('Tin conveyor',1)[0]<-5.5
            # Feed branches descend behind the lids. Test actual mesh clearance
            # through a quarter turn around each right-hand hinge.
            from mathutils import Matrix
            from mathutils.bvhtree import BVHTree
            from math import radians
            def mesh(obj,transform):
                return BVHTree.FromPolygons([transform@v.co for v in obj.data.vertices],
                                            [tuple(poly.vertices) for poly in obj.data.polygons])
            feed=objects['Insulated cross feed']
            fixed=mesh(feed,feed.matrix_world)
            for j in (1,2):
                lid=objects['Retort hatch '+str(j)]
                for deg in range(0,91,5):
                    moved=mesh(lid,lid.matrix_world@Matrix.Rotation(radians(deg),4,'Z'))
                    assert not fixed.overlap(moved),(lid.name,deg)
            print('Retort hatches clear the pressure lines through 90 degrees')
            assert extent('Tin conveyor',0)[0]>extent('Retort hatch 2',0)[1]

def check(f,g):
    key=f['id']
    name=f'{key}_g{g}'
    path=ART/key/name
    bpy.ops.wm.open_mainfile(filepath=str(path.with_suffix('.blend')),load_ui=False)
    scene=bpy.context.scene
    assert scene['model']==name and scene['grade']==g and scene['technology']==f['grades'][g-1][0], name
    assert scene.unit_settings.system=='METRIC' and scene.camera, name
    assert set(json.loads(scene['orders']))=={oid for oid,n in f['first_grade'].items() if n==g or (not f.get('independent') and n<g)},name
    assert set(json.loads(scene['first_available']))=={oid for oid,n in f['first_grade'].items() if n==g},name
    assert not any(image.filepath and not image.packed_file for image in bpy.data.images),name
    w,d,h=f['plots'][g-1] if 'plots' in f else f['plot']
    assert tuple(scene['footprint_m'])==(w,d),name
    if bpy.data.objects.get('Northlights'):
        panes=[mat for mat in bpy.data.objects['Northlights'].data.materials if mat.name.split(':')[0]=='clear']
        assert panes and any(node.type=='MIX_SHADER' and node.inputs[0].default_value<.05 for node in panes[0].node_tree.nodes)
    if 'window_bays' in scene or key in ('leather','textiles','paper','industrial_farm','insulation','garage'):
        check_windows(scene,g)
    if key in ('maintenance','data','farm','fermentation','preserves'):
        assert 'window_bays' in scene
        check_service_halls(scene,key,g,w,d)
    if key=='water':check_water(scene,g)
    if key=='waste':check_waste(scene,g)
    if key=='oil':
        import math
        assert (w,d,h)==(30,30,15)
        assert tuple(scene.objects['Paving and falls'].dimensions[:2])==(w,d)
        top=scene.objects['Walking beam' if g==1 else 'Closed gas header']
        assert abs(max((top.matrix_world@v.co).z for v in top.data.vertices)-15)<.0001
        casing=scene.objects['Casing and production tree']
        centre=casing.matrix_world @ (sum((Vector(v) for v in casing.bound_box),Vector())/8)
        assert (centre.xy-Vector((-8.57,.276))).length<.001
        if g==2:
            from mathutils.bvhtree import BVHTree
            deps=bpy.context.evaluated_depsgraph_get()
            for deck_name in ('Inspection walk','Inspection gallery'):
                deck=BVHTree.FromObject(scene.objects[deck_name],deps)
                for pipe in ('Insulated feed','Closed gas header','Wing valves','Heating jacket','Produced water and condensate'):
                    assert not deck.overlap(BVHTree.FromObject(scene.objects[pipe],deps)),(deck_name,pipe)
        assert len(scene.objects['Roof sheets'].data.materials)>=5
        if g==1:
            check_trestle(scene)
            # At each vertex test the two stops and any interior vertical
            # maximum of the circular path around the beam's Y pivot.
            travel=scene['beam_travel_rad']
            assert 0<travel<math.pi/2
            rod=scene.objects['Polished rod']
            assert .06<rod.dimensions.x<.08
            assert 3.3<(top.location.x-rod.location.x)*travel<3.5
            for v in top.data.vertices:
                x,_,z=v.co
                a=max(0,min(travel,math.atan2(x,z)))
                assert top.location.z+x*math.sin(a)+z*math.cos(a)<15.0001
    if key=='hangar':
        assert (w,d)==(100,40)
        strip=bpy.data.objects['Unmarked asphalt strip']
        assert tuple(scene['airstrip_m'])==(100,18)
        assert tuple(strip.dimensions[:2])==(100,18)
        def span(obj,i):
            vs=[(obj.matrix_world@Vector(v))[i] for v in obj.bound_box]
            return min(vs),max(vs)
        apron=bpy.data.objects['Paving and falls']
        link=bpy.data.objects['Apron link']
        assert span(strip,1)==(-20.,-2.) and span(link,1)==(-2.,0.)
        assert abs(span(apron,1)[0])<.001
        assert all(abs(span(obj,2)[1]-.103)<.001 for obj in (strip,link,apron))
        assert len(strip.data.materials)==1 and strip.data.materials[0].name=='505258'
        # No door leaf may obstruct the aircraft on its way onto the apron.
        wings=span(bpy.data.objects['Wings'],0)
        for obj in scene.objects:
            if obj.name.startswith('Folded door'):
                lo,hi=span(obj,0)
                assert hi<wings[0] or lo>wings[1],(lo,hi,wings)
        if g==2:
            assert len([o for o in scene.objects if o.name.startswith('Drone rotor')])==4
    if key=='marine':
        assert (w,d)==(240,80) and tuple(scene['ship_slot_m'])==(180,30)
        hull=bpy.data.objects['Hull plating']
        assert all(abs(a-b)<.005 for a,b in zip(hull.dimensions[:2],f['ship_slot'])),hull.dimensions
        def extent(obj,axis):
            coords=[(obj.matrix_world@Vector(p))[axis] for p in obj.bound_box]
            return min(coords),max(coords)
        bays=[bpy.data.objects['Cargo bay '+str(i+1)] for i in range(9)]
        # East-facing launch. Command centre must be astern of every container bay.
        bridge=bpy.data.objects['Aft command centre']
        assert extent(bridge,0)[1]<min(extent(b,0)[0] for b in bays)
        for obj in [bridge,*bays]:
            for axis in (0,1):
                lo,hi=extent(hull,axis)
                left,right=extent(obj,axis)
                assert lo<=left<right<=hi,(name,obj.name,left,right)
        spreader=bpy.data.objects['Container spreader']
        left,right=extent(spreader,0)
        low,high=extent(bays[4],0)
        assert low<left<right<high and extent(spreader,2)[0]>extent(bays[4],2)[1]
        mast=extent(bridge,2)[1]
        roof=extent(bpy.data.objects['Standing seam roof'],2)[1]
        assert abs(roof-32.386)<.01 and roof<extent(bpy.data.objects['Extraction stack and plant'],2)[1]<34<mast
        office=bpy.data.objects['Yard offices']
        assert extent(office,1)[0]>20 and extent(office,2)[1]<roof
        assert extent(office,0)[0]<-79 and extent(office,0)[1]>-70
        for prefix in ('Forward ',''):
            beam=bpy.data.objects[prefix+'Overhead crane']
            assert extent(beam,2)[0]>mast
            assert extent(bpy.data.objects[prefix+'Portal crane'],2)[1]>mast
        assert extent(bpy.data.objects['Forward Container spreader'],2)[0]>max(extent(obj,2)[1] for obj in bays)
        crossing=bpy.data.objects['Scaffold crosswalk']
        assert extent(crossing,2)[0]>mast and crossing.dimensions.y>30
        for side in ('right','left'):
            frame=bpy.data.objects['Fitting scaffold '+side]
            assert extent(frame,2)[1]>mast
            assert min(abs(v) for v in extent(frame,1))>=14.8
    if key=='rail':
        assert (w,d)==(30,20 if g==1 else 22)
        assert all(abs(abs(bay[0])-(d/2-.946))<.001 for bay in json.loads(scene['window_bays']))
        if g==1:
            leaves=[ob for ob in scene.objects if ob.name.startswith('Folding leaf')]
            assert len(leaves)==4 and all(abs(ob.dimensions.x-4.107)<.005 for ob in leaves),[(o.name,tuple(o.dimensions)) for o in leaves]
            assert sum(len(poly.vertices)==4 and ob.data.materials[poly.material_index].name=='clear' for ob in [bpy.data.objects['Northlights']] for poly in ob.data.polygons)==4*6
        else:
            assert abs(bpy.data.objects['Sectional shutter'].dimensions.y-18)<.002
            assert len([ob for ob in scene.objects if ob.name.startswith('Roof unit')])==9
    if key=='mill':
        diameter=2.5 if g==1 else 4
        high=bpy.data.objects['Chimney' if g==1 else 'Grain elevator']
        target=max(v.co.z for v in high.data.vertices)+(2 if g==2 else 0)
        for side in ('West','East'):
            barrel=bpy.data.objects[side+' silo barrel']
            cap=bpy.data.objects[side+' silo cap']
            assert all(abs(v-diameter)<.005 for v in barrel.dimensions[:2]),(name,barrel.dimensions)
            assert min(v.co.y for v in barrel.data.vertices)>4.71-(d-10)/2,name
            assert abs(max(v.co.z for v in cap.data.vertices)-target)<.001,name
    if key=='industrial_farm':
        assert tuple(bpy.data.objects['Growing block'].dimensions[:2])==tuple(f['growing'][g-1]),name
        assert tuple(bpy.data.objects['Loading apron'].dimensions[:2])==(20,6),name
        assert all(bpy.data.objects['Loader'+str(i)].location.y>-19 for i in range(2)),name
    if key=='fields':
        bed=bpy.data.objects['Cultivation block']
        assert tuple(bed.dimensions[:2])==(f['beds'][g-1],)*2,name
        assert scene['cultivation_side_m']==f['beds'][g-1],name
    if key=='kitchen':
        seats=json.loads(scene['seats_xyz_facing_y'])
        assert len(seats)==len({tuple(p[:3]) for p in seats})==f['seats'][g-1],name
        assert sum(z>3 for x,y,z,side in seats)==(24 if g==3 else 0),name
        for x,y,z,side in seats:
            assert abs(x)<w/2 and abs(y)<d/2 and side in (-1,1),name
            # Every sitting point must actually touch its bench.
            assert any(obj.ray_cast(Vector((x,y,z+.04)),Vector((0,0,-1)),distance=.045)[0]
                       for obj in scene.objects if obj.name.endswith('• tables')), (name,x,y,z)
    if 'grid' in f:
        pad=scene.objects['Paving and falls']
        assert abs(pad.dimensions.x-w)<.001 and abs(pad.dimensions.y-d)<.001
        # Only couplings may extend beyond the pad, into the final half-tile.
        pad_w,pad_d=w,d
    count=0
    for obj in scene.objects:
        if obj.type!='MESH' or obj.name=='Backdrop':continue
        assert obj.data.materials and obj.data.polygons and obj.get('assembly'),(name,obj.name)
        assert not obj.data.validate(verbose=False),(name,obj.name)
        count+=len(obj.data.loop_triangles)
        if 'grid' in f:
            w,d=([2*n for n in f['grid']] if obj.name.startswith(('Line ','Pipe stools')) else (pad_w,pad_d))
        for corner in obj.bound_box:
            xyz=obj.matrix_world@Vector(corner)
            # Imported parts can have rotated local bounding boxes. Check the actual
            # vertices before reporting a violation close to a limit.
            if not all(a-.001<=v<=b+.001 for v,a,b in zip(xyz,(-w/2,-d/2,0),(w/2,d/2,h))):
                for v in obj.data.vertices:
                    xyz=obj.matrix_world@v.co
                    assert all(a-.001<=u<=b+.001 for u,a,b in zip(xyz,(-w/2,-d/2,0),(w/2,d/2,h))),(name,obj.name,xyz)
    report=json.loads(path.with_suffix('.json').read_text())
    assert count==report['triangles'],(name,count,report['triangles'])
    assert report['cycle_parts'] and all(bpy.data.objects[n].get('cycle_cue') for n in report['cycle_parts']),name
    print('PASS',name,count,flush=True)

if __name__=='__main__':
    keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for item in json.loads((DOC/'plan.json').read_text()):
        if keys and item['id'] not in keys:continue
        for grade in range(1,len(item['grades'])+1):check(item,grade)
    # The process machines augment the original study. Their orders and plots
    # now come from the installed catalogue, including the passive exchanger.
    catalog=ROOT/'data/catalog'
    buildings={b['id']:b for b in json.loads((catalog/'buildings.json').read_text())}
    recipes=json.loads((catalog/'production.json').read_text())['recipes']
    for key in ('mixer','heat_exchanger','settling_tank','flow_heater','granulator'):
        if keys and key not in keys:continue
        for grade in (1,2):
            kind=key+'_g'+str(grade)
            b=buildings[kind]
            orders={r['id']:1 for r in recipes if kind in r['hosts'] or any(key+'_g1' in e['kinds'] for e in r['production'].get('line', []))}
            spec=dict(id=key,grades=[[b['tech_level']]]*grade,plot=[*b['footprint_m'],b['hit_height']],grid=b['footprint'],first_grade=orders)
            check(spec,grade)
            ends=json.loads(bpy.context.scene['site'])
            assert set(ends)=={p['id'] for p in b['ports']}
            for port in b['ports']:
                assert abs(ends[port['id']][2]-port['height'])<.001
