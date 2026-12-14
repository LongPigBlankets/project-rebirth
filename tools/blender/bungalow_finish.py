"""Surface maps and fixed-shell contact shading for the detached bungalow."""
from math import cos, sin, sqrt
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def write_map(out,name,channels):
    h,w,_=channels.shape
    image=bpy.data.images.new(name,width=w,height=h,alpha=False)
    if not name.endswith('color'):
        image.colorspace_settings.name='Non-Color'
    rgba=np.ones((h,w,4),dtype='f')
    rgba[:,:,:3]=np.clip(channels,0,1)
    image.pixels.foreach_set(rgba.ravel())
    image.file_format='PNG'
    image.filepath_raw=str(out/(name+'.png'))
    image.save()
    bpy.data.images.remove(image)


def weather(out,kind,n):
    """Tileable worn render, soft-fired brick and lichen on clay. Heights in mm."""
    rng=np.random.default_rng(183+n+(79 if kind=="brick" else 0))
    y,x=np.mgrid[:n,:n].astype('f')/n

    def noise(w,h=None):
        h=h or w
        field=rng.standard_normal((h,w)).astype('f')
        u,v=x*w,y*h
        i,j=u.astype('i'),v.astype('i')
        a,b=u-i,v-j
        p,q=(i+1)%w,(j+1)%h
        return (field[j,i]*(1-a)+field[j,p]*a)*(1-b)+(field[q,i]*(1-a)+field[q,p]*a)*b

    grain=noise(n)
    grit=noise(n//3)+grain*.57
    patina=noise(6,5)+.53*noise(15)+.31*noise(48)+.17*grit
    stain=noise(88,6)*.58+noise(22,4)+grit*.23
    def mask(t): return np.clip(t,0,1)
    if kind=='plaster':
        # Running bond under a broken lime coat. The mortar is recessed.
        width=4.8
        v=y*32+.032*grit
        u=x*16+.5*(np.floor(v)%2)+.019*grit
        bed=mask((np.minimum(np.minimum(v%1,1-v%1),2*np.minimum(u%1,1-u%1))-.052)*21)
        bond=rng.uniform(.69,1.25,(32,16))[np.floor(v).astype(int)%32,np.floor(u).astype(int)%16]
        brick=bed[...,None]*bond[...,None]*[148,78,48]+(1-bed[...,None])*[92,82,67]
        coat=mask((.76-patina+.17*stain)*9)
        edge=mask(1.2-np.abs(patina-.17*stain-.76)*4)
        color=brick*(1-coat[...,None])+coat[...,None]*[185,166,136]
        color*=(1+.091*grit-.097*stain-.25*edge-.12*mask(noise(12)+.35*grit))[...,None]
        height=grit*.67+coat*12+(1-coat)*bed*6
        rough=.83+.086*grit-.07*stain
    else:
        width=1.65
        # A mottled, neutral base lets adjacent hand-laid bricks age differently.
        clay=kind=='clay'
        spots=mask((patina+.39*grit-.73)*2.4)
        fleck=mask((grit+patina*.3-1.37)*3)
        color=(1+.087*patina+.095*grit+.064*stain-.13*fleck)[...,None]*[191,184,167]
        if clay:
            color=color*(1-spots[...,None])+spots[...,None]*[136,153,74]
        height=.51*grit+.94*spots+.46*noise(25)-1.56*fleck
        rough=.78+.11*grit+.12*spots
    write_surface(out,"bungalow_"+kind,width,color,height,rough)


def write_surface(out,name,width,color,height,rough):
    """Encode millimetre relief and the glTF green roughness channel."""
    n=height.shape[0]
    dx,dy=[(np.roll(height,1,a)-np.roll(height,-1,a))*(.0005*n/width) for a in (1,0)]
    normal=np.stack((dx,dy,np.ones_like(dx)),axis=-1)/np.sqrt(1+dx*dx+dy*dy)[...,None]
    orm=np.ones_like(color)
    orm[:,:,1]=rough
    for suffix,data in [('color',color/255),('normal',.5+.5*normal),('roughness',orm)]:
        write_map(out,name+'_'+suffix,data)


class BungalowFinish:
    local=('plaster','clay','brick')
    maps=[(k,'bungalow_'+k+'_color.png') for k in ('plaster','clay','brick')]+[
        ('concrete','storage/storage_g3_FineConcrete_color.png'),
        ('iron','steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron_color.png'),
        ('glass','fortification/fortification_g3_weathering.png')]
    scale={'wood':.54,'concrete':.66,'iron':.75,'plaster':.78,'clay':.59,'brick':.67}
    def __init__(self,out):
        for k in self.local:
            weather(out,k,1024 if k=='plaster' else 512)
        self.init_contact()

    def init_contact(self):
        self.fixed={}
        self.rays=[]
        for i in range(16):
            z=sqrt((i+.5)/16)
            r=sqrt(1-z*z)
            self.rays.append((r*cos(2.4*i),r*sin(2.4*i),z))

    def configure(self,key,mat,file,paths):
        tree=mat.node_tree
        bs=tree.nodes.get('Principled BSDF').inputs
        if key=='glass':
            bs['Roughness'].default_value=.19
            bs['IOR'].default_value=1.52
        if key=='iron':
            bs['Metallic'].default_value=.63
        if key not in self.scale: return
        bs['Roughness'].default_value=1
        for suffix in ('normal','roughness'):
            name=file.name.rsplit('_',1)[0]+'_'+(suffix.title() if key=='wood' else suffix)+'.png'
            path=file.with_name(name)
            tex=tree.nodes.new('ShaderNodeTexImage')
            tex.image=bpy.data.images.load(str(path),check_existing=True)
            tex.image.colorspace_settings.name='Non-Color'
            tex.image.pack()
            paths[path.stem]=str(paths[file.stem].rsplit('/',1)[0]+'/'+name) if key not in self.local else name
            if suffix=='normal':
                tex.location=(-800,-650)
                node=tree.nodes.new('ShaderNodeNormalMap')
                node.inputs['Strength'].default_value=self.scale[key]
                node.location=(-430,-650)
                tree.links.new(tex.outputs['Color'],node.inputs['Color'])
                tree.links.new(node.outputs['Normal'],bs['Normal'])
            else:
                tex.location=(-800,-345)
                split=tree.nodes.new('ShaderNodeSeparateColor')
                split.location=(-430,-345)
                tree.links.new(tex.outputs['Color'],split.inputs[0])
                tree.links.new(split.outputs[1],bs['Roughness'])

    @staticmethod
    def material(c):
        if c in ('78817A','8B9389','4C7267','84916A'): return 'glass'
        if c=='454748': return 'iron'
        if c=='B0A28C': return 'concrete'
        return c.partition('_')[0] if '_' in c else 'finish'

    def prepare(self,label,level,mesh):
        # Exclude removable contents and vegetation from the occluder set.
        self.label=label
        if label=='Shell':
            self.fixed[level]=BVHTree.FromPolygons([p.co for p in mesh.vertices],
                                                   [p.vertices[:] for p in mesh.polygons])
        self.tree=self.fixed[level]
        self.last=-1

    def contact(self,poly,pos):
        if self.last!=poly.index:
            self.last=poly.index
            n=poly.normal.copy()
            t=n.orthogonal().normalized()
            b=n.cross(t)
            self.directions=[t*a+b*c+n*d for a,c,d in self.rays]
            self.center=poly.center.copy()
        origin=Vector(pos).lerp(self.center,.09)+poly.normal*.019
        blocked=0
        for ray in self.directions:
            distance=self.tree.ray_cast(origin,ray,1.38)[3]
            if distance is not None:
                blocked+=1-distance/1.38
        return max(.21,1-.92*blocked/len(self.rays))

    def paint(self,key,rgb,poly,pos,uv):
        x,y,z=pos
        shade=.64+.36*min(1,z/.61)
        if key=='leaves':
            shade*=.69+.24*sin(3*x+4*z)+.12*cos(6*y+2*z)
            rgb=[rgb[0]*.94,rgb[1]*.85,rgb[2]*.63]
            if self.label=='Meadow': shade*=.43
        elif self.label=='Meadow':
            shade*=.54
        elif self.label in ('Shell','Salvage'):
            shade*=self.contact(poly,pos)
            nx,ny,nz=map(abs,poly.normal)
            u=y if nx>max(ny,nz) else x
            v=z if nz<max(nx,ny) else y
            if key=='plaster':
                uv=(u/4.8+.39,v/4)
                shade*=.8 if y<0 or z>2.62 else .63
                # Runoff beneath exposed edges and soil splashes at the foot.
                shade*=.71+.21*min(1,abs(z-.23)*1.21)+.053*sin(x*9+y*4)
            if key=='wood':
                # Long grain and individual boards. Lift the old timber tints
                # before multiplying by the already dark workshop texture.
                rgb=[.27+.69*c**.46 for c in rgb]
                j=(poly.index//6%13)*.29
                uv=(v/.88+j,u/3.28) if nz>.6 else (u/.92+j,v/3.16)
                if z<.3: shade*=.74+.13*sin(x*4+y*11)
            if key=='concrete':
                shade*=.62+.18*sin(5*x+2*y)+.15*cos(18*x-y)
            if key in ('clay','brick'):
                uv=(u/1.65,v/1.65)
                if key=='clay':
                    shade*=.74+.12*sin(4*x+1.3*y)+.09*cos(8*y-x)
                else:
                    shade*=.79+.07*sin(8*z)
            if key in ('concrete','iron'):
                shade*=.56 if key=='concrete' else .96
                rgb=[.55+.41*c for c in rgb]
            if key=='finish':
                shade*=.65
        return uv,tuple(c*shade for c in rgb)
