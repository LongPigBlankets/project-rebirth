from works import *

def kettle(m,x,y,k):
    m.group('Jacketed reactor %.1f'%x)
    r=1.174
    m.oval(x,y,3.12,r,r,.836,k,40)
    m.cyl(x,y,3.12,r,2.71,k,56)
    m.oval(x,y,5.83,r,r,.61,k,40)
    for h in [3.18,3.86,5.77]:collar(m,x,y,h,r+.038,'steel',.103,24)
    m.cyl(x,y,6.39,.39,.42,k,36)
    collar(m,x,y,6.67,.467,'galv',.084)
    m.cyl(x,y,6.81,.482,.56,k,32)
    m.cyl(x,y,7.36,.363,1.02,'navy',32)
    for j in range(22):
        a=j*tau/22
        m.rot(x+.38*cos(a),y+.38*sin(a),7.93,.098,.043,.827,'azure',(0,0,a))
    m.cyl(x,y,8.36,.421,.173,'azure',32,.378)
    m.oval(x,y,8.525,.372,.372,.099,'azure',24)
    for s in [-1,1]:
        m.cyl(x+.671*s,y-.418,6.11,.116,.313,'silver')
        collar(m,x+.671*s,y-.418,6.38,.159,'steel',.076,6)
        m.cyl(x+.671*s,y-.418,6.42,.055,.207,'brass')
    dial(m,x+.671,y-.418,6.83)
    for a,b,r,k2 in [(-.94,-1.24,.307,'gun'),(-1.24,-1.32,.361,'silver'),(-1.32,-1.34,.263,'glass')]:
        m.rod((x,y+a,4.91),(x,y+b,4.91),r,k2,32)
    for j in range(10):
        a=j*tau/10
        m.rod((x+.314*cos(a),y-1.31,4.91+.314*sin(a)),(x+.314*cos(a),y-1.35,4.91+.314*sin(a)),.023,'brass',6)
    m.cyl(x,y,1.18,.139,1.25,'silver')
    collar(m,x,y,2.17,.217,'steel')
    valve(m,x,y-.17,1.79,.18,'blue')
    m.ring(x,y,3.83,1.259,.093,'graphite','Z',48)
    for s in [-1,1]:m.box(x+1.286*s,y,3.6,.2,2.94,.229,'steel')

