"""Diacritics and the table of composed letters (base letter + mark)."""
from sk import arc, bez, seq, dot, move, bbox

# marks are drawn centred on x = 0, for a lowercase letter (above the x-height 500)
MARKS = {
    'acute': [[(-50, 580), (65, 700)]],
    'grave': [[(50, 580), (-65, 700)]],
    'circumflex': [[(-95, 590), (0, 705), (95, 590)]],
    'caron': [[(-95, 705), (0, 590), (95, 705)]],
    'diaeresis': [dot(-85, 650), dot(85, 650)],
    'dot': [dot(0, 650)],
    'ring': [arc(0, 655, 58, 58, 90, 90 + 375)],
    'tilde': [seq(bez((-110, 620), (-60, 710), (-10, 690), (10, 640)), bez((10, 640), (30, 590), (80, 570), (115, 665)))],
    'macron': [[(-95, 645), (95, 645)]],
    'breve': [arc(0, 710, 95, 110, 205, 335)],
    'dacute': [[(-120, 580), (-15, 700)], [(25, 580), (130, 700)]],
    'hook': [seq(bez((-10, 600), (60, 640), (70, 720), (-10, 745)), [])],
    'horn': [],
    'dotbelow': [dot(0, -90)],
    'cedilla': [seq([(0, 8), (22, -70)], bez((22, -70), (125, -85), (115, -175), (-5, -170)))],
    'ogonek': [seq([(0, 0), (-35, -75)], bez((-35, -75), (-15, -140), (50, -150), (80, -130)))],
    'commabelow': [seq([(10, -35), (-15, -150)])],
}
# Greek dialytika with tonos (ΐ ΰ): the diaeresis dots spread apart and a little higher (clear of the arms of υ), the
# acute (tonos) raised between them, far enough that the fat Bold dots do not touch it
MARKS['dialytikatonos'] = [dot(-140, 670), dot(140, 670)] + move(MARKS['acute'], 45, 220)

