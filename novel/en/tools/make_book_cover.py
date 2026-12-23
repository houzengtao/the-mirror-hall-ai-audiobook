from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFilter

import covers_style as S
from covers_art import GOLD, SOFT, FAINT, line, poly, dot

OUT = S.OUT
W, H = S.W, S.H


def arch(d, cx, cy, w, h, outline=GOLD, width=4, fill=None):
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - h / 2, cy + h / 2
    r = w / 2
    if fill is not None:
        d.pieslice((x0, y0, x1, y0 + 2 * r), 180, 360, fill=fill)
        d.rectangle((x0, y0 + r, x1, y1), fill=fill)
    d.arc((x0, y0, x1, y0 + 2 * r), 180, 360, fill=outline, width=width)
    d.line((x0, y0 + r, x0, y1), fill=outline, width=width)
    d.line((x1, y0 + r, x1, y1), fill=outline, width=width)
    d.line((x0, y1, x1, y1), fill=outline, width=width)


def draw_corridor():
    art = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    vp = (800, 1460)

    # light at the end of the hall
    art.alpha_composite(S.radial_glow((900, 900), (216, 185, 111), 82), (vp[0] - 450, vp[1] - 450))

    # perspective edges and floor rays
    for p in ((220, 1550), (1380, 1550), (220, 1950), (1380, 1950)):
        line(d, (p, vp), fill=(216, 185, 111, 60), width=2)
    for x in range(220, 1381, 116):
        line(d, ((x, 1950), vp), fill=(216, 185, 111, 26), width=1)

    factors = [1.0, 0.82, 0.66, 0.52, 0.40, 0.30, 0.22, 0.15, 0.10]
    for i, f in enumerate(factors):
        w, h = 1160 * f, 980 * f
        if i == len(factors) - 1:
            arch(d, 800, 1460, w, h, outline=(216, 185, 111, 245), width=4, fill=(216, 185, 111, 72))
        else:
            alpha = 230 if i < 3 else 165
            arch(d, 800, 1460, w, h, outline=(216, 185, 111, alpha), width=max(2, 5 - i // 2))
            x0, x1 = 800 - w / 2, 800 + w / 2
            y0, y1 = 1460 - h / 2, 1460 + h / 2
            r = w / 2
            # mirror seams and faint reflections
            line(d, ((800, y0 + r), (800, y1)), fill=(216, 185, 111, 24), width=1)
            line(d, ((x0 + 18, y0 + r + 30), (x0 + 70, y1 - 40)), fill=(216, 185, 111, 20), width=1)
            line(d, ((x1 - 18, y0 + r + 30), (x1 - 70, y1 - 40)), fill=(216, 185, 111, 20), width=1)

    # a brighter doorway inside the last arch
    d.rectangle((782, 1420, 818, 1506), fill=(244, 228, 184, 52))

    # the solitary figure, far down the hall
    dark = (13, 11, 9, 255)
    d.ellipse((792, 1420, 808, 1436), fill=dark, outline=(244, 228, 184, 210), width=1)
    d.rectangle((796, 1436, 804, 1444), fill=dark)
    poly(d, [(786, 1442), (814, 1442), (808, 1482), (792, 1482)], outline=None, width=0, fill=dark)
    d.line((797, 1482, 790, 1506), fill=dark, width=5)
    d.line((803, 1482, 810, 1506), fill=dark, width=5)
    d.line((807, 1444, 807, 1482), fill=(244, 228, 184, 150), width=1)
    d.line((810, 1484, 816, 1506), fill=(244, 228, 184, 110), width=1)

    # floor reflection under the figure
    line(d, ((800, 1506), (800, 1580)), fill=(244, 228, 184, 26), width=2)
    line(d, ((780, 1560), (820, 1560)), fill=(244, 228, 184, 18), width=1)

    # a single brick in the foreground
    d.ellipse((710, 1900, 890, 1944), fill=(0, 0, 0, 120))
    brick = [(730, 1854), (872, 1849), (884, 1899), (742, 1905)]
    poly(d, brick, outline=(216, 185, 111, 225), width=3, fill=(138, 59, 43, 255))
    line(d, ((746, 1867), (862, 1863)), fill=(255, 235, 210, 65), width=2)
    line(d, ((748, 1884), (870, 1880)), fill=(0, 0, 0, 40), width=1)
    line(d, ((742, 1905), (742, 1918)), fill=(216, 185, 111, 80), width=2)

    return art


def draw_title(base):
    draw = ImageDraw.Draw(base)
    S.draw_tracked(draw, W / 2, 170, "A NOVEL", S.font(S.FONT_SERIF, 24), (216, 192, 138, 255), 12)
    draw.line((W / 2 - 150, 205, W / 2 + 150, 205), fill=(216, 192, 138, 150), width=1)
    S.draw_tracked(draw, W / 2, 300, "THE", S.font(S.FONT_SERIF, 46), (232, 216, 180, 220), 18)

    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    S.draw_tracked_mask(md, W / 2, 540, "MIRROR", S.font(S.FONT_BOLD, 220), -6)
    S.draw_tracked_mask(md, W / 2, 780, "HALL", S.font(S.FONT_BOLD, 220), -6)

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.putalpha(mask.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.55)))
    base.alpha_composite(shadow, (0, 8))

    grad = Image.new("RGB", (W, H), S.GOLD_DARK)
    grad.paste(S.vertical_gradient(W, 560, S.GOLD_LIGHT, S.GOLD_DARK), (0, 260))
    grad_rgba = grad.convert("RGBA")
    grad_rgba.putalpha(mask)
    base.alpha_composite(grad_rgba)

    S.draw_tracked(draw, W / 2, 870, "A NOVEL OF NAMES AND POWER", S.font(S.FONT_ITALIC, 38), (232, 216, 180, 225), 2)

    oy = 918
    draw.line((W / 2 - 180, oy, W / 2 - 26, oy), fill=(216, 192, 138, 145), width=1)
    draw.line((W / 2 + 26, oy, W / 2 + 180, oy), fill=(216, 192, 138, 145), width=1)
    d = 8
    draw.polygon([(W / 2, oy - d), (W / 2 + d, oy), (W / 2, oy + d), (W / 2 - d, oy)], fill=(216, 192, 138, 220))


def draw_footer(base):
    draw = ImageDraw.Draw(base)
    draw.line((W / 2 - 190, 2140, W / 2 + 190, 2140), fill=(216, 192, 138, 120), width=1)
    S.draw_tracked(draw, W / 2, 2190, "THE COMPLETE ENGLISH EDITION", S.font(S.FONT_SERIF, 19), (216, 192, 138, 180), 8)
    draw.line((W / 2 - 34, 2215, W / 2 + 34, 2215), fill=(216, 185, 111, 140), width=1)


def main():
    base = S.build_background((176, 138, 62), 101)
    S.draw_frame(base)
    draw_title(base)
    art = draw_corridor()
    glow = art.filter(ImageFilter.GaussianBlur(8))
    base.alpha_composite(glow)
    base.alpha_composite(art)
    draw_footer(base)

    png = OUT / "book_cover.png"
    jpg = OUT / "book_cover.jpg"
    base.convert("RGB").save(png, "PNG")
    base.convert("RGB").save(jpg, "JPEG", quality=95, subsampling=0)
    print("wrote", png, png.stat().st_size)
    print("wrote", jpg, jpg.stat().st_size)


if __name__ == "__main__":
    main()
