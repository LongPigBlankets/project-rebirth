"""Twin vertical transfers from the south intake to the high-bay receiver."""
from manufacturing_line import rollers, console
from manufacturing_hall import W, BAY, EAVE, REAR_SLOPE, section
from yard import *

LANES=(4.71,9.08)
LOW=1.03
HIGH=17.41
PIT=-56
HALF=1.74
END=PIT+HALF

def import_markers(scene):
    result={}
    for i,x in enumerate(LANES,1):
        key='infeed_%d'%i
        result[key]=[x,-60,LOW]
        for stem,point in [('Import',result[key]),('Upper stop',[x,PIT,HIGH]),('Receiver',[x,14,HIGH])]:
            obj=bpy.data.objects.new(stem+' / '+key,None)
            scene.collection.objects.link(obj)
            obj.location=point
            obj.empty_display_size=.19
            obj['direction']='+Y'
            obj['lane']=i
    scene['imports']=json.dumps(result)
    return result

def pulley(m,x,y,z):
    m.rod((x-.149,y,z),(x+.149,y,z),.317,'gun',24)
    for s in SIDES:
        m.rod((x+.146*s,y,z),(x+.19*s,y,z),.341,'tool',24)
        m.rod((x+.19*s,y,z),(x+.251*s,y,z),.146,'inox',12)

def carriage(m,x,i,z):
    m.group('Lift / platform %d'%i,(x,PIT,z))
    for s in SIDES:
        u=x+s*1.39
        m.box(u,PIT,z-.411,.201,3.454,.373,'gantry')
        m.box(x,PIT+s*1.57,z-.514,2.8,.233,.15,'gun')
        for v in (-57.37,-54.63):
            m.box(u+s*.088,v,z-.42,.311,.331,1.28,'gantryweb')
            for h in (z-.25,z+.68):
                m.rod((u+s*.12,v,h),(u+s*.277,v,h),.148,'steel',16)
        # Twin chain shoes engage the loaded strands at the centre of each side.
        m.box(x+1.62*s,PIT-.312,z-.237,.453,.147,.204,'steel')
        m.box(x+1.845*s,PIT-.312,z-.342,.151,.132,.442,'gun')
        m.box(u,PIT,z+.709,.12,2.772,.147,'gantry')
    for j in range(11):
        v=PIT+(j-5)*.314
        m.rod((x-1.31,v,z-.137),(x+1.31,v,z-.137),.137,'inox',16)
        m.rod((x-1.52,v,z-.137),(x+1.52,v,z-.137),.049,'iron',8)

