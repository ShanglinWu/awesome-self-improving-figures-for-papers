# Categorized Visual Asset Library (`assets/`)

Every icon, custom mascot, and miniature scientific plot is organized by semantic category so your personal visual vocabulary compounds across papers:

- `agent-icons/` — Custom mascots, badges, or sprites for agentic controllers and orchestrators.
- `modality-data-icons/` — Sensors, data modalities, domains, and input sources (`ecg.png`, `xray.png`, `hospital.png`, `patient.png`, `speech.png`, ...).
- `ml-system-icons/` — Model states, evaluation metrics, memory, and system behaviors (`lock.png`, `snowflake.png`, `barchart.png`, `brain.png`, `bullseye.png`, `stopwatch.png`, `medal.png`, `puzzle.png`, `shield.png`, `magnify.png`, `shuffle.png`, `warn.png`, ...).
- `mini-plots/<paper-slug>/` — Paper-specific transparent `matplotlib` `plt.xkcd()` curves and distributions.
- `3d-components/` — Editable 3D parts: `grid_plane`, `cone`, `card_stack`, `cube` (and ghost), `slab`, `block_arrow`. Agents: `from components3d import Canvas` (`components3d.py`). By hand: import `components3d.excalidrawlib` into the Excalidraw library panel. Preview: `components3d.png`. Depth must carry meaning.
