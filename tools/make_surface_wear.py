#!/usr/bin/env python3
"""Seamless textures for scripts/shared_finish.gd: two wear layers it multiplies over plain building materials,
and timber and slate for the parts it re-covers.

  python3 tools/make_surface_wear.py     then     godot --headless --import

surface_wear_paint.png covers 5 m of painted or bare metal: broad blotches, soft grit, faint vertical runs.
surface_wear_concrete.png covers 9 m of concrete: faint stains, pores and hairline cracks.
Both are white where the surface is clean, so they only ever darken the material under them.
timber_grain.png is 2 m of weathered wood with the grain running up the picture; timber_boards.png the same wood
in ten boards; slate_courses.png 2.4 m of slates in twelve courses, laid across the picture.
"""
from pathlib import Path
import numpy as np
from PIL import Image

SIZE = 1024
OUT = Path(__file__).resolve().parent.parent / "assets/materials/industrial"


def noise(rng, low, high, stretch=1.0):
    """Tileable noise whose features repeat low..high times across the picture; stretch > 1 draws it out vertically."""
    fy = np.fft.fftfreq(SIZE)[:, None] * SIZE
    fx = np.fft.rfftfreq(SIZE)[None, :] * SIZE
    f = np.hypot(fx, fy * stretch)
    band = np.exp(-(f / high) ** 2) * (1 - np.exp(-(f / low) ** 2))
    spectrum = np.fft.rfft2(rng.standard_normal((SIZE, SIZE))) * band / np.maximum(f, 1) ** 0.6
    field = np.fft.irfft2(spectrum, s=(SIZE, SIZE))
    return field / field.std()


def save(name, shade, warm):
    """warm tints the darkest wear slightly brown, as grime is."""
    shade = np.clip(shade, 0.35, 1.0)
    dirt = (1 - shade)[..., None] * np.array([0.0, warm * 0.5, warm])
    pixels = np.clip(shade[..., None] - dirt, 0, 1)
    Image.fromarray((pixels * 255 + 0.5).astype(np.uint8)).save(OUT / name, optimize=True)
    print(name, "mean %.3f spread %.3f" % (shade.mean(), shade.std()))


def paint(name, shade, dark, light):
    shade = np.clip(shade, 0, 1)[..., None]
    pixels = np.array(dark) * (1 - shade) + np.array(light) * shade
    Image.fromarray((np.clip(pixels, 0, 255) + 0.5).astype(np.uint8)).save(OUT / name, optimize=True)
    print(name, "mean", pixels.mean((0, 1)).round())


def timber(rng):
    grain = 0.55 * noise(rng, 24, 150, stretch=22.0) + 0.45 * noise(rng, 90, 400, stretch=30.0)
    return 0.55 + 0.085 * grain + 0.05 * noise(rng, 3, 12, stretch=3.0) - 0.16 * np.clip(noise(rng, 30, 110, stretch=26.0) - 1.6, 0, 1.4)


def covering(rng):
    wood_dark, wood_light = (62, 50, 38), (150, 130, 105)
    paint("timber_grain.png", timber(rng), wood_dark, wood_light)
    x, y = np.meshgrid(np.arange(SIZE), np.arange(SIZE))
    board = x * 10 // SIZE
    shade = timber(rng) + rng.uniform(-0.13, 0.13, 10)[board]
    edge = np.minimum(x * 10 % SIZE, SIZE - x * 10 % SIZE) / 10
    shade -= 0.42 * np.exp(-(edge / 2.2) ** 2)
    paint("timber_boards.png", shade, wood_dark, wood_light)
    row = y * 12 // SIZE
    along = x * 12 + (row % 2) * SIZE // 2
    slate = along // SIZE % 12
    tone = rng.uniform(-0.22, 0.22, (12, 12))[row, slate]
    side = np.minimum(along % SIZE, SIZE - along % SIZE) / 12
    lower = (SIZE - y * 12 % SIZE) / 12
    shade = 0.5 + tone + 0.05 * noise(rng, 20, 160) + 0.03 * noise(rng, 100, 400)
    shade -= 0.38 * np.exp(-(side / 1.6) ** 2) + 0.5 * np.exp(-(lower / 3.0) ** 2)
    paint("slate_courses.png", shade, (44, 49, 57), (112, 119, 128))


def main():
    rng = np.random.default_rng(1223)
    runs = noise(rng, 12, 120, stretch=9.0)
    blotch = noise(rng, 3, 16)
    paint = 0.915 + 0.024 * blotch + 0.013 * noise(rng, 48, 220) + 0.017 * runs * (0.6 + 0.4 * np.tanh(blotch))
    # Soft grime patches. No pits or specks: at tank size they read as concrete.
    paint -= 0.05 * np.clip(noise(rng, 5, 24) - 1.0, 0, 1.6)
    save("surface_wear_paint.png", paint, 0.22)
    # Weak stains: strong ones show the repeat on a slab 30 m wide.
    concrete = 0.875 + 0.026 * noise(rng, 3, 12) + 0.024 * noise(rng, 12, 60) + 0.026 * noise(rng, 60, 260)
    concrete -= 0.12 * np.clip(noise(rng, 130, 420) - 2.6, 0, 1)
    crack = np.abs(noise(rng, 3, 20))
    concrete -= 0.10 * np.exp(-(crack / 0.014) ** 2) * np.clip(noise(rng, 3, 9) - 0.4, 0, 1)
    save("surface_wear_concrete.png", concrete, 0.16)
    covering(np.random.default_rng(1224))


if __name__ == "__main__":
    main()
