"""Generate the decorative SVG graphics used across the site.

Pure standard library (no numpy) so it runs anywhere:

    python tools/build_graphics.py

Outputs go to assets/img/. Series in the thumbnails are simulated
(seeded) and purely illustrative; they are not research results.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)

GOLD = "#e0b07a"
GOLD_SOFT = "#f3d3a6"
BLUE = "#5f93c9"
BLUE_SOFT = "#9cc0e4"
GRID = "#7f98b5"


def write(name: str, svg: str) -> None:
    (OUT / name).write_text(svg.strip() + "\n", encoding="utf-8")
    print(f"wrote {OUT / name}")


def path(points, close=False) -> str:
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return d + (" Z" if close else "")


# ---------------------------------------------------------------------------
# Hero: wireframe surface of a Gaussian mixture with orbit rings
# ---------------------------------------------------------------------------
def surface(x: float, y: float) -> float:
    return (
        1.00 * math.exp(-((x - 0.15) ** 2 + (y + 0.05) ** 2) / 0.75)
        + 0.62 * math.exp(-((x + 1.35) ** 2 + (y - 0.75) ** 2) / 0.55)
        + 0.48 * math.exp(-((x - 1.25) ** 2 + (y - 1.15) ** 2) / 0.65)
        + 0.30 * math.exp(-((x + 0.6) ** 2 + (y + 1.5) ** 2) / 0.5)
    )


def project(x, y, z, cx=330, cy=345, s=82, h=245):
    sx = cx + (x - y) * math.cos(math.radians(28)) * s
    sy = cy + (x + y) * math.sin(math.radians(28)) * s * 0.62 - z * h
    return sx, sy


def hero() -> None:
    rng = random.Random(7)
    lim, n = 3.0, 44
    grid = [-lim + 2 * lim * i / (n - 1) for i in range(n)]
    lines = []
    for fixed_axis in (0, 1):
        for j, g in enumerate(grid):
            pts = []
            for t in grid:
                x, y = (g, t) if fixed_axis == 0 else (t, g)
                r = math.hypot(x, y)
                if r > lim:  # circular footprint
                    continue
                pts.append(project(x, y, surface(x, y)))
            if len(pts) < 2:
                continue
            depth = (j / (n - 1))
            op = 0.3 + 0.6 * depth if fixed_axis == 0 else 0.25 + 0.55 * depth
            lines.append(
                f'<path d="{path(pts)}" stroke="url(#meshGrad)" stroke-opacity="{op:.2f}" />'
            )

    rings = []
    for k, (rx, ry, op, dash) in enumerate(
        [(270, 70, 0.55, "2 6"), (305, 82, 0.35, "1 5"), (232, 58, 0.45, "0"), (340, 95, 0.22, "1 7")]
    ):
        rings.append(
            f'<ellipse cx="330" cy="375" rx="{rx}" ry="{ry}" fill="none" '
            f'stroke="{GOLD}" stroke-opacity="{op}" stroke-width="1.1" stroke-dasharray="{dash}" />'
        )

    stars = "".join(
        f'<circle cx="{rng.uniform(10, 650):.0f}" cy="{rng.uniform(10, 470):.0f}" '
        f'r="{rng.choice([0.7, 1, 1.4]):.1f}" fill="{GOLD_SOFT}" opacity="{rng.uniform(0.25, 0.8):.2f}"/>'
        for _ in range(55)
    )

    # small candlestick sphere (bottom right)
    candles = []
    price = 60.0
    for i in range(14):
        o = price
        c = o + rng.uniform(-6, 8)
        hi, lo = max(o, c) + rng.uniform(1, 4), min(o, c) - rng.uniform(1, 4)
        x = 548 + i * 6.5
        col = GOLD if c >= o else BLUE_SOFT
        candles.append(
            f'<line x1="{x}" x2="{x}" y1="{460 - hi:.1f}" y2="{460 - lo:.1f}" stroke="{col}" stroke-width="0.8"/>'
            f'<rect x="{x - 1.8}" y="{460 - max(o, c):.1f}" width="3.6" height="{max(abs(c - o), 1):.1f}" fill="{col}"/>'
        )
        price = c

    # dotted sphere (top right)
    dots = []
    for lat in range(-80, 81, 12):
        for lon in range(0, 360, 12):
            la, lo_ = math.radians(lat), math.radians(lon + 20)
            x, y, z = math.cos(la) * math.sin(lo_), math.sin(la), math.cos(la) * math.cos(lo_)
            if z < 0:
                continue
            dots.append(
                f'<circle cx="{95 + 34 * x:.1f}" cy="{70 - 34 * y:.1f}" r="1.1" fill="{GOLD_SOFT}" opacity="{0.2 + 0.7 * z:.2f}"/>'
            )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 660 500" role="img" aria-label="Wireframe surface of a probability density with orbit rings">
  <defs>
    <linearGradient id="meshGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{GOLD_SOFT}"/>
      <stop offset="1" stop-color="{GOLD}" stop-opacity="0.6"/>
    </linearGradient>
    <radialGradient id="glow" cx="50%" cy="55%" r="50%">
      <stop offset="0" stop-color="#2a4a72" stop-opacity="0.65"/>
      <stop offset="1" stop-color="#0a1626" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="orb" cx="35%" cy="30%" r="75%">
      <stop offset="0" stop-color="#f1cfa1"/>
      <stop offset="0.55" stop-color="#a7764a"/>
      <stop offset="1" stop-color="#2b2a33"/>
    </radialGradient>
    <radialGradient id="orbDark" cx="35%" cy="30%" r="75%">
      <stop offset="0" stop-color="#3a5c85"/>
      <stop offset="1" stop-color="#0d1b2e"/>
    </radialGradient>
    <clipPath id="orbClip"><circle cx="590" cy="430" r="62"/></clipPath>
  </defs>
  <circle cx="330" cy="250" r="250" fill="url(#glow)"/>
  {stars}
  <g fill="none" stroke-width="0.9" stroke-linejoin="round">{''.join(rings)}</g>
  <g fill="none" stroke-width="0.85" stroke-linejoin="round">{''.join(lines)}</g>
  <circle cx="95" cy="70" r="38" fill="url(#orbDark)" stroke="{GOLD}" stroke-opacity="0.35"/>
  {''.join(dots)}
  <circle cx="590" cy="430" r="62" fill="url(#orb)" opacity="0.92"/>
  <g clip-path="url(#orbClip)"><circle cx="590" cy="430" r="62" fill="#0d1b2e" opacity="0.35"/>{''.join(candles)}</g>
  <circle cx="590" cy="430" r="62" fill="none" stroke="{GOLD}" stroke-opacity="0.5"/>
</svg>"""
    write("hero-surface.svg", svg)