def lift(m,x,i):
    m.group('Import / infeed %d'%i)
    rollers(m,x,-58.87,2.64,2.26,LOW)
    m.box(x,-59.931,LOW-.071,2.64,.138,.071,'steel')
    for s in SIDES:
        m.box(x+s*1.417,-58.92,.767,.118,2.137,.418,'gantry')
        m.box(x+s*1.417,-59.882,.169,.208,.205,1.136,'graphite')
        m.box(x+s*1.417,-59.882,1.305,.21,.207,.105,'yellow')
    m.group('Lift / cage %d'%i)
    m.box(x,PIT,.11,4.034,3.802,.224,'concrete',.057)
    m.box(x,PIT,.334,3.622,3.41,.075,'iron')
    # Four guide columns and a chain loop on each side of the moving deck.
    for s in SIDES:
        u=x+s*1.847
        for t in SIDES:
            v=PIT+t*1.649
            m.box(u,v,.334,.412,.45,.147,'iron')
            m.box(u,v,.48,.182,.226,18.68,'gantryweb')
            for q in SIDES:
                m.box(u,v+q*.115,.259,.284,.056,18.934,'gantry')
            m.box(x+s*1.688,PIT+t*1.37,.413,.059,.17,18.462,'inox')
            for j in range(7):
                m.box(x+s*1.764,PIT+t*1.504,.62+j*2.949,.19,.399,.115,'gun')
        for j in range(6):
            v=PIT+(-1)**j*1.586
            h=.733+3.023*j
            m.box(u,PIT,h-.092,.153,3.29,.168,'gantry')
            m.beam((u,v,h),(u,2*PIT-v,h+2.989),.135,.126,'steel')
        for t in SIDES:
            m.box(u,PIT+t*.312,.729,.058,.063,18.378,'black')
        pulley(m,u,PIT,.749)
        pulley(m,u,PIT,19.115)
        # Expanded steel protection on the outer sides of the hoist.
        for j in range(10):
            m.box(u+s*.133,PIT-1.38+j*.305,.485,.034,.025,18.264,'gun')
        for j in range(30):
            m.box(u+s*.138,PIT,.717+j*.604,.028,3.195,.023,'iron')
        m.box(u,PIT,18.79,.317,3.68,.32,'gantryweb')
    for t in SIDES:
        v=PIT+t*1.659
        m.box(x,v,18.891,3.964,.297,.44,'gantry')
        for j in range(10):
            m.rot(x-1.67+j*.365,v+t*.156,19.115,.158,.026,.421,'iron',(0,.454,0))
        # Guard both entries between the two stops.
        m.box(x,v,3.221,3.683,.152,.197,'gantry')
        m.box(x,v,16.893,3.68,.148,.236,'gantry')
        for j in range(15):
            m.box(x-1.54+.22*j,v,3.411,.023,.022,13.49,'gun')
        for j in range(1,10):
            m.box(x,v,3.41+j*1.345,3.67,.041,.041,'steel')
        for j in (1,2,3,4):m.box(x,v,3.41+j*2.69,3.762,.117,.114,'gantryweb')
    m.rod((x-1.86,PIT,19.115),(x+1.86,PIT,19.115),.136,'inox',24)
    m.box(x,PIT,18.885,2.276,3.092,.101,'iron')
    drive(m,x-.299,PIT,19.301,'housing',1.416,.348)
    m.box(x+.768,PIT,18.998,.734,.984,.582,'gun',.064)
    m.box(x-.28,PIT,18.956,1.215,.728,.125,'steel')
    for h in (LOW,HIGH):
        for s in SIDES:
            m.box(x+s*1.61,PIT-1.753,h+.371,.218,.162,.58,'gun')
            m.rod((x+s*1.61,PIT-1.829,h+.756),(x+s*1.61,PIT-1.875,h+.756),.071,'teal' if (i==1)==(h==LOW) else 'lamp')
    carriage(m,x,i,LOW if i==1 else HIGH)

def conveyor(m,x,i):
    m.group('Overhead / belt %d'%i)
    stop=18.7
    run=stop-END
    y=(stop+END)/2
    m.box(x,y,HIGH-.086,2.42,run,.086,'rubber')
    m.box(x,y,HIGH-.418,2.42,run-.396,.058,'black')
    for v in (END+.209,stop-.209):
        m.rod((x-1.26,v,HIGH-.209),(x+1.26,v,HIGH-.209),.208,'steel',24)
        m.rod((x-1.517,v,HIGH-.209),(x+1.517,v,HIGH-.209),.087,'iron')
    for j in range(1,60):
        v=END+j*run/60
        m.box(x,v,HIGH,2.328,.053,.032,'gun')
        m.rod((x-1.292,v,HIGH-.197),(x+1.292,v,HIGH-.197),.109,'galv',12)
    for t in SIDES:
        u=x+t*1.333
        m.box(u,y,HIGH-.493,.185,run,.451,'ironcast')
        m.box(u,y,HIGH-.091,.213,run,.098,'gantry')
        m.box(u,y,HIGH+.287,.085,run,.094,'steel')
        for j in range(37):
            v=END+.374+j*2
            m.box(u,v,HIGH-.379,.227,.097,.747,'gantryweb')
            m.rod((u,v,HIGH-.218),(u+.159*t,v,HIGH-.218),.052,'inox',6)
    for v in (*range(-50,14,8),13.285):
        m.box(x,v,EAVE,3.31,.314,HIGH-.494-EAVE,'steel')
        for t in SIDES:
            m.box(x+t*1.323,v,HIGH-.514,.348,.456,.066,'gun')
    # Transfer at the receiving end has a separate drive and raised stops.
    m.box(x,18.244,HIGH-.644,3.251,.812,.193,'gun')
    drive(m,x,18.209,HIGH-.938,'housing',1.68,.292)
    m.box(x,18.905,HIGH-.504,2.892,.236,1.17,'gantry')
    for q in SIDES:
        m.box(x+q*1.345,18.28,14.606,.197,.204,2.192,'gun')
    # Strapped parts trays show the feed direction and scale.
    for v in ((-31,1) if i==1 else (-44,-17,8)):
        m.box(x,v,HIGH+.033,1.968,2.21,.186,'wood')
        for j in range(5):
            m.box(x,v,HIGH+.219+j*.093,1.828,1.99,.084,'steel' if j%2 else 'gun')
        for t in SIDES:m.box(x+t*.566,v,HIGH+.219,.084,2.024,.468,'gantry')

