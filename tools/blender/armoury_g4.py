"""TL5 armoury, right-handed metres with the public entrance facing -Y."""
from math import cos, sin, tau

from armoury_g3 import FRAME, RECESS, METAL, GOLD, ORANGE, GLASS, LAMP, PETROL, door

PANEL, PLINTH, PAVING = "EBE6DC", "595A5A", "B5B3A9"
DECK, FLOOR, BASE = 8.0, 4.02, .12
PAD_X, RADIUS = -1.5, 3.5
DRAIN_X = 7.44
TINT = "405B65"


def front(m,x0,x1,y,z0,z1,color,lean=0):
    m.poly([(x0,y,z0),(x1,y,z0),(x1,y-lean,z1),(x0,y-lean,z1)],color)


def shell(m):
    m.box(0,0,0,15.98,9.98,BASE,PAVING,.05)
    m.box(-1.27,.17,BASE,12.66,8.54,3.70,PANEL)
    m.box(-1.27,.17,BASE,12.70,8.58,.58,PLINTH)
    m.box(-1.27,0,3.79,12.77,8.96,.23,FRAME)
    # Upper storey opens onto the viewing gallery and a separate stair to the roof.
    m.box(-2.04,1.42,FLOOR,11.12,6.04,3.52,PANEL)
    m.box(5.55,4.36,BASE,4.10,.16,7.42,PANEL)
    m.box(7.52,3.38,BASE,.16,2.06,7.42,PANEL)
    m.box(-6.65,-3.05,FLOOR,1.90,2.90,3.52,PETROL)
    m.box(-6.71,-4.14,BASE,1.71,.15,3.67,PETROL)
    # Fascia strips leave the stair opening clear.
    for side in (-1,1):
        m.box(0,side*4.49,7.51,15.36,.17,.43,PANEL)
        m.box(0,side*4.58,7.48,15.39,.047,.108,ORANGE)
        m.box(side*7.595,0,7.51,.17,8.81,.43,PANEL)
        m.box(side*7.69,0,7.48,.047,9.15,.108,ORANGE)
    if m.far:
        return
    for side in (-1,1):
        m.box(0,side*4.58,7.875,15.40,.047,.065,ORANGE)
        m.box(side*7.69,0,7.875,.047,9.15,.065,ORANGE)
    for x in (-7.53,5.05,7.53):
        m.box(x,-4.40,BASE,.14,.19,7.40,FRAME)
    # Service elevation and corner returns.
    for x in (-7.53,7.53):
        m.box(x,4.41,BASE,.17,.17,7.40,FRAME)
    for z in (1.24,4.97):
        m.box(-1.71,4.458,z,10.54,.06,1.81,TINT)
        m.box(-7.614,1.33,z,.047,5.24,1.81,TINT)
        for i in range(6):
            m.box(-6.98+i*2.108,4.49,z,.075,.058,1.81,FRAME)
        for y in (-1.29,.45,2.20,3.95):
            m.box(-7.642,y,z,.056,.068,1.81,FRAME)
    if m.near:
        for x in [-5.76,-3.8,-1.88,-.06,2.46,4.87]:
            m.box(x,-4.103,.70,.017,.014,3.09,METAL)
            m.box(x,4.443,.15,.018,.016,7.33,METAL)
        for z in (1.48,2.89,4.0,5.7,7.1):
            m.box(7.607,3.38,z,.019,2.05,.018,METAL)
            m.box(-7.607,.18,z,.019,8.52,.018,METAL)
        for i in range(14):
            m.box(-7.5+i*1.14,-4.59,.12,.015,.79,.004,METAL)
        for x in (-6.55,-4.31,-2.07,.17,2.41,4.65,6.89):
            m.box(x,-4.578,7.59,.021,.011,.285,METAL)
        m.box(7.63,3.43,5.20,.068,1.22,.91,RECESS)
        for i in range(8):
            m.box(7.69,3.43,5.25+i*.104,.091,1.18,.048,METAL)


