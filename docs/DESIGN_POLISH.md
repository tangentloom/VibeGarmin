# Design and polish for tiny screens

Garmin watches are not phones. Polished apps feel calm, legible at a glance, and predictable with buttons and gloves.

## Core principles

- **One screen, one job.** The main view shows the most important state immediately. Secondary actions live in a `Menu2` behind the menu behavior.
- **Button-first, touch-compatible.** Design for 5-button watches (START/UP/DOWN/BACK) and use `BehaviorDelegate` so 2-button/touch watches work automatically.
- **Glanceable hierarchy:** player/context label (small accent) → primary value/title (largest) → supporting detail → progress/state → action hints.
- **High contrast, few colors:** white primary text, light gray secondary, dark gray bar, one accent color (e.g. `0x4FC3F7` blue). Works on MIP (8-bit) and AMOLED.
- **No album art, no animations** by default: keeps memory/BLE low and renders reliably on MIP displays.
- **Battery is a feature:** poll only while visible, stop timers on hide, avoid background services unless essential.

## Layout checklist

- All coordinates derive from `dc.getWidth()`/`dc.getHeight()` (see `PORTABILITY.md`).
- Smallest color screen (218×208/218) and largest (454/466) both checked; rectangular (320×360, 448×486) checked.
- Footer hints fit inside the circle at the bottom; on 208–218 px screens use 2–3 short lines at ~75–87% height with `FONT_XTINY`.
- Long titles wrap to at most 2 lines or ellipsize with `...`; artist/player names ellipsize with `getTextWidthInPixels`.
- Error text is also wrapped/ellipsized (2 lines + recovery hint).
- Progress bar clamps elapsed/duration to [0, barW].
- Simple vector icons (pause bars, play triangle) scale with height and stay legible at 218 px.

## States to design

| State | What to show |
|---|---|
| Loading (no data yet) | "Connecting..." + short hint (keep phone nearby / check settings) |
| Live playing/paused | full screen with title/artist/time/bar/state icon |
| Idle player (no track) | "Nothing playing" + how to start |
| No players | "No players" + unhide/enable hint |
| Offline with last state | keep last data, show "Offline - retrying" in orange/gray |
| Error with no data | error title + wrapped message + checklist hint |
| Demo/unconfigured | interactive sample content + footer explaining how to configure |
| Busy/updating | "Updating..." footer instead of hints |
| Empty menu | short message explaining what to add/configure |

## Menus

- Root menu items: domain objects first (players, playlists/albums/tracks), utility last (refresh).
- Keep menus ≤ 20 items; show a useful subtitle (state, artist, provider) instead of repeating the title.
- On select: pop the menu (`WatchUi.popView(WatchUi.SLIDE_RIGHT)`) and perform the action; return to the main screen.
- Messages can use a one-item `Menu2` with a clear title.

## App Settings + demo mode (public apps)

- Put user configuration (server URL, token, preferences) in `properties.xml` + `settings.xml`; read with `Application.Properties.getValue`; refresh in `AppBase.onSettingsChanged()`.
- Provide a **demo mode** when unconfigured: realistic sample content, interactive controls where possible, and a footer that says how to configure the app. Reviewers and new users can use the app immediately.
- Never ship hardcoded secrets in public builds. Compile-time `Config.mc` fallback is fine for local sideloads only.

## Store assets polish

- **Cover/app icon:** 500×500 sRGB, solid background, simple shape, no Garmin branding, no text.
- **Hero image:** 1440×720, dark background, watch screen clearly readable, short title/subtitle/feature chips.
- **Screenshots:** 500×500 or raw watch screens, under ~150 KB each; show demo mode, live now-playing, and a compatibility/device-size grid.
- Keep screenshots in sync with the UI.
