#!/usr/bin/env python3
"""Draw the 4 December 2026 front page: one PNG that sums up the day.

Usage, from the repository root:

    python3 draw.py

It writes ``entry.png`` (1024 by 1024 pixels, under 1 MiB) next to this
file. The picture is a newspaper front page: a masthead, one lead story,
five more stories in cards, and two lighter items in the footer. Every
mark on it is a Pillow shape or a line of DejaVu text, so there is no
photograph, no download and no network call anywhere in the build, and
running the script twice writes the same bytes twice.

The six stories are the day's news as first reported on Friday
4 December 2026:

* Lead — the drone war reaches its peak: Ukraine sends 900+ drones
  toward Russia, Russia says it shot down 1,200, on the third day
  running of strikes.
* India — the Rajya Sabha passes the women's reservation and
  delimitation bills, 177 votes to 65.
* The United Nations appeals for $2.8 billion against famine in the
  Horn of Africa.
* The strongest El Nino on record is set to peak in December-January.
* A magnitude 5.5 earthquake shakes Turkey's Corum province.
* D Gukesh draws Game 7 against Javokhir Sindarov at the World Chess
  Championship in Geneva.
"""

import math

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
PAPER = (250, 246, 238)
INK = (26, 26, 26)
GREY = (90, 90, 90)
NAVY = (15, 42, 68)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
RULE = (212, 205, 190)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    """Load one DejaVu face at the requested size."""
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, face, width):
    """Split text into the fewest lines that each fit inside width."""
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=face) <= width:
            current = trial
        elif current:
            lines.append(current)
            current = word
        else:
            current = word
    if current:
        lines.append(current)
    return lines


def fit_single(draw, text, path, start, width, smallest=12):
    """Biggest face at which text still fits on one line."""
    size = start
    while size > smallest:
        face = font(path, size)
        if draw.textlength(text, font=face) <= width:
            return face
        size -= 2
    return font(path, smallest)


def fit_block(draw, text, path, start, width, max_lines, smallest=12):
    """Biggest face at which text wraps to at most max_lines lines."""
    size = start
    while size > smallest:
        face = font(path, size)
        if len(wrap_text(draw, text, face, width)) <= max_lines:
            return face, wrap_text(draw, text, face, width)
        size -= 2
    face = font(path, smallest)
    return face, wrap_text(draw, text, face, width)


# --- Pictograms: one small line drawing per story. -----------------------

def glyph_drone(d, cx, cy, r, colour):
    """Quadcopter inside a radar ring: the drone war."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=colour, width=3)
    d.arc([cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55],
          200, 340, fill=colour, width=3)
    body = r * 0.34
    d.rectangle([cx - body, cy - body * 0.6, cx + body, cy + body * 0.6],
                outline=colour, width=4)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        ax, ay = cx + sx * r * 0.62, cy + sy * r * 0.62
        d.ellipse([ax - r * 0.16, ay - r * 0.16, ax + r * 0.16,
                   ay + r * 0.16], outline=colour, width=3)
        d.line([cx + sx * body, cy + sy * body * 0.6, ax, ay],
               fill=colour, width=3)
        d.line([ax - r * 0.3, ay, ax + r * 0.3, ay], fill=colour, width=3)


def glyph_parliament(d, cx, cy, r, colour):
    """Dome and columns: India's parliament bills."""
    d.polygon([(cx - r * 0.85, cy - r * 0.35), (cx, cy - r * 0.95),
               (cx + r * 0.85, cy - r * 0.35)], outline=colour, width=4)
    d.ellipse([cx - r * 0.22, cy - r * 1.15, cx + r * 0.22, cy - r * 0.72],
              outline=colour, width=3)
    d.line([cx - r * 0.85, cy - r * 0.35, cx + r * 0.85, cy - r * 0.35],
           fill=colour, width=4)
    for i in (-2, -1, 0, 1, 2):
        x = cx + i * r * 0.34
        d.line([x, cy - r * 0.3, x, cy + r * 0.55], fill=colour, width=4)
    d.line([cx - r * 0.95, cy + r * 0.55, cx + r * 0.95, cy + r * 0.55],
           fill=colour, width=4)
    d.line([cx - r, cy + r * 0.8, cx + r, cy + r * 0.8], fill=colour, width=4)


