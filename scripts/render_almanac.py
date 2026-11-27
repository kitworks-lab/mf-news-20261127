"""Render THE 24-HOUR WORLD ALMANAC: FRIDAY 27 NOVEMBER 2026 -> entry.png (1024x1024)."""
from __future__ import annotations

import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scenes import SCENES  # noqa: E402
from theme import (BODY_INK, CARD, CHARCOAL, CRIMSON, DASH, DOT, GOLD, HEAD_INK, LEDGER_INK, NAVY, RULE, S, TEAL, W, WHITE,  # noqa: E402
                   draw_text_strict, draw_wrapped_strict, fit_font, font, line_height, paper_texture, px,
                   wrap_strict)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_BYTES = 650 * 1024
X0, COL_W, GAP = 16, 320, 16

PANELS = [
    ("MIDDLE EAST " + DOT + " SECURITY", "Hormuz Tankers & Kuwait Strike",
     "Two oil tankers hit mines & burn north of Oman; Kuwait drone strike kills 2 Italian technicians."),
    ("NORTH AMERICA " + DOT + " WEATHER", "US Thanksgiving Storm Blackout",
     "Coastal storms & flooding lash US East Coast; hundreds of thousands lack power after ~1M outages."),
    ("EUROPE " + DOT + " DIPLOMACY", "EU Budget Deadlock & ECB Pick",
     f"Brussels summit stalls after 12h+ on 2028{DASH}34 budget & Ukraine loan; Hernandez de Cos for ECB."),
    ("UKRAINE " + DOT + " WAR", "Kyiv Braces for Winter Strikes",
     "Zelenskyy criticizes US-Russia diplomacy in BBC interview, warning of fresh attacks on power grid."),
    ("AFRICA " + DOT + " HUMANITARIAN", "UN Warns of 16 Hunger Hotspots",
     "FAO & WFP warn acute famine worsens in Sudan, S. Sudan, Somalia, N. Nigeria & Yemen amid El Nino."),
    ("TECH & CYBER " + DOT + " US/ASIA", "USAF Cloud Breach & Chip Curbs",
     "Hackers breach US Air Force Cloud One; Nvidia halts AI server shipments to MY, SG, TH & ID."),
    ("GLOBAL ECONOMY", "Asia Rebounds; BoE Warns on AI",
     "Kospi +2.2%, Nikkei +0.7% amid US tariff plans; BoE flags AI debt risk; Norse Atlantic bankrupt."),
    ("LATAM & OCEANIA", "Brazil Real Surges; NZ Deadlock",
     "Real rallies to 5.5/USD on Trabuco Finance pick; NZ count confirms hung parliament; Spain debate."),
    ("SPACE, UN & SPORT", "Orbital AI, UN Talks & Sport",
     f"FCC clears SpaceX orbital AI; UN AI-weapons talks fail; England wins Brisbane; Chess tied 1.5{DASH}1.5."),
]
WIRE = [
    ("MARITIME", "UNCTAD: Seaborne trade slows as Red Sea & Gulf detours hike costs."),
    ("GAZA", "UNICEF: Child malnutrition deepens as daily intake nears 1,000 kcal."),
    ("ISRAEL", "Gadi Eisenkot reaches preliminary coalition deal with left faction."),
    ("ASEAN+3", "Kyoto talks form digital-payments group; 11-nation power grid MoU."),
    ("JAPAN", "Chronic school absenteeism hits record 359,424 (13th yearly rise)."),
    ("C. AMERICA", "Costa Rica bars UN rapporteur Francesca Albanese, drawing criticism."),
    ("S. ASIA/PH", "South Asia marital-rape legal gap study; Duterte Hague ICC trial."),
    ("EUROPE", "UEFA condemns Marseille football violence; Serbia arrests TV boss."),
    ("SCIENCE", "Black Friday shifts multi-week online; UNESCO Science Engagement Day."),
]
ROWS = [(94, 194, 104), (480, 186, 98), (674, 186, 98)]


def fit_wrapped(draw, text, name, size, box_w, box_h, min_size=6.5, gap=1.12):
    """Largest font whose wrapped block fits the pixel box (checked before drawing)."""
    current = size
    while current >= min_size:
        fnt = font(name, current)
        lines = wrap_strict(draw, text, fnt, box_w)
        if len(lines) * line_height(fnt, gap) <= box_h:
            return fnt
        current -= 0.25
    raise RuntimeError(f"cannot fit wrapped text {text!r}")


