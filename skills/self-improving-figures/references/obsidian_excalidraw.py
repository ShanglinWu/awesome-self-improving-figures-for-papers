"""Convert between Obsidian Excalidraw (.md with compressed-json) and raw .excalidraw JSON.

Standard-library only (pure-Python LZString Base64 compress/decompress).
Keeps Obsidian `## Text Elements` (^id) synchronized with JSON text elements so
`excalidraw-plugin: parsed` never overwrites or drops edited text.

Usage:
    python obsidian_excalidraw.py unpack <Drawing.md> [-o <Drawing.excalidraw>]
    python obsidian_excalidraw.py pack <Drawing.excalidraw> <Drawing.md> [--backup]
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import json
import mimetypes
import re
import shutil
from pathlib import Path

KEY_STR_BASE64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/="
BASE_REVERSE = {c: i for i, c in enumerate(KEY_STR_BASE64)}

DEFAULT_FRONTMATTER = """---

excalidraw-plugin: parsed
tags: [excalidraw]

---
==⚠  Switch to EXCALIDRAW VIEW in the MORE OPTIONS menu of this document. ⚠== You can decompress Drawing data with the command palette: 'Decompress current Excalidraw file'. For more info check in plugin settings under 'Saving'
"""


def lz_decompress_from_base64(inp: str) -> str:
    inp = "".join(inp.split())
    if not inp:
        return ""
    length = len(inp)

    def get_next_value(index: int) -> int:
        return BASE_REVERSE[inp[index]]

    dictionary: dict[int, str] = {0: "", 1: "", 2: ""}
    enlarge_in = 4
    dict_size = 4
    num_bits = 3
    result: list[str] = []
    data_val = get_next_value(0)
    data_position = 32
    data_index = 1

    def read_bits(n: int) -> int:
        nonlocal data_val, data_position, data_index
        bits = 0
        maxpower = 1 << n
        power = 1
        while power != maxpower:
            resb = data_val & data_position
            data_position >>= 1
            if data_position == 0:
                data_position = 32
                data_val = get_next_value(data_index) if data_index < length else 0
                data_index += 1
            if resb > 0:
                bits |= power
            power <<= 1
        return bits

    nxt = read_bits(2)
    if nxt == 0:
        c = chr(read_bits(8))
    elif nxt == 1:
        c = chr(read_bits(16))
    else:
        return ""
    dictionary[3] = c
    w = c
    result.append(c)

    while True:
        if data_index > length:
            return ""
        cc = read_bits(num_bits)
        if cc == 0:
            dictionary[dict_size] = chr(read_bits(8))
            cc = dict_size
            dict_size += 1
            enlarge_in -= 1
        elif cc == 1:
            dictionary[dict_size] = chr(read_bits(16))
            cc = dict_size
            dict_size += 1
            enlarge_in -= 1
        elif cc == 2:
            return "".join(result)

        if enlarge_in == 0:
            enlarge_in = 1 << num_bits
            num_bits += 1

        if cc in dictionary:
            entry = dictionary[cc]
        elif cc == dict_size:
            entry = w + w[0]
        else:
            raise ValueError("Corrupted LZString stream")

        result.append(entry)
        dictionary[dict_size] = w + entry[0]
        dict_size += 1
        enlarge_in -= 1
        w = entry
        if enlarge_in == 0:
            enlarge_in = 1 << num_bits
            num_bits += 1


def lz_compress_to_base64(uncompressed: str) -> str:
    if uncompressed is None:
        return ""
    res = _lz_compress(uncompressed, 6, lambda a: KEY_STR_BASE64[a])
    rem = len(res) % 4
    if rem == 1:
        return res + "==="
    if rem == 2:
        return res + "=="
    if rem == 3:
        return res + "="
    return res


def _lz_compress(uncompressed: str, bits_per_char: int, get_char_from_int) -> str:
    if not uncompressed:
        return ""
    context_dictionary: dict[str, int] = {}
    context_dictionary_to_create: set[str] = set()
    context_w = ""
    context_enlarge_in = 2
    context_dict_size = 3
    context_num_bits = 2
    context_data: list[str] = []
    context_data_val = 0
    context_data_position = 0

    def write_bit(bit: int) -> None:
        nonlocal context_data_val, context_data_position
        context_data_val = (context_data_val << 1) | (bit & 1)
        if context_data_position == bits_per_char - 1:
            context_data_position = 0
            context_data.append(get_char_from_int(context_data_val))
            context_data_val = 0
        else:
            context_data_position += 1

    def write_bits(num_bits: int, value: int) -> None:
        v = value
        for _ in range(num_bits):
            write_bit(v & 1)
            v >>= 1

    def decrement_enlarge() -> None:
        nonlocal context_enlarge_in, context_num_bits
        context_enlarge_in -= 1
        if context_enlarge_in == 0:
            context_enlarge_in = 1 << context_num_bits
            context_num_bits += 1

    def produce_w() -> None:
        if context_w in context_dictionary_to_create:
            code = ord(context_w[0])
            if code < 256:
                write_bits(context_num_bits, 0)
                write_bits(8, code)
            else:
                write_bits(context_num_bits, 1)
                write_bits(16, code)
            decrement_enlarge()
            context_dictionary_to_create.remove(context_w)
        else:
            write_bits(context_num_bits, context_dictionary[context_w])
        decrement_enlarge()

    for context_c in uncompressed:
        if context_c not in context_dictionary:
            context_dictionary[context_c] = context_dict_size
            context_dict_size += 1
            context_dictionary_to_create.add(context_c)

        context_wc = context_w + context_c
        if context_wc in context_dictionary:
            context_w = context_wc
        else:
            produce_w()
            context_dictionary[context_wc] = context_dict_size
            context_dict_size += 1
            context_w = context_c

    if context_w != "":
        produce_w()

    write_bits(context_num_bits, 2)
    while True:
        context_data_val <<= 1
        if context_data_position == bits_per_char - 1:
            context_data.append(get_char_from_int(context_data_val))
            break
        context_data_position += 1

    return "".join(context_data)


def _to_id8(raw_id: str, used: set[str]) -> str:
    """Return a unique 8-char alphanumeric ID (`[A-Za-z0-9]{8}`) required by Obsidian Excalidraw's `/\\s\\^(.{8})[\\n]+/g` parser."""
    if re.fullmatch(r"[A-Za-z0-9]{8}", raw_id) and raw_id not in used:
        used.add(raw_id)
        return raw_id
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    salt = 0
    while True:
        digest = hashlib.sha1(f"{raw_id}:{salt}".encode("utf-8")).digest()
        cand = "".join(alphabet[b % 62] for b in digest[:8])
        if cand not in used:
            used.add(cand)
            return cand
        salt += 1


