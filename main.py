"""news-image-20261204: sum up Friday 4 December 2026 in one image.

A deterministic, standard-library-only Python program. It draws a
1024x1024 newspaper front page -- masthead, one big hero story and a
grid of eight more stories, every headline, date and number checked
against live news sources on 4 December 2026 -- and writes it to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Two runs write byte-identical bytes: no clock, no randomness, no
network, fixed zlib settings, fixed drawing order.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# --- palette (newsprint) -------------------------------------------------
PAPER = (247, 242, 228)
INK = (25, 25, 25)
RED = (168, 30, 38)
BLUE = (29, 78, 121)
DARKBLUE = (22, 50, 79)
GOLD = (184, 130, 20)
GREEN = (46, 107, 52)
SKY = (188, 215, 232)
LIGHTGREY = (220, 220, 214)
MIDGREY = (138, 151, 163)
DARKGREY = (90, 90, 88)
ORANGE = (214, 110, 30)
CREAM = (232, 217, 176)

# --- 5x7 bitmap font ------------------------------------------------------
# Each glyph is 7 rows; each row is a 5-bit mask, bit 4 = leftmost pixel.
# All text is upper-cased before drawing, so only capitals are needed.
FONT = {
    "A": [0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
    "B": [0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110],
    "C": [0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110],
    "D": [0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110],
    "E": [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111],
    "F": [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000],
    "G": [0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111],
    "H": [0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
    "I": [0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
    "J": [0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100],
    "K": [0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001],
    "L": [0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111],
    "M": [0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001],
    "N": [0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001],
    "O": [0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
    "P": [0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000],
    "Q": [0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101],
    "R": [0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001],
    "S": [0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110],
    "T": [0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100],
    "U": [0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
    "V": [0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100],
    "W": [0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001],
    "X": [0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001],
    "Y": [0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100],
    "Z": [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111],
    "0": [0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110],
    "1": [0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
    "2": [0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111],
    "3": [0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110],
    "4": [0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010],
    "5": [0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110],
    "6": [0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110],
    "7": [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000],
    "8": [0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110],
    "9": [0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100],
    ".": [0, 0, 0, 0, 0, 0b01100, 0b01100],
    ",": [0, 0, 0, 0, 0b01100, 0b00100, 0b01000],
    ":": [0, 0b01100, 0b01100, 0, 0b01100, 0b01100, 0],
    ";": [0, 0b01100, 0b01100, 0, 0b01100, 0b00100, 0b01000],
    "-": [0, 0, 0, 0b01110, 0, 0, 0],
    "'": [0b00100, 0b00100, 0b01000, 0, 0, 0, 0],
    "(": [0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010],
    ")": [0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000],
    "/": [0b00001, 0b00010, 0b00010, 0b00100, 0b01000, 0b01000, 0b10000],
    "%": [0b11001, 0b11010, 0b00010, 0b00100, 0b01000, 0b01011, 0b10011],
    "$": [0b00100, 0b01111, 0b10100, 0b01110, 0b00101, 0b11110, 0b00100],
    "&": [0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101],
    "!": [0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0, 0b00100],
    "?": [0b01110, 0b10001, 0b00001, 0b00110, 0b00100, 0, 0b00100],
    "+": [0, 0b00100, 0b00100, 0b11111, 0b00100, 0b00100, 0],
    "=": [0, 0, 0b11111, 0, 0b11111, 0, 0],
    '"': [0b01010, 0b01010, 0, 0, 0, 0, 0],
    "*": [0, 0b00100, 0b10101, 0b01110, 0b10101, 0b00100, 0],
    " ": [0, 0, 0, 0, 0, 0, 0],
}


class Canvas:
    """A plain RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = c
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d2 <= (r + t) ** 2:
                    self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # Filled triangle by scanline interpolation.
        ys = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys
        if ay == cy:
            return
        for y in range(ay, cy + 1):
            if y < by:
                t1 = (y - ay) / (by - ay) if by != ay else 0.0
                xa = ax + (bx - ax) * t1
            else:
                t1 = (y - by) / (cy - by) if cy != by else 0.0
                xa = bx + (cx - bx) * t1
            t2 = (y - ay) / (cy - ay)
            xb = ax + (cx - ax) * t2
            lo, hi = (xa, xb) if xa < xb else (xb, xa)
            self.fill_rect(int(lo), y, max(1, int(hi) - int(lo) + 1), 1, c)

    # --- text ------------------------------------------------------------
    def text_width(self, text, scale):
        return len(text) * (6 * scale)

    def draw_text(self, x, y, text, scale, color):
        text = text.upper()
        cx = x
        for ch in text:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def draw_text_centered(self, cx, y, text, scale, color):
        w = self.text_width(text.upper(), scale)
        return self.draw_text(cx - w // 2, y, text, scale, color)

    def wrap(self, text, max_chars):
        words = text.upper().split(" ")
        lines = []
        cur = ""
        for word in words:
            if cur and len(cur) + 1 + len(word) > max_chars:
                lines.append(cur)
                cur = word
            else:
                cur = (cur + " " + word) if cur else word
        if cur:
            lines.append(cur)
        return lines

    def draw_wrapped(self, x, y, text, scale, color, max_chars, leading=None):
        lh = leading if leading is not None else 7 * scale + 3
        yy = y
        for line in self.wrap(text, max_chars):
            self.draw_text(x, yy, line, scale, color)
            yy += lh
        return yy


# --- PNG encoding (stdlib only, deterministic) ---------------------------
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(w, h, rgb):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)  # filter: none
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _chunk(b"IEND", b"")
    return png

