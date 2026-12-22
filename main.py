"""The Cat Clearly Did Not Knock Over That Mug - make.fun #bounty u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22
Comedy art entry: pure stdlib, 1024x1024 flat-vector innocent cat scene."""

import struct
import zlib
import math
import os
import binascii

W = H = 1024
fb = bytearray(W * H * 3)

# ============================== helpers ==============================

def _coerce(c):
    if isinstance(c, (tuple, list)):
        r, g, b = int(c[0]), int(c[1]), int(c[2])
    elif isinstance(c, int):
        r = g = b = c
    else:
        r = g = b = 128
    r = max(0, min(255, r))
    g = max(0, min(255, g))
    b = max(0, min(255, b))
    return (r << 16) | (g << 8) | b


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        v = _coerce(c)
        i = (y * W + x) * 3
        fb[i] = v >> 16
        fb[i + 1] = (v >> 8) & 255
        fb[i + 2] = v & 255


def hspan(y, x0, x1, c):
    if y < 0 or y >= H or x1 <= x0:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    v = _coerce(c)
    i0 = (y * W + x0) * 3
    i1 = (y * W + x1) * 3 + 1
    seg = (bytes([v >> 16, (v >> 8) & 255, v & 255]) * ((x1 - x0) + 1))
    fb[i0:i1] = seg


def _bidiag(a, b, xa, xb, ya, yb, y, c):
    t = (y - ya) / (yb - ya)
    x = xa + (xb - xa) * t
    if 0 <= x < W and 0 <= y < H:
        px(int(x), y, c)


def ellipse(cx, cy, rx, ry, c):
    if rx < 1 or ry < 1:
        return
    ix0 = max(0, int(cx - rx))
    ix1 = min(W - 1, int(cx + rx))
    iy0 = max(0, int(cy - ry))
    iy1 = min(H - 1, int(cy + ry))
    for y in range(iy0, iy1 + 1):
        t = abs(y - cy) / ry
        if t >= 1.0:
            continue
        w2 = math.sqrt(1.0 - t * t)
        s = int(cx + rx * w2)
        x1 = min(W - 1, s)
        x0 = max(0, int(cx - rx * w2))
        if x1 >= x0:
            hspan(y, x0, x1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, int(r), int(r), c)


def poly(pts, c):
    if not pts:
        return
    ys = [p[1] for p in pts]
    ymin = max(0, int(min(ys)))
    ymax = min(H - 1, int(max(ys)))
    edges = []
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        if abs(y1 - y0) > 1e-9:
            edges.append((x0, x1, y0, y1))
    for y in range(ymin, ymax + 1):
        yc = y + 0.5
        xs = []
        for (x0, x1, y0, y1) in edges:
            if y0 == y1:
                continue
            if (yc > y0 and yc <= y1) or (yc > y1 and yc <= y0):
                t = (yc - y0) / (y1 - y0)
                xs.append(x0 + (x1 - x0) * t)
        if len(xs) < 2:
            continue
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            a = int(math.floor(xs[j]))
            b = int(math.ceil(xs[j + 1]))
            a = max(0, a)
            b = min(W - 1, b)
            if b >= a:
                hspan(y, a, b, c)