def gallery(m):
    shield = [(0,.55),(-.24,.425),(-.47,.40),(-.44,.015),(-.33,-.26),
              (-.18,-.45),(0,-.57),(.18,-.45),(.33,-.26),(.44,.015),(.47,.4),(.24,.425)]
    m.poly([(-6.65+x,-4.509,5.79+z) for x,z in shield],"FFF2D0")
    # Cant the entire window out 20 degrees. Rake the intermediate mullions
    # across the face as well, so they still read diagonally from the front.
    left,right = -5.70,5.04
    sill,head = -3.205,-4.475
    top = 7.51
    front(m,left,right,sill,FLOOR,top,GLASS if m.near else TINT,sill-head)
    # Close the wedge against the vertical stair glazing.
    m.poly([(right,-4.425,FLOOR),(right,sill,FLOOR),(right,-4.425,top)],FRAME)
    for j in range(6):
        x = left+(right-left)*j/5
        rake = .25 if 0 < j < 5 else 0
        m.solid([[(cx+u,y+v,z) for u,v in ((-.081,-.10),(.081,-.10),(.081,.10),(-.081,.10))]
                 for cx,y,z in ((x+rake,sill,FLOOR),(x-rake,head,top))],FRAME)
    if not m.far:
        m.box(-.31,sill,4.018,10.80,.24,.17,FRAME)
        m.slab(left,right,-4.475,sill,lambda x,y: FLOOR+.02+.055*(y+4.475),.095,PLINTH)
        for x in (-3.65,-.20,3.46):
            m.box(x,-4.506,3.85,.62,.07,.05,LAMP)
    if not m.near:
        return
    # Real work surfaces, returns and shelving behind the transparent curtain wall.
    m.box(-5.65,-2.40,FLOOR,.10,1.60,3.47,PLINTH)
    m.box(-1.04,-1.648,FLOOR,9.12,.11,3.47,"72828A")
    for x in (-4.55,-2.18,.19,2.56):
        m.box(x,-2.88,4.91,2.27,.82,.095,"BEC3BC")
        for dx in (-.95,.95):
            m.box(x+dx,-2.88,FLOOR,.085,.67,.89,METAL)
        m.box(x-.45,-2.91,5.005,.46,.36,.28,"717E7E")
        m.box(x-.45,-2.91,5.28,.49,.38,.04,FRAME)
        m.box(x+.6,-1.94,FLOOR,.80,.52,2.23,METAL)
        m.box(x+.6,-2.21,5.80,.59,.029,.10,FRAME)
        m.box(x,-3.68,7.25,1.26,.12,.266,FRAME)
        m.box(x,-3.755,7.25,1.15,.042,.045,LAMP)


