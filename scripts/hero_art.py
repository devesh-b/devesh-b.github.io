#!/usr/bin/env python3
"""Render the home-page hero artwork: an imagined die stretching to the horizon.

Everything is procedural (numpy + scipy + Pillow), so the picture is original
and can be regenerated:

    python3 scripts/hero_art.py            # writes assets/img/hero-die-*.webp
                                           # and templates/hero_paths.json

A top-down "layout" (blocks, cell rows, arrays, inductors, routing channels) is
drawn into a height map, then ray-marched from a low camera with fog, cast
shadows and a soft horizon. Two palettes share the geometry: night and paper.
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img"

N = 3072            # layout texture size (px), tiles in both directions
S = 64.0            # px per world unit
WX = N / S / 2      # world x spans [-WX, WX], y spans [0, N / S]
AVENUE = 84         # half-width of the central routing channel (px)

CAM = np.array([0.0, -2.0, 2.8])
FOCAL = 1.25
ASPECT = 16 / 9
HORIZON = -0.13     # ndc y of the horizon (0 = middle, + = up)
PITCH = np.arctan(HORIZON / (FOCAL * ASPECT))
LIGHT = np.array([0.60, 0.72, 0.30])
LIGHT = LIGHT / np.linalg.norm(LIGHT)

PALETTES = {
    "dark": dict(
        sky_top=(0.043, 0.055, 0.078), sky_hor=(0.10, 0.14, 0.21), glow=(0.62, 0.72, 0.86),
        fog=(0.13, 0.175, 0.25), ground=(0.016, 0.022, 0.036), metal=(0.52, 0.62, 0.77),
        wall=(0.014, 0.019, 0.032), wall_lit=(0.34, 0.42, 0.56), emit=(0.80, 0.90, 1.0),
        warm=(0.86, 0.70, 0.46), amb=0.26, dif=1.7, emit_gain=1.0, stars=1.0, fog_len=46.0, sheen=0.7, haze=0.4,
    ),
    "light": dict(
        sky_top=(0.941, 0.933, 0.910), sky_hor=(0.975, 0.970, 0.955), glow=(1.0, 1.0, 0.99),
        fog=(0.950, 0.944, 0.925), ground=(0.890, 0.880, 0.850), metal=(0.30, 0.37, 0.45),
        wall=(0.62, 0.615, 0.60), wall_lit=(0.985, 0.98, 0.965), emit=(0.17, 0.24, 0.31),
        warm=(0.62, 0.47, 0.28), amb=0.70, dif=0.42, emit_gain=-0.55, stars=0.0, fog_len=40.0, sheen=0.10, haze=0.6,
    ),
}


# ── Layout ────────────────────────────────────────────────────────────────────
def build_layout(seed=11):
    rng = np.random.default_rng(seed)
    Hm = np.zeros((N, N), np.float32)        # height (world units)
    alb = np.full((N, N), 0.04, np.float32)  # 0 = substrate, 1 = bright metal
    emi = np.zeros((N, N), np.float32)       # light-carrying traces
    warm = np.zeros((N, N), np.float32)      # sparse warm pads
    lines = []                               # emissive bus lines (px coords)

    def bus(x0, y0, x1, y1, vertical):
        """Parallel wires along a routing channel."""
        span = (x1 - x0) if vertical else (y1 - y0)
        n = int((span - 8) // 7)
        if n < 1:
            return
        off = (span - (n - 1) * 7) / 2
        lit = set(rng.choice(n, size=max(1, n // 4), replace=False).tolist())
        for i in range(n):
            c = int((x0 if vertical else y0) + off + i * 7)
            sl = (slice(y0, y1), slice(c - 1, c + 1)) if vertical else (slice(c - 1, c + 1), slice(x0, x1))
            Hm[sl] = np.maximum(Hm[sl], 0.02)
            alb[sl] = 0.30 + 0.25 * rng.random()
            if i in lit:
                emi[sl] = 0.30 + 0.45 * rng.random()
                lines.append((c, y0, c, y1) if vertical else (x0, c, x1, c))

    def cells(x0, y0, x1, y1):
        for r in range(y0, y1 - 9, 12):
            widths = rng.integers(5, 22, size=(x1 - x0) // 5 + 2)
            hs = np.repeat(0.03 + 0.08 * rng.random(widths.size), widths)[: x1 - x0]
            al = np.repeat(0.16 + 0.26 * rng.random(widths.size), widths)[: x1 - x0]
            edge = np.zeros(x1 - x0, bool)
            edge[np.clip(np.cumsum(widths) - 1, 0, x1 - x0 - 1)] = True
            hs[edge] = 0.0
            Hm[r:r + 9, x0:x1] = hs[None, :].astype(np.float32)
            alb[r:r + 9, x0:x1] = al[None, :]
            alb[r + 9:r + 12, x0:x1] = 0.42  # power rail
            for c in np.flatnonzero(rng.random(x1 - x0 - 8) < 0.0036):   # the odd lit via
                emi[r + 3:r + 6, x0 + c + 2:x0 + c + 5] = 1.0
                if rng.random() < 0.14:
                    warm[r + 3:r + 6, x0 + c + 2:x0 + c + 5] = 1.0
            Hm[r + 9:r + 12, x0:x1] = 0.03

    def array(x0, y0, x1, y1):
        p = int(rng.choice([20, 26, 34]))
        h = 0.08 + 0.10 * rng.random()
        yy, xx = np.mgrid[y0:y1, x0:x1]
        ux, uy = (xx - x0) % p, (yy - y0) % p
        on = (ux > 3) & (uy > 3)
        inner = (ux > p * 0.38) & (ux < p * 0.72) & (uy > p * 0.38) & (uy < p * 0.72)
        Hm[y0:y1, x0:x1] = np.where(on, h, 0.0)
        alb[y0:y1, x0:x1] = np.where(on, np.where(inner, 0.62, 0.30), 0.05)

    def memory(x0, y0, x1, y1):
        h = 0.14 + 0.16 * rng.random()
        yy, xx = np.mgrid[y0:y1, x0:x1]
        grid = ((xx % 4 == 0) | (yy % 6 == 0)).astype(np.float32)
        Hm[y0:y1, x0:x1] = h
        alb[y0:y1, x0:x1] = 0.14 + 0.20 * grid
        ring = np.ones((y1 - y0, x1 - x0), bool)
        ring[6:-6, 6:-6] = False
        Hm[y0:y1, x0:x1][ring] = h + 0.05
        alb[y0:y1, x0:x1][ring] = 0.50
        if rng.random() < 0.5:
            line = np.zeros_like(ring)
            line[2:4, :] = line[-4:-2, :] = line[:, 2:4] = line[:, -4:-2] = True
            emi[y0:y1, x0:x1][line] = 0.45

    def tower(x0, y0, x1, y1, lift):
        h = (0.30 + 0.45 * rng.random()) * lift
        tiers = int(rng.integers(1, 4))
        axis = rng.random() < 0.5
        for t in range(tiers):
            i = t * int(rng.integers(10, 20))
            if x1 - x0 - 2 * i < 40 or y1 - y0 - 2 * i < 40:
                break
            yy, xx = np.mgrid[y0 + i:y1 - i, x0 + i:x1 - i]
            stripe = ((xx if axis else yy) % 14 < 9).astype(np.float32)
            Hm[y0 + i:y1 - i, x0 + i:x1 - i] = h + t * (0.22 + 0.2 * rng.random()) * lift
            alb[y0 + i:y1 - i, x0 + i:x1 - i] = 0.10 + 0.16 * stripe

    def inductor(x0, y0, x1, y1):
        size = min(x1 - x0, y1 - y0) - 16
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        yy, xx = np.mgrid[y0:y1, x0:x1]
        r = np.maximum(np.abs(xx - cx), np.abs(yy - cy)) + 0.42 * np.minimum(np.abs(xx - cx), np.abs(yy - cy)) * 0  # square spiral
        oct_r = np.maximum(r, (np.abs(xx - cx) + np.abs(yy - cy)) * 0.7071)  # octagon
        turns = (oct_r < size / 2) & (oct_r > size * 0.16) & ((oct_r % 18) < 10)
        Hm[y0:y1, x0:x1] = np.where(turns, 0.09, 0.0)
        alb[y0:y1, x0:x1] = np.where(turns, 0.78, 0.05)
        emi[y0:y1, x0:x1] = np.where(turns & ((oct_r % 18) < 2), 0.35, 0.0)

    def pads(x0, y0, x1, y1):
        p = 44
        yy, xx = np.mgrid[y0:y1, x0:x1]
        ux, uy = (xx - x0) % p, (yy - y0) % p
        on = (ux > 8) & (ux < 34) & (uy > 8) & (uy < 34)
        Hm[y0:y1, x0:x1] = np.where(on, 0.06, 0.0)
        alb[y0:y1, x0:x1] = np.where(on, 0.66, 0.05)
        warm[y0:y1, x0:x1] = np.where(on & (ux > 15) & (ux < 27) & (uy > 15) & (uy < 27), 1.0, 0.0)

    def fill(x0, y0, x1, y1):
        w, h = x1 - x0, y1 - y0
        if w < 30 or h < 30:
            return
        wx, wy = (x0 + x1) / 2 / S - WX, (y0 + y1) / 2 / S
        near_left = wx < 0 and wy < 22
        lift = 1.45 if near_left else (0.8 if wx > 0 else 1.0)
        k = rng.random()
        squareish = 0.6 < w / h < 1.6
        if k < 0.34:
            cells(x0, y0, x1, y1)
        elif k < 0.52:
            array(x0, y0, x1, y1)
        elif k < 0.68:
            memory(x0, y0, x1, y1)
        elif k < 0.86 or (near_left and k < 0.93):
            tower(x0, y0, x1, y1, lift)
        elif squareish and min(w, h) > 110:
            inductor(x0, y0, x1, y1)
        elif squareish:
            pads(x0, y0, x1, y1)
        else:
            cells(x0, y0, x1, y1)

    def split(x0, y0, x1, y1, depth=0):
        w, h = x1 - x0, y1 - y0
        limit = rng.integers(170, 520)
        if (w <= limit and h <= limit) or depth > 9 or min(w, h) < 110:
            fill(x0, y0, x1, y1)
            return
        g = int(rng.choice([14, 22, 30, 44]))
        if w > h:
            c = int(x0 + w * (0.34 + 0.32 * rng.random()))
            split(x0, y0, c - g // 2, y1, depth + 1)
            split(c + g - g // 2, y0, x1, y1, depth + 1)
            bus(c - g // 2, y0, c + g - g // 2, y1, True)
        else:
            c = int(y0 + h * (0.34 + 0.32 * rng.random()))
            split(x0, y0, x1, c - g // 2, depth + 1)
            split(x0, c + g - g // 2, x1, y1, depth + 1)
            bus(x0, c - g // 2, x1, c + g - g // 2, False)

    m = 16
    mid = N // 2
    # Cross streets cut the two halves into bands so the eye gets depth cues.
    cuts = [m, 300, 700, 1180, 1700, 2300, N - m]
    for a, b in zip(cuts[:-1], cuts[1:]):
        split(m, a + 14, mid - AVENUE, b - 14)
        split(mid + AVENUE, a + 14, N - m, b - 14)
        bus(m, b - 14, N - m, b + 14, False) if b < N - m else None
    bus(mid - AVENUE + 8, 0, mid + AVENUE - 8, N, True)
    # Vias where the avenue meets the cross streets.
    for b in cuts[1:-1]:
        for x in range(mid - AVENUE + 14, mid + AVENUE - 14, 14):
            if rng.random() < 0.5:
                alb[b - 3:b + 3, x - 3:x + 3] = 0.85
                Hm[b - 3:b + 3, x - 3:x + 3] = 0.05
    np.clip(Hm, 0, 1.35, out=Hm)
    return Hm, alb, emi, warm, lines


def shadow_map(Hm):
    """1 where the surface sees the light, 0 where a taller neighbour blocks it."""
    lit = np.ones_like(Hm)
    lxy = LIGHT[:2] / np.linalg.norm(LIGHT[:2])
    slope = LIGHT[2] / np.linalg.norm(LIGHT[:2]) / S   # height gained per px travelled
    steps = int(Hm.max() / slope / 2) + 1
    for i in range(1, steps):
        d = i * 2.0
        sx, sy = int(round(lxy[0] * d)), int(round(lxy[1] * d))
        other = np.roll(Hm, (-sy, -sx), axis=(0, 1))
        lit[other > Hm + slope * d + 0.01] = 0.0
    return ndi.gaussian_filter(lit, 1.2, mode="wrap")


def mips(a, levels=7):
    out = [a]
    for _ in range(levels - 1):
        a = a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean((1, 3))
        out.append(a)
    return out


# ── Camera ────────────────────────────────────────────────────────────────────
def project(p):
    """World point(s) (…,3) → (ndc_x, ndc_y, depth)."""
    v = np.asarray(p, float) - CAM
    cp, sp = np.cos(PITCH), np.sin(PITCH)
    zc = v[..., 1] * cp - v[..., 2] * sp
    yc = v[..., 1] * sp + v[..., 2] * cp
    return FOCAL * v[..., 0] / zc, FOCAL * yc / zc * ASPECT, zc


G = {}


def _rows(args):
    """Ray-march a band of image rows. Returns colour, emissive and depth."""
    r0, r1, w, h, name = args
    pal = PALETTES[name]
    Hm, lit_m, alb_m, emi_m, warm_m, rim_m, ao_m = (G[k] for k in ("H", "lit", "alb", "emi", "warm", "rim", "ao"))
    c3 = lambda k: np.array(pal[k], np.float32)
    cp, sp = np.cos(PITCH), np.sin(PITCH)
    nx = ((np.arange(w) + 0.5) / w * 2 - 1)[None, :].repeat(r1 - r0, 0)
    ny = (1 - (np.arange(r0, r1) + 0.5) / h * 2)[:, None].repeat(w, 1)
    dx, dy, dz = nx, cp * FOCAL + sp * ny / ASPECT, -sp * FOCAL + cp * ny / ASPECT
    norm = np.sqrt(dx * dx + dy * dy + dz * dz)
    col = np.zeros((r1 - r0, w, 3), np.float32)
    em = np.zeros((r1 - r0, w, 2), np.float32)
    depth = np.full((r1 - r0, w), 1e9, np.float32)

    # Sky.
    elev = dz / norm
    sky = elev >= -1e-4
    e = np.clip(elev, 0, 1)
    t = np.exp(-e * 5.5)[..., None]
    skyc = c3("sky_top") * (1 - t) + c3("sky_hor") * t
    # The haze at the horizon is one colour, shared by the sky above and the fog below, so the two meet without an edge.
    side = np.exp(-((nx - 0.18) / 0.95) ** 2)
    haze = (pal["haze"] * (0.55 + 0.45 * side))[..., None]
    skyc += (c3("glow") - c3("sky_hor")) * haze * (0.7 * np.exp(-e * 9) + 0.3 * np.exp(-e * 34))[..., None]
    col[sky] = skyc[sky]

    g = ~sky
    if g.any():
        dxg, dyg, dzg, ng = dx[g], dy[g], dz[g], norm[g]
        hmax = float(Hm.max()) + 0.01
        t0 = (CAM[2] - hmax) / -dzg
        t1 = CAM[2] / -dzg
        K = 260
        thit = t1.copy()
        tprev = t1.copy()
        done = np.zeros(t0.shape, bool)

        def height(tt, sel=slice(None)):
            x = CAM[0] + dxg[sel] * tt
            y = CAM[1] + dyg[sel] * tt
            ix = np.floor((x + WX) * S).astype(np.int64) % N
            iy = np.floor(y * S).astype(np.int64) % N
            return Hm[iy, ix], ix, iy

        active = np.flatnonzero(t0 * ng < 200)   # past this the fog has won
        last = t0[active].copy()
        for k in range(K + 1):
            if active.size == 0:
                break
            tt = t0[active] + (t1[active] - t0[active]) * (k / K)
            hh, _, _ = height(tt, active)
            z = CAM[2] + dzg[active] * tt
            hit = z <= hh + 1e-4
            idx = active[hit]
            thit[idx] = tt[hit]
            tprev[idx] = last[hit]
            done[idx] = True
            active = active[~hit]
            last = tt[~hit]
        lo, hi = tprev.copy(), thit.copy()
        for _ in range(7):
            midt = (lo + hi) / 2
            hh, _, _ = height(midt)
            inside = CAM[2] + dzg * midt <= hh + 1e-4
            hi = np.where(inside, midt, hi)
            lo = np.where(inside, lo, midt)
        th = hi
        hh, ix, iy = height(th)
        hb, ixb, iyb = height(lo - 0.004)
        wall = done & (hh - hb > 0.015) & (CAM[2] + dzg * th < hh - 0.006)
        # Which face: the one whose axis crossing raised the terrain.
        x_face = Hm[iyb, ix] - hb > 0.015
        dist = th * ng

        # Mip level from the pixel footprint on the ground.
        fp = dist * (2 / (w * FOCAL)) * S / np.sqrt(np.clip(-dzg / ng, 0.02, 1))
        lvl = np.clip(np.floor(np.log2(np.maximum(fp, 1e-6)) + 0.3), 0, len(alb_m) - 1).astype(np.int64)
        a = np.zeros(th.shape, np.float32); li = a.copy(); e_ = a.copy(); wm = a.copy(); rm = a.copy(); ao = a.copy()
        for L in range(len(alb_m)):
            s = lvl == L
            if not s.any():
                continue
            jx, jy = ix[s] >> L, iy[s] >> L
            a[s] = alb_m[L][jy, jx]; li[s] = lit_m[L][jy, jx]; e_[s] = emi_m[L][jy, jx]
            wm[s] = warm_m[L][jy, jx]; rm[s] = rim_m[L][jy, jx]; ao[s] = ao_m[L][jy, jx]

        zhit = CAM[2] + dzg * th
        ground, metal = c3("ground"), c3("metal")
        base = ground[None] * (1 - a[:, None]) + metal[None] * a[:, None]
        base = base * (1 - wm[:, None] * 0.6) + c3("warm")[None] * wm[:, None] * 0.6
        shade = pal["amb"] * (0.55 + 0.45 * ao) + pal["dif"] * LIGHT[2] * 1.6 * li
        top = base * shade[:, None]
        # Edges catch the light; grazing angles pick up the horizon.
        top += (c3("wall_lit") - top) * (rm * 0.9 * (0.35 + 0.65 * li))[:, None] * (1 if pal["emit_gain"] > 0 else 0.5)
        fres = (1 - np.clip(-dzg / ng, 0, 1)) ** 4
        top += (c3("glow") - top) * (pal["sheen"] * fres * (0.25 + 0.75 * a))[:, None]

        # Walls: strata like a metal stack, lit only from the light's side.
        strata = 0.82 + 0.18 * ((zhit / 0.055).astype(np.int64) % 2)
        facing = np.where(x_face, np.where(dxg > 0, 0.0, LIGHT[0] * 1.5), 0.0)
        grad = 0.45 + 0.55 * np.clip(zhit / np.maximum(hh, 0.05), 0, 1)
        wl = (c3("wall")[None] + (c3("wall_lit") - c3("wall"))[None] * (facing * 0.8)[:, None]) * (strata * grad)[:, None]
        if pal["emit_gain"] < 0:   # paper model: walls keep their tone, just shade
            wl = c3("wall")[None] * (0.93 + 0.07 * strata)[:, None] * (0.86 + 0.14 * grad)[:, None]
            wl = wl + (c3("wall_lit") - c3("wall"))[None] * (facing * 0.6)[:, None]
            wl = np.where(x_face[:, None], wl, wl * 0.93)

        c = np.where(wall[:, None], wl, top)
        eg = np.where(wall, 0.0, e_)
        fog = 1 - np.exp(-(dist / pal["fog_len"]) ** 1.25)
        fog = np.where(done | (t1 * ng < 200), fog, 1.0)
        hz = c3("sky_hor")[None] + (c3("glow") - c3("sky_hor"))[None] * haze[g]
        fogc = c3("fog")[None] + (hz - c3("fog")[None]) * np.clip(dist / 150, 0, 1)[:, None] ** 1.5
        c = c * (1 - fog[:, None]) + fogc * fog[:, None]
        col[g] = c
        em[g] = np.stack([eg * (1 - wm), eg * wm], -1) * ((1 - fog) ** 1.5)[:, None]
        depth[g] = dist
    return r0, col, em, depth


def render(name, W, H, ss=2):
    w, h = W * ss, H * ss
    bands = [(r, min(r + 50, h), w, h, name) for r in range(0, h, 50)]
    col = np.zeros((h, w, 3), np.float32); em = np.zeros((h, w, 2), np.float32); depth = np.zeros((h, w), np.float32)
    with Pool(16) as pool:
        for r0, c, e, d in pool.imap_unordered(_rows, bands):
            col[r0:r0 + c.shape[0]] = c; em[r0:r0 + c.shape[0]] = e; depth[r0:r0 + c.shape[0]] = d
    pal = PALETTES[name]
    rng = np.random.default_rng(5)

    # Light on the traces, with a little bloom in the night version.
    emit = np.array(pal["emit"], np.float32)
    emw, em = em[..., 1], em[..., 0]
    if pal["emit_gain"] > 0:
        k = w / 1200
        bloom = ndi.gaussian_filter(em, 2.5 * k) * 0.55 + ndi.gaussian_filter(em, 11 * k) * 0.5
        col += emit[None, None] * ((em * 0.85 + bloom) * pal["emit_gain"])[..., None]
        bw = emw * 0.9 + ndi.gaussian_filter(emw, 2.5 * k) * 0.8 + ndi.gaussian_filter(emw, 9 * k) * 0.6
        col += np.array(pal["warm"], np.float32)[None, None] * bw[..., None]
    else:
        k = np.clip((em + emw) * -pal["emit_gain"] * 1.4, 0, 1)[..., None]
        col = col * (1 - k) + emit[None, None] * k

    # Stars: sparse, thinning toward the horizon and toward the top-right.
    if pal["stars"] > 0:
        hy = int(h * (1 - HORIZON) / 2)
        n = 230
        k = w / 1200
        sx, sy = rng.integers(0, w, n), (rng.random(n) ** 1.3 * hy * 0.94).astype(int)
        b = rng.random(n) ** 4 * 0.8 + 0.05
        layer = np.zeros((h, w), np.float32)
        layer[sy, sx] = b
        big = b > 0.45
        for ox, oy in ((1, 0), (0, 1), (1, 1)):
            layer[np.clip(sy + oy, 0, h - 1), np.clip(sx + ox, 0, w - 1)] = np.maximum(layer[np.clip(sy + oy, 0, h - 1), np.clip(sx + ox, 0, w - 1)], b)
        layer = ndi.gaussian_filter(layer, 0.55 * k) * (2.2 * k * k) + ndi.gaussian_filter(layer, 2.6 * k) * (1.4 * k * k)
        yy = np.arange(h)[:, None] / hy
        layer *= np.clip(1.05 - yy, 0, 1) ** 0.6
        col += np.array([0.82, 0.88, 1.0], np.float32)[None, None] * layer[..., None] * pal["stars"]

    col = col.reshape(H, ss, W, ss, 3).mean((1, 3))
    depth = depth.reshape(H, ss, W, ss).min((1, 3))
    if pal["emit_gain"] > 0:
        yy, xx = np.mgrid[0:H, 0:W]
        v = 1 - 0.30 * (((xx / W - 0.5) * 1.5) ** 2 + ((yy / H - 0.55) * 1.2) ** 2)
        col *= np.clip(v, 0.55, 1)[..., None]
    col = np.clip(col, 0, 1) ** (1 / 2.2) if False else np.clip(col, 0, 1)
    # A whisper of dither so the gradients do not band after compression.
    col += (rng.random(col.shape[:2])[..., None] - 0.5) * (1.2 / 255)
    return (np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8), depth


def visible_paths(lines, depth, W, H):
    """Bus lines the camera can actually see, as world-space segments."""
    out = []
    for x0, y0, x1, y1 in lines:
        best = None
        pts = np.linspace(0, 1, 60)
        P = np.stack([(x0 + (x1 - x0) * pts) / S - WX, (y0 + (y1 - y0) * pts) / S, np.full(pts.shape, 0.03)], -1)
        u, v, zc = project(P)
        d = np.linalg.norm(P - CAM, axis=-1)
        px = ((u + 1) / 2 * W).astype(int); py = ((1 - v) / 2 * H).astype(int)
        ok = (zc > 0.3) & (px >= 0) & (px < W) & (py >= 0) & (py < H) & (d < 34)
        ok[ok] &= np.abs(depth[py[ok], px[ok]] - d[ok]) < 0.05 * d[ok] + 0.08
        run = []
        for i, o in enumerate(ok):   # longest visible run
            if o:
                run.append(i)
            if (not o or i == len(ok) - 1) and run:
                if best is None or len(run) > len(best):
                    best = run
                run = []
        if best and len(best) >= 8:
            a, b = P[best[0]], P[best[-1]]
            if np.linalg.norm(a - b) > 1.5:
                out.append([round(float(a[0]), 2), round(float(a[1]), 2), round(float(b[0]), 2), round(float(b[1]), 2)])
    rng = np.random.default_rng(3)
    rng.shuffle(out)
    return out[:46]


def main():
    preview = "--preview" in sys.argv
    W, H = (1200, 675) if preview else (2400, 1350)
    Hm, alb, emi, warm, lines = build_layout()
    lit = shadow_map(Hm)
    # Rim: the top edge of anything raised; AO: darkness gathered at the foot of walls.
    raised = ndi.grey_erosion(Hm, size=5, mode="wrap")
    rim = np.clip((Hm - raised) / 0.12, 0, 1) * (Hm > 0.1)
    ao = 1 - np.clip(ndi.gaussian_filter(np.clip(Hm, 0, 0.6), 10, mode="wrap") - Hm, 0, 0.5) * 1.6
    G.update(H=Hm, lit=mips(lit), alb=mips(alb), emi=mips(emi), warm=mips(warm), rim=mips(rim.astype(np.float32)), ao=mips(ao.astype(np.float32)))
    OUT.mkdir(parents=True, exist_ok=True)
    for name in PALETTES:
        img, depth = render(name, W, H, ss=1 if preview else 2)
        im = Image.fromarray(img)
        if preview:
            im.save(f"/tmp/hero-{name}.png" if len(sys.argv) < 3 else f"{sys.argv[2]}/hero-{name}.png")
            continue
        im.save(OUT / f"hero-die-{name}.webp", quality=72, method=6)
        im.resize((1280, 720), Image.LANCZOS).save(OUT / f"hero-die-{name}-sm.webp", quality=70, method=6)
        if name == "dark":
            paths = visible_paths(lines, depth, W, H)
            cam = dict(c=[float(x) for x in CAM], f=FOCAL, a=ASPECT, p=round(float(PITCH), 5))
            (ROOT / "templates" / "hero_paths.json").write_text(json.dumps(dict(cam=cam, paths=paths), separators=(",", ":")))
            print(len(paths), "pulse paths")
    for f in sorted(OUT.glob("hero-die-*.webp")):
        print(f.name, f.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
