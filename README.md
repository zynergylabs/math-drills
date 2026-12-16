# Math Practice (adding + times tables)

One kid-friendly app that combines the Addition Facts Trainer and Times Tables Trainer.

- `artifact-index.html`: the page published as the private Claude artifact "Math Practice".
- `pwa/`: the same app as an installable web app (manifest, home-screen icons, offline cache).
  Put this whole folder on any HTTPS static host (for example GitHub Pages or Netlify).
  Then on the iPad or iPhone: open the address in Safari, tap Share, then Add to Home Screen.
  It opens full screen with its own icon and keeps working with no internet after the first visit.
- `source/`: `src.html` is the one source file; `build.py` makes both versions and the icons;
  `smoke.js` plays a round of each skill in a headless DOM as a check.

Progress is saved in the browser on each device (keys `adddrill-v1` and `ttdrill-v1`), so it
doesn't move between devices. When you change `src.html`, run `python3 source/build.py`, and bump
`VERSION` in build.py so installed copies pick up the update.
