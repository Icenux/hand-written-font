"""Skeleton primitives. Glyphs are defined as centre lines (strokes) on a 1000-unit em, y up:
baseline 0, x-height 500, cap height 700, ascender 740, descender -230.
A stroke is a list of (x, y) points; the stroker turns it into a hand-drawn outline."""
import math

XH, CAP, ASC, DESC = 500, 700, 740, -230


def arc(cx, cy, rx, ry, a0, a1, n=None):
    """Elliptic arc, angles in degrees (0 = right, 90 = up, counter-clockwise)."""
    n = n or max(6, int(abs(a1 - a0) / 9))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def bez(p0, p1, p2, p3, n=18):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def seq(*parts):
    """Concatenate pieces (point lists or single points) into one stroke."""
    out = []
    for p in parts:
        if isinstance(p, tuple):
            p = [p]
        for pt in p:
            if not out or math.hypot(pt[0] - out[-1][0], pt[1] - out[-1][1]) > 0.5:
                out.append(pt)
    return out


def dot(x, y):
    return [(x, y), (x + 1.5, y + 1.5)]


def move(strokes, dx=0, dy=0):
    return [[(x + dx, y + dy) for x, y in s] for s in strokes]


def scale(strokes, sx=1, sy=None, ox=0, oy=0):
    sy = sx if sy is None else sy
    return [[(ox + (x - ox) * sx, oy + (y - oy) * sy) for x, y in s] for s in strokes]


def bbox(strokes):
    xs = [x for s in strokes for x, _ in s]
    ys = [y for s in strokes for _, y in s]
    return min(xs), min(ys), max(xs), max(ys)