def receiver(m):
    """Receiving room replacing the first eight metres of the east test roof."""
    m.group('High bay / receiver')
    # Three piers between two real openings, with dark reveals and bumper sills.
    for a,b in ((0,3.036),(6.384,7.406),(10.754,W)):
        wall(m,(a+b)/2,14,11.492,b-a,8.824,'ivory',False,False)
    for x in LANES:
        wall(m,x,14,11.492,3.348,5.315,'ivory',False,False)
        wall(m,x,14,18.879,3.348,1.437,'ivory',False,False)
        for t in SIDES:
            m.box(x+1.651*t,14,16.795,.116,.687,2.164,'gun')
            m.box(x+1.764*t,13.826,16.862,.137,.246,2.044,'yellow')
        for h in (16.706,18.869):m.box(x,14,h,3.694,.574,.145,'steel')
        m.box(x,13.798,18.987,3.791,.273,.119,'gantry')
        m.box(x,13.956,18.803,3.162,.124,.079,'rubber')
    # Glazed access side, framing and rear flashing.
    for s in SIDES:
        u=0 if s<0 else W
        open_wall(m,s,u,14,22,11.5,20.32,'ivory',[(18,16.13,6.27,2.264,8,2)])
        for v in (14.277,21.826):
            m.box(u-.177*s,v,11.29,.375,.35,8.984,'graphite')
    for s in SIDES:
        section(m,BAY,22,.166,[(0,11.59+BAY*REAR_SLOPE),(s*BAY,11.59),
                               (s*BAY,20.34),(0,20.34)],'tank')
    for v in (14.481,18.27,21.701):
        m.box(BAY,v,14.316,W,.329,.29,'gun')
        for u in (.344,W-.344):m.box(u,v,11.412,.298,.325,3.018,'gun')
        m.box(BAY,v,20.083,W,.352,.273,'graphite')
    m.box(BAY,18,20.34,W+.36,8.68,.238,'roofblue')
    for j in range(58):
        m.box(.15+.341*j,18,20.571,.06,8.68,.059,'steel')
    for x in (14.273,17.233):
        m.box(x,18,20.574,2.405,3.36,.228,'gun')
        m.box(x,18,20.802,2.209,3.16,.694,'tank',.037)
        for t in SIDES:
            m.cyl(x,18+t*.744,21.496,.653,.097,'steel',32)
            m.cyl(x,18+t*.744,21.593,.581,.037,'black',32)
            for j in range(-4,5):
                m.box(x+.122*j,18+t*.744,21.631,.041,2*sqrt(.576**2-(.122*j)**2),.039,'galv')
    for j in range(67):
        u=.31+j*.289
        z=11.59+min(u,W-u)*REAR_SLOPE
        m.box(u,22.093,z,.051,.073,20.324-z,'ivory')
    for u in (1.56,7.71,13.79,18.22):
        m.box(u,22.183,18.06,1.981,.158,1.176,'gun')
        for j in range(6):m.box(u,22.284,18.18+j*.165,1.803,.169,.055,'steel')
    for j in range(10):
        m.box(15.133,13.873,15.37+j*.185,5.781,.275,.089,'steel')
    m.box(15.133,13.94,15.239,5.987,.136,1.983,'gun')
    m.box(15.133,13.83,17.192,6.038,.273,.132,'steel')
    for x in (2.13,6.895,11.66):
        m.box(x,13.802,18.211,.238,.21,.378,'gun')
        m.box(x,13.681,18.234,.143,.053,.257,'teal')

def imports(m):
    for i,x in enumerate(LANES,1):
        lift(m,x,i)
        conveyor(m,x,i)
    receiver(m)
