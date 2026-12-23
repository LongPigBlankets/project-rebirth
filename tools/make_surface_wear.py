#!/usr/bin/env python3
"""Two seamless wear textures that scripts/shared_finish.gd multiplies over plain building materials.

  python3 tools/make_surface_wear.py     then     godot --headless --import

surface_wear_paint.png covers 5 m of painted or bare metal: broad blotches, soft grit, faint vertical runs.
surface_wear_concrete.png covers 9 m of concrete: faint stains, pores and hairline cracks.
Both are white where the surface is clean, so they only ever darken the material under them.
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


if __name__ == "__main__":
    main()
