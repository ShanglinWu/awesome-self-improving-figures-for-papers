# Awesome Excalidraw for Papers

An agent skill (`Claude Code`, `Codex`, `Antigravity / Gemini`, `Pi`) for creating **100% editable scientific teaser, method, and architecture figures** in Excalidraw and **Obsidian Excalidraw**—with a consolidated personal style, auto-acquired comic icons, hand-drawn scientific mini-plots, native MathJax equations, and automated Playwright visual QA.

![Signature Excalidraw Paper Figure Showcase](docs/showcase.png)

---

## Why This Exists: What Makes Your Figures *Yours*

Most AI-generated paper figures fail in one of two ways:
1. **Uneditable raster blobs** from text-to-image models where fixing one typo or nudging one arrow breaks the rest of the figure.
2. **Generic "wall-of-text" vector boxes** with clashing clip-art and zero visual personality.

Great research groups have an unmistakable visual identity across papers, slides, and grant proposals. This skill gives your coding agents two compounding capabilities that make your figures unmistakably **yours**:

### 1. Consolidate Your Signature Style + Auto-Acquire Cohesive Icons
- **One file defines your visual identity** (`excalidraw-diagram/references/color-palette.md`): stroke roughness (`roughness: 1` hand-drawn comic vs. `0` geometric vector), typography (`Comic Shanns`, `Excalifont`, or `Helvetica`), and semantic pastel swatches matched to Excalidraw's native OpenColor picker. Edit it once and every future figure across every agent inherits your style.
- **Auto-acquire missing icons on demand** (`fetch_openmoji_icon.py`): instead of leaving plain text boxes or scraping mismatched web PNGs, the agent queries 4,000+ **OpenMoji** vector SVGs (CC BY-SA 4.0, drawn with uniform 2px dark outlines and flat pastel fills), rasterizes them via headless Chromium with transparent backgrounds, auto-crops them 1:1, and drops them straight into your asset library.
- **Visualize phenomena with hand-drawn `plt.xkcd()` mini-plots**: icons represent *nouns* (sensors, hospitals, locks, memory); *scientific phenomena* (distribution shifts, signal degradation, stratified rank reversals, decay curves) are rendered as transparent `matplotlib` `plt.xkcd()` miniature curves using your exact palette colors.

### 2. Categorized Asset Management That Compounds Across Papers
Instead of dumping ad-hoc `.png` files into one messy folder every deadline, reusable visual vocabulary is organized by semantic category under `~/.local/share/figure-assets/` (and mirrored into your Obsidian Excalidraw `assets/` folder if you use Obsidian):

```text
~/.local/share/figure-assets/
├── agent-icons/           # Your lab's custom mascots / badges for agentic controllers
├── modality-data-icons/   # Sensors, clinical/physical modalities, domains (ecg, xray, hospital...)
├── ml-system-icons/       # Model states, metrics, memory, actions (lock, brain, puzzle, shield...)
└── mini-plots/<paper>/    # Paper-specific transparent plt.xkcd() curves & distributions
```

Every icon or mascot you curate for Paper 1 stays indexed and ready for Paper 2, slides, and posters.

---

## Native Obsidian Excalidraw + Two-Way Human–Agent Editing

Works seamlessly with both standalone `.excalidraw` files and **Obsidian Excalidraw** (`.md` with `excalidraw-plugin: parsed` and `compressed-json`):
- **True two-way editing**: initialize or tweak a drawing by hand in Obsidian on your laptop, then let your agent unpack, refine layout, compile to PNG, inspect visually, and pack back (`obsidian_excalidraw.py`) with automatic `.bak-YYYYMMDD.md.txt` backups, strict 8-character block-ID normalization, and `rawText` synchronization.
- **Native `$$LaTeX$$` equations**: embeds formulas as native Obsidian Excalidraw `$$...$$` entries in `## Embedded Files`—double-click editable in Obsidian and rendered identically via MathJax 3 SVG in headless Playwright (`render_excalidraw.py`).
- **Automated Render-Inspect-Fix loop**: the agent compiles every draft to high-DPI PNG, inspects its own output for text clipping or arrow collisions, and iterates before handing the file back.

