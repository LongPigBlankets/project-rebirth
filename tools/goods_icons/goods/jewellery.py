"""A shared brilliant cut for the loose stone and the coat's gold solitaire."""
from math import sin, cos, pi, tau
from mathutils import Vector, Matrix


def brilliant(e, centre, radius, label, tilt=-.165, depth=1.47):
    # Adjacent facets share vertices and one ink mask so there are no black seams.
    tones = ('fff2d9', 'fff9ea', 'd7dbe0', 'a3b3c4', '768da5', '506680', '344c66', '213950')
    for i, hexcode in enumerate(tones):
        supply_paint(e, 'facet%d'%i, hexcode)
    pose = Matrix.Rotation(tilt,3,'Y') @ Matrix.Rotation(.365,3,'X')
    vertices, faces, colours = [], [], []
    def row(n,r,z,phase=0):
        start = len(vertices)
        for i in range(n):
            a = tau*(i+phase)/n - pi/2
            vertices.append(Vector(centre) + pose @ Vector((r*cos(a),r*sin(a),z))*radius)
        return [start+i for i in range(n)]*2
    def facet(indices,tone):
        faces.append(indices)
        colours.append(tone)
    table = row(8,.572,.403,.5)
    upper = row(16,.985,.037)
    lower = row(16,1,0)
    tip = row(1,0,-depth)[0]
    facet(table[:8],0)
    for i in range(8):
        a,b = table[i-1], table[i]
        j = 2*i
        facet([a,upper[j-1],upper[j]], [4,0,3,1,2,3,1,0][i])
        facet([a,upper[j],b], [3,5,3,2,3,1,2,1][i])
        facet([b,upper[j],upper[j+1]], [0,2,4,0,2,3,3,4][i])
    for j in range(16):
        facet([upper[j],lower[j],lower[j+1],upper[j+1]], 1 if j in (0,1,2,13,14,15) else 2)
        if j in (0, 13, 15):
            # Reflected wedges within a facet, without splitting the silhouette.
            a,b,c = lower[j+1],lower[j],tip
            v=len(vertices)
            vertices.append(.21*vertices[a]+.27*vertices[b]+.52*vertices[c])
            for k,(x,y) in enumerate(((a,b),(b,c),(c,a))):
                facet([x,y,v],{0:(3,4,5),13:(5,4,5),15:(3,2,0)}[j][k])
        else:
            facet([lower[j+1],lower[j],tip], [4,6,5,7,3,4,5,3,4,2,5,4,6,4,5,0][j])
    mesh=bpy.data.meshes.new('Brilliant • table, crown, girdle and pavilion')
    mesh.from_pydata(vertices,[],faces)
    ob=e.part(e.k.obj('Cut diamond',mesh,e.mat('facet0')),label,True)
    for i in range(1,len(tones)):
        mesh.materials.append(e.mat('facet%d'%i))
    for f,t in zip(mesh.polygons,colours):
        f.material_index=t
    return ob


def build_diamond():
    e=MarketGoods('diamond',0)
    brilliant(e,(0,0,0),1,1)
    info=e.done('Tilted brilliant with an octagonal table, sixteen girdle edges and a pointed pavilion',[])
    info['revision']='diamond_v3'
    return info


