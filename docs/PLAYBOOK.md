# The VibeGarmin Playbook

How to go from an idea to a polished, portable Garmin watch app that you can share or publish. Written for agentic coding: every phase has concrete commands and a checklist an agent can execute.

## Phase 0 — Decide what the app is

Answer these before writing code:

- **One glanceable job.** What does the user see in 2 seconds, and what are the 3–4 actions? (e.g. now-playing + play/pause/next/prev; timer + start/stop; weather + refresh).
- **Personal or public?** Personal sideloads can hardcode a URL/token in a gitignored `Config.mc`. Public apps must use **Garmin App Settings** and a **demo/empty state**.
- **Needs a backend?** If the watch must reach a service that needs credentials, private networking, or heavy API calls, use a small self-hosted **bridge** (see `BACKEND_BRIDGE.md`). The watch only talks to the bridge over HTTPS with a bearer token.
- **Support tier.** Default: **API 3.3+ color watches = 107 products** (excludes 1-bit monochrome Instinct/Descent and pre-2019 watches). Smaller tiers are easier to layout-test; broader tiers reach more friends.
- **Store or sideload?** Store needs: App Settings, demo mode, privacy policy, store assets, unique app ID, versioning, and review.

## Phase 1 — Environment

1. Install the Garmin Connect IQ SDK (9.3.1 verified) with device profiles, Java 11+ (Temurin 17), Python 3.10+, OpenSSL, and optionally VS Code + Garmin Monkey C extension. See `ENVIRONMENT.md`.
2. Create a local signing key under `garmin/keys/` (gitignored). Back it up securely; never commit it.
3. Verify device profiles:

   ```bash
   python scripts/inventory_devices.py --min-api 3.3 --color-only
   ```

## Phase 2 — Scaffold

```bash
cp -r templates/watch-app my-app
cd my-app
git init -b main
```

- Change the 32-hex **app ID** in `garmin/manifest.xml` (unique per app; keep it stable for updates; forks publishing separately need their own).
- Change the app name in `garmin/resources/strings/strings.xml` (used for the launcher label and build output filename).
- Create the signing key (see `ENVIRONMENT.md`).
- Build:

  ```bash
  python scripts/build_garmin.py --release --device fenix7x
  ```

## Phase 3 — Build the watch app

Structure:

- `AppBase` (`getInitialView`, `onStop`, `onSettingsChanged`)
- One primary `WatchUi.View` (`onUpdate(dc)` draws everything; `onShow`/`onHide` manage timers)
- `BehaviorDelegate` (`onSelect`, `onNextPage`, `onPreviousPage`, `onMenu`, `onBack`)
- `WatchUi.Menu2` menus for players/lists/settings
- Optional `BridgeClient` for HTTPS; `MusicController`-style controller for state/timers/demo mode

Rules that prevent rework:

- Draw using fractions of `dc.getWidth()`/`dc.getHeight()` (see `PORTABILITY.md`).
- Keep font constants small (`FONT_MEDIUM`, `FONT_TINY`, `FONT_XTINY`); step down on screens < 250 px tall. Built-in fonts are device-scaled.
- Avoid `String.split` on older firmware; use a `substring` loop for word wrapping.
- Poll only while visible (e.g. 15 s timer started in `onShow`, stopped in `onHide`); one request in flight.
- Keep the state document tiny; no album art or large JSON.
- Provide offline/error states that keep the last good state and show a retry hint.

## Phase 4 — Make it portable

```bash
python scripts/sync_watch_support.py --project . --min-api 3.3 --version 0.1.0
```

This updates `minSdkVersion`, rewrites the 107-product list in `manifest.xml`, creates the 40×40 base launcher icon if missing, and generates per-device icon overrides (`garmin/resources-<device>`) for the 62 products whose icon size differs (30–70 px).

Compile-check representative profiles, then the full matrix:

```bash
python scripts/build_garmin.py --release --device fenix7x   # 280x280 baseline
python scripts/build_garmin.py --release --device fr245     # 240x240, 128 KB memory
python scripts/build_garmin.py --release --device fr255s    # 218x218 smallest color
python scripts/build_garmin.py --release --device venux1    # 448x486 rectangular
python scripts/build_garmin.py --release --device fr965     # 454x454 AMOLED
python scripts/build_matrix.py --jobs 1 --release           # all 107, sequential
```

