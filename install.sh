#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_NAME="self-improving-figures"
CANONICAL_SKILL_DIR="${HOME}/.claude/skills/${SKILL_NAME}"
WORKSPACE_DIR="${SELF_IMPROVING_FIGURES_HOME:-${HOME}/.local/share/self-improving-figures}"

LINK_ALL=false
SETUP_RENDERER=true
for arg in "$@"; do
  case "$arg" in
    --all-agents) LINK_ALL=true ;;
    --no-renderer) SETUP_RENDERER=false ;;
    --setup-renderer) SETUP_RENDERER=true ;;
  esac
done

echo "==> [1/4] Installing ${SKILL_NAME} skill to ${CANONICAL_SKILL_DIR}"
mkdir -p "${HOME}/.claude/skills"
rm -rf "${CANONICAL_SKILL_DIR}"
cp -R "${REPO_DIR}/skills/${SKILL_NAME}" "${CANONICAL_SKILL_DIR}"

echo "==> [2/4] Linking ${SKILL_NAME} across installed coding agents"
for agent_root in \
  "${HOME}/.codex/skills" \
  "${HOME}/.gemini/config/skills" \
  "${HOME}/.config/opencode/skills" \
  "${HOME}/.pi/agent/skills"
do
  parent_dir="$(dirname "${agent_root}")"
  if [ "${LINK_ALL}" = true ] || [ -d "${parent_dir}" ]; then
    mkdir -p "${agent_root}"
    ln -sfn "${CANONICAL_SKILL_DIR}" "${agent_root}/${SKILL_NAME}"
    echo "    Linked: ${agent_root}/${SKILL_NAME}"
  fi
done

echo "==> [3/4] Initializing self-improving memory workspace at ${WORKSPACE_DIR} (preserving existing user files)"
mkdir -p "${WORKSPACE_DIR}/style" \
         "${WORKSPACE_DIR}/gold-references" \
         "${WORKSPACE_DIR}/assets/agent-icons" \
         "${WORKSPACE_DIR}/assets/modality-data-icons" \
         "${WORKSPACE_DIR}/assets/ml-system-icons" \
         "${WORKSPACE_DIR}/assets/mini-plots" \
         "${WORKSPACE_DIR}/assets/3d-components"

cp -n "${REPO_DIR}/workspace-template/config.json" "${WORKSPACE_DIR}/config.json" 2>/dev/null || true
cp -n "${REPO_DIR}/workspace-template/style/style-profile.md" "${WORKSPACE_DIR}/style/style-profile.md" 2>/dev/null || true
cp -n "${REPO_DIR}/workspace-template/style/taste-memory.jsonl" "${WORKSPACE_DIR}/style/taste-memory.jsonl" 2>/dev/null || true
cp -n "${REPO_DIR}/workspace-template/gold-references/README.md" "${WORKSPACE_DIR}/gold-references/README.md" 2>/dev/null || true
cp -n "${REPO_DIR}/workspace-template/gold-references/index.json" "${WORKSPACE_DIR}/gold-references/index.json" 2>/dev/null || true
cp -n "${REPO_DIR}/workspace-template/assets/README.md" "${WORKSPACE_DIR}/assets/README.md" 2>/dev/null || true
cp -n "${REPO_DIR}/workspace-template/assets/manifest.json" "${WORKSPACE_DIR}/assets/manifest.json" 2>/dev/null || true
cp -n "${REPO_DIR}/workspace-template/assets/agent-icons/README.md" "${WORKSPACE_DIR}/assets/agent-icons/README.md" 2>/dev/null || true
cp -n "${REPO_DIR}/workspace-template/assets/modality-data-icons/"*.png "${WORKSPACE_DIR}/assets/modality-data-icons/" 2>/dev/null || true
cp -n "${REPO_DIR}/workspace-template/assets/ml-system-icons/"*.png "${WORKSPACE_DIR}/assets/ml-system-icons/" 2>/dev/null || true
cp -n "${REPO_DIR}/workspace-template/assets/mini-plots/example_mini_plots.py" "${WORKSPACE_DIR}/assets/mini-plots/" 2>/dev/null || true
cp -n "${REPO_DIR}/workspace-template/assets/3d-components/"* "${WORKSPACE_DIR}/assets/3d-components/" 2>/dev/null || true

if [ "${SETUP_RENDERER}" = true ]; then
  if command -v uv >/dev/null 2>&1; then
    echo "==> [4/4] Setting up headless Playwright + MathJax 3 renderer via uv..."
    (cd "${CANONICAL_SKILL_DIR}/references" && uv sync && uv run playwright install chromium)
  else
    echo "==> [4/4] Note: 'uv' not found on PATH; install uv (https://astral.sh/uv) then run:"
    echo "    cd ${CANONICAL_SKILL_DIR}/references && uv sync && uv run playwright install chromium"
  fi
else
  echo "==> [4/4] Skipped renderer setup (--no-renderer)."
fi

echo ""
echo "Ready! Run health check anytime:"
echo "  python3 ${CANONICAL_SKILL_DIR}/references/paperfig.py doctor"
