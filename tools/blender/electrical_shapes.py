"""Reusable small electrical workshop details; dimensions in Godot metres."""
import math
from curved_shapes import segments,smooth
from mechanical_shapes import cylinder

def turned(b,name,p,profile,material,axis='y'):
 """Lathed closed profile (axial position, radius), hard shoulders retained."""
 n=segments(max(r for d,r in profile),b.lod,32 if b.lod=='near' else 16 if b.lod=='medium' else 10)
 i='xyz'.index(axis);j,k=[v for v in range(3) if v!=i];vs=[]
 for d,r in profile:
  for t in range(n):
   q=list(p);q[i]+=d;q[j]+=r*math.cos(t*math.tau/n);q[k]+=r*math.sin(t*math.tau/n);vs.append(q)
 fs=[(h*n+t,h*n+(t+1)%n,(h+1)*n+(t+1)%n,(h+1)*n+t) for h in range(len(profile)-1) for t in range(n)]
 fs += [tuple(range(n-1,-1,-1)),tuple((len(profile)-1)*n+t for t in range(n))]
 if i==1:fs=[tuple(reversed(f)) for f in fs]
 return smooth(b.mesh(name,vs,fs,material))

def insulator(b,name,p,r,h,material,axis='y'):
 profile=[(0,r*.67),(.10*h,r),(.23*h,r),(.31*h,r*.60),(.52*h,r*.60),(.60*h,r*.9),(.74*h,r*.9),(.83*h,r*.48),(h,r*.48)]
 return turned(b,name,p,profile,material,axis)

def dial(b,name,p,r,case,bezel,face,ink):
 """Analogue face looks toward -X. No text or emissive screen."""
 def disc(b,n,p,r,h,m,axis):return turned(b,n,p,[(-h/2,r),(h/2,r)],m,axis)
 x,y,z=p
 disc(b,name+'_case',(x,y,z),r,.08,case,'x')
 disc(b,name+'_bezel',(x-.045,y,z),r*.94,.026,bezel,'x')
 disc(b,name+'_plate',(x-.061,y,z),r*.84,.009,face,'x')
 for i in range(11 if b.lod=='near' else 7):
  t=math.radians(25+130*i/(10 if b.lod=='near' else 6));r0=r*.60;r1=r*.74
  b.beam(name+'_tick',(x-.068,y+math.sin(t)*r0,z+math.cos(t)*r0),(x-.068,y+math.sin(t)*r1,z+math.cos(t)*r1),.007,ink)
 b.beam(name+'_needle',(x-.075,y-r*.25,z),(x-.075,y+r*.48,z-r*.32),.01,ink)
 disc(b,name+'_pivot',(x-.078,y-r*.25,z),r*.06,.01,bezel,'x')
