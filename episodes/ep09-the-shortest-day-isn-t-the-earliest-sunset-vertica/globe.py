"""Ep 9 helpers: sun position (NOAA low-precision formulas), NYC sunrise/sunset table, and an orthographic
globe render with a real day/night line from NASA public-domain flat maps (Blue Marble day + Black Marble night).

Kept in the episode root (not work/) so it survives cleanup. Run from the repo root via make_scenes.py.
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from PIL import Image

NYC = (40.7128, -74.0060)
LONDON = (51.5074, -0.1278)


def sun_pos(dt: datetime):
    """(declination deg, subsolar longitude deg) for a UTC datetime."""
    n = (dt - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400.0
    L = math.radians((280.460 + 0.9856474 * n) % 360)
    g = math.radians((357.528 + 0.9856003 * n) % 360)
    lam = L + math.radians(1.915) * math.sin(g) + math.radians(0.020) * math.sin(2 * g)
    eps = math.radians(23.439 - 0.0000004 * n)
    ra = math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))
    dec = math.asin(math.sin(eps) * math.sin(lam))
    gmst = (18.697374558 + 24.06570982441908 * n) % 24
    lon = (math.degrees(ra) / 15 - gmst) * 15
    lon = (lon + 180) % 360 - 180
    return math.degrees(dec), lon


def elevation(lat, lon, dt):
    dec, slon = sun_pos(dt)
    la, de = math.radians(lat), math.radians(dec)
    return math.degrees(math.asin(math.sin(la) * math.sin(de) + math.cos(la) * math.cos(de) *
                                  math.cos(math.radians(lon - slon))))


def rise_set(lat, lon, day: datetime, utc_offset=-5):
    """Local sunrise / sunset (hours, e.g. 7.13 / 16.47) for a local calendar day; elevation -0.833 deg."""
    out = []
    t0 = datetime(day.year, day.month, day.day, tzinfo=timezone.utc) - timedelta(hours=utc_offset)
    prev = elevation(lat, lon, t0)
    for m in range(1, 24 * 60 + 1, 1):
        t = t0 + timedelta(minutes=m)
        e = elevation(lat, lon, t)
        if (prev < -0.833 <= e) or (prev >= -0.833 > e):
            f = (-0.833 - prev) / (e - prev)
            out.append((m - 1 + f) / 60.0)
        prev = e
    return out[0], out[1]


def hm(h):
    m = round(h * 60)
    return f"{m // 60 % 12 or 12}:{m % 60:02d}"


# ---------- globe
def _sample(img: np.ndarray, lat, lon):
    """Bilinear sample of an equirectangular map (H x W x 3 float) at lat/lon arrays (deg)."""
    Hm, Wm = img.shape[:2]
    x = (lon + 180.0) / 360.0 * Wm - 0.5
    y = (90.0 - lat) / 180.0 * Hm - 0.5
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int)
    fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    x0 %= Wm; x1 = (x0 + 1) % Wm
    y0 = np.clip(y0, 0, Hm - 1); y1 = np.clip(y0 + 1, 0, Hm - 1)
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x1] * fx * (1 - fy) +
            img[y1, x0] * (1 - fx) * fy + img[y1, x1] * fx * fy)


def project(lat0, lon0, cx, cy, R, lat, lon):
    """Orthographic: lat/lon -> frame px (x, y) and visible flag."""
    p0, l0, p, l = map(math.radians, (lat0, lon0, lat, lon))
    x = R * math.cos(p) * math.sin(l - l0)
    y = R * (math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l - l0))
    vis = math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l - l0) > 0
    return cx + x, cy - y, vis


def render_globe(day_map: Path, night_map: Path, out: Path, when: datetime, lat0, lon0, cx, cy, R,
                 size=(1080, 1920), ss=1.5, seed=9):
    """Full 9:16 frame: space + stars + globe (day map, Black Marble lights on the night side, navy night tint,
    soft orange sunset glow along the day/night line, thin atmosphere rim). cx, cy, R in frame px."""
    W, H = int(size[0] * ss), int(size[1] * ss)
    cx, cy, R = cx * ss, cy * ss, R * ss
    day = np.asarray(Image.open(day_map).convert("RGB"), dtype=np.float32) / 255
    night = np.asarray(Image.open(night_map).convert("RGB"), dtype=np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X = (xx + 0.5 - cx) / R
    Y = -(yy + 0.5 - cy) / R
    rho = np.sqrt(X * X + Y * Y)
    inside = rho < 1.0
    rr = np.clip(rho, 1e-9, 1.0)
    c = np.arcsin(rr)
    p0, l0 = math.radians(lat0), math.radians(lon0)
    lat = np.degrees(np.arcsin(np.clip(np.cos(c) * math.sin(p0) + Y * np.sin(c) * math.cos(p0) / rr, -1, 1)))
    lon = np.degrees(l0 + np.arctan2(X * np.sin(c), rr * np.cos(c) * math.cos(p0) - Y * np.sin(c) * math.sin(p0)))
    lon = (lon + 180) % 360 - 180
    dec, slon = sun_pos(when)
    la, de = np.radians(lat), math.radians(dec)
    elev = np.degrees(np.arcsin(np.sin(la) * math.sin(de) + np.cos(la) * math.cos(de) * np.cos(np.radians(lon - slon))))
    d = _sample(day, lat, lon)
    n = _sample(night, lat, lon)
    navy = np.array([0.06, 0.10, 0.24], np.float32)
    nightc = navy * 0.9 + n * np.array([1.15, 1.0, 0.85], np.float32) * 1.25  # lift blacks to navy, warm lights
    wd = np.clip((elev + 5.0) / 7.0, 0, 1)
    wd = wd * wd * (3 - 2 * wd)
    shade = 0.62 + 0.38 * np.clip(np.sin(np.radians(np.maximum(elev, 0))) * 2.5, 0, 1)
    dayc = d * shade[..., None]
    col = dayc * wd[..., None] + nightc * (1 - wd[..., None])
    glow = np.exp(-((elev + 0.6) / 1.5) ** 2)[..., None]
    col = col + np.array([1.0, 0.45, 0.08], np.float32) * 0.34 * glow
    # limb darkening + atmosphere rim
    col *= (0.78 + 0.22 * np.sqrt(np.clip(1 - rho * rho, 0, 1)))[..., None]
    rim = np.exp(-((rho - 1.0) / 0.012) ** 2)[..., None] * np.array([0.45, 0.7, 1.0], np.float32)
    lit_rim = np.clip((elev + 8) / 12, 0.15, 1)[..., None]
    space = np.zeros((H, W, 3), np.float32) + np.array([0.02, 0.03, 0.07], np.float32)
    rng = np.random.default_rng(seed)
    for _ in range(int(W * H / 9000)):
        sx, sy = rng.integers(0, W), rng.integers(0, H)
        b = rng.uniform(0.35, 1.0)
        space[sy, sx] = b
        if b > 0.85 and 0 < sx < W - 1 and 0 < sy < H - 1:
            space[sy, sx - 1] = space[sy, sx + 1] = space[sy - 1, sx] = space[sy + 1, sx] = b * 0.45
    edge = np.clip((1.0 - rho) * R / 1.5, 0, 1)[..., None]  # 1.5 px anti-aliased edge
    img = space * (1 - edge) + col * edge + rim * lit_rim * 0.9
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out, quality=92)
    return out
