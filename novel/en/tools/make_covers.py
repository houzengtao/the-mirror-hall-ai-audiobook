from pathlib import Path
import argparse
import json

from PIL import Image, ImageDraw, ImageFilter, ImageOps

import covers_style as S
from covers_motifs import render_motif

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "source"
OUT = ROOT / "covers"

PALETTES = {
    "gold": (176, 138, 62),
    "rust": (168, 80, 58),
    "crimson": (140, 48, 56),
    "steel": (78, 98, 122),
    "slate": (90, 100, 110),
    "ice": (120, 146, 150),
    "amber": (190, 140, 54),
    "copper": (176, 106, 64),
    "wine": (112, 48, 64),
    "rose": (156, 82, 92),
    "green": (64, 112, 82),
    "navy": (54, 74, 104),
    "sepia": (132, 102, 62),
    "blue": (62, 96, 140),
    "red": (158, 48, 44),
    "ink": (72, 76, 82),
}

SPECS = {
    "00": ("boardroom", "amber"),
    "01": ("brick_cradle", "rust"),
    "02": ("skyline", "rust"),
    "03": ("gate", "steel"),
    "04": ("broken_column", "crimson"),
    "05": ("academy", "slate"),
    "06": ("mirror", "ice"),
    "07": ("ledger", "crimson"),
    "08": ("house", "amber"),
    "09": ("trucks", "rust"),
    "10": ("skyline", "copper"),
    "11": ("tower", "gold"),
    "12": ("chess", "steel"),
    "13": ("hotel", "wine"),
    "14": ("mirror_hall", "gold"),
    "15": ("newspaper", "ink"),
    "16": ("throne", "ice"),
    "17": ("ring", "rose"),
    "18": ("chips", "green"),
    "19": ("tape", "sepia"),
    "20": ("throne", "crimson"),
    "21": ("tower", "gold"),
    "22": ("helicopter", "steel"),
    "23": ("boardroom", "slate"),
    "24": ("boardroom", "amber"),
    "25": ("newspaper", "rose"),
    "26": ("ring", "rose"),
    "27": ("chips", "green"),
    "28": ("yacht", "navy"),
    "29": ("knife_table", "steel"),
    "30": ("clock", "slate"),
    "31": ("contract", "gold"),
    "32": ("bricks", "rust"),
    "33": ("stage", "rose"),
    "34": ("bed", "wine"),
    "35": ("camera", "steel"),
    "36": ("film_edit", "crimson"),
    "37": ("desk_lamp", "amber"),
    "38": ("contract", "steel"),
    "39": ("lobby", "gold"),
    "40": ("wall", "crimson"),
    "41": ("escalator", "gold"),
    "42": ("podium", "crimson"),
    "43": ("podium", "rust"),
    "44": ("podium", "gold"),
    "45": ("golden_image", "crimson"),
    "46": ("map", "red"),
    "47": ("podium", "steel"),
    "48": ("boardroom", "slate"),
    "49": ("ballot", "blue"),
    "50": ("net", "steel"),
    "51": ("gavel", "gold"),
    "52": ("window", "ice"),
    "53": ("single_light", "amber"),
    "54": ("podium", "crimson"),
    "55": ("mugshot", "steel"),
    "56": ("fist", "crimson"),
    "57": ("mirror", "gold"),
}


def load_titles():
    rows = []
    for p in sorted(SOURCE.glob("*.annotated.txt")):
        first = p.read_text(encoding="utf-8").splitlines()[0]
        rows.append((p.name[:2], first.split("|", 1)[1].strip()))
    return rows


def split_title(title):
    if " — " in title:
        label, rest = title.split(" — ", 1)
    elif " - " in title:
        label, rest = title.split(" - ", 1)
    else:
        label, rest = "", title
    parts = [p.strip() for p in rest.split(";")]
    main = parts[0]
    sub = parts[1] if len(parts) > 1 else ""
    return label.strip(), main, sub


