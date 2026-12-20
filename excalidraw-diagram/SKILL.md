---
name: excalidraw-diagram
description: Create and iteratively refine signature scientific Excalidraw diagrams (.excalidraw or Obsidian Excalidraw .md) with consolidated personal style, categorized asset libraries, auto-acquired comic icons, hand-drawn mini-plots, and native LaTeX equations.
---

# Excalidraw Scientific Paper Figure Skill

Generate and maintain `.excalidraw` and Obsidian Excalidraw (`.md` with `compressed-json`) figures that **argue visually**, stay **100% editable**, and carry a **consolidated signature style** across all of your papers, talks, and proposals.

**Setup:** If the user asks to set up the headless renderer, run:
```bash
cd ~/.claude/skills/excalidraw-diagram/references
uv sync
uv run playwright install chromium
```

---

## Single-Machine & Two-Machine Obsidian Excalidraw Loop

This skill supports both raw `.excalidraw` files and **Obsidian Excalidraw** (`.md` with `excalidraw-plugin: parsed`, native `$$LaTeX$$` equations, and `[[assets/...]]` embeds), either locally or synced between a laptop (e.g., Mac Obsidian vault) and a Linux workstation (`$EXCALIDRAW_VAULT_DIR`, local path or `user@host:/path/to/Vault/Excalidraw`):

1. **Pull Latest Before Editing (Preserve Human Edits):**
   - If collaborating on an existing `.md` or `.excalidraw` file (often initialized by the user in Obsidian), always read/pull the latest version first so manual human tweaks are never clobbered:
     ```bash
     python3 ~/.claude/skills/excalidraw-diagram/references/obsidian_excalidraw.py unpack ./<Figure>.md -o ./<Figure>.excalidraw
     ```
2. **Edit, Compile to PNG, and Visually Inspect (Mandatory Loop):**
   - `render_excalidraw.py` renders **both** `.excalidraw` JSON and Obsidian `.md` files (including `$$LaTeX$$` MathJax equations and categorized `[[assets/<category>/<icon>.png]]` embeds) directly to PNG:
     ```bash
     cd ~/.claude/skills/excalidraw-diagram/references
     uv run python render_excalidraw.py /abs/path/to/<Figure>.md -o /abs/path/to/<Figure>.png
     ```
   - Inspect `<Figure>.png` visually and iterate 2–4 passes until arrow routing, spacing, and typography are spotless.
3. **Pack Back to Obsidian `.md` (with Automatic Backup & 8-Char ID Normalization):**
   - Pack `.excalidraw` JSON back into Obsidian `.md`:
     ```bash
     python3 ~/.claude/skills/excalidraw-diagram/references/obsidian_excalidraw.py pack ./<Figure>.excalidraw ./<Figure>.md
     ```
     `pack` automatically writes `<Stem>.bak-YYYYMMDD[a-z].md.txt` backups, normalizes all element IDs to Obsidian's strict 8-character `[A-Za-z0-9]{8}` format, syncs `rawText == originalText == text`, and updates `## Text Elements` and `## Embedded Files`.
4. **Optional Raster Concept Prototyping (`G0 -> G1` -> Excalidraw):**
   - When the user requests rapid layout exploration with an image generator (e.g., Gemini Nano Banana) first, prompt for the target style defined in `references/color-palette.md`, refine `G0 -> G1`, and then translate the approved layout into editable Excalidraw elements + categorized visual assets.

---

## Consolidating Your Signature Style (`references/color-palette.md`)

**All colors, stroke roughness, and font choices live in one file:** `references/color-palette.md`. Read it before generating any diagram and treat it as the single source of truth:
- **Default signature preset**: Hand-drawn comic style (`roughness: 1`, `fillStyle: "solid"`, rounded corners) paired with **`Comic Shanns` (`fontFamily: 8`)** and Excalidraw's native OpenColor pastel swatches (`#a5d8ff`, `#b2f2bb`, `#ffd8a8`, `#d0bfff`, `#ffc9c9`, `#f1f3f5`, `#ffffff` with `#1e1e1e` / darker semantic strokes at `opacity: 100`).
- **Customizing your style**: To switch to crisp architectural vector (`roughness: 0`, `fontFamily: 2` Helvetica/Normal) or hand-lettered `Excalifont` (`fontFamily: 5`) or a custom lab palette, edit `references/color-palette.md` once — every future figure inherits your signature identity automatically.

