"""Unified CLI for Self-Improving Scientific Paper Figures (powered by Excalidraw).

Manages the three self-improving memory pillars + plug-and-play single/multi-machine workflows:
  1. Categorized Assets (`icon search/fetch` via OpenMoji API + `asset add/list` for custom mascots & mini-plots)
  2. Style & Taste Memory (`learn-edits` diffs human canvas edits against agent drafts -> updates `taste-memory.jsonl`)
  3. Gold Reference Collection (`gold add/list` curates exemplar figures from top papers)
  4. Plug-and-Play Modes (`doctor`, `config`, `sync pull/push` across local `.excalidraw`, local Obsidian, or Laptop <-> Server)

Workspace home defaults to `~/.local/share/self-improving-figures` (override via `$SELF_IMPROVING_FIGURES_HOME`).
"""

from __future__ import annotations

import argparse
import base64
import collections
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from obsidian_excalidraw import load_excalidraw_any, pack_to_obsidian_md, pack_to_standalone_excalidraw

FONT_NAMES = {1: "Virgil (Hand-drawn)", 2: "Helvetica (Normal)", 3: "Cascadia (Mono)", 5: "Excalifont", 8: "Comic Shanns"}


def workspace_home() -> Path:
    env = os.environ.get("SELF_IMPROVING_FIGURES_HOME")
    return Path(env).expanduser() if env else (Path.home() / ".local/share/self-improving-figures")


def load_config(home: Path) -> dict:
    cfg_p = home / "config.json"
    default_cfg = {
        "mode": "local-excalidraw",
        "default_format": "excalidraw",
        "vault_dir": "",
        "remote_vault_target": "",
    }
    if not cfg_p.exists():
        return default_cfg
    try:
        return {**default_cfg, **json.loads(cfg_p.read_text(encoding="utf-8"))}
    except Exception:
        return default_cfg


def save_config(home: Path, cfg: dict) -> Path:
    home.mkdir(parents=True, exist_ok=True)
    cfg_p = home / "config.json"
    cfg_p.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return cfg_p


def load_manifest(home: Path) -> dict:
    mp = home / "assets" / "manifest.json"
    if mp.exists():
        try:
            return json.loads(mp.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"version": 1, "assets": []}


