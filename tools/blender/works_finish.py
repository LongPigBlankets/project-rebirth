"""Corrugated sheeting, chipped safety paint and machine enamel at the works."""
from math import cos, sin, tau
import numpy as np
from bungalow_finish import write_surface
from refinery_finish import RefineryFinish


def weather_works(out):
    n=512
    y,x=np.mgrid[:n,:n].astype('f')/n
    rng=np.random.default_rng(14081)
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
    grain=field(n)+.6*field(174)
    age=field(5)+.63*field(16)+.35*field(53)+.16*grain
    run=field(57,4)+.57*field(162,6)
    rust=(1+.11*grain+.088*age)[...,None]*[121,66,36]

    # Real-scale parallel ribs, overlapping joints, oxidised washers and runoff.
    pitch=x*20+.018*grain
    flute=.5+.5*np.cos(tau*pitch)
    lap=mask(1.15-84*edge(x*4))
    screw=mask(1.52-64*np.hypot(edge(x*4),edge(y*2)))
    bleed=mask(.55+.72*run+.37*age)*(1-(y*2)%1)**3
    loss=mask(2.66*(age+.39*grain+.53*run+.91*bleed+.71*lap-1.39))
    zinc=(.81+.19*flute+.061*grain-.088*age-.063*run-.27*lap-.47*screw)[...,None]*[148,145,128]
    zinc-=bleed[...,None]*[27,48,68]
    write_surface(out,'works_sheet',4.2,zinc+(rust-zinc)*loss[...,None],
                  16*flute-4*lap+5*screw+.44*grain-2*loss,.49+.32*loss+.069*grain+.076*bleed)

    # Zinc primer and rusty pits at the edges of flakes in safety-yellow enamel.
    wear=age+.38*grain+.43*run
    primer=mask(5.4*(wear-.93))
    chip=mask(4.3*(wear-1.17))
    paint=(1+.042*grain-.069*run-.061*age)[...,None]*[241,175,49]
    paint+=(np.array([113,99,75])-paint)*primer[...,None]
    write_surface(out,'works_yellow',2.31,paint+(rust-paint)*chip[...,None],
                  .24*grain-1.6*primer-1.2*chip,.39+.06*grain+.21*primer+.27*chip)


class WorksFinish(RefineryFinish):
    local=('sheet','yellow')
    maps=[(k,'works_'+k+'_color.png') for k in local]+[
        ('enamel','ruins/walkup_enamel_color.png'),('oxide','ruins/foundry_scale_color.png')]+[
        (k,'ruins/'+path if k in RefineryFinish.local else path)
        for k,path in RefineryFinish.maps if k in ('concrete','brick','alloy','glass')]
    scale={**RefineryFinish.scale,'enamel':.71,'oxide':.79,'sheet':.87,'yellow':.75}

    def __init__(self,shell,parts,growth):
        # The complete machine row is removable. Do not leave its shadow on the floor.
        super().__init__(shell,[part for part in parts if part[0]!='Presses'],growth)

    def configure(self,key,mat,file,paths):
        super().configure(key,mat,file,paths)
        amount={'sheet':.42,'yellow':.23,'oxide':.48,'enamel':.31}
        if key in amount:
            mat.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=amount[key]

    def material(self,c):
        if self.label in self.growth: return 'finish'
        if self.label.startswith('Bricks'): return 'brick'
        if self.label=='Debris' and c in ('645046','8A8071'): return 'sheet'
        if c.startswith('sheet_') or c in ('918579','A79685','847E77','A09B92','988570','B19F83','716C5D'):
            return 'sheet'
        if c in ('E3AC3C','CB8925','B17D27','CE9124','A9712A','BF8731','B78836','BE9043','C08D46','E5B351','DEAF59'):
            return 'yellow'
        if c in ('506957','839481','3A5045','478B83','4C5650'): return 'enamel'
        if c in ('78817A','8B9389','707E79','303836','ABB2A5','637571','394441','303D39',
                 '304442','414847','434542','56605F','6D898B') or c.startswith('wet_'): return 'glass'
        if c.startswith('metal_') or c in ('B9BBB4','767875','8F8672','9B927E'): return 'alloy'
        if c.startswith('oxide_') or c in ('4B4946','8F4D31','282A29','645046','8D482D','B96032','35332F',
                '6C4432','745245','725443','855C45','855730','80513A','A05E38','786451','736050','875633'):
            return 'oxide'
        if self.label.startswith(('Shell','Apron','Yard','Impacts','Collapse','Tracks','Scars')): return 'concrete'
        if c in ('8A8071','B6AA95','C5B8A2','53493E','6F5A48','847767','948674','807668','A59987'): return 'concrete'
        return 'finish'

    def paint(self,key,rgb,poly,pos,uv):
        x,y,z=pos
        if self.label in self.growth:
            uv,tint=super().paint(key,rgb,poly,pos,uv)
            if key=='leaves':
                f=1.36+.23*cos(3.42*z+y)+.19*sin(3*x-y)
                tint=(tint[0]*f*1.19,tint[1]*f,tint[2]*f*.85)
            return uv,tint
        if key=='concrete' and self.label.startswith(('Impacts','YardScars','Tracks')):
            shade=1.86*self.contact(poly,pos)
            return (x/2.8,y/2.8),tuple(c*shade for c in rgb)
        if key not in ('oxide','sheet','yellow','enamel'):
            uv,tint=super().paint(key,rgb,poly,pos,uv)
            if key=='alloy' and self.label=='Presses':
                tint=tuple(c*.69 for c in tint)
            if key=='concrete':
                if self.label in ('Shell','Apron1','Apron2','Yard'):
                    f=.74+.13*cos(.67*x+.32*y)+.091*sin(1.31*x-.71*y)
                else:
                    f=.98+.11*cos(1.12*x+.46*y)+.082*sin(1.74*z-.34*x)
                tint=tuple(c*f for c in tint)
            return uv,tint
        nx,ny,nz=map(abs,poly.normal)
        u=y if nx>max(ny,nz) else x
        v=z if nz<max(nx,ny) else y
        shade=self.contact(poly,pos)*(.61+.39*min(1,z/1.34))
        if key=='sheet':
            if nz>max(nx,ny) and self.label in ('East','West','RoofEast','RoofWest','BentEast','BentWest'):
                u,v=y,x
            uv=(u/4.2,v/4.2)
            rgb=tuple(.47+.92*c for c in rgb)
            shade*=.82+.085*cos(x+y*.46)
        elif key=='yellow':
            uv=(u/2.31,v/2.31)
            if self.label in ('Gantry','Cab','Trolley','Presses'):
                rgb=(1.13,1.08,.94)
            else:
                rgb=(.76,.77,.91)
                shade*=.91+.08*sin(14.7*u)
        elif key=='enamel':
            uv=(u/1.83,v/1.83)
            rgb=(.85,.64,.47) if rgb[1]>.11 else (.52,.54,.5)
        else:
            uv=(u/2.64,v/2.64)
            if rgb[0]>.24 and rgb[1]<.14: rgb=(1.12,.62,.34)
            elif rgb[0]<.035: rgb=(.13,.14,.14)
            else: rgb=tuple(.44+.59*c for c in rgb)
        return uv,tuple(c*shade for c in rgb)
