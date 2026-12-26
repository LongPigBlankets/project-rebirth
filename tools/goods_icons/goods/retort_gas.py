"""Retort gas. Reuse the near LOD of the installed G1 retort under the poster inks."""


def build_retort_gas():
    e = MarketGoods('retort_gas', 12, 29)
    palette = {
        'Stone': ('6d5242', 'aa8964', 'ffeaca'), 'Glint':('ffebaf',),
        'Brick': ('5c2417', 'b0471e', 'f78635'),
        'Soot': ('100f14', '27212a', '584237'),
        'Ember': ('ae3706', 'ff7524', 'ffbb47'),
        'Fittings': ('191219', '271419', '694537'),
        'HammeredCopper': ('60200c', 'be4508', 'ff9b25'),
        'DarkCopper': ('541e10', '9a3e0a', 'e78839'),
        'CopperSeams': ('571809', 'aa4211', 'ffcc7b'),
        'Lip': ('8d3111','d56315','ffae42'), 'Bore':('160f10',),
        'Gas': ('1c1414',), 'Billow': ('584740',), 'Curl': ('806455',)
    }
    for part,tones in palette.items():
        supply_paint(e,'retort_'+part,*tones)
    # Keep the G1 fittings, then frame the projection on a square canvas.
    src = RB_ROOT.parents[1]/'assets/buildings/retort/copper_retort.glb'
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(src))
    imported = set(bpy.data.objects)-before
    near = next(o for o in imported if o.name.startswith('Steel_near'))
    r,u,b = (RB_VIEW[k] for k in ('right','up','back'))
    points = [near.matrix_world @ v.co for v in near.data.vertices]
    left,top,near_z = min(p.dot(r) for p in points),max(p.dot(u) for p in points),max(p.dot(b) for p in points)
    width = max(p.dot(r) for p in points)-left
    height = top-min(p.dot(u) for p in points)
    # Preserve the approved drawing's aspect ratio. Filling a square in
    # both directions made the pot tall and pinched the connector shut.
    unit = 2/1209
    def place(x,y,z):
        return (r*(x-.5)+u*(.5-y)*(1086/1209)+b*z)*2
    # Three courses read distinctly where the world model uses a tile map.
    blocks = []
    for x in (-2.15,.25):
        for z in (.43,.72):
            blocks.append(((x, -1.513, z),(.80,.025,.038)))
            blocks.append(((x+.40,0,z),(.025,3.02,.038)))
        for j,z in enumerate((.31,.57,.81)):
            for y in ([-.85,.06,.97] if j!=1 else [-1.27,-.38,.51,1.40]):
                blocks.append(((x+.40,y,z),(.025,.045,.24)))
            blocks.append(((x+(.16 if j==1 else -.11),-1.513,z),(.04,.025,.24)))
    for c,dims in blocks:
        e.block('Firebrick joint',c,dims,'retort_Gas',2)
    def project(p):
        if p.y < -1.74 and p.x < -.44 and p.z>1.84:
            # The hatch, its hinge and wheel share one centre.
            anchor=Vector((-.95,p.y,2.35))
            p=anchor+(p-anchor)*1.12
        x=(p.dot(r)-left)/width
        y=(top-p.dot(u))/height
        if p.z <= .94 and p.x < 1:
            # Masonry stays centred on the vessel even at the back corners.
            x *= 1.046
        else:
            # Give the belly a rounder shoulder, then taper into the beak.
            x = min(1.172*x-.085, .883*x+.08)
            x += .019*max(0,p.x-2.2)
        depth=(p.dot(b)-near_z)/width
        return place(x,y,depth)
    for i in range(12):
        a = -2.34 + .205*i
        e.oval((-.95+1.72*cos(a),1.72*sin(a),2.10),(.045,)*3,'retort_Glint',8,name='Band rivet')
    for part in e.k.col.objects:
        for v in part.data.vertices:
            v.co=project(v.co.copy())
    positions = [project(p) for p in points]
    # Cut at the existing 64-point ring on the downslope of the neck.
    # Use the original section's radial vector to get its exact cutting plane.
    joint = Vector((1.30,0,3.55))
    seam = [i for i,p in enumerate(points) if abs((p-joint).length-.39)<1e-5]
    radius = points[min(seam,key=lambda i:points[i].x)]-joint
    normal = Vector((-radius.z,0,radius.x)).normalized()
    cut = {i for i,p in enumerate(points) if p.x>1 and (p-joint).dot(normal)>.0001}
    # A circular flange is perpendicular to the pipe axis. The last 210
    # drawing units are straight, with no change of direction at the collar.
    axis = (.35*r-.70*u+.6225*b).normalized()
    edge = (2*r+u).normalized()
    across = edge.cross(axis).normalized()
    centre = place((1140-19)/1209,(1084-98)/1086,.038)
    def fitting(x,y,z):
        return centre + unit*(x*across+y*edge+z*axis)

    def sweep_neck(verts,faces,ids):
        start=project(joint)
        tangent=(project(joint+normal)-start).normalized()
        end=fitting(0,0,-240)
        a=start+190*unit*tangent
        c=end-205*unit*axis
        phase=(project(joint+radius)-start)
        phase=(phase-tangent*phase.dot(tangent)).normalized()
        def angle(i):
            v=positions[i]-start
            return math.atan2(v.dot(tangent.cross(phase)),v.dot(phase))
        ordered=sorted((i for i in seam if i in ids),key=angle)
        # The game's UV seam duplicates one vertex.
        unique={tuple(round(x,5) for x in points[i]):i for i in ordered}
        ring=[ids[i] for i in unique.values()]
        assert len(ring)==64
        offsets=[verts[i]-start for i in ring]
        first_angle=angle(next(iter(unique.values())))
        def section(origin,forward,size,blend=1):
            nonlocal ring
            first=len(verts)
            rot=tangent.rotation_difference(forward)
            for i,v in enumerate(offsets):
                angle=tau*i/64+first_angle
                radial=phase*cos(angle)+tangent.cross(phase)*sin(angle)
                verts.append(origin+rot@v.lerp(radial*size*unit,blend))
            outer=list(range(first,first+64))
            for i in range(64):
                j=(i+1)%64
                faces.append([ring[i],ring[j],outer[j],outer[i]])
            ring=outer
        for j in range(1,25):
            t=j/24
            h=1-t
            origin=start*h**3+a*(3*t*h*h)+c*(3*t*t*h)+end*t**3
            forward=((a-start)*h*h+2*h*t*(c-a)+t*t*(end-c)).normalized()
            blend=min(1,t*3)
            section(origin,forward,69-10*t,blend*blend*(3-2*blend))
        for z in (-170,-100,-50,-35,-33):
            section(fitting(0,0,z),axis,59)
    for index,mat in enumerate(near.data.materials):
        key = mat.name.removeprefix('Retort_')
        faces = [list(f.vertices) for f in near.data.polygons
                 if f.material_index==index and not cut.intersection(f.vertices)]
        vertices = sorted(set(i for f in faces for i in f))
        ids = {j:i for i,j in enumerate(vertices)}
        if key=='Ember':
            for i in vertices:
                p=points[i].copy()
                p.z=.43+1.76*(p.z-.39)
                positions[i]=project(p)
        mesh = bpy.data.meshes.new(key)
        verts=[positions[i] for i in vertices]
        faces=[[ids[i] for i in f] for f in faces]
        if key=='HammeredCopper':
            sweep_neck(verts,faces,ids)
        if not faces:
            continue
        mesh.from_pydata(verts,[],faces)
        if key=='HammeredCopper':
            bm=bmesh.new()
            bm.from_mesh(mesh)
            bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.00001)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(mesh)
            bm.free()
            for face in mesh.polygons:
                face.use_smooth=True
        ob=e.k.obj('G1 '+key,mesh,e.mat('retort_'+key))
        e.part(ob,index+1)
        if key=='HammeredCopper':
            # Extra tessellation keeps the bands of reflected light smooth on the bend.
            subdiv=ob.modifiers.new('Polished shoulder','SUBSURF')
            subdiv.levels=2
            bpy.context.view_layer.objects.active=ob
            bpy.ops.object.modifier_apply(modifier=subdiv.name)
    for ob in imported:
        bpy.data.objects.remove(ob,do_unlink=True)
    # The bore and the bolted ring share the straight run's local frame.
    def rim(name,inner,outer,z0,z1,paint,label):
        ob = e.ring(name,(0,0,0),(0,0,1),inner*unit,outer*unit,(z1-z0)*unit,'retort_'+paint,label)
        ob.data.transform(Matrix.Translation(fitting(0,0,(z0+z1)/2)) @
                          Matrix((across,edge,axis)).transposed().to_4x4())
        ob['axis']=list(axis)
        ob['outlet_centre']=list(centre)
        e.hosts.append(ob.name)
    rim('Rolled lip',53,101,-36,0,'Lip',10)
    rim('Bright outer edge',96,101,-4,1,'Glint',10)
    rim('Inner copper wall',49,53,-35,1,'Soot',10)
    def disc(name,x,y,radius,z0,z1,paint,label):
        ob=e.loft(name,[[fitting(x+radius*cos(tau*i/48),y+radius*sin(tau*i/48),z)
                         for i in range(48)] for z in (z0,z1)],'retort_'+paint,label)
        e.hosts.append(ob.name)
    disc('Dark outlet bore',0,0,51,-36,-34,'Bore',3)
    for i in range(8):
        a=i*tau/8
        disc('Bolt seat',77*cos(a),77*sin(a)-4,11,0,2,'Gas',10)
        disc('Outlet bolt',77*cos(a),77*sin(a),7,2,6,'Glint',10)
    # A forward-facing annulus reads copper in the kit's dark side light.
    rb_mat=e.mat('retort_Lip')
    ramp=next(n for n in rb_mat.node_tree.nodes if n.type=='VALTORGB').color_ramp
    ramp.elements[1].position=.39
    ramp.elements[2].position=.8
    # Draw the gas as dark relief in projection, just inside the shoulders.
    # Each arc is a cubic with two controls and an endpoint in concept space.
    def curl(name, paint, depth, start, arcs):
        ring=[]
        p=Vector(start)
        for a,c,d in arcs:
            q,v,w = Vector(a),Vector(c),Vector(d)
            for j in range(14):
                t=j/14
                x,y=p*(1-t)**3 + q*(3*t*(1-t)**2) + v*(3*t*t*(1-t)) + w*t**3
                if paint=='Glint':
                    ring.append(((x-19)/1209,(y-98)/1086))
                else:
                    ring.append((.134+(x-160)/1245,.24+(y-370)/1160))
            p=w
        ob=e.loft(name,[[place(x,y,z) for x,y in ring] for z in (depth,depth+.002)],'retort_'+paint,6 if paint=='Glint' else 9)
        e.hosts.append(ob.name)
    curl('Retort gas','Gas',.01,(160,543),[
        ((154,505),(179,493),(193,489)),((192,450),(244,433),(276,451)),
        ((294,401),(340,381),(376,402)),((390,366),(439,361),(459,381)),
        ((503,360),(552,403),(529,440)),((564,423),(609,453),(610,484)),
        ((652,469),(695,519),(679,538)),((711,575),(663,648),(612,626)),
        ((594,669),(544,697),(499,655)),((473,684),(436,682),(418,668)),
        ((354,693),(313,654),(306,617)),((254,615),(235,557),(160,543))])
    curl('Neck wisp','Gas',.01,(357,410),[
        ((341,332),(466,356),(419,321)),((388,297),(436,262),(464,258)),
        ((416,292),(424,296),(449,312)),((498,356),(381,342),(357,410))])
    curl('Rolling gas','Billow',.014,(211,531),[
        ((230,467),(317,441),(375,519)),((449,480),(500,586),(405,613)),
        ((355,629),(341,569),(387,580)),((363,589),(400,615),(412,576)),
        ((414,531),(370,536),(345,545)),((328,476),(250,494),(211,531))])
    curl('Lower curl','Curl',.014,(469,632),[
        ((475,610),(490,599),(508,601)),((519,540),(611,535),(636,597)),
        ((596,554),(524,605),(561,654)),((535,651),(518,636),(517,622)),
        ((495,620),(483,619),(469,632))])
    curl('Crown','Billow',.014,(363,448),[
        ((379,412),(405,404),(420,415)),((444,384),(481,399),(489,422)),
        ((464,409),(433,425),(421,447)),((403,434),(384,433),(363,448))])
    curl('Trailing puff','Billow',.014,(586,523),[
        ((604,494),(670,505),(670,570)),((651,529),(626,518),(586,523))])
    # The reflection stops short of the angled flange.
    curl('Beak glint','Glint',.012,(707,269),[
        ((804,370),(1017,790),(1101,970)),((1079,952),(1016,841),(961,731)),
        ((879,576),(760,365),(707,269))])
    curl('Charging hatch glint','Glint',.012,(177,676),[
        ((214,599),(274,582),(296,688)),((273,630),(224,608),(177,676))])
    info=e.done('G1 copper retort with a curling cloud across the copper belly',[2,6,7,8])
    rb_reflections(e.mat('retort_HammeredCopper'), ('shoulder','edge','wall'), RB_CREAM, False)
    info['outline']['ink_rgb']=[35,17,14]
    info['stipple'].update(spacing_fraction=.012,dot_radius_fraction=.0031,strength=.41)
    info['revision']='retort_gas_v3'
    return info
