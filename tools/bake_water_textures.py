#!/usr/bin/env python3
"""Deterministic, seamless water textures for the review water shader.

Writes project-owned PNGs to assets/water/ (no downloaded imagery):
  water_normal.png    RG = ripple normal X/Z (0.5 = flat), B = height, A = 1
  water_foam.png      R = foam density (bubble clusters), G = raw bubbles, B = broad breakup
  water_caustics.png  R = refracted-light density (photon-mapped), G = second pattern

Run from the project root:  python3 tools/bake_water_textures.py
Then import in Godot so the mip chains are built:
  godot --headless --path . --editor --import --quit
"""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

SIZE = 512
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "water")


def wavenumbers(n):
    k = np.fft.fftfreq(n) * n
    kx, ky = np.meshgrid(k, k)
    return kx, ky, np.hypot(kx, ky)


def band_noise(rng, n, bands):
    """Random-phase periodic height from a sum of soft rings (cycles per tile)."""
    kx, ky, k = wavenumbers(n)
    amplitude = np.zeros((n, n))
    for centre, width, weight in bands:
        amplitude += weight * np.exp(-((k - centre) / width) ** 2)
    amplitude[0, 0] = 0
    phase = rng.uniform(0, 2 * np.pi, (n, n))
    height = np.real(np.fft.ifft2(amplitude * np.exp(1j * phase)))
    return height / np.abs(height).max()


def periodic_gradient(height):
    n = height.shape[0]
    kx, ky, _ = wavenumbers(n)
    spectrum = np.fft.fft2(height)
    dx = np.real(np.fft.ifft2(spectrum * 2j * np.pi * kx / n))
    dy = np.real(np.fft.ifft2(spectrum * 2j * np.pi * ky / n))
    return dx, dy


def periodic_blur(image, sigma):
    n = image.shape[0]
    _, _, k = wavenumbers(n)
    return np.real(np.fft.ifft2(np.fft.fft2(image) * np.exp(-2 * (np.pi * k * sigma / n) ** 2)))


def worley(rng, n, points):
    """Periodic F1/F2 distances (in pixels) to jittered feature points."""
    seeds = rng.uniform(0, n, (points, 2))
    tree = cKDTree(seeds, boxsize=n)
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    distance, _ = tree.query(np.stack([xs.ravel(), ys.ravel()], axis=1), k=2)
    return distance[:, 0].reshape(n, n), distance[:, 1].reshape(n, n)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def warp(image, ox, oy):
    n = image.shape[0]
    ys, xs = np.mgrid[0:n, 0:n].astype(float)
    return map_coordinates(image, [ys + oy, xs + ox], order=1, mode="grid-wrap")


def bake_normal(rng):
    # Slope, not height, must be balanced across bands: slope grows with wavenumber,
    # so finer ripples get much smaller amplitudes. Mild crest sharpening keeps
    # troughs broad without the cellular look of a stronger self-warp.
    height = band_noise(rng, SIZE, [(5, 1.6, 1.0), (11, 3.0, 0.22), (23, 6.0, 0.05), (47, 12.0, 0.01)])
    dx, dy = periodic_gradient(height)
    scale = 2.5 / max(np.percentile(np.hypot(dx, dy), 99.0), 1e-6)
    height = warp(height, -dx * scale, -dy * scale)
    dx, dy = periodic_gradient(height)
    slope_scale = 1.0 / max(np.percentile(np.hypot(dx, dy), 99.0), 1e-6)
    nx, nz = -dx * slope_scale * 0.9, -dy * slope_scale * 0.9
    length = np.sqrt(nx * nx + nz * nz + 1.0)
    rgba = np.zeros((SIZE, SIZE, 4), np.uint8)
    rgba[..., 0] = np.clip((nx / length * 0.5 + 0.5) * 255, 0, 255)
    rgba[..., 1] = np.clip((nz / length * 0.5 + 0.5) * 255, 0, 255)
    rgba[..., 2] = np.clip((height / np.abs(height).max() * 0.5 + 0.5) * 255, 0, 255)
    rgba[..., 3] = 255
    Image.fromarray(rgba).save(os.path.join(OUT, "water_normal.png"))


def worley_warped(rng, n, points, amount):
    seeds = rng.uniform(0, n, (points, 2))
    tree = cKDTree(seeds, boxsize=n)
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    wx = band_noise(rng, n, [(4, 1.5, 1.0), (9, 3.0, 0.4)]) * amount
    wy = band_noise(rng, n, [(4, 1.5, 1.0), (9, 3.0, 0.4)]) * amount
    query = np.stack([np.mod(xs + wx, n).ravel(), np.mod(ys + wy, n).ravel()], axis=1)
    distance, _ = tree.query(query, k=2)
    return distance[:, 0].reshape(n, n), distance[:, 1].reshape(n, n)