def solitaire(e):
    # Turn a comfort-fit section around a tilted finger axis. The shoulders
    # flare up on either side of the setting. Bright strips follow the gold.
    for i,c in enumerate(('78310e','aa5311','db7610','ffac16','ffcf54','fff5cd')):
        supply_paint(e,'gold%d'%i,c)
    centre=Vector((.676,-1.05,.314))
    pose=Matrix.Rotation(-.39,3,'Y') @ Matrix.Rotation(.494,3,'X')
    profile=[(.391,-.057),(.401,-.081),(.465,-.081),(.492,-.056),
             (.50,.031),(.491,.067),(.464,.082),(.412,.082),(.391,.057)]
    verts, faces, shades=[],[],[]
    for j in range(128):
        a=tau*j/128
        for i,(r,z) in enumerate(profile):
            shoulder=max(0,sin(a))**5
            rr=r+.052*shoulder*(r-.39)/.11
            verts.append(centre+pose @ Vector((rr*cos(a),rr*sin(a),z*(1+.48*shoulder))))
            n=len(profile)
            b=j*n+i
            c=j*n+(i+1)%n
            faces.append((b,(b+n)%(128*n),(c+n)%(128*n),c))
            l=cos(a+.53)
            shade=[0,2,3,3,4,4,3,2,1][i]
            if i in (0,8): shade+=int(2+1.7*l)
            elif i in (3,4,5,6,7):
                shade+=int(1.6*sin(3*a-.38)+.8*cos(5*a))
                if i in (4,6) and (j in range(55,66) or j in range(85,101) or j>120):
                    shade=5
            shades.append(max(0,min(5,shade)))
    m=bpy.data.meshes.new('Turned gold band')
    m.from_pydata(verts,[],faces)
    e.part(e.k.obj('Shouldered shank',m,e.mat('gold0')),8,True)
    for i in range(1,6): m.materials.append(e.mat('gold%d'%i))
    for face,t in zip(m.polygons,shades): face.material_index=t
    # Basket rises from the back shoulder to meet the stone at its girdle.
    stone=Vector((.695,-1.186,.635))
    seat=centre+pose @ Vector((0,.47,0))
    supply_paint(e,'platinum','526577','c8d4db','fff7de')
    for s in (-1,1):
        for back in (-1,1):
            offset=Vector((s*.212-back*.023,back*.269,.047*s+.105*back+.034))
            end=stone+offset
            knee=seat+Vector((s*.163,-.11+.07*back,.048*s+.026))
            e.pipe('Claw basket',[seat,knee,end+Vector((0,.022,-.018)),end],.036,'platinum',9)
            e.oval(end,(.056,.06,.073),'platinum',9,-.31*s,name='Silver claw')
    brilliant(e,stone,.37,10,-.215,1.025)


def fur_panel(e,name,keyframes,tone,label,side=1,flutes=0):
    """Fit a rounded pelt through rows of (height, centre, depth, width, thickness).
    The ridges and the tapered guard hairs share the same curved surface.
    """
    length=len(keyframes)-1
    def surface(t,a,extra=0):
        i=min(length-1,int(t))
        u=t-i
        p,q,r,s=[Vector(keyframes[max(0,min(k,length))]) for k in (i-1,i,i+1,i+2)]
        z,x,y,w,d=q+.5*u*(r-p+u*(2*p-5*q+4*r-s+u*(3*(q-r)+s-p)))
        phase=flutes*a+.89*sin(4*z)+.47*sin(8*z+2*a)
        ripple=sin(phase) if flutes else 0
        return Vector((side*(x+w*sin(a)),y-d*cos(a)*(1+.086*ripple)-extra,
                       z+.054*ripple*max(0,1-t/2.75)*w))
    ob=e.loft(name,[[surface(j/8,tau*i/96) for i in range(96)]
                    for j in range(8*length+1)],tone,label)
    for poly in ob.data.polygons: poly.use_smooth=True
    e.hosts.append(ob.name)
    def lock(t,a,span,width,sweep,bow,colour,depth):
        # A narrowing, curving lock follows the nap towards the hem.
        rings=[]
        for j in range(13):
            u=j/12
            h=max(.01,min(length-.01,t-u*span))
            centre=a+u*sweep+bow*sin(pi*u)
            w=width*(.007+sin(pi*u)**.94*(1.65-1.48*u))
            d=depth*(.014+sin(pi*u)**.78)
            rings.append([surface(h,centre+w*sin(k*tau/10),d*cos(k*tau/10)+.003)
                          for k in range(10)])
        part=e.loft('Combed lock',rings,colour,label)
        for face in part.data.polygons: face.use_smooth=True
    return lock


