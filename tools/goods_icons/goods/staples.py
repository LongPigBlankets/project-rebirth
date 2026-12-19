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

    def wheat_print(self, x, y, z, scale, paint, label):
        self.pipe('stem',[(x,y,z-.17*scale),(x,y,z+.117*scale)],.009*scale,paint,label)
        for hand in (-1,1):
            for i in range(4):
                self.oval('ear',(x+hand*.033*scale,y,z+(.049*i-.06)*scale),
                          (.021*scale,.011*scale,.046*scale),paint,label,hand*.84)
        self.oval('tip',(x,y,z+.148*scale),(.021*scale,.011*scale,.042*scale),paint,label)

    def sack(self, height, ink, wheat=True):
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
        if not wheat: return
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

    def ear(x, y, z, tilt, slim, label):
        start = set(e.k.col.objects)
        def axis(h):
            return .086*h*h-.048*h
        e.pipe('straw',[(axis(t),0,t) for t in (j/16 for j in range(21))],
               .026,'grain_husk',label)
        e.soft_loft('rachis',[[(axis(t)+.056*cos(a),.038*sin(a),t)
                    for a in (j*pi/6 for j in range(12))]
                    for t in (.317,.45,.88,1.129,1.23)],'canvas_gold',label)
        e.pipe('fibre',[(axis(t)-.009,-.024,t) for t in (j/24 for j in range(11))],
               .007,'wheat_light',label)
        for i in range(11):
            side = -1 if i%2==0 else 1
            h = .268+i*.089
            w = (.095+.011*sin(.57*i)-.0013*i)*slim
            tilt_husk = side*(.59+.107*sin(3.5*i)-.009*i)*slim+.058*h
            if i==10:
                tilt_husk = .144
            origin = Matrix.Translation((axis(h),-.006*i,h))
            pose = origin @ Matrix.Rotation(tilt_husk,4,'Y')
            mark = label+i%2
            # The glumes taper at both ends, with a bowed keel catching the light.
            for name,profile,shade in [
                ('glume',[(0,.071),(.06,.53),(.137,1),(.215,.92),(.278,.59),
                          (.308,.14),(.338,.02)],'grain_husk'),
                ('keel',[(.061,.02),(.124,.26),(.186,.472),(.253,.286),(.29,.025)],'wheat_light')]:
                loops = []
                for t,r in profile:
                    u = side*.021*sin(15*t)
                    v = 0
                    if name=='keel':
                        u -= .22*w
                        v = -.78*w*sin(9.4*t)
                    loops.append([(u+w*r*cos(a),v+w*r*.89*sin(a),t)
                                  for a in (pi*j/8 for j in range(16))])
                ob = e.soft_loft(name,loops,shade,mark)
                ob.data.transform(pose)
                if i==10 and name=='glume':
                    e.hosts.append(ob.name)
            if i>=7 or (slim<1 and i in (2,5)):
                length = (.115 if slim==1 else .222)+.05*sin(5*i)
                tip = e.soft_loft('awn',[[(-side*.027+side*.052*t*t+w*cos(a),w*sin(a),.289+t*length)
                                  for a in (pi*j/5 for j in range(10))]
                                  for t,w in [(0,.019),(.37,.014),(.69,.009),(1,.002)]],
                                  'grain_husk',mark)
                tip.data.transform(pose)
        for ob in set(e.k.col.objects)-start:
            ob.data.transform(Matrix.Translation((x,y,z)) @ Matrix.Rotation(tilt,4,'Y'))
    ear(-.59,.104,.052,.437,1,1)
    ear(-.66,-.082,.104,.945,.786,4)
    for i,(x,y,z,t,length) in enumerate([(-.23,-.151,.117,1.14,.126),(.091,-.111,.15,1.19,.141),
                 (.388,-.125,.171,1.36,.127),(-.018,-.3,.139,1.16,.157),(.266,-.281,.084,1.84,.112)]):
        pose = Matrix.Translation((x,y,z)) @ Matrix.Rotation(t,4,'Y')
        grain = e.soft_loft('wheat',[[(w*cos(a),w*sin(a),length*u)
                            for a in (pi*j/8 for j in range(16))] for u,w in
                            [(-1,.017),(-.79,.061),(-.18,.081),(.42,.078),(.91,.046),(1,.012)]],
                            'grain_husk',8+i)
        grain.data.transform(pose)
        groove = e.soft_loft('groove',[[(-.009*sin(u*4)+r*cos(a),y0+.004*sin(a),length*u)
                             for a in (pi*j/5 for j in range(10))] for u,y0,r in
                             [(-.99,-.03,.002),(-.73,-.07,.008),(-.12,-.086,.012),
                              (.49,-.082,.009),(.88,-.054,.002)]],'enamel_brown',8+i)
        groove.data.transform(pose)
    return e.finish('Two ears of wheat with golden husks, awns and loose grains')


