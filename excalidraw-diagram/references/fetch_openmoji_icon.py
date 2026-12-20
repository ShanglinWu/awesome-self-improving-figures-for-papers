"""Search and auto-fetch OpenMoji comic-outlined icons (via Iconify SVG API) into categorized PNG assets.

OpenMoji (CC BY-SA 4.0) uses uniform 2px dark charcoal comic outlines and flat pastel fills,
matching Excalidraw's hand-drawn comic style (`roughness: 1`, `Comic Shanns` fontFamily 8).

Environment variables (optional):
    FIGURE_ASSETS_DIR       Local categorized asset library (default: ~/.local/share/figure-assets)
    EXCALIDRAW_VAULT_ASSETS Optional Obsidian Excalidraw `assets` target to mirror into;
                            supports either a local path (`/path/to/Vault/Excalidraw/assets`)
                            or an SCP target (`user@mac-host:/path/to/Vault/Excalidraw/assets`).

Usage:
    # 1. Search OpenMoji icon slugs:
    python3 fetch_openmoji_icon.py --search "microscope"

    # 2. Auto-fetch, rasterize via Playwright (transparent 1:1 PNG), save into category & mirror to vault:
    cd ~/.claude/skills/excalidraw-diagram/references
    uv run python fetch_openmoji_icon.py --fetch microscope --category ml-system-icons --name microscope.png --sync-vault
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path


def default_asset_root() -> Path:
    env = os.environ.get("FIGURE_ASSETS_DIR")
    return Path(env).expanduser() if env else (Path.home() / ".local/share/figure-assets")


def search_openmoji(query: str, limit: int = 12) -> list[str]:
    url = f"https://api.iconify.design/search?query={urllib.parse.quote(query)}&prefix=openmoji&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))
    return [icon.split(":", 1)[-1] for icon in data.get("icons", [])]


def fetch_and_rasterize(slug: str, out_path: Path) -> Path:
    from playwright.sync_api import sync_playwright

    slug_clean = slug.split(":", 1)[-1]
    url = f"https://api.iconify.design/openmoji/{slug_clean}.svg?width=256&height=256"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    svg_xml = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")
    if "<svg" not in svg_xml:
        raise ValueError(f"OpenMoji icon '{slug_clean}' not found at {url}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    b64 = base64.b64encode(svg_xml.encode("utf-8")).decode("ascii")
    html = (
        "<!DOCTYPE html><html><body style='margin:0;padding:0;background:transparent;'>"
        f"<img id='i' src='data:image/svg+xml;base64,{b64}' style='width:256px;height:256px;display:block;'/>"
        "</body></html>"
    )
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 256, "height": 256}, device_scale_factor=1)
        page.set_content(html)
        page.wait_for_selector("#i")
        page.screenshot(path=str(out_path), omit_background=True)
        browser.close()

    # Tight square transparent crop if Pillow is available in any local Python
    crop_code = (
        "from PIL import Image; import sys; p = sys.argv[1]; "
        "im = Image.open(p).convert('RGBA'); b = im.getbbox(); "
        "pad = 6; "
        "im = im.crop((max(0,b[0]-pad), max(0,b[1]-pad), min(im.width,b[2]+pad), min(im.height,b[3]+pad))) if b else im; "
        "s = max(im.width, im.height); sq = Image.new('RGBA', (s, s), (0,0,0,0)); "
        "sq.paste(im, ((s-im.width)//2, (s-im.height)//2)); sq.save(p)"
    )
    candidates = [sys.executable, shutil.which("python3") or "python3"]
    for py in candidates:
        res = subprocess.run([py, "-c", crop_code, str(out_path)], capture_output=True)
        if res.returncode == 0:
            break

    return out_path


def mirror_to_vault(local_path: Path, category: str, vault_target: str) -> str:
    if ":" in vault_target and not Path(vault_target).drive:
        host, remote_dir = vault_target.split(":", 1)
        subprocess.run(["ssh", "-o", "BatchMode=yes", host, f"mkdir -p '{remote_dir}/{category}'"], check=True)
        dest = f"{host}:{remote_dir}/{category}/{local_path.name}"
        subprocess.run(["scp", "-q", str(local_path), dest], check=True)
        return dest

    dest_dir = Path(vault_target).expanduser() / category
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / local_path.name
    shutil.copy2(local_path, dest_path)
    return str(dest_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Search and fetch OpenMoji comic icons into categorized assets")
    parser.add_argument("--search", type=str, help="Keyword to search OpenMoji slugs")
    parser.add_argument("--fetch", type=str, help="OpenMoji slug to fetch (e.g. 'hospital' or 'ecg-waves')")
    parser.add_argument(
        "--category",
        type=str,
        default="ml-system-icons",
        help="Asset category subfolder (e.g. modality-data-icons, ml-system-icons, agent-icons)",
    )
    parser.add_argument("--name", type=str, default=None, help="Output PNG filename (default: <slug>.png)")
    parser.add_argument("--assets-dir", type=Path, default=None, help="Override local categorized asset root")
    parser.add_argument(
        "--vault-assets",
        type=str,
        default=os.environ.get("EXCALIDRAW_VAULT_ASSETS"),
        help="Optional local path or user@host:/path to Obsidian Excalidraw assets folder",
    )
    parser.add_argument("--sync-vault", action="store_true", help="Mirror fetched icon into --vault-assets/<category>/")
    args = parser.parse_args()

    if args.search:
        hits = search_openmoji(args.search)
        print("\n".join(hits) if hits else "No OpenMoji matches found.")
        return

    if not args.fetch:
        parser.error("Provide either --search <query> or --fetch <slug>")

    asset_root = args.assets_dir.expanduser() if args.assets_dir else default_asset_root()
    fname = args.name or f"{args.fetch.split(':')[-1]}.png"
    if not fname.endswith(".png"):
        fname += ".png"
    out = fetch_and_rasterize(args.fetch, asset_root / args.category / fname)
    print(f"Saved: {out}")

    if args.sync_vault and args.vault_assets:
        mirrored = mirror_to_vault(out, args.category, args.vault_assets)
        print(f"Mirrored to vault: {mirrored}")


if __name__ == "__main__":
    main()
