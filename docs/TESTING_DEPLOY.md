# Testing, verification and deployment

Every claim should come from a command result. This is the verification stack used for the reference app and starter template.

## 1. Build one watch

```bash
python scripts/build_garmin.py --release --device fenix7x
# -> garmin/bin/<app-slug>-fenix7x-release.prg
```

- Uses the active SDK from `current-sdk.cfg`, finds JDK 11+ explicitly, signs with `garmin/keys/developer_key.der`.
- If `examples/Config.example.mc` exists and `garmin/source/Config.mc` is missing, it creates `Config.mc` (empty defaults for App Settings/demo mode).
- Add `--warn` to see compiler warnings; `--tag sim` for non-release simulator builds.

## 2. Compile matrix (all products)

```bash
python scripts/build_matrix.py --jobs 1 --release
```

- Compiles every `<iq:product>` in `garmin/manifest.xml`.
- **Compiler flake:** Monkey C occasionally reports "A critical error has occurred" when builds run in parallel. `build_matrix.py` retries failed devices once sequentially; `--jobs 1` is slow (~15–20 min for 107 products) but reliable. `--jobs 2` is faster but may hit the flake.
- Record the final count (e.g. `107/107 passed`) and binary sizes.

## 3. Store `.iq` export

```bash
python scripts/build_garmin.py --export --release
# -> garmin/bin/<app-slug>.iq
```

- Invokes `monkeybrains -e` and builds all manifest products into one `.iq`.
- Reference app: 107 manifest products → **174/174 device builds**, ~2.9 MB.
- Check for `BUILD SUCCESSFUL` and the output file size.

## 4. Backend tests (if a bridge exists)

```bash
python -m pytest bridge/tests -q --disable-warnings
```

Reference app: 27 tests (API contract with fake gateway + service formatting/selection/library tests). Add tests for every new endpoint/selection rule.

## 5. Stub bridge (local simulator/UI work)

`scripts/stub_bridge.py` in the reference app is a tiny FastAPI fake with token `sim-token` on port 8787. It is plain HTTP for local simulator use only; real watches require HTTPS. Run it headless and point a simulator build at it via `generate_garmin_config.py --url http://127.0.0.1:8787 --token sim-token`.

## 6. Simulator visual checks (GUI — ask first)

The Connect IQ simulator is a desktop app. Per the desktop gate, **ask the user before launching/focusing it or capturing screenshots**.

- Start simulator: SDK `bin/connectiq.bat` (not `sdkmanager.exe`).
- Load app: `monkeydo.bat <app.prg> <device_id>` (or VS Code Run).
- Check representative devices:
  - 218×218 (fr255s)
  - 240×240 round + 240×240 square LCD (fr245 / venusq)
  - 260×260 (fenix6pro)
  - 280×280 baseline (fenix7x)
  - 320×360 rectangular (venusq2)
  - 390×390 (venu3s)
  - 448×486 rectangular (venux1)
  - 454×454 (fr965)
- Look for: clipped footer text, overlapping lines, memory readout (keep < ~20 KB), demo mode, configured mode, error/offline state.
- Close the simulator and restore any desktop automation policy to dry-run afterwards.

## 7. Live bridge checks (headless)

- Health: `curl -s https://<bridge>/healthz` → `ma_connected`/`connected` true.
- Authenticated endpoints: read the token from the server `.env` in a script; never print it. Test state, commands, library/playlists, and invalid-token 401.
- Deploy updates with a small tar/scp/ssh script or Docker compose; verify health + logs after restart.

## 8. Physical watch install (USB/MTP)

1. Connect the watch by USB. It appears as an MTP device (no drive letter); normal watch controls are suspended while plugged in.
2. Copy the `.prg` into `Internal Storage/GARMIN/Apps` (folder may show as `Apps`; create if absent).
3. Unplug USB, wait for the watch to return to normal mode, launch the app from the watch app list (START).
4. Keep the paired phone nearby with Garmin Connect online.
5. Windows may report MTP file sizes as 0 bytes; verify by launching the app and checking bridge logs/health.
6. To update: overwrite the same `.prg` (same app ID/filename), unplug, relaunch.

## 9. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| Watch: "Can't reach bridge" `-300` | Endpoint is not publicly reachable HTTPS with a trusted cert, or proxy/Funnel down. Test `/healthz` from mobile data. |
| `-104` | Phone Bluetooth/Garmin Connect offline or out of range. |
| `-1001` | Plain HTTP used on a real watch; use HTTPS. |
| `401` | Bridge token mismatch between app settings/Config and bridge `.env`. |
| `503` / backend unavailable | Bridge cannot connect to service or token invalid; check bridge logs. |
| No players / empty lists | Service has no visible items (e.g. hidden Sendspin player) or library not synced. |
| Playlists empty but albums/tracks work | Provider filter mismatch (e.g. items report provider `library`); query without filter or use library endpoint. |
| Compiler critical error | Transient under parallel builds; rerun sequentially. |
| Icon size error | Run `scripts/sync_watch_support.py` to regenerate per-device icons. |
| Watch not interactive on USB | MTP mode suspends controls; unplug to use. |
| App shows demo mode after install | No bridge URL/token configured in App Settings or `Config.mc`. |

## 10. Rollback / cleanup

- Bridge/backend: `docker compose down`; disable public endpoint (`tailscale funnel --https=10000 off` or remove reverse-proxy route).
- Watch: delete the `.prg` from `GARMIN\Apps` via MTP.
- Store: manage/remove listing in the Garmin developer portal.
