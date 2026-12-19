"""Shared triangular process mark, with an individual catalyst specimen in front."""
from math import tau, sin, cos


def build_filter_media():
    e=MarketGoods('filter_media',26)
    e.pin('paper',(.273,0,.513),.283,.819,'paper',1,n=48)
    for j in range(22):
        a=j*tau/22
        e.block('rib',(.273+.288*cos(a),.288*sin(a),.509),(.046,.047,.785),'pearl',1,.012)
    for z in [.112,.94]:
        e.ring('cap',(.273,0,z),(0,0,1),.103,.343,.166,'navy',2)
        e.ring('trim',(.273,0,z+.085),(0,0,1),.303,.344,.021,'ice',2)
    e.pin('hole',(.273,0,.949),.107,.082,'char',3)
    e.pin('pad',(-.343,-.154,.125),.361,.249,'umber',4,n=56)
    e.pin('foam',(-.343,-.154,.242),.301,.063,'husk',5,n=48)
    for j in range(74):
        a=j*2.4
        r=.032*j**.5
        e.pin('pore',(-.343+r*cos(a),-.154+r*sin(a),.274),.008,.005,'umber',5,n=8)
    return e.done('Pleated cylindrical filter and perforated foam pad',[1,5])


def catalyst(kind):
    e=MarketGoods("catalyst_"+kind,16)
    if not e.small:
        for a,b in [((-.794,.46,.092),(0,.46,1.406)),((0,.46,1.406),(.796,.46,.092)),((-.846,.46,.092),(.968,.46,.092))]:
            e.rod(a,b,.084,'navy',1,12)
            e.rod(Vector(a)+Vector((0,-.082,.009)),Vector(b)+Vector((0,-.082,.009)),.012,'rolled',1)
        e.loft('arrow',[[(.911,y,-.071),(.911,y,.254),(1.086,y,.092)] for y in [.372,.55]],'navy',1)
    if kind=='alumina':
        for j in range(3):
            for i in range(3-j):
                e.oval(((i-1+j*.5)*.378,-.169+.056*j,.516+.294*j),(.215,.185,.188),'paper',2+j*3+i,-.699)
    elif kind=='co_mo':
        for j,(x,z) in enumerate([(-.265,.514),(.227,.514),(-.031,.827)]):
            for k in range(3):
                a=k*tau/3
                p=Vector((x+.103*sin(a),-.221,z+.103*cos(a)))
                e.rod(p,p+Vector((.316,.39,.073)),.102,'slate' if j==1 else 'enamel_teal',2+j)
    elif kind=='platinum':
        for j in range(5):
            prior=set(e.k.col.objects)
            e.block('foil',(0,0,.042),(.791,.322,.084),'slate' if j%2 else 'ice',2+j,.013)
            for s in (-1,1):
                e.rod((s*.299,-.139,.084),(s*.299,.139,.084),.008,'paper',2+j)
            e.layout(prior,((j-.5)*.581 if j<2 else 0,0,.351+max(0,j-1)*.087),.585*(1-j*2) if j<2 else 0)
    elif kind in ['iron','fischer_tropsch','cu_zn','vanadium']:
        dense=kind=='vanadium'
        for j in range(5 if dense else 2 if kind=='cu_zn' else 3):
            prior=set(e.k.col.objects)
            if kind=='cu_zn':
                e.block('plate',(0,0,.11),(.98,.61,.199),'ice' if j==0 else 'umber',2+j,.018)
                for k in range(6):
                    e.rod((-.399+k*.153,-.306,.047),(-.399+k*.153,-.306,.167),.012,'pearl' if j else 'slate',2+j)
                e.layout(prior,(0,0,.31+j*.201),.305)
            elif dense:
                e.block('cube',(0,0,.166),(.309,.293,.307),'slate',2+j,.019)
                for k in range(3):
                    e.rod((-.104,-.148,.063+k*.084),(.103,-.148,.063+k*.084),.008,'rolled',2+j)
                e.layout(prior,((j-1 if j<3 else j-3.5)*.389,0,.292+.312*(j//3)),.325+.15*sin(j))
            else:
                t='char' if kind=='iron' else 'slate' if j==0 else 'ice'
                w=.117
                e.loft('bar',[[(x*f,y*f,z) for x,y in [(-.159,-.486),(.159,-.486),(.159,.486),(-.159,.486)]] for f,z in [(1,0),(.79,w*1.74)]],t,j+2)
                e.block('stamp',(0,0,.204),(.084,.422,.009),'slate' if kind=='iron' else 'rolled',2+j,.003)
                if kind=='iron':
                    e.rod((-.125,-.381,.206),(-.125,.381,.206),.011,'pearl',j+2)
                    e.rod((-.125,-.381,.206),(.125,-.381,.206),.011,'pearl',j+2)
                e.layout(prior,((j-.5)*.316 if j<2 else 0,0,.374+(j//2)*w*1.74),-.986)
    elif kind=='zeolite':
        e.ring('dish',(0,0,.511),(0,0,1),.531,.568,.227,'ice',2)
        e.ring('rolled lip',(0,0,.621),(0,0,1),.527,.58,.039,'rolled',2)
        e.oval((0,0,.551),(.544,.54,.269),'pearl',3)
        for j in range(104):
            a=j*2.4
            r=.049*j**.5
            e.oval((r*cos(a),r*sin(a),.55+.263*(1-(r/.547)**2)**.5),(.025,)*3,'paper',3)
    else:
        e.pin('tank',(0,0,.679),.298,.995,'golden',2,'X',48)
        for x in (-.54,.54):
            for y in (-.277,.277):
                e.block('upright',(x,y,.672),(.062,.065,.691),'navy',3,.009)
            for z in [.35,.98]: e.block('brace',(x,0,z),(.062,.638,.065),'navy',3,.01)
        for z in [.35,.98]: e.block('rail',(0,-.291,z),(1.154,.064,.058),'navy',3,.01)
        e.block('plate',(.109,-.289,.677),(.648,.035,.297),'paper',4,.012)
        if not e.small:
            decal=formula_mesh(e.k.col,'mark','Al2R6',e.mat('char'),.529,.171)
            decal.data.transform(Matrix.Translation((.109,-.311,.677)) @ Matrix.Rotation(tau/4,4,'X'))
            e.part(decal,4)
        if e.small:
            e.block('stripe',(.109,-.311,.677),(.424,.013,.051),'navy',4)
            for z in [.35,.98]: e.block('rail',(0,.291,z),(1.154,.064,.058),'navy',3,.01)
            return e.done('Protected catalyst tank in transport frame')
        e.pin('glass',(-.358,-.374,.542),.177,.454,'ice',5,n=40)
        e.pin('fluid',(-.358,-.374,.492),.181,.304,'golden',6,n=40)
    return e.done(kind.replace('_',' ')+' process catalyst',[2,3])


for catalyst_id in ['alumina','co_mo','cu_zn','fischer_tropsch','iron','platinum','vanadium','zeolite','ziegler_natta']:
    globals()['build_catalyst_'+catalyst_id]=lambda key=catalyst_id: catalyst(key)
