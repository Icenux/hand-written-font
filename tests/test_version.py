"""The release version in pyproject.toml, its mapping to the font version and the version fields of fonts/."""
import os
import sys
import tomllib
import unittest

from fontTools.ttLib import TTFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
# src/ is not a package; see test_glyphs.py
sys.path.insert(0, os.path.join(ROOT, 'src'))

import build  # noqa: E402

FACES = ['HandWritten-Regular', 'HandWritten-Bold', 'HandWrittenUnderline-Regular', 'HandWrittenUnderline-Bold']


class MappingTest(unittest.TestCase):
    def test_examples(self):
        for release, font in [('0.0.1', '0.001'), ('0.1.0', '0.100'), ('1.0.0', '1.000'), ('1.2.3', '1.203'),
                              ('2.0.15', '2.015'), ('9.9.99', '9.999')]:
            with self.subTest(release=release):
                self.assertEqual(build.font_version(release), font)

    def test_unmappable_versions_are_rejected(self):
        for release in ['0.10.0', '1.0.100', '1.2', '1.2.3.4', '1.2.3-rc1', 'v1.2.3', '01.2.3', '1.2.03', '']:
            with self.subTest(release=release):
                with self.assertRaises(ValueError):
                    build.font_version(release)


class ReleaseVersionTest(unittest.TestCase):
    def test_pyproject_declares_a_static_mappable_version(self):
        with open(os.path.join(ROOT, 'pyproject.toml'), 'rb') as f:
            project = tomllib.load(f)['project']
        self.assertNotIn('version', project.get('dynamic', []))
        self.assertEqual(build.release_version(), project['version'])
        build.font_version(project['version'])

    def test_committed_fonts_carry_the_release_version(self):
        version = build.font_version(build.release_version())
        for stem in FACES:
            with self.subTest(face=stem):
                font = TTFont(os.path.join(ROOT, 'fonts', stem + '.ttf'), lazy=True)
                name = font['name']
                self.assertEqual(name.getDebugName(5), f'Version {version}')
                self.assertEqual(name.getDebugName(3), f'{stem};{version}')
                # head.fontRevision is a 16.16 fixed-point number, so it only matches to about 4 decimals
                self.assertAlmostEqual(font['head'].fontRevision, float(version), places=4)


if __name__ == '__main__':
    unittest.main()
