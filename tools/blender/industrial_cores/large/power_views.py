"""Orthographic review cameras for the gas station."""
from mathutils import Vector
import bpy,os

VIEWS={
    'front':((.87,-1,.488),(0,0,17.54),116,1.428),
    'strategy':((1.33,-1,1.706),(0,0,8),135,1.366),
    'turbines':((.774,-1,1.086),(-2.6,-44.76,4.1),36.67,1.25),
    'rotors':((1.03,-.43,.77),(2.62,-42.77,4.29),15.32,1.69),
    'pylon':((.01,1,.115),(-3,58.78,15.96),39,.885),
    'grid':((-.58,1,.684),(-1.5,53.1,14.25),52,1.21),
    'return':((.673,1,.504),(14.16,57.38,2.53),13.87,1.49),
    'storage':((-.979,-.434,.47),(-4.14,21,10.44),39.7,1.23),
    'control':((.936,.36,.545),(2.8,37.6,4.79),27,1.39),
    'profile':((1.52,-1,.563),(0,0,21.23),140,1.81),
}

def mount(sc,draft):
    for name,(view,center,width,aspect) in VIEWS.items():
        obj=sc.objects.get(name)
        if obj is None:
            obj=bpy.data.objects.new(name,bpy.data.cameras.new(name))
            bpy.data.collections['Review studio'].objects.link(obj)
        n=Vector(view).normalized()
        obj.location=Vector(center)+n*240
        obj.rotation_euler=(-n).to_track_quat('-Z','Y').to_euler()
        obj.data.type='ORTHO'
        obj.data.clip_end=550
        obj.data.ortho_scale=width
    configure(sc,'front',draft)
    return os.environ.get('POWER_VIEWS',' '.join(VIEWS)).split()

def configure(sc,name,draft):
    w=(1260 if draft else 2688) if name in ('front','profile') else (908 if draft else 1690)
    sc.render.resolution_x=w
    sc.render.resolution_y=round(w/VIEWS[name][3])
    sc.cycles.samples=2 if draft else (8 if name=='front' else 6)