def badge(draw, cx, cy, num, radius=8.0):
    fill, ring, ink = (CRIMSON, WHITE, WHITE) if num <= 9 else (GOLD, NAVY, NAVY)
    draw.ellipse([px(cx - radius), px(cy - radius), px(cx + radius), px(cy + radius)], fill=fill,
                 outline=ring, width=px(1.2))
    draw.text((px(cx), px(cy + 0.3)), str(num), font=font("bahn", radius * 1.15), fill=ink, anchor="mm")


def draw_panel(img, draw, index, x, y, h, illus_h):
    kicker, headline, deck = PANELS[index]
    draw.rectangle([px(x + 1.5), px(y + 1.5), px(x + COL_W + 1.5), px(y + h + 1.5)], fill=(214, 204, 184))
    draw.rectangle([px(x), px(y), px(x + COL_W), px(y + h)], fill=CARD, outline=RULE, width=px(1))
    ix, iy, iw = x + 6, y + 6, COL_W - 12
    tile = Image.new("RGB", (px(iw), px(illus_h)), NAVY)
    SCENES[index](ImageDraw.Draw(tile), 0, 0, tile.width, tile.height)
    img.paste(tile, (px(ix), px(iy)))
    draw.rectangle([px(ix), px(iy), px(ix + iw), px(iy + illus_h)], outline=CHARCOAL, width=px(1))
    badge(draw, ix + 13, iy + 13, index + 1, 9.0)
    ty = iy + illus_h + 6
    accent = (CRIMSON, TEAL, NAVY)[index % 3]
    draw.rectangle([px(x + 8), px(ty + 1), px(x + 11), px(ty + 9)], fill=accent)
    draw_text_strict(draw, (px(x + 15), px(ty)), kicker, font("narrow_bold", 8.5), accent, px(COL_W - 24))
    head_font = fit_font(draw, headline, "serif_bold", 15.0, px(COL_W - 16), 11)
    draw_text_strict(draw, (px(x + 8), px(ty + 11)), headline, head_font, HEAD_INK, px(COL_W - 16))
    deck_top = ty + 31
    box_w, box_h = px(COL_W - 16), px(y + h - 4 - deck_top)
    deck_font = fit_wrapped(draw, deck, "ui", 10.3, box_w, box_h)
    draw_wrapped_strict(draw, (px(x + 8), px(deck_top)), deck, deck_font, BODY_INK, box_w, box_h, gap=1.12)


def draw_masthead(draw):
    draw.rectangle([0, 0, px(W), px(86)], fill=NAVY)
    draw.rectangle([0, 0, px(W), px(3)], fill=CRIMSON)
    draw.rectangle([0, px(4), px(W), px(5)], fill=GOLD)
    draw.rectangle([0, px(80), px(W), px(81)], fill=GOLD)
    draw.rectangle([0, px(82), px(W), px(86)], fill=CRIMSON)
    kicker = "THE 24-HOUR WORLD ALMANAC"
    draw_text_strict(draw, (px(W / 2), px(17)), kicker, font("bahn", 10.5), GOLD, px(400), anchor="mm")
    for side in (-1, 1):
        x_in, x_out = W / 2 + side * 112, W / 2 + side * 300
        draw.line([(px(x_in), px(17)), (px(x_out), px(17))], fill=GOLD, width=px(0.8))
    title = "FRIDAY 27 NOVEMBER 2026"
    draw_text_strict(draw, (px(W / 2), px(45)), title, font("serif_bold", 37), WHITE, px(700), anchor="mm")
    sub = (f"THE WORLD IN ONE DAY {DOT} 18 VERIFIED DISPATCHES {DOT} 9 REGIONS {DOT} 6 BEATS "
           f"{DOT} 00:00{DASH}24:00 UTC")
    draw_text_strict(draw, (px(W / 2), px(71)), sub, font("narrow_bold", 9.5), (214, 222, 234), px(760), anchor="mm")
    side_font = font("narrow_bold", 8.5)
    draw_text_strict(draw, (px(18), px(40)), "DAY 331 OF 365", side_font, GOLD, px(110), anchor="lm")
    draw_text_strict(draw, (px(18), px(52)), "WORLD EDITION", side_font, (170, 182, 200), px(110), anchor="lm")
    draw_text_strict(draw, (px(W - 18), px(40)), "UTC VERIFIED", side_font, GOLD, px(110), anchor="rm")
    draw_text_strict(draw, (px(W - 18), px(52)), "DAILY DISPATCH", side_font, (170, 182, 200), px(110), anchor="rm")