# char: (base, mark)  -- the base letter is a key of LOWER/UPPER
C = {}
_acc = {
    'À': ('A', 'grave'), 'Á': ('A', 'acute'), 'Â': ('A', 'circumflex'), 'Ã': ('A', 'tilde'), 'Ä': ('A', 'diaeresis'), 'Å': ('A', 'ring'),
    'Ç': ('C', 'cedilla'), 'È': ('E', 'grave'), 'É': ('E', 'acute'), 'Ê': ('E', 'circumflex'), 'Ë': ('E', 'diaeresis'),
    'Ì': ('I', 'grave'), 'Í': ('I', 'acute'), 'Î': ('I', 'circumflex'), 'Ï': ('I', 'diaeresis'), 'Ñ': ('N', 'tilde'),
    'Ò': ('O', 'grave'), 'Ó': ('O', 'acute'), 'Ô': ('O', 'circumflex'), 'Õ': ('O', 'tilde'), 'Ö': ('O', 'diaeresis'),
    'Ù': ('U', 'grave'), 'Ú': ('U', 'acute'), 'Û': ('U', 'circumflex'), 'Ü': ('U', 'diaeresis'), 'Ý': ('Y', 'acute'),
    'à': ('a', 'grave'), 'á': ('a', 'acute'), 'â': ('a', 'circumflex'), 'ã': ('a', 'tilde'), 'ä': ('a', 'diaeresis'), 'å': ('a', 'ring'),
    'ç': ('c', 'cedilla'), 'è': ('e', 'grave'), 'é': ('e', 'acute'), 'ê': ('e', 'circumflex'), 'ë': ('e', 'diaeresis'),
    'ì': ('ı', 'grave'), 'í': ('ı', 'acute'), 'î': ('ı', 'circumflex'), 'ï': ('ı', 'diaeresis'), 'ñ': ('n', 'tilde'),
    'ò': ('o', 'grave'), 'ó': ('o', 'acute'), 'ô': ('o', 'circumflex'), 'õ': ('o', 'tilde'), 'ö': ('o', 'diaeresis'),
    'ù': ('u', 'grave'), 'ú': ('u', 'acute'), 'û': ('u', 'circumflex'), 'ü': ('u', 'diaeresis'), 'ý': ('y', 'acute'), 'ÿ': ('y', 'diaeresis'),
    # Latin Extended-A
    'Ā': ('A', 'macron'), 'ā': ('a', 'macron'), 'Ă': ('A', 'breve'), 'ă': ('a', 'breve'), 'Ą': ('A', 'ogonek'), 'ą': ('a', 'ogonek'),
    'Ć': ('C', 'acute'), 'ć': ('c', 'acute'), 'Ĉ': ('C', 'circumflex'), 'ĉ': ('c', 'circumflex'), 'Ċ': ('C', 'dot'), 'ċ': ('c', 'dot'),
    'Č': ('C', 'caron'), 'č': ('c', 'caron'), 'Ď': ('D', 'caron'),
    'Ē': ('E', 'macron'), 'ē': ('e', 'macron'), 'Ĕ': ('E', 'breve'), 'ĕ': ('e', 'breve'), 'Ė': ('E', 'dot'), 'ė': ('e', 'dot'),
    'Ę': ('E', 'ogonek'), 'ę': ('e', 'ogonek'), 'Ě': ('E', 'caron'), 'ě': ('e', 'caron'),
    'Ĝ': ('G', 'circumflex'), 'ĝ': ('g', 'circumflex'), 'Ğ': ('G', 'breve'), 'ğ': ('g', 'breve'), 'Ġ': ('G', 'dot'), 'ġ': ('g', 'dot'),
    'Ģ': ('G', 'cedilla'), 'ģ': ('g', 'acute'), 'Ĥ': ('H', 'circumflex'), 'ĥ': ('h', 'circumflex'),
    'Ĩ': ('I', 'tilde'), 'ĩ': ('ı', 'tilde'), 'Ī': ('I', 'macron'), 'ī': ('ı', 'macron'), 'Ĭ': ('I', 'breve'), 'ĭ': ('ı', 'breve'),
    'Į': ('I', 'ogonek'), 'į': ('i', 'ogonek'), 'İ': ('I', 'dot'), 'Ĵ': ('J', 'circumflex'), 'ĵ': ('ȷ', 'circumflex'),
    'Ķ': ('K', 'cedilla'), 'ķ': ('k', 'cedilla'), 'Ĺ': ('L', 'acute'), 'ĺ': ('l', 'acute'), 'Ļ': ('L', 'cedilla'), 'ļ': ('l', 'cedilla'),
    'Ń': ('N', 'acute'), 'ń': ('n', 'acute'), 'Ņ': ('N', 'cedilla'), 'ņ': ('n', 'cedilla'), 'Ň': ('N', 'caron'), 'ň': ('n', 'caron'),
    'Ō': ('O', 'macron'), 'ō': ('o', 'macron'), 'Ŏ': ('O', 'breve'), 'ŏ': ('o', 'breve'), 'Ő': ('O', 'dacute'), 'ő': ('o', 'dacute'),
    'Ŕ': ('R', 'acute'), 'ŕ': ('r', 'acute'), 'Ŗ': ('R', 'cedilla'), 'ŗ': ('r', 'cedilla'), 'Ř': ('R', 'caron'), 'ř': ('r', 'caron'),
    'Ś': ('S', 'acute'), 'ś': ('s', 'acute'), 'Ŝ': ('S', 'circumflex'), 'ŝ': ('s', 'circumflex'), 'Ş': ('S', 'cedilla'), 'ş': ('s', 'cedilla'),
    'Š': ('S', 'caron'), 'š': ('s', 'caron'), 'Ţ': ('T', 'cedilla'), 'ţ': ('t', 'cedilla'), 'Ť': ('T', 'caron'),
    'Ũ': ('U', 'tilde'), 'ũ': ('u', 'tilde'), 'Ū': ('U', 'macron'), 'ū': ('u', 'macron'), 'Ŭ': ('U', 'breve'), 'ŭ': ('u', 'breve'),
    'Ů': ('U', 'ring'), 'ů': ('u', 'ring'), 'Ű': ('U', 'dacute'), 'ű': ('u', 'dacute'), 'Ų': ('U', 'ogonek'), 'ų': ('u', 'ogonek'),
    'Ŵ': ('W', 'circumflex'), 'ŵ': ('w', 'circumflex'), 'Ŷ': ('Y', 'circumflex'), 'ŷ': ('y', 'circumflex'), 'Ÿ': ('Y', 'diaeresis'),
    'Ź': ('Z', 'acute'), 'ź': ('z', 'acute'), 'Ż': ('Z', 'dot'), 'ż': ('z', 'dot'), 'Ž': ('Z', 'caron'), 'ž': ('z', 'caron'),
    # Romanian comma-below, Latin Extended-B bits
    'Ș': ('S', 'commabelow'), 'ș': ('s', 'commabelow'), 'Ț': ('T', 'commabelow'), 'ț': ('t', 'commabelow'),
}
C.update(_acc)