# ---------------------------------------------------------------------------
# Research thumbnails (360 x 150)
# ---------------------------------------------------------------------------
W, H, PAD = 360, 150, 14


def frame(inner: str, label: str) -> str:
    gl = "".join(
        f'<line x1="{PAD}" x2="{W - PAD}" y1="{y}" y2="{y}" stroke="{GRID}" stroke-opacity="0.16"/>'
        for y in (35, 70, 105, 136)
    )
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
  <defs>
    <linearGradient id="fillG" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{GOLD}" stop-opacity="0.32"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="fillB" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{BLUE}" stop-opacity="0.35"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  {gl}
  {inner}
</svg>"""


def scale(vals, lo, hi):
    mn, mx = min(vals), max(vals)
    return [hi - (v - mn) / (mx - mn) * (hi - lo) for v in vals]


def thumb_deposits() -> None:
    rng = random.Random(11)
    n = 150
    a, b = [0.0], [0.0]
    for i in range(1, n):
        shock = 6 if i == 118 else 0
        a.append(a[-1] + rng.gauss(0.05, 0.9) + shock - (5 if i == 121 else 0))
        b.append(b[-1] + rng.gauss(0.03, 0.6))
    xs = [PAD + i * (W - 2 * PAD) / (n - 1) for i in range(n)]
    ya, yb = scale(a, 22, 95), scale(b, 70, 128)
    pa, pb = list(zip(xs, ya)), list(zip(xs, yb))
    inner = (
        f'<path d="{path(pb + [(xs[-1], 136), (xs[0], 136)], True)}" fill="url(#fillB)"/>'
        f'<path d="{path(pb)}" fill="none" stroke="{BLUE}" stroke-width="1.3"/>'
        f'<path d="{path(pa + [(xs[-1], 136), (xs[0], 136)], True)}" fill="url(#fillG)"/>'
        f'<path d="{path(pa)}" fill="none" stroke="{GOLD}" stroke-width="1.5"/>'
    )
    write("thumb-deposits.svg", frame(inner, "Illustrative deposit series"))


def thumb_irf() -> None:
    n = 60
    xs = [PAD + i * (W - 2 * PAD) / (n - 1) for i in range(n)]
    mid = [1.6 * (t / 8) * math.exp(1 - t / 8) * 0.5 + 0.0 for t in range(n)]
    lo = [m - 0.12 - 0.012 * t for t, m in enumerate(mid)]
    hi = [m + 0.12 + 0.014 * t for t, m in enumerate(mid)]
    to_y = lambda v: 105 - v * 95
    band = list(zip(xs, map(to_y, hi))) + list(zip(xs[::-1], map(to_y, lo[::-1])))
    inner = (
        f'<line x1="{PAD}" x2="{W - PAD}" y1="105" y2="105" stroke="{GRID}" stroke-opacity="0.5" stroke-dasharray="3 3"/>'
        f'<path d="{path(band, True)}" fill="{BLUE}" fill-opacity="0.28"/>'
        f'<path d="{path(list(zip(xs, map(to_y, hi))))}" fill="none" stroke="{BLUE_SOFT}" stroke-width="1" stroke-dasharray="4 3"/>'
        f'<path d="{path(list(zip(xs, map(to_y, lo))))}" fill="none" stroke="{BLUE_SOFT}" stroke-width="1" stroke-dasharray="4 3"/>'
        f'<path d="{path(list(zip(xs, map(to_y, mid))))}" fill="none" stroke="{GOLD}" stroke-width="2"/>'
    )
    write("thumb-irf.svg", frame(inner, "Illustrative impulse response with credible band"))


def thumb_garch() -> None:
    rng = random.Random(3)
    n, w, al, be = 220, 0.05, 0.12, 0.85
    s2, e, vol = w / (1 - al - be), 0.0, []
    for i in range(n):
        s2 = w + al * e * e + be * s2 + (2.5 if i in (160, 60) else 0)
        e = math.sqrt(s2) * rng.gauss(0, 1)
        vol.append(math.sqrt(s2))
    xs = [PAD + i * (W - 2 * PAD) / (n - 1) for i in range(n)]
    ys = scale(vol, 18, 134)
    pts = list(zip(xs, ys))
    inner = (
        f'<path d="{path(pts + [(xs[-1], 136), (xs[0], 136)], True)}" fill="url(#fillB)"/>'
        f'<path d="{path(pts)}" fill="none" stroke="{BLUE_SOFT}" stroke-width="1"/>'
    )
    write("thumb-garch.svg", frame(inner, "Illustrative volatility clustering"))


# ---------------------------------------------------------------------------
# Research area headers (320 x 130)
# ---------------------------------------------------------------------------
AW, AH = 320, 130


def area_svg(inner: str, label: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {AW} {AH}" role="img" aria-label="{label}">'
        f'<defs><radialGradient id="ag" cx="50%" cy="70%" r="70%"><stop offset="0" stop-color="#23426a" stop-opacity="0.8"/>'
        f'<stop offset="1" stop-color="#0c1a2c" stop-opacity="0"/></radialGradient></defs>'
        f'<rect width="{AW}" height="{AH}" fill="url(#ag)"/>{inner}</svg>'
    )


def area_waves() -> None:
    out = []
    for k in range(9):
        pts = []
        for i in range(161):
            x = i / 160 * AW
            u = (x - 160) / 40
            y = 112 - 70 * (math.exp(-((u + 1.1) ** 2) / 0.5) + 0.85 * math.exp(-((u - 1.0) ** 2) / 0.45)) * (1 - k * 0.08) - k * 2
            pts.append((x, y))
        out.append(f'<path d="{path(pts)}" fill="none" stroke="{GOLD}" stroke-opacity="{0.85 - k * 0.08:.2f}" stroke-width="1"/>')
    for k in range(5):
        out.append(f'<ellipse cx="160" cy="116" rx="{60 + k * 26}" ry="{6 + k * 3}" fill="none" stroke="{BLUE_SOFT}" stroke-opacity="{0.35 - k * 0.05:.2f}"/>')
    write("area-macro.svg", area_svg("".join(out), "Layered density curves"))


def area_globe() -> None:
    rng = random.Random(5)
    out = []
    R, cx, cy = 92, 160, 120
    for lat in range(-84, 85, 6):
        for lon in range(0, 360, 6):
            la, lo = math.radians(lat), math.radians(lon)
            x, y, z = math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)
            if z < 0.05:
                continue
            bright = rng.random() < 0.12
            out.append(
                f'<circle cx="{cx + R * x:.1f}" cy="{cy - R * y:.1f}" r="{1.3 if bright else 0.8}" '
                f'fill="{GOLD_SOFT if bright else BLUE_SOFT}" opacity="{(1.0 if bright else 0.7) * z:.2f}"/>'
            )
    write("area-stability.svg", area_svg("".join(out), "Dotted globe"))


def area_equation() -> None:
    rng = random.Random(9)
    faint = "".join(
        f'<text x="{rng.uniform(0, 300):.0f}" y="{rng.uniform(15, 125):.0f}" font-size="{rng.choice([8, 9, 10])}" '
        f'fill="{BLUE_SOFT}" opacity="0.18" font-family="Georgia, serif" font-style="italic">{rng.choice(["σ²ₜ", "β", "∑", "Δy", "ε", "λ", "∂", "θ̂"])}</text>'
        for _ in range(30)
    )
    eq = (
        f'<text x="160" y="74" text-anchor="middle" font-family="Georgia, \'Times New Roman\', serif" font-style="italic" '
        f'font-size="24" fill="{GOLD_SOFT}">y<tspan font-size="14" dy="5">t</tspan><tspan dy="-5"> = α + β x</tspan>'
        f'<tspan font-size="14" dy="5">t</tspan><tspan dy="-5"> + ε</tspan><tspan font-size="14" dy="5">t</tspan></text>'
    )
    write("area-modeling.svg", area_svg(faint + eq, "Linear model equation"))


def area_stack() -> None:
    out = []

    def block(x, y, w, d, hgt, op):
        # isometric box: top, left, right faces
        c, s = 0.866, 0.5
        top = [(x, y), (x + w * c, y - w * s), (x + w * c + d * c, y - w * s + d * s), (x + d * c, y + d * s)]
        left = [(x, y), (x + d * c, y + d * s), (x + d * c, y + d * s + hgt), (x, y + hgt)]
        right = [(x + d * c, y + d * s), (x + w * c + d * c, y - w * s + d * s), (x + w * c + d * c, y - w * s + d * s + hgt), (x + d * c, y + d * s + hgt)]
        return (
            f'<path d="{path(left, True)}" fill="#18304f" opacity="{op}"/>'
            f'<path d="{path(right, True)}" fill="#223f63" opacity="{op}"/>'
            f'<path d="{path(top, True)}" fill="#2f5682" stroke="{GOLD}" stroke-opacity="0.7" stroke-width="0.8" opacity="{op}"/>'
        )

    for col, (bx, levels, op) in enumerate([(60, 3, 0.55), (205, 3, 0.55), (120, 6, 1.0)]):
        for lvl in range(levels):
            out.append(block(bx, 112 - lvl * 13, 44, 44, 10, op))
    write("area-engineering.svg", area_svg("".join(out), "Stacked compute blocks"))


# ---------------------------------------------------------------------------
# Footer mountains (1600 x 220)
# ---------------------------------------------------------------------------
def mountains() -> None:
    rng = random.Random(21)
    layers = []
    for k, (base, amp, col, op) in enumerate([(120, 55, "#1d3554", 0.55), (150, 45, "#162a44", 0.75), (180, 35, "#0f2036", 1.0)]):
        phase = [rng.uniform(0, 6.28) for _ in range(4)]
        pts = []
        for i in range(161):
            x = i * 10
            y = base - amp * (
                0.55 * math.sin(x / 210 + phase[0]) + 0.3 * math.sin(x / 95 + phase[1]) + 0.15 * math.sin(x / 40 + phase[2])
            )
            pts.append((x, y))
        layers.append(f'<path d="{path(pts + [(1600, 220), (0, 220)], True)}" fill="{col}" opacity="{op}"/>')
        if k == 0:
            layers.append(f'<path d="{path(pts)}" fill="none" stroke="{GOLD}" stroke-opacity="0.25"/>')
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 220" preserveAspectRatio="none" aria-hidden="true">'
        f'{"".join(layers)}</svg>'
    )
    write("footer-mountains.svg", svg)


if __name__ == "__main__":
    hero()
    thumb_deposits()
    thumb_irf()
    thumb_garch()
    area_waves()
    area_globe()
    area_equation()
    area_stack()
    mountains()
