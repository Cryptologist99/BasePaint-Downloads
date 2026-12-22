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
//   palette    colours used (hex), shown as swatches
//   files      downloads: label, note, path, width, height, bytes

window.ASSET_TYPES = {
  "phone-wallpaper":   { label: "Phone wallpapers" },
  "desktop-wallpaper": { label: "Desktop wallpapers" },
  "emoji":             { label: "Emoji & stickers", href: "emoji.html", count: 144 },
  "avatar":            { label: "Avatars" },
  "game":              { label: "Game assets" },
  "font":              { label: "Fonts" },
  "print":             { label: "Posters & print" }
};

window.ASSETS = [
  {
    id: "1226-aurora",
    type: "phone-wallpaper",
    name: "Aurora Peaks",
    day: 1226,
    canvas: "BasePaint\u2019s Phone Wallpapers II",
    artists: 65,
    preview: "wallpapers/1226-aurora/preview.png",
    palette: ["#16171A","#4A2824","#1D3D2F","#213B63","#3C4152","#7D4431","#2D6B3C","#32689C","#697387","#B87348","#57A644","#53A6C9","#A4B1C2","#A4D955","#9BE3E8","#FCF7D9"],
    files: [
      { label: "Phone", note: "Fits every current phone", path: "wallpapers/1226-aurora/1226-aurora-phone.png", width: 1651, height: 3328, bytes: 72831 },
      { label: "Phone + padding", note: "Extra room top and bottom, for phones that zoom in (e.g. Pixel)", path: "wallpapers/1226-aurora/1226-aurora-phone-padded.png", width: 1651, height: 3588, bytes: 68961 },
      { label: "Small", note: "Lighter file, 1080p phones", path: "wallpapers/1226-aurora/1226-aurora-small.png", width: 1270, height: 2560, bytes: 56736 }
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
    palette: ["#2A1B44","#5D3591","#8A59BC","#C86EB7","#6AA8E0","#F38DBC","#8ED870","#89D8F0","#FFBED5","#FFE86F","#FFF7D9"],
    files: [
      { label: "Phone", note: "Fits every current phone", path: "wallpapers/1150-moon-statue/1150-moon-statue-phone.png", width: 1664, height: 3328, bytes: 78950 },
      { label: "Phone + padding", note: "Extra room top and bottom, for phones that zoom in (e.g. Pixel)", path: "wallpapers/1150-moon-statue/1150-moon-statue-phone-padded.png", width: 1664, height: 3588, bytes: 75235 },
      { label: "Small", note: "Lighter file, 1080p phones", path: "wallpapers/1150-moon-statue/1150-moon-statue-small.png", width: 1280, height: 2560, bytes: 62418 }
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
    palette: ["#2A1B44","#5D3591","#8A59BC","#6AA8E0","#F38DBC","#8ED870","#89D8F0","#FFE86F"],
    files: [
      { label: "Phone", note: "Fits every current phone", path: "wallpapers/1150-icon-grid/1150-icon-grid-phone.png", width: 1664, height: 3328, bytes: 46433 },
      { label: "Phone + padding", note: "Extra room top and bottom, for phones that zoom in (e.g. Pixel)", path: "wallpapers/1150-icon-grid/1150-icon-grid-phone-padded.png", width: 1664, height: 3588, bytes: 44892 },
      { label: "Small", note: "Lighter file, 1080p phones", path: "wallpapers/1150-icon-grid/1150-icon-grid-small.png", width: 1280, height: 2560, bytes: 32549 }
    ]
  }
];
