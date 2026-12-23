#!/usr/bin/env python3
"""Package a font built by build_font.py into the site's download files.

Usage:
  python3 tools/package_font.py BUILD_DIR SITE_DIR --family "BasePaint ABCs" --day 855 \
      --theme "The ABCs of Basepaint" --artists 98 --em 50 --chars "A-Z (lowercase types the capitals)"

Writes into SITE_DIR: <slug>-font.zip (both TTFs + WOFF2 + README + LICENSE),
<slug>-bitmap-font.zip (BMFont .fnt + PNG + README), both TTFs and both WOFF2 files.
"""
import argparse, os, shutil, zipfile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('build'); ap.add_argument('site')
    ap.add_argument('--family', required=True)
    ap.add_argument('--day', type=int, required=True)
    ap.add_argument('--theme', required=True)
    ap.add_argument('--artists', type=int, required=True)
    ap.add_argument('--em', type=int, required=True, help='px per em at which one canvas pixel is one screen pixel')
    ap.add_argument('--chars', required=True, help='plain description of the characters included')
    a = ap.parse_args()
    file = a.family.replace(' ', '')
    slug = a.family.lower().replace(' ', '-')
    os.makedirs(a.site, exist_ok=True)
    b = lambda f: os.path.join(a.build, f)
    s = lambda f: os.path.join(a.site, f)
    sizes = ', '.join(f'{a.em * k}px' for k in (1, 2, 3, 4))
    lic = (f'{a.family} was painted by {a.artists} artists on BasePaint Day {a.day}, "{a.theme}"\n'
           f'(https://basepaint.xyz/canvas/{a.day}).\n'
           'Released under CC0 1.0: https://creativecommons.org/publicdomain/zero/1.0/\n'
           'Use it for anything, including commercial work. Credit is appreciated, never required.\n')
    chars = f'Characters: {a.chars}\n'
    readme = (f'{a.family}\n{"=" * len(a.family)}\n\n'
              f'{file}-Color.ttf   Full colour, as painted. Works in web browsers, Word and PowerPoint,\n'
              '                     Photoshop and Illustrator 2025+, Affinity, Sketch, Procreate and most Mac apps.\n'
              '                     Figma does not show colour fonts yet.\n'
              f'{file}.ttf         One colour (the letter shapes only). Works everywhere and takes any text colour.\n'
              '*.woff2             The same two fonts, compressed for websites.\n\n'
              'Install: double-click a .ttf and choose Install (Windows) or Install Font (Mac).\n\n'
              f'Pixel-sharp sizes: {sizes}... (each canvas pixel becomes 1, 2, 3, 4 screen pixels).\n\n'
              'On a website:\n'
              f'  @font-face {{ font-family: "{a.family}"; src: url({file}-Color.woff2) format("woff2"); }}\n'
              f'  h1 {{ font-family: "{a.family}"; font-size: {a.em}px; -webkit-font-smoothing: none; }}\n\n'
              + chars + '\n' + lic)
    fonts = [f'{file}-Color.ttf', f'{file}.ttf', f'{file}-Color.woff2', f'{file}.woff2']
    with zipfile.ZipFile(s(f'{slug}-font.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for f in fonts:
            z.write(b(f), f)
        z.writestr('README.txt', readme); z.writestr('LICENSE.txt', lic)
    fnt = open(b(f'{file}-bitmap.fnt')).read()
    line_h = fnt.split('lineHeight=')[1].split()[0]; base = fnt.split('base=')[1].split()[0]
    with zipfile.ZipFile(s(f'{slug}-bitmap-font.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for f in (f'{file}-bitmap.png', f'{file}-bitmap.fnt'):
            z.write(b(f), f)
        z.writestr('README.txt', f'{a.family} bitmap font\n\nAngelCode BMFont format (text .fnt + PNG), full colour, '
                   '1 canvas pixel = 1 texture pixel.\n'
                   'Loads in Godot (import the .fnt), Phaser (load.bitmapFont), LOVE, libGDX (BitmapFont), MonoGame, Defold\n'
                   f'and Unity via BMFont importers. Line height {line_h}px, baseline {base}px.\n'
                   'Use nearest-neighbour / point filtering and whole-number scaling so the pixels stay sharp.\n\n'
                   + chars + '\n' + lic)
    for f in fonts:
        shutil.copy(b(f), s(f))
    for f in sorted(os.listdir(a.site)):
        print(f, os.path.getsize(s(f)))


if __name__ == '__main__':
    main()
