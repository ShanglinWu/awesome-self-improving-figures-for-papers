---
name: self-improving-figures
description: Create, compile, and co-evolve personalized, stylish scientific paper figures (teasers, method overviews, architectures) on an editable Excalidraw canvas—combining a self-improving categorized asset library, personal style/taste memory, gold paper figure references, native LaTeX math, and single- or multi-machine human-in-the-loop editing.
---

# Self-Improving Scientific Figures for Papers

Build **personalized, stylish, 100% editable scientific figures** (powered by [Excalidraw](https://excalidraw.com/)) that grow more tailored to the researcher with every paper, rather than producing generic, look-alike AI boxes.

This skill works seamlessly across:
- **Standalone coding agents** (`Claude Code`, `Codex`, `Gemini / Antigravity`, `OpenCode`, `Pi`) and **upper-layer multi-agent orchestrators** (`T3 Code`, `Orca`, `Herdr`).
- **Plug-and-play single-machine setups** (zero prerequisites—outputs self-contained `.excalidraw` files for VS Code, Cursor, or `https://excalidraw.com`, plus high-DPI `.png`), **local Obsidian Excalidraw**, and **multi-machine Laptop $\leftrightarrow$ GPU/Linux Server workflows**.

---

## First-Time Check (`doctor`)

Workspace memory lives at `~/.local/share/self-improving-figures/` (override with `$SELF_IMPROVING_FIGURES_HOME`). Check status anytime:

```bash
python3 ~/.claude/skills/self-improving-figures/references/paperfig.py doctor
```

If headless Chromium is not yet installed for compilation:
```bash
cd ~/.claude/skills/self-improving-figures/references
uv sync && uv run playwright install chromium
```

---

## Learn From a Figure by Building Components

This is the default method whenever the researcher shares a figure to learn from, their own or someone else's. A saved screenshot only helps imitation. A rebuilt component can be reused in every later figure.

1. **Keep the reason.** Save the figure with `gold add`, its source, whether it is the researcher's own work, and what they like about it in their words.
2. **Take it apart by visual device.** Look for how it shows depth, zoom, grouping, flow, state or repetition, instead of describing its overall look.
3. **Name the meaning.** For each device, write what it tells the reader and when to use it. Skip a device that is only decoration.
4. **Check the library first.** Extend an existing component with a parameter when possible. Add a new one only for a new device.
5. **Rebuild it generically.** Write a parameterized function in `components3d.py` that emits native, grouped, editable elements. Borrow the device from other authors' figures, never their artwork, mascots, text or content.
6. **Register it.** Add a sample to `_samples()` and run `python3 components3d.py` to rebuild the `.excalidrawlib` and the sheet. Render the sheet to `components3d.png`, inspect it, and add a line to `assets/README.md`.
7. **Prove it in a real figure.** When a part needs a fix there, fix the component, so later figures inherit it.

Apply the same method after finishing any figure: lift parts that are new and likely to recur into the library. Report which components were added or changed. Style rules inferred along the way stay candidates until the researcher approves them.

---

## The 6-Step Self-Improving Human-in-the-Loop Lifecycle

Run every figure task as a **co-evolving loop** where both the agent and the researcher refine the figure AND consolidate reusable assets and taste:

### Step 1: Load Personal Style, Categorized Assets & Reference Sources
Before designing layout or writing JSON, read the researcher's four persistent memory stores:
1. **Style & Taste Profile**: `~/.local/share/self-improving-figures/style/style-profile.md` (active `fontFamily`, `roughness`, semantic palette, and learned personal taste rules).
2. **Gold Reference Collection & Top-Conf Figure Gallery (`https://topconf-paper-figure-gallery.cn/`)**:
   - Always check local curated exemplars first: `python3 .../paperfig.py gold list`.
   - **Whenever the user asks to initialize from a reference source or refine referring to a reference source**, search and download real top-conference exemplars (`5,595+` main/teaser/framework/conceptual figures across **ICLR, ICML, NeurIPS, CVPR, ACL, AAAI**, filterable by `--venue`, `--pattern`, `--tier oral|spotlight|best`, `--year`, and keywords):
     ```bash
     PAPERFIG=~/.claude/skills/self-improving-figures/references/paperfig.py
     python3 "$PAPERFIG" gallery search "agent" --venue icml --pattern framework --tier oral --limit 6
     python3 "$PAPERFIG" gallery fetch <figure-id>
     ```
   - Visually inspect the downloaded reference image(s) (`~/.local/share/self-improving-figures/gold-references/gallery/<figure-id>.jpg`) to study their **panel topology, reading order, visual density, and contrast structure**, then render the user's scientific content in the user's own `style-profile.md` aesthetic (never copy unrelated scientific claims or text). If a fetched gallery figure proves especially effective, promote it into the permanent gold collection via `--save-gold --notes "..."`.
3. **Categorized Asset Inventory**: `python3 .../paperfig.py asset list` (reuse existing mascots and domain icons before fetching new ones).
4. **Component Library**: view `~/.local/share/self-improving-figures/assets/3d-components/components3d.png` and compose from these editable parts before drawing a new structure from scratch:
   ```python
   import sys; from pathlib import Path
   sys.path.insert(0, str(Path.home() / ".local/share/self-improving-figures/assets/3d-components"))
   from components3d import Canvas, PALETTE   # grid_plane, cone, card_stack, cube, slab, block_arrow
   ```

### Step 2: Pull Latest Canvas (Preserve Human Edits)
If editing an existing `.excalidraw` or Obsidian `.md` figure (or working in `local-obsidian` / `remote-sync` mode), pull the latest file first and keep a snapshot (`before.excalidraw`) so human edits are never overwritten:
```bash
python3 ~/.claude/skills/self-improving-figures/references/paperfig.py sync pull <FigureFile> --local-path ./working_figure
```

### Step 3: Visualize Every Concept (Auto-Acquire Icons + `plt.xkcd()` Mini-Plots + Native LaTeX)
Do **not** draw generic text-only cards. Show what things look like:
1. **Nouns, Modalities & Actions $\rightarrow$ Categorized Icons**:
   - Reuse icons from `assets/{agent-icons,modality-data-icons,ml-system-icons}/` or auto-acquire missing icons from the **OpenMoji API** (4,000+ vector icons with uniform 2px dark outlines and pastel fills):
     ```bash
     python3 ~/.claude/skills/self-improving-figures/references/paperfig.py icon search "microscope"
     cd ~/.claude/skills/self-improving-figures/references
     uv run python paperfig.py icon fetch microscope --category ml-system-icons --name microscope.png
     ```
   - Ingest custom researcher/lab assets into a category whenever supplied:
     ```bash
     python3 ~/.claude/skills/self-improving-figures/references/paperfig.py asset add ./custom_icon.png --category agent-icons
     ```
2. **Signals, Distributions & Curves $\rightarrow$ Hand-Drawn `plt.xkcd()` Mini-Plots**:
   - Render tiny axis-minimal `matplotlib` plots inside `with plt.xkcd(scale=0.65, length=85, randomness=1.4):` using colors from `style-profile.md`, export with `transparent=True, dpi=260, bbox_inches="tight"`, and register under `mini-plots/<paper-slug>/` via `paperfig.py asset add`.
3. **Core Equations $\rightarrow$ Native LaTeX Math (`$$...$$`)**:
   - Keep math selective (1–3 core formulas; never scatter raw underscore pseudo-math like `e_m,i,t` in plain text).
   - Embed formulas as Excalidraw `image` elements with a 40-char hex `fileId`, `"status": "pending"`, `"strokeColor": "#1e1e1e"`, and `"customData": {"latex": "e_{m,i,t} = y_{i,t} - \\hat{y}_{m,i,t}"}`. Both Obsidian Excalidraw (double-click editable!) and headless Playwright (`render_excalidraw.py` via MathJax 3 SVG) render them natively.

### Step 4: Compose & Run the Headless Render-Inspect-Fix Loop (Mandatory)
- Follow `style-profile.md` (`roughness`, `fontFamily`, palette, planar non-crossing arrow corridors, bold hero frames, 2–5 word human labels, **zero AI-style `·` middle-dot word separators**).
- Compile to high-DPI PNG via headless Playwright + MathJax 3 (`render_excalidraw.py` accepts **both** `.excalidraw` and Obsidian `.md`):
  ```bash
  cd ~/.claude/skills/self-improving-figures/references
  uv run python render_excalidraw.py /abs/path/to/working_figure -o /abs/path/to/preview.png
  ```
- **Visually inspect `preview.png`** and run 2–3 fix passes to eliminate any text clipping, arrow intersections, or cramped margins.

### Step 5: Export & Sync Editable Canvas for Human-in-the-Loop Co-Editing
- **Default `local-excalidraw` mode (No Obsidian or multi-machine setup required)**:
  ```bash
  python3 ~/.claude/skills/self-improving-figures/references/paperfig.py export ./raw.excalidraw ./figure1.excalidraw
  ```
  Produces a 100% self-contained `.excalidraw` file (with all PNG icons base64-embedded inside `"files"`), ready to open and hand-edit in VS Code, Cursor, or `https://excalidraw.com`!
- **`local-obsidian` or `remote-sync` (Laptop Obsidian $\leftrightarrow$ Linux/GPU Server) mode**:
  ```bash
  python3 ~/.claude/skills/self-improving-figures/references/paperfig.py export ./raw.excalidraw ./Figure1.md
  python3 ~/.claude/skills/self-improving-figures/references/paperfig.py sync push Figure1.md --local-path ./Figure1.md
  ```
  Automatically normalizes all IDs to Obsidian's strict 8-character `[A-Za-z0-9]{8}` format, syncs `rawText == originalText == text`, writes `<Stem>.bak-YYYYMMDD` backups, and updates the researcher's live Obsidian panel.

### Step 6: Co-Improve & Consolidate After Human Edits / Feedback
Whenever the researcher edits the canvas on their laptop/editor or gives style feedback:
1. Run `learn-edits` to extract concrete style deltas (font/size changes, palette tweaks, label compression, layout spacing) into `style/taste-memory.jsonl`:
   ```bash
   python3 ~/.claude/skills/self-improving-figures/references/paperfig.py learn-edits \
     --before ./previous_draft.excalidraw \
     --after ./human_edited_figure.md \
     --note "Optional summary of user feedback"
   ```
2. Update durable preferences in `~/.local/share/self-improving-figures/style/style-profile.md`, file any newly created icons/mini-plots under `assets/<category>/`, lift recurring parts into the component library (see *Learn From a Figure by Building Components*), and register exemplary finished figures or external inspirations via `paperfig.py gold add`.