---

## Quick Start

### 1. Install Across Your Coding Agents

```bash
git clone https://github.com/ShanglinWu/awesome-excalidraw-for-papers.git
cd awesome-excalidraw-for-papers
./install.sh --all-agents --setup-renderer
```

`install.sh` installs `excalidraw-diagram` into `~/.claude/skills/excalidraw-diagram`, links it into `~/.codex/skills`, `~/.gemini/config/skills`, and `~/.pi/agent/skills`, seeds `~/.local/share/figure-assets/` with categorized starter icons (preserving any existing assets), and sets up headless Playwright Chromium via `uv`.

### 2. Make the Style Yours (30 Seconds)

1. Edit `~/.claude/skills/excalidraw-diagram/references/color-palette.md` to choose your signature preset (default: hand-drawn comic `roughness: 1` + `Comic Shanns` `fontFamily: 8` + OpenColor pastels) or your lab's custom hex palette.
2. Drop any custom lab/agent mascots (`256×256` transparent PNGs) into `~/.local/share/figure-assets/agent-icons/`.

### 3. Auto-Acquire New Icons Anytime

Your agent runs this automatically when a concept needs a new icon, or you can run it directly:

```bash
# Search 4,000+ OpenMoji comic-outlined icons:
python3 ~/.claude/skills/excalidraw-diagram/references/fetch_openmoji_icon.py --search "microscope"

# Auto-fetch, rasterize to transparent 1:1 PNG, and file under a category:
cd ~/.claude/skills/excalidraw-diagram/references
uv run python fetch_openmoji_icon.py \
  --fetch microscope \
  --category ml-system-icons \
  --name microscope.png
```

To automatically mirror newly fetched icons into an Obsidian Excalidraw vault (locally or over SSH to another machine), set:

```bash
export EXCALIDRAW_VAULT_ASSETS="/path/to/ObsidianVault/Excalidraw/assets"
# or across machines:
export EXCALIDRAW_VAULT_ASSETS="user@your-mac:/path/to/ObsidianVault/Excalidraw/assets"
```

---

## Repository Structure

```text
awesome-excalidraw-for-papers/
├── install.sh                                   # Multi-agent skill & asset-library installer
├── docs/showcase.png                            # Rendered showcase figure
├── assets-template/                             # Starter categorized asset taxonomy
│   ├── agent-icons/                             # Drop your custom agent mascots here
│   ├── modality-data-icons/                     # Starter sensor & modality icons
│   ├── ml-system-icons/                         # Starter ML state & action icons
│   └── mini-plots/example_mini_plots.py         # Hand-drawn plt.xkcd() mini-plot recipe
└── excalidraw-diagram/                          # Agent Skill package
    ├── SKILL.md                                 # Design rules, asset workflow & QA checklist
    └── references/
        ├── color-palette.md                     # Single source of truth for your figure style
        ├── fetch_openmoji_icon.py               # Auto-search & rasterize OpenMoji SVG icons
        ├── obsidian_excalidraw.py               # Lossless Obsidian .md <-> .excalidraw packer
        ├── render_excalidraw.py                 # Headless Playwright + MathJax 3 PNG compiler
        ├── render_template.html                 # Excalidraw SVG + MathJax 3 browser harness
        ├── element-templates.md                 # Shape, arrow & native LaTeX JSON templates
        └── json-schema.md                       # Excalidraw + Obsidian schema reference
```

---

## License & Acknowledgments

- Code and skill instructions: [MIT License](LICENSE).
- Core Playwright validation loop inspired by [`coleam00/excalidraw-diagram-skill`](https://github.com/coleam00/excalidraw-diagram-skill).
- Starter comic icons in `assets-template/` from [OpenMoji](https://openmoji.org/) (CC BY-SA 4.0).