def build(m):
    hall(m,0,9.78,11.96,10.56,12.74,1.86,'ivory','duck','viridian',True)
    cabin(m,-4.665,-11.04,3.48,5.44,.923,4.03)
    scrubber(m,-4.96,-1.53,.886,10.21,'duck')
    m.roundpipe([(-4.96,-1.53,10.03),(-4.96,-1.53,12.22),(-4.96,4.85,12.22)],.398,'steel',.63)
    for y in [-.72,2.58,4.39]:
        m.rod((-4.96,y-.071,12.22),(-4.96,y+.071,12.22),.442,'galv',32)
    frame(m,-5.59,-4.33,2.39,3.09,[11.85])
    m.group('Batch deck')
    for x in [-3.46,-.53,2.4,5.33]:
        for y in [-8.54,-3.52]:
            m.box(x,y,.11,.49,.54,.27,'concrete')
            m.box(x,y,.38,.204,.227,3.44,'graphite')
            for s in [-1,1]:
                if -3.5<x+1.01*s<5.4:m.beam((x,y,2.44),(x+1.01*s,y,3.68),.147,.148,'graphite')
        m.box(x,-5.92,3.52,.191,5.63,.29,'graphite')
    deck(m,-3.57,5.41,-8.76,-7.245,3.84,'fl')
    deck(m,-3.57,5.41,-4.47,-3.28,3.84,'bl')
    for y in [-8.54,-3.52]:m.box(.933,y,3.49,9.04,.191,.24,'graphite')
    deck(m,5.32,6.57,-8.77,-3.26,3.84,'r')
    deck(m,-3.49,-3.22,-7.26,-4.461,3.84,'l')
    for i in range(21):
        m.box(5.96,-14.1+.261*i,.11+(i+1)*3.73/21-.08,1.14,.268,.08,'steel')
    for x in [5.417,6.49]:
        m.beam((x,-14.21,.12),(x,-8.77,3.71),.118,.15,'gun')
        rail(m,(x,-14.21,.21),(x,-8.77,3.84))
        m.box(x,-11.47,.114,.13,.118,1.76,'graphite')
    m.group('Dose bridge')
    frame(m,-3.11,4.54,-1.61,1.52,[4.52,9.49])
    deck(m,-3.41,4.64,-1.94,-.751,9.49,'fl')
    deck(m,-3.41,4.64,.747,1.79,9.49,'blr')
    deck(m,-3.41,-2.78,-.75,.75,9.49,'l')
    deck(m,4.54,5.23,-1.93,-.75,9.49,'f')
    # Change decks via an independent switchback on the starboard side.
    landing=stairs(m,5.55,1.05,9.49,4,-1)
    assert -1.9 < landing < -.77
    for j,x in enumerate([-2,.93,3.86]):
        kettle(m,x,-5.86,['azure','duck','azure'][j])
        m.group('Dosing cone %d'%(j+1))
        u=x-.065
        m.cyl(u,0,8.01,.115,1.467,'inox',40,.662)
        m.cyl(u,0,9.477,.662,1.883,'inox',48)
        m.oval(u,0,11.36,.662,.662,.337,'inox',36)
        for z in [9.54,11.31]:collar(m,u,0,z,.688,'steel',.096)
        for s in [-1,1]:
            m.box(u+s*.684,0,9.28,.13,1.77,.17,'gun')
            m.box(u+s*.52,0,9.31,.24,.21,.29,'steel')
        m.roundpipe([(u,0,8.04),(u,0,7.43),(u-.67,0,7.43),(u-.67,-5.76,7.43),(u-.67,-5.76,6.22)],.075,'inox')
        m.roundpipe([(u,0,11.46),(u,0,12.27),(u,4.78,12.27)],.111,'galv')
        m.rod((u-.67,-3.67,7.43),(u-.67,-3.55,7.43),.126,'steel',24)
        m.roundpipe([(x+.66,-5.68,6.13),(x+.66,-5.68,8.97),(x+.66,-3.16,8.97)],.064,'steel')
    m.roundpipe([(4.52,-3.16,8.97),(-4.96,-3.16,8.97),(-4.96,-1.77,8.97)],.125,'silver')
    for x in [-3.46,5.33]:
        m.box(x,-3.52,3.84,.14,.16,5.24,'gun')
        m.box(x,-3.29,8.77,.14,.71,.1,'gun')
    m.box(.53,-3.16,8.67,9.71,.13,.18,'graphite')
    m.roundpipe([(3.86,-5.86,1.19),(-2,-5.86,1.19),(-2,-11.44,1.19),(-1.49,-11.44,1.19)],.123,'steel')
    m.group('Plate and frame filter')
    x=1.39;y=-11.44
    m.box(x,y,.11,5.8,2.45,.215,'concrete',.044)
    for s in [-1,1]:
        m.box(x,y+.92*s,.32,5.78,.208,.218,'yellow')
        m.box(x+2.57*s,y,.48,.287,2.1,2.47,'ochre')
        m.box(x+2.57*s,y,.339,.57,2.32,.266,'straw')
        m.rod((x-2.56,y+s*1.094,1.84),(x+2.56,y+s*1.094,1.84),.11,'gun',24)
    for j in range(21):
        u=x-2.25+j*.175
        m.box(u,y,.745,.144,1.976,2.15,'silicamat',.038)
        m.box(u,y,1.739,.119,2.36,.25,'steel')
    m.rod((x+1.27,y,1.82),(x+2.89,y,1.82),.29,'gun',32)
    m.roundpipe([(x+2.85,y,1.82),(4.63,y,1.82),(4.63,y,.114)],.115,'steel')
    m.box(-1.58,y,1.07,.329,.41,.77,'duck')
    sockets(m,[(-1,9,.45,'reactor'),(-1,-7,.65,'mixer'),(1,9,.45,'contactor'),(1,-7,.65,'settler')])
    m.front=(.315,-1,.36)
    m.detail=((.396,-1,.381),(1,-5.44,5.61),14.61)

    # Removable infill panels around the three jacket rings.
    m.group('Kettle access infill')
    for u in [-2,.93,3.86]:
        for j in range(28):
            dx=(j-13.5)*2.93/28
            opening=sqrt(max(0,1.253**2-dx**2))
            for s in [-1,1]:
                m.box(u+dx,-5.86+s*(1.394+opening)/2,3.725,.102,1.394-opening,.11,'gun')
    m.group('Press ram, outlet and feed')
    for j in range(21):
        u=-.86+.175*j
        m.box(u,-12.452,1.75,.128,.201,.26,'gun',.028)
        m.rod((u,-12.55,1.88),(u,-12.62,1.88),.051,'brass',10)
    m.box(-.64,-13.608,.11,2.45,1.07,.217,'concrete')
    drive(m,-.19,-13.608,.665,'azure',1.08,.294)
    m.rod((-1.51,-13.608,.682),(-.96,-13.608,.682),.356,'gun',28)
    m.roundpipe([(-1.25,-13.61,.866),(-1.25,-13.61,1.83),(-1.62,-13.61,1.83),(-1.62,-11.44,1.83)],.086)
    collar(m,-1.25,-13.61,1.41,.137,'galv')
    m.rod((-1.69,-11.44,1.83),(-1.14,-11.44,1.83),.129,'gun')
    for u in [-2.065,.865,3.795]:
        m.box(u,4.323,12.05,.71,.27,.49,'gun')
    for u in [-3.46,5.33]:
        m.roundpipe([(u,-3.52,8.96),(u,-3.52,9.78),(u,-4.07,9.78),(u,-4.07,9.58)],.036,'graphite')
        m.lamp(u,-4.07,9.36,18)

    m.group('Upper infill • cone collars')
    for u in [-2.065,.865,3.795]:
        for j in range(28):
            dx=(j-13.5)*2.93/28
            if not -3.32<u+dx<4.51:continue
            opening=sqrt(max(0,.709**2-dx**2))
            for s in [-1,1]:
                m.box(u+dx,s*(.75+opening)/2,9.374,.101,.75-opening,.111,'gun')
    rail(m,(5.41,-3.26,3.84),(6.57,-3.26,3.84))
    for x in [-3.17,4.71]:
        m.box(x,1.52,9.48,.139,.162,3.64,'graphite')
        m.beam((x,1.52,11.83),(x,-.19,12.86),.092,.113,'graphite')
        m.beam((x,1.52,13.02),(x,-1.21,12.76),.151,.131,'gun')
    m.rot(.75,.519,13.024,8.31,3.69,.107,'duck',(.093,0,0))
    for j in range(16):m.rot(-3.31+.54*j,.519,13.09,.058,3.69,.05,'steel',(.093,0,0))
