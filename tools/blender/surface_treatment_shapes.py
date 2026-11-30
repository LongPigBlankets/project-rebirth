"""Shared liquid surfaces, forged chain and batched blocks for wet process lines."""

def boxes(b, name, parts, material):
    verts, faces = [], []
    cube = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    for (x,y,z),(w,h,d) in parts:
        k = len(verts)
        verts.extend((x+i*w/2,y+j*h/2,z+l*d/2) for i in (-1,1) for j in (-1,1) for l in (-1,1))
        faces.extend(tuple(k+index for index in face) for face in cube)
    return surface(b, name, verts, faces, material, False)


def wet_surface(b,name,x,z,y,w,d,mat):
    # Small wind and basket ripples built in opaque geometry at every LOD.
    nx,nz=lod_pick(b,18,10,5),lod_pick(b,30,15,7)
    verts=[]
    for j in range(nz+1):
        for i in range(nx+1):
            u,v=(i/nx-.5)*w,(j/nz-.5)*d
            r=math.hypot(u-.13,v+.08)
            verts.append((x+u,y+.011*math.cos(r*34)*math.exp(-r*1.5)+.003*math.sin(v*31+u*12),z+v))
    faces=[(j*(nx+1)+i,j*(nx+1)+i+nx+1,j*(nx+1)+i+nx+2,j*(nx+1)+i+1) for j in range(nz) for i in range(nx)]
    surface(b,name,verts,faces,mat,True)


def hoist_chain(b,name,p,q):
    p,q=Vector(p),Vector(q)
    length=(q-p).length
    if b.lod!='near':
        shaft(b,name,p,q,.019,forged)
        return
    axis=(q-p).normalized()
    s=axis.cross(Vector((0,0,1))).normalized()
    if s.length<.5:s=axis.cross(Vector((1,0,0))).normalized()
    n=max(1,round(length/.069))
    for i in range(n):
        centre=p+(q-p)*(i+.5)/n
        side=s if i%2 else axis.cross(s)
        pts=[tuple(centre+axis*.048*math.cos(j*math.tau/12)+side*.024*math.sin(j*math.tau/12)) for j in range(13)]
        lean_tube(b,name,pts,.0085,5,forged)


def tint_grain(material, reference, tone, strength):
    source = reference.node_tree.nodes.get('Principled BSDF')
    target = material.node_tree.nodes.get('Principled BSDF')
    for socket in ['Base Color', 'Roughness', 'Normal']:
        if not source.inputs[socket].links:
            continue
        original = source.inputs[socket].links[0].from_node
        mapped = original.inputs['Color'].links[0].from_node if socket == 'Normal' else original
        texture = material.node_tree.nodes.new('ShaderNodeTexImage')
        texture.image = mapped.image
        if socket == 'Base Color':
            image = mapped.image.copy()
            image.name = material.name + '_Albedo'
            values = np.empty(len(image.pixels), np.float32)
            image.pixels.foreach_get(values)
            rgb = values.reshape(-1,4)[:,:3]
            grain = rgb.mean(axis=1)
            signal = np.clip((grain-grain.mean()) / max(grain.std(),.015), -2.4, 2.4)
            rgb[:] = np.clip(np.array(tone)[None,:]*(1+signal[:,None]*strength),0,1)
            image.pixels.foreach_set(values)
            out=Path(a.output,'textures',image.name+'.png')
            out.parent.mkdir(exist_ok=True)
            image.filepath_raw=str(out); image.file_format='PNG'; image.save()
            # A copied packed image retains its original payload. Reopen the newly written
            # PNG so both the editable source and exported GLB embed the revised colour.
            revised=bpy.data.images.load(str(out),check_existing=False)
            revised.pack()
            texture.image=revised
            bpy.data.images.remove(image)
        if socket == 'Normal':
            normal=material.node_tree.nodes.new('ShaderNodeNormalMap')
            normal.inputs['Strength'].default_value=.15
            material.node_tree.links.new(texture.outputs['Color'],normal.inputs['Color'])
            material.node_tree.links.new(normal.outputs['Normal'],target.inputs[socket])
        else:
            material.node_tree.links.new(texture.outputs['Color'],target.inputs[socket])
