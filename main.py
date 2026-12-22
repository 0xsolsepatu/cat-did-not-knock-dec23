#!/usr/bin/env python3
"""The cat clearly did not knock over that mug — one 1024x1024 PNG."""
import math
import os
from PIL import Image, ImageDraw

S = 2
W = 1024
INK = (58, 40, 34)
CREAM = (255, 248, 236)
COFFEE = (96, 54, 32)
COFFEE_DK = (66, 36, 22)


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, W * S), (250, 232, 205))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, b, fill, outline=None, width=7):
        self.d.ellipse(box(*b), fill=fill,
                       outline=outline, width=sc(width) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=None, width=7):
        self.ellipse((cx - r, cy - r, cx + r, cy + r), fill, outline, width)

    def rrect(self, b, rad, fill, outline=None, width=7):
        self.d.rounded_rectangle(box(*b), radius=sc(rad), fill=fill,
                                 outline=outline, width=sc(width) if outline else 1)

    def poly(self, seq, fill, outline=None, width=7):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.line(seq + [seq[0]], outline, width)

    def line(self, seq, fill, width=7):
        self.d.line(pts(seq), fill=fill, width=sc(width), joint="curve")
        for x, y in seq:
            self.circle(x, y, width / 2, fill)

    def arc(self, b, a0, a1, fill, width=7):
        self.d.arc(box(*b), a0, a1, fill=fill, width=sc(width))

    def bezier(self, p0, p1, p2, p3, fill, width=7, n=48):
        seq = []
        for i in range(n + 1):
            t = i / n
            u = 1 - t
            x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
            y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
            seq.append((x, y))
        self.line(seq, fill, width)
        return seq


def room(c):
    # warm wall with a soft vertical gradient
    top, bot = (252, 236, 208), (244, 205, 168)
    for y in range(700):
        t = y / 700
        col = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        c.d.rectangle([0, sc(y), W * S, sc(y + 1)], fill=col)
    # wainscot line + panels
    c.d.rectangle(box(0, 596, W, 700), fill=(238, 196, 152))
    c.line([(0, 596), (W, 596)], (196, 150, 106), 7)
    for x in (90, 330, 570, 810):
        c.rrect((x, 622, x + 180, 682), 12, None, (205, 162, 116), 5)
    # window, top right, morning light
    c.rrect((668, 62, 962, 402), 22, (255, 252, 244), INK, 9)
    c.rrect((692, 86, 938, 378), 14, (178, 224, 240))
    c.circle(868, 152, 40, (255, 216, 110), (240, 178, 64), 6)
    for (x, y, wdt) in [(770, 150, 130), (852, 250, 160), (742, 318, 110)]:
        c.ellipse((x - wdt / 2, y - 20, x + wdt / 2, y + 20), (255, 255, 255, 225))
        c.ellipse((x - wdt / 4, y - 38, x + wdt / 4, y + 6), (255, 255, 255, 225))
    c.line([(815, 86), (815, 378)], (255, 252, 244), 16)
    c.line([(692, 232), (938, 232)], (255, 252, 244), 16)
    # curtains
    for x0 in (640, 928):
        c.poly([(x0, 48), (x0 + 62, 48), (x0 + 46, 330), (x0 + 30, 420),
                (x0 + 4, 330)], (214, 96, 84), INK, 7)
        c.line([(x0 + 24, 70), (x0 + 26, 380)], (176, 70, 62), 7)
    c.line([(628, 48), (1000, 48)], (150, 104, 70), 12)
    # picture frame hanging crooked — something happened here
    fr = Image.new("RGBA", (360 * S, 300 * S), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fr)
    fd.rounded_rectangle(box(20, 20, 340, 280), radius=sc(14),
                         fill=(150, 104, 70, 255), outline=INK + (255,), width=sc(8))
    fd.rounded_rectangle(box(48, 48, 312, 252), radius=sc(8), fill=(214, 238, 226, 255))
    fd.ellipse(box(120, 150, 240, 240), fill=(96, 170, 120, 255))       # hill
    fd.ellipse(box(70, 84, 150, 140), fill=(255, 255, 255, 255))        # cloud
    fd.ellipse(box(238, 70, 292, 124), fill=(255, 216, 110, 255))       # sun
    fd.polygon(pts([(150, 210), (180, 130), (210, 210)]), fill=(70, 130, 90, 255))
    fr = fr.rotate(9, resample=Image.BICUBIC, expand=True)
    c.img.paste(fr, (sc(52), sc(58)), fr)
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # hanging plant, top-left of the window, one leaf missing
    c.line([(560, 0), (560, 92)], (150, 104, 70), 6)
    c.poly([(512, 92), (608, 92), (588, 168), (532, 168)], (196, 110, 76), INK, 7)
    for (x, y, dx, dy) in [(532, 96, -52, -34), (560, 88, -8, -56), (588, 96, 48, -38),
                           (522, 120, -64, 22), (598, 122, 62, 26), (560, 168, 6, 62)]:
        c.line([(560, 104), (560 + dx, 104 + dy)], (70, 150, 88), 9)
        c.ellipse((560 + dx - 26, 104 + dy - 16, 560 + dx + 26, 104 + dy + 16),
                  (96, 186, 110), (58, 130, 72), 5)


