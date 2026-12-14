"""Weathered coatings, rolled steel, paving and baked contact at the refinery."""
from math import atan2, cos, sin, tau, radians
import numpy as np
from apartment_finish import ApartmentFinish
from bungalow_finish import write_surface


def weather_refinery(out):
    """All channels share the same tiled abrasion, oxidation and runoff masks."""
    n=512
    y,x=np.mgrid[:n,:n].astype('f')/n
    rng=np.random.default_rng(4026)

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
    grit=field(n)+field(140)*.6
    stain=field(5)+.6*field(13)+.28*field(42)+.19*grit
    run=field(45,4)+.47*field(130,6)+.29*field(210,3)
    weld=mask(1.25-116*edge(y*2))
    seam=mask(1.12-116*edge(x+.5*(y>.5)))
    # Streaks from welds and thin chips opening up at the lips of the plates.
    bleed=mask((run+.48*stain+.9)*.65)*(1-(y*2)%1)**2
    chip=mask((stain+.34*grit+.51*run+.74*weld-1.58)*3.8)
    oxide=(1+.12*grit+.15*stain)[...,None]*[115,62,33]
    base=(1+.035*grit-.08*stain-.087*run-.23*weld-.14*seam)[...,None]*[210,203,187]
    base-=bleed[...,None]*[37,57,77]
    color=base*(1-chip[...,None])+oxide*chip[...,None]
    write_surface(out,'refinery_jacket',4.8,color,.32*grit-2.4*chip+5*weld-3*seam,.51+.27*chip+.15*bleed+.063*grit)

    brush=field(4,395)
    tarnish=mask((stain+.37*run-.79)*1.8)
    band=mask(1.3-104*edge(y*3))
    color=(1+.046*grit+.062*brush-.075*run-.17*tarnish-.19*band)[...,None]*[192,191,181]
    color-=tarnish[...,None]*[6,19,35]
    write_surface(out,'refinery_alloy',3.6,color,.24*grit+.19*brush+2.8*band,.32+.065*grit+.24*tarnish+.056*brush)

    # Neutral flecks let tints on the rack steel and handrails show through.
    wear=mask((stain+.36*grit+.34*run-.89)*2.8)
    color=(1+.063*grit-.093*stain-.055*run-.36*wear)[...,None]*[205,200,185]
    write_surface(out,'refinery_paint',2.2,color,.4*grit-2.3*wear,.46+.35*wear+.078*grit)

    fracture=mask(1.33-27*abs(field(4)+.32*field(11)+.08*field(47)+.019*grit))*mask(stain+.96)
    chip=mask((grit-1.12)*1.49)
    oil=mask((field(5)+.34*stain-.85)*2.4)
    color=(1+.13*grit+.064*stain-.29*chip-.53*fracture-.32*oil)[...,None]*[101,97,91]
    write_surface(out,'refinery_asphalt',6.2,color,1.35*grit-3*chip-9*fracture,.88+.11*grit-.47*oil)


