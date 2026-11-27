"""Nine bespoke vector editorial illustrations. Each draws into a pixel box (x, y, w, h)."""
from __future__ import annotations

import math

from theme import CRIMSON, GOLD, NAVY, TEAL, WHITE, font, mix, vertical_gradient


class Frame:
    """Maps normalized 0..1 coordinates into a scene's pixel rectangle."""

    def __init__(self, draw, x, y, w, h):
        self.d, self.x, self.y, self.w, self.h = draw, x, y, w, h

    def p(self, fx, fy):
        return int(round(self.x + fx * self.w)), int(round(self.y + fy * self.h))

    def pts(self, coords):
        return [self.p(fx, fy) for fx, fy in coords]

    def poly(self, coords, fill, outline=None, width=1):
        self.d.polygon(self.pts(coords), fill=fill, outline=outline, width=width)

    def rect(self, fx0, fy0, fx1, fy1, fill, outline=None, width=1):
        self.d.rectangle([self.p(fx0, fy0), self.p(fx1, fy1)], fill=fill, outline=outline, width=width)

    def ell(self, fx, fy, rx, ry, fill=None, outline=None, width=1):
        x0, y0 = self.p(fx - rx, fy - ry)
        x1, y1 = self.p(fx + rx, fy + ry)
        self.d.ellipse([x0, y0, x1, y1], fill=fill, outline=outline, width=width)

    def line(self, coords, fill, width):
        self.d.line(self.pts(coords), fill=fill, width=max(1, int(width)), joint="curve")

    def sky(self, top, bottom, fy0=0.0, fy1=1.0):
        x0, y0 = self.p(0, fy0)
        x1, y1 = self.p(1, fy1)
        vertical_gradient(self.d, (x0, y0, x1, y1), top, bottom)

    def text(self, fx, fy, txt, size, fill, name="bahn", anchor="mm"):
        self.d.text(self.p(fx, fy), txt, font=font(name, size), fill=fill, anchor=anchor)

    def lw(self, frac):
        return max(1, int(round(self.h * frac)))


def _arc_pts(cx, cy, rx, ry, a0, a1, steps=28):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / steps)),
             cy - ry * math.sin(math.radians(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)]


def _flame(f, cx, base, hw, ht, color, lean=0.0):
    prof = [(t / 12, hw * (1 - t / 12) ** 0.8 * (1 + 0.45 * math.sin(math.pi * t / 12)), lean * (t / 12) ** 2) for t in range(13)]
    f.poly([(cx + o - wd, base - ht * t) for t, wd, o in prof] + [(cx + o + wd, base - ht * t) for t, wd, o in reversed(prof)], color)


def _star(f, cx, cy, r, fill):
    k = f.h / f.w
    f.poly([(cx + r * (1 if i % 2 == 0 else 0.42) * k * math.sin(math.pi * i / 5),
             cy - r * (1 if i % 2 == 0 else 0.42) * math.cos(math.pi * i / 5)) for i in range(10)], fill)


def _rbox(f, cx, cy, u0, u1, th, ang, fill):
    ox, oy = f.p(cx, cy)
    c, s = math.cos(math.radians(ang)) * f.h, math.sin(math.radians(ang)) * f.h
    f.d.polygon([(ox + u * c - v * s, oy + u * s + v * c) for u, v in ((u0, -th / 2), (u1, -th / 2), (u1, th / 2), (u0, th / 2))], fill=fill)


