"""The glyph set from build.collect() and the diacritics from marks.compose()."""
import math
import numbers
import os
import sys
import unicodedata
import unittest

# src/ is not a package: build.py is run as a script and imports its sibling modules (sk, latin, marks …)
# directly, so the tests put src/ on sys.path the same way
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))

from shapely.geometry import LineString, Point

import build
import latin
import marks
from sk import bbox


class CollectTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.glyphs = build.collect()

    def assert_covered(self, chars):
        missing = [c for c in chars if c not in self.glyphs]
        self.assertEqual(missing, [], f'missing glyphs: {"".join(missing)}')

    def test_size(self):
        self.assertGreater(len(self.glyphs), 600)

    def test_ascii(self):
        self.assert_covered('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789')
        self.assert_covered('.,:;!?\'"-()[]{}/@#&*+=<>%')

    def test_czech_and_slovak(self):
        self.assert_covered('áčďéěíňóřšťúůýžÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ' 'ľĺŕôäĽĹŔÔÄ')

    def test_other_latin(self):
        self.assert_covered('ąęłńśźżćĄĘŁŃŚŹŻĆ' 'șțȘȚ' 'ğışİĞŞ' 'ŀĿ' 'ßøœæåÆØŒÅ' 'ơượềĂ' 'əƏƒĳ')

    def test_cyrillic_greek_hebrew(self):
        self.assert_covered('АБВГДЖЗИЙЛФЦЧШЩЫЭЮЯабвгджзийлфцчшщыэюяЁёЇїЄєҐґЉЊЋЂЏ' 'ЎўЃѓЌќЀѐЍѝ')
        self.assert_covered('ΑΒΓΔΘΛΞΠΣΦΨΩαβγδεζηθλμξπσςφψωΆΈΉΊΌΎΏάέήίόύώ' 'ΪΫϊϋΐΰ')
        self.assert_covered('אבגדהוזחטיכלמנסעפצקרשתךםןףץ')

    def assert_block_covered(self, first, last):
        letters = [chr(cp) for cp in range(first, last + 1) if unicodedata.category(chr(cp)).startswith('L')]
        self.assert_covered(letters)

    def test_latin_1_and_extended_a_letters(self):
        self.assert_block_covered(0xC0, 0xFF)
        self.assert_block_covered(0x100, 0x17F)

    def test_cyrillic_letters(self):
        self.assert_block_covered(0x400, 0x45F)

    def test_monotonic_greek_letters(self):
        self.assert_block_covered(0x386, 0x3CE)

    def test_both_cases_of_every_letter(self):
        # a letter whose other case is missing is a hole in the table (ĺ was once missing next to Ĺ). Allowed:
        # ß ĸ ŉ have no single-character capital, ƒ is the florin sign (Ƒ is not covered); İ lowercases to two
        # characters and is skipped by the length check
        allowed = set('ßĸŉƒ')
        missing = []
        for key in self.glyphs:
            if not isinstance(key, str) or not key.isalpha() or key in allowed:
                continue
            for other in {key.upper(), key.lower()} - {key}:
                if len(other) == 1 and other not in self.glyphs:
                    missing.append(f'{key}->{other}')
        self.assertEqual(missing, [])

    def test_symbols(self):
        self.assert_covered('€£¥$₽₹₴₺₿₩₪' '←→↑↓↔⇒⇔' '∑√∞≈≠≤≥' '■□▲●★♥' '©®°§№™½¼²₂')

    def test_combining_marks(self):
        for cp in build.COMBINING:
            self.assertIn(cp, self.glyphs)

    def test_keys(self):
        for key in self.glyphs:
            if isinstance(key, int):
                self.assertTrue(0x300 <= key < 0x370, hex(key))
            else:
                self.assertIsInstance(key, str)
                self.assertEqual(len(key), 1, repr(key))

    def test_skeletons_are_strokes_of_points(self):
        for key, strokes in self.glyphs.items():
            with self.subTest(glyph=key):
                self.assertIsInstance(strokes, list)
                self.assertTrue(strokes)
                self.assertTrue(any(strokes), 'no stroke has any point')
                for stroke in strokes:
                    self.assertIsInstance(stroke, list)
                    for pt in stroke:
                        self.assertEqual(len(pt), 2)
                        self.assertIsInstance(pt[0], numbers.Real)
                        self.assertIsInstance(pt[1], numbers.Real)

    def test_skeletons_fit_the_em(self):
        for key, strokes in self.glyphs.items():
            x0, y0, x1, y1 = bbox([s for s in strokes if s])
            with self.subTest(glyph=key):
                self.assertGreaterEqual(y0, -build.WIN_DESCENT)
                self.assertLessEqual(y1, build.WIN_ASCENT)
                self.assertLessEqual(x1 - x0, 1300)

    def test_aliases_share_the_latin_drawing(self):
        self.assertEqual(self.glyphs['А'], self.glyphs['A'])
        self.assertEqual(self.glyphs['о'], self.glyphs['o'])

    def test_composed_letters_contain_their_base(self):
        for ch, base in (('č', 'c'), ('Ř', 'R'), ('ů', 'u'), ('é', 'e')):
            with self.subTest(glyph=ch):
                n = len(self.glyphs[base])
                self.assertEqual(self.glyphs[ch][:n], self.glyphs[base])
                self.assertGreater(len(self.glyphs[ch]), n)

    def test_collect_is_deterministic(self):
        self.assertEqual(build.collect(), self.glyphs)