def build_rice():
    from random import Random
    e = Staple('rice',0,14)
    if globals().get('RB_CARGO'):
        loose_heap(e,['rice_white','cream','milk','label_paper'],.012,.0028,.194)
        return e.finish('Cream rice mound with slender loose kernels')

    # Sweep a tapered hull or a polished grain between two points in the picture.
    def kernel(start,end,width,tone,label,hull=False):
        axis = Vector(end)-Vector(start)
        lateral = Vector((-axis.z,0,axis.x)).normalized()
        loops = []
        for j in range(13):
            t = .5-.498*cos(pi*j/12)
            c = Vector(start)+axis*t+lateral*(.34*width*sin(pi*t))
            w = width*(4*t*(1-t))**(.86 if hull else .56)
            loops.append([c+lateral*(w*cos(a))+Vector((0,-1.12*w*sin(a),0))
                         for a in (pi*k/8 for k in range(16))])
        grain = e.loft('paddy' if hull else 'long_grain',loops,tone,label)
        for face in grain.data.polygons:
            face.use_smooth = True

    # The weight of the seeds bends the stem and each smaller branch.
    def stem(t):
        return (-.584+1.202*t,.176,.016+3.744*t-3.39*t*t)
    e.pipe('stalk',[stem(i/40) for i in range(41)],.014,'canvas_gold',1)
    e.soft_loft('blade',[[(-.597+.082*t+.202*t**4+w*cos(a),.2+.024*sin(a),.022+1.026*t)
                         for a in (pi*j/8 for j in range(16))] for t,w in
                         [(0,.008),(.32,.051),(.59,.069),(.86,.041),(1,.002)]],'cap_olive',2)
    for i,(t0,span,rise,drop) in enumerate([
            (.178,.187,.219,.213),(.294,.312,.128,.332),(.421,.192,.074,.275),
            (.541,.226,.141,.07),(.605,.118,-.046,.319),(.763,.187,.001,.115),
            (.896,.112,-.119,.096)]):
        x,y,z = stem(t0)
        path = [(x+span*t,y-.021*i,z+rise*t-drop*t*t) for t in (j/20 for j in range(21))]
        e.pipe('branch',path,.008,'grain_husk',3)
        for j in ((7,20) if i in (0,3,4) else (7,14,20)):
            a,b,c = path[j]
            tilt = (.16 if j==7 else .42 if j==14 else 1.14)+.32*cos(i*1.7)-.07*i
            kernel((a,b,c),(a+.15*sin(tilt),b-.011,c-.152*cos(tilt)),.033,
                   'grain_husk' if j!=20 else 'wheat_light',4+i%2,True)
    # Break up the rows with mixed grain lengths and crosswise kernels, over
    # an ivory core that closes any pinholes between adjacent grains.
    rng = Random(5401)
    pile = e.soft_loft('rice',[[(-.052+w*cos(a),-.128+d*sin(a),h)
                       for a in (pi*j/16 for j in range(32))] for w,d,h in
                       [(.573,.084,.029),(.651,.112,.093),(.345,.091,.275),
                        (.191,.081,.419),(.028,.039,.467)]],'flour_white',6)
    e.hosts.append(pile.name)
    for i in range(8):
        for j in range(15-i*2):
            x = -.046+(j-7+i)*.088+rng.uniform(-.03,.03)
            z = .087+i*.055+rng.uniform(-.017,.017)
            y = -.31+.013*i+rng.uniform(-.04,.011)
            tilt = rng.uniform(.83,1.51)*(1 if x<0 else -1)
            if rng.random()<.31:
                tilt *= -1
            if i==0:
                tilt = 1.37+.25*sin(j*2)
            half = rng.uniform(.081,.127)
            dx,dz = half*sin(tilt),half*cos(tilt)
            kernel((x-dx,y,z-dz),(x+dx,y,z+dz),rng.uniform(.027,.042),
                   rng.choice(('rice_white','flour_white','cream')),6)
    for i,(x,t) in enumerate([(-.024,1.24),(.19,1.34),(.419,1.78)]):
        dx,dz = .136*sin(t),.136*cos(t)
        kernel((x-dx,-.45,.064-dz),(x+dx,-.45,.064+dz),.039,'rice_white',7+i)
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Diagonal((1,1,1.206,1)))
    return e.finish('Loose ivory rice grains under a ripe, arching rice panicle')


