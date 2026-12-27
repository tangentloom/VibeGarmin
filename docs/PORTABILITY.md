# Portability: making one app work on many watches

Garmin devices vary in screen size/shape, color depth, memory, buttons/touch, and icon size. This guide is the recipe that took the reference app from one fēnix 7X to **107 color watches** with one codebase.

## 1. Choose a support tier

| Tier | Products | Notes |
|---|---|---|
| **API 3.3+ color watches (recommended default)** | **107** | 208×208 to 466×466, round + rectangular Venu; fēnix 5 Plus through fēnix 9, Forerunner 245–970, Venu/Vivoactive, epix, Enduro, MARQ, Descent, Approach, Instinct 3 AMOLED, Legacy |
| API 3.4+ color | 91 | Drops 2019-era API 3.3 group |
| API 5.0+ | ~73 | Newer/AMOLED + fenix 7/8/9, FR255+ |
| Monochrome 1-bit Instinct/Descent | 8 | Exclude by default: 1-bit contrast and ~98–128 KB memory; needs separate design |
| Pre-API-3.3 watches | — | Older fēnix 3/5, Forerunner 235/645 etc.; more layout/API constraints |
| Edge/handhelds | — | Not watch-app shaped; exclude |

Use the inventory script to inspect what your installed SDK supports:

```bash
python scripts/inventory_devices.py --min-api 3.3 --color-only
python scripts/inventory_devices.py --min-api 3.3 --color-only --markdown > docs/DEVICE_SUPPORT.md
```

On a full SDK install you should see 176 watch-app profiles, of which 107 are color and API 3.3+.

## 2. Manifest products + minSdkVersion

Every supported product must be listed explicitly:

```xml
<iq:products>
    <iq:product id="fenix7x"/>
    ...
</iq:products>
```

`scripts/sync_watch_support.py --project <dir> --min-api 3.3` rewrites the block from installed SDK profiles, sets `minSdkVersion`, and optionally sets `version`. Forks/updates should keep the same product list unless changing tier.

## 3. Launcher icons per device

Each product profile declares its required launcher icon size (30, 35, 36, 38, 40, 54, 56, 60, 61, 65, 70 px in the 3.3+ tier). The compiler fails if the icon does not match.

- Base `garmin/resources/drawables/launcher_icon.png` is 40×40 (used by 45 products).
- The other 62 products get `garmin/resources-<device>/drawables/{drawable.xml,launcher_icon.png}` with the exact size.
- `sync_watch_support.py` generates all of this automatically:
  - procedural VibeGarmin "V" badge if no base icon exists,
  - resizes a custom `--icon path.png` with Pillow (if installed),
  - removes stale override folders for products no longer in the manifest.
- Garmin brand guidelines for store icons: solid non-black background, no Garmin logos, no clip art, ~10 px padding.

## 4. Responsive layout

Design against a **280 px tall** baseline, then scale every coordinate:

```monkeyc
private function _y(height as Lang.Number, base as Lang.Number) as Lang.Number {
    return (height * base) / 280;
}
```

- **Vertical positions** = fractions of `height` (accent 30, player 38, title 54/66/78, artist 106, time 132, bar 152, icon 178, state 194, footer 211/228/245 on the 280 baseline).
- **Text widths** = fractions of `width` (title 70%, artist 69%, player 66%, error lines 77%).
- **Progress bar** x-margin = 44/280 of width; height = 6/280 of height (min 3 px).
- **Icons** (play/pause) scale from height (half-height 12/280, bar width 7/280, etc.) with minimums for tiny screens.
- **Rectangular screens** (Venu Sq 240×240 is square; Venu Sq 2 320×360 and Venu X1 448×486 are rectangular): using width fractions for text and height fractions for vertical layout works; test these profiles.

## 5. Fonts are device-scaled

Do **not** map bigger screens to bigger font constants. Garmin's built-in `FONT_*` constants already scale by device. In the reference app, using `FONT_LARGE`/`FONT_SMALL` on AMOLED produced huge overlapping text.

Safe pattern:

```monkeyc
private function _titleFont(height as Lang.Number) {
    return height >= 250 ? Graphics.FONT_MEDIUM : Graphics.FONT_SMALL;
}
private function _artistFont(height as Lang.Number) {
    return height >= 250 ? Graphics.FONT_TINY : Graphics.FONT_XTINY;
}
private function _metaFont(height as Lang.Number) {
    return Graphics.FONT_XTINY;
}
```

Measured results on simulator: 218×218, 240×240, 260×260, 280×280, 320×360, 390×390, 448×486, 454×454 all readable with no clipping.

## 6. Input portability

Use `WatchUi.BehaviorDelegate` + `WatchUi.Menu2` (see `MONKEYC.md`). Garmin maps:

| Behavior | 5-button (fēnix/FR) | 2-button/touch (Venu/Vivoactive) |
|---|---|---|
| select | START / tap | top action button / tap |
| next page | DOWN | swipe / lower button behavior |
| previous page | UP | swipe |
| menu | hold UP / menu button | hold top/menu behavior |
| back | BACK | lower/back button |

## 7. Memory

- Watch-app memory limits in the 3.3+ tier: 6 products at 128 KB, 2 at 512 KB, 71 at 768 KB, 8 at 1024 KB, 20 at 1280 KB.
- Reference app uses ~18–20 KB of app memory → comfortably fits 128 KB watches (fr245, fēnix 6, Enduro, Venu Sq).
- Keep state JSON small, avoid large bitmaps/animations, reuse dictionaries/strings, stop timers when hidden.

## 8. Testing portability

Representative compile targets (sequential, to avoid compiler flake):

```bash
python scripts/build_garmin.py --release --device fr255s   # 218x218 smallest
python scripts/build_garmin.py --release --device fr245    # 240x240, 128 KB memory
python scripts/build_garmin.py --release --device fenix6pro # 260x260
python scripts/build_garmin.py --release --device fenix7x  # 280x280 MIP baseline
python scripts/build_garmin.py --release --device venusq2  # 320x360 rectangular LCD
python scripts/build_garmin.py --release --device venu3s   # 390x390 AMOLED
python scripts/build_garmin.py --release --device fr965    # 454x454 AMOLED
python scripts/build_garmin.py --release --device venux1   # 448x486 rectangular AMOLED
python scripts/build_matrix.py --jobs 1 --release          # all 107
```

Visual checks in the simulator (with user permission) should cover at least: 218 small round, 240 square LCD, 280 baseline, 390/454 large AMOLED, one rectangular. Check footer text fits within the circle at the bottom, titles wrap/ellipsize, and memory readout is small.

## 9. Store `.iq` packaging

```bash
python scripts/build_garmin.py --export --release
```

This invokes `monkeybrains -e` and builds all manifest products into one `.iq` (107 products → 174 device builds in the reference app, ~2.9 MB). Verify `BUILD SUCCESSFUL` and the file size before uploading.
