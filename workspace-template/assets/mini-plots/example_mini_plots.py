"""Recipe for generating transparent hand-drawn `plt.xkcd()` scientific mini-plots."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def generate_demo_shift_plot(out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with plt.xkcd(scale=0.65, length=85, randomness=1.4):
        fig, ax = plt.subplots(figsize=(2.0, 0.72))
        fig.patch.set_alpha(0.0)
        ax.patch.set_alpha(0.0)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)

        x = np.linspace(-3.2, 4.4, 160)
        y_src = np.exp(-0.5 * ((x + 0.7) / 0.85) ** 2)
        y_ood = 0.9 * np.exp(-0.5 * ((x - 1.6) / 0.95) ** 2)
        ax.fill_between(x, 0, y_src, color="#1971c2", alpha=0.28)
        ax.plot(x, y_src, color="#1971c2", lw=2.2)
        ax.fill_between(x, 0, y_ood, color="#e8590c", alpha=0.32)
        ax.plot(x, y_ood, color="#e8590c", lw=2.2, ls="--")
        ax.annotate("", xy=(1.65, 0.78), xytext=(-0.45, 0.78), arrowprops=dict(arrowstyle="->", color="#e03131", lw=2.2))
        ax.plot([-3.2, 4.4], [0, 0], color="#343a40", lw=1.2)
        ax.set_ylim(-0.08, 1.15)
        fig.savefig(out_path, dpi=260, transparent=True, bbox_inches="tight", pad_inches=0.02)
        plt.close(fig)


if __name__ == "__main__":
    out = Path.home() / ".local/share/self-improving-figures/assets/mini-plots/demo/shift_curve.png"
    generate_demo_shift_plot(out)
    print(f"Saved demo mini-plot to {out}")
