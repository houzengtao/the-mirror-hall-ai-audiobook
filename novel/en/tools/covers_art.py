from PIL import ImageDraw

GOLD = (216, 185, 111, 235)
SOFT = (216, 185, 111, 110)
FAINT = (216, 185, 111, 55)


def afill(accent, alpha=62):
    return (*accent, alpha)


def aline(accent, alpha=220):
    return (*accent, alpha)


def line(d, pts, fill=GOLD, width=3):
    d.line(pts, fill=fill, width=width, joint="curve")


def rect(d, box, outline=GOLD, width=3, fill=None, radius=None):
    if radius:
        d.rounded_rectangle(box, radius=radius, outline=outline, width=width, fill=fill)
    else:
        d.rectangle(box, outline=outline, width=width, fill=fill)


def ellipse(d, box, outline=GOLD, width=3, fill=None):
    d.ellipse(box, outline=outline, width=width, fill=fill)


def poly(d, pts, outline=GOLD, width=3, fill=None):
    if fill is not None:
        d.polygon(pts, fill=fill)
    if outline is not None:
        d.line(pts + [pts[0]], fill=outline, width=width, joint="curve")


def dot(d, xy, r=5, fill=GOLD):
    x, y = xy
    d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def bust(d, cx, top, accent, head_r=38, shoulder_w=100, shoulder_h=125):
    """Head-and-shoulders silhouette, used instead of stick figures."""
    d.ellipse((cx - head_r, top, cx + head_r, top + head_r * 2),
              fill=afill(accent, 62), outline=GOLD, width=4)
    neck_top = top + head_r * 2 - 6
    d.rectangle((cx - 15, neck_top, cx + 15, neck_top + 44), fill=afill(accent, 62))
    base_y = top + head_r * 2 + shoulder_h
    pts = [
        (cx - shoulder_w, base_y),
        (cx - int(shoulder_w * 0.76), top + head_r * 2 + 14),
        (cx - 18, top + head_r * 2 + 2),
        (cx + 18, top + head_r * 2 + 2),
        (cx + int(shoulder_w * 0.76), top + head_r * 2 + 14),
        (cx + shoulder_w, base_y),
    ]
    poly(d, pts, outline=GOLD, width=4, fill=afill(accent, 50))


def window_grid(d, box, cols, rows, color=SOFT, width=1):
    x0, y0, x1, y1 = box
    for i in range(1, cols):
        x = x0 + (x1 - x0) * i / cols
        d.line((x, y0, x, y1), fill=color, width=width)
    for j in range(1, rows):
        y = y0 + (y1 - y0) * j / rows
        d.line((x0, y, x1, y), fill=color, width=width)
