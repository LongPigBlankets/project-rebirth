"""Mill and farm staples. Icon scenes use the poster camera, cargo uses metre dimensions."""
from math import cos, sin, pi


def signed_power(t, exponent):
    return math.copysign(abs(t)**exponent, t)


class Staple(Machine):
    def oval(self, name, xyz, size, paint, label, tilt=0):
        ob = self.k.sphere(name, 0, 0, 0, 1, self.mat(paint))
        ob.data.transform(Matrix.Translation(xyz) @ Matrix.Rotation(tilt,4,'Y')
                          @ Matrix.Diagonal((*size,1)))
        return self.part(ob,label)

    def cloth(self, name, x, y, profile, paint, label, square=.66):
        loops = []
        for h,w,d,crease in profile:
            row = []
            for i in range(40):
                a = i*pi/20
                r = 1+crease*(.58*cos(7*a+h)+.42*sin(12*a-h))
                row.append((x+w*signed_power(cos(a),square)*r,
                            y+d*signed_power(sin(a),square)*r,
                            h+min(h,.024)*crease*6*sin(5*a)))
            loops.append(row)
        ob = self.loft(name,loops,paint,label)
        self.hosts.append(ob.name)
        return ob

    def wheat_print(self, x, y, z, scale, paint, label):
        self.pipe('stem',[(x,y,z-.17*scale),(x,y,z+.117*scale)],.009*scale,paint,label)
        for hand in (-1,1):
            for i in range(4):
                self.oval('ear',(x+hand*.033*scale,y,z+(.049*i-.06)*scale),
                          (.021*scale,.011*scale,.046*scale),paint,label,hand*.84)
        self.oval('tip',(x,y,z+.148*scale),(.021*scale,.011*scale,.042*scale),paint,label)

    def sack(self, height, ink):
        # A flattened, stitched pillow with pinched corners and a printable centre panel.
        profile = [(0,.156,.094),(.08,.195,.127),(.31,.218,.150),(.5,.227,.154),
                   (.64,.222,.153),(.9,.193,.127),(1,.154,.095)]
        loops = []
        for f,w,d in profile:
            loop = []
            for i in range(32):
                a = i*pi/16
                r = 1+.019*sin(7*a+2*f)+.012*cos(10*a-3*f)
                loop.append((w*r*signed_power(cos(a),.42),d*r*signed_power(sin(a),.42),height*f))
            loops.append(loop)
        body = self.loft('burlap',loops,'jute',1)
        self.hosts.append(body.name)
        for sign in (-1,1):
            # Pinched cloth runs into the stitched transverse seam.
            self.loft('tuck', [[(sign*w,side*d,height*(.5+dz*thick))
                      for side,dz in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                      for w,d,thick in [(.166,.119,.303),(.212,.137,.154),(.226,.146,.042)]],
                      'jute',1)
            self.block('fold',(sign*.226,0,.5*height),(.018,.294,.015),'jute_light',2,.004)
            for j in range(12):
                self.block('stitch',(sign*.226,(j-5.5)*.023,.5*height+.008),
                           (.013,.005,.002),'enamel_brown',2)
            self.block('stripe',(sign*.112,0,height+.0007),(.013,.178,.001),ink,3)
            self.block('trim',(sign*.129,0,height+.0008),(.004,.166,.001),ink,3)
        for j in range(9):
            for sign in (-1,1):
                # Offset short warp threads at the edges of the two selvedges.
                self.block('weave',(sign*.098,(j-4)*.019,height+.0006),
                           (.011,.002,.0009),'jute_light',3)
        if self.good == 'sugar':
            self.block('sugar_patch',(0,0,height+.001),(.168,.155,.001),ink,4,.0004)
            for x,y in [(-.033,-.03),(.033,-.03),(0,.03)]:
                self.block('sugar_cube',(x,y,height+.0025),(.054,.049,.002),'rice_white',5)
            return
        self.block('patch',(0,0,height+.001),(.168,.155,.001),'label_paper',4,.0004)
        before = set(self.k.col.objects)
        self.wheat_print(0,0,0,.36,ink,4)
        for ob in set(self.k.col.objects)-before:
            ob.data.transform(Matrix.Translation((0,0,height+.002)) @ Matrix.Rotation(-pi/2,4,'X'))


def build_flour():
    e = Staple('flour', 0, 19)
    if globals().get('RB_CARGO'):
        e.sack(.144,'denim')
        return e.finish('Brown sewn flour sack with blue mill stripes and wheat stamp')
    x,y = -.22,.33
    e.cloth('tied_sack',x,y,[(0,.32,.32,0),(.15,.399,.351,.08),(.73,.36,.33,.057),
            (.87,.319,.301,.072),(1.04,.097,.087,.21),(1.2,.218,.17,.24)],'jute',1)
    e.ring('twine',(x,y,1.044),(0,0,1),.078,.127,.049,'canvas_gold',2)
    for i in (-1,1):
        e.pipe('end',[(x,-.118+y,1.04),(x+i*.032,y-.236,.964),
                      (x+i*.044,y-.302,.869)],.014,'canvas_gold',2)
    x,y = .304,-.155
    e.cloth('open_sack',x,y,[(0,.381,.315,0),(.039,.415,.336,.11),(.267,.375,.31,.084),
            (.56,.351,.296,.055),(.703,.374,.337,.046)],'jute',3)
    e.cloth('turned_lip',x,y,[(.592,.351,.302,.075),(.628,.407,.346,.066),
            (.73,.406,.345,.08),(.756,.342,.296,.055)],'jute_light',4)
    e.cloth('milled_flour',x,y,[(.737,.338,.293,.01),(.8,.291,.246,.08),
            (.929,.091,.09,.21),(.943,.035,.032,.068)],'flour_white',5,.88)
    for i in range(2):
        x,y = -.628+i*.288,-.308-i*.238
        e.cloth('paper_bag',x,y,[(0,.161,.122,0),(.124,.158,.121,.03),
                (.49,.122,.074,.048),(.58,.144,.031,0)],'flour_white',6+i,.27)
        e.block('rolled_top',(x,y-.036,.546),(.295,.08,.072),'label_paper',8+i,.01)
        if i:
            e.wheat_print(x,y-.127,.254,1,'enamel_brown',10)
    return e.finish('Tied burlap, open flour sack and two paper bags with wheat stamp')


def loose_heap(e, tones, length, width, height):
    """A shallow windrow with a rippled crest and loose kernels at the toe."""
    from random import Random
    rng = Random(372)
    def point(r,a):
        edge = .206*(1+.029*cos(6*a)+.022*sin(5*a)+.019*cos(9*a))
        x = r*edge*cos(a)
        y = r*edge*sin(a)
        h = height*(1-r**1.22)*(1+r*(.081*cos(3*a)+.039*sin(7*a)))
        return x+.014*(1-r),y,h

    # Close the body under the surface so its enclosed volume can be measured.
    cap = e.loft('heap', [[point(r/16,i*pi/28) for i in range(56)]
                          for r in range(16,0,-1)],tones[0],1)
    e.hosts.append(cap.name)
    for paint in tones[1:]:
        cap.data.materials.append(e.mat(paint))
    for face in cap.data.polygons:
        face.material_index = rng.choice((0,0,0,1,1,2))
    # Faceted kernels in one mesh. Small clusters stay legible in isometric views.
    verts,faces,colors = [],[],[]
    for j in range(1250):
        r = rng.random()**.5
        a = rng.random()*2*pi
        x,y,z = point(r,a)
        u = rng.random()*pi
        l = length*rng.uniform(.77,1.15)
        w = width*rng.uniform(.78,1.11)
        if j<90:
            # Let individual kernels break up the silhouette at the edge.
            x,y,z = point(1+r*.038,a)
        z = max(w,z+.0006)
        base = len(verts)
        for dx,dy,dz in [(-l,0,0),(l,0,0),(0,w,0),(0,0,w),(0,-w,0),(0,0,-w)]:
            verts.append((x+dx*cos(u)-dy*sin(u),y+dx*sin(u)+dy*cos(u),z+dz))
        shade = rng.choice((0,1,1,2,2,3))
        for i in range(4):
            b,c = 2+i,2+(i+1)%4
            faces.extend([(base,base+c,base+b),(base+1,base+b,base+c)])
            colors.extend([shade,shade])
    mesh = bpy.data.meshes.new('Kernels')
    mesh.from_pydata(verts,[],faces)
    e.part(e.k.obj('kernels',mesh,e.mat(tones[0])),2)
    for paint in tones[1:]:
        mesh.materials.append(e.mat(paint))
    for face,color in zip(mesh.polygons,colors):
        face.material_index = color


def build_grains():
    e = Staple('grains',0,10)
    if globals().get('RB_CARGO'):
        loose_heap(e,['grain_husk','wheat_light','canvas_gold','enamel_gold'],.010,.0038,.212)
        return e.finish('Loose golden grain with irregular crest and separate kernels')

    def ear(x, y, z, tilt, size, awn, label):
        start = set(e.k.col.objects)
        e.pipe('straw',[(0,0,0),(-.025,0,.27),(0,0,1.25)],.022,'canvas_gold',label)
        for side in (-1,1):
            for i in range(5):
                h = .395+i*.18+.066*side
                r = (.094-i*.004)*size
                e.oval('husk',(side*.085,0,h),(r,.09,.165),'grain_husk',label+i%2,side*.56)
                e.oval('kernel',(side*.078,-.056,h+.009),
                       (r*.71,.056,.125),'wheat_light',label+i%2,side*.56)
                e.pipe('awn',[(side*.127,0,h+.078),(side*.191,0,h+.17),
                       (side*(.195+awn),0,h+.223+awn)],.009,'canvas_gold',label)
        e.hosts.append(e.oval('crown',(0,0,1.28),(.084,.079,.15),'wheat_light',label+2).name)
        for ob in set(e.k.col.objects)-start:
            ob.data.transform(Matrix.Translation((x,y,z)) @ Matrix.Rotation(tilt,4,'Y'))
    ear(-.622,.109,.03,.48,1,0,1)
    ear(-.643,-.069,.026,.915,.85,.064,4)
    for i,(x,z,t) in enumerate([(-.161,.101,1.27),(.124,.135,1.18),(.392,.096,1.84),(.46,.213,1.28)]):
        e.oval('wheat',(x,-.213,z),(.078,.086,.151),'grain_husk',8+i,t)
        e.pipe('groove',[(x+sin(t)*j,-.297+.274*j*j,z+cos(t)*j) for j in (-.117,0,.117)],
               .009,'enamel_brown',8+i)
    return e.finish('Two ears of wheat with golden husks, awns and loose grains')


def build_rice():
    from random import Random
    e = Staple('rice',0,14)
    if globals().get('RB_CARGO'):
        loose_heap(e,['rice_white','cream','milk','label_paper'],.012,.0028,.194)
        return e.finish('Cream rice mound with slender loose kernels')

    # An arching panicle with drooping side branches.
    def stem(t):
        return (-.606+1.243*t,.176,.115+3.60*t-3.114*t*t)
    e.pipe('stalk',[stem(i/36) for i in range(37)],.015,'canvas_gold',1)
    e.loft('blade',[[(-.609+.33*t+hand*.058*sin(t*pi),y,.11+t)
                     for hand,y in [(-1,.181),(1,.181),(1,.201),(-1,.201)]]
                    for i in range(14) for t in [(i+.15)/13.3]],'cap_olive',2)
    for i in range(6):
        x,y,z = stem(.252+i*.124)
        side = .091 if i%2 else -.132
        path = [(x+.205*t, y-.038, z+side*t-.244*t*t) for j in range(11) for t in [j*.1]]
        e.pipe('branch',path,.009,'enamel_gold',3)
        for j in (3,7,10):
            a,b,c = path[j]
            tilt = -.68+.18*(j-3)/7
            e.oval('paddy',(a+.036,b,c-.055),(.029,.032,.078),'grain_husk',4+i%2,tilt)
    # The kernel silhouettes obscure the backing mound at the edges.
    rng = Random(5401)
    pile = e.oval('rice',(-.026,-.06,.179),(.454,.146,.144),'cream',6)
    e.hosts.append(pile.name)
    for i in range(8):
        n = 15-i*2
        for j in range(n):
            x = (j-(n-1)*.5)*.091+rng.uniform(-.016,.016)
            z = .082+i*.061+rng.uniform(-.012,.012)
            tilt = rng.uniform(.81,1.32)*(1 if x<0 else -1)
            e.oval('long_grain',(x,-.221+.019*i+rng.uniform(-.042,.042),z),
                   (.032,.044,.105),rng.choice(('rice_white','flour_white','cream')),6,tilt)
    for i,(x,t) in enumerate([(-.024,1.24),(.224,1.34),(.468,1.68)]):
        e.oval('foreground',(x,-.42,.068),(.034,.044,.136),'rice_white',7+i,t)
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Diagonal((1,1,1.20,1)))
    return e.finish('Loose ivory rice grains under a ripe, arching rice panicle')


