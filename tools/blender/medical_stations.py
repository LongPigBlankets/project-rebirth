"""Medical stations and pickup conversion, in metres. Public entrance faces -Y."""
from pathlib import Path
from math import sin, pi
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from armouries import LAMP
from sanitation import brick_wall, paving, vent, TIMBER
from civic_mesh import export

TEAL, GOLD, WHITE = "195B63", "FFCB36", "F3EBDD"
STEEL, FRAME, GLASS, FROST = "A9B4B5", "364550", "4A6370", "97AFB2"
STONE, DARK, WOOD = "BEB6A9", "2D3537", TIMBER[1]


def sign(m, x, y, z, size):
    m.box(x,y,z-size/2,size,.10,size,TEAL,.025)
    for w,h in ((.7,.21),(.21,.7)):
        m.box(x,y-.075,z-size*h/2,size*w,.055 if h<.5 else .06,size*h,GOLD)


def cot(m, x, y, mobile=False):
    # Orient the ambulance trolley along the lane. The field cot faces outwards.
    def part(u,v,z,w,d,h,c):
        if mobile:
            m.box(x+v,y+u,z,d,w,h,c,.022)
        else:
            m.box(x+u,y+v,z,w,d,h,c,.022)
    part(0,0,.82,2.13,.79,.085,FRAME)
    part(0,0,.905,2.05,.76,.14,WHITE)
    part(-.79,0,1.045,.42,.67,.105,"FFF7E9")
    part(.47,0,1.046,1.08,.765,.06,"689994" if mobile else "90916D")
    if m.far: return
    for side in [-1,1]:
        part(0,side*.32,.39,1.84,.042,.042,STEEL)
        for u in [-.88,.88]:
            part(u,side*.32,.20 if mobile else 0,.055,.055,.65 if mobile else .84,STEEL)
            if mobile:
                m.rod((x+side*.29,y+u,.212),(x+side*.36,y+u,.212),.09,DARK)
        if mobile:
            part(0,side*.39,1.16,1.14,.034,.045,STEEL)
            for u in [-.54,.54]: part(u,side*.39,.85,.035,.034,.34,STEEL)
        else:
            part(side*1.06,0,1.26,.045,.79,.045,STEEL)
            for v in (-.37,0,.37): part(side*1.06,v,.88,.045,.04,.4,STEEL)