def build_sugar():
    e = Staple('sugar', 0, 22)
    if globals().get('RB_CARGO'):
        e.sack(.111,'cap_wine')
        return e.finish('Brown sewn sugar sack with red stripes and three white cubes')
    # Narrow the dished bowl into a round-edged handle. Give the polished
    # strip its own taper so it runs continuously into the flared end.
    profile = [(-.218,.011,.066),(-.209,.082,.05),(-.162,.148,.031),(-.07,.186,.012),
               (.036,.18,.019),(.131,.133,.057),(.186,.073,.071),(.223,.039,.076),
               (.298,.032,.089),(.491,.041,.114),(.681,.064,.13),(.822,.098,.14),
               (.898,.101,.142),(.962,.078,.143),(.994,.036,.142),(.998,.007,.141)]
    loops,glint = [],[]
    for z,w,y in profile:
        depth = min(.096,w*.65)
        def strip(offset):
            return [(w*t,y+offset-depth*t*t,z) for t in (j/8 for j in range(-8,9))]
        loops.append(strip(0)+strip(.022)[::-1])
        if z>.13:
            glint.append([(w*t,y-depth*t*t-.007+.004*sin(a),z)
                          for a in (i*pi/6 for i in range(12))
                          for t in [-.57+(.234 if z>.298 else .152)*cos(a)]])
    spoon = e.soft_loft('silver_spoon',loops,'steel',1)
    e.hosts.append(spoon.name)
    highlight = e.soft_loft('handle_glint',glint,'rice_white',1)
    highlight.data.materials[0] = rb_flat('cream_print')
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Translation((.091,.052,.379)) @ Matrix.Rotation(.607,4,'Y'))

    # A low ridge of poured sugar with uneven shoulders and a spreading foot.
    loops = []
    for h,w,d,shift in [(.003,.552,.326,.034),(.015,.634,.355,.019),
                        (.053,.591,.363,.041),(.117,.486,.311,.03),
                        (.212,.392,.275,.015),(.323,.271,.207,-.006),
                        (.406,.155,.124,-.047),(.468,.095,.073,-.083),(.482,.034,.032,-.09)]:
        row = []
        for i in range(40):
            a = i*pi/20
            r = 1+.033*cos(7*a+13*h)+.05*sin(4*a-9*h)+.022*sin(11*a+h)
            row.append((shift+w*r*cos(a),-.009+d*r*sin(a),
                        h+min(h*.57,.015)*(.65*cos(3*a+7*h)+.33*sin(9*a))))
        loops.append(row)
    mound = e.soft_loft('sugar_mound',loops,'rice_white',2)
    e.hosts.append(mound.name)
    for i,(x,y,z) in enumerate([(-.535,-.331,.097),(-.328,-.35,.097),(-.445,-.341,.294)]):
        cube = e.block('sugar_cube',(x,y,z),(.191,.187,.194),
                       'flour_white' if i==1 else 'rice_white',3+i,.015,True)
        e.turn([cube],(x,y,z),[-9,6,12][i])
    info = e.finish('Three sugar cubes and a polished spoon set in a mound of sugar')
    # Keep the reflected band unbroken at inventory scale.
    info['stipple']['groups'][0]['labels'].remove(1)
    return info
