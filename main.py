#!/usr/bin/env python3
"""The Wisp Open golf card for NEBULANIME.

Pure standard library: a small supersampling rasterizer, a hand-authored
stroke font, and a PNG encoder built on zlib/struct.  No image libraries,
no fonts on disk, no network.  Deterministic output, 1024x1024.
"""

import math
import os
import struct
import sys
import zlib

# --------------------------------------------------------------------------
# Round data: (hole number, hole name, program bytes, par bytes)
# --------------------------------------------------------------------------
HOLES = [
    (1, "SUM", 101, 170),
    (2, "FIZZ", 163, 234),
    (3, "LETTERS", 166, 227),
    (4, "SAY", 191, 250),
    (5, "ROMAN", 338, 406),
    (6, "SPIRAL", 336, 238),
    (7, "LIFE", 352, 511),
    (8, "FACTORS", 194, 315),
    (9, "MAZE", 513, 596),
    (10, "CALC", 374, 593),
]
GOLFER = "NEBULANIME"

# Palette
GREEN_DARK = (11, 51, 34)
GREEN_MID = (16, 66, 43)
GREEN = (23, 84, 52)
GREEN_SOFT = (46, 125, 79)
CREAM = (247, 240, 219)
CREAM_SHADE = (238, 228, 196)
ROW_ALT = (233, 238, 211)
INK = (24, 54, 38)
MUTED = (105, 104, 84)
GOLD = (178, 138, 48)
RED = (176, 62, 42)
SAND = (226, 199, 145)
WHITE = (255, 253, 246)

SIZE = 1024
SS = 2  # supersampling factor, box-downsampled at the end