def draw_scene_1(draw, x, y, w, h):
    f = Frame(draw, x, y, w, h)
    f.sky((54, 40, 46), (150, 84, 52), 0, 0.62)
    f.sky((18, 38, 58), (10, 24, 40), 0.62, 1)
    for i, cx in enumerate((0.44, 0.52, 0.38, 0.58, 0.49)):
        f.ell(cx + 0.02 * i, 0.3 - 0.06 * i, 0.09 + 0.012 * i, 0.15 - 0.01 * i, fill=mix((70, 70, 76), (150, 146, 140), i / 4))
    f.poly([(0.06, 0.9), *_arc_pts(0.06, 0.9, 0.2, 0.36, 25, 70)], (22, 62, 50))
    for r in (0.1, 0.2, 0.3):
        f.line(_arc_pts(0.06, 0.9, r * 0.6, r * 1.15, 5, 85), (60, 150, 110), f.lw(0.006))
    f.line([(0.06, 0.9), _arc_pts(0.06, 0.9, 0.2, 0.36, 70, 70, 1)[0]], (120, 230, 170), f.lw(0.01))
    for i in range(3):
        f.line(_arc_pts(0.95 + 0.02 * i, 0.79, 0.12 + 0.07 * i, 0.04 + 0.015 * i, 180, 250), (200, 220, 230), f.lw(0.008))
    f.poly([(0.14, 0.6), (0.82, 0.6), (0.95, 0.62), (0.84, 0.79), (0.2, 0.79)], (40, 30, 30))
    f.rect(0.15, 0.6, 0.9, 0.63, CRIMSON)
    f.rect(0.17, 0.43, 0.29, 0.6, (226, 220, 206))
    f.rect(0.2, 0.36, 0.26, 0.43, (210, 204, 190))
    f.rect(0.18, 0.46, 0.28, 0.49, (40, 60, 80))
    f.rect(0.22, 0.28, 0.25, 0.36, (30, 30, 34))
    f.line([(0.235, 0.28), (0.235, 0.18)], (30, 30, 34), f.lw(0.01))
    for cx, s, ln in ((0.42, 1.0, -0.02), (0.56, 0.85, 0.02), (0.68, 0.7, -0.01)):
        for col, k in ((CRIMSON, 1.0), ((240, 110, 30), 0.72), ((255, 222, 80), 0.42)):
            _flame(f, cx, 0.61, 0.06 * s * k, 0.34 * s * k, col, ln)
    my = 0.835
    f.line([(0.86, 0.79), (0.86, my)], (90, 90, 96), f.lw(0.006))
    for ang in range(0, 360, 45):
        rx, ry = math.cos(math.radians(ang)) * h / w, math.sin(math.radians(ang))
        f.line([(0.86, my), (0.86 + rx * 0.11, my + ry * 0.11)], (64, 64, 70), f.lw(0.016))
        f.ell(0.86 + rx * 0.11, my + ry * 0.11, 0.008, 0.016, fill=(200, 60, 50))
    f.ell(0.86, my, 0.075 * h / w, 0.075, fill=(30, 30, 36))
    f.ell(0.85, my - 0.02, 0.02 * h / w, 0.02, fill=(96, 96, 108))


def draw_scene_2(draw, x, y, w, h):
    f = Frame(draw, x, y, w, h)
    f.sky((18, 22, 38), (58, 66, 86))
    for row, (cy, col) in enumerate(((0.06, (30, 32, 44)), (0.14, (42, 46, 62)), (0.22, (56, 60, 78)))):
        for i in range(7):
            f.ell(0.08 + i * 0.15 + 0.05 * (row % 2), cy + 0.03 * math.sin(i * 2 + row), 0.11, 0.09 - 0.01 * row, fill=col)
    for i in range(14):
        f.line([(0.05 + i * 0.07, 0.28), (0.0 + i * 0.07, 0.62)], (96, 120, 156), f.lw(0.006))
    bolt = [(0.56, 0.2), (0.49, 0.36), (0.55, 0.38), (0.45, 0.58), (0.5, 0.6), (0.42, 0.76)]
    fork = [(0.55, 0.38), (0.63, 0.5), (0.61, 0.56)]
    for col, wd in (((72, 74, 80), 0.09), ((118, 116, 98), 0.05), ((238, 228, 160), 0.022), ((255, 252, 220), 0.009)):
        f.line(bolt, col, f.lw(wd))
        f.line(fork, col, f.lw(wd * 0.7))
    heights = [0.38, 0.55, 0.3, 0.62, 0.45, 0.7, 0.35, 0.5, 0.42]
    f.rect(0, 0.86, 1, 1, (20, 30, 46))
    for i, bh in enumerate(heights):
        f.rect(0.02 + i * 0.075, 0.86 - bh * 0.5, 0.09 + i * 0.075, 0.86, (12, 14, 22))
        f.rect(0.02 + i * 0.075, 0.87, 0.09 + i * 0.075, min(1, 0.87 + bh * 0.2), (26, 36, 54))
    for wx, wy in ((0.255, 0.7), (0.565, 0.62)):
        f.rect(wx, wy, wx + 0.022, wy + 0.035, (255, 196, 90))
        f.line([(wx + 0.011, 0.9), (wx + 0.011, 0.96)], (150, 112, 60), f.lw(0.012))
    for i in range(6):
        f.line([(0.05 + i * 0.16, 0.9 + 0.017 * (i % 3)), (0.12 + i * 0.16, 0.9 + 0.017 * (i % 3))], (70, 90, 118), f.lw(0.006))
    f.line([(0.455, 0.88), (0.44, 0.98)], (200, 190, 130), f.lw(0.008))
    f.line([(0.8, 0.86), (0.9, 0.3)], (92, 64, 40), f.lw(0.04))
    f.line([(0.82, 0.42), (0.98, 0.46)], (92, 64, 40), f.lw(0.03))
    f.line([(0.66, 0.36), (0.83, 0.42), (0.9, 0.6)], (14, 14, 18), f.lw(0.01))


