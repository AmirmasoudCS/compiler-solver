"""The report's charts."""
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, GRAY, GREEN = "#3b6fd8", "#c3c9d5", "#2fa37a"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 11,
                     "axes.titleweight": "bold", "axes.titlepad": 14, "savefig.dpi": 160})


def pairs(ax, rows, key, first, second, names, title):
    values = sorted({r[key] for r in rows}, key=str)
    for offset, field, color, name in ((-0.2, first, names[2], names[0]), (0.2, second, names[3], names[1])):
        heights = [100 * mean(r[field] for r in rows if r[key] == v) for v in values]
        bars = ax.bar([i + offset for i in range(len(values))], heights, 0.4, color=color, label=name)
        ax.bar_label(bars, fmt="%.0f", fontsize=8, padding=2)
    ax.set_xticks(range(len(values)), [str(v) for v in values], rotation=30, ha="right")
    ax.set_ylim(0, 112)
    ax.set_title(title)


def save(fig, ax, path):
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.06))
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def draw(rows, wrong, folder):
    both = ("Character accuracy", "Ready to solve", BLUE, GREEN)
    fig, ax = plt.subplots(figsize=(7, 4))
    for offset, prefix, color, name in ((-0.2, "raw_", GRAY, "Plain Tesseract"), (0.2, "", BLUE, "App pipeline")):
        heights = [100 * mean(r[prefix + k] for r in rows) for k in ("accuracy", "usable")]
        bars = ax.bar([offset, 1 + offset], heights, 0.4, color=color, label=name)
        ax.bar_label(bars, fmt="%.1f%%", padding=2)
    ax.set_xticks([0, 1], ["Character accuracy", "Ready to solve"])
    ax.set_ylim(0, 112)
    save(fig, ax, folder / "summary.png")

    fig, ax = plt.subplots(figsize=(10, 4.5))
    pairs(ax, rows, "category", "accuracy", "usable", both, "")
    save(fig, ax, folder / "category.png")

    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5))
    for ax, key in zip(axes.flat, ("font", "arrow", "size", "effect")):
        pairs(ax, rows, key, "accuracy", "usable", both, f"By {key}")
    save(fig, axes[0][0], folder / "style.png")

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist([[100 * r["raw_accuracy"] for r in rows], [100 * r["accuracy"] for r in rows]],
            bins=range(0, 110, 10), color=[GRAY, BLUE], label=["Plain Tesseract", "App pipeline"])
    ax.set_xlabel("Character accuracy (%)")
    ax.set_ylabel("Images")
    save(fig, ax, folder / "distribution.png")

    top = wrong.most_common(10)[::-1]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.barh([f"{a}  read as  {b}" for (a, b), _ in top], [n for _, n in top], color=BLUE)
    ax.bar_label(bars, padding=3)
    ax.set_xlabel("Times")
    save(fig, ax, folder / "mistakes.png")