def draw_ledger(draw, y0=868, y1=996):
    x0, x1 = X0, W - X0
    draw.rectangle([px(x0), px(y0), px(x1), px(y1)], fill=CARD, outline=NAVY, width=px(1.2))
    draw.rectangle([px(x0), px(y0), px(x1), px(y0 + 15)], fill=NAVY)
    head = f"GLOBAL WIRE LEDGER {DOT} DISPATCHES 10{DASH}18 {DOT} FRI 27 NOV 2026"
    draw_text_strict(draw, (px(x0 + 8), px(y0 + 7.5)), head, font("bahn", 8.5), GOLD, px(600), anchor="lm")
    cell_w, cell_h, top = (x1 - x0) / 3, (y1 - y0 - 15) / 3, y0 + 15
    for k, (label, text) in enumerate(WIRE):
        col, row = k % 3, k // 3
        cx, cy = x0 + col * cell_w, top + row * cell_h
        if col:
            draw.line([(px(cx), px(cy + 4)), (px(cx), px(cy + cell_h - 4))], fill=RULE, width=px(1))
        if row:
            draw.line([(px(cx + 6), px(cy)), (px(cx + cell_w - 6), px(cy))], fill=RULE, width=px(1))
        badge(draw, cx + 15, cy + cell_h / 2, k + 10, 8.5)
        tx, tw = cx + 29, cell_w - 36
        draw_text_strict(draw, (px(tx), px(cy + 3)), label, font("narrow_bold", 8.5), CRIMSON, px(tw))
        box_w, box_h = px(tw), px(cell_h - 15)
        body = fit_wrapped(draw, text, "ui", 9.0, box_w, box_h, min_size=7.0, gap=1.05)
        draw_wrapped_strict(draw, (px(tx), px(cy + 13)), text, body, LEDGER_INK, box_w, box_h, gap=1.05)


def draw_footer(draw):
    draw.rectangle([0, px(1000), px(W), px(1024)], fill=NAVY)
    draw.rectangle([0, px(1000), px(W), px(1001.5)], fill=GOLD)
    text = (f"DATE-VERIFIED: FRIDAY 27 NOVEMBER 2026 (UTC) {DOT} 18 DISPATCHES {DOT} 9 REGIONS {DOT} 6 BEATS "
            f"{DOT} SOURCES: BBC, REUTERS, AP, AL JAZEERA, FRANCE24, DW, UN, BOE")
    fnt = fit_font(draw, text, "narrow_bold", 9.5, px(W - 32), 7)
    draw_text_strict(draw, (px(W / 2), px(1012.5)), text, fnt, (226, 230, 238), px(W - 32), anchor="mm")


def render() -> Image.Image:
    img = paper_texture(px(W), px(W))
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    for row, (y, h, illus_h) in enumerate(ROWS):
        for col in range(3):
            draw_panel(img, draw, row * 3 + col, X0 + col * (COL_W + GAP), y, h, illus_h)
    from world_map import draw_map_band
    draw_map_band(img, draw, X0, 296, W - 2 * X0, 176)
    draw.rectangle([px(X0), px(296), px(W - X0), px(472)], outline=NAVY, width=px(1.2))
    draw_ledger(draw)
    draw_footer(draw)
    return img


def main() -> None:
    big = render()
    if big.size != (W * S, W * S):
        raise RuntimeError(f"unexpected canvas size {big.size}")
    entry = os.path.join(ROOT, "entry.png")
    big.resize((W, W), Image.LANCZOS).save(entry, optimize=True)
    size = os.path.getsize(entry)
    if size > MAX_BYTES:
        raise RuntimeError(f"entry.png is {size} bytes > {MAX_BYTES}")
    preview = os.path.join(os.path.dirname(ROOT), "qa_v1_300.png")
    try:
        big.resize((300, 300), Image.LANCZOS).save(preview, optimize=True)
        print(f"entry.png {size} bytes; preview -> {preview}")
    except OSError as error:
        print(f"entry.png {size} bytes; WARNING preview not written ({error})", file=sys.stderr)


if __name__ == "__main__":
    main()