#!/usr/bin/env python3
"""
slice_emoji.py - cut a BasePaint emoji canvas into individual emoji.

What it does
  1. Loads the canvas (the x10 BasePaint download or a 1x file) and reduces it to 1x.
  2. Removes the background by flood fill from the edges, so background-coloured
     pixels INSIDE an emoji (eyes, mouths, outlines) are kept.
  3. Finds each emoji: rows are split on empty lines, emoji on empty columns.
     Gaps of 1 px inside a row are treated as part of the same emoji.
  4. Centres each emoji on a square transparent canvas with a thin 1 px outline
     (in the background colour by default) so it reads on light chat themes.
  5. Exports 1x, Discord/Slack 128, Telegram emoji 100 and Telegram sticker 512
     PNGs, a numbered contact sheet, a names.csv to fill in, and a zip per size.

Usage
  pip install pillow numpy
  python slice_emoji.py 1078.png
  python slice_emoji.py 1078.png --out emoji-1078 --no-outline
  python slice_emoji.py 1078.png --names emoji-1078/names.csv   (after filling in names)

Options
  --out DIR        output folder (default: <input name>-emoji)
  --bg HEX         background colour, e.g. 171820 (default: most common colour)
  --outline HEX    outline colour (default: the background colour)
  --no-outline     skip the outline
  --thick-outline  fill the diagonal corners of the outline too (default is thin)
  --names CSV      names.csv with the "name" column filled in: files are named by it
  --merge-gap N    join pieces separated by up to N empty columns (default 1)
  --by-pack        with --names: also one zip per pack, e.g. discord-slack-128-frogs.zip
                   (rows with keep = "no" in names.csv are left out)
"""
import argparse, csv, math, os, re, sys, zipfile
from collections import deque
from functools import reduce

import numpy as np
from PIL import Image, ImageDraw, ImageFont

TARGETS = [  # folder name, canvas size
    ("1x", None),
    ("discord-slack-128", 128),
    ("telegram-emoji-100", 100),
    ("telegram-sticker-512", 512),
]


