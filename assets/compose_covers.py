#!/usr/bin/env python3
"""Compose portal covers + the itch.io 630x500 cover from in-game hero renders.

Typical flow:
  1. node tests/render_covers.js   # writes /tmp/rend/land_cz090.png and /tmp/rend/port_cz145.png
  2. python3 assets/compose_covers.py /tmp/rend/land_cz090.png [ /tmp/rend/port_cz145.png ] [outdir]

Crops, scales and adds the ROADSUCTION title (and FLY · FLIP · SUC on the itch cover).
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = '/usr/share/fonts/truetype/sand-box/google/Chakra Petch/ChakraPetch-Bold.ttf'
HERO = sys.argv[1] if len(sys.argv) > 1 else '/tmp/rend/land_cz090.png'
PORT = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].endswith('.png') is False and os.path.isdir(sys.argv[2]) is False and 'port' in os.path.basename(sys.argv[2]).lower() else None
# allow: script hero [portrait] [outdir]
args = sys.argv[1:]
hero_path = args[0] if args else '/tmp/rend/land_cz090.png'
port_path = None
out = os.path.dirname(os.path.abspath(__file__))
for a in args[1:]:
    if a.endswith('.png') and os.path.isfile(a):
        port_path = a
    elif os.path.isdir(a) or not a.endswith('.png'):
        out = a
os.makedirs(out, exist_ok=True)

def crop_box(img, aspect, fx=0.5, fy=0.5):
    W, H = img.size
    if W / H > aspect:
        ch, cw = H, int(round(H * aspect))
    else:
        cw, ch = W, int(round(W / aspect))
    x = int(round(fx * W)) - cw // 2
    y = int(round(fy * H)) - ch // 2
    x = max(0, min(W - cw, x)); y = max(0, min(H - ch, y))
    return img.crop((x, y, x + cw, y + ch))

def fit(img, w, h, fx=0.5, fy=0.45):
    return crop_box(img, w / h, fx, fy).resize((w, h), Image.LANCZOS)

def add_title(img, cy_frac=0.84, size=None, tagline=False):
    img = img.convert('RGBA'); W, H = img.size
    if size is None:
        size = max(22, int(W * 0.078))
    cy = int(H * cy_frac)
    band = Image.new('L', (W, H), 0)
    ImageDraw.Draw(band).rectangle((0, int(cy - size * (1.55 if tagline else 1.1)), W, int(cy + size * 1.15)), fill=155)
    band = band.filter(ImageFilter.GaussianBlur(size * 0.8))
    img = Image.composite(Image.new('RGBA', (W, H), (5, 3, 12, 255)), img, band)
    f = ImageFont.truetype(FONT, size); txt = 'ROADSUCTION'
    widths = [f.getlength(c) for c in txt]; gap = size * 0.18
    while sum(widths) + gap * (len(txt) - 1) > W * 0.9:
        size = int(size * 0.94); f = ImageFont.truetype(FONT, size)
        widths = [f.getlength(c) for c in txt]; gap = size * 0.18
    total = sum(widths) + gap * (len(txt) - 1); x0 = (W - total) / 2; y = cy - size * 0.62
    def draw_title(layer, fill, dx=0, dy=0, stroke=0, sf=None):
        d = ImageDraw.Draw(layer); x = x0
        for c, w in zip(txt, widths):
            d.text((x + dx, y + dy), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf); x += w + gap
    glow = Image.new('RGBA', img.size, (0, 0, 0, 0))
    draw_title(glow, (255, 43, 214, 210), dx=-size * .04)
    draw_title(glow, (0, 229, 255, 210), dx=size * .04)
    glow = glow.filter(ImageFilter.GaussianBlur(max(2, size * .12)))
    img = Image.alpha_composite(img, glow)
    top = Image.new('RGBA', img.size, (0, 0, 0, 0))
    draw_title(top, (255, 255, 255, 255), stroke=max(1, size // 28), sf=(10, 6, 24, 255))
    img = Image.alpha_composite(img, top)
    if tagline:
        tag = 'FLY · FLIP · SUC'
        ts = max(12, int(size * 0.38)); tf = ImageFont.truetype(FONT, ts)
        tw = tf.getlength(tag); tx = (W - tw) / 2; ty = int(cy - size * 1.22 - ts * 0.15)
        gl = Image.new('RGBA', img.size, (0, 0, 0, 0))
        ImageDraw.Draw(gl).text((tx, ty), tag, font=tf, fill=(255, 43, 214, 150))
        gl = gl.filter(ImageFilter.GaussianBlur(max(2, ts * .22)))
        img = Image.alpha_composite(img, gl)
        tg = Image.new('RGBA', img.size, (0, 0, 0, 0))
        ImageDraw.Draw(tg).text((tx, ty), tag, font=tf, fill=(255, 209, 102, 255), stroke_width=max(1, ts // 14), stroke_fill=(10, 6, 24, 255))
        img = Image.alpha_composite(img, tg)
    return img.convert('RGB')

def no_mint(img):
    a = np.asarray(img).astype(float)
    d = np.sqrt(((a - [0x83, 0xFF, 0xE7]) ** 2).sum(-1))
    m = np.clip((110 - d) / 50, 0, 1)[..., None]
    a = a * (1 - m) + np.array([70, 150, 255]) * m
    return Image.fromarray(a.clip(0, 255).astype('uint8'))

hero = Image.open(hero_path).convert('RGB')
jobs = {
    'itch-cover-630x500.png': dict(w=630, h=500, fx=0.40, fy=0.48, title=True, tag=True, cy=0.86, size=58),
    'crazygames-landscape-1920x1080.png': dict(w=1920, h=1080, fx=0.50, fy=0.48, title=True, cy=0.84, size=150),
    'crazygames-square-800x800.png': dict(w=800, h=800, fx=0.46, fy=0.46, title=True, cy=0.86, size=84),
    'poki-square-628x628.png': dict(w=628, h=628, fx=0.46, fy=0.44, mint=True),
    'gd-512x512.png': dict(w=512, h=512, fx=0.46, fy=0.46, title=True, cy=0.87, size=54),
    'gd-512x384.png': dict(w=512, h=384, fx=0.44, fy=0.48, title=True, cy=0.86, size=50),
    'gd-200x120.png': dict(w=200, h=120, fx=0.44, fy=0.48, title=True, cy=0.84, size=22),
    'gd-1280x720.png': dict(w=1280, h=720, fx=0.50, fy=0.48, title=True, cy=0.84, size=100),
    'gd-1280x550.png': dict(w=1280, h=550, fx=0.50, fy=0.50, title=True, cy=0.84, size=84),
}
for n, j in jobs.items():
    im = fit(hero, j['w'], j['h'], j['fx'], j['fy'])
    if j.get('title'):
        im = add_title(im, cy_frac=j.get('cy', 0.84), size=j.get('size'), tagline=j.get('tag', False))
    if j.get('mint'):
        im = no_mint(im)
    im.save(os.path.join(out, n), optimize=True)
    print(n, im.size)

# Portrait is composed from a dedicated in-game portrait render when provided,
# because a 16:9 hero cannot be cropped to 2:3 without clipping the car.
if port_path and os.path.isfile(port_path):
    port = Image.open(port_path).convert('RGB').resize((800, 1200), Image.LANCZOS)
    port = add_title(port, cy_frac=0.80, size=72)
    port.save(os.path.join(out, 'crazygames-portrait-800x1200.png'), optimize=True)
    print('crazygames-portrait-800x1200.png', port.size)
else:
    print('note: no portrait source given; left crazygames-portrait-800x1200.png unchanged if present')

a = np.asarray(Image.open(os.path.join(out, 'poki-square-628x628.png'))).astype(int)
d = np.sqrt(((a - [0x83, 0xFF, 0xE7]) ** 2).sum(-1))
print('poki: share of pixels within 60 of #83FFE7 =', round(float((d < 60).mean()), 5))
