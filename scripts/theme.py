"""Shared palette, fonts, texture and strict text helpers for the almanac renderer."""
from __future__ import annotations

import os
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = 2
W = H = 1024
SEED = 20261127

PARCHMENT = (0xF5, 0xEF, 0xE2)
CARD = (0xFA, 0xF6, 0xEC)
NAVY = (0x13, 0x22, 0x38)
OCEAN = (0x15, 0x29, 0x44)
CRIMSON = (0xB8, 0x29, 0x2F)
GOLD = (0xC5, 0x7B, 0x1C)
TEAL = (0x1E, 0x6B, 0x6B)
CHARCOAL = (0x1A, 0x1C, 0x20)
INK = (0x4A, 0x4D, 0x55)
HEAD_INK = (0x12, 0x14, 0x18)
BODY_INK = (0x20, 0x23, 0x2A)
LEDGER_INK = (0x1D, 0x20, 0x26)
RULE = (0xC8, 0xBC, 0xA4)
SAND = (0xE4, 0xD9, 0xC2)
WHITE = (0xFF, 0xFF, 0xFF)

FONT_DIR = r"C:\Windows\Fonts"
FONT_FILES = {
    "serif_bold": "georgiab.ttf",
    "serif": "georgia.ttf",
    "serif_italic": "georgiai.ttf",
    "bahn": "bahnschrift.ttf",
    "ui_bold": "segoeuib.ttf",
    "ui": "segoeui.ttf",
    "narrow_bold": "ARIALNB.TTF",
    "narrow": "ARIALN.TTF",
    "mono_bold": "consolab.ttf",
}

DOT = "\u00b7"
DASH = "\u2013"


def px(value: float) -> int:
    """Convert a 1x layout coordinate to supersampled pixels."""
    return int(round(value * S))


def box(x0: float, y0: float, x1: float, y1: float) -> tuple[int, int, int, int]:
    return px(x0), px(y0), px(x1), px(y1)


@lru_cache(maxsize=None)
def font(name: str, size: float) -> ImageFont.FreeTypeFont:
    """Load a Windows font at a 1x point size (scaled by S)."""
    path = os.path.join(FONT_DIR, FONT_FILES[name])
    if not os.path.exists(path):
        raise RuntimeError(f"missing font file: {path}")
    return ImageFont.truetype(path, max(1, int(round(size * S))))


def mix(a: tuple[int, ...], b: tuple[int, ...], t: float) -> tuple[int, int, int]:
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def paper_texture(width: int, height: int, base: tuple[int, int, int] = PARCHMENT,
                  amplitude: float = 3.0, seed: int = SEED) -> Image.Image:
    """Deterministic, low-frequency archival paper wash (compresses well as PNG)."""
    rng = np.random.default_rng(seed)
    coarse = rng.standard_normal((24, 24)).astype(np.float32)
    blotch = Image.fromarray(((coarse - coarse.min()) / np.ptp(coarse) * 255).astype(np.uint8))
    blotch = np.asarray(blotch.resize((width, height), Image.BICUBIC), dtype=np.float32) / 255.0 - 0.5
    fibers = rng.standard_normal((height // 64 + 1, 1)).astype(np.float32)
    fiber_img = Image.fromarray(((fibers - fibers.min()) / max(np.ptp(fibers), 1e-6) * 255).astype(np.uint8))
    fiber = np.asarray(fiber_img.resize((width, height), Image.BILINEAR), dtype=np.float32) / 255.0 - 0.5
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    cx, cy = width / 2.0, height / 2.0
    vignette = ((xx - cx) ** 2 / cx ** 2 + (yy - cy) ** 2 / cy ** 2) * 0.5
    shade = blotch * amplitude * 2.0 + fiber * amplitude - vignette * amplitude * 1.6
    shade = np.round(shade)
    out = np.empty((height, width, 3), dtype=np.float32)
    for channel, value in enumerate(base):
        tint = 1.0 if channel < 2 else 1.25
        out[..., channel] = value + shade * tint
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


def text_size(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    left, top, right, bottom = draw.textbbox((0, 0), text, font=fnt)
    return right - left, bottom - top


def line_height(fnt: ImageFont.FreeTypeFont, gap: float = 1.18) -> int:
    ascent, descent = fnt.getmetrics()
    return int(round((ascent + descent) * gap))


def wrap_strict(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont,
                max_w: int) -> list[str]:
    """Greedy word wrap; raises if any single word cannot fit the width."""
    lines: list[str] = []
    current = ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if text_size(draw, trial, fnt)[0] <= max_w:
            current = trial
            continue
        if not current:
            raise RuntimeError(f"word too wide for {max_w}px: {word!r}")
        lines.append(current)
        current = word
        if text_size(draw, current, fnt)[0] > max_w:
            raise RuntimeError(f"word too wide for {max_w}px: {word!r}")
    if current:
        lines.append(current)
    return lines


def draw_wrapped_strict(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str,
                        fnt: ImageFont.FreeTypeFont, fill, box_w: int, box_h: int,
                        gap: float = 1.15, max_lines: int | None = None) -> int:
    """Draw wrapped text inside a pixel box; raise RuntimeError on any overflow.

    Returns the pixel height consumed.
    """
    x, y = xy
    lines = wrap_strict(draw, text, fnt, box_w)
    if max_lines is not None and len(lines) > max_lines:
        raise RuntimeError(f"{len(lines)} lines > max {max_lines}: {text!r}")
    step = line_height(fnt, gap)
    for index, line in enumerate(lines):
        width = text_size(draw, line, fnt)[0]
        if width > box_w:
            raise RuntimeError(f"line width {width} > {box_w}: {line!r}")
        top = y + index * step
        bbox = draw.textbbox((x, top), line, font=fnt)
        if bbox[3] > y + box_h:
            raise RuntimeError(f"text overflows box height {box_h}: {text!r}")
        draw.text((x, top), line, font=fnt, fill=fill)
    return len(lines) * step


def draw_text_strict(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str,
                     fnt: ImageFont.FreeTypeFont, fill, max_w: int, anchor: str = "la") -> None:
    """Single-line text that must fit max_w pixels."""
    width = text_size(draw, text, fnt)[0]
    if width > max_w:
        raise RuntimeError(f"single line {width}px > {max_w}px: {text!r}")
    draw.text(xy, text, font=fnt, fill=fill, anchor=anchor)


def fit_font(draw: ImageDraw.ImageDraw, text: str, name: str, size: float, max_w: int,
             min_size: float = 6.0) -> ImageFont.FreeTypeFont:
    """Largest font (stepping 0.25pt) whose single line fits max_w; strict below min."""
    current = size
    while current >= min_size:
        fnt = font(name, current)
        if text_size(draw, text, fnt)[0] <= max_w:
            return fnt
        current -= 0.25
    raise RuntimeError(f"cannot fit {text!r} in {max_w}px at >= {min_size}pt")


def vertical_gradient(draw: ImageDraw.ImageDraw, rect, top, bottom) -> None:
    x0, y0, x1, y1 = rect
    span = max(1, y1 - y0)
    for row in range(y0, y1):
        draw.line([(x0, row), (x1 - 1, row)], fill=mix(top, bottom, (row - y0) / span))