def to_1x(img):
    """Reduce an integer-upscaled pixel-art image to 1x by finding its block size."""
    a = np.asarray(img.convert("RGBA"))
    h, w = a.shape[:2]
    cols = np.where(np.any(a[:, 1:] != a[:, :-1], axis=(0, 2)))[0] + 1
    rows = np.where(np.any(a[1:] != a[:-1], axis=(1, 2)))[0] + 1
    s = reduce(math.gcd, list(cols) + list(rows) + [w, h])
    if s <= 1:
        return a, 1
    return a[s // 2::s, s // 2::s], s


def hex_to_rgb(h):
    h = h.strip().lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def outside_mask(rgb, bg):
    """True for background pixels reachable from the image edge."""
    h, w = rgb.shape[:2]
    isbg = np.all(rgb == np.array(bg, dtype=rgb.dtype), axis=2)
    out = np.zeros((h, w), bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if isbg[y, x] and not out[y, x]:
                out[y, x] = True; q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if isbg[y, x] and not out[y, x]:
                out[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and isbg[ny, nx] and not out[ny, nx]:
                out[ny, nx] = True; q.append((ny, nx))
    return out


def runs(flags):
    """[start, end] index pairs of consecutive True values."""
    res, start = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            res.append([start, i - 1]); start = None
    return res


def find_emoji(fg, merge_gap):
    items = []
    for top, bottom in runs(fg.any(axis=1)):
        band = fg[top:bottom + 1]
        pieces = []
        for p in runs(band.any(axis=0)):
            if pieces and p[0] - pieces[-1][1] - 1 <= merge_gap:
                pieces[-1][1] = p[1]
            else:
                pieces.append(p)
        for x0, x1 in pieces:
            ys = np.where(band[:, x0:x1 + 1].any(axis=1))[0]
            items.append((x0, top + ys[0], x1 - x0 + 1, ys[-1] - ys[0] + 1))
    return items  # (x, y, w, h), in reading order


def render(rgba, fg, item, cell, outline, thin=True):
    x, y, w, h = item
    ox, oy = (cell - w) // 2, (cell - h) // 2
    out = np.zeros((cell, cell, 4), np.uint8)
    m = np.zeros((cell, cell), bool)
    m[oy:oy + h, ox:ox + w] = fg[y:y + h, x:x + w]
    out[m] = rgba[y:y + h, x:x + w][fg[y:y + h, x:x + w]]
    out[m, 3] = 255
    if outline is not None:
        grown = m.copy()
        p = np.pad(m, 1)
        steps = ((-1, 0), (1, 0), (0, -1), (0, 1)) if thin else \
                [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
        for dy, dx in steps:  # thin: no diagonal corner pixels
            grown |= p[1 + dy:1 + dy + cell, 1 + dx:1 + dx + cell]
        ring = grown & ~m
        out[ring, :3] = outline
        out[ring, 3] = 255
        # Close single-pixel pinholes: a lone background pixel boxed in by the art
        # was removed with the background but is really part of the drawing.
        t = out[:, :, 3] == 0
        p = np.pad(t, 1, constant_values=True)
        lone = t & ~p[:-2, 1:-1] & ~p[2:, 1:-1] & ~p[1:-1, :-2] & ~p[1:-1, 2:]
        out[lone, :3] = outline
        out[lone, 3] = 255
    return Image.fromarray(out, "RGBA")


def fit(img, size):
    """Integer-upscale to the largest multiple that fits, centred on size x size."""
    s = max(1, size // img.width)
    big = img.resize((img.width * s, img.height * s), Image.NEAREST)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    off = (size - big.width) // 2
    canvas.paste(big, (off, off))
    return canvas, s


def contact_sheet(tiles, path, nums=None, scale=4, per_row=12):
    cell = tiles[0].width * scale
    pad, label = 6, 14
    n_rows = math.ceil(len(tiles) / per_row)
    half_w = per_row * (cell + pad) + pad
    sheet = Image.new("RGB", (half_w * 2, n_rows * (cell + pad + label) + pad), "white")
    d = ImageDraw.Draw(sheet)
    d.rectangle([half_w, 0, half_w * 2, sheet.height], fill=(49, 51, 56))  # Discord dark
    font = ImageFont.load_default()
    for i, t in enumerate(tiles):
        big = t.resize((cell, cell), Image.NEAREST)
        cx = (i % per_row) * (cell + pad) + pad
        cy = (i // per_row) * (cell + pad + label) + pad
        for base, ink in ((0, (90, 90, 90)), (half_w, (200, 200, 200))):
            sheet.paste(big, (base + cx, cy), big)
            d.text((base + cx, cy + cell + 1), f"{(nums[i] if nums else i + 1):03d}", fill=ink, font=font)
    sheet.save(path)


def clean_name(s):
    s = re.sub(r"[^a-z0-9_]+", "_", s.strip().lower()).strip("_")
    return s if len(s) >= 2 else ""


def main():
    ap = argparse.ArgumentParser(description="Slice a BasePaint emoji canvas into emoji.")
    ap.add_argument("image")
    ap.add_argument("--out")
    ap.add_argument("--bg")
    ap.add_argument("--outline")
    ap.add_argument("--no-outline", action="store_true")
    ap.add_argument("--thick-outline", action="store_true", help="outline with diagonal corners too")
    ap.add_argument("--names")
    ap.add_argument("--merge-gap", type=int, default=1)
    ap.add_argument("--by-pack", action="store_true", help="also make one zip per pack (needs --names with a pack column)")
    args = ap.parse_args()

    rgba, scale = to_1x(Image.open(args.image))
    rgb = rgba[:, :, :3]
    print(f"Canvas {rgb.shape[1]}x{rgb.shape[0]} at 1x (input was x{scale})")

    if args.bg:
        bg = hex_to_rgb(args.bg)
    else:
        cols, counts = np.unique(rgb.reshape(-1, 3), axis=0, return_counts=True)
        bg = tuple(int(v) for v in cols[counts.argmax()])
    print("Background #%02X%02X%02X" % bg)
    outline = None if args.no_outline else hex_to_rgb(args.outline) if args.outline else bg

    fg = ~outside_mask(rgb, bg)
    items = find_emoji(fg, args.merge_gap)
    if not items:
        sys.exit("No emoji found - check the background colour with --bg.")
    biggest = max(max(w, h) for _, _, w, h in items)
    cell = biggest + (2 if outline is not None else 0)
    print(f"Found {len(items)} emoji, largest {biggest} px, cell {cell}x{cell}")
    typical = float(np.median([max(w, h) for _, _, w, h in items]))
    for i, (x, y, w, h) in enumerate(items, 1):
        if max(w, h) > 1.5 * typical:
            print(f"  check #{i:03d} at x={x} y={y}: {w}x{h} looks like two emoji joined")
        elif max(w, h) < 0.5 * typical:
            print(f"  check #{i:03d} at x={x} y={y}: {w}x{h} looks like a piece of an emoji")

    names, skip, packs = {}, set(), {}
    if args.names:
        with open(args.names, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                num = int(row["number"])
                n = clean_name(row.get("name", ""))
                if n:
                    names[num] = n
                if (row.get("keep") or "").strip().lower() == "no":
                    skip.add(num)
                if (row.get("pack") or "").strip():   # one or more packs, separated by |
                    packs[num] = [p.strip() for p in row["pack"].split("|") if p.strip()]
        print(f"Using {len(names)} names from {args.names}, skipping {len(skip)}")

    keep_idx = [i for i in range(1, len(items) + 1) if i not in skip]

    out = args.out or os.path.splitext(os.path.basename(args.image))[0] + "-emoji"
    os.makedirs(out, exist_ok=True)
    tiles, used, filenames, nums = [], set(), [], []
    for i in keep_idx:
        item = items[i - 1]
        nums.append(i)
        tile = render(rgba, fg, item, cell, outline, thin=not args.thick_outline)
        tiles.append(tile)
        base = names.get(i, f"emoji_{i:03d}")
        name, k = base, 2
        while name in used:
            name = f"{base}_{k}"; k += 1
        used.add(name); filenames.append(name)

    for folder, size in TARGETS:
        d = os.path.join(out, folder)
        os.makedirs(d, exist_ok=True)
        for old in os.listdir(d):  # clear files from an earlier run
            if old.endswith(".png"):
                os.remove(os.path.join(d, old))
        s = 1
        for tile, name in zip(tiles, filenames):
            img = tile if size is None else fit(tile, size)[0]
            if size:
                s = size // tile.width
            img.save(os.path.join(d, name + ".png"))
        with zipfile.ZipFile(os.path.join(out, folder + ".zip"), "w", zipfile.ZIP_DEFLATED) as z:
            for name in filenames:
                z.write(os.path.join(d, name + ".png"), name + ".png")
        if args.by_pack and packs:
            for pack in sorted({p for n in nums for p in packs.get(n, ["Other"])}):
                slug = re.sub(r"[^a-z0-9]+", "-", pack.lower()).strip("-")
                members = [f for f, n in zip(filenames, nums) if pack in packs.get(n, ["Other"])]
                with zipfile.ZipFile(os.path.join(out, f"{folder}-{slug}.zip"), "w", zipfile.ZIP_DEFLATED) as z:
                    for name in members:
                        z.write(os.path.join(d, name + ".png"), name + ".png")
        print(f"  {folder}: {len(tiles)} files" + (f" (x{s}, padded to {size})" if size else ""))

    contact_sheet(tiles, os.path.join(out, "contact-sheet.png"), nums)
    csv_path = os.path.join(out, "names.csv")
    if not args.names:
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["number", "file", "x", "y", "name"])
            for i, ((x, y, _, _), n) in enumerate(zip(items, filenames), 1):
                w.writerow([i, n + ".png", x, y, ""])
    print(f"Done: {out}/  (contact-sheet.png shows the numbers; names.csv is for names)")


if __name__ == "__main__":
    main()
