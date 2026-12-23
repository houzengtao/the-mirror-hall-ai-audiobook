from pathlib import Path
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1600, 2400
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "covers"
OUT.mkdir(exist_ok=True)

FONT_SERIF = "C:/Windows/Fonts/georgia.ttf"
FONT_SERIF_BOLD = "C:/Windows/Fonts/georgiab.ttf"
FONT_SERIF_ITALIC = "C:/Windows/Fonts/georgiai.ttf"

GOLD_LIGHT = (244, 228, 184)
GOLD = (216, 185, 111)
GOLD_DARK = (159, 115, 40)
INK = (232, 216, 180)


def font(path, size):
    return ImageFont.truetype(path, size)


def text_width(draw, text, f, tracking=0):
    widths = [draw.textlength(ch, font=f) for ch in text]
    return sum(widths) + tracking * max(0, len(text) - 1)


def draw_tracked(draw, center_x, baseline_y, text, f, fill, tracking=0, anchor="ls"):
    total = text_width(draw, text, f, tracking)
    x = center_x - total / 2
    for ch in text:
        draw.text((x, baseline_y), ch, font=f, fill=fill, anchor=anchor)
        x += draw.textlength(ch, font=f) + tracking


def draw_tracked_mask(mask_draw, center_x, baseline_y, text, f, tracking=0, fill=255):
    total = text_width(mask_draw, text, f, tracking)
    x = center_x - total / 2
    for ch in text:
        mask_draw.text((x, baseline_y), ch, font=f, fill=fill, anchor="ls")
        x += mask_draw.textlength(ch, font=f) + tracking


def radial_glow(size, color, strength=80):
    w, h = size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = w / 2, h / 2
    max_r = min(w, h) / 2
    steps = 80
    for i in range(steps, 0, -1):
        t = i / steps
        r = max_r * t
        a = int(strength * (1 - t) ** 2)
        if a <= 0:
            continue
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*color, a))
    return layer.filter(ImageFilter.GaussianBlur(18))


def vertical_gradient(w, h, top, bottom):
    grad = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        grad.putpixel((0, y), c)
    return grad.resize((w, h))


def bezier(p0, p1, p2, steps=100):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    return pts


