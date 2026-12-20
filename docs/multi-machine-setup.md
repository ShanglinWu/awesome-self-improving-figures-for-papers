# Single-Machine to Multi-Machine & Multi-Agent Setup Guide

`self-improving-figures` works **out of the box on a single machine** with zero Obsidian or SSH setup, and scales smoothly when your experiments/agents live on remote GPU/Linux servers while you view and edit figures on your personal laptop.

---

## Mode 1: Zero-Config Single Machine (`local-excalidraw` — Default)

Nothing extra to configure after `./install.sh`!
- Your agent exports self-contained **`.excalidraw`** files (all categorized icons and mini-plots are automatically embedded inside `"files"` as base64 dataURLs) alongside compiled high-DPI **`.png`** previews.
- To view or hand-edit `.excalidraw` locally:
  - **VS Code / Cursor**: Install the free **Excalidraw** extension (`pomdtr.excalidraw-editor`) and click any `.excalidraw` file.
  - **Web Browser**: Drag and drop the `.excalidraw` file onto [`https://excalidraw.com`](https://excalidraw.com).

---

## Mode 2: Single Machine with Obsidian Excalidraw (`local-obsidian`)

If you use [Obsidian](https://obsidian.md/) with the **Excalidraw** community plugin on the same machine:

```bash
python3 ~/.claude/skills/self-improving-figures/references/paperfig.py config \
  --mode local-obsidian \
  --vault-dir "$HOME/Documents/ObsidianVault/Excalidraw"
```

- Agents export lossless `.md` drawings (`excalidraw-plugin: parsed`) with double-click editable native `$$LaTeX$$` MathJax equations and mirror categorized `assets/<category>/` into your vault automatically.

---

## Mode 3: Multi-Machine (Remote GPU/Linux Servers $\leftrightarrow$ Personal Laptop)

Researchers frequently run experiments, data pipelines, and multi-agent orchestrators (**T3 Code**, **Orca**, **Herdr**, or remote `Claude Code` / `Codex` / `Gemini` / `Pi` sessions) on Linux workstations/servers while reading papers and editing figures on a MacBook or Windows/Linux laptop.

### Option 3A: Direct SSH / Tailscale Bridge (Fastest Live Sync)
1. Enable Remote Login (macOS: *System Settings $\rightarrow$ General $\rightarrow$ Sharing $\rightarrow$ Remote Login*) over your LAN or [Tailscale](https://tailscale.com/) mesh IP, with SSH key auth from your server to your laptop.
2. Point `paperfig.py` on the server to your laptop's Obsidian Excalidraw folder:
   ```bash
   python3 ~/.claude/skills/self-improving-figures/references/paperfig.py config \
     --mode remote-sync \
     --remote-target "yourname@your-laptop-tailscale-ip:/Users/yourname/Documents/ObsidianVault/Excalidraw"
   ```
3. Now any agent on the server compiles and visually inspects figures headlessly on Linux, backs up your laptop file automatically, and pushes live updates straight into your Obsidian panel—while pulling your hand-edits back via `paperfig.py sync pull` to learn your taste!

### Option 3B: No Direct SSH to Laptop? Use a Synced Folder (Git / Syncthing / Dropbox)
If your server cannot SSH back into your laptop, point `--mode local-obsidian --vault-dir /path/to/synced-repo/figures` on the server to a lightweight Git repo or Syncthing folder shared with your laptop. You get the exact same human-in-the-loop Obsidian/VS Code editing + server headless compilation workflow without opening inbound SSH on your laptop.
