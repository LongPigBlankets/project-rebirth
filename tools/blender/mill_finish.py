"""Woven cotton and patinated sheet metal for the three northlight bays."""
from math import atan2, cos, sin, tau
import numpy as np
from bungalow_finish import write_surface
from shop_finish import ShopFinish

SHAFT_Y=-4.99
ROLL_Y,ROLL_Z=SHAFT_Y-1.61,1.12


def weather_mill(out):
    n=512
    y,x=np.mgrid[:n,:n].astype('f')/n
    rng=np.random.default_rng(862)
    def field(w,h):
        samples=rng.standard_normal((h,w)).astype('f')
        u,v=x*w,y*h
        i,j=u.astype(int),v.astype(int)
        a,b=u-i,v-j
        k,l=(i+1)%w,(j+1)%h
        return ((1-b)*((1-a)*samples[j,i]+a*samples[j,k])+
                b*((1-a)*samples[l,i]+a*samples[l,k]))
    def mask(q): return np.clip(q,0,1)
    def edge(q): return np.minimum(q%1,1-q%1)
    grit=field(n,n)
    age=field(5,5)+.53*field(16,14)+.23*field(53,41)+.12*grit
    # Alternating warp and weft, broken yarn and narrow oil stains.
    warp=tau*(x*58+.041*field(33,4))
    weft=tau*(y*58+.029*field(3,36))
    interlace=np.cos(warp*.5)*np.cos(weft*.5)
    yarn=np.where(interlace>0,np.cos(warp),np.cos(weft))
    crease=field(96,3)+.55*field(219,5)
    stain=mask((age+.37*crease-1.18)*1.52)
    cloth=(1+.061*grit+.086*yarn+.085*crease+.055*age)[...,None]*[206,192,161]
    cloth-=stain[...,None]*[71,84,81]
    write_surface(out,'mill_cotton',.88,cloth,.51*yarn+.28*grit+.89*crease,.91+.05*grit-.13*stain)

    # Runoff down the slope starts at the corroded lock seams and washers.
    streak=field(67,4)+.37*field(182,8)
    seam=mask(1.25-76*edge(4*x))
    washer=mask(1.51-45*np.hypot(edge(4*x),edge(2*y)))
    drip=mask(.77+.89*streak+.48*age)*(1-(2*y)%1)**3
    rust=mask((age+.39*grit+.39*streak+.67*seam+drip-1.21)*3.1)
    zinc=(1+.084*grit-.083*streak-.074*age-.27*seam-.54*washer)[...,None]*[121,150,137]
    zinc-=drip[...,None]*[18,46,56]
    oxide=(1+.13*grit+.13*age)[...,None]*[139,75,44]
    rib=mask(1.09-37*edge(4*x))
    write_surface(out,'mill_zinc',4.24,zinc+(oxide-zinc)*rust[...,None],
                  14*rib+6*washer+.54*grit-2*rust,.46+.36*rust+.075*grit+.08*drip)


class MillFinish(ShopFinish):
    local=('cotton','zinc')
    maps=[(k,path) for k,path in ShopFinish.maps if k!='clay']+[
        ('plaster','ruins/bungalow_plaster_color.png'),
        ('cotton','mill_cotton_color.png'),('zinc','mill_zinc_color.png')]
    scale={**ShopFinish.scale,'cotton':.65,'zinc':.81,'plaster':.89}

    def configure(self,key,mat,file,paths):
        super().configure(key,mat,file,paths)
        inputs=mat.node_tree.nodes.get('Principled BSDF').inputs
        if key=='zinc': inputs['Metallic'].default_value=.38
        if key=='cotton': inputs['Sheen Weight'].default_value=.17

    def material(self,c):
        if self.label in self.growth: return 'finish'
        if self.label.startswith('Bricks'): return 'brick'
        if c in ('wall_F2E7CC','wall_F5ECDC'): return 'plaster'
        if c.startswith('zinc_'): return 'zinc'
        if c.startswith('yarn_') or c=='DACBB4': return 'cotton'
        if c in ('46565A','739497','7C9A99','657D7F'): return 'glass'
        if c in ('3A514D','587062','768C75','4B6263','587A74'): return 'enamel'
        if c in ('847F6F','B06B39','C9814F','99A5A0'): return 'alloy'
        if c in ('685947','504539'): return 'scale'
        if c in ('985F47','AA7253','B8916F','CB9266','9E653F','A46136'): return 'brick'
        if c in ('B4A38B','A59987','736959','5B554D','807668'): return 'concrete'
        return super().material(c)

    def paint(self,key,rgb,poly,pos,uv):
        x,y,z=pos
        if key not in ('cotton','zinc','plaster','glass'):
            uv,col=super().paint(key,rgb,poly,pos,uv)
            if key=='enamel' and rgb[1]<.1: col=tuple(c*.59 for c in col)
            return uv,col
        nx,ny,nz=map(abs,poly.normal)
        u=y if nx>max(ny,nz) else x
        v=z if nz<max(nx,ny) else y
        shade=self.contact(poly,pos)*(.59+.41*min(1,z/1.42))
        if key=='cotton':
            uv=(u/.88,v/.88)
            if self.label.startswith('Fabric') and nx<.55:
                # Unwrap the horizontal bolts about their cores. Place the
                # seam between polygons so the weave never reverses direction.
                loose=self.label=='Fabric4'
                cy,cz=(-6.96,.727) if loose else (ROLL_Y,ROLL_Z)
                a=atan2(z-cz,y-cy)/tau
                mid=atan2(poly.center.z-cz,poly.center.y-cy)/tau
                uv=(x/.88,5*(a+round(mid-a)))
            rgb=tuple(.39+.67*c for c in rgb)
            shade*=.78+.082*cos(5*x+z)
        elif key=='zinc':
            uv=(y/4.24,x*1.111/4.24)
            rgb=tuple(.47+.98*c for c in rgb)
            shade*=.91+.1*sin(.93*x+1.2*y)+.08*cos(2.41*z-.75*y)
        elif key=='plaster':
            uv=(u/4.8+.39,(v-.24)/4.)
            rgb=(1.04,1.05,1.07)
            shade*=.91+.095*sin(x*2.13+y*.31)+.087*cos(v*4-u*.93)
            shade*=.69+.31*min(1,z/2.7)
        else:
            shade*=.53+.23*cos(x*2+y*5+z*2)
        return uv,tuple(c*shade for c in rgb)