def normalize_scene_ids_and_rawtext(data: dict) -> None:
    """Normalize all element IDs to 8-char alphanumeric strings and sync `rawText = originalText = text`."""
    elements = data.get("elements", [])
    used: set[str] = set()
    remap: dict[str, str] = {}

    # Preserve already-valid 8-char alphanumeric IDs first
    for el in elements:
        eid = str(el.get("id", ""))
        if re.fullmatch(r"[A-Za-z0-9]{8}", eid) and eid not in used:
            used.add(eid)
            remap[eid] = eid

    for el in elements:
        eid = str(el.get("id", ""))
        if eid not in remap:
            remap[eid] = _to_id8(eid, used)

    def map_id(val):
        return remap.get(val, val) if isinstance(val, str) else val

    for el in elements:
        el["id"] = map_id(el.get("id"))
        if el.get("containerId"):
            el["containerId"] = map_id(el["containerId"])
        if el.get("frameId"):
            el["frameId"] = map_id(el["frameId"])
        if isinstance(el.get("boundElements"), list):
            for b in el["boundElements"]:
                if isinstance(b, dict) and b.get("id"):
                    b["id"] = map_id(b["id"])
        if isinstance(el.get("boundElementIds"), list):
            el["boundElementIds"] = [map_id(x) for x in el["boundElementIds"]]
        if isinstance(el.get("startBinding"), dict) and el["startBinding"].get("elementId"):
            el["startBinding"]["elementId"] = map_id(el["startBinding"]["elementId"])
        if isinstance(el.get("endBinding"), dict) and el["endBinding"].get("elementId"):
            el["endBinding"]["elementId"] = map_id(el["endBinding"]["elementId"])

        if el.get("type") == "text":
            txt = el.get("text") if el.get("text") is not None else (el.get("originalText") or el.get("rawText") or "")
            el["text"] = txt
            el["originalText"] = txt
            el["rawText"] = txt