def main():
    random.seed(7)
    base = Image.new("RGBA", (W, H), (13, 11, 9, 255))

    # Warm and red glows
    base.alpha_composite(radial_glow((1400, 1100), (176, 138, 62), 34), (100, -180))
    base.alpha_composite(radial_glow((1200, 900), (122, 54, 36), 26), (200, 1450))
    base.alpha_composite(radial_glow((1500, 1300), (216, 185, 111), 16), (50, 500))

    # Cement / brick wall texture
    texture = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(texture)
    for y in range(0, H, 82):
        td.line((0, y, W, y), fill=(255, 255, 255, 4), width=1)
    for x in range(0, W, 164):
        td.line((x, 0, x, H), fill=(255, 255, 255, 3), width=1)
    for _ in range(2600):
        x = random.randrange(W)
        y = random.randrange(H)
        a = random.randrange(2, 8)
        td.point((x, y), fill=(255, 245, 220, a))
    base.alpha_composite(texture)

    # Noise
    noise = Image.effect_noise((W, H), 18).convert("L")
    noise_rgba = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    noise_rgba.putalpha(noise.point(lambda v: int(v * 0.035)))
    base.alpha_composite(noise_rgba)

    # Vignette
    vignette = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vignette)
    for i in range(58):
        inset = i * 10
        a = int(3 + i * 1.1)
        vd.rectangle((inset, inset, W - inset, H - inset), outline=a, width=12)
    black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    base.alpha_composite(Image.composite(black, Image.new("RGBA", (W, H), (0, 0, 0, 0)), vignette.filter(ImageFilter.GaussianBlur(80))))

    draw = ImageDraw.Draw(base)

    # Frame
    f = 58
    draw.rectangle((f, f, W - f, H - f), outline=(216, 192, 138, 130), width=2)
    draw.rectangle((f + 10, f + 10, W - f - 10, H - f - 10), outline=(216, 192, 138, 32), width=1)
    draw.rectangle((f + 12, f + 12, W - f - 12, H - f - 12), outline=(216, 192, 138, 58), width=1)
    for y in (f, H - f):
        draw.line((W / 2 - 90, y, W / 2 + 90, y), fill=(216, 192, 138, 200), width=2)

    # Header
    draw_tracked(draw, W / 2, 172, "THE MIRROR HALL", font(FONT_SERIF, 27), (216, 192, 138, 255), tracking=11)
    draw.line((W / 2 - 150, 205, W / 2 + 150, 205), fill=(216, 192, 138, 150), width=1)
    draw_tracked(draw, W / 2, 262, "CHAPTER ONE", font(FONT_SERIF, 22), (232, 216, 180, 185), tracking=12)

    # Title mask and gold gradient
    title_font = font(FONT_SERIF_BOLD, 142)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    draw_tracked_mask(md, W / 2, 455, "THE SMELL", title_font, tracking=-3)
    draw_tracked_mask(md, W / 2, 600, "OF CEMENT", title_font, tracking=-3)

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.putalpha(mask.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.55)))
    shadow = Image.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 0)), shadow)
    base.alpha_composite(shadow, (0, 8))

    grad = Image.new("RGB", (W, H), GOLD_DARK)
    grad.paste(vertical_gradient(W, 520, GOLD_LIGHT, GOLD_DARK), (0, 250))
    grad_rgba = grad.convert("RGBA")
    grad_rgba.putalpha(mask)
    base.alpha_composite(grad_rgba, (0, 0))

    # Subtitle
    sub_font = font(FONT_SERIF_ITALIC, 82)
    draw.text((W / 2, 720), "A King in the Cradle", font=sub_font, fill=(232, 216, 180, 225), anchor="ms")

    # Ornament
    oy = 800
    draw.line((W / 2 - 190, oy, W / 2 - 25, oy), fill=(216, 192, 138, 150), width=1)
    draw.line((W / 2 + 25, oy, W / 2 + 190, oy), fill=(216, 192, 138, 150), width=1)
    d = 9
    draw.polygon([(W / 2, oy - d), (W / 2 + d, oy), (W / 2, oy + d), (W / 2 - d, oy)], fill=(216, 192, 138, 220))

    # Halo behind cradle
    base.alpha_composite(radial_glow((1200, 900), (216, 185, 111), 38), (200, 850))

    # Blueprint circles
    bp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bp)
    cx, cy = W / 2, 1320
    for r in (250, 310, 370):
        bd.ellipse((cx - r, cy - r * 0.62, cx + r, cy + r * 0.62), outline=(216, 192, 138, 30), width=1)
    bd.line((cx - 500, cy, cx + 500, cy), fill=(216, 192, 138, 24), width=1)
    bd.line((cx, cy - 420, cx, cy + 420), fill=(216, 192, 138, 24), width=1)
    bd.line((cx - 330, cy - 250, cx + 330, cy + 250), fill=(216, 192, 138, 20), width=1)
    bd.line((cx + 330, cy - 250, cx - 330, cy + 250), fill=(216, 192, 138, 20), width=1)
    base.alpha_composite(bp)

    # Cradle line art
    art = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(art)
    gold = (216, 185, 111, 235)
    gold_soft = (216, 185, 111, 130)

    rim = bezier((310, 1330), (800, 1465), (1290, 1330), 140)
    ad.line(rim, fill=gold, width=5, joint="curve")
    rim2 = bezier((310, 1330), (800, 1395), (1290, 1330), 140)
    ad.line(rim2, fill=gold_soft, width=2, joint="curve")

    rocker1 = bezier((385, 1415), (800, 1565), (1215, 1415), 140)
    ad.line(rocker1, fill=gold, width=4, joint="curve")
    rocker2 = bezier((425, 1460), (800, 1605), (1175, 1460), 140)
    ad.line(rocker2, fill=gold_soft, width=2, joint="curve")

    # End posts
    ad.line(bezier((310, 1330), (292, 1270), (305, 1210), 60), fill=gold, width=4, joint="curve")
    ad.line(bezier((1290, 1330), (1308, 1270), (1295, 1210), 60), fill=gold, width=4, joint="curve")
    for px in (305, 1295):
        ad.ellipse((px - 7, 1202, px + 7, 1216), fill=gold)

    # Slats
    for x in (420, 520, 620, 720, 800, 880, 980, 1080, 1180):
        t = (x - 310) / 980
        y_top = 1330 + 70 * math.sin(math.pi * t)
        y_bot = 1415 + 95 * math.sin(math.pi * t)
        ad.line((x, y_top + 8, x, y_bot - 4), fill=(216, 185, 111, 65), width=2)

    art = art.filter(ImageFilter.GaussianBlur(0.6))
    base.alpha_composite(art)

    # Brick
    bw, bh = 460, 230
    brick = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(brick)
    # shadow
    bdraw.rounded_rectangle((20, 26, bw - 20, bh - 14), radius=12, fill=(0, 0, 0, 90))
    # body gradient
    body = vertical_gradient(bw - 40, bh - 40, (168, 80, 58), (99, 39, 30))
    body_rgba = body.convert("RGBA")
    bmask = Image.new("L", (bw - 40, bh - 40), 0)
    ImageDraw.Draw(bmask).rounded_rectangle((0, 0, bw - 41, bh - 41), radius=9, fill=255)
    body_rgba.putalpha(bmask)
    brick.alpha_composite(body_rgba, (20, 20))
    # top highlight
    bdraw.rounded_rectangle((20, 20, bw - 20, bh - 20), radius=9, outline=(255, 235, 210, 60), width=2)
    # bottom edge
    bdraw.rounded_rectangle((20, 28, bw - 20, bh - 12), radius=9, outline=(60, 20, 15, 180), width=5)
    # speckles
    for _ in range(260):
        x = random.randrange(24, bw - 24)
        y = random.randrange(24, bh - 24)
        a = random.randrange(8, 32)
        bdraw.point((x, y), fill=(255, 230, 200, a) if random.random() > 0.5 else (40, 10, 8, a))
    # T watermark
    tf = font(FONT_SERIF_BOLD, 112)
    bdraw.text((bw / 2, bh / 2 + 4), "T", font=tf, fill=(232, 216, 180, 30), anchor="mm")
    # brick lines
    for y in range(34, bh - 30, 20):
        bdraw.line((28, y, bw - 28, y), fill=(0, 0, 0, 12), width=1)

    # soft shadow under the brick, inside the cradle
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse((520, 1380, 1080, 1505), fill=(0, 0, 0, 125))
    base.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(22)))

    brick = brick.rotate(-5.5, resample=Image.BICUBIC, expand=True)
    bx = int(W / 2 - brick.width / 2)
    by = int(1345 - brick.height / 2)
    base.alpha_composite(brick, (bx, by))

    # The near rim passes in front of the brick, seating it inside the cradle.
    front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(front)
    # Draw only the rim visible beyond the brick; the brick hides the near center.
    for pts in ([p for p in rim if p[0] < 535], [p for p in rim if p[0] > 1065]):
        if len(pts) > 1:
            fd.line(pts, fill=(216, 185, 111, 225), width=4, joint="curve")
    for pts in ([p for p in rim2 if p[0] < 535], [p for p in rim2 if p[0] > 1065]):
        if len(pts) > 1:
            fd.line(pts, fill=(216, 185, 111, 95), width=1, joint="curve")
    base.alpha_composite(front)

    # Epigraph
    ep_font = font(FONT_SERIF_ITALIC, 34)
    draw.text((W / 2, 1900), "“Big hands can hold on to things.”", font=ep_font, fill=(232, 216, 180, 205), anchor="ms")

    # Footer
    draw.line((W / 2 - 180, 2070, W / 2 + 180, 2070), fill=(216, 192, 138, 130), width=1)
    draw_tracked(draw, W / 2, 2122, "A NOVEL OF NAMES AND POWER", font(FONT_SERIF, 20), (216, 192, 138, 180), tracking=8)

    # Save
    png = OUT / "01_chapter_one.png"
    jpg = OUT / "01_chapter_one.jpg"
    base.convert("RGB").save(png, "PNG")
    base.convert("RGB").save(jpg, "JPEG", quality=95, subsampling=0)
    print("wrote", png, png.stat().st_size)
    print("wrote", jpg, jpg.stat().st_size)


if __name__ == "__main__":
    main()
