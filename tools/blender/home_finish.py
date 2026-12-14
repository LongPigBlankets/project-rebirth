"""Detached homes use the same finishes as the bungalow and residential blocks."""
from math import sin, cos
from apartment_finish import ApartmentFinish


class HomeFinish(ApartmentFinish):
    local=()
    scale={**ApartmentFinish.scale,'slate':.72,'cloth':.59,'scale':.74,'alloy':.48,'panel':.8}
    shared={'plaster':'bungalow_plaster','brick':'bungalow_brick','bond':'walkup_bond',
            'slate':'bungalow_clay','felt':'walkup_felt','cloth':'mill_cotton',
            'enamel':'walkup_enamel','concrete':'walkup_concrete','scale':'foundry_scale',
            'panel':'tower_panel','alloy':'refinery_alloy'}

    def __init__(self,number,shell):
        self.number=number
        keys={2:('brick','bond','plaster','slate','cloth','enamel'),
              3:('brick','bond','plaster','felt','cloth','enamel'),
              4:('panel','scale','alloy','enamel'),
              5:('panel','scale','alloy','cloth','felt','enamel')}[number]
        self.maps=[(k,'ruins/'+self.shared[k]+'_color.png') for k in ('concrete',*keys)]
        self.maps.extend((k,p) for k,p in ApartmentFinish.maps if k in ('iron','glass'))
        # Only the permanent shell contributes to baked ambient contact.
        super().__init__(shell,[])

    def configure(self,key,mat,file,paths):
        super().configure(key,mat,file,paths)
        inputs=mat.node_tree.nodes.get('Principled BSDF').inputs
        if key=='scale': inputs['Metallic'].default_value=.4
        if key=='alloy': inputs['Metallic'].default_value=.7

    def material(self,c):
        if self.label not in ('Shell','Salvage'): return 'finish'
        if '_' in c and not c.startswith('wall_'): return c.split('_')[0]
        if c.startswith('wall_'): return 'plaster' if self.number<4 else 'panel'
        if c in ('78817A','8B9389','809492','849490'): return 'glass'
        if c in ('454748','BA9250'): return 'iron'
        if c in ('B0A28C','776C60','847E75','AFA79A','A39785','A59D89'): return 'concrete'
        if c in ('768358','71958A','829C87'): return 'enamel'
        if self.number==2:
            if c in ('934F37','9F5036','994F37'): return 'bond' if self.label=='Shell' else 'brick'
            if c in ('B46443','8C573F'): return 'brick'
            if c in ('535555','5C5A56','484B4E','6F6862','5C6061'): return 'slate'
            if c in ('836754','C5AC82','61727D','947756','536774'): return 'cloth'
        if self.number==3:
            if c in ('B09A6A','AC8B5F','B9A070','BA9866','B99F70','AC895D','AD8354','A88C5F'): return 'bond'
            if c in ('994F37','B46443','8C573F','BB9867'): return 'brick'
            if c in ('938C63','747345','6D7151','71784A'): return 'plaster'
            if c in ('BA8B48','68533E'): return 'cloth'
            if c in ('BCB6A4','A34A32','AA873C','808545'): return 'iron'
        if self.number==4:
            if c in ('45494D','505052','929DA2','83919B','929FA5','B6B4AB','4B5459'): return 'alloy'
            if c=='2C4059': return 'glass'
            if c=='777D78': return 'scale'
        if self.number==5:
            if c=='C8C1B2': return 'panel'
            if c=='77716A': return 'felt'
            if c in ('AA9074','68533E'): return 'cloth'
            if c in ('BBB8A9','B7B2A7'): return 'alloy'
            if c=='875439': return 'scale'
        return 'finish'

    def paint(self,key,rgb,poly,pos,uv):
        x,y,z=pos
        if self.label not in ('Shell','Salvage'):
            light=.72+.18*cos(4*x+z*3)+.14*sin(3*y+2*z)
            if self.label in ('Meadow','Verges'): light*=.64
            if key=='grass': light*=1.38
            light*=.65+.35*min(1,z/.61)
            return uv,(rgb[0]*light,rgb[1]*light*.84,rgb[2]*light*.59)
        nx,ny,nz=map(abs,poly.normal)
        u=y if nx>max(ny,nz) else x
        v=z if nz<max(nx,ny) else y
        shade=self.contact(poly,pos)*(.56+.44*min(1,z/.91))
        if key=='bond':
            uv=(u/2.37,(v-.24)/1.94)
            rgb=(1.15,.96,.86) if self.number==2 else (1.02,1.96,1.92)
            shade*=.91+.14*cos(u*1.97+v*.46)+.082*sin(4*z-y)
        elif key=='plaster':
            uv=(u/4.8+.39,v/4)
            rgb=(.86,.79,.72)
            shade*=.84+.14*sin(3*u+v)
        elif key=='felt':
            uv=((u+.01)/4.72,v/4.72)
            if self.number==5: rgb=(.95,.98,1.03)
            shade*=.94+.23*sin(2*u+v)+.14*cos(v*2.3-u)
        elif key=='slate':
            uv=(u/1.37,v/1.37)
            shade*=1.46+.35*sin(x*3.14+.89*y)+.21*cos(5*y-x)
        elif key=='wood':
            j=poly.index//6%13*.29
            uv=(v/.88+j,u/3.28) if nz>.6 else (u/.92+j,v/3.16)
            rgb=tuple(.21+.82*c**.51 for c in rgb)
            if self.number==3 and -.34<y<-.25 and x>-.39 and ny>.93:
                uv=(v/.89+j,u/3.08)
                rgb=(.44,.68,.37)
            elif rgb[1]>rgb[0]: rgb=(.59*rgb[0],1.34*rgb[1],1.08*rgb[2])
        elif key=='brick':
            uv=(u/1.65,v/1.65)
            shade*=1.32
        elif key=='cloth':
            uv=(u/.87,v/.87)
            rgb=tuple(1.21*c+.054 for c in rgb)
        elif key=='enamel':
            uv=(u/1.72,v/1.72)
            rgb=(.83,.79,.56) if self.number<4 else (.62,.74,.78)
        elif key in ('concrete','panel'):
            uv=(u/2.8,v/2.8)
            rgb=tuple(.45+.68*c for c in rgb)
            shade*=.84+.089*sin(2*u+y)+.09*cos(z*4-y)
        elif key in ('iron','scale','alloy'):
            uv=(u/1.53,v/1.53)
            rgb=tuple((.045 if key=='alloy' else .16)+.92*c for c in rgb)
        elif key=='glass':
            shade*=.57+.22*cos(4*u+z*6)
        else: shade*=.71
        return uv,tuple(c*shade for c in rgb)