def parse_text_elements_section(md_text: str) -> dict[str, str]:
    """Extract `text ^elementId` mappings from `## Text Elements` using Obsidian's exact 8-char block-ID boundary."""
    m = re.search(r"^## Text Elements\s*\n(.*?)(?=^## |\n%%|\Z)", md_text, flags=re.M | re.S)
    if not m:
        return {}
    block = m.group(1)
    overrides: dict[str, str] = {}
    pos = 0
    for match in re.finditer(r" \^([A-Za-z0-9]{8})\n+", block):
        txt = block[pos : match.start()].strip("\n")
        el_id = match.group(1)
        overrides[el_id] = txt
        pos = match.end()
    return overrides


def parse_embedded_files_section(md_text: str) -> tuple[str, dict[str, str]]:
    """Return raw `## Embedded Files` block and {fileId: target} map."""
    m = re.search(r"(^## Embedded Files\s*\n.*?)(?=^## |\n%%|\Z)", md_text, flags=re.M | re.S)
    if not m:
        return "", {}
    raw_block = m.group(1).strip()
    mapping: dict[str, str] = {}
    for line in raw_block.splitlines()[1:]:
        line_s = line.strip()
        if ":" in line_s:
            fid, rest = line_s.split(":", 1)
            mapping[fid.strip()] = rest.strip()
    return raw_block, mapping


def resolve_embedded_files_into_data(data: dict, embedded_map: dict[str, str], md_path: Path) -> None:
    """Populate `data['files']` for Obsidian `[[asset.png]]` references and attach `customData.latex` for `$$...$$`."""
    if not embedded_map:
        return
    files = data.setdefault("files", {})
    home_workspace = Path(
        __import__("os").environ.get(
            "SELF_IMPROVING_FIGURES_HOME",
            str(Path.home() / ".local/share/self-improving-figures"),
        )
    ).expanduser()
    search_roots = [
        md_path.parent,
        md_path.parent / "assets",
        home_workspace / "assets",
        Path.home() / ".local/share/figure-assets",
    ]
    # Pre-index basename -> Path recursively across categorized asset folders
    by_name: dict[str, Path] = {}
    for root in search_roots:
        if root.exists() and root.is_dir():
            for p in root.rglob("*"):
                if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".svg", ".webp"}:
                    by_name.setdefault(p.name, p)

    latex_by_fid: dict[str, str] = {}
    for fid, spec in embedded_map.items():
        m_ltx = re.match(r"^\$\$(.+)\$\$$", spec, flags=re.S)
        if m_ltx:
            latex_by_fid[fid] = m_ltx.group(1).strip()
            continue
        if fid in files:
            continue
        wikilink = re.match(r"^\[\[([^|\]]+)(?:\|[^\]]*)?\]\]$", spec)
        if wikilink:
            rel_name = wikilink.group(1)
            resolved: Path | None = None
            for root in search_roots:
                cand = root / rel_name
                if cand.exists() and cand.is_file():
                    resolved = cand
                    break
            if resolved is None:
                resolved = by_name.get(Path(rel_name).name)
            if resolved is not None:
                mime, _ = mimetypes.guess_type(resolved.name)
                mime = mime or "image/png"
                b64 = base64.b64encode(resolved.read_bytes()).decode("ascii")
                files[fid] = {
                    "id": fid,
                    "mimeType": mime,
                    "dataURL": f"data:{mime};base64,{b64}",
                    "created": 1,
                }

    if latex_by_fid:
        for el in data.get("elements", []):
            fid = el.get("fileId")
            if el.get("type") == "image" and fid in latex_by_fid:
                cd = el.setdefault("customData", {}) or {}
                cd.setdefault("latex", latex_by_fid[fid])
                el["customData"] = cd


