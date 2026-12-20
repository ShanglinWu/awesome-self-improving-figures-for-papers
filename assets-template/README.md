# Categorized Figure Asset Library

Organize every reusable icon, custom mascot, and scientific mini-plot by semantic category so your visual vocabulary compounds across papers instead of starting from scratch every deadline.

## Directory Taxonomy (`~/.local/share/figure-assets/`)

- **`agent-icons/`** — Your lab's custom mascots, pixel-art badges, or character sprites for agentic controllers and multi-agent roles.
- **`modality-data-icons/`** — Physical sensors, clinical/scientific modalities, domains, and input sources (`ecg.png`, `xray.png`, `hospital.png`, `speech.png`, ...).
- **`ml-system-icons/`** — Model properties, evaluation metrics, memory, and system actions (`lock.png`, `snowflake.png`, `barchart.png`, `brain.png`, `bullseye.png`, `stopwatch.png`, `medal.png`, `puzzle.png`, `shield.png`, `magnify.png`, `shuffle.png`, ...).
- **`mini-plots/<paper-slug>/`** — Paper-specific hand-drawn (`matplotlib` `plt.xkcd()`, `transparent=True`) miniature plots showing real signal degradations, distribution shifts, rank reversals, or decay curves.

## Auto-Acquiring New Cohesive Icons

Run `fetch_openmoji_icon.py` from `excalidraw-diagram/references/` to search 4,000+ OpenMoji vector icons (CC BY-SA 4.0, uniform 2px dark outlines + flat pastel fills) and rasterize them directly into the right category folder.