def glyph_bowl(d, cx, cy, r, colour):
    """A bowl of grain with a stalk rising: the famine appeal."""
    d.arc([cx - r * 0.7, cy - r * 0.1, cx + r * 0.7, cy + r * 1.1],
          0, 180, fill=colour, width=4)
    d.line([cx - r * 0.7, cy - r * 0.1, cx + r * 0.7, cy - r * 0.1],
           fill=colour, width=4)
    d.line([cx, cy - r * 0.1, cx, cy - r * 0.85], fill=colour, width=4)
    for angle in (35, 90, 145):
        a = math.radians(angle)
        gx = cx + r * 0.55 * math.cos(a)
        gy = cy - r * 0.1 - r * 0.55 * math.sin(a)
        d.ellipse([gx - r * 0.14, gy - r * 0.14, gx + r * 0.14,
                   gy + r * 0.14], fill=colour)


def glyph_sun(d, cx, cy, r, colour):
    """A blazing sun above two waves: the record El Nino."""
    d.ellipse([cx - r * 0.42, cy - r * 0.72, cx + r * 0.42, cy + r * 0.12],
              outline=colour, width=4)
    for angle in range(0, 360, 30):
        a = math.radians(angle)
        x1 = cx + r * 0.55 * math.cos(a)
        y1 = cy - r * 0.3 + r * 0.55 * math.sin(a)
        x2 = cx + r * 0.8 * math.cos(a)
        y2 = cy - r * 0.3 + r * 0.8 * math.sin(a)
        d.line([x1, y1, x2, y2], fill=colour, width=3)
    for dy in (r * 0.45, r * 0.72):
        d.arc([cx - r, cy + dy - r * 0.22, cx - r * 0.08,
               cy + dy + r * 0.22], 0, 180, fill=colour, width=3)
        d.arc([cx + r * 0.08, cy + dy - r * 0.22, cx + r,
               cy + dy + r * 0.22], 0, 180, fill=colour, width=3)


def glyph_quake(d, cx, cy, r, colour):
    """A seismograph trace over cracked ground: the Corum quake."""
    trace = [(cx - r, cy - r * 0.1), (cx - r * 0.62, cy - r * 0.1),
             (cx - r * 0.42, cy - r * 0.75), (cx - r * 0.2, cy + r * 0.55),
             (cx, cy - r * 0.85), (cx + r * 0.22, cy + r * 0.5),
             (cx + r * 0.45, cy - r * 0.55), (cx + r * 0.65, cy - r * 0.1),
             (cx + r, cy - r * 0.1)]
    d.line(trace, fill=colour, width=4, joint="curve")
    d.line([(cx - r * 0.7, cy + r * 0.85), (cx - r * 0.25, cy + r * 0.6),
            (cx + r * 0.1, cy + r * 0.9), (cx + r * 0.55, cy + r * 0.65),
            (cx + r * 0.95, cy + r * 0.9)], fill=colour, width=3)


def glyph_chess(d, cx, cy, r, colour):
    """A chessboard with a knight: Gukesh's Game 7 draw."""
    cell = r * 0.42
    x0, y0 = cx - cell * 2, cy - cell * 2
    for row in range(4):
        for col in range(4):
            if (row + col) % 2 == 0:
                d.rectangle([x0 + col * cell, y0 + row * cell,
                             x0 + (col + 1) * cell, y0 + (row + 1) * cell],
                            fill=colour)
    d.rectangle([x0, y0, x0 + cell * 4, y0 + cell * 4], outline=colour,
                width=3)
    kx, ky = cx + r * 0.55, cy - r * 0.55
    d.ellipse([kx - r * 0.3, ky - r * 0.3, kx + r * 0.3, ky + r * 0.3],
              fill=colour)
    d.polygon([(kx - r * 0.3, ky + r * 0.2), (kx + r * 0.3, ky + r * 0.2),
               (kx + r * 0.42, ky + r * 0.75), (kx - r * 0.42, ky + r * 0.75)],
              fill=colour)


GLYPHS = {
    "drone": glyph_drone,
    "parliament": glyph_parliament,
    "bowl": glyph_bowl,
    "sun": glyph_sun,
    "quake": glyph_quake,
    "chess": glyph_chess,
}


# --- The day's stories. ---------------------------------------------------

LEAD = {
    "headline": "DRONE WAR PEAKS OVER RUSSIA",
    "body": ("Ukraine launches 900+ drones at Russia, which says it shot "
             "down 1,200, on the third straight day of strikes."),
    "tag": "UKRAINE  ·  RUSSIA",
    "accent": (14, 124, 107),
    "glyph": "drone",
}