---

## Categorized Visual Assets, Auto-Acquired Icons & Mini-Plots

**Core Rule — Visualize Every Concept Instead of Drawing Text-Only Boxes:**
Whenever a module represents a physical sensor, data modality, distribution shift, performance curve, model state, or system action, **show it visually** with cohesive icons and miniature plots rather than filling cards with prose bullets.

### 1. Categorized Asset Library (`~/.local/share/figure-assets/`)
Manage reusable visual assets by semantic category — never dump flat `.png` files into an unorganized root `assets/` directory:
- Local asset library: `~/.local/share/figure-assets/<category>/` (override via `$FIGURE_ASSETS_DIR`)
- Obsidian vault mirror (when using Obsidian Excalidraw): `<Vault>/Excalidraw/assets/<category>/` (override via `$EXCALIDRAW_VAULT_ASSETS`)

Standard categories:
1. **`agent-icons/`** — Custom lab mascots, pixel-art badges, or character sprites representing genuinely agentic controllers/orchestrators (do not place agent mascots on passive frozen predictors or databases).
2. **`modality-data-icons/`** — Physical sensors, modalities, domains, and input sources (e.g., `ecg.png`, `xray.png`, `ehr.png`, `hospital.png`, `speech.png`).
3. **`ml-system-icons/`** — Model properties, evaluation metrics, memory, and control actions (e.g., `lock.png`, `snowflake.png`, `barchart.png`, `brain.png`, `bullseye.png`, `stopwatch.png`, `medal.png`, `coin.png`, `warn.png`, `magnify.png`, `shuffle.png`, `puzzle.png`, `shield.png`).
4. **`mini-plots/<paper-slug>/`** — Paper-specific hand-drawn (`matplotlib` `plt.xkcd()`) miniature scientific plots illustrating actual signal degradations, OOD shifts, rank reversals, or decay curves.

### 2. Auto-Acquiring Missing Icons (`OpenMoji` via Iconify SVG API)
Whenever a diagram needs a noun or action icon not yet in `~/.local/share/figure-assets/<category>/`, auto-acquire it from **OpenMoji** (CC BY-SA 4.0, 4,000+ icons drawn with uniform 2px dark charcoal outlines and flat pastel fills that blend seamlessly with Excalidraw):
```bash
# 1. Search OpenMoji slugs by keyword:
python3 ~/.claude/skills/excalidraw-diagram/references/fetch_openmoji_icon.py --search "microscope"

# 2. Auto-fetch SVG -> Playwright transparent 1:1 PNG -> save into category (& mirror to Obsidian vault if set):
cd ~/.claude/skills/excalidraw-diagram/references
uv run python fetch_openmoji_icon.py --fetch microscope --category ml-system-icons --name microscope.png --sync-vault
```

### 3. Generating Hand-Drawn Scientific Mini-Plots (`matplotlib` `plt.xkcd()`)
Icons represent *nouns*; **scientific phenomena** (noisy signals, OOD shifts, stratified rank reversals, degradation curves, memory decay) should be illustrated with tiny axis-minimal `matplotlib` plots inside `with plt.xkcd(scale=0.65, length=85, randomness=1.4):` using colors from `references/color-palette.md`, exported with `transparent=True, dpi=260, bbox_inches="tight"`, and stored under `mini-plots/<paper-slug>/`.

### 4. Embedding Categorized Assets
- **Obsidian Excalidraw (`.md`)**: Register `"__obsidian_embedded_files__": {"<40-char-sha1-fileId>": "[[assets/<category>/<filename>.png]]"}` on the top-level JSON before running `obsidian_excalidraw.py pack`.
- **Standalone `.excalidraw`**: Populate top-level `"files": {"<fileId>": {"id": "<fileId>", "mimeType": "image/png", "dataURL": "data:image/png;base64,...", "created": 1}}`.

