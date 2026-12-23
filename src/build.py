#!/usr/bin/env python3
"""HandWritten font builder: centre-line glyphs -> wobbly pencil strokes -> outlines -> TrueType.

  python build.py            builds all four faces into ../fonts/
  python build.py --quick    only Regular (fast iteration)
  python build.py --out DIR  writes the fonts into DIR instead of ../fonts/

The output is reproducible: two builds give byte-identical files.
"""
import argparse
import math
import os
import random
import re
import sys
import tomllib
import zlib

from fontTools.fontBuilder import FontBuilder
from fontTools.misc.timeTools import timestampSinceEpoch
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from shapely.geometry import LineString, Point, MultiPolygon, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity

sys.path.insert(0, os.path.dirname(__file__))
import latin
import marks
import cyrgreek
import symbols
import hebrew
import unicodedata
from sk import dot, move, bbox, scale

UPM = 1000
SIDE = 66
SPACE = 300
UL_Y = -150          # underline centre
WIDTHS = {'Regular': 64, 'Bold': 116}
OUT = os.path.join(os.path.dirname(__file__), '..', 'fonts')
PYPROJECT = os.path.join(os.path.dirname(__file__), '..', 'pyproject.toml')

# Vertical metrics. hhea matches OS/2 typo (USE_TYPO_METRICS is set), so the line height is 1150 everywhere;
# usWinAscent/usWinDescent only have to cover the glyph bounding box (checked in main()).
ASCENT, DESCENT, LINE_GAP = 800, -250, 100
WIN_ASCENT, WIN_DESCENT = 1100, 350
# head.created/modified: a fixed date instead of the build time, so the build is reproducible.
# SOURCE_DATE_EPOCH (https://reproducible-builds.org/specs/source-date-epoch/) overrides it.
BUILD_EPOCH = int(os.environ.get('SOURCE_DATE_EPOCH', 1767225600))  # 2026-01-01T00:00:00Z


def release_version(path=PYPROJECT):
    """The release version X.Y.Z, read from pyproject.toml (the single source of truth)."""
    with open(path, 'rb') as f:
        return tomllib.load(f)['project']['version']


def font_version(version):
    """Map the release version MAJOR.MINOR.PATCH to the font version MAJOR.NNN, NNN = MINOR * 100 + PATCH.

    NNN is zero-padded to three digits: 0.0.1 -> 0.001, 1.2.3 -> 1.203, 2.0.15 -> 2.015. The mapping is
    one-to-one only while MINOR < 10 and PATCH < 100, so any other version is rejected (the build fails).
    The result goes into name ID 5 ('Version 0.001'), name ID 3 ('...;0.001') and head.fontRevision.
    """
    m = re.fullmatch(r'(0|[1-9]\d{0,2})\.(\d)\.(\d{1,2})', version)
    if not m or (len(m[3]) == 2 and m[3][0] == '0'):
        raise ValueError(f'cannot map version {version!r} to a font version (need MAJOR.MINOR.PATCH, '
                         'MAJOR < 1000, MINOR < 10, PATCH < 100)')
    return f'{int(m[1])}.{int(m[2]) * 100 + int(m[3]):03d}'


