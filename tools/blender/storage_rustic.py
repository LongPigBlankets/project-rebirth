"""Dry Storage G1. Blender metres, entrance toward -Y (Godot +Z)."""
import math
import json
import struct
from pathlib import Path
import random

import bpy
import numpy as np
from mathutils import Vector


def noise_grid(size, columns, rows, rng):
    """Tileable smooth value noise, with separate grain scales along the sheet."""
    values = rng.random((rows, columns))
    x = np.arange(size) * columns / size
    y = np.arange(size) * rows / size
    i, j = x.astype(int), y.astype(int)
    u, v = x % 1, (y % 1)[:, None]
    u, v = u*u*(3-2*u), v*v*(3-2*v)
    a = values[j[:, None], i] * (1-u) + values[j[:, None], (i+1)%columns] * u
    b = values[(j[:, None]+1)%rows, i] * (1-u) + values[(j[:, None]+1)%rows, (i+1)%columns] * u
    return a*(1-v) + b*v


def bind_godot_colours(path):
    """Bind the single authored colour layer to Godot's first vertex colour channel.

    The exporter can place white material colours in COLOR_0 and the named
    mesh layer in COLOR_1 on joined objects with multiple materials.
    """
    path=Path(path)
    data=path.read_bytes()
    length=struct.unpack_from('<I',data,12)[0]
    model=json.loads(data[20:20+length])
    binary_chunk=data[20+length:]
    for mesh in model['meshes']:
        for primitive in mesh['primitives']:
            attributes=primitive['attributes']
            if 'COLOR_1' in attributes:
                attributes['COLOR_0']=attributes.pop('COLOR_1')
            accessor=model['accessors'][attributes['COLOR_0']]
            view=model['bufferViews'][accessor['bufferView']]
            assert accessor['type']=='VEC4' and accessor['normalized']
            fmt={5121:'<4B',5123:'<4H'}[accessor['componentType']]
            start=8+view.get('byteOffset',0)+accessor.get('byteOffset',0)
            stride=view.get('byteStride',struct.calcsize(fmt))
            colours=(struct.unpack_from(fmt,binary_chunk,start+i*stride) for i in range(accessor['count']))
            assert any(min(c[:3])<c[3] for c in colours),mesh['name']
    encoded=json.dumps(model,separators=(',',':')).encode('utf-8')
    encoded+=b' '*(-len(encoded)%4)
    header=struct.pack('<4sIIII',b'glTF',2,20+len(encoded)+len(binary_chunk),len(encoded),0x4e4f534a)
    path.write_bytes(header+encoded+binary_chunk)


