from shells import *
from dining import dining

def servery(m):
    g=m.g;W=4*g;w=W-.855;B=m.box;C=m.cyl;R=m.rod
    m.group('Kitchen walls')
    k=['','wood','brick','cream'][g];trim=['','oak','gun','straw'][g]
    H=[0,2.61,4.39,3.82][g]
    wall(m,-.22,1.6,.11,w,H-.12,k)
    for a in [-1,1]:
        X=-.17+a*(w/2-.12)
        wall(m,X,.11,.11,2.97,H-.12,k,True)
        B(X,-1.44,.11,.174,.18,H-.091,trim)
        B(X,-1.44,.11,.245,.26,.236,'stone')
        if g==1:
            for y in (-1.43,1.43):
                m.beam((X,y,2.58),(-.22,y,3.83),.15,.179,'oak')
                m.beam((X,y,1.96),(X-.60*a,y,2.58),.104,.124,'pine')
                B(-.22,y,2.52,w,.171,.15,'wood')
                B(-.22,y,2.59,.135,.175,1.18,'pine')
            m.rot(-.22+a*.822,0,3.196,2.108,3.48,.107,'wood',(0,a*.605,0))
            for i in range(17):
                m.rot(-.22+a*.822,-1.61+i*.201,3.25+m.rand.uniform(-.014,.016),2.108,.19,.079,m.vary(m.rand.choice(["wood","oak","old","oak"])),(0,a*.605,0))
            R((X+.24*a,-1.71,2.53),(X+.24*a,1.72,2.53),.062,'gun')
            m.roundpipe([(X+.24*a,1.52,2.53),(X+.24*a,1.52,.34),(X+.24*a,1.75,.21)],.045,'gun')
        else:
            B(X,-1.41,2.53,.23,.26,H-2.53,trim)
            window(m,X+a*.146,.46,1.68,1.62,.73,True,'gun',4,2)
    if g==1:
        m.group('Hearth')
        C(0,.41,.11,.77,.38,'mortar',24)
        for j in range(3):
            for i in range(12):
                a=tau*(i+.5*j)/12
                m.rot(.695*cos(a),.41+.695*sin(a),.181+j*.145,.194,.343,.14,m.vary('stone'),(0,0,a))
        C(0,.41,.534,.54,.05,'black')
        for j in range(44):
            a=2.399*j
            r=.072*sqrt(j)
            m.oval(r*cos(a),.41+r*sin(a),.576,.091,.069,.058,m.rand.choice(['iron','ember','red','ember']),8)
        for j in range(5):
            a=j*tau/5
            m.rod((.41*cos(a),.41+.41*sin(a),.592),(.08*cos(a),.41+.08*sin(a),.643),.066,'old',9)
        B(.03,.41,2.62,3.14,.143,.137,'oak')
        for a in (-1,1):R((0,.41,2.62),(.453*a,.41,1.35),.017,'iron')
        m.group('Cooking pot',(0,.41,1.36))
        m.oval(0,.41,1.06,.498,.498,.415,'iron',32)
        C(0,.41,1.04,.487,.265,'iron')
        C(0,.41,1.305,.444,.008,'food')
        m.ring(0,.41,1.31,.493,.026,'gun')
        m.group('Prep bench');bench(m,.99,.73,.1,.63,1.25,.86)
        m.lamp(-.59,.48,1.83,24)
        R((-.59,.48,2),(-.59,.48,2.75),.022,'iron')
        for key in ('Hearth','Cooking pot'):
            obj=m.parts[key]
            obj.vertices=[(x-.245,y-.432,z) for x,y,z in obj.vertices]
        m.pivots['Cooking pot']=(-.245,-.022,1.36)
        for j in range(8):
            R((-.192,-1.652+j*.425,3.888),(-.192,-1.227+j*.425,3.888),.087,'old')
        for a in (-1,1):
            for y in [-1.27,-.49,.32,1.24]:
                B(-.17+a*(w/2-.014),y,.11,.112,.084,2.5,'oak')
            for h in (.36,1.65,2.37):B(-.17+a*(w/2-.022),.01,h,.14,3.03,.118,'oak')
    else:
        roof(m,-.22,.03,H,w+.34,3.58,.18,'steel')
        drain(m,-.22,-1.79,H-.115,w+.33)
        m.group('Counter windows')
        wall(m,-.22,-1.425,2.846,w,H-2.846,k)
        for i in range(5):
            pitch=(w-.44)/5
            x=-.22+(i-2)*pitch
            z=3.22 if g==2 else 3.015
            h=.96 if g==2 else .521
            B(x,-1.584,z,pitch-.012,.11,h,trim)
            rows=2 if g==2 else 1
            for j in range(4):
                for u in range(rows):
                    X=x+(j-1.5)*pitch/4
                    Z=z+.029+h*u/rows
                    pane=m.rand.choice(['smoked','smoked','bronze','lightglass']) if g==2 else 'lightglass'
                    B(X,-1.645,Z,pitch*.25-.045,.025,h/rows-.052,pane)
                    if g==2 and (i+j)%2==0:
                        m.beam((X-pitch*.081,-1.663,Z+.029),(X+pitch*.071,-1.663,Z+.343),.021,.01,'BAAF94')
                    B(X,-1.665,Z,.016,.013,h/rows-.052,'board' if g==2 else 'silver')
        B(-.22,-1.618,z-.045,w-.281,.19,.073,'steel')
        if g==3:B(-.22,-1.493,3.56,w+.081,.31,.211,'straw')
        B(-.22,-1.4,2.816,w,.25,.151,trim)
        for a in [-1,1]:
            X=-.22+a*(w/2-.209)
            wall(m,X,-1.413,.11,.42,2.44,k)
        if g==2:
            m.rot(-.16,-1.82,2.719,w-.63,.713,.09,'steel',(.28,0,0))
            for i in range(14):m.rot(-.16+(i-6.5)*(w-.72)/13,-1.83,2.776,.035,.727,.038,'galv',(.28,0,0))
            flue(m,.34,.68,H+.082,.22,1.16)
            for x in [-1.31,1.92]:R((.34,.68,H+1.041),(x,.09,H+.146),.012,'gun')
            R((-3.552,-1.596,3.041),(3.066,-1.596,3.041),.026,'black')
            for xx in [-2.58,-.22,2.14]:
                m.roundpipe([(xx,-1.55,3.04),(xx,-2.306,3.04),(xx,-2.306,2.934)],.033,'black')
                m.lamp(xx,-2.306,2.683,23)
            for a in [-1,1]:
                X=-.16+a*3.098
                m.beam((X,-1.52,2.12),(X,-2.157,2.582),.059,.058,'iron')
        for j in range(g):
            x=(j-(g-1)/2)*4
            if g==3:vent(m,x,.29,H+.102,.423)
            X=x+.27 if g==2 else x*.946
            m.group('Range '+str(j+1))
            B(X,.48,.12,1.62,.93,.912,'steel',.052)
            B(X,.48,1.032,1.69,1.04,.067,'black')
            m.group('Oven door '+str(j+1),(X,-.036,.29))
            B(X,-.012,.292,1.35,.085,.448,'gun')
            B(X,-.071,.381,1.12,.024,.277,'glass')
            R((X-.56,-.109,.752),(X+.56,-.109,.752),.032,'silver')
            m.group('Range '+str(j+1))
            for i in range(5):R((X-.56+.277*i,.01,.923),(X-.56+.277*i,-.082,.923),.064,'iron',14)
            for i in [-1,1]:
                xx=X+i*.386;h=.335+j*.037+.062*i
                C(xx,.42,1.11,.244,h,'silver')
                C(xx,.42,1.11+h,.263,.044,'bright',24,.124)
                C(xx,.42,1.15+h,.055,.053,'iron')
                for a in [-1,1]:B(xx+.305*a,.42,1.05+h,.153,.051,.041,'gun')
            B(X,.477,2.14,2.1,1.41,.43,'steel',.052,.64)
            B(X,.477,2.073,2.16,1.437,.087,'galv')
            for i in range(20):B(X-.926+.096*i,.488,2.035,.04,1.21,.047,'gun')
            B(X,.705,2.55,.73,.72,H-2.42,'steel')
            B(X,-.248,2.135,1.27,.033,.058,'cool')
            B(X,-.368,2.173,2.06,.341,.252,'galv',.017,.92)
            for u in range(10):B(X-.807+u*.182,-.541,2.233,.122,.016,.075,'gun')
            B(X,-.48,2.134,1.787,.128,.043,'lamp')
            m.lamp(X,-.434,2.057,182,'lamp')
            m.roundpipe([(X+.71,1.38,.35),(X+.71,1.38,1.69),(X-.7,1.38,1.69)],.035)
            if j<g-1:
                bench(m,x+2,.536,.11,2.26,.98,.964,'wood' if g==2 else 'silver')
                for n in range(6):
                    xx=x+1.39+n*.218
                    R((xx,1.19,1.76),(xx,1.19,1.44),.019,'silver')
                    m.oval(xx,1.19,1.41,.071,.046,.093,'galv')
                R((x+1.2,1.19,1.788),(x+2.66,1.19,1.788),.026,'iron')
                B(x+1.87,.42,1.08,.84,.45,.04,'pine')
                for i in range(4):
                    if g==2:m.oval(x+1.59+.143*i,.43,1.204,.12,.106,.118,'crop')
                    else:B(x+1.89,.51,1.139+.049*i,.692,.39,.043,'silver',.032,.92)
                if g==3:
                    for u in [-.22,-.078,.08,.22]:m.oval(x+1.89+u,.51,1.34,.067,.136,.062,'grain')
    m.group('Pantry')
    X=-w/2+.3
    for j in range(3):
        B(X,.31,.23+j*.615,.68 if g>1 else .52,1.51,.081,'wood')
        for i in [-1,1]:
            if g==1:sack(m,X,.31+.39*i,.312+j*.615,.65)
            else:crate(m,X,.31+.38*i,.312+j*.615,.623,.627,.43)
    for y in [-.4,1.02]:
        for i in [-1,1]:B(X+.28*i,y,.1,.066,.065,2.05,'oak')
    m.group('Serving counter')
    L=w-1.69 if g>1 else 1.88
    X=.356 if g>1 else -.54
    if g>1:wall(m,X,-1.39,.11,L,.83,k)
    if g==3:
        for side in (-1,1):
            B(-.22+side*(w/2-.182),-1.589,.141,.296,.167,3.528,'straw')
        B(-.22,-1.59,3.61,w+.061,.201,.178,'straw')
    elif g==2:
        for side in [-1,1]:B(-.22+side*(w/2-.194),-1.59,.15,.143,.128,2.752,'brick')
    else:feet(m,X,-1.39,.11,L-.14,.347,.827,'oak')
    B(X,-1.421,.944,L+.12,.637,.09,'silver' if g>1 else 'wood',.016)
    if g>1:
        for i in range(2):
            for j in range(6):B(X+L*.374+i*.47,-1.41,1.04+j*.052,.414,.335,.044,'white',.054,.91)
    else:barrel(m,.997,-1.34,.11,.337,.82)
    m.group('Wash station')
    X=W*.5-.433
    feet(m,X,.01,.1,.414,.64,.69)
    B(X,.01,.76,.573,.91,.243,'galv',.027)
    B(X,.01,1.006,.49,.83,.01,'gun')
    m.roundpipe([(X-.196,.19,.95),(X-.196,.19,1.36),(X+.02,.19,1.36),(X+.02,.19,1.24)],.021)
    if g>1:
        tank(m,X,1.06,1.11,.25,1.04,'steel',.15)
        m.roundpipe([(X,1.06,1.11),(X,1.06,.51),(X,.18,.51),(X,.18,.78)],.044)
        B(X-.27,1.06,1.41,.72,.2,.07,'gun')

