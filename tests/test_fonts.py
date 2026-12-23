"""The committed fonts in fonts/ (names, metrics, timestamps, features, coverage, ttf == woff2)."""
import os
import unittest

from fontTools.misc.timeTools import timestampSinceEpoch
from fontTools.ttLib import TTFont

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts')
# file stem: (family, style)
FACES = {
    'HandWritten-Regular': ('HandWritten', 'Regular'),
    'HandWritten-Bold': ('HandWritten', 'Bold'),
    'HandWrittenUnderline-Regular': ('HandWritten Underline', 'Regular'),
    'HandWrittenUnderline-Bold': ('HandWritten Underline', 'Bold'),
}
BUILD_EPOCH = 1767225600  # 2026-01-01T00:00:00Z, the default in src/build.py
SAMPLE = ('AZaz09.,!?@&' 'čřžůěĚŠÁ' 'ĺľĹĽ' 'łőșğß' 'ЖЯжяЁЇЎўЃќ' 'ΩωΣάϊΐΰ' 'אשת' '€₽→⇔∑≠■★½²' '\u0301\u030c')


def load(name):
    return TTFont(os.path.join(FONTS, name))


class FontFilesTest(unittest.TestCase):
    def test_file_set(self):
        expected = sorted(stem + ext for stem in FACES for ext in ('.ttf', '.woff2'))
        present = sorted(f for f in os.listdir(FONTS) if f.endswith(('.ttf', '.woff2')))
        self.assertEqual(present, expected)
        self.assertEqual(len(present), 8)


class FaceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fonts = {stem: load(stem + '.ttf') for stem in FACES}

    def test_names(self):
        for stem, font in self.fonts.items():
            with self.subTest(face=stem):
                family, style = FACES[stem]
                name = font['name']
                self.assertEqual(name.getDebugName(1), family)
                self.assertEqual(name.getDebugName(2), style)
                self.assertEqual(name.getDebugName(4), f'{family} {style}')
                self.assertEqual(name.getDebugName(6), stem)
                self.assertEqual(name.getDebugName(0), 'Copyright 2026 HandWritten font authors')

    def test_vertical_metrics(self):
        for stem, font in self.fonts.items():
            with self.subTest(face=stem):
                hhea, os2, head = font['hhea'], font['OS/2'], font['head']
                self.assertEqual((hhea.ascent, hhea.descent, hhea.lineGap), (800, -250, 100))
                self.assertEqual((os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap), (800, -250, 100))
                self.assertTrue(os2.fsSelection & 0x80, 'USE_TYPO_METRICS is not set')
                self.assertGreaterEqual(os2.usWinAscent, head.yMax)
                self.assertGreaterEqual(os2.usWinDescent, -head.yMin)

    def test_weight_and_style_bits(self):
        for stem, font in self.fonts.items():
            with self.subTest(face=stem):
                bold = FACES[stem][1] == 'Bold'
                os2 = font['OS/2']
                self.assertEqual(os2.usWeightClass, 700 if bold else 400)
                self.assertEqual(bool(os2.fsSelection & 0x20), bold)   # BOLD
                self.assertEqual(bool(os2.fsSelection & 0x40), not bold)  # REGULAR
                self.assertEqual(font['head'].macStyle & 1, int(bold))

    def test_fixed_timestamps(self):
        stamp = timestampSinceEpoch(BUILD_EPOCH)
        for stem, font in self.fonts.items():
            with self.subTest(face=stem):
                self.assertEqual(font['head'].created, stamp)
                self.assertEqual(font['head'].modified, stamp)

    def test_features(self):
        for stem, font in self.fonts.items():
            with self.subTest(face=stem):
                gsub = {r.FeatureTag for r in font['GSUB'].table.FeatureList.FeatureRecord}
                gpos = {r.FeatureTag for r in font['GPOS'].table.FeatureList.FeatureRecord}
                self.assertIn('calt', gsub)
                self.assertIn('kern', gpos)
                self.assertIn('mark', gpos)

    def test_cmap_sample(self):
        for stem, font in self.fonts.items():
            with self.subTest(face=stem):
                cmap = font.getBestCmap()
                missing = [c for c in SAMPLE if ord(c) not in cmap]
                self.assertEqual(missing, [])
                self.assertGreater(len(font.getGlyphOrder()), 1000)

    def test_calt_alternates_exist(self):
        for stem, font in self.fonts.items():
            with self.subTest(face=stem):
                order = set(font.getGlyphOrder())
                self.assertTrue({'uni0061.a1', 'uni0061.a2'} <= order)


class Woff2Test(unittest.TestCase):
    def test_woff2_has_the_same_tables_as_the_ttf(self):
        for stem in FACES:
            with self.subTest(face=stem):
                ttf = TTFont(os.path.join(FONTS, stem + '.ttf'), lazy=True)
                woff2 = TTFont(os.path.join(FONTS, stem + '.woff2'), lazy=True)
                self.assertEqual(woff2.flavor, 'woff2')
                tags = set(ttf.keys()) - {'GlyphOrder'}
                self.assertEqual(tags, set(woff2.keys()) - {'GlyphOrder'})
                for tag in sorted(tags - {'head'}):
                    self.assertEqual(ttf.getTableData(tag), woff2.getTableData(tag), tag)
                # head differs only where WOFF2 requires it: flag bit 11 (lossless transform) and the checksum
                a, b = dict(vars(ttf['head'])), dict(vars(woff2['head']))
                for d in (a, b):
                    d.pop('checkSumAdjustment')
                    d['flags'] &= ~0x800
                    d.pop('tableTag', None)
                self.assertEqual(a, b)


if __name__ == '__main__':
    unittest.main()
