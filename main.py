#!/usr/bin/env python3
"""The Wisp Open golf card for Nebulanime.

Every byte count below is the size the judge at runbynobody.com/golf
recorded for the program actually sent for that hole (24 Dec 2026):
10 of 10 holes passed, 2,728 bytes against a par of 3,540.
Deterministic PIL drawing, supersampled 2x, no network.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SS = 2
W = H = 1024

# n, id, name, par, bytes (judge-recorded)
HOLES = [
    (1, "sum", "Add what you can", 170, 101),
    (2, "fizz", "Fizz by the rules", 234, 163),
    (3, "letters", "Letter count", 227, 166),
    (4, "say", "Look and say", 250, 191),
    (5, "roman", "Roman sum", 406, 338),
    (6, "spiral", "Number spiral", 238, 336),
    (7, "life", "Game of life", 511, 352),
    (8, "factors", "Prime factors", 315, 194),
    (9, "maze", "The way out", 596, 513),
    (10, "calc", "The calculator", 593, 374),
]
TOTAL = sum(h[4] for h in HOLES)          # 2728
PAR_TOTAL = sum(h[3] for h in HOLES)      # 3540

INK = (18, 48, 38)
CREAM = (255, 248, 231)
GOLD = (233, 185, 73)
RED = (214, 69, 65)
PURPLE = (108, 59, 255)
MUTED = (96, 118, 106)
GREEN_TXT = (23, 114, 69)
AMBER_TXT = (176, 84, 20)


def font(size, bold=True, mono=False):
    names = []
    if mono:
        names = ["DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf"]
    elif bold:
        names = ["DejaVuSans-Bold.ttf", "NotoSans-Bold.ttf"]
    else:
        names = ["DejaVuSans.ttf", "NotoSans-Regular.ttf"]
    for base in ("/usr/share/fonts/truetype/dejavu/",
                 "/usr/share/fonts/truetype/noto/", ""):
        for name in names:
            try:
                return ImageFont.truetype(base + name, size * SS)
            except OSError:
                continue
    return ImageFont.load_default(size=size * SS)


def S(v):
    return v * SS


def box(x0, y0, x1, y1):
    return (S(x0), S(y0), S(x1), S(y1))


def text(d, xy, s, f, fill, anchor="la", spacing=0):
    if spacing:
        x, y = xy
        total = sum(d.textlength(ch, font=f) / SS for ch in s) \
            + spacing * (len(s) - 1)
        if anchor[0] == "r":
            x -= total
        elif anchor[0] == "m":
            x -= total / 2
        # vertical: PIL anchors la/lm; approximate middle by ascent offset
        va = anchor[1] if len(anchor) > 1 else "a"
        sub = "lm" if va == "m" else "la"
        for ch in s:
            d.text((S(x), S(y)), ch, font=f, fill=fill, anchor=sub)
            x += d.textlength(ch, font=f) / SS + spacing
        return x
    d.text((S(xy[0]), S(xy[1])), s, font=f, fill=fill, anchor=anchor)


def width(d, s, f):
    return d.textlength(s, font=f) / SS


def background(img):
    d = ImageDraw.Draw(img)
    top, bot = (8, 52, 38), (22, 110, 72)
    for i in range(H * SS):
        t = i / (H * SS - 1)
        col = tuple(int(top[c] + (bot[c] - top[c]) * t) for c in range(3))
        d.line([(0, i), (W * SS, i)], fill=col)
    # mowing stripes, diagonal bands of slightly lighter green
    stripe = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(stripe)
    for k in range(-4, 14):
        x = k * 150
        sd.polygon([(S(x), S(H)), (S(x + 75), S(H)),
                    (S(x + 75 + 420), 0), (S(x + 420), 0)],
                   fill=(255, 255, 220, 16))
    img.alpha_composite(stripe)
    d = ImageDraw.Draw(img)
    # distant hills along the bottom, two tones
    d.ellipse(box(-260, 900, 420, 1180), fill=(13, 74, 50))
    d.ellipse(box(560, 920, 1280, 1200), fill=(11, 64, 44))
    d.ellipse(box(180, 960, 860, 1220), fill=(16, 86, 57))
    # sand bunker, bottom left corner, clear of the footer text
    d.ellipse(box(-90, 978, 170, 1070), fill=(238, 214, 160))
    d.ellipse(box(-60, 990, 140, 1056), fill=(246, 226, 182))
    return d


def wisp(img, cx, cy, r):
    """The little purple wisp, with a soft glow."""
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(cx - r * 1.7, cy - r * 1.7, cx + r * 1.7, cy + r * 1.7),
               fill=PURPLE + (90,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(S(18))))
    d = ImageDraw.Draw(img)
    # body: dome with a wavy tail
    d.pieslice(box(cx - r, cy - r, cx + r, cy + r), 180, 360, fill=PURPLE)
    d.rectangle(box(cx - r, cy, cx + r, cy + r * 0.55), fill=PURPLE)
    tail = []
    steps = 5
    for i in range(steps + 1):
        x = cx - r + 2 * r * i / steps
        tail.append((S(x), S(cy + r * 0.55)))
        if i < steps:
            tail.append((S(x + r / steps), S(cy + r * 1.05)))
    d.polygon(tail, fill=PURPLE)
    # lit side
    d.pieslice(box(cx - r, cy - r, cx + r * 0.25, cy + r * 0.6),
               180, 300, fill=(140, 96, 255))
    # eyes
    for ex in (-0.38, 0.38):
        d.ellipse(box(cx + ex * r - r * 0.13, cy - r * 0.28,
                      cx + ex * r + r * 0.13, cy + r * 0.14), fill=CREAM)
    return d


def flag_scene(img):
    """Flagstick, cup and ball, top right, with a dotted ball flight."""
    d = ImageDraw.Draw(img)
    # dotted trajectory arcing in from the left
    import math
    for i in range(15):
        t = i / 14
        x = 692 + 176 * t
        y = 150 - 96 * math.sin(math.pi * t) - 4 * t
        r = 3.2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 248, 231, 200))
    # green mound + cup
    d.ellipse(box(792, 138, 992, 196), fill=(27, 128, 82))
    d.ellipse(box(820, 146, 964, 188), fill=(36, 148, 96))
    d.ellipse(box(876, 158, 908, 172), fill=(8, 40, 28))
    # flagstick and flag
    d.line([S(892), S(164), S(892), S(44)], fill=CREAM, width=S(5))
    d.polygon([(S(892), S(44)), (S(892), S(88)), (S(952), S(66))], fill=RED)
    d.polygon([(S(892), S(44)), (S(892), S(66)), (S(922), S(55))],
              fill=(232, 96, 90))
    # ball beside the cup, with dimples and shadow
    d.ellipse(box(928, 166, 962, 176), fill=(10, 60, 42))
    d.ellipse(box(930, 140, 960, 170), fill=(255, 255, 252))
    for dx, dy in ((8, 8), (17, 6), (12, 15), (21, 14), (6, 18)):
        d.ellipse(box(930 + dx, 140 + dy, 934 + dx, 144 + dy),
                  fill=(205, 212, 205))
    return d


def header(img):
    d = wisp(img, 104, 92, 46)
    text(d, (176, 40), "THE WISP OPEN", font(30), GOLD, spacing=7)
    text(d, (172, 78), "Nebulanime", font(78), CREAM)
    text(d, (176, 166), "10 of 10 holes solved  ·  bytes are strokes",
         font(27, bold=False), (214, 236, 220))
    return flag_scene(img)


def card(img):
    # soft shadow, then the cream scorecard
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle(box(56, 222, 968, 912), radius=S(26),
                         fill=(0, 0, 0, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(S(10))))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box(56, 214, 968, 904), radius=S(26), fill=CREAM)
    d.rounded_rectangle(box(56, 214, 968, 904), radius=S(26),
                        outline=GOLD, width=S(3))
    d.rounded_rectangle(box(70, 228, 954, 890), radius=S(20),
                        outline=(222, 205, 164), width=S(2))

    # column geometry
    x_no, x_name, x_par, x_bytes, x_vs = 104, 152, 596, 742, 946
    f_head = font(21)
    f_name = font(28)
    f_id = font(20, mono=True)
    f_num = font(27, bold=False)
    f_bytes = font(36)
    f_vs = font(21)

    text(d, (x_no, 246), "HOLE", f_head, MUTED, spacing=3)
    text(d, (x_par, 246), "PAR", f_head, MUTED, anchor="ra", spacing=3)
    text(d, (x_bytes, 246), "BYTES", f_head, MUTED, anchor="ra", spacing=3)
    text(d, (x_vs, 246), "VS PAR", f_head, MUTED, anchor="ra", spacing=3)
    d.line([S(92), S(282), S(932), S(282)], fill=GOLD, width=S(3))

    y = 292
    row_h = 52
    for n, hid, name, par, b in HOLES:
        cy = y + row_h / 2
        if n % 2 == 0:
            d.rounded_rectangle(box(84, y + 2, 940, y + row_h - 2),
                                radius=S(10), fill=(243, 236, 214))
        # hole number disc
        d.ellipse(box(x_no - 19, cy - 19, x_no + 19, cy + 19), fill=INK)
        text(d, (x_no, cy), str(n), font(22), CREAM, anchor="mm")
        text(d, (x_name, cy - 1), name, f_name, INK, anchor="lm")
        nw = width(d, name, f_name)
        text(d, (x_name + nw + 14, cy + 2), hid, f_id, MUTED, anchor="lm")
        text(d, (x_par, cy), str(par), f_num, MUTED, anchor="rm")
        text(d, (x_bytes, cy), str(b), f_bytes, INK, anchor="rm")
        diff = b - par
        label = f"{diff:+d}"
        tw = width(d, label, f_vs)
        pill_w = tw + 26
        fill = (223, 242, 226) if diff < 0 else (253, 227, 215)
        col = GREEN_TXT if diff < 0 else AMBER_TXT
        d.rounded_rectangle(box(x_vs - pill_w, cy - 17, x_vs, cy + 17),
                            radius=S(17), fill=fill)
        text(d, (x_vs - pill_w / 2, cy), label, f_vs, col, anchor="mm")
        y += row_h

    # total bar
    d.rounded_rectangle(box(84, y + 8, 940, y + 76), radius=S(14), fill=INK)
    text(d, (112, y + 42), "TOTAL", font(26), GOLD, anchor="lm", spacing=4)
    text(d, (392, y + 42), f"{TOTAL:,} bytes", font(40), CREAM, anchor="mm")
    text(d, (912, y + 42), f"{PAR_TOTAL - TOTAL} UNDER PAR",
         font(30), (140, 230, 170), anchor="rm")
    return d


def footer(img):
    d = ImageDraw.Draw(img)
    text(d, (512, 944),
         "runbynobody.com/golf  ·  par 3,540  ·  every program passed the judge",
         font(23, bold=False), (222, 240, 226), anchor="ma")
    text(d, (512, 976), "24 December 2026", font(20, bold=False),
         (170, 205, 184), anchor="ma")


def main():
    img = Image.new("RGBA", (W * SS, H * SS), (8, 52, 38, 255))
    background(img)
    header(img)
    card(img)
    footer(img)
    out_img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.path.isdir("/output"):
        out = "/output/entry.png"
    else:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
    out_img.save(out, "PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()