def load_excalidraw_any(path: Path) -> dict:
    """Load either a raw `.excalidraw` JSON file or an Obsidian Excalidraw `.md` file."""
    raw = path.read_text(encoding="utf-8")
    stripped = raw.lstrip()
    if stripped.startswith("{"):
        return json.loads(raw)

    m_comp = re.search(r"```compressed-json\s*\n(.*?)```", raw, flags=re.S)
    if m_comp:
        decompressed = lz_decompress_from_base64(m_comp.group(1))
        if not decompressed:
            raise ValueError(f"Failed to decompress `compressed-json` in {path}")
        data = json.loads(decompressed)
    else:
        m_json = re.search(r"```json\s*\n(.*?)```", raw, flags=re.S)
        if not m_json:
            raise ValueError(f"No `compressed-json` or `json` block found in {path}")
        data = json.loads(m_json.group(1))

    # Reconcile Obsidian parsed text overrides if present
    text_overrides = parse_text_elements_section(raw)
    if text_overrides:
        for el in data.get("elements", []):
            eid = el.get("id")
            if el.get("type") == "text" and eid in text_overrides:
                el["text"] = text_overrides[eid]
                el["originalText"] = text_overrides[eid]
                el["rawText"] = text_overrides[eid]

    _, embedded_map = parse_embedded_files_section(raw)
    resolve_embedded_files_into_data(data, embedded_map, path)
    return data


def make_backup(md_path: Path) -> Path:
    """Create `<Stem>.bak-YYYYMMDD[a-z].md.txt` matching the user's Obsidian backup convention."""
    stamp = dt.date.today().strftime("%Y%m%d")
    stem = md_path.stem
    parent = md_path.parent
    first = parent / f"{stem}.bak-{stamp}.md.txt"
    if not first.exists():
        shutil.copy2(md_path, first)
        return first
    for suffix_ord in range(ord("b"), ord("z") + 1):
        cand = parent / f"{stem}.bak-{stamp}{chr(suffix_ord)}.md.txt"
        if not cand.exists():
            shutil.copy2(md_path, cand)
            return cand
    cand = parent / f"{stem}.bak-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}.md.txt"
    shutil.copy2(md_path, cand)
    return cand


def pack_to_obsidian_md(data: dict, target_md: Path, backup: bool = True) -> Path:
    """Pack Excalidraw JSON into an Obsidian Excalidraw `.md` file with synced `## Text Elements`."""
    frontmatter = DEFAULT_FRONTMATTER
    embedded_block = ""

    existing_embeds: dict[str, str] = {}
    if target_md.exists():
        if backup:
            make_backup(target_md)
        existing = target_md.read_text(encoding="utf-8")
        m_head = re.match(r"^(.*?)(?=^# Excalidraw Data|\n%%|^## Drawing|\Z)", existing, flags=re.M | re.S)
        if m_head and "excalidraw-plugin:" in m_head.group(1):
            frontmatter = m_head.group(1).rstrip() + "\n"
        _, existing_embeds = parse_embedded_files_section(existing)

    # Normalize all IDs to exact 8-char alphanumeric strings & sync rawText/originalText/text
    normalize_scene_ids_and_rawtext(data)

    # Build ## Text Elements for every non-deleted text element
    text_entries: list[str] = []
    # Also collect active fileIds and auto-register any `customData.latex` equations
    active_embeds: dict[str, str] = {}
    custom_embeds: dict[str, str] = data.pop("__obsidian_embedded_files__", None) or {}
    merged_known_embeds = {**existing_embeds, **custom_embeds}

    for el in data.get("elements", []):
        if el.get("isDeleted"):
            continue
        if el.get("type") == "text":
            eid = el.get("id", "")
            txt = el.get("text") or ""
            if eid and txt.strip():
                text_entries.append(f"{txt} ^{eid}")
        elif el.get("type") == "image":
            fid = el.get("fileId")
            cd = el.get("customData") or {}
            if fid and isinstance(cd, dict) and cd.get("latex"):
                active_embeds[fid] = f"$${cd['latex'].strip()}$$"
                el["status"] = "pending"
                if isinstance(data.get("files"), dict):
                    data["files"].pop(fid, None)
            elif fid and fid in merged_known_embeds:
                active_embeds[fid] = merged_known_embeds[fid]

    if active_embeds:
        embed_lines = ["## Embedded Files"]
        for fid, target in active_embeds.items():
            embed_lines.append(f"{fid}: {target}\n")
        embedded_block = "\n".join(embed_lines).rstrip()
    else:
        embedded_block = ""

    json_str = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    compressed = lz_compress_to_base64(json_str)
    chunked = "\n\n".join(compressed[i : i + 256] for i in range(0, len(compressed), 256))

    parts = [frontmatter.rstrip(), "", "# Excalidraw Data", "", "## Text Elements"]
    if text_entries:
        parts.append("\n\n".join(text_entries))
    parts.append("")
    if embedded_block:
        parts.append(embedded_block)
        parts.append("")
    parts.extend(
        [
            "%%",
            "## Drawing",
            "```compressed-json",
            chunked,
            "```",
            "%%",
            "",
        ]
    )
    target_md.write_text("\n".join(parts), encoding="utf-8")
    return target_md


