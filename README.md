# Awesome Self-Improving Figures for Papers

As AI figure-drawing skills and image prompts spread across academic writing, **paper figures are starting to look identically templated**—the same cookie-cutter card grids, clashing clip-art, or uneditable raster blobs where fixing one symbol ruins the rest of the layout.

That is not what scientific figures should look like. Every researcher and lab has a distinct way of thinking and arguing visually, and your teaser, method, and architecture figures should reflect **your own personal style and taste**.

**Our philosophy:** Enable **self-improving, high-craft figure personalization with a human in the loop**. Rather than treating figure generation as a stateless one-shot prompt, this repository provides a **practical, plug-and-play starting point**—powered by [Excalidraw](https://excalidraw.com/) as a 100% editable canvas—where every figure you draw and every tweak you make by hand expands your visual assets and sharpens your agent's understanding of your style.

![A figure you like is taken apart into editable components. Components, style and taste, and gold references form three levels of figure memory. Your next figure reuses the components, and your edits teach your taste.](docs/figure-memory.png)

This overview was drawn with the component library it describes. Open the editable source, [`docs/figure-memory.excalidraw`](docs/figure-memory.excalidraw), in Excalidraw.

---

## How It Self-Improves With You (Human + Agent Co-Evolution)

Instead of starting from zero every deadline, `self-improving-figures` maintains a lightweight personal memory workspace (`~/.local/share/self-improving-figures/`) across these pillars:

### Learn From a Figure by Building Components
A saved screenshot only helps imitation. A rebuilt component can be reused in every later figure. When you share a figure you like, the agent:

1. records why you like it, in your words, and where it came from;
2. takes it apart by visual device (depth, zoom, grouping, flow) and writes down what each device tells the reader;
3. rebuilds each useful device as a parameterized, editable Excalidraw component, without copying the original artwork or content;
4. uses it in a real figure, and fixes the component itself when something looks wrong.

The starter library has seven parts: tilted grid plane, projection cone, card stack, cube, ghost cube, slab and block arrow. Agents call `components3d.py`. To draw by hand, import `components3d.excalidrawlib` into the Excalidraw library panel.

![Starter component library](workspace-template/assets/3d-components/components3d.png)

### 1. Categorized Visual Assets (OpenMoji API + Your Own Assets + `xkcd` Mini-Plots)
- **Auto-acquired cohesive icons**: Queries 4,000+ vector icons from the **OpenMoji API** (uniform 2px dark outlines and flat pastel fills), rasterizes them via headless Chromium with transparent backgrounds, auto-crops them 1:1, and files them by semantic category (`agent-icons/`, `modality-data-icons/`, `ml-system-icons/`).
- **Your custom lab assets**: Register your own mascots, domain icons, or device illustrations (`paperfig.py asset add`) into categorized folders so they carry across papers, slides, and posters.
- **Hand-drawn scientific mini-plots**: Renders distributions, signal artifacts, rank reversals, and decay curves as transparent `matplotlib` `plt.xkcd()` miniature plots (`mini-plots/<paper>/`) matched to your palette, replacing walls of text with actual visual evidence.

### 2. Evolving Style & Taste Memory (`style-profile.md` + `learn-edits`)
- **Single source of style truth**: Typography (`Comic Shanns`, `Excalifont`, or `Helvetica`), stroke roughness, layout density, and semantic pastel swatches live in `style/style-profile.md`.
- **Learns directly from your hand edits**: Every element on the Excalidraw canvas remains 100% editable by you. Running `paperfig.py learn-edits --before draft --after edited` diffs your manual canvas adjustments (font sizes, color swaps, shorter labels, wider spacing) and logs concrete taste deltas into `style/taste-memory.jsonl` so future drafts match your taste automatically.

### 3. Gold Reference Collection + Top-Conf Figure Gallery (`5,500+` Exemplars)
- **Built-in Top-Conference Gallery search**: Connects directly to [**Top-Conf Figure Gallery**](https://topconf-paper-figure-gallery.cn/) (`5,595+` curated teaser, conceptual, framework, pipeline, architecture, and taxonomy figures across **ICLR, ICML, NeurIPS, CVPR, ACL, and AAAI**). Ask your agent to *initialize from a reference source* or *refine referring to a reference source*, and `paperfig.py gallery search/fetch` retrieves real Oral/Best-Paper layouts to study panel topology and visual hierarchy—while rendering your paper's mechanism in *your* personal style.
- **Curate your own favorites**: Promote favorite gallery figures (`--save-gold`) or local snapshots (`paperfig.py gold add`) into `gold-references/` so your layout taste compounds over time.

### 4. Native Editable LaTeX Math (`$$...$$`) & Headless Visual QA
- Essential formulas are embedded as native MathJax `$$...$$` elements—double-click editable in Obsidian Excalidraw and rendered identically via MathJax 3 SVG in headless Playwright (`render_excalidraw.py`).
- Before handing a draft to you, the agent compiles the figure to high-DPI PNG, visually inspects its own output for text clipping or arrow collisions, and iterates fixes in a closed loop.

---

## Built for Multi-Agent & Multi-Machine Workflows (Yet Plug-and-Play on One Laptop)

Modern ML research rarely happens in one window:
- **Multi-Agent Ready**: Installs across standalone coding agents (**Claude Code**, **Codex**, **Gemini / Antigravity**, **OpenCode**, **Pi**) and fits naturally beneath upper-layer multi-agent orchestrators (**T3 Code**, **Orca**, **Herdr**)—where experiment agents generate data curves, figure agents compose and Playwright-verify the canvas, and all agents share one unified style and asset memory.
- **Multi-Machine Ready**: Experiments and data often live on remote Linux/GPU servers while you read and edit on your personal laptop. Agents compile, view, and refine headlessly on the server while syncing live to a human-visible **Obsidian Excalidraw** (or VS Code) panel on your laptop with automatic `.bak` backups.
- **100% Plug-and-Play Without Obsidian or Multi-Machine SSH**: If you work on a single machine, do not use Obsidian, and have no prior Excalidraw skill installed, the default `local-excalidraw` mode works immediately—outputting self-contained `.excalidraw` files (with all icons base64-embedded) that open straight in **VS Code**, **Cursor**, or **[excalidraw.com](https://excalidraw.com)** alongside high-DPI PNGs.

---

## Quick Start (60 Seconds, Zero Prior Setup Required)

### 1. Install

```bash
git clone https://github.com/ShanglinWu/awesome-self-improving-figures-for-papers.git
cd awesome-self-improving-figures-for-papers
./install.sh --all-agents
```

Verify your setup anytime:

```bash
python3 ~/.claude/skills/self-improving-figures/references/paperfig.py doctor
```

### 2. Choose Your Editing Mode (Works Out of the Box in Mode A)

| Your Setup | What to Do | How You View & Edit |
|------------|------------|---------------------|
| **A. Single Machine (Default, Zero Config)** | Nothing! Already active after `./install.sh` | Open self-contained `.excalidraw` in **VS Code / Cursor** (*Excalidraw* extension) or drag onto **[excalidraw.com](https://excalidraw.com)** |
| **B. Single Machine + Obsidian** | `python3 ~/.claude/skills/self-improving-figures/references/paperfig.py config --mode local-obsidian --vault-dir ~/Documents/Vault/Excalidraw` | Live `.md` canvas + double-click `$$LaTeX$$` inside **Obsidian Excalidraw** |
| **C. Multi-Machine (Servers $\leftrightarrow$ Laptop)** | See [`docs/multi-machine-setup.md`](docs/multi-machine-setup.md) (SSH/Tailscale or Git/Syncthing) | Agents compile & refine on Linux servers; you inspect & hand-edit live on your laptop |

### 3. Draw, Co-Edit, and Watch Your Style Compound

Ask any of your coding agents:
> *"Draw a two-column method overview figure for our paper using `self-improving-figures`. Visualize the input modalities and distribution shift instead of using text-only boxes, include our core objective in native LaTeX, and verify the layout."*

Manage and grow your personal visual identity anytime via `paperfig.py`:

```bash
PAPERFIG=~/.claude/skills/self-improving-figures/references/paperfig.py

# Auto-search & fetch cohesive comic-outlined icons from OpenMoji (4,000+ SVGs):
python3 "$PAPERFIG" icon search "microscope"
(cd ~/.claude/skills/self-improving-figures/references && \
  uv run python paperfig.py icon fetch microscope --category ml-system-icons --name microscope.png)

# Add your own custom mascot or domain illustration by category:
python3 "$PAPERFIG" asset add ./my_lab_mascot.png --category agent-icons
python3 "$PAPERFIG" asset list

# Search & fetch real Oral / Best-Paper exemplars from Top-Conf Figure Gallery (5,500+ figures):
python3 "$PAPERFIG" gallery search "agent" --venue icml --pattern framework --tier oral
python3 "$PAPERFIG" gallery fetch icml2026-0107 --save-gold --notes "Clean left foil + right closed-loop cycle"

# Or curate a local figure from a paper PDF into your Gold Collection:
python3 "$PAPERFIG" gold add \
  --id "icml-teaser-loop" \
  --title "Foil Contrast + Closed-Loop Overview" \
  --venue "ICML" \
  --pattern "Compact baseline failure strip on left + closed feedback architecture on right" \
  --notes "Immediate visual contrast with minimal prose." \
  --file ./inspiration.png

# After you tweak a figure by hand, teach the skill your taste deltas:
python3 "$PAPERFIG" learn-edits --before ./agent_draft.excalidraw --after ./my_edited.excalidraw
```

---

## Repository Layout

```text
awesome-self-improving-figures-for-papers/
├── install.sh                                       # Zero-config multi-agent installer
├── docs/
│   ├── figure-memory.png                            # Overview figure
│   ├── figure-memory.excalidraw                     # Editable source of the overview
│   └── multi-machine-setup.md                       # Single-machine, Obsidian & Server <-> Laptop guide
├── workspace-template/                              # Seeded into ~/.local/share/self-improving-figures/
│   ├── config.json                                  # Active mode (local-excalidraw | local-obsidian | remote-sync)
│   ├── style/style-profile.md                       # Personal typography, layout, palette & taste memory
│   ├── gold-references/index.json                   # Curated exemplar paper figures & layout archetypes
│   └── assets/                                      # Icons, xkcd mini-plots & 3d-components/ library
└── skills/
    └── self-improving-figures/                      # Standalone multi-agent skill package
        ├── SKILL.md                                 # 6-step human-in-the-loop self-improving workflow
        └── references/
            ├── paperfig.py                          # CLI: doctor, config, icon, asset, gold, learn-edits, sync
            ├── obsidian_excalidraw.py               # Standalone .excalidraw & lossless Obsidian .md packer
            ├── render_excalidraw.py                 # Headless Playwright + MathJax 3 PNG compiler
            └── render_template.html                 # Excalidraw SVG + MathJax 3 browser harness
```

---

## License & Credits

- Released under the [MIT License](LICENSE).
- Powered by the open-source [Excalidraw](https://excalidraw.com/) canvas ecosystem.
- Starter icons in `workspace-template/assets/` sourced from [OpenMoji](https://openmoji.org/) (CC BY-SA 4.0).
