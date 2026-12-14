"""Bake the 20 poses of each production effect into one shared cutout atlas."""
from math import cos, pi, sin
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

SIZE = 64
FRAMES = 20
ROWS = ("smoke", "steam", "dust", "coal", "embers", "water", "shavings", "tool", "ore")


def cloud(draw, phase, kind):
    rng = Random(47)
    palette = {"smoke": (108, 103, 93), "steam": (202, 213, 207),
               "dust": (168, 144, 114), "coal": (85, 80, 73)}
    for puff in range(5):
        age = (phase - puff * .10) / .60
        drift = rng.uniform(-.45, .6)
        lobes = [(rng.uniform(-1, 1), rng.uniform(-.7, .7), rng.uniform(.45, 1))
                 for _ in range(9)]
        if not 0 < age < 1:
            continue
        dust = kind in ("dust", "coal")
        radius = (3 + 12 * age) * (1.12 if dust else .87)
        x = 31 + drift * age * 17 + 8 * age * age
        y = 62 - age * (33 if dust else 51)
        opacity = int(210 * sin(pi * age) ** .68)
        for dx, dy, size in lobes:
            cx, cy = x + dx * radius, y + dy * radius
            r = radius * size
            color = tuple(min(255, int(c * (1 - .10*dy + .07*dx))) for c in palette[kind])
            draw.ellipse((cx-r, cy-r*.82, cx+r, cy+r*.82), fill=(*color, opacity))


def fragments(draw, phase, kind):
    rng = Random(73)
    for burst in (0., .27, .54):
        for _ in range(11):
            delay = rng.uniform(0, .07)
            vx, vy = rng.uniform(-33, 33), rng.uniform(72, 145)
            width = rng.choice((1, 2, 2, 3))
            age = (phase-burst-delay)/.39
            if not 0 < age < 1:
                continue
            x, y = 32+vx*age, 60-vy*age*(1-age)
            if kind == "embers":
                draw.line((x, y, x-vx*.055, y+vy*.045*(1-2*age)),
                          fill=(255, int(229-93*age), 88, 245), width=width)
            else:
                color = (186, 183, 162) if kind == "shavings" else (143, 109, 82)
                draw.polygon(((x-width, y), (x, y-width), (x+width+1, y),
                              (x+1, y+width)), fill=(*color, 255))


def water(draw, phase):
    # Two pump strokes, measured from the underside of the spout to the trough.
    for start in (0., .43):
        age = (phase-start)/.54
        if not 0 < age < 1:
            continue
        head, tail = min(1., age*4), max(0., (age-.67)*3)
        for i in range(4):
            x = 29+i*2
            draw.line((x, 2+tail*51, x+2, 2+head*51),
                      fill=(144+i*18, 185+i*13, 194+i*12, 205), width=2)
        if head == 1:
            for i in range(7):
                t = (age*3+i*.31) % 1.
                x, y = 33+(i-3)*6*t, 55-40*t*(1-t)
                draw.ellipse((x-1, y-1, x+1, y+1), fill=(203, 226, 221, 200))


def tool(draw, phase):
    if phase <= 0 or phase >= 1:
        return
    angle = -.25 - .96 * sin(phase*2*pi)**2
    dx, dy = cos(angle), sin(angle)
    x, y = 15+34*dx, 44+34*dy
    draw.line((15, 44, x, y), fill=(147, 109, 70, 255), width=5)
    draw.line((x+dy*7, y-dx*7, x-dy*7, y+dx*7), fill=(113, 120, 118, 255), width=9)


if __name__ == "__main__":
    atlas = Image.new("RGBA", (SIZE*FRAMES, SIZE*len(ROWS)))
    for row, kind in enumerate(ROWS):
        for frame in range(FRAMES):
            tile = Image.new("RGBA", (SIZE, SIZE))
            draw = ImageDraw.Draw(tile)
            phase = frame/(FRAMES-1)
            if kind in ("smoke", "steam", "dust", "coal"):
                cloud(draw, phase, kind)
            elif kind == "water":
                water(draw, phase)
            elif kind == "tool":
                tool(draw, phase)
            else:
                fragments(draw, phase, kind)
            atlas.paste(tile, (frame*SIZE, row*SIZE))
    target = Path(__file__).resolve().parents[1] / "assets/effects/operation_frames.png"
    atlas.save(target, optimize=True)