# --- drawn scenes ---------------------------------------------------------
# Every picture is drawn from rectangles, lines, circles and triangles.

def draw_hero_scene(cv, x, y, w, h):
    """Kyiv shopping mall under a smoky sky, drone overhead."""
    cv.fill_rect(x, y, w, h, SKY)
    # low sun glow and horizon band
    cv.circle(x + w - 90, y + 52, 34, (240, 200, 120))
    cv.fill_rect(x, y + h - 96, w, 96, (222, 200, 150))
    # distant skyline (base sits on the street line)
    for bx, bw, bh in [(0, 70, 56), (80, 46, 76), (134, 90, 48), (232, 56, 66),
                       (296, 80, 42), (384, 52, 60), (444, 76, 52), (528, 64, 64)]:
        cv.fill_rect(x + bx, y + h - 52 - bh, bw, bh, MIDGREY)
    # street
    cv.fill_rect(x, y + h - 52, w, 52, (70, 68, 64))
    cv.fill_rect(x, y + h - 52, w, 3, (255, 220, 80))
    # the mall: low block with a glass front
    mx, my, mw, mh = x + 60, y + 96, w - 120, 60
    cv.fill_rect(mx, my, mw, 14, (122, 106, 85))          # roof slab
    cv.fill_rect(mx, my + 14, mw, mh - 14, (200, 185, 160))
    cv.draw_text(mx + 16, my + 4, "OASIS", 1, (255, 255, 255))
    for gx in range(mx + 14, mx + mw - 14, 34):           # shop windows
        cv.fill_rect(gx, my + 22, 22, 22, (70, 96, 120))
    # fire on the roof
    cv.circle(mx + mw // 2 - 30, my - 4, 14, ORANGE)
    cv.circle(mx + mw // 2 - 6, my - 8, 10, (240, 180, 40))
    cv.circle(mx + mw // 2 + 18, my - 2, 9, ORANGE)
    # smoke plumes rising, kept inside the scene box
    for sx, sy, sr in [(mx + mw // 2 - 40, my - 14, 14),
                       (mx + mw // 2 + 6, my - 30, 18),
                       (mx + mw // 2 + 44, my - 46, 22),
                       (mx + mw // 2 + 84, my - 60, 26)]:
        cv.circle(sx, sy, sr, (120, 120, 118))
        cv.circle(sx - 6, sy - 5, max(4, sr - 6), (150, 150, 148))
    # drone silhouette
    dx, dy = x + w - 150, y + 44
    cv.fill_rect(dx - 26, dy - 3, 52, 6, INK)
    cv.circle(dx, dy, 7, INK)
    cv.line(dx - 30, dy - 8, dx - 14, dy - 2, INK)
    cv.line(dx + 14, dy - 2, dx + 30, dy - 8, INK)
    # fire engine and tiny figures on the street
    cv.fill_rect(x + 30, y + h - 44, 74, 36, RED)
    cv.fill_rect(x + 104, y + h - 44, 26, 36, RED)
    cv.fill_rect(x + 44, y + h - 36, 46, 14, (200, 220, 240))
    for fx in (x + 190, x + 230, x + 268, x + 420, x + 470):
        cv.fill_rect(fx, y + h - 30, 8, 22, INK)
        cv.circle(fx + 4, y + h - 36, 5, (210, 170, 140))


def draw_icon_india(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (242, 216, 160))
    cv.fill_rect(x + 30, y + 46, 130, 26, (120, 70, 40))   # parliament base
    for cx in range(x + 38, x + 152, 20):                  # columns
        cv.fill_rect(cx, y + 18, 8, 28, (250, 244, 224))
    cv.circle(x + 95, y + 18, 22, (250, 244, 224))         # dome
    cv.fill_rect(x + 90, y + 4, 10, 8, GOLD)
    cv.fill_rect(x + 180, y + 10, 3, 46, INK)              # flag pole
    cv.fill_rect(x + 183, y + 10, 26, 7, (255, 153, 51))
    cv.fill_rect(x + 183, y + 17, 26, 7, (250, 250, 250))
    cv.fill_rect(x + 183, y + 24, 26, 7, (19, 136, 8))
    cv.draw_text(x + 168, y + 44, "33%", 3, RED)


def draw_icon_chip(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (215, 227, 240))
    cv.fill_rect(x + 26, y + 30, 92, 12, (250, 250, 250))   # capitol base
    cv.circle(x + 72, y + 30, 20, (250, 250, 250))         # dome
    cv.fill_rect(x + 70, y + 6, 4, 8, GOLD)
    cv.fill_rect(x + 150, y + 16, 66, 46, INK)             # the chip
    cv.fill_rect(x + 158, y + 24, 50, 30, (40, 60, 90))
    for px in range(x + 154, x + 214, 12):
        cv.fill_rect(px, y + 10, 4, 6, GOLD)
        cv.fill_rect(px, y + 62, 4, 6, GOLD)
    cv.draw_text(x + 168, y + 34, "AI", 2, (255, 255, 255))
    cv.draw_text(x + 24, y + 56, "SENATE", 2, BLUE)


def draw_icon_houthi(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (232, 213, 196))
    cv.fill_rect(x + 24, y + 22, 26, 50, (120, 120, 118))   # tower
    cv.fill_rect(x + 18, y + 12, 38, 12, (90, 90, 88))
    cv.circle(x + 37, y + 8, 8, RED)
    cv.fill_rect(x + 60, y + 64, 150, 8, (150, 120, 80))    # pipeline
    cv.fill_rect(x + 60, y + 56, 150, 4, (200, 160, 110))
    cv.line(x + 150, y + 56, x + 205, y + 8, INK)           # missile
    cv.triangle(x + 205, y + 8, x + 196, y + 4, x + 198, y + 16, RED)
    cv.circle(x + 146, y + 60, 6, ORANGE)
    cv.draw_text(x + 150, y + 44, "4 HITS", 2, RED)


def draw_icon_chess(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (233, 226, 207))
    bx, by = x + 22, y + 8
    for r in range(4):
        for c in range(8):
            col = INK if (r + c) % 2 == 0 else (250, 244, 224)
            cv.fill_rect(bx + c * 16, by + r * 13, 16, 13, col)
    cv.circle(x + 196, y + 30, 14, GOLD)                   # king piece
    cv.fill_rect(x + 184, y + 44, 24, 6, GOLD)
    cv.draw_text(x + 146, y + 60, "4.5-2.5", 2, INK)


def draw_icon_shop(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (207, 227, 245))
    for i in range(6):                                      # awning
        col = RED if i % 2 == 0 else (250, 250, 250)
        cv.fill_rect(x + 24 + i * 32, y + 12, 32, 14, col)
    cv.fill_rect(x + 24, y + 26, 192, 42, (250, 244, 224))
    cv.fill_rect(x + 40, y + 38, 44, 22, BLUE)
    cv.fill_rect(x + 100, y + 38, 44, 22, GOLD)
    cv.fill_rect(x + 160, y + 38, 44, 22, GREEN)
    cv.fill_rect(x + 96, y + 20, 48, 26, (180, 60, 50))     # bag
    cv.line(x + 104, y + 20, x + 104, y + 10, INK)
    cv.line(x + 136, y + 20, x + 136, y + 10, INK)
    cv.line(x + 104, y + 10, x + 136, y + 10, INK)
    cv.draw_text(x + 112, y + 30, "F", 2, (255, 255, 255))


def draw_icon_quake(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (227, 217, 194))
    cv.fill_rect(x + 20, y + 34, 40, 38, (150, 140, 120))   # buildings
    cv.fill_rect(x + 66, y + 22, 36, 50, (120, 130, 140))
    cv.fill_rect(x + 108, y + 42, 44, 30, (170, 150, 110))
    cv.line(x, y + 72, x + w, y + 72, INK)                 # ground + crack
    cv.line(x + 70, y + 72, x + 90, y + 78, INK)
    cv.line(x + 90, y + 78, x + 110, y + 72, INK)
    cv.line(x + 150, y + 72, x + 170, y + 78, INK)
    # seismograph trace
    pts = [(170, 30), (178, 44), (186, 16), (194, 52), (202, 24),
           (210, 40), (218, 20), (226, 44), (234, 30)]
    for (ax, ay), (bx2, by2) in zip(pts, pts[1:]):
        cv.line(x + ax, y + ay, x + bx2, y + by2, RED)
    cv.draw_text(x + 168, y + 54, "5.5", 2, RED)
    cv.draw_text(x + 24, y + 8, "4.0", 2, RED)


def draw_icon_aid(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (223, 232, 216))
    for sx in (40, 66, 92):                                 # wheat stalks
        cv.line(x + sx, y + 70, x + sx, y + 22, GREEN)
        for gy in (24, 32, 40):
            cv.circle(x + sx - 5, y + gy, 4, GOLD)
            cv.circle(x + sx + 5, y + gy, 4, GOLD)
    cv.fill_rect(x + 140, y + 40, 76, 28, (150, 110, 70))   # bowl
    cv.fill_rect(x + 148, y + 32, 60, 10, (200, 170, 110))
    cv.draw_text(x + 150, y + 46, "$2.8BN", 2, (255, 255, 255))


def draw_icon_gavel(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (221, 214, 232))
    for cx in range(x + 24, x + 120, 18):                   # columns
        cv.fill_rect(cx, y + 14, 10, 44, (250, 244, 224))
    cv.triangle(x + 20, y + 14, x + 118, y + 14, x + 69, y - 2, (250, 244, 224))
    cv.fill_rect(x + 140, y + 18, 70, 16, (90, 60, 30))     # gavel head
    cv.line(x + 150, y + 34, x + 196, y + 66, (90, 60, 30))
    cv.fill_rect(x + 150, y + 62, 52, 8, (120, 90, 50))
    cv.draw_text(x + 140, y + 46, "DEC 17", 2, RED)


# --- the stories (all verified against live sources, 4 Dec 2026) ---------
TILES = [
    ("NEW DELHI", "WOMEN WIN 33% OF SEATS",
     "Rajya Sabha passes the women's quota bill 177-65. States must now ratify it.",
     draw_icon_india, RED),
    ("WASHINGTON", "HUANG: CHIPS ARE BEING SMUGGLED",
     "Nvidia chief admits to the US Senate that computers with its AI chips reach China.",
     draw_icon_chip, BLUE),
    ("RIYADH", "HOUTHIS HIT SAUDI ARABIA",
     "Four claimed strikes on the airport, a pipeline and a power plant. 4 hurt in Riyadh.",
     draw_icon_houthi, RED),
    ("GENEVA", "GUKESH HALTS THE SLIDE",
     "48-move draw in Game 7 of the title match. Sindarov still leads 4.5-2.5.",
     draw_icon_chess, DARKBLUE),
    ("BENGALURU", "FLIPKART NAMES NEW CHIEF",
     "Rohit Bhagat takes over in Feb 2027 as Krishnamurthy leaves on Dec 4.",
     draw_icon_shop, BLUE),
    ("ANKARA - LA", "TWO QUAKES IN A DAY",
     "5.5 shakes Turkey's Corum, felt in Ankara. 4.0 rattles Los Angeles.",
     draw_icon_quake, RED),
    ("NEW YORK", "UN WARNS OF FAMINE",
     "$2.8bn funding gap for Sudan, South Sudan and Somalia, Guterres says.",
     draw_icon_aid, GREEN),
    ("WASHINGTON", "SENATE EYES LUTNICK SUBPOENA",
     "Panel authorises a subpoena for the Commerce Secretary if he skips the Dec 17 hearing.",
     draw_icon_gavel, DARKBLUE),
]


def build():
    cv = Canvas(W, H, PAPER)
    # outer frame
    cv.fill_rect(8, 8, W - 16, 3, INK)
    cv.fill_rect(8, H - 11, W - 16, 3, INK)
    cv.fill_rect(8, 8, 3, H - 16, INK)
    cv.fill_rect(W - 11, 8, 3, H - 16, INK)

    # --- masthead ---------------------------------------------------------
    cv.draw_text_centered(W // 2, 26, "FRIDAY 4 DECEMBER 2026", 2, RED)
    cv.draw_text_centered(W // 2, 52, "THE WORLD IN ONE PICTURE", 5, INK)
    cv.draw_text_centered(
        W // 2, 108,
        "TEN STORIES FROM ONE DAY - KYIV - NEW DELHI - WASHINGTON - RIYADH - GENEVA",
        2, DARKGREY)
    cv.hline(24, 128, W - 48, INK, 3)
    cv.hline(24, 134, W - 48, INK, 1)

    # --- hero --------------------------------------------------------------
    cv.draw_text(24, 148, "LEAD STORY - KYIV, UKRAINE - THURSDAY 3 DECEMBER",
                 2, RED)
    cv.draw_text(24, 172, "KYIV MALL HIT IN THIRD", 4, INK)
    cv.draw_text(24, 200, "DAY OF STRIKES", 4, INK)
    draw_hero_scene(cv, 24, 232, 592, 208)
    cv.draw_text(24, 446, "SMOKE RISES OVER THE OASIS MALL IN OBOLON, KYIV",
                 2, DARKGREY)
    # hero body, right column
    bx = 640
    cv.draw_wrapped(bx, 232,
                    "A Russian drone struck the roof of a shopping mall "
                    "in Kyiv on Thursday, killing four people and "
                    "wounding 26.", 2, INK, 29)
    cv.fill_rect(bx, 320, 360, 3, RED)
    cv.draw_text(bx, 334, "4 KILLED", 5, RED)
    cv.draw_text(bx, 376, "IN THE MALL STRIKE", 2, INK)
    cv.draw_wrapped(bx, 402,
                    "24 civilians were killed the day before. Kyiv "
                    "declares Friday a Day of Mourning.",
                    2, INK, 29)

    # --- grid of eight stories ---------------------------------------------
    gx0, gy0 = 24, 478
    tw, th, gap = 240, 216, 12
    for i, (kicker, headline, deck, icon, accent) in enumerate(TILES):
        tx = gx0 + (i % 4) * (tw + gap)
        ty = gy0 + (i // 4) * (th + gap)
        cv.fill_rect(tx, ty, tw, 2, accent)
        icon(cv, tx, ty + 6, tw, 78)
        cv.draw_text(tx, ty + 92, kicker, 2, accent)
        cv.draw_wrapped(tx, ty + 112, headline, 2, INK, 19)
        cv.draw_wrapped(tx, ty + 152, deck, 2, DARKGREY, 19, leading=15)

    # --- footer strip ---------------------------------------------------------
    fy = 936
    cv.hline(24, fy, W - 48, INK, 3)
    cv.draw_text(24, fy + 12,
                 "ALSO TODAY - RIYADH FLIGHTS DISRUPTED - TITLE MATCH GAME 8 NEXT",
                 2, INK)
    cv.draw_text(24, fy + 34,
                 "SOURCES: REUTERS, AP, AL JAZEERA, THE HINDU, UN NEWS - "
                 "FRIDAY 4 DECEMBER 2026", 2, DARKGREY)
    cv.draw_text_centered(W // 2, fy + 56,
                          "THE WORLD IN ONE PICTURE - 4 DECEMBER 2026",
                          2, RED)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    data = encode_png(W, H, bytes(cv.px))
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
