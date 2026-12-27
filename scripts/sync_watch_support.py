"""Update a Connect IQ project's manifest products and per-device launcher icons.

Reads installed SDK device profiles, selects watch-app products for a support
tier, rewrites `<iq:products>` + `minSdkVersion` (and optional `version`) in
`garmin/manifest.xml`, and creates `garmin/resources-<device>/drawables/`
overrides wherever the device's launcher icon size differs from the base 40x40.

Usage:
    python sync_watch_support.py --project . --min-api 3.3
    python sync_watch_support.py --project . --min-api 3.3 --version 0.2.0
    python sync_watch_support.py --project . --min-api 3.3 --icon my-icon.png

Pure standard library; resizing a custom base icon uses Pillow if installed.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import struct
import zlib
from pathlib import Path

from inventory_devices import load_devices, select_devices

BASE_SIZE = 40
BG = (11, 18, 32, 255)
ACCENT = (79, 195, 247, 255)
WHITE = (255, 255, 255, 255)
TRANSPARENT = (0, 0, 0, 0)

DRAWABLE_XML = """<resources>
    <drawables>
        <bitmap id="LauncherIcon" filename="launcher_icon.png" />
    </drawables>
</resources>
"""


def _seg_dist(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return ((px - ax) ** 2 + (py - ay) ** 2) ** 0.5
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    cx, cy = ax + t * dx, ay + t * dy
    return ((px - cx) ** 2 + (py - cy) ** 2) ** 0.5


def _sample(size: int, x: float, y: float) -> tuple[int, int, int, int]:
    scale = size / 40.0
    cx = cy = (size - 1) / 2.0
    d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
    if d > 19.5 * scale:
        return TRANSPARENT
    if d > 16.5 * scale:
        return ACCENT
    left = _seg_dist(x, y, 13.0 * scale, 13.0 * scale, 20.0 * scale, 27.0 * scale)
    right = _seg_dist(x, y, 20.0 * scale, 27.0 * scale, 27.0 * scale, 13.0 * scale)
    if min(left, right) <= 2.3 * scale:
        return WHITE
    return BG


def render_icon(size: int) -> bytes:
    """Render the default VibeGarmin 'V' badge with 4x supersampling."""
    ss = 4
    rows = []
    for py in range(size):
        row = bytearray([0])
        for px in range(size):
            r = g = b = a = 0
            for sy in range(ss):
                for sx in range(ss):
                    c = _sample(size, px + (sx + 0.5) / ss - 0.5, py + (sy + 0.5) / ss - 0.5)
                    r += c[0] * c[3]
                    g += c[1] * c[3]
                    b += c[2] * c[3]
                    a += c[3]
            n = ss * ss
            if a == 0:
                row.extend(TRANSPARENT)
            else:
                row.extend((round(r / a), round(g / a), round(b / a), round(a / n)))
        rows.append(bytes(row))
    return b"".join(rows)


def _chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def png_from_raw(size: int, raw: bytes) -> bytes:
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(raw, 9))
    png += _chunk(b"IEND", b"")
    return png


def procedural_png(size: int) -> bytes:
    return png_from_raw(size, render_icon(size))


def resized_png(source: Path, size: int) -> bytes:
    """Resize a custom PNG using Pillow; returns procedural icon if Pillow is missing."""
    try:
        from PIL import Image  # type: ignore
    except Exception:
        print("  Pillow not installed; using procedural VibeGarmin icon for overrides")
        return procedural_png(size)
    from io import BytesIO

    image = Image.open(source).convert("RGBA")
    if image.size != (size, size):
        image = image.resize((size, size), Image.LANCZOS)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def icon_size(devices_root: Path, device_id: str) -> tuple[int, int]:
    data = json.loads((devices_root / device_id / "compiler.json").read_text(encoding="utf-8"))
    icon = data.get("launcherIcon", {})
    return int(icon.get("width", BASE_SIZE)), int(icon.get("height", BASE_SIZE))


def update_manifest(manifest: Path, product_ids: list[str], min_api: float, version: str | None) -> None:
    text = manifest.read_text(encoding="utf-8")
    block = "<iq:products>\n" + "".join(f'            <iq:product id="{pid}"/>\n' for pid in product_ids) + "        </iq:products>"
    if re.search(r"<iq:products>.*?</iq:products>", text, flags=re.S):
        text = re.sub(r"<iq:products>.*?</iq:products>", block, text, count=1, flags=re.S)
    else:
        raise SystemExit(f"No <iq:products> block found in {manifest}")
    min_sdk = f"{min_api:g}.0" if "." in f"{min_api:g}" else f"{min_api:g}.0.0"
    if min_sdk.count(".") == 1:
        min_sdk += ".0"
    if 'minSdkVersion="' in text:
        text = re.sub(r'minSdkVersion="[^"]*"', f'minSdkVersion="{min_sdk}"', text, count=1)
    if version:
        if 'version="' in text:
            text = re.sub(r'(<iq:application[^>]*?)\s+version="[^"]*"', rf'\1 version="{version}"', text, count=1, flags=re.S)
        else:
            text = re.sub(r"(<iq:application\b[^>]*?)(\s*>)", rf'\1 version="{version}"\2', text, count=1, flags=re.S)
    manifest.write_text(text, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path.cwd(), help="project root containing garmin/manifest.xml")
    parser.add_argument("--devices-dir", type=Path)
    parser.add_argument("--min-api", type=float, default=3.3)
    parser.add_argument("--include-mono", action="store_true")
    parser.add_argument("--version", help="optional manifest version to set, e.g. 0.1.0")
    parser.add_argument("--icon", type=Path, help="custom 40x40 (or square) base launcher icon PNG")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    project = args.project.resolve()
    garmin = project / "garmin"
    manifest = garmin / "manifest.xml"
    if not manifest.exists():
        raise SystemExit(f"manifest not found: {manifest}")

    devices_root = args.devices_dir or None
    from inventory_devices import devices_dir

    root = devices_root or devices_dir()
    all_devices = load_devices(root)
    selected = select_devices(all_devices, args.min_api, args.include_mono)
    product_ids = sorted(d["id"] for d in selected)
    print(f"Selected {len(product_ids)} watch-app products (API {args.min_api:g}+, {'including' if args.include_mono else 'excluding'} 1-bit mono)")

    if args.dry_run:
        print("Dry run: would update", manifest, "and generate icons")
        return

    update_manifest(manifest, product_ids, args.min_api, args.version)

    base_png = garmin / "resources" / "drawables" / "launcher_icon.png"
    base_png.parent.mkdir(parents=True, exist_ok=True)
    custom_base = args.icon.resolve() if args.icon else None
    procedural_base = False
    if custom_base and custom_base.exists():
        base_bytes = resized_png(custom_base, BASE_SIZE)
        base_png.write_bytes(base_bytes)
        print(f"Base icon from {custom_base} -> {BASE_SIZE}x{BASE_SIZE}")
    elif not base_png.exists():
        base_png.write_bytes(procedural_png(BASE_SIZE))
        procedural_base = True
        print(f"Created procedural base icon {BASE_SIZE}x{BASE_SIZE}")
    else:
        print("Keeping existing base icon")

    wanted = {f"resources-{pid}" for pid in product_ids}
    for child in garmin.iterdir():
        if child.is_dir() and child.name.startswith("resources-") and child.name not in wanted:
            shutil.rmtree(child)

    overrides = 0
    for device in selected:
        width, height = icon_size(root, device["id"])
        if (width, height) == (BASE_SIZE, BASE_SIZE):
            continue
        if width != height:
            print(f"  skipping non-square icon {device['id']} ({width}x{height})")
            continue
        folder = garmin / f"resources-{device['id']}" / "drawables"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "drawable.xml").write_text(DRAWABLE_XML, encoding="utf-8")
        if custom_base:
            png = resized_png(custom_base, width)
        elif procedural_base:
            png = procedural_png(width)
        elif base_png.exists():
            png = resized_png(base_png, width)
        else:
            png = procedural_png(width)
        (folder / "launcher_icon.png").write_bytes(png)
        overrides += 1
    print(f"Updated {manifest.relative_to(project)} and {overrides} per-device icon override folders")


if __name__ == "__main__":
    main()