class RefineryFinish(ApartmentFinish):
    local=('jacket','alloy','paint','asphalt')
    maps=[(k,'refinery_'+k+'_color.png') for k in local]+[
        (k,'ruins/'+path if k=='concrete' else path)
        for k,path in ApartmentFinish.maps if k in ('concrete','brick','iron','glass')]
    scale={'alloy':.54,'jacket':.68,'paint':.73,'asphalt':.78,'wood':.54,
           'concrete':.72,'brick':.64,'iron':.83}
    centres={'Tank0':(-24.6,-15.6,6),'Tank1':(-15.04,-15.6,6),
             'Column0':(-18,2,4),'Column1':(-24,11,3),'Column2':(-24,-2,3),'Column3':(-15,16,3)}

    def __init__(self,shell,parts,growth):
        super().__init__(shell,parts)
        self.growth={label for label,_ in growth}

    def prepare(self,label,level,mesh):
        super().prepare(label,level,mesh)
        if label in self.growth: return
        # Average normals along the rolls, never across a flange or a box edge.
        mesh.set_sharp_from_angle(angle=radians(40))
        mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))

    def configure(self,key,mat,file,paths):
        super().configure(key,mat,file,paths)
        bs=mat.node_tree.nodes.get('Principled BSDF').inputs
        if key in ('jacket','alloy','paint'):
            bs['Metallic'].default_value={'jacket':.18,'alloy':.73,'paint':.32}[key]
        if key in ('leaves','grass','finish'): bs['Roughness'].default_value=.86

    def material(self,c):
        if c.startswith('metal_') or c in ('8697A4','8999A4','ABB7C1'): return 'alloy'
        if self.label.startswith('Bricks'): return 'brick'
        if self.label in self.growth: return 'finish'
        if c in ('325565','628494','465153'): return 'glass'
        if c in ('554A3D','635B4C','51463D','584E46'): return 'finish'
        if c in ('1762AC','173D66','FFBC23'): return 'paint'
        if c in ('F2F2ED','D6CFBF','A69987','BBAE9D','73645A','6F6257','443F3D'): return 'jacket'
        if c in ('27313A','7D462A','AA6436','433C34'): return 'iron'
        if c in ('585858','696866','77746E'): return 'asphalt'
        if self.label in ('Shell','Bases') or self.label.startswith(('Wall','Scree')): return 'concrete'
        if c in ('B4AFA8','867C72','786F67','746E67','A59987','807668','8A8071'): return 'concrete'
        return 'finish'

    def paint(self,key,rgb,poly,pos,uv):
        x,y,z=pos
        if self.label in self.growth:
            light=.67+.17*cos(2.6*x+z)+.14*sin(4*y+2*z)
            if self.label in ('Meadow','Drifts','Roadside','Verges','RoofBeds','Paving'):
                light*=.74 if key=='leaves' else .8
            if key=='grass':
                light*=1.59
                rgb=(rgb[0],rgb[1]*1.11,rgb[2]*1.17)
            light*=.72+.28*min(1,z/.78)
            return uv,(rgb[0]*light,rgb[1]*light*.82,rgb[2]*light*.55)
        shade=(.68+.32*min(1,z/.92))*self.contact(poly,pos)
        nx,ny,nz=map(abs,poly.normal)
        u=y if nx>max(ny,nz) else x
        v=z if nz<max(nx,ny) else y
        if key in ('jacket','alloy'):
            span=4.8 if key=='jacket' else 3.6
            uv=(u/span,v/span)
            if self.label in self.centres and nz<.47:
                cx,cy,repeats=self.centres[self.label]
                # Unwrap around each cylindrical wall, keeping the UV seam
                # outside the current face even where the angle crosses pi.
                a=atan2(y-cy,x-cx)/tau
                mid=atan2(poly.center.y-cy,poly.center.x-cx)/tau
                uv=((a+round(mid-a))*repeats,z/span)
            if key=='alloy':
                rgb=[c*.85+.094 for c in rgb]
                shade*=.86+.09*cos(2.5*z+.4*y)
            else:
                shade*=.65+.105*cos(2*x+.9*y)+.069*sin(z*2.1+x)
                shade*=.68+.32*min(1,z/2.5)
        elif key=='paint':
            uv=(u/2.2,v/2.2)
            shade*=.75+.09*sin(x*3+y+2*z)
            if rgb[0]>.7: rgb=(1.23,.65,.067)
            else: rgb=(.026+.031*rgb[2],.04+.68*rgb[1],.043+.75*rgb[2])
        elif key=='iron':
            uv=(u/1.8,v/1.8)
            rgb=[.085+1.48*c for c in rgb]
            if self.label.startswith(('Tank','Column')): rgb=[.18+.86*c for c in rgb]
        elif key=='glass':
            shade*=.76+.17*cos(2*z+4*y)
            if self.label=='Yard': rgb=(.053,.06,.058)
        elif key=='concrete':
            uv=(u/2.8,v/2.8)
            rgb=[.35+.77*c for c in rgb]
            shade*=.8+.093*sin(x*2+y*1.5)+.09*cos(z*3-y)
        elif key=='asphalt':
            uv=(u/6.2,v/6.2)
            rgb=(.87,.86,.84) if self.label=='Shell' else (1.03,1.,.95)
        elif key=='wood':
            uv=(u/.92+(poly.index//6%13)*.29,v/3.16)
            rgb=[.23+.71*c**.46 for c in rgb]
        elif key=='brick':
            uv=(u/1.65,v/1.65)
            shade*=1.38
        else:
            shade*=.69
        return uv,tuple(c*shade for c in rgb)
