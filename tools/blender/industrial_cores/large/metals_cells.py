"""Open electrowinning cells under the paired travelling bridges."""
from equipment import SIDES, palette, metals, panel, rail
from polymer_finish import union

palette.update(electrolyte='25414A', cathode='BE6A45', oxidebar='884932',
               acidproof='828682', contact='DA8859', leadplate='626466')
metals.update(('cathode','oxidebar','contact','leadplate'))
CENTRES=(-11,-7,-3,3,7,11)


def vat(m,x,y):
    # Acid-resistant liner, exposed wall ribs and an actual open top.
    m.box(x,y,.113,3.324,6.59,.576,'concrete',.067)
    m.box(x,y,.682,3.18,6.466,.212,'gun')
    m.box(x,y,.867,2.878,6.178,1.68,'electrolyte')
    for s in SIDES:
        m.box(x+s*1.509,y,.869,.162,6.49,1.857,'acidproof')
        m.box(x+s*1.509,y,2.701,.202,6.506,.099,'gun')
        m.box(x,y+s*3.158,.869,2.904,.166,1.863,'acidproof')
        m.box(x,y+s*3.158,2.697,2.886,.19,.103,'gun')
        for i in range(9):
            a=x+(i-4)*.331
            m.box(a,y+s*3.249,.874,.056,.067,1.791,'steel')
        for i in range(7):
            v=y-3.048+1.016*i
            a=x+s*1.612
            m.box(a,v,.73,.107,.149,2.06,'steel')
            m.box(a,v,2.626,.17,.244,.142,'galv')
            for z in (1.04,2.355):
                m.rod((a,v,z),(a+s*.086,v,z),.054,'steel',6)
        for z in (1.168,2.427):
            m.box(x,y+s*3.268,z,3.19,.074,.092,'steel')
            m.box(x+s*1.628,y,z,.066,6.51,.085,'steel')
        # Ceramic bearing blocks on the two longitudinal conductors.
        for i in range(9):
            v=y-2.896+i*.724
            m.box(x+s*1.546,v,2.791,.243,.206,.081,'ivory')
        m.box(x+s*1.551,y,2.862,.161,6.51,.095,'oxidebar')
        m.box(x+s*1.542,y,2.939,.074,6.495,.034,'contact')


def cells(m):
    for x in CENTRES:
        m.group('Cell bank %g'%x)
        for row in range(6):
            y=-53.57+row*6.79
            vat(m,x,y)
            for j in range(17):
                # Fixed anode plates occupy half-pitch positions. The lifted
                # bundle has eleven vacant cathode slots directly below it.
                v=y+(j-8)*.362
                if j<16:
                    m.box(x,v+.181,2.417,2.79,.068,.336,'leadplate')
                    m.box(x,v+.181,2.749,3.015,.101,.101,'steel')
                if x==-7 and row==1 and 3<=j<=13:continue
                m.box(x,v,2.421,2.644,.088,.542,m.vary('cathode'))
                m.box(x,v,2.963,3.288,.122,.122,m.vary('copper'))
                for s in SIDES:
                    m.box(x+s*1.215,v,3.083,.127,.127,.033,'contact')
            if row<5:
                for s in SIDES:
                    m.box(x+s*1.543,y+3.392,2.867,.159,.535,.107,'cathode')
        # Front-end disconnect cabinet with covered leads and signal lamps.
        m.group('Cell switchgear %g'%x)
        m.box(x,-57.245,.109,1.437,.632,.239,'concrete',.034)
        panel(m,x,-57.271,.344,1.274,1.713)
        m.box(x,-57.254,2.056,1.327,.43,.077,'galv')
        for s in SIDES:
            m.roundpipe([(x+s*.48,-57.271,1.741),(x+s*.976,-57.271,1.741),
                         (x+s*1.546,-57.271,2.355),(x+s*1.546,-57.271,2.92),
                         (x+s*1.546,-56.75,2.92)],.086,'oxidebar',.251)
            for k in range(4):
                m.box(x+s*.425,-57.422,.57+k*.063,.258,.047,.031,'steel')
            rail(m,(x+s*.84,-57.94,.116),(x+s*1.611,-57.94,.116))
            m.box(x+s*.805,-57.98,.112,.094,1.068,.115,'yellow')

    m.group('Cell bay / central aisle')
    for s in SIDES:
        rail(m,(s*1.181,-57.03,.108),(s*1.181,-16.413,.108))
        m.box(s*1.067,-36.71,.112,.097,41.115,.015,'yellow')
        m.box(s*7.01,-58.731,.113,11.611,.124,.016,'yellow')
    for j in range(6):
        y=-53.57+6.79*j
        for s in SIDES:
            m.box(s*7,y-3.404,.114,11.69,.168,.031,'gun')
            for i in range(40):
                m.box(s*7+(i-19.5)*.286,y-3.404,.143,.242,.177,.018,'steel')
    # Segmented mist extraction, supported outside the live contact bars.
    for s in SIDES:
        m.group('Mist main %g'%s)
        u=s*12.984
        m.roundpipe([(u,-56.57,.133),(u,-56.57,3.17),(u,-14.73,3.17),
                     (u,-14.73,.141)],.135,'sage',.524)
        for i in range(6):
            v=-53.57+i*6.79
            m.box(u,v,.112,.287,.457,.261,'concrete')
            m.box(u,v,.373,.131,.176,2.684,'iron')
            m.ring(u,v,3.17,.148,.032,'steel','Y',20)
            union(m,(u,v-1.06,3.17),(0,1,0),.135)
            m.roundpipe([(u,v+2.93,3.17),(u,v+3.383,3.17),
                         (s*11.87,v+3.383,3.17),(s*11.87,v+3.383,2.502)],.091,'steel',.21)
            m.box(s*11.87,v+3.326,2.362,.556,.222,.207,'gun')