class ComposeTest(unittest.TestCase):
    def test_lowercase_mark_sits_above_the_base(self):
        base = latin.LOWER['a']
        out = marks.compose(base, 'a', 'acute', False)
        self.assertEqual(out[:len(base)], base)
        mark = out[len(base):]
        self.assertEqual(len(mark), 1)
        _, _, _, top = bbox(base)
        mx0, my0, mx1, _ = bbox(mark)
        self.assertGreater(my0, top)
        x0, _, x1, _ = bbox(base)
        self.assertAlmostEqual((mx0 + mx1) / 2, (x0 + x1) / 2, delta=20)  # roughly centred over the base

    def test_capital_raises_the_mark(self):
        lower = marks.compose(latin.LOWER['c'], 'c', 'caron', False)[len(latin.LOWER['c']):]
        upper = marks.compose(latin.UPPER['C'], 'C', 'caron', True)[len(latin.UPPER['C']):]
        self.assertEqual(bbox(upper)[1] - bbox(lower)[1], 195)
        self.assertGreater(bbox(upper)[1], bbox(latin.UPPER['C'])[3])

    def test_mark_below(self):
        base = latin.LOWER['c']
        mark = marks.compose(base, 'c', 'cedilla', False)[len(base):]
        self.assertLess(bbox(mark)[3], 50)

    def test_stacked_marks(self):
        base = latin.LOWER['a']
        out = marks.compose(base, 'a', ('circumflex', 'acute'), False)
        self.assertEqual(len(out), len(base) + 2)
        circ, acute = out[-2], out[-1]
        self.assertGreater(bbox([acute])[1], bbox([circ])[1])  # the second mark goes on top of the first

    def test_marks_clear_the_base_in_bold(self):
        # the Bold pen is 116 units wide and draws dots with radius 0.68 * 116: the skeletons of the added marks
        # must stay that far from the base letter and from each other, plus a margin for the pencil wobble (a gap of
        # about 25 units still looked touching), or the strokes touch
        glyphs = build.collect()
        width = build.WIDTHS['Bold']

        def is_dot(stroke):
            return len(stroke) == 2 and math.dist(*stroke) < 4

        def shape(stroke):
            return Point(stroke[0]) if is_dot(stroke) else LineString(stroke)

        def radius(stroke):
            return width * 0.68 if is_dot(stroke) else width / 2

        for ch, base in (('ĺ', 'l'), ('Ŀ', 'L'), ('ŀ', 'l'), ('ΐ', 'ι'), ('ΰ', 'υ')):
            with self.subTest(glyph=ch):
                strokes = glyphs[ch]
                n = len(glyphs[base])
                self.assertEqual(strokes[:n], glyphs[base])
                added = strokes[n:]
                pairs = [(m, b) for m in added for b in strokes[:n]]
                pairs += [(m, o) for i, m in enumerate(added) for o in added[i + 1:]]
                for a, b in pairs:
                    self.assertGreater(shape(a).distance(shape(b)) - radius(a) - radius(b), 35)

    def test_input_is_not_modified(self):
        base = latin.LOWER['o']
        before = [list(s) for s in base]
        marks.compose(base, 'o', 'diaeresis', False)
        self.assertEqual(base, before)


if __name__ == '__main__':
    unittest.main()
