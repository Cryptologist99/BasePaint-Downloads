#!/usr/bin/env python3
"""Build fonts from a 1x BasePaint canvas laid out as a grid of characters.

Usage:
  python3 tools/build_font.py CANVAS_1X.png OUT_DIR --day 1134 --family "BasePaint Eggplant"

The character grid is set in GRID below (one string per row of the canvas).
Each glyph is cut from its cell (cells are split at the empty gaps between
rows and columns), then sat on a common baseline.

Outputs (named after the family, spaces removed):
  NAME-Color.ttf / .woff2   colour font (COLR/CPAL), one layer per paint colour; background-coloured
                            pixels a letter encloses are painted solid unless marked as holes (--holes), so it looks
                            right on any background
  NAME.ttf / .woff2         one-colour font (the glyph silhouettes)
  NAME-bitmap.png + .fnt    BMFont bitmap font for game engines (full colour, 1x)
  specimen.png              a sample sheet
"""
import argparse, os
import numpy as np
from PIL import Image
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.ttLib import TTFont

GRID = ["ABCDEFGHI", "JKLMNOPQR", "STUVWXYZ0", "123456789", "abcdefghi",
        "jklmnopqr", "stuvwxyz!", "@#$%&()[]", ".,/\"?+=-*"]
# Glyphs that keep their height above the baseline (the rest sit on it).
FLOATING = set('"+=-*')
PX = 40            # font units per canvas pixel
UPM = 1000         # 25 px per em
GAP = 2            # px of space after each glyph
SPACE = 8          # px width of the space character
NAMES = {'"': 'quotedbl', '!': 'exclam', '@': 'at', '#': 'numbersign', '$': 'dollar',
         '%': 'percent', '&': 'ampersand', '(': 'parenleft', ')': 'parenright',
         '[': 'bracketleft', ']': 'bracketright', '.': 'period', ',': 'comma',
         '/': 'slash', '?': 'question', '+': 'plus', '=': 'equal', '-': 'hyphen',
         '*': 'asterisk', ':': 'colon', ';': 'semicolon', "'": 'quotesingle', ' ': 'space'}
DIGITS = 'zero one two three four five six seven eight nine'.split()


def gname(ch):
    if ch.isdigit():
        return DIGITS[int(ch)]
    return NAMES.get(ch, ch)


def runs(v):
    out, s = [], None
    for i, x in enumerate(list(v) + [False]):
        if x and s is None:
            s = i
        elif not x and s is not None:
            out.append((s, i)); s = None
    return out


