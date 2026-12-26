"""Shared, metre-scaled ruin finishes. Only the permanent shell casts baked shadows."""
from math import cos,sin
from apartment_finish import ApartmentFinish


class WarehouseFinish(ApartmentFinish):
    local=()
    shared={'concrete':'walkup_concrete','bond':'walkup_bond','brick':'bungalow_brick',
            'clay':'bungalow_clay','enamel':'walkup_enamel','scale':'foundry_scale',
            'sheet':'works_sheet','yellow':'works_yellow','zinc':'mill_zinc',
            'steel':'bottling_steel','paint':'refinery_paint'}
    scale={**ApartmentFinish.scale,'clay':.75,'scale':.78,'sheet':.86,'yellow':.64,
           'zinc':.82,'steel':.63,'paint':.55}

    def __init__(self,number,shell):
        self.number=number
        keys={1:('bond','brick','clay','enamel'),2:('sheet','steel'),
              3:('bond','brick','zinc','steel','yellow','enamel'),
              4:('sheet','yellow','steel','paint'),5:('bond','brick','clay','enamel')}[number]
        self.maps=[(k,'ruins/'+self.shared[k]+'_color.png') for k in ('concrete','scale',*keys)]
        self.maps.extend((k,p) for k,p in ApartmentFinish.maps if k in ('iron','glass'))
        super().__init__(shell,[])

    def configure(self,key,mat,file,paths):
        super().configure(key,mat,file,paths)
        metal={'scale':.38,'sheet':.48,'yellow':.23,'zinc':.48,'steel':.56}
        if key in metal:
            mat.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=metal[key]

    def material(self,c):
        if self.label!='Shell' and not self.label.startswith(('Salvage','Bay')): return 'finish'
        if c.startswith('wall_'): return 'bond'
        if '_' in c: return c.split('_')[0]
        if c in ('8A8071','B6AA95','968C7F','928980','A29A8A','9A8D80','B0A28C'): return 'concrete'
        if c in ('4B4946','282A29','787470','808183'): return 'iron'
        if c in ('8F4D31','986E4E'): return 'scale'
        if c in ('66808A','78817A','8B9389','82A1A2'): return 'glass'
        if c in ('994F37','9F563C','B46443','8C573F','B57B44'): return 'brick'
        if c in ('57765F','76917A','48625F'): return 'paint' if self.number==4 else 'enamel'
        if c in ('E3AC3C','C17A30','C38B38'): return 'yellow'
        if c in ('817B71','746C62','436982','638498'): return 'steel'
        if self.number==2 and self.label=='Shell': return 'sheet'
        if self.number==3 and c in ('547587','44667B','496C7D','628090','516A78'): return 'zinc'
        if self.number==4:
            if c in ('D4CBB8','BAB5A5','C8BEAD','CFC5AE','C1BAA9','B19F87'): return 'sheet'
            if c in ('BF9563','C2B79F','DED8C1','EEE6CD'): return 'paint'
        return 'finish'

    def paint(self,key,rgb,poly,pos,uv):
        x,y,z=pos
        if self.label!='Shell' and not self.label.startswith(('Salvage','Bay')):
            k=(.72+.17*cos(3*x+2*z)+.15*sin(2*y+z))*(.64+.36*min(1,z/.81))
            if self.label=='Meadow' and key!='grass': k*=.71
            return uv,(rgb[0]*k,rgb[1]*k*.86,rgb[2]*k*.58)
        nx,ny,nz=map(abs,poly.normal)
        u=y if nx>max(ny,nz) else x
        v=z if nz<max(nx,ny) else y
        k=self.contact(poly,pos)*(.6+.4*min(1,z/1.24))
        age=.87+.098*cos(1.78*u-.5*v)+.075*sin(3*v+.43*u)
        if key=='bond':
            uv=(u/2.45,(v-.24)/1.94)
            rgb=(1.12,.95,.82) if self.number in (1,5) else (1.16,2.36,.82)
            k*=age
        elif key=='concrete':
            uv=(u/3.63,v/3.63)
            rgb=tuple(.39+.94*t for t in rgb)
            k*=age
        elif key=='clay':
            uv=(u/1.85,v/1.85)
            k*=1.24+.21*cos(2.64*x+y)+.2*sin(2*y)
        elif key=='brick':
            uv=(u/1.44,v/1.44)
            k*=1.49
        elif key=='wood':
            offset=(poly.index//6%9)*.26
            uv=(u/.97+offset,v/3.61) if nz<.63 else (v/.97+offset,u/3.61)
            if self.number==2 and self.label=='Salvage' and nx>.75:
                uv=(v/.89+offset,u/4.18)
            rgb=tuple(.215+.96*t**.48 for t in rgb)
        elif key=='enamel':
            uv=(u/2.68,v/2.68)
            rgb=(.79,.8,.61)
        elif key=='iron':
            uv=(u/1.45,v/1.45)
            rgb=tuple(.115+1.13*t for t in rgb)
        elif key=='scale':
            uv=(u/2.1,v/2.1)
            rgb=(.97,.66,.48)
            k*=age
        elif key=='glass':
            k*=.62+.25*cos(u+3*v)
        elif key=='steel':
            uv=(u/2.6,v/2.6)
            rgb=tuple(.08+1.13*t for t in rgb)
            if self.number in (3,4): rgb=tuple(.19+1.21*t for t in rgb)
        elif key=='yellow':
            uv=(u/2.71,v/2.71)
            rgb=(.95,.73,.56)
        elif key=='paint':
            uv=(u/1.92,v/1.92)
            k*=1.19
        elif key in ('zinc','sheet'):
            # Unroll the arch along its circumference, including the crown.
            if self.number==2 and ny<.5 and z>=1.35:
                from math import atan2
                uv=(y/3.88,4.68*atan2(max(0,z-1.38),x)/4.91)
            elif nz>.56:
                uv=(x/4.36,y/4.92) if self.number==3 and y>3.13 else (y/4.36,x/4.92)
            else: uv=(u/4.36,v/5.2)
            if key=='zinc': rgb=(.32,.465,.677)
            elif self.number==2: rgb=(.79,.98,1.17)
            else: rgb=(1.44,1.52,1.51)
            k*=age
        else: k*=.82
        return uv,tuple(k*t for t in rgb)
