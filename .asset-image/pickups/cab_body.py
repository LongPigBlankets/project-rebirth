"""Crew-cab greenhouse with a common perimeter for the roof, pillars and glazing."""
def cab_surface(u,t,h):
    # u crosses the cab, t runs from the windscreen to the backlight, h rises
    # from the doors to the roof. All four faces meet on the same corner curves.
    lateral=abs(u)
    end=abs(2*t-1)
    rear_blend=max(0., (t-.52)/.48)
    rear_blend=rear_blend**2*(3-2*rear_blend)
    roof_width=.795-.068*end**3+.085*rear_blend
    waist_width=.945-.034*end**4
    width=waist_width*(1-h)+roof_width*h+.034*sin(pi*h)
    x=u*width
    front_base=front_y+.052*lateral**3
    rear_base=cabend-.007-.048*lateral**3
    front_top=-.682+.177*lateral**3
    # Retain a small rearward setback from belt to roof, including at the corner.
    rear_top=rear_base-(.050+.012*lateral**3)
    # The centre of the header sits further aft. Preserve the pillar foot and
    # introduce the extra rake at the outer corners mostly above the door glass.
    centre=1-lateral*lateral
    front_top+=.026+.033*centre
    front=front_base+(front_top-front_base)*(.84*h+.16*h*h)
    front-=(.040-.057*centre)*sin(pi*h)
    front-=.026*lateral*lateral*(h-h**3)
    rear=rear_base+(rear_top-rear_base)*(.65*h+.35*h*h)
    y=front+(rear-front)*t
    top=2.095-.050*lateral**4-.026*end**2-.040*lateral**5*end**3
    waist=1.285+.048*t+.028*t**4*lateral**3
    z=waist+(top-waist)*h
    return Vector((x,y,z))

def windscreen(u,h):
    return cab_surface(2*u-1,0,h)

def perimeter(bounds,radii):
    x0,y0,x1,y1=bounds
    pts=[]
    for x,y,angle,rx,ry in [(x0,y0,pi,*radii[0]),(x1,y0,1.5*pi,*radii[1]),
                              (x1,y1,0,*radii[2]),(x0,y1,.5*pi,*radii[3])]:
        cx=x+(rx if x==x0 else -rx)
        cy=y+(ry if y==y0 else -ry)
        arc=[Vector((cx+rx*cos(angle+pi*k/20),cy+ry*sin(angle+pi*k/20))) for k in range(11)]
        pts.append(arc)
    loop=[]
    for i,arc in enumerate(pts):
        loop.extend(arc)
        end=pts[(i+1)%4][0]
        loop.extend(arc[-1].lerp(end,j/15) for j in range(1,15))
    return loop

def framed_panel(name,surface,bounds,radii,offset):
    inner=perimeter(bounds,radii)
    # Cast paired points radially to the door perimeter. This gives the ring
    # quads distinct outer vertices even where the opening rounds a square corner.
    centre=Vector(((bounds[0]+bounds[2])/2,(bounds[1]+bounds[3])/2))
    for corner in ((0,0),(1,0),(1,1),(0,1)):
        direction=Vector(corner)-centre
        for i in range(len(inner)):
            a,b=inner[i],inner[(i+1)%len(inner)]
            den=direction.cross(b-a)
            if abs(den)<1e-10:continue
            step=(a-centre).cross(direction)/den
            if 0<step<1 and (a.lerp(b,step)-centre).dot(direction)>0:
                inner.insert(i+1,a.lerp(b,step))
                break
    outer=[]
    for v in inner:
        dx,dy=v-centre
        wall_x=((1 if dx>0 else 0)-centre.x)/dx if abs(dx)>1e-10 else 1e9
        wall_y=((1 if dy>0 else 0)-centre.y)/dy if abs(dy)>1e-10 else 1e9
        outer.append(centre+(v-centre)*min(wall_x,wall_y))
    metal=[]
    for outside,inside in zip(outer+[outer[0]],inner+[inner[0]]):
        metal.append([surface(*outside.lerp(inside,j/7)) for j in range(8)])
    sheet(name+' frame',metal,body,True)
    line(name+' seal',[surface(*p) for p in inner],.010,seal,True)
    # Regular quad bands follow elliptical corner cuts; the optical surface
    # has continuous normals across the centre of each pane.
    x0,y0,x1,y1=bounds
    def cut(y,radius,from_top):
        rx,ry=radius
        dist=(y1-y) if from_top else (y-y0)
        if dist>=ry: return 0.
        return rx*(1-sqrt(max(0.,1-(1-dist/ry)**2)))
    glass=[]
    ys={y0+(y1-y0)*j/28 for j in range(29)}
    for i,(rx,ry) in enumerate(radii):
        for j in range(11):
            delta=ry*(1-cos(j*pi/20))
            ys.add(y1-delta if i>=2 else y0+delta)
    for y in sorted(ys):
        left=x0+cut(y,radii[0],False)+cut(y,radii[3],True)
        right=x1-cut(y,radii[1],False)-cut(y,radii[2],True)
        glass.append([surface(left+(right-left)*j/32,y)+offset for j in range(33)])
    ob=sheet(name+' glass',glass,tint,True)
    skin=ob.modifiers.new('Laminated glazing','SOLIDIFY')
    skin.thickness=.003

