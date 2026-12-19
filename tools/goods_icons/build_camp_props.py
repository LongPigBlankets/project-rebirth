"""Editable, metre-scale Blender sources for the two loose camp loads.

blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/build_camp_props.py
blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/export_loose.py -- bottles blunt_weapons
"""
from math import cos, sin, pi, tau
from pathlib import Path

import bpy

KIT = Path(__file__).resolve().parents[2] / 'art_source/goods_icons/kit/loose'


def material(hex_code):
    mat = bpy.data.materials.get(hex_code)
    if mat is None:
        mat = bpy.data.materials.new(hex_code)
        mat.diffuse_color = tuple(((v/255 + .055)/1.055)**2.4 for v in bytes.fromhex(hex_code)) + (1,)
    return mat


def loft(name, rings, bands):
    """Join successive rings, retaining a separate editable material for each tone."""
    n = len(rings[0])
    assert len(bands) == len(rings)-1 and all(len(ring) == n for ring in rings)
    faces = [list(reversed(range(n)))]
    colors = [bands[0]]
    for level, shade in enumerate(bands):
        for i in range(n):
            a, b = level*n+i, level*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
            colors.append(shade[i] if isinstance(shade,list) else shade)
    faces.append(list(range(len(bands)*n, len(rings)*n)))
    colors.append(bands[-1])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([v for ring in rings for v in ring], [], faces)
    palette = list(dict.fromkeys(colors))
    for tone in palette:
        mesh.materials.append(material(tone))
    for face, tone in zip(mesh.polygons, colors, strict=True):
        face.material_index = palette.index(tone)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def rounded_box(name, sections, tones, x=.10, y=-.053):
    rings = []
    for z,w,d,r in sections:
        ring = []
        for corner,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(5):
                angle = pi/2*(corner+i/4)
                ring.append((sx*(w/2-r)+r*cos(angle),sy*(d/2-r)+r*sin(angle),z))
        rings.append(ring)
    obj = loft(name,rings,tones)
    obj.location.xy = (x,y)
    obj.rotation_euler.z = -.12
    return obj


def small_containers():
    # Opaque sea-glass facets keep the bottle readable at the far camera and
    # avoid transparent sorting artifacts on adjacent loads.
    def turned(name, profile, shades, n=20):
        rings = [[(r*cos(i*tau/n),r*sin(i*tau/n),z) for i in range(n)] for z,r in profile]
        obj = loft(name,rings,shades)
        obj.location.xy = (-.175,.076)
        return obj

    panels = ['54aba5']*20
    for i in (3,4,12,13):
        panels[i] = '91d2c1' if i%2 else 'b1dac5'
    for i in (7,8,17,18):
        panels[i] = '297580'
    turned('Glass • foot, barrel and shoulder',
           [(0,.07),(.007,.081),(.019,.086),(.031,.086),(.041,.084),(.269,.084),
            (.285,.082),(.302,.075),(.32,.06),(.334,.045),(.349,.04),(.37,.04)],
           ['114b56','20757b','388889','71c0b6',panels,'65bcb0','75c6ba','5aa8a4',
            '428f91','317e84','216169'])
    turned('Bottle • neck ring',[(.352,.04),(.355,.046),(.362,.046),(.364,.04)],
           ['113c4b','e6dbb3','1f6871'])
    turned('Bottle • screw cap',[(.364,.047),(.368,.052),(.410,.052),(.415,.049),
                                 (.417,.041),(.415,.039),(.415,.035)],
           ['092438','103349','1d5862','337681','0c384e','266271'],32)
    for i in range(18):
        a = tau*i/18
        rib = rounded_box('Cap • grip',[(.372,.006,.006,.002),(.405,.006,.006,.002)],
                          ['347983'],-.175+.052*cos(a),.076+.052*sin(a))
        rib.rotation_euler.z = a
    rounded_box('Tub • tapered ivory base',[(0,.257,.183,.033),(.006,.271,.197,.039),
                (.015,.276,.202,.04),(.130,.301,.227,.041),(.137,.307,.233,.043),
                (.144,.307,.233,.043)],['b9a176','dac399','edd9af','fff0c8','b49868'])
    rounded_box('Tub • gasket',[(.144,.307,.233,.043),(.151,.309,.235,.044)],['552820'])
    rounded_box('Tub • recessed snap lid',[(.148,.316,.242,.046),(.152,.325,.251,.049),
                (.172,.325,.251,.049),(.179,.319,.245,.046),(.182,.308,.234,.041),
                (.182,.285,.211,.032),(.176,.276,.202,.03),(.172,.268,.194,.027),
                (.172,.261,.187,.023)],['972f19','d43f18','f15b22','ff9452','ed5422',
                                        'aa3013','c03c17','e9501b'])
    # The pull tab sits on the near edge of the lid, offset from the centre.
    x,y = .063,-.125
    rounded_box('Tub • pull tab',[(.143,.049,.024,.009),(.151,.059,.033,.012),
                (.168,.059,.033,.012),(.173,.052,.028,.010)],
                ['bc3715','ef521a','fd7330'],.10+x*cos(.12)+y*sin(.12),-.053-x*sin(.12)+y*cos(.12))


