#!/usr/bin/env python3
"""Gerçek fotoğraflı söz/hadis gönderisi (1080x1350).
Kullanım: python3 -I make_post.py spec.json
spec = {"photo": "foto.jpg", "yfrac": 0.0, "out": "post.jpg", "src": "Hz. Muhammed (s.a.v.) · Buhârî, İlim 11",
        "lines": [["Kolaylaştırın,", "serif"], ["zorlaştırmayın;", "light"], ["nefret ettirmeyin.", "bold"]]}
Stiller: serif (Playfair kalın italik, ilk satır), light (Montserrat ince, orta satırlar), bold (Montserrat kalın, son satır).
Yazı üstte ortalı; zemin açıksa bordo, koyuysa beyaz yazılır. Logo küçük, altta ortada."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageStat
HERE = os.path.dirname(os.path.abspath(__file__))
MS = HERE + "/fonts/Montserrat-VF.ttf"; PF = HERE + "/fonts/Playfair-Italic-VF.ttf"; LOGO = HERE + "/logo.png"
W, H = 1080, 1350; MAROON = (78, 28, 22)
STY = {"serif": (PF, "Bold", 84), "light": (MS, "Light", 70), "bold": (MS, "Bold", 78)}
def font(path, weight, size):
    f = ImageFont.truetype(path, size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f
def cover(im, yfrac):
    s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - W) // 2; y = int((im.height - H) * yfrac); return im.crop((x, y, x + W, y + H))
def make(spec):
    lines = spec["lines"]; src = spec.get("src", "Bir Ayet Bir Hayat")
    im = cover(Image.open(spec["photo"]).convert("RGB"), spec.get("yfrac", 0.0))
    im = ImageEnhance.Color(im).enhance(0.9)
    fonts = [font(*STY[s][:2], STY[s][2]) for _, s in lines]
    hs = [f.getbbox(t)[3] - f.getbbox(t)[1] + 38 for (t, _), f in zip(lines, fonts)]
    y0 = 150; bh = sum(hs)
    bright = ImageStat.Stat(im.crop((120, y0 - 20, W - 120, y0 + bh + 60)).convert("L")).mean[0] > 135
    col = MAROON if bright else (255, 255, 255)
    im = im.convert("RGBA"); sh = Image.new("L", (W, H), 0); dd = ImageDraw.Draw(sh)
    if bright:
        dd.rectangle([60, y0 - 40, W - 60, y0 + bh + 60], fill=70); sh = sh.filter(ImageFilter.GaussianBlur(80))
        im = Image.composite(Image.new("RGBA", (W, H), (245, 242, 236, 255)), im, sh)
    else:
        dd.rectangle([0, 0, W, y0 + bh + 160], fill=110); sh = sh.filter(ImageFilter.GaussianBlur(90))
        im = Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, sh)
    d = ImageDraw.Draw(im); y = y0
    for (t, s), f, h in zip(lines, fonts, hs):
        bb = f.getbbox(t); x = (W - (bb[2] - bb[0])) / 2 - bb[0]
        if not bright: d.text((x + 2, y - bb[1] + 3), t, font=f, fill=(0, 0, 0, 150))
        d.text((x, y - bb[1]), t, font=f, fill=col); y += h
    fs = font(MS, "Medium", 26); d.text(((W - fs.getlength(src)) / 2, y + 14), src, font=fs, fill=col)
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).rectangle([0, H - 260, W, H], fill=130)
    g = g.filter(ImageFilter.GaussianBlur(70)); im = Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, g)
    lg = Image.open(LOGO).convert("RGBA"); lw = 160; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, ((W - lw) // 2, H - lg.height - 56))
    im.convert("RGB").save(spec["out"], quality=93); return bright
if __name__ == "__main__":
    print(make(json.load(open(sys.argv[1]))))