def draw_scene_3(draw, x, y, w, h):
    f = Frame(draw, x, y, w, h)
    f.sky((24, 62, 168), (12, 40, 120))
    for i in range(12):
        a = math.radians(90 - i * 30)
        _star(f, 0.2 + 0.25 * math.cos(a) * h / w, 0.42 - 0.25 * math.sin(a), 0.045, (255, 204, 0))
    gilt = (232, 196, 96)
    f.rect(0.635, 0.27, 0.665, 0.84, gilt)
    f.poly([(0.56, 0.86), (0.74, 0.86), (0.7, 0.8), (0.6, 0.8)], gilt)
    beam = [(0.45, 0.36), (0.85, 0.2)]
    f.line(beam, gilt, f.lw(0.03))
    f.ell(0.65, 0.28, 0.015, 0.03, fill=(255, 230, 150))
    for (bx, by), label in zip(beam, ("\u20ac50B", "\u20ac")):
        f.line([(bx - 0.075, by + 0.24), (bx, by), (bx + 0.075, by + 0.24)], gilt, f.lw(0.008))
        f.poly([(bx - 0.085, by + 0.24), (bx + 0.085, by + 0.24), (bx + 0.06, by + 0.34), (bx - 0.06, by + 0.34)], gilt)
        f.text(bx, by + 0.29, label, 6.5, NAVY, "ui_bold")
    walnut, brass = (78, 44, 26), (214, 168, 70)
    _rbox(f, 0.84, 0.66, 0.06, 0.36, 0.045, 70, (110, 66, 38))
    _rbox(f, 0.84, 0.66, -0.17, 0.17, 0.13, -20, walnut)
    for u in (-0.17, 0.14):
        _rbox(f, 0.84, 0.66, u, u + 0.03, 0.145, -20, brass)
    _rbox(f, 0.84, 0.66, -0.03, 0.03, 0.135, -20, brass)
    f.rect(0.04, 0.86, 0.54, 0.96, CRIMSON)
    f.text(0.29, 0.91, "DEADLOCK", 7, WHITE, "ui_bold")


