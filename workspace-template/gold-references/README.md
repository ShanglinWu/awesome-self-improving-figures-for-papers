# Gold Reference Collection (`gold-references/`)

Store snapshots (`.png`, `.jpg`, `.pdf`) and design notes of great scientific figures from papers you admire so your agents study real visual composition and layout taste before drawing new figures.

Add a new exemplar anytime:

```bash
python3 ~/.claude/skills/self-improving-figures/references/paperfig.py gold add \
  --id "icml-closed-loop-teaser" \
  --title "Two-Panel Foil Contrast + Closed-Loop Method Overview" \
  --venue "ICML" \
  --pattern "Left narrow baseline failure foil (24% width) vs. Right closed-loop architecture (76% width)" \
  --notes "Asymmetric width immediately tells the reader what breaks in prior work and how the feedback loop fixes it." \
  --file /path/to/exemplar_figure.png
```
