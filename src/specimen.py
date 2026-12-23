#!/usr/bin/env python3
"""Render a specimen PNG with headless Chromium (file:// so the local firewall does not interfere)."""
import os
import re
import subprocess
import sys
import tempfile

root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, 'docs', 'specimen.png')
faces = [('HandWritten', 400, 'Regular'), ('HandWritten', 700, 'Bold'), ('HandWritten Underline', 400, 'Regular'), ('HandWritten Underline', 700, 'Bold')][:int(os.environ.get('N', 4))]
css = ''.join(f"@font-face{{font-family:'{f}';font-weight:{w};src:url('file://{root}/fonts/{f.replace(' ','')}-{s}.woff2')}}" for f, w, s in faces
              if os.path.exists(f"{root}/fonts/{f.replace(' ','')}-{s}.woff2"))
text = [
    "Příliš žluťoučký kůň úpěl ďábelské ódy. 0123456789",
    "AVATAR Toyota WAVE Type Yo-yo r. fy ζ ξ ▲■●♥★ ⇒⇔ → ← ↔ ǎ ç ẹ ợ",
    "The quick brown fox jumps over the lazy dog.",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz",
    "ÀÁÂÃÄÅÆÇÈÉÊË ĚŠČŘŽÝÁÍÉÚŮŇŤĎ ąęłńóśźż ß ø œ",
    "Съешь же ещё этих мягких французских булок, да выпей чаю. ЇЄҐ їєґ ЉЊЋЂЏ љњћђџ",
    "Ξεσκεπάζω την ψυχοφθόρα βδελυγμία. ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ ΆΈΉΊΌΎΏ",
    "אבגדהוזחטיכלמנסעפצקרשת שלום עולם. Tiếng Việt: Ấn Độ ơ ư ặ ề ổ ỹ ẹ. ←→↑↓↔⇒⇔ ∑∏√∞≈≠≤≥∫∂∈∩∪∀∃ ■□▲▼◆○● ★☆♥♪☺ ✓✗ ₽₹₴₺₿₩ x²⁺ H₂O ℃",
    "!?.,:;'\"-–—()[]{}/\\|@#$%&*+=<>~^`  €£¥©®°§¶«»…  1/2 ½ ¼ № ™",
]
rows = ''
for f, w, s in faces:
    if f"@font-face{{font-family:'{f}';font-weight:{w}" not in css:
        continue
    rows += f"<div class=lab>{f} {s}</div>" + ''.join(f"<div style=\"font:{w} 54px '{f}'\">{t}</div>" for t in text)
html = f"<meta charset=utf-8><style>{css}body{{margin:24px;background:#fff;color:#111;width:1700px}}.lab{{font:14px sans-serif;color:#888;margin-top:20px}}div{{line-height:1.45}}</style>{rows}<script>document.fonts.ready.then(()=>document.body.dataset.h=document.documentElement.scrollHeight)</script>"
with tempfile.TemporaryDirectory(prefix='hwfont-specimen-') as tmp:
    p = os.path.join(tmp, 'specimen.html')
    with open(p, 'w', encoding='utf-8') as fh:
        fh.write(html)
    args = ['chromium', '--headless', '--no-sandbox', '--disable-gpu', '--allow-file-access-from-files', '--hide-scrollbars',
            '--virtual-time-budget=3000']
    # first pass: let the page report its real height (long lines wrap), second pass: screenshot at that height
    dom = subprocess.run(args + ['--window-size=1750,1000', '--dump-dom', 'file://' + p], check=True, capture_output=True, text=True).stdout
    height = int(re.search(r'data-h="(\d+)"', dom).group(1))
    subprocess.run(args + [f'--window-size=1750,{height}', f'--screenshot={out}', 'file://' + p], check=True, capture_output=True)
print(out)
