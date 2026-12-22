# BasePaint Downloads

Free wallpapers, emoji and game assets cut from [BasePaint](https://basepaint.xyz) community canvases. All art is CC0.

It's a static site with no build step. Open `index.html` locally, or serve the folder with any static host (it's set up for GitHub Pages).

## Pages

- `index.html`: phone wallpapers (and, later, other asset types)
- `emoji.html`: searchable emoji with copy, single, pack and download-all options
- `about.html`: license and format notes

## Adding wallpapers

1. Put the files in `wallpapers/<slug>/`: a 1x `preview.png`, plus the downloads (for example `<slug>-phone.png` and `<slug>-phone-padded.png`). The first file listed is the one the card's Download button gives.
2. Add an entry to `window.ASSETS` in `assets.js`.

Scale pixel art by whole numbers with nearest-neighbour (in Aseprite, Sprite Size with an exact pixel height) and save it as PNG.

## Adding emoji

1. Slice a canvas: `python tools/slice_emoji.py BasePaint_Day_NNNN.png` (needs `pip install pillow numpy`).
2. Copy the `1x/` output to `emoji/NNNN/`, renaming `emoji_001.png` to `001.png` and so on.
3. In `emoji.js`, add the canvas to `EMOJI_SOURCES` (title, number of artists, and `size`, the pixel size of its 1x files), then one row per emoji to `EMOJI`, for example `{day:1078,n:13,name:"pepe_cap",packs:["Pepe","Faces"]}`. An emoji can be in as many packs as you like.

The emoji page builds every size (128, 100, 512, 1x) and every zip in the visitor's browser from the 1x files, so nothing else needs to be generated.

## License

The art was painted by the BasePaint community and is released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The site code is also CC0.
