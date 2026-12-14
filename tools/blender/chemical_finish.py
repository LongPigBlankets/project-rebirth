"""Shared refinery weathering plus the warehouse, mill and bottling plant finishes."""
from math import sin,cos,atan2,tau
from refinery_finish import RefineryFinish


class ChemicalFinish(RefineryFinish):
    local=()
    scale={**RefineryFinish.scale,'sheet':.78,'bond':.83,'scale':.72,'yellow':.66,
           'tile':.71,'cloth':.57,'enamel':.64,'felt':.66,'plaster':.69}
    sources={'bond':'walkup_bond','brick':'bungalow_brick','scale':'foundry_scale',
             'yellow':'works_yellow','sheet':'works_sheet','tile':'bottling_tile',
             'cloth':'mill_cotton','enamel':'walkup_enamel','felt':'walkup_felt',
             'plaster':'bungalow_plaster','concrete':'walkup_concrete',
             'paint':'refinery_paint','alloy':'refinery_alloy','jacket':'refinery_jacket'}

    def __init__(self,site,level,shell,parts,growth):
        from chemical_ruins import mixer_pose
        self.axes={'Mixer%d'%i:mixer_pose(i,level==1) for i in range(3)}
        self.axis=2.35 if level else 3.16
        self.site=site
        self.centres={'West':(-13.45,6.24,7),'East':(-1.7,6.24,7)}
        extra={'chemical_store':('cloth',),'solvent_plant':('tile',),
               'tank_farm':('jacket','plaster','felt')}[site]
        keys=['concrete','brick','bond','scale','iron','alloy','yellow','paint','sheet','enamel',*extra]
        self.maps=[(key,'ruins/'+self.sources[key]+'_color.png') for key in keys if key!='iron']
        self.maps.extend((k,p) for k,p in RefineryFinish.maps if k in ('glass','iron'))
        super().__init__(shell,parts,growth)

    def configure(self,key,mat,file,paths):
        super().configure(key,mat,file,paths)
        metal={'scale':.34,'sheet':.39,'yellow':.23,'enamel':.29}
        if key in metal:
            mat.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=metal[key]

    def material(self,c):
        if self.label in self.growth: return 'finish'
        if self.label.startswith('Bricks'): return 'brick'
        if c.startswith('wall_'): return 'bond'
        if c.startswith('metal_'): return 'alloy'
        if '_' in c: return c.split('_')[0]
        if c in ('D7BE94','C5B491','E5D2A8'): return 'cloth'
        if c in ('78817A','8B9389','BAC0A0'): return 'glass'
        if c in ('50978D','6FAFA3'):
            return 'tile' if self.label in ('Walls','Opening') else 'enamel'
        if c in ('8A857B','916F57','8D8172','7D7267','827565'): return 'sheet'
        if c in ('81402B','9D5030','C77845','633E30','8F4D31','A7633E',
                 '9C6747','98603E','AD7953','8B5B41','967857'): return 'scale'
        if c in ('4B4946','292D2C','423A34','8F9281'): return 'iron'
        if c in ('B75E42','8B4A37','CA8B65','AF6444','994F37','B46443','8C573F'): return 'brick'
        if c in ('DEA03E','A37942'): return 'yellow'
        if c in ('798B7F','90998A','72887F','989A81','7F8779','77776B',
                 '80837A','867A69','A18A72','736456'): return 'sheet'
        if c in ('D2AF89','C98A64','9A755C'): return 'scale'
        if c in ('C9B38A','E3CFA4','BD9C76'): return 'jacket'
        if c=='D3C5A7':
            if self.site=='solvent_plant' and not self.label.startswith('Bay'): return 'tile'
            if self.site=='tank_farm' and self.label=='Shed': return 'plaster'
            return 'paint'
        if c=='776F5C': return 'felt'
        if c in ('E9DDC2','B45640') or self.label.startswith('Bay'): return 'paint'
        if self.label=='Shell' and c in ('8D8476','908679','91897B','8A8277','998E7F','877E71'): return 'concrete'
        if c in ('8A8071','B6AA95','7B7061','A6957F','A09787','988D78','B0A28C'): return 'concrete'
        return 'finish'

    def paint(self,key,rgb,poly,pos,uv):
        if key=='jacket' and self.label in self.centres:
            x,y,z=pos
            cx,cy,n=self.centres[self.label]
            a=atan2(y-cy,x-cx)/tau
            mid=atan2(poly.center.y-cy,poly.center.x-cx)/tau
            k=self.contact(poly,pos)*(.73+.09*sin(a*48)+.091*cos(z*2+x*.32))*(.63+.37*min(1,z/2.9))
            tint=(1.03,.895,.684) if rgb[1]>.2 else (.72,.113,.065)
            return ((a+round(mid-a))*n,z/4.82),tuple(c*k for c in tint)
        if self.label in self.axes and key=='alloy':
            # Unroll about the actual vessel axis, including both fallen shells.
            cx,cy,size,t=self.axes[self.label]
            base=.24+size*1.39*abs(sin(t))
            def angle(p):
                return atan2(p[1]-cy,(p[0]-cx)*cos(t)-(p[2]-base)*sin(t))/tau
            x,y,z=pos
            a=angle(pos)
            h=(x-cx)*sin(t)+(z-base)*cos(t)
            uv=((a+round(angle(poly.center)-a))*4,h/3.8)
            if abs(poly.normal.x*sin(t)+poly.normal.z*cos(t))>.81:
                uv=(((x-cx)*cos(t)-(z-base)*sin(t))/3.8,(y-cy)/3.8)
            k=self.contact(poly,pos)*(.7+.11*cos(34*a)+.08*sin(24*a+h))*(.59+.41*min(1,z/1.83))
            if abs(poly.normal.x*sin(t)+poly.normal.z*cos(t))>.31: k*=1.45
            return uv,tuple(k*(.184+.87*c) for c in rgb)
        if key not in ('bond','scale','sheet','yellow','tile','cloth','paint','enamel','felt','plaster'):
            return super().paint(key,rgb,poly,pos,uv)
        x,y,z=pos
        nx,ny,nz=map(abs,poly.normal)
        u=y if nx>max(ny,nz) else x
        v=z if nz<max(nx,ny) else y
        k=self.contact(poly,pos)*(.61+.39*min(1,z/.92))
        age=.87+.11*cos(1.84*u+.27*v)+.079*sin(v*3-u*.38)
        if key=='bond':
            uv=(u/2.51,(v-.24)/1.96)
            rgb=(1.16,1,.88)
            k*=age
        elif key=='scale':
            uv=(u/2.5,v/2.93)
            if self.label=='Horizontal' and nx<.5:
                a=atan2(z-self.axis,y+5.48)/tau
                mid=atan2(poly.center.z-self.axis,poly.center.y+5.48)/tau
                uv=(x/3.81,(a+round(mid-a))*3)
            rgb=(1.09,.79,.58)
            k*=age
        elif key=='sheet' and self.label=='Roof' and self.site=='chemical_store':
            from chemical_ruins import PANEL_WIDTH,ROOF_LEFT
            # Project across the rolls even where the lip bends down. Keep the
            # rust streaks, normal map and modelled flutes in phase at every LOD.
            across=(x-ROOF_LEFT)/PANEL_WIDTH
            uv=(across/4,(y-.52)/5.62)
            k*=(.92+.1*cos(1.84*x+.27*y))*(.86+.19*cos(tau*5*across))
            rgb=tuple(base*(.55+1.91*t) for base,t in zip((.74,.91,.78),rgb))
        elif key=='sheet':
            uv=(u/3.78,v/5.62)
            rgb=(.72,.94,.77) if self.site=='chemical_store' else (.98,.95,.87)
            k*=age
        elif key=='yellow':
            uv=(u/2.63,v/2.63)
            rgb=(1,.82,.65)
        elif key=='tile':
            uv=(u/5.27,(v-.24)/5.27)
            rgb=(.117,.47,.416) if rgb[2]>rgb[0] else (.99,.916,.781)
            k*=age
        elif key=='cloth':
            uv=(u/1.13,v/1.13)
            rgb=tuple(.18+1.07*t for t in rgb)
        elif key=='paint':
            uv=(u/2.91,v/2.91)
            rgb=tuple(.036+1.17*t for t in rgb)
        elif key=='enamel':
            uv=(u/2.57,v/2.91)
            rgb=(.76,1.05,.98)
        elif key=='plaster':
            uv=(u/4.13,v/3.69)
            rgb=(.91,.8,.64)
        else:
            uv=(u/4.72,v/4.72)
            rgb=(.99,.97,.91)
        return uv,tuple(t*k for t in rgb)