def rrect(x, y, w, h, r, c):
    if w <= 0 or h <= 0:
        return
    r = min(r, w // 2, h // 2)
    cxL, cxR = x + r, x + w - r
    cyT, cyB = y + r, y + h - r
    x0 = max(0, x)
    x1 = min(W - 1, x + w - 1)
    y0 = max(0, y)
    y1 = min(H - 1, y + h - 1)

    def _sq(mnx, mny, mx, my):
        xx0 = max(0, mnx)
        xx1 = min(W - 1, mx)
        yy0 = max(0, mny)
        yy1 = min(H - 1, my)
        if xx1 >= xx0:
            for yy in range(yy0, yy1 + 1):
                hspan(yy, xx0, xx1, c)

    if cxL <= cxR:
        _sq(x0, cyT, cxL - 1, cyB)
        _sq(cxR + 1, cyT, x1, cyB)
    if r > 0:
        ellipse(cxL, cyT, r, r, c)
        ellipse(cxL, cyB, r, r, c)
        ellipse(cxR, cyT, r, r, c)
        ellipse(cxR, cyB, r, r, c)


def ring(cx, cy, r, t, c):
    ro = r + t / 2.0
    ri = max(0.5, r - t / 2.0)
    ix0 = max(0, int(cx - ro))
    ix1 = min(W - 1, int(cx + ro))
    iy0 = max(0, int(cy - ro))
    iy1 = min(H - 1, int(cy + ro))
    ro2 = ro * ro
    ri2 = ri * ri
    for y in range(iy0, iy1 + 1):
        dx = y - cy
        dy2 = dx * dx
        if dy2 >= ro2:
            continue
        half = math.sqrt(ro2 - dy2)

        def _fill(x0, x1):
            xx0 = max(0, x0)
            xx1 = min(W - 1, x1)
            if xx1 < xx0:
                return
            seg = []
            hi = ri2 - dy2
            for x in range(xx0, xx1 + 1):
                vx = x - cx
                if vx * vx <= hi:
                    continue
                i = (y * W + x) * 3
                fb[i] = c[0]
                fb[i + 1] = c[1]
                fb[i + 2] = c[2]
            if seg:
                pass
            i0 = (y * W + xx0) * 3
            i1 = (y * W + xx1) * 3 + 1
            out = bytearray(fb[i0:i1])
            for x in range(xx0, xx1 + 1):
                vx = x - cx
                if vx * vx <= hi:
                    j = (x - xx0) * 3
                    out[j] = c[0]
                    out[j + 1] = c[1]
                    out[j + 2] = c[2]
            fb[i0:i1] = out

        _fill(int(cx - half), int(cx + half))


def arc(cx, cy, r, t, a0, a1, c):
    if r < 0.5 or t < 0.5:
        return
    span = abs(a1 - a0)
    nd = max(2, int(math.ceil(span / 1.6)))
    rmid = r + t / 2.0
    for i in range(nd + 1):
        a = math.radians(a0 + (a1 - a0) * (i / nd))
        x = cx + rmid * math.cos(a)
        y = cy + rmid * math.sin(a)
        rr = max(0.4, t * 0.55)
        ix0 = max(0, int(x - rr))
        ix1 = min(W - 1, int(x + rr))
        iy0 = max(0, int(y - rr))
        iy1 = min(H - 1, int(y + rr))
        rr2 = rr * rr
        for yy in range(iy0, iy1 + 1):
            dx = yy - y
            dy2 = dx * dx
            if dy2 >= rr2:
                continue
            half = math.sqrt(rr2 - dy2)
            x0 = max(0, int(x - half))
            x1 = min(W - 1, int(x + half))
            if x1 >= x0:
                hspan(yy, x0, x1, c)


def line(x0, y0, x1, y1, t, c):
    dx = x1 - x0
    dy = y1 - y0
    L = math.hypot(dx, dy)
    if L < 1e-9:
        if 0 <= x0 < W and 0 <= y0 < H:
            px(int(x0), int(y0), c)
        return
    n = int(math.ceil(L / max(0.5, t * 0.35))) + 1
    t2 = t * 0.62
    for i in range(n + 1):
        tt = i / n
        x = x0 + dx * tt
        y = y0 + dy * tt
        r = max(0.4, t2)
        ix0 = max(0, int(x - r))
        ix1 = min(W - 1, int(x + r))
        iy0 = max(0, int(y - r))
        iy1 = min(H - 1, int(y + r))
        r2 = r * r
        for yy in range(iy0, iy1 + 1):
            dyy = yy - y
            dyy2 = dyy * dyy
            if dyy2 >= r2:
                continue
            half = math.sqrt(r2 - dyy2)
            x0s = max(0, int(x - half))
            x1s = min(W - 1, int(x + half))
            if x1s >= x0s:
                hspan(yy, x0s, x1s, c)


def vgrad(y0, y1, top, bottom):
    if y1 <= y0:
        return
    y0 = max(0, y0)
    y1 = min(H - 1, y1)
    r0, g0, b0 = top
    r1, g1, b1 = bottom
    span = max(1, y1 - y0)
    for y in range(y0, y1 + 1):
        t = (y - y0) / span
        r = int(r0 + (r1 - r0) * t)
        g = int(g0 + (g1 - g0) * t)
        b = int(b0 + (b1 - b0) * t)
        seg = bytes([r, g, b]) * W
        i0 = y * W * 3
        fb[i0:i0 + W * 3] = seg


def save_png(path):
    out = bytearray()
    out += b'\x89PNG\r\n\x1a\n'
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    out += struct.pack('>I', 13) + b'IHDR' + ihdr
    out += struct.pack('>I', binascii.crc32(b'IHDR' + ihdr) & 0xFFFFFFFF)
    idat = bytearray()
    for y in range(H):
        idat.append(0)
        base = y * W * 3
        idat += fb[base:base + W * 3]
    comp = zlib.compress(bytes(idat), 6)
    out += struct.pack('>I', len(comp)) + b'IDAT' + comp
    out += struct.pack('>I', binascii.crc32(b'IDAT' + comp) & 0xFFFFFFFF)
    out += struct.pack('>I', 0) + b'IEND'
    out += struct.pack('>I', binascii.crc32(b'IEND') & 0xFFFFFFFF)

    d = os.path.dirname(path)
    if d and not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
    with open(path, 'wb') as f:
        f.write(bytes(out))


# ============================== scene: background ==============================

def draw_background():
    vgrad(0, 700, (250, 214, 160), (246, 227, 194))

    # soft sun patch over the left wall
    poly([(60, 0), (430, 0), (300, 700), (0, 700)], (252, 232, 190))

    # arched window, top-left
    rrect(70, 60, 240, 330, 110, (120, 84, 58))
    rrect(92, 82, 196, 286, 92, (196, 228, 235))
    circle(240, 160, 42, (255, 214, 110))
    ellipse(150, 150, 40, 22, (255, 255, 255))
    ellipse(210, 180, 34, 18, (255, 255, 255))
    line(190, 90, 190, 370, 12, (120, 84, 58))
    line(95, 220, 285, 220, 12, (120, 84, 58))

    # small framed picture, top-right, tiny fish
    rrect(760, 80, 180, 140, 10, (120, 84, 58))
    rrect(774, 94, 152, 112, 6, (250, 246, 232))
    fish = [(796, 172), (842, 144), (884, 160), (842, 176)]
    poly(fish, (38, 128, 138))
    poly([(884, 160), (904, 148), (904, 172)], (38, 128, 138))

    # hanging plant, top-centre-right
    poly([(614, 92), (682, 92), (668, 150), (628, 150)], (176, 104, 64))
    hspan(150, 628, 668, (150, 84, 52))
    leafc = (74, 128, 78)
    poly([(648, 138), (624, 178), (662, 166)], leafc)
    poly([(652, 160), (640, 206), (676, 186)], (88, 150, 92))
    ellipse(606, 196, 12, 34, leafc)
    ellipse(632, 214, 13, 42, (88, 150, 92))
    ellipse(660, 206, 12, 40, (74, 128, 78))
    ellipse(686, 190, 11, 32, (104, 168, 104))
    ellipse(612, 236, 11, 30, (88, 150, 92))
    ellipse(650, 238, 12, 34, (104, 168, 104))

    # kitchen table
    vgrad(700, 1023, (196, 138, 88), (150, 96, 58))
    hspan(700, 0, W - 1, (214, 160, 106))
    hspan(712, 0, W - 1, (202, 146, 96))
    hspan(722, 0, W - 1, (168, 112, 68))
    line(0, 800, W - 1, 800, 4, (140, 90, 54))
    line(0, 900, W - 1, 900, 4, (140, 90, 54))

    # soft contact shadow under cat + mug (after table gradient, read on surface)
    ellipse(512, 905, 430, 80, (128, 80, 48))


def draw_cat():
    fur = (244, 164, 84)
    fur_dark = (214, 120, 52)
    cream = (255, 240, 214)
    outline = (92, 54, 34)
    pink = (248, 150, 150)

    # Tail first (behind body), curving from body right around front
    line((560, 850), (640, 930), fur, 54)
    line((640, 930), (560, 950), fur, 54)
    line((577, 857), (628, 906), fur_dark, 54)
    line((628, 906), (636, 922), fur_dark, 54)
    line((612, 936), (587, 942), fur_dark, 54)
    circle((560, 950), 27, cream)

    # Front legs (behind body so they emerge at chest base)
    rrect(282, 756, 84, 158, 30, outline)
    rrect(404, 756, 84, 158, 30, outline)
    rrect(292, 760, 64, 150, 30, fur)
    rrect(414, 760, 64, 150, 30, fur)
    line((324, 792), (324, 866), outline, 4)
    line((446, 792), (446, 866), outline, 4)
    circle((324, 914), 61, outline)
    circle((446, 914), 61, outline)
    ellipse((324, 918), 58, 34, cream)
    ellipse((446, 918), 58, 34, cream)

    # Body
    ellipse((385, 690), 238, 262, outline)
    ellipse((385, 690), 228, 252, fur)
    circle((215, 830), 110, outline)
    circle((215, 830), 110, fur)
    circle((555, 830), 110, outline)
    circle((555, 830), 110, fur)
    ellipse((385, 720), 128, 178, cream)

    # ONE raised 'wasn't me' shrug paw (cat's left, viewer right)
    line((545, 640), (640, 540), outline, 70)
    line((545, 640), (640, 540), fur, 58)
    line((505, 678), (505, 628), fur_dark, 64)
    line((480, 660), (480, 610), fur_dark, 64)
    circle((652, 522), 55, outline)
    circle((652, 522), 52, cream)
    circle((632, 492), 11, pink)
    circle((652, 486), 11, pink)
    circle((672, 492), 11, pink)
    ellipse((652, 530), 24, 19, pink)
    circle((670, 544), 13, (120, 70, 35))

    # Ears
    poly([(228, 302), (256, 132), (370, 210)], outline)
    poly([(542, 302), (514, 132), (400, 210)], outline)
    poly([(238, 300), (268, 120), (392, 225)], fur)
    poly([(532, 300), (502, 120), (378, 225)], fur)
    poly([(333, 237), (285, 183), (307, 217)], pink)
    poly([(437, 237), (485, 183), (463, 217)], pink)

    # Head
    circle((385, 385), 205, outline)
    circle((385, 385), 196, fur)

    # Forehead stripes
    line((325, 296), (339, 324), fur_dark, 15)
    line((385, 286), (385, 314), fur_dark, 15)
    line((445, 296), (431, 324), fur_dark, 15)

    # Cheek stripes
    line((217, 420), (259, 433), fur_dark, 14)
    line((211, 450), (253, 463), fur_dark, 14)
    line((553, 420), (511, 433), fur_dark, 14)
    line((559, 450), (517, 463), fur_dark, 14)

    # Cream muzzle
    ellipse((385, 478), 118, 82, cream)

    # Raised innocent eyebrows
    arc((308, 340), 82, 74, 235, 305, outline, 8)
    arc((462, 340), 82, 74, 295, 235, outline, 8)

    # HUGE wide innocent eyes looking up-left, NOT at the mug
    ellipse((308, 378), 59, 73, outline)
    ellipse((462, 378), 59, 73, outline)
    ellipse((308, 378), 56, 70, (255, 255, 255))
    ellipse((462, 378), 56, 70, (255, 255, 255))
    circle((292, 362), 30, (44, 32, 20))
    circle((446, 362), 30, (44, 32, 20))
    circle((285, 351), 11, (255, 255, 255))
    circle((439, 351), 11, (255, 255, 255))
    circle((300, 355), 5, (255, 255, 255))
    circle((454, 355), 5, (255, 255, 255))

    # Nose and deadpan mouth
    poly([(366, 455), (404, 455), (385, 473)], pink)
    line((362, 505), (408, 505), outline, 7)
    line((362, 505), (360, 509), outline, 7)
    line((408, 505), (410, 509), outline, 7)

    # Blush
    ellipse((238, 472), 42, 24, (250, 178, 160))
    ellipse((532, 472), 42, 24, (250, 178, 160))

    # Whiskers
    line((318, 462), (226, 444), (250, 240, 220), 5)
    line((316, 480), (220, 482), (250, 240, 220), 5)
    line((318, 498), (226, 520), (250, 240, 220), 5)
    line((452, 462), (544, 444), (250, 240, 220), 5)
    line((454, 480), (550, 482), (250, 240, 220), 5)
    line((452, 498), (544, 520), (250, 240, 220), 5)
import math
import os
import zlib
import struct

W = 1024
H = 1024

# fb is a list of rows, each row is a list of (r,g,b)
# We start with a white background
fb = [[(255, 255, 255) for _ in range(W)] for _ in range(H)]

def hspan(y, x0, x1, color):
    x0 = int(x0)
    x1 = int(x1)
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x0 > x1:
        return
    for x in range(x0, x1 + 1):
        fb[y][x] = color

def _flex_ellipse(cx, cy, rx, ry, color):
    # Filled ellipse via scanlines, clipped to 1024x1024
    cx = int(cx)
    cy = int(cy)
    rx = int(rx)
    ry = int(ry)
    if rx <= 0 or ry <= 0:
        return
    for y in range(int(cy - ry), int(cy + ry + 1)):
        if y < 0 or y >= H:
            continue
        dy = y - cy
        if abs(dy) > ry:
            continue
        # x = cx +/- rx * sqrt(1 - (dy/ry)^2)
        ratio = (dy / ry) ** 2
        val = 1 - ratio
        if val < 0:
            val = 0
        dx = rx * math.sqrt(val)
        hspan(y, cx - dx, cx + dx, color)

# flexible helpers: both calling conventions
def ellipse(a, b, c=None, d=None, e=None):
    # ellipse(cx, cy, rx, ry, c)
    # ellipse((cx, cy), rx, ry, c)
    if isinstance(a, tuple):
        cx, cy = a
        rx = b
        ry = c
        color = d
    else:
        cx = a
        cy = b
        rx = c
        ry = d
        color = e
    _flex_ellipse(cx, cy, rx, ry, color)

def circle(a, b, c=None, d=None):
    # circle(cx, cy, r, c)
    # circle((cx, cy), r, c)
    if isinstance(a, tuple):
        cx, cy = a
        r = b
        color = c
    else:
        cx = a
        cy = b
        r = c
        color = d
    _flex_ellipse(cx, cy, r, r, color)

def rrect(x, y, w, h, r, c):
    x = int(x)
    y = int(y)
    w = int(w)
    h = int(h)
    r = int(r)
    c = int(c)
    # Draw a filled rounded rectangle
    # The rectangle spans from (x,y) to (x+w, y+h)
    # Corners are at (x+r, y+r), (x+w-r, y+r), (x+r, y+h-r), (x+w-r, y+h-r)
    # For each row, compute the left and right boundaries
    for yy in range(y, y + h + 1):
        if yy < 0 or yy >= H:
            continue
        # Determine inset for this row
        # Top rounded corner: if yy < y + r
        # Bottom rounded corner: if yy > y + h - r
        inset = 0
        if yy < y + r:
            dyy = (y + r) - yy
            # x offset due to corner circle
            # Circle center at (x+r, y+r), radius r
            # x = (x+r) - sqrt(r^2 - dyy^2) ... actually we want the inner boundary
            val = r * r - dyy * dyy
            if val < 0:
                val = 0
            dx = math.sqrt(val)
            inset = int(r - dx)
        elif yy > y + h - r:
            dyy = yy - (y + h - r)
            val = r * r - dyy * dyy
            if val < 0:
                val = 0
            dx = math.sqrt(val)
            inset = int(r - dx)
        else:
            inset = 0
        x0 = x + inset
        x1 = x + w - inset
        hspan(yy, x0, x1, c)

def arc(a, b, c, d=None, e=None, f=None, g=None, hparam=None):
    # arc(cx, cy, r, t, a0, a1, c) - scalar form: (cx, cy, r, t, a0, a1, color)
    # arc((cx, cy), r, ry, a0, a1, c, t) - tuple form: ((cx, cy), r, ry, a0, a1, color, t)
    # Note: tuple form ignores ry and uses r
    if isinstance(a, tuple):
        cx, cy = a
        r = b
        # d is ry, ignored
        a0 = e
        a1 = f
        color = g
        t = hparam
    else:
        cx = a
        cy = b
        r = c
        t = d
        a0 = e
        a1 = f
        color = g
    # Convert degrees to radians. 0=east, clockwise as y grows down.
    # In screen coords, y grows down, so clockwise means increasing angle in standard math but y is flipped.
    # Let's use: x = cx + r * cos(theta), y = cy + r * sin(theta)
    # where theta is in radians, and 0 degrees -> east, 90 degrees -> south (down)
    a0_rad = math.radians(a0)
    a1_rad = math.radians(a1)
    # Ensure we sweep clockwise from a0 to a1
    # If a1 < a0, add 360
    if a1_rad < a0_rad:
        a1_rad += 2 * math.pi
    # Stamp small filled circles along the arc
    if abs(a1_rad - a0_rad) < 1e-9:
        return
    steps = max(int(2 * math.pi * r / max(t, 1) * 4), 100)
    for i in range(steps):
        ratio = i / steps
        theta = a0_rad + ratio * (a1_rad - a0_rad)
        px = cx + r * math.cos(theta)
        py = cy + r * math.sin(theta)
        # Stamp a filled circle of radius t/2
        _flex_ellipse(px, py, t / 2, t / 2, color)

def line(a, b, c=None, d=None, e=None, fparam=None):
    # line(x0, y0, x1, y1, t, c) - scalar form
    # line((x0, y0), (x1, y1), c, t) - tuple form
    if isinstance(a, tuple):
        x0, y0 = a
        x1, y1 = b
        t = c
        color = d
    else:
        x0 = a
        y0 = b
        x1 = c
        y1 = d
        t = e
        color = fparam
    # Stamp filled circles of radius t/2 along the segment
    dx = x1 - x0
    dy = y1 - y0
    dist = math.sqrt(dx * dx + dy * dy)
    if dist < 1e-9:
        _flex_ellipse(x0, y0, t / 2, t / 2, color)
        return
    steps = max(int(dist / max(t / 2, 1) * 4), 10)
    for i in range(steps + 1):
        ratio = i / steps
        px = x0 + ratio * dx
        py = y0 + ratio * dy
        _flex_ellipse(px, py, t / 2, t / 2, color)

# __PART_C__

def draw_background():
    # Warm living room window light
    c_warm = (255, 235, 210)
    c_floor = (210, 170, 130)
    c_wall = (245, 230, 205)
    # Wall
    rrect(0, 0, W, 700, 0, c_wall)
    # Floor with soft gradient feel
    rrect(0, 680, W, 344, 0, c_floor)
    # Window letting in light
    c_win = (180, 220, 255)
    c_winframe = (200, 190, 175)
    rrect(60, 80, 380, 420, 20, c_winframe)
    rrect(75, 95, 350, 390, 10, c_win)
    # Window cross
    line((250, 95), (250, 485), 25, c_winframe)
    line((75, 290), (425, 290), 25, c_winframe)
    # Baseboard
    c_base = (190, 160, 120)
    rrect(0, 670, W, 30, 0, c_base)
    # Soft shadow pool under scene
    c_shadow = (190, 150, 110)
    _flex_ellipse(600, 850, 350, 60, c_shadow)

def draw_spill(cx, cy, color):
    # Irregular splash via overlapping ellipses
    blobs = [
        (cx, cy, 120, 45, color),
        (cx + 90, cy - 10, 70, 35, color),
        (cx - 100, cy + 15, 60, 30, color),
        (cx + 160, cy + 20, 45, 25, color),
        (cx - 140, cy - 8, 40, 22, color),
        (cx + 50, cy + 35, 50, 20, color),
        (cx + 200, cy - 15, 30, 18, color),
        (cx - 180, cy + 5, 35, 18, color),
    ]
    for (bx, by, rx, ry, c_) in blobs:
        _flex_ellipse(bx, by, rx, ry, c_)
    # A few separate droplets
    dots = [
        (cx + 230, cy + 30, 18),
        (cx - 210, cy + 25, 15),
        (cx + 250, cy + 5, 12),
        (cx - 230, cy - 10, 14),
        (cx + 180, cy + 50, 16),
    ]
    for (dx, dy, dr) in dots:
        _flex_ellipse(dx, dy, dr, dr, color)

def draw_mug(cx, cy, rot_color, handle_color):
    # Tipped mug on its side, opening facing lower-left, spilling out
    c_body = (235, 230, 220)
    c_inner = (160, 110, 70)
    c_fluid = (139, 90, 50)
    # Shadow under mug
    _flex_ellipse(cx, cy + 35, 100, 20, (170, 130, 95))
    # Mug body tilted ~110 degrees (opening points down-left)
    # Draw as rotated ellipse group - approximate by offset ellipses
    # Opening (mouth) of the mug - dark fluid visible
    # The mug axis is tilted; opening at lower-left end
    ox = cx - 55
    oy = cy + 20
    # Outer rim
    ellipse((ox, oy), 45, 35, (220, 215, 205))
    # Inner opening
    ellipse((ox + 3, oy), 38, 30, c_inner)
    # Fluid surface
    ellipse((ox + 6, oy + 2), 34, 26, c_fluid)
    # Mug side body extending to upper-right
    ellipse((cx + 15, cy - 15), 80, 50, c_body)
    # Rear rim of mug (top side)
    ellipse((cx + 55, cy - 35), 40, 25, (225, 220, 210))
    # Handle on the far side (upper right)
    hcx = cx + 75
    hcy = cy - 30
    arc((hcx, hcy), 38, 0, 30, 280, 40, c_body)
    # Small highlight
    ellipse((cx - 10, cy - 30), 25, 15, (250, 248, 242))

# __PART_C__

def draw_cat(cx, cy, base, belly, dark, white):
    # Cat sitting upright, back slightly turned but head facing viewer
    # Big, slightly wide eyes, deadpan, one paw tapped casually
    # Body: big rounded back
    _flex_ellipse(cx + 20, cy + 60, 120, 130, base)
    # Chest / belly front (facing viewer slightly)
    _flex_ellipse(cx - 15, cy + 95, 90, 95, belly)
    # Front left paw - casually stretched forward
    _flex_ellipse(cx - 70, cy + 155, 42, 36, base)
    # Front right paw - resting, slightly raised / pointing
    _flex_ellipse(cx + 45, cy + 150, 40, 34, base)
    # Toes on paws
    for i in range(4):
        _flex_ellipse(cx - 95 + i * 17, cy + 168, 8, 11, white)
    for i in range(4):
        _flex_ellipse(cx + 25 + i * 16, cy + 163, 8, 11, white)
    # Tail wrapping around front - lazy and relaxed
    arc((cx + 100, cy + 100), 140, 0, 75, 100, 260, base)
    # Tail tip
    _flex_ellipse(cx - 30, cy + 200, 30, 22, dark)
    # Head - big and round, slightly tilted
    hx = cx - 10
    hy = cy - 40
    _flex_ellipse(hx, hy, 78, 72, base)
    # Ears - perked up, alertly innocent
    # Left ear
    # use triangle approximated by small ellipses to avoid tparam issues
    _flex_ellipse(hx - 50, hy - 55, 30, 38, base)
    _flex_ellipse(hx - 50, hy - 48, 20, 26, dark)
    # Right ear
    _flex_ellipse(hx + 50, hy - 55, 30, 38, base)
    _flex_ellipse(hx + 50, hy - 48, 20, 26, dark)
    # Muzzle
    _flex_ellipse(hx, hy + 25, 45, 35, belly)
    # Nose - small pink
    c_nose = (230, 150, 140)
    _flex_ellipse(hx, hy + 12, 11, 7, c_nose)
    # Mouth - neutral, slight deadpan curve
    line((hx, hy + 18), (hx, hy + 28), 4, dark)
    line((hx - 14, hy + 30), (hx, hy + 34), 4, dark)
    line((hx + 14, hy + 30), (hx, hy + 34), 4, dark)
    # Eyes - wide, round, deadpan stare directly at viewer (and at the spill)
    c_eye = (60, 45, 35)
    c_iris = (120, 170, 90)
    c_pupil = (25, 20, 15)
    c_shine = (255, 255, 255)
    for sx in (-34, 34):
        # Eye white / base
        _flex_ellipse(hx + sx, hy - 8, 20, 22, white)
        # Iris
        _flex_ellipse(hx + sx, hy - 6, 14, 16, c_iris)
        # Pupil - big, dead center, unblinking
        _flex_ellipse(hx + sx, hy - 6, 9, 11, c_pupil)
        # Two big innocent highlights
        _flex_ellipse(hx + sx - 4, hy - 12, 5, 5, c_shine)
        _flex_ellipse(hx + sx + 5, hy - 2, 3, 3, c_shine)
    # Whiskers - subtle
    line((hx - 45, hy + 20), (hx - 75, hy + 14), 3, white)
    line((hx - 45, hy + 26), (hx - 75, hy + 30), 3, white)
    line((hx + 45, hy + 20), (hx + 75, hy + 14), 3, white)
    line((hx + 45, hy + 26), (hx + 75, hy + 30), 3, white)

def draw_background():
    # Warm living room with soft daylight from a window at upper left
    c_wall = (243, 228, 200)
    c_wall_hi = (255, 244, 220)
    c_floor = (206, 164, 122)
    c_floor_hi = (228, 190, 148)
    # Wall
    rrect(0, 0, W, 720, 0, c_wall)
    # Big soft light pool from window on wall
    _flex_ellipse(320, 300, 380, 280, c_wall_hi)
    # Floor
    rrect(0, 700, W, 324, 0, c_floor)
    # Warm light spilling onto floor
    _flex_ellipse(450, 820, 520, 140, c_floor_hi)
    # Baseboard
    c_base = (180, 145, 108)
    rrect(0, 690, W, 22, 0, c_base)
    # Window on the left
    c_frame = (165, 150, 132)
    c_glass = (200, 225, 250)
    c_glass_hi = (225, 240, 255)
    rrect(55, 70, 360, 470, 18, c_frame)
    rrect(72, 87, 326, 436, 8, c_glass)
    # Window cross bars
    line((235, 87), (235, 523), 20, c_frame)
    line((72, 305), (398, 305), 20, c_frame)
    # Hint of sky and a leafy tree outside
    _flex_ellipse(300, 200, 120, 90, (170, 200, 140))
    _flex_ellipse(160, 250, 90, 70, (150, 185, 125))
    # Curtains hinting at interior, soft
    c_cur = (232, 205, 175)
    rrect(40, 60, 50, 500, 20, c_cur)
    rrect(405, 60, 50, 500, 20, c_cur)
    # Soft grounding shadow for the whole scene
    _flex_ellipse(640, 880, 360, 55, (188, 148, 108))


def draw_spill(cx, cy, fluid):
    # Fresh messy coffee splash next to the mug
    hi = (165, 115, 68)
    lo = (120, 78, 42)
    blobs = [
        (cx, cy, 150, 52, lo),
        (cx - 120, cy + 10, 90, 38, lo),
        (cx + 130, cy - 12, 80, 40, lo),
        (cx - 220, cy + 25, 55, 28, lo),
        (cx + 240, cy + 18, 50, 26, lo),
        (cx + 30, cy - 25, 70, 32, hi),
        (cx - 80, cy - 8, 60, 28, hi),
        (cx + 180, cy + 30, 45, 22, hi),
    ]
    for (bx, by, rx, ry, c_) in blobs:
        _flex_ellipse(bx, by, rx, ry, c_)
    # individual splatter droplets
    dots = [
        (cx - 300, cy + 45, 20),
        (cx + 320, cy + 40, 22),
        (cx - 260, cy - 20, 16),
        (cx + 360, cy - 10, 18),
        (cx + 260, cy + 60, 24),
        (cx - 170, cy + 50, 18),
        (cx + 120, cy + 55, 20),
        (cx - 50, cy - 40, 14),
        (cx + 420, cy + 15, 14),
    ]
    for (dx, dy, dr) in dots:
        c_ = hi if dr > 19 else lo
        _flex_ellipse(dx, dy, dr, dr, c_)


def draw_mug(cx, cy, base, rim, fluid):
    # Knocked-over mug, opening faced downward-left toward the puddle
    c_shadow = (170, 128, 90)
    c_body_hi = (245, 240, 230)
    c_inner = (140, 88, 50)
    c_fluid = (110, 66, 32)
    # ground contact shadow
    _flex_ellipse(cx, cy + 28, 95, 18, c_shadow)
    # body of the mug, tilted so the mouth is down-left
    ellipse((cx + 25, cy - 10), 85, 55, base)
    # body highlight
    ellipse((cx + 45, cy - 22), 45, 28, c_body_hi)
    # rim / opening pointing down-left
    ox = cx - 50
    oy = cy + 12
    ellipse((ox, oy), 44, 36, rim)
    ellipse((ox + 4, oy + 2), 36, 29, c_inner)
    ellipse((ox + 8, oy + 5), 30, 23, c_fluid)
    # a pour trail from the mouth into the puddle
    ellipse((ox - 35, oy + 22), 40, 22, c_fluid)
    # handle on far upper side
    hcx = cx + 80
    hcy = cy - 28
    arc((hcx, hcy), 36, 0, 38, 40, 300, base)


def draw_cat(cx, cy, base, dark, white):
    # Upright cat, sitting perfectly still, eyes fixed on viewer
    c_belly = (245, 236, 222)
    c_pink = (228, 150, 140)
    # body
    ellipse((cx + 22, cy + 70), 125, 135, base)
    # chest
    ellipse((cx - 8, cy + 100), 92, 95, c_belly)
    # front left paw stretched out casually
    ellipse((cx - 75, cy + 160), 44, 36, base)
    # front right paw resting
    ellipse((cx + 48, cy + 155), 42, 34, base)
    # toe beans
    for i in range(4):
        ellipse((cx - 98 + i * 17, cy + 172, ), 9, 11, white)
    for i in range(4):
        ellipse((cx + 27 + i * 16, cy + 168, ), 9, 11, white)
    # tail curled around front, relaxed
    arc((cx + 105, cy + 105), 145, 0, 82, 95, 255, base)
    ellipse((cx - 35, cy + 205), 34, 24, dark)
    # head
    hx = cx - 8
    hy = cy - 38
    ellipse((hx, hy), 80, 74, base)
    # ears
    ellipse((hx - 52, hy - 58), 32, 40, base)
    ellipse((hx - 52, hy - 50), 20, 27, dark)
    ellipse((hx + 52, hy - 58), 32, 40, base)
    ellipse((hx + 52, hy - 50), 20, 27, dark)
    # muzzle
    ellipse((hx, hy + 26), 46, 34, c_belly)
    # nose
    ellipse((hx, hy + 10), 12, 8, c_pink)
    # mouth
    line((hx, hy + 18), (hx, hy + 30), 4, dark)
    line((hx - 16, hy + 33), (hx, hy + 37), 4, dark)
    line((hx + 16, hy + 33), (hx, hy + 37), 4, dark)
    # wide innocent eyes
    c_iris = (118, 168, 92)
    c_pupil = (28, 22, 16)
    c_shine = (255, 255, 255)
    for sx in (-36, 36):
        ex = hx + sx
        ey = hy - 6
        ellipse((ex, ey), 21, 23, white)
        ellipse((ex, ey + 2), 14, 16, c_iris)
        ellipse((ex, ey + 2), 9, 11, c_pupil)
        ellipse((ex - 4, ey - 4), 6, 6, c_shine)
        ellipse((ex + 5, ey + 4), 3, 3, c_shine)
    # whiskers
    line((hx - 48, hy + 20), (hx - 80, hy + 12), 3, white)
    line((hx - 48, hy + 28), (hx - 80, hy + 34), 3, white)
    line((hx + 48, hy + 20), (hx + 80, hy + 12), 3, white)
    line((hx + 48, hy + 28), (hx + 80, hy + 34), 3, white)


def render():
    draw_background()
    # scene layout: cat to the right, mug+spill to the left, close together
    draw_spill(330, 800, (120, 78, 42))
    draw_mug(470, 805, (238, 233, 224), (222, 216, 206), (110, 66, 32))
    draw_cat(760, 760, (122, 86, 60), (78, 52, 34), (250, 247, 242))


def write_png(path):
    raw = bytearray()
    for y in range(H):
        row = bytearray()
        for x in range(W):
            r, g, b = fb[y][x]
            row.append(r); row.append(g); row.append(b)
        raw.extend(row)

    def _chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        c += struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        return c

    png = bytearray()
    png += b'\x89PNG\r\n\x1a\n'
    png += _chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
    png += _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += _chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(bytes(png))


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, 'entry.png')
    render()
    write_png(out_path)


