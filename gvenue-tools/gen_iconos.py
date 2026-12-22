# Genera los íconos y el logo de GVenue® Remote (fondo negro, monitor marfil, flecha teal; sin degradés).
import io, sys, os
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

R = sys.argv[1]          # raíz del fork
FONTS = sys.argv[2]      # carpeta con los woff2 de marca
BG, IVORY, TEAL = (8, 8, 10, 255), (244, 244, 239, 255), (92, 242, 217, 255)
INK_L, TEAL_L = (21, 21, 26, 255), (14, 156, 136, 255)

def icono(px, fondo=True):
    """28-nov (Javier): el ícono del programa es el isotipo de GVenue® (site/assets/favicon.svg), plano, sin degradé."""
    S = 2048; k = S / 100
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if fondo:
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=22 * k, fill=BG)
    # Trazado del favicon: M40,6 A34,34 0 1 1 74,40 L48,40 L48,52 con translate(50 50) scale(.78) translate(-74 -12)
    e = .78
    P = lambda x, y: ((50 + e * (x - 74)) * k, (50 + e * (y - 12)) * k)
    w = 10 * e * k
    cx, cy = P(74, 6); r = 34 * e * k
    d.arc([cx - r - w / 2, cy - r - w / 2, cx + r + w / 2, cy + r + w / 2], start=180, end=90, fill=TEAL, width=round(w))
    x0, y0 = P(40, 6)                                  # punta de arriba: corte recto (square cap)
    d.rectangle([x0 - w / 2, y0, x0 + w / 2, y0 + w / 2], fill=TEAL)
    a, b, c = P(74, 40), P(48, 40), P(48, 52)
    d.rectangle([b[0] - w / 2, a[1] - w / 2, a[0], a[1] + w / 2], fill=TEAL)            # tramo horizontal
    d.rectangle([b[0] - w / 2, b[1], b[0] + w / 2, c[1] + w / 2], fill=TEAL)            # tramo vertical + corte recto
    return im.resize((px, px), Image.LANCZOS)

def icono_monitor(px, fondo=True):
    S = 2048; k = S / 64
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if fondo:
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=14 * k, fill=BG)
    w = round(3.4 * k)
    d.rounded_rectangle([11 * k, 14 * k, 53 * k, 42 * k], radius=4 * k, outline=IVORY, width=w)
    d.line([24 * k, 50 * k, 40 * k, 50 * k], fill=IVORY, width=w)
    d.line([32 * k, 42 * k, 32 * k, 50 * k], fill=IVORY, width=w)
    for (x, y) in [(24, 50), (40, 50)]:
        d.ellipse([x * k - w / 2, y * k - w / 2, x * k + w / 2, y * k + w / 2], fill=IVORY)
    pts = [(27, 21), (39, 28), (33.8, 29.4), (36.8, 35), (33.8, 36.6), (30.8, 31), (27, 34.6)]
    d.polygon([(x * k, y * k) for x, y in pts], fill=TEAL)
    return im.resize((px, px), Image.LANCZOS)

def ttf(woff2):
    f = TTFont(woff2); f.flavor = None; b = io.BytesIO(); f.save(b); b.seek(0); return b

def logo(oscuro):
    H = 240; W = 1700
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ic = icono(H, fondo=True); im.paste(ic, (0, 0), ic)
    fnt = ImageFont.truetype(ttf(os.path.join(FONTS, 'bricolage-700-latin.woff2')), 132)
    sup = ImageFont.truetype(ttf(os.path.join(FONTS, 'bricolage-700-latin.woff2')), 60)
    ink, tl = (IVORY, TEAL) if oscuro else (INK_L, TEAL_L)
    x = H + 36; y = 40
    for txt, col, f, dy in [('G', ink, fnt, 0), ('Venue', tl, fnt, 0), ('®', ink, sup, -4), (' Remote', ink, fnt, 0)]:
        d.text((x, y + dy), txt, font=f, fill=col); x += d.textlength(txt, font=f)
    im = im.crop((0, 0, int(x) + 8, H))
    return im

ico_sizes = [(16, 16), (20, 20), (24, 24), (32, 32), (40, 40), (48, 48), (64, 64), (128, 128), (256, 256)]
# 22-dic: GV Remote usa su propio ícono (monitor con flecha), no el isotipo de las otras apps.
big = icono_monitor(1024)
big.save(f'{R}/res/icon.png'); big.save(f'{R}/res/mac-icon.png')
for n, p in [('32x32.png', 32), ('64x64.png', 64), ('128x128.png', 128), ('128x128@2x.png', 256)]:
    icono_monitor(p).save(f'{R}/res/{n}')
icono_monitor(256).save(f'{R}/res/icon.ico', sizes=ico_sizes)
icono_monitor(256).save(f'{R}/flutter/windows/runner/resources/app_icon.ico', sizes=ico_sizes)
icono_monitor(64).save(f'{R}/res/tray-icon.ico', sizes=[(16, 16), (20, 20), (24, 24), (32, 32), (48, 48), (64, 64)])
icono_monitor(512).save(f'{R}/flutter/assets/icon.png')
logo(True).save(f'{R}/flutter/assets/logo_dark.png')
logo(False).save(f'{R}/flutter/assets/logo_light.png')
print('ok')

# Banner (portada del repo): fondo negro, logo y bajada.
def banner():
    W, H = 1600, 420
    im = Image.new('RGBA', (W, H), BG); d = ImageDraw.Draw(im)
    lg = logo(True); k = 150 / lg.height; lg = lg.resize((round(lg.width * k), 150), Image.LANCZOS)
    im.paste(lg, ((W - lg.width) // 2, 95), lg)
    f = ImageFont.truetype(ttf(os.path.join(FONTS, 'geist-latin.woff2')), 44)
    txt = 'Soporte remoto de GVenue®, por servidor propio'
    d.text(((W - d.textlength(txt, font=f)) / 2, 290), txt, font=f, fill=IVORY)
    d.rectangle([0, H - 8, W, H], fill=TEAL)
    os.makedirs(f'{R}/docs', exist_ok=True)
    im.convert('RGB').save(f'{R}/docs/gvenue-banner.png')
banner()
