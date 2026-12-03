#!/usr/bin/env python3
"""Render entry.png: a one-page newspaper front that sums up the world news
of Friday 4 December 2026.

Run from the repository root:

    python3 draw.py

Writes entry.png (1024x1024, under 1 MiB). Everything is drawn from shapes
and text with Pillow: no photo, no network, no external asset beyond the
DejaVu fonts shipped with the system. The output is deterministic: the same
bytes on every run.

Stories (all first reported on 4 December 2026):
  1. The drone war peaks: Ukraine launches 900+ drones at Russia while
     Russia says it shot down 1,200, on the third straight day of strikes.
  2. India's Rajya Sabha passes the women's reservation and delimitation
     bills, 177 votes to 65.
  3. The UN appeals for $2.8 billion to fight famine in the Horn of Africa.
  4. The strongest El Nino ever recorded is set to peak in December-January.
  5. A magnitude 5.5 earthquake strikes Turkey's Corum province.
  6. D Gukesh draws Game 7 with Javokhir Sindarov at the World Chess
     Championship in Geneva.
"""

import math

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 246, 238)
INK = (26, 26, 26)
MUTED = (90, 90, 90)
NAVY = (15, 42, 68)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
LINE = (212, 205, 190)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def load(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns the lines that fit inside max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_one_line(draw, text, path, start, max_w, floor=12):
    """The largest font size at which the text fits on a single line."""
    size = start
    while size > floor:
        fnt = load(path, size)
        if draw.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 2
    return load(path, floor)


def fit_lines(draw, text, path, start, max_w, max_lines, floor=12):
    """The largest font size at which the text wraps to at most max_lines."""
    size = start
    while size > floor:
        fnt = load(path, size)
        if len(wrap(draw, text, fnt, max_w)) <= max_lines:
            return fnt, wrap(draw, text, fnt, max_w)
        size -= 2
    fnt = load(path, floor)
    return fnt, wrap(draw, text, fnt, max_w)


# --- Pictograms: small geometric drawings, one per story. ---

def pic_drone(d, cx, cy, r, color):
    """A quadcopter drone over a radar sweep: the drone war."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=3)
    d.arc([cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55],
          200, 340, fill=color, width=3)
    body = r * 0.34
    d.rectangle([cx - body, cy - body * 0.6, cx + body, cy + body * 0.6],
                outline=color, width=4)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        ax, ay = cx + sx * r * 0.62, cy + sy * r * 0.62
        d.ellipse([ax - r * 0.16, ay - r * 0.16, ax + r * 0.16,
                   ay + r * 0.16], outline=color, width=3)
        d.line([cx + sx * body, cy + sy * body * 0.6, ax, ay],
               fill=color, width=3)
        d.line([ax - r * 0.3, ay, ax + r * 0.3, ay], fill=color, width=3)


def pic_parliament(d, cx, cy, r, color):
    """A parliament building with columns and a dome: India's bills."""
    d.polygon([(cx - r * 0.85, cy - r * 0.35), (cx, cy - r * 0.95),
               (cx + r * 0.85, cy - r * 0.35)], outline=color, width=4)
    d.ellipse([cx - r * 0.22, cy - r * 1.15, cx + r * 0.22, cy - r * 0.72],
              outline=color, width=3)
    d.line([cx - r * 0.85, cy - r * 0.35, cx + r * 0.85, cy - r * 0.35],
           fill=color, width=4)
    for i in (-2, -1, 0, 1, 2):
        x = cx + i * r * 0.34
        d.line([x, cy - r * 0.3, x, cy + r * 0.55], fill=color, width=4)
    d.line([cx - r * 0.95, cy + r * 0.55, cx + r * 0.95, cy + r * 0.55],
           fill=color, width=4)
    d.line([cx - r, cy + r * 0.8, cx + r, cy + r * 0.8], fill=color, width=4)


def pic_bowl(d, cx, cy, r, color):
    """A bowl of grain with a rising stalk: the UN famine appeal."""
    d.arc([cx - r * 0.7, cy - r * 0.1, cx + r * 0.7, cy + r * 1.1],
          0, 180, fill=color, width=4)
    d.line([cx - r * 0.7, cy - r * 0.1, cx + r * 0.7, cy - r * 0.1],
           fill=color, width=4)
    d.line([cx, cy - r * 0.1, cx, cy - r * 0.85], fill=color, width=4)
    for ang in (35, 90, 145):
        a = math.radians(ang)
        x1 = cx + r * 0.55 * math.cos(a)
        y1 = cy - r * 0.1 - r * 0.55 * math.sin(a)
        d.ellipse([x1 - r * 0.14, y1 - r * 0.14, x1 + r * 0.14,
                   y1 + r * 0.14], fill=color)


def pic_sun_wave(d, cx, cy, r, color):
    """A blazing sun over a wave: the record El Nino."""
    d.ellipse([cx - r * 0.42, cy - r * 0.72, cx + r * 0.42, cy + r * 0.12],
              outline=color, width=4)
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        x1 = cx + r * 0.55 * math.cos(a)
        y1 = cy - r * 0.3 + r * 0.55 * math.sin(a)
        x2 = cx + r * 0.8 * math.cos(a)
        y2 = cy - r * 0.3 + r * 0.8 * math.sin(a)
        d.line([x1, y1, x2, y2], fill=color, width=3)
    for dy in (r * 0.45, r * 0.72):
        d.arc([cx - r, cy + dy - r * 0.22, cx - r * 0.08,
               cy + dy + r * 0.22], 0, 180, fill=color, width=3)
        d.arc([cx + r * 0.08, cy + dy - r * 0.22, cx + r,
               cy + dy + r * 0.22], 0, 180, fill=color, width=3)


def pic_seismo(d, cx, cy, r, color):
    """A seismograph trace over cracked ground: the Corum quake."""
    pts = [(cx - r, cy - r * 0.1), (cx - r * 0.62, cy - r * 0.1),
           (cx - r * 0.42, cy - r * 0.75), (cx - r * 0.2, cy + r * 0.55),
           (cx, cy - r * 0.85), (cx + r * 0.22, cy + r * 0.5),
           (cx + r * 0.45, cy - r * 0.55), (cx + r * 0.65, cy - r * 0.1),
           (cx + r, cy - r * 0.1)]
    d.line(pts, fill=color, width=4, joint="curve")
    d.line([(cx - r * 0.7, cy + r * 0.85), (cx - r * 0.25, cy + r * 0.6),
            (cx + r * 0.1, cy + r * 0.9), (cx + r * 0.55, cy + r * 0.65),
            (cx + r * 0.95, cy + r * 0.9)], fill=color, width=3)


def pic_chess(d, cx, cy, r, color):
    """A chessboard with a knight's silhouette: Gukesh's Game 7 draw."""
    cell = r * 0.42
    x0, y0 = cx - cell * 2, cy - cell * 2
    for row in range(4):
        for col in range(4):
            if (row + col) % 2 == 0:
                d.rectangle([x0 + col * cell, y0 + row * cell,
                             x0 + (col + 1) * cell, y0 + (row + 1) * cell],
                            fill=color)
    d.rectangle([x0, y0, x0 + cell * 4, y0 + cell * 4], outline=color,
                width=3)
    kx, ky = cx + r * 0.55, cy - r * 0.55
    d.ellipse([kx - r * 0.3, ky - r * 0.3, kx + r * 0.3, ky + r * 0.3],
              fill=color)
    d.polygon([(kx - r * 0.3, ky + r * 0.2), (kx + r * 0.3, ky + r * 0.2),
               (kx + r * 0.42, ky + r * 0.75), (kx - r * 0.42, ky + r * 0.75)],
              fill=color)


def card(d, x, y, w, h, accent, pic, headline, sub):
    """One story card: accent strip, pictogram, headline, subtext.

    The text sizes step down until the whole block fits inside the card,
    so nothing ever spills past the card's bottom edge.
    """
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LINE, width=2)
    d.rectangle([x, y, x + w, y + 8], fill=accent)
    pic(d, x + w // 2, y + 62, 32, accent)
    top = y + 112
    bottom = y + h - 12
    for hsize, ssize in [(26, 20), (25, 19), (24, 19), (24, 18), (22, 18),
                         (22, 17), (20, 16)]:
        hfnt, hlines = fit_lines(d, headline, SANS_BOLD, hsize, w - 36, 2)
        sfnt, slines = fit_lines(d, sub, SANS, ssize, w - 36, 3)
        block = (len(hlines) * (hfnt.size + 6) - 6 + 8
                 + len(slines) * (sfnt.size + 5) - 5)
        if top + block <= bottom:
            break
    ty = top
    for line in hlines:
        d.text((x + w // 2, ty), line, font=hfnt, fill=INK, anchor="ma")
        ty += hfnt.size + 6
    ty += 8
    for line in slines:
        d.text((x + w // 2, ty), line, font=sfnt, fill=MUTED, anchor="ma")
        ty += sfnt.size + 5


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead.
    d.rectangle([0, 0, W, 150], fill=NAVY)
    title_f = fit_one_line(d, "THE WORLD IN ONE DAY", SERIF_BOLD, 64, W - 80)
    d.text((W // 2, 56), "THE WORLD IN ONE DAY", font=title_f, fill=WHITE,
           anchor="mm")
    date_f = load(SANS_BOLD, 29)
    d.text((W // 2, 116), "FRIDAY  ·  4 DECEMBER 2026", font=date_f,
           fill=GOLD, anchor="mm")

    # Lead story: the drone war peaks.
    lx, ly, lw, lh = 40, 170, 944, 250
    d.rectangle([lx, ly, lx + lw, ly + lh], fill=WHITE, outline=LINE,
                width=2)
    d.rectangle([lx, ly, lx + lw, ly + 8], fill=(14, 124, 107))
    pic_drone(d, lx + lw - 110, ly + lh // 2 + 4, 78, (14, 124, 107))
    lead_f = fit_one_line(d, "DRONE WAR PEAKS OVER RUSSIA",
                          SERIF_BOLD, 46, 660)
    d.text((lx + 28, ly + 52), "DRONE WAR PEAKS OVER RUSSIA",
           font=lead_f, fill=INK, anchor="lm")
    sub_f = load(SANS, 22)
    for i, line in enumerate(wrap(
            d, "Ukraine launches 900+ drones at Russia, which says it "
            "shot down 1,200, on the third straight day of strikes.",
            sub_f, 660)):
        d.text((lx + 28, ly + 118 + i * 32), line, font=sub_f, fill=MUTED,
               anchor="lm")
    tag_f = load(SANS_BOLD, 17)
    d.text((lx + 28, ly + 208), "UKRAINE  ·  RUSSIA", font=tag_f,
           fill=(14, 124, 107), anchor="lm")

    # Row one: three cards.
    card(d, 40, 440, 304, 240, (43, 94, 167), pic_parliament,
         "INDIA PASSES WOMEN'S RESERVATION BILLS",
         "The Rajya Sabha votes 177 to 65 for the reservation and "
         "delimitation bills.")
    card(d, 360, 440, 304, 240, (176, 58, 46), pic_bowl,
         "UN SEEKS $2.8BN TO FIGHT FAMINE",
         "Guterres appeals for the Horn of Africa as hunger and "
         "malnutrition spread.")
    card(d, 680, 440, 304, 240, (183, 121, 31), pic_sun_wave,
         "STRONGEST EL NINO EVER SET TO PEAK",
         "The UN warns the record event will peak in December and "
         "January.")

    # Row two: two wide cards.
    card(d, 40, 700, 464, 240, (59, 74, 90), pic_seismo,
         "MAGNITUDE 5.5 QUAKE HITS TURKEY",
         "The tremor strikes Corum province in the country's central "
         "region.")
    card(d, 520, 700, 464, 240, (46, 125, 50), pic_chess,
         "GUKESH DRAWS GAME 7 IN GENEVA",
         "The world champion holds Sindarov at the World Chess "
         "Championship.")

    # Footer: two short items from the day's lighter news.
    foot_f = load(SANS, 18)
    d.text((W // 2, 968),
           "Also: Bad Bunny tops Spotify Wrapped for a fifth year  ·  "
           "South Korea ex-first lady's jail term upheld",
           font=foot_f, fill=MUTED, anchor="mm")

    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
