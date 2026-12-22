"""Blender authoring kit for production studies. Metres. Front is -Y, origin at grade."""
from pathlib import Path
from math import pi,tau,cos,sin,atan2,hypot,sqrt,ceil,radians
import math,json,random,sys,os
import bpy
from mathutils import Vector,Matrix,Euler
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from fortification_builder import FortificationMesh,linear
ROOT=HERE.parents[2]
DOC=ROOT/'docs/asset-workflow/reviews/production-module-pass'
ART=ROOT/'art_source/production_pass'
PLAN=json.loads((DOC/'plan.json').read_text())
palette=dict(zincpanel='93969B',zincfold='737579',zincseam='808388',mineralwool='D8B466',silicamat='EFEAE0',reel='FAF7EE',liner='D0B98D',linen='E3D6BC',northlight='887F73',smoked='70695B',bronze='A38B66',clear='B1DFEA',oak='885937',pine='BD8958',wood='A56E43',board='C99A67',old='64452D',end='D5AB74',
 iron='343D40',gun='495255',steel='788790',galv='9DA7A7',silver='C6CCCB',bright='D2D7D5',black='20282B',
 cream='E4DCC6',white='EAEAE3',straw='C99F41',blue='3D6987',navy='28465B',green='537963',power='8D4F38',red='B53D24',
 yellow='E9A619',brass='CE9545',copper='B76B3A',slate='49505B',tile='565962',ash='77767A',
 concrete='9E9B90',paving='B5B0A3',mortar='78746B',brick='994E35',clay='BB6746',stone='998976',rock='776A5C',
 rubber='252828',glass='36505B',lightglass='6E8B92',teal='37CFAF',lamp='FFCB76',cloth='C3A779',grain='E7AD4B',
 crop='6D913A',grass='828954',leaf='3E692F',soil='715137',earth='534130',water='457E88',effluent='64786C',
 leather='87482F',food='D87A2D',wine='702F30',cool='DBF4FF',fuel='BD5A22',paper='E2D6AD',ground='DBD5C9',ember='EB540D')
woodset={'oak','pine','wood','board','old','end'}
metals={'iron','gun','steel','galv','silver','bright','brass','copper','blue','green','straw','red','yellow','navy','power','cream','white'}
matcache={}
def rgb(s):
    return tuple(linear(s[i:i+2]) for i in (0,2,4))
