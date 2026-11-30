"""Draw the three two-colour freight pictograms for the removable cargo labels."""
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

out = Path(__file__).resolve().parent / 'placards'
out.mkdir(exist_ok=True)
paper = '#f6ecd0'

def sheet(ink):
    img = Image.new('RGB', (600, 480), paper)
    pen = ImageDraw.Draw(img)
    pen.rounded_rectangle((15,15,584,464), radius=12, outline=ink, width=9)
    return img, pen

def save(img, name):
    img.resize((480,384), Image.Resampling.LANCZOS).save(out / (name+'.png'))
    # Keep the symbol separate from its frame so it fits any poster aspect ratio.
    art = img.crop((34,34,566,446))
    bounds = ImageChops.difference(art, Image.new('RGB',art.size,paper)).getbbox()
    art = art.crop((bounds[0]-3,bounds[1]-3,bounds[2]+3,bounds[3]+3))
    art.save(out / (name+'-ink.png'))

brown = '#542e1a'
img, d = sheet(brown)
# Stacked boards with right-hand end grain and a small offset between courses.
for dx,dy in [(17,83),(-13,42),(0,0)]:
    corners=[(76,212),(384,110),(501,153),(194,259)]
    a,b,c,e=[(x+dx,y+dy) for x,y in corners]
    lower=lambda p:(p[0],p[1]+31)
    for face,col in [([e,c,lower(c),lower(e)],'#995932'),([a,e,lower(e),lower(a)],'#cf9958'),([a,b,c,e],'#e9b86d')]:
        d.polygon(face,fill=col)
        d.line(face+[face[0]],fill=brown,width=7,joint='curve')
    for t in (.28,.61):
        px=int(a[0]+(e[0]-a[0])*t)
        py=int(a[1]+(e[1]-a[1])*t)
        d.line([(px,py+5),(px+10,py+17),(px+14,py+24)],fill=brown,width=4)
d.line([(164,209),(257,177),(296,169),(332,154)],fill='#91613b',width=5)
d.line([(259,212),(327,189),(347,180),(415,156)],fill='#91613b',width=4)
save(img,'timber-planks')

teal='#174948'
img,d=sheet(teal)
def bottle(x,base,scale,col):
    # Straight lip, narrow neck, curved shoulders and flat heel.
    outline=[(-18,-250),(18,-250),(18,-239),(14,-236),(14,-193),(20,-179),(37,-165),(43,-153),(44,-143),(44,-9),(41,-3),(34,0),(-34,0),(-41,-3),(-44,-9),(-44,-143),(-43,-153),(-37,-165),(-20,-179),(-14,-193),(-14,-236),(-18,-239)]
    pts=lambda path:[(round(x+a*scale),round(base+b*scale)) for a,b in path]
    d.polygon(pts(outline),fill=col)
    d.line(pts([(-27,-32),(-27,-139),(-24,-151),(-14,-162)]),fill=paper,width=max(4,round(6*scale)),joint='curve')
    d.line(pts([(-11,-239),(12,-239)]),fill=paper,width=4)
bottle(184,361,.86,'#34736d')
bottle(300,361,1.17,teal)
bottle(417,361,.86,'#34736d')
save(img,'glass-bottles')

forest='#14433b'
img,d=sheet(forest)
d.rounded_rectangle((74,67,526,408),radius=22,fill=forest)
copper='#efbd65'
for x,y in [(98,91),(502,91),(98,384),(502,384)]:
    d.ellipse((x-8,y-8,x+8,y+8),fill=paper)
# Each track terminates at a distinct pad, with 45-degree bends.
for path in [[(236,206),(195,206),(157,168),(132,168)],[(236,236),(165,236),(138,209),(113,209)],[(236,266),(184,266),(154,296),(122,296)],[(364,206),(404,206),(439,171),(470,171)],[(364,236),(449,236),(479,266)],[(364,266),(400,266),(440,306),(473,306)],[(274,177),(274,143),(248,117),(205,117)],[(305,177),(305,108)],[(333,177),(333,145),(364,114),(403,114)],[(271,296),(271,325),(244,352),(209,352)],[(303,296),(303,365)],[(333,296),(333,324),(365,356),(405,356)]]:
    d.line(path,fill=copper,width=8,joint='curve')
    x,y=path[-1]; d.ellipse((x-10,y-10,x+10,y+10),fill=copper)
d.rounded_rectangle((235,174,365,298),radius=8,fill='#202e2e',outline=paper,width=7)
d.ellipse((250,188,264,202),fill=paper)
save(img,'circuit-board')