nodes=tint.node_tree.nodes
links=tint.node_tree.links
through=nodes.new('ShaderNodeBsdfTransparent')
through.inputs[0].default_value=(.93,.95,.96,1)
laminate=nodes.new('ShaderNodeMixShader')
laminate.inputs[0].default_value=.24
links.new(through.outputs[0],laminate.inputs[1])
links.new(nodes['Principled BSDF'].outputs[0],laminate.inputs[2])
links.new(laminate.outputs[0],nodes['Material Output'].inputs['Surface'])

framed_panel('Swept windscreen',windscreen,(.021,.031,.979,.945),
             [(.075,.11),(.075,.11),(.108,.154),(.108,.154)],Vector((0,.003,0)))
framed_panel('Curved backlight',lambda u,h:cab_surface(1-2*u,1,h),(.10,.105,.90,.866),
             [(.083,.15)]*4,Vector((0,-.003,0)))
# The roof loft has a broad crown and drops away to the trailing corners.
roof_rows=[[cab_surface(i/24-1,j/48,1) for i in range(49)] for j in range(49)]
roof_skin=sheet('Drawn crew cab roof',roof_rows,body,True)
hem=roof_skin.modifiers.new('Folded roof hem','SOLIDIFY')
hem.thickness=.007
for side in (-1,1):
    def station(h):
        # Follow the door shut line at the sill, then lean forward to the roof.
        target=door_split_y-.045-.080*h
        a=cab_surface(side,0,h).y
        b=cab_surface(side,1,h).y
        return (target-a)/(b-a)
    def front_window(u,h):
        return cab_surface(side,u*station(h),h)
    def rear_window(u,h):
        divide=station(h)
        return cab_surface(side,divide+u*(1-divide),h)
    inset=Vector((-side*.003,0,0))
    framed_panel('Front door window',front_window,(.054,.055,.934,.922),
                 [(.120,.14),(.050,.08),(.097,.155),(.194,.224)],inset)
    framed_panel('Rear door window',rear_window,(.061,.055,.903,.922),
                 [(.052,.08),(.185,.170),(.131,.198),(.085,.145)],inset)
    rows=[]
    for j in range(33):
        h=.047+.878*j/32
        rows.append([fn(u,h)+Vector((side*.003,0,0)) for fn,u in
                     [(front_window,.938),(front_window,1),(rear_window,.057)]])
    sheet('Curved B pillar applique',rows,trim,True)
    line('Window waist reveal',[cab_surface(side,j/70,.018) for j in range(71)],.008,seal)
    line('Rear door shut line over pillar',[rear_window(.005,j/56) for j in range(57)],.0022,seal)

    # Return the rising window sill to the top flange of the lower door skin.
    shoulder=[]
    for j in range(65):
        t=j/64
        inner=cab_surface(side,t,0)
        y=firewall+.004+(cabend-firewall-.012)*t
        z=belt_z(y)
        outer=Vector((side*(shell_width(y)-.043),y,z))
        shoulder.append([outer,outer.lerp(inner,.40)+Vector((0,0,.003)),inner])
    sheet('Pressed door shoulder beneath glass',shoulder,body,True)
rear_shelf=[]
for j in range(49):
    u=j/24-1
    inner=cab_surface(u,1,0)
    rear_shelf.append([inner,Vector((u*(width-.047),cabend-.009,1.323))])
sheet('Cab back shoulder',rear_shelf,body,True)