# final scene, unique helpers
import zlib, struct, math, os

W = 1024
H = 1024
fb2 = bytearray(W * H * 3)

import math

def HS(y, x0, x1, c):
    if 0 <= y < 1024:
        x0, x1 = max(0, min(1024, x0)), max(0, min(1024, x1))
        if x0 < x1:
            fb2[(y * 1024 + x0) * 3:(y * 1024 + x1) * 3] = bytes(c) * (x1 - x0)

def E(cx, cy, rx, ry, c):
    for yy in range(max(0, int(cy - ry)), min(1024, int(cy + ry + 1))):
        dy = (yy - cy) / ry
        hw = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
        HS(yy, int(cx - hw), int(cx + hw + 1), c)

def C(cx, cy, r, c):
    E(cx, cy, r, r, c)

def P(pts, c):
    ymin, ymax = max(0, int(min(p[1] for p in pts))), min(1024, int(max(p[1] for p in pts) + 1))
    for y in range(ymin, ymax):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                if y2 != y1:
                    xs.append(int(x1 + (y - y1) / (y2 - y1) * (x2 - x1)))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            HS(y, xs[i], xs[i+1] + 1, c)

def R(x, y, w, h, r, c):
    r = max(0, min(r, w // 2, h // 2))
    x2, y2 = x + w, y + h
    for yy in range(max(0, y), min(1024, y2)):
        dx = 0
        if yy < y + r:
            dy = (y + r - yy) / r
            dx = int(r - r * math.sqrt(max(0.0, 1.0 - dy * dy)))
        elif yy > y2 - r:
            dy = (yy - (y2 - r)) / r
            dx = int(r - r * math.sqrt(max(0.0, 1.0 - dy * dy)))
        HS(yy, x + dx, x2 - dx, c)

import math, os, struct, zlib, binascii
W = H = 1024
fb2 = bytearray(W * H * 3)

def L(x0, y0, x1, y1, t, c):
    steps = int(math.hypot(x1 - x0, y1 - y0))
    for i in range(steps + 1):
        u = i / max(1, steps)
        C(int(x0 + u * (x1 - x0)), int(y0 + u * (y1 - y0)), t / 2, c)

def A(cx, cy, r, t, a0, a1, c):
    steps = int(r * abs(a1 - a0) * math.pi / 180)
    for i in range(steps + 1):
        ang = math.radians(a0 + i * (a1 - a0) / max(1, steps))
        C(int(cx + r * math.cos(ang)), int(cy + r * math.sin(ang)), t / 2, c)

def VG(y0, y1, top, bottom):
    for y in range(max(0, y0), min(H, y1)):
        u = (y - y0) / max(1, y1 - y0)
        col = tuple(int(top[i] + u * (bottom[i] - top[i])) for i in range(3))
        HS(y, 0, W, col)

def SAVE(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(fb2[y * W * 3:(y + 1) * W * 3])
    def chunk(name, data):
        return struct.pack('>I', len(data)) + name + data + struct.pack('>I', binascii.crc32(name + data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b'')
    with open(path, 'wb') as f: f.write(png)

def scene_bg():
    # wall gradient
    VG(0, 700, (250, 214, 160), (246, 227, 194))
    # pale sun patch polygon
    P([(60, 0), (430, 0), (300, 700), (0, 700)], (252, 232, 190))
    # arched window top-left
    frame_c = (120, 84, 58)
    R(70, 60, 240, 330, 110, frame_c)
    R(92, 82, 196, 286, 92, (196, 228, 235))
    C(240, 160, 42, (255, 214, 110))
    E(200, 150, 46, 24, (255, 255, 255))
    E(280, 190, 40, 22, (255, 255, 255))
    L(190, 100, 190, 350, 10, frame_c)
    L(100, 220, 280, 220, 10, frame_c)
    # framed fish picture top-right
    R(760, 80, 180, 140, 10, frame_c)
    R(772, 92, 156, 116, 8, (250, 244, 220))
    P([(800, 150), (840, 130), (880, 150), (840, 170)], (58, 140, 150))
    C(872, 150, 4, (30, 80, 90))
    # hanging plant near x648
    P([(628, 92), (668, 92), (660, 150), (636, 150)], (196, 110, 70))
    E(648, 180, 26, 44, (90, 150, 80))
    E(628, 210, 18, 40, (100, 160, 90))
    E(668, 215, 18, 42, (80, 140, 70))
    # table gradient
    VG(700, 1023, (196, 138, 88), (150, 96, 58))
    HS(700, 0, W, (220, 165, 110))
    HS(712, 0, W, (210, 150, 95))
    L(0, 800, W, 800, 4, (140, 90, 54))
    L(0, 900, W, 900, 4, (140, 90, 54))
    E(512, 905, 430, 80, (128, 80, 48))

def scene_cat():
    hs = HS
    e = E
    c = C
    p = P
    r = R
    l = L
    a = A
    vg = VG

    fur = (244, 164, 84)
    fur_dark = (214, 120, 52)
    cream = (255, 240, 214)
    outline = (92, 54, 34)
    pink = (248, 150, 150)

    l(560, 850, 640, 930, 54, fur)
    l(640, 930, 560, 950, 54, fur)
    l(585, 865, 625, 905, 12, fur_dark)
    l(630, 905, 595, 935, 12, fur_dark)
    l(600, 890, 580, 910, 10, fur_dark)
    c(560, 950, 27, cream)

    e(385, 690, 238, 262, outline)
    e(385, 690, 228, 252, fur)

    c(215, 830, 112, outline)
    c(555, 830, 112, outline)
    c(215, 830, 110, fur)
    c(555, 830, 110, fur)

    e(385, 720, 128, 178, cream)

    r(282, 750, 84, 170, 40, outline)
    r(404, 750, 84, 170, 40, outline)
    r(292, 760, 64, 150, 30, fur)
    r(414, 760, 64, 150, 30, fur)

    e(324, 918, 58, 34, cream)
    e(446, 918, 58, 34, cream)
    l(312, 900, 312, 936, 4, outline)
    l(336, 900, 336, 936, 4, outline)
    l(434, 900, 434, 936, 4, outline)
    l(458, 900, 458, 936, 4, outline)

    l(545, 640, 640, 540, 70, outline)
    l(545, 640, 640, 540, 58, fur)
    c(652, 522, 55, outline)
    c(652, 522, 52, cream)
    e(652, 530, 24, 19, pink)
    c(632, 504, 11, pink)
    c(652, 498, 11, pink)
    c(672, 504, 11, pink)
    c(676, 548, 9, (110, 64, 32))

    p([(238, 300), (268, 120), (392, 225)], outline)
    p([(532, 300), (502, 120), (378, 225)], outline)
    p([(250, 292), (272, 150), (384, 232)], fur)
    p([(520, 292), (498, 150), (386, 232)], fur)
    p([(262, 278), (278, 178), (368, 238)], pink)
    p([(506, 278), (490, 178), (402, 238)], pink)

    c(385, 385, 205, outline)
    c(385, 385, 196, fur)

    l(308, 268, 308, 302, 14, fur_dark)
    l(385, 260, 385, 298, 14, fur_dark)
    l(462, 268, 462, 302, 14, fur_dark)
    l(252, 412, 292, 420, 10, fur_dark)
    l(248, 442, 290, 452, 10, fur_dark)
    l(518, 412, 478, 420, 10, fur_dark)
    l(522, 442, 480, 452, 10, fur_dark)

    e(308, 378, 59, 73, outline)
    e(462, 378, 59, 73, outline)
    e(308, 378, 56, 70, (255, 255, 255))
    e(462, 378, 56, 70, (255, 255, 255))
    c(292, 362, 30, (50, 38, 30))
    c(446, 362, 30, (50, 38, 30))
    c(282, 350, 11, (255, 255, 255))
    c(294, 356, 5, (255, 255, 255))
    c(436, 350, 11, (255, 255, 255))
    c(448, 356, 5, (255, 255, 255))

    a(308, 378, 62, 8, 205, 335, outline)
    a(462, 378, 62, 8, 205, 335, outline)

    e(385, 478, 118, 82, cream)
    p([(364, 462), (406, 462), (385, 488)], pink)
    l(362, 505, 408, 505, 7, outline)

    e(237, 470, 46, 27, (245, 155, 140))
    e(532, 472, 42, 24, (250, 178, 160))

    l(292, 455, 152, 438, 5, cream)
    l(292, 478, 145, 478, 5, cream)
    l(292, 502, 152, 520, 5, cream)
    l(478, 455, 618, 438, 5, cream)
    l(478, 478, 625, 478, 5, cream)
    l(478, 502, 618, 520, 5, cream)

def scene_mug():
    E(760, 880, 220, 42, (128, 80, 48))
    P_points = [(700, 760), (640, 800), (585, 815), (545, 855), (520, 905), (545, 950), (610, 972), (700, 968), (790, 950), (850, 915), (845, 860), (790, 810), (740, 775)]
    P(P_points, (110, 64, 32))

    L_points = [(690, 785), (630, 820), (590, 850), (575, 900), (610, 940), (690, 945), (770, 925), (810, 880), (770, 825), (725, 795)]
    P(L_points, (150, 96, 52))

    E(572, 878, 40, 26, (165, 112, 66))

    C(505, 925, 16, (110, 64, 32))
    C(655, 985, 13, (110, 64, 32))
    C(880, 940, 15, (110, 64, 32))
    C(695, 990, 9, (110, 64, 32))
    C(815, 975, 8, (110, 64, 32))
    C(565, 975, 6, (110, 64, 32))
    C(745, 983, 7, (110, 64, 32))
    C(540, 900, 3, (170, 110, 60))
    C(655, 981, 3, (170, 110, 60))
    C(880, 936, 3, (170, 110, 60))

    L(600, 845, 680, 825, 9, (255, 240, 220))
    L(590, 880, 645, 868, 7, (255, 240, 220))

    C(540, 878, 7, (110, 64, 32))
    C(512, 898, 7, (110, 64, 32))
    C(540, 912, 7, (110, 64, 32))
    C(568, 898, 7, (110, 64, 32))
    E(540, 934, 20, 15, (110, 64, 32))

    A(845, 700, 68, 38, 180, 360, (92, 54, 34))
    A(845, 700, 68, 24, 180, 360, (26, 112, 116))

    R(688, 668, 252, 196, 58, (92, 54, 34))
    R(696, 676, 236, 180, 52, (38, 150, 150))
    R(696, 812, 236, 44, 20, (26, 112, 116))

    C(790, 725, 18, (255, 240, 214))
    C(860, 760, 22, (255, 240, 214))
    C(800, 800, 15, (255, 240, 214))
    C(885, 705, 14, (255, 240, 214))

    E(700, 766, 58, 102, (92, 54, 34))
    E(700, 766, 50, 94, (255, 240, 214))
    E(700, 766, 38, 80, (110, 64, 32))
    E(692, 740, 16, 34, (150, 96, 52))

    L(685, 845, 650, 885, 20, (110, 64, 32))
    C(650, 893, 11, (110, 64, 32))
    C(640, 905, 9, (110, 64, 32))

    L(655, 700, 640, 660, 10, (255, 250, 240))
    L(640, 660, 658, 630, 10, (255, 250, 240))
    L(658, 630, 640, 605, 10, (255, 250, 240))
    L(745, 700, 730, 660, 10, (255, 250, 240))
    L(730, 660, 748, 630, 10, (255, 250, 240))
    L(748, 630, 730, 605, 10, (255, 250, 240))
    L(820, 700, 805, 660, 10, (255, 250, 240))
    L(805, 660, 823, 630, 10, (255, 250, 240))
    L(823, 630, 805, 605, 10, (255, 250, 240))


import os

def main2():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    scene_bg()
    scene_cat()
    scene_mug()
    path = os.path.join(out_dir, "entry.png")
    SAVE(path)
    print(path)


if __name__ == '__main__':
    main2()




