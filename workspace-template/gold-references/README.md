# Gold Reference Collection & Top-Conf Figure Gallery (`gold-references/`)

Store snapshots (`.png`, `.jpg`, `.pdf`) and design notes of great scientific figures from papers you admire so your agents study real visual composition and layout taste before drawing or refining figures.

## 1. Live Search Across 5,500+ Top-Conference Figures (`https://topconf-paper-figure-gallery.cn/`)

`paperfig.py gallery` connects directly to [**Top-Conf Figure Gallery**](https://topconf-paper-figure-gallery.cn/) (`ICLR`, `ICML`, `NeurIPS`, `CVPR`, `ACL`, `AAAI` main & teaser figures), caching the catalog locally for instant queries:

```bash
PAPERFIG=~/.claude/skills/self-improving-figures/references/paperfig.py

# Search by keyword, venue, visual pattern (teaser|conceptual|framework|pipeline|architecture|taxonomy), and tier:
python3 "$PAPERFIG" gallery search "multi-agent" --venue icml --pattern framework --tier oral

# Download a reference figure locally for visual inspection (and optionally save to permanent Gold Collection):
python3 "$PAPERFIG" gallery fetch icml2026-0107 --save-gold --notes "Asymmetric left problem foil + right closed-loop agent cycle"
```

## 2. Add Your Own Local PDF / PNG Exemplar

```bash
python3 ~/.claude/skills/self-improving-figures/references/paperfig.py gold add \
  --id "icml-closed-loop-teaser" \
  --title "Two-Panel Foil Contrast + Closed-Loop Method Overview" \
  --venue "ICML" \
  --pattern "Left narrow baseline failure foil (24% width) vs. Right closed-loop architecture (76% width)" \
  --notes "Asymmetric width immediately tells the reader what breaks in prior work and how the feedback loop fixes it." \
  --file /path/to/exemplar_figure.png
```
