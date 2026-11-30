"""Reusable metre-scale hollow pipes, bored junctions and structural supports.

Public coordinates are Godot (X, Y up, Z); Blender conversion happens only here.
No private sprite-kit dependency. Colours come from pipe_visuals.json.
"""
import math
import random
import bpy
import bmesh
from mathutils import Vector
from industrial_finishes import FINISHES, bind


def xyz(p):
    return Vector((p[0], -p[2], p[1]))


def linear(hex_color):
    values = [int(hex_color[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in values)


def material(name, rgb, rough=.55, metal=0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*rgb, 1)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    m.diffuse_color = (*rgb, 1)
    return m


def pipe_texture(project,name,base,cloth=False):
    """Small deterministic baked colour maps, embedded in GLB and reusable at runtime."""
    folder=project/'assets/materials/pipes';folder.mkdir(parents=True,exist_ok=True)
    image=bpy.data.images.new(name,width=128,height=128);pixels=[];rng=random.Random(49)
    for y in range(128):
        for x in range(128):
            grain=rng.uniform(-.09,.09)
            if cloth:grain+=.14*math.sin(x*math.pi/2)*math.cos(y*math.pi/2)
            else:grain+=.11*math.sin(x*.15+math.sin(y*.13))+.08*math.cos(y*.29-x*.21)
            pixels.extend([max(0,min(1,c*(1+grain))) for c in base]+[1])
    image.pixels=pixels;image.filepath_raw=str(folder/(name+'.png'));image.file_format='PNG';image.save()
    return image


def textured_material(name,image,rough,metal=0):
    m=material(name,(1,1,1),rough,metal);nodes=m.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=image
    m.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    return m

def finishes(project, contract):
    result = {}
    for role in ('ForgedIron', 'WorkingSteel', 'FineConcrete', 'SatinSteel'):
        rgb, rough, metal, _ = FINISHES[role]
        result[role] = bind(material('Pipe_'+role, rgb, rough, metal), project, role)
    result['Clay'] = textured_material('Pipe_Clay',pipe_texture(project,'ClayBrown',linear('644931')),.9)
    water=linear(contract['indicators']['water']['color'])
    result['Cloth'] = textured_material('Pipe_ContentsCloth',pipe_texture(project,'ClothWater',water,True),.98)
    pipe_texture(project,'ClothWeave',(0.72,0.72,0.72),True)
    result['Lead'] = material('Pipe_Lead', linear('686B73'), .78, .65)
    result['Copper'] = material('Pipe_Copper', linear('A66A44'), .42, .8)
    pipe_texture(project,'CopperBase',linear('A66A44'))
    result['BlackRib'] = material('Pipe_BlackRib', linear('14191C'), .62, .25)
    result['contents'] = material('Pipe_Contents', linear(contract['indicators']['water']['color']), .48)
    result['witness'] = material('Pipe_IdentifierBorder', linear('D5D0BB'), .65)
    return result


def rounded_path(points, radius=.4, steps=16):
    """Tangent circular fillets, reduced only when a segment cannot fit the bend."""
    points = [Vector(p) for p in points]
    out = [points[0]]
    for i in range(1, len(points)-1):
        a, b, c = points[i-1:i+2]
        incoming, outgoing = (b-a).normalized(), (c-b).normalized()
        angle = incoming.angle(outgoing)
        if angle < 1e-5:
            out.append(b)
            continue
        assert angle < math.pi-1e-5, 'A pipe cannot fold back on itself'
        trim = min(radius*math.tan(angle/2), (b-a).length*.49, (c-b).length*.49)
        r = trim/math.tan(angle/2)
        start = b-incoming*trim
        axis = incoming.cross(outgoing).normalized()
        center = start + axis.cross(incoming)*r
        u = (start-center).normalized()
        v = axis.cross(u)
        for k in range(steps+1):
            t = angle*k/steps
            out.append(center+r*(u*math.cos(t)+v*math.sin(t)))
    out.append(points[-1])
    return out


class PipeShapes:
    def __init__(self, materials, contract, lod='near'):
        self.m = materials
        self.c = contract
        self.lod = lod
        self.radial = {'near':32, 'medium':20, 'far':12}[lod]
        self.objects = []
        self.paths = []
        self.ports = []
        self.rib_sections = []
        self.tech_level = int(contract.get('grade',2))
        self.body_role = contract.get('body_role','Copper')

    def mesh(self, name, vertices, faces, mats, indices=None, smooth=False):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([xyz(p) for p in vertices], [], faces)
        mesh.update()
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(ob)
        for m in mats:
            mesh.materials.append(m)
        uv = mesh.uv_layers.new(name='UVMap')
        for face in mesh.polygons:
            if indices:
                face.material_index = indices[face.index]
            face.use_smooth = smooth
            # Planar fallback for plates. Swept pipes override with cylindrical UVs.
            for li in face.loop_indices:
                p = mesh.vertices[mesh.loops[li].vertex_index].co
                uv.data[li].uv = (p.x+p.y*.25, p.z+p.y*.75)
        bm = bmesh.new(); bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh); bm.free()
        if any(m.get('industrial_finish')=='FineConcrete' for m in mats):
            from industrial_finishes import concrete_uv
            concrete_uv(ob,[p for p in mesh.polygons if mats[p.material_index].get('industrial_finish')=='FineConcrete'])
        self.objects.append(ob)
        return ob

    def box(self, name, p, size, role='ForgedIron'):
        x,y,z = p; a,b,c = [v/2 for v in size]
        v = [(x+i*a,y+j*b,z+k*c) for i,j,k in
             [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        ob = self.mesh(name, v, [(0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)], [self.m[role]])
        mod=ob.modifiers.new('Soft manufactured edges','BEVEL'); mod.width=.008; mod.segments=2 if self.lod=='near' else 1
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        return ob

    def beam(self, name, a, b, width=.07, depth=.07):
        a,b=xyz(a),xyz(b)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(a+b)/2)
        ob=bpy.context.object; ob.name=name
        ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
        ob.scale=(width,depth,(b-a).length)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        ob.data.materials.append(self.m['ForgedIron']); self.objects.append(ob)
        return ob

    def tube(self, name, path, outer=None, inner=None, bands=True, role=None, caps=True):
        role = role or self.body_role
        outer = self.c['outer_radius_m'] if outer is None else outer
        inner = self.c['bore_radius_m'] if inner is None else inner
        assert 0 < inner < outer
        # Short axial sections let the contents bands occupy actual shell faces, not
        # z-fighting duplicate cylinders. Radial rings are parallel-transported.
        path=[Vector(p) for p in path]; samples=[path[0]]; traversed=0.0
        for a,b in zip(path,path[1:]):
            length=(b-a).length
            if length<1e-8:continue
            cuts=[]
            if bands:
                for repeat in range(math.floor(traversed)-1,math.ceil(traversed+length)+2):
                    half=self.c['band_width_m']/2; border=self.c['band_border_m'];gap=self.c['gas_band_gap_m']/2
                    for edge in sorted(set((-half-border,-half,-gap,gap,half,half+border))):
                        distance=repeat+edge-traversed
                        if 1e-7<distance<length-1e-7:cuts.append(distance/length)
            samples += [a.lerp(b,t) for t in sorted(cuts)+[1.0]]
            traversed+=length
        n=self.radial; vertices=[]; frames=[]; distances=[0.0]; prev=None
        for j,p in enumerate(samples):
            if j: distances.append(distances[-1]+(p-samples[j-1]).length)
            tangent=(samples[min(j+1,len(samples)-1)]-samples[max(j-1,0)]).normalized()
            side = prev-tangent*prev.dot(tangent) if prev is not None else Vector((0,0,0))
            if side.length < .00001:
                side=tangent.cross(Vector((0,0,1)) if abs(tangent.z)<.9 else Vector((0,1,0)))
            side.normalize(); prev=side; across=tangent.cross(side).normalized();frames.append((side,across))
            for r in (outer,inner):
                vertices += [p+r*(side*math.cos(k*math.tau/n)+across*math.sin(k*math.tau/n)) for k in range(n)]
        faces=[]; ids=[]
        for j in range(len(samples)-1):
            middle=(distances[j]+distances[j+1])/2
            phase=(middle+.5)%self.c['band_repeat_m']-.5
            half=self.c['band_width_m']/2; border=self.c['band_border_m']
            band=1 if bands and abs(phase)<half else 2 if bands and half<=abs(phase)<half+border else 0
            for k in range(n):
                a=j*2*n+k; b=j*2*n+(k+1)%n
                faces += [(a,b,b+2*n,a+2*n),(a+n,a+3*n,b+3*n,b+n)]
                ids += [band,0]
        if caps:
            for j in (0,len(samples)-1):
                for k in range(n):
                    a=j*2*n+k; b=j*2*n+(k+1)%n
                    faces.append((a,a+n,b+n,b));ids.append(0)
        ob=self.mesh(name,vertices,faces,[self.m[role],self.m['contents'],self.m['witness']],ids,True)
        for face in ob.data.polygons:
            face.use_smooth=face.index<2*n*(len(samples)-1)
            for li in face.loop_indices:
                vi=ob.data.loops[li].vertex_index
                ring=vi//(2*n); k=vi%n
                ob.data.uv_layers.active.data[li].uv=(k/n*math.tau*outer, distances[ring])
        if bands:
            for repeat in range(math.ceil(traversed)):
                distance=repeat+self.c['band_width_m']/2
                if distance+.185>traversed-.06:continue
                walked=0
                for a,b in zip(path,path[1:]):
                    length=(b-a).length
                    if walked+length>=distance:
                        self.flow_tip(a+(b-a).normalized()*(distance-walked),(b-a),outer+.0008,path,distance,(samples,frames,distances) if self.c.get("grade",2)>=3 else None);break
                    walked+=length
        if outer==self.c['outer_radius_m'] and inner==self.c['bore_radius_m']:
            self.paths.append({'name':name,'points':[list(p) for p in path], 'outer':outer,'inner':inner})
        return ob

    def cylinder(self, name, a, b, radius, role='WorkingSteel', vertices=None):
        a,b=xyz(a),xyz(b)
        bpy.ops.mesh.primitive_cylinder_add(vertices=vertices or self.radial,radius=radius,depth=(b-a).length,location=(a+b)/2)
        ob=bpy.context.object;ob.name=name;ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
        ob.data.materials.append(self.m[role]);self.objects.append(ob)
        for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4
        return ob

    def sleeve(self,name,p,direction,profile,inner,role):
        """Revolved hollow profile with hard profile breaks and smooth circular walls."""
        p,d=Vector(p),Vector(direction).normalized()
        side=d.cross(Vector((0,0,1)) if abs(d.z)<.9 else Vector((0,1,0))).normalized()
        across=d.cross(side);n=self.radial;v=[];f=[]
        outline=profile+[(profile[-1][0],inner),(profile[0][0],inner)]
        # Separate profile strips preserve hard normals at chamfer shoulders.
        for j in range(len(outline)):
            a,r=outline[j];b,t=outline[(j+1)%len(outline)];base=len(v)
            for distance,radius in [(a,r),(b,t)]:
                v += [p+d*distance+radius*(side*math.cos(k*math.tau/n)+across*math.sin(k*math.tau/n)) for k in range(n)]
            for k in range(n):f.append((base+k,base+(k+1)%n,base+n+(k+1)%n,base+n+k))
        return self.mesh(name,v,f,[self.m[role]],smooth=True)

    def clay_radius(self,x,angle):
        return .09+.0025*math.sin(angle*5+x*19)+.002*math.sin(x*43+angle*3)+.001*math.cos(x*79-angle*11)

    def rough_clay(self,ob,h=.65):
        for v in ob.data.vertices:
            p=v.co;x=p.x;y=p.z-h;z=-p.y;r=math.hypot(y,z)
            if r<.085:continue # Keep the lead interface and bore concentric.
            angle=math.atan2(z,y)
            delta=self.clay_radius(x,angle)-.09
            p.z=h+y*(r+delta)/r;p.y=-z*(r+delta)/r
        ob.data.update()

    def cloth_tie(self,x,h,fabric_knot=True):
        """Gathered fabric ring with an integral pointed top and compact tucked knot."""
        n={'near':64,'medium':48,'far':32}[self.lod];rows={'near':24,'medium':18,'far':12}[self.lod];v=[];f=[]
        for j in range(rows+1):
            along=j/rows
            for k in range(n+1):
                t=k*math.tau/n
                gather=math.exp(-((t-math.pi/2)/.30)**2)
                half=.135*(1-gather)+.028*gather
                tip=.18*max(0,1-min(t,math.tau-t)/(math.pi/2))
                a=x-half+along*(2*half+tip)
                r=self.clay_radius(a,t)+.0035
                v.append((a,h+r*math.cos(t),r*math.sin(t)))
        for j in range(rows):
            for k in range(n):
                a=j*(n+1)+k;f.append((a,a+1,a+n+2,a+n+1))
        wrap=self.mesh('Gathered_pointed_cloth',v,f,[self.m['Cloth']],smooth=True)
        for face in wrap.data.polygons:
            for li in face.loop_indices:
                vi=wrap.data.loops[li].vertex_index
                wrap.data.uv_layers.active.data[li].uv=((vi//(n+1))/rows*2,(vi%(n+1))/n*4)
        mod=wrap.modifiers.new('Woven thickness','SOLIDIFY');mod.thickness=.0015;mod.offset=1
        bpy.context.view_layer.objects.active=wrap;bpy.ops.object.modifier_apply(modifier=mod.name)
        if not fabric_knot:return
        # Two short, overlapping folds each return to the gathered wrap. Their
        # roots lie against the shell; the overlap stands out only at the knot.
        for sign in (-1,1):
            points=[(x-sign*.027,h+.028,.092),(x-sign*.015,h+.012,.116),(x+sign*.013,h-.008,.120),(x+sign*.027,h-.027,.095),(x+sign*.02,h-.040,.090)]
            vertices=[]
            for a,b,c in points:vertices.extend([(a-.015,b,c),(a+.015,b,c)])
            faces=[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(points)-1)]
            fold=self.mesh('Tucked_knot_fold',vertices,faces,[self.m['Cloth']],smooth=True)
            mod=fold.modifiers.new('Fold thickness','SOLIDIFY');mod.thickness=.0015
            bpy.context.view_layer.objects.active=fold;bpy.ops.object.modifier_apply(modifier=mod.name)

    def flow_tip(self,p,direction,radius=.0908,path=None,start=0,sweep=None):
        """Full upper-half arrow, following the pipe curve rather than bridging it."""
        p=Vector(p);d=Vector(direction).normalized();v=[];f=[];n=24;rows=8
        def sample(offset):
            if path is None:return p+d*offset,d
            distance=start+offset;walked=0
            for a,b in zip(path,path[1:]):
                length=(b-a).length
                if walked+length>=distance:return a+(b-a).normalized()*(distance-walked),(b-a).normalized()
                walked+=length
            return path[-1],d
        for j in range(rows+1):
            for i in range(n+1):
                u=-1+2*i/n;angle=u*math.pi/2
                offset=-.006+j/rows*(.006+.18*(1-abs(u)))
                if sweep is not None:
                    points,frames,distances=sweep
                    target=max(0,start+offset)
                    k=next((k for k in range(len(distances)-1) if distances[k+1]>=target),len(distances)-2)
                    t=(target-distances[k])/max(1e-9,distances[k+1]-distances[k])
                    center=points[k].lerp(points[k+1],t)
                    # Match the actual swept shell frame continuously through vertical
                    # elbows; projecting world-up locally flips at the upright tangent.
                    side=frames[k][0].lerp(frames[k+1][0],t)
                    cross=frames[k][1].lerp(frames[k+1][1],t)
                    initial=Vector((0,1,0));sx=initial.dot(frames[0][0]);cx=initial.dot(frames[0][1])
                    norm=math.hypot(sx,cx)
                    sx,cx=(sx/norm,cx/norm) if norm>1e-5 else (1,0)
                    up=side*sx+cross*cx;across=cross*sx-side*cx
                else:
                    center,tangent=sample(offset);up=Vector((0,1,0));up-=tangent*up.dot(tangent)
                    if up.length<.001:up=Vector((0,0,1))
                    up.normalize();across=tangent.cross(up)
                v.append(center+radius*(up*math.cos(angle)+across*math.sin(angle)))
        for j in range(rows):
            for i in range(n):
                a=j*(n+1)+i;f.append((a,a+1,a+n+2,a+n+1))
        ob=self.mesh('Contents_flow_point',v,f,[self.m['contents']],smooth=True)
        for uv in ob.data.uv_layers.active.data:uv.uv=(.1,.10)
        return ob

    def section_ribs(self,path):
        """Exactly three external collars at quarter arc-lengths between joints."""
        points=[Vector(p) for p in path];lengths=[(b-a).length for a,b in zip(points,points[1:])]
        total=sum(lengths)
        section={'path':[list(p) for p in points],'centres':[]};self.rib_sections.append(section)
        for fraction in (.25,.5,.75):
            target=total*fraction;distance=0
            for a,b,length in zip(points,points[1:],lengths):
                if distance+length>=target-1e-7:
                    d=(b-a).normalized();p=a+d*(target-distance)
                    section['centres'].append(list(p))
                    self.sleeve('Black_rib',p,d,[(-.018,.099),(-.012,.111),(.012,.111),(.018,.099)],.089,'BlackRib')
                    break
                distance+=length

    def flange(self, p, direction, name='Flange', outer=.145, bolt_circle=.12):
        p,d=Vector(p),Vector(direction).normalized()
        refined=self.tech_level>=3
        role='SatinSteel' if self.tech_level>=4 else 'WorkingSteel' if refined else 'ForgedIron'
        if self.tech_level>=4:
            self.sleeve(name+'_Chamfer',p,d,[(-.04,outer-.008),(-.031,outer),(-.009,outer),(0,outer-.008)],.089,role)
        else:
            self.tube(name,[p-d*.04,p],outer,.097 if not refined else .089,False,role=role)
            if not refined:self.sleeve('Copper_lap_joint',p,d,[(-.063,.098),(-.008,.098),(-.004,.108),(0,.108)],.089,'Copper')
        self.weld(p-d*(.086 if refined else .048),d,rough=not refined)
        if refined:
            self.tube('Machined_neck',[p-d*.082,p-d*.04],.102,.089,False,role=role)
            self.tube('Gasket_land',[p-d*.004,p],outer*.94,.102,False,role='WorkingSteel')
        # Bolt ring is outside the pipe OD and is clear of the bore.
        side=d.cross(Vector((0,0,1)) if abs(d.z)<.9 else Vector((0,1,0))).normalized()
        across=d.cross(side)
        if self.lod!='far':
            for k in range(8 if self.lod=='near' else 4):
                theta=k*math.tau/(8 if self.lod=='near' else 4)
                q=p+ bolt_circle*(side*math.cos(theta)+across*math.sin(theta))
                self.cylinder(name+'_bolt',q-d*.052,q-d*.036,.013,vertices=6)
                if self.tech_level>=4:
                    self.tube('Stud_washer',[q-d*.055,q-d*.05],.017,.012,False,role='SatinSteel')

    def weld(self,p,direction,rough=True):
        """External bead at the pipe/flange neck; never weld across the mating face."""
        p,d=Vector(p),Vector(direction).normalized()
        side=d.cross(Vector((0,0,1)) if abs(d.z)<.9 else Vector((0,1,0))).normalized()
        across=d.cross(side);n={'near':64,'medium':32,'far':16}[self.lod]
        v=[];f=[]
        for j in range(n):
            a=j*math.tau/n
            radial=side*math.cos(a)+across*math.sin(a)
            ripple=(math.sin(a*13)+.45*math.sin(a*23+.7)) if rough else .1*math.sin(a*20)
            radius=.092+(ripple*.0018 if rough else 0)
            bead=.009+ .0015*ripple if rough else .0035
            offset=.0018*math.sin(a*9) if rough else 0
            for k in range(8):
                t=k*math.tau/8
                v.append(p+radial*(radius+bead*math.cos(t))+d*(offset+bead*math.sin(t)))
        for j in range(n):
            for k in range(8):f.append((j*8+k,j*8+(k+1)%8,((j+1)%n)*8+(k+1)%8,((j+1)%n)*8+k))
        self.mesh('Uneven_weld_bead' if rough else 'Precision_weld_bead',v,f,[self.m['Copper' if rough else 'WorkingSteel']],smooth=True)

    def endpoint(self, name, p, direction, closed=False):
        self.flange(p, direction)
        ob=bpy.data.objects.new('Port_'+name,None);bpy.context.collection.objects.link(ob)
        ob.location=xyz(p);ob['direction']=list(direction);ob['closed']=closed
        self.objects.append(ob);self.ports.append({'id':name,'position':list(p),'direction':list(direction),'closed':closed})

    def saddle(self, x, h, z=0):
        # Matching semicircular seat: lower half annulus touches pipe's lower wall.
        n=(32 if self.lod=='near' else 16) if self.c.get('grade',2)>=4 else (16 if self.lod=='near' else 8); v=[];f=[]
        for end in (-.09,.09):
            for r in (.0905,.119):
                for i in range(n+1):
                    t=math.pi+math.pi*i/n
                    v.append((x+end,h+r*math.sin(t),z+r*math.cos(t)))
        row=n+1
        for i in range(n):
            f += [(i,i+1,2*row+i+1,2*row+i),(row+i,3*row+i,3*row+i+1,row+i+1),
                  (i,row+i,row+i+1,i+1),(2*row+i,2*row+i+1,3*row+i+1,3*row+i)]
        for i in (0,n):f.append((i,2*row+i,3*row+i,row+i))
        if self.c.get('grade',2)>=4:
            # Two bearing lands grip the pipe; the central recess accepts a rib
            # without changing the pipe centreline or the supporting structure.
            v=[];f=[]
            profile=[(-.09,.0905),(-.066,.0905),(-.065,.114),(.065,.114),(.066,.0905),(.09,.0905)]
            for xoff,inner in profile:
                for radius in (inner,.119):
                    for i in range(n+1):
                        t=math.tau*i/n
                        v.append((x+xoff,h+radius*math.sin(t),z+radius*math.cos(t)))
            for j in range(len(profile)-1):
                a=j*2*row;b=(j+1)*2*row
                for i in range(n):
                    f += [(a+i,a+i+1,b+i+1,b+i),(a+row+i,b+row+i,b+row+i+1,a+row+i+1)]
            for j in (0,len(profile)-1):
                a=j*2*row
                for i in range(n):f.append((a+i,a+row+i,a+row+i+1,a+i+1))
        self.mesh('G4_full_bearing_collar' if self.c.get('grade',2)>=4 else 'Curved_saddle',v,f,[self.m['WorkingSteel']],smooth=True)
        self.box('Saddle_foot',(x,h-.137,z),(.24,.05,.24))

    def triangular_cradle(self,x,h,z=0,half_span=.30,base_y=None):
        """Closed triangular frame surrounds a full circular pipe bearing.

        The collar is made by saddle(); radial links meet the collar's outside
        and the triangle edges, leaving both the pipe bore and rib relief clear.
        Compact rack frames fit within the existing 0.6 m row pitch.
        """
        base_y=h-.27 if base_y is None else base_y
        compact=half_span<.29
        apex=h+(.31 if compact else .42 if base_y>=h-.28 else .45)
        width=.05 if compact else .07
        vertices=[Vector((x,base_y,z-half_span)),Vector((x,base_y,z+half_span)),Vector((x,apex,z))]
        centre=Vector((x,h,z))
        for i in range(3):
            a,b=vertices[i],vertices[(i+1)%3]
            self.beam('G4_enclosing_triangle',a,b,width,width)
            # Perpendicular load path to each side; the ends overlap the outer
            # bearing by 1 mm without projecting into its relieved inner wall.
            edge=b-a;q=a+edge*((centre-a).dot(edge)/edge.length_squared)
            radial=(q-centre).normalized()
            self.beam('G4_collar_radial_brace',centre+radial*.118,q,.032,.055)

    def precision_support(self,x,h,z=0):
        self.saddle(x,h,z)
        spread=.30 if h<=2 else .43
        carrier=h-min(.27,h-.38)
        for side in (-1,1):
            zz=z+side*spread
            self.box('Pad',(x,.075,zz),(.38,.15,.38),'FineConcrete')
            self.box('G4_base_plate',(x,.175,zz),(.32,.05,.32))
            self.box('G4_heavy_pillar',(x,(.2+carrier)/2,zz),(.16,carrier-.2,.16))
            if self.lod=='near':
                for dx in (-.115,.115):
                    for dz in (-.115,.115):self.cylinder('G4_anchor',(x+dx,.20,zz+dz),(x+dx,.225,zz+dz),.014,vertices=6)
        self.triangular_cradle(x,h,z,spread,carrier)
        if carrier>.65:
            count=max(1,math.ceil((carrier-.28)/1.4))
            for j in range(count):
                bottom=.28+(carrier-.28)*j/count;upper=.28+(carrier-.28)*(j+1)/count
                # Zigzag bracing in a single plane, attached to the heavier columns.
                a=-spread if j%2==0 else spread
                self.beam('G4_diagonal',(x,bottom,z+a),(x,upper,z-a),.075,.075)

    def support(self,x,h,z=0):
        assert .4<=h<=5, 'Unsupported pipe tier'
        if self.c.get('grade',2)>=4:
            self.precision_support(x,h,z);return
        self.saddle(x,h,z)
        top=h-.162
        # Two braced columns at taller tiers, no pillar through the bore.
        spread=.30 if h<=2 else .43
        for side in (-1,1):
            zz=z+side*spread
            self.box('Pad',(x,.075,zz),(.38,.15,.38),'FineConcrete')
            self.box('Base_plate',(x,.17,zz),(.25,.04,.25))
            self.box('Pillar',(x,(.19+top-.08)/2,zz),(.09,top-.08-.19,.09))
            if self.lod=='near':
                for dx in (-.085,.085):
                    for dz in (-.085,.085):self.cylinder('Anchor',(x+dx,.19,zz+dz),(x+dx,.21,zz+dz),.011,vertices=6)
        self.box('Crosshead',(x,top-.04,z),(.16,.08,2*spread+.15))
        count=max(1,math.ceil((top-.3)/1.4))
        for j in range(count):
            bottom=.26+(top-.36)*j/count; upper=.26+(top-.36)*(j+1)/count
            self.beam('Cross_brace',(x,bottom,z-spread),(x,upper,z+spread),.045,.045)
            # Second diagonal is on the opposite face, not interpenetrating the first.
            self.beam('Cross_brace',(x+.06,bottom,z+spread),(x+.06,upper,z-spread),.045,.045)

    def boolean(self, a, b, operation):
        bpy.context.view_layer.update()
        bpy.context.view_layer.objects.active=a
        mod=a.modifiers.new('True bored junction','BOOLEAN');mod.operation=operation;mod.solver='EXACT';mod.object=b
        bpy.ops.object.modifier_apply(modifier=mod.name)
        self.objects.remove(b);bpy.data.objects.remove(b,do_unlink=True)

    def junction(self, kind,h=.65):
        # Union outer solids, then subtract the union of the bores. Simply crossing
        # two hollow tubes leaves walls inside the fluid path and is forbidden.
        z0=-1 if kind=='cross' else 0
        a=self.cylinder('Bored_'+kind,(-1,h,0),(1,h,0),.09,self.body_role)
        b=self.cylinder('Branch',(0,h,z0),(0,h,1),.09,self.body_role)
        self.boolean(a,b,'UNION')
        inner=self.cylinder('Bore',(-1.02,h,0),(1.02,h,0),.074)
        branch=self.cylinder('Branch_bore',(0,h,z0-.02),(0,h,1.02),.074)
        self.boolean(inner,branch,'UNION');self.boolean(a,inner,'DIFFERENCE')
        a.data.materials.append(self.m['contents']);a.data.materials.append(self.m['witness'])
        # Bands placed on each outer arm, kept away from the central intersection.
        # Subdivide arm surfaces before boolean? Separate painted shell patches here
        # stand 0.5 mm off the iron, with no duplicate coplanar faces.
        for side in [(-1,0,0),(1,0,0),(0,0,1)]+([(0,0,-1)] if kind=='cross' else []):
            d=Vector(side);p=Vector((0,h,0))
            half=self.c['band_width_m']/2; gap=self.c['gas_band_gap_m']/2
            band=self.tube('Contents_patch',[p+d*(.57+t) for t in (-half,-gap,gap,half)],.0905,.0901,False)
            for uv in band.data.uv_layers.active.data:uv.uv.y-=half
            band.data.materials.clear();band.data.materials.append(self.m['contents'])
            for poly in band.data.polygons:poly.material_index=0
            flow=d if side!=(-1,0,0) else -d
            center=p+d*.57
            self.flow_tip(center+flow*half,flow)
            self.endpoint(str(side),p+d,d)
            if self.tech_level>=4:self.section_ribs([p,p+d])
        return a
