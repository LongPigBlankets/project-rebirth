"""The Rolling Mill in the dense steelworks (docs/steelworks-80.md): the plan today, and with the mill in the place of Cooling and its two tanks.  python3 docs/plans/rolling_plan.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); K = 11; TOP = 150
ALL = (("Furnace", 0, 0, 20, 24, "h"), ("Furnace", 0, 28, 20, 24, "h"), ("Exhaust", 5, 13, 10, 10, "o"), ("Ventilation", 0, 18, 20, 20, "o"), ("Process Chamber", 10, 10, 40, 40, "h"), ("Heat Source", 10, 3, 20, 14, "h"), ("Heat Source", 21, 0, 14, 20, "h"), ("Heat Source", 10, 30, 20, 14, "h"),
       ("Lance", 28, 0, 12, 20, "o"), ("Carbon", 34, 0, 12, 20, "o"), ("Casting wheel", 30, 10, 20, 36, "h"), ("Store", 10, 0, 10, 6, "s"), ("Store", 15, 0, 10, 6, "s"), ("Store", 15, 37, 10, 6, "s"), ("Store", 22, 37, 10, 6, "s"), ("Exhaust", 10, 37, 6, 6, "o"))
OLD = (("Cooling", 30, 28, 14, 22, "c"), ("Tank", 37, 28, 6, 12, "c"), ("Tank", 37, 34, 6, 10, "c")); NEW = (("Rolling Mill", 30, 28, 20, 24, "n"),)
INK = {"h": "#c9b79a", "o": "#b9c0c2", "s": "#cfcab8", "c": "#8fb3bd", "n": "#e08a3c"}; o = Image.new("RGB", (2*80*K+180, 80*K+TOP+70), "#f6f3ec"); d = ImageDraw.Draw(o)
d.text((60, 22), "The steelworks on 80 x 80 m", font=F(42, 1), fill="#22262a")
def fits(L):
    P = [(x*2, y*2, x*2+w, y*2+h, n) for n, x, y, w, h, _ in L]; assert all(p[2] <= 80 and p[3] <= 80 for p in P), "over the edge"
    for i, a in enumerate(P):
        for b in P[i+1:]: assert not (a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]), (a, b)
for i, (t, L) in enumerate((("Today", ALL+OLD), ("With the Rolling Mill, 20 x 24 m", ALL+NEW))):
    fits(L); X = 60+i*(80*K+60); d.text((X, 88), t, font=F(34, 1), fill="#22262a"); d.rectangle((X, TOP, X+80*K, TOP+80*K), fill="#e6e1d5", outline="#22262a", width=3)
    for n, x, y, w, h, c in L:
        a = (X+x*2*K, TOP+y*2*K, X+(x*2+w)*K, TOP+(y*2+h)*K); d.rectangle((a[0]+2, a[1]+2, a[2]-2, a[3]-2), fill=INK[c], outline="#5d6265", width=2); f = next(F(s, c == "n") for s in (30, 26, 22, 19, 16, 13, 11) if d.textlength(n, F(s, c == "n")) < w*K-10 or s == 11); d.text(((a[0]+a[2])/2, (a[1]+a[3])/2), n, font=f, fill="#22262a", anchor="mm")
    q = (X+34*2*K+K, TOP+28*2*K); d.line((q[0], q[1]-34, q[0], q[1]+22), fill="#c2410c", width=8); d.polygon([(q[0]-15, q[1]+18), (q[0]+15, q[1]+18), (q[0], q[1]+42)], fill="#c2410c")
d.text((60, TOP+80*K+18), "The arrow is the casting wheel's outlet for hot ingots.", font=F(26), fill="#50555a"); o.save(Path(__file__).parent/"gauntlet/rolling_mill/plan.jpg", quality=92); print("fits", o.size)
