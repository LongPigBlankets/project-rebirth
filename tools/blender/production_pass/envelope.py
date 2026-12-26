"""Shared recessed openings and roof surfaces."""
from fixtures import *

# Wall local coordinates run along the facade, then outwards and upwards.
def glazing(m,face,center,base,width,height,nx,nz,timber=False,axis=None):
    if axis is None:axis=face*5.395 if face else -3.69
    if not hasattr(m,'window_bays'):m.window_bays=[]
    m.window_bays.append((axis,face,center,base,width,height,nx,nz))
    original=m.m
    transom=m.key=='data' and height==2.605 and nz==2
    k='iron' if transom else 'oak' if timber else 'gun'
    def piece(u,v,z,w,d,h,mat):
        if face==0:m.box(center+u,axis-v,base+z,w,d,h,mat)
        else:m.box(axis+face*v,center+u,base+z,d,w,h,mat)
    # Face of the jamb is 106–126 mm outside the wall axis. Set the
    # sash back into the inner half, including the fixed lights.
    m.group('Recessed sashes')
    f=.078 if timber else .058
    for a in [-1,1]:
        piece(a*(width-f)/2,-.04,0,f,.086,height,k)
    for z in [0,height-f]:piece(0,-.04,z,width,.086,f,k)
    step=(width-f)/nx
    for i in range(1,nx):
        piece((i-nx/2)*step,-.037,f,.048,.067,height-2*f,k)
    for j in range(1,nz):
        split=.79 if transom else j/nz
        piece(0,-.037,f/2+split*(height-f)-.026,width-2*f,.072,.052,k)
    m.group('Window glass')
    piece(0,-.06,f,width-2*f,.009,height-2*f,'clear')
    m.group('Stone and concrete reveals')
    # Projecting drip edge and a thinner ledge on the room side.
    piece(0,.036,-.081,width+.143,.352,.084,'stone' if timber else 'concrete')
    piece(0,.181,-.095,width+.102,.035,.021,'rock')
    if m.key=='textiles' and m.g==1 and height>2:
        for j in range(6):
            piece((j-2.5)*width/6,0,height,width/6-.008,.212,.136,m.vary('brick'))
    else:
        piece(0,0,height,width+.24,.237,.136,'rock' if timber else 'concrete')
    if height<2:
        for side in [-1,1]:
            piece(side*(width/2+.032),.012,-.002,.068,.237,height+.008,
                      'stone' if timber else 'steel' if m.t>=4 else 'brick')
    m.m=original

SLATES=('4A5058','555763','545761','5B5E64','696866','494B50','5B616B','52555B')
FELT=('414042','4C4847','454548','4A4746','444346')
def roof_materials(old,cool=False):
    """Combine the kit's edge occlusion and grain with larger patches of wear."""
    for key in SLATES if old else FELT:
        mat=material(key)
        nodes=mat.node_tree.nodes
        link=mat.node_tree.links.new
        def make(kind,x,y):
            n=nodes.new('ShaderNode'+kind)
            n.location=(x,y)
            return n
        coords=next(n for n in nodes if n.type=='TEX_COORD')
        ao=next(n for n in nodes if n.type=='AMBIENT_OCCLUSION')
        shader=nodes.get('Principled BSDF')
        scale=make('VectorMath',-960,880)
        scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(1.3,1.3,1.3) if old else (5.1,1.01,1.)
        link(coords.outputs['Object'],scale.inputs[0])
        noise=make('TexNoise',-745,890)
        noise.inputs['Scale'].default_value=2.47 if old else 1.07
        noise.inputs['Detail'].default_value=7
        noise.inputs['Roughness'].default_value=.745
        link(scale.outputs[0],noise.inputs['Vector'])
        tone=make('ValToRGB',-492,946)
        link(noise.outputs[0],tone.inputs[0])
        stops=([(0.28,'36333A'),(.485,key),(.567,'868581'),(.588,'676453'),(.609,'8F803E'),(.66,'B7A755')]
               if old else [(.28,'26252A'),(.415,'383535'),(.506,key),(.58,'575556'),(.69,'827669')])
        if cool:
            stops=[(.26,'292B30'),(.42,'343840'),(.5,'42454B'),(.59,'4D525A'),(.72,'606268')]
        ramp=tone.color_ramp
        ramp.elements.remove(ramp.elements[-1])
        for i,(t,k) in enumerate(stops):
            elt=ramp.elements.new(t) if i else ramp.elements[0]
            elt.position=t
            elt.color=(*rgb(k),1)
        mix=make('MixRGB',-120,879)
        mix.inputs[0].default_value=.64 if old else .72
        link(ao.inputs['Color'].links[0].from_socket,mix.inputs[1])
        link(tone.outputs[0],mix.inputs[2])
        link(mix.outputs[0],ao.inputs['Color'])
        # Damp felt reflects a little sky along the run of the roof.
        if not old:
            shader.inputs['Specular IOR Level'].default_value=.205
        rough=make('MapRange',166,839)
        rough.inputs['From Min'].default_value=.34
        rough.inputs['From Max'].default_value=.63
        rough.inputs['To Min'].default_value=.48 if old else .57
        rough.inputs['To Max'].default_value=.89
        link(noise.outputs[0],rough.inputs[0])
        link(rough.outputs[0],shader.inputs['Roughness'])