def issue_counter(m):
    door(m,-1,-4.10,BASE)
    # Sectional loading bay, separate from the pedestrian visit tile.
    m.box(2.39,-4.16,BASE,4.53,.18,3.22,RECESS)
    m.box(2.39,-4.238,BASE+.03,4.30,.096,3.04,"55595C")
    front(m,.39,4.39,-4.297,1.76,2.26,RECESS)
    if m.near:
        for i in range(4):
            front(m,.43+i,1.35+i,-4.302,1.81,2.21,"758890")
        for i in range(1,12):
            z = BASE+i*.257
            if not 1.74 < z < 2.28:
                front(m,.24,4.54,-4.292,z,z+.024,FRAME)
        m.box(-.17,-4.17,1.26,.20,.18,.43,FRAME,.015)
        front(m,-.239,-.101,-4.268,1.49,1.63,TINT)
        front(m,-.208,-.132,-4.268,1.34,1.40,LAMP)
    for x in (.27,4.52):
        if m.far:
            m.box(x,-4.67,BASE,.20,.20,1.11,GOLD)
        else:
            m.rod((x,-4.67,BASE),(x,-4.67,1.25),.109,GOLD)
            m.box(x,-4.67,BASE,.32,.32,.068,FRAME)
    m.box(-4.15,-4.22,BASE,4.12,.42,.97,"BDB7A9")
    m.box(-4.15,-4.41,1.06,4.28,.96,.107,METAL)
    m.box(-4.15,-4.17,1.16,4.05,.19,1.58,RECESS)
    m.slab(-6.40,-1.90,-4.96,-4.10,lambda x,y: 2.93+.25*(y+4.1),.095,"C3C4BE")
    if m.far:
        return
    for x in (-6.14,-2.16):
        m.box(x,-4.52,1.16,.091,.52,1.58,FRAME)
        m.rod((x,-4.33,2.17),(x,-4.87,2.66),.039,FRAME)
    if m.near:
        m.supplies(-5.32,-4.51,1.167)
        m.supplies(-3.83,-4.51,1.167)
        m.cases(-2.65,-4.54,1.167,.75,3)
        front(m,-6.10,-2.20,-4.82,1.167,2.62,GLASS)
        m.box(-3.08,-4.75,1.167,.063,.20,1.49,FRAME)
        for i in range(23):
            x = -6.34+.199*i
            m.rod((x,-4.94,2.728),(x,-4.10,2.937),.019,METAL)
    else:
        m.box(-4.04,-4.51,1.167,3.33,.40,.68,"867E63")


def flight(m,cx,start,end,lower,upper):
    # Twenty-two risers per storey. Both flights ascend toward the back.
    count = 22
    run = (end-start)/count
    rise = (upper-lower)/count
    def level(x,y):
        return lower+(y-start)*rise/run
    if m.near:
        for j in range(count):
            y = start+j*run
            z = lower+j*rise
            m.box(cx,y+run*.5,z,1.14,run,rise,"888E8E")
            m.box(cx,y+.014,z+rise-.032,1.15,.045,.034,"C2C9C6")
    else:
        m.slab(cx-.57,cx+.57,start,end,lambda x,y:level(x,y)+.095,.095,METAL)
    for x in (cx-.55,cx+.55):
        m.slab(x-.045,x+.045,start,end,lambda x,y:level(x,y)+.11,.11,FRAME)
        for h in ((.54,1.05) if m.near else (1.05,)):
            m.rod((x,start,lower+h),(x,end,upper+h),.042,GOLD)
        for j in range(5):
            y = start+(end-start)*j/4
            m.box(x,y,level(x,y),.055,.055,1.05,GOLD)


def stairwell(m):
    # The first landing connects to the upper gallery via a side passage.
    # The second flight climbs through a cut-out below the exit enclosure.
    m.box(6.33,3.35,3.83,2.56,1.90,.19,PLINTH)
    m.box(5.50,-1.04,3.83,.88,6.88,.19,PLINTH)
    m.box(6.32,-4.42,3.86,2.62,.15,.19,FRAME)
    m.box(7.55,-1.01,3.86,.14,6.90,.19,FRAME)
    front(m,5.04,7.55,-4.425,BASE,7.52,GLASS if m.near else TINT)
    m.poly([(7.54,-4.425,BASE),(7.54,2.38,BASE),
            (7.54,2.38,7.52),(7.54,-4.425,7.52)],GLASS if m.near else TINT)
    if m.far:
        return
    for y in (-2.19,.08,2.35):
        m.box(7.55,y,BASE,.125,.125,7.42,FRAME)
    m.box(6.24,-4.42,BASE,.092,.12,7.42,FRAME)
    m.box(6.31,-4.42,BASE,2.61,.14,.11,FRAME)
    m.box(7.55,-1.02,BASE,.15,6.86,.11,FRAME)
    if not m.near:
        # Retain the stair silhouette behind the tinted facade at mid range.
        m.poly([(7.56,-3.20,.21),(7.56,2.4,4.02),(7.56,2.4,4.32),(7.56,-3.20,.51)],METAL)
        m.poly([(7.57,-3.20,1.07),(7.57,2.4,4.98),(7.57,2.4,5.08),(7.57,-3.20,1.17)],GOLD)
        return
    flight(m,6.79,-3.20,2.40,BASE,FLOOR)
    flight(m,4.28,-2.28,2.83,FLOOR,DECK)
    # Corridor edge, lower entrance from the depot and light strips.
    m.box(5.08,-3.54,BASE,.08,1.05,2.33,FRAME)
    m.box(5.10,-3.54,1.42,.06,.42,.61,TINT)
    m.box(5.94,-1.03,FLOOR,.055,6.81,.12,FRAME)
    for y in (-4.30,-2.63,-.96,.7,2.37):
        m.box(5.94,y,FLOOR,.055,.055,1.07,GOLD)
    m.rod((5.94,-4.32,FLOOR+1.07),(5.94,2.40,FLOOR+1.07),.04,GOLD)
    for z in (2.90,6.87):
        m.box(6.78,4.253,z,1.05,.075,.08,LAMP)


