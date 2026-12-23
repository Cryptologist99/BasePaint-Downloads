#!/usr/bin/env python3
"""Build tileset downloads from a 1x BasePaint canvas that is a grid of tiles.

Usage:
  python3 tools/build_tileset.py CANVAS_1X.png TILES.csv OUT_DIR --day 673 [--tile 32]

TILES.csv columns: number,name,kind (numbered left to right, top to bottom).
kind is one of:
  seamless  repeats in every direction
  edge      repeats side to side, with a distinct top and bottom
  corner    a corner piece; all 8 rotations/mirrors are added as extra tiles,
            plus a mirrored 2x2 block that repeats seamlessly
  single    a one-off

Outputs, all named basepaint-DAY-*:
  tileset.png, tileset-4x.png, tileset.tsx (Tiled), and when there are corners
  extras.png + extras.tsx; tiled.zip (sheets, .tsx, README, tiles.csv);
  tiles-32px.zip and tiles-256px.zip (separate tiles, upscaled with nearest
  neighbour); preview.png.
"""
import argparse, csv, io, os, zipfile
from PIL import Image, ImageOps

ORIENTS = [
    ('', lambda t: t),
    ('_rot90', lambda t: t.transpose(Image.ROTATE_270)),
    ('_rot180', lambda t: t.transpose(Image.ROTATE_180)),
    ('_rot270', lambda t: t.transpose(Image.ROTATE_90)),
    ('_flipx', ImageOps.mirror),
    ('_flipy', ImageOps.flip),
    ('_flipx_rot90', lambda t: ImageOps.mirror(t).transpose(Image.ROTATE_270)),
    ('_flipy_rot90', lambda t: ImageOps.flip(t).transpose(Image.ROTATE_270)),
]
KIND_TEXT = {
    'seamless': 'repeats in every direction',
    'edge': 'repeats side to side; the top and bottom are a distinct edge (ground surfaces, water lines)',
    'corner': 'a corner piece; its rotations and mirrors are in the extras sheet',
    'single': 'a one-off that shows a seam when repeated',
}


def png(im):
    b = io.BytesIO()
    im.save(b, 'PNG')
    return b.getvalue()