def table(c):
    # tabletop the cat sits on, front edge toward the viewer
    c.d.rectangle(box(0, 700, W, W), fill=(186, 128, 82))
    c.d.rectangle(box(0, 700, W, 756), fill=(206, 150, 100))
    c.line([(0, 700), (W, 700)], (140, 92, 56), 8)
    c.line([(0, 756), (W, 756)], (150, 100, 62), 6)
    for i, y in enumerate((806, 862, 918, 972)):
        seq = [(x, y + 7 * math.sin(x / 150 + i * 2)) for x in range(0, W + 1, 64)]
        c.line(seq, (168, 112, 70, 170), 5)
    for (x, y) in [(120, 836), (940, 884), (300, 946)]:
        c.ellipse((x - 30, y - 10, x + 30, y + 10), None, (150, 100, 62, 190), 5)


def spill(c):
    # glossy coffee puddle spreading from the mug toward the viewer
    for (x, y, rx, ry) in [(760, 848, 230, 62), (640, 886, 170, 52),
                           (880, 892, 150, 48), (540, 848, 96, 36),
                           (712, 922, 190, 44), (946, 824, 74, 30)]:
        c.ellipse((x - rx, y - ry, x + rx, y + ry), COFFEE)
    for (x, y, rx, ry) in [(724, 838, 150, 34), (636, 880, 96, 24),
                           (848, 886, 84, 22)]:
        c.ellipse((x - rx, y - ry, x + rx, y + ry), (124, 76, 44))
    # shine streaks on the puddle
    c.arc((600, 806, 920, 900), 168, 228, (255, 226, 190, 210), 10)
    c.arc((520, 846, 760, 932), 176, 224, (255, 226, 190, 170), 8)
    # drips running off the front edge of the table
    for (x, ln) in [(628, 74), (742, 108), (858, 62)]:
        c.line([(x, 940), (x, 940 + ln)], COFFEE, 17)
        c.circle(x, 946 + ln, 13, COFFEE)
        c.circle(x - 4, 940 + ln - 8, 4, (255, 226, 190))
    # splatter dots + scattered coffee beans
    for (x, y, r) in [(500, 800, 9), (972, 762, 8), (586, 768, 7),
                      (918, 946, 10), (452, 884, 7), (806, 782, 6)]:
        c.circle(x, y, r, COFFEE)
    for (x, y, a) in [(540, 928, 24), (962, 896, -30), (486, 824, 50),
                      (896, 796, 12)]:
        c.ellipse((x - 17, y - 11, x + 17, y + 11), (110, 66, 40), COFFEE_DK, 4)
        c.arc((x - 12, y - 8, x + 12, y + 8), a, a + 170, COFFEE_DK, 4)
    # one fallen plant leaf, floating in the coffee like evidence
    c.ellipse((806, 856, 874, 892), (96, 186, 110), (58, 130, 72), 5)
    c.line([(812, 888), (868, 860)], (58, 130, 72), 4)
    # flipped spoon, abandoned in front of the puddle
    c.line([(700, 968), (806, 930)], (196, 204, 214), 13)
    c.ellipse((660, 948, 724, 992), (220, 228, 238), (140, 152, 168), 6)
    c.ellipse((676, 958, 710, 982), COFFEE)