---

## Core Visual Philosophy

**Diagrams should ARGUE, not DISPLAY.**
- **The Isomorphism Test**: If you removed all text, would the topology, contrast, icons, and mini-plots still communicate the core argument?
- **Highlight What Matters**: Visually distinguish the core conceptual contribution and how it changes system behavior (e.g., bold 3px accent frames and semantic pastel cards) rather than giving every box identical visual weight.
- **Planar Non-Crossing Routing**: Route feedback loops through dedicated outer gutters or inter-panel corridors so arrows never cross unrelated boxes, labels, or other arrows.

---

## Text & Native LaTeX Equation Rules

1. **Concise, Human Labels (2–5 words per node)**:
   - **Never use middle-dot word separators (`·`, e.g., `physics · SQI · shift`)** — that punctuation pattern reads immediately like AI-generated shorthand. Use natural commas or short phrases.
2. **Minimal, High-Value Equations**:
   - Do not scatter raw underscore pseudo-math (`C_m(t,z)`, `R_m,i,t`, `D_train`) across text boxes. Keep math to **1–3 essential formulas** that clarify a core mechanism.
3. **Native Obsidian Excalidraw LaTeX (`$$...$$`)**:
   - Insert equations as Excalidraw `image` elements with a 40-char hex `fileId`, `"status": "pending"`, `"strokeColor": "#1e1e1e"`, and `"customData": {"latex": "e_{m,i,t} = y_{i,t} - \\hat{y}_{m,i,t}"}`.
   - `obsidian_excalidraw.py pack` automatically emits `<fileId>: $$<latex>$$` under `## Embedded Files` (double-click editable in Obsidian!), and `render_excalidraw.py` renders it identically via MathJax 3 SVG.
4. **Obsidian 8-Char Element IDs & `rawText` Sync**:
   - Obsidian's `excalidraw-plugin: parsed` parser matches `## Text Elements` strictly via `/\s\^(.{8})[\n]+/g` (exact 8-character IDs) and reads `rawText ?? originalText ?? text`. Always pack via `obsidian_excalidraw.py pack`, which enforces `[A-Za-z0-9]{8}` IDs across all elements/bindings and syncs `rawText`.

---

## Large / Comprehensive Diagram Strategy

Build complex figures **section by section** rather than dumping a single giant JSON blob:
1. Plan visual zones, corridors for feedback loops, and categorized assets/mini-plots first.
2. Generate or fetch all needed icons (`fetch_openmoji_icon.py`) and mini-plots (`plt.xkcd()`) into `~/.local/share/figure-assets/<category>/`.
3. Construct the Excalidraw scene cleanly with grouped node cards (`groupIds`) so icons, titles, and containers move together when tweaked by hand.
4. **Mandatory Render-View-Fix Loop**: Run `render_excalidraw.py`, visually inspect the rendered PNG at full resolution, and fix any text clipping, tight borders, or arrow tangles (typically 2–3 passes) before delivering.

---

## Quality Checklist

1. **Consolidated Style**: Matches `references/color-palette.md` (`roughness: 1`, `fontFamily: 8` Comic Shanns, `opacity: 100`, semantic pastel fills + darker strokes).
2. **Vivid Illustration**: Physical modalities, model states, actions, and curves are visualized with categorized icons and `plt.xkcd()` mini-plots rather than text-only cards.
3. **Human Labeling**: Concise labels; zero `·` middle-dot word lists; zero raw underscore pseudo-math.
4. **Native LaTeX**: Essential formulas use `image` + `customData.latex` (`$$...$$`).
5. **Planar Arrows & Clean Spacing**: Zero arrow-over-box or arrow-over-label collisions; generous margins inside every container.
6. **Verified Render & Parser Hygiene**: Rendered to PNG and visually inspected; Obsidian `.md` packed with 8-character `[A-Za-z0-9]{8}` IDs and synced `rawText`.
