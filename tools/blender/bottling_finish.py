"""Glazed wash-house tiles and rolled stainless vessels on the bottling line."""
from math import atan2, sin, cos, tau
import numpy as np
from bungalow_finish import write_surface
from refinery_finish import RefineryFinish


def weather_plant(out):
    n=512
    y,x=np.mgrid[:n,:n].astype('f')/n
    rng=np.random.default_rng(1257)

    def field(w,h=None):
        h=h or w
        noise=rng.standard_normal((h,w)).astype('f')
        u,v=x*w,y*h
        i,j=u.astype(int),v.astype(int)
        a,b=u-i,v-j
        k,l=(i+1)%w,(j+1)%h
        return (noise[j,i]*(1-a)+noise[j,k]*a)*(1-b)+(noise[l,i]*(1-a)+noise[l,k]*a)*b

    def mask(f): return np.clip(f,0,1)
    def edge(f): return np.minimum(f%1,1-f%1)
    grain=field(n)+.55*field(173)
    damp=field(5)+.55*field(16)+.31*field(55)+.17*grain
    drip=field(53,4)+.51*field(161,6)
    # Square ceramic facing. Missing corners and whole missing tiles expose
    # dark, granular bedding. The same joints carry through the blue courses.
    u,v=x*16,y*16
    gap=np.minimum(edge(u),edge(v))
    tile=rng.uniform(.83,1.07,(16,16))[v.astype(int),u.astype(int)]
    glaze=mask(38*(gap-.021-.008*grain))
    loss=mask((damp+.42*grain+1.05*mask(1-6*gap)-1.96)*4)
    glaze*=1-np.maximum(loss,mask((.844-tile)*100))
    stain=mask(.66*(damp+.56*drip+.32))
    face=(tile+.028*grain-.07*drip-.16*stain)[...,None]*[229,222,203]
    face-=stain[...,None]*[14,19,35]
    bed=(1+.12*grain-.12*stain)[...,None]*[109,100,85]
    write_surface(out,'bottling_tile',4.8,bed+(face-bed)*glaze[...,None],
                  6*glaze+.9*grain*(1-.92*glaze),.91-.56*glaze+.22*stain+.048*grain)

    # Brushing runs around the shell, rust washes down from the lap weld.
    brush=field(4,412)
    weld=mask(1.27-99*edge(y*2))
    lap=mask(1.22-123*edge(x+.5*(y>.5)))
    oxide=mask((drip+.52*damp+.37*grain-.81)*1.8)*(1-(y*2)%1)**1.6
    scale=mask((damp+.32*grain+.27*drip-.84)*1.6)
    steel=(1+.071*brush-.09*drip-.08*damp-.31*weld-.19*lap)[...,None]*[198,191,174]
    steel-=scale[...,None]*[17,30,46]
    steel=steel*(1-oxide[...,None])+oxide[...,None]*[121,65,31]
    write_surface(out,'bottling_steel',3.6,steel,.21*grain+.19*brush+4*weld-2*lap+oxide,
                  .29+.058*brush+.052*grain+.22*scale+.38*oxide)


class BottlingFinish(RefineryFinish):
    local=('tile','steel')
    maps=[(k,'bottling_'+k+'_color.png') for k in local]+[
        (k,'ruins/'+path if k in RefineryFinish.local else path)
        for k,path in RefineryFinish.maps if k not in ('jacket','asphalt','paint')]
    maps.append(('felt','ruins/walkup_felt_color.png'))
    scale={**RefineryFinish.scale,'tile':.86,'steel':.62,'felt':.72}

    def __init__(self,shell,parts,growth,tanks):
        self.axes={f'Vessel{i}':site for i,site in enumerate(tanks)}
        # The conveyor can be stripped independently of the adjacent bays.
        super().__init__(shell,[p for p in parts if p[0]!='Line'],growth)

    def configure(self,key,mat,file,paths):
        super().configure(key,mat,file,paths)
        if key=='steel':
            mat.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.71

    def material(self,c):
        if self.label in self.growth: return 'finish'
        if self.label.startswith('Bricks'): return 'brick'
        if c.startswith('wall_') or c=='53819A': return 'tile'
        if c.startswith('steel_'): return 'steel'
        if c in ('78817A','8B9389','63988C','85AC93','467868','8FCFC3'): return 'glass'
        if c in ('B9BBB4','81766B','92928D') or c.startswith('metal_'): return 'alloy'
        if c=='554F47': return 'felt'
        if c in ('4B4946','8F4D31','282A29','B96032','8D482D','35332F'): return 'iron'
        if c in ('478B83','506957','839481'): return 'alloy'
        if self.label in ('Shell','Impacts0','Remains') or c in ('C5B8A2','8A8071','B6AA95','A39180','BFB49D'):
            return 'concrete'
        return super().material(c)

    def paint(self,key,rgb,poly,pos,uv):
        if self.label=='Impacts0' and key=='concrete':
            # Preserve the charred bands and the dark centres of impact bowls.
            shade=self.contact(poly,pos)
            return (pos[0]/2.8,pos[1]/2.8),tuple(c*1.93*shade for c in rgb)
        if key=='iron':
            uv,colour=super().paint(key,rgb,poly,pos,uv)
            return uv,tuple(min(1,c*f) for c,f in zip(colour,(1.79,1.38,1.16)))
        if key not in ('tile','steel','felt'):
            return super().paint(key,rgb,poly,pos,uv)
        x,y,z=pos
        nx,ny,nz=map(abs,poly.normal)
        u=y if nx>max(ny,nz) else x
        v=z if nz<max(nx,ny) else y
        shade=self.contact(poly,pos)
        if key=='tile':
            uv=(u/4.8,(v-.28)/4.8)
            shade*=(.8+.1*sin(1.43*x+2*y)+.083*cos(z*1.59-y))*(.58+.42*min(1,z/1.63))
            if rgb[2]>rgb[0]: rgb=(.059,.26,.46)
        elif key=='felt':
            uv=(u/4.8,v/4.8)
            rgb=(1.08,1.05,.99)
        else:
            # Roll around the local axis even on the two fallen vessels.
            cx,cy,cz,r,h,t=self.axes[self.label]
            def angle(p):
                return atan2(p[1]-cy,(p[0]-cx)*cos(t)-(p[2]-cz)*sin(t))/tau
            a=angle(pos)
            height=(x-cx)*sin(t)+(z-cz)*cos(t)
            uv=((a+round(angle(poly.center)-a))*round(tau*r/3.6),height/3.6)
            if abs(poly.normal.x*sin(t)+poly.normal.z*cos(t))>.78:
                uv=(((x-cx)*cos(t)-(z-cz)*sin(t))/3.6,(y-cy)/3.6)
            shade*=(.81+.1*sin(21*a+height*.4)+.093*cos(34*a))*(.57+.43*min(1,height/1.3))
        return uv,tuple(c*shade for c in rgb)
