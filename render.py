#!/usr/bin/env python3
"""Render today's front page: six photo headlines + ALSO TODAY briefs.

Layout follows the classic broadsheet look — big serif masthead, black
date band, a 3x2 grid of photo cards, a red briefs band and two columns
of one-line briefs. Photos come from a single generated 3x2 sheet kept
in assets/ (build-time only); the page itself is drawn with PIL so every
letter is exact. Output is entry.png, exactly 1024x1024, under 1 MiB.
"""
import json
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
PAPER = (246, 243, 236)
INK = (18, 18, 18)
RED = (176, 22, 22)
GREY = (90, 88, 82)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_font(draw, text, path, start, max_w, min_size=20):
    """Largest font size (<= start) whose single line fits max_w."""
    size = start
    while size > min_size:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return font(path, min_size)


def load_photos():
    """Crop the six cells out of the generated 3x2 sheet, as greyscale."""
    sheet_path = None
    assets = os.path.join(HERE, "assets")
    for name in sorted(os.listdir(assets)):
        if (name.startswith("media-generation-headline-photos-grid")
                and name.rsplit(".", 1)[-1].lower()
                in ("webp", "png", "jpg", "jpeg")):
            sheet_path = os.path.join(assets, name)
    sheet = Image.open(sheet_path).convert("RGB")
    sw, sh = sheet.size
    cells = []
    inset = 12
    for row in range(2):
        for col in range(3):
            x0 = col * sw // 3 + inset
            x1 = (col + 1) * sw // 3 - inset
            y0 = row * sh // 2 + inset
            y1 = (row + 1) * sh // 2 - inset
            cell = sheet.crop((x0, y0, x1, y1)).convert("L")
            cell = ImageOps.autocontrast(cell, cutoff=1)
            cells.append(cell)
    return cells


def photo_cover(cell, tw, th):
    """Centre-crop (biased a touch upward) a cell to tw x th and resize."""
    cw, ch = cell.size
    target = tw / th
    if cw / ch > target:
        nw = int(ch * target)
        x0 = (cw - nw) // 2
        box = (x0, 0, x0 + nw, ch)
    else:
        nh = int(cw / target)
        y0 = int((ch - nh) * 0.38)
        box = (0, y0, cw, y0 + nh)
    return cell.crop(box).resize((tw, th), Image.LANCZOS)


def draw_briefs(draw, briefs, x, y, col_w, box_h):
    """Two wrapped lines per brief at most; shrink the font until it fits."""
    size = 13
    while size >= 10:
        fb = font(SANS_B, size)
        fr = font(SERIF, size)
        lh = size + 3
        total = 0
        wrapped = []
        for title, tail in briefs:
            text = title + " — " + tail
            lines = wrap(draw, text, fr, col_w)
            # bold the title part by drawing segments per line is overkill;
            # briefs read fine in serif with the title in caps.
            lines = lines[:2]
            wrapped.append(lines)
            total += len(lines) * lh + 3
        if total <= box_h:
            break
        size -= 1
    cy = y
    for lines in wrapped:
        for ln in lines:
            draw.text((x, cy), ln, font=fr, fill=INK)
            cy += lh
        cy += 3
    return cy


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    photos = load_photos()

    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    margin = 30
    inner_w = W - 2 * margin

    # Masthead
    mast = fit_font(draw, "THE WORLD IN ONE DAY", SERIF_B, 74, inner_w)
    draw.text((W // 2, 16), "THE WORLD IN ONE DAY", font=mast,
              fill=INK, anchor="ma")
    y = 16 + mast.size + 14
    draw.line([(margin, y), (W - margin, y)], fill=INK, width=3)
    y += 8

    # Date band
    band_h = 38
    draw.rectangle([margin, y, W - margin, y + band_h], fill=INK)
    df = font(SANS_B, 21)
    draw.text((W // 2, y + band_h // 2), data["date_line"], font=df,
              fill=(255, 255, 255), anchor="mm")
    y += band_h + 14

    # Headline grid: 3 columns x 2 rows of photo cards
    gutter = 16
    col_w = (inner_w - 2 * gutter) // 3
    photo_h = 118
    hf = font(SERIF_B, 20)
    sf = font(SERIF, 13)
    grid_top = y
    card_h = 0
    cards = []
    for i, story in enumerate(data["headlines"]):
        hl = wrap(draw, story["title"], hf, col_w)[:3]
        sl = wrap(draw, story["summary"], sf, col_w)[:3]
        h = photo_h + 6 + len(hl) * 23 + 2 + len(sl) * 16
        cards.append((hl, sl, h))
        card_h = max(card_h, h)
    for i, story in enumerate(data["headlines"]):
        r, c = divmod(i, 3)
        x = margin + c * (col_w + gutter)
        cy = grid_top + r * (card_h + 12)
        img.paste(photo_cover(photos[i], col_w, photo_h), (x, cy))
        cy += photo_h + 6
        hl, sl, _ = cards[i]
        for ln in hl:
            draw.text((x, cy), ln, font=hf, fill=INK)
            cy += 23
        cy += 2
        for ln in sl:
            draw.text((x, cy), ln, font=sf, fill=(40, 40, 40))
            cy += 16
        if c < 2:
            vx = x + col_w + gutter // 2
            draw.line([(vx, grid_top + r * (card_h + 12) + 2),
                       (vx, grid_top + r * (card_h + 12) + card_h - 4)],
                      fill=(160, 156, 148), width=1)
    y = grid_top + 2 * card_h + 12 + 12

    # ALSO TODAY band
    draw.rectangle([margin, y, W - margin, y + 34], fill=RED)
    bf = font(SANS_B, 20)
    draw.text((W // 2, y + 17), "ALSO TODAY", font=bf,
              fill=(255, 255, 255), anchor="mm")
    y += 34 + 10

    # Briefs in two columns with a centre rule
    footer_h = 34
    box_h = H - y - footer_h - 8
    half = (len(data["briefs"]) + 1) // 2
    colw = (inner_w - 24) // 2
    draw_briefs(draw, data["briefs"][:half], margin, y, colw, box_h)
    draw_briefs(draw, data["briefs"][half:], margin + colw + 24, y,
                colw, box_h)
    mid_x = margin + colw + 12
    draw.line([(mid_x, y + 2), (mid_x, y + box_h - 2)],
              fill=(160, 156, 148), width=1)

    # Footer
    fy = H - footer_h
    draw.line([(margin, fy), (W - margin, fy)], fill=INK, width=2)
    ff = font(SANS_B, 11)
    draw.text((W // 2, fy + 17), data["footer"], font=ff, fill=GREY,
              anchor="mm")

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    if os.path.getsize(out) > 1_000_000:
        img.quantize(colors=192, method=Image.MEDIANCUT).save(
            out, optimize=True)
    print("entry.png", img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
