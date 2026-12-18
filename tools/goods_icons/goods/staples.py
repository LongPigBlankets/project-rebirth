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
    # Pinch the corners out at floor level. Let the pleats turn and die away
    # down the bag, so the folds at the neck don't run down to the feet.
    def drape(name, x, y, profile, paint, label):
        loops = []
        for z,w,d,fold,twist,wave,foot in profile:
            row = []
            for i in range(48):
                a = pi*i/24
                t = a+twist
                ripple = .65*cos(7*t)+.42*sin(5*t+1)+.33*cos(11*t-.6)
                # A few deep, narrow valleys between broad panels of cloth.
                valley = (.5+.5*sin(6*t+.6*sin(3*t)))**5
                r = 1+fold*(.86*ripple-1.8*valley)
                toe = foot*(cos(a)**10)
                row.append((x+(w*r+toe)*cos(a)+.016*sin(z*7),
                            y+d*r*sin(a)-toe*.48,
                            z+wave*(.56*sin(3*a)+.34*cos(7*a)+.24*sin(5*a+.6))))
            loops.append(row)
        return e.soft_loft(name,loops,paint,label)

    x,y = -.215,.326
    tied = drape('tied_sack',x,y,[
        (.006,.29,.25,.02,0,0,.035),(.028,.369,.328,.056,0,.012,.068),
        (.129,.38,.36,.103,.16,.024,.025),(.23,.375,.341,.065,.32,.008,0),
        (.53,.364,.34,.051,.06,.018,0),(.71,.35,.327,.099,-.06,.016,0),
        (.827,.309,.29,.148,-.16,.011,0),(.94,.205,.211,.19,-.28,.009,0),
        (1.015,.084,.087,.28,-.32,.008,0),(1.067,.071,.081,.17,-.33,.006,0),
        (1.128,.169,.13,.29,-.33,.012,0),(1.203,.255,.175,.176,-.35,.076,0),
        (1.221,.201,.14,.178,-.35,.074,0)],'jute_light',1)
    e.hosts.append(tied.name)
    for j in range(2):
        e.pipe('twine',[(x+.014+.101*cos(a),y+.109*sin(a),1.03+.028*j+.01*sin(a+1))
                        for a in (pi*i/24 for i in range(50))],.021,'canvas_gold',2)
    e.oval('knot',(x+.047,y-.117,1.057),(.042,.032,.039),'canvas_gold',2,-.5)
    for hand in (-1,1):
        e.pipe('end',[(x+.055+.034*hand*t-.055*t*t,y-.121-.193*t,
                       1.06-.077*t-.057*t*t) for t in (j/20 for j in range(21))],
               .015,'canvas_gold',2)

    x,y = .322,-.158
    open_bag = drape('open_sack',x,y,[
        (.008,.308,.241,.034,.25,0,.074),(.018,.396,.326,.06,.18,.009,.097),
        (.085,.39,.34,.143,.05,.032,.038),(.162,.356,.318,.109,-.28,.04,0),
        (.31,.388,.341,.036,-.5,.01,0),(.48,.374,.308,.074,-.14,.008,0),
        (.566,.321,.287,.13,.18,.04,0),(.64,.332,.28,.044,.29,.024,0)],'jute',3)
    e.hosts.append(open_bag.name)
    # The cuff doubles back inside, with a lower front edge to expose the flour.
    drape('rolled_cuff',x,y,[
        (.615,.318,.283,.025,.2,.032,0),(.578,.368,.32,.073,.18,.042,0),
        (.604,.409,.352,.076,.12,.047,0),(.687,.401,.342,.068,-.03,.034,0),
        (.726,.404,.348,.061,-.09,.033,0),(.763,.374,.325,.069,-.15,.038,0),
        (.752,.34,.29,.06,-.15,.033,0),(.718,.323,.277,.065,-.13,.024,0),
        (.62,.304,.27,.04,-.12,.014,0)],'jute_light',4)
    drape('milled_flour',x,y,[
        (.647,.347,.299,.025,.05,.008,0),(.715,.365,.311,.04,.013,.017,0),
        (.764,.294,.25,.066,.14,.025,0),(.827,.18,.169,.073,.31,.026,0),
        (.916,.099,.091,.111,.42,.019,0),(.957,.043,.04,.14,.5,.01,0),
        (.962,.02,.017,.14,.4,.003,0)],'flour_white',5)
    for i in range(2):
        before = set(e.k.col.objects)
        x,y = -.58+i*.298,-.273-i*.262
        loops = []
        for z,w,d,tuck in [(.002,.164,.117,.01),(.027,.178,.138,.003),
                            (.088,.162,.13,.016),(.2,.158,.127,.009),
                            (.38,.151,.119,.023),(.47,.14,.109,.005),
                            (.557,.159,.027,.023),(.61,.155,.014,.006)]:
            row = []
            for j in range(24):
                a = pi*j/12
                row.append((x+w*signed_power(cos(a),.22)+.021*z+.008*sin(13*z+2*a),
                            y+d*signed_power(sin(a),.26)+tuck*sin(5*a+11*z),
                            z+min(z,.01)*sin(a*3+z*10)))
            loops.append(row)
        e.soft_loft('paper_packet',loops,'flour_white',6+i)
        e.soft_loft('folded_seal',[[(x+u,y+v,z+.017*u+.006*sin(18*u))
                     for v,z in [(-.078,.519),(-.033,.616),(.025,.615),(.061,.525),
                                 (.035,.525),(-.012,.579),(-.057,.515)]]
                     for u in (-.157,-.154,-.031,.11,.169,.173)],'flour_white',8+i)
        if i:
            # The wheat is one printed device. Its kernels share the paper's ink mask.
            def print_at(u,v):
                return (x+.33*v+u,y-.167+.02*v,.276+v-.33*u)
            e.pipe('stem',[print_at(0,-.164),print_at(0,.139)],.007,'enamel_brown',7)
            for hand in (-1,1):
                for j in range(4):
                    e.oval('grain',print_at(hand*.027,.046*j-.062),
                           (.016,.009,.041),'enamel_brown',7,.31+hand*.68)
            e.oval('awn',print_at(0,.146),(.016,.009,.04),'enamel_brown',7,.33)
        e.turn(set(e.k.col.objects)-before,(x,y,0),-14 if i else 9)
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
