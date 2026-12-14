"""Materials for reinforced concrete towers. Both designs share the same maps."""
from math import sin, cos
import numpy as np
from apartment_finish import ApartmentFinish
from bungalow_finish import write_surface

PANEL='panel_EFE5CE'
BLOCK='block_B4B2A8'
SCREEN='screen_CB713D'
SLAB='988C7C'
TRIM='BFB199'
IRON='48453E'
RUST='894A2D'
FELT='625E52'
GLASS='496061'
PANES=(GLASS,'39494D','607777','404949','374346','2A3131')
DUST=('B7B1A3','807F79','756F67','555450','A7A59E',SLAB)


def weather_tower(out):
    n=512
    y,x=np.mgrid[:n,:n].astype('f')/n
    rng=np.random.default_rng(24021)

    def field(w,h=None):
        h=h or w
        q=rng.standard_normal((h,w)).astype('f')
        u,v=x*w,y*h
        i,j=u.astype(int),v.astype(int)
        a,b=u-i,v-j
        k,l=(i+1)%w,(j+1)%h
        return (q[j,i]*(1-a)+q[j,k]*a)*(1-b)+(q[l,i]*(1-a)+q[l,k]*a)*b

    def mask(t): return np.clip(t,0,1)
    def edge(t): return np.minimum(t%1,1-t%1)
    grit=field(n)+field(147)*.75
    stain=field(5)+.51*field(19)+.27*field(51)+.19*grit
    rain=field(36,4)+.51*field(122,6)+.23*grit
    # CMU infill with 400 x 200 mm nominal modules and recessed bedding.
    v=y*16+.013*grit
    u=x*8+(np.floor(v)%2)*.5+.007*grit
    bed=mask(28*(np.minimum(edge(v),2*edge(u))-.028))
    tone=rng.uniform(.77,1.1,(16,8))[np.floor(v).astype(int)%16,np.floor(u).astype(int)%8]
    pores=mask((grit-1.24)*1.6)
    color=(.49+bed*(tone-.49)+.08*grit-.11*stain-.11*pores)[...,None]*[155,151,139]
    write_surface(out,'tower_block',3.2,color,bed*7+.95*grit-2*pores,.85+.07*grit)

    # Large cast wall panels. Bleed from joints, tie recesses, rust runs and
    # chipped cover appear at the same height as the actual floor plates.
    joint=mask(1.45-145*np.minimum(edge(x*2),edge(y*2)))
    tie=mask(1.6-37*np.hypot(edge(x*4+.5),edge(y*4+.5)))
    runs=mask((rain*.58+stain*.47+.8*np.cos(y*4*np.pi)-.38)*1.1)
    fracture=mask(1.2-23*abs(field(5)+.28*field(13)+.067*field(56)+.017*grit))*mask(stain+.82)
    chip=mask((stain+.36*rain+.22*grit-1.24)*4.1)
    tone=1+.07*grit-.24*runs-.36*joint-.38*tie-.28*chip-.47*fracture
    color=tone[...,None]*[196,190,172]-runs[...,None]*[7,16,23]
    height=.82*grit-7*joint-6*tie-4*fracture-9*chip
    write_surface(out,'tower_panel',6,color,height,.78+.1*grit+.09*chip)

    # Painted metal cassettes remain a narrow accent around the lift shaft.
    seam=mask(1.42-58*np.minimum(edge(x*2),edge(y*2)))
    rust=mask((stain+.6*rain+.26*grit+.51*seam-1.11)*2.2)
    color=(1+.066*grit-.15*rain-.48*seam-.31*rust)[...,None]*[194,102,56]
    write_surface(out,'tower_screen',2.4,color,.38*grit-5*seam-1.9*rust,.53+.32*rust+.07*grit)


class TowerFinish(ApartmentFinish):
    local=('block','panel','screen')
    maps=[(k,'tower_'+k+'_color.png') for k in local]+[
        (k,'ruins/'+path if k in ('concrete','felt') else path)
        for k,path in ApartmentFinish.maps if k in ('concrete','felt','iron','glass')]
    scale={'panel':.78,'block':.85,'screen':.7,'wood':.54,'iron':.8,'felt':.63,'concrete':.7}

    def configure(self,key,mat,file,paths):
        super().configure(key,mat,file,paths)
        if key=='screen':
            mat.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.27

    def material(self,c):
        if '_' in c: return c.partition('_')[0]
        if c in (IRON,RUST): return 'iron'
        if c in PANES or c in ('85948E','7E958A','697F77','819489','66847D','637E77'): return 'glass'
        if c==FELT: return 'felt'
        if c in DUST or c in (TRIM,'DACDB6','AC9F8A','928671','867866','928570','605748','8A8071'):
            return 'concrete'
        if self.label.startswith('Heap'): return 'concrete'
        return 'finish'

    def paint(self,key,rgb,poly,pos,uv):
        x,y,z=pos
        shade=.54+.46*min(1,z/.88)
        if self.label in ('Vines','Ledges','Tendrils','Meadow','Understory') or key in ('leaves','grass'):
            shade*=.64+.19*sin(2*x+3*z)+.16*cos(5*y+z)
            if self.label=='Meadow': shade*=.51
            if self.label=='Roof' and key=='leaves': shade*=1.36
            return uv,(rgb[0]*shade,rgb[1]*shade*.79,rgb[2]*shade*.5)
        shade*=self.contact(poly,pos)
        nx,ny,nz=map(abs,poly.normal)
        u=y if nx>max(ny,nz) else x
        v=z if nz<max(nx,ny) else y
        if key=='panel':
            uv=((u+2)/6,(v-.88)/6)
            shade*=.68+.09*sin(2.3*x+3.7*y+z*.44)+.07*cos(1.61*z+y)
            shade*=.69+.31*min(1,z/3)
        elif key=='screen':
            uv=((u+2.1)/2.4,(v-.68)/3)
            rgb=(.72,.75,.71)
            shade*=.79+.19*cos(x*4+y*3+z*.78)
        elif key=='block':
            uv=(u/3.2,(v-.88)/3.2)
            rgb=(.86,.85,.83)
            shade*=.83+.09*sin(3*u+z)
        elif key=='felt':
            uv=(u/4.8,v/4.8)
            rgb=(.82,.81,.77)
        elif key=='concrete':
            uv=(u/2.8,v/2.8)
            rgb=[.31+.82*c for c in rgb]
            shade*=.75+.105*sin(3*x+4*y+z)+.08*cos(z*3.14-y)
            if self.label.startswith('Blocks'):
                rgb=(1.34,1.32,1.24)
                shade=.89*self.contact(poly,pos)
        elif key=='iron':
            rgb=[.24+.99*c for c in rgb]
        elif key=='wood':
            uv=(u/.84+(poly.index//6%13)*.29,v/3.16)
            rgb=[.23+.71*c**.46 for c in rgb]
        elif key=='glass':
            shade*=.67+.22*cos(2*z+3*x)+.13*sin(y+1.6*z)
            # Dust gathers at the glazing beads. Balustrades catch more sky.
            if y<-5.7:
                shade*=.72+.12*cos(4*x+z)
                rgb=(rgb[0]*1.03,rgb[1]*.87,rgb[2]*.78)
            else:
                shade*=.8+.38*min(1,(z-.68)%3)
        else: shade*=.62
        return uv,tuple(shade*c for c in rgb)