def pawprint(c, x, y, s=1.0, alpha=235, base=None):
    col = (base or COFFEE) + (alpha,)
    c.ellipse((x - 17 * s, y - 6 * s, x + 17 * s, y + 20 * s), col)
    for dx, dy in [(-24, -14), (-8, -22), (9, -22), (24, -13)]:
        c.ellipse((x + dx * s - 8 * s, y + dy * s - 9 * s,
                   x + dx * s + 8 * s, y + dy * s + 9 * s), col)


def cat(c):
    fur, fur_dk, stripe = (244, 166, 88), (214, 128, 62), (196, 104, 48)
    # tail curled primly around the front, tip flicking up at the side
    c.bezier((566, 800), (640, 884), (430, 952), (268, 916), fur, 64)
    c.bezier((268, 916), (196, 900), (188, 820), (238, 776), fur, 56)
    for t in (0.18, 0.4, 0.62, 0.84):
        x = 566 + (268 - 566) * t
        y = 856 + 62 * math.sin(t * math.pi)
        c.line([(x, y - 26), (x - 12, y + 24)], stripe, 15)
    c.circle(244, 768, 34, CREAM, INK, 6)                            # tail tip
    # sitting body: a neat pear
    c.ellipse((222, 486, 592, 906), fur, INK, 10)
    c.ellipse((306, 574, 508, 884), CREAM)                           # chest/belly
    for (x0, y, x1) in [(238, 612, 312), (244, 690, 316), (502, 612, 576),
                        (498, 690, 570)]:
        c.arc((x0, y - 34, x1, y + 34), 300, 60, stripe, 15)         # flank stripes
    # haunches
    c.ellipse((208, 742, 356, 900), fur, INK, 8)
    c.ellipse((458, 742, 606, 900), fur, INK, 8)
    c.ellipse((232, 856, 348, 912), CREAM, INK, 7)                   # back paws
    c.ellipse((466, 856, 582, 912), CREAM, INK, 7)
    for x in (268, 300, 502, 534):
        c.line([(x, 878), (x, 900)], (196, 160, 140), 6)
    # front legs straight down, paws placed together like a statue
    c.rrect((336, 700, 402, 884), 30, fur, INK, 8)
    c.rrect((414, 700, 480, 884), 30, fur, INK, 8)
    for x in (369, 447):
        c.arc((x - 30, 724, x + 30, 776), 20, 160, stripe, 13)
        c.arc((x - 30, 786, x + 30, 838), 20, 160, stripe, 13)
    c.ellipse((326, 852, 412, 910), CREAM, INK, 7)
    c.ellipse((404, 852, 490, 910), CREAM, INK, 7)
    for x in (356, 382, 434, 460):
        c.line([(x, 874), (x, 898)], (196, 160, 140), 6)
    # ...except the right front paw is stained with coffee
    c.ellipse((404, 852, 490, 910), COFFEE, INK, 7)
    c.ellipse((416, 860, 478, 900), (124, 76, 44))
    for x in (434, 460):
        c.line([(x, 874), (x, 898)], (255, 226, 190), 6)
    c.circle(496, 896, 10, COFFEE)

    # ears: one perfectly upright, one tilted a suspicious degree
    c.poly([(268, 330), (238, 140), (404, 238)], fur, INK, 10)
    c.poly([(284, 298), (272, 196), (366, 252)], (255, 176, 178))
    c.poly([(546, 330), (600, 152), (418, 238)], fur, INK, 10)
    c.poly([(532, 298), (566, 202), (458, 252)], (255, 176, 178))
    for (x, y, dx) in [(252, 168, -26), (588, 180, 26)]:
        c.line([(x, y), (x + dx, y - 34)], fur_dk, 9)                # ear tufts
    # head
    c.ellipse((214, 216, 602, 580), fur, INK, 10)
    c.ellipse((292, 380, 524, 582), CREAM)                           # muzzle
    for dx in (-64, 0, 64):                                          # forehead stripes
        c.line([(408 + dx, 238), (408 + dx * 0.8, 300)], stripe, 16)
    for (x, y) in [(238, 420), (578, 420)]:
        c.line([(x, y), (x + (36 if x < 408 else -36), y + 14)], stripe, 14)
    c.circle(282, 486, 32, (255, 160, 150, 150))                     # cheeks
    c.circle(534, 486, 32, (255, 160, 150, 150))
    # THE FACE: enormous innocent eyes, looking up and away from the mug
    for cx in (330, 486):
        c.ellipse((cx - 52, 348, cx + 52, 486), (255, 255, 255), INK, 8)
        c.circle(cx - 16, 402, 30, (64, 140, 92))                    # iris, up-left
        c.circle(cx - 16, 402, 17, (34, 28, 36))                     # pupil
        c.circle(cx - 26, 388, 9, (255, 255, 255))
        c.circle(cx - 4, 416, 5, (255, 255, 255))
    c.arc((268, 306, 392, 372), 196, 338, INK, 11)                   # raised brows
    c.arc((424, 306, 548, 372), 202, 344, INK, 11)
    # tiny nose, flat little mouth — not a flicker of guilt
    c.poly([(388, 486), (428, 486), (408, 510)], (244, 120, 140), INK, 5)
    c.line([(408, 510), (408, 526)], INK, 6)
    c.line([(378, 534), (438, 534)], INK, 8)
    # whiskers, one with a coffee droplet still hanging off it
    for (x0, y0, x1, y1) in [(300, 492, 176, 462), (298, 516, 182, 524),
                             (302, 540, 196, 578), (516, 492, 640, 462),
                             (518, 516, 634, 524), (514, 540, 620, 578)]:
        c.line([(x0, y0), (x1, y1)], (255, 255, 255), 6)
    c.circle(634, 532, 11, COFFEE)
    c.circle(630, 528, 4, (255, 226, 190))
    c.circle(452, 552, 8, COFFEE)                                    # droplet on chin


