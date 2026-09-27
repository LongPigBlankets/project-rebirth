#!/usr/bin/env python3
"""Deterministic, seamless water textures for the review water shader.

Writes project-owned PNGs to assets/water/ (no downloaded imagery):
  water_normal.png    RG = ripple normal X/Z (0.5 = flat), B = height, A = 1
  water_foam.png      R = foam density (bubble clusters), G = raw bubbles, B = broad breakup
  water_caustics.png  R = refracted-light density (photon-mapped), G = second pattern

and the riverbed material used by shaders/ground.gdshader into assets/terrain/:
  riverbed_color.png    RGB = mixed pebbles in a dirt/sand matrix, A = height
  riverbed_surface.png  RG = normal X/Z, B = roughness, A = occlusion (same
                        convention as tools/bake_ground_materials.gd)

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
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "water")
TERRAIN = os.path.join(ROOT, "assets", "terrain")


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


# sRGB pebble colours and how often each occurs: basalt, charcoal, slate, brown,
# dark brown, rust/ochre, sandstone, quartz, greenish greywacke.
PEBBLE_PALETTE = [
    ((0.09, 0.09, 0.09), 0.16), ((0.20, 0.20, 0.19), 0.14), ((0.37, 0.37, 0.35), 0.14),
    ((0.37, 0.27, 0.18), 0.16), ((0.23, 0.16, 0.11), 0.12), ((0.52, 0.35, 0.21), 0.08),
    ((0.60, 0.53, 0.42), 0.10), ((0.74, 0.71, 0.64), 0.04), ((0.32, 0.35, 0.29), 0.06),
]


def bake_riverbed(rng):
    # About 1.25 m of bed per tile (2.4 mm per pixel): gravel to fist-sized cobbles
    # in a dirt and sand matrix. A broad density field makes gravelly patches and
    # patches of mostly dirt. Stones are placed largest first and rejected when
    # they would overlap existing stones, so each stays round and dirt shows between.
    n = SIZE
    matrix = band_noise(rng, n, [(4, 1.5, 1.0), (11, 3.0, 0.5)]) * 0.5 + 0.5
    grain = band_noise(rng, n, [(90, 30.0, 1.0)])
    density = smoothstep(0.2, 0.8, band_noise(rng, n, [(2, 0.8, 1.0), (5, 1.5, 0.5)]) * 0.5 + 0.5)
    mottle_field = band_noise(rng, n, [(40, 12.0, 1.0), (90, 25.0, 0.4)])
    dirt = np.array([0.25, 0.20, 0.15])
    sand = np.array([0.46, 0.40, 0.31])
    color = dirt + (sand - dirt) * smoothstep(0.35, 0.75, matrix)[..., None]
    color *= (1.0 + 0.12 * grain)[..., None]
    specks = rng.uniform(0, 1, (n, n))
    color[specks > 0.985] *= 1.45
    color[specks < 0.012] *= 0.45
    height = 0.10 + 0.06 * matrix + 0.02 * grain
    rough = np.full((n, n), 0.88)
    occupied = np.zeros((n, n))
    colours = np.array([c for c, _ in PEBBLE_PALETTE])
    weights = np.array([w for _, w in PEBBLE_PALETTE])
    weights /= weights.sum()
    classes = [(34, 24.0, 38.0), (150, 13.0, 24.0), (600, 6.0, 13.0), (2600, 2.2, 6.0)]
    for count, low, high in classes:
        placed = 0
        attempts = 0
        while placed < count and attempts < count * 20:
            attempts += 1
            cx, cy = rng.uniform(0, n, 2)
            if rng.uniform() > 0.12 + 0.88 * density[int(cy), int(cx)]:
                continue
            radius = rng.uniform(low, high)
            aspect = rng.uniform(0.62, 1.0)
            angle = rng.uniform(0, np.pi)
            reach = int(np.ceil(radius)) + 2
            offsets = np.arange(-reach, reach + 1)
            dy, dx = np.meshgrid(offsets + (int(cy) - cy), offsets + (int(cx) - cx), indexing="ij")
            u = (dx * np.cos(angle) + dy * np.sin(angle)) / radius
            v = (-dx * np.sin(angle) + dy * np.cos(angle)) / (radius * aspect)
            theta = np.arctan2(v, u)
            wobble = 1.0 + 0.05 * np.sin(2 * theta + rng.uniform(0, 6.3)) + 0.03 * np.sin(3 * theta + rng.uniform(0, 6.3))
            d = np.sqrt(u * u + v * v) / wobble
            inside = d < 1.0
            rows = (offsets + int(cy)) % n
            cols = (offsets + int(cx)) % n
            region = np.ix_(rows, cols)
            if not inside.any() or occupied[region][inside].mean() > 0.10:
                continue
            dome = np.sqrt(np.clip(1.0 - d * d, 0, 1)) ** 0.75
            lift = 0.18 + 0.62 * min(1.0, radius / 30.0)
            top = 0.12 + dome * lift
            base = colours[rng.choice(len(colours), p=weights)] * rng.uniform(0.82, 1.15)
            mottle = 1.0 + 0.16 * mottle_field[region]
            pebble = base[None, None, :] * (mottle * (0.88 + 0.12 * dome))[..., None]
            block = color[region]; block[inside] = pebble[inside]; color[region] = block
            hblock = height[region]; hblock[inside] = np.maximum(hblock[inside], top[inside]); height[region] = hblock
            rblock = rough[region]; rblock[inside] = 0.46 + 0.12 * (1.0 - dome[inside]); rough[region] = rblock
            oblock = occupied[region]; oblock[d < 1.08] = 1.0; occupied[region] = oblock
            placed += 1
    height = (height - height.min()) / (height.max() - height.min())
    dx = np.roll(height, -1, 1) - np.roll(height, 1, 1)
    dz = np.roll(height, -1, 0) - np.roll(height, 1, 0)
    normal = np.stack([-dx * 3.2, np.ones_like(height), -dz * 3.2], -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    cavity = np.clip(periodic_blur(height, 3.0) - height, 0, 1)
    occlusion = np.clip(1.0 - cavity * 3.5, 0.45, 1.0)
    albedo = np.zeros((n, n, 4), np.uint8)
    albedo[..., :3] = np.clip(color * 255, 0, 255)
    albedo[..., 3] = np.clip(height * 255, 0, 255)
    Image.fromarray(albedo).save(os.path.join(TERRAIN, "riverbed_color.png"))
    surface = np.zeros((n, n, 4), np.uint8)
    surface[..., 0] = np.clip((normal[..., 0] * 0.5 + 0.5) * 255, 0, 255)
    surface[..., 1] = np.clip((normal[..., 2] * 0.5 + 0.5) * 255, 0, 255)
    surface[..., 2] = np.clip(rough * 255, 0, 255)
    surface[..., 3] = np.clip(occlusion * 255, 0, 255)
    Image.fromarray(surface).save(os.path.join(TERRAIN, "riverbed_surface.png"))
    print("riverbed pebble cover", round(float(occupied.mean()), 2))


def main():
    os.makedirs(OUT, exist_ok=True)
    bake_normal(np.random.default_rng(40917))
    bake_foam(np.random.default_rng(55120))
    bake_caustics(np.random.default_rng(71203))
    bake_riverbed(np.random.default_rng(88411))
    print("wrote", OUT, "and", TERRAIN)


if __name__ == "__main__":
    main()
