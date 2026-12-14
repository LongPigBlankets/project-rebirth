"""Shared industrial finishes at the scale of the 10 m machine shop."""
from math import sin, cos
from refinery_finish import RefineryFinish
from factory_weathering import CLAY, SLABS, DUST

class ShopFinish(RefineryFinish):
    local=()
    maps=[(k,'ruins/'+path if k in RefineryFinish.local else path)
          for k,path in RefineryFinish.maps if k in ('concrete','brick','alloy','glass')]
    maps += [(k,'ruins/'+name+'_color.png') for k,name in (
        ('clay','bungalow_clay'),('bond','foundry_clinker'),
        ('scale','foundry_scale'),('enamel','walkup_enamel'))]
    scale={**RefineryFinish.scale,'clay':.82,'bond':.84,'scale':.77,'enamel':.64}

    def configure(self,key,mat,file,paths):
        super().configure(key,mat,file,paths)
        if key=='scale':
            mat.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.5

    def material(self,c):
        if self.label in self.growth: return 'finish'
        if self.label.startswith('Bricks') or c.startswith('brick_'): return 'brick'
        if c.startswith('wall_'): return 'bond'
        if c.startswith('clay_') or c in CLAY: return 'clay'
        if c in ('47725C','73947A','506957','57765F'): return 'enamel'
        if c in ('78817A','8B9389','56605F','6D898B'): return 'glass'
        if c.startswith('metal_') or c in ('96968B','767875','B9BBB4','839481','615E55','898781','706355',
                                         'AD623C','D5894C','B96032','8D482D'): return 'alloy'
        if c in ('4B4946','8F4D31','282A29','8F4836','A15337','497687'): return 'scale'
        if c in ('97412A','AD6443','9A573C','7B422D','9F543C','AF6444','A95E3B','BD6847','8E412E'): return 'brick'
        if c in SLABS+DUST or c in ('8A8071','B6AA95','968C7F','665E53','6F5A48','53493E'): return 'concrete'
        if self.label.startswith(('Impacts','Scars')): return 'concrete'
        return 'finish'

    def paint(self,key,rgb,poly,pos,uv):
        x,y,z=pos
        if key=='concrete' and self.label.startswith('Impacts'):
            # Preserve the charred centre instead of lifting its black point.
            shade=1.72*self.contact(poly,pos)
            return (x/2.8,y/2.8),tuple(c*shade for c in rgb)
        if key not in ('clay','bond','scale','enamel'):
            uv,tint=super().paint(key,rgb,poly,pos,uv)
            if key=='wood' and rgb[1]>rgb[0]:
                # Old green wash over the vertical grain of the sliding door.
                return uv,(.59*tint[0],1.57*tint[1],1.34*tint[2])
            if key=='leaves':
                f=1.1+.26*cos(3.4*z+y)+.18*sin(3*x-y)
            elif key=='concrete' and z<.26:
                f=.72+.15*cos(2.3*x+.31*y)+.09*sin(2.83*y)
            else: return uv,tint
            return uv,tuple(c*f for c in tint)
        nx,ny,nz=map(abs,poly.normal)
        u=y if nx>max(ny,nz) else x
        v=z if nz<max(nx,ny) else y
        shade=self.contact(poly,pos)*(.56+.44*min(1,z/1.23))
        if key=='bond':
            uv=(u/3.12,(v-.24)/3.12)
            rgb=(.48,.47,.45) if rgb[0]<.2 else (1.12,1.03,.93)
            shade*=.94+.13*cos(1.82*u+.47*v)+.08*sin(4*z-y)
        elif key=='clay':
            uv=(u/1.65,v/1.65)
            shade*=1.43+.34*cos(x*3.1+y*.84)+.27*sin(y*4-z)
            rgb=(rgb[0]*.86,rgb[1]*1.14,rgb[2]*1.27)
        elif key=='enamel':
            uv=(u/1.47+.34,v/1.47)
            rgb=(1.03,.99,.78) if rgb[1]>.25 else (.57,.62,.42)
            shade*=.89+.13*sin(x*7+z*2)
        else:
            uv=(u/1.52,v/1.52)
            if rgb[0]<.034: rgb=(.16,.15,.14)
            elif rgb[0]>.22: rgb=(1.09,.54,.32)
            elif rgb[2]>.17: rgb=(.32,.69,.96)
            else: rgb=(.54,.51,.46)
        return uv,tuple(c*shade for c in rgb)