def build_luxury_goods():
    import random
    rng=random.Random(8236)
    e=MarketGoods('luxury_goods',0)
    for key,tones in {
        'chestnut':'401c20 8f4020 b95923', 'sable':'2e1821 63251a 9c421b',
        'fox':'7b321e b7531e e68737', 'sun':'a24a1a e88734 ffbe62',
        'collar':'b47443 f4bd76 ffe5af', 'tip':'d59154 ffd99a fff1cd',
        'ochre':'99532b d68b4c f7be77', 'silk lining':'3c101f 831327 c7353e'
    }.items(): supply_paint(e,key,*tones.split())
    coat=fur_panel(e,'Flared pelt',[
        (.055,0,0,.546,.26),(.075,0,0,.658,.311),(.135,0,0,.68,.342),
        (.39,0,0,.601,.291),(.8,0,0,.438,.247),(1.08,0,0,.345,.239),
        (1.47,0,0,.421,.253),(1.65,0,0,.38,.217),(1.77,0,0,.216,.16)
    ],'chestnut',1,flutes=13)
    # A silk facing and the dark centre opening under the rolled collar.
    fur_panel(e,'Silk inset',[(1.119,0,-.26,.016,.015),(1.624,0,-.28,.233,.051),
                             (1.793,0,-.276,.241,.062),(1.84,0,-.26,.192,.054),(1.913,0,-.229,.152,.048),(1.945,0,-.21,.097,.033)],'silk lining',2)
    e.oval((0,-.256,1.815),(.251,.077,.104),'sable',2,name='Neck shadow')
    e.oval((0,-.316,1.795),(.23,.034,.076),'silk lining',2,name='Back facing')
    supply_paint(e,'oxblood','390c1c','5d1126','a82530')
    for sign in (-1,1):
        e.soft_loft('Satin pleat',[[(sign*(x+w*cos(a)),-.34+.023*sin(a),z+.036*cos(a))
                         for a in (k*tau/18 for k in range(18))]
                         for z,x,w in [(1.269,.015,.005),(1.53,.084,.036),
                                       (1.745,.17,.076),(1.801,.214,.05)]],'oxblood',2)
    e.oval((0,-.355,1.863),(.164,.038,.059),'oxblood',2,name='Inside neckline')
    e.oval((0,-.329,1.916),(.187,.101,.079),'collar',5,name='Collar roll')
    e.pipe('Front closure',[(0,-.314,.06),(0,-.36,.175),(0,-.29,.58),
                             (0,-.244,.88),(0,-.279,1.27)],.012,'sable',1)
    for sign in (-1,1):
        for i in range(6):
            a=.069+.224*i
            for j in range(4):
                st=6.85-1.21*j+rng.uniform(-.39,.38)
                tone=rng.choice(['fox','fox','sun','sable']) if i<4 else 'sable'
                coat(st,a*sign,rng.uniform(.62,1.59),rng.uniform(.069,.15),
                     sign*rng.uniform(-.04,.24),-.141*sign,tone,.029)
        arm=fur_panel(e,'Bell sleeve',[
            (.864,.636,-.077,.14,.149),(1.034,.598,-.061,.195,.206),
            (1.257,.545,-.02,.176,.195),(1.504,.434,.018,.156,.183),
            (1.646,.327,.007,.103,.113)
        ],'chestnut',3,sign,7)
        for i in range(12):
            arm(rng.uniform(2,3.67),rng.uniform(-.98,.926),rng.uniform(.88,2.0),
                .164,.39,-.239,rng.choice(['fox','sable','sun']),.016)
        cuff=fur_panel(e,'Turned cuff',[
            (.742,.67,-.182,.065,.091),(.823,.655,-.16,.178,.19),
            (.913,.648,-.157,.187,.212),(1.035,.627,-.159,.159,.172),
            (1.082,.596,-.146,.067,.113)
        ],'collar',4,sign,5)
        lapel=fur_panel(e,'Shawl collar',[
            (.988,.005,-.348,.009,.026),(1.258,.105,-.359,.116,.127),
            (1.492,.293,-.336,.195,.178),(1.677,.365,-.292,.217,.179),
            (1.867,.273,-.302,.199,.163),(1.969,.165,-.29,.18,.129),
            (1.999,.121,-.218,.095,.079)
        ],'collar',5,sign,6)
        for lock,rows in ((cuff,3),(lapel,5)):
            for j in range(rows):
                for i in range(6):
                    a=-1.18+.44*i+rng.uniform(-.12,.11)
                    tone=rng.choice(['tip','tip','collar','ochre'])
                    t=j+1.17+rng.uniform(-.17,.23)
                    span=min(t-.02,rng.uniform(.66,1.58))
                    lock(t,a,span,.20,rng.uniform(.18,.51),.245,tone,.035)
    # Sweep overlapping guard hairs down the skirt and over the long folds.
    for sign in (-1,1):
        for i in range(6):
            for j in range(3):
                a=.126+.203*i+rng.uniform(-.1,.1)
                st=2.54+j*1.025+rng.uniform(-.3,.19)
                tone=rng.choice(['fox','sable','chestnut','fox','sun'])
                coat(st,a*sign,rng.uniform(.85,1.45),rng.uniform(.081,.144),
                     sign*rng.uniform(.056,.215),sign*rng.uniform(-.12,.09),tone,.028)
    solitaire(e)
    info=e.done('Silk-lined fur coat with shawl collar, turned cuffs and a gold solitaire',[1,3])
    info['stipple'].update(dot_radius_fraction=.0024,strength=.26)
    return info
