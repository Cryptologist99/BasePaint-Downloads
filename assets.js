// BasePaint Downloads: the catalog.
// To add an asset: put its files in a folder under wallpapers/ (or another type folder)
// and add an entry below. No build step: the pages read this file directly.
//
// Fields:
//   id         unique slug, also the URL hash (index.html#1226-aurora)
//   type       one of the keys in window.ASSET_TYPES
//   name       display name for this asset
//   day        BasePaint day number (links to basepaint.xyz/canvas/<day>)
//   canvas     the canvas theme/title on BasePaint
//   artists    number of artists who painted that canvas
//   preview    1x PNG, shown scaled up with pixelated rendering
//   files      downloads: label, note, path, width, height, bytes

window.ASSET_TYPES = {
  "phone-wallpaper":   { label: "Phone wallpapers" },
  "desktop-wallpaper": { label: "Desktop wallpapers" },
  "emoji":             { label: "Emoji & stickers", href: "emoji.html", count: 144 },
  "game":              { label: "Game assets" },
  "font":              { label: "Fonts" }
};

window.ASSETS = [
  {
    id: "855-abcs-font",
    type: "font",
    name: "BasePaint ABCs",
    day: 855,
    canvas: "The ABCs of Basepaint",
    artists: 98,
    preview: "fonts/855/preview.png",
    tryFont: "fonts/855/BasePaintABCs-Color.woff2",
    tryFontMono: "fonts/855/BasePaintABCs.woff2",
    tryText: "HELLO",
    trySize: 50,
    tip: "26 illustrated capitals; typing lowercase gives the same letters. The colour font works in browsers, Word, PowerPoint, Photoshop 2025+, Affinity, Sketch and most Mac apps (not Figma yet); the one-colour version works everywhere. Pixels stay sharp at 50, 100, 150 or 200px. The bitmap font is for game engines like Godot, Phaser and L\u00d6VE.",
    files: [
      { label: "Font files", note: "Colour + one-colour, TTF and web WOFF2 (zip)", path: "fonts/855/basepaint-abcs-font.zip", width: 0, height: 0, bytes: 59221, kind: "ZIP" },
      { label: "Colour font", note: "TTF, full colour as painted", path: "fonts/855/BasePaintABCs-Color.ttf", width: 0, height: 0, bytes: 88480, kind: "TTF" },
      { label: "One-colour font", note: "TTF, letter shapes only, works everywhere", path: "fonts/855/BasePaintABCs.ttf", width: 0, height: 0, bytes: 12192, kind: "TTF" },
      { label: "Bitmap font for game engines", note: "BMFont .fnt + PNG (zip)", path: "fonts/855/basepaint-abcs-bitmap-font.zip", width: 0, height: 0, bytes: 28435, kind: "ZIP" }
    ]
  },
  {
    id: "1134-eggplant-font",
    type: "font",
    name: "BasePaint Eggplant",
    day: 1134,
    canvas: "Eggplant Comic Sans",
    artists: 61,
    preview: "fonts/1134/preview.png",
    tryFont: "fonts/1134/BasePaintEggplant-Color.woff2",
    tryFontMono: "fonts/1134/BasePaintEggplant.woff2",
    tryText: "Hello, eggplants!",
    trySize: 50,
    tip: "84 characters: A\u2013Z, a\u2013z, 0\u20139 and common punctuation. The colour font works in browsers, Word, PowerPoint, Photoshop 2025+, Affinity, Sketch and most Mac apps (not Figma yet); the one-colour version works everywhere. Pixels stay sharp at 25, 50, 75 or 100px. The bitmap font is for game engines like Godot, Phaser and L\u00d6VE.",
    files: [
      { label: "Font files", note: "Colour + one-colour, TTF and web WOFF2 (zip)", path: "fonts/1134/basepaint-eggplant-font.zip", width: 0, height: 0, bytes: 60846, kind: "ZIP" },
      { label: "Colour font", note: "TTF, full colour as painted", path: "fonts/1134/BasePaintEggplant-Color.ttf", width: 0, height: 0, bytes: 84240, kind: "TTF" },
      { label: "One-colour font", note: "TTF, letter shapes only, works everywhere", path: "fonts/1134/BasePaintEggplant.ttf", width: 0, height: 0, bytes: 21964, kind: "TTF" },
      { label: "Bitmap font for game engines", note: "BMFont .fnt + PNG (zip)", path: "fonts/1134/basepaint-eggplant-bitmap-font.zip", width: 0, height: 0, bytes: 19635, kind: "ZIP" }
    ]
  },
  {
    id: "673-tiles",
    type: "game",
    name: "Tile Sampler",
    day: 673,
    canvas: "2D Tilesets",
    artists: 114,
    preview: "tiles/673/preview.png",
    tip: "64 tiles, 32\u00d732 px. 50 repeat in every direction; 10 are edge tiles (ground surfaces, water lines) that repeat side to side; 2 are corner pieces that come with every rotation and mirror, so you can build closed shapes; 2 are one-offs. In game engines, import the tileset with a 32\u00d732 grid and nearest-neighbour filtering. In Tiled, add the .tsx as an external tileset; the zip includes an example map.",
    files: [
      { label: "Tileset for game engines", note: "Tile sheet, corner extras, Tiled .tsx files and an example map (zip)", path: "tiles/673/basepaint-673-tiled.zip", width: 256, height: 256, bytes: 72260, kind: "ZIP" },
      { label: "Seamless textures", note: "Every tile at 256px, plus rotations and mirrored blocks, for backgrounds and 3D (zip)", path: "tiles/673/basepaint-673-tiles-256px.zip", width: 256, height: 256, bytes: 122215, kind: "ZIP" },
      { label: "Separate tiles, original size", note: "Every tile at 32px, plus rotations (zip)", path: "tiles/673/basepaint-673-tiles-32px.zip", width: 32, height: 32, bytes: 63565, kind: "ZIP" },
      { label: "Tileset image 4\u00d7", note: "The whole sheet, 1024px", path: "tiles/673/basepaint-673-tileset-4x.png", width: 1024, height: 1024, bytes: 64594 }
    ]
  },
  {
    id: "963-city-pop-sunset",
    type: "desktop-wallpaper",
    name: "City Pop Sunset",
    day: 963,
    canvas: "City Pop Sunset",
    artists: 63,
    preview: "wallpapers/963-city-pop-sunset/preview.png",
    files: [
      { label: "Desktop 4K", note: "Car and skyline, fills the screen", path: "wallpapers/963-city-pop-sunset/963-city-pop-sunset-desktop-4k.png", width: 3840, height: 2160, bytes: 47956 },
      { label: "Framed 4K", note: "The whole canvas, centred on its own dark colour", path: "wallpapers/963-city-pop-sunset/963-city-pop-sunset-desktop-framed-4k.png", width: 3840, height: 2160, bytes: 51270 }
    ]
  },
  {
    id: "963-city-pop-skyline",
    type: "desktop-wallpaper",
    name: "City Pop Skyline",
    day: 963,
    canvas: "City Pop Sunset",
    artists: 63,
    preview: "wallpapers/963-city-pop-sunset/preview-skyline.png",
    files: [
      { label: "Desktop 4K", note: "Palm, sun and skyline, fills the screen", path: "wallpapers/963-city-pop-sunset/963-city-pop-sunset-desktop-skyline-4k.png", width: 3840, height: 2160, bytes: 44238 },
      { label: "Framed 4K", note: "The whole canvas, centred on its own dark colour", path: "wallpapers/963-city-pop-sunset/963-city-pop-sunset-desktop-framed-4k.png", width: 3840, height: 2160, bytes: 51270 }
    ]
  },
  {
    id: "1226-aurora",
    type: "phone-wallpaper",
    name: "Aurora Peaks",
    day: 1226,
    canvas: "BasePaint\u2019s Phone Wallpapers II",
    artists: 65,
    preview: "wallpapers/1226-aurora/preview.png",
    files: [
      { label: "Phone", note: "Fits every current phone", path: "wallpapers/1226-aurora/1226-aurora-phone.png", width: 1651, height: 3328, bytes: 72831 },
      { label: "Phone + padding", note: "Extra room top and bottom, for phones that zoom in (e.g. Pixel)", path: "wallpapers/1226-aurora/1226-aurora-phone-padded.png", width: 1651, height: 3588, bytes: 68961 }
    ]
  },
  {
    id: "1150-moon-statue",
    type: "phone-wallpaper",
    name: "Moonlit Statue",
    day: 1150,
    canvas: "BasePaint\u2019s Phone Wallpapers",
    artists: 68,
    preview: "wallpapers/1150-moon-statue/preview.png",
    files: [
      { label: "Phone", note: "Fits every current phone", path: "wallpapers/1150-moon-statue/1150-moon-statue-phone.png", width: 1664, height: 3328, bytes: 78950 },
      { label: "Phone + padding", note: "Extra room top and bottom, for phones that zoom in (e.g. Pixel)", path: "wallpapers/1150-moon-statue/1150-moon-statue-phone-padded.png", width: 1664, height: 3588, bytes: 75235 }
    ]
  },
  {
    id: "1150-icon-grid",
    type: "phone-wallpaper",
    name: "Icon Grid",
    day: 1150,
    canvas: "BasePaint\u2019s Phone Wallpapers",
    artists: 68,
    preview: "wallpapers/1150-icon-grid/preview.png",
    files: [
      { label: "Phone", note: "Fits every current phone", path: "wallpapers/1150-icon-grid/1150-icon-grid-phone.png", width: 1664, height: 3328, bytes: 46433 },
      { label: "Phone + padding", note: "Extra room top and bottom, for phones that zoom in (e.g. Pixel)", path: "wallpapers/1150-icon-grid/1150-icon-grid-phone-padded.png", width: 1664, height: 3588, bytes: 44892 }
    ]
  }
];