def build_sugar():
    e = Staple('sugar', 0, 22)
    if globals().get('RB_CARGO'):
        e.sack(.111,'cap_wine')
        return e.finish('Brown sewn sugar sack with red stripes and three white cubes')
    # A shallow, dished spoon. The handle widens to a rounded end.
    profile = [(-.211,.019,.062),(-.164,.134,.019),(-.07,.18,-.015),
               (.05,.177,-.013),(.165,.126,.018),(.214,.055,.052),
               (.306,.036,.072),(.614,.052,.098),(.883,.087,.111),
               (.947,.068,.114),(.997,.015,.116)]
    loops = []
    for z,w,y in profile:
        def strip(offset):
            return [(w*t, y+offset-min(.08,w*.59)*t*t, z) for i in range(13)
                    for t in [(i-6)/6]]
        loops.append(strip(0)+strip(.026)[::-1])
    spoon = e.loft('silver_spoon',loops,'steel',1)
    e.hosts.append(spoon.name)
    e.pipe('handle_glint', [(-w*.57,y-min(.08,w*.59)*.36-.006,z)
                            for z,w,y in profile[5:-1]],.009,'cream',1)
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Translation((.099,.041,.38)) @ Matrix.Rotation(.607,4,'Y'))
    e.cloth('sugar_mound',.025,0,[(0,.609,.344,0),(.023,.619,.36,.068),
            (.097,.525,.33,.082),(.245,.36,.264,.105),(.349,.228,.19,.078),
            (.38,.125,.106,.056),(.402,.053,.055,.06)],'rice_white',2,.89)
    for i,(x,y,z) in enumerate([(-.535,-.331,.097),(-.328,-.35,.097),(-.445,-.341,.294)]):
        cube = e.block('sugar_cube',(x,y,z),(.191,.187,.194),'flour_white' if i==1 else 'rice_white',3+i,.009,True)
        e.turn([cube],(x,y,z),[-9,6,17][i])
    return e.finish('Three sugar cubes and a polished spoon set in a mound of sugar')
