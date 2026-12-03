import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
_cache = {}
def tile_texture(size, seed=11):
    """Berlin sidewalk granite slab ('Granitplatte') face: speckled grey granite with worn bevel (RGBA, size x size)."""
    if size in _cache: return _cache[size]
    S = size * 2
    v, u = np.mgrid[-1:1:S*1j, -1:1:S*1j]
    rng = np.random.default_rng(seed)
    # granite: dark mica + white quartz speckles + pink feldspar hints on a mid-grey base
    base = np.array([150, 150, 154], float)
    col = np.ones((S, S, 3)) * base
    col += gaussian_filter(rng.normal(0, 1, (S, S)), 1.0)[..., None] * 16
    col += gaussian_filter(rng.normal(0, 1, (S, S)), 14)[..., None] * 10
    dark = gaussian_filter((rng.random((S, S)) > 0.93).astype(float), 0.8) * 160
    light = gaussian_filter((rng.random((S, S)) > 0.95).astype(float), 0.8) * 110
    pink = gaussian_filter((rng.random((S, S)) > 0.985).astype(float), 1.2) * 70
    col -= dark[..., None]; col += light[..., None]
    col[..., 0] += pink; col[..., 2] -= pink * 0.4
    # subtle worn diagonal sheen + bevelled edges
    col *= (0.94 + 0.08 * (u - v) / 4)[..., None]
    edge = np.minimum.reduce([u + 1, 1 - u, v + 1, 1 - v])
    col *= (0.78 + 0.22 * np.clip(edge / 0.05, 0, 1))[..., None]
    rgb = np.clip(col, 0, 255).astype(np.uint8)
    im = Image.fromarray(rgb).resize((size, size), Image.LANCZOS).convert("RGBA")
    _cache[size] = im
    return im