def tsx(name, image, w, h, size, tiles):
    props = ''.join(
        f'  <tile id="{i}">\n   <properties>\n'
        f'    <property name="name" value="{t["name"]}"/>\n'
        f'    <property name="kind" value="{t["kind"]}"/>\n'
        f'   </properties>\n  </tile>\n' for i, t in enumerate(tiles))
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<tileset version="1.10" tiledversion="1.10.2" name="{name}" tilewidth="{size}" '
            f'tileheight="{size}" tilecount="{len(tiles)}" columns="{w // size}">\n'
            f' <image source="{image}" width="{w}" height="{h}"/>\n{props}</tileset>\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('canvas'); ap.add_argument('tiles_csv'); ap.add_argument('out')
    ap.add_argument('--day', type=int, required=True)
    ap.add_argument('--tile', type=int, default=32)
    ap.add_argument('--texture', type=int, default=256, help='size of the upscaled separate tiles')
    a = ap.parse_args()
    T = a.tile
    src = Image.open(a.canvas).convert('RGBA')
    cols = src.width // T
    rows = list(csv.DictReader(open(a.tiles_csv)))
    base = f'basepaint-{a.day}'
    os.makedirs(a.out, exist_ok=True)
    p = lambda f: os.path.join(a.out, f)

    tiles = []
    for r in rows:
        n = int(r['number']) - 1
        x, y = n % cols * T, n // cols * T
        tiles.append(dict(n=int(r['number']), name=r['name'], kind=r['kind'],
                          img=src.crop((x, y, x + T, y + T))))

    src.save(p(f'{base}-tileset.png'))
    src.save(p('preview.png'))
    src.resize((src.width * 4, src.height * 4), Image.NEAREST).save(p(f'{base}-tileset-4x.png'))
    open(p(f'{base}-tileset.tsx'), 'w').write(
        tsx(base, f'{base}-tileset.png', src.width, src.height, T, tiles))

    # Corner pieces: every distinct rotation/mirror, plus a mirrored 2x2 block.
    extras, blocks = [], []
    for t in (t for t in tiles if t['kind'] == 'corner'):
        seen = []
        for suffix, fn in ORIENTS:
            im = fn(t['img'])
            if any(im.tobytes() == s for s in seen):
                continue
            seen.append(im.tobytes())
            extras.append(dict(n=t['n'], name=t['name'] + suffix, kind='corner', img=im))
        b = Image.new('RGBA', (T * 2, T * 2))
        b.paste(t['img'], (0, 0)); b.paste(ImageOps.mirror(t['img']), (T, 0))
        b.paste(ImageOps.flip(t['img']), (0, T)); b.paste(t['img'].transpose(Image.ROTATE_180), (T, T))
        blocks.append((f'{t["n"]:02d}_{t["name"]}_mirrored', b))
    ecols = 8
    if extras:
        sheet = Image.new('RGBA', (ecols * T, -(-len(extras) // ecols) * T))
        for i, e in enumerate(extras):
            sheet.paste(e['img'], (i % ecols * T, i // ecols * T))
        sheet.save(p(f'{base}-extras.png'))
        open(p(f'{base}-extras.tsx'), 'w').write(
            tsx(f'{base}-extras', f'{base}-extras.png', sheet.width, sheet.height, T, extras))

    fname = lambda t: f'{t["n"]:02d}_{t["name"]}.png'
    index = 'number,file,name,kind\n' + ''.join(
        f'{t["n"]},{fname(t)},{t["name"]},{t["kind"]}\n' for t in tiles + [e for e in extras if e['name'] not in {x['name'] for x in tiles}])
    counts = {k: sum(t['kind'] == k for t in tiles) for k in KIND_TEXT}
    kinds = 'Kinds:\n' + ''.join(f'  {k} ({counts[k]}): {v}\n' for k, v in KIND_TEXT.items() if counts[k])
    lic = (f'Painted by the BasePaint community on Day {a.day} (https://basepaint.xyz/canvas/{a.day}).\n'
           'Released under CC0 1.0: https://creativecommons.org/publicdomain/zero/1.0/\n'
           'Use it for anything. Credit is appreciated, never required.\n')
    corner_note = ('\nCorner pieces: the extras sheet holds every rotation and mirror, so you can build closed shapes.\n'
                   'The *_mirrored blocks (in the separate-tile zips) are 2x2 arrangements that repeat seamlessly.\n') if extras else ''

    with zipfile.ZipFile(p(f'{base}-tiled.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for f in (f'{base}-tileset.png', f'{base}-tileset.tsx') + ((f'{base}-extras.png', f'{base}-extras.tsx') if extras else ()):
            z.write(p(f), f)
        for f in ('example-map.tmx', 'example-map.png'):
            if os.path.exists(p(f)):
                z.write(p(f), f)
        z.writestr('README.txt',
                   f'{len(tiles)} tiles, {T}x{T} px, {cols} columns, no spacing or margin.\n\n'
                   'Tiled: Map > Add External Tileset > choose the .tsx. Each tile has "name" and "kind" properties.\n'
                   f'Godot, Unity, GameMaker, LDtk and others: import the PNG as a tileset with a {T}x{T} grid.\n'
                   'Use nearest-neighbour / point filtering (no smoothing) so the pixels stay sharp.\n'
                   + corner_note + '\n' + kinds + '\n' + lic)
        z.writestr('tiles.csv', index)

    for size in (T, a.texture):
        with zipfile.ZipFile(p(f'{base}-tiles-{size}px.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
            k = size // T
            for t in tiles + [e for e in extras if e['name'] not in {x['name'] for x in tiles}]:
                z.writestr(fname(t), png(t['img'].resize((size, size), Image.NEAREST)))
            for name, b in blocks:
                z.writestr(f'{name}.png', png(b.resize((b.width * k, b.height * k), Image.NEAREST)))
            z.writestr('tiles.csv', index)
            z.writestr('LICENSE.txt', kinds + corner_note + '\n' + lic)

    for f in sorted(os.listdir(a.out)):
        print(f, os.path.getsize(p(f)))
    print({k: v for k, v in counts.items()}, 'extras:', len(extras))


if __name__ == '__main__':
    main()
