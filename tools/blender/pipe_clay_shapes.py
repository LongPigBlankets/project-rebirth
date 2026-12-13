"""G1 lead-lined earthenware routes; fitted cloth and timber support structures."""
import math
import bpy
from mathutils import Vector
from pipe_shapes import PipeShapes, xyz, textured_material


def add_clay_materials(materials,root):
    image=bpy.data.images.load(str(root/'assets/buildings/storage/timber_storage_Storage_Timber_Color.png'),check_existing=True)
    image=image.copy();image.name='Pipe_G1_AgedTimber';pixels=list(image.pixels)
    for i in range(0,len(pixels),4):
        for k in range(3):pixels[i+k]*=.30
    image.pixels=pixels;image.pack()
    materials['PipeTimber']=textured_material('Pipe_Timber',image,.88,0)
    from industrial_finishes import FINISHES,bind
    from pipe_shapes import material,pipe_texture,linear
    rgb,rough,metal,_=FINISHES['AbrasiveStone']
    materials['String']=textured_material('Pipe_HempString',pipe_texture(root,'HempString',linear('A18B61'),True),.96)
    materials['PipeStone']=bind(material('Pipe_Stone',rgb,rough,metal),root,'AbrasiveStone')


class ClayPipeShapes(PipeShapes):
    def sweep(self,path):
        points=[Vector(p) for p in path];samples=[points[0]];dist=[0.];frames=[]
        for a,b in zip(points,points[1:]):
            n=max(1,math.ceil((b-a).length/({'near':.025,'medium':.045,'far':.08}[self.lod])))
            for i in range(1,n+1):
                p=a.lerp(b,i/n);dist.append(dist[-1]+(p-samples[-1]).length);samples.append(p)
        prev=None
        for i,p in enumerate(samples):
            tangent=(samples[min(i+1,len(samples)-1)]-samples[max(0,i-1)]).normalized()
            up=Vector((0,1,0)) if prev is None else prev.copy()
            up-=tangent*up.dot(tangent)
            if up.length<1e-6:up=Vector((0,0,1))
            up.normalize();across=tangent.cross(up).normalized();frames.append((up,across));prev=up
        def at(s):
            import bisect
            i=max(0,min(len(dist)-2,bisect.bisect_right(dist,s)-1));t=(s-dist[i])/max(1e-9,dist[i+1]-dist[i])
            c=samples[i].lerp(samples[i+1],t);up=frames[i][0].lerp(frames[i+1][0],t).normalized();across=frames[i][1].lerp(frames[i+1][1],t).normalized()
            return c,up,across
        return samples,dist,frames,at

    def tube(self,name,path,outer=None,inner=None,bands=True,role=None,caps=True):
        if role is not None or not bands:
            return super().tube(name,path,outer,inner,False,role or 'Lead',caps)
        samples,dist,frames,at=self.sweep(path);n=self.radial;v=[];f=[]
        for p,s,(up,across) in zip(samples,dist,frames):
            for outside in (True,False):
                for k in range(n):
                    angle=k*math.tau/n;r=self.clay_radius(s,angle) if outside else .079
                    v.append(p+r*(up*math.cos(angle)+across*math.sin(angle)))
        for j in range(len(samples)-1):
            for k in range(n):
                a=j*2*n+k;b=j*2*n+(k+1)%n
                f.extend([(a,b,b+2*n,a+2*n),(a+n,a+3*n,b+3*n,b+n)])
        for j in (0,len(samples)-1):
            for k in range(n):
                a=j*2*n+k;b=j*2*n+(k+1)%n;f.append((a,a+n,b+n,b))
        shell=self.mesh(name+'_rough_clay',v,f,[self.m['Clay']],smooth=True)
        for poly in shell.data.polygons:
            for li in poly.loop_indices:
                vi=shell.data.loops[li].vertex_index;ring=vi//(2*n);angle=vi%n/n*math.tau
                shell.data.uv_layers.active.data[li].uv=(angle*.09,dist[ring])
        super().tube(name+'_lead_lining',path,.079,.074,False,'Lead')
        self.paths.append({'name':name,'points':[list(Vector(p)) for p in path],'outer':.09,'inner':.074})
        # Two-metre clay sections; marker positions leave the support seats bare.
        for s in range(2,math.ceil(dist[-1]),2):
            if s>dist[-1]-.25:continue
            c,up,across=at(s);d=up.cross(across);self.flange(c,d)
        if dist[-1]>.85:
            s=.43 if dist[-1]<1.5 else .65
            while s+.315<dist[-1]-.16:
                self.swept_cloth(s,at);s+=2
        return shell

    def cord(self,name,points):
        """Solid, softly twisted three-ply string, with capped cut ends."""
        points=[Vector(p) for p in points];v=[];f=[];distance=0.;previous=None
        n={'near':12,'medium':8,'far':6}[self.lod]
        for j,p in enumerate(points):
            if j:distance+=(p-points[j-1]).length
            d=(points[min(j+1,len(points)-1)]-points[max(0,j-1)]).normalized()
            up=Vector((1,0,0)) if previous is None else previous.copy();up-=d*up.dot(d)
            if up.length<1e-6:up=Vector((0,1,0));up-=d*up.dot(d)
            up.normalize();side=d.cross(up);previous=up
            for k in range(n):
                t=k*math.tau/n
                r=.0029+(.00035*math.cos(3*t-distance*math.tau/.018) if self.lod=='near' else 0)
                v.append(p+r*(up*math.cos(t)+side*math.sin(t)))
            if j:
                for k in range(n):
                    a=(j-1)*n+k;b=(j-1)*n+(k+1)%n;f.append((a,b,b+n,a+n))
        f.extend([tuple(range(n-1,-1,-1)),tuple((len(points)-1)*n+k for k in range(n))])
        ob=self.mesh(name,v,f,[self.m['String']],smooth=True)
        for face in ob.data.polygons:
            for li in face.loop_indices:
                vi=ob.data.loops[li].vertex_index;ob.data.uv_layers.active.data[li].uv=(vi%n/n,vi//n*.21)
        return ob

    def cloth_tie(self,x,h):
        super().cloth_tie(x,h,fabric_knot=False)
        from pipe_string_knot import reef_binding
        points,_=reef_binding(x,h,self.clay_radius,self.lod)
        self.cord('Continuous_reef_knotted_binding',points)

    def swept_cloth(self,s,at):
        before=len(self.objects);self.cloth_tie(s,0)
        for ob in self.objects[before:]:
            for v in ob.data.vertices:
                # Existing cloth helper already fits the same uneven clay profile.
                p=v.co;c,up,across=at(p.x);v.co=xyz(c+up*p.z+across*(-p.y))
            ob.data.update()

    def flange(self,p,direction,name='Clay_socket',outer=.145,bolt_circle=.12):
        p,d=Vector(p),Vector(direction).normalized()
        ob=self.sleeve('Clay_socket',p,d,[(-.16,.101),(-.125,.118),(-.10,.123),(-.025,.123),(0,.117)],.097,'Clay')
        # Hand-finished socket silhouette; interface stays circular and clear.
        for v in ob.data.vertices:
            q=Vector((v.co.x,v.co.z,-v.co.y))-p;along=q.dot(d);radial=q-d*along
            if radial.length>.11:
                r=radial.length;delta=.0015*math.sin(q.x*71+q.y*41+q.z*53)
                v.co=xyz(p+d*along+radial*(r+delta)/r)
        self.sleeve('Lead_socket_packing',p,d,[(-.016,.103),(-.003,.103),(0,.100)],.079,'Lead')

    def junction(self,kind,h=.65):
        z0=-1 if kind=='cross' else 0
        def rough_arm(a,b):
            a,b=Vector(a),Vector(b);d=(b-a).normalized();up=Vector((0,1,0));across=d.cross(up)
            rows=max(1,math.ceil((b-a).length/.025));n=self.radial;v=[];f=[]
            for j in range(rows+1):
                centre=a.lerp(b,j/rows);distance=(b-a).length*j/rows
                for k in range(n):
                    angle=k*math.tau/n;v.append(centre+self.clay_radius(distance,angle)*(up*math.cos(angle)+across*math.sin(angle)))
            for j in range(rows):
                for k in range(n):
                    a0=j*n+k;b0=j*n+(k+1)%n;f.append((a0,b0,b0+n,a0+n))
            f.extend([tuple(range(n-1,-1,-1)),tuple(rows*n+k for k in range(n))])
            return self.mesh('Rough_cast_clay',v,f,[self.m['Clay']],smooth=True)
        def union(radius,role,pad=0):
            if role=='Clay':
                a=rough_arm((-1,h,0),(1,h,0));b=rough_arm((0,h,z0),(0,h,1))
            else:
                a=self.cylinder('Junction_'+role,(-1-pad,h,0),(1+pad,h,0),radius,role)
                b=self.cylinder('Branch_'+role,(0,h,z0-pad),(0,h,1+pad),radius,role)
            self.boolean(a,b,'UNION');return a
        clay=union(.09,'Clay');interface=union(.079,'Lead',.04);self.boolean(clay,interface,'DIFFERENCE')
        lead=union(.079,'Lead');bore=union(.074,'Lead',.05);self.boolean(lead,bore,'DIFFERENCE')
        # Seat the gathered fabric on the actual union shell, including the
        # hand-finished waviness, rather than fitting against an ideal cylinder.
        from mathutils.bvhtree import BVHTree
        clay.data.calc_loop_triangles()
        tree=BVHTree.FromPolygons([clay.matrix_world@v.co for v in clay.data.vertices],[tuple(t.vertices) for t in clay.data.loop_triangles],all_triangles=True)
        for direction in [(-1,0,0),(1,0,0),(0,0,1)]+([(0,0,-1)] if kind=='cross' else []):
            d=Vector(direction);p=Vector((0,h,0));a,b=(p+d,p) if direction in [(-1,0,0),(0,0,-1)] else (p,p+d)
            _,_,_,at=self.sweep([a,b]);before=len(self.objects);self.swept_cloth(.53 if direction in [(-1,0,0),(0,0,-1)] else .47,at)
            axis=(b-a).normalized()
            for ob in self.objects[before:]:
                for vertex in ob.data.vertices:
                    v=Vector((vertex.co.x,vertex.co.z,-vertex.co.y));centre=a+axis*(v-a).dot(axis);radial=v-centre;r=radial.length;radial.normalize()
                    hit=tree.ray_cast(xyz(centre+radial*.20),xyz(-radial),.20)
                    if hit[0] is not None:
                        target=(hit[0]-xyz(centre)).length+.0035
                        if r<target:vertex.co=xyz(centre+radial*target)
            self.endpoint(str(direction),p+d,d)
        return lead

    def box(self,name,p,size,role='ForgedIron'):
        if role=='FineConcrete':role='PipeStone'
        if role=='ForgedIron' and any(k in name for k in ('post','Pillar','column','Crosshead','crossbeam','chord','bearer')):role='PipeTimber'
        ob=super().box(name,p,size,role)
        if role=='PipeStone':
            # Small dressed fieldstone feet, not poured concrete slabs.
            for v in ob.data.vertices:
                v.co.x-=(v.co.x-p[0])*.04*(.5+.5*math.sin(v.co.z*31+v.co.y*19))
                v.co.y-=(v.co.y+p[2])*.04*(.5+.5*math.sin(v.co.x*29+v.co.z*47))
        return ob

    def beam(self,name,a,b,width=.07,depth=.07):
        ob=super().beam(name,a,b,width,depth)
        if not any(k in name for k in ('Riser','riser')):ob.data.materials[0]=self.m['PipeTimber']
        return ob

    def saddle(self,x,h,z=0):
        before=len(self.objects);super().saddle(x,h,z)
        for ob in self.objects[before:]:
            for slot in ob.material_slots:
                if slot.material==self.m['WorkingSteel']:slot.material=self.m['ForgedIron']
            if ob.name.startswith('Curved_saddle'):
                for v in ob.data.vertices:
                    p=Vector((v.co.x,v.co.z,-v.co.y));dy=p.y-h;dz=p.z-z;r=math.hypot(dy,dz)
                    if r<.10 and r>0:p.y=h+dy*.097/r;p.z=z+dz*.097/r;v.co=xyz(p)

    def support(self,x,h,z=0):
        self.saddle(x,h,z);spread=.30 if h<=2 else .43;top=h-.162
        for side in (-1,1):
            zz=z+side*spread
            self.box('Stone_foot',(x,.075,zz),(.38,.15,.38),'PipeStone')
            self.box('Timber_post',(x,(.15+top-.08)/2,zz),(.16,top-.08-.15,.16),'PipeTimber')
            self.box('Iron_shoe',(x,.19,zz),(.18,.08,.18))
        self.box('Timber_crosshead',(x,top-.04,z),(.18,.08,2*spread+.16),'PipeTimber')
        if top>.65:
            steps=max(1,math.ceil((top-.3)/1.4))
            for j in range(steps):
                a=.28+(top-.4)*j/steps;b=.28+(top-.4)*(j+1)/steps
                self.beam('Timber_brace',(x,a,z-spread),(x,b,z+spread),.08,.08)
