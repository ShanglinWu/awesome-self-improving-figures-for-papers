#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CANONICAL_SKILL_DIR="${HOME}/.claude/skills/excalidraw-diagram"
ASSETS_DIR="${FIGURE_ASSETS_DIR:-${HOME}/.local/share/figure-assets}"

echo "==> Installing excalidraw-diagram skill to ${CANONICAL_SKILL_DIR}"
mkdir -p "${HOME}/.claude/skills"
rm -rf "${CANONICAL_SKILL_DIR}"
cp -R "${REPO_DIR}/excalidraw-diagram" "${CANONICAL_SKILL_DIR}"

# Link into Codex, Gemini/Antigravity, and Pi skill roots if their parent configs exist (or when --all-agents is passed)
LINK_ALL=false
SETUP_RENDERER=false
for arg in "$@"; do
  case "$arg" in
    --all-agents) LINK_ALL=true ;;
    --setup-renderer) SETUP_RENDERER=true ;;
  esac
done

for agent_root in "${HOME}/.codex/skills" "${HOME}/.gemini/config/skills" "${HOME}/.pi/agent/skills"; do
  parent_dir="$(dirname "${agent_root}")"
  if [ "${LINK_ALL}" = true ] || [ -d "${parent_dir}" ]; then
    mkdir -p "${agent_root}"
    ln -sfn "${CANONICAL_SKILL_DIR}" "${agent_root}/excalidraw-diagram"
    echo "==> Linked ${agent_root}/excalidraw-diagram -> ${CANONICAL_SKILL_DIR}"
  fi
done

echo "==> Seeding categorized asset library at ${ASSETS_DIR} (preserving existing user assets)"
mkdir -p "${ASSETS_DIR}/agent-icons" \
         "${ASSETS_DIR}/modality-data-icons" \
         "${ASSETS_DIR}/ml-system-icons" \
         "${ASSETS_DIR}/mini-plots"
cp -n "${REPO_DIR}/assets-template/README.md" "${ASSETS_DIR}/README.md" 2>/dev/null || true
cp -n "${REPO_DIR}/assets-template/agent-icons/README.md" "${ASSETS_DIR}/agent-icons/README.md" 2>/dev/null || true
cp -n "${REPO_DIR}/assets-template/modality-data-icons/"*.png "${ASSETS_DIR}/modality-data-icons/" 2>/dev/null || true
cp -n "${REPO_DIR}/assets-template/ml-system-icons/"*.png "${ASSETS_DIR}/ml-system-icons/" 2>/dev/null || true
cp -n "${REPO_DIR}/assets-template/mini-plots/example_mini_plots.py" "${ASSETS_DIR}/mini-plots/" 2>/dev/null || true

if [ "${SETUP_RENDERER}" = true ]; then
  echo "==> Installing headless Playwright Chromium renderer via uv..."
  (cd "${CANONICAL_SKILL_DIR}/references" && uv sync && uv run playwright install chromium)
fi

echo "Done! Edit ${CANONICAL_SKILL_DIR}/references/color-palette.md to customize your signature paper style."
