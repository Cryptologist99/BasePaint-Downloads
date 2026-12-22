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
