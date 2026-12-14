"""Surface detail for the five-storey walk-up, including its separated floors."""
from math import sin, cos
import numpy as np
from mathutils.bvhtree import BVHTree
from armouries import Shell
from bungalow_finish import BungalowFinish, write_surface


def weather_walkup(out):
    """Tileable running bond, mineral roof felt and flaking enamel."""
    n=512
    rng=np.random.default_rng(592)
    y,x=np.mgrid[:n,:n].astype('f')/n

    def field(w,h=None):
        h=h or w
        grid=rng.standard_normal((h,w)).astype('f')
        u,v=x*w,y*h
        i,j=u.astype('i'),v.astype('i')
        a,b=u-i,v-j
        p,q=(i+1)%w,(j+1)%h
        return (grid[j,i]*(1-a)+grid[j,p]*a)*(1-b)+(grid[q,i]*(1-a)+grid[q,p]*a)*b

    def mask(a): return np.clip(a,0,1)
    grain=field(n)
    chip=field(130)+grain*.66
    age=field(5)+.63*field(14)+.42*field(37)+.26*chip
    streak=field(52,4)+.4*field(127,7)
    v=y*16+.031*chip
    u=x*8+.5*(np.floor(v)%2)+.018*chip
    gap=np.minimum(np.minimum(v%1,1-v%1),2*np.minimum(u%1,1-u%1))
    bed=mask((gap-.048)*18)
    fired=rng.uniform(.68,1.2,(16,8))[np.floor(v).astype(int)%16,np.floor(u).astype(int)%8]
    clay=fired[...,None]*[133,78,55]
    color=clay*bed[...,None]+(1-bed[...,None])*[106,96,81]
    color*=(1+.09*grain-.086*age-.05*streak)[...,None]
    write_surface(out,'walkup_bond',2.4,color,6*bed+chip*.68,.84+.07*grain)

    # Rain follows the lap joints. Lichen collects in the dampest areas.
    seam=mask((.015-np.minimum(x%0.25,.25-x%0.25))*95)
    moss=mask((age+.41*chip+.52*seam-.45)*2)
    color=(1+.13*grain+.09*age-.39*seam)[...,None]*[66,62,54]
    color+=moss[...,None]*[23,28,1]
    write_surface(out,'walkup_felt',4.8,color,chip*1.22+3*moss-5*seam,.8+.1*grain+.12*moss)

    oxide=mask((age+.45*streak+.31*chip-.93)*3.5)
    color=(1+.07*grain-.12*streak-.08*age)[...,None]*[101,139,119]
    color=color*(1-oxide[...,None])+oxide[...,None]*(1+chip*.17)[...,None]*[118,65,36]
    write_surface(out,'walkup_enamel',1.83,color,.24*chip-1.8*oxide,.47+.39*oxide+.06*grain)


    # Exposed aggregate and branching hairline cracks on old exterior pours.
    pits=mask((field(68)+.53*chip+.53*age-1.23)*3.8)
    damp=mask((field(4)+.55*age+.2*chip-.53)*1.7)
    line=field(4)+.27*field(11)+.08*field(49)+.021*grain
    crack=mask(1.2-abs(line)*26)*mask(1.15+age)
    color=(1+.14*grain+.085*age-.34*pits-.53*crack)[...,None]*[164,153,137]
    color-=damp[...,None]*[51,39,60]
    write_surface(out,'walkup_concrete',2.8,color,.85*chip-3*pits-4*crack,.82+.1*grain-.13*damp)


class ApartmentFinish(BungalowFinish):
    local=('bond','felt','enamel','concrete')
    maps=[(k,'walkup_'+k+'_color.png') for k in local]+[
        (k,('ruins/' if k in ('plaster','brick') else '')+path)
        for k,path in BungalowFinish.maps if k not in ('clay','concrete')]
    scale={**BungalowFinish.scale,'bond':.83,'felt':.66,'enamel':.62}

    def __init__(self,shell,parts):
        self.foundation=any(label=="Footings" for label,_,_ in parts)
        self.init_contact()
        # Floors are separate export groups. Combine all permanent geometry
        # for contact shading so one floor can shade the window below it.
        builders=[shell]+[fn for label,_,fn in parts if not label.startswith(('Bay','Bricks','Blocks'))]
        for level in ('near','medium','far'):
            verts,faces=[],[]
            for build in builders:
                m=Shell(level)
                build(m)
                offset=len(verts)
                verts.extend(m.vertices)
                faces.extend(tuple(offset+i for i in face) for face in m.faces)
            self.fixed[level]=BVHTree.FromPolygons(verts,faces)

    def prepare(self,label,level,mesh):
        self.label=label
        self.tree=self.fixed[level]
        self.last=-1

    def configure(self,key,mat,file,paths):
        super().configure(key,mat,file,paths)
        if key=='enamel':
            mat.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.24

    def material(self,c):
        if c=='wall_E4DECF': return 'plaster'
        if c=='wall_A9705A': return 'bond'
        if self.label.startswith('Bricks') or c in ('AD6241','A15B3E','B7805D'): return 'brick'
        if c in ('64635E','777973','56605F','888A7D','6D898B'): return 'glass'
        if c in ('61928D','75A09A','58847E','73968A','607655'): return 'enamel'
        if c in ('48453E','894A2D'): return 'iron'
        if c=='554F47': return 'felt'
        if c in ('988C7C','BFB199','655F55','756C5A','BDAB93','817767','A7947D','756956','AA9F8F'): return 'concrete'
        if self.label=='Shell' and self.foundation: return 'concrete'
        return 'finish'

    def paint(self,key,rgb,poly,pos,uv):
        x,y,z=pos
        shade=.53+.47*min(1,z/.84)
        if self.label in ('Meadow','Vines','Ledges','Understory'):
            shade*=.63+.21*sin(3*x+4*z)+.14*cos(6*y+2*z)
            if self.label=='Meadow': shade*=.53
            rgb=(rgb[0],rgb[1]*.82,rgb[2]*.55)
        else:
            shade*=self.contact(poly,pos)
            nx,ny,nz=map(abs,poly.normal)
            u=y if nx>max(ny,nz) else x
            v=z if nz<max(nx,ny) else y
            if key=='plaster':
                uv=(u/4.8+.39,v/4)
                shade*=.69+.08*cos(3*x+5*y)+.055*sin(2*z+x)
                shade*=.69+.31*min(1,z/2)
            elif key in ('felt','bond','enamel'):
                span={'bond':2.4,'felt':4.8,'enamel':1.83}[key]
                uv=(u/span,v/(2 if key=='bond' else span))
                rgb=[.91,.86,.78] if key!='enamel' else [.64+.79*c for c in rgb]
                if key=='enamel': shade*=.82+.12*cos(x*7+z)
            elif key=='wood':
                rgb=[.24+.68*c**.46 for c in rgb]
                uv=(u/.92+(poly.index//6%13)*.29,v/3.16)
            elif key in ('iron','concrete'):
                if key=='concrete' and (z<.32 or self.label=='Footings'):
                    shade*=.77+.14*sin(7*x+5*y)

                rgb=[.43+.59*c for c in rgb]
                if key=='concrete':
                    shade*=.64+.09*sin(3*x+7*y)+.07*cos(3*z-y)
                    uv=(u/2.8,v/2.8)
            elif key=='brick':
                uv=(u/1.65,v/1.65)
            elif key=='glass':
                shade*=.49+.13*cos(x*4+z*6)
            else:
                shade*=.49 if self.label.startswith(('Front','Walls')) else .68
        return uv,tuple(c*shade for c in rgb)
