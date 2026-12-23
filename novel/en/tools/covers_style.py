from pathlib import Path
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1600, 2400
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "covers"

FONT_SERIF = "C:/Windows/Fonts/georgia.ttf"
FONT_BOLD = "C:/Windows/Fonts/georgiab.ttf"
FONT_ITALIC = "C:/Windows/Fonts/georgiai.ttf"

GOLD_LIGHT = (244, 228, 184)
GOLD = (216, 185, 111)
GOLD_DARK = (159, 115, 40)
CREAM = (232, 216, 180)
FRAME = (216, 192, 138)


def font(path, size):
    return ImageFont.truetype(path, size)


def text_width(draw, text, f, tracking=0):
    widths = [draw.textlength(ch, font=f) for ch in text]
    return sum(widths) + tracking * max(0, len(text) - 1)


def draw_tracked(draw, center_x, baseline_y, text, f, fill, tracking=0):
    total = text_width(draw, text, f, tracking)
    x = center_x - total / 2
    for ch in text:
        draw.text((x, baseline_y), ch, font=f, fill=fill, anchor="ls")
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
    steps = 70
    for i in range(steps, 0, -1):
        t = i / steps
        r = max_r * t
        a = int(strength * (1 - t) ** 2)
        if a > 0:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*color, a))
    return layer.filter(ImageFilter.GaussianBlur(18))


def vertical_gradient(w, h, top, bottom):
    grad = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        grad.putpixel((0, y), tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)))
    return grad.resize((w, h))


def bezier(p0, p1, p2, steps=100):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    return pts


def wrap_text(draw, text, f, max_width):
    words = text.split()
    if not words:
        return [""]
    lines = []
    line = words[0]
    for word in words[1:]:
        test = line + " " + word
        if draw.textlength(test, font=f) <= max_width:
            line = test
        else:
            lines.append(line)
            line = word
    lines.append(line)
    return lines


def fit_lines(text, font_path, max_size, min_size, max_width, max_lines):
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    chosen = None
    for size in range(max_size, min_size - 1, -2):
        f = font(font_path, size)
        lines = wrap_text(probe, text, f, max_width)
        widths = [probe.textlength(line, font=f) for line in lines]
        if len(lines) <= max_lines and max(widths or [0]) <= max_width:
            chosen = (f, lines, size)
            break
    if chosen is None:
        f = font(font_path, min_size)
        chosen = (f, wrap_text(probe, text, f, max_width), min_size)
    return chosen


def draw_lines(draw, lines, f, center_x, start_y, line_height, fill, tracking=0):
    y = start_y
    for line in lines:
        draw_tracked(draw, center_x, y, line, f, fill, tracking)
        y += line_height
    return y


def build_background(accent, seed):
    random.seed(seed)
    base = Image.new("RGBA", (W, H), (13, 11, 9, 255))
    base.alpha_composite(radial_glow((1450, 1150), accent, 24), (75, -220))
    base.alpha_composite(radial_glow((1250, 1000), accent, 18), (175, 1500))
    base.alpha_composite(radial_glow((1500, 1300), GOLD, 13), (50, 450))

    texture = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(texture)
    for y in range(0, H, 82):
        td.line((0, y, W, y), fill=(255, 255, 255, 4), width=1)
    for x in range(0, W, 164):
        td.line((x, 0, x, H), fill=(255, 255, 255, 3), width=1)
    for _ in range(2400):
        td.point((random.randrange(W), random.randrange(H)), fill=(255, 245, 220, random.randrange(2, 8)))
    base.alpha_composite(texture)

    noise = Image.effect_noise((W, H), 18).convert("L")
    noise_rgba = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    noise_rgba.putalpha(noise.point(lambda v: int(v * 0.032)))
    base.alpha_composite(noise_rgba)

    vignette = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vignette)
    for i in range(58):
        inset = i * 10
        vd.rectangle((inset, inset, W - inset, H - inset), outline=int(3 + i * 1.1), width=12)
    black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    transparent = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    base.alpha_composite(Image.composite(black, transparent, vignette.filter(ImageFilter.GaussianBlur(80))))
    return base


