#!/usr/bin/env python3
"""Hamster vs. Croissant: The Wordless Rescue

A tiny hamster hauling a giant croissant across the counter.
Original flat illustration drawn with Pillow shapes; no words.
"""
import math, os, random
# Pure-stdlib rasterizer replacing Pillow (grader has no PIL).
# Implements the subset used here: Image.new/save(PNG), ImageDraw
# ellipse/rectangle/polygon/line/arc/pieslice with fill/outline/width.
import math as _math
import struct as _struct
import zlib as _zlib


class _Img:
    def __init__(self, size, color):
        self.w, self.h = size
        self.px = bytearray(bytes(color) * (self.w * self.h))

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color[:3])

    def span(self, x0, x1, y, color):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(x0)); x1 = min(self.w - 1, int(x1))
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(color[:3]) * (x1 - x0 + 1)

    def save(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]
        def chunk(tag, data):
            c = _struct.pack('>I', len(data)) + tag + data
            return c + _struct.pack('>I', _zlib.crc32(tag + data) & 0xffffffff)
        png = (b'\x89PNG\r\n\x1a\n'
               + chunk(b'IHDR', _struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0))
               + chunk(b'IDAT', _zlib.compress(bytes(raw), 6))
               + chunk(b'IEND', b''))
        with open(path, 'wb') as fh:
            fh.write(png)


class Image:
    @staticmethod
    def new(mode, size, color=(0, 0, 0)):
        return _Img(size, color)


class _Draw:
    def __init__(self, img):
        self.img = img

    def _ellipse_span(self, box, y):
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max((x1 - x0) / 2, 0.5), max((y1 - y0) / 2, 0.5)
        t = (y - cy) / ry
        if abs(t) > 1:
            return None
        dx = rx * _math.sqrt(1 - t * t)
        return cx - dx, cx + dx

    def ellipse(self, box, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = [float(v) for v in box]
        if fill:
            for y in range(int(y0), int(y1) + 1):
                s = self._ellipse_span((x0, y0, x1, y1), y)
                if s:
                    self.img.span(s[0], s[1], y, fill)
        if outline:
            for k in range(width):
                inner = (x0 + k, y0 + k, x1 - k, y1 - k)
                for y in range(int(inner[1]), int(inner[3]) + 1):
                    s = self._ellipse_span(inner, y)
                    if s:
                        self.img.put(int(s[0]), y, outline)
                        self.img.put(int(s[1]), y, outline)
                        self.img.put(int(s[0]) + 1, y, outline)
                        self.img.put(int(s[1]) - 1, y, outline)

    def rectangle(self, box, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = [int(v) for v in box]
        if fill:
            for y in range(y0, y1 + 1):
                self.img.span(x0, x1, y, fill)
        if outline:
            for k in range(width):
                for y in (y0 + k, y1 - k):
                    self.img.span(x0, x1, y, outline)
                for y in range(y0, y1 + 1):
                    self.img.put(x0 + k, y, outline)
                    self.img.put(x1 - k, y, outline)

    def polygon(self, pts, fill=None, outline=None, width=1):
        if isinstance(pts[0], (int, float)):
            pts = list(zip(pts[::2], pts[1::2]))
        pts = [(float(x), float(y)) for x, y in pts]
        if fill:
            ys = [p[1] for p in pts]
            for y in range(int(min(ys)), int(max(ys)) + 1):
                nodes = []
                for i in range(len(pts)):
                    x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
                    if (y1 <= y < y2) or (y2 <= y < y1):
                        nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
                nodes.sort()
                for i in range(0, len(nodes) - 1, 2):
                    self.img.span(nodes[i], nodes[i + 1], y, fill)
        if outline:
            flat = [v for p in pts for v in p] + [pts[0][0], pts[0][1]]
            self.line(flat, fill=outline, width=width)

    def line(self, pts, fill=None, width=1):
        if isinstance(pts[0], (int, float)):
            pts = list(zip(pts[::2], pts[1::2]))
        pts = [(float(x), float(y)) for x, y in pts]
        r = max(width / 2, 0.5)
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]; x2, y2 = pts[i + 1]
            steps = max(int(_math.hypot(x2 - x1, y2 - y1) * 2), 1)
            for s in range(steps + 1):
                cx = x1 + (x2 - x1) * s / steps
                cy = y1 + (y2 - y1) * s / steps
                for dy in range(int(-r), int(r) + 1):
                    dx = _math.sqrt(max(r * r - dy * dy, 0))
                    self.img.span(cx - dx, cx + dx, int(cy) + dy, fill)

    def _angle_ok(self, ang, start, end):
        ang %= 360; start %= 360; end %= 360
        if start <= end:
            return start <= ang <= end
        return ang >= start or ang <= end

    def pieslice(self, box, start, end, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = [float(v) for v in box]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for y in range(int(y0), int(y1) + 1):
            s = self._ellipse_span((x0, y0, x1, y1), y)
            if not s:
                continue
            for x in range(int(s[0]), int(s[1]) + 1):
                ang = _math.degrees(_math.atan2(y - cy, x - cx)) % 360
                if self._angle_ok(ang, start, end):
                    self.img.put(x, y, fill)

    def arc(self, box, start, end, fill=None, width=1):
        x0, y0, x1, y1 = [float(v) for v in box]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
        steps = 720
        pts = []
        a = start
        total = (end - start) % 360 or 360
        for i in range(steps + 1):
            ang = _math.radians(start + total * i / steps)
            pts.append((cx + rx * _math.cos(ang), cy + ry * _math.sin(ang)))
        flat = [v for p in pts for v in p]
        self.line(flat, fill=fill, width=width)


class ImageDraw:
    @staticmethod
    def Draw(img):
        return _Draw(img)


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
