#!/usr/bin/env python3
"""Sum up 3 December's world news in one image.

Pure Python 3.13 standard library only (zlib, struct, os). No network, no
randomness, no timestamps: the program draws a 1024x1024 newspaper
front page and writes it deterministically to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png).

Stories (all reported on Thursday 3 December 2026):
  1. Xi Jinping welcomes Kim Jong Un to Beijing on Kim's first state
     visit; China and North Korea pledge closer ties (BBC).
  2. Russian strikes on Kyiv damage the German embassy and the British
     ambassador's residence; 24 killed across Ukraine (BBC).
  3. Estonia closes its border with Russia indefinitely over alleged
     sabotage and arson plots.
  4. A UN investigation finds reasonable grounds to believe Israel may
     have committed war crimes and crimes against humanity in Lebanon.
  5. At least 50 migrants die after a boat capsizes off Mauritania.
  6. The US Senate unanimously passes a second Epstein files bill,
     sending it to President Trump (House 419-4 on Tuesday).
  7. India's Lok Sabha passes the Delimitation Bill, 363 votes to 166.
  8. Sport: Gukesh draws Game 7 vs Sindarov at the World Chess
     Championship; South Africa beat Bangladesh by six wickets.
  9. Weather: a powerful storm threatens Southern California with
     heavy rain and flooding.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (20, 20, 20)
NAVY = (18, 40, 75)
NAVY_LT = (38, 68, 110)
RED = (176, 42, 42)
RED_DK = (128, 26, 26)
GOLD = (201, 162, 39)
TEAL = (14, 107, 107)
SKY = (191, 217, 232)
SKY_DK = (140, 180, 205)
WHITE = (255, 255, 255)
GREY = (120, 118, 110)
GREY_LT = (226, 222, 210)
GREEN = (46, 125, 50)
ORANGE = (214, 110, 30)
BLUE_UN = (91, 146, 229)
SEA = (23, 84, 120)
SAND = (214, 190, 150)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = on. Uppercase + digits + punctuation.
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
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

CHAR_W = 6  # 5 px glyph + 1 px gap, before scaling


def char_w(scale):
    return CHAR_W * scale


def text_w(s, scale):
    return len(s) * char_w(scale) - scale


def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns list of lines that fit max_w pixels."""
    words = s.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill(x, y, w, t, c)
        self.fill(x, y + h - t, w, t, c)
        self.fill(x, y, t, h, c)
        self.fill(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.fill(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.fill(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                else:
                    if abs(d2 - r * r) <= r:
                        self.set(xx, yy, c)

    def poly(self, pts, c):
        """Scanline fill of a polygon (list of (x, y))."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), 1, c)

    def text(self, x, y, s, scale, c):
        """Draw text; s is rendered upper-cased (font is uppercase)."""
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += char_w(scale)
        return cx

    def text_c(self, cx, y, s, scale, c):
        """Centred text."""
        self.text(cx - text_w(s, scale) // 2, y, s, scale, c)


# ---------------------------------------------------------------- PNG encode
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---------------------------------------------------------------- pictures
def draw_beijing(cv, x, y, w, h):
    """Tiananmen-style gate under a red sun, two flags. Fits inside (w, h)."""
    cv.fill(x, y, w, h, SKY)
    cv.circle(x + w - 46, y + 24, 17, (232, 120, 90))
    cv.fill(x, y + h - 16, w, 16, (196, 168, 120))          # ground
    gw, gh = 150, h - 36
    gx = x + w // 2 - gw // 2
    gy = y + h - 16 - gh
    cv.fill(gx, gy + 22, gw, gh - 22, RED_DK)               # wall
    cv.fill(gx - 8, gy + 15, gw + 16, 8, GOLD)              # eaves
    cv.poly([(gx - 14, gy + 17), (gx + gw // 2, gy - 4),
             (gx + gw + 14, gy + 17)], GOLD)                # roof
    cv.fill(gx + gw // 2 - 2, gy - 12, 5, 9, GOLD)          # finial
    for i in range(5):                                       # arches
        ax = gx + 12 + i * 27
        cv.fill(ax, gy + gh - 26, 15, 26, (30, 30, 30))
    for fx, fc, star in ((x + 22, RED, GOLD), (x + w - 30, NAVY, WHITE)):
        cv.fill(fx, y + 12, 3, h - 30, INK)
        if fx < x + 60:
            cv.fill(fx + 3, y + 12, 42, 22, fc)
            cv.circle(fx + 13, y + 23, 4, star)
        else:
            cv.fill(fx - 39, y + 12, 42, 22, fc)
            cv.circle(fx - 29, y + 23, 4, star)


def draw_kyiv(cv, x, y, w, h):
    """Night skyline, searchlights and fire glow. Fits inside (w, h)."""
    cv.fill(x, y, w, h, (24, 32, 54))
    for sx, sy in ((x + 24, y + 8), (x + w - 36, y + 12), (x + w // 2, y + 6)):
        cv.circle(sx, sy, 2, WHITE)
    base = y + h - 8
    fracs = [(0, 0.50, 34), (40, 0.70, 44), (88, 0.55, 30), (122, 0.85, 52),
             (178, 0.60, 36), (218, 0.75, 46), (268, 0.45, 30)]
    for tx, fh, tw in fracs:
        th = max(8, int(h * fh))
        cv.fill(x + tx, base - th, tw, th, (10, 14, 26))
        for wy in range(base - th + 6, base - 4, 11):
            for wx in range(x + tx + 5, x + tx + tw - 3, 11):
                cv.fill(wx, wy, 3, 3, GOLD)
    cv.fill(x, base, w, 8, (12, 14, 20))
    fx, fy = x + w - 64, base - int(h * 0.55)
    cv.circle(fx, fy, 13, (214, 110, 30))
    cv.circle(fx, fy, 8, (240, 180, 60))
    cv.circle(fx - 18, fy - 12, 8, (90, 90, 100))
    cv.circle(fx + 6, fy - 18, 9, (110, 110, 118))


def draw_estonia(cv, x, y, w, h):
    """Closed border: fence, barrier stripes, pine forest. Fits in (w, h)."""
    cv.fill(x, y, w, h, (214, 228, 214))
    cv.fill(x, y + h - 10, w, 10, (120, 150, 110))
    for tx in range(x + 8, x + w - 20, 34):                  # pines
        ph = max(10, int(h * 0.5))
        cv.poly([(tx + 10, y + 4), (tx, y + 4 + ph),
                 (tx + 20, y + 4 + ph)], (34, 90, 50))
        cv.fill(tx + 8, y + 4 + ph, 4, 8, (90, 60, 30))
    fy = y + h - 16
    cv.fill(x, fy, w, 3, INK)
    for px in range(x + 6, x + w - 6, 18):
        cv.vline(px, fy - 12, 15, INK, 2)
    by = y + h - 30
    for i in range(8):
        cv.fill(x + 18 + i * 34, by, 34, 9, RED if i % 2 == 0 else WHITE)
    cv.rect(x + 18, by, 272, 9, INK, 2)


def draw_un(cv, x, y, w, h):
    """UN blue panel with emblem disc. Fits inside (w, h)."""
    cv.fill(x, y, w, h, BLUE_UN)
    cx, cy = x + w // 2, y + h // 2
    r = max(8, h // 2 - 3)
    cv.circle(cx, cy, r, WHITE)
    cv.circle(cx, cy, r - 4, BLUE_UN)
    cv.circle(cx, cy, max(4, r - 12), WHITE, fill=False)
    cv.vline(cx, cy - r + 4, 2 * r - 8, WHITE, 2)
    cv.hline(cx - r + 4, cy, 2 * r - 8, WHITE, 2)
    for sgn in (-1, 1):
        for k in range(3):
            cv.circle(cx + sgn * (r + 7 + k * 3), cy - 8 + k * 8, 3,
                      (220, 235, 250))


def draw_boat(cv, x, y, w, h):
    """Capsized boat on a rough sea, lifebuoy. Fits inside (w, h)."""
    cv.fill(x, y, w, h, (168, 205, 224))
    cv.circle(x + w - 40, y + 12, 10, (245, 220, 140))
    sea_y = y + int(h * 0.42)
    cv.fill(x, sea_y, w, h - int(h * 0.42), SEA)
    for wy in (sea_y + 8, sea_y + 22):
        for wx in range(x, x + w, 40):
            cv.line(wx, wy, wx + 20, wy - 6, (140, 200, 225), 3)
    hx, hy = x + 40, sea_y + 2
    cv.poly([(hx, hy), (hx + 130, hy), (hx + 114, hy + 16),
             (hx + 16, hy + 16)], (120, 70, 40))
    bx, by = x + w - 60, sea_y + 16
    cv.circle(bx, by, 13, WHITE)
    cv.circle(bx, by, 7, SEA)
    for ang in (45, 135, 225, 315):
        dx = int(10 * math.cos(math.radians(ang)))
        dy = int(10 * math.sin(math.radians(ang)))
        cv.fill(bx + dx - 3, by + dy - 3, 6, 6, ORANGE)


def draw_capitol(cv, x, y, w, h):
    """US Capitol dome silhouette."""
    cv.fill(x, y, w, h, NAVY)
    for sx, sy in ((x + 24, y + 16), (x + w - 30, y + 22), (x + w // 2 + 60, y + 12)):
        cv.circle(sx, sy, 2, GOLD)
    cx = x + w // 2
    base = y + h - 14
    cv.fill(cx - 96, base - 26, 192, 26, WHITE)              # base
    cv.fill(cx - 62, base - 44, 124, 18, WHITE)              # drum
    cv.poly([(cx - 52, base - 44), (cx, base - 86), (cx + 52, base - 44)],
            WHITE)                                            # dome
    cv.fill(cx - 2, base - 98, 4, 12, WHITE)
    for i in range(6):
        cv.fill(cx - 88 + i * 32, base - 20, 8, 14, NAVY)
    cv.fill(x, base, w, 14, (10, 18, 38))


def draw_india(cv, x, y, w, h):
    """Tricolour bands over a parliament silhouette."""
    cv.fill(x, y, w, h, PAPER)
    cv.fill(x, y, w, 16, (255, 153, 51))
    cv.fill(x, y + 16, w, 16, WHITE)
    cv.fill(x, y + 32, w, 16, (19, 136, 8))
    cx = x + w // 2
    cv.circle(cx, y + 24, 7, NAVY_LT, fill=False)
    base = y + h - 12
    cv.fill(x + 14, base - 34, w - 28, 34, (150, 120, 90))
    for i in range(7):
        cv.fill(x + 24 + i * 40, base - 30, 10, 26, PAPER)
    cv.poly([(cx - 70, base - 34), (cx, base - 66), (cx + 70, base - 34)],
            (120, 95, 70))
    cv.fill(cx - 3, base - 76, 6, 12, GOLD)


def draw_sport(cv, x, y, w, h):
    """Chessboard and cricket ball."""
    cv.fill(x, y, w, h, (238, 232, 218))
    bx, by, s = x + 14, y + 12, 15
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                cv.fill(bx + c * s, by + r * s, s, s, INK)
    cv.circle(bx + 4 * s + 7, by + 4 * s + 7, 7, WHITE)
    cv.circle(bx + 4 * s + 7, by + 4 * s + 7, 7, INK, fill=False)
    cv.circle(x + w - 34, y + h - 34, 16, RED)
    cv.line(x + w - 46, y + h - 44, x + w - 22, y + h - 24, WHITE, 2)


# ---------------------------------------------------------------- layout
def kicker(cv, x, y, label, c):
    cv.text(x, y, label, 2, c)
    cv.hline(x, y + 18, text_w(label, 2), c, 2)


def body(cv, x, y, text, scale, max_w, c, leading=None):
    lh = leading if leading is not None else 7 * scale + 4
    yy = y
    for line in wrap_text(text, scale, max_w):
        cv.text(x, yy, line, scale, c)
        yy += lh
    return yy


def panel(cv, x, y, w, h, kicker_label, kicker_c, headline, hl_scale,
          body_text, pic=None):
    """A story card: kicker, headline, body, optional picture at bottom.

    The body is clipped to the space between the headline and the picture,
    so text can never overlap the picture.
    """
    cv.fill(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, INK, 2)
    pad = 12
    yy = y + pad
    kicker(cv, x + pad, yy, kicker_label, kicker_c)
    yy += 24
    for line in wrap_text(headline, hl_scale, w - 2 * pad):
        cv.text(x + pad, yy, line, hl_scale, INK)
        yy += 7 * hl_scale + 4
    yy += 6
    if pic is not None:
        ph = pic[2]
        pic_top = y + h - pad - ph
        avail = pic_top - yy - 4
        max_lines = max(0, avail // 18)
        lines = wrap_text(body_text, 2, w - 2 * pad)[:max_lines]
        for line in lines:
            cv.text(x + pad, yy, line, 2, INK)
            yy += 18
        pic[0](cv, x + pad, pic_top, w - 2 * pad, ph)
    else:
        avail = y + h - pad - yy
        max_lines = max(0, avail // 18)
        yy2 = yy
        for line in wrap_text(body_text, 2, w - 2 * pad)[:max_lines]:
            cv.text(x + pad, yy2, line, 2, INK)
            yy2 += 18


def draw():
    cv = Canvas(W, H, PAPER)
    mx = 24  # outer margin

    # ---- masthead ------------------------------------------------------
    cv.fill(mx, 20, W - 2 * mx, 96, NAVY)
    cv.rect(mx, 20, W - 2 * mx, 96, INK, 2)
    cv.text_c(W // 2, 34, "THE WORLD TODAY", 7, WHITE)
    cv.hline(mx + 40, 88, W - 2 * mx - 80, GOLD, 3)
    cv.text_c(W // 2, 96, "THURSDAY, 3 DECEMBER 2026  -  ONE DAY IN ONE PICTURE",
              2, GOLD)

    # ---- lead story: Beijing -------------------------------------------
    lx, ly, lw, lh = mx, 128, W - 2 * mx, 244
    cv.fill(lx, ly, lw, lh, WHITE)
    cv.rect(lx, ly, lw, lh, INK, 2)
    kicker(cv, lx + 16, ly + 12, "LEAD STORY  -  BEIJING", RED)
    cv.text(lx + 16, ly + 38, "XI WELCOMES KIM TO BEIJING", 4, INK)
    cv.text(lx + 16, ly + 70, "FIRST STATE VISIT PLEDGES", 4, INK)
    cv.text(lx + 16, ly + 102, "CLOSER CHINA - N. KOREA TIES", 4, INK)
    draw_beijing(cv, lx + 16, ly + 140, 300, 88)
    body(cv, lx + 336, ly + 140,
         "China's Xi Jinping welcomed North Korean leader Kim Jong Un to "
         "Beijing on Kim's first state visit abroad. The two leaders pledged "
         "to deepen political, economic and security cooperation.",
         2, lw - 336 - 16, INK)

    # ---- row 2: Kyiv | Estonia -----------------------------------------
    ry = 384
    rh = 228
    cw = (W - 2 * mx - 16) // 2
    panel(cv, mx, ry, cw, rh, "UKRAINE  -  KYIV", RED,
          "RUSSIAN STRIKES HIT KYIV: 24 KILLED, EMBASSIES HIT",
          3,
          "Russian missiles and drones struck Kyiv overnight, damaging "
          "the German embassy and the British envoy's home.",
          pic=(draw_kyiv, 0, 48))
    panel(cv, mx + cw + 16, ry, cw, rh, "EUROPE  -  ESTONIA", NAVY_LT,
          "ESTONIA SHUTS ITS BORDER WITH RUSSIA INDEFINITELY",
          3,
          "Tallinn closed the frontier indefinitely, citing alleged "
          "Russian sabotage and arson plots and security concerns.",
          pic=(draw_estonia, 0, 48))

    # ---- row 3: UN Lebanon | Mauritania ---------------------------------
    ry = 624
    panel(cv, mx, ry, cw, rh, "MIDDLE EAST  -  LEBANON", TEAL,
          "UN: ISRAEL MAY HAVE COMMITTED WAR CRIMES",
          3,
          "A UN inquiry found reasonable grounds of war crimes and crimes "
          "against humanity in Lebanon.",
          pic=(draw_un, 0, 48))
    panel(cv, mx + cw + 16, ry, cw, rh, "AFRICA  -  MAURITANIA", SEA,
          "50 MIGRANTS DIE AS BOAT CAPSIZES OFF MAURITANIA",
          3,
          "At least 50 migrants died and dozens went missing as their "
          "boat capsized off Mauritania.",
          pic=(draw_boat, 0, 48))

    # ---- row 4: three small columns (text only) --------------------------
    ry = 864
    rh = 116
    sw = (W - 2 * mx - 32) // 3
    panel(cv, mx, ry, sw, rh, "UNITED STATES", RED,
          "", 2,
          "Senate passes 2nd Epstein files bill; now with President Trump.")
    panel(cv, mx + sw + 16, ry, sw, rh, "INDIA  -  NEW DELHI", GREEN,
          "", 2,
          "Lok Sabha passes Delimitation Bill, 363 votes to 166.")
    panel(cv, mx + 2 * (sw + 16), ry, sw, rh, "SPORT & WEATHER", ORANGE,
          "", 2,
          "Gukesh draws Game 7. S. Africa win ODI. Storm: California.")

    # ---- footer ---------------------------------------------------------
    cv.hline(mx, 990, W - 2 * mx, INK, 2)
    cv.text_c(W // 2, 998,
              "SOURCES: BBC, REUTERS, AP, THE HINDU, UNITED NATIONS  -  "
              "3 DECEMBER 2026",
              1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(draw())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
