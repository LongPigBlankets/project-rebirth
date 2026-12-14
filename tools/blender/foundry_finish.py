"""Kiln-fired masonry and scaled metal for the foundry. All dimensions in metres."""
from math import atan2, cos, sin, tau
import numpy as np
from bungalow_finish import write_surface
from refinery_finish import RefineryFinish


def weather_foundry(out):
    n=512
    y,x=np.mgrid[:n,:n].astype('f')/n
    rng=np.random.default_rng(1373)

    def noise(w,h=None):
        h=h or w
        q=rng.standard_normal((h,w)).astype('f')
        u,v=x*w,y*h
        i,j=u.astype(int),v.astype(int)
        a,b=u-i,v-j
        k,l=(i+1)%w,(j+1)%h
        return (q[j,i]*(1-a)+q[j,k]*a)*(1-b)+(q[l,i]*(1-a)+q[l,k]*a)*b

    def mask(t): return np.clip(t,0,1)
    def edge(t): return np.minimum(t%1,1-t%1)
    grit=noise(n)+.57*noise(187)
    age=noise(5)+.58*noise(13)+.31*noise(41)+.19*grit
    rain=noise(53,4)+.47*noise(167,7)
    # Occasional header courses. Spalling follows worn arrises into the mortar.
    v=y*24+.024*grit
    row=np.floor(v).astype(int)%24
    u=(x*12+.5*(row%2))*(1+(row%6==2).astype(int))+.014*grit
    joint=np.minimum(edge(v),1.93*edge(u))
    chip=mask((age+.49*grit+1.08*mask(1-joint*5)-1.85)*3)
    brick=mask((joint-.042)*22)*(1-.77*chip)
    kiln=rng.uniform(.69,1.24,(24,24))[row,np.floor(u).astype(int)%24]
    clay=kiln[...,None]*[143,88,64]
    mortar=(1+.14*grit)[...,None]*[111,97,77]
    soot=mask((age+.48*rain-.19)*.8)
    salt=mask((noise(9)+.51*grit-1.31)*1.7)
    color=mortar+(clay-mortar)*brick[...,None]
    color*=(1+.092*grit-.087*rain-.42*soot)[...,None]
    color+=salt[...,None]*[31,31,29]
    write_surface(out,'foundry_clinker',3.6,color,7*brick+.81*grit-3*chip,.83+.078*grit-.12*soot)

    # Ragged islands of mill scale break off to reveal pitted, oxidised steel.
    pits=mask(2.3*(grit+.2*age-1.36))
    oxide=mask(2.46*(age+.49*grit+.41*rain-.22))
    bare=(1+.073*grit-.12*rain-.09*age)[...,None]*[115,116,111]
    rust=(1+.14*grit+.12*age-.12*rain)[...,None]*[142,78,43]
    color=(bare+(rust-bare)*oxide[...,None])*(1-.39*pits)[...,None]
    write_surface(out,'foundry_scale',2.64,color,.52*grit-3.2*pits+1.9*oxide,.41+.42*oxide+.17*pits+.073*grit)


class FoundryFinish(RefineryFinish):
    local=('clinker','scale')
    maps=[(k,'foundry_'+k+'_color.png') for k in local]+[
        (k,'ruins/'+path if k in RefineryFinish.local else path)
        for k,path in RefineryFinish.maps if k in ('concrete','brick','alloy','glass')]
    scale={**RefineryFinish.scale,'clinker':.91,'scale':.78}

    def configure(self,key,mat,file,paths):
        super().configure(key,mat,file,paths)
        if key=='scale': mat.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.46

    def material(self,c):
        if self.label in self.growth: return 'finish'
        if self.label.startswith('Bricks') or c.startswith('brick_'): return 'brick'
        if c.startswith('wall_'): return 'clinker'
        if self.label=='Debris' and c=='8A8071': return 'scale'
        if c.startswith('scale_') or c in ('4B4946','8F4D31','282A29','645046','8D482D','B96032'): return 'scale'
        if c in ('78817A','8B9389','56605F','6D898B'): return 'glass'
        if c.startswith('metal_') or c in ('767875','B9BBB4','506957','839481'): return 'alloy'
        if self.label.startswith(('Shell','Apron','Yard','Impacts','Collapse','Tracks')): return 'concrete'
        if c in ('8A8071','B6AA95','C5B8A2','53493E','6F5A48'): return 'concrete'
        return 'finish'

    def paint(self,key,rgb,poly,pos,uv):
        x,y,z=pos
        if self.label in self.growth and key=='leaves':
            uv,tint=super().paint(key,rgb,poly,pos,uv)
            f=1.14+.24*cos(3.64*z+y)+.16*sin(3*x-y)
            return uv,(tint[0]*f,tint[1]*f,tint[2]*f)
        if key=='concrete' and self.label.startswith(('Impacts','YardScars','Tracks')):
            shade=1.92*self.contact(poly,pos)
            return (x/2.8,y/2.8),tuple(c*shade for c in rgb)
        if key not in self.local:
            uv,tint=super().paint(key,rgb,poly,pos,uv)
            if key=='brick' and self.label=='Chimney':
                tint=tuple(.48*c for c in tint)
            if key=='concrete' and self.label in ('Shell','Apron1','Yard'):
                f=.79+.16*cos(.56*x+.41*y)+.086*sin(1.16*x-.72*y)
                tint=tuple(c*f for c in tint)
            return uv,tint
        nx,ny,nz=map(abs,poly.normal)
        u=y if nx>max(ny,nz) else x
        v=z if nz<max(nx,ny) else y
        shade=self.contact(poly,pos)*(.59+.41*min(1,z/1.61))
        if key=='clinker':
            # Distinguish the smoke-blackened supports from the warm infill.
            shade*=.85+.14*cos(.64*x+.72*y)+.11*sin(2*z-.6*x)
            rgb=(.57,.61,.63) if rgb[0]<.2 else (1.06,.99,.91)
            uv=(u/3.6,v/3.6)
            if self.label in ('Chimney','Remains') and nz<.7:
                def angle(p): return atan2(p[1]-11.51,p[0]+18.46)/tau
                a=angle(pos)
                uv=((a+round(angle(poly.center)-a))*4,z/3.6)
                shade*=1-.81*max(0,(z-18)/7.3)**2
            if self.label=='Furnace':
                shade*=.66+.21*min(1,abs(y+3.68)/2)
        else:
            uv=(u/2.64,v/2.64)
            if rgb[0]>.24 and rgb[1]<.14: rgb=(1.06,.54,.29)
            elif rgb[0]<.035: rgb=(.18,.17,.16)
            else: rgb=tuple(.45+.56*c for c in rgb)
            shade*=.91+.083*cos(2.33*z+1.16*y)
        return uv,tuple(c*shade for c in rgb)