def open_wall(m,side,axis,left,right,base,top,mat,windows,timber=False):
    """Cut each bay before laying masonry. Stacked lights share the same jamb line."""
    def fill(a,b,z,h):
        if b-a<.001 or h-z<.001:return
        x,y=(axis,(a+b)/2) if side else ((a+b)/2,axis)
        wall(m,x,y,z,b-a,h-z,mat,bool(side),trim=False)
    cursor=left
    bays={}
    for u,z,w,h,nx,nz in windows:
        bays.setdefault((u,w),[]).append((z,h,nx,nz))
    for (u,w),lights in sorted(bays.items()):
        l,r=u-w/2,u+w/2
        assert l>=cursor-.001 and r<=right+.001,(l,r,cursor,right)
        fill(cursor,l,base,top)
        bottom=base
        for z,h,nx,nz in sorted(lights):
            assert bottom<=z-.08 and z+h+.135<=top,(bottom,z,h,top)
            fill(l,r,bottom,z-.081)
            glazing(m,side,u,z,w,h,nx,nz,timber,axis)
            bottom=z+h+.136
        fill(l,r,bottom,top)
        cursor=r
    fill(cursor,right,base,top)

def flat_seams(m,x,y,z,w,d):
    rng=random.Random(616)
    n=ceil(d/1.04)
    for i in range(n):
        v=y+d*((i+.5)/n-.5)
        start=x-w/2
        while start<x+w/2-.001:
            end=min(x+w/2,start+rng.uniform(3,6))
            m.box((start+end)/2,v,z,end-start,d/n,.026,rng.choice(FELT))
            m.box(start,v,z+.02,.038,d/n,.014,'373639')
            start=end
        m.box(x,v+d/(2*n),z+.02,w,.049,.017,'373639')

def mill_skin(m,piece,L,d,tiles,lights=True):
    """Lay courses around open roof lights, with a flashed curb at each cut."""
    rng=m.rand
    windows=[(-2.31,2.31)] if tiles else [(-4.86,-2.43),(.62,3.42)]
    if m.key=='garage':windows=[(-4.6,-2.91),(1.853,3.526)]
    if not lights:windows=[]
    low,high=(L*.22,L*.67) if tiles else (L*.35,L*.69)
    if m.key=='garage':low,high=L*.164,L*.821
    def panels(start,end,l,r):
        length=end-start
        piece((start+end)/2,(l+r)/2,0,length,r-l,.115,'33353A' if tiles else 'gun')
        if tiles:
            count=ceil(length/.29)
            for row in range(count):
                width=.323
                for j in range(ceil((r-l)/width)+1):
                    a=l+width*(j-.5*(row%2))
                    b=min(r,a+width);a=max(l,a)
                    if b-a<.035:continue
                    t=start+length*(row+.5)/count+rng.uniform(-.006,.006)
                    piece(t,(a+b)/2,.092,length/count+.021,b-a-.009,.051,rng.choice(SLATES),.091)
        else:
            n=ceil((r-l)/.74)
            for i in range(n):
                u=l+(r-l)*i/n
                piece((start+end)/2,u+(r-l)/(2*n),.062,length,(r-l)/n,.028,rng.choice(('686969','757572','706E68','636668')))
                for q in range(5):
                    piece((start+end)/2,u+(r-l)*q/(5*n),.083,length,.046,.043 if not q else .021,'galv' if not q else 'steel')
                for t in (start+.097,end-.097):
                    piece(t,u,.108,.046,.059,.043,'gun')
    prev=-d/2
    for a,b in windows:
        panels(0,L,prev,a)
        panels(0,low,a,b)
        panels(high,L,a,b)
        mid=(low+high)/2
        piece(mid,(a+b)/2,.172,high-low,b-a,.014,'clear')
        for y in (a,b):
            piece(mid,y,.116,high-low+.21,.113,.253,'gun')
            piece(mid,y,.253,high-low+.22,.135,.029,'galv')
        for t in (low,high):
            piece(t,(a+b)/2,.121,.146,b-a,.241,'gun')
            piece(t,(a+b)/2,.248,.199,b-a+.09,.032,'galv')
        for j in range(1,ceil((b-a)/.53)):
            piece(mid,a+(b-a)*j/ceil((b-a)/.53),.21,high-low,.056,.082,'steel')
        for j in range(1,4):piece(low+(high-low)*j/4,(a+b)/2,.212,.054,b-a,.067,'gun')
        prev=b
    panels(0,L,prev,d/2)
    for side in (-1,1):
        piece(L/2,d/2*side,.045,L,.109,.202,'oak' if tiles else 'galv')
        piece(L/2,(d/2+.057)*side,.1,L,.027,.051,'old' if tiles else 'steel')
    for j in range(22):
        piece(.095,d*((j+.5)/22-.5),.154,.237,d/22-.005,.067,m.vary('slate' if tiles else 'galv'))