def draw_frame(base):
    draw = ImageDraw.Draw(base)
    f = 58
    draw.rectangle((f, f, W - f, H - f), outline=(*FRAME, 130), width=2)
    draw.rectangle((f + 10, f + 10, W - f - 10, H - f - 10), outline=(*FRAME, 32), width=1)
    draw.rectangle((f + 12, f + 12, W - f - 12, H - f - 12), outline=(*FRAME, 58), width=1)
    for y in (f, H - f):
        draw.line((W / 2 - 90, y, W / 2 + 90, y), fill=(*FRAME, 200), width=2)


def draw_header(base, label, accent):
    draw = ImageDraw.Draw(base)
    draw_tracked(draw, W / 2, 172, "THE MIRROR HALL", font(FONT_SERIF, 27), (*FRAME, 255), 11)
    draw.line((W / 2 - 150, 205, W / 2 + 150, 205), fill=(*FRAME, 150), width=1)
    draw_tracked(draw, W / 2, 262, label.upper(), font(FONT_SERIF, 22), (*CREAM, 185), 12)
    draw.line((W / 2 - 62, 284, W / 2 + 62, 284), fill=(*accent, 190), width=2)


def draw_title(base, main, sub):
    draw = ImageDraw.Draw(base)
    title_font, title_lines, title_size = fit_lines(main.upper(), FONT_BOLD, 124, 68, 1280, 3)
    line_h = int(title_size * 0.93)
    start = 410
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    y = start
    for line in title_lines:
        draw_tracked_mask(md, W / 2, y, line, title_font, -2)
        y += line_h
    main_end = y - line_h + int(title_size * 0.28)

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.putalpha(mask.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.5)))
    base.alpha_composite(shadow, (0, 7))

    grad = Image.new("RGB", (W, H), GOLD_DARK)
    grad.paste(vertical_gradient(W, 560, GOLD_LIGHT, GOLD_DARK), (0, 250))
    grad_rgba = grad.convert("RGBA")
    grad_rgba.putalpha(mask)
    base.alpha_composite(grad_rgba)

    sub_end = main_end
    if sub:
        sub_font, sub_lines, sub_size = fit_lines(sub, FONT_ITALIC, 58, 34, 1160, 3)
        sub_h = int(sub_size * 1.22)
        sub_start = main_end + 42
        sub_end = draw_lines(draw, sub_lines, sub_font, W / 2, sub_start, sub_h, (*CREAM, 220))
        sub_end -= sub_h

    oy = sub_end + 36
    draw.line((W / 2 - 185, oy, W / 2 - 28, oy), fill=(*FRAME, 140), width=1)
    draw.line((W / 2 + 28, oy, W / 2 + 185, oy), fill=(*FRAME, 140), width=1)
    d = 8
    draw.polygon([(W / 2, oy - d), (W / 2 + d, oy), (W / 2, oy + d), (W / 2 - d, oy)], fill=(*FRAME, 210))
    return oy + 30


def draw_footer(base, accent, quote=None):
    draw = ImageDraw.Draw(base)
    if quote:
        qf = font(FONT_ITALIC, 32)
        draw.text((W / 2, 1950), quote, font=qf, fill=(*CREAM, 200), anchor="ms")
    draw.line((W / 2 - 190, 2140, W / 2 + 190, 2140), fill=(*FRAME, 130), width=1)
    draw_tracked(draw, W / 2, 2192, "A NOVEL OF NAMES AND POWER", font(FONT_SERIF, 19), (*FRAME, 180), 8)
    draw.line((W / 2 - 36, 2216, W / 2 + 36, 2216), fill=(*accent, 150), width=1)
