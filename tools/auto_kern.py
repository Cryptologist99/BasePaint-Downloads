#!/usr/bin/env python3
"""Work out kerning pairs for a grid font so loose pairs close up to the font's average gap.

Usage:
  python3 tools/auto_kern.py PAGE_DATA.json HOLES.json OUT_TWEAKS.json [--focus TtZzJ]

PAGE_DATA.json is the hole-marking page's glyph data (pixels per character); HOLES.json the marks.
A pair is considered when either letter is in --focus, when the second is '.' or ',', or for the
classic overhangs (P Y L V F before lowercase, L before T Y V W). Each is pulled closer by
round(target - average gap) px, at most 6, and never to less than 2 px at its closest point.
Targets: 7.1 px between letters, 4.5 px before '.' and ','.
"""
import argparse, json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_ns = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_font.py')).read().split('def main')[0], _ns)
body_fill = _ns['body_fill']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('data'); ap.add_argument('holes'); ap.add_argument('out')
    ap.add_argument('--focus', default='TtZzJ')
    ap.add_argument('--target', type=float, default=7.1)
    ap.add_argument('--punct-target', type=float, default=4.5)
    a = ap.parse_args()
    D = {g['ch']: g for g in json.load(open(a.data))['glyphs']}
    marks = json.load(open(a.holes))
    cache = {}

    def info(ch):
        if ch not in cache:
            g = D[ch]
            m0 = np.array([c != '0' for c in g['px']]).reshape(g['h'], g['w'])
            m = m0 | body_fill(m0, marks.get(ch))
            cache[ch] = ({(g['h'] - 1 - r): (1 + int(np.nonzero(m[r])[0].min()), 1 + int(np.nonzero(m[r])[0].max()))
                          for r in range(g['h']) if m[r].any()}, g['w'] + 2)
        return cache[ch]

    def gaps(x, y):
        (pa, adv), (pb, _) = info(x), info(y)
        rows = set(pa) & set(pb)
        if not rows:
            return None
        g = [(adv + pb[r][0]) - pa[r][1] - 1 for r in rows]
        return min(g), float(np.mean(np.minimum(g, 12)))

    letters = [c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789' if c in D]
    focus = set(a.focus)
    kern = {}
    for x in letters:
        for y in letters + [c for c in '.,' if c in D]:
            punct = y in '.,'
            if not (x in focus or y in focus or punct or (x in 'PYLVF' and y.islower()) or (x == 'L' and y in 'TYVW')):
                continue
            r = gaps(x, y)
            if not r:
                continue
            mn, avg = r
            k = int(round((a.punct_target if punct else a.target) - avg))
            k = min(max(k, -(mn - 2), -6), 0)
            if k <= -1:
                kern[x + y] = k
    out = json.load(open(a.out)) if os.path.exists(a.out) else {}
    out['kern'] = kern
    json.dump(out, open(a.out, 'w'), indent=1, sort_keys=True)
    print(len(kern), 'kerning pairs')
    return kern


if __name__ == '__main__':
    main()