# ---------- collect glyph skeletons ----------
def collect():
    g = {}
    base_lower, base_upper = latin.LOWER, latin.UPPER
    for k, v in {**base_lower, **base_upper, **latin.DIGITS, **latin.PUNCT}.items():
        if v:
            g[k] = v
    for ch, (b, m) in marks.C.items():
        src = g.get(b) or base_lower.get(b) or base_upper.get(b)
        g[ch] = marks.compose(src, b, m, b.isupper())
    for ch, b in marks.TICK.items():
        s = g[b]
        x0, y0, x1, y1 = bbox(s)
        top = 740 if b in 'dlL' or ch == 'ť' else 740
        if b == 't':
            top = 660
        tick = [[(x1 + 105, top - 5), (x1 + 80, top - 160)]] if b in 'dlL' else [[(x1 + 40, top - 10), (x1 + 15, top - 150)]]
        g[ch] = s + tick
    g.update(cyrgreek.NEW)
    for ch, src in cyrgreek.ALIAS.items():
        g[ch] = g[src]
    for ch, (b, m) in cyrgreek.COMPOSE.items():
        g[ch] = marks.compose(g[b], b, m, b.isupper())
    for ch, (b, m) in marks.VIET.items():
        src = g.get(b)
        if src is None:
            continue
        g[ch] = marks.compose(src, b, m, b.isupper())
    g.update(symbols.SYM)
    for ch in symbols.ARROWS:
        g[ch] = scale(g[ch], 1.3, 1.3, 250, 300)
    g.update(hebrew.HEBREW)
    for ch, (b, m) in EXT_B.items():
        g[ch] = marks.compose(g[b], b, m, b.isupper())
    W = 520
    g['ə'] = [[(W - x, 500 - y) for x, y in st] for st in g['e']]
    g['Ə'] = [[(W + 40 - x, 700 - y * 1.4) for x, y in st] for st in g['e']]
    g['ƒ'] = g['f'] + [[(205, 0), (205, -150), (120, -230)]]
    for cp, name in COMBINING.items():
        g[cp] = [[(x - 260, y) for x, y in st] for st in marks.MARKS[name]]
    g['ĳ'] = g['i'] + move(g['j'], 330, 0)
    g['Ĳ'] = g['I'] + move(g['J'], 330, 0)
    g['ŉ'] = [[(40, 700), (20, 540)]] + move(g['n'], 150, 0)
    g['İ'] = g['I'] + [[(110, 790), (111, 791)]]
    # Catalan middle dot, right of the stem and clear of it in Bold
    g['Ŀ'] = g['L'] + [dot(265, 360)]
    g['ŀ'] = g['l'] + [dot(325, 310)]
    return g


EXT_B = {'Ǎ': ('A', 'caron'), 'ǎ': ('a', 'caron'), 'Ǐ': ('I', 'caron'), 'ǐ': ('ı', 'caron'), 'Ǒ': ('O', 'caron'), 'ǒ': ('o', 'caron'),
         'Ǔ': ('U', 'caron'), 'ǔ': ('u', 'caron'), 'Ǧ': ('G', 'caron'), 'ǧ': ('g', 'caron'), 'Ǩ': ('K', 'caron'), 'ǩ': ('k', 'caron'),
         'Ǫ': ('O', 'ogonek'), 'ǫ': ('o', 'ogonek'), 'ǰ': ('ȷ', 'caron'), 'Ǵ': ('G', 'acute'), 'ǵ': ('g', 'acute'),
         'Ǹ': ('N', 'grave'), 'ǹ': ('n', 'grave'), 'Ḿ': ('M', 'acute'), 'ḿ': ('m', 'acute'), 'Ẁ': ('W', 'grave'), 'ẁ': ('w', 'grave'),
         'Ẃ': ('W', 'acute'), 'ẃ': ('w', 'acute'), 'Ỳ': ('Y', 'grave'), 'Ẅ': ('W', 'diaeresis'), 'ẅ': ('w', 'diaeresis'),
         'Ẽ': ('E', 'tilde'), 'Ṽ': ('V', 'tilde'), 'ṽ': ('v', 'tilde'), 'Ȳ': ('Y', 'macron'), 'ȳ': ('y', 'macron')}
COMBINING = {0x300: 'grave', 0x301: 'acute', 0x302: 'circumflex', 0x303: 'tilde', 0x304: 'macron', 0x306: 'breve', 0x307: 'dot',
             0x308: 'diaeresis', 0x30A: 'ring', 0x30B: 'dacute', 0x30C: 'caron', 0x323: 'dotbelow', 0x327: 'cedilla', 0x328: 'ogonek'}
SPACES = {0x2002: 500, 0x2003: 1000, 0x2004: 333, 0x2005: 250, 0x2006: 167, 0x2007: 560, 0x2008: 250, 0x2009: 200,
          0x200A: 100, 0x200B: 0, 0x202F: 200, 0x205F: 230, 0x3000: 1000}
L_ROUND, L_STEM, L_DIAG = set('ocesgqdaOCGQS0369@'), set('bhklmnpriujBDEFHIKLMNPRU'), set('vwxyAVWXYTZ7')
R_ROUND, R_STEM, R_DIAG = set('ocesbpOCGQS0369@'), set('adghijklmnqruBDEHIKMNPUR'), set('vwxyzkAVWXYTKRXZ7frt')
SIDE_V = {'round': 46, 'stem': 74, 'diag': 24}


def sides(ch):
    def pick(r, st, di):
        return SIDE_V['round'] if ch in r else SIDE_V['stem'] if ch in st else SIDE_V['diag'] if ch in di else SIDE
    return pick(L_ROUND, L_STEM, L_DIAG), pick(R_ROUND, R_STEM, R_DIAG)