- If the Monkey C compiler reports a "critical error" while building several devices in parallel, rerun sequentially; `build_matrix.py` retries failures once.
- Watch app memory: keep under ~20 KB app memory so 128 KB watches (fr245, fēnix 6, Enduro, Venu Sq) fit comfortably.
- Optional visual check in the Connect IQ simulator on representative sizes (ask the user before taking over the desktop; see `TESTING_DEPLOY.md`).

## Phase 5 — Backend/bridge (only if needed)

Follow `BACKEND_BRIDGE.md`:

- Small FastAPI (or similar) bridge with a compact state endpoint and command endpoints using query parameters.
- Bearer token auth on `/api/v1/*`; `/healthz` public with no secrets.
- Publicly reachable HTTPS endpoint with a trusted certificate (Tailscale Funnel or reverse proxy). LAN/tailnet-only URLs often time out from physical watches.
- Garmin App Settings for bridge URL/token; demo mode when unconfigured.
- Unit/contract tests + stub bridge for local simulator work.

## Phase 6 — Polish

Use `DESIGN_POLISH.md`:

- Check smallest (218×218) and largest (454/466) layouts; rectangular screens; no clipped footer or overlapping lines.
- Long titles wrap to two lines or ellipsize; long artist/player names ellipsize.
- Playing/paused/stopped/offline/busy/empty states all have clear visuals.
- Menus are limited (~20 items), show a useful subtitle (artist/album/provider), and pop back to the main screen on select.
- Settings are editable in Garmin Connect/Connect IQ Store and apply immediately (`onSettingsChanged`).
- Demo mode is interactive and explains how to configure the bridge.
- No secrets in the app for public builds.

## Phase 7 — Verify

Run and record:

- [ ] `python -m pytest bridge/tests -q` (if backend exists)
- [ ] Representative profile builds
- [ ] Full `scripts/build_matrix.py --jobs 1 --release` (107/107)
- [ ] Simulator visual checks on 218/240/260/280/390/454/rectangular (with permission) or reasoned layout checks
- [ ] Live bridge endpoints (health/state/library/command) with real data, no tokens printed
- [ ] Physical watch sideload via USB/MTP (unplug USB before launching; Windows may show 0-byte MTP sizes)
- [ ] App Settings change applies while running; clearing settings returns to demo mode
- [ ] Secret audit clean

## Phase 8 — Open-source release

Use `SECRETS_AND_OPEN_SOURCE.md`:

- `.gitignore` covers keys, `Config.mc`, `.env`, `garmin/bin/`, caches.
- Sanitize docs/scripts of hostnames, emails, LAN IPs, personal paths, tokens.
- Prefer a **fresh single-commit public repo** if private history contains any private details (keep the private repo private for deployment).
- MIT license, strong README with hero image/screenshots, architecture/runbook/privacy docs, generic examples, store assets.
- Mirror the repo on your server if you have one.
- `python scripts/audit_public_repo.py <repo> --history`

## Phase 9 — Connect IQ Store

Use `PUBLISHING.md` + `STORE_RUNBOOK.md`:

- Build `.iq`: `python scripts/build_garmin.py --export --release` (all products, signed).
- Assets: 500×500 sRGB cover icon (solid background, no Garmin branding), 1440×720 hero, screenshots (<~150 KB each).
- Developer account (free apps no merchant onboarding; paid apps need merchant onboarding ~US$100/yr + revenue share per Garmin terms).
- Host `docs/PRIVACY.md`; listing description + review notes explaining demo mode and user-hosted backend.
- Optional beta app with alternate UUID app ID + Beta App checkbox, then production ID.
- Tag release in git (`v0.1.0`), push to both remotes; record store URL in your notes.

## Phase 10 — Maintain

- Bump `version` in `manifest.xml` for every update; keep app ID and signing key.
- Re-export `.iq`, run matrix/tests, update screenshots if UI changed.
- Rotate tokens/keys when needed; keep signing key backed up.
- Add new device profiles to the manifest via `sync_watch_support.py` after SDK updates.

## Agent operating loop

1. Plan in 1–3 lines (goal, first step, verification).
2. Use the scripts for deterministic work (manifest sync, icon generation, compile matrix, audit).
3. After every build/test, report the actual numbers (products passed, sizes, test count).
4. Ask the user for decisions (support tier, app ID, publishing, desktop/simulator permission, license) with concrete options.
5. Never claim portability/store readiness without a passing build/test.
