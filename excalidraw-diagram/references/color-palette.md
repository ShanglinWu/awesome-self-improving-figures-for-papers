# Signature Style & Color Palette (`color-palette.md`)

**Single source of truth for your paper figure style.** Edit the three sections below once, and every coding agent (`Claude Code`, `Codex`, `Antigravity`, `Pi`) will draw every future teaser, method, and architecture figure in your consolidated visual identity.

---

## 1. Signature Aesthetic Preset (Stroke & Font)

| Property | Default Preset (Hand-Drawn Comic) | Clean Vector Alternative | Hand-Lettered Alternative |
|----------|-----------------------------------|--------------------------|---------------------------|
| `roughness` | `1` (hand-drawn organic strokes) | `0` (crisp geometric vector) | `1` |
| `fontFamily` | `8` (`Comic Shanns`) | `2` (`Helvetica` / Normal) | `5` (`Excalifont`) |
| `fillStyle` | `"solid"` | `"solid"` | `"hachure"` or `"solid"` |
| `roundness` | `{"type": 3}` | `{"type": 3}` | `{"type": 3}` |
| `opacity` | `100` | `100` | `100` |
| `strokeWidth` | `2` (`3` for highlighted hero frames) | `2` | `2` |
| Canvas background | `#ffffff` | `#ffffff` | `#ffffff` |

---

## 2. Semantic Shape Colors (Native Excalidraw OpenColor Pastels)

Always pair a light pastel fill (`backgroundColor`) with dark charcoal (`#1e1e1e`) or the matching darker semantic stroke (`strokeColor`) at `opacity: 100`. Because these hex values match Excalidraw's built-in OpenColor swatches, clicking any generated box in Excalidraw or Obsidian highlights its native swatch cleanly.

| Semantic Role | Fill (`backgroundColor`) | Stroke (`strokeColor`) |
|---------------|--------------------------|------------------------|
| Primary / Data / Reference | `#a5d8ff` | `#1971c2` (or `#1e1e1e`) |
| Active / Positive Gain / Probing | `#b2f2bb` | `#2f9e44` (or `#1e1e1e`) |
| Target / Trigger / Feedback | `#ffd8a8` | `#e8590c` / `#f08c00` |
| Memory / Latent / Representation | `#d0bfff` | `#6741d9` |
| Failure Mode / Warning / Safety Guard | `#ffc9c9` | `#e03131` |
| Neutral / Frozen Backbone / Baseline | `#f1f3f5` | `#343a40` / `#868e96` |
| Sub-Card / Inner Container | `#ffffff` | `#1e1e1e` |

---

## 3. Text Hierarchy Colors

| Level | Color | Use For |
|-------|-------|---------|
| Primary Body & Titles | `#1e1e1e` | Main node titles, labels, equations |
| Accent Section Header (Blue) | `#1971c2` | Proposed method / hero frame headers |
| Baseline / Foil Header (Red) | `#e03131` | Baseline limitations, failure mode callouts |
| Positive / Gain Annotation (Green) | `#2f9e44` | Complementary gain, active feedback labels |
| Secondary Metadata | `#495057` | Compact 2–3 word descriptors |