def shelter(m):
    # A continuous six-course brick base on the three enclosed sides.
    # No slab. The terrain remains visible between the walls and at the entrance.
    brick_wall(m,-2.855,2.855,1.33,1.79,.654,bottom=0)
    for x in (-2.62,2.62):
        brick_wall(m,x-.235,x+.235,-1.79,1.33,.654,bottom=0)
        for y in (-1.56,1.56):
            m.box(x,y,.65,.185,.185,2.21,WOOD)
            if m.near:
                m.rod((x,y,2.12),(x*.78,y,2.72),.067,TIMBER[0])
                m.rod((x,y,2.12),(x,y*.62,2.72),.067,WOOD)
        for z in (.69,1.76,2.68):
            m.box(x,0,z,.16,3.8,.14,WOOD)
        for i in range(12):
            m.box(x,-1.24+i*.226,.654,.084,.22,1.106 if i<6 else 2.006,m.rng.choice(TIMBER))
    for y in [-1.56,1.56]: m.box(0,y,2.67,5.68,.19,.16,WOOD)
    for i in range(22):
        m.box(-2.415+i*.23,1.56,.654,.225,.115,2.186,m.rng.choice(TIMBER))
    m.box(0,1.45,1.62,5.24,.14,.13,WOOD)
    m.box(0,0,3.04,5.69,.14,.146,WOOD)
    for x in (-2.62,2.62):
        m.box(x,0,2.69,.162,.169,.393,WOOD)
    # Four tied sections of canvas, sag between the eaves and the ridge.
    def height(x,y):
        return 3.27-.13*abs(y)-.072*sin(pi*abs(y)/1.88)-.065*abs(sin(pi*x/1.44))
    nx,ny=(24,10) if m.near else (8,4) if not m.far else (2,2)
    for i in range(nx):
        x=-2.88+5.76*i/nx
        for j in range(ny):
            y=-1.88+3.76*j/ny
            v=[(a,b,height(a,b)) for a,b in [(x,y),(x+5.76/nx,y),(x+5.76/nx,y+3.76/ny),(x,y+3.76/ny)]]
            m.poly(v,("AEA17D","A89A72")[i*4//nx%2])
            if not m.far: m.poly(v[::-1],"8C805E")
        for y in (-1.88,1.88):
            m.slab(x,x+5.76/nx,y-.02,y+.02,lambda a,b:height(a,y),.142,"90805D")
    for x in (-2.88,2.88):
        for j in range(ny):
            y=-1.88+3.76*j/ny
            m.slab(x-.02,x+.02,y,y+3.76/ny,lambda a,b:height(x,b),.14,"94815F")
    if m.near:
        for x in (-2.85,-1.44,0,1.44,2.85):
            def pt(y): return (x,y,height(x,y)+.01)
            for j in range(ny):
                y=-1.88+3.76*j/ny
                m.rod(pt(y),pt(y+3.76/ny),.017,"C3AA7D")
            for y in (-1.88,1.88): m.rod(pt(y),(x*.92,y*.83,2.66),.022,"CEB080")
        # Folds fan into a tie at the post.
        for side in (-1,1):
            for i in range(9):
                m.solid([[(side*(u+w*i/9)+a,-1.52+.045*(i%2)+b,z)
                          for a,b in [(-w/15,-.05),(w/15,-.05),(w/15,.05),(-w/15,.05)]]
                         for z,u,w in [(.35,2.02,.42),(1.39,2.34,.20),(2.67,1.7,.83)]],
                        ("F4E6CA","D1BFA2")[i%2])
            m.box(side*2.45,-1.51,1.35,.37,.29,.068,"8D6E46")
    sign(m,0,-1.893,2.75,.93)
    cot(m,-1.18,-.02)
    m.box(1.73,.25,0,1.07,.79,1.11,WOOD)
    m.box(1.73,.25,1.11,1.16,.84,.072,TIMBER[0])
    if m.far: return
    for x in (1.49,1.97):
        m.box(x,-.172,.24,.44,.052,.74,TIMBER[2])
        m.box(x,-.217,.81,.09,.05,.04,FRAME)
        m.rod((x,.32,1.18),(x,.32,1.43),.096,"A86834")
        m.rod((x,.32,1.43),(x,.32,1.51),.054,DARK)
    m.post((.88,.14,1.01),(.88,.14,1.2),.15,WHITE,tip=.292,end=STEEL)
    for x in (.71,1.05): m.rod((x,.14,0),(x,.14,1.06),.028,STEEL)
    m.rod((.236,-.34,0),(.236,-.34,2.18),.023,STEEL)
    m.box(.236,-.34,0,.48,.48,.04,FRAME)
    m.box(.236,-.34,2.146,.47,.04,.04,STEEL)
    m.box(.06,-.34,1.84,.16,.095,.305,"C3DDE2",.035)
    m.rod((.06,-.34,1.84),(-.18,-.28,1.14),.012,WHITE)


def windows(m,x,y,z,w,h,n,side=0,back=False):
    def part(u,front,v,a,d,b,c):
        if side: m.box(x+side*front,y+u,z+v,d,a,b,c)
        else: m.box(x+u,y+(front if back else -front),z+v,a,d,b,c)
    part(0,.038,0,w,.083,h,GLASS)
    part(0,.086,.05,w-.05,.018,h*.36,FROST)
    for a in (0,h-.068): part(0,.1,a,w,.082,.07,FRAME)
    if m.far: return
    for i in range(n+1): part(w*(i/n-.5),.104,0,.058,.079,h,FRAME)
    part(0,.11,h*.71,w,.04,.041,FRAME)
    part(0,.115,-.084,w+.19,.21,.09,STONE)
    if m.near:
        for i in range(n):
            u=w*((i+.5)/n-.5)
            if i%3==0:
                for j in range(5):
                    part(u-.19+j*.083,.086,.41*h,.079,.01,.53*h,("BFB8A6","DED7C6")[j%2])
            if i%3==1: part(u,.086,h*.87,.38,.01,.026,"FFE0AC")


def doors(m,x,y,z,w,side=False):
    start = len(m.vertices)
    m.box(x,y-.061,z,w+.2,.129,2.49,FRAME)
    for s in (-1,1):
        a=x+s*w*.25
        m.box(a,y-.135,z+.1,w*.5-.055,.045,2.17,"507479",.012)
        m.box(a,y-.16,z+.77,w*.5-.05,.015,.36,"A8C1BB")
        if m.near:
            m.box(a,y-.16,z+.1,w*.5-.055,.025,.14,STEEL)
            m.box(x+s*.088,y-.19,z+.92,.033,.06,.45,WHITE)
            m.box(a,y-.16,z+1.92,w*.39,.012,.045,"FFDBA1")
    m.box(x,y-.14,z+2.37,w-.14,.053,.06,LAMP)
    if side:
        # Rotate the complete frame and leaves to face the ambulance tailgate.
        m.vertices[start:] = [(x+y-v,y+u-x,h) for u,v,h in m.vertices[start:]]


def drain(m,x,y,z):
    if m.far: return
    m.rod((x,y,.26),(x,y,z),.064,STEEL)
    m.rod((x,y,.26),(x,y-.145,.142),.074,FRAME)
    m.box(x,y-.19,.124,.34,.31,.015,DARK)
    if m.near:
        for h in (.41,1.49,z-.21): m.rod((x,y,h),(x,y,h+.047),.082,FRAME)
        for i in range(6): m.box(x-.13+i*.052,y-.19,.139,.019,.31,.008,STEEL)


def clinic(m):
    paving(m,5,3,.12)
    brick_wall(m,-4.64,4.64,-1.42,2.64,.775)
    m.box(0,.61,.77,9.18,3.97,2.71,"EADAC0")
    for s in (-1,1):
        for x in (1.51,4.46):
            m.box(s*x,-1.41,.72,.34,.23,2.8,"A86449")
            if m.near:
                for i in range(25):
                    m.box(s*x,-1.53,.775+.109*i,.335,.016,.096,m.rng.choice(["A75D44","BB775B","C18164"]))
        m.box(s*4.46,2.52,.73,.35,.27,2.78,"A86449")
        windows(m,s*2.95,-1.382,1.24,2.31,1.72,4)
        windows(m,s*4.596,.64,1.22,2.63,1.74,4,s)
        windows(m,s*2.56,2.601,1.24,2.64,1.72,4,back=True)
        drain(m,s*4.54,-1.696,3.49)
        drain(m,s*4.54,2.882,3.49)
        # Low gables and sheet metal roof.
        m.slab(-4.59,4.59,.61+min(s*1.984,0),.61+max(s*1.984,0),
               lambda x,y:4.48-.48*abs(y-.61),1.05,"EADAC0")
    for y0,y1 in ((-1.74,.61),(.61,2.96)):
        def roof(x,y): return 4.59-.48*abs(y-.61)
        m.slab(-4.89,4.89,y0,y1,roof,.123,"627A7D")
        if m.near:
            for i in range(72):
                x=-4.83+i*.136
                m.slab(x,x+.03,y0,y1,lambda a,b:roof(a,b)+.033,.047,"90A3A3")
        m.box(0,y0 if y0<0 else y1-.035,3.327,9.77,.076,.158,FRAME)
    m.box(0,.61,4.56,9.79,.19,.104,STEEL)
    if not m.far:
        for x in (-2.86,2.86): vent(m,x,.16,4.37,.16)
    doors(m,0,-1.375,.415,1.73)
    m.box(0,-1.96,.12,3.0,1.18,.295,STONE)
    m.box(0,-2.73,.12,3.0,.37,.145,"D4CDBD")
    m.slab(1.5,4.81,-2.715,-1.7,lambda x,y:.415-.087*(x-1.5),.11,STONE)
    for y in (-2.67,-1.74):
        for x in (1.52,3.14,4.76):
            m.box(x,y,.415-.087*(x-1.5),.044,.044,.94,FRAME)
        if not m.far: m.rod((1.52,y,1.35),(4.76,y,1.069),.028,STEEL)
    for x in (-1.32,1.32): m.box(x,-2.44,.415,.113,.12,2.62,FRAME)
    m.box(0,-2.02,2.986,3.15,1.49,.18,"99A1A2")
    sign(m,0,-2.82,3.373,.921)
    if m.far: return
    for x in (-3.66,-2.29):
        m.box(x,-2.04,.12,.07,.43,.47,FRAME)
        m.box(x,-1.84,.5,.064,.07,.6,FRAME)
    for j in range(3):
        m.box(-2.98,-2.2+j*.14,.56,1.55,.13,.067,"956042")
        m.box(-2.98,-1.835,.698+j*.146,1.55,.055,.12,"AE754C")


def plant(m,x,y):
    m.box(x,y,7.41,2.44,1.53,.22,FRAME)
    m.box(x,y,7.62,2.63,1.71,1.13,"D2CEBF",.06)
    m.box(x,y-.864,7.76,2.44,.04,.86,DARK)
    if m.far: return
    for s in (-1,1):
        m.rod((x+s*1.28,y,8.03),(x+s*2.06,y,8.03),.202,STEEL)
        m.rod((x+s*2.03,y,8.03),(x+s*2.03,y,7.46),.206,STEEL)
        a=x+s*.641
        m.rod((a,y,8.72),(a,y,8.78),.566,FRAME)
        if m.near:
            for j in range(-5,6):
                w=2*(.54**2-(.09*j)**2)**.5
                m.box(a,y+.09*j,8.78,w,.029,.021,STEEL)
    if m.near:
        for i in range(11): m.box(x,y-.91,7.78+i*.074,2.41,.06,.028,STEEL)
        m.box(x,y-.932,7.71,.083,.046,.98,WHITE)


def centre(m):
    paving(m,8,5,.12)
    # A recessed ground floor leaves the right-hand end open for unloading.
    m.box(-2.86,.55,.12,9.29,7.9,3.6,WHITE)
    m.box(3.17,1.11,.12,2.77,6.78,3.6,WHITE)
    m.box(6.05,4.38,.12,3.0,.24,3.6,WHITE)
    m.box(0,.43,3.72,15.1,8.31,3.68,WHITE)
    m.box(0,.43,7.4,15.15,8.35,.087,"B9B6AF")
    for s in (-1,1):
        m.box(0,.43+s*4.114,7.47,15.16,.13,.29,STEEL)
        m.box(s*7.52,.43,7.47,.128,8.35,.29,STEEL)
        m.box(0,.43+s*4.114,7.76,15.19,.15,.059,TEAL)
        m.box(s*7.52,.43,7.76,.162,8.35,.059,TEAL)
        windows(m,s*7.558,.47,4.54,6.53,1.91,7,s)
    windows(m,-7.512,.55,.98,6.31,1.97,7,-1)
    windows(m,-5.76,-3.41,.95,2.81,2,3)
    windows(m,-5.76,-3.73,4.54,3.05,1.91,3)
    windows(m,2.76,-3.73,4.54,8.98,1.91,10)
    m.box(0,-3.919,6.54,15.18,.56,.263,TEAL)
    # Stairwell spine and screened tread edges, visible through tall glazing.
    m.box(-2.93,-2.27,.12,2.28,3.83,8.62,TEAL)
    m.box(-2.93,-2.27,8.74,2.33,3.88,.12,FRAME)
    m.box(-2.93,-2.27,8.86,2.08,3.63,.04,STONE)
    m.box(-3.62,-4.213,.13,.689,.08,7.6,GLASS)
    sign(m,-2.544,-4.234,6.52,1.424)
    for z in (.26,2.04,3.82,5.6):
        m.box(-3.62,-4.27,z,.72,.08,.09,FRAME)
        if m.near:
            for j in range(10):
                m.box(-3.929+j*.067,-4.258,z+.098+.162*j,.078,.03,.127,"909590")
            m.box(-3.62,-4.271,z+1.61,.36,.05,.046,LAMP)
    doors(m,.32,-3.41,.12,2.38)
    windows(m,-1.372,-3.41,.145,.73,2.46,1)
    # Dedicated double stretcher doors open directly into the treatment wing.
    doors(m,3.487,-2.282,.12,1.815)
    doors(m,4.56,2.96,.12,2.043,side=True)
    m.box(4.64,2.96,2.713,.089,.641,.64,TEAL)
    m.box(4.69,2.96,2.96,.041,.477,.142,GOLD)
    m.box(4.69,2.96,2.794,.046,.142,.477,GOLD)
    sign(m,3.487,-4.885,3.471,.727)
    cot(m,2.17,-3.59,True)
    m.box(3.02,-3.976,3.451,9.69,1.767,.20,"889699")
    m.box(3.02,-4.839,3.34,9.69,.126,.32,TEAL)
    m.box(7.696,-.154,3.45,.34,9.39,.28,TEAL)
    for x,y in [(-1.64,-4.62),(1.669,-4.62),(7.691,-4.62),(7.691,4.10)]:
        m.box(x,y,.12,.18,.205,3.36,FRAME)
    for x in (-1.1,1.29,4.612):
        m.box(x,-4.631,.12,.148,.161,.92,STEEL,.05)
        m.box(x,-4.631,.81,.16,.177,.104,GOLD,.05)
    for x,y,d in [(.335,-4.28,1.38),(3.49,-3.72,2.5)]:
        m.box(x,y,.125,.427,d,.01,"E3B85C")
        if m.near:
            for j in range(5): m.box(x-.165+j*.081,y,.135,.031,d,.01,"FCD57B")
    # Clear 2.8 m parking rectangle and transfer aisle across the tailgate.
    for x in (4.74,7.54): m.box(x,-1.62,.125,.076,6.65,.008,WHITE)
    m.box(6.14,1.705,.125,2.86,.077,.008,WHITE)
    m.box(6.14,4.241,.24,2.71,.057,.19,TEAL)
    drain(m,-7.301,-3.499,3.72)
    drain(m,1.69,-3.504,3.47)
    plant(m,2.313,1.415)
    if m.far: return
    for x in (-5.8,5.54): vent(m,x,2.85,7.49,.19)
    for x in (.33,3.49,6.107): m.box(x,-4.643,3.387,1.033,.19,.069,LAMP)
    for j in range(9): m.box(6.14,1.91+j*.26,.125,2.58,.054,.008,"E6BD67")
    for x in (-4.85,0,4.85):
        windows(m,x,4.59,4.54,4.32,1.91,5,back=True)
        windows(m,x,4.51,1.02,4.32,1.87,5,back=True)
    if m.near:
        for x in [-7.21,-5.79,-1.48,.28,2.1,3.89,5.68,7.21]:
            m.box(x,-3.73,3.735,.018,.023,3.66,"A79E91")
        for y in [-3.26,-1.51,.24,1.99,3.74]:
            for s in (-1,1): m.box(s*7.559,y,3.728,.022,.018,3.661,"A79E91")
        for z in (1.7,3.431,5.19,6.95):
            m.box(-2.929,-4.195,z,2.28,.026,.02,FRAME)
        for z in (3.94,7.16):
            m.box(0,-3.73,z,15.08,.025,.016,"A79E91")


def conversion(m):
    # The donor pickup stays intact, including the original 2.86 m wheelbase.
    extra = 4.864 * .30
    mid = extra / 2
    tail = 2.649 + extra
    # Enclose the original tailgate, extending the lower body aft of the wheel arch.
    m.box(0,(2.01+tail-.08)/2,.631,1.988,tail-.08-2.01,.57,"E1E0D7",.055)
    m.box(0,(2.13+tail-.11)/2,.53,1.922,tail-.11-2.13,.11,FRAME,.031)
    m.box(0,tail-.101,.478,2.024,.202,.135,STEEL,.042)
    m.box(0,tail-.119,.612,1.81,.194,.04,DARK)
    for s in (-1,1):
        m.box(s*.536,3.043,.397,.143,1.85,.15,FRAME)
        m.box(s*.919,tail-.069,.72,.112,.043,.301,"AD3830")
        m.box(s*.919,tail-.065,1.023,.112,.051,.093,"FFA942")
    m.box(0,1.401+mid,1.164,2.032,2.359+extra,1.559,WHITE,.091)
    m.box(0,1.397+mid,2.714,2.063,2.394+extra,.098,STEEL,.078)
    m.box(0,1.39+mid,2.811,1.989,2.276+extra,.042,WHITE,.091)
    m.box(0,1.397+mid,1.373,2.056,2.381+extra,.207,TEAL,.081)
    m.box(0,1.397+mid,1.588,2.059,2.382+extra,.049,GOLD,.083)
    sign(m,0,.172,2.295,.74)
    # Bonnet falls 14 cm per metre towards the front grille.
    for w,d,h,c in [(.727,.727,0,TEAL),(.514,.149,.005,GOLD),(.149,.514,.008,GOLD)]:
        m.slab(-w/2,w/2,-1.60-d/2,-1.60+d/2,lambda x,y:1.526+.14*y+h,.012,c)
    m.box(0,-.281,1.897,1.37,.251,.086,FRAME,.04)
    for s in (-1,1):
        m.box(s*.432,-.281,1.979,.45,.23,.143,"278CFE",.036)
        m.box(s*1.018,1.24+mid,1.741,.048,.851,.851,TEAL)
        m.box(s*1.053,1.24+mid,2.078,.036,.617,.186,GOLD)
        m.box(s*1.055,1.24+mid,1.861,.038,.187,.612,GOLD)
        m.box(s*.468,2.58+extra,.676,.837,.057,1.944,"DCDDD2")
        m.box(s*.467,2.616+extra,1.927,.699,.045,.547,GLASS,.038)
        if m.far: continue
        m.box(s*.464,2.619+extra,1.386,.866,.051,.192,TEAL)
        m.box(s*.115,2.615+extra,1.654,.052,.063,.204,FRAME)
        for y in (.784,2.03+extra):
            m.box(s*1.024,y,1.969,.025,.588,.432,GLASS)
            m.box(s*1.041,y,1.967,.015,.584,.141,FROST)
        # Lockable supply locker in the new rear overhang.
        m.box(s*.975,3.018,.65,.092,1.35,.524,FRAME,.023)
        m.box(s*1.022,3.018,.687,.026,1.28,.449,STEEL)
        m.box(s*1.039,3.018,1.01,.031,.251,.056,DARK)
        m.box(s*.86,.203,2.516,.147,.048,.103,"FFAB36")
        m.box(s*.867,2.613+extra,2.518,.148,.047,.098,"C74832")
        m.box(s*.439,-.402,2.002,.255,.024,.061,"ACE4FF")
    m.box(0,-.28,1.984,.371,.23,.123,WHITE)
    m.box(0,1.992+extra,2.851,.911,.782,.131,"D3D5CC",.064)
    if m.near:
        for i in range(6): m.box(0,1.765+extra+i*.078,2.98,.628,.035,.016,FRAME)


if __name__ == '__main__':
    project = Path(sys.argv[sys.argv.index('--project')+1])
    output = Path(sys.argv[sys.argv.index('--output')+1])
    for grade, (builder,bounds) in enumerate([(shelter,(3,2,3.6)), (clinic,(5,3,5)), (centre,(8,5,9))],1):
        export(project, output, f"medical_station_g{grade}", "Medical", f"MedicalG{grade}",
               builder, bounds, wood=grade==1, lamps=grade!=1, modern=grade==3)
    export(project, output, "ambulance_kit", "Medical", "Ambulance", conversion, (1.1,4.11,3), lamps=False, modern=True)