CARDS = [
    {
        "headline": "INDIA PASSES WOMEN'S RESERVATION BILLS",
        "body": ("The Rajya Sabha votes 177 to 65 for the reservation and "
                 "delimitation bills."),
        "accent": (43, 94, 167),
        "glyph": "parliament",
    },
    {
        "headline": "UN SEEKS $2.8BN TO FIGHT FAMINE",
        "body": ("Guterres appeals for the Horn of Africa as hunger and "
                 "malnutrition spread."),
        "accent": (176, 58, 46),
        "glyph": "bowl",
    },
    {
        "headline": "STRONGEST EL NINO EVER SET TO PEAK",
        "body": ("The UN warns the record event will peak in December and "
                 "January."),
        "accent": (183, 121, 31),
        "glyph": "sun",
    },
    {
        "headline": "MAGNITUDE 5.5 QUAKE HITS TURKEY",
        "body": ("The tremor strikes Corum province in the country's "
                 "central region."),
        "accent": (59, 74, 90),
        "glyph": "quake",
    },
    {
        "headline": "GUKESH DRAWS GAME 7 IN GENEVA",
        "body": ("The world champion holds Sindarov at the World Chess "
                 "Championship."),
        "accent": (46, 125, 50),
        "glyph": "chess",
    },
]

FOOTER = ("Also: Bad Bunny tops Spotify Wrapped for a fifth year  ·  "
          "South Korea ex-first lady's jail term upheld")


def story_card(d, x, y, w, h, story):
    """One card: coloured strip, pictogram, headline, short body text.

    The headline and body step down in size until the whole block fits
    inside the card, so no text ever spills past the card's bottom edge.
    """
    accent = story["accent"]
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=RULE, width=2)
    d.rectangle([x, y, x + w, y + 8], fill=accent)
    GLYPHS[story["glyph"]](d, x + w // 2, y + 62, 32, accent)
    top = y + 112
    bottom = y + h - 12
    for head_size, body_size in [(26, 20), (25, 19), (24, 19), (24, 18),
                                 (22, 18), (22, 17), (20, 16)]:
        head_face, head_lines = fit_block(
            d, story["headline"], SANS_B, head_size, w - 36, 2)
        body_face, body_lines = fit_block(
            d, story["body"], SANS_R, body_size, w - 36, 3)
        block = (len(head_lines) * (head_face.size + 6) - 6 + 8
                 + len(body_lines) * (body_face.size + 5) - 5)
        if top + block <= bottom:
            break
    ty = top
    for line in head_lines:
        d.text((x + w // 2, ty), line, font=head_face, fill=INK, anchor="ma")
        ty += head_face.size + 6
    ty += 8
    for line in body_lines:
        d.text((x + w // 2, ty), line, font=body_face, fill=GREY,
               anchor="ma")
        ty += body_face.size + 5


def draw_lead(d, x, y, w, h):
    """The big lead box: headline, body, tag, and a large pictogram."""
    accent = LEAD["accent"]
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=RULE, width=2)
    d.rectangle([x, y, x + w, y + 8], fill=accent)
    GLYPHS[LEAD["glyph"]](d, x + w - 110, y + h // 2 + 4, 78, accent)
    head_face = fit_single(d, LEAD["headline"], SERIF, 46, 660)
    d.text((x + 28, y + 52), LEAD["headline"], font=head_face, fill=INK,
           anchor="lm")
    body_face = font(SANS_R, 22)
    for i, line in enumerate(wrap_text(d, LEAD["body"], body_face, 660)):
        d.text((x + 28, y + 118 + i * 32), line, font=body_face, fill=GREY,
               anchor="lm")
    tag_face = font(SANS_B, 17)
    d.text((x + 28, y + 208), LEAD["tag"], font=tag_face, fill=accent,
           anchor="lm")


def build():
    """Assemble the whole front page and return the image."""
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead.
    d.rectangle([0, 0, PAGE, 150], fill=NAVY)
    title_face = fit_single(d, "THE WORLD IN ONE DAY", SERIF, 64, PAGE - 80)
    d.text((PAGE // 2, 56), "THE WORLD IN ONE DAY", font=title_face,
           fill=WHITE, anchor="mm")
    date_face = font(SANS_B, 29)
    d.text((PAGE // 2, 116), "FRIDAY  ·  4 DECEMBER 2026", font=date_face,
           fill=GOLD, anchor="mm")

    # Lead story, then the five cards in two rows.
    draw_lead(d, 40, 170, 944, 250)
    story_card(d, 40, 440, 304, 240, CARDS[0])
    story_card(d, 360, 440, 304, 240, CARDS[1])
    story_card(d, 680, 440, 304, 240, CARDS[2])
    story_card(d, 40, 700, 464, 240, CARDS[3])
    story_card(d, 520, 700, 464, 240, CARDS[4])

    # Footer: two lighter items from the day.
    foot_face = font(SANS_R, 18)
    d.text((PAGE // 2, 968), FOOTER, font=foot_face, fill=GREY, anchor="mm")
    return img


def main():
    build().save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
