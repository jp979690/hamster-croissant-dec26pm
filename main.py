#!/usr/bin/env python3
"""Hamster vs. Croissant: The Wordless Rescue

A tiny hamster hauling a giant croissant across the counter.
Original flat illustration drawn with Pillow shapes; no words.
"""
import math, os, random
from PIL import Image, ImageDraw

W = H = 1024
random.seed(20261226)

def main():
    img = Image.new("RGB", (W, H), (250, 238, 214))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 700, W, H], fill=(196, 150, 102))          # counter
    for x in range(0, W, 160):
        d.line([x, 700, x, H], fill=(172, 128, 84), width=4)
    d.rectangle([60, 120, 340, 420], fill=(214, 232, 240))      # window
    d.line([200, 120, 200, 420], fill=(250, 238, 214), width=10)
    d.line([60, 270, 340, 270], fill=(250, 238, 214), width=10)
    d.ellipse([720, 150, 800, 230], fill=(246, 198, 92))        # hanging lamp glow
    d.line([760, 0, 760, 150], fill=(90, 70, 50), width=6)
    # giant croissant: layered golden arcs
    cx, cy = 640, 560
    for i, (rx, ry, col) in enumerate([(330, 200, (214, 138, 58)),
                                       (280, 165, (226, 154, 66)),
                                       (215, 128, (238, 172, 82)),
                                       (145, 92, (246, 190, 104)),
                                       (78, 58, (252, 206, 128))]):
        d.pieslice([cx - rx, cy - ry, cx + rx, cy + ry], 200, 340, fill=col)
        d.pieslice([cx - rx, cy - ry + 60, cx + rx, cy + ry + 60], 20, 160, fill=col)
    for a in range(-70, 80, 24):                               # flaky ridges
        x = cx + 250 * math.sin(math.radians(a))
        d.arc([x - 60, cy - 150, x + 60, cy + 170], 250, 110,
              fill=(186, 112, 44), width=9)
    for _ in range(70):                                         # crumbs
        x, y = random.gauss(520, 260), random.gauss(760, 40)
        r = random.uniform(3, 9)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(222, 164, 84))
    # rope from croissant to hamster harness
    d.line([380, 600, 300, 640], fill=(150, 110, 70), width=7)
    # tiny determined hamster, leaning back, feet braced
    fur, cream, pink = (232, 170, 96), (252, 238, 214), (244, 168, 168)
    d.ellipse([120, 600, 330, 800], fill=fur)                   # body
    d.ellipse([150, 660, 300, 800], fill=cream)                 # belly
    d.ellipse([96, 548, 176, 628], fill=fur)                    # ear
    d.ellipse([112, 564, 160, 612], fill=pink)
    d.ellipse([238, 556, 318, 636], fill=fur)
    d.ellipse([254, 572, 302, 620], fill=pink)
    d.ellipse([150, 690, 205, 745], fill=cream)                 # cheek pouches
    d.ellipse([245, 690, 300, 745], fill=cream)
    d.ellipse([176, 640, 202, 666], fill=(40, 32, 28))          # eyes, straining
    d.ellipse([248, 640, 274, 666], fill=(40, 32, 28))
    d.line([168, 628, 206, 640], fill=(120, 80, 40), width=7)   # brows
    d.line([282, 628, 244, 640], fill=(120, 80, 40), width=7)
    d.polygon([(216, 700), (234, 700), (225, 714)], fill=pink)  # nose
    d.arc([205, 706, 245, 736], 15, 165, fill=(120, 80, 40), width=5)
    d.line([300, 680, 368, 636], fill=fur, width=26)            # arms on rope
    d.line([296, 720, 360, 664], fill=fur, width=26)
    d.ellipse([352, 618, 392, 656], fill=pink)
    d.ellipse([130, 786, 220, 824], fill=pink)                  # braced feet
    d.ellipse([240, 786, 330, 824], fill=pink)
    for i in range(5):                                          # sweat drops
        x, y = 120 + i * 46, 520 - (i % 2) * 34
        d.polygon([(x, y - 22), (x - 11, y + 8), (x + 11, y + 8)],
                  fill=(120, 190, 230))
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img.save(os.path.join(out, "entry.png"))

if __name__ == "__main__":
    main()

# Revision 2026-12-26 afternoon: re-ran locally, output verified.
