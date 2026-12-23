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

About 2 000 glyphs (≈ 830 characters, the rest are variants):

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

### System package (Debian, Ubuntu, Arch)

The fonts are in the shared [Icenux package repository](https://github.com/Icenux/icenux), signed, so updates arrive
with the normal system update. The package is called `hand-written-fonts` and installs the four `.ttf` faces for all
users.

Debian / Ubuntu / Mint:

```sh
sudo curl -fsSL https://icenux.github.io/icenux/icenux.asc -o /usr/share/keyrings/icenux.asc
echo 'deb [signed-by=/usr/share/keyrings/icenux.asc] https://icenux.github.io/icenux/apt ./' \
  | sudo tee /etc/apt/sources.list.d/icenux.list
sudo apt update && sudo apt install hand-written-fonts
```

Arch Linux (add the signed `[icenux]` repository once; the [Icenux README](https://github.com/Icenux/icenux#how-to-use-it)
has the key fingerprint to check):

```sh
sudo curl -fsSLo /tmp/icenux.asc https://icenux.github.io/icenux/icenux.asc
sudo pacman-key --add /tmp/icenux.asc
sudo pacman-key --lsign-key DED12904B5BAE37D0661C626A72C50E3F90CD644
printf '[icenux]\nSigLevel = Required\nServer = https://icenux.github.io/icenux/arch/$arch\n' | sudo tee -a /etc/pacman.conf
sudo pacman -Syu
sudo pacman -S hand-written-fonts
```

The `.deb` and Arch packages can also be downloaded directly from the
[Releases page](https://github.com/Icenux/hand-written-font/releases) (with `SHA256SUMS`). Installing the `.deb` also
adds the Icenux source for later updates.

### Manually

Copy the `.ttf` files from `fonts/` (or from a release) to `~/.local/share/fonts/` (Linux, just for you), or use the
`.woff2` files on the web:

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
.venv/bin/python -m unittest discover -s tests   # fast unit tests (a few seconds)
.venv/bin/python src/specimen.py       # docs/specimen.png (needs chromium)
```

The build is reproducible (two builds give byte-identical files), and CI checks that the committed `fonts/` match the sources.