def draw_scene_4(draw, x, y, w, h):
    f = Frame(draw, x, y, w, h)
    f.sky((14, 20, 48), (88, 96, 140), 0, 0.8)
    for i, (bx, bh) in enumerate(((0.0, 0.2), (0.1, 0.28), (0.2, 0.16), (0.62, 0.24), (0.74, 0.3), (0.86, 0.2))):
        f.rect(bx, 0.76 - bh, bx + 0.09, 0.8, (36, 42, 66))
        f.rect(bx + 0.03, 0.66 - bh * 0.4, bx + 0.045, 0.68 - bh * 0.4, (150, 120, 70) if i % 3 == 0 else (52, 58, 84))
    steel = (22, 28, 44)
    f.line([(0.3, 0.84), (0.44, 0.12), (0.58, 0.84)], steel, f.lw(0.03))
    for fy in (0.32, 0.52, 0.7):
        span = (fy - 0.12) / 0.72 * 0.14
        f.line([(0.44 - span, fy), (0.44 + span, fy)], steel, f.lw(0.02))
        f.line([(0.44 - span, fy - 0.012), (0.44 + span, fy - 0.012)], (230, 236, 246), f.lw(0.008))
    f.line([(0.24, 0.24), (0.64, 0.24)], steel, f.lw(0.03))
    f.line([(0.24, 0.225), (0.64, 0.225)], (236, 240, 250), f.lw(0.01))
    f.line([(0.0, 0.34), (0.12, 0.31), (0.24, 0.25)], (30, 30, 40), f.lw(0.012))
    f.line([(0.64, 0.25), (0.7, 0.28), (0.74, 0.3)], (30, 30, 40), f.lw(0.012))
    f.line([(1.0, 0.3), (0.92, 0.38), (0.86, 0.48)], (30, 30, 40), f.lw(0.012))
    zap = 1.4
    base_arc = [(0.74, 0.3), (0.78, 0.36), (0.76, 0.39), (0.81, 0.42), (0.8, 0.45), (0.86, 0.48)]
    arc = [(0.8 + (ax - 0.8) * zap, 0.39 + (ay - 0.39) * zap) for ax, ay in base_arc]
    for col, wd in (((170, 40, 50), 0.06), ((236, 60, 60), 0.035), ((255, 220, 90), 0.018), (WHITE, 0.007)):
        f.line(arc, col, f.lw(wd * zap))
    for cx, cy in arc[::5]:
        f.ell(cx, cy, 0.02 * zap, 0.04 * zap, fill=(255, 244, 190))
        f.ell(cx, cy, 0.009 * zap, 0.018 * zap, fill=WHITE)
        for k, ang in enumerate(range(10, 360, 50)):
            dx, dy = math.cos(math.radians(ang)) * h / w, math.sin(math.radians(ang))
            ln = (0.06 + 0.03 * (k % 3)) * zap
            f.line([(cx + dx * 0.02, cy + dy * 0.02), (cx + dx * ln * 0.6 + dy * 0.01, cy + dy * ln * 0.6), (cx + dx * ln, cy + dy * ln)],
                   (WHITE, (255, 226, 100), (255, 90, 80))[k % 3], f.lw(0.007 * zap))
    for i in range(46):
        f.ell((i * 0.137) % 1, (i * 0.291) % 0.86, 0.004, 0.008, fill=(236, 240, 252))
    f.poly([(0, 0.8), (0.2, 0.75), (0.45, 0.8), (0.7, 0.74), (1, 0.79), (1, 1), (0, 1)], (226, 232, 244))
    f.poly([(0, 0.92), (0.3, 0.87), (0.6, 0.93), (1, 0.88), (1, 1), (0, 1)], (196, 206, 228))


def draw_scene_5(draw, x, y, w, h):
    f = Frame(draw, x, y, w, h)
    geo = lambda pts: [(0.02 + (lo - 22) / 30 * 0.82, 0.04 + (23 - la) / 21 * 0.96) for lo, la in pts]
    f.sky((156, 176, 172), (128, 152, 152))
    f.poly(geo([(22, 23), (35.6, 23), (36.9, 22), (37.2, 19.6), (38.5, 18), (39.5, 15.6), (41.2, 14.2), (42.7, 13), (43.3, 11.6),
                (44, 10.5), (47, 11.2), (51.2, 11.8), (51, 10.4), (49.5, 7), (48.5, 5), (46.3, 2.6), (46, 2), (22, 2)]),
           (232, 198, 136), outline=(120, 80, 44), width=f.lw(0.01))
    f.poly(geo([(38.6, 23), (39.2, 21.5), (40.5, 19.5), (41.5, 17.5), (42.6, 15.5), (43.3, 13), (43.5, 12.7), (45, 12.8),
                (48.5, 14), (52, 15.6), (52, 23)]), (240, 214, 162), outline=(120, 80, 44), width=f.lw(0.01))
    for border in ([(23.5, 9.5), (27, 9.6), (30, 10), (33, 10.3), (34.2, 10)], [(36.6, 14.3), (36.4, 12.6), (35, 11.2), (34.2, 10), (34, 8.5), (35, 5.5), (35, 2)],
                   [(43, 11.2), (44, 9), (48, 8), (45, 5), (42, 4), (41, 2)], [(36.6, 14.3), (39, 14.5), (41.6, 13.3), (42.6, 12.4)]):
        f.line(geo(border), (150, 104, 62), f.lw(0.007))
    for name, lo, la in (("SUDAN", 29, 17), ("S. SUDAN", 29.5, 6.5), ("ETHIOPIA", 39, 8.6), ("SOMALIA", 46.4, 6.6), ("YEMEN", 47, 17)):
        f.text(*geo([(lo, la)])[0], name, 4.2, (110, 70, 40), "narrow_bold")
    cx, cy = geo([(30.5, 13)])[0]
    for r, wd in ((0.05, 0.016), (0.1, 0.01), (0.15, 0.006)):
        f.ell(cx, cy, r * h / w, r, outline=CRIMSON, width=f.lw(wd))
    f.ell(cx, cy, 0.018 * h / w, 0.018, fill=CRIMSON)
    for lo, la in ((31, 7.5), (45, 4.5), (44.5, 15)):
        f.ell(*geo([(lo, la)])[0], 0.012 * h / w, 0.012, fill=CRIMSON)
    f.rect(0.03, 0.04, 0.36, 0.16, CRIMSON)
    f.text(0.195, 0.1, "16 HOTSPOTS", 6, WHITE, "ui_bold")
    f.rect(0.86, 0.1, 0.97, 0.8, (250, 240, 218), outline=(110, 48, 32), width=f.lw(0.008))
    f.text(0.915, 0.15, "IPC", 4.6, NAVY, "ui_bold")
    for i, c in enumerate(((44, 140, 72), (220, 180, 40), (230, 120, 30), CRIMSON, (110, 20, 24))):
        f.rect(0.875, 0.68 - i * 0.11, 0.955, 0.77 - i * 0.11, c)
        f.text(0.915, 0.725 - i * 0.11, str(i + 1), 4.4, WHITE, "ui_bold")


