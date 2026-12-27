# Environment setup

What you need to compile and run Garmin Connect IQ apps.

## 1. Garmin Connect IQ SDK + device profiles

- Install the **Connect IQ SDK Manager** (official Garmin download) and install the latest stable SDK (9.3.1 was used for verification) **plus device profiles**. The SDK Manager downloads device definitions; without them the compiler cannot target watches.
- The active SDK path is stored in:
  - Windows: `%APPDATA%\Garmin\ConnectIQ\current-sdk.cfg`
  - macOS/Linux: typically `~/.Garmin/ConnectIQ/current-sdk.cfg` (or `~/Library/Application Support/Garmin/ConnectIQ/` on macOS)
- Device profiles live in a `Devices/` folder next to the SDK config or SDK directory. `scripts/inventory_devices.py` searches these locations; override with `--devices-dir` or `CONNECTIQ_DEVICES_DIR`.
- Verify:

  ```bash
  python scripts/inventory_devices.py --min-api 3.3 --color-only
  ```

  On the reference machine: 180 profile folders, 176 watch-app profiles, 107 color products at API 3.3+.

## 2. Java

- Install **Java 11+**; **Eclipse Temurin JDK 17** is verified.
- On Windows, an older Oracle Java 8 is sometimes earlier on the inherited PATH. `scripts/build_garmin.py` explicitly finds a JDK 11+ (checks `JAVA_HOME` then `C:\Program Files\Eclipse Adoptium\jdk-17*`) and invokes `java.exe` directly.
- If your JDK is elsewhere, set `JAVA_HOME`.

## 3. Python + OpenSSL

- Python 3.10+ (stdlib only for the toolkit; Pillow is optional for resizing a custom base launcher icon).
- OpenSSL for key generation (on Windows, Git for Windows ships it at `C:\Program Files\Git\usr\bin\openssl.exe`).

## 4. Signing key

The compiler signs `.prg`/`.iq` files with an RSA key. Generate it once and keep it out of git:

```bash
mkdir -p garmin/keys
openssl genrsa -out garmin/keys/developer_key.pem 4096
openssl pkcs8 -topk8 -inform PEM -outform DER -in garmin/keys/developer_key.pem -out garmin/keys/developer_key.der -nocrypt
```

- `garmin/keys/` is gitignored in the template.
- Back up both files securely (Vaultwarden/offline/root-only server backup).
- For store updates, keep the same key and app ID. Losing the key means a new signing identity.

## 5. VS Code (optional)

Install the **Garmin Monkey C** extension. Example settings (`.vscode/settings.json`):

```json
{
  "monkeyC.javaPath": "C:\\Program Files\\Eclipse Adoptium\\jdk-17.0.21.10002-hotspot",
  "monkeyC.developerKeyPath": "C:\\path\\to\\your\\app\\garmin\\keys\\developer_key.der",
  "monkeyC.jungleFiles": "garmin/monkey.jungle",
  "monkeyC.compilerWarnings": true,
  "monkeyC.typeCheckLevel": "Default"
}
```

The extension provides **Monkey C: Build**, **Run**, **Export Project** (for `.iq` store packages), and the **UUID creator** (for app IDs and beta app IDs).

## 6. Simulator (optional, GUI)

- Start the Connect IQ simulator with the SDK's `connectiq` launcher (`bin/connectiq.bat` on Windows) — not `sdkmanager.exe`.
- Load a `.prg` into the running simulator with `monkeydo.bat <app.prg> <device_id>` (or the VS Code Run command).
- On Windows, the simulator's menu is `File → Edit Persistent Storage → Edit Application.Properties data` for testing App Settings.
- **Desktop gate:** the simulator is a GUI app. Ask the user before launching/focusing it or taking screenshots.

## 7. Docker (only for backend/bridge projects)

- Docker + Compose for Music Assistant/bridge examples. The reference app uses FastAPI + official `music-assistant-client`, host networking, and a loopback-bound bridge behind Tailscale Funnel or a reverse proxy.

## Platform notes

- **Windows:** MTP watch mounting works without drive letters (`This PC → fenix 7X → Internal Storage → GARMIN → Apps`). Windows Explorer may report 0-byte MTP file sizes even after a copy; verify by launching on the watch or reading back.
- **Case sensitivity:** watch paths use `GARMIN\Apps` (folder may display as `Apps`).
- **Paths:** build scripts use `pathlib` and resolve relative to the project (`scripts/../garmin`), so they work from any checkout location.
- **Line endings:** CRLF warnings from git on Windows are harmless. When piping shell scripts over SSH, strip `\r` on the remote side (`tr -d '\r' | bash -s`).
