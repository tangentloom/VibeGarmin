# Case study: Garmin Music Assistant Remote

The reference app that VibeGarmin was extracted from: [tangentloom/garmin-music-assistant](https://github.com/tangentloom/garmin-music-assistant) (MIT). It turns a Garmin watch into a remote for Music Assistant (Plex, YouTube Music, phone/speaker players).

## What was built

- **Watch app (Monkey C, Connect IQ):** Now Playing screen (player, title up to 2 lines, artist, elapsed/total, progress bar, state icon, hints), START play/pause, DOWN next, UP previous, hold-UP menu with players, Playlists, Albums, Tracks, Refresh; Back exits; 15 s visible-only polling; offline state retention.
- **Bridge (FastAPI + official `music-assistant-client`):** token-protected `/api/v1/state`, `/command`, `/select_player`, `/playlists`, `/library`, `/search`, `/play`; compact state document; reconnect loop; 27 tests.
- **Deployment:** Music Assistant 2.11.2 (host network, port 8095, stream 8096), bridge loopback `:8787`, public Tailscale Funnel for the watch path, optional YouTube Music PO-token container (`ytmusic-pot`).
- **Public repo:** sanitized MIT single-commit repo with README hero/screenshots, architecture, runbook, compatibility, privacy, publishing guide + store runbook, store assets, generic scripts.

## Timeline of the build

1. **Initial watch app for fēnix 7X (280×280 MIP):** fixed coordinates, built-in fonts, `BehaviorDelegate`, `Menu2`; discovered `String.split` missing at runtime on 7X 5.2 (replaced with `substring` loop); compiled and sideloaded over USB/MTP.
2. **Network reality check:** LAN and tailnet-only URLs loaded in the phone browser but the physical watch timed out (`-300`) with no server request. Garmin's proxy needs a publicly reachable HTTPS endpoint with a trusted cert → Tailscale Funnel on port 10000 exposed only the token-protected bridge. Physical watch then polled `/api/v1/state` 200 and `next`/`previous` 200.
3. **Music Assistant integration:** deployed MA 2.11.2, admin + long-lived token, Plex source, Sendspin phone player un-hidden, YouTube Music (Premium cookie + PO token) configured and verified through bridge search.
4. **Compatibility refactor to 107 color watches (API 3.3+):**
   - audited 176 watch-app device profiles; chose API 3.3+ color tier (107 products), excluding 8 one-bit monochrome models and pre-2019 watches;
   - rewrote `NowPlayingView` to scale all positions from `dc.getWidth()`/`dc.getHeight()` as fractions of a 280 px baseline;
   - discovered Garmin built-in font constants are **device-scaled**: larger constants (`FONT_LARGE`/`FONT_SMALL`) on AMOLED overlapped badly; fixed with small constants and step-down below 250 px height;
   - generated launcher icons per product (30–70 px; 62 `resources-<device>` overrides);
   - added `build_matrix.py` and `--export` (`.iq`); compile matrix 107/107 passed (one transient compiler crash on `descentmk2` passed on retry);
   - simulator-verified layouts at 218, 240 round, 240 square LCD, 260, 280, 320×360, 390, 448×486, 454 px; memory ~18–20 KB (fits 128 KB watches).
5. **Store readiness:** added Garmin App Settings (`properties.xml`/`settings.xml`) for bridge URL/token overriding compile-time `Config.mc`, `onSettingsChanged()`, and interactive **demo mode** (3 sample tracks/playlists; local controls; setup footer). Simulator verified demo mode (18.3 KB) and configured mode (19.9 KB, live bridge state).
6. **Public release:** renamed private repo to `garmin-music-assistant-private`; created sanitized public repo with fresh single commit, MIT license, generic scripts/docs, hero image and store screenshots, `docs/COMPATIBILITY.md` (107 products), `docs/PUBLISHING.md` + `docs/STORE_RUNBOOK.md`, `docs/PRIVACY.md`, `store-assets/`; mirrored on server; secret audit clean.
7. **Quick picks follow-up:** added `/api/v1/library?kind=tracks|albums|playlists`, watch Albums/Tracks menus, demo albums/tracks; bridge redeployed and live-tested against real Music Assistant (returned real albums/tracks/library playlists); 27 tests; `.iq` rebuilt 174/174 device builds, ~2.94 MB.
8. **Key backup + secret review:** signing key backed up root-only on server with checksums; public tree/history audit clean.

## Lessons learned (now encoded in VibeGarmin)

- **Public HTTPS is non-negotiable for physical watches.** LAN/tailnet-only endpoints can work in a browser yet fail from the watch proxy.
- **Garmin fonts are device-scaled.** Do not scale up font constants on big screens; scale positions only.
- **Avoid `String.split`** on older firmware; write a substring splitter.
- **Icons are per-device.** Generate overrides from device profiles instead of hand-making them.
- **Compiler crashes under parallel builds** are transient; retry sequentially.
- **Keep watch memory small** (~20 KB) to fit 128 KB watches.
- **Demo mode + App Settings** are what make a user-hosted-backend app store-viable.
- **Public release should use fresh history** when private history contains hostnames/emails/LAN details.
- **Provider filter quirks:** library items can report provider `library`; querying without a provider filter returns them.
- **Sanitize and audit before publishing:** a single clean commit + audit script is safer than rewriting private deployment repos.

## Numbers

| Metric | Result |
|---|---|
| Supported products | 107 color watches (API 3.3+) |
| Manifest products → `.iq` device builds | 107 → 174 |
| Compile matrix | 107/107 pass (one transient crash retried) |
| Bridge tests | 27 passed |
| Store `.iq` | ~2.94 MB, `BUILD SUCCESSFUL` |
| App memory | ~18–20 KB (128 KB watches fit) |
| Simulator sizes checked | 218, 240 round/square, 260, 280, 320×360, 390, 448×486, 454 |
| Physical hardware tested | fēnix 7X Solar Sapphire |