# tick next to the stem: ď ť ľ Ľ (ĺ Ĺ take the acute, see above)
TICK = {'ď': 'd', 'ť': 't', 'ľ': 'l', 'Ľ': 'L'}

LIGATURES = {'ĳ': ('i', 'j'), 'Ĳ': ('I', 'J'), 'ŉ': None}

ASC_LOWER = set('bdfhkl')


VI_TONES = {'grave': 'grave', 'acute': 'acute', 'hook': 'hook', 'tilde': 'tilde', 'dotbelow': 'dotbelow'}
VI_BASE = {'a': 'a', 'ă': ('a', 'breve'), 'â': ('a', 'circumflex'), 'e': 'e', 'ê': ('e', 'circumflex'), 'i': 'ı', 'o': 'o',
           'ô': ('o', 'circumflex'), 'ơ': ('o', 'horn'), 'u': 'u', 'ư': ('u', 'horn'), 'y': 'y'}
HOOK_ABOVE = [[(-30, 700), (50, 720), (40, 640), (-5, 620)]]
MARKS['hook'] = [seq(bez((-35, 710), (40, 730), (60, 650), (0, 610)))]


def _vietnamese():
    out = {}
    for lo, spec in VI_BASE.items():
        base, shape = (spec, None) if isinstance(spec, str) else spec
        for tone in ('grave', 'acute', 'hook', 'tilde', 'dotbelow'):
            for upper in (False, True):
                ch = _VI_TABLE.get((lo, tone))
                if ch is None:
                    continue
                ch = ch.upper() if upper else ch
                b = base.upper() if upper else base
                if b == 'Ι':
                    b = 'I'
                out[ch] = (b, tuple(m for m in (shape, tone) if m))
    return out


_VI_TABLE = {}
_rows = {
    'a': 'àáảãạ', 'ă': 'ằắẳẵặ', 'â': 'ầấẩẫậ', 'e': 'èéẻẽẹ', 'ê': 'ềếểễệ', 'i': 'ìíỉĩị', 'o': 'òóỏõọ', 'ô': 'ồốổỗộ',
    'ơ': 'ờớởỡợ', 'u': 'ùúủũụ', 'ư': 'ừứửữự', 'y': 'ỳýỷỹỵ',
}
for _k, _v in _rows.items():
    for _t, _c in zip(('grave', 'acute', 'hook', 'tilde', 'dotbelow'), _v):
        _VI_TABLE[(_k, _t)] = _c
VIET = _vietnamese()
VIET.update({'ơ': ('o', ('horn',)), 'Ơ': ('O', ('horn',)), 'ư': ('u', ('horn',)), 'Ư': ('U', ('horn',))})
VIET.update({'ẹ': ('e', ('dotbelow',))}) if False else None


def compose(base_strokes, base_key, mark, is_upper):
    """Return the strokes of base + mark(s) (mark = name or tuple of names)."""
    ms_names = (mark,) if isinstance(mark, str) else tuple(mark)
    x0, y0, x1, y1 = bbox(base_strokes)
    out = list(base_strokes)
    top = 700 if is_upper else 500
    lift = 0
    for i, name in enumerate(ms_names):
        cx = (x0 + x1) / 2
        if name == 'horn':
            out.append([(x1 - 15, top - 70), (x1 + 45, top - 25), (x1 + 65, top + 55)])
            continue
        below = name in ('cedilla', 'ogonek', 'dotbelow', 'commabelow')
        if below:
            if name == 'ogonek':
                cx = x1 - 70
            elif name == 'cedilla':
                cx -= 10
            out += move(MARKS[name], cx, 0)
            continue
        dy = dx = 0
        if is_upper:
            dy = 195
            if name == 'ring':
                dy = 175
            if name in ('tilde', 'macron', 'breve'):
                dy -= 20
        elif base_key == 'l' and name == 'acute':
            dx, dy = 115, 275  # ĺ: centred over the narrow l it would touch the top
        elif base_key in ASC_LOWER:
            dy = 135
        stacked = len(ms_names) > 1 and ms_names[0] in ('circumflex', 'breve') and i == 1
        if stacked:
            dy += 105
            dx = {'acute': 75, 'grave': -75, 'hook': 40, 'tilde': 0}.get(name, 0)
        out += move(MARKS[name], cx + dx, dy + lift)
    return out