def material(k):
    if k in matcache:return matcache[k]
    name=k.split(':')[0]
    base=rgb(palette.get(name,name))
    scale=float(k.split(':')[1]) if ':' in k else 1.
    m=matcache[k]=bpy.data.materials.new(k)
    m.use_nodes=True
    ns=m.node_tree.nodes; link=m.node_tree.links.new
    def node(n,x,y):
        q=ns.new('ShaderNode'+n);q.location=(x,y);return q
    b=ns.get('Principled BSDF')
    base=tuple(min(1,c*scale) for c in base)
    m.diffuse_color=(*base,1)
    b.inputs['Base Color'].default_value=(*base,1)
    b.inputs['Roughness'].default_value=.74
    if name in ('smoked','bronze','northlight'):
        b.inputs['Metallic'].default_value=.31
        b.inputs['Roughness'].default_value=.145
        return m
    if name=='ember':
        b.inputs['Emission Color'].default_value=(1,.065,.006,1)
        b.inputs['Emission Strength'].default_value=2.9
        return m
    if name in ('teal','lamp','cool'):
        b.inputs['Emission Color'].default_value=(*base,1)
        b.inputs['Emission Strength'].default_value=3
        return m
    if name in ('glass','water','effluent','lightglass'):
        b.inputs['Roughness'].default_value=.17
        b.inputs['Metallic'].default_value=.32
        if name.endswith('glass'):return m
    if name in metals:
        b.inputs['Metallic'].default_value=.72 if name in ('iron','gun','galv','brass','copper','steel','silver','bright') else .32
        b.inputs['Roughness'].default_value=.32 if name in ('silver','bright','brass','copper') else .48
    if name=='ground':return m
    if name in ('paper','cloth'):
        b.inputs['Sheen Weight'].default_value=.2
    if name=='copper':b.inputs['Roughness'].default_value=.47
    if name=='clear':
        t=node('BsdfTransparent',-400,0);mix=node('MixShader',360,80)
        mix.inputs[0].default_value=.023
        link(t.outputs[0],mix.inputs[1]);link(b.outputs[0],mix.inputs[2]);link(mix.outputs[0],ns.get('Material Output').inputs[0])
        b.inputs['Roughness'].default_value=.13
        return m
    coord=node('TexCoord',-1100,160)
    v=coord.outputs['Object']
    if name in woodset:
        st=node('VectorMath',-905,165);st.operation='MULTIPLY'
        st.inputs[1].default_value=(.75,10,12) if name not in ('oak','old') else (12,12,1)
        link(v,st.inputs[0]);v=st.outputs[0]
    n=node('TexNoise',-670,220);n.inputs['Scale'].default_value=3.8 if name not in ('water','paper','cloth') else 21
    n.inputs['Detail'].default_value=6;n.inputs['Roughness'].default_value=.72
    link(v,n.inputs['Vector'])
    ramp=node('ValToRGB',-390,250);link(n.outputs[0],ramp.inputs[0])
    for e,p,f in zip(ramp.color_ramp.elements,(.27,.73),(.31,1.62) if name not in metals else (.53,1.28)):
        e.position=p;e.color=(*[min(1,c*f) for c in base],1)
    if name in ('zincpanel','zincfold','zincseam'):
        # Shallow streaks in coated metal run down the folds of the wall.
        st=node('VectorMath',-904,160);st.operation='MULTIPLY'
        st.inputs[1].default_value=(3.4,3.4,.25)
        link(v,st.inputs[0]);link(st.outputs[0],n.inputs['Vector'])
        b.inputs['Metallic'].default_value=.25
        b.inputs['Roughness'].default_value=.57
        for e,f in zip(ramp.color_ramp.elements,(.83,1.11)):
            e.color=(*[min(1,c*f) for c in base],1)
    if name in ('linen','liner','reel','mineralwool','silicamat'):
        n.inputs['Scale'].default_value=72
        for e,f in zip(ramp.color_ramp.elements,(.83,1.125)):
            e.color=(*[min(1,c*f) for c in base],1)
        b.inputs['Sheen Weight'].default_value=.24
    ao=node('AmbientOcclusion',-388,512);ao.inputs['Distance'].default_value=.48;ao.samples=4
    link(ramp.outputs[0],ao.inputs['Color']);link(ao.outputs[0],b.inputs['Base Color'])
    grit=node('TexNoise',-650,-120);grit.inputs['Scale'].default_value=40;grit.inputs['Detail'].default_value=4
    link(v,grit.inputs['Vector'])
    bump=node('Bump',-360,-130)
    bump.inputs['Strength'].default_value=.38 if name not in metals else .14
    bump.inputs['Distance'].default_value=.001 if name.startswith('zinc') else .002 if name in ('linen','liner','reel','mineralwool','silicamat') else .004 if name in metals else .023
    link(grit.outputs[0],bump.inputs['Height']);link(bump.outputs[0],b.inputs['Normal'])
    return m

def pipe_marker(name, obj, location, axis):
    """Anchor the gameplay connection to the centre of the actual pipe rim."""
    expected = Vector(location)
    ring = [v.co for v in obj.data.vertices
            if abs(v.co[axis] - expected[axis]) < .0001 and (v.co - expected).length < .22]
    assert len(ring) >= 12, name
    center = sum(ring, Vector()) / len(ring)
    assert (center - expected).length < .001, (name, center)
    marker = bpy.data.objects.new('Port_' + name, None)
    marker.location = center
    bpy.context.collection.objects.link(marker)
    return marker


