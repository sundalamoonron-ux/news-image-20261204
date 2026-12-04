#!/usr/bin/env python3
"""news-image-20261204: sum up Friday 4 December 2026's world news in one
image. Pure Python 3.13 standard library: draws a one-page newspaper front
page (1024x1024) with a hand-rolled 5x7 bitmap font and writes it as a PNG
to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png). No network, no
clock, no randomness: the same bytes come out on every run.

Stories (all first reported on Friday 4 December 2026, or happening that day):
  * Kyiv holds a day of mourning after a third straight day of Russian
    daylight strikes; a drone hit the Oasis shopping mall, killing four,
    and at least 33 civilians have died in three days of attacks.
  * The UAE quits the Quad group mediating the war in Sudan.
  * The UN appeals for $2.8 billion to fight hunger in the Horn of Africa.
  * India's parliament passes the women's reservation and delimitation bills.
  * Nvidia's chief Jensen Huang is grilled in the US Senate as the Justice
    Department subpoenas the chipmaker over smuggling inquiries.
  * The UN says the strongest El Nino ever recorded will peak in Dec-Jan.
  * A magnitude 5.5 earthquake strikes Corum province in central Turkey.
Also today: Gukesh draws game 7 of the World Chess Championship, Kim Jong Un
ends his China visit after meeting Xi, a storm floods Gaza's camps killing a
child, and Norway's lawmakers oust the Nobel Peace Prize committee chief.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 229)
INK = (20, 20, 20)
RED = (163, 22, 33)
GREY = (110, 108, 100)
DARK = (38, 38, 44)
SMOKE = (150, 148, 140)
FIRE = (224, 122, 26)
FIRE2 = (240, 178, 60)

# ---------------------------------------------------------------- font -----
# 5x7 bitmap font, drawn by hand for this entry. Each glyph is 7 rows of
# 5 bits, "1" = ink. All text on the page is set in capitals.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
}

# Punctuation, also hand-drawn 5x7.
FONT.update({
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00000", "01100"),
    ",": ("00000", "00000", "00000", "00000", "00000", "01100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "00000", "00000", "00000", "01100", "00000"),
    ";": ("00000", "01100", "00000", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
})

# ------------------------------------------------------------- canvas ------
# A plain RGB canvas: bytearray of W*H*3, drawn pixel by pixel.
buf = bytearray(PAPER[0] for _ in range(W * H * 3))
for _i in range(0, W * H * 3, 3):
    buf[_i] = PAPER[0]
    buf[_i + 1] = PAPER[1]
    buf[_i + 2] = PAPER[2]


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        buf[o] = color[0]
        buf[o + 1] = color[1]
        buf[o + 2] = color[2]


def rect(x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            px(xx, yy, color)


def hline(x, y, w, color, t=1):
    rect(x, y, w, t, color)


def vline(x, y, h, color, t=1):
    rect(x, y, t, h, color)


def char_w(scale):
    return 6 * scale


def text_w(s, scale):
    return len(s) * char_w(scale) - scale if s else 0


def draw_text(x, y, s, scale, color):
    """Draw capitals string s with its top-left corner at (x, y)."""
    cx = x
    for ch in s:
        glyph = FONT.get(ch)
        if glyph is None:
            glyph = FONT["?"]
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += char_w(scale)
    return cx


def draw_centered(y, s, scale, color):
    draw_text((W - text_w(s, scale)) // 2, y, s, scale, color)


def wrap(s, max_w, scale):
    """Greedy word wrap; returns a list of lines that fit max_w pixels."""
    lines = []
    for para in s.split("\n"):
        line = ""
        for word in para.split(" "):
            trial = word if not line else line + " " + word
            if text_w(trial, scale) <= max_w or not line:
                line = trial
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def para(x, y, s, max_w, scale, color, leading=None):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    ld = leading if leading is not None else 7 * scale + 3
    yy = y
    for line in wrap(s, max_w, scale):
        draw_text(x, yy, line, scale, color)
        yy += ld
    return yy

# ---------------------------------------------------------- illustration ---
def draw_lead_picture(x0, y0, w, h):
    """Kyiv at dusk: skyline silhouettes, the struck mall, fire glow and
    smoke rising, a black mourning ribbon in the corner. All rectangles."""
    sky = (56, 62, 80)
    far = (44, 48, 64)
    near = (28, 30, 40)
    rect(x0, y0, w, h, sky)
    # dusk band low on the horizon
    rect(x0, y0 + h - 96, w, 96, (96, 78, 66))
    # far skyline
    for bx, bw, bh in ((0, 46, 118), (52, 30, 88), (88, 58, 132),
                       (152, 36, 96), (194, 52, 124), (252, 30, 84),
                       (288, 48, 112)):
        rect(x0 + bx, y0 + h - 96 - bh, bw, bh + 96, far)
    # near skyline, darker, in front
    for bx, bw, bh in ((18, 40, 84), (120, 44, 104), (210, 38, 76),
                       (268, 52, 96)):
        rect(x0 + bx, y0 + h - 96 - bh, bw, bh + 96, near)
    # the mall: a low wide block, centre-left, roofline broken
    mx, my, mw, mh = x0 + 96, y0 + h - 96 - 54, 150, 54
    rect(mx, my, mw, mh, (88, 84, 78))
    rect(mx + 18, my - 12, 34, 12, (88, 84, 78))
    rect(mx + 96, my - 8, 26, 8, (88, 84, 78))
    # fire glow on the roof
    rect(mx + 30, my - 26, 46, 16, FIRE)
    rect(mx + 40, my - 34, 26, 10, FIRE2)
    rect(mx + 118, my - 18, 20, 10, FIRE)
    # lit windows, some dark
    for wx in range(mx + 8, mx + mw - 10, 18):
        for wy in (my + 10, my + 28):
            px(wx, wy, FIRE2)
            px(wx + 1, wy, FIRE2)
    # smoke plumes rising from the roof
    for sx, sy, sw, sh in ((mx + 38, my - 96, 16, 62),
                           (mx + 68, my - 128, 22, 94),
                           (mx + 114, my - 84, 14, 50)):
        rect(sx, sy, sw, sh, (182, 180, 170))
        rect(sx + 4, sy - 12, sw - 8, 12, (182, 180, 170))
    # street at the bottom
    rect(x0, y0 + h - 22, w, 22, (22, 22, 26))
    # black mourning ribbon, bottom-left corner
    rx, ry = x0 + 12, y0 + h - 66
    for i in range(30):
        rect(rx + i, ry + i // 2, 6, 4, INK)
        rect(rx + 34 - i, ry + i // 2, 6, 4, INK)
    # frame
    hline(x0, y0, w, INK, 2)
    hline(x0, y0 + h - 2, w, INK, 2)
    vline(x0, y0, h, INK, 2)
    vline(x0 + w - 2, y0, h, INK, 2)


# -------------------------------------------------------------- layout -----
def draw_page():
    # outer double border
    hline(8, 8, 1008, INK, 2)
    hline(8, 1014, 1008, INK, 2)
    vline(8, 8, 1008, INK, 2)
    vline(1014, 8, 1008, INK, 2)
    hline(14, 14, 996, INK, 1)
    hline(14, 1008, 996, INK, 1)
    vline(14, 14, 996, INK, 1)
    vline(1009, 14, 996, INK, 1)

    # masthead
    draw_centered(34, "THE WORLD TODAY", 7, INK)
    draw_text(48, 98, "FRIDAY, 4 DECEMBER 2026", 2, INK)
    right = "ONE DAY - ONE PAGE"
    draw_text(W - 48 - text_w(right, 2), 98, right, 2, INK)
    hline(48, 124, 928, INK, 4)
    hline(48, 132, 928, RED, 2)

    # lead story
    draw_text(48, 152, "UKRAINE - WAR IN EUROPE", 2, RED)
    y = 184
    for line in ("KYIV MOURNS", "ITS DEAD AFTER", "A THIRD DAY", "OF STRIKES"):
        draw_text(48, y, line, 5, INK)
        y += 41
    para(48, 360,
         "A RUSSIAN DRONE HIT THE OASIS SHOPPING MALL IN KYIV ON "
         "THURSDAY, KILLING FOUR PEOPLE. AT LEAST 33 CIVILIANS HAVE "
         "DIED IN THREE DAYS OF DAYLIGHT ATTACKS. THE MAYOR DECLARED "
         "FRIDAY A DAY OF MOURNING, AND FLAGS FLY AT HALF-MAST.",
         560, 2, INK)
    draw_lead_picture(640, 146, 336, 294)
    para(640, 448, "THE OASIS MALL IN KYIV AFTER THURSDAY'S STRIKE.",
         336, 2, GREY)

    # divider above the grid
    hline(48, 492, 928, INK, 3)

    stories = [
        ("SUDAN", "UAE QUITS SUDAN PEACE GROUP",
         "ABU DHABI LEAVES THE QUAD MEDIATING THE WAR OVER HOW TO "
         "REACH PEACE."),
        ("AFRICA", "UN SEEKS $2.8BN TO FIGHT HUNGER",
         "APPEAL TO FEED THE HORN OF AFRICA AS FAMINE RISK GROWS."),
        ("INDIA", "WOMEN'S SEATS BILL PASSES",
         "PARLIAMENT CLEARS WOMEN'S RESERVATION AND DELIMITATION "
         "BILLS, 177 VOTES TO 65."),
        ("TECHNOLOGY", "NVIDIA GRILLED IN WASHINGTON",
         "CHIEF JENSEN HUANG FACES THE SENATE AS JUSTICE SUBPOENAS "
         "THE CHIPMAKER."),
        ("CLIMATE", "STRONGEST EL NINO ON RECORD",
         "THE UN SAYS THE RECORD EL NINO WILL PEAK IN DECEMBER AND "
         "JANUARY."),
        ("TURKEY", "QUAKE SHAKES CENTRAL TURKEY",
         "A MAGNITUDE 5.5 TREMOR STRIKES CORUM PROVINCE, OFFICIALS "
         "SAY."),
    ]
    vline(512, 508, 376, INK, 1)
    hline(48, 626, 928, INK, 1)
    hline(48, 752, 928, INK, 1)
    for i, (kicker, head, deck) in enumerate(stories):
        col = i % 2
        row = i // 2
        x = 48 if col == 0 else 528
        y = 508 + row * 126
        draw_text(x, y, kicker, 2, RED)
        yy = y + 22
        for line in wrap(head, 448, 3):
            draw_text(x, yy, line, 3, INK)
            yy += 26
        para(x, yy + 2, deck, 448, 2, INK)

    # also today strip
    hline(48, 900, 928, INK, 3)
    draw_text(48, 914, "ALSO TODAY: GUKESH DRAWS GAME 7 OF THE WORLD CHESS CHAMPIONSHIP", 2, INK)
    draw_text(48, 936, "KIM JONG UN ENDS HIS CHINA VISIT AFTER MEETING XI JINPING", 2, INK)
    draw_text(48, 958, "STORM FLOODS GAZA CAMPS, A CHILD KILLED - NORWAY OUSTS NOBEL CHIEF", 2, INK)
    hline(48, 982, 928, INK, 1)
    draw_centered(990, "ALL STORIES FIRST REPORTED ON FRIDAY 4 DECEMBER 2026", 2, GREY)

# ------------------------------------------------------------ PNG out -----
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw_page()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
