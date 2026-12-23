#!/usr/bin/env python3
"""Check that the committed fonts/ match the sources.

  python src/check.py

Builds all four faces into a temporary directory and compares every .ttf and .woff2 with the file of the same
name in fonts/, table by table. Also checks that fonts/ holds the 8 expected files and that each has more than
1000 glyphs and GPOS and GSUB tables. Exits non-zero on any difference; rebuild with `python src/build.py`.
"""
import os
import subprocess
import sys
import tempfile

from fontTools.ttLib import TTFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FONTS = os.path.join(ROOT, 'fonts')
FACES = ['HandWritten-Regular', 'HandWritten-Bold', 'HandWrittenUnderline-Regular', 'HandWrittenUnderline-Bold']
EXPECTED = sorted(f + ext for f in FACES for ext in ('.ttf', '.woff2'))


def table_diff(built, committed):
    """Tags of the tables that differ between two font files (missing tables count as different)."""
    a, b = TTFont(built, lazy=True), TTFont(committed, lazy=True)
    tags = sorted((set(a.keys()) | set(b.keys())) - {'GlyphOrder'})
    diff = [t for t in tags if t not in a or t not in b or a.getTableData(t) != b.getTableData(t)]
    if a.flavor != b.flavor:
        diff.append(f'flavor ({a.flavor} vs {b.flavor})')
    return diff


def sanity(path):
    font = TTFont(path)
    n = len(font.getGlyphOrder())
    problems = []
    if n <= 1000:
        problems.append(f'only {n} glyphs')
    for tag in ('GPOS', 'GSUB'):
        if tag not in font:
            problems.append(f'no {tag} table')
    return n, problems


def main():
    errors = []
    present = sorted(f for f in os.listdir(FONTS) if f.endswith(('.ttf', '.woff2')))
    if present != EXPECTED:
        errors.append(f'fonts/ holds {present}, expected {EXPECTED}')

    env = {k: v for k, v in os.environ.items() if k != 'SOURCE_DATE_EPOCH'}  # fonts/ is built with the default date
    with tempfile.TemporaryDirectory(prefix='hwfont-check-') as tmp:
        subprocess.run([sys.executable, os.path.join(ROOT, 'src', 'build.py'), '--out', tmp], check=True, env=env)
        for name in EXPECTED:
            built, committed = os.path.join(tmp, name), os.path.join(FONTS, name)
            if not os.path.exists(committed):
                errors.append(f'{name}: missing in fonts/')
                continue
            n, problems = sanity(committed)
            errors += [f'{name}: {p}' for p in problems]
            diff = table_diff(built, committed)
            if diff:
                errors.append(f"{name}: differs from the sources in {', '.join(diff)}")
            else:
                same = open(built, 'rb').read() == open(committed, 'rb').read()
                print(f"{name}: {n} glyphs, {'identical' if same else 'same tables'}")

    if errors:
        print('\n'.join(['', 'fonts/ does not match the sources:'] + ['  ' + e for e in errors]
                        + ['Rebuild with `python src/build.py` and commit fonts/.']), file=sys.stderr)
        sys.exit(1)
    print('fonts/ matches the sources.')


if __name__ == '__main__':
    main()
