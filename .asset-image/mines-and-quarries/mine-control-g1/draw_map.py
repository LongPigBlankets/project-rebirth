"""Draw a fictional hand-surveyed map as ink on drafting paper."""
from pathlib import Path
import math
import random
from PIL import Image, ImageDraw, ImageFont
import numpy as np

base=Path(__file__).parent
W,H=768,540
rng=random.Random(22)
yy,xx=np.mgrid[:H,:W]
grain=np.random.default_rng(84).normal(0,2.5,(H,W))
age=(np.cos(xx/106+yy/97)+.5*np.sin(xx/44-yy/61))*2
rgba=np.array([213,191,151])+((grain+age)[:,:,None])
im=Image.fromarray(np.uint8(rgba.clip(0,255)))
d=ImageDraw.Draw(im)
d.rectangle((16,14,W-16,H-15),outline=(121,102,72),width=2)
d.rectangle((20,18,W-20,H-19),outline=(156,137,103))
# Nested survey contours on either side of the drainage.
for cx,cy,stretch,turn in [(70,55,1.65, .21),(660,487,1.38,-.21),(376,30,1.22,-.5),(32,455,1.36,.71)]:
    for r in range(17,344,10):
        pts=[]
        for i in range(291):
            a=i*math.tau/290
            radius=r*(1+.13*math.cos(3*a+r*.0014)+.052*math.sin(7*a)+.015*math.sin(17*a+r*.008))
            dx,dy=radius*math.cos(a)*stretch,radius*math.sin(a)*.73
            x=cx+dx*math.cos(turn)-dy*math.sin(turn);y=cy+dx*math.sin(turn)+dy*math.cos(turn)
            if 27<x<W-27 and 26<y<H-26:pts.append((x,y))
            else:
                if len(pts)>1:d.line(pts,fill=(150,126,91))
                pts=[]
        if len(pts)>1:d.line(pts,fill=(150,126,91))
def ink(pts,col,n):
    d.line(pts, fill=col,width=n,joint='curve')
ink([(34,355),(123,342),(179,293),(232,291),(283,272),(323,231),(401,231),(443,172),(504,145),(618,135),(685,87),(732,82)],(71,119,126),4)
route=[(48,474),(103,455),(172,441),(229,402),(281,397),(332,354),(397,330),(433,282),(481,274),(547,220),(576,205),(609,155),(675,127),(721,68)]
ink(route,(145,59,40),5)
for i,(x,y) in enumerate(route[1::2][:6]):
    d.ellipse((x-6,y-6,x+6,y+6),fill=(109,56,36),outline=(71,48,34))
    d.text((x+9,y+3),str(i+1),fill=(68,50,37))
d.rectangle((36,32,220,70), fill=(210,190,152))
d.text((48,40),'FIELD SURVEY  /  SHEET 04',fill=(60,53,41))
d.line((48,60,199,60),fill=(98,83,62))
d.polygon([(699,60),(706,35),(712,60),(706,55)],fill=(78,66,48))
for i in range(6):d.rectangle((544+i*24,481,568+i*24,486), fill=(76,66,54) if i%2==0 else (170,145,110))
im.save(base/'field-survey.png')
