# The 24-Hour World Almanac — Friday 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/kitworks-lab/mf-news-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/kitworks-lab/mf-news-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Entry for [make.fun · Sum up 27 November world news in one image](https://make.fun/bounty/news-image-20261127).


## Concept

A single editorial almanac page summarizing one day of world news:

- **Masthead** with the date and edition line.
- **Nine illustrated hero panels**, one per lead story.
- **World meridian map** with 18 numbered pins, paired with a 00:00–24:00 UTC timeline.
- **Nine-brief wire ledger** of short dispatches.
- **Footer** with sources and colophon.

Stories are dated 27 Nov 2026 per wire sources (BBC, AP, Reuters, Al Jazeera, France24, DW, UN, BoE).

## Architecture

- `scripts/render_almanac.py` (Python 3 + Pillow + numpy) draws the page at 2048×2048 using Windows fonts (Georgia, Bahnschrift, Segoe UI, Arial Narrow, Consolas). It checks every text block with `textbbox` fit assertions, downsamples with LANCZOS to 1024×1024, and saves `entry.png` with `optimize=True`.
- `main.ts` is a Node 22.6+ validator/copier that uses only stdlib and needs no network or build step (`node main.ts` via type stripping). It checks the PNG signature, the IHDR-first chunk with dimensions 1..1024, CRC32 on every chunk, the final IEND, and a size of at most 1 MiB. It then copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`) and prints bytes, dimensions, and SHA-256.

## Determinism

`main.ts` copies the committed `entry.png` byte-for-byte without re-rendering, so every run gives the same output. Compare SHA-256 hashes to confirm.

## Verification (PowerShell)

```powershell
python scripts/render_almanac.py          # regenerate entry.png (optional; committed copy is canonical)
$env:MAKEFUN_OUTPUT_DIR = "$env:TEMP\almanac-out"
node main.ts
$first = (Get-FileHash "$env:MAKEFUN_OUTPUT_DIR\entry.png" -Algorithm SHA256).Hash
node main.ts
$second = (Get-FileHash "$env:MAKEFUN_OUTPUT_DIR\entry.png" -Algorithm SHA256).Hash
$first -eq $second                        # True
(Get-FileHash entry.png -Algorithm SHA256).Hash -eq $first   # True
```
