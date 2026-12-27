"""Inventory the Garmin Connect IQ device profiles installed with the SDK.

Examples:
    python inventory_devices.py --min-api 3.3 --color-only
    python inventory_devices.py --min-api 3.3 --color-only --json
    python inventory_devices.py --min-api 3.3 --color-only --markdown
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
from pathlib import Path

SKIP_PREFIXES = ("edge", "gpsmap", "oregon", "rino", "montana", "etrex")


def devices_dir() -> Path:
    env = os.getenv("CONNECTIQ_DEVICES_DIR")
    if env:
        path = Path(env)
        if path.is_dir():
            return path
        raise SystemExit(f"CONNECTIQ_DEVICES_DIR is not a directory: {path}")
    appdata = Path(os.environ.get("APPDATA", ""))
    home = Path.home()
    candidates = [
        appdata / "Garmin" / "ConnectIQ" / "Devices",
        home / ".Garmin" / "ConnectIQ" / "Devices",
        home / "Library" / "Application Support" / "Garmin" / "ConnectIQ" / "Devices",
    ]
    cfg_candidates = [
        appdata / "Garmin" / "ConnectIQ" / "current-sdk.cfg",
        home / ".Garmin" / "ConnectIQ" / "current-sdk.cfg",
    ]
    for cfg in cfg_candidates:
        if cfg.exists():
            sdk = Path(cfg.read_text(encoding="utf-8").strip())
            candidates.extend([sdk.parent / "Devices", sdk / "Devices"])
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    raise SystemExit("Connect IQ device profiles not found. Install the Connect IQ SDK/device profiles or set CONNECTIQ_DEVICES_DIR.")


def load_devices(root: Path | None = None) -> list[dict]:
    root = root or devices_dir()
    devices = []
    for path in sorted(root.iterdir()):
        compiler = path / "compiler.json"
        if not compiler.exists():
            continue
        data = json.loads(compiler.read_text(encoding="utf-8"))
        app_types = data.get("appTypes", [])
        watch_app = next(
            (entry for entry in app_types if isinstance(entry, dict) and entry.get("type") == "watchApp"),
            None,
        )
        if watch_app is None:
            continue
        group = data.get("deviceGroup", "")
        match = re.search(r"(\d+)\.(\d+)", group)
        api = float(f"{match.group(1)}.{match.group(2)}") if match else 0.0
        resolution = data.get("resolution", {})
        icon = data.get("launcherIcon", {})
        devices.append(
            {
                "id": path.name,
                "name": data.get("displayName", path.name),
                "api": api,
                "api_label": group.replace("API level ", ""),
                "width": int(resolution.get("width", 0)),
                "height": int(resolution.get("height", 0)),
                "display_type": data.get("displayType", ""),
                "bits_per_pixel": int(data.get("bitsPerPixel", 0)),
                "family": data.get("deviceFamily", ""),
                "icon_width": int(icon.get("width", 0)),
                "icon_height": int(icon.get("height", 0)),
                "memory_limit": int(watch_app.get("memoryLimit", 0)),
            }
        )
    return devices


def select_devices(devices: list[dict], min_api: float = 3.3, include_mono: bool = False) -> list[dict]:
    selected = []
    for device in devices:
        if device["id"].startswith(SKIP_PREFIXES):
            continue
        if device["api"] < min_api:
            continue
        if not include_mono and device["bits_per_pixel"] == 1:
            continue
        selected.append(device)
    return selected


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--devices-dir", type=Path)
    parser.add_argument("--min-api", type=float, default=3.3)
    parser.add_argument("--color-only", action="store_true", help="exclude 1-bit monochrome watches (default)")
    parser.add_argument("--include-mono", action="store_true", help="include 1-bit monochrome watches")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--markdown", action="store_true")
    args = parser.parse_args()

    all_devices = load_devices(args.devices_dir)
    selected = select_devices(all_devices, args.min_api, args.include_mono)
    if args.json:
        print(json.dumps(selected, indent=2))
        return
    if args.markdown:
        print(f"## Supported products ({len(selected)} watch-app profiles, API {args.min_api:g}+)\n")
        groups = collections.defaultdict(list)
        for device in selected:
            key = (device["width"], device["height"], device["display_type"].upper(), device["api_label"])
            groups[key].append(device)
        for key in sorted(groups):
            w, h, display, api = key
            items = sorted(groups[key], key=lambda d: d["id"])
            print(f"### {w}x{h} {display} (API {api}) — {len(items)}\n")
            for device in items:
                print(f"- `{device['id']}` — {device['name']} (icon {device['icon_width']}x{device['icon_height']}, memory {device['memory_limit'] // 1024} KB)")
            print()
        return

    print(f"Installed watch-app profiles: {len(all_devices)}")
    print(f"Selected (API {args.min_api:g}+, {'including' if args.include_mono else 'excluding'} 1-bit mono): {len(selected)}")
    icons = collections.Counter((d["icon_width"], d["icon_height"]) for d in selected)
    displays = collections.Counter((d["width"], d["height"]) for d in selected)
    memories = collections.Counter(d["memory_limit"] for d in selected)
    print("Launcher icon sizes:", dict(sorted(icons.items())))
    print("Displays:", dict(sorted(displays.items())))
    print("Watch-app memory limits:", {f"{k // 1024} KB": v for k, v in sorted(memories.items())})
    excluded = [d for d in all_devices if d not in selected]
    print(f"Excluded profiles: {len(excluded)} (older API, mono, or non-watch devices)")
    print("Product IDs:", ",".join(sorted(d["id"] for d in selected)))


if __name__ == "__main__":
    main()
