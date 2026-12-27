# VibeGarmin starter watch app

A minimal, portable Garmin Connect IQ watch app template for agentic coding.

It demonstrates:
- responsive layout from 208×208 to 466×466 round/rectangular displays
- portable input with `BehaviorDelegate` (START/UP/DOWN/menu/BACK)
- native `Menu2` menu
- Garmin App Settings (`properties.xml` + `settings.xml`) with `onSettingsChanged()`
- manifest targeting 107 color watches at API 3.3+ with per-device launcher icons

## Start a new project

```bash
cp -r templates/watch-app my-new-app
cd my-new-app
git init -b main
```

1. **Change the app ID** in `garmin/manifest.xml` to a new 32-hex UUID and update the app name in `garmin/resources/strings/strings.xml`.
2. **Create a signing key** (gitignored under `garmin/keys/`):

   ```bash
   mkdir -p garmin/keys
   openssl genrsa -out garmin/keys/developer_key.pem 4096
   openssl pkcs8 -topk8 -inform PEM -outform DER -in garmin/keys/developer_key.pem -out garmin/keys/developer_key.der -nocrypt
   ```

3. **Build for one watch:**

   ```bash
   python scripts/build_garmin.py --release --device fenix7x
   # -> garmin/bin/vibe-starter-fenix7x-release.prg
   ```

   Output filenames are derived from the manifest `AppName` string.

4. **Compile every product:**

   ```bash
   python scripts/build_matrix.py --jobs 1 --release
   ```

5. **Regenerate manifest products + icons after changing the support tier:**

   ```bash
   python scripts/sync_watch_support.py --project . --min-api 3.3
   ```

6. **Install on a watch:** copy the `.prg` into `GARMIN\Apps` over USB/MTP, unplug USB, launch **Vibe Starter**.

- **Verified:** `scripts/build_matrix.py --jobs 1 --release` passed **107/107 products** (8–18 KB `.prg` per device); representative profiles tested include fenix 7X, fr245 (128 KB), fr255s (218 px), venusq2, fr965, and venux1 (rectangular).
- **Notes:**

- Built-in Garmin fonts are device-scaled; keep font constants small and scale positions as fractions of width/height.
- Use `BehaviorDelegate` (`onSelect`, `onNextPage`, `onPreviousPage`, `onMenu`, `onBack`) instead of raw button codes for portability.
- Keep `garmin/keys/`, `Config.mc`, `.env`, and `garmin/bin/` out of git (`.gitignore` already covers them).
- See the VibeGarmin docs (`../../docs/`) for the full playbook, portability, testing, backend/bridge, and store publishing guides.