class RusticStore:
    def __init__(self, kit, timber, material, image, block, decorate):
        self.kit, self.timber, self.block, self.decorate = kit, timber, block, decorate
        self.stone = material('Storage_SplitSlate_Fieldstone', (.16,.17,.18))
        self.sheet = material('Storage_Salvaged_Sheet', (.24,.22,.18), .79, .32)
        self.fibre = material('Storage_Willow_Linen_Hemp', (.38,.25,.14), .94)
        rng = np.random.default_rng(626)
        size = 512
        broad = noise_grid(size, 14, 5, rng)
        streak = noise_grid(size, 94, 14, rng)
        fine = rng.random((size,size))
        patina = broad*.53 + streak*.29 + noise_grid(size, 35, 36, rng)*.13 + fine*.05
        oxide = np.clip((patina-.51)*8,0,1)[:,:,None]
        metal = np.array([.29,.30,.29])[None,None,:]*(.64+.28*streak+.23*fine)[:,:,None]
        rust = np.array([.23,.090,.040])[None,None,:]*(.33+.95*broad+.42*fine)[:,:,None]
        steel_map = image('Storage_SalvagedSheet_Color', metal*(1-oxide)+rust*oxide)
        cleavage = .79+.21*noise_grid(size, 16, 48, rng)+.12*noise_grid(size, 18, 175,rng)+.06*fine
        slate_map = image('Storage_CleftSlate_Grain', np.repeat(cleavage[:,:,None], 3, axis=2))
        y,x=np.indices((size,size))
        weave=.77+.115*np.cos(x*math.tau/5)+.11*np.cos(y*math.tau/7)+.04*fine
        weave_map=image('Storage_Woven_Grain',np.repeat(weave[:,:,None],3,axis=2))
        self.textures = [steel_map, slate_map, weave_map]
        for mat, tex in [(self.sheet,steel_map),(self.stone,slate_map),(self.fibre,weave_map)]:
            nodes, links = mat.node_tree.nodes, mat.node_tree.links
            colour = nodes.new('ShaderNodeVertexColor'); colour.layer_name='Weathering'
            source = colour.outputs['Color']
            if tex:
                sample = nodes.new('ShaderNodeTexImage'); sample.image=tex
                mix = nodes.new('ShaderNodeMixRGB'); mix.blend_type='MULTIPLY'
                mix.inputs[0].default_value=1
                links.new(sample.outputs['Color'],mix.inputs[1]); links.new(source,mix.inputs[2])
                source=mix.outputs[0]
            links.new(source,nodes.get('Principled BSDF').inputs['Base Color'])

    def mesh(self, name, points, faces, material, colour, axes=(0,2), smooth=False):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(points, [], faces); mesh.update()
        ob = self.parts.obj(name,mesh,material,smooth=smooth)
        uv = mesh.uv_layers.new(name='Grain')
        tint = mesh.color_attributes.new(name='Weathering',type='FLOAT_COLOR',domain='CORNER')
        shift = self.rng.random(), self.rng.random()
        for i,lp in enumerate(mesh.loops):
            p=mesh.vertices[lp.vertex_index].co
            uv.data[i].uv=(p[axes[0]]*.54+shift[0],p[axes[1]]*.53+shift[1])
            tint.data[i].color=(*colour,1)
        return ob

    def plank(self,name,p,d,tint=.66,rotation=None,bevel=.006):
        return self.block(self.parts,name,p,d,lod=self.lod,tint=tint,rotation=rotation,bevel=bevel)

    def shaft(self,name,a,b,r,material=None,colour=None,count=None):
        # Hand-hewn uprights and poles retain slightly unequal faces.
        a,b=Vector(a),Vector(b)
        axis=b-a
        sides=count or self.sides
        u=axis.cross(Vector((0,0,1)))
        if u.length<.0001:u=Vector((1,0,0))
        u.normalize()
        v=axis.normalized().cross(u)
        rr=[r*self.rng.uniform(.94,1.04) for j in range(sides)]
        points=[p+rr[j]*t*(u*math.cos(j*math.tau/sides)+v*math.sin(j*math.tau/sides)) for p,t in [(a,1),(b,.96)] for j in range(sides)]
        faces=[tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
        faces.extend((j,(j+1)%sides,(j+1)%sides+sides,j+sides) for j in range(sides))
        return self.mesh(name,points,faces,material or self.timber,colour or (.65,.54,.43),
                         (0,2) if abs(axis.z)>abs(axis.y) else (0,1))

    def rings(self,name,x,y,z,profile,count,material,colour,irregular=0,smooth=False):
        noise=[self.rng.uniform(1-irregular,1+irregular) for k in range(count)]
        points=[(x+rx*noise[j]*math.cos(j*math.tau/count),y+ry*noise[j]*math.sin(j*math.tau/count),z+h)
                for h,rx,ry in profile for j in range(count)]
        faces=[tuple(reversed(range(count)))]
        for k in range(len(profile)-1):
            for j in range(count):
                a=k*count+j; b=k*count+(j+1)%count
                faces.append((a,b,b+count,a+count))
        faces.append(tuple(range(len(points)-count,len(points))))
        return self.mesh(name,points,faces,material,colour,smooth=smooth)

    def frame(self):
        floor=.35
        for x in [-2.12,0,2.12]:
            for y in [-1.42,.55,2.44]:
                self.rings('Fieldstone_pad',x,y,0,[(0,.27,.25),(.08,.32,.29),(.19,.23,.22)],self.sides,
                           self.stone,(.25,.22,.17),.13)
            self.shaft('Ground_sill',(x,-1.62,.23),(x,2.65,.23),.093)
        count={'near':24,'medium':15,'far':1}[self.lod]
        for j in range(count):
            y=-1.63+(j+.5)*4.29/count
            self.plank('Split_deck',(0,y,floor-.046),(4.57,4.29/count-.004,.092),self.rng.uniform(.59,.81))
        for side in [-1,1]:
            x=side*2.12
            for y in [-1.42,.55,2.44]:
                self.shaft('Hewn_post',(x,y,.18),(x,y,2.49),.16)
                for dy in [-.43,.43]:
                    if -1.5<y+dy<2.5:self.shaft('Knee_brace',(x,y,1.91),(x,y+dy,2.43),.08)
            self.shaft('Wall_plate',(x,-1.72,2.43),(x,2.71,2.43),.127)
        for y in [-1.42,.55,2.44]:
            self.shaft('Tie_beam',(-2.17,y,2.42),(2.17,y,2.42),.125)
            self.shaft('King_post',(0,y,2.46),(0,y,3.77),.117)
            for s in [-1,1]:
                self.shaft('Front_truss_brace',(s*2.12,y,1.91),(s*1.59,y,2.48),.095)
                if self.near:
                    self.shaft('Oak_peg',(s*1.67,y-.16,2.47),(s*1.67,y+.17,2.47),.031,count=8)
            if self.lod!='far':
                for off in [-.085,-.032,.021,.074]:
                    self.rings('Lashing',0,y,2.61+off,[(0,.129,.130),(.030,.129,.130)],10,self.fibre,(.44,.29,.145))
        self.shaft('Ridge_tree',(0,-1.90,3.70),(0,2.78,3.70),.108)
        rafter_stations=[-1.72,-1.09,-.46,.17,.80,1.43,2.06,2.69] if self.near else [-1.72,-.46,.80,2.69]
        for y in rafter_stations:
            for s in [-1,1]:
                self.shaft('Rafter',(s*.045,y,3.74),(s*2.46,y,2.30),.070)
        for s in [-1,1]:
            for x in [.56,1.38,2.21]:
                self.shaft('Roof_purlin',(s*x,-1.81,3.82-x*.60),(s*x,2.73,3.82-x*.60),.048)
        count={'near':23,'medium':13,'far':7}[self.lod]
        for j in range(count):
            x=(j+.5)*4.31/count-2.155
            top=3.72-(abs(x)+2.155/count)*.60
            self.plank('Rear_plank',(x,2.48,(top+floor)/2),(4.31/count-.004,.08,top-floor),self.rng.uniform(.50,.75))
        # Open timber leaves lie against the wings; hinge posts frame the loading aisle.
        for s in [-1,1]:
            self.shaft('Hinge_post',(s*1.29,-1.48,.32),(s*1.29,-1.48,2.45),.12)
            for j in range(6 if self.near else 3):
                n=6 if self.near else 3
                self.plank('Shutter_board',(s*(1.29+(j+.5)*1.28/n),-1.58,1.38),(1.28/n-.007,.067,2.04),self.rng.uniform(.69,.93))
            for z in [.57,2.18]:
                self.plank('Shutter_batten',(s*1.93,-1.64,z),(1.28,.07,.11),.78)
                self.shaft('Wooden_pintle',(s*1.30,-1.64,z-.081),(s*1.30,-1.64,z+.11),.037)
            if self.near:
                self.shaft('Door_head_brace',(s*1.29,-1.47,1.98),(s*.89,-1.47,2.44),.073)
                for x,z in [(1.32,2.45),(1.33,.58),(2.46,2.18)]:
                    self.shaft('Peg_end',(s*x,-1.69,z),(s*x,-1.715,z),.028,count=7)
            a,b=Vector((s*1.37,-1.64,.63)),Vector((s*2.48,-1.64,2.11))
            ob=self.plank('Shutter_diagonal',(a+b)*.5,(.100,.055,(b-a).length),.81)
            ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
        # The ramp rises from a flush toe to the top of the floor, clear of the door swing.
        run,rise=1.28,.30
        slope=math.atan2(rise,run)
        for j in range(6 if self.near else 3):
            n=6 if self.near else 3
            self.plank('Ramp_plank',(-.73+(j+.5)*1.46/n,-2.27,.175),(1.46/n-.004,math.hypot(run,rise),.050),.77,rotation=(slope,0,0))
        for j in range(5):
            f=(j+.38)/5
            self.plank('Ramp_cleat',(0,-2.91+run*f,.046+rise*f),(1.43,.045,.033),.65,rotation=(slope,0,0))
        for x in [-.51,.51]:
            self.shaft('Ramp_bearer',(x,-2.72,.033),(x,-1.66,.263),.037,count=6)

    def roof(self):
        # The projecting butt of each course laps over the head of the course below.
        pitch=.60
        length=4.69
        ridge=3.88
        for s in [-1,1]:
            self.plank('Roof_sarking',(s*1.245,.44,ridge-1.245*pitch-.052),
                       (2.49*math.sqrt(1+pitch*pitch),length,.057),.54,
                       rotation=(0,s*math.atan(pitch),0))
            near=self.near
            rows={'near':12,'medium':9,'far':5}[self.lod]
            columns={'near':15,'medium':3,'far':2}[self.lod]
            for row in range(rows):
                spacing=2.50/rows
                outer=2.50-row*spacing
                inner=max(.012,outer-spacing-.073)
                boundaries=[0]+[min(length,(j+.5*(row%2))*length/columns)
                                for j in range(0 if row%2 else 1,columns)]+[length]
                for left,right in zip(boundaries,boundaries[1:]):
                    left+=.44-length/2+.002;right+=.44-length/2-.002
                    ro=outer+self.rng.uniform(-.016,.016)
                    chip=self.rng.uniform(.021,.056)
                    outline=[(inner,left),(ro-chip*.6,left),(ro,left+chip),
                             (ro+self.rng.uniform(-.018,.012),right-chip),(ro-chip,right),(inner,right)]
                    verts=[(s*x,y,ridge-x*pitch+dz+(x-inner)*.12) for dz in [0,.031] for x,y in outline]
                    n=len(outline)
                    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]
                    if s<0:faces=[tuple(reversed(f)) for f in faces]
                    value=self.rng.uniform(.040,.081)
                    self.mesh('Cleft_slate',verts,faces,self.stone,(value*.83,value*.92,value*1.04),axes=(0,1))
        # Folded pair of narrow stone caps, with overlapped joints along the ridge.
        for s in [-1,1]:
            for j in range(9 if self.near else 4):
                n=9 if self.near else 4
                y0=.44-length/2+j*length/n;y1=y0+length/n+.012
                pts=[(s*x,y,z+dz) for dz in [0,.032] for x,y,z in [(0,y0,3.945),(.159,y0,3.846),(.159,y1,3.839),(0,y1,3.938)]]
                faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
                if s<0:faces=[tuple(reversed(f)) for f in faces]
                self.mesh('Slate_ridge',pts,faces,self.stone,(.066,.076,.086),(0,1))

    def siding(self):
        # Both long walls terminate behind the front post; sheets have no front returns.
        for s in [-1,1]:
            for z in [.45,1.35,2.29]:
                self.plank('Side_girt',(s*2.22,.56,z),(.085,4.00,.102),.51)
            for j in range(6):
                left=-1.425+j*.666
                span=.676
                waves=7
                divisions=waves*{'near':8,'medium':4,'far':2}[self.lod]
                tear=self.rng.randrange(4,divisions-2)
                points=[]
                levels=[.34,.60,1.35,2.30,2.405] if self.near else [.34,2.405]
                for row,z in enumerate(levels):
                    for k in range(divisions+1):
                        along=k/divisions
                        zz=z
                        depth=.028*math.cos(along*waves*math.tau)
                        if row==0:
                            zz+=.015*math.sin(k*1.8+j)
                            if k==tear:zz+=self.rng.uniform(.075,.18);depth+=.027
                            if k==tear+1:depth+=.045
                        points.append((s*(2.31+depth+.002*j),left+span*along,zz))
                width=divisions+1
                faces=[(r*width+k,r*width+k+1,(r+1)*width+k+1,(r+1)*width+k) for r in range(len(levels)-1) for k in range(divisions)]
                if s<0:faces=[tuple(reversed(f)) for f in faces]
                mat=self.sheet if self.lod!='far' else self.stone
                shade=self.rng.uniform(.67,.98)
                rgb=(shade,shade,shade) if self.lod!='far' else (.24,.14,.10)
                self.mesh('Corrugated_salvage',points,faces,mat,rgb,axes=(1,2))
                if self.near:
                    for h in [.46,1.35,2.30]:
                        for k in [1,4,7]:
                            y=left+(k-.5)*span/waves
                            self.shaft('Sheet_fastener',(s*2.289,y,h),(s*2.315,y,h),.018,self.stone,(.13,.091,.062),6)

    def goods(self):
        # A low rack across the back, visible above the ramp through the open door.
        height=.74
        for x in [-1.74,0,1.74]:
            for y in [1.36,2.08]:self.shaft('Rack_leg',(x,y,.35),(x,y,height),.063)
        for j in range(4):
            self.plank('Rack_plank',(0,1.37+.216*j,height),(3.78,.21,.08),.71)
        mat=self.stone if self.lod=='far' else self.fibre
        # Return rack down the east wall brings the sacks into the doorway light.
        if self.lod!='far':
            self.plank('Side_dunnage',(1.48,.34,height),(.92,1.77,.09),.78)
            for yy in [-.45,1.09]:
                for xx in [1.13,1.83]: self.plank('Side_rack_leg',(xx,yy,.53),(.10,.10,.39),.64,bevel=0)
        else:
            self.plank('Side_dunnage',(1.48,.34,height),(.92,1.77,.09),.78)
        for x,y,scale in [(1.49,-.19,.82),(1.46,.49,.98),(.28,1.53,.74)]:
            profile=[(0,.22,.19),(.08,.35,.27),(.35,.38,.29),(.63,.30,.25),(.82,.098,.085),(.88,.083,.079),(.96,.14,.11)]
            self.rings('Tied_sack',x,y,height+.04,[(h*scale,rx*scale,ry*scale) for h,rx,ry in profile],self.sides+2,mat,(.55,.41,.25),.10,True)
            if self.lod!='far':
                self.rings('Hemp_tie',x,y,height+.04+.844*scale,[(0,.11*scale,.095*scale),(.032,.11*scale,.095*scale)],10,mat,(.24,.15,.076))
        if self.near:
            for level in range(2):
                z=.88+.19*level
                for j in range(5-level):
                    y=1.47+.11*j+.04*level
                    self.shaft('Bundled_stock',(-1.68,y,z),(-.59,y,z),.070,self.fibre,(.48,.31,.14),8)
                for x in [-1.49,-.77]:
                    self.plank('Bundle_binding',(x,1.68,z+.075),(.038,.47-level*.09,.034),.46,bevel=0)
        for x,y,z,r,h in [(-.24,1.85,.78,.33,.48),(.91,1.84,.78,.279,.38)]:
            self.rings('Lidded_basket',x,y,z,[(0,r*.78,r*.78),(.07,r*.88,r*.88),(h,r,r),(h+.047,r*.96,r*.96),(h+.079,r*.50,r*.50)],
                       self.sides+4,mat,(.28,.143,.052),.018)
            count={'near':12,'medium':5,'far':0}[self.lod]
            for k in range(count):
                f=(k+.5)/count
                rr=r*(.81+.21*min(1,2*f))
                self.rings('Willow_weft',x,y,z+f*h,[(0,rr,rr),(.018,rr+.007,rr+.007)],self.sides+4,mat,(.42,.225,.085))
            if self.near:
                for j in range(10):
                    a=j*math.tau/10
                    self.shaft('Willow_upright',(x+r*.8*math.cos(a),y+r*.8*math.sin(a),z+.015),
                               (x+r*1.024*math.cos(a),y+r*1.024*math.sin(a),z+h),.013,mat,(.34,.17,.060),5)

    def build(self,lod):
        self.lod=lod;self.near=lod=='near'
        self.sides={'near':12,'medium':8,'far':6}[lod]
        self.rng=random.Random(701)
        random.seed(701)
        col=bpy.data.collections.new('STORAGE_'+lod.upper())
        bpy.context.scene.collection.children.link(col)
        self.parts=self.kit(col)
        self.frame()
        self.siding()
        self.roof()
        self.goods()
        return col