# ---------- stroker ----------
def resample(pts, step):
    out = [pts[0]]
    acc = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        if d == 0:
            continue
        pos = step - acc
        while pos <= d:
            t = pos / d
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
            pos += step
        acc = d - (pos - step)
    if math.hypot(out[-1][0] - pts[-1][0], out[-1][1] - pts[-1][1]) > step * 0.3:
        out.append(pts[-1])
    elif len(out) > 1:
        out[-1] = pts[-1]
    return out


def chaikin(pts, n=2):
    for _ in range(n):
        if len(pts) < 3:
            return pts
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            new.append((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25))
            new.append((a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))
        new.append(pts[-1])
        pts = new
    return pts


def wobble(pts, rnd, amp, step=28):
    if len(pts) < 2:
        return pts
    d = resample(pts, step)
    if len(d) < 2:
        d = pts
    ox = oy = 0.0
    out = []
    for x, y in d:
        ox = ox * 0.7 + rnd.uniform(-amp, amp)
        oy = oy * 0.7 + rnd.uniform(-amp, amp)
        out.append((x + ox, y + oy))
    return chaikin(out, 2)


def stroke_shape(strokes, seed, width, fill=False):
    rnd = random.Random(seed)
    # per-glyph handwriting jitter: tiny rotation and baseline shift
    shapes = []
    for s in strokes:
        if len(s) < 2:
            continue
        if math.hypot(s[0][0] - s[-1][0], s[0][1] - s[-1][1]) < 4 and len(s) == 2:
            shapes.append(Point(s[0]).buffer(width * 0.68, 10))  # dots are a little fat
            continue
        main = LineString(wobble(s, rnd, 5.5)).buffer(width / 2, 8)
        thin = LineString(wobble(s, rnd, 9.0)).buffer(width * 0.24, 6)  # second pencil pass
        shapes.append(main.union(thin))
    if fill and strokes and len(strokes[0]) >= 3:
        shapes.append(Polygon(strokes[0]).buffer(0))
    g = unary_union(shapes)
    rot = rnd.uniform(-1.4, 1.4)
    g = affinity.rotate(g, rot, origin=(250, 250))
    return affinity.translate(g, 0, rnd.uniform(-5, 5))


def underline_shape(x0, x1, seed, width):
    rnd = random.Random(seed ^ 0x5bd1e995)
    n = max(2, int((x1 - x0) / 30))
    pts = []
    oy = 0.0
    for i in range(n + 1):
        t = i / n
        oy = oy * 0.8 + rnd.uniform(-3, 3)
        pts.append((x0 + (x1 - x0) * t, UL_Y + oy * math.sin(math.pi * t) ** 0.5))
    pts = chaikin(pts, 2)
    return LineString(pts).buffer(width * 0.42, 6)


# ---------- outline -> TrueType ----------
def to_glyph(geom, advance):
    pen = TTGlyphPen(None)
    polys = list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]
    for p in polys:
        if p.is_empty or p.geom_type != 'Polygon':
            continue
        p = orient(p.simplify(0.9, preserve_topology=True), sign=-1.0)
        for ring in [p.exterior] + list(p.interiors):
            pts = [(round(x), round(y)) for x, y in list(ring.coords)[:-1]]
            ded = []
            for q in pts:
                if not ded or q != ded[-1]:
                    ded.append(q)
            if len(ded) > 1 and ded[0] == ded[-1]:
                ded.pop()
            if len(ded) < 3:
                continue
            pen.qCurveTo(*ded, None)
            pen.closePath()
    return pen.glyph()


BANDS = [(y, y + 25) for y in range(-250, 800, 25)]


def profile(geom):
    out = []
    for y0, y1 in BANDS:
        r = geom.intersection(box(-500, y0, 2000, y1))
        out.append(None if r.is_empty else (r.bounds[0], r.bounds[2]))
    return out


def kern_pairs(prof, width):
    target = 118 if width < 90 else 104
    names = sorted(prof)
    out = []
    for a in names:
        pa, adva = prof[a]
        for b in names:
            pb, _ = prof[b]
            gap = None
            for ra, rb in zip(pa, pb):
                if ra is None or rb is None:
                    continue
                d = adva - ra[1] + rb[0]
                gap = d if gap is None else min(gap, d)
            if gap is None:
                continue
            k = max(-150, min(40, target - gap))
            k = int(round(k / 20.0)) * 20
            if abs(k) >= 30:
                out.append((a, b, k))
    return out


