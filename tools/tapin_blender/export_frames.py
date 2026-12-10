"""Turns the Blender PNG renders into the web assets for the TapIn page.

Run: python tools/tapin_blender/export_frames.py <render dir>
Writes images/products/tapin/seq/1280/fNNN.webp and seq/720/fNNN.webp (scroll story),
tapin-hero.webp (product hero, 1200x900) and tapin-card.webp (home page card, 960x600).
"""
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(sys.argv[1])
OUT = ROOT / 'images' / 'products' / 'tapin'
HERO_FRAME, CARD_FRAME = 84, 84   # morning rush: the terminal shows "IN 08:25 - On time"


def crop(im, w, h, cx):
    """Crop to w:h around horizontal centre cx (0..1), then resize to w x h."""
    ratio = w / h
    ch = im.height
    cw = round(ch * ratio)
    if cw > im.width:
        cw, ch = im.width, round(im.width / ratio)
    x = min(max(0, round(im.width * cx - cw / 2)), im.width - cw)
    y = (im.height - ch) // 2
    return im.crop((x, y, x + cw, y + ch)).resize((w, h), Image.Resampling.LANCZOS)


def main():
    frames = sorted(SRC.glob('f[0-9][0-9][0-9].png'))
    for size, q in ((1280, 74), (720, 70)):
        (OUT / 'seq' / str(size)).mkdir(parents=True, exist_ok=True)
    total = 0
    for f in frames:
        im = Image.open(f).convert('RGB')
        for size, q in ((1280, 74), (720, 70)):
            dst = OUT / 'seq' / str(size) / f'{f.stem}.webp'
            (im if im.width == size else im.resize((size, round(im.height * size / im.width)), Image.Resampling.LANCZOS)).save(dst, quality=q, method=6)
            total += dst.stat().st_size
    print(f'{len(frames)} frames, {total / 1e6:.1f} MB')
    hero = SRC / f'f{HERO_FRAME:03d}.png'
    if hero.exists():
        im = Image.open(hero).convert('RGB')
        # terminal sits ~65% across the render
        crop(im, 1200, 900, 0.62).save(OUT / 'tapin-hero.webp', quality=82, method=6)
        crop(im, 960, 600, 0.60).save(OUT / 'tapin-card.webp', quality=80, method=6)
        print('hero + card written')


if __name__ == '__main__':
    main()