def save_manifest(home: Path, manifest: dict) -> None:
    mp = home / "assets" / "manifest.json"
    mp.parent.mkdir(parents=True, exist_ok=True)
    mp.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def register_asset_entry(home: Path, category: str, filename: str, source: str, tags: list[str]) -> None:
    manifest = load_manifest(home)
    rel = f"{category}/{filename}"
    entries = [a for a in manifest.get("assets", []) if a.get("path") != rel]
    entries.append(
        {
            "path": rel,
            "category": category,
            "name": filename,
            "source": source,
            "tags": tags,
            "updated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
    )
    entries.sort(key=lambda x: x["path"])
    manifest["assets"] = entries
    save_manifest(home, manifest)


def mirror_asset_if_configured(local_file: Path, category: str, cfg: dict) -> str | None:
    mode = cfg.get("mode", "local-excalidraw")
    if mode == "local-obsidian" and cfg.get("vault_dir"):
        dest_dir = Path(cfg["vault_dir"]).expanduser() / "assets" / category
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / local_file.name
        shutil.copy2(local_file, dest)
        return str(dest)
    if mode == "remote-sync" and cfg.get("remote_vault_target"):
        target = cfg["remote_vault_target"].rstrip("/")
        host, rdir = target.split(":", 1)
        subprocess.run(["ssh", "-o", "BatchMode=yes", host, f"mkdir -p '{rdir}/assets/{category}'"], check=True)
        dest = f"{host}:{rdir}/assets/{category}/{local_file.name}"
        subprocess.run(["scp", "-q", str(local_file), dest], check=True)
        return dest
    return None


# ---------------------------------------------------------------------------
# Subcommand 1: doctor
# ---------------------------------------------------------------------------
def cmd_doctor(args: argparse.Namespace) -> None:
    home = workspace_home()
    cfg = load_config(home)
    print(f"Workspace Home : {home} ({'exists' if home.exists() else 'will be created on first use'})")
    print(f"Active Mode    : {cfg['mode']} (default output: .{cfg['default_format']})")

    uv_bin = shutil.which("uv")
    print(f"uv CLI         : {uv_bin or 'NOT FOUND (install: curl -LsSf https://astral.sh/uv/install.sh | sh)'}")

    pw_ok = False
    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
        pw_ok = True
    except ImportError:
        pass
    print(f"Playwright     : {'ready in current python' if pw_ok else 'run via `uv run python ...` inside skill references/'}")

    mpl_ok = False
    pil_ok = False
    for py in (sys.executable, shutil.which("python3") or "python3"):
        r1 = subprocess.run([py, "-c", "import matplotlib"], capture_output=True)
        r2 = subprocess.run([py, "-c", "import PIL"], capture_output=True)
        mpl_ok = mpl_ok or (r1.returncode == 0)
        pil_ok = pil_ok or (r2.returncode == 0)
    print(f"Matplotlib     : {'available (xkcd mini-plots enabled)' if mpl_ok else 'optional: pip install matplotlib numpy'}")
    print(f"Pillow         : {'available (1:1 icon auto-crop enabled)' if pil_ok else 'optional: pip install pillow'}")

    for sub in ("style/style-profile.md", "gold-references/index.json", "assets"):
        p = home / sub
        print(f"Memory [{sub:26s}]: {'OK' if p.exists() else 'MISSING (run ./install.sh)'}")

    if cfg["mode"] == "local-obsidian":
        vd = Path(cfg["vault_dir"]).expanduser() if cfg.get("vault_dir") else None
        print(f"Obsidian Vault : {vd} ({'OK' if vd and vd.exists() else 'NOT SET — run paperfig.py config --vault-dir <path>'})")
    elif cfg["mode"] == "remote-sync":
        rt = cfg.get("remote_vault_target", "")
        print(f"Remote Target  : {rt or 'NOT SET — run paperfig.py config --remote-target user@laptop:/path/to/Excalidraw'}")


# ---------------------------------------------------------------------------
# Subcommand 2: config
# ---------------------------------------------------------------------------
def cmd_config(args: argparse.Namespace) -> None:
    home = workspace_home()
    cfg = load_config(home)
    changed = False
    if args.mode:
        cfg["mode"] = args.mode
        cfg["default_format"] = "excalidraw" if args.mode == "local-excalidraw" else "md"
        changed = True
    if args.vault_dir is not None:
        cfg["vault_dir"] = args.vault_dir
        changed = True
    if args.remote_target is not None:
        cfg["remote_vault_target"] = args.remote_target
        changed = True
    if changed:
        p = save_config(home, cfg)
        print(f"Updated config at {p}:")
    print(json.dumps(cfg, indent=2))


# ---------------------------------------------------------------------------
# Subcommand 3: icon (OpenMoji search & auto-fetch)
# ---------------------------------------------------------------------------
def search_openmoji(query: str, limit: int = 12) -> list[str]:
    url = f"https://api.iconify.design/search?query={urllib.parse.quote(query)}&prefix=openmoji&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))
    return [icon.split(":", 1)[-1] for icon in data.get("icons", [])]


def fetch_openmoji_png(slug: str, out_path: Path) -> Path:
    from playwright.sync_api import sync_playwright

    slug_clean = slug.split(":", 1)[-1]
    url = f"https://api.iconify.design/openmoji/{slug_clean}.svg?width=256&height=256"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    svg_xml = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")
    if "<svg" not in svg_xml:
        raise ValueError(f"OpenMoji icon '{slug_clean}' not found")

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

    crop_code = (
        "from PIL import Image; import sys; p = sys.argv[1]; "
        "im = Image.open(p).convert('RGBA'); b = im.getbbox(); pad = 6; "
        "im = im.crop((max(0,b[0]-pad), max(0,b[1]-pad), min(im.width,b[2]+pad), min(im.height,b[3]+pad))) if b else im; "
        "s = max(im.width, im.height); sq = Image.new('RGBA', (s, s), (0,0,0,0)); "
        "sq.paste(im, ((s-im.width)//2, (s-im.height)//2)); sq.save(p)"
    )
    for py in (sys.executable, shutil.which("python3") or "python3"):
        if subprocess.run([py, "-c", crop_code, str(out_path)], capture_output=True).returncode == 0:
            break
    return out_path


def cmd_icon(args: argparse.Namespace) -> None:
    home = workspace_home()
    cfg = load_config(home)
    if args.icon_cmd == "search":
        hits = search_openmoji(args.query, args.limit)
        print("\n".join(hits) if hits else "No OpenMoji matches found.")
    elif args.icon_cmd == "fetch":
        fname = args.name or f"{args.slug.split(':')[-1]}.png"
        if not fname.endswith(".png"):
            fname += ".png"
        out = fetch_openmoji_png(args.slug, home / "assets" / args.category / fname)
        tags = [t.strip() for t in (args.tags or args.slug).replace("-", ",").split(",") if t.strip()]
        register_asset_entry(home, args.category, out.name, f"openmoji:{args.slug}", tags)
        print(f"Saved & indexed: {out}")
        mirrored = mirror_asset_if_configured(out, args.category, cfg)
        if mirrored:
            print(f"Mirrored to vault: {mirrored}")


# ---------------------------------------------------------------------------
# Subcommand 4: asset (custom mascots, mini-plots, categorized inventory)
# ---------------------------------------------------------------------------
def cmd_asset(args: argparse.Namespace) -> None:
    home = workspace_home()
    cfg = load_config(home)
    assets_root = home / "assets"
    if args.asset_cmd == "list":
        if not assets_root.exists():
            print("No assets directory yet.")
            return
        by_cat: dict[str, list[str]] = collections.defaultdict(list)
        for p in sorted(assets_root.rglob("*.png")):
            rel = p.relative_to(assets_root)
            cat = str(rel.parent)
            by_cat[cat].append(rel.name)
        for cat, files in sorted(by_cat.items()):
            print(f"[{cat}] ({len(files)}): {', '.join(files)}")
    elif args.asset_cmd == "add":
        src = args.path.expanduser().resolve()
        if not src.exists():
            sys.exit(f"File not found: {src}")
        fname = args.name or src.name
        dest = assets_root / args.category / fname
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        tags = [t.strip() for t in (args.tags or dest.stem).split(",") if t.strip()]
        register_asset_entry(home, args.category, dest.name, "custom-user-asset", tags)
        print(f"Added custom asset: {dest}")
        mirrored = mirror_asset_if_configured(dest, args.category, cfg)
        if mirrored:
            print(f"Mirrored to vault: {mirrored}")


# ---------------------------------------------------------------------------
# Subcommand 5: gold (Gold Reference Collection from great papers)
# ---------------------------------------------------------------------------
def cmd_gold(args: argparse.Namespace) -> None:
    home = workspace_home()
    gold_dir = home / "gold-references"
    gold_dir.mkdir(parents=True, exist_ok=True)
    idx_p = gold_dir / "index.json"
    idx = json.loads(idx_p.read_text(encoding="utf-8")) if idx_p.exists() else {"version": 1, "references": []}

    if args.gold_cmd == "list":
        refs = idx.get("references", [])
        if not refs:
            print("Gold reference collection is empty.")
            return
        for r in refs:
            print(f"- [{r['id']}] ({r.get('venue', 'Paper')}) {r['title']}")
            print(f"    Pattern : {r.get('pattern', '')}")
            print(f"    Takeaway: {r.get('notes', '')}")
            if r.get("file"):
                print(f"    File    : {gold_dir / r['file']}")
    elif args.gold_cmd == "add":
        saved_name = ""
        if args.file:
            src = args.file.expanduser().resolve()
            if not src.exists():
                sys.exit(f"Reference file not found: {src}")
            saved_name = f"{args.id}{src.suffix.lower()}"
            shutil.copy2(src, gold_dir / saved_name)
        refs = [r for r in idx.get("references", []) if r.get("id") != args.id]
        refs.append(
            {
                "id": args.id,
                "title": args.title,
                "venue": args.venue,
                "pattern": args.pattern,
                "notes": args.notes,
                "file": saved_name,
                "added_at": dt.date.today().isoformat(),
            }
        )
        idx["references"] = refs
        idx_p.write_text(json.dumps(idx, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Registered gold reference '{args.id}' in {idx_p}")


# ---------------------------------------------------------------------------
# Subcommand 6: learn-edits (Human-in-the-Loop Style Co-Improvement!)
# ---------------------------------------------------------------------------
def _summarize_scene(data: dict) -> dict:
    els = [e for e in data.get("elements", []) if not e.get("isDeleted")]
    texts = [e for e in els if e.get("type") == "text" and (e.get("text") or "").strip()]
    rects = [e for e in els if e.get("type") == "rectangle"]
    fonts = collections.Counter(e.get("fontFamily") for e in texts)
    rough = collections.Counter(e.get("roughness") for e in els if "roughness" in e)
    bgs = collections.Counter(e.get("backgroundColor") for e in rects if e.get("backgroundColor") not in (None, "transparent"))
    strokes = collections.Counter(e.get("strokeColor") for e in rects if e.get("strokeColor") not in (None, "transparent"))
    avg_words = sum(len((e.get("text") or "").split()) for e in texts) / max(len(texts), 1)
    avg_fsize = sum(float(e.get("fontSize", 14)) for e in texts) / max(len(texts), 1)
    return {
        "element_count": len(els),
        "text_count": len(texts),
        "image_count": sum(1 for e in els if e.get("type") == "image"),
        "dominant_font": fonts.most_common(1)[0][0] if fonts else None,
        "dominant_roughness": rough.most_common(1)[0][0] if rough else None,
        "top_fills": [c for c, _ in bgs.most_common(5)],
        "top_strokes": [c for c, _ in strokes.most_common(4)],
        "avg_words_per_label": round(avg_words, 2),
        "avg_font_size": round(avg_fsize, 1),
    }


def cmd_learn_edits(args: argparse.Namespace) -> None:
    home = workspace_home()
    before = _summarize_scene(load_excalidraw_any(args.before))
    after = _summarize_scene(load_excalidraw_any(args.after))

    insights: list[str] = []
    if before["dominant_font"] != after["dominant_font"] and after["dominant_font"] is not None:
        fn = FONT_NAMES.get(after["dominant_font"], str(after["dominant_font"]))
        insights.append(f"Font preference shifted to fontFamily={after['dominant_font']} ({fn}).")
    if before["dominant_roughness"] != after["dominant_roughness"] and after["dominant_roughness"] is not None:
        insights.append(f"Stroke roughness changed from {before['dominant_roughness']} to {after['dominant_roughness']}.")
    if abs(after["avg_font_size"] - before["avg_font_size"]) >= 0.8:
        insights.append(f"Average font size adjusted from {before['avg_font_size']}px to {after['avg_font_size']}px.")
    if after["avg_words_per_label"] < before["avg_words_per_label"] - 0.5:
        insights.append(
            f"Human tightened text density ({before['avg_words_per_label']} -> {after['avg_words_per_label']} words/label); keep future labels more compact."
        )
    if after["image_count"] > before["image_count"]:
        insights.append(f"Human added {after['image_count'] - before['image_count']} visual icon/plot/LaTeX element(s); prefer visual illustration over text.")
    new_fills = [c for c in after["top_fills"] if c not in before["top_fills"]]
    if new_fills:
        insights.append(f"Human introduced fill color(s) {new_fills}; consider adding to semantic palette.")
    if args.note:
        insights.append(f"Human feedback note: {args.note}")
    if not insights:
        insights.append("Human refined local positioning/alignment while preserving font, roughness, and palette.")

    record = {
        "timestamp": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "figure": args.after.name,
        "before_summary": before,
        "after_summary": after,
        "learned_taste": insights,
    }
    log_p = home / "style" / "taste-memory.jsonl"
    log_p.parent.mkdir(parents=True, exist_ok=True)
    with log_p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    print("Recorded human-in-the-loop taste delta to:", log_p)
    for item in insights:
        print("  *", item)


# ---------------------------------------------------------------------------
# Subcommand 7: sync & export (Single-machine or Laptop <-> Server)
# ---------------------------------------------------------------------------
def cmd_export(args: argparse.Namespace) -> None:
    data = load_excalidraw_any(args.input)
    if args.output.suffix.lower() == ".md":
        out = pack_to_obsidian_md(data, args.output, backup=not args.no_backup)
    else:
        out = pack_to_standalone_excalidraw(data, args.output, backup=not args.no_backup)
    print(f"Exported editable canvas: {out}")


def cmd_sync(args: argparse.Namespace) -> None:
    home = workspace_home()
    cfg = load_config(home)
    mode = cfg["mode"]
    fname = args.filename

    if mode == "remote-sync":
        target = cfg.get("remote_vault_target", "").rstrip("/")
        if not target or ":" not in target:
            sys.exit("remote_vault_target not configured. Run: paperfig.py config --mode remote-sync --remote-target user@laptop:/path/to/Excalidraw")
        host, rdir = target.split(":", 1)
        remote_file = f"{host}:{rdir}/{fname}"
        local_file = args.local_path or Path(fname)
        if args.direction == "pull":
            local_file.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["scp", "-q", remote_file, str(local_file)], check=True)
            print(f"Pulled {remote_file} -> {local_file}")
        else:
            stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
            stem = Path(fname).stem
            subprocess.run(
                ["ssh", "-o", "BatchMode=yes", host, f"[ -f '{rdir}/{fname}' ] && cp '{rdir}/{fname}' '{rdir}/{stem}.bak-{stamp}.txt' || true"],
                check=True,
            )
            subprocess.run(["scp", "-q", str(local_file), remote_file], check=True)
            print(f"Backed up remote & pushed {local_file} -> {remote_file}")
    elif mode == "local-obsidian":
        vdir = Path(cfg["vault_dir"]).expanduser() if cfg.get("vault_dir") else None
        if not vdir:
            sys.exit("vault_dir not configured. Run: paperfig.py config --mode local-obsidian --vault-dir /path/to/Obsidian/Excalidraw")
        vault_file = vdir / fname
        local_file = args.local_path or Path(fname)
        if args.direction == "pull":
            shutil.copy2(vault_file, local_file)
            print(f"Copied {vault_file} -> {local_file}")
        else:
            vdir.mkdir(parents=True, exist_ok=True)
            if vault_file.exists():
                stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
                shutil.copy2(vault_file, vdir / f"{vault_file.stem}.bak-{stamp}.txt")
            shutil.copy2(local_file, vault_file)
            print(f"Backed up & synced {local_file} -> {vault_file}")
    else:
        print(f"Mode is '{mode}' (single-machine local files); edit {args.local_path or fname} directly.")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Self-Improving Paper Figures CLI (powered by Excalidraw)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="Check environment, renderer, memory stores, and sync mode")

    p_cfg = sub.add_parser("config", help="View or set workflow mode (local-excalidraw | local-obsidian | remote-sync)")
    p_cfg.add_argument("--mode", choices=["local-excalidraw", "local-obsidian", "remote-sync"])
    p_cfg.add_argument("--vault-dir", type=str, help="Local Obsidian Excalidraw folder path")
    p_cfg.add_argument("--remote-target", type=str, help="SSH target user@laptop:/path/to/Excalidraw")

    p_ico = sub.add_parser("icon", help="Search or auto-fetch cohesive OpenMoji comic icons")
    ico_sub = p_ico.add_subparsers(dest="icon_cmd", required=True)
    p_is = ico_sub.add_parser("search")
    p_is.add_argument("query", type=str)
    p_is.add_argument("--limit", type=int, default=12)
    p_if = ico_sub.add_parser("fetch")
    p_if.add_argument("slug", type=str)
    p_if.add_argument("--category", type=str, default="ml-system-icons")
    p_if.add_argument("--name", type=str, default=None)
    p_if.add_argument("--tags", type=str, default=None)

    p_ast = sub.add_parser("asset", help="Manage categorized custom assets & mini-plots")
    ast_sub = p_ast.add_subparsers(dest="asset_cmd", required=True)
    ast_sub.add_parser("list")
    p_aa = ast_sub.add_parser("add")
    p_aa.add_argument("path", type=Path)
    p_aa.add_argument("--category", type=str, required=True)
    p_aa.add_argument("--name", type=str, default=None)
    p_aa.add_argument("--tags", type=str, default=None)

    p_gld = sub.add_parser("gold", help="Manage Gold Reference Collection of exemplar paper figures")
    gld_sub = p_gld.add_subparsers(dest="gold_cmd", required=True)
    gld_sub.add_parser("list")
    p_ga = gld_sub.add_parser("add")
    p_ga.add_argument("--id", type=str, required=True)
    p_ga.add_argument("--title", type=str, required=True)
    p_ga.add_argument("--venue", type=str, default="")
    p_ga.add_argument("--pattern", type=str, required=True, help="Layout/visual archetype")
    p_ga.add_argument("--notes", type=str, required=True, help="Why this figure works & what to borrow")
    p_ga.add_argument("--file", type=Path, default=None, help="Optional PNG/PDF/JPG snapshot of the gold figure")

    p_lrn = sub.add_parser("learn-edits", help="Diff agent draft vs. human-edited figure to learn style/taste")
    p_lrn.add_argument("--before", type=Path, required=True)
    p_lrn.add_argument("--after", type=Path, required=True)
    p_lrn.add_argument("--note", type=str, default="")

    p_exp = sub.add_parser("export", help="Export to self-contained .excalidraw or Obsidian .md")
    p_exp.add_argument("input", type=Path)
    p_exp.add_argument("output", type=Path)
    p_exp.add_argument("--no-backup", action="store_true")

    p_syn = sub.add_parser("sync", help="Pull/push editable canvas between server and laptop")
    p_syn.add_argument("direction", choices=["pull", "push"])
    p_syn.add_argument("filename", type=str)
    p_syn.add_argument("--local-path", type=Path, default=None)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    dispatch = {
        "doctor": cmd_doctor,
        "config": cmd_config,
        "icon": cmd_icon,
        "asset": cmd_asset,
        "gold": cmd_gold,
        "learn-edits": cmd_learn_edits,
        "export": cmd_export,
        "sync": cmd_sync,
    }
    dispatch[args.cmd](args)


if __name__ == "__main__":
    main()