def blunt_weapons():
    # A padded club handle and forged head. Local X runs along the shaft.
    def club(name,profile,tones):
        rings = []
        for x,r in profile:
            z = .038 + .042*x
            rings.append([(x,r*cos(tau*i/10),z+r*sin(tau*i/10)) for i in range(10)])
        loft(name,rings,tones).rotation_euler.z = .72

    club('Club • haft',[(-.295,.022),(-.29,.029),(-.27,.029),(-.26,.024),(.138,.023),
         (.155,.029),(.17,.029),(.174,.023)],['29303a','40332d','62382e','a34228',
                                               '752d1a','482b27','442522'])
    for x in (-.225,-.145,-.065,.015,.095):
        club('Club • leather binding',[(x-.012,.024),(x-.01,.026),(x+.01,.026),(x+.012,.024)],
             ['945d33','e6be80','b38558'])
    club('Club • steel head',[(.155,.029),(.174,.036),(.19,.047),(.209,.048),(.225,.051),
         (.272,.051),(.29,.044),(.297,.035)],['263341','44515b','667480','56626e',
                                              '7a8592','a6afb3','677481'])

    # Sweep an octagonal bar along each bend. Keep the middle on top of the grip,
    # with the tips resting on the ground instead of flying over the heap.
    path = [(-.169,-.098,.008,.025,.007),(-.199,-.082,.018,.022,.012),
            (-.221,-.057,.031,.02,.017),(-.226,-.031,.046,.019,.018),
            (-.215,-.009,.061,.019,.018),(-.191,0,.072,.019,.018),
            (-.158,0,.079,.019,.018),(.144,0,.081,.019,.018),
            (.187,0,.067,.019,.018),(.216,.012,.044,.02,.018),
            (.228,.036,.025,.022,.015),(.227,.075,.01,.026,.009)]
    rings = []
    for i,(x,y,z,w,h) in enumerate(path):
        before,after = path[max(0,i-1)],path[min(len(path)-1,i+1)]
        dx,dy = after[0]-before[0],after[1]-before[1]
        length = (dx*dx+dy*dy)**.5
        rings.append([(x-dy/length*w*cos(tau*j/8),y+dx/length*w*cos(tau*j/8),
                       z+h*sin(tau*j/8)) for j in range(8)])
    side = ['78828c','9aa7b1','697887','394653','202a36','202a36','293645','3c4853']
    loft('Crowbar • cold bent steel',rings,['a7aca6']+[side]*9+['a7aca6']).rotation_euler.z = -.72


for filename,build in [('small_containers',small_containers),('blunt_weapons',blunt_weapons)]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    build()
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(KIT/(filename+'.blend')),compress=True)