def bake_foam(rng):
    # River foam is clustered bubbles, not a crack network: thousands of soft discs
    # with bright rims, placed where a broad patch field is dense. The shader
    # thresholds R, so sparse foam keeps only the densest clumps.
    patches = band_noise(rng, SIZE, [(3, 1.0, 1.0), (6, 2.0, 0.55), (12, 4.0, 0.25)]) * 0.5 + 0.5
    patches = smoothstep(0.30, 0.85, patches)
    foam = np.zeros((SIZE, SIZE))
    yy, xx = np.mgrid[-10:11, -10:11]
    placed = 0
    while placed < 9000:
        x, y = rng.uniform(0, SIZE, 2)
        if rng.uniform() > patches[int(y), int(x)] ** 1.5:
            continue
        radius = min(9.5, 1.2 * rng.pareto(2.2) + 1.2)
        r = np.hypot(xx - (x % 1), yy - (y % 1))
        disc = smoothstep(radius + 0.8, radius - 0.6, r)
        rim = np.exp(-((r - radius * 0.8) / max(radius * 0.25, 0.6)) ** 2)
        bubble = disc * (0.45 + 0.55 * rim)
        rows = (np.arange(-10, 11) + int(y)) % SIZE
        cols = (np.arange(-10, 11) + int(x)) % SIZE
        block = foam[np.ix_(rows, cols)]
        foam[np.ix_(rows, cols)] = np.maximum(block, bubble * rng.uniform(0.6, 1.0))
        placed += 1
    foam = periodic_blur(foam, 0.7)
    density = np.clip(0.75 * foam + 0.35 * periodic_blur(foam, 6.0) + 0.25 * patches - 0.1, 0, 1)
    density = (density - density.min()) / (density.max() - density.min())
    broad = band_noise(rng, SIZE, [(3, 1.2, 1.0), (7, 2.0, 0.45)]) * 0.5 + 0.5
    rgba = np.zeros((SIZE, SIZE, 4), np.uint8)
    rgba[..., 0] = np.clip(density * 255, 0, 255)
    rgba[..., 1] = np.clip(foam * 255, 0, 255)
    rgba[..., 2] = np.clip(broad * 255, 0, 255)
    rgba[..., 3] = 255
    Image.fromarray(rgba).save(os.path.join(OUT, "water_foam.png"))


def photon_caustics(rng, focus):
    # Refract a uniform photon grid through a periodic wave surface onto a bed,
    # accumulating density with wrap-around so the pattern tiles. `focus` is the
    # displacement in pixels for the 99th-percentile surface slope.
    height = band_noise(rng, SIZE, [(5, 1.6, 1.0), (10, 3.0, 0.3), (19, 5.0, 0.08)])
    dx, dy = periodic_gradient(height)
    norm = focus / max(np.percentile(np.hypot(dx, dy), 99.0), 1e-6)
    photons = 4
    grid = (np.arange(SIZE * photons) + 0.5) / photons
    px, py = np.meshgrid(grid, grid)
    sx = np.repeat(np.repeat(dx * norm, photons, 0), photons, 1)
    sy = np.repeat(np.repeat(dy * norm, photons, 0), photons, 1)
    tx = np.mod(np.floor(px - sx), SIZE).astype(np.int64)
    ty = np.mod(np.floor(py - sy), SIZE).astype(np.int64)
    counts = np.bincount((ty * SIZE + tx).ravel(), minlength=SIZE * SIZE).reshape(SIZE, SIZE).astype(float)
    counts = periodic_blur(counts / counts.mean(), 0.8)
    return np.clip(counts / np.percentile(counts, 99.5), 0, 1) ** 1.35


def bake_caustics(rng):
    first = photon_caustics(rng, 30.0)
    second = photon_caustics(rng, 24.0)
    rgba = np.zeros((SIZE, SIZE, 4), np.uint8)
    rgba[..., 0] = np.clip(first * 255, 0, 255)
    rgba[..., 1] = np.clip(second * 255, 0, 255)
    rgba[..., 2] = 0
    rgba[..., 3] = 255
    Image.fromarray(rgba).save(os.path.join(OUT, "water_caustics.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    bake_normal(np.random.default_rng(40917))
    bake_foam(np.random.default_rng(55120))
    bake_caustics(np.random.default_rng(71203))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