def draw_scene_6(draw, x, y, w, h):
    f = Frame(draw, x, y, w, h)
    k = h / w
    f.sky((16, 64, 70), (8, 36, 42), 0, 1)
    f.rect(0.5, 0, 1, 1, (14, 18, 26))
    f.rect(0.497, 0.0, 0.503, 1.0, (230, 236, 240))
    cloud = (204, 226, 232)
    for cx, cy, r in ((0.08, 0.3, 0.13), (0.15, 0.22, 0.17), (0.23, 0.3, 0.12)):
        f.ell(cx, cy, r * k * 1.6, r, fill=cloud)
    f.rect(0.04, 0.3, 0.27, 0.42, cloud)
    f.line([(0.16, 0.08), (0.18, 0.2), (0.14, 0.28), (0.18, 0.42)], CRIMSON, f.lw(0.02))
    f.rect(0.07, 0.48, 0.25, 0.96, (30, 40, 52), outline=(130, 190, 190), width=f.lw(0.01))
    for i in range(4):
        f.rect(0.085, 0.52 + i * 0.11, 0.235, 0.6 + i * 0.11, (44, 56, 70))
        f.ell(0.1, 0.56 + i * 0.11, 0.008, 0.016, fill=CRIMSON if i == 1 else (98, 230, 140))
    f.rect(0.27, 0.78, 0.47, 0.92, NAVY, outline=(130, 190, 190), width=f.lw(0.008))
    f.text(0.37, 0.85, "CLOUD ONE", 5, WHITE, "ui_bold")
    for side in (-1, 1):
        f.poly([(0.37 + side * 0.03, 0.3), (0.37 + side * 0.12, 0.22), (0.37 + side * 0.105, 0.3), (0.37 + side * 0.03, 0.4)], (206, 214, 226))
    f.poly([(0.33, 0.12), (0.41, 0.12), (0.41, 0.46), (0.37, 0.62), (0.33, 0.46)], (40, 70, 150), outline=WHITE, width=f.lw(0.01))
    _star(f, 0.37, 0.33, 0.1, WHITE)
    f.text(0.75, 0.13, "AI GPU", 8, WHITE, "ui_bold")
    f.rect(0.58, 0.26, 0.92, 0.9, (26, 30, 36), outline=(90, 220, 210), width=f.lw(0.01))
    for i in range(4):
        f.rect(0.6, 0.3 + i * 0.15, 0.9, 0.41 + i * 0.15, (16, 56, 44), outline=(80, 210, 120), width=f.lw(0.006))
        for j in range(7):
            f.rect(0.62 + j * 0.035, 0.33 + i * 0.15, 0.64 + j * 0.035, 0.38 + i * 0.15, (80, 230, 210) if j % 2 else (110, 220, 90))
    for col, th in ((WHITE, 0.32), (CRIMSON, 0.26)):
        _rbox(f, 0.75, 0.58, -0.33, 0.33, th, -10, col)
    ox, oy = f.p(0.75, 0.58)
    tag = __import__("PIL.Image", fromlist=["Image"]).new("RGBA", (int(f.h * 0.75), int(f.h * 0.3)), (0, 0, 0, 0))
    __import__("PIL.ImageDraw", fromlist=["ImageDraw"]).Draw(tag).text((tag.width // 2, tag.height // 2), "HALT", font=font("ui_bold", 10), fill=WHITE, anchor="mm")
    tag = tag.rotate(10, expand=True, resample=3)
    draw._image.paste(tag, (ox - tag.width // 2, oy - tag.height // 2), tag)


def draw_scene_7(draw, x, y, w, h):
    f = Frame(draw, x, y, w, h)
    f.sky((238, 232, 216), (220, 210, 188), 0, 1)
    for i, (o, c) in enumerate(((0.8, 0.72), (0.72, 0.6), (0.62, 0.66), (0.6, 0.48), (0.5, 0.38), (0.4, 0.28))):
        color = TEAL if c < o else CRIMSON
        f.line([(0.06 + i * 0.045, min(o, c) - 0.06), (0.06 + i * 0.045, max(o, c) + 0.06)], color, f.lw(0.01))
        f.rect(0.045 + i * 0.045, min(o, c), 0.075 + i * 0.045, max(o, c), color)
    f.rect(0.3, 0.2, 0.42, 0.36, TEAL)
    f.text(0.36, 0.28, "+2.2%", 6, WHITE, "ui_bold")
    f.rect(0.03, 0.05, 0.19, 0.19, CRIMSON)
    f.text(0.11, 0.12, "US 301", 5.4, WHITE, "ui_bold")
    stone = (236, 230, 214)
    f.poly([(0.44, 0.34), (0.58, 0.14), (0.72, 0.34)], stone, outline=NAVY, width=f.lw(0.012))
    f.text(0.58, 0.27, "BoE", 6.5, NAVY, "serif_bold")
    f.rect(0.45, 0.34, 0.71, 0.4, (214, 206, 188), outline=NAVY, width=f.lw(0.008))
    for i in range(5):
        f.rect(0.465 + i * 0.05, 0.42, 0.48 + i * 0.05, 0.8, stone, outline=NAVY, width=f.lw(0.006))
    f.rect(0.44, 0.8, 0.72, 0.86, (200, 194, 178), outline=NAVY, width=f.lw(0.008))
    f.rect(0.0, 0.88, 1.0, 1.0, (92, 92, 98))
    for i in range(6):
        f.rect(0.05 + i * 0.16, 0.935, 0.11 + i * 0.16, 0.945, (240, 230, 160))
    f.poly([(0.75, 0.9), (0.97, 0.9), (0.95, 0.82), (0.79, 0.82)], (190, 196, 206))
    fin = [(0.78, 0.82), (0.95, 0.82), (0.985, 0.06), (0.93, 0.06)]
    f.poly(fin, NAVY)
    f.poly([(0.84, 0.66), (0.89, 0.66), (0.96, 0.24), (0.935, 0.24)], CRIMSON)
    f.poly([(0.79, 0.82), (0.95, 0.82), (0.953, 0.76), (0.8, 0.76)], (60, 76, 110))
    f.poly([(0.725, 0.52), (0.738, 0.6), (0.732, 0.64), (0.718, 0.64), (0.712, 0.6)], (40, 40, 44))


def draw_scene_8(draw, x, y, w, h):
    f = Frame(draw, x, y, w, h)
    f.sky((18, 72, 52), (8, 44, 32), 0, 1)
    f.rect(0.5, 0, 1, 1, (232, 236, 244))
    for i in range(1, 5):
        f.line([(0.04, i * 0.19), (0.46, i * 0.19)], (34, 100, 72), f.lw(0.006))
    curve = [(0.06 + i * 0.038, 0.88 - 0.56 * (i / 10) ** 1.5 + 0.03 * math.sin(i * 1.7)) for i in range(11)]
    f.line(curve, (255, 206, 60), f.lw(0.03))
    ex, ey = curve[-1]
    f.poly([(ex - 0.02, ey - 0.02), (ex + 0.035, ey - 0.08), (ex + 0.02, ey + 0.02)], (255, 206, 60))
    f.rect(0.03, 0.05, 0.25, 0.3, (10, 40, 28), outline=GOLD, width=f.lw(0.014))
    f.text(0.14, 0.175, "5.50 / USD", 5.6, (255, 220, 120), "ui_bold")
    f.text(0.44, 0.9, "BRL", 6, (210, 240, 220), "ui_bold")
    cx, cy = 0.75, 0.84
    for rad, count in ((0.17, 7), (0.12, 5), (0.07, 3)):
        for k in range(count):
            ang = math.radians(180 - 180 * (k + 0.5) / count)
            sx, sy = cx + rad * math.cos(ang) * 1.3, cy - rad * 3.2 * math.sin(ang)
            color = GOLD if abs(math.cos(ang)) < 0.2 else CRIMSON if math.cos(ang) < 0 else (30, 70, 160)
            f.ell(sx, sy, 0.015, 0.034, fill=color)
    f.rect(0.57, 0.88, 0.93, 0.92, (100, 100, 112))
    f.text(0.75, 0.1, "NZ HUNG", 6.5, NAVY, "ui_bold")


def draw_scene_9(draw, x, y, w, h):
    f = Frame(draw, x, y, w, h)
    k = h / w
    f.sky((6, 10, 30), (16, 26, 62), 0, 1)
    for i in range(14):
        f.ell((i * 0.173) % 0.48, (i * 0.37) % 0.6, 0.003, 0.009, fill=(220, 230, 255))
    for r, col in ((0.95, (40, 120, 170)), (0.9, (30, 90, 170)), (0.86, (24, 70, 140))):
        f.ell(0.24, 1.62, r * k * 2.2, r, fill=col)
    f.line(_arc_pts(0.24, 1.62, 0.95 * k * 2.2, 0.95, 40, 140, 40), (150, 240, 240), f.lw(0.02))
    orbit = _arc_pts(0.24, 1.38, 0.3, 1.1, 40, 140, 40)
    f.line(orbit, (120, 200, 220), f.lw(0.006))
    for sx, sy in (orbit[6], orbit[20], orbit[34]):
        f.rect(sx - 0.045, sy - 0.03, sx - 0.016, sy + 0.03, (50, 110, 200), outline=(150, 230, 240))
        f.rect(sx + 0.016, sy - 0.03, sx + 0.045, sy + 0.03, (50, 110, 200), outline=(150, 230, 240))
        f.rect(sx - 0.016, sy - 0.06, sx + 0.016, sy + 0.06, (214, 222, 232), outline=(110, 230, 240))
    f.rect(0.5, 0, 1, 1, (232, 224, 204))
    sq = 0.17 * k * 1.25
    for r in range(4):
        for c in range(4):
            f.rect(0.54 + c * sq, 0.08 + r * 0.17, 0.54 + (c + 1) * sq, 0.25 + r * 0.17,
                   (60, 48, 40) if (r + c) % 2 else (244, 238, 222))
    f.rect(0.54, 0.08, 0.54 + 4 * sq, 0.76, None, outline=(40, 30, 24), width=f.lw(0.012))
    f.rect(0.53, 0.8, 0.55 + 4 * sq, 0.96, NAVY)
    f.text(0.54 + 2 * sq, 0.88, "1.5\u20131.5", 6, (255, 220, 120), "ui_bold")
    for i in range(3):
        f.poly([(0.82 + i * 0.04, 0.3), (0.835 + i * 0.04, 0.3), (0.835 + i * 0.04, 0.9), (0.82 + i * 0.04, 0.9)], (226, 170, 40), outline=(130, 80, 20))
    f.rect(0.815, 0.27, 0.9, 0.29, (200, 140, 30))
    f.ell(0.94, 0.62, 0.018, 0.055, fill=CRIMSON)
    f.line([(0.935, 0.58), (0.945, 0.66)], WHITE, f.lw(0.006))
    f.rect(0.78, 0.9, 0.98, 0.94, (60, 120, 60))


SCENES = [draw_scene_1, draw_scene_2, draw_scene_3, draw_scene_4, draw_scene_5,
          draw_scene_6, draw_scene_7, draw_scene_8, draw_scene_9]