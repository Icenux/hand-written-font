# HandWritten font

A hand-written style font family built from pencil strokes, in the same style as the
[HandWritten icons](https://github.com/Icenux/hand-written-icons). Every glyph is a centre-line skeleton that is stroked with a wobbly
pencil line (random offsets, a second thin pass), turned into an outline and written as TrueType.

| Face | File |
|---|---|
| HandWritten Regular | `fonts/HandWritten-Regular.ttf` / `.woff2` |
| HandWritten Bold | `fonts/HandWritten-Bold.ttf` / `.woff2` |
| HandWritten Underline Regular | `fonts/HandWrittenUnderline-Regular.ttf` / `.woff2` |
| HandWritten Underline Bold | `fonts/HandWrittenUnderline-Bold.ttf` / `.woff2` |

![Specimen of the four faces](docs/specimen.png)

The underline faces draw a continuous hand-drawn line under every glyph (spaces included), so a text set in them
is underlined without any CSS.

## Coverage

About 1 900 glyphs (≈ 700 characters, the rest are variants):

* **Latin**: Basic, Latin-1, Extended-A, Vietnamese, selected Extended-B/Additional, IPA-style `ə Ə ƒ`; Czech, Slovak,
  Polish, Romanian, Turkish, Baltic, Nordic, Welsh …
* **Cyrillic**: Russian, Ukrainian, Belarusian-compatible, Serbian, Macedonian.
* **Greek** with tonos and dialytika, **Hebrew** (right-to-left via normal Unicode bidi).
* Digits, punctuation, quotes, currency (incl. ₽ ₹ ₴ ₺ ₿ ₩ ₪), arrows, mathematics, geometric shapes, super/subscripts,
  fractions, a few dingbats, combining diacritics (U+0300 block, simple, not anchored) and the Unicode space characters.
* **Handwriting feel**: the `calt` feature cycles three slightly different drawings of every letter, so repeated
  letters are never identical. It is on by default in browsers and most editors.

Kerning (GPOS pair kerning computed from the outlines) and anchored diacritics (`mark`) are included.

Not covered (they need text shaping and thousands of glyphs): Arabic, Indic scripts, Thai, CJK, Ethiopic.

## Install

Copy the `.ttf` files to `~/.local/share/fonts/` (Linux), or use the `.woff2` files on the web:

```css
@font-face { font-family: "HandWritten"; src: url("HandWritten-Regular.woff2"); font-weight: 400; }
@font-face { font-family: "HandWritten"; src: url("HandWritten-Bold.woff2"); font-weight: 700; }
@font-face { font-family: "HandWritten Underline"; src: url("HandWrittenUnderline-Regular.woff2"); }
body { font-family: "HandWritten", cursive; }
```

## License

MIT (see `LICENSE-MIT`), the same as the icons.

## Build

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/build.py          # all four faces -> fonts/
.venv/bin/python src/check.py          # checks that fonts/ matches the sources
.venv/bin/python src/specimen.py       # docs/specimen.png (needs chromium)
```

Glyphs are defined in `src/latin.py`, `src/cyrgreek.py`, `src/hebrew.py`, `src/symbols.py`; accents are composed in `src/marks.py`;
`src/build.py` strokes, outlines and packs them. Output is deterministic (seeded per glyph) and the build is
reproducible: the font timestamps are fixed, so two builds give byte-identical files. CI runs `src/check.py`, which
rebuilds the fonts and fails when the committed `fonts/` do not match the sources.