def pack_to_standalone_excalidraw(data: dict, target_excalidraw: Path, backup: bool = True) -> Path:
    """Write a self-contained `.excalidraw` JSON file with all categorized PNG assets base64-embedded in `files`."""
    if target_excalidraw.exists() and backup:
        stamp = dt.date.today().strftime("%Y%m%d")
        bak = target_excalidraw.parent / f"{target_excalidraw.stem}.bak-{stamp}.excalidraw"
        if not bak.exists():
            shutil.copy2(target_excalidraw, bak)

    custom_embeds: dict[str, str] = data.pop("__obsidian_embedded_files__", None) or {}
    if custom_embeds:
        resolve_embedded_files_into_data(data, custom_embeds, target_excalidraw)
    for el in data.get("elements", []):
        if el.get("type") == "text":
            txt = el.get("text") if el.get("text") is not None else (el.get("originalText") or "")
            el["text"] = txt
            el["originalText"] = txt
        elif el.get("type") == "image" and el.get("fileId") in data.get("files", {}):
            el["status"] = "saved"

    target_excalidraw.parent.mkdir(parents=True, exist_ok=True)
    target_excalidraw.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return target_excalidraw


def main() -> None:
    parser = argparse.ArgumentParser(description="Unpack/pack Obsidian Excalidraw .md and standalone .excalidraw files")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_unpack = sub.add_parser("unpack", help="Extract .excalidraw JSON from Obsidian .md")
    p_unpack.add_argument("input_md", type=Path)
    p_unpack.add_argument("-o", "--output", type=Path, default=None)

    p_pack = sub.add_parser("pack", help="Pack .excalidraw JSON into Obsidian .md or standalone .excalidraw")
    p_pack.add_argument("input_json", type=Path)
    p_pack.add_argument("target_out", type=Path)
    p_pack.add_argument("--no-backup", action="store_true", help="Skip creating .bak-YYYYMMDD backup")

    args = parser.parse_args()
    if args.cmd == "unpack":
        data = load_excalidraw_any(args.input_md)
        out = args.output or args.input_md.with_suffix(".excalidraw")
        out.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        print(str(out))
    elif args.cmd == "pack":
        data = json.loads(args.input_json.read_text(encoding="utf-8"))
        if args.target_out.suffix.lower() == ".md":
            out = pack_to_obsidian_md(data, args.target_out, backup=not args.no_backup)
        else:
            out = pack_to_standalone_excalidraw(data, args.target_out, backup=not args.no_backup)
        print(str(out))


if __name__ == "__main__":
    main()