def cells(n, rs):
    b = [0] + [(rs[i][1] + rs[i + 1][0]) // 2 for i in range(len(rs) - 1)] + [n]
    return list(zip(b[:-1], b[1:]))


def contours(mask):
    """Trace a pixel mask into closed outlines: clockwise outside, counter-clockwise holes."""
    h, w = mask.shape
    m = np.pad(mask, 1)
    edges = {}
    for r in range(h):
        for c in range(w):
            if not m[r + 1, c + 1]:
                continue
            yt, yb, x0, x1 = h - r, h - r - 1, c, c + 1
            if not m[r, c + 1]:     edges.setdefault((x0, yt), []).append((x1, yt))
            if not m[r + 1, c + 2]: edges.setdefault((x1, yt), []).append((x1, yb))
            if not m[r + 2, c + 1]: edges.setdefault((x1, yb), []).append((x0, yb))
            if not m[r + 1, c]:     edges.setdefault((x0, yb), []).append((x0, yt))
    loops = []
    while edges:
        start = next(iter(edges))
        loop, p = [start], start
        while True:
            nxt = edges[p].pop()
            if not edges[p]:
                del edges[p]
            if nxt == start:
                break
            loop.append(nxt); p = nxt
        # drop points in the middle of straight runs
        pts = [q for i, q in enumerate(loop)
               if not ((loop[i - 1][0] == q[0] == loop[(i + 1) % len(loop)][0]) or
                       (loop[i - 1][1] == q[1] == loop[(i + 1) % len(loop)][1]))]
        loops.append(pts)
    return loops


def enclosed(mask):
    """Background pixels a glyph fully surrounds (holes and the gaps painted inside it)."""
    from scipy.ndimage import label
    pad = np.pad(~mask, 1, constant_values=True)
    lab, _ = label(pad)
    return (lab != lab[0, 0])[1:-1, 1:-1] & ~mask


def auto_fill(mask):
    """Background pixels painted solid by default: the ones the glyph fully encloses."""
    return enclosed(mask)


def body_fill(mask, mark):
    """Pixels to paint solid: the automatic fill, with hand edits from the hole-marking page.
    mark = {"fill": [pixel indices], "clear": [pixel indices]}, pixels numbered row by row."""
    out = auto_fill(mask).ravel().copy()
    m = mask.ravel()
    for i in (mark or {}).get('fill', []):
        if 0 <= i < out.size and not m[i]:
            out[i] = True
    for i in (mark or {}).get('clear', []):
        if 0 <= i < out.size:
            out[i] = False
    return out.reshape(mask.shape)


def glyph_from(mask, dx, dy):
    pen = TTGlyphPen(None)
    for loop in contours(mask):
        pen.moveTo(((loop[0][0] + dx) * PX, (loop[0][1] + dy) * PX))
        for q in loop[1:]:
            pen.lineTo(((q[0] + dx) * PX, (q[1] + dy) * PX))
        pen.closePath()
    return pen.glyph()


def slice_components(img, ink, rows_spec, min_piece=40, descend=4):
    """Letters painted freely (no grid): every connected shape of min_piece+ pixels is a letter or part
    of one. Shapes are grouped into rows by height, read left to right, and matched to rows_spec
    (e.g. ["ABC", "DEFGHI"]). Smaller pieces (splatters, dots) join the nearest letter. A letter whose
    bottom sits more than `descend` px below its row's typical bottom keeps that drop as a descender."""
    from scipy.ndimage import label, find_objects, distance_transform_edt
    lab, n = label(ink, structure=np.ones((3, 3), bool))
    sizes = np.bincount(lab.ravel())
    objs = find_objects(lab)
    big = [i + 1 for i in range(n) if sizes[i + 1] >= min_piece]
    # rows: sort by vertical centre, split where the next shape starts below the current row's middle
    centre = {i: ((objs[i - 1][0].start + objs[i - 1][0].stop) / 2) for i in big}
    rows, cur = [], []
    for i in sorted(big, key=lambda i: centre[i]):
        if cur and objs[i - 1][0].start > np.mean([centre[j] for j in cur]):
            rows.append(cur); cur = []
        cur.append(i)
    rows.append(cur)
    # a row may hold one shape more than letters: a detached part of a letter (merged below)
    owner = {}
    for r, spec in zip(rows, rows_spec):
        r.sort(key=lambda i: objs[i - 1][1].start)
        while len(r) > len(spec):
            k = min(r, key=lambda i: sizes[i])
            r.remove(k)
        for i, ch in zip(r, spec):
            owner[i] = ch
    assert len(rows) == len(rows_spec) and all(len(r) == len(s_) for r, s_ in zip(rows, rows_spec)), \
        ([len(r) for r in rows], [len(s_) for s_ in rows_spec])
    # every other piece joins the letter it is nearest to
    dist_to = {}
    for i, ch in owner.items():
        dist_to[i] = distance_transform_edt(lab != i)
    member = np.zeros(lab.shape, '<U1')
    for i in range(1, n + 1):
        if i in owner:
            member[lab == i] = owner[i]; continue
        ys, xs = np.nonzero(lab == i)
        best = min(owner, key=lambda j: dist_to[j][ys, xs].min())
        if sizes[i] < 3 and dist_to[best][ys, xs].min() > 8:
            continue   # a stray speck far from every letter (e.g. a dot in a corner of the canvas): leave it out
        member[lab == i] = owner[best]
    glyphs = {}
    for r, spec in zip(rows, rows_spec):
        bottoms = {}
        for ch in spec:
            ys, xs = np.nonzero(member == ch)
            bottoms[ch] = (ys.min(), ys.max(), xs.min(), xs.max())
        row_base = int(np.median([b for (_, b, _, _) in bottoms.values()]))
        for ch in spec:
            t, b, l, rr = bottoms[ch]
            m = member[t:b + 1, l:rr + 1] == ch
            rgb = img[t:b + 1, l:rr + 1].copy()
            base = row_base - b if b - row_base > descend else 0
            glyphs[ch] = dict(rgb=rgb, mask=m, base=int(base))
    return glyphs


def main():
    global PX, GAP, SPACE
    ap = argparse.ArgumentParser()
    ap.add_argument('canvas'); ap.add_argument('out')
    ap.add_argument('--day', type=int, required=True)
    ap.add_argument('--family', required=True)
    ap.add_argument('--artists', type=int)
    ap.add_argument('--holes', help='JSON of hole/fill marks per character (from the hole-marking page)')
    ap.add_argument('--rows', help='letters painted without a grid: the characters row by row, e.g. ABC,DEFGHI')
    ap.add_argument('--px', type=int, default=PX, help='font units per canvas pixel (UPM is 1000)')
    ap.add_argument('--gap', type=int, default=GAP, help='px of space after each glyph')
    ap.add_argument('--space', type=int, default=SPACE, help='px width of the space character')
    ap.add_argument('--upper-for-lower', action='store_true', help='type lowercase letters as the capitals')
    ap.add_argument('--tweaks', help='JSON of hand spacing: {"E": {"dy": -2}, "G": {"left": 2, "right": 2}, '
                                     '"kern": {"PA": -7}} (px; dy moves a glyph down when negative)')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    import json
    marks = json.load(open(a.holes)) if a.holes else {}
    file = a.family.replace(' ', '')
    PX, GAP, SPACE = a.px, a.gap, a.space

    img = np.array(Image.open(a.canvas).convert('RGB'))
    bg = img[0, 0]
    ink = np.any(img != bg, axis=2)

    # paint colours, darkest (most common) first: it becomes the base layer
    cs, n = np.unique(img[ink].reshape(-1, 3), axis=0, return_counts=True)
    colours = [tuple(int(v) for v in cs[i]) for i in np.argsort(-n)]

    glyphs = {}   # ch -> dict(rgb=array h*w*3, mask, base=px above baseline of the bottom row)
    if a.rows:
        glyphs = slice_components(img, ink, a.rows.split(','))
    rows, cols = cells(img.shape[0], runs(ink.any(1))), cells(img.shape[1], runs(ink.any(0)))
    if not a.rows:
        assert len(rows) == len(GRID) and all(len(cols) == len(g) for g in GRID), (len(rows), len(cols))
    for ri, (y0, y1) in enumerate(rows if not a.rows else []):
        row_base = max(y0 + np.nonzero(ink[y0:y1, x0:x1].any(1))[0].max()
                       for x0, x1 in cols if ink[y0:y1, x0:x1].any())
        for ci, (x0, x1) in enumerate(cols):
            ch = GRID[ri][ci]
            ys, xs = np.nonzero(ink[y0:y1, x0:x1])
            t, b, l, r = y0 + ys.min(), y0 + ys.max(), x0 + xs.min(), x0 + xs.max()
            base = row_base - b if ch in FLOATING else 0
            glyphs[ch] = dict(rgb=img[t:b + 1, l:r + 1], mask=ink[t:b + 1, l:r + 1], base=int(base))

    # a few extra characters made from existing ones
    def stack(top, bottom, gap):
        g1, g2 = glyphs[top], glyphs[bottom]
        w = max(g1['mask'].shape[1], g2['mask'].shape[1])
        h = g1['mask'].shape[0] + gap + g2['mask'].shape[0]
        rgb = np.zeros((h, w, 3), np.uint8); rgb[:] = bg; mask = np.zeros((h, w), bool)
        for g, y in ((g1, 0), (g2, g1['mask'].shape[0] + gap)):
            gh, gw = g['mask'].shape; x = (w - gw) // 2
            rgb[y:y + gh, x:x + gw] = g['rgb']; mask[y:y + gh, x:x + gw] = g['mask']
        return dict(rgb=rgb, mask=mask, base=0)
    if '.' in glyphs and ':' not in glyphs:
        glyphs[':'] = stack('.', '.', 6)
    if '.' in glyphs and ',' in glyphs and ';' not in glyphs:
        glyphs[';'] = stack('.', ',', 3)
    # apostrophe: the top stroke of the double quote
    from scipy.ndimage import label
    q = glyphs.get('"'); lab, n_parts = label(q['mask']) if q else (None, 0)
    if n_parts >= 2 and "'" not in glyphs:
        top = lab[np.nonzero(lab)[0].min()][np.nonzero(lab[np.nonzero(lab)[0].min()])[0][0]]
        ys, xs = np.nonzero(lab == top)
        sl = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
        part = (lab == top)[sl]
        glyphs["'"] = dict(rgb=q['rgb'][sl], mask=part, base=q['base'] + int(q['mask'].shape[0] - 1 - ys.max()))
    tweaks = json.load(open(a.tweaks)) if a.tweaks else {}
    kern = tweaks.pop('kern', {})
    for c_, t_ in tweaks.items():
        if c_ in glyphs:
            glyphs[c_]['base'] += int(t_.get('dy', 0))
    side = lambda c_: (int(tweaks.get(c_, {}).get('left', 0)), int(tweaks.get(c_, {}).get('right', 0)))
    order = sorted(glyphs, key=lambda c: (not c.isupper(), not c.islower(), not c.isdigit(), c))
    names = ['.notdef', 'space'] + [gname(c) for c in order]
    layer_names = []
    outlines, layers, widths = {}, {}, {}
    widths['.notdef'] = (12 * PX, 0); widths['space'] = (SPACE * PX, 0)
    pen = TTGlyphPen(None)
    for (x0, y0, x1, y1) in ((1, 0, 11, 20), (2, 1, 10, 19)):
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)] if x0 == 1 else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        pen.moveTo((pts[0][0] * PX, pts[0][1] * PX))
        for p in pts[1:]:
            pen.lineTo((p[0] * PX, p[1] * PX))
        pen.closePath()
    outlines['.notdef'] = pen.glyph(); outlines['space'] = TTGlyphPen(None).glyph()
    for c in order:
        g, n_ = glyphs[c], gname(c)
        dx, dy = 1 + side(c)[0], g['base']
        outlines[n_] = glyph_from(g['mask'], dx, dy)
        outlines[n_ + '.solid'] = glyph_from(g['mask'] | body_fill(g['mask'], marks.get(c)), dx, dy)
        widths[n_] = ((g['mask'].shape[1] + GAP + sum(side(c))) * PX, dx * PX)
        layers[n_] = []
        fill = body_fill(g['mask'], marks.get(c))
        if fill.any():
            ln = f'{n_}.bg'
            outlines[ln] = glyph_from(fill, dx, dy); widths[ln] = widths[n_]
            layer_names.append(ln); layers[n_].append((ln, len(colours)))
        for k, col in enumerate(colours):
            m = g['mask'] if k == 0 else np.all(g['rgb'] == col, axis=2) & g['mask']
            if not m.any():
                continue
            ln = f'{n_}.c{k}'
            outlines[ln] = glyph_from(m, dx, dy); widths[ln] = widths[n_]
            layer_names.append(ln); layers[n_].append((ln, k))

    cmap = {ord(' '): 'space', **{ord(c): gname(c) for c in order}}
    if a.upper_for_lower:
        cmap.update({ord(c.lower()): gname(c) for c in order if c.isupper() and c.lower() not in glyphs})
    top_px = max(g['mask'].shape[0] + g['base'] for g in glyphs.values())
    bottom_px = min(min(g['base'] for g in glyphs.values()), 0)
    asc = top_px * PX + PX
    desc_u = min(bottom_px * PX - PX, -(asc // 5))   # room below the baseline, at least a fifth of the ascent
    caps = [g['mask'].shape[0] for c_, g in glyphs.items() if c_.isupper()]
    cap_h = int(np.median(caps)) if caps else top_px
    desc = (f'Painted by {a.artists} artists on BasePaint Day {a.day}. ' if a.artists else f'Painted on BasePaint Day {a.day}. ') + \
        'CC0 1.0: no rights reserved.'

    def build(color):
        style = 'Color' if color else 'Regular'
        fb = FontBuilder(UPM, isTTF=True)
        gorder = names + (layer_names if color else [])
        fb.setupGlyphOrder(gorder)
        fb.setupCharacterMap(cmap)
        fb.setupGlyf({n_: outlines[n_ + '.solid'] if color and n_ + '.solid' in outlines else outlines[n_] for n_ in gorder})
        # each glyph's left side bearing must equal its own xMin, or renderers shift it sideways
        glyf = fb.font['glyf']
        metrics = {}
        for n_ in gorder:
            gl = glyf[n_]
            if gl.numberOfContours:
                gl.recalcBounds(glyf)
            metrics[n_] = (widths[n_][0], gl.xMin if gl.numberOfContours else 0)
        fb.setupHorizontalMetrics(metrics)
        fb.setupHorizontalHeader(ascent=asc, descent=desc_u)
        fam = a.family + (' Color' if color else '')
        fb.setupNameTable({'familyName': fam, 'styleName': 'Regular', 'uniqueFontIdentifier': f'{file}-{style}',
                           'fullName': fam, 'psName': f'{file}-{style}', 'version': 'Version 1.000',
                           'description': desc, 'licenseDescription': 'CC0 1.0 Universal (public domain dedication)',
                           'licenseInfoURL': 'https://creativecommons.org/publicdomain/zero/1.0/',
                           'vendorURL': f'https://basepaint.xyz/canvas/{a.day}'})
        lows = [g['mask'].shape[0] for c_, g in glyphs.items() if c_ in 'acemnorsuvwxz']
        fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc_u, sTypoLineGap=0, usWinAscent=asc, usWinDescent=-desc_u,
                    sxHeight=(int(np.median(lows)) if lows else cap_h) * PX, sCapHeight=cap_h * PX,
                    achVendID='BPNT', fsType=0)
        fb.setupPost()
        if kern:
            from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
            rules = ''.join(f'    pos {gname(pair[0])} {gname(pair[1])} {int(v) * PX};\n'
                            for pair, v in kern.items() if pair[0] in glyphs and pair[1] in glyphs)
            addOpenTypeFeaturesFromString(fb.font, 'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n'
                                          'feature kern {\n' + rules + '} kern;\n')
        if color:
            fb.font['COLR'] = buildCOLR({n_: layers[n_] for n_ in layers})
            fb.font['CPAL'] = buildCPAL([[tuple(v / 255 for v in c) + (1.0,) for c in colours + [tuple(int(v) for v in bg)]]])
        path = os.path.join(a.out, f'{file}-Color.ttf' if color else f'{file}.ttf')
        fb.save(path)
        f = TTFont(path); f.flavor = 'woff2'; f.save(path[:-4] + '.woff2')
        return path
    ttf_color, ttf = build(True), build(False)

    # BMFont bitmap font: glyphs packed in rows with 1px padding, transparent background
    base_px = asc // PX
    line_h = (asc - desc_u) // PX        # same line spacing as the outline fonts
    pad = 1
    sheet_w = 256 if max(g['mask'].shape[1] for g in glyphs.values()) < 200 else 512
    while True:   # pick the narrowest power-of-two width whose packing is roughly square
        x = y = pad; row_h = 0
        for c in order:
            h_, w_ = glyphs[c]['mask'].shape
            if x + w_ + pad > sheet_w: x = pad; y += row_h + pad; row_h = 0
            x += w_ + pad; row_h = max(row_h, h_)
        if y + row_h + pad <= sheet_w * 1.2 or sheet_w >= 2048: break
        sheet_w *= 2
    x = y = pad; row_h = 0; placed = []
    for c in order:
        g = glyphs[c]; h_, w_ = g['mask'].shape
        if x + w_ + pad > sheet_w:
            x = pad; y += row_h + pad; row_h = 0
        placed.append((c, x, y)); x += w_ + pad; row_h = max(row_h, h_)
    sheet_h = 1 << int(np.ceil(np.log2(y + row_h + pad)))
    atlas = Image.new('RGBA', (sheet_w, sheet_h), (0, 0, 0, 0))
    lines = []
    for c, px_, py_ in placed:
        g = glyphs[c]; h_, w_ = g['mask'].shape
        rgba = np.zeros((h_, w_, 4), np.uint8); rgba[..., :3] = g['rgb']; rgba[..., 3] = (g['mask'] | body_fill(g['mask'], marks.get(c))) * 255
        atlas.paste(Image.fromarray(rgba, 'RGBA'), (px_, py_))
        lines.append(f'char id={ord(c)} x={px_} y={py_} width={w_} height={h_} xoffset={1 + side(c)[0]} '
                     f'yoffset={base_px - h_ - g["base"]} xadvance={w_ + GAP + sum(side(c))} page=0 chnl=15')
    if a.upper_for_lower:
        for c, px_, py_ in placed:
            if c.isupper() and c.lower() not in glyphs:
                g = glyphs[c]; h_, w_ = g['mask'].shape
                lines.append(f'char id={ord(c.lower())} x={px_} y={py_} width={w_} height={h_} xoffset={1 + side(c)[0]} '
                             f'yoffset={base_px - h_ - g["base"]} xadvance={w_ + GAP + sum(side(c))} page=0 chnl=15')
    lines.insert(0, f'char id=32 x=0 y=0 width=0 height=0 xoffset=0 yoffset=0 xadvance={SPACE} page=0 chnl=15')
    kern_lines = []
    for pair, v in kern.items():
        if pair[0] in glyphs and pair[1] in glyphs:
            firsts = {pair[0]} | ({pair[0].lower()} if a.upper_for_lower and pair[0].isupper() else set())
            seconds = {pair[1]} | ({pair[1].lower()} if a.upper_for_lower and pair[1].isupper() else set())
            kern_lines += [f'kerning first={ord(f_)} second={ord(s_)} amount={int(v)}' for f_ in sorted(firsts) for s_ in sorted(seconds)]
    atlas.save(os.path.join(a.out, f'{file}-bitmap.png'))
    with open(os.path.join(a.out, f'{file}-bitmap.fnt'), 'w') as f:
        f.write(f'info face="{a.family}" size={base_px} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 '
                f'padding=0,0,0,0 spacing={pad},{pad}\n'
                f'common lineHeight={line_h} base={base_px} scaleW={sheet_w} scaleH={sheet_h} pages=1 packed=0\n'
                f'page id=0 file="{file}-bitmap.png"\nchars count={len(lines)}\n' + '\n'.join(lines) + '\n'
                + (f'kernings count={len(kern_lines)}\n' + '\n'.join(kern_lines) + '\n' if kern_lines else ''))
    print('colours', ['#%02x%02x%02x' % c for c in colours])
    print('glyphs', len(order), ''.join(order))
    for fn in sorted(os.listdir(a.out)):
        print(fn, os.path.getsize(os.path.join(a.out, fn)))
    return glyphs, bg


if __name__ == '__main__':
    main()