def roof_z(x,y):
    # Shallow falls to two long edge drains. The marked central deck stays level.
    return DECK-max(0,abs(x)-5.40)*.022


def roof(m):
    # Central deck and two wings. The inside edge of each wing is level.
    spans = [(-7.32,-5.40,-4.56,4.56),(-5.40,3.58,-4.56,4.56),
             (3.58,4.98,-4.56,-.56),(3.58,4.98,2.83,4.56),
             (4.98,5.40,-4.56,4.56),(5.40,7.32,-4.56,4.56)]
    if m.near:
        for x0,x1,y0,y1 in spans:
            m.slab(x0,x1,y0,y1,roof_z,.485,"55585E")
    else:
        m.box(0,0,7.515,14.64,9.12,.485,"55585E")
    for side in (-1,1):
        m.box(0,side*4.52,7.93,15.43,.19,.32,FRAME)
        m.box(side*7.64,0,7.93,.16,8.90,.32,FRAME)
    if m.near:
        # Flush panel joints stop at the roof aperture.
        for i in range(-4,5):
            x = i*1.54
            z = roof_z(x,0)
            y, length = (0,8.86) if x < 3.58 else (-2.51,3.82)
            m.box(x,y,z,.014,length,.003,FRAME)
        for j in range(-2,3):
            y = j*1.58
            end = 3.58 if j>=0 else 5.36
            m.box((end-5.36)/2,y,DECK,end+5.36,.014,.003,FRAME)
        for side in (-1,1):
            for i in range(-5,6):
                m.box(i*1.39,side*4.52,8.25,.025,.19,.004,PLINTH)
    # Roof exit with a return aisle beside the stairs, open below the cap.
    if m.near:
        for x in (3.50,6.32):
            m.box(x,1.72,roof_z(x,0),.14,4.84,10.37-roof_z(x,0),PANEL)
        for y in (-.70,4.14):
            m.box(4.91,y,7.97,2.96,.14,2.40,PANEL)
        m.box(4.97,1.12,8,.077,3.42,1.02,FRAME)
        # Clearance under the ceiling at the last covered tread.
        assert 7.515-(FLOOR+8*(DECK-FLOOR)/22) > 2.0
    else:
        m.box(4.91,1.72,7.97,2.96,4.98,2.40,PANEL)
    m.box(4.91,1.72,10.37,3.10,5.13,.12,FRAME)
    if not m.far:
        # Folded coping around the stair exit.
        m.box(4.91,1.72,10.49,2.91,4.94,.014,PLINTH)
        for x in (3.41,6.41):
            m.box(x,1.72,10.49,.10,5.13,.09,FRAME)
        for y in (-.79,4.23):
            m.box(4.91,y,10.49,2.96,.10,.09,FRAME)
        m.box(5.63,-.883,10.16,.97,.14,.17,RECESS)
    if m.near:
        for z in (8.25,9.26,10.22):
            for x in (3.425,6.395):
                m.box(x,1.72,z,.019,4.98,.025,METAL)
            for y in (-.775,4.215):
                m.box(4.91,y,z,2.96,.019,.025,METAL)
        for y in (.88,2.56):
            m.box(6.398,y,8.0,.018,.024,2.37,METAL)
        m.box(4.82,-.779,8.0,.022,.02,2.37,METAL)
        m.box(5.63,-.956,8.0,1.22,.25,.032,METAL)
        m.box(5.63,-.89,9.067,.48,.025,.70,RECESS)
    m.box(5.63,-.807,8.00,1.13,.13,2.12,FRAME)
    if not m.far:
        front(m,5.44,5.82,-.908,9.12,9.70,TINT)
        m.box(5.63,-.96,10.21,.83,.04,.081,LAMP)
        m.box(6.00,-.90,8.95,.19,.10,.044,METAL)