def build(m):
    servery(m)
    m.place(-4 if m.g==3 else 0,[0,2,2.94,5.89][m.g])
    dining(m)
    if m.g==1:covered_bays(m)

def covered_bays(m):
    """Keep the hand-fired hearth at human scale and work from both flanks."""
    B=m.box;R=m.rod
    for side in (-1,1):
        m.group('Provisions shed' if side<0 else 'Covered preparation bench')
        x=-.19+side*3.145
        inner=-.19+side*1.642
        outer=-.19+side*4.412
        for y in (.254,3.512):
            for X in (inner,outer):
                high=2.493 if X==inner else 2.137
                B(X,y,.105,.244,.244,.271,'stone',.032)
                B(X,y,.371,.142,.142,high-.307,'oak')
                B(X,y,.393,.167,.167,.058,'iron')
                m.beam((X,y,high-.564),(X+(.437 if X==inner else -.437)*side,y,high-.084),.096,.11,'wood')
            m.beam((inner,y,2.472),(outer,y,2.116),.154,.135,'oak')
        for X,h in ((inner,2.469),(outer,2.113)):
            B(X,1.902,h-.082,.164,3.676,.134,'old')
        # Boards slope away from the central fire and lap over the eaves.
        for j in range(20):
            m.rot(x, .079+j*.192,2.325,3.07,.209,.081,
                  m.vary(m.rand.choice(('old','oak','wood'))),(.038,side*.128,0))
        R((x+1.518*side,-.026,2.049),(x+1.518*side,3.832,2.049),.061,'gun')
        m.roundpipe([(x+1.518*side,3.681,2.058),(outer,3.681,1.91),(outer,3.681,.37),(outer,3.849,.231)],.051,'steel')
        for j in range(13):
            B(x+(j-6)*.197,3.545,.113,.185,.094,1.636,m.vary('oak'))
        for z in (.369,1.354):B(x,3.472,z,2.64,.093,.105,'wood')
        if side<0:
            for i in range(2):
                B(x,2.934,.258+i*.86,2.522,.88,.097,'wood')
                for j in range(4):sack(m,x-.93+j*.605,2.924,.356+i*.86,.815)
            for X in (x-1.146,x+1.146):
                for y in (2.576,3.23):B(X,y,.107,.099,.089,1.355,'oak')
            for dx in (-.961,0,.961):crate(m,x+dx,.646,.11,.833,.741,.617)
            crate(m,x-.961,.646,.732,.752,.726,.523)
        else:
            bench(m,x,.697,.108,2.282,.891,.887,'wood')
            B(x+.359,.709,.996,.893,.582,.063,'end',.056)
            for i in range(6):
                m.oval(x+.222+.173*(i%3),.571+.186*(i//3),1.137,.088,.081,.082,'food' if i%2 else 'crop')
            for i in range(6):m.cyl(x-.658,.693,.996+i*.057,.241,.055,'cream',24,.202)
            for i in range(2):barrel(m,x+.634-i*.941,2.925,.11,.4,1.104,'oak')
    m.group('Covered wood store')
    for j in range(4):
        for i in range(5-j):
            y=-1.913+.242*i+.121*j
            R((-4.772,y,.253+.211*j),(-3.024+.089*sin(i+j),y,.253+.211*j),.123,m.vary('old'),12)
            tip=-3.024+.089*sin(i+j)
            R((tip,y,.253+.211*j),(tip+.01,y,.253+.211*j),.104,'end',12)
    for y in (-2.047,-.807):
        for x in (-4.647,-3.221):B(x,y,.109,.081,.081,.861,'oak')
    for x in (3.91,4.154):
        B(x,-1.583,.11,.119,2.462,.107,'wood')
    for j in range(3):crate(m,4.025,-2.33+.81*j,.218,.865,.709,.489)
