# Personal Figure Style & Taste Profile (`style-profile.md`)

Single source of truth for your figure aesthetic. Both you and your coding agents read and update this file as your visual taste evolves across papers (`paperfig.py learn-edits` logs candidate refinements from your manual canvas edits into `taste-memory.jsonl`).

---

## 1. Typography, Stroke & Canvas Defaults

| Property | Active Value | Notes / Alternatives |
|----------|--------------|----------------------|
| `roughness` | `1` | Hand-drawn organic strokes (`0` for crisp architectural vector) |
| `fontFamily` | `8` (`Comic Shanns`) | `5` for `Excalifont`, `2` for clean `Helvetica` / sans-serif |
| `fillStyle` | `"solid"` | Clean pastel fills (`"hachure"` for sketchy shading) |
| `roundness` | `{"type": 3}` | Smooth rounded corners on cards |
| `opacity` | `100` | Encode hierarchy via scale, border weight, and hue rather than alpha |
| `strokeWidth` | `2` (`3` on hero modules) | Visually highlight core contribution frames |
| Canvas background | `#ffffff` | Pure white paper background |

---

## 2. Semantic Palette (Excalidraw OpenColor Pastels)

Pair light pastel fills with `#1e1e1e` charcoal or a darker same-hue stroke so selecting any element in Excalidraw highlights a native swatch.

| Semantic Role | Fill (`backgroundColor`) | Stroke (`strokeColor`) |
|---------------|--------------------------|------------------------|
| Data / Input / Reference | `#a5d8ff` | `#1971c2` |
| Active Loop / Positive Gain | `#b2f2bb` | `#2f9e44` |
| Target / Trigger / Anchor | `#ffd8a8` | `#e8590c` / `#f08c00` |
| Memory / Latent / Style Identity | `#d0bfff` | `#6741d9` |
| Baseline Foil / Failure / Guardrail | `#ffc9c9` | `#e03131` |
| Neutral Pool / Standard Step | `#f1f3f5` | `#495057` |
| Inner Sub-Card | `#ffffff` | `#1e1e1e` |

---

## 3. Consolidated Layout & Taste Rules (Co-Evolved with Human Edits)

- **Visualize concepts instead of writing text walls**: Represent sensors, modalities, states, and actions with categorized comic icons (`assets/`), and represent distributions, signal artifacts, or performance curves with miniature transparent `plt.xkcd()` plots.
- **Natural, compact labels (2–5 words)**: Never separate words with AI-style middle dots (`·`, e.g., `physics · SQI · shift`). Use natural commas or concise phrases.
- **Selective native LaTeX math (`$$...$$`)**: Include 1–3 essential formulas rendered via native MathJax (`image` + `customData.latex`) where math clarifies a core mechanism; never scatter raw underscore text (`e_m,i,t`) across boxes.
- **Planar non-crossing feedback loops**: Reserve clean outer gutters or inter-panel corridors so feedback arrows never cross unrelated boxes, labels, or other arrows.