# --------------------------------------------------------------------------
# Stroke font.  Each glyph is a list of polylines on a 4 wide x 6 tall grid
# (y grows downward).  Authored for this card; nothing is loaded from disk.
# --------------------------------------------------------------------------
GLYPHS = {
    "A": [[(0, 6), (2, 0), (4, 6)], [(0.9, 4.1), (3.1, 4.1)]],
    "B": [[(0, 0), (0, 6)],
          [(0, 0), (2.5, 0), (3.6, 1.0), (3.6, 2.0), (2.5, 3.0), (0, 3.0)],
          [(2.5, 3.0), (3.8, 4.0), (3.8, 5.0), (2.5, 6), (0, 6)]],
    "C": [[(3.8, 1.3), (2.8, 0.2), (1.2, 0.2), (0.2, 1.5),
           (0.2, 4.5), (1.2, 5.8), (2.8, 5.8), (3.8, 4.7)]],
    "D": [[(0, 0), (0, 6)],
          [(0, 0), (2.3, 0), (3.8, 1.6), (3.8, 4.4), (2.3, 6), (0, 6)]],
    "E": [[(3.8, 0), (0, 0), (0, 6), (3.8, 6)], [(0, 3), (3.0, 3)]],
    "F": [[(3.8, 0), (0, 0), (0, 6)], [(0, 3), (3.0, 3)]],
    "G": [[(3.9, 1.2), (2.9, 0.1), (1.2, 0.1), (0.2, 1.4), (0.2, 4.6),
           (1.2, 5.9), (2.9, 5.9), (4, 5.0), (4, 3.5), (2.4, 3.5)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(0.9, 0), (3.1, 0)], [(2, 0), (2, 6)], [(0.9, 6), (3.1, 6)]],
    "J": [[(3.6, 0), (3.6, 4.8), (2.6, 5.9), (1.0, 5.9), (0.2, 5.0)]],
    "K": [[(0, 0), (0, 6)], [(3.8, 0), (0.4, 3.1)], [(1.3, 2.5), (4, 6)]],
    "L": [[(0, 0), (0, 6), (3.8, 6)]],
    "M": [[(0, 6), (0, 0), (2, 2.7), (4, 0), (4, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [[(1.2, 0), (2.8, 0), (4, 1.4), (4, 4.6), (2.8, 6),
           (1.2, 6), (0, 4.6), (0, 1.4), (1.2, 0)]],
    "P": [[(0, 6), (0, 0), (2.7, 0), (3.9, 1.1), (3.9, 2.4),
           (2.7, 3.4), (0, 3.4)]],
    "Q": [[(1.2, 0), (2.8, 0), (4, 1.4), (4, 4.6), (2.8, 6),
           (1.2, 6), (0, 4.6), (0, 1.4), (1.2, 0)],
          [(2.5, 4.3), (4.1, 6.1)]],
    "R": [[(0, 6), (0, 0), (2.7, 0), (3.9, 1.1), (3.9, 2.4),
           (2.7, 3.4), (0, 3.4)], [(2.2, 3.4), (4, 6)]],
    "S": [[(3.8, 1.0), (2.8, 0.1), (1.1, 0.1), (0.2, 1.2), (0.4, 2.4),
           (1.4, 3.0), (2.9, 3.4), (3.8, 4.2), (3.6, 5.3), (2.7, 6),
           (0.9, 6), (0.1, 5.0)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "U": [[(0, 0), (0, 4.6), (1.1, 6), (2.9, 6), (4, 4.6), (4, 0)]],
    "V": [[(0, 0), (2, 6), (4, 0)]],
    "W": [[(0, 0), (0.9, 6), (2, 2.8), (3.1, 6), (4, 0)]],
    "X": [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    "Y": [[(0, 0), (2, 2.8), (4, 0)], [(2, 2.8), (2, 6)]],
    "Z": [[(0, 0), (4, 0), (0, 6), (4, 6)]],
    "0": [[(1.2, 0), (2.8, 0), (4, 1.4), (4, 4.6), (2.8, 6),
           (1.2, 6), (0, 4.6), (0, 1.4), (1.2, 0)]],
    "1": [[(0.9, 1.3), (2.4, 0), (2.4, 6)], [(0.7, 6), (3.7, 6)]],
    "2": [[(0.3, 1.3), (1.2, 0.1), (2.9, 0.1), (3.8, 1.2), (3.7, 2.6),
           (0.2, 6), (3.9, 6)]],
    "3": [[(0.4, 0.8), (1.4, 0), (2.9, 0), (3.8, 1.0), (3.2, 2.4),
           (1.8, 3.0)],
          [(1.8, 3.0), (3.2, 3.5), (3.9, 4.7), (3.0, 6), (1.2, 6),
           (0.3, 5.2)]],
    "4": [[(2.8, 6), (2.8, 0), (0, 4.2), (4, 4.2)]],
    "5": [[(3.8, 0), (0.4, 0), (0.3, 2.7), (2.7, 2.5), (3.8, 3.6),
           (3.6, 5.2), (2.6, 6), (0.8, 6), (0.1, 5.1)]],
    "6": [[(3.7, 1.1), (2.7, 0.1), (1.2, 0.4), (0.2, 2.2), (0.2, 4.7),
           (1.2, 6), (2.9, 6), (3.9, 4.9), (3.7, 3.6), (2.6, 2.9),
           (0.6, 3.2)]],
    "7": [[(0, 0), (4, 0), (1.6, 6)]],
    "8": [[(1.3, 0), (2.7, 0), (3.6, 0.9), (3.3, 2.2), (2.0, 3.0),
           (0.7, 2.2), (0.4, 0.9), (1.3, 0)],
          [(2.0, 3.0), (3.4, 3.7), (3.9, 4.9), (3.0, 6), (1.0, 6),
           (0.1, 4.9), (0.6, 3.7), (2.0, 3.0)]],
    "9": [[(0.3, 4.9), (1.3, 5.9), (2.8, 5.6), (3.8, 3.8), (3.8, 1.3),
           (2.8, 0), (1.1, 0), (0.1, 1.1), (0.3, 2.4), (1.4, 3.1),
           (3.4, 2.8)]],
    ",": [[(2.1, 5.1), (1.6, 6.2)]],
    ".": [[(2.0, 5.55), (2.0, 5.7)]],
    ":": [[(2.0, 1.5), (2.0, 1.65)], [(2.0, 4.5), (2.0, 4.65)]],
    "+": [[(0.4, 3), (3.6, 3)], [(2, 1.4), (2, 4.6)]],
    "-": [[(0.4, 3), (3.6, 3)]],
    "/": [[(3.6, 0), (0.4, 6)]],
    " ": [],
}

# Advance width per character, in grid units (glyph body is 4 units wide).
ADVANCE = {" ": 3.0, ",": 2.6, ".": 2.6, ":": 2.6, "+": 4.4, "-": 4.4,
           "/": 4.2, "I": 4.4, "1": 4.6}
# Horizontal shift so narrow glyphs sit centred in their advance.
SHIFT = {",": -0.7, ".": -0.7, ":": -0.7, "+": -0.2, "-": -0.2,
         "/": -0.1, "I": -0.2, "1": -0.2}


class Canvas:
    """RGB raster in design coordinates, stored supersampled."""

    def __init__(self, size=SIZE, ss=SS):
        self.size = size
        self.ss = ss
        self.px = size * ss
        self.buf = bytearray(self.px * self.px * 3)

    # -- low level ------------------------------------------------------
    def _span(self, y, x0, x1, color):
        """Fill one supersampled scanline span [x0, x1)."""
        if y < 0 or y >= self.px:
            return
        x0 = max(0, x0)
        x1 = min(self.px, x1)
        if x1 <= x0:
            return
        start = (y * self.px + x0) * 3
        self.buf[start:start + (x1 - x0) * 3] = bytes(color) * (x1 - x0)

    # -- shapes (design coordinates) ------------------------------------
    def rect(self, x0, y0, x1, y1, color):
        ss = self.ss
        xa, xb = int(round(x0 * ss)), int(round(x1 * ss))
        for y in range(int(round(y0 * ss)), int(round(y1 * ss))):
            self._span(y, xa, xb, color)

    def rounded_rect(self, x0, y0, x1, y1, radius, color):
        r = min(radius, (x1 - x0) / 2, (y1 - y0) / 2)
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.ellipse(cx, cy, r, r, color)

    def ellipse(self, cx, cy, rx, ry, color):
        ss = self.ss
        y_lo = int(math.floor((cy - ry) * ss))
        y_hi = int(math.ceil((cy + ry) * ss))
        for y in range(y_lo, y_hi):
            dy = ((y + 0.5) / ss - cy) / ry
            if abs(dy) >= 1.0:
                continue
            half = rx * math.sqrt(1.0 - dy * dy)
            self._span(y, int(round((cx - half) * ss)),
                       int(round((cx + half) * ss)), color)

    def polygon(self, points, color):
        ss = self.ss
        ys = [p[1] for p in points]
        y_lo = int(math.floor(min(ys) * ss))
        y_hi = int(math.ceil(max(ys) * ss))
        n = len(points)
        for y in range(y_lo, y_hi):
            fy = (y + 0.5) / ss
            hits = []
            for i in range(n):
                ax, ay = points[i]
                bx, by = points[(i + 1) % n]
                if (ay <= fy < by) or (by <= fy < ay):
                    hits.append(ax + (fy - ay) * (bx - ax) / (by - ay))
            hits.sort()
            for i in range(0, len(hits) - 1, 2):
                self._span(y, int(round(hits[i] * ss)),
                           int(round(hits[i + 1] * ss)), color)

    def line(self, x0, y0, x1, y1, width, color):
        """Thick segment: stamp filled discs along its length."""
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(dist / max(0.6, width * 0.32)))
        r = width / 2.0
        for i in range(steps + 1):
            t = i / steps
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                          r, r, color)

    def polyline(self, points, width, color):
        for i in range(len(points) - 1):
            self.line(points[i][0], points[i][1],
                      points[i + 1][0], points[i + 1][1], width, color)
        if len(points) == 1:
            self.ellipse(points[0][0], points[0][1],
                         width / 2, width / 2, color)

    # -- text -------------------------------------------------------------
    def text_width(self, text, height, tracking=0.0):
        unit = height / 6.0
        total = sum(ADVANCE.get(ch, 5.0) for ch in text) * unit
        if len(text) > 1:
            total += tracking * (len(text) - 1)
        return total

    def text(self, text, x, y, height, color, weight=1.0, tracking=0.0,
             align="left"):
        """Draw text with its top at y.  align: left / center / right."""
        width = self.text_width(text, height, tracking)
        if align == "center":
            x -= width / 2.0
        elif align == "right":
            x -= width
        unit = height / 6.0
        stroke = max(1.6, height * 0.135 * weight)
        cursor = x
        for ch in text.upper():
            origin = cursor + SHIFT.get(ch, 0.0) * unit
            for stroke_pts in GLYPHS.get(ch, []):
                pts = [(origin + gx * unit, y + gy * unit)
                       for gx, gy in stroke_pts]
                self.polyline(pts, stroke, color)
            cursor += ADVANCE.get(ch, 5.0) * unit + tracking
        return width

    # -- output -----------------------------------------------------------
    def downsampled_rows(self):
        """Box-average the supersampled buffer to final-size RGB rows."""
        ss, size, px, buf = self.ss, self.size, self.px, self.buf
        area = ss * ss
        rows = []
        for oy in range(size):
            row = bytearray(size * 3)
            base_rows = [(oy * ss + k) * px * 3 for k in range(ss)]
            for ox in range(size):
                sx = ox * ss * 3
                for c in range(3):
                    total = 0
                    for rb in base_rows:
                        for k in range(ss):
                            total += buf[rb + sx + k * 3 + c]
                    row[ox * 3 + c] = (total + area // 2) // area
            rows.append(bytes(row))
        return rows


def png_bytes(rows, size=SIZE):
    raw = b"".join(b"\x00" + row for row in rows)

    def chunk(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload
                + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


# --------------------------------------------------------------------------
# Card drawing
# --------------------------------------------------------------------------
def draw_flag(cv, x, y, scale, pole_color, flag_color):
    """Pin flag: pole from (x, y) down scale*64, pennant to the right."""
    cv.line(x, y, x, y + 64 * scale, 4.5 * scale, pole_color)
    cv.polygon([(x, y + 2 * scale), (x + 40 * scale, y + 13 * scale),
                (x, y + 25 * scale)], flag_color)
    cv.ellipse(x, y + 66 * scale, 17 * scale, 5 * scale, GREEN_SOFT)


def draw_card():
    cv = Canvas()
    total = sum(h[2] for h in HOLES)
    par_total = sum(h[3] for h in HOLES)
    under = par_total - total

    # Links background: deep green with mown diagonal fairway stripes.
    cv.rect(0, 0, SIZE, SIZE, GREEN_DARK)
    for i in range(-3, 12):
        if i % 2:
            continue
        x = i * 150
        cv.polygon([(x, 0), (x + 75, 0), (x + 75 - 430, SIZE),
                    (x - 430, SIZE)], GREEN_MID)
    # Gentle vignette bands at top and bottom edges.
    cv.rect(0, 0, SIZE, 10, (8, 40, 27))
    cv.rect(0, SIZE - 10, SIZE, SIZE, (8, 40, 27))

    # Cream scorecard panel with a soft drop shadow.
    cv.rounded_rect(60, 56, 980, 988, 30, (6, 32, 21))
    cv.rounded_rect(52, 44, 972, 980, 30, CREAM)
    cv.rounded_rect(52, 44, 972, 980, 30, CREAM)  # settle corners
    # Gold keyline inside the panel edge.
    for x0, y0, x1, y1 in ((70, 62, 954, 64), (70, 960, 954, 962),
                           (70, 62, 72, 962), (952, 62, 954, 962)):
        cv.rect(x0, y0, x1, y1, GOLD)

    left, right = 96, 928

    # Header: event eyebrow, golfer name, holes badge.
    cv.text("THE WISP OPEN", left, 84, 30, (150, 110, 32), weight=1.15,
            tracking=7)
    cv.text("GOLF CARD", right, 84, 30, MUTED, weight=1.0, tracking=7,
            align="right")
    cv.text(GOLFER, left, 124, 62, INK, weight=1.2, tracking=4)
    draw_flag(cv, 866, 112, 0.85, INK, RED)
    cv.text("10/10", 866, 170, 27, INK, weight=1.2, align="center")
    cv.text("HOLES", 866, 203, 16, MUTED, weight=1.1, tracking=3,
            align="center")
    cv.rect(left, 200, 800, 203, GOLD)

    # Score strip: total / par / under-par verdict.
    strip_y, strip_h = 230, 80
    boxes = [
        (left, 372, CREAM_SHADE, INK, "TOTAL BYTES", f"{total:,}"),
        (388, 614, CREAM_SHADE, INK, "PAR", f"{par_total:,}"),
        (630, right, GREEN, CREAM, "UNDER PAR", f"-{under:,}"),
    ]
    for x0, x1, bg, fg, label, value in boxes:
        cv.rounded_rect(x0, strip_y, x1, strip_y + strip_h, 12, bg)
        label_color = GOLD if bg == GREEN else MUTED
        cv.text(label, (x0 + x1) / 2, strip_y + 9, 18, label_color,
                weight=1.15, tracking=3, align="center")
        cv.text(value, (x0 + x1) / 2, strip_y + 36, 36, fg,
                weight=1.3, align="center")

    # Table header.
    col_hole, col_name = 150, 212
    col_bytes, col_par, col_vs = 648, 782, 916
    head_y = 322
    cv.text("HOLE", col_hole, head_y, 21, MUTED, weight=1.2, tracking=2,
            align="center")
    cv.text("NAME", col_name, head_y, 21, MUTED, weight=1.2, tracking=2)
    cv.text("BYTES", col_bytes, head_y, 21, MUTED, weight=1.2, tracking=2,
            align="right")
    cv.text("PAR", col_par, head_y, 21, MUTED, weight=1.2, tracking=2,
            align="right")
    cv.text("VS PAR", col_vs, head_y, 21, MUTED, weight=1.2, tracking=2,
            align="right")
    cv.rect(left, head_y + 30, right, head_y + 33, INK)

    # Ten hole rows.
    row_y, row_h = 362, 45
    for idx, (num, name, score, par) in enumerate(HOLES):
        y = row_y + idx * row_h
        if idx % 2 == 0:
            cv.rounded_rect(left - 12, y - 4, right + 12, y + row_h - 6,
                            9, ROW_ALT)
        # Hole number in a green disc (wider for the two-digit tenth).
        cv.ellipse(col_hole, y + 17, 25 if num >= 10 else 19, 19, GREEN)
        cv.text(str(num), col_hole, y + 6, 23 if num >= 10 else 25,
                CREAM, weight=1.25, align="center")
        cv.text(name, col_name, y + 3, 31, INK, weight=1.2, tracking=1.5)
        cv.text(f"{score:,}", col_bytes, y + 1, 34, INK, weight=1.35,
                align="right")
        cv.text(f"{par:,}", col_par, y + 4, 29, MUTED, weight=1.1,
                align="right")
        diff = score - par
        diff_text = f"+{diff}" if diff > 0 else f"{diff}"
        cv.text(diff_text, col_vs, y + 3, 30,
                RED if diff > 0 else GREEN_SOFT, weight=1.3, align="right")

    # Total row: dark green band, cream figures.
    tot_y = row_y + 10 * row_h + 8
    cv.rounded_rect(left - 12, tot_y, right + 12, tot_y + 56, 12, GREEN)
    ty = tot_y + 11
    cv.text("TOTAL", col_name, ty, 34, CREAM, weight=1.3, tracking=2)
    cv.text(f"{total:,}", col_bytes, ty, 36, CREAM, weight=1.4,
            align="right")
    cv.text(f"{par_total:,}", col_par, ty + 2, 32, (205, 220, 196),
            weight=1.2, align="right")
    cv.text(f"-{under:,}", col_vs, ty, 34, (255, 214, 120), weight=1.4,
            align="right")

    # Footer: ball flight over a bunker to the pin, plus the story line.
    foot_y = tot_y + 56
    cv.text("BYTES ARE STROKES", left, foot_y + 22, 22, INK, weight=1.2,
            tracking=3)
    cv.text("9 UNDER - SPIRAL +98", left, foot_y + 52, 20, MUTED,
            weight=1.1, tracking=2)
    # Bunker and green at the right of the footer.
    cv.ellipse(742, foot_y + 66, 88, 17, SAND)
    cv.ellipse(742, foot_y + 62, 70, 12, (238, 214, 165))
    cv.ellipse(880, foot_y + 64, 52, 14, GREEN_SOFT)
    draw_flag(cv, 880, foot_y + 2, 0.92, INK, RED)
    # Dotted trajectory from the tee ball to the green.
    tee_x, tee_y = 520, foot_y + 68
    for i in range(15):
        t = i / 14.0
        x = tee_x + (856 - tee_x) * t
        y = tee_y - 62 * math.sin(math.pi * t) - 6 * t
        cv.ellipse(x, y, 4.2, 4.2, GOLD)
    cv.ellipse(tee_x, tee_y, 11.5, 11.5, INK)  # outline ring on cream
    cv.ellipse(tee_x, tee_y, 9.5, 9.5, WHITE)
    cv.ellipse(tee_x - 3, tee_y - 3, 3, 3, (210, 208, 196))

    return cv


def output_path():
    if len(sys.argv) > 1 and sys.argv[1]:
        return sys.argv[1]
    env_path = os.environ.get("OUTPUT_PATH")
    if env_path:
        return env_path
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return os.path.join(env_dir, "entry.png")
    return "/output/entry.png"


def main():
    path = output_path()
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    data = png_bytes(draw_card().downsampled_rows())
    with open(path, "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