def fit_art(art, max_w=1120, max_h=980, center=(800, 1450), max_upscale=1.65):
    bbox = art.getbbox()
    if not bbox:
        return art
    cropped = art.crop(bbox)
    scale = min(max_w / cropped.width, max_h / cropped.height, max_upscale)
    new_w = max(1, int(cropped.width * scale))
    new_h = max(1, int(cropped.height * scale))
    resized = cropped.resize((new_w, new_h), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    out.alpha_composite(resized, (center[0] - new_w // 2, center[1] - new_h // 2))
    return out


def make_cover(num, title, motif, accent_key, quote=None):
    accent = PALETTES[accent_key]
    label, main, sub = split_title(title)
    seed = int(num) + 17

    base = S.build_background(accent, seed)
    S.draw_frame(base)
    S.draw_header(base, label, accent)
    S.draw_title(base, main, sub)

    center_y = 1400 if quote else 1450
    base.alpha_composite(S.radial_glow((1350, 1050), accent, 32), (125, 900))

    art = fit_art(render_motif(motif, accent, seed), center=(800, center_y))
    glow = art.filter(ImageFilter.GaussianBlur(7))
    base.alpha_composite(glow)
    base.alpha_composite(art)

    S.draw_footer(base, accent, quote)

    png = OUT / f"{num}_{label.lower().replace(' ', '_')}.png"
    jpg = png.with_suffix(".jpg")
    base.convert("RGB").save(png, "PNG")
    base.convert("RGB").save(jpg, "JPEG", quality=95, subsampling=0)
    return png, jpg


def make_contact_sheet(items):
    cols = 5
    tw, th = 260, 390
    gap_x, gap_y = 30, 74
    pad = 40
    header_h = 130
    rows = (len(items) + cols - 1) // cols
    width = pad * 2 + cols * tw + (cols - 1) * gap_x
    height = header_h + pad * 2 + rows * (th + gap_y)
    sheet = Image.new("RGB", (width, height), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    f_head = S.font(S.FONT_SERIF, 30)
    f_sub = S.font(S.FONT_SERIF, 15)
    f_num = S.font(S.FONT_BOLD, 15)
    f_title = S.font(S.FONT_SERIF, 13)

    d.text((pad, 42), "THE MIRROR HALL", font=f_head, fill=(216, 192, 138))
    d.text((pad, 86), "CHAPTER COVERS  ·  58 UNITS", font=f_sub, fill=(232, 216, 180))
    d.line((pad, 112, width - pad, 112), fill=(216, 192, 138), width=1)

    for i, (num, title, png) in enumerate(items):
        r, c = divmod(i, cols)
        x = pad + c * (tw + gap_x)
        y = header_h + pad + r * (th + gap_y)
        im = Image.open(png).convert("RGB")
        im = ImageOps.fit(im, (tw, th), method=Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        d.rectangle((x, y, x + tw - 1, y + th - 1), outline=(216, 192, 138))
        label, main, sub = split_title(title)
        d.text((x, y + th + 10), f"{num}  {label.upper()}", font=f_num, fill=(216, 192, 138))
        lines = S.wrap_text(d, main, f_title, tw)
        for j, line in enumerate(lines[:2]):
            d.text((x, y + th + 31 + j * 17), line, font=f_title, fill=(232, 216, 180))
    out = OUT / "contact_sheet.jpg"
    sheet.save(out, "JPEG", quality=92, subsampling=0)
    return out


def write_manifest(rows):
    data = []
    for num, title in rows:
        label, main, sub = split_title(title)
        motif, accent_key = SPECS[num]
        stem = f"{num}_{label.lower().replace(' ', '_')}"
        data.append({
            "num": num,
            "label": label,
            "title": title,
            "main": main,
            "sub": sub,
            "motif": motif,
            "palette": accent_key,
            "png": f"{stem}.png",
            "jpg": f"{stem}.jpg",
        })
    out = OUT / "manifest.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated unit numbers, e.g. 02,03")
    ap.add_argument("--force", action="store_true", help="overwrite existing covers")
    args = ap.parse_args()

    wanted = set(args.only.split(",")) if args.only else None
    rows = load_titles()
    made = []
    for num, title in rows:
        if wanted and num not in wanted:
            continue
        motif, accent_key = SPECS[num]
        png = OUT / f"{num}_{split_title(title)[0].lower().replace(' ', '_')}.png"
        # Unit 01 has a hand-made cover; leave it in place for full-series runs.
        if num == "01" and not wanted and png.exists():
            made.append((num, title, png))
            continue
        if png.exists() and not args.force:
            made.append((num, title, png))
            continue
        quote = "“Big hands can hold on to things.”" if num == "01" else None
        p, _ = make_cover(num, title, motif, accent_key, quote=quote)
        made.append((num, title, p))
        print("wrote", p.name)

    manifest = write_manifest(rows)
    print("wrote", manifest.name)
    if not wanted:
        sheet = make_contact_sheet(made)
        print("wrote", sheet.name)


if __name__ == "__main__":
    main()