def mug(c):
    # mug tipped on its side, mouth toward the cat, handle in the air
    c.arc((742, 596, 912, 742), 180, 360, (196, 52, 52), 30)         # handle
    c.arc((742, 596, 912, 742), 180, 360, INK, 5)
    # body lying sideways
    c.poly([(716, 648), (902, 664), (902, 812), (716, 828)],
           (224, 66, 66), INK, 10)
    c.ellipse((862, 660, 942, 816), (196, 52, 52), INK, 9)          # base
    c.ellipse((886, 692, 926, 784), (240, 240, 244), INK, 6)
    # white band + paw print on the mug
    c.poly([(796, 654), (852, 658), (852, 818), (796, 822)], CREAM)
    pawprint(c, 824, 724, 0.85)
    # open mouth of the mug, coffee still inside the rim
    c.ellipse((660, 640, 772, 836), (255, 250, 242), INK, 10)
    c.ellipse((682, 664, 756, 812), COFFEE_DK)
    c.ellipse((694, 700, 742, 800), COFFEE)
    c.arc((682, 664, 756, 812), 96, 220, (255, 226, 190, 220), 9)
    # last coffee pouring out of the lip into the puddle
    c.bezier((688, 812), (660, 852), (676, 876), (652, 902), COFFEE, 20)
    # steam curls rising off mug and puddle
    for (x, y, hgt) in [(724, 612, 120), (838, 786, 104), (640, 800, 92)]:
        c.bezier((x, y), (x - 36, y - hgt * 0.36), (x + 36, y - hgt * 0.66),
                 (x - 8, y - hgt), (255, 255, 255, 175), 11)


def main():
    c = Canvas()
    room(c)
    table(c)
    spill(c)
    cat(c)
    # the trail nobody is supposed to notice: prints from puddle to paw
    pawprint(c, 636, 900, 0.95, base=(214, 164, 110))
    pawprint(c, 566, 952, 0.9)
    pawprint(c, 496, 962, 0.85)
    mug(c)
    img = c.img.resize((W, W), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    main()