class Studio:
    def __init__(self,key,g):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        matcache.clear()
        self.f=next(f for f in PLAN if f['id']==key)
        self.key=key;self.g=g;self.t=self.f['grades'][g-1][0]
        self.w,self.d,self.h=self.f['plots'][g-1] if 'plots' in self.f else self.f['plot']
        self.accent='straw' if key in ('kitchen','mill','farm','fields','fermentation','preserves') else 'green' if key in ('water','valve','waste','oil') else 'blue'
        self.name=key+'_g'+str(g)
        self.rand=random.Random(self.name)
        self.parts={};self.pivots={};self.group('Plinth')
    def group(self,n,pivot=None):
        self.m=self.parts.setdefault(n,FortificationMesh())
        if pivot is not None:self.pivots[n]=pivot
    def vary(self,k):
        return k+':'+str(self.rand.choice((.77,.91,1,1,1.10,1.20)))
    def box(self,x,y,z,w,d,h,k='steel',cut=0,taper=1):
        assert min(w,d,h)>0,(self.name,x,y,z,w,d,h)
        self.m.block(x,y,z,w,d,h,k,cut,taper)
    def rot(self,x,y,z,w,d,h,k='steel',r=(0,0,0)):
        M=Euler(r).to_matrix(); c=Vector((x,y,z))
        self.m.solid([[c+M@Vector((i*w/2,j*d/2,l*h/2)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for l in (-1,1)],k)
    def beam(self,a,b,w,d=None,k='steel'):
        a,b=Vector(a),Vector(b);v=b-a
        if v.length<.0001:return
        self.rot(*((a+b)/2),w,d or w,v.length,k,v.to_track_quat('Z','Y').to_euler())
    def rod(self,a,b,r,k='silver',n=12,end=None):
        if (Vector(a)-Vector(b)).length>.0001:self.m.post(a,b,r,k,tip=end,sides=n)
    def cyl(self,x,y,z,r,h,k='silver',n=24,top=None):
        self.rod((x,y,z),(x,y,z+h),r,k,n,top)
    def tube(self,pts,r=.055,k='silver',n=12):
        for a,b in zip(pts,pts[1:]):self.rod(a,b,r,k,n)
    def roundpipe(self,pts,r=.08,k='silver',bend=None):
        pts=list(map(Vector,pts));path=[pts[0]]
        for a,b,c in zip(pts,pts[1:],pts[2:]):
            rad=min(bend or 2.25*r,(a-b).length*.43,(c-b).length*.43)
            u,v=b+(a-b).normalized()*rad,b+(c-b).normalized()*rad
            for i in range(8):
                t=i/7;path.append(u*(1-t)**2+b*2*t*(1-t)+v*t*t)
        path.append(pts[-1])
        path=[v for j,v in enumerate(path) if not j or (v-path[j-1]).length>1e-5]
        if len(path)<2:return
        dirs=[(b-a).normalized() for a,b in zip(path,path[1:])]
        tangent=dirs[0]
        u=tangent.orthogonal().normalized()
        rings=[]
        for j,p in enumerate(path):
            d=(dirs[max(0,j-1)]+dirs[min(j,len(dirs)-1)]).normalized()
            if d.length<.5:d=tangent
            u=(tangent.rotation_difference(d)@u).normalized()
            v=d.cross(u)
            rings.append([p+r*(u*cos(i*tau/20)+v*sin(i*tau/20)) for i in range(20)])
            tangent=d
        self.m.solid(rings,k)
    def ring(self,x,y,z,r,t,k='steel',axis='Z',n=32):
        def pt(i):
            a=i*tau/n;u,v=r*cos(a),r*sin(a)
            return (x+u,y+v,z) if axis=='Z' else (x+u,y,z+v) if axis=='Y' else (x,y+u,z+v)
        self.tube([pt(i) for i in range(n+1)],t,k,8)
    def oval(self,x,y,z,a,b,c,k='cloth',n=14):
        self.m.solid([[(x+a*cos(v)*cos(i*tau/n),y+b*cos(v)*sin(i*tau/n),z+c*sin(v)) for i in range(n)] for v in [-1.53+j*3.06/9 for j in range(10)]],k)
    def lamp(self,x,y,z,energy=42,k='lamp'):
        self.cyl(x,y,z,.09,.145,k,12);self.cyl(x,y,z+.14,.19,.12,'gun',16,.07)
        l=bpy.data.lights.new('Work light','POINT');l.energy=energy;l.shadow_soft_size=.45
        l.color=(1,.66,.35) if k=='lamp' else (.9,.95,1)
        o=bpy.data.objects.new('Task lamp',l);bpy.context.collection.objects.link(o);o.location=(x,y,z-.15)
    def place(self,x,y):
        # Position the completed core before extending the lot.
        delta=Vector((x,y,0))
        for part in self.parts.values():
            part.vertices=[Vector(p)+delta for p in part.vertices]
        for label,p in self.pivots.items():self.pivots[label]=Vector(p)+delta
        for ob in bpy.context.scene.objects:ob.location+=delta
    def finish(self):
        total=0
        for title,m in self.parts.items():
            if not m.vertices:continue
            pivot=Vector(self.pivots.get(title,(0,0,0)))
            mesh=bpy.data.meshes.new(title)
            mesh.from_pydata([Vector(p)-pivot for p in m.vertices],[],m.faces)
            lut={}
            for c in dict.fromkeys(m.finishes):
                lut[c]=len(lut);mesh.materials.append(material(c))
            mesh.polygons.foreach_set('material_index',[lut[c] for c in m.finishes]);mesh.update()
            if mesh.validate(verbose=False): raise ValueError('invalid topology '+title)
            mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
            mesh.set_sharp_from_angle(angle=.559)
            o=bpy.data.objects.new(title,mesh);bpy.context.collection.objects.link(o);o.location=pivot
            o['assembly']=title
            if 'enable for exterior' in title:
                o.hide_render=True
                o.hide_set(True)
            if title in self.pivots:o['cycle_cue']=self.f['motion']
            if len(m.faces)<55000 and not any(a in title for a in ('Plants','Leaves','Cable','Joints','Grain')):
                mod=o.modifiers.new('Edge wear','BEVEL');mod.width=.009;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.64
                mod.harden_normals=True
            total+=sum(len(f)-2 for f in m.faces)
        for ob in getattr(self,"extra",[]):
            total+=len(ob.data.loop_triangles)
        return total

def shoot(m,count,out,px=900):
    scene=bpy.context.scene
    scene['model']=m.name;scene['technology']=m.t;scene['cycle']=m.f['motion']
    scene['site']=m.f['ports']
    scene['orders']=json.dumps([oid for oid in m.f['orders'] if m.f['first_grade'][oid]==m.g or (not m.f.get('independent') and m.f['first_grade'][oid]<m.g)])
    scene['first_available']=json.dumps([oid for oid in m.f['orders'] if m.f['first_grade'][oid]==m.g])
    scene['grade']=m.g
    scene['footprint_m']=[m.w,m.d]
    if hasattr(m,'seats'):
        scene['seats_xyz_facing_y']=json.dumps(m.seats)
    if 'beds' in m.f:scene['cultivation_side_m']=m.f['beds'][m.g-1]
    scene['review']=str(DOC.relative_to(ROOT))+'/'+f'{PLAN.index(m.f)+1:02}-{m.key}.md'
    if hasattr(m,'ends'):scene['review']=str(DOC.relative_to(ROOT))+'/process/brief.md'
    scene.unit_settings.system='METRIC';scene.render.engine='CYCLES'
    scene.cycles.samples=9;scene.cycles.max_bounces=3;scene.cycles.use_denoising=True
    scene.render.resolution_x=px;scene.render.resolution_y=int(px*.84)
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    world=bpy.data.worlds.new('Daylight');world.use_nodes=True;scene.world=world
    w=world.node_tree.nodes.get('Background');w.inputs[0].default_value=(.77,.84,.96,1);w.inputs[1].default_value= .46
    sun=bpy.data.lights.new('Afternoon','SUN');sun.energy=2.38;sun.angle=.095;sun.color=(1,.86,.71)
    s=bpy.data.objects.new('Afternoon',sun);bpy.context.collection.objects.link(s);s.rotation_euler=Vector((.52,.69,-1)).to_track_quat('-Z','Y').to_euler()
    span=24 if m.key=='hangar' else max(m.w,m.d)
    for name,pos,power,col in [('Sky softbox',(1.0,-.75,1.35),21,(.91,.96,1)),('Rear bounce',(-.48,.72,.9),18,(1,.89,.72))]:
        l=bpy.data.lights.new(name,'AREA');l.shape='DISK';l.size=span*.97;l.energy=power*span*span;l.color=col
        s=bpy.data.objects.new(name,l);bpy.context.collection.objects.link(s);s.location=Vector(pos)*span
        s.rotation_euler=(-s.location).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.cameras.new('Review');cam.type='ORTHO';cam.clip_end=1500
    camera=bpy.data.objects.new('Review',cam);bpy.context.collection.objects.link(camera);scene.camera=camera
    view=Vector((.495,-1,.407 if m.key not in ('fields','valve','water','waste','farm','data') else .8)).normalized()
    if m.key in ('fermentation','preserves','textiles','leather','maintenance'):view=Vector((.442,-1,.313)).normalized()
    if m.key in ('garage','rail','hangar'):view=Vector((.476,-1,.298) if m.key=='rail' else (.384,-1,.293)).normalized()
    if m.key=='industrial_farm':view=Vector((.199,-1,1.01)).normalized()
    if m.key=='preserves':view=Vector((.501,-1,.213 if m.g==1 else .28)).normalized()
    if m.key=='farm':view=Vector((.619,-1,.537)).normalized()
    if m.key=='fields':view=Vector((.358,-1,.763)).normalized()
    if m.key=='leather':view=Vector((.561,-1,.432)).normalized()
    if m.key=='textiles':view=Vector((.358,-1,.394)).normalized()
    if m.key=='insulation':view=Vector((.489,-1,.379 if m.g==1 else .328)).normalized()
    if m.key=='paper':view=Vector((.401,-1,.361 if m.g==1 else .331)).normalized()
    if m.key=='mill':view=Vector((.59,-1,.53)).normalized()
    if m.key=='kitchen':view=Vector((.276 if m.g==2 else .385 if m.g==1 else -.404,-1,[0,.52,.333,.455][m.g])).normalized()
    if m.key=='maintenance':view=Vector((.435,-1,.427 if m.g<3 else .504)).normalized()
    if m.key=='data':view=Vector((.32,-1,.616)).normalized()
    if m.key=='oil':view=Vector((.458,-1,.465)).normalized()
    if m.key=='waste':view=Vector((.422,-1,.468)).normalized()
    if m.key=='water':view=Vector((.344,-1,.635)).normalized()
    if m.key=='marine':view=Vector((.624,-1,.519)).normalized()
    if m.key in ('rail','marine'):view=Vector((-view.y,view.x,view.z))
    if hasattr(m,'grid'):view=Vector((.47,-1,.69 if m.key!='settling_tank' else .94)).normalized()
    coords=[p for part in m.parts.values() for p in part.vertices]
    for ob in getattr(m,"extra",[]):coords.extend(ob.matrix_world@Vector(v) for v in ob.bound_box)
    def frame(view,full=False):
        view=Vector(view).normalized()
        rot=(-view).to_track_quat('-Z','Y');camera.rotation_euler=rot.to_euler()
        axes=list(zip(*(rot.inverted()@Vector(p) for p in coords)))
        center=rot@Vector([(max(a)+min(a))*.5 for a in axes]);camera.location=center+view*(span*3.5)
        cam.ortho_scale=1.105*max(max(axes[0])-min(axes[0]),(max(axes[1])-min(axes[1]))/.84)
        if m.key=='hangar' and not full:
            center=Vector((-.18,9,3.6))
            camera.location=center+view*(span*3.5)
            cam.ortho_scale=30.5 if view.z<.6 else 32
        return rot,center
    rot,center=frame(view)
    bounds=[[round(min(a),3),round(max(a),3)] for a in zip(*coords)]
    print('BOUNDS',bounds,flush=True)
    for name,part in m.parts.items():
        if part.vertices and min(p[2] for p in part.vertices)<-.001:
            print('BELOW',name,min(p[2] for p in part.vertices),flush=True)
    stage=bpy.data.collections.new('Studio • hide for export');scene.collection.children.link(stage)
    for obj in list(scene.objects):
        if obj.type!='MESH' or '• preview' in obj.name:stage.objects.link(obj);bpy.context.collection.objects.unlink(obj)
    bpy.ops.mesh.primitive_plane_add(size=max(300,span*5),location=(0,0,-.011))
    obj=bpy.context.object;obj.hide_select=True;obj.name='Backdrop';obj.data.materials.append(material('ground'))
    stage.objects.link(obj);bpy.context.collection.objects.unlink(obj)
    for a in bpy.context.screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_distance=span*1.35
            a.spaces.active.region_3d.view_rotation=rot
            a.spaces.active.region_3d.view_location=center
            a.spaces.active.shading.color_type='MATERIAL'
    out.mkdir(parents=True,exist_ok=True)
    scene.render.filepath='//'+m.name+'.png'
    bpy.context.preferences.filepaths.save_version=0
    if hasattr(m,'beam_travel'):scene['beam_travel_rad']=m.beam_travel
    if m.key=='hangar':scene['airstrip_m']=m.f['airstrip']
    if m.key=='marine':scene['ship_slot_m']=m.f['ship_slot']
    if hasattr(m,'window_bays'):scene['window_bays']=json.dumps(m.window_bays)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(m.name+'.blend')),compress=True)
    scene.render.filepath=str(out/(m.name+'.png'))
    bpy.ops.render.render(write_still=True)
    for suffix,direction,masked in getattr(m,'views',[]):
        for obj in scene.objects:
            if obj.name.startswith(masked):obj.hide_render=True
        if suffix=='occupied' and m.key=='maintenance':
            # The imported pickup is a render-only scale reference.
            from garage import pickup
            pickup(m,m.bays[0],m.bay_front+2.451,.112)
        if m.key=='data' and suffix=='exterior':
            bpy.data.objects['Viewing glass'].hide_render=True
            bpy.data.objects['Roof lid • enable for exterior'].hide_render=False
        frame(direction,suffix=='strip')
        if suffix=='workshop':
            camera.location=Vector((0,-2.2,2.42))+Vector(direction).normalized()*span*3.5
            cam.ortho_scale=18.34 if m.key in ('garage','paper') else 12.73 if m.key=='insulation' else 15.76
        if suffix=='workshop' and m.key=='rail':
            camera.location=Vector((7.55,0,4.759))+Vector(direction).normalized()*span*3.5
            cam.ortho_scale=m.d+.4
        if suffix=='bench':
            camera.location=Vector((0,-2.2,2.41))+Vector(direction).normalized()*span*3.5
            cam.ortho_scale=12.13
        if suffix=='berth':
            camera.location=Vector((17,0,27))+Vector(direction).normalized()*span*3.5
            cam.ortho_scale=73
        if suffix=='offices':
            camera.location=Vector((-83,30,17))+Vector(direction).normalized()*span*3.5
            cam.ortho_scale=50
        if suffix=='bridge':
            camera.location=Vector((-54,0,25))+Vector(direction).normalized()*span*3.5
            cam.ortho_scale=68
        if suffix=='windows':
            target,size={'marine':((-97,36,18),45),'rail':((1.96,m.d/2-.89,5.44),13.8),'garage':((7.88,.43,3.661),14.35),'insulation':((3.55,.48,2.81),10.6),'paper':((8.222,0,2.9),14),'textiles':((7.02,.36,3.26),12.5)}.get(m.key,((5.34,-.54,2.23),7.82))
            camera.location=Vector(target)+Vector(direction).normalized()*span*3.5
            cam.ortho_scale=size
        if m.key=='hangar' and suffix in ('workshop','windows'):
            target,size=(((0 if m.g==1 else -1.8,6,2.85),19.1) if suffix=='workshop'
                         else ((10.2,6.6,2.92),9.6) if m.g==1 else ((9.44,5.4,3.01),8.81))
            camera.location=Vector(target)+Vector(direction).normalized()*span*3.5
            cam.ortho_scale=size
        if m.key=='oil' and suffix in ('workshop','windows'):
            if suffix=='workshop':
                target,size=((-2,-.4,7.07),25.9) if m.g==1 else ((.25,-1,6.74),30.9)
            else:
                target,size=((8,6.56,3.7),16.5) if m.g==1 else ((-6,6.4,3.15),15.1)
            camera.location=Vector(target)+Vector(direction).normalized()*span*3.5
            cam.ortho_scale=size
        if m.key=='water' and suffix in ('windows','clarifier','workshop'):
            target,size={
                'windows':((-5,-3.47,2.45),10.07) if m.g==1 else ((-5,-6.47,2.45),13.22),
                'clarifier':((1.5,1.62,2.36),11.64) if m.g==1 else ((-4.8,2.1,2.36),14.38),
                'workshop':((4.66,-3.32,1.59),10.61) if m.g==1 else ((6.36,1.94,1.783),16.1)
            }[suffix]
            camera.location=Vector(target)+Vector(direction).normalized()*span*3.5
            cam.ortho_scale=size
        if m.key=='waste' and suffix in ('windows','workshop','utilities'):
            target,size={
                'windows':((6,2.61,3.66),10.16),
                'workshop':((.579,-1.84,2.776),12.4),
                'utilities':((-6.418,.21,2.419),10.711)
            }[suffix]
            camera.location=Vector(target)+Vector(direction).normalized()*span*3.5
            cam.ortho_scale=size
        if suffix=='yard':
            camera.location=Vector((-40,-5,3))+Vector(direction).normalized()*span*3.5
            cam.ortho_scale=46
        if suffix in getattr(m,'detail_views',{}):
            target,size=m.detail_views[suffix]
            camera.location=Vector(target)+Vector(direction).normalized()*span*3.5
            cam.ortho_scale=size
        scene.render.filepath=str(out/(m.name+'_'+suffix+'.png'))
        bpy.ops.render.render(write_still=True)
    (out/(m.name+'.json')).write_text(json.dumps(dict(id=m.name,tech=m.t,triangles=count,assemblies=len(m.parts)+bool(getattr(m,"extra",[])),bounds=bounds,cycle_parts=list(m.pivots)),indent=2)+'\n')