def is_letter(cp):
    return unicodedata.category(chr(cp)).startswith('L')


def build_face(skeletons, style, underline, family='HandWritten', *, version):
    width = WIDTHS[style]
    cmap = {0x20: 'space', 0xA0: 'space'}
    glyphs, metrics = {}, {}
    order = ['.notdef', 'space']
    nd = [[(60, 0), (60, 700), (420, 700), (420, 0), (60, 0)]]
    items = [('.notdef', None, nd, 0)]
    for c, st in sorted(skeletons.items(), key=lambda kv: kv[0] if isinstance(kv[0], int) else ord(kv[0])):
        cp = c if isinstance(c, int) else ord(c)
        items.append((f'uni{cp:04X}', cp, st, 0))
        if is_letter(cp) and cp not in (0xAA, 0xBA):
            items.append((f'uni{cp:04X}.a1', None, st, 1))
            items.append((f'uni{cp:04X}.a2', None, st, 2))
    variants = {'D': [], 'A': [], 'B': []}
    prof = {}
    anchors = []
    for name, cp, strokes, var in items:
        seed = zlib.crc32(name.split('.')[0].encode()) + var * 7919
        geom = stroke_shape(strokes, seed, width, fill=bool(cp) and chr(cp) in symbols.FILLED)
        minx, miny, maxx, maxy = geom.bounds
        ls, rs = sides(chr(cp)) if cp else (SIDE, SIDE)
        if cp is None and name.startswith('uni'):
            ls, rs = sides(chr(int(name[3:7], 16)))
        comb = cp is not None and 0x300 <= cp < 0x370
        if not comb:
            geom = affinity.translate(geom, ls - minx, 0)
        adv = 0 if comb else int(round(maxx - minx + ls + rs))
        if cp is not None and not comb and (cp < 0x80 or 0x391 <= cp <= 0x3C9 or 0x410 <= cp <= 0x44F) and (chr(cp).isalnum() or chr(cp) in ".,:;!?'\"-()") and var == 0:
            prof[name] = (profile(geom), adv)
        if underline and adv:
            geom = unary_union([geom, underline_shape(-width / 2 + 2, adv + width / 2 - 2, seed, width)])
        glyphs[name] = to_glyph(geom, adv)
        metrics[name] = adv
        if cp is not None and not comb and chr(cp).isalpha() and var == 0:
            ch = chr(cp)
            anchors.append((name, adv // 2, 195 if ch.isupper() else 135 if ch in 'bdfhklħłðþ' else 0))
        if cp is not None:
            cmap[cp] = name
            order.append(name)
            if is_letter(cp) and cp not in (0xAA, 0xBA):
                variants['D'].append(name)
        elif var:
            order.append(name)
            variants['A' if var == 1 else 'B'].append(name)
    # spaces
    def space_glyph(adv):
        if underline and adv:
            return to_glyph(underline_shape(-width / 2 + 2, adv + width / 2 - 2, 1, width), adv)
        return TTGlyphPen(None).glyph()
    glyphs['space'] = space_glyph(SPACE)
    metrics['space'] = SPACE
    for cp, adv in SPACES.items():
        n = f'uni{cp:04X}'
        glyphs[n], metrics[n] = space_glyph(adv), adv
        cmap[cp] = n
        order.append(n)
    for cp in (0x200C, 0x200D, 0xFEFF):
        n = f'uni{cp:04X}'
        glyphs[n], metrics[n] = TTGlyphPen(None).glyph(), 0
        cmap[cp] = n
        order.append(n)
    seen = set()
    order = [n for n in order if not (n in seen or seen.add(n))]
    fam = family + (' Underline' if underline else '')
    bold = style == 'Bold'
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf({n: glyphs[n] for n in order})
    gl = fb.font['glyf']
    hm = {}
    for n in order:
        g = gl[n]
        g.recalcBounds(gl)
        hm[n] = (metrics[n], getattr(g, 'xMin', 0) if g.numberOfContours else 0)
    fb.setupHorizontalMetrics(hm)
    fb.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT, lineGap=LINE_GAP)
    ps = f"{fam.replace(' ', '')}-{style}"
    fb.setupNameTable({
        'familyName': fam, 'styleName': style, 'uniqueFontIdentifier': f'{ps};{version}', 'fullName': f'{fam} {style}',
        'psName': ps, 'version': f'Version {version}',
        'copyright': 'Copyright 2026 HandWritten font authors', 'licenseDescription': 'MIT License. Permission is hereby granted, free of charge, to use, copy, modify, merge, publish and distribute this font. See LICENSE-MIT.',
        'licenseInfoURL': 'https://opensource.org/license/mit'})
    fb.setupOS2(sTypoAscender=ASCENT, sTypoDescender=DESCENT, sTypoLineGap=LINE_GAP, usWinAscent=WIN_ASCENT, usWinDescent=WIN_DESCENT,
                usWeightClass=700 if bold else 400, fsType=0, version=4, sxHeight=500, sCapHeight=700,
                fsSelection=(0x20 if bold else 0x40) | 0x80)
    fb.setupPost(isFixedPitch=0, underlinePosition=UL_Y, underlineThickness=width)
    fb.font['head'].macStyle = 1 if bold else 0
    fb.font['head'].fontRevision = float(version)
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

    def cls(k):
        return ' '.join(variants[k])

    fea = f"""@D = [{cls('D')}];
@A = [{' '.join(n + '.a1' for n in variants['D'])}];
@B = [{' '.join(n + '.a2' for n in variants['D'])}];
languagesystem DFLT dflt;
languagesystem latn dflt;
feature calt {{
    sub @A @D' by @B;
    sub @D @D' by @A;
}} calt;
"""
    # order matters: B follows A, A follows D or B (cycle D A B D A B ...)
    fea = fea.replace("    sub @A @D' by @B;\n    sub @D @D' by @A;", "    sub @A @D' by @B;\n    sub @D @D' by @A;")
    from collections import defaultdict
    rows = defaultdict(lambda: defaultdict(list))
    for a, b, k in kern_pairs(prof, width):
        rows[a][k].append(b)

    def ex(n):
        return [n] + ([n + '.a1', n + '.a2'] if n in variants['D'] else [])

    kl = []
    for a, byval in rows.items():
        for k, bs in byval.items():
            kl.append('    pos [%s] [%s] %d;' % (' '.join(ex(a)), ' '.join(x for b in bs for x in ex(b)), k))
    fea += 'feature kern {\n' + '\n'.join(kl) + '\n} kern;\n'
    top = ' '.join(f'uni{c:04X}' for c in COMBINING if c not in (0x323, 0x327, 0x328))
    bot = ' '.join(f'uni{c:04X}' for c in (0x323, 0x327, 0x328))
    mk = [f'markClass [{top}] <anchor -260 0> @TOP;', f'markClass [{bot}] <anchor -260 0> @BOT;', 'feature mark {']
    for n, x, dy in anchors:
        for v in (n, n + '.a1', n + '.a2'):
            if v in glyphs:
                mk.append(f'    pos base {v} <anchor {x} {dy}> mark @TOP;')
                mk.append(f'    pos base {v} <anchor {x} 0> mark @BOT;')
    mk.append('} mark;')
    fea += '\n'.join(mk) + '\n'
    addOpenTypeFeaturesFromString(fb.font, fea)
    return fb.font, ps


def main():
    ap = argparse.ArgumentParser(description='Build the HandWritten fonts.')
    ap.add_argument('--quick', action='store_true', help='only the Regular face')
    ap.add_argument('--out', default=OUT, help='output directory (default: fonts/)')
    args = ap.parse_args()
    try:
        version = font_version(release_version())
    except (ValueError, KeyError) as e:
        sys.exit(f'pyproject.toml: {e}')
    sk = collect()
    os.makedirs(args.out, exist_ok=True)
    faces = [('Regular', False)] if args.quick else [('Regular', False), ('Bold', False), ('Regular', True), ('Bold', True)]
    stamp = timestampSinceEpoch(BUILD_EPOCH)
    for style, ul in faces:
        font, ps = build_face(sk, style, ul, version=version)
        head = font['head']
        head.flags |= 0x8
        head.created = head.modified = stamp
        font.recalcTimestamp = False
        path = os.path.join(args.out, ps + '.ttf')
        font.save(path)
        w = TTFont(path, recalcTimestamp=False)
        if w['head'].yMax > WIN_ASCENT or -w['head'].yMin > WIN_DESCENT:
            sys.exit(f"{ps}: glyph bounds {w['head'].yMin}..{w['head'].yMax} exceed usWin {-WIN_DESCENT}..{WIN_ASCENT}")
        w.flavor = 'woff2'
        w.save(os.path.join(args.out, ps + '.woff2'))
        print(ps, len(font.getGlyphOrder()), 'glyphs', os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
    main()