def landing_zone(m):
    assert PAD_X-RADIUS > -5.4 and PAD_X+RADIUS < 3.43 and RADIUS < 4.42
    # Horizontal annulus with no centre fan or raised collision surface.
    segments = 80 if m.near else 48 if not m.far else 28
    def point(i,r):
        a = tau*i/segments
        return PAD_X+r*cos(a),r*sin(a),DECK+.012
    for i in range(segments):
        m.poly([point(i,3.31),point(i,RADIUS),point(i+1,RADIUS),point(i+1,3.31)],GOLD)
    for side in (-1,1):
        m.box(PAD_X+3.88*side,0,8.01,.50,.13,.004,GOLD)
        m.box(PAD_X,2.98*side,8.01,.14,.53,.004,GOLD)
    if m.far:
        return
    for j in range(5):
        m.box(3.06+j*.55,-1.52,8.01,.38,.075,.004,GOLD)
    m.box(5.63,-1.22,8.01,.08,.62,.004,GOLD)
    for dx in (-3.27,3.27):
        for y in (-2.68,2.68):
            x = PAD_X+dx
            m.rod((x,y,8.004),(x,y,8.032),.178,RECESS)
            m.rod((x,y,8.032),(x,y,8.041),.12,LAMP)


def drainage(m):
    for side in (-1,1):
        x = DRAIN_X*side
        m.box(x,0,7.52,.24,8.86,.377,RECESS)
        if m.near:
            for j in range(-54,55):
                y = j*.08
                m.poly([(x-.12,y-.018,7.942),(x+.12,y-.018,7.942),
                        (x+.12,y+.018,7.942),(x-.12,y+.018,7.942)],METAL)
        for end in (-1,1):
            y = 4.706*end
            if m.far:
                m.box(x,y,BASE,.14,.14,7.84,METAL)
                continue
            m.box(x,4.54*end,7.75,.24,.54,.15,FRAME)
            m.rod((x,y,.42),(x,y,7.78),.097,"62686C")
            m.box(x,4.795*end,BASE,.48,.35,.012,RECESS)
            if m.near:
                for z in (.62,2.36,3.86,5.83,7.40):
                    m.box(x,4.55*end,z,.098,.32,.082,FRAME)
                    m.rod((x,y,z),(x,y,z+.082),.108,FRAME)
                m.rod((x,y,.44),(x,4.84*end,.21),.096,METAL)
                for j in range(-4,5):
                    m.box(x+j*.05,4.795*end,.132,.020,.32,.014,METAL)
            else:
                m.box(x,y,.13,.155,.16,.30,METAL)


def flight_depot(m):
    m.sections = {}
    for name,build in (("Envelope",shell),("Gallery",gallery),("Counter and loading",issue_counter),
                       ("Stairs",stairwell),("Roof and exit",roof),("Landing zone",landing_zone),
                       ("Rainwater",drainage)):
        start = len(m.vertices)
        build(m)
        m.sections[name] = list(range(start,len(m.vertices)))
