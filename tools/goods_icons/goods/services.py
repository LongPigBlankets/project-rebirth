"""Process and research symbols. Utility flows and research never become cargo."""


def foundry_pot(good,t,lining):
    e=MarketGoods(good,32,16)
    e.spin((0,0),[(0,0),(.31,0),(.351,.038),(.478,.659),(.479,.702),(.434,.717),(.399,.641),(.294,.146),(0,.148)],lining,1)
    e.ring('lip',(0,0,.686),(0,0,1),.424,.492,.058,'slate',2)
    e.pin('liquid',(0,0,.617),.421,.064,t,3,n=56)
    for j in range(4):
        e.oval((-.218+.121*j,-.106+.176*sin(j*2.399),.649),(.058,.039,.012),'paper',3)
    for s in (-1,1):
        e.pin('trunnion',(.459*s,0,.471),.081,.217,'slate',4,'X')
    if not e.small:
        for z,r in [(.106,.369),(.477,.448),(.592,.469)]:
            e.ring('reinforcement',(0,0,z),(0,0,1),r-.034,r+.012,.041,'slate',2)
        for j in range(16):
            a=tau*j/16
            e.oval((.458*sin(a),.458*cos(a),.479),(.018,)*3,'rolled',2)
        for i in range(3):
            x=(i-1)*.176
            e.oval((x,0,.898+.103*(i%2)),(.067,.063,.104),t,6+i,-.262,.38)
    return e.done('Foundry ladle with '+good.replace('_',' '),[1])


def build_molten_hematite(): return foundry_pot('molten_hematite','scarlet','umber')
def build_molten_steel(): return foundry_pot('molten_steel','golden','char')


def build_hot_cast_steel():
    e=MarketGoods('hot_cast_steel',28,24)
    e.block('mould',(0,0,.078),(1.108,.588,.149),'slate',1,.038)
    e.block('casting',(0,0,.248),(.957,.445,.24),'scarlet',2,.046)
    e.block('glow',(0,0,.362),(.899,.381,.047),'golden',2,.022)
    if not e.small:
        for j in range(3):
            e.block('vent',(-.32+.316*j,-.295,.078),(.126,.013,.046),'char',1,.006)
            e.pipe('heat',[(.247*(j-1)+.046*sin(k*.39),0,.467+.024*k) for k in range(17)],.023,'amber',3)
    return e.done('Cooling red-hot billet in mould')


def build_semiconductor_gases():
    e=MarketGoods('semiconductor_gases',18,26)
    for j,t in enumerate(['navy','rolled','enamel_teal']):
        x=(j-1)*.366
        e.oval((x,0,.866),(.163,.163,.139),t,1+j)
        e.pin('cylinder',(x,0,.451),.163,.867,t,1+j,n=36)
        e.pin('shoulder',(x,0,.774),.168,.082,'paper',1+j,n=36)
        e.pin('neck',(x,0,1.012),.054,.126,'slate',4)
        e.pin('valve',(x,0,1.086),.079,.028,'golden',5)
        if not e.small:
            e.ring('foot',(x,0,.058),(0,0,1),.152,.173,.059,'slate',1+j)
            e.ring('collar',(x,0,.951),(0,0,1),.065,.127,.041,'rolled',1+j)
    e.rod((-.437,.033,1.045),(.469,.033,1.045),.021,'ice',6)
    e.block('chip',(0,-.191,.446),(.293,.067,.301),'char',7,.019)
    for j in range(5):
        for s in [-1,1]: e.block('lead',(s*.169,-.191,.321+.057*j),(.044,.041,.026),'golden',7)
    return e.done('Gas manifold with microchip badge')


def build_steam():
    e=MarketGoods('steam',17)
    for j in range(3):
        e.pipe('vapour',[((j-1)*.299+.073*sin(k*.23),0,.029*k*(1 if j!=1 else 1.234)) for k in range(32)],.061,'ice',j+1)
        e.pipe('condensation',[((j-1)*.299+.073*sin(k*.23)-.031,-.048,.029*k*(1 if j!=1 else 1.234)) for k in range(4,26)],.012,'milkwhite',j+1)
    return e.done('Three pale curling steam trails')


def build_heat():
    e=MarketGoods('heat',10)
    for j,(w,t) in enumerate([(.463,'scarlet'),(.319,'golden'),(.168,'paper')]):
        e.loft('flame',[[(x*w+w*r*cos(i*tau/36),-.182*j+w*r*.411*sin(i*tau/36),z*w) for i in range(36)]
                        for x,r,z in [(0,.263,.026),(0,.729,.239),(-.047,.984,.798),(-.024,.832,1.303),(.134,.462,1.943),(-.024,.25,2.421),(-.233,.008,2.82)]],t,j+1)
    for s in [-1,1]:
        e.oval((s*.334,0,1.001+.125*s),(.059,.032,.13),'golden',4,.276*s,.37)
    return e.done('Orange flame with a bright core')


def build_electricity():
    e=MarketGoods('electricity',13,15)
    e.loft('bolt',[[(x,y,z) for x,z in [(.043,1.397),(-.413,.592),(-.074,.592),(-.261,0),(.436,.862),(.064,.862),(.394,1.397)]] for y in [-.111,.111]],'golden',1)
    e.pipe('ridge',[(.069,-.113,1.356),(-.332,-.113,.637),(-.029,-.113,.637),(-.167,-.113,.213)],.018,'paper',1)
    return e.done('Extruded lightning bolt')


def build_mechanical_power():
    e=MarketGoods('mechanical_power',19,14)
    cog(e,(0,0,.509),.442,'husk',1)
    e.pin('shaft',(0,-.154,.509),.14,.492,'slate',3,'Y')
    e.pin('hub',(0,-.407,.509),.082,.018,'golden',4,'Y',6)
    return e.done('Drive gear and output shaft')


def build_carbon():
    e=MarketGoods('carbon',12,15)
    e.pin('badge',(0,0,.489),.506,.146,'slate',1,'Y',6)
    e.ring('trim',(0,-.076,.489),(0,1,0),.369,.397,.014,'rolled',1)
    e.pipe('mark',[(.248*cos(.724+j*.156),-.096,.489+.248*sin(.724+j*.156)) for j in range(32)],.064,'char',2)
    return e.done('Carbon hexagon and letter C')


def build_engine_knowledge():
    e=MarketGoods('engine_knowledge',23,18)
    e.block('binding',(0,0,.592),(.923,.224,1.177),'navy',1,.042)
    e.block('paper',(0,0,.592),(.892,.228,1.078),'paper',1,.016)
    e.block('cover',(0,-.13,.591),(.933,.044,1.174),'navy',1,.019)
    e.block('spine',(-.419,0,.592),(.124,.279,1.18),'slate',2,.027)
    cog(e,(.058,-.187,.713),.262,'husk',3)
    for j in range(2): e.rod((-.188,-.159,.202+j*.074),(.305,-.159,.202+j*.074),.014,'paper',4)
    for j in range(4):
        e.block('spine band',(-.419,0,.093+j*.332),(.133,.294,.046),'husk',2,.014)
    for j in range(6):
        e.block('page',(.447,-.085+j*.032,.584),(.005,.006,1.024),'pearl',1)
    return e.done('Engine handbook with a bronze gear on its cover')
