"""Quick painter's-algorithm preview renderer for Nightshade Mile.

Usage: python NightshadeMile/render_preview.py [view ...]
Views: hero (default), top, east. Output: renders/nightshade_mile_<view>.png
Needs only numpy, PIL and trimesh.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
GLB = ROOT / "nightshade_mile" / "glb" / "nightshade_mile.glb"
OUT_DIR = ROOT / "renders"

VIEWS = {
    "hero": ((-70.0, 55.0, 90.0), (0.0, 4.0, 0.0), 52.0, 1600, 1000),
    "top": ((0.0, 140.0, 5.0), (0.0, 0.0, 0.0), 46.0, 1400, 1200),
    "east": ((80.0, 45.0, 20.0), (0.0, 4.0, 0.0), 52.0, 1600, 1000),
}


def load_triangles():
    import trimesh

    scene = trimesh.load(str(GLB), process=False, force="scene")
    tris_all, col_all, emi_all, kind_all = [], [], [], []
    for node in scene.graph.nodes_geometry:
        T, gname = scene.graph[node]
        geom = scene.geometry[gname]
        if not hasattr(geom, "faces") or geom.faces is None or len(geom.faces) == 0:
            continue
        v = np.asarray(geom.vertices, dtype=np.float64)
        f = np.asarray(geom.faces, dtype=np.int64)
        Tn = np.asarray(T, dtype=np.float64)
        v = v @ Tn[:3, :3].T + Tn[:3, 3]
        tri = v[f]
        base = np.array([0.6, 0.6, 0.65])
        emi = np.zeros(3)
        mat = getattr(geom.visual, "material", None)
        if mat is not None:
            bcf = getattr(mat, "baseColorFactor", None)
            if bcf is not None and len(bcf) >= 3:
                base = np.asarray(bcf[:3], dtype=np.float64) / 255.0
            ef = getattr(mat, "emissiveFactor", None)
            if ef is not None and len(ef) >= 3:
                emi = np.asarray(ef[:3], dtype=np.float64) / 255.0
        n = len(tri)
        tris_all.append(tri)
        col_all.append(np.tile(base, (n, 1)))
        emi_all.append(np.tile(emi, (n, 1)))
        area = 0.5 * np.linalg.norm(
            np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1
        )
        flat = (tri[:, :, 1].max(axis=1) < 1.0) & (area > 20.0)
        kind_all.append(flat)
    tris = np.concatenate(tris_all, axis=0)
    cols = np.concatenate(col_all, axis=0)
    emis = np.concatenate(emi_all, axis=0)
    flat = np.concatenate(kind_all, axis=0)
    for _ in range(5):
        e = np.stack([
            np.linalg.norm(tris[:, 1] - tris[:, 0], axis=1),
            np.linalg.norm(tris[:, 2] - tris[:, 1], axis=1),
            np.linalg.norm(tris[:, 0] - tris[:, 2], axis=1),
        ], axis=1).max(axis=1)
        big = np.nonzero(e > 20.0)[0]
        if len(big) == 0:
            break
        t = tris[big]
        a, b, c = t[:, 0], t[:, 1], t[:, 2]
        ab, bc, ca = 0.5 * (a + b), 0.5 * (b + c), 0.5 * (c + a)
        sub = np.stack([
            np.stack([a, ab, ca], axis=1),
            np.stack([ab, b, bc], axis=1),
            np.stack([ca, bc, c], axis=1),
            np.stack([ab, bc, ca], axis=1),
        ], axis=1).reshape(-1, 3, 3)
        keep = np.ones(len(tris), dtype=bool)
        keep[big] = False
        tris = np.concatenate([tris[keep], sub], axis=0)
        cols = np.concatenate([cols[keep], np.repeat(cols[big], 4, axis=0)], axis=0)
        emis = np.concatenate([emis[keep], np.repeat(emis[big], 4, axis=0)], axis=0)
        flat = np.concatenate([flat[keep], np.repeat(flat[big], 4, axis=0)], axis=0)
    return tris, cols, emis, flat


def look_at(eye, target, up=(0.0, 1.0, 0.0)):
    eye = np.asarray(eye, dtype=np.float64)
    target = np.asarray(target, dtype=np.float64)
    fwd = target - eye
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, np.asarray(up, dtype=np.float64))
    right /= np.linalg.norm(right)
    up2 = np.cross(right, fwd)
    m = np.eye(4)
    m[0, :3] = right
    m[1, :3] = up2
    m[2, :3] = -fwd
    m[:3, 3] = -m[:3, :3] @ eye
    return m


def render(view: str) -> None:
    eye, target, fov, W, H = VIEWS[view]
    tris, cols, emis, flat = load_triangles()
    V = look_at(eye, target)
    n = len(tris)
    ones = np.ones((n, 3, 1))
    tv = np.concatenate([tris, ones], axis=2) @ V.T
    z = -tv[:, :, 2]
    near = 0.5
    vis = (z > near).all(axis=1)
    f = 1.0 / math.tan(math.radians(fov) * 0.5)
    aspect = W / H
    x = (tv[:, :, 0] / np.maximum(z, 1e-6)) * f / aspect
    y = (tv[:, :, 1] / np.maximum(z, 1e-6)) * f
    sx = (x * 0.5 + 0.5) * W
    sy = (0.5 - y * 0.5) * H
    depth = z.mean(axis=1)

    tri = tris
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(nrm, axis=1)
    ln[ln == 0] = 1.0
    nrm = nrm / ln[:, None]
    light = np.array([-0.45, 0.78, -0.43])
    light /= np.linalg.norm(light)
    lam = np.abs(nrm @ light)
    fill = np.abs(nrm @ np.array([0.5, 0.3, 0.8]) / 1.0)
    shade = 0.30 + 0.62 * lam + 0.12 * fill
    rgb = cols * shade[:, None] + emis * 0.85 + cols * 0.18 * (emis.sum(axis=1) > 0.01)[:, None]
    fog = np.clip((depth - 120.0) / 400.0, 0.0, 0.45)[:, None]
    bg_top = np.array([0.035, 0.05, 0.10])
    rgb = rgb * (1.0 - fog) + bg_top * fog
    rgb = np.clip(rgb, 0.0, 1.0) ** (1.0 / 1.9)
    c255 = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)

    top = np.array([10, 16, 38], dtype=np.float64)
    bot = np.array([38, 22, 58], dtype=np.float64)
    grad = np.linspace(0, 1, H)[:, None, None]
    bg = (top * (1 - grad) + bot * grad).astype(np.uint8)
    img = Image.fromarray(np.repeat(bg, W, axis=1).astype(np.uint8), "RGB")
    draw = ImageDraw.Draw(img)

    idx = np.nonzero(vis)[0]
    maxy = tris[:, :, 1].max(axis=1)
    ground = maxy < 0.62
    g = idx[ground[idx]]
    ykey = np.round(maxy[g], 2)
    g = g[np.lexsort((-depth[g], ykey))]
    rest = idx[~ground[idx]]
    rest = rest[np.argsort(-depth[rest])]
    seq = np.concatenate([g, rest])
    X = sx[seq]
    Y = sy[seq]
    C = c255[seq]
    for i in range(len(seq)):
        draw.polygon(
            [(X[i, 0], Y[i, 0]), (X[i, 1], Y[i, 1]), (X[i, 2], Y[i, 2])],
            fill=(int(C[i, 0]), int(C[i, 1]), int(C[i, 2])),
        )
    OUT_DIR.mkdir(exist_ok=True)
    out = OUT_DIR / f"nightshade_mile_{view}.png"
    img.save(out)
    print(f"wrote {out} ({len(seq)} of {n} triangles visible)")


def main() -> None:
    views = sys.argv[1:] or ["hero"]
    for v in views:
        render(v)


if __name__ == "__main__":
    main()
