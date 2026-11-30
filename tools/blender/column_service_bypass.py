"""Four-metre column slot bypass: a central trunk and three narrowed return lines."""
import math
from fabricated_ducts import ring
from separation_shapes import surf
from forge_extraction import hollow_path
from pipe_shapes import rounded_path

def build_bypass(b,bottom,steel,iron):
    n={'near':64,'medium':48,'far':32}[b.lod]
    ring(b,surf,'Bypass_central_trunk',(0,bottom+2,0),(0,1,0),.54,.60,4,steel,n)
    for y in [bottom+.055,bottom+2,bottom+3.945]:
        ring(b,surf,'Bypass_trunk_flange',(0,y,0),(0,1,0),.54,.73,.10,iron,n)
    for degrees in [30,150,270]:
        a=math.radians(degrees);c,s=math.cos(a),math.sin(a)
        pts=[(2.6*c,bottom,2.6*s),(2.6*c,bottom+.35,2.6*s),(1.15*c,bottom+1.10,1.15*s),(1.15*c,bottom+2.90,1.15*s),(2.6*c,bottom+3.65,2.6*s),(2.6*c,bottom+4,2.6*s)]
        hollow_path(b,'Bypass_return_line',rounded_path(pts,.26,10 if b.lod=='near' else 6),.16,.12,steel)
        for y in [bottom+.055,bottom+3.945]:ring(b,surf,'Bypass_return_flange',(2.6*c,y,2.6*s),(0,1,0),.12,.23,.10,iron,32)
        ring(b,surf,'Bypass_return_clamp',(1.15*c,bottom+2,1.15*s),(0,1,0),.16,.21,.08,iron,32)
        b.beam('Bypass_clamp_crossbar',(.69*c,bottom+2,.69*s),(.96*c,bottom+2,.96*s),.07,iron